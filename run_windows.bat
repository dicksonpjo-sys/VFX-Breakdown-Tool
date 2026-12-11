@echo off
rem VFX Breakdown Tool - one-click launcher for Windows.
rem First start: makes a private Python environment and installs the libraries
rem from the "wheels" folder (no internet needed). Later starts open the program at once.
rem Needs: Python 3.12 (README.txt, STEP 1). ffmpeg.exe and ffprobe.exe come inside this folder's "bin".
cd /d "%~dp0"
title VFX Breakdown Tool

rem ---- 1. FFmpeg
if exist "bin\ffmpeg.exe" if exist "bin\ffprobe.exe" goto have_ffmpeg
echo.
echo The bin folder is incomplete: unzip the whole ZIP again.
echo (bin must hold ffmpeg.exe and ffprobe.exe. See README.txt, STEP 2.)
echo.
pause
exit /b 1

:have_ffmpeg
rem ---- 2. Already set up? Then just check and start.
if exist ".venv\Scripts\python.exe" goto verify

rem ---- 3. Find Python
set "PYLINK=https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe"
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
echo Open this link, which downloads the installer:
echo   %PYLINK%
echo Install it with the default settings, then double-click
echo run_windows.bat again.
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
echo Please redo README.txt, STEP 2 (unzip the whole ZIP)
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
echo If it fails a second time, see README.txt, "If something goes wrong".
echo.
if exist ".venv" rmdir /s /q ".venv"
pause
exit /b 1

:launch
rem ---- 5. Desktop icon (offline: a plain Windows shortcut, nothing is downloaded).
rem Made once; on every later start an existing shortcut gets the current icon (breakdown_tool\assets\app_icon.ico).
if not exist "%USERPROFILE%\Desktop\VFX Breakdown Tool.lnk" powershell -NoProfile -ExecutionPolicy Bypass -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([IO.Path]::Combine([Environment]::GetFolderPath('Desktop'),'VFX Breakdown Tool.lnk'));$s.TargetPath='%~dp0run_windows.bat';$s.WorkingDirectory='%~dp0';$s.WindowStyle=7;$s.IconLocation='%~dp0breakdown_tool\assets\app_icon.ico';$s.Save()" >nul 2>nul
if exist "%USERPROFILE%\Desktop\VFX Breakdown Tool.lnk" powershell -NoProfile -ExecutionPolicy Bypass -Command "$p=[IO.Path]::Combine([Environment]::GetFolderPath('Desktop'),'VFX Breakdown Tool.lnk');$s=(New-Object -ComObject WScript.Shell).CreateShortcut($p);$i='%~dp0breakdown_tool\assets\app_icon.ico';if($s.IconLocation -ne ($i+',0')){$s.IconLocation=$i;$s.Save()}" >nul 2>nul
start "" ".venv\Scripts\pythonw.exe" VFXBreakdownTool.py
exit /b 0
