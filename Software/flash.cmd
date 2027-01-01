@echo off
setlocal
cd /d "%~dp0"
call build.cmd
if errorlevel 1 goto fail
set "CLI=D:\STM32CubeProgrammer\bin\STM32_Programmer_CLI.exe"
if not exist "%CLI%" goto fail
"%CLI%" -c port=SWD freq=1000 -w Return.hex -v -rst
if errorlevel 1 goto fail
echo Flash and verify completed.
pause
exit /b 0
:fail
echo FAILED. Check compiler, ST-Link, power and SWD wiring.
pause
exit /b 1
