@echo off
rem VFX Breakdown Tool - test for the four presets (v0.4, checkpoint 1).
rem Drag your shot folder (the one with INPUT, ASSETS, OUTPUT) onto this file.
rem It makes four small quick previews (Clean, Clear change, Showcase, Quick) and then one real export
rem with Clear change. All five land in the shot's BREAKDOWN folder.
cd /d "%~dp0"
if "%~1"=="" goto nofolder
set "SHOT=%~1"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
echo.
echo Making the four quick previews. Each takes a short while...
for %%P in (clean:clean clear:clear show:showcase quick:quick) do call :one %%P
echo.
echo Now the real export with Clear change...
"%PY%" -m breakdown_tool.cli "%SHOT%" --template A --seed 42 --preset clear
echo.
echo Finished. Look in the BREAKDOWN folder of your shot. The last line above should say
echo "Final comp section verified: identical".
pause
exit /b 0

:one
for /f "tokens=1,2 delims=:" %%A in ("%~1") do (
  echo.
  echo --- preview %%B
  "%PY%" -m breakdown_tool.cli "%SHOT%" --template A --seed 42 --preset %%A --preview --preview-tag %%B
)
exit /b 0

:nofolder
echo.
echo Drag your shot folder onto this file (the folder that holds INPUT, ASSETS and OUTPUT).
echo.
pause
exit /b 1
