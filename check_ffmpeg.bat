@echo off
rem VFX Breakdown Tool - FFmpeg check. No files needed. Takes about 30 seconds.
rem Double-click it. It writes ffmpeg_check.txt next to this file. Send that file to the Desk.
cd /d "%~dp0"
title VFX Breakdown Tool - FFmpeg check
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" tools\check_ffmpeg.py %*
echo.
pause
