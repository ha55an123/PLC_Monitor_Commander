#!/usr/bin/env python3
"""
PLC COMMANDER — Modbus TCP/RTU Control Application
Cross-platform (Windows & Linux) | PyQt6 + pymodbus
"""

import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from ui.main_window import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setApplicationName("PLC Commander")
    app.setOrganizationName("Industrial Controls")

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
