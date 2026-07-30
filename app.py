import os
import re
import json
import time
import uuid
import shutil
import logging
import subprocess
import tempfile
from pathlib import Path

from werkzeug.exceptions import NotFound
from flask import Flask, render_template, request, jsonify, send_from_directory

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("mineru-web")

app = Flask(__name__)

WORK_DIR = Path(tempfile.gettempdir()) / "mineru-web"
WORK_DIR.mkdir(parents=True, exist_ok=True)

MAX_BYTES = 100 * 1024 * 1024  # 100 MB
SESSION_TTL = 2 * 60 * 60      # 2 hours
ACCEPTED = {".pdf", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".docx", ".pptx", ".xlsx"}

# MinerU options — configurable via environment variables.
#   MINERU_BACKEND : pipeline (lighter, fast, supports -l lang) | hybrid-engine (VLM, heavy)
#   MINERU_LANG    : language hint for OCR, e.g. th (Thai), ch, english ... (pipeline backend only)
MINERU_BACKEND = os.environ.get("MINERU_BACKEND", "pipeline")
MINERU_LANG = os.environ.get("MINERU_LANG", "th")


def find_mineru():
    """Locate the mineru executable. Returns the path or None."""
    return shutil.which("mineru")


def run_mineru(input_path: Path, out_dir: Path):
    """Run the MinerU CLI on a single file.

    Returns (markdown, md_parent_dir, content_list) where content_list is the
    parsed structured JSON MinerU emits alongside the Markdown.
    """
    exe = find_mineru()
    if not exe:
        raise RuntimeError(
            'ไม่พบคำสั่ง "mineru" ในระบบ — ติดตั้งก่อนด้วย: pip install -U "mineru[core]"'
        )

    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [exe, "-p", str(input_path), "-o", str(out_dir),
           "-b", MINERU_BACKEND]
    if MINERU_BACKEND == "pipeline" and MINERU_LANG:
        cmd += ["-l", MINERU_LANG]
    log.info("Running MinerU: %s", " ".join(cmd))

    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        msg = (proc.stderr or proc.stdout or "").strip() or "MinerU exited with a non-zero status"
        raise RuntimeError(msg)

    md_files = sorted(out_dir.rglob("*.md"))
    if not md_files:
        raise RuntimeError("MinerU did not produce any Markdown output.")

    md_file = md_files[0]
    markdown = md_file.read_text(encoding="utf-8", errors="replace")

    # Locate the structured content list (prefer the non-v2 variant).
    cl_files = [p for p in out_dir.rglob("*content_list.json")
                if "_v2" not in p.name] or list(out_dir.rglob("*content_list*.json"))
    content_list = []
    if cl_files:
        try:
            content_list = json.loads(cl_files[0].read_text(encoding="utf-8", errors="replace"))
        except (ValueError, OSError):
            content_list = []

    return markdown, md_file.parent, content_list


def rewrite_images(md: str, md_parent: Path, sid: str, out_dir: Path) -> str:
    """Rewrite relative image paths so they are served by the /file route."""
    out_resolved = out_dir.resolve()

    def repl(m):
        alt, target = m.group(1), m.group(2)
        if target.startswith(("http://", "https://", "data:", "/", "#", "mailto:")):
            return m.group(0)
        resolved = (md_parent / target).resolve()
        try:
            rel = resolved.relative_to(out_resolved)
            new_target = f"/file/{sid}/{rel.as_posix()}"
        except ValueError:
            new_target = target
        return f"![{alt}]({new_target})"

    return re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl, md)


def rewrite_content_images(content_list, md_parent: Path, sid: str, out_dir: Path):
    """Rewrite relative img_path fields in content blocks to served URLs."""
    out_resolved = out_dir.resolve()

    def fix(p):
        if not isinstance(p, str) or p.startswith(("http://", "https://", "data:", "/", "#")):
            return p
        resolved = (md_parent / p).resolve()
        try:
            return f"/file/{sid}/{resolved.relative_to(out_resolved).as_posix()}"
        except ValueError:
            return p

    for block in content_list:
        if isinstance(block, dict):
            for key in ("img_path", "img_caption", "image_path"):
                if isinstance(block.get(key), str):
                    block[key] = fix(block[key])
    return content_list


def cleanup_old_sessions():
    """Remove session directories older than SESSION_TTL."""
    now = time.time()
    for d in WORK_DIR.iterdir():
        try:
            if d.is_dir() and d.stat().st_mtime < now - SESSION_TTL:
                shutil.rmtree(d, ignore_errors=True)
        except OSError:
            pass


@app.route("/")
def index():
    return render_template("index.html", mineru_available=bool(find_mineru()))


@app.route("/status")
def status():
    return jsonify({"available": bool(find_mineru())})


@app.route("/ocr", methods=["POST"])
def ocr():
    if "file" not in request.files:
        return jsonify({"error": "ยังไม่ได้เลือกไฟล์"}), 400

    file = request.files["file"]
    if not file or not file.filename:
        return jsonify({"error": "ไฟล์ว่าง"}), 400

    raw = file.read()
    if len(raw) > MAX_BYTES:
        return jsonify({"error": f"ไฟล์ใหญ่เกินไป (สูงสุด {MAX_BYTES // (1024 * 1024)} MB)"}), 413

    ext = Path(file.filename).suffix.lower()
    if ext not in ACCEPTED:
        return jsonify({"error": f"ไม่รองรับไฟล์ประเภท {ext}"}), 400

    cleanup_old_sessions()

    sid = uuid.uuid4().hex[:12]
    sdir = WORK_DIR / sid
    sdir.mkdir(parents=True, exist_ok=True)

    safe_name = f"input{ext}"
    in_path = sdir / safe_name
    in_path.write_bytes(raw)

    out_dir = sdir / "out"

    try:
        markdown, md_parent, content_list = run_mineru(in_path, out_dir)
        markdown = rewrite_images(markdown, md_parent, sid, out_dir)
        content_list = rewrite_content_images(content_list, md_parent, sid, out_dir)
    except Exception as e:
        log.exception("MinerU failed")
        shutil.rmtree(sdir, ignore_errors=True)
        return jsonify({"error": str(e)}), 502
    finally:
        in_path.unlink(missing_ok=True)

    log.info("OCR ok: sid=%s, md_len=%d", sid, len(markdown))
    return jsonify({"markdown": markdown, "content_list": content_list, "sid": sid})


@app.route("/file/<sid>/<path:filename>")
def serve_file(sid, filename):
    base = WORK_DIR / sid / "out"
    try:
        return send_from_directory(str(base), filename)
    except (FileNotFoundError, NotFound):
        return "Not found", 404


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port, debug=True)
