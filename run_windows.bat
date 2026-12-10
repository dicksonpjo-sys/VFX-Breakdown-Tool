@echo off
REM One-click launcher for Windows. First run creates a private Python environment and installs the libraries.
REM Needs: Python 3.12 (python.org) and ffmpeg.exe + ffprobe.exe in the bin folder (or on PATH).
cd /d "%~dp0"
if not exist "bin\ffmpeg.exe" (
    where ffmpeg >nul 2>nul || (echo ffmpeg was not found. Put ffmpeg.exe and ffprobe.exe in the "bin" folder inside this folder. See README.txt, step 3. & pause & exit /b 1)
)
if not exist ".venv\Scripts\python.exe" (
    echo First run: creating the Python environment. This takes 2 to 5 minutes...
    set "PY="
    py -3.12 -c "import sys" >nul 2>nul && set "PY=py -3.12"
    if not defined PY ( py -3 -c "import sys" >nul 2>nul && set "PY=py -3" )
    if not defined PY ( python -c "import sys" >nul 2>nul && set "PY=python" )
    if not defined PY ( echo Python was not found. Install Python 3.12 from python.org and tick "Add python.exe to PATH". See README.txt, step 1. & pause & exit /b 1 )
    call %%PY%% -m venv .venv || (echo Could not create the Python environment. & pause & exit /b 1)
    ".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt || (echo Installing libraries failed. Check the internet connection and run this again. & rmdir /s /q .venv & pause & exit /b 1)
)
start "" ".venv\Scripts\pythonw.exe" VFXBreakdownTool.py
