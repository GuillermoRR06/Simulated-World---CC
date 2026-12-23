"""Vista táctica. La cámara y los efectos usan el mismo sistema de coordenadas."""
from collections import deque
from math import sin
from time import monotonic

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QRegion, QColor, QImage, QPainter, QPen
from PySide6.QtWidgets import QWidget

from .unit_panels import faction_color, faction_label
from .world_view import WorldView


PALETTE = {
    "wall": "#E6DBBF", "tower": "#FFF2C9", "gate": "#754528",
    "tree": "#193F34", "rock": "#5D6263", "house": "#B75536",
    "supplies": "#E3AE5D", "ruins": "#8C8271", "grass": "#738C53",
    "road": "#BEAF91", "farmland": "#CEA052", "devastated": "#726655",
    "forest": "#375D44", "water": "#5088AC", "sand": "#C8B27D",
}


class MiniMap(QWidget):
    def __init__(self, world_view: WorldView, species=()):
        super().__init__()
        self.world_view = world_view
        self.factions = list(dict.fromkeys(s.faction for s in species))
        self.setFixedHeight(124)
        self.setToolTip("Pulsa o arrastra para mover la cámara. Aro blanco: unidad seleccionada.")
        self.dragging = False
        self.alerts = deque(maxlen=48)
        self.timer = QTimer(self)
        self.timer.setInterval(50)
        self.timer.timeout.connect(self.sync_view)
        self._world = None
        self.refresh()

    def refresh(self):
        world = self.world_view.world
        if world is not self._world:
            self.alerts.clear()
            self.dragging = False
            self._world = world
            self.unsetCursor()
        self.image = QImage(world.width, world.height, QImage.Format.Format_RGB32)
        self.units = []
        for y, row in enumerate(world.grid):
            for x, cell in enumerate(row):
                obj = cell.world_object or cell.terrain
                color = PALETTE.get(obj.name.lower(), "#829184")
                self.image.setPixelColor(x, y, QColor(color))
                if cell.creature is not None:
                    self.units.append(cell.creature)
        self.sync_view()

    def show_events(self, actions):
        now = monotonic()
        for e in actions.combat_events:
            if e.action == "attack":
                self.alerts.append((now, e.target, "#FF6955"))
        for e in actions.communication_events:
            if e.action == "roar":
                self.alerts.append((now, e.origin, "#73D9FF"))
        self.sync_view()

    def sync_view(self):
        now = monotonic()
        while self.alerts and now - self.alerts[0][0] >= 0.9:
            self.alerts.popleft()
        if self.alerts or self.world_view.selected_creature is not None:
            if not self.timer.isActive():
                self.timer.start()
        else:
            self.timer.stop()
        self.update()

    def _map_rect(self):
        width = max(1, self.width() - 12 - (89 if self.width() >= 190 else 0))
        scale = min(width / self._world.width, (self.height() - 12) / self._world.height)
        w, h = self._world.width * scale, self._world.height * scale
        return QRectF(6 + (width - w) / 2, (self.height() - h) / 2, w, h)

    def _camera(self, area):
        v = self.world_view
        visible = v.mapToScene(v.viewport().rect()).boundingRect()
        scale = area.width() / (self._world.width * v.cell_size)
        return QRectF(area.left() + visible.left() * scale, area.top() + visible.top() * scale,
                      visible.width() * scale, visible.height() * scale).intersected(area)

    def paintEvent(self, event):
        p = QPainter(self)
        try:
            p.fillRect(self.rect(), QColor("#0D1921"))
            area = self._map_rect()
            p.drawImage(area, self.image)
            camera = self._camera(area)
            p.save()
            p.setClipRect(area)
            p.setClipRegion(p.clipRegion().subtracted(
                QRegion(camera.toAlignedRect())), Qt.ClipOperation.ReplaceClip)
            p.fillRect(area, QColor(3, 13, 24, 100))
            p.restore()
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setPen(QPen(QColor("#FFDF94"), 1.5))
            p.drawRect(camera)
            scale = area.width() / self._world.width

            def center(x, y):
                return area.topLeft() + QPointF((x + .5) * scale, (y + .5) * scale)

            p.save()
            p.setClipRect(area.adjusted(-3, -3, 3, 3))
            now = monotonic()
            for c in self.units:
                if c.x is None or c.y is None:
                    continue
                p.setPen(QPen(QColor("#0A141C"), 1))
                p.setBrush(QColor(faction_color(c.species.faction)))
                p.drawEllipse(center(c.x, c.y), 2.7, 2.7)
            p.setBrush(Qt.BrushStyle.NoBrush)
            for start, pos, color in self.alerts:
                t = min(1, (now - start) / .9)
                ink = QColor(color)
                ink.setAlphaF(1 - t)
                p.setPen(QPen(ink, 2))
                r = 4 + 11 * t
                p.drawEllipse(center(*pos), r, r)
            selected = self.world_view.selected_creature
            if selected and selected.x is not None and selected.y is not None:
                r = 6 + 1.3 * sin(now * 5)
                for ink, weight in (("#11202A", 3), ("#FFFFFF", 1.5)):
                    p.setPen(QPen(QColor(ink), weight))
                    p.drawEllipse(center(selected.x, selected.y), r, r)
            p.restore()
            if self.width() >= 190:
                self._legend(p)
        finally:
            p.end()

    def _legend(self, p):
        x = self.width() - 84
        font = p.font()
        font.setPixelSize(11)
        p.setFont(font)
        entries = [(faction_label(f), faction_color(f)) for f in self.factions[:3]]
        if len(self.factions) > 3:
            entries.append(("Otras", "#B89ADD"))
        entries.extend([("Ataque", "#FF6955"), ("Rugido", "#73D9FF")])
        for i, (label, color) in enumerate(entries):
            y = self.height() / 2 + (i - (len(entries) - 1) / 2) * 19
            p.setPen(QPen(QColor(color), 1.5))
            p.setBrush(Qt.BrushStyle.NoBrush if i >= len(entries)-2 else QColor(color))
            p.drawEllipse(QPointF(x+5, y), 3, 3)
            p.setPen(QColor("#DAE6E9"))
            text = p.fontMetrics().elidedText(label, Qt.TextElideMode.ElideRight, 66)
            p.drawText(QPointF(x+15, y+4), text)

    def _pan(self, point):
        area = self._map_rect()
        scale = self._world.width * self.world_view.cell_size / area.width()
        x = min(max(point.x() - area.left(), 0), area.width())
        y = min(max(point.y() - area.top(), 0), area.height())
        self.world_view.centerOn(x * scale, y * scale)
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._map_rect().contains(event.position()):
            self.dragging = True
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            self._pan(event.position())
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.dragging:
            self._pan(event.position())
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
            self.unsetCursor()
        super().mouseReleaseEvent(event)
