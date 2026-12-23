"""Presentación de especies y recuento de criaturas vivas por facción."""
from collections import Counter

from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QAbstractItemView, QGroupBox, QListWidget, QListWidgetItem,
    QStyle, QStyledItemDelegate, QVBoxLayout,
)


def faction_label(name):
    return {"eldia": "Eldia", "marley": "Marley", "titans": "Titanes"}.get(name, name)


def faction_color(name):
    # Los mismos tres colores que en el minimapa.
    return {"eldia": "#7CB9E8", "marley": "#E0D4AE",
            "titans": "#E08060"}.get(name, "#B89ADD")


def line(painter, rect, text, color, size, bold=False, right=False):
    font = QFont("Inter")
    font.setPixelSize(size)
    font.setBold(bold)
    painter.setFont(font)
    painter.setPen(QColor(color))
    align = Qt.AlignmentFlag.AlignRight if right else Qt.AlignmentFlag.AlignLeft
    text = painter.fontMetrics().elidedText(text, Qt.TextElideMode.ElideRight, rect.width())
    painter.drawText(rect, align | Qt.AlignmentFlag.AlignVCenter, text)


class UnitCards(QStyledItemDelegate):
    """Conserva la selección por teclado y ratón del QListWidget original."""

    def paint(self, painter, option, index):
        species = index.data(Qt.ItemDataRole.UserRole)
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        hover = bool(option.state & QStyle.StateFlag.State_MouseOver)
        enabled = bool(option.state & QStyle.StateFlag.State_Enabled)
        painter.save()
        try:
            r = option.rect.adjusted(0, 2, -1, -2)
            painter.setClipRect(r)
            painter.setRenderHint(painter.RenderHint.Antialiasing)
            if not enabled:
                painter.setOpacity(0.75)
            active = enabled and selected
            painter.setPen(QColor("#CFAF73" if active else "#344D5A"))
            painter.setBrush(QColor("#25453E" if active else
                                    "#253E4C" if enabled and hover else "#192C38"))
            painter.drawRoundedRect(r.adjusted(1, 1, -1, -1), 5, 5)
            accent = faction_color(species.faction)
            painter.fillRect(r.left()+2, r.top()+7, 3, r.height()-14, QColor(accent))
            icon = index.data(Qt.ItemDataRole.DecorationRole)
            if icon is not None:
                icon.paint(painter, QRect(r.left()+8, r.center().y()-22, 44, 44))
            else:
                line(painter, QRect(r.left()+23, r.top(), 25, r.height()),
                     species.name[:1], accent, 18, True)
            x, y = r.left()+57, r.center().y()
            width = max(1, r.width()-63)
            line(painter, QRect(x, y-24, width, 18), species.name, "#FFF1D1", 14, True)
            line(painter, QRect(x, y-6, width, 15), faction_label(species.faction), accent, 12)
            line(painter, QRect(x, y+10, width, 15),
                 f"{species.initial_health} PV    Visión {species.vision}", "#C6D6DD", 12)
        finally:
            painter.restore()


class FactionRows(QStyledItemDelegate):
    def paint(self, painter, option, index):
        name, count, total = index.data(Qt.ItemDataRole.UserRole)
        r = option.rect
        y = r.center().y()
        bar_x = r.left() + int(r.width() * 0.38)
        bar_width = max(1, r.right() - bar_x - 42)
        painter.save()
        try:
            painter.setClipRect(r)
            line(painter, QRect(r.x(), r.y(), bar_x-r.x()-5, r.height()),
                 faction_label(name), "#E3EBEC", 12)
            painter.fillRect(bar_x, y-2, bar_width, 5, QColor("#304550"))
            if count:
                painter.fillRect(bar_x, y-2, max(1, round(bar_width*count/total)),
                                 5, QColor(faction_color(name)))
            line(painter, QRect(r.right()-40, r.y(), 40, r.height()),
                 str(count), "#F1D397", 13, True, True)
        finally:
            painter.restore()


class PopulationPanel(QGroupBox):
    def __init__(self, species):
        super().__init__("Población por facción")
        self.factions = list(dict.fromkeys(s.faction for s in species))
        self.rows = QListWidget()
        self.rows.setObjectName("factionRows")
        self.rows.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.rows.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.rows.setItemDelegate(FactionRows(self.rows))
        self.rows.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.rows.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(9, 4, 9, 5)
        layout.addWidget(self.rows)
        self.counts = None

    def refresh(self, creatures):
        counts = Counter(c.species.faction for c in creatures if c.is_alive())
        total = sum(counts.values())
        if counts == self.counts:
            return total

        self.counts = counts
        for faction in counts:
            if faction not in self.factions:
                self.factions.append(faction)

        while self.rows.count() < len(self.factions):
            item = QListWidgetItem()
            item.setSizeHint(QSize(0, 22))
            self.rows.addItem(item)
        self.rows.setFixedHeight(22 * min(4, max(1, len(self.factions))))
        for i, faction in enumerate(self.factions):
            item = self.rows.item(i)
            count = counts[faction]
            item.setData(Qt.ItemDataRole.UserRole, (faction, count, total))
            description = f"{faction_label(faction)}: {count} de {total}"
            item.setText(description)
            item.setToolTip(description)
        return total
