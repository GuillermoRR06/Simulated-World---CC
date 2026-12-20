"""Prueba la cámara con eventos de rueda convencionales y de precisión."""

import math
import os

from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QWheelEvent
from PySide6.QtWidgets import QApplication

from simulation.model.terrain import Terrain
from simulation.model.world import World
from ui.world_view import WorldView


def test_world_view_zoom():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    world = World(24, 20, Terrain("Grass", ".", 100, 1))
    view = WorldView(world)
    view.resize(640, 400)
    view.show()
    app.processEvents()

    def wheel(angle=0, pixels=0):
        pos = view.viewport().rect().center()
        event = QWheelEvent(
            QPointF(pos),
            QPointF(view.viewport().mapToGlobal(pos)),
            QPoint(0, pixels),
            QPoint(0, angle),
            Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
            Qt.ScrollPhase.NoScrollPhase,
            False,
        )
        QApplication.sendEvent(view.viewport(), event)
        app.processEvents()
        return view.transform().m11()

    try:
        assert math.isclose(wheel(angle=120), 1.2)
        assert math.isclose(wheel(angle=-120), 1.0)

        assert wheel(angle=12) > 1.0
        assert math.isclose(wheel(angle=-12), 1.0)

        # Un evento de precision que solo trae distancia en pixeles.
        assert wheel(pixels=40) > 1.0
        assert math.isclose(wheel(pixels=-40), 1.0)
        assert wheel(pixels=-40) < 1.0
        assert math.isclose(wheel(pixels=40), 1.0)

        # Si llegan las dos medidas, contamos el gesto una sola vez.
        assert math.isclose(wheel(angle=120, pixels=40), 1.2)
        assert math.isclose(wheel(angle=-120, pixels=-40), 1.0)

        assert math.isclose(wheel(angle=1200), view._max_zoom)
        assert wheel(angle=-120) < view._max_zoom
        assert math.isclose(wheel(angle=-2400), view._min_zoom)
        assert wheel(angle=120) > view._min_zoom

        view.reset_view()
        assert math.isclose(view.transform().m11(), 1.0)
        assert math.isclose(wheel(), 1.0)
    finally:
        view.close()
        app.processEvents()

    print("World view zoom tests passed.")


if __name__ == "__main__":
    test_world_view_zoom()
