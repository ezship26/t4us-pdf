# T4US PDF

All-in-one offline PDF suite built for Transport4us LLC with all **37 tools** across 5 categories:

- **Edit & Read (11):** Edit PDF, Read PDF (with page viewer & bookmarks), Compress PDF, Compress PDF to 100KB, Merge PDF, Crop PDF, Highlight PDF, Annotate PDF, Unlock PDF, Split PDF, Flatten PDF.
- **Convert from PDF (7):** PDF to Word, PDF to PNG, PDF to JPG, PDF to Excel, PDF to PPT, PDF to PPTX, PDF to PSD.
- **Convert to PDF (12):** HEIC to PDF, Excel to PDF, XLS to PDF, XLSX to PDF, RTF to PDF, TXT to PDF, PSD to PDF, Word to PDF, JPG to PDF, PNG to PDF, PPT to PDF, PPTX to PDF.
- **Organize (4):** Extract PDF, Rotate PDF, Delete PDF Pages, Add Pages to PDF.
- **Sign (3):** Sign PDF (draw or type signature + date), Fill out PDF, Create fillable PDF.

## Install T4US PDF on Windows (install wizard)

1. Download **T4US_PDF_Setup.exe** from the latest GitHub Actions run (artifact `T4US_PDF-Setup`).
2. Double-click it and follow the wizard: choose the install folder and whether to create a desktop shortcut.
3. T4US PDF installs into Program Files (or your user folder if you choose that), adds a Start menu entry and an uninstaller under Apps & features, then opens in your browser at `http://127.0.0.1:8745`.

The app runs fully offline. Nothing is uploaded.

## Option 1: Build `T4US_PDF.exe` and the install wizard in the Cloud via GitHub Actions (No Python Required)

1. Create a new repository on GitHub and upload the contents of the `t4us_pdf/` folder (make sure `.github/workflows/build-exe.yml` is included).
2. Open the **Actions** tab in your GitHub repository → select **Build T4US_PDF Windows EXE** → click **Run workflow** (or it runs automatically on push).
3. When the job finishes (~2–3 minutes), scroll to **Artifacts** and download **`T4US_PDF-Windows-EXE`**, which contains your standalone `T4US_PDF.exe`.

## Option 2: Run or Build Locally on Windows

1. Extract `t4us_pdf.zip` and install **Python 3.10+** (check *"Add python.exe to PATH"*).
2. **Run immediately:** Double-click `run_t4us_pdf.bat` — T4US PDF opens at `http://127.0.0.1:8745`.
3. **Compile standalone `.exe`:** Double-click `build_windows_exe.bat` → creates `dist\T4US_PDF.exe`.

## Optional Note on Legacy `.doc` / `.ppt` Formats

34 of the 37 tools run 100% natively in Python with zero extra software (including `.docx`, `.xlsx`, `.xls`, `.pptx`, `.rtf`, `.txt`, `.heic`, `.psd`, `.jpg`, `.png`, and all PDF edit/organize/sign tools). For legacy binary `.ppt` → PDF, `.doc` → PDF, or legacy `.ppt` export from PDF, install free [LibreOffice](https://www.libreoffice.org/) on Windows (otherwise `PDF to PPT` automatically exports `.pptx`).
