"""
ui/tag_manager.py
Tag configuration table — add/remove/edit monitored registers.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QDialog, QFormLayout, QLabel, QLineEdit,
    QSpinBox, QDoubleSpinBox, QComboBox, QCheckBox, QMessageBox,
    QHeaderView, QAbstractItemView
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QColor

from core.modbus_client import ModbusTag, RegisterType


REG_TYPES = [r.value for r in RegisterType]


class TagManagerTab(QWidget):
    tags_changed = pyqtSignal(list)  # emits full tag list

    def __init__(self, parent=None):
        super().__init__(parent)
        self._tags: list[ModbusTag] = []
        self._build_ui()
        self._load_default_tags()

    def _build_ui(self):
        lay = QVBoxLayout(self)
        lay.setSpacing(10)
        lay.setContentsMargins(12, 12, 12, 12)

        # Toolbar
        tb = QHBoxLayout()
        sec = QLabel("MONITORED TAGS")
        sec.setObjectName("sectionLabel")
        tb.addWidget(sec)
        tb.addStretch()

        for txt, slot, obj in [
            ("＋ ADD TAG",    self._add_tag,    "btnPrimary"),
            ("✎ EDIT",       self._edit_tag,   "btnSecondary"),
            ("✕ REMOVE",     self._remove_tag, "btnWarning"),
            ("↺ DEFAULTS",   self._load_default_tags, "btnSecondary"),
        ]:
            b = QPushButton(txt)
            b.setObjectName(obj)
            b.clicked.connect(slot)
            tb.addWidget(b)
        lay.addLayout(tb)

        # Table
        cols = ["NAME","TYPE","ADDR","UNIT","DESCRIPTION","SCALE","OFFSET","ALARM","MIN","MAX"]
        self.table = QTableWidget(0, len(cols))
        self.table.setHorizontalHeaderLabels(cols)
        self.table.setObjectName("resultsTable")
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(26)
        self.table.doubleClicked.connect(self._edit_tag)
        lay.addWidget(self.table)

        hint = QLabel("Double-click a row to edit  ·  Tags are polled automatically when connected")
        hint.setStyleSheet("color:#1a3050; font-size:9px;")
        lay.addWidget(hint)

    def _load_default_tags(self):
        """Pre-load common electrical PLC tags as examples."""
        defaults = [
            ModbusTag("MAIN_POWER",    RegisterType.COIL,    0, 1, "Main power contactor",     True, 0, 1),
            ModbusTag("PUMP_1",        RegisterType.COIL,    1, 1, "Pump motor 1",              True, 0, 1),
            ModbusTag("PUMP_2",        RegisterType.COIL,    2, 1, "Pump motor 2",              True, 0, 1),
            ModbusTag("CONVEYOR",      RegisterType.COIL,    3, 1, "Conveyor belt",             True, 0, 1),
            ModbusTag("VOLTAGE_L1",    RegisterType.INPUT,   0, 1, "Line voltage L1 (V)",       True, 200, 250, 0.1),
            ModbusTag("CURRENT_L1",    RegisterType.INPUT,   1, 1, "Line current L1 (A)",       True, 0, 50, 0.1),
            ModbusTag("FREQUENCY",     RegisterType.INPUT,   2, 1, "Grid frequency (Hz)",       True, 49, 51, 0.01),
            ModbusTag("POWER_KW",      RegisterType.INPUT,   3, 1, "Active power (kW)",         True, 0, 100, 0.01),
            ModbusTag("TEMPERATURE",   RegisterType.INPUT,   4, 1, "Panel temp (°C)",           True, 0, 65, 0.1),
            ModbusTag("SPEED_REF",     RegisterType.HOLDING, 0, 1, "Motor speed setpoint (Hz)", True, 0, 60),
        ]
        self._tags = defaults
        self._refresh_table()
        self.tags_changed.emit(self._tags)

    def _refresh_table(self):
        self.table.setRowCount(0)
        for tag in self._tags:
            r = self.table.rowCount()
            self.table.insertRow(r)
            cells = [
                tag.name,
                tag.register_type.value,
                str(tag.address),
                str(tag.unit_id),
                tag.description,
                str(tag.scale_factor),
                str(tag.offset),
                "ON" if tag.alarm_enabled else "OFF",
                str(tag.alarm_min) if tag.alarm_min is not None else "—",
                str(tag.alarm_max) if tag.alarm_max is not None else "—",
            ]
            for c, val in enumerate(cells):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if c == 0:
                    item.setForeground(QColor("#00c8ff"))
                if c == 7 and val == "ON":
                    item.setForeground(QColor("#ffaa00"))
                self.table.setItem(r, c, item)

    def _add_tag(self):
        dlg = TagEditDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            tag = dlg.get_tag()
            if any(t.name == tag.name for t in self._tags):
                QMessageBox.warning(self, "Duplicate", f"Tag '{tag.name}' already exists.")
                return
            self._tags.append(tag)
            self._refresh_table()
            self.tags_changed.emit(self._tags)

    def _edit_tag(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self._tags):
            return
        dlg = TagEditDialog(tag=self._tags[row], parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self._tags[row] = dlg.get_tag()
            self._refresh_table()
            self.tags_changed.emit(self._tags)

    def _remove_tag(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self._tags):
            return
        name = self._tags[row].name
        if QMessageBox.question(self, "Remove Tag",
            f"Remove tag '{name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        ) == QMessageBox.StandardButton.Yes:
            self._tags.pop(row)
            self._refresh_table()
            self.tags_changed.emit(self._tags)

    def get_tags(self) -> list:
        return self._tags


class TagEditDialog(QDialog):
    def __init__(self, tag: ModbusTag = None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Tag Configuration")
        self.setMinimumWidth(420)
        self._build_ui()
        if tag:
            self._populate(tag)

    def _build_ui(self):
        self.setStyleSheet(self.parent().styleSheet() if self.parent() else "")
        lay = QVBoxLayout(self)
        lay.setSpacing(10)
        form = QFormLayout()
        form.setSpacing(8)

        def lbl(t):
            l = QLabel(t)
            l.setStyleSheet("color:#3a5878; font-size:9px; letter-spacing:2px;")
            return l

        self.fName    = QLineEdit()
        self.fDesc    = QLineEdit()
        self.fType    = QComboBox(); self.fType.addItems(REG_TYPES)
        self.fAddr    = QSpinBox(); self.fAddr.setRange(0, 65535)
        self.fUnit    = QSpinBox(); self.fUnit.setRange(1, 247); self.fUnit.setValue(1)
        self.fScale   = QDoubleSpinBox(); self.fScale.setRange(-9999, 9999); self.fScale.setValue(1.0); self.fScale.setDecimals(4)
        self.fOffset  = QDoubleSpinBox(); self.fOffset.setRange(-9999, 9999); self.fOffset.setValue(0.0); self.fOffset.setDecimals(4)
        self.fAlarm   = QCheckBox("Enable alarm thresholds")
        self.fMin     = QDoubleSpinBox(); self.fMin.setRange(-999999, 999999); self.fMin.setDecimals(2)
        self.fMax     = QDoubleSpinBox(); self.fMax.setRange(-999999, 999999); self.fMax.setValue(100); self.fMax.setDecimals(2)

        form.addRow(lbl("TAG NAME"),        self.fName)
        form.addRow(lbl("DESCRIPTION"),     self.fDesc)
        form.addRow(lbl("REGISTER TYPE"),   self.fType)
        form.addRow(lbl("ADDRESS"),         self.fAddr)
        form.addRow(lbl("UNIT ID"),         self.fUnit)
        form.addRow(lbl("SCALE FACTOR"),    self.fScale)
        form.addRow(lbl("OFFSET"),          self.fOffset)
        form.addRow(lbl("ALARM"),           self.fAlarm)
        form.addRow(lbl("ALARM MIN"),       self.fMin)
        form.addRow(lbl("ALARM MAX"),       self.fMax)
        lay.addLayout(form)

        btns = QHBoxLayout()
        ok = QPushButton("SAVE"); ok.setObjectName("btnConnect"); ok.clicked.connect(self._validate)
        ca = QPushButton("CANCEL"); ca.setObjectName("btnSecondary"); ca.clicked.connect(self.reject)
        btns.addWidget(ok); btns.addWidget(ca)
        lay.addLayout(btns)

    def _populate(self, tag: ModbusTag):
        self.fName.setText(tag.name)
        self.fDesc.setText(tag.description)
        idx = [r.value for r in RegisterType].index(tag.register_type.value)
        self.fType.setCurrentIndex(idx)
        self.fAddr.setValue(tag.address)
        self.fUnit.setValue(tag.unit_id)
        self.fScale.setValue(tag.scale_factor)
        self.fOffset.setValue(tag.offset)
        self.fAlarm.setChecked(tag.alarm_enabled)
        self.fMin.setValue(tag.alarm_min or 0.0)
        self.fMax.setValue(tag.alarm_max or 100.0)

    def _validate(self):
        if not self.fName.text().strip():
            QMessageBox.warning(self, "Required", "Tag name cannot be empty.")
            return
        self.accept()

    def get_tag(self) -> ModbusTag:
        reg_map = {r.value: r for r in RegisterType}
        return ModbusTag(
            name          = self.fName.text().strip().upper().replace(" ", "_"),
            register_type = reg_map[self.fType.currentText()],
            address       = self.fAddr.value(),
            unit_id       = self.fUnit.value(),
            description   = self.fDesc.text().strip(),
            alarm_enabled = self.fAlarm.isChecked(),
            alarm_min     = self.fMin.value() if self.fAlarm.isChecked() else None,
            alarm_max     = self.fMax.value() if self.fAlarm.isChecked() else None,
            scale_factor  = self.fScale.value(),
            offset        = self.fOffset.value(),
        )
