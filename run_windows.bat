@echo off
REM One-click launcher for Windows. First run creates a private Python environment and installs the libraries.
REM Needs: Python 3.10+ installed (python.org, tick "Add to PATH") and ffmpeg.exe + ffprobe.exe in the bin folder (or on PATH).
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo First run: creating the Python environment...
    python -m venv .venv || (echo Python was not found. Install Python 3.10 or newer from python.org and tick "Add to PATH". & pause & exit /b 1)
    ".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt || (echo Installing libraries failed. & pause & exit /b 1)
)
start "" ".venv\Scripts\pythonw.exe" VFXBreakdownTool.py
