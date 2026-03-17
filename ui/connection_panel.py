"""
ui/connection_panel.py
Connection settings panel (TCP + RTU tabs).
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QSpinBox,
    QComboBox, QGroupBox, QRadioButton, QFrame
)
from PyQt6.QtCore import pyqtSignal, Qt


class ConnectionPanel(QWidget):
    """
    Emits connect_tcp(host, port, unit) or connect_rtu(port, baud, parity, stop, byte, unit).
    Emits disconnect_requested() signal.
    """
    connect_tcp_requested   = pyqtSignal(str, int, int)
    connect_rtu_requested   = pyqtSignal(str, int, str, int, int, int)
    disconnect_requested    = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(14)
        root.setContentsMargins(0, 0, 0, 0)

        # ── Mode selector ──────────────────────────
        mode_box = QGroupBox("CONNECTION MODE")
        mode_lay = QHBoxLayout(mode_box)
        self.rbTcp = QRadioButton("Modbus TCP (Ethernet)")
        self.rbRtu = QRadioButton("Modbus RTU (Serial)")
        self.rbTcp.setChecked(True)
        self.rbTcp.toggled.connect(self._on_mode_toggle)
        mode_lay.addWidget(self.rbTcp)
        mode_lay.addWidget(self.rbRtu)
        root.addWidget(mode_box)

        # ── TCP settings ───────────────────────────
        self.tcpGroup = QGroupBox("TCP SETTINGS")
        tcp_form = QFormLayout(self.tcpGroup)
        tcp_form.setSpacing(8)

        self.tcpHost = QLineEdit("192.168.1.100")
        self.tcpPort = QSpinBox()
        self.tcpPort.setRange(1, 65535)
        self.tcpPort.setValue(502)
        self.tcpUnitId = QSpinBox()
        self.tcpUnitId.setRange(1, 247)
        self.tcpUnitId.setValue(1)

        tcp_form.addRow(_lbl("HOST / IP"), self.tcpHost)
        tcp_form.addRow(_lbl("PORT"), self.tcpPort)
        tcp_form.addRow(_lbl("UNIT ID"), self.tcpUnitId)
        root.addWidget(self.tcpGroup)

        # ── RTU settings ───────────────────────────
        self.rtuGroup = QGroupBox("RTU SETTINGS")
        rtu_form = QFormLayout(self.rtuGroup)
        rtu_form.setSpacing(8)

        self.rtuPort = QLineEdit("COM1")
        self.rtuBaud = QComboBox()
        self.rtuBaud.addItems(["9600","19200","38400","57600","115200"])
        self.rtuBaud.setCurrentText("9600")
        self.rtuParity = QComboBox()
        self.rtuParity.addItems(["N (None)", "E (Even)", "O (Odd)"])
        self.rtuStop = QComboBox()
        self.rtuStop.addItems(["1", "2"])
        self.rtuByte = QComboBox()
        self.rtuByte.addItems(["8", "7"])
        self.rtuUnitId = QSpinBox()
        self.rtuUnitId.setRange(1, 247)
        self.rtuUnitId.setValue(1)

        rtu_form.addRow(_lbl("SERIAL PORT"), self.rtuPort)
        rtu_form.addRow(_lbl("BAUD RATE"), self.rtuBaud)
        rtu_form.addRow(_lbl("PARITY"), self.rtuParity)
        rtu_form.addRow(_lbl("STOP BITS"), self.rtuStop)
        rtu_form.addRow(_lbl("BYTE SIZE"), self.rtuByte)
        rtu_form.addRow(_lbl("UNIT ID"), self.rtuUnitId)
        root.addWidget(self.rtuGroup)
        self.rtuGroup.setVisible(False)

        # ── Poll interval ──────────────────────────
        poll_box = QGroupBox("POLLING")
        poll_lay = QFormLayout(poll_box)
        self.pollInterval = QDoubleSpinBox_()
        self.pollInterval.setRange(0.1, 60.0)
        self.pollInterval.setValue(1.0)
        self.pollInterval.setSuffix(" s")
        poll_lay.addRow(_lbl("INTERVAL"), self.pollInterval)
        root.addWidget(poll_box)

        # ── Buttons ────────────────────────────────
        btn_row = QHBoxLayout()
        self.btnConnect = QPushButton("⚡  CONNECT")
        self.btnConnect.setObjectName("btnConnect")
        self.btnConnect.setFixedHeight(38)
        self.btnConnect.clicked.connect(self._on_connect)

        self.btnDisconnect = QPushButton("✕  DISCONNECT")
        self.btnDisconnect.setObjectName("btnDisconnect")
        self.btnDisconnect.setFixedHeight(38)
        self.btnDisconnect.setEnabled(False)
        self.btnDisconnect.clicked.connect(self.disconnect_requested.emit)

        btn_row.addWidget(self.btnConnect)
        btn_row.addWidget(self.btnDisconnect)
        root.addLayout(btn_row)
        root.addStretch()

    def _on_mode_toggle(self, tcp_selected: bool):
        self.tcpGroup.setVisible(tcp_selected)
        self.rtuGroup.setVisible(not tcp_selected)

    def _on_connect(self):
        if self.rbTcp.isChecked():
            host = self.tcpHost.text().strip()
            port = self.tcpPort.value()
            unit = self.tcpUnitId.value()
            self.connect_tcp_requested.emit(host, port, unit)
        else:
            port    = self.rtuPort.text().strip()
            baud    = int(self.rtuBaud.currentText())
            parity  = self.rtuParity.currentText()[0]
            stop    = int(self.rtuStop.currentText())
            byte    = int(self.rtuByte.currentText())
            unit    = self.rtuUnitId.value()
            self.connect_rtu_requested.emit(port, baud, parity, stop, byte, unit)

    def set_connected(self, connected: bool):
        self.btnConnect.setEnabled(not connected)
        self.btnDisconnect.setEnabled(connected)
        self.tcpGroup.setEnabled(not connected)
        self.rtuGroup.setEnabled(not connected)

    def get_poll_interval(self) -> float:
        return self.pollInterval.value()


# ── Helpers ──────────────────────────────────────
def _lbl(text: str) -> QLabel:
    l = QLabel(text)
    l.setStyleSheet("color:#3a5878; font-size:9px; letter-spacing:2px;")
    return l


class QDoubleSpinBox_(object):
    """Lazy import wrapper so we can use QDoubleSpinBox in the form."""
    def __new__(cls):
        from PyQt6.QtWidgets import QDoubleSpinBox
        return QDoubleSpinBox()
