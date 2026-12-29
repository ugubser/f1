@echo off
setlocal
cd /d "%~dp0.."
set "locator=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
if not exist "%locator%" goto missing
set "PATH=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer;%PATH%"
set "tools="
for /f "tokens=*" %%v in ('"%locator%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath') do set "tools=%%v"
if not defined tools goto missing
call "%tools%\Common7\Tools\VsDevCmd.bat" -no_logo -arch=amd64 -host_arch=amd64
if errorlevel 1 exit /b 1
if not exist build mkdir build
pushd build
cl /nologo /std:c11 /W4 /WX /O2 ..\sf1000\native\windows.c ..\sf1000\native\telemetry.c /Fe:sf1000.exe hid.lib cfgmgr32.lib bcrypt.lib
if errorlevel 1 (
    popd
    exit /b 1
)
cl /nologo /std:c11 /W4 /WX /O2 ..\sf1000\native\force_windows.c /Fe:sf-force.exe dinput8.lib dxguid.lib user32.lib
set "result=%errorlevel%"
popd
exit /b %result%
:missing
echo Install Visual Studio Build Tools with Desktop development with C++ and a Windows SDK.
exit /b 1
