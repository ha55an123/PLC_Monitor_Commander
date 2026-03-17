"""
ui/main_window.py
Main application window — assembles all panels and wires up the Modbus engine.
"""

import time
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QTabWidget, QLabel, QPushButton,
    QStatusBar, QFrame, QPlainTextEdit, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt6.QtGui import QFont

from ui.styles import STYLESHEET
from ui.connection_panel import ConnectionPanel
from ui.tag_manager import TagManagerTab
from ui.dashboard import DashboardTab
from ui.alarms_tab import AlarmsTab
from core.modbus_client import ModbusClientEngine, AlarmEvent


class _Signals(QObject):
    """Bridge thread-safe signals from Modbus engine to Qt UI thread."""
    tag_update  = pyqtSignal(str, float)
    alarm       = pyqtSignal(object)
    connected   = pyqtSignal()
    disconnected= pyqtSignal()
    error       = pyqtSignal(str)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PLC COMMANDER  —  Modbus TCP/RTU")
        self.setMinimumSize(1200, 750)
        self.setStyleSheet(STYLESHEET)

        # Modbus engine
        self._engine = ModbusClientEngine()
        self._signals = _Signals()
        self._wire_engine()

        self._build_ui()
        self._log("PLC Commander started. Add tags → Connect to PLC → Monitor & Control.")

        # Periodic alarm sync
        self._alarm_sync_timer = QTimer(self)
        self._alarm_sync_timer.timeout.connect(self._sync_alarms)
        self._alarm_sync_timer.start(2000)

    # ─────────────────────────────────────────
    #  ENGINE WIRING
    # ─────────────────────────────────────────
    def _wire_engine(self):
        # Engine → signals (called from background thread)
        self._engine.on_tag_update  = lambda n, v: self._signals.tag_update.emit(n, v)
        self._engine.on_alarm       = lambda ev:   self._signals.alarm.emit(ev)
        self._engine.on_connect     = lambda:       self._signals.connected.emit()
        self._engine.on_disconnect  = lambda:       self._signals.disconnected.emit()
        self._engine.on_error       = lambda msg:   self._signals.error.emit(msg)

        # Signals → UI (on main thread)
        self._signals.tag_update.connect(self._on_tag_update)
        self._signals.alarm.connect(self._on_alarm)
        self._signals.connected.connect(self._on_connected)
        self._signals.disconnected.connect(self._on_disconnected)
        self._signals.error.connect(self._on_error)

    # ─────────────────────────────────────────
    #  UI BUILD
    # ─────────────────────────────────────────
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setSpacing(0)
        root.setContentsMargins(0, 0, 0, 0)

        root.addWidget(self._make_header())

        # Main splitter: left sidebar | right content
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(2)

        # ── Left sidebar ──
        sidebar = QWidget()
        sidebar.setObjectName("panel")
        sidebar.setFixedWidth(270)
        side_lay = QVBoxLayout(sidebar)
        side_lay.setContentsMargins(12, 12, 12, 12)
        side_lay.setSpacing(10)

        conn_lbl = QLabel("PLC CONNECTION")
        conn_lbl.setObjectName("sectionLabel")
        side_lay.addWidget(conn_lbl)

        self.connPanel = ConnectionPanel()
        self.connPanel.connect_tcp_requested.connect(self._connect_tcp)
        self.connPanel.connect_rtu_requested.connect(self._connect_rtu)
        self.connPanel.disconnect_requested.connect(self._disconnect)
        side_lay.addWidget(self.connPanel)

        # Event log
        log_lbl = QLabel("EVENT LOG")
        log_lbl.setObjectName("sectionLabel")
        side_lay.addWidget(log_lbl)
        self._logView = QPlainTextEdit()
        self._logView.setReadOnly(True)
        self._logView.setMaximumBlockCount(200)
        self._logView.setFixedHeight(180)
        side_lay.addWidget(self._logView)
        side_lay.addStretch()
        splitter.addWidget(sidebar)

        # ── Right content tabs ──
        tabs = QTabWidget()
        tabs.setObjectName("mainTabs")

        # Dashboard
        self.dashboard = DashboardTab()
        self.dashboard.write_coil_requested.connect(self._write_coil)
        self.dashboard.write_register_requested.connect(self._write_register)
        self.dashboard.emergency_stop_requested.connect(self._emergency_stop)
        tabs.addTab(self.dashboard, "  DASHBOARD  ")

        # Tag Manager
        self.tagManager = TagManagerTab()
        self.tagManager.tags_changed.connect(self._on_tags_changed)
        tabs.addTab(self.tagManager, "  TAGS  ")

        # Alarms
        self.alarmsTab = AlarmsTab()
        tabs.addTab(self.alarmsTab, "  ALARMS  ")

        splitter.addWidget(tabs)
        splitter.setSizes([270, 900])

        root.addWidget(splitter, 1)

        # Status bar
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("Disconnected  —  Configure connection settings and click CONNECT")

        # Initialise dashboard with default tags
        self.dashboard.update_tags(self.tagManager.get_tags())

    def _make_header(self):
        hdr = QFrame()
        hdr.setObjectName("header")
        hdr.setFixedHeight(58)
        lay = QHBoxLayout(hdr)
        lay.setContentsMargins(20, 0, 20, 0)
        lay.setSpacing(16)

        left = QVBoxLayout()
        left.setSpacing(1)
        title = QLabel("PLC COMMANDER")
        title.setObjectName("appTitle")
        sub = QLabel("MODBUS TCP/RTU  ·  INDUSTRIAL CONTROL SYSTEM")
        sub.setObjectName("appSubtitle")
        left.addWidget(title)
        left.addWidget(sub)
        lay.addLayout(left)
        lay.addStretch()

        # Live clock
        self._clockLabel = QLabel()
        self._clockLabel.setStyleSheet("color:#1a3050; font-size:11px; letter-spacing:2px;")
        lay.addWidget(self._clockLabel)
        clock_timer = QTimer(self)
        clock_timer.timeout.connect(self._tick_clock)
        clock_timer.start(1000)
        self._tick_clock()

        # Connection status pill
        self.connStatusLabel = QLabel("● DISCONNECTED")
        self.connStatusLabel.setObjectName("connStatus")
        self.connStatusLabel.setProperty("connected", "false")
        lay.addWidget(self.connStatusLabel)

        return hdr

    def _tick_clock(self):
        self._clockLabel.setText(time.strftime("%Y-%m-%d  %H:%M:%S"))

    # ─────────────────────────────────────────
    #  CONNECTION HANDLERS
    # ─────────────────────────────────────────
    def _connect_tcp(self, host: str, port: int, unit: int):
        self._log(f"Connecting TCP → {host}:{port}  unit={unit}")
        self._engine.set_poll_interval(self.connPanel.get_poll_interval())
        self._sync_tags_to_engine()
        result = self._engine.connect_tcp(host, port, unit)
        if not result:
            self._log("TCP connection failed.")

    def _connect_rtu(self, port: str, baud: int, parity: str,
                     stop: int, byte: int, unit: int):
        self._log(f"Connecting RTU → {port}  {baud},{parity},{byte},{stop}  unit={unit}")
        self._engine.set_poll_interval(self.connPanel.get_poll_interval())
        self._sync_tags_to_engine()
        result = self._engine.connect_rtu(port, baud, parity, stop, byte, unit)
        if not result:
            self._log("RTU connection failed.")

    def _disconnect(self):
        self._engine.disconnect()

    def _on_connected(self):
        mode = self._engine.mode.value
        self._log(f"✓ Connected via Modbus {mode}")
        self.connStatusLabel.setText("● CONNECTED")
        self.connStatusLabel.setProperty("connected", "true")
        self.connStatusLabel.style().unpolish(self.connStatusLabel)
        self.connStatusLabel.style().polish(self.connStatusLabel)
        self.connPanel.set_connected(True)
        self.dashboard.set_connected(True)
        self.status.showMessage(f"Connected  —  Modbus {mode}  ·  Polling active")

    def _on_disconnected(self):
        self._log("Disconnected from PLC.")
        self.connStatusLabel.setText("● DISCONNECTED")
        self.connStatusLabel.setProperty("connected", "false")
        self.connStatusLabel.style().unpolish(self.connStatusLabel)
        self.connStatusLabel.style().polish(self.connStatusLabel)
        self.connPanel.set_connected(False)
        self.dashboard.set_connected(False)
        self.status.showMessage("Disconnected")

    def _on_error(self, msg: str):
        self._log(f"⚠ ERROR: {msg}")
        self.status.showMessage(f"Error: {msg}")

    # ─────────────────────────────────────────
    #  TAG HANDLERS
    # ─────────────────────────────────────────
    def _on_tags_changed(self, tags: list):
        self.dashboard.update_tags(tags)
        if self._engine.is_connected:
            self._sync_tags_to_engine()

    def _sync_tags_to_engine(self):
        self._engine.clear_tags()
        for tag in self.tagManager.get_tags():
            self._engine.add_tag(tag)

    def _on_tag_update(self, name: str, value: float):
        self.dashboard.on_tag_update(name, value)

    # ─────────────────────────────────────────
    #  WRITE HANDLERS
    # ─────────────────────────────────────────
    def _write_coil(self, addr: int, value: bool, unit: int):
        state = "ON" if value else "OFF"
        self._log(f"Writing coil {addr} → {state}  (unit {unit})")
        success = self._engine.write_coil(addr, value, unit)
        if success:
            self._log(f"✓ Coil {addr} set {state}")
        else:
            self._log(f"✗ Failed to write coil {addr}")

    def _write_register(self, addr: int, value: int, unit: int):
        self._log(f"Writing register {addr} → {value}  (unit {unit})")
        success = self._engine.write_register(addr, value, unit)
        if success:
            self._log(f"✓ Register {addr} = {value}")
        else:
            self._log(f"✗ Failed to write register {addr}")

    def _emergency_stop(self):
        coil_tags = [t for t in self.tagManager.get_tags()]
        from core.modbus_client import RegisterType
        coil_addrs = [t.address for t in coil_tags if t.register_type == RegisterType.COIL]
        unit = 1  # Use first unit — in production, group by unit ID
        self._log(f"⛔ EMERGENCY STOP — writing OFF to coils: {coil_addrs}")
        self._engine.emergency_stop_all(coil_addrs, unit)
        self._log("Emergency stop executed.")

    # ─────────────────────────────────────────
    #  ALARM HANDLERS
    # ─────────────────────────────────────────
    def _on_alarm(self, event: AlarmEvent):
        self._log(f"🔔 ALARM: {event.message}")
        self.alarmsTab.add_alarm(event)

    def _sync_alarms(self):
        self.alarmsTab.sync_alarms(self._engine.alarm_log)

    # ─────────────────────────────────────────
    #  LOG
    # ─────────────────────────────────────────
    def _log(self, msg: str):
        ts = time.strftime("%H:%M:%S")
        self._logView.appendPlainText(f"[{ts}]  {msg}")

    # ─────────────────────────────────────────
    #  CLOSE
    # ─────────────────────────────────────────
    def closeEvent(self, event):
        if self._engine.is_connected:
            self._engine.disconnect()
        event.accept()
