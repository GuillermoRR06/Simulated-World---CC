"""Small resolution-independent marks for the INSTINCT interface."""
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap, QPolygonF


def mark(name: str, size: int = 16, color: str = "#E8E1D0") -> QPixmap:
    image = QPixmap(size * 2, size * 2)
    image.fill(Qt.GlobalColor.transparent)
    image.setDevicePixelRatio(2)
    painter = QPainter(image)
    try:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.scale(size / 24, size / 24)
        ink = QColor(color)
        painter.setPen(QPen(ink, 1.8, Qt.PenStyle.SolidLine,
                            Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        if name in ("play", "step", "pause"):
            painter.setBrush(ink)
            painter.setPen(Qt.PenStyle.NoPen)
            if name == "pause":
                for x in (5, 14):
                    painter.drawRect(x, 4, 5, 16)
            else:
                x = 4 if name == "step" else 6
                painter.drawPolygon(QPolygonF([QPointF(x, 3), QPointF(x+13, 12),
                                               QPointF(x, 21)]))
                if name == "step":
                    painter.drawRect(18, 4, 3, 16)
        elif name == "reset":
            painter.drawArc(4, 4, 16, 16, 145 * 16, -295 * 16)
            painter.drawPolyline(QPolygonF([QPointF(3, 3), QPointF(3, 9), QPointF(9, 9)]))
        elif name == "center":
            painter.drawEllipse(4, 4, 16, 16)
            for _ in range(4):
                painter.drawLine(12, 1, 12, 6)
                painter.translate(12, 12)
                painter.rotate(90)
                painter.translate(-12, -12)
            painter.drawPoint(12, 12)
        elif name == "compass":
            painter.setPen(QPen(ink, 0.4))
            painter.drawEllipse(QPointF(12, 12), 8.5, 8.5)
            painter.drawEllipse(QPointF(12, 12), 7.6, 7.6)
            painter.translate(12, 12)
            for i in range(8):
                length = 11 if i % 2 == 0 else 6
                painter.setBrush(ink)
                painter.drawPolygon(QPolygonF([QPointF(0, -length), QPointF(-1.4, -1.4),
                                               QPointF(0, 0)]))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawLine(QPointF(0, -length), QPointF(1.4, -1.4))
                painter.rotate(45)
    finally:
        painter.end()
    return image


def button_icon(name: str, color: str = "#E8E1D0") -> QIcon:
    return QIcon(mark(name, color=color))
