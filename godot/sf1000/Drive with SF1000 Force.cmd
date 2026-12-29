@echo off
echo Enables steering spring, damping and surface vibration while driving.
echo Secure the base. Keep the rim clear and be ready to pause.
pause
set "track="
if "%~1"=="--monza" set "track=--monza"
call "%~dp0Drive with SF1000 USB.cmd" --ffb %track%
