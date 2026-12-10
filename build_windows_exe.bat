@echo off
title Build T4US_PDF.exe
echo ============================================
echo   Building T4US_PDF.exe for Windows...
echo ============================================
python -m venv .venv
call .venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt pyinstaller
pyinstaller --clean t4us_pdf.spec
echo.
if exist dist\T4US_PDF.exe (
    echo SUCCESS! Your executable is ready at: dist\T4US_PDF.exe
) else (
    echo Build failed. Check the messages above.
)
pause
