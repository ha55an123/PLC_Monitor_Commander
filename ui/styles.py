"""
ui/styles.py — Industrial SCADA dark theme stylesheet
"""

STYLESHEET = """
/* ═══════════════════════════════════════════════
   BASE
═══════════════════════════════════════════════ */
* {
    font-family: 'Consolas', 'Courier New', monospace;
}
QMainWindow, QWidget, QDialog {
    background-color: #0b0e13;
    color: #c8d0dc;
}
QSplitter::handle {
    background-color: #1a2030;
}

/* ═══════════════════════════════════════════════
   HEADER
═══════════════════════════════════════════════ */
#header {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #060e1c, stop:0.5 #0b1220, stop:1 #060e1c);
    border-bottom: 2px solid #00c8ff;
    min-height: 60px;
}
#appTitle {
    font-size: 20px;
    font-weight: bold;
    color: #00c8ff;
    letter-spacing: 4px;
}
#appSubtitle {
    font-size: 9px;
    color: #3a5070;
    letter-spacing: 6px;
}
#connStatus {
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 2px;
    padding: 4px 12px;
    border-radius: 3px;
}
#connStatus[connected="true"] {
    color: #00ff88;
    background-color: #003322;
    border: 1px solid #00ff88;
}
#connStatus[connected="false"] {
    color: #ff4444;
    background-color: #220000;
    border: 1px solid #ff4444;
}

/* ═══════════════════════════════════════════════
   TAB BAR
═══════════════════════════════════════════════ */
QTabWidget::pane {
    border: 1px solid #1a2535;
    background-color: #0b0e13;
}
QTabBar::tab {
    background-color: #080b10;
    color: #3a5070;
    padding: 10px 20px;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 3px;
    border: 1px solid #1a2535;
    border-bottom: none;
    margin-right: 2px;
}
QTabBar::tab:selected {
    background-color: #0b0e13;
    color: #00c8ff;
    border-top: 2px solid #00c8ff;
}
QTabBar::tab:hover:!selected {
    background-color: #0d1520;
    color: #6a90b0;
}

/* ═══════════════════════════════════════════════
   PANELS / FRAMES
═══════════════════════════════════════════════ */
#panel {
    background-color: #080b10;
    border: 1px solid #1a2535;
    border-radius: 4px;
}
#sectionLabel {
    font-size: 9px;
    font-weight: bold;
    color: #00c8ff;
    letter-spacing: 4px;
    padding-bottom: 6px;
    border-bottom: 1px solid #1a2535;
}

/* ═══════════════════════════════════════════════
   BUTTONS
═══════════════════════════════════════════════ */
#btnConnect {
    background-color: #003322;
    color: #00ff88;
    border: 1px solid #00ff88;
    border-radius: 4px;
    padding: 8px 18px;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 2px;
}
#btnConnect:hover { background-color: #004433; }
#btnConnect:pressed { background-color: #002211; }

#btnDisconnect {
    background-color: #220000;
    color: #ff4444;
    border: 1px solid #ff4444;
    border-radius: 4px;
    padding: 8px 18px;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 2px;
}
#btnDisconnect:hover { background-color: #330000; }

#btnPrimary {
    background-color: #003344;
    color: #00c8ff;
    border: 1px solid #00c8ff;
    border-radius: 4px;
    padding: 7px 16px;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 2px;
}
#btnPrimary:hover { background-color: #004455; }
#btnPrimary:disabled { color: #1a3040; border-color: #1a3040; background-color: #050709; }

#btnPowerOn {
    background-color: #003322;
    color: #00ff88;
    border: 2px solid #00ff88;
    border-radius: 5px;
    padding: 10px 20px;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 2px;
    min-width: 110px;
    min-height: 42px;
}
#btnPowerOn:hover { background-color: #004433; }

#btnPowerOff {
    background-color: #221100;
    color: #ff8800;
    border: 2px solid #ff8800;
    border-radius: 5px;
    padding: 10px 20px;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 2px;
    min-width: 110px;
    min-height: 42px;
}
#btnPowerOff:hover { background-color: #332200; }

#btnEStop {
    background-color: #330000;
    color: #ff2222;
    border: 3px solid #ff2222;
    border-radius: 5px;
    font-size: 13px;
    font-weight: bold;
    letter-spacing: 3px;
    min-height: 54px;
}
#btnEStop:hover { background-color: #440000; }
#btnEStop:pressed { background-color: #220000; }

#btnSecondary {
    background-color: #0d1520;
    color: #6a90b0;
    border: 1px solid #1a3050;
    border-radius: 4px;
    padding: 6px 14px;
    font-size: 10px;
    letter-spacing: 1px;
}
#btnSecondary:hover { background-color: #111c2a; color: #00c8ff; }

#btnWarning {
    background-color: #1a1100;
    color: #ffaa00;
    border: 1px solid #ffaa00;
    border-radius: 4px;
    padding: 6px 14px;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1px;
}
#btnWarning:hover { background-color: #221600; }

/* ═══════════════════════════════════════════════
   INPUTS
═══════════════════════════════════════════════ */
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background-color: #060810;
    color: #c8d0dc;
    border: 1px solid #1a2535;
    border-radius: 3px;
    padding: 5px 8px;
    font-size: 12px;
    font-family: 'Consolas', monospace;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border-color: #00c8ff;
}
QComboBox::drop-down {
    border: none;
    width: 24px;
}
QComboBox QAbstractItemView {
    background-color: #0d1520;
    color: #c8d0dc;
    border: 1px solid #1a2535;
    selection-background-color: #0f2540;
}
QSpinBox::up-button, QSpinBox::down-button,
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
    background-color: #0d1520;
    border: 1px solid #1a2535;
    width: 16px;
}

/* ═══════════════════════════════════════════════
   TABLES
═══════════════════════════════════════════════ */
QTableWidget {
    background-color: #060810;
    alternate-background-color: #080b14;
    border: 1px solid #1a2535;
    gridline-color: #0f1820;
    color: #a0b4cc;
    font-size: 11px;
    selection-background-color: #0f2540;
    selection-color: #e0eeff;
}
QTableWidget::item { padding: 5px 8px; border: none; }
QTableWidget::item:selected { background-color: #0f2540; }
QHeaderView::section {
    background-color: #080b10;
    color: #00c8ff;
    font-size: 9px;
    font-weight: bold;
    letter-spacing: 2px;
    padding: 7px 8px;
    border: none;
    border-right: 1px solid #1a2535;
    border-bottom: 2px solid #00c8ff;
}

/* ═══════════════════════════════════════════════
   PROGRESS / STATUS
═══════════════════════════════════════════════ */
QProgressBar {
    background-color: #060810;
    border: 1px solid #1a2535;
    border-radius: 3px;
    text-align: center;
    color: transparent;
    height: 6px;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #005599, stop:1 #00c8ff);
    border-radius: 3px;
}

QStatusBar {
    background-color: #060810;
    color: #3a5070;
    font-size: 10px;
    border-top: 1px solid #1a2535;
}

/* ═══════════════════════════════════════════════
   CHECK BOX / RADIO
═══════════════════════════════════════════════ */
QCheckBox {
    color: #8090a8;
    font-size: 11px;
    spacing: 6px;
}
QCheckBox::indicator {
    width: 14px; height: 14px;
    background-color: #060810;
    border: 1px solid #1a3050;
    border-radius: 2px;
}
QCheckBox::indicator:checked {
    background-color: #00c8ff;
    border-color: #00c8ff;
}
QRadioButton {
    color: #8090a8;
    font-size: 11px;
    spacing: 6px;
}
QRadioButton::indicator {
    width: 14px; height: 14px;
    background-color: #060810;
    border: 1px solid #1a3050;
    border-radius: 7px;
}
QRadioButton::indicator:checked {
    background-color: #00c8ff;
    border-color: #00c8ff;
}

/* ═══════════════════════════════════════════════
   GROUP BOX
═══════════════════════════════════════════════ */
QGroupBox {
    border: 1px solid #1a2535;
    border-radius: 4px;
    margin-top: 12px;
    font-size: 9px;
    font-weight: bold;
    color: #3a6080;
    letter-spacing: 3px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 6px;
}

/* ═══════════════════════════════════════════════
   SCROLLBARS
═══════════════════════════════════════════════ */
QScrollBar:vertical {
    background: #060810; width: 8px; border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #1a3050; border-radius: 4px; min-height: 30px;
}
QScrollBar::handle:vertical:hover { background: #00c8ff; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal {
    background: #060810; height: 8px; border-radius: 4px;
}
QScrollBar::handle:horizontal {
    background: #1a3050; border-radius: 4px;
}
QScrollBar::handle:horizontal:hover { background: #00c8ff; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }

/* ═══════════════════════════════════════════════
   TEXT EDIT / LOG
═══════════════════════════════════════════════ */
QTextEdit, QPlainTextEdit {
    background-color: #040608;
    color: #6a9090;
    border: 1px solid #1a2535;
    border-radius: 3px;
    font-family: 'Consolas', monospace;
    font-size: 11px;
    padding: 6px;
}

/* ═══════════════════════════════════════════════
   LABELS
═══════════════════════════════════════════════ */
#valueDisplay {
    background-color: #040608;
    border: 1px solid #1a3050;
    border-radius: 3px;
    color: #00ff88;
    font-size: 20px;
    font-weight: bold;
    padding: 6px 12px;
    min-width: 90px;
    qproperty-alignment: AlignCenter;
}
#valueDisplay[alarm="true"] {
    color: #ff4444;
    border-color: #ff4444;
    background-color: #110000;
}
#tagLabel {
    font-size: 10px;
    color: #4a6888;
    letter-spacing: 1px;
}
#alarmBadge {
    background-color: #330000;
    color: #ff4444;
    border: 1px solid #ff4444;
    border-radius: 3px;
    padding: 2px 8px;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1px;
}
"""
