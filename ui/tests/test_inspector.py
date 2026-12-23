"""Verifica el inspector sin modificar el comportamiento del simulador."""
import os
from PySide6.QtWidgets import QApplication
from simulation.model.creature import Creature
from simulation.model.species import Species
from simulation.model.terrain import Terrain
from simulation.model.world import World
from simulation.simulator import Simulator
from ui.creature_inspector import CreatureInspector


def test_inspector():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    world = World(8, 2, Terrain("Grass", ".", 100, 2))
    sim = Simulator(world, seed=42)
    observer = Creature(Species("Eldian", "eldia", 100, 4, 200))
    enemy = Creature(Species("Marleyan", "marley", 100, 4, 200))
    world.place_creature(observer, 0, 0)
    world.place_creature(Creature(observer.species), 1, 0)
    world.place_creature(enemy, 4, 1)
    panel = CreatureInspector()
    before = sim.rng.getstate()
    panel.show_creature(observer, sim)
    number = panel.number.text()
    assert "Marleyan" in panel.enemy.text() and "4 casillas" in panel.enemy.text()
    panel.show_creature(enemy, sim)
    assert panel.number.text() != number
    world.move_creature(enemy, 5, 1)
    observer.health = 25
    observer.age = 100
    panel.show_creature(observer, sim)
    assert panel.number.text() == number
    assert panel.enemy.text() == "Sin enemigos visibles"
    assert panel.health_bar.value() == 25 and panel.age_bar.value() == 50
    assert panel.health_bar.property("tone") == "#EB796B"
    assert before == sim.rng.getstate()
    observer.health = 120
    panel.show_creature(observer, sim)
    assert panel.health_bar.value() == 100 and panel.health_label.text() == "120 PV"
    panel.clear()
    assert not panel.enemy.text() and panel.pages.currentIndex() == 0
    panel.close()
    app.processEvents()


if __name__ == "__main__":
    test_inspector()
