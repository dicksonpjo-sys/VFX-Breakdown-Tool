@echo off
rem VFX Breakdown Tool - speed test (v0.5). No files needed.
rem Double-click it. It makes a 1920x1080 test shot in the folder "speed_test_shot" next to this file
rem (overwritten every run), makes the same breakdown twice (the old way, then the new way) and tells you
rem how long each took. "speed_test.bat h264" makes the test final comp H.264 instead of ProRes.
cd /d "%~dp0"
title VFX Breakdown Tool - speed test
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" tools\speed_test.py %*
echo.
pause
