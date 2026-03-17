"""
ui/dashboard.py
Real-time dashboard: live tag values, power on/off controls, write panel.
"""

import time
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QGroupBox,
    QSpinBox, QComboBox, QLineEdit, QMessageBox,
    QScrollArea, QSizePolicy
)
from PyQt6.QtCore import pyqtSignal, Qt, QTimer
from PyQt6.QtGui import QColor, QFont

from core.modbus_client import ModbusTag, RegisterType


class DashboardTab(QWidget):
    # Emitted when user clicks a power button
    write_coil_requested     = pyqtSignal(int, bool, int)    # addr, value, unit
    write_register_requested = pyqtSignal(int, int, int)     # addr, value, unit
    emergency_stop_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._tags: list[ModbusTag] = []
        self._cards: dict[str, "_ValueCard"] = {}
        self._connected = False
        self._build_ui()

        # Blink timer for alarm cards
        self._blink_state = False
        self._blink_timer = QTimer(self)
        self._blink_timer.timeout.connect(self._blink_tick)
        self._blink_timer.start(600)

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setSpacing(12)
        root.setContentsMargins(12, 12, 12, 12)

        # ── Left: live value cards ─────────────────
        left = QVBoxLayout()

        hdr = QLabel("LIVE PROCESS VALUES")
        hdr.setObjectName("sectionLabel")
        left.addWidget(hdr)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        self._cardContainer = QWidget()
        self._cardGrid = QGridLayout(self._cardContainer)
        self._cardGrid.setSpacing(8)
        scroll.setWidget(self._cardContainer)
        left.addWidget(scroll, 1)

        root.addLayout(left, 2)

        # ── Right: controls ────────────────────────
        right = QVBoxLayout()
        right.setSpacing(12)

        # Power controls
        pwrBox = QGroupBox("POWER CONTROL")
        pwrLay = QVBoxLayout(pwrBox)
        pwrLay.setSpacing(8)

        # Quick-access power buttons (populated from coil tags)
        self._powerButtonsLayout = QVBoxLayout()
        self._powerButtonsLayout.setSpacing(6)
        pwrLay.addLayout(self._powerButtonsLayout)

        no_tags = QLabel("No coil tags configured.\nAdd coil tags in the Tags tab.")
        no_tags.setStyleSheet("color:#1a3050; font-size:10px;")
        no_tags.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._noPowerLabel = no_tags
        pwrLay.addWidget(no_tags)

        # Emergency stop
        self.btnEStop = QPushButton("⛔  EMERGENCY STOP")
        self.btnEStop.setObjectName("btnEStop")
        self.btnEStop.setMinimumHeight(56)
        self.btnEStop.clicked.connect(self._on_estop)
        pwrLay.addWidget(self.btnEStop)
        right.addWidget(pwrBox)

        # Manual write panel
        writeBox = QGroupBox("MANUAL WRITE")
        writeLay = QVBoxLayout(writeBox)
        writeLay.setSpacing(8)

        def lbl(t):
            l = QLabel(t)
            l.setStyleSheet("color:#3a5878; font-size:9px; letter-spacing:2px;")
            return l

        # Coil write
        writeLay.addWidget(lbl("WRITE COIL"))
        coil_row = QHBoxLayout()
        self.coilAddr = QSpinBox(); self.coilAddr.setRange(0, 65535)
        self.coilUnit = QSpinBox(); self.coilUnit.setRange(1, 247); self.coilUnit.setValue(1)
        self.coilVal  = QComboBox(); self.coilVal.addItems(["ON (1)", "OFF (0)"])
        btn_coil = QPushButton("WRITE"); btn_coil.setObjectName("btnPrimary")
        btn_coil.clicked.connect(self._write_coil_manual)
        coil_row.addWidget(QLabel("Addr:")); coil_row.addWidget(self.coilAddr)
        coil_row.addWidget(QLabel("Unit:")); coil_row.addWidget(self.coilUnit)
        coil_row.addWidget(self.coilVal)
        coil_row.addWidget(btn_coil)
        writeLay.addLayout(coil_row)

        # Register write
        writeLay.addWidget(lbl("WRITE HOLDING REGISTER"))
        reg_row = QHBoxLayout()
        self.regAddr  = QSpinBox(); self.regAddr.setRange(0, 65535)
        self.regUnit  = QSpinBox(); self.regUnit.setRange(1, 247); self.regUnit.setValue(1)
        self.regVal   = QSpinBox(); self.regVal.setRange(0, 65535)
        btn_reg = QPushButton("WRITE"); btn_reg.setObjectName("btnPrimary")
        btn_reg.clicked.connect(self._write_register_manual)
        reg_row.addWidget(QLabel("Addr:")); reg_row.addWidget(self.regAddr)
        reg_row.addWidget(QLabel("Unit:")); reg_row.addWidget(self.regUnit)
        reg_row.addWidget(QLabel("Val:")); reg_row.addWidget(self.regVal)
        reg_row.addWidget(btn_reg)
        writeLay.addLayout(reg_row)

        right.addWidget(writeBox)

        # Connection hint
        self._connHint = QLabel("⚠  Not connected to PLC")
        self._connHint.setStyleSheet("color:#ffaa00; font-size:10px; letter-spacing:1px;")
        self._connHint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right.addWidget(self._connHint)
        right.addStretch()

        root.addLayout(right, 1)

    # ─────────────────────────────────────────
    #  TAG SYNC
    # ─────────────────────────────────────────
    def update_tags(self, tags: list):
        self._tags = tags
        self._rebuild_cards()
        self._rebuild_power_buttons()

    def _rebuild_cards(self):
        # Remove existing cards
        for card in self._cards.values():
            card.setParent(None)
        self._cards.clear()

        for i, tag in enumerate(self._tags):
            card = _ValueCard(tag)
            self._cards[tag.name] = card
            row, col = divmod(i, 3)
            self._cardGrid.addWidget(card, row, col)

    def _rebuild_power_buttons(self):
        # Clear old buttons
        while self._powerButtonsLayout.count():
            item = self._powerButtonsLayout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        coil_tags = [t for t in self._tags
                     if t.register_type in (RegisterType.COIL,)]
        self._noPowerLabel.setVisible(len(coil_tags) == 0)

        for tag in coil_tags:
            row = QHBoxLayout()
            lbl = QLabel(tag.name)
            lbl.setStyleSheet("color:#4a7090; font-size:10px; letter-spacing:1px; min-width:120px;")

            btn_on = QPushButton("▶  ON")
            btn_on.setObjectName("btnPowerOn")
            btn_on.setFixedHeight(34)
            btn_on.clicked.connect(lambda _, a=tag.address, u=tag.unit_id: self.write_coil_requested.emit(a, True, u))

            btn_off = QPushButton("■  OFF")
            btn_off.setObjectName("btnPowerOff")
            btn_off.setFixedHeight(34)
            btn_off.clicked.connect(lambda _, a=tag.address, u=tag.unit_id: self.write_coil_requested.emit(a, False, u))

            row.addWidget(lbl)
            row.addWidget(btn_on)
            row.addWidget(btn_off)

            wrapper = QWidget()
            wrapper.setLayout(row)
            self._powerButtonsLayout.addWidget(wrapper)

    # ─────────────────────────────────────────
    #  VALUE UPDATES
    # ─────────────────────────────────────────
    def on_tag_update(self, name: str, value: float):
        if name in self._cards:
            tag = next((t for t in self._tags if t.name == name), None)
            if tag:
                self._cards[name].update_value(value, tag.in_alarm)

    # ─────────────────────────────────────────
    #  CONNECTION STATE
    # ─────────────────────────────────────────
    def set_connected(self, connected: bool):
        self._connected = connected
        self._connHint.setVisible(not connected)

    # ─────────────────────────────────────────
    #  WRITES
    # ─────────────────────────────────────────
    def _write_coil_manual(self):
        if not self._connected:
            QMessageBox.warning(self, "Not Connected", "Connect to PLC first.")
            return
        addr  = self.coilAddr.value()
        unit  = self.coilUnit.value()
        value = self.coilVal.currentIndex() == 0  # 0=ON, 1=OFF
        self.write_coil_requested.emit(addr, value, unit)

    def _write_register_manual(self):
        if not self._connected:
            QMessageBox.warning(self, "Not Connected", "Connect to PLC first.")
            return
        addr  = self.regAddr.value()
        unit  = self.regUnit.value()
        value = self.regVal.value()
        self.write_register_requested.emit(addr, value, unit)

    def _on_estop(self):
        if not self._connected:
            QMessageBox.warning(self, "Not Connected", "Connect to PLC first.")
            return
        result = QMessageBox.critical(
            self, "⛔ EMERGENCY STOP",
            "This will immediately turn OFF all configured coil outputs.\n\nContinue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if result == QMessageBox.StandardButton.Yes:
            self.emergency_stop_requested.emit()

    # ─────────────────────────────────────────
    #  BLINK (alarm cards)
    # ─────────────────────────────────────────
    def _blink_tick(self):
        self._blink_state = not self._blink_state
        for card in self._cards.values():
            if card._in_alarm:
                card.set_blink(self._blink_state)


class _ValueCard(QFrame):
    """Single live-value display card."""
    def __init__(self, tag: ModbusTag, parent=None):
        super().__init__(parent)
        self._tag = tag
        self._in_alarm = False
        self.setObjectName("panel")
        self.setFixedSize(160, 90)
        self._build_ui()

    def _build_ui(self):
        lay = QVBoxLayout(self)
        lay.setSpacing(2)
        lay.setContentsMargins(8, 8, 8, 8)

        self._nameLabel = QLabel(self._tag.name)
        self._nameLabel.setStyleSheet("color:#3a6888; font-size:9px; letter-spacing:2px;")
        self._nameLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._valueLabel = QLabel("—")
        self._valueLabel.setObjectName("valueDisplay")
        self._valueLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._valueLabel.setMinimumHeight(38)

        self._descLabel = QLabel(self._tag.description[:22])
        self._descLabel.setStyleSheet("color:#1a3050; font-size:8px;")
        self._descLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lay.addWidget(self._nameLabel)
        lay.addWidget(self._valueLabel, 1)
        lay.addWidget(self._descLabel)

    def update_value(self, value: float, in_alarm: bool = False):
        self._in_alarm = in_alarm
        if self._tag.register_type in (RegisterType.COIL, RegisterType.DISCRETE):
            display = "ON" if value else "OFF"
            color = "#00ff88" if value else "#ff6644"
        else:
            display = f"{value:.2f}"
            color = "#ff4444" if in_alarm else "#00ff88"

        self._valueLabel.setText(display)
        self._valueLabel.setStyleSheet(
            f"background-color:#040608; border:1px solid {'#ff4444' if in_alarm else '#1a3050'};"
            f"border-radius:3px; color:{color}; font-size:18px; font-weight:bold;"
            f"padding:4px; qproperty-alignment:AlignCenter;"
        )

    def set_blink(self, on: bool):
        if self._in_alarm:
            border = "#ff4444" if on else "#330000"
            self.setStyleSheet(f"#panel {{ border: 1px solid {border}; border-radius:4px; }}")
        else:
            self.setStyleSheet("")
