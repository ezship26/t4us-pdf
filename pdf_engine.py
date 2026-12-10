"""
T4US PDF - Core PDF Processing & Conversion Engine
Implements all 37 PDF tools across Edit & Read, Convert from PDF, Convert to PDF, Organize, and Sign.
"""

from __future__ import annotations

import io
import os
import shutil
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import openpyxl
import pdfplumber
import pypdf
import pypdfium2 as pdfium
from docx import Document as DocxDocument
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.util import Inches
from pypdf import PdfReader, PdfWriter
from pypdf.annotations import FreeText, Highlight, Text as TextAnnotation
from pypdf.generic import ArrayObject, FloatObject, NameObject
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

try:
    import pillow_heif

    pillow_heif.register_heif_opener()
    HEIF_AVAILABLE = True
except Exception:
    HEIF_AVAILABLE = False

try:
    import xlrd

    XLRD_AVAILABLE = True
except Exception:
    XLRD_AVAILABLE = False

try:
    from striprtf.striprtf import rtf_to_text

    STRIPRTF_AVAILABLE = True
except Exception:
    STRIPRTF_AVAILABLE = False


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def parse_page_selection(spec: str, total_pages: int) -> List[int]:
    """Parse 1-based page specification like '1,3-5,7' into sorted unique 0-based indices."""
    if not spec or not spec.strip():
        return list(range(total_pages))
    indices: List[int] = []
    seen = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            bounds = part.split("-", 1)
            start = max(1, int(bounds[0].strip()))
            end = min(total_pages, int(bounds[1].strip()))
            for p in range(start, end + 1):
                idx = p - 1
                if idx not in seen and 0 <= idx < total_pages:
                    seen.add(idx)
                    indices.append(idx)
        else:
            p = int(part)
            idx = p - 1
            if idx not in seen and 0 <= idx < total_pages:
                seen.add(idx)
                indices.append(idx)
    return indices


def _hex_to_rgb_floats(hex_color: str) -> Tuple[float, float, float]:
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return (1.0, 0.92, 0.23)
    return (
        int(h[0:2], 16) / 255.0,
        int(h[2:4], 16) / 255.0,
        int(h[4:6], 16) / 255.0,
    )


def _find_libreoffice() -> Optional[str]:
    for cmd in ("libreoffice", "soffice"):
        path = shutil.which(cmd)
        if path:
            return path
    return None


def _run_libreoffice_convert(input_bytes: bytes, input_ext: str, target_format: str) -> bytes:
    """Convert an Office/RTF document using LibreOffice headless with isolated profile."""
    lo_bin = _find_libreoffice()
    if not lo_bin:
        raise RuntimeError("LibreOffice is not installed on this system.")

    with tempfile.TemporaryDirectory(prefix="t4us_lo_") as tmpdir:
        profile_dir = os.path.join(tmpdir, "profile")
        in_path = os.path.join(tmpdir, f"input{input_ext}")
        out_dir = os.path.join(tmpdir, "out")
        os.makedirs(out_dir, exist_ok=True)
        with open(in_path, "wb") as f:
            f.write(input_bytes)

        env = {**os.environ, "HOME": tmpdir, "TMPDIR": tmpdir}
        cmd = [
            lo_bin,
            f"-env:UserInstallation=file://{profile_dir}",
            "--headless",
            "--convert-to",
            target_format,
            "--outdir",
            out_dir,
            in_path,
        ]
        proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=60)
        if proc.returncode != 0:
            raise RuntimeError(f"LibreOffice conversion failed: {proc.stderr or proc.stdout}")

        out_files = list(Path(out_dir).glob(f"*.{target_format}"))
        if not out_files:
            raise RuntimeError(f"LibreOffice did not produce a .{target_format} file.")
        data = out_files[0].read_bytes()
        if not data:
            raise RuntimeError("LibreOffice produced an empty output file.")
        return data


def _render_pdf_pages_to_pil(pdf_bytes: bytes, dpi: int = 150, pages: Optional[Sequence[int]] = None) -> List[Image.Image]:
    """Render PDF pages to PIL RGB images using pypdfium2."""
    doc = pdfium.PdfDocument(pdf_bytes)
    scale = dpi / 72.0
    total = len(doc)
    page_indices = list(range(total)) if pages is None else [p for p in pages if 0 <= p < total]
    images: List[Image.Image] = []
    for idx in page_indices:
        page = doc[idx]
        bitmap = page.render(scale=scale)
        img = bitmap.to_pil()
        if img.mode != "RGB":
            img = img.convert("RGB")
        images.append(img)
    doc.close()
    return images


def _pil_images_to_pdf_bytes(images: List[Image.Image], jpeg_quality: Optional[int] = None) -> bytes:
    """Assemble PIL images into a multi-page PDF."""
    if not images:
        raise ValueError("No images provided to convert to PDF.")
    rgb_images: List[Image.Image] = []
    for img in images:
        if img.mode in ("RGBA", "LA", "P"):
            bg = Image.new("RGB", img.size, (255, 255, 255))
            if img.mode == "P":
                img = img.convert("RGBA")
            bg.paste(img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None)
            rgb_images.append(bg)
        elif img.mode != "RGB":
            rgb_images.append(img.convert("RGB").copy())
        else:
            rgb_images.append(img.copy())

    buf = io.BytesIO()
    if jpeg_quality is not None:
        # Re-encode each image as JPEG and embed into ReportLab PDF for tight size control
        c = rl_canvas.Canvas(buf)
        for img in rgb_images:
            w_pt = img.width * 72.0 / 96.0
            h_pt = img.height * 72.0 / 96.0
            c.setPageSize((w_pt, h_pt))
            jbuf = io.BytesIO()
            img.save(jbuf, format="JPEG", quality=jpeg_quality, optimize=True)
            jbuf.seek(0)
            from reportlab.lib.utils import ImageReader

            c.drawImage(ImageReader(jbuf), 0, 0, width=w_pt, height=h_pt)
            c.showPage()
        c.save()
        return buf.getvalue()

    first, rest = rgb_images[0], rgb_images[1:]
    first.save(buf, format="PDF", resolution=150.0, save_all=True, append_images=rest)
    return buf.getvalue()


def _encode_pil_to_psd_bytes(img: Image.Image) -> bytes:
    """
    Encode a PIL Image into a standard Adobe Photoshop PSD v1 (8-bit RGB, uncompressed) binary file.
    Readable by Adobe Photoshop, GIMP, and Pillow.
    """
    rgb = img.convert("RGB")
    width, height = rgb.size
    r_band = rgb.getchannel("R").tobytes()
    g_band = rgb.getchannel("G").tobytes()
    b_band = rgb.getchannel("B").tobytes()

    out = io.BytesIO()
    # 1. File Header Section (26 bytes)
    out.write(b"8BPS")  # Signature
    out.write(struct.pack(">H", 1))  # Version 1 (PSD)
    out.write(b"\x00" * 6)  # Reserved
    out.write(struct.pack(">H", 3))  # Channels: 3 (RGB)
    out.write(struct.pack(">I", height))  # Height
    out.write(struct.pack(">I", width))  # Width
    out.write(struct.pack(">H", 8))  # Depth: 8 bits/channel
    out.write(struct.pack(">H", 3))  # Color Mode: 3 (RGB)

    # 2. Color Mode Data Section (4 bytes length = 0)
    out.write(struct.pack(">I", 0))
    # 3. Image Resources Section (4 bytes length = 0)
    out.write(struct.pack(">I", 0))
    # 4. Layer and Mask Information Section (4 bytes length = 0)
    out.write(struct.pack(">I", 0))
    # 5. Image Data Section: Compression = 0 (Raw), planar R, G, B
    out.write(struct.pack(">H", 0))
    out.write(r_band)
    out.write(g_band)
    out.write(b_band)
    return out.getvalue()


def _text_to_pdf_bytes(text: str, title: Optional[str] = None, font_size: int = 11) -> bytes:
    """Render plain text into a clean multi-page PDF via ReportLab."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=letter,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )
    styles = getSampleStyleSheet()
    body = styles["BodyText"]
    body.fontSize = font_size
    body.leading = font_size * 1.4
    story: List[Any] = []
    if title:
        story.append(Paragraph(title, styles["Heading2"]))
        story.append(Spacer(1, 10))
    for line in text.splitlines():
        safe = (
            line.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        if not safe.strip():
            story.append(Spacer(1, 8))
        else:
            story.append(Paragraph(safe, body))
    if not story:
        story.append(Paragraph("(Empty document)", body))
    doc.build(story)
    return buf.getvalue()


def _rows_to_pdf_bytes(sheets_data: List[Tuple[str, List[List[str]]]]) -> bytes:
    """Fallback pure-Python spreadsheet-to-PDF renderer using ReportLab tables."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=letter,
        leftMargin=0.5 * inch,
        rightMargin=0.5 * inch,
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch,
    )
    styles = getSampleStyleSheet()
    story: List[Any] = []
    for sheet_name, rows in sheets_data:
        story.append(Paragraph(sheet_name, styles["Heading2"]))
        story.append(Spacer(1, 6))
        if rows:
            max_cols = max(len(r) for r in rows)
            norm_rows = [[str(c) if c is not None else "" for c in r] + [""] * (max_cols - len(r)) for r in rows]
            table = Table(norm_rows, repeatRows=1)
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E40AF")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ]
                )
            )
            story.append(table)
        else:
            story.append(Paragraph("(Empty sheet)", styles["BodyText"]))
        story.append(Spacer(1, 14))
    if not story:
        story.append(Paragraph("(Empty workbook)", styles["BodyText"]))
    doc.build(story)
    return buf.getvalue()


# ===========================================================================
# SECTION 1: EDIT & READ (11 tools)
# ===========================================================================

def edit_pdf(
    pdf_bytes: bytes,
    page_number: int = 1,
    text: str = "",
    x: float = 72.0,
    y: float = 700.0,
    font_size: float = 14.0,
    color: str = "#111827",
    whiteout_box: Optional[Tuple[float, float, float, float]] = None,
) -> bytes:
    """1. Edit PDF: overlay new text (and optional whiteout rectangle) onto a PDF page."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    writer = PdfWriter()
    writer.append(reader)
    total = len(writer.pages)
    target_idx = max(0, min(total - 1, page_number - 1))

    page = writer.pages[target_idx]
    w = float(page.mediabox.width)
    h = float(page.mediabox.height)
    overlay_buf = io.BytesIO()
    c = rl_canvas.Canvas(overlay_buf, pagesize=(w, h))
    if whiteout_box:
        wx, wy, ww, wh = whiteout_box
        c.setFillColorRGB(1, 1, 1)
        c.rect(wx, wy, ww, wh, fill=1, stroke=0)
    r, g, b = _hex_to_rgb_floats(color)
    c.setFillColorRGB(r, g, b)
    c.setFont("Helvetica", font_size)
    for i, line in enumerate(text.splitlines()):
        c.drawString(x, y - i * (font_size * 1.3), line)
    c.save()
    overlay_reader = PdfReader(io.BytesIO(overlay_buf.getvalue()))
    page.merge_page(overlay_reader.pages[0])

    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def read_pdf_info(pdf_bytes: bytes) -> Dict[str, Any]:
    """2. Read PDF: return page count, metadata, outline/bookmarks, and extracted text per page."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    pages_text: List[str] = []
    for page in reader.pages:
        pages_text.append(page.extract_text() or "")
    meta = {}
    if reader.metadata:
        for k, v in reader.metadata.items():
            meta[str(k).lstrip("/")] = str(v)
    return {
        "page_count": len(reader.pages),
        "metadata": meta,
        "pages_text": pages_text,
    }


def render_pdf_page_png(pdf_bytes: bytes, page_number: int = 1, dpi: int = 130) -> bytes:
    """Render a single 1-based page to PNG bytes for the interactive Read PDF viewer."""
    imgs = _render_pdf_pages_to_pil(pdf_bytes, dpi=dpi, pages=[max(0, page_number - 1)])
    buf = io.BytesIO()
    imgs[0].save(buf, format="PNG")
    return buf.getvalue()


def compress_pdf(pdf_bytes: bytes, level: str = "medium") -> bytes:
    """3. Compress PDF: reduce PDF file size with selectable compression level (low/medium/high)."""
    level = level.lower().strip()
    if level == "low":
        reader = PdfReader(io.BytesIO(pdf_bytes))
        writer = PdfWriter()
        writer.append(reader)
        for page in writer.pages:
            page.compress_content_streams()
        out = io.BytesIO()
        writer.write(out)
        return out.getvalue()

    dpi = 120 if level == "medium" else 85
    quality = 72 if level == "medium" else 48
    imgs = _render_pdf_pages_to_pil(pdf_bytes, dpi=dpi)
    rebuilt = _pil_images_to_pdf_bytes(imgs, jpeg_quality=quality)
    return rebuilt if len(rebuilt) < len(pdf_bytes) else pdf_bytes


def compress_pdf_to_100kb(pdf_bytes: bytes, target_kb: int = 100) -> bytes:
    """4. Compress PDF to 100KB: adaptively compress PDF until size <= target_kb (default 100KB)."""
    target_bytes = target_kb * 1024
    # Try lossless stream compression first
    lossless = compress_pdf(pdf_bytes, level="low")
    if len(lossless) <= target_bytes:
        return lossless

    best = lossless
    for dpi in (110, 90, 72, 60, 48, 36):
        imgs = _render_pdf_pages_to_pil(pdf_bytes, dpi=dpi)
        for quality in (65, 50, 38, 28, 20, 14):
            candidate = _pil_images_to_pdf_bytes(imgs, jpeg_quality=quality)
            if len(candidate) < len(best):
                best = candidate
            if len(candidate) <= target_bytes:
                return candidate
    return best


def merge_pdfs(pdf_list: List[bytes]) -> bytes:
    """5. Merge PDF: combine multiple PDF documents into one."""
    if len(pdf_list) < 2:
        raise ValueError("Please provide at least two PDF files to merge.")
    writer = PdfWriter()
    for data in pdf_list:
        reader = PdfReader(io.BytesIO(data))
        for page in reader.pages:
            writer.add_page(page)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def crop_pdf(
    pdf_bytes: bytes,
    left_pct: float = 10.0,
    top_pct: float = 10.0,
    right_pct: float = 10.0,
    bottom_pct: float = 10.0,
    pages_spec: str = "",
) -> bytes:
    """6. Crop PDF: crop selected pages by margin percentages (0-45% per edge)."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    writer = PdfWriter()
    selected = set(parse_page_selection(pages_spec, len(reader.pages)))

    for idx, page in enumerate(reader.pages):
        if idx in selected:
            llx = float(page.mediabox.left)
            lly = float(page.mediabox.bottom)
            urx = float(page.mediabox.right)
            ury = float(page.mediabox.top)
            w = urx - llx
            h = ury - lly
            new_llx = llx + w * (max(0.0, min(45.0, left_pct)) / 100.0)
            new_urx = urx - w * (max(0.0, min(45.0, right_pct)) / 100.0)
            new_lly = lly + h * (max(0.0, min(45.0, bottom_pct)) / 100.0)
            new_ury = ury - h * (max(0.0, min(45.0, top_pct)) / 100.0)
            page.cropbox.lower_left = (new_llx, new_lly)
            page.cropbox.upper_right = (new_urx, new_ury)
            page.mediabox.lower_left = (new_llx, new_lly)
            page.mediabox.upper_right = (new_urx, new_ury)
        writer.add_page(page)

    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def highlight_pdf(
    pdf_bytes: bytes,
    search_text: str = "",
    page_number: int = 1,
    rect: Optional[Tuple[float, float, float, float]] = None,
    color: str = "#FFF176",
) -> bytes:
    """7. Highlight PDF: add real PDF highlight annotations matching text or a custom box."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    writer = PdfWriter()
    writer.append(reader)

    rgb = _hex_to_rgb_floats(color)
    hex_str = "#{:02X}{:02X}{:02X}".format(int(rgb[0] * 255), int(rgb[1] * 255), int(rgb[2] * 255))

    boxes_by_page: Dict[int, List[Tuple[float, float, float, float]]] = {}
    if search_text.strip():
        needle = search_text.strip().lower()
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as plum:
            for p_idx, p in enumerate(plum.pages):
                page_h = float(p.height)
                words = p.extract_words() or []
                for w in words:
                    if needle in w["text"].lower():
                        x0 = float(w["x0"])
                        x1 = float(w["x1"])
                        y1 = page_h - float(w["top"])
                        y0 = page_h - float(w["bottom"])
                        boxes_by_page.setdefault(p_idx, []).append((x0, y0, x1, y1))

    if not boxes_by_page:
        target_idx = max(0, min(len(writer.pages) - 1, page_number - 1))
        box = rect if rect else (72.0, 680.0, 320.0, 705.0)
        boxes_by_page[target_idx] = [box]

    for p_idx, boxes in boxes_by_page.items():
        for x0, y0, x1, y1 in boxes:
            quad = ArrayObject(
                [
                    FloatObject(x0), FloatObject(y1),
                    FloatObject(x1), FloatObject(y1),
                    FloatObject(x0), FloatObject(y0),
                    FloatObject(x1), FloatObject(y0),
                ]
            )
            hl = Highlight(rect=(x0, y0, x1, y1), quad_points=quad, highlight_color=hex_str)
            writer.add_annotation(page_number=p_idx, annotation=hl)

    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def annotate_pdf(
    pdf_bytes: bytes,
    comment: str,
    page_number: int = 1,
    x: float = 72.0,
    y: float = 700.0,
    author: str = "T4US PDF User",
    style: str = "callout",
) -> bytes:
    """8. Annotate PDF: add customizable sticky-note or free-text callout annotations."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    writer = PdfWriter()
    writer.append(reader)
    target_idx = max(0, min(len(writer.pages) - 1, page_number - 1))

    if style == "note":
        annot = TextAnnotation(
            text=f"{author}: {comment}",
            rect=(x, y, x + 24, y + 24),
            open=True,
        )
    else:
        annot = FreeText(
            text=f"{author}: {comment}",
            rect=(x, y - 40, x + 240, y + 10),
            font="Helvetica",
            bold=False,
            font_size="11pt",
            font_color="1E293B",
            border_color="2563EB",
            background_color="EFF6FF",
        )
    writer.add_annotation(page_number=target_idx, annotation=annot)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def unlock_pdf(pdf_bytes: bytes, password: str = "") -> bytes:
    """9. Unlock PDF: remove password encryption from a PDF file."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    if reader.is_encrypted:
        res = reader.decrypt(password)
        if res == 0:
            raise ValueError("Incorrect password — unable to unlock PDF.")
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def split_pdf(pdf_bytes: bytes, mode: str = "all", ranges: str = "") -> bytes:
    """10. Split PDF: separate PDF pages into multiple PDF files returned as a ZIP archive."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    total = len(reader.pages)
    groups: List[Tuple[str, List[int]]] = []

    if mode == "ranges" and ranges.strip():
        for i, chunk in enumerate(ranges.split(";"), start=1):
            idxs = parse_page_selection(chunk, total)
            if idxs:
                groups.append((f"part_{i}.pdf", idxs))
    if not groups:
        for idx in range(total):
            groups.append((f"page_{idx + 1}.pdf", [idx]))

    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, "w", zipfile.ZIP_DEFLATED) as zf:
        for fname, idxs in groups:
            writer = PdfWriter()
            for idx in idxs:
                writer.add_page(reader.pages[idx])
            pbuf = io.BytesIO()
            writer.write(pbuf)
            zf.writestr(fname, pbuf.getvalue())
    return zbuf.getvalue()


def flatten_pdf(pdf_bytes: bytes, dpi: int = 150) -> bytes:
    """11. Flatten PDF: bake all annotations, form fields, and layers into static page content."""
    imgs = _render_pdf_pages_to_pil(pdf_bytes, dpi=dpi)
    return _pil_images_to_pdf_bytes(imgs)


# ===========================================================================
# SECTION 2: CONVERT FROM PDF (7 tools)
# ===========================================================================

def pdf_to_word(pdf_bytes: bytes) -> bytes:
    """12. PDF to Word: convert PDF text and tables into a Microsoft Word (.docx) document."""
    doc = DocxDocument()
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for i, page in enumerate(pdf.pages):
            if i > 0:
                doc.add_page_break()
            text = page.extract_text() or ""
            for para in text.splitlines():
                if para.strip():
                    doc.add_paragraph(para.strip())
            tables = page.extract_tables() or []
            for tbl in tables:
                if not tbl:
                    continue
                cols = max(len(r) for r in tbl)
                word_tbl = doc.add_table(rows=len(tbl), cols=cols)
                word_tbl.style = "Table Grid"
                for r_i, row in enumerate(tbl):
                    for c_i, cell in enumerate(row):
                        word_tbl.cell(r_i, c_i).text = (cell or "").strip()
    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()


def pdf_to_png(pdf_bytes: bytes, dpi: int = 150) -> Tuple[bytes, str, str]:
    """13. PDF to PNG: convert PDF pages to PNG image(s). Returns (bytes, filename, media_type)."""
    imgs = _render_pdf_pages_to_pil(pdf_bytes, dpi=dpi)
    if len(imgs) == 1:
        buf = io.BytesIO()
        imgs[0].save(buf, format="PNG")
        return buf.getvalue(), "page_1.png", "image/png"
    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, "w", zipfile.ZIP_DEFLATED) as zf:
        for i, img in enumerate(imgs, start=1):
            ibuf = io.BytesIO()
            img.save(ibuf, format="PNG")
            zf.writestr(f"page_{i}.png", ibuf.getvalue())
    return zbuf.getvalue(), "pdf_pages_png.zip", "application/zip"


def pdf_to_jpg(pdf_bytes: bytes, dpi: int = 150, quality: int = 90) -> Tuple[bytes, str, str]:
    """14. PDF to JPG: convert PDF pages to high-quality JPG image(s)."""
    imgs = _render_pdf_pages_to_pil(pdf_bytes, dpi=dpi)
    if len(imgs) == 1:
        buf = io.BytesIO()
        imgs[0].save(buf, format="JPEG", quality=quality)
        return buf.getvalue(), "page_1.jpg", "image/jpeg"
    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, "w", zipfile.ZIP_DEFLATED) as zf:
        for i, img in enumerate(imgs, start=1):
            ibuf = io.BytesIO()
            img.save(ibuf, format="JPEG", quality=quality)
            zf.writestr(f"page_{i}.jpg", ibuf.getvalue())
    return zbuf.getvalue(), "pdf_pages_jpg.zip", "application/zip"


def pdf_to_excel(pdf_bytes: bytes) -> bytes:
    """15. PDF to Excel: extract PDF tables/lines into an Excel (.xlsx) workbook."""
    wb = openpyxl.Workbook()
    first = True
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for idx, page in enumerate(pdf.pages, start=1):
            ws = wb.active if first else wb.create_sheet(title=f"Page_{idx}")
            ws.title = f"Page_{idx}"
            first = False
            tables = page.extract_tables() or []
            row_cursor = 1
            if tables:
                for tbl in tables:
                    for row in tbl:
                        for c_i, val in enumerate(row, start=1):
                            ws.cell(row=row_cursor, column=c_i, value=(val or "").strip())
                        row_cursor += 1
                    row_cursor += 1
            else:
                text = page.extract_text() or ""
                for line in text.splitlines():
                    ws.cell(row=row_cursor, column=1, value=line)
                    row_cursor += 1
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def pdf_to_pptx(pdf_bytes: bytes, dpi: int = 150) -> bytes:
    """17. PDF to PPTX: convert each PDF page into a crisp PowerPoint (.pptx) slide."""
    imgs = _render_pdf_pages_to_pil(pdf_bytes, dpi=dpi)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    for img in imgs:
        slide = prs.slides.add_slide(blank_layout)
        ibuf = io.BytesIO()
        img.save(ibuf, format="PNG")
        ibuf.seek(0)
        # Fit image preserving aspect ratio inside 13.333 x 7.5 in
        slide_w, slide_h = 13.333, 7.5
        aspect = img.width / max(1, img.height)
        if aspect > slide_w / slide_h:
            w = slide_w
            h = w / aspect
        else:
            h = slide_h
            w = h * aspect
        left = (slide_w - w) / 2.0
        top = (slide_h - h) / 2.0
        slide.shapes.add_picture(ibuf, Inches(left), Inches(top), width=Inches(w), height=Inches(h))

    out = io.BytesIO()
    prs.save(out)
    return out.getvalue()


def pdf_to_ppt(pdf_bytes: bytes, dpi: int = 150) -> Tuple[bytes, str, str]:
    """16. PDF to PPT: convert PDF to legacy .ppt via LibreOffice (or .pptx if LibreOffice absent)."""
    pptx_data = pdf_to_pptx(pdf_bytes, dpi=dpi)
    if _find_libreoffice():
        ppt_data = _run_libreoffice_convert(pptx_data, ".pptx", "ppt")
        return ppt_data, "converted.ppt", "application/vnd.ms-powerpoint"
    return (
        pptx_data,
        "converted.pptx",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    )


def pdf_to_psd(pdf_bytes: bytes, dpi: int = 150) -> Tuple[bytes, str, str]:
    """18. PDF to PSD: convert PDF pages into Adobe Photoshop (.psd) files."""
    imgs = _render_pdf_pages_to_pil(pdf_bytes, dpi=dpi)
    if len(imgs) == 1:
        return _encode_pil_to_psd_bytes(imgs[0]), "page_1.psd", "image/vnd.adobe.photoshop"
    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, "w", zipfile.ZIP_DEFLATED) as zf:
        for i, img in enumerate(imgs, start=1):
            zf.writestr(f"page_{i}.psd", _encode_pil_to_psd_bytes(img))
    return zbuf.getvalue(), "pdf_pages_psd.zip", "application/zip"


# ===========================================================================
# SECTION 3: CONVERT TO PDF (12 tools)
# ===========================================================================

def heic_to_pdf(image_bytes_list: List[bytes]) -> bytes:
    """19. HEIC to PDF: convert HEIC/HEIF images to PDF."""
    imgs = [Image.open(io.BytesIO(b)) for b in image_bytes_list]
    return _pil_images_to_pdf_bytes(imgs)


def xlsx_to_pdf(xlsx_bytes: bytes) -> bytes:
    """22. XLSX to PDF: convert .xlsx workbook to PDF."""
    if _find_libreoffice():
        try:
            return _run_libreoffice_convert(xlsx_bytes, ".xlsx", "pdf")
        except Exception:
            pass
    wb = openpyxl.load_workbook(io.BytesIO(xlsx_bytes), data_only=True)
    sheets_data = []
    for name in wb.sheetnames:
        ws = wb[name]
        rows = [[cell for cell in row] for row in ws.iter_rows(values_only=True)]
        sheets_data.append((name, rows))
    return _rows_to_pdf_bytes(sheets_data)


def xls_to_pdf(xls_bytes: bytes) -> bytes:
    """21. XLS to PDF: convert legacy .xls spreadsheet to PDF."""
    if _find_libreoffice():
        try:
            return _run_libreoffice_convert(xls_bytes, ".xls", "pdf")
        except Exception:
            pass
    if XLRD_AVAILABLE:
        book = xlrd.open_workbook(file_contents=xls_bytes)
        sheets_data = []
        for sheet in book.sheets():
            rows = [[sheet.cell_value(r, c) for c in range(sheet.ncols)] for r in range(sheet.nrows)]
            sheets_data.append((sheet.name, rows))
        return _rows_to_pdf_bytes(sheets_data)
    raise RuntimeError("Neither LibreOffice nor xlrd is available to convert .xls files.")


def excel_to_pdf(excel_bytes: bytes, filename: str = "workbook.xlsx") -> bytes:
    """20. Excel to PDF: convert .xls or .xlsx spreadsheet to PDF."""
    if filename.lower().endswith(".xls"):
        return xls_to_pdf(excel_bytes)
    return xlsx_to_pdf(excel_bytes)


def rtf_to_pdf(rtf_bytes: bytes) -> bytes:
    """23. RTF to PDF: convert RTF document to PDF."""
    if _find_libreoffice():
        try:
            return _run_libreoffice_convert(rtf_bytes, ".rtf", "pdf")
        except Exception:
            pass
    raw = rtf_bytes.decode("utf-8", errors="replace")
    plain = rtf_to_text(raw) if STRIPRTF_AVAILABLE else raw
    return _text_to_pdf_bytes(plain)


def txt_to_pdf(txt_bytes: bytes, title: Optional[str] = None) -> bytes:
    """24. TXT to PDF: convert plain text file to PDF."""
    text = txt_bytes.decode("utf-8", errors="replace")
    return _text_to_pdf_bytes(text, title=title)


def psd_to_pdf(psd_bytes: bytes) -> bytes:
    """25. PSD to PDF: convert Adobe Photoshop .psd file to PDF."""
    img = Image.open(io.BytesIO(psd_bytes))
    img.load()
    flat = Image.frombytes("RGB", img.size, img.convert("RGB").tobytes())
    return _pil_images_to_pdf_bytes([flat])


def word_to_pdf(word_bytes: bytes, filename: str = "document.docx") -> bytes:
    """26. Word to PDF: convert .docx or .doc to PDF."""
    ext = ".doc" if filename.lower().endswith(".doc") else ".docx"
    if _find_libreoffice():
        try:
            return _run_libreoffice_convert(word_bytes, ext, "pdf")
        except Exception:
            pass
    if ext == ".docx":
        doc = DocxDocument(io.BytesIO(word_bytes))
        text = "\n".join(p.text for p in doc.paragraphs)
        return _text_to_pdf_bytes(text)
    raise RuntimeError("LibreOffice is required to convert legacy .doc files.")


def jpg_to_pdf(image_bytes_list: List[bytes]) -> bytes:
    """27. JPG to PDF: convert one or more JPG images into a PDF."""
    imgs = [Image.open(io.BytesIO(b)) for b in image_bytes_list]
    return _pil_images_to_pdf_bytes(imgs)


def png_to_pdf(image_bytes_list: List[bytes]) -> bytes:
    """28. PNG to PDF: convert one or more PNG images into a PDF."""
    imgs = [Image.open(io.BytesIO(b)) for b in image_bytes_list]
    return _pil_images_to_pdf_bytes(imgs)


def ppt_to_pdf(ppt_bytes: bytes) -> bytes:
    """29. PPT to PDF: convert legacy .ppt presentation to PDF."""
    return _run_libreoffice_convert(ppt_bytes, ".ppt", "pdf")


def pptx_to_pdf(pptx_bytes: bytes) -> bytes:
    """30. PPTX to PDF: convert .pptx presentation to PDF."""
    if _find_libreoffice():
        try:
            return _run_libreoffice_convert(pptx_bytes, ".pptx", "pdf")
        except Exception:
            pass
    prs = Presentation(io.BytesIO(pptx_bytes))
    chunks: List[str] = []
    for idx, slide in enumerate(prs.slides, start=1):
        lines = [f"Slide {idx}"]
        for shape in slide.shapes:
            if shape.has_text_frame and shape.text.strip():
                lines.append(shape.text.strip())
        chunks.append("\n".join(lines))
    return _text_to_pdf_bytes("\n\n".join(chunks))


# ===========================================================================
# SECTION 4: ORGANIZE (4 tools)
# ===========================================================================

def extract_pdf_pages(pdf_bytes: bytes, pages_spec: str) -> bytes:
    """31. Extract PDF: extract selected pages into a new PDF."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    indices = parse_page_selection(pages_spec, len(reader.pages))
    if not indices:
        raise ValueError("No valid pages matched the selection.")
    writer = PdfWriter()
    for idx in indices:
        writer.add_page(reader.pages[idx])
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def rotate_pdf(pdf_bytes: bytes, angle: int = 90, pages_spec: str = "") -> bytes:
    """32. Rotate PDF: rotate all or selected pages by 90, 180, or 270 degrees clockwise."""
    if angle % 90 != 0:
        raise ValueError("Rotation angle must be a multiple of 90 degrees.")
    reader = PdfReader(io.BytesIO(pdf_bytes))
    selected = set(parse_page_selection(pages_spec, len(reader.pages)))
    writer = PdfWriter()
    for idx, page in enumerate(reader.pages):
        if idx in selected:
            page.rotate(angle)
        writer.add_page(page)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def delete_pdf_pages(pdf_bytes: bytes, pages_spec: str) -> bytes:
    """33. Delete PDF Pages: remove specified pages from a PDF."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    to_delete = set(parse_page_selection(pages_spec, len(reader.pages)))
    remaining = [i for i in range(len(reader.pages)) if i not in to_delete]
    if not remaining:
        raise ValueError("Cannot delete every page in the PDF.")
    writer = PdfWriter()
    for idx in remaining:
        writer.add_page(reader.pages[idx])
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def add_pages_to_pdf(
    base_pdf_bytes: bytes,
    insert_pdf_bytes: Optional[bytes] = None,
    position: str = "end",
    blank_count: int = 1,
) -> bytes:
    """34. Add Pages to PDF: insert pages from another PDF or blank pages at start/end/after page N."""
    base_reader = PdfReader(io.BytesIO(base_pdf_bytes))
    base_pages = list(base_reader.pages)

    if insert_pdf_bytes:
        ins_reader = PdfReader(io.BytesIO(insert_pdf_bytes))
        new_pages = list(ins_reader.pages)
    else:
        # Generate blank pages matching first page dimensions
        w = float(base_pages[0].mediabox.width) if base_pages else letter[0]
        h = float(base_pages[0].mediabox.height) if base_pages else letter[1]
        tmp_writer = PdfWriter()
        for _ in range(max(1, blank_count)):
            tmp_writer.add_blank_page(width=w, height=h)
        buf = io.BytesIO()
        tmp_writer.write(buf)
        new_pages = list(PdfReader(io.BytesIO(buf.getvalue())).pages)

    pos_str = str(position).strip().lower()
    if pos_str == "start":
        combined = new_pages + base_pages
    elif pos_str == "end" or not pos_str:
        combined = base_pages + new_pages
    else:
        idx = max(0, min(len(base_pages), int(pos_str)))
        combined = base_pages[:idx] + new_pages + base_pages[idx:]

    writer = PdfWriter()
    for p in combined:
        writer.add_page(p)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


# ===========================================================================
# SECTION 5: SIGN (3 tools)
# ===========================================================================

def sign_pdf(
    pdf_bytes: bytes,
    signature_image_bytes: Optional[bytes] = None,
    signer_name: str = "",
    page_number: int = 1,
    x: float = 72.0,
    y: float = 100.0,
    width: float = 180.0,
    height: float = 60.0,
    date_text: str = "",
) -> bytes:
    """35. Sign PDF: stamp a drawn/uploaded signature image or styled typed signature onto a page."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    writer = PdfWriter()
    writer.append(reader)
    target_idx = max(0, min(len(writer.pages) - 1, page_number - 1))

    page = writer.pages[target_idx]
    w = float(page.mediabox.width)
    h = float(page.mediabox.height)
    overlay_buf = io.BytesIO()
    c = rl_canvas.Canvas(overlay_buf, pagesize=(w, h))
    if signature_image_bytes:
        from reportlab.lib.utils import ImageReader

        sig_img = Image.open(io.BytesIO(signature_image_bytes)).convert("RGBA")
        ibuf = io.BytesIO()
        sig_img.save(ibuf, format="PNG")
        ibuf.seek(0)
        c.drawImage(ImageReader(ibuf), x, y, width=width, height=height, mask="auto")
    else:
        c.setFillColorRGB(0.07, 0.17, 0.45)
        c.setFont("Times-Italic", 24)
        c.drawString(x, y + 18, signer_name or "Signed")
        c.setStrokeColorRGB(0.07, 0.17, 0.45)
        c.setLineWidth(1.0)
        c.line(x, y + 10, x + width, y + 10)
    if date_text:
        c.setFillColorRGB(0.25, 0.25, 0.25)
        c.setFont("Helvetica", 9)
        c.drawString(x, y - 4, f"Signed: {date_text}")
    c.save()
    overlay_reader = PdfReader(io.BytesIO(overlay_buf.getvalue()))
    page.merge_page(overlay_reader.pages[0])

    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def inspect_form_fields(pdf_bytes: bytes) -> List[Dict[str, Any]]:
    """Inspect interactive AcroForm fields in a PDF for Fill out PDF."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    fields = reader.get_fields() or {}
    result: List[Dict[str, Any]] = []
    for name, info in fields.items():
        ft = str(info.get("/FT", "/Tx"))
        val = info.get("/V", "")
        result.append(
            {
                "name": str(name),
                "type": "checkbox" if ft == "/Btn" else "text",
                "value": str(val) if val is not None else "",
            }
        )
    return result


def fill_out_pdf(pdf_bytes: bytes, field_values: Dict[str, Any], flatten: bool = False) -> bytes:
    """36. Fill out PDF: populate interactive AcroForm fields (text & checkboxes)."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    writer = PdfWriter()
    writer.append(reader)

    normalized: Dict[str, Any] = {}
    fields_meta = reader.get_fields() or {}
    for k, v in field_values.items():
        ft = str(fields_meta.get(k, {}).get("/FT", "/Tx"))
        if ft == "/Btn":
            checked = str(v).lower() in ("true", "1", "yes", "on", "/yes")
            normalized[k] = "/Yes" if checked else "/Off"
        else:
            normalized[k] = str(v)

    for page in writer.pages:
        writer.update_page_form_field_values(page, normalized, auto_regenerate=False)

    out = io.BytesIO()
    writer.write(out)
    result = out.getvalue()
    return flatten_pdf(result) if flatten else result


def create_fillable_pdf(
    title: str,
    subtitle: str,
    fields: List[Dict[str, Any]],
) -> bytes:
    """
    37. Create fillable PDF: generate a customized interactive AcroForm PDF from field definitions.
    Each field dict: {"name": str, "label": str, "type": "text"|"checkbox"|"multiline"|"date"}
    """
    buf = io.BytesIO()
    c = rl_canvas.Canvas(buf, pagesize=letter)
    w, h = letter
    form = c.acroForm

    # Header bar
    c.setFillColorRGB(0.145, 0.388, 0.922)
    c.rect(0, h - 78, w, 78, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, h - 44, title or "Fillable PDF Form")
    if subtitle:
        c.setFont("Helvetica", 10.5)
        c.drawString(50, h - 64, subtitle)

    y = h - 115
    for idx, f in enumerate(fields):
        fname = (f.get("name") or f"field_{idx + 1}").strip().replace(" ", "_")
        flabel = (f.get("label") or fname).strip()
        ftype = (f.get("type") or "text").lower()

        if y < 90:
            c.showPage()
            y = h - 70

        c.setFillColorRGB(0.1, 0.15, 0.25)
        c.setFont("Helvetica-Bold", 11)

        if ftype == "checkbox":
            form.checkbox(
                name=fname,
                tooltip=flabel,
                x=50,
                y=y - 4,
                size=16,
                buttonStyle="check",
                borderColor=colors.HexColor("#2563EB"),
                fillColor=colors.HexColor("#EFF6FF"),
                textColor=colors.HexColor("#1E3A8A"),
                checked=False,
            )
            c.drawString(74, y, flabel)
            y -= 34
        elif ftype == "multiline":
            c.drawString(50, y, flabel)
            form.textfield(
                name=fname,
                tooltip=flabel,
                x=50,
                y=y - 72,
                width=w - 100,
                height=64,
                borderWidth=1,
                borderColor=colors.HexColor("#94A3B8"),
                fillColor=colors.HexColor("#F8FAFC"),
                textColor=colors.HexColor("#0F172A"),
                fontSize=10,
                fieldFlags="multiline",
            )
            y -= 94
        else:
            c.drawString(50, y, flabel)
            form.textfield(
                name=fname,
                tooltip=flabel,
                x=50,
                y=y - 30,
                width=w - 100,
                height=24,
                borderWidth=1,
                borderColor=colors.HexColor("#94A3B8"),
                fillColor=colors.HexColor("#F8FAFC"),
                textColor=colors.HexColor("#0F172A"),
                fontSize=11,
            )
            y -= 52

    c.save()
    return buf.getvalue()
