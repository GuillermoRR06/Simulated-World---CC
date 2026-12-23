"""El paisaje es reproducible, transitable y ajeno al azar de la simulación."""
import os
import random
from PySide6.QtWidgets import QApplication, QGraphicsScene
from simulation.model.terrain import Terrain
from simulation.model.world import World
from simulation.simulator import Simulator
from ui.ground_detail import add_ground_detail
from ui.world_view import WorldView


def test_ground_detail():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    world = World(17, 4, Terrain("Grass", ".", 100, 2))
    world.grid[0][1].terrain = Terrain("Road", "r", 100, 2)
    sim = Simulator(world, seed=42)
    state = sim.rng.getstate(), random.getstate()
    scene = QGraphicsScene()

    def draw(seed):
        scene.clear()
        add_ground_detail(scene, world, 40, seed)
        assert len(scene.items()) == 2
        assert scene.itemsBoundingRect().width() == 17 * 40
        return min(scene.items(), key=lambda item: item.x()).pixmap().toImage()

    original = draw(71)
    assert original == draw(71) and original != draw(72)
    assert original.pixelColor(36, 12).alpha() == 0
    assert state == (sim.rng.getstate(), random.getstate())
    assert all(not cell.is_occupied() for row in world.grid for cell in row)
    view = WorldView(world)
    layers = [item for item in view.scene.items() if item.zValue() == .15]
    assert len(layers) == 2
    sim.advance_tick()
    view.draw_world()
    assert all(item in view.scene.items() for item in layers)
    view.close()
    app.processEvents()


if __name__ == "__main__":
    test_ground_detail()
