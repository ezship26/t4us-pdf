"""
Comprehensive end-to-end test suite for all 37 T4US PDF tools via FastAPI TestClient.
"""

from __future__ import annotations

import base64
import io
import json
import os
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import openpyxl
import pillow_heif
from docx import Document as DocxDocument
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw
from pptx import Presentation
from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas as rl_canvas

import app as t4us_app
import pdf_engine

pillow_heif.register_heif_opener()


def make_sample_pdf(num_pages: int = 3, with_table: bool = False) -> bytes:
    buf = io.BytesIO()
    c = rl_canvas.Canvas(buf, pagesize=letter)
    for p in range(1, num_pages + 1):
        c.setFont("Helvetica-Bold", 16)
        c.drawString(72, 720, f"Transport4us LLC - Page {p}")
        c.setFont("Helvetica", 12)
        c.drawString(72, 690, f"Important dispatch note for Victorville CA on page {p}.")
        if with_table:
            # Draw simple grid table
            c.rect(72, 580, 300, 60)
            c.line(72, 610, 372, 610)
            c.line(222, 580, 222, 640)
            c.drawString(80, 620, "City")
            c.drawString(230, 620, "Status")
            c.drawString(80, 590, "Victorville")
            c.drawString(230, 590, "Active")
        c.showPage()
    c.save()
    return buf.getvalue()


def make_heavy_pdf() -> bytes:
    """Create a >120KB PDF containing a large high-res bitmap so 100KB compression is genuinely exercised."""
    img = Image.new("RGB", (1400, 1800), (240, 245, 255))
    draw = ImageDraw.Draw(img)
    for i in range(0, 1400, 14):
        draw.line([(i, 0), (1400 - i, 1800)], fill=(30, 90, 200), width=3)
    draw.rectangle([100, 100, 1300, 400], fill=(20, 60, 150))
    buf = io.BytesIO()
    img.save(buf, format="PDF", resolution=150.0)
    return buf.getvalue()


def make_sample_png() -> bytes:
    img = Image.new("RGBA", (240, 160), (37, 99, 235, 255))
    draw = ImageDraw.Draw(img)
    draw.rectangle([20, 20, 220, 140], fill=(255, 255, 255, 200))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def make_sample_jpg() -> bytes:
    img = Image.new("RGB", (240, 160), (220, 38, 38))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return buf.getvalue()


def make_sample_heic() -> bytes:
    img = Image.new("RGB", (200, 150), (22, 163, 74))
    buf = io.BytesIO()
    heif_file = pillow_heif.from_pillow(img)
    heif_file.save(buf)
    return buf.getvalue()


def make_sample_docx() -> bytes:
    doc = DocxDocument()
    doc.add_heading("T4US PDF Test Document", level=1)
    doc.add_paragraph("Transport4us LLC service coverage in Victorville, CA.")
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def make_sample_xlsx() -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Coverage"
    ws.append(["City", "State", "Active"])
    ws.append(["Victorville", "CA", "Yes"])
    ws.append(["Hesperia", "CA", "Yes"])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def make_sample_pptx() -> bytes:
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "T4US PDF Presentation"
    slide.placeholders[1].text = "Automated conversion test"
    buf = io.BytesIO()
    prs.save(buf)
    return buf.getvalue()


class TestAll37Features(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(t4us_app.app)
        cls.sample_pdf = make_sample_pdf(3, with_table=True)
        cls.single_pdf = make_sample_pdf(1)
        cls.heavy_pdf = make_heavy_pdf()

    def test_00_health_and_ui(self):
        r = self.client.get("/api/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["tools_count"], 37)
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn("T4US PDF", home.text)

    # ---- SECTION 1: EDIT & READ (11) ----
    def test_01_edit_pdf(self):
        r = self.client.post(
            "/api/edit-pdf",
            files={"file": ("doc.pdf", self.sample_pdf, "application/pdf")},
            data={"page_number": "1", "text": "Edited by T4US PDF", "x": "72", "y": "500"},
        )
        self.assertEqual(r.status_code, 200)
        reader = PdfReader(io.BytesIO(r.content))
        self.assertIn("Edited by T4US PDF", reader.pages[0].extract_text())

    def test_02_read_pdf_and_render(self):
        r = self.client.post("/api/read-pdf", files={"file": ("doc.pdf", self.sample_pdf, "application/pdf")})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["page_count"], 3)
        img_r = self.client.post(
            "/api/render-page",
            files={"file": ("doc.pdf", self.sample_pdf, "application/pdf")},
            data={"page_number": "2"},
        )
        self.assertEqual(img_r.status_code, 200)
        self.assertEqual(Image.open(io.BytesIO(img_r.content)).format, "PNG")

    def test_03_compress_pdf(self):
        r = self.client.post(
            "/api/compress-pdf",
            files={"file": ("heavy.pdf", self.heavy_pdf, "application/pdf")},
            data={"level": "high"},
        )
        self.assertEqual(r.status_code, 200)
        self.assertLessEqual(len(r.content), len(self.heavy_pdf))
        self.assertEqual(len(PdfReader(io.BytesIO(r.content)).pages), 1)

    def test_04_compress_pdf_to_100kb(self):
        r = self.client.post(
            "/api/compress-pdf-100kb",
            files={"file": ("heavy.pdf", self.heavy_pdf, "application/pdf")},
            data={"target_kb": "100"},
        )
        self.assertEqual(r.status_code, 200)
        self.assertLessEqual(len(r.content), 100 * 1024)

    def test_05_merge_pdf(self):
        r = self.client.post(
            "/api/merge-pdf",
            files=[
                ("files", ("a.pdf", self.sample_pdf, "application/pdf")),
                ("files", ("b.pdf", self.single_pdf, "application/pdf")),
            ],
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(PdfReader(io.BytesIO(r.content)).pages), 4)

    def test_06_crop_pdf(self):
        r = self.client.post(
            "/api/crop-pdf",
            files={"file": ("doc.pdf", self.single_pdf, "application/pdf")},
            data={"left_pct": "10", "top_pct": "10", "right_pct": "10", "bottom_pct": "10"},
        )
        self.assertEqual(r.status_code, 200)
        orig_w = float(PdfReader(io.BytesIO(self.single_pdf)).pages[0].mediabox.width)
        new_w = float(PdfReader(io.BytesIO(r.content)).pages[0].mediabox.width)
        self.assertLess(new_w, orig_w)

    def test_07_highlight_pdf(self):
        r = self.client.post(
            "/api/highlight-pdf",
            files={"file": ("doc.pdf", self.sample_pdf, "application/pdf")},
            data={"search_text": "Victorville", "color": "#FFF176"},
        )
        self.assertEqual(r.status_code, 200)
        reader = PdfReader(io.BytesIO(r.content))
        annots = reader.pages[0].get("/Annots")
        self.assertTrue(annots and len(annots) >= 1)

    def test_08_annotate_pdf(self):
        r = self.client.post(
            "/api/annotate-pdf",
            files={"file": ("doc.pdf", self.sample_pdf, "application/pdf")},
            data={"comment": "Dispatch verified", "page_number": "1", "style": "callout"},
        )
        self.assertEqual(r.status_code, 200)
        reader = PdfReader(io.BytesIO(r.content))
        self.assertTrue(reader.pages[0].get("/Annots"))

    def test_09_unlock_pdf(self):
        writer = PdfWriter()
        writer.append(PdfReader(io.BytesIO(self.single_pdf)))
        writer.encrypt("secret123")
        enc_buf = io.BytesIO()
        writer.write(enc_buf)
        r = self.client.post(
            "/api/unlock-pdf",
            files={"file": ("locked.pdf", enc_buf.getvalue(), "application/pdf")},
            data={"password": "secret123"},
        )
        self.assertEqual(r.status_code, 200)
        unlocked = PdfReader(io.BytesIO(r.content))
        self.assertFalse(unlocked.is_encrypted)
        self.assertEqual(len(unlocked.pages), 1)

    def test_10_split_pdf(self):
        r = self.client.post(
            "/api/split-pdf",
            files={"file": ("doc.pdf", self.sample_pdf, "application/pdf")},
            data={"mode": "all"},
        )
        self.assertEqual(r.status_code, 200)
        with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
            self.assertEqual(len(zf.namelist()), 3)

    def test_11_flatten_pdf(self):
        r = self.client.post(
            "/api/flatten-pdf",
            files={"file": ("doc.pdf", self.single_pdf, "application/pdf")},
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(PdfReader(io.BytesIO(r.content)).pages), 1)

    # ---- SECTION 2: CONVERT FROM PDF (7) ----
    def test_12_pdf_to_word(self):
        r = self.client.post("/api/pdf-to-word", files={"file": ("doc.pdf", self.sample_pdf, "application/pdf")})
        self.assertEqual(r.status_code, 200)
        doc = DocxDocument(io.BytesIO(r.content))
        full_text = "\n".join(p.text for p in doc.paragraphs)
        self.assertIn("Transport4us LLC", full_text)

    def test_13_pdf_to_png(self):
        r = self.client.post("/api/pdf-to-png", files={"file": ("doc.pdf", self.single_pdf, "application/pdf")})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Image.open(io.BytesIO(r.content)).format, "PNG")

    def test_14_pdf_to_jpg(self):
        r = self.client.post("/api/pdf-to-jpg", files={"file": ("doc.pdf", self.single_pdf, "application/pdf")})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Image.open(io.BytesIO(r.content)).format, "JPEG")

    def test_15_pdf_to_excel(self):
        r = self.client.post("/api/pdf-to-excel", files={"file": ("doc.pdf", self.sample_pdf, "application/pdf")})
        self.assertEqual(r.status_code, 200)
        wb = openpyxl.load_workbook(io.BytesIO(r.content))
        self.assertEqual(len(wb.sheetnames), 3)

    def test_16_pdf_to_ppt(self):
        r = self.client.post("/api/pdf-to-ppt", files={"file": ("doc.pdf", self.single_pdf, "application/pdf")})
        self.assertEqual(r.status_code, 200)
        self.assertGreater(len(r.content), 1000)

    def test_17_pdf_to_pptx(self):
        r = self.client.post("/api/pdf-to-pptx", files={"file": ("doc.pdf", self.sample_pdf, "application/pdf")})
        self.assertEqual(r.status_code, 200)
        prs = Presentation(io.BytesIO(r.content))
        self.assertEqual(len(prs.slides), 3)

    def test_18_pdf_to_psd(self):
        r = self.client.post("/api/pdf-to-psd", files={"file": ("doc.pdf", self.single_pdf, "application/pdf")})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.content.startswith(b"8BPS"))
        psd_img = Image.open(io.BytesIO(r.content))
        self.assertEqual(psd_img.format, "PSD")

    # ---- SECTION 3: CONVERT TO PDF (12) ----
    def test_19_heic_to_pdf(self):
        heic = make_sample_heic()
        r = self.client.post("/api/heic-to-pdf", files=[("files", ("photo.heic", heic, "image/heic"))])
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(PdfReader(io.BytesIO(r.content)).pages), 1)

    def test_20_excel_to_pdf(self):
        r = self.client.post(
            "/api/excel-to-pdf",
            files={"file": ("sheet.xlsx", make_sample_xlsx(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
        )
        self.assertEqual(r.status_code, 200)
        self.assertGreaterEqual(len(PdfReader(io.BytesIO(r.content)).pages), 1)

    def test_21_xls_to_pdf(self):
        if not pdf_engine._find_libreoffice():
            self.skipTest("LibreOffice not installed for generating legacy .xls fixture")
        xls_bytes = pdf_engine._run_libreoffice_convert(make_sample_xlsx(), ".xlsx", "xls")
        r = self.client.post("/api/xls-to-pdf", files={"file": ("legacy.xls", xls_bytes, "application/vnd.ms-excel")})
        self.assertEqual(r.status_code, 200)
        self.assertGreaterEqual(len(PdfReader(io.BytesIO(r.content)).pages), 1)

    def test_22_xlsx_to_pdf(self):
        r = self.client.post(
            "/api/xlsx-to-pdf",
            files={"file": ("modern.xlsx", make_sample_xlsx(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
        )
        self.assertEqual(r.status_code, 200)
        self.assertGreaterEqual(len(PdfReader(io.BytesIO(r.content)).pages), 1)

    def test_23_rtf_to_pdf(self):
        rtf = rb"{\rtf1\ansi\deff0 {\fonttbl {\f0 Arial;}} \f0\fs24 Transport4us LLC RTF test document.}"
        r = self.client.post("/api/rtf-to-pdf", files={"file": ("note.rtf", rtf, "application/rtf")})
        self.assertEqual(r.status_code, 200)
        self.assertGreaterEqual(len(PdfReader(io.BytesIO(r.content)).pages), 1)

    def test_24_txt_to_pdf(self):
        r = self.client.post("/api/txt-to-pdf", files={"file": ("readme.txt", b"Hello from T4US PDF!\nLine 2.", "text/plain")})
        self.assertEqual(r.status_code, 200)
        self.assertIn("Hello from T4US PDF", PdfReader(io.BytesIO(r.content)).pages[0].extract_text())

    def test_25_psd_to_pdf(self):
        psd_bytes = pdf_engine._encode_pil_to_psd_bytes(Image.new("RGB", (180, 120), (30, 64, 175)))
        r = self.client.post("/api/psd-to-pdf", files={"file": ("art.psd", psd_bytes, "image/vnd.adobe.photoshop")})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(PdfReader(io.BytesIO(r.content)).pages), 1)

    def test_26_word_to_pdf(self):
        r = self.client.post(
            "/api/word-to-pdf",
            files={"file": ("doc.docx", make_sample_docx(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
        self.assertEqual(r.status_code, 200)
        self.assertGreaterEqual(len(PdfReader(io.BytesIO(r.content)).pages), 1)

    def test_27_jpg_to_pdf(self):
        r = self.client.post("/api/jpg-to-pdf", files=[("files", ("a.jpg", make_sample_jpg(), "image/jpeg"))])
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(PdfReader(io.BytesIO(r.content)).pages), 1)

    def test_28_png_to_pdf(self):
        r = self.client.post("/api/png-to-pdf", files=[("files", ("a.png", make_sample_png(), "image/png"))])
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(PdfReader(io.BytesIO(r.content)).pages), 1)

    def test_29_ppt_to_pdf(self):
        if not pdf_engine._find_libreoffice():
            self.skipTest("LibreOffice not installed for legacy .ppt conversion")
        ppt_bytes = pdf_engine._run_libreoffice_convert(make_sample_pptx(), ".pptx", "ppt")
        r = self.client.post("/api/ppt-to-pdf", files={"file": ("deck.ppt", ppt_bytes, "application/vnd.ms-powerpoint")})
        self.assertEqual(r.status_code, 200)
        self.assertGreaterEqual(len(PdfReader(io.BytesIO(r.content)).pages), 1)

    def test_30_pptx_to_pdf(self):
        r = self.client.post(
            "/api/pptx-to-pdf",
            files={"file": ("deck.pptx", make_sample_pptx(), "application/vnd.openxmlformats-officedocument.presentationml.presentation")},
        )
        self.assertEqual(r.status_code, 200)
        self.assertGreaterEqual(len(PdfReader(io.BytesIO(r.content)).pages), 1)

    # ---- SECTION 4: ORGANIZE (4) ----
    def test_31_extract_pdf(self):
        r = self.client.post(
            "/api/extract-pdf",
            files={"file": ("doc.pdf", self.sample_pdf, "application/pdf")},
            data={"pages_spec": "1,3"},
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(PdfReader(io.BytesIO(r.content)).pages), 2)

    def test_32_rotate_pdf(self):
        r = self.client.post(
            "/api/rotate-pdf",
            files={"file": ("doc.pdf", self.single_pdf, "application/pdf")},
            data={"angle": "90"},
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(PdfReader(io.BytesIO(r.content)).pages[0].rotation, 90)

    def test_33_delete_pdf_pages(self):
        r = self.client.post(
            "/api/delete-pdf-pages",
            files={"file": ("doc.pdf", self.sample_pdf, "application/pdf")},
            data={"pages_spec": "2"},
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(PdfReader(io.BytesIO(r.content)).pages), 2)

    def test_34_add_pages_pdf(self):
        r = self.client.post(
            "/api/add-pages-pdf",
            files={"file": ("doc.pdf", self.sample_pdf, "application/pdf")},
            data={"position": "end", "blank_count": "2"},
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(PdfReader(io.BytesIO(r.content)).pages), 5)

    # ---- SECTION 5: SIGN (3) ----
    def test_35_sign_pdf(self):
        sig_b64 = "data:image/png;base64," + base64.b64encode(make_sample_png()).decode("ascii")
        r = self.client.post(
            "/api/sign-pdf",
            files={"file": ("doc.pdf", self.single_pdf, "application/pdf")},
            data={"signature_data_url": sig_b64, "date_text": "2026-12-09", "page_number": "1"},
        )
        self.assertEqual(r.status_code, 200)
        self.assertIn("2026-12-09", PdfReader(io.BytesIO(r.content)).pages[0].extract_text())

    def test_36_and_37_create_and_fill_fillable_pdf(self):
        fields = [
            {"name": "full_name", "label": "Full Name", "type": "text"},
            {"name": "agree", "label": "I Agree", "type": "checkbox"},
        ]
        cr = self.client.post(
            "/api/create-fillable-pdf",
            data={"title": "Transport4us Form", "subtitle": "Test", "fields_json": json.dumps(fields)},
        )
        self.assertEqual(cr.status_code, 200)
        fillable_pdf = cr.content

        # Inspect fields
        insp = self.client.post("/api/form-fields", files={"file": ("form.pdf", fillable_pdf, "application/pdf")})
        self.assertEqual(insp.status_code, 200)
        names = [f["name"] for f in insp.json()["fields"]]
        self.assertIn("full_name", names)
        self.assertIn("agree", names)

        # Fill out form
        fl = self.client.post(
            "/api/fill-out-pdf",
            files={"file": ("form.pdf", fillable_pdf, "application/pdf")},
            data={"values_json": json.dumps({"full_name": "Alex Rivera", "agree": True}), "flatten": "false"},
        )
        self.assertEqual(fl.status_code, 200)
        filled_fields = PdfReader(io.BytesIO(fl.content)).get_fields()
        self.assertEqual(filled_fields["full_name"]["/V"], "Alex Rivera")


if __name__ == "__main__":
    unittest.main(verbosity=2)
