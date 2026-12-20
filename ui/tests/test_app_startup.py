"""Comprueba que se puede construir la interfaz y avanzar un tick sin pantalla."""

import os
from pathlib import Path

from PySide6.QtWidgets import QApplication, QGraphicsPixmapItem

from simulation.loaders.application_loader import ApplicationLoader
from simulation.loaders.map_factory import MapFactory
from simulation.simulator import Simulator
from ui.main_window import MainWindow
from ui.simulation_controller import SimulationController, SimulationState
from ui.theme import apply_theme


def test_app_startup():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    apply_theme(app)

    root = Path(__file__).resolve().parents[2]
    loader = ApplicationLoader(str(root))
    loader.load()

    assert not loader.errors, loader.errors
    assert loader.maps, "No maps loaded"
    assert loader.species, "No species loaded"

    initial_map = loader.maps[0]
    factory = MapFactory(loader.catalog)
    world = factory.create_world(initial_map)
    simulator = Simulator(
        world,
        seed=42,
        language_catalog=loader.compiler.catalog,
    )
    controller = SimulationController(simulator, factory, initial_map, seed=42)
    window = MainWindow(controller, loader.maps, loader.species)

    try:
        window.show()
        app.processEvents()
        assert window.isVisible()
        assert window.tick_label.text() == "Tick: 0"
        assert any(
            isinstance(item, QGraphicsPixmapItem) and not item.pixmap().isNull()
            for item in window.world_view.scene.items()
        ), "No map graphics rendered"

        window.step_button.click()
        app.processEvents()
        assert simulator.current_tick == 1
        assert controller.state == SimulationState.PAUSED
        assert window.tick_label.text() == "Tick: 1"
        assert not window.preparation_panel.isEnabled()
    finally:
        controller.timer.stop()
        window.close()
        app.processEvents()

    print("Application startup and step verified.")


if __name__ == "__main__":
    test_app_startup()
