@echo off
title PLC Commander - Modbus TCP/RTU
echo Starting PLC Commander...
python main.py
if %errorlevel% neq 0 (
    echo.
    echo ERROR: Could not start the application.
    echo Make sure dependencies are installed:
    echo   pip install PyQt6 pymodbus pyserial
    pause
)
