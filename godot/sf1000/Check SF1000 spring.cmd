@echo off
setlocal
cd /d "%~dp0.."
if not defined GODOT set "GODOT=%LOCALAPPDATA%\Programs\Godot-4.8\Godot_v4.8-stable_win64.exe"
if not exist "build\sf-force.exe" (
    call "sf1000\Build USB.cmd"
    if errorlevel 1 exit /b 1
)
set "mode="
if "%~1"=="--bumps" set "mode=--bumps"
if "%~1"=="--series" set "mode=--series"
"%GODOT%" --path . --max-fps 60 --script res://sf1000/tools/check_force.gd -- %mode%
if errorlevel 1 pause
