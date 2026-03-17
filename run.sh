#!/bin/bash
echo "Starting PLC Commander..."

if ! command -v python3 &>/dev/null; then
    echo "ERROR: python3 not found."
    echo "  Ubuntu/Debian: sudo apt install python3 python3-pip"
    echo "  Fedora:        sudo dnf install python3 python3-pip"
    exit 1
fi

if ! python3 -c "import PyQt6" &>/dev/null; then
    echo "Installing PyQt6..."
    pip3 install PyQt6
fi

if ! python3 -c "import pymodbus" &>/dev/null; then
    echo "Installing pymodbus..."
    pip3 install pymodbus
fi

if ! python3 -c "import serial" &>/dev/null; then
    echo "Installing pyserial..."
    pip3 install pyserial
fi

python3 main.py
