@echo off
setlocal
cd /d "%~dp0.."
if not defined GODOT set "GODOT=%LOCALAPPDATA%\Programs\Godot-4.8\Godot_v4.8-stable_win64.exe"
if not exist "%GODOT%" (
    echo Set GODOT to the full path of your Godot 4.8 executable.
    goto fail
)
if not exist "build\sf1000.exe" (
    call "sf1000\Build USB.cmd"
    if errorlevel 1 goto fail
)
"build\sf1000.exe" --probe
if errorlevel 1 goto fail
if not exist ".godot\imported" (
    "%GODOT%" --headless --path . --import
    if errorlevel 1 goto fail
)
echo SF1000 USB - Keep rim Wi-Fi off. Calibrate in Drive and press Enter to drive.
"%GODOT%" --path . --script res://sf1000/tools/live.gd -- --drive monaco --wheel
if errorlevel 1 goto fail
exit /b 0
:fail
pause
exit /b 1
