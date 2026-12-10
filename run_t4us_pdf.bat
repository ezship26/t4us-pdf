@echo off
title T4US PDF
if not exist .venv (
    echo Setting up T4US PDF for first run...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call .venv\Scripts\activate.bat
)
python app.py
pause
