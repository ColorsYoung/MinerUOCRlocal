# MinerU OCR Web

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![MinerU](https://img.shields.io/badge/powered%20by-MinerU-2dd4bf?logo=github&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-macOS%20%7C%20Linux%20%7C%20Windows-lightgrey)
![OCR](https://img.shields.io/badge/OCR-109%20languages-blueviolet)

หน้าเว็บสำหรับอัปโหลดไฟล์ (PDF / รูปภาพ / Office) แล้วส่งให้
[**MinerU**](https://github.com/opendatalab/MinerU) แปลงเป็น **Markdown**
และ **JSON (content list)** โดยรัน AI ในเครื่อง (local) ทั้งหมด — ไม่ต้องใช้ API key
ไม่ส่งข้อมูลออกไป cloud เหมาะกับเอกสารละเอียดอ่อน

> ℹ️ โปรเจกต์นี้เป็น **web wrapper** ครอบตัว [MinerU](https://github.com/opendatalab/MinerU)
> ของทีม OpenDataLab (ต้นทาง) ตัวโมเดล/โค้ด OCR ทั้งหมดเป็นของโปรเจกต์ต้นทาง
> โปรเจกต์นี้เพิ่มแค่หน้าเว็บอัปโหลด + ตัวเชื่อม

---

## 📸 ตัวอย่างหน้าจอ

**หน้าอัปโหลด** — ลากไฟล์มาวาง หรือคลิกเลือกไฟล์

![หน้าอัปโหลด](images/demo-upload.png)

**ผลลัพธ์ Markdown** — จับ layout, ตาราง, เรียงลำดับข้อความตามการอ่าน

![ผลลัพธ์ Markdown](images/demo-markdown.png)

**ผลลัพธ์ JSON (แบบการ์ด)** — แยก content block ตามประเภท อ่านง่าย

![ผลลัพธ์ JSON](images/demo-json.png)

---

## ✨ คุณสมบัติ

- ลากไฟล์มาวาง หรือคลิกเลือกไฟล์ รองรับ **PDF, PNG, JPG, WEBP, GIF, BMP, DOCX, PPTX, XLSX**
- แปลงเป็น **Markdown** (จับ layout, ตารางเป็น HTML, สูตรเป็น LaTeX, รูปแยกออกมา)
- ดูผลลัพธ์ 3 มุมมอง:
  - **ผลลัพธ์** — Markdown render สวยๆ
  - **Raw Markdown** — โค้ดดิบ พร้อม copy/download `.md`
  - **JSON** — แสดงเป็น **การ์ดอ่านง่าย** (แยกตามประเภท block) หรือ Raw JSON
- รองรับ **OCR ภาษาไทย** (รวม 109 ภาษา)
- ปรับ backend / ภาษาได้ผ่าน environment variable

## 🧠 มันใช้ AI local อย่างไร?

MinerU จะดาวน์โหลดโมเดลมาเก็บไว้ในเครื่อง (`~/.cache/huggingface`) ครั้งแรกครั้งเดียว
แล้วรันบน CPU / MPS (Apple Silicon) / GPU ของเครื่องเอง ประกอบด้วยหลายโมเดลทำงานร่วมกัน:

| โมเดล | หน้าที่ |
|---|---|
| Layout detection | แบ่งส่วนเอกสาร (หัวข้อ / ย่อหน้า / ตาราง / รูป) |
| OCR | อ่านตัวอักษรจากรูป (109 ภาษา) |
| Formula (MFR) | แปลงสูตรเป็น LaTeX |
| Table | แปลงตารางเป็น HTML |

หลังโหลดโมเดลแล้วใช้งานแบบ **offline** ได้เลย

---

## 📋 สิ่งที่ต้องการ

- Python 3.10+
- MinerU (ติดตั้งแยก เพราะเป็นแพ็กเกจใหญ่ มี PyTorch + โมเดล)

## 🚀 วิธีติดตั้ง

```bash
cd mineru-web

# 1) ติดตั้ง web app dependencies
pip install -r requirements.txt

# 2) ติดตั้ง MinerU (ครั้งแรกจะดาวน์โหลดโมเดล ใช้เวลานานหน่อย ~1-2 GB)
pip install -U "mineru[core]"
```

## ▶️ วิธีรัน

```bash
python app.py
```

เปิดเบราว์เซอร์ที่ http://127.0.0.1:5000

## 🖱️ วิธีใช้งาน

1. ลากไฟล์มาวาง (PDF, PNG, JPG, WEBP, DOCX, PPTX, XLSX)
2. กด **เริ่ม OCR** (ไฟล์แรกจะช้าหน่อยตอน init โมเดลเข้า memory)
3. ดูผลลัพธ์ใน 3 tab:
   - **ผลลัพธ์** — Markdown ที่ render แล้ว
   - **Raw Markdown** — โค้ดดิบ กดคัดลอก / ดาวน์โหลด `.md`
   - **JSON → แบบการ์ด** — แยก block ตามประเภท อ่านง่าย / สลับไป **Raw JSON** ได้

---

## ⚙️ ตั้งค่า backend / ภาษา

ปรับผ่าน environment variable ตอนรัน:

```bash
MINERU_BACKEND=pipeline MINERU_LANG=th python app.py
```

| ตัวแปร | ค่าที่ใช้บ่อย | ค่าเริ่มต้น |
|---|---|---|
| `MINERU_BACKEND` | `pipeline` (เบา เร็ว รองรับภาษา) · `hybrid-engine` (VLM แม่นกว่า แต่หนัก โหลดนาน) | `pipeline` |
| `MINERU_LANG` | `th` ไทย · `ch` จีน · `english` อังกฤษ ... (ใช้ได้เฉพาะ backend=`pipeline`) | `th` |
| `PORT` | พอร์ตเซิร์ฟเวอร์ | `5000` |

---

## 📦 โครงสร้าง JSON (content list)

tab **JSON** แสดง array ของ "content block" ทุกบล็อกมีอย่างน้อย 3 field:

| field | ความหมาย |
|---|---|
| `type` | ประเภท block (`text` / `table` / `image` / `equation`) |
| `bbox` | `[x0, y0, x1, y1]` พิกัดในหน้า |
| `page_idx` | เลขหน้า (เริ่มที่ 0) |

เนื้อหาตามแต่ละ type:

- `text` → `text` (+ `text_level` 1-6 ถ้าเป็นหัวข้อ)
- `table` → `table_body` (HTML), `table_caption`, `table_footnote`
- `image` → `img_path`, `image_caption`
- `equation` / `interline_equation` → `text` (LaTeX)

### ตัวอย่างดึงค่า (Python)

```python
import json
data = json.load(open('output.json'))

all_text = [b['text'] for b in data if b['type'] == 'text' and 'text' in b]
headings = [b['text'] for b in data if b.get('text_level')]
tables   = [b['table_body'] for b in data if b['type'] == 'table']
images   = [b['img_path'] for b in data if b['type'] == 'image']
page0    = [b for b in data if b['page_idx'] == 0]
```

### เรียกผ่าน API ตรงๆ ในโค้ด

```python
import requests
r = requests.post('http://127.0.0.1:5000/ocr',
                  files={'file': open('doc.pdf', 'rb')})
result = r.json()
print(result['markdown'])        # ข้อความ Markdown
print(result['content_list'])    # list ของ content block
```

> ⚠️ หมายเหตุ: `img_path` ใน JSON ถูกแปลงเป็น URL `/file/<sid>/...` ไว้แสดงในเว็บ
> ถ้าจะใช้ไฟล์รูปจริงในโค้ด ให้รัน `mineru` CLI ตรงๆ เพื่อให้ได้ path จริงในโฟลเดอร์ output

---

## 🗂️ โครงสร้างโปรเจกต์

```
mineru-web/
├── app.py              # Flask backend — รับ upload + เรียก mineru CLI
├── templates/
│   └── index.html      # หน้าเว็บ (drop zone + 3 tab ผลลัพธ์)
├── requirements.txt    # dependency ของ web app
└── README.md
```

## 🔌 Endpoints

| Method | Path | คำอธิบาย |
|---|---|---|
| GET | `/` | หน้าเว็บ |
| GET | `/status` | ตรวจสอบว่าติดตั้ง `mineru` แล้วหรือยัง |
| POST | `/ocr` | อัปโหลดไฟล์ → คืน `markdown` + `content_list` |
| GET | `/file/<sid>/<path>` | serve รูป/ไฟล์ที่สกัดออกมา (ใช้ในการแสดงผล) |

---

## 🙏 กิตติกรรมประกาศ / ต้นทาง

โปรเจกต์นี้เป็นเพียงหน้าเว็บครอบตัว OCR ทั้งหมดทำงานโดย:

- **ต้นทาง (upstream):** [opendatalab/MinerU](https://github.com/opendatalab/MinerU)
- **เว็บไซต์:** https://mineru.net
- **เอกสาร:** https://opendatalab.github.io/MinerU

ขอบคุณทีม OpenDataLab สำหรับเครื่องมือที่ยอดเยี่ยม 🙏

## 📝 License

การใช้งานตัว MinerU เองอยู่ภายใต้
[MinerU Open Source License](https://github.com/opendatalab/MinerU/blob/master/LICENSE.md)
(พื้นฐาน Apache 2.0 พร้อมเงื่อนไขเพิ่มเติม) ส่วนโค้ด web wrapper ในโฟลเดอร์นี้ใช้ MIT
