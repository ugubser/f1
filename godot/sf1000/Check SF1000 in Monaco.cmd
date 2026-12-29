@echo off
echo Secure the wheel base. This test uses standard force feedback.
echo While paused, centre the wheel and hold F8 or F9 for up to two seconds.
echo Release to stop. Press Enter in Monaco to drive.
pause
call "%~dp0Drive with SF1000 USB.cmd" --diagnose
