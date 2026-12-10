"""
T4US PDF - Desktop Web Application Server
Runs a local FastAPI backend and launches the T4US PDF interface in the user's browser.
"""

from __future__ import annotations

import base64
import json
import os
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path
from typing import List, Optional

import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

import pdf_engine


def _resource_path(relative: str) -> Path:
    """Resolve static assets both in dev mode and inside a PyInstaller .exe bundle."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / relative


STATIC_DIR = _resource_path("static")

app = FastAPI(title="T4US PDF", version="1.0.0")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


def _file_response(data: bytes, filename: str, media_type: str = "application/pdf") -> Response:
    return Response(
        content=data,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/")
def serve_home():
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/api/health")
def health():
    return {"status": "ok", "app": "T4US PDF", "tools_count": 37}


# ===========================================================================
# SECTION 1: EDIT & READ
# ===========================================================================

@app.post("/api/edit-pdf")
async def api_edit_pdf(
    file: UploadFile = File(...),
    page_number: int = Form(1),
    text: str = Form("Edited with T4US PDF"),
    x: float = Form(72.0),
    y: float = Form(700.0),
    font_size: float = Form(14.0),
    color: str = Form("#111827"),
    whiteout: bool = Form(False),
    wx: float = Form(68.0),
    wy: float = Form(690.0),
    ww: float = Form(240.0),
    wh: float = Form(26.0),
):
    try:
        data = await file.read()
        box = (wx, wy, ww, wh) if whiteout else None
        out = pdf_engine.edit_pdf(data, page_number, text, x, y, font_size, color, box)
        return _file_response(out, "edited_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/read-pdf")
async def api_read_pdf(file: UploadFile = File(...)):
    try:
        data = await file.read()
        return JSONResponse(pdf_engine.read_pdf_info(data))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/render-page")
async def api_render_page(
    file: UploadFile = File(...),
    page_number: int = Form(1),
    dpi: int = Form(130),
):
    try:
        data = await file.read()
        png = pdf_engine.render_pdf_page_png(data, page_number=page_number, dpi=dpi)
        return Response(content=png, media_type="image/png")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/compress-pdf")
async def api_compress_pdf(
    file: UploadFile = File(...),
    level: str = Form("medium"),
):
    try:
        data = await file.read()
        out = pdf_engine.compress_pdf(data, level=level)
        return _file_response(out, "compressed_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/compress-pdf-100kb")
async def api_compress_pdf_100kb(
    file: UploadFile = File(...),
    target_kb: int = Form(100),
):
    try:
        data = await file.read()
        out = pdf_engine.compress_pdf_to_100kb(data, target_kb=target_kb)
        return _file_response(out, f"compressed_{target_kb}kb_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/merge-pdf")
async def api_merge_pdf(files: List[UploadFile] = File(...)):
    try:
        blobs = [await f.read() for f in files]
        out = pdf_engine.merge_pdfs(blobs)
        return _file_response(out, "merged_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/crop-pdf")
async def api_crop_pdf(
    file: UploadFile = File(...),
    left_pct: float = Form(10.0),
    top_pct: float = Form(10.0),
    right_pct: float = Form(10.0),
    bottom_pct: float = Form(10.0),
    pages_spec: str = Form(""),
):
    try:
        data = await file.read()
        out = pdf_engine.crop_pdf(data, left_pct, top_pct, right_pct, bottom_pct, pages_spec)
        return _file_response(out, "cropped_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/highlight-pdf")
async def api_highlight_pdf(
    file: UploadFile = File(...),
    search_text: str = Form(""),
    page_number: int = Form(1),
    color: str = Form("#FFF176"),
):
    try:
        data = await file.read()
        out = pdf_engine.highlight_pdf(data, search_text=search_text, page_number=page_number, color=color)
        return _file_response(out, "highlighted_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/annotate-pdf")
async def api_annotate_pdf(
    file: UploadFile = File(...),
    comment: str = Form("Reviewed with T4US PDF"),
    page_number: int = Form(1),
    x: float = Form(72.0),
    y: float = Form(700.0),
    author: str = Form("T4US PDF User"),
    style: str = Form("callout"),
):
    try:
        data = await file.read()
        out = pdf_engine.annotate_pdf(data, comment, page_number, x, y, author, style)
        return _file_response(out, "annotated_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/unlock-pdf")
async def api_unlock_pdf(
    file: UploadFile = File(...),
    password: str = Form(""),
):
    try:
        data = await file.read()
        out = pdf_engine.unlock_pdf(data, password=password)
        return _file_response(out, "unlocked_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/split-pdf")
async def api_split_pdf(
    file: UploadFile = File(...),
    mode: str = Form("all"),
    ranges: str = Form(""),
):
    try:
        data = await file.read()
        out = pdf_engine.split_pdf(data, mode=mode, ranges=ranges)
        return _file_response(out, "split_t4us.zip", media_type="application/zip")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/flatten-pdf")
async def api_flatten_pdf(
    file: UploadFile = File(...),
    dpi: int = Form(150),
):
    try:
        data = await file.read()
        out = pdf_engine.flatten_pdf(data, dpi=dpi)
        return _file_response(out, "flattened_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


# ===========================================================================
# SECTION 2: CONVERT FROM PDF
# ===========================================================================

@app.post("/api/pdf-to-word")
async def api_pdf_to_word(file: UploadFile = File(...)):
    try:
        out = pdf_engine.pdf_to_word(await file.read())
        return _file_response(
            out,
            "converted_t4us.docx",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/pdf-to-png")
async def api_pdf_to_png(file: UploadFile = File(...), dpi: int = Form(150)):
    try:
        out, fname, mtype = pdf_engine.pdf_to_png(await file.read(), dpi=dpi)
        return _file_response(out, fname, mtype)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/pdf-to-jpg")
async def api_pdf_to_jpg(
    file: UploadFile = File(...),
    dpi: int = Form(150),
    quality: int = Form(90),
):
    try:
        out, fname, mtype = pdf_engine.pdf_to_jpg(await file.read(), dpi=dpi, quality=quality)
        return _file_response(out, fname, mtype)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/pdf-to-excel")
async def api_pdf_to_excel(file: UploadFile = File(...)):
    try:
        out = pdf_engine.pdf_to_excel(await file.read())
        return _file_response(
            out,
            "converted_t4us.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/pdf-to-ppt")
async def api_pdf_to_ppt(file: UploadFile = File(...), dpi: int = Form(150)):
    try:
        out, fname, mtype = pdf_engine.pdf_to_ppt(await file.read(), dpi=dpi)
        return _file_response(out, fname, mtype)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/pdf-to-pptx")
async def api_pdf_to_pptx(file: UploadFile = File(...), dpi: int = Form(150)):
    try:
        out = pdf_engine.pdf_to_pptx(await file.read(), dpi=dpi)
        return _file_response(
            out,
            "converted_t4us.pptx",
            "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/pdf-to-psd")
async def api_pdf_to_psd(file: UploadFile = File(...), dpi: int = Form(150)):
    try:
        out, fname, mtype = pdf_engine.pdf_to_psd(await file.read(), dpi=dpi)
        return _file_response(out, fname, mtype)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


# ===========================================================================
# SECTION 3: CONVERT TO PDF
# ===========================================================================

@app.post("/api/heic-to-pdf")
async def api_heic_to_pdf(files: List[UploadFile] = File(...)):
    try:
        out = pdf_engine.heic_to_pdf([await f.read() for f in files])
        return _file_response(out, "heic_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/excel-to-pdf")
async def api_excel_to_pdf(file: UploadFile = File(...)):
    try:
        out = pdf_engine.excel_to_pdf(await file.read(), filename=file.filename or "sheet.xlsx")
        return _file_response(out, "excel_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/xls-to-pdf")
async def api_xls_to_pdf(file: UploadFile = File(...)):
    try:
        out = pdf_engine.xls_to_pdf(await file.read())
        return _file_response(out, "xls_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/xlsx-to-pdf")
async def api_xlsx_to_pdf(file: UploadFile = File(...)):
    try:
        out = pdf_engine.xlsx_to_pdf(await file.read())
        return _file_response(out, "xlsx_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/rtf-to-pdf")
async def api_rtf_to_pdf(file: UploadFile = File(...)):
    try:
        out = pdf_engine.rtf_to_pdf(await file.read())
        return _file_response(out, "rtf_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/txt-to-pdf")
async def api_txt_to_pdf(file: UploadFile = File(...)):
    try:
        out = pdf_engine.txt_to_pdf(await file.read(), title=file.filename)
        return _file_response(out, "txt_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/psd-to-pdf")
async def api_psd_to_pdf(file: UploadFile = File(...)):
    try:
        out = pdf_engine.psd_to_pdf(await file.read())
        return _file_response(out, "psd_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/word-to-pdf")
async def api_word_to_pdf(file: UploadFile = File(...)):
    try:
        out = pdf_engine.word_to_pdf(await file.read(), filename=file.filename or "doc.docx")
        return _file_response(out, "word_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/jpg-to-pdf")
async def api_jpg_to_pdf(files: List[UploadFile] = File(...)):
    try:
        out = pdf_engine.jpg_to_pdf([await f.read() for f in files])
        return _file_response(out, "jpg_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/png-to-pdf")
async def api_png_to_pdf(files: List[UploadFile] = File(...)):
    try:
        out = pdf_engine.png_to_pdf([await f.read() for f in files])
        return _file_response(out, "png_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/ppt-to-pdf")
async def api_ppt_to_pdf(file: UploadFile = File(...)):
    try:
        out = pdf_engine.ppt_to_pdf(await file.read())
        return _file_response(out, "ppt_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/pptx-to-pdf")
async def api_pptx_to_pdf(file: UploadFile = File(...)):
    try:
        out = pdf_engine.pptx_to_pdf(await file.read())
        return _file_response(out, "pptx_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


# ===========================================================================
# SECTION 4: ORGANIZE
# ===========================================================================

@app.post("/api/extract-pdf")
async def api_extract_pdf(file: UploadFile = File(...), pages_spec: str = Form("1")):
    try:
        out = pdf_engine.extract_pdf_pages(await file.read(), pages_spec=pages_spec)
        return _file_response(out, "extracted_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/rotate-pdf")
async def api_rotate_pdf(
    file: UploadFile = File(...),
    angle: int = Form(90),
    pages_spec: str = Form(""),
):
    try:
        out = pdf_engine.rotate_pdf(await file.read(), angle=angle, pages_spec=pages_spec)
        return _file_response(out, "rotated_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/delete-pdf-pages")
async def api_delete_pdf_pages(file: UploadFile = File(...), pages_spec: str = Form("1")):
    try:
        out = pdf_engine.delete_pdf_pages(await file.read(), pages_spec=pages_spec)
        return _file_response(out, "deleted_pages_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/add-pages-pdf")
async def api_add_pages_pdf(
    file: UploadFile = File(...),
    insert_file: Optional[UploadFile] = File(None),
    position: str = Form("end"),
    blank_count: int = Form(1),
):
    try:
        base_bytes = await file.read()
        ins_bytes = await insert_file.read() if insert_file and insert_file.filename else None
        out = pdf_engine.add_pages_to_pdf(base_bytes, ins_bytes, position=position, blank_count=blank_count)
        return _file_response(out, "added_pages_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


# ===========================================================================
# SECTION 5: SIGN
# ===========================================================================

@app.post("/api/sign-pdf")
async def api_sign_pdf(
    file: UploadFile = File(...),
    signature_data_url: str = Form(""),
    signer_name: str = Form(""),
    page_number: int = Form(1),
    x: float = Form(72.0),
    y: float = Form(100.0),
    date_text: str = Form(""),
):
    try:
        sig_bytes = None
        if signature_data_url and "," in signature_data_url:
            sig_bytes = base64.b64decode(signature_data_url.split(",", 1)[1])
        out = pdf_engine.sign_pdf(
            await file.read(),
            signature_image_bytes=sig_bytes,
            signer_name=signer_name,
            page_number=page_number,
            x=x,
            y=y,
            date_text=date_text,
        )
        return _file_response(out, "signed_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/form-fields")
async def api_form_fields(file: UploadFile = File(...)):
    try:
        fields = pdf_engine.inspect_form_fields(await file.read())
        return JSONResponse({"fields": fields})
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/fill-out-pdf")
async def api_fill_out_pdf(
    file: UploadFile = File(...),
    values_json: str = Form("{}"),
    flatten: bool = Form(False),
):
    try:
        values = json.loads(values_json)
        out = pdf_engine.fill_out_pdf(await file.read(), field_values=values, flatten=flatten)
        return _file_response(out, "filled_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/create-fillable-pdf")
async def api_create_fillable_pdf(
    title: str = Form("T4US PDF Fillable Form"),
    subtitle: str = Form("Transport4us LLC"),
    fields_json: str = Form("[]"),
):
    try:
        fields = json.loads(fields_json)
        out = pdf_engine.create_fillable_pdf(title=title, subtitle=subtitle, fields=fields)
        return _file_response(out, "fillable_form_t4us.pdf")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


def _find_free_port(preferred: int = 8745) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if s.connect_ex(("127.0.0.1", preferred)) != 0:
            return preferred
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    # The Windows exe is built windowed (console=False), so sys.stdout and
    # sys.stderr are None. Uvicorn's default logging config calls isatty() on
    # them and crashes, so give them a real sink first.
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")

    port = _find_free_port(8745)
    url = f"http://127.0.0.1:{port}"
    print(f"Starting T4US PDF at {url} ...")

    def _open_browser():
        time.sleep(1.2)
        webbrowser.open(url)

    threading.Thread(target=_open_browser, daemon=True).start()
    # log_config=None skips uvicorn's dictConfig, which is what hit the None stream.
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning", log_config=None)


if __name__ == "__main__":
    main()
