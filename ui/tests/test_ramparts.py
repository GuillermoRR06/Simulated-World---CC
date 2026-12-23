"""Pruebas de máscaras, brechas y visibilidad de las unidades."""
import os
from PySide6.QtWidgets import QApplication
from simulation.model.creature import Creature
from simulation.model.species import Species
from simulation.model.terrain import Terrain
from simulation.model.world import World
from simulation.model.world_object import WorldObject
from ui.ramparts import paint, key, low_sections
from ui.world_view import WorldView
from ui.terrain_autotile import E, W


def test_ramparts():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    for name in ("wall", "gate", "tower"):
        for mask in range(16):
            image = paint(name, mask, 0, "", False, 40)
            assert image.width() == 40 and image.height() >= 40
            assert paint(name, mask, 0, "", True, 40).height() == 40
    world = World(10, 8, Terrain("Grass", ".", 100, 2))
    for x in range(8):
        name = "Gate" if x in (4, 5) else "Tower" if x == 1 else "Wall"
        world.get_cell(x, 3).place_object(WorldObject(name, name[0], 200))
    for y in (5, 6):
        world.get_cell(8, y).place_object(WorldObject("Gate", "G", 250))
    low = low_sections(world)
    for x, y, expected in [(4, 3, "left"), (5, 3, "right"), (8, 5, "top"), (8, 6, "bottom")]:
        assert key(world, world.get_cell(x, y).world_object, x, y, low)[3] == expected
    view = WorldView(world)
    actor = Creature(Species("Eldian", "eldia", 100, 4, 200))
    world.place_creature(actor, 1, 2)
    view.draw_world()
    tower = view._object_items[1, 3][1]
    assert tower.opacity() < 1 and world.get_cell(1, 3).is_occupied()
    world.move_creature(actor, 2, 2)
    view.draw_world()
    assert tower.opacity() == 1
    assert view._object_visual_names[2, 3][1] == E | W
    world.get_cell(3, 3).remove_object()
    world.get_cell(5, 3).remove_object()
    view.draw_world()
    assert (3, 3) not in view._object_items
    assert view._object_visual_names[2, 3][1] == W
    assert view._object_visual_names[4, 3][3] == ""
    assert world.get_cell(4, 3).world_object.resource == 200
    view.close()
    app.processEvents()


if __name__ == "__main__":
    test_ramparts()
