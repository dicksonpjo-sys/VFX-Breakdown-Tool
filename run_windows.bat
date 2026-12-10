@echo off
rem VFX Breakdown Tool - one-click launcher for Windows.
rem First start: makes a private Python environment and installs the libraries
rem from the "wheels" folder (no internet needed). Later starts open the program at once.
rem Needs: Python 3.12 and ffmpeg.exe + ffprobe.exe in the "bin" folder (see README.txt).
cd /d "%~dp0"
title VFX Breakdown Tool

rem ---- 1. FFmpeg
if exist "bin\ffmpeg.exe" goto have_ffmpeg
where ffmpeg >nul 2>nul
if not errorlevel 1 goto have_ffmpeg
echo.
echo ffmpeg was not found.
echo Please redo README.txt, STEP 3: copy ffmpeg.exe and ffprobe.exe
echo into the "bin" folder inside VFXBreakdownTool.
echo.
pause
exit /b 1

:have_ffmpeg
rem ---- 2. Already set up? Then just check and start.
if exist ".venv\Scripts\python.exe" goto verify

rem ---- 3. Find Python
set "PY="
py -3.12 -c "import sys" >nul 2>nul
if not errorlevel 1 set "PY=py -3.12"
if defined PY goto make_venv
py -3 -c "import sys" >nul 2>nul
if not errorlevel 1 set "PY=py -3"
if defined PY goto make_venv
python -c "import sys" >nul 2>nul
if not errorlevel 1 set "PY=python"
if defined PY goto make_venv
echo.
echo Python was not found.
echo Please redo README.txt, STEP 1: install Python 3.12 and tick
echo "Add python.exe to PATH" on the first screen of the installer.
echo.
pause
exit /b 1

:make_venv
echo.
echo First start: setting up the program. This takes 1 to 3 minutes.
echo Please leave this window open.
echo.
%PY% -m venv .venv
if errorlevel 1 goto venv_failed
dir /b "wheels\*.whl" >nul 2>nul
if errorlevel 1 goto install_online
echo Installing from the included files (no internet needed)...
".venv\Scripts\python.exe" -m pip install --no-index --find-links wheels -r requirements.txt
if not errorlevel 1 goto verify
echo.
echo Installing online instead...
:install_online
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto install_failed
goto verify

:venv_failed
echo.
echo Could not create the setup folder for the program.
echo Please redo README.txt, STEP 2 (unzip to a simple folder such as D:\VFX)
echo and STEP 1 (Python), then double-click run_windows.bat again.
echo.
if exist ".venv" rmdir /s /q ".venv"
pause
exit /b 1

:install_failed
echo.
echo Installing the libraries failed.
echo Please check the internet connection and double-click run_windows.bat again.
echo If it still fails, see README.txt, "If something goes wrong".
echo.
if exist ".venv" rmdir /s /q ".venv"
pause
exit /b 1

:verify
".venv\Scripts\python.exe" -c "import PySide6.QtWidgets, cv2, numpy" >nul 2>nul
if not errorlevel 1 goto launch
echo.
echo The program's libraries are not working. The setup folder was deleted.
echo Please double-click run_windows.bat again to set it up fresh.
echo If it fails a second time, see README.txt, STEP 4 and "If something goes wrong".
echo.
if exist ".venv" rmdir /s /q ".venv"
pause
exit /b 1

:launch
start "" ".venv\Scripts\pythonw.exe" VFXBreakdownTool.py
exit /b 0
