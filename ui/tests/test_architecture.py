"""Verifica distribución, caché y estabilidad de edificios al retirar objetos."""
import os
from random import getstate

from PySide6.QtWidgets import QApplication

from simulation.model.terrain import Terrain
from simulation.model.world import World
from simulation.model.world_object import WorldObject
from ui.architecture import plan, SCALES, VARIANTS
from ui.world_view import WorldView


def test_architecture():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    world = World(8, 5, Terrain("Grass", ".", 100, 2))
    for y, row in enumerate(world.grid):
        for cell in row:
            cell.place_object(WorldObject("House" if y < 4 else "Supplies", "H", 150))
    state = getstate()
    layout = plan(world, 71)
    assert state == getstate()
    assert layout == plan(world, 71) and layout != plan(world, 70)
    assert set(layout.values()) == set(SCALES) | {"house"}
    for (kind, x, y), name in layout.items():
        assert name in VARIANTS[kind]
        assert name != layout.get((kind, x-1, y))
        assert name != layout.get((kind, x, y-1))
    view = WorldView(world)
    for name in SCALES:
        image = view.assets.get("object", name, 64)
        assert not image.isNull() and image.hasAlphaChannel()
        assert image is view.assets.get("object", name, 64)
    before = dict(view._object_visual_names)
    world.get_cell(1, 1).remove_object()
    view.draw_world()
    del before[1, 1]
    assert view._object_visual_names == before
    for x, y in before:
        obj = world.get_cell(x, y).world_object
        assert obj.name in ("House", "Supplies") and obj.resource == 150
    view.set_world(World(2, 3, Terrain("Grass", ".", 100, 2)))
    assert not view._architecture
    view.close()
    app.processEvents()


if __name__ == "__main__":
    test_architecture()
