@echo off
REM Builds dist\VFXBreakdownTool\VFXBreakdownTool.exe (double-click to run, no Python needed on the target machine).
REM Run this once on a Windows machine that has Python 3.10+ installed.
REM Put ffmpeg.exe and ffprobe.exe in the bin folder first: they are copied into the build.
cd /d "%~dp0"
if not exist "bin\ffmpeg.exe" (echo Put ffmpeg.exe and ffprobe.exe into the bin folder first. Download: https://www.gyan.dev/ffmpeg/builds/ (release essentials) & pause & exit /b 1)
if not exist ".venv\Scripts\python.exe" python -m venv .venv
".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
".venv\Scripts\python.exe" -m pip install -r requirements.txt pyinstaller || (pause & exit /b 1)
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean VFXBreakdownTool.spec || (pause & exit /b 1)
echo.
echo Done. The program is in dist\VFXBreakdownTool\ . Double-click VFXBreakdownTool.exe there.
echo You can copy that whole folder to any Windows machine. No installation needed.
pause
