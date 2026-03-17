"""
ui/alarms_tab.py
Alarm viewer — active alarms, acknowledgement, history log.
"""

import time
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLabel, QHeaderView, QAbstractItemView, QFrame
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor

from core.modbus_client import AlarmEvent


class AlarmsTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._alarms: list[AlarmEvent] = []
        self._build_ui()

    def _build_ui(self):
        lay = QVBoxLayout(self)
        lay.setSpacing(10)
        lay.setContentsMargins(12, 12, 12, 12)

        # Header row
        hdr = QHBoxLayout()
        title = QLabel("ACTIVE ALARMS & EVENT LOG")
        title.setObjectName("sectionLabel")
        hdr.addWidget(title)
        hdr.addStretch()

        self.alarmCount = QLabel("0 ACTIVE")
        self.alarmCount.setObjectName("alarmBadge")
        hdr.addWidget(self.alarmCount)

        btn_ack = QPushButton("✓ ACK SELECTED")
        btn_ack.setObjectName("btnWarning")
        btn_ack.clicked.connect(self._ack_selected)
        hdr.addWidget(btn_ack)

        btn_ackall = QPushButton("✓ ACK ALL")
        btn_ackall.setObjectName("btnSecondary")
        btn_ackall.clicked.connect(self._ack_all)
        hdr.addWidget(btn_ackall)

        btn_clear = QPushButton("🗑 CLEAR LOG")
        btn_clear.setObjectName("btnSecondary")
        btn_clear.clicked.connect(self._clear)
        hdr.addWidget(btn_clear)

        lay.addLayout(hdr)

        # Alarm table
        cols = ["TIME", "TAG", "MESSAGE", "VALUE", "STATUS"]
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
        lay.addWidget(self.table)

        # Legend
        legend = QHBoxLayout()
        for color, text in [("#ff4444","ACTIVE UNACK"), ("#ffaa00","ACTIVE ACKED"), ("#3a6050","CLEARED")]:
            dot = QLabel("●")
            dot.setStyleSheet(f"color:{color}; font-size:14px;")
            lbl = QLabel(text)
            lbl.setStyleSheet("color:#2a4050; font-size:9px; letter-spacing:2px; margin-right:16px;")
            legend.addWidget(dot)
            legend.addWidget(lbl)
        legend.addStretch()
        lay.addLayout(legend)

    def add_alarm(self, event: AlarmEvent):
        """Called from main window when a new alarm fires."""
        self._alarms.append(event)
        self._refresh()

    def sync_alarms(self, alarm_log: list):
        """Sync full alarm log from engine."""
        self._alarms = list(alarm_log)
        self._refresh()

    def _refresh(self):
        self.table.setRowCount(0)
        active = 0
        for ev in reversed(self._alarms):
            r = self.table.rowCount()
            self.table.insertRow(r)
            ts = time.strftime("%H:%M:%S", time.localtime(ev.timestamp))
            status = "ACKED" if ev.acknowledged else "ACTIVE"
            cells = [ts, ev.tag_name, ev.message, f"{ev.value:.3f}", status]
            for c, val in enumerate(cells):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(r, c, item)

            # Row color
            if not ev.acknowledged:
                active += 1
                color = QColor("#1a0505")
                fg    = QColor("#ff4444")
            else:
                color = QColor("#050d08")
                fg    = QColor("#3a6050")

            for c in range(self.table.columnCount()):
                item = self.table.item(r, c)
                if item:
                    item.setBackground(color)
                    item.setForeground(fg)

        label = f"{active} ACTIVE" if active else "0 ACTIVE"
        self.alarmCount.setText(label)
        self.alarmCount.setStyleSheet(
            f"background-color:{'#330000' if active else '#051508'};"
            f"color:{'#ff4444' if active else '#00ff88'};"
            f"border:1px solid {'#ff4444' if active else '#00ff88'};"
            f"border-radius:3px; padding:2px 8px; font-size:10px; font-weight:bold; letter-spacing:1px;"
        )

    def _ack_selected(self):
        rows = set(i.row() for i in self.table.selectedIndexes())
        idxs = sorted(rows, reverse=True)
        # Map displayed row (reversed) to alarm_log index
        total = len(self._alarms)
        for r in idxs:
            alarm_idx = total - 1 - r
            if 0 <= alarm_idx < total:
                self._alarms[alarm_idx].acknowledged = True
        self._refresh()

    def _ack_all(self):
        for ev in self._alarms:
            ev.acknowledged = True
        self._refresh()

    def _clear(self):
        self._alarms.clear()
        self._refresh()
