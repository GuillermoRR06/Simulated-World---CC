"""Navegación y efectos del minimapa sin depender de una pantalla."""
import os
from types import SimpleNamespace
from PySide6.QtCore import Qt, QPointF, QEvent
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QApplication
from simulation.model.terrain import Terrain
from simulation.model.world import World
from simulation.model.creature import Creature
from simulation.model.species import Species
from ui.minimap import MiniMap
from ui.world_view import WorldView


def test_minimap():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    grass = Terrain("Grass", ".", 100, 2)
    world = World(36, 24, grass)
    species = Species("Eldian", "eldia", 100, 4, 200)
    unit = Creature(species)
    world.place_creature(unit, 12, 8)
    view = WorldView(world)
    view.resize(500, 300)
    view.show()
    mini = MiniMap(view, [species])
    mini.resize(280, 124)
    mini.show()
    app.processEvents()
    view.scale(2, 2)
    area = mini._map_rect()
    left = Qt.MouseButton.LeftButton

    def send(kind, pos, button=left):
        buttons = Qt.MouseButton.NoButton if kind == QEvent.Type.MouseButtonRelease else left
        event = QMouseEvent(kind, pos, pos, button, buttons, Qt.KeyboardModifier.NoModifier)
        app.sendEvent(mini, event)

    send(QEvent.Type.MouseButtonPress, QPointF(0, 0))
    assert not mini.dragging
    send(QEvent.Type.MouseButtonPress, area.center())
    assert mini.dragging
    assert (mini._camera(area).center() - area.center()).manhattanLength() < 2
    send(QEvent.Type.MouseMove, area.bottomRight() + QPointF(40, 40), Qt.MouseButton.NoButton)
    camera = mini._camera(area)
    assert abs(camera.right() - area.right()) < 1
    assert abs(camera.bottom() - area.bottom()) < 1
    send(QEvent.Type.MouseButtonRelease, area.bottomRight())
    assert not mini.dragging
    view.selected_creature = unit
    mini.sync_view()
    assert mini.timer.isActive()
    actions = SimpleNamespace(
        combat_events=[SimpleNamespace(action="attack", target=(1, 2))],
        communication_events=[SimpleNamespace(action="roar", origin=(3, 4))])
    mini.show_events(actions)
    assert len(mini.alerts) == 2
    assert not mini.grab().isNull()
    view.selected_creature = None
    for i, (start, pos, color) in enumerate(list(mini.alerts)):
        mini.alerts[i] = (start - 1, pos, color)
    mini.sync_view()
    assert not mini.alerts and not mini.timer.isActive()
    mini.show_events(actions)
    view.set_world(World(10, 15, grass))
    mini.refresh()
    assert not mini.units and not mini.alerts and mini.image.width() == 10
    mini.close()
    view.close()


if __name__ == "__main__":
    test_minimap()
