@echo off
rem VFX Breakdown Tool - test for the wipe direction (v0.4, checkpoint 1).
rem Drag your shot folder (the one with INPUT, ASSETS, OUTPUT) onto this file.
rem It makes four quick previews with a hard-edge wipe, one per direction:
rem   _ltr = Left to Right, _rtl = Right to Left, _ttb = Top to Bottom, _btt = Bottom to Top.
rem They land in the shot's BREAKDOWN folder.
cd /d "%~dp0"
if "%~1"=="" goto nofolder
set "SHOT=%~1"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
for %%D in (ltr rtl ttb btt) do call :one %%D
echo.
echo Finished. Play the four files in the BREAKDOWN folder:
echo   _ltr  every wipe travels from left to right
echo   _rtl  from right to left
echo   _ttb  from top to bottom
echo   _btt  from bottom to top
pause
exit /b 0

:one
echo.
echo --- preview %1
"%PY%" -m breakdown_tool.cli "%SHOT%" --template A --seed 42 --preset clean --set wipe_shape_choice=hard --set wipe_move_choice=%1 --preview --preview-tag %1
exit /b 0

:nofolder
echo.
echo Drag your shot folder onto this file (the folder that holds INPUT, ASSETS and OUTPUT).
echo.
pause
exit /b 1
