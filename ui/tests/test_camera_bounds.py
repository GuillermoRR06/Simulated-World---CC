"""Comprueba que la cámara no puede mostrar áreas exteriores al terreno."""

import math
import os

from PySide6.QtCore import QPoint, QPointF, QRectF, Qt
from PySide6.QtGui import QWheelEvent
from PySide6.QtWidgets import QApplication

from simulation.model.terrain import Terrain
from simulation.model.world import World
from simulation.model.world_object import WorldObject
from ui.world_view import WorldView


def test_camera_bounds():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    grass = Terrain("Grass", ".", 100, 1)
    world = World(36, 24, grass)
    # Representa un sprite alto situado justo en el límite del mapa.
    world.get_cell(0, 0).place_object(WorldObject("Tree", "T", 100))
    view = WorldView(world)
    view.resize(1212, 732)
    view.show()
    app.processEvents()

    def wheel(delta):
        pos = view.viewport().rect().center()
        event = QWheelEvent(
            QPointF(pos),
            QPointF(view.viewport().mapToGlobal(pos)),
            QPoint(),
            QPoint(0, delta),
            Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
            Qt.ScrollPhase.NoScrollPhase,
            False,
        )
        QApplication.sendEvent(view.viewport(), event)
        app.processEvents()

    def assert_camera_inside():
        terrain = QRectF(
            0, 0, view.world.width * view.cell_size,
            view.world.height * view.cell_size
        )
        assert view.sceneRect() == terrain
        visible = view.mapToScene(view.viewport().rect()).boundingRect()
        # Las barras de Qt redondean su posición a píxeles enteros.
        # Admitir como máximo un píxel de incertidumbre en el borde.
        epsilon = 1.0 / view.transform().m11()
        assert terrain.adjusted(-epsilon, -epsilon, epsilon, epsilon).contains(visible), (
            terrain, visible
        )

    def check_pan_limits():
        horizontal = view.horizontalScrollBar()
        vertical = view.verticalScrollBar()
        for x in (horizontal.minimum(), horizontal.maximum()):
            for y in (vertical.minimum(), vertical.maximum()):
                horizontal.setValue(x)
                vertical.setValue(y)
                app.processEvents()
                assert_camera_inside()

    try:
        assert_camera_inside()
        # La cámara no depende del rectángulo de los sprites; un árbol o
        # un efecto puede sobresalir sin ampliar el área navegable.
        overflow = view.scene.addRect(-20, -20, 40, 40)
        assert overflow.sceneBoundingRect().top() < 0
        assert_camera_inside()
        wheel(-2400)
        assert math.isclose(view.transform().m11(), view._min_zoom)
        check_pan_limits()
        wheel(-120)
        assert math.isclose(view.transform().m11(), view._min_zoom)
        wheel(120)
        assert view.transform().m11() > view._min_zoom
        assert_camera_inside()

        # Pantallas con proporciones diferentes y cambios de tamaño.
        for width, height in ((1550, 830), (500, 1000), (420, 300)):
            view.resize(width, height)
            app.processEvents()
            assert_camera_inside()
            wheel(-2400)
            assert math.isclose(view.transform().m11(), view._min_zoom)
            check_pan_limits()

        # El mapa no se puede quedar pequeño al cambiar de mundo.
        view.set_world(World(4, 4, grass))
        app.processEvents()
        assert view._min_zoom > 1.0
        assert_camera_inside()
        view.reset_view()
        assert_camera_inside()
        wheel(120)
        assert view.transform().m11() > view._min_zoom
        check_pan_limits()
    finally:
        view.close()
        app.processEvents()

    print("Camera bounds tests passed.")


if __name__ == "__main__":
    test_camera_bounds()
