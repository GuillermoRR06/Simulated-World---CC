"""Historial acotado. El filtro solo modifica la vista."""
from collections import deque
from pathlib import Path
from weakref import ref

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QFileDialog, QGroupBox, QHBoxLayout, QLabel,
    QMessageBox, QPushButton, QTreeWidget, QTreeWidgetItem, QVBoxLayout,
)

COLORS = {
    "Combate": "#FF9185", "Movimiento": "#B2C8D2",
    "Comunicación": "#80C8FD", "Nacimiento": "#87DBA4",
    "Muerte": "#FBA768", "Consumo": "#B9D98C",
    "Sistema": "#E4C487", "Error": "#FF809B",
}


class LogPanel(QGroupBox):
    inspect_requested = Signal(object)
    LIMIT = 1000

    def __init__(self):
        super().__init__("Registro de eventos")
        self.history = deque(maxlen=self.LIMIT)
        self.filter = QComboBox()
        self.filter.addItems(["Todos", *COLORS])
        self.follow = QCheckBox("Seguir")
        self.follow.setChecked(True)
        self.follow.setToolTip("Desmarca para leer el historial mientras avanza la simulación")
        self.count = QLabel()
        self.count.setToolTip("Eventos visibles / conservados. Se guardan los últimos 1000.")
        self.export_button = QPushButton("Exportar")
        self.export_button.setToolTip("Guardar los eventos del filtro actual en formato TXT")
        self.clear_button = QPushButton("Limpiar")
        toolbar = QHBoxLayout()
        toolbar.setSpacing(6)
        toolbar.addWidget(self.filter)
        toolbar.addWidget(self.count)
        toolbar.addStretch()
        for widget in (self.follow, self.export_button, self.clear_button):
            toolbar.addWidget(widget)

        self.view = QTreeWidget()
        self.view.setObjectName("eventFeed")
        self.view.setColumnCount(3)
        self.view.setHeaderHidden(True)
        self.view.setRootIsDecorated(False)
        self.view.setUniformRowHeights(True)
        self.view.setAlternatingRowColors(True)
        self.view.setColumnWidth(0, 100)
        self.view.setColumnWidth(1, 126)
        self.view.setFixedHeight(92)
        self.view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 3, 8, 5)
        layout.setSpacing(5)
        layout.addLayout(toolbar)
        layout.addWidget(self.view)
        self.view.itemClicked.connect(self._inspect)
        self.view.itemActivated.connect(self._inspect)
        self.filter.currentIndexChanged.connect(self._rebuild)
        self.follow.toggled.connect(self._update)
        self.clear_button.clicked.connect(self.clear)
        self.export_button.clicked.connect(self._export)
        self._update()

    def _matches(self, entry):
        return self.filter.currentIndex() == 0 or entry[1] == self.filter.currentText()

    def append_event(self, tick, kind, text, creature=None):
        if len(self.history) == self.LIMIT and self._matches(self.history[0]):
            self.view.takeTopLevelItem(0)
            first = self.view.topLevelItem(0)
            if first is not None:
                first.setForeground(0, QColor("#EAD29F"))
        entry = (tick, kind, " ".join(text.splitlines()), ref(creature) if creature else None)
        self.history.append(entry)
        if self._matches(entry):
            self._insert(entry)
        self._update()

    def _insert(self, entry):
        tick, kind, text, link = entry
        stamp = f"Tick {tick:06d}"
        previous = self.view.topLevelItem(self.view.topLevelItemCount() - 1)
        same = previous is not None and previous.toolTip(0) == stamp
        item = QTreeWidgetItem([stamp, kind, text])
        item.setToolTip(0, stamp)
        item.setToolTip(2, text + (" · Pulsa para inspeccionar" if link else ""))
        item.setForeground(0, QColor("#879EAB" if same else "#EAD29F"))
        item.setForeground(1, QColor(COLORS[kind]))
        item.setData(0, Qt.ItemDataRole.UserRole, link)
        self.view.addTopLevelItem(item)

    def _inspect(self, item, column):
        link = item.data(0, Qt.ItemDataRole.UserRole)
        if link is not None:
            self.inspect_requested.emit(link())

    def _update(self):
        visible = self.view.topLevelItemCount()
        self.count.setText(f"{visible} / {len(self.history)}")
        self.export_button.setEnabled(bool(visible))
        self.clear_button.setEnabled(bool(self.history))
        if self.follow.isChecked():
            self.view.scrollToBottom()

    def _rebuild(self):
        self.view.clear()
        for entry in self.history:
            if self._matches(entry):
                self._insert(entry)
        self._update()

    def clear(self):
        self.history.clear()
        self._rebuild()

    def export_text(self):
        return "".join(f"[Tick {e[0]:06d}] [{e[1]}] {e[2]}\n"
                       for e in self.history if self._matches(e))

    def _export(self):
        content = self.export_text()
        name, _ = QFileDialog.getSaveFileName(
            self, "Guardar eventos visibles", "instinct.txt", "Texto (*.txt)")
        if name:
            try:
                Path(name).write_text(content, encoding="utf-8")
            except OSError as error:
                QMessageBox.warning(self, "No se pudo guardar", str(error))
