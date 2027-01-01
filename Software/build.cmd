@echo off
cd /d "%~dp0"
setlocal
set "PATH=D:\Keil5arm\ARM\ARMCLANG\bin;%PATH%"
armclang --target=arm-arm-none-eabi -mcpu=cortex-m3 -mfloat-abi=soft -Os -ffunction-sections -std=c11 -Wall -Wextra -c main.c -o main.o || exit /b 1
armlink main.o --cpu=Cortex-M3 --entry=Reset --strict --scatter Return.sct --map --symbols --list=Return.map --library_type=microlib -o Return.axf || exit /b 1
fromelf --bin --output Return.bin Return.axf || exit /b 1
fromelf --i32combined --output Return.hex Return.axf || exit /b 1
for %%I in (Return.bin) do if %%~zI GEQ 63488 exit /b 1
exit /b 0

