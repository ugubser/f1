@echo off
setlocal
cd /d "%~dp0.."
if not defined GODOT set "GODOT=%LOCALAPPDATA%\Programs\Godot-4.8\Godot_v4.8-stable_win64.exe"
if not exist "%GODOT%" (
    echo Set GODOT to the full path of your Godot 4.8 executable.
    goto fail
)
set "track=monaco"
if "%~2"=="--monza" set "track=monza"
set "script=live"
set "force="
if "%~1"=="--ffb" set "force=--ffb"
if "%~1"=="--firm" set "force=--ffb --firm"
if "%~1"=="--diagnose" (
    set "force=--ffb"
    set "script=diagnose"
)
if not exist "build\sf-force.exe" goto build
if exist "build\sf1000.exe" goto probe
:build
call "sf1000\Build USB.cmd"
if errorlevel 1 goto fail
:probe
"build\sf1000.exe" --probe
if errorlevel 1 goto fail
if not exist ".godot\imported" (
    "%GODOT%" --headless --path . --import
    if errorlevel 1 goto fail
)
echo SF1000 USB - Keep rim Wi-Fi off. Calibrate in Drive and press Enter to drive.
"%GODOT%" --path . --script res://sf1000/tools/%script%.gd -- --drive %track% --wheel %force%
if errorlevel 1 goto fail
exit /b 0
:fail
pause
exit /b 1
