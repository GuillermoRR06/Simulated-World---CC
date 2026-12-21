"""Comprueba que se puede construir la interfaz y avanzar un tick sin pantalla."""

import os
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QGraphicsPixmapItem, QMessageBox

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
        assert window.tick_label.text() == "Tick: 000000"
        assert any(
            isinstance(item, QGraphicsPixmapItem) and not item.pixmap().isNull()
            for item in window.world_view.scene.items()
        ), "No map graphics rendered"

        assert window.map_label.text() == initial_map.name
        assert window.start_button.text() == "Iniciar"
        assert window.population_label.text() == "0 criaturas vivas"
        assert not window.population_panel.counts
        for i, speed in enumerate(window.SPEEDS):
            window.speed_slider.setValue(i)
            assert controller.timer.interval() == round(1000 / speed)
        window.speed_slider.setValue(0)
        window.step_button.click()
        app.processEvents()
        assert simulator.current_tick == 1
        assert controller.state == SimulationState.PAUSED
        assert window.tick_label.text() == "Tick: 000001"
        assert not window.preparation_panel.isEnabled()
        assert window.start_button.text() == "Reanudar"
        window.start_button.click()
        assert controller.timer.isActive()
        assert not window.step_button.isEnabled()
        assert window.start_button.text() == "Pausar"
        window.start_button.click()
        assert not controller.timer.isActive()
        assert window.step_button.isEnabled()
        window.start_button.click()

        def answer(role):
            stopped = []

            def respond():
                box = app.activeModalWidget()
                if isinstance(box, QMessageBox):
                    stopped.append(not controller.timer.isActive())
                    for button in box.buttons():
                        if box.buttonRole(button) == role:
                            button.click()
                            return
                    box.reject()

            QTimer.singleShot(0, respond)
            window.reset_button.click()
            assert stopped == [True]

        answer(QMessageBox.ButtonRole.RejectRole)
        assert controller.timer.isActive()
        assert controller.simulator.current_tick == 1
        answer(QMessageBox.ButtonRole.DestructiveRole)
        assert not controller.timer.isActive()
        assert controller.state == SimulationState.PREPARATION
        assert window.tick_label.text() == "Tick: 000000"
        assert window.preparation_panel.isEnabled()

        x, y = next((x, y) for y, row in enumerate(controller.simulator.world.grid)
                    for x, cell in enumerate(row) if not cell.is_occupied())
        panel = window.preparation_panel
        panel.mode_combo.setCurrentIndex(panel.mode_combo.findData("place"))
        window._cell_clicked(x, y)
        assert window.population_label.text() == "1 criatura viva"
        assert window.population_panel.counts == {panel.selected_species().faction: 1}
        panel.mode_combo.setCurrentIndex(panel.mode_combo.findData("remove"))
        window._cell_clicked(x, y)
        assert window.population_label.text() == "0 criaturas vivas"
        assert not window.population_panel.counts
        first = panel.selected_species()
        log = window.log_panel
        log.clear()
        former = controller.place_creature(first, x, y)
        event = log.view.topLevelItem(0)
        log.view.itemClicked.emit(event, 2)
        assert window.selected_creature is former
        controller.remove_creature(x, y)
        replacement = controller.place_creature(first, x, y)
        log.view.itemClicked.emit(event, 2)
        assert window.selected_creature is None
        controller.remove_creature(x, y)
        creature = controller.place_creature(first, x, y)
        assert window.population_panel.counts == {first.faction: 1}
        creature.runtime_state = None  # Aislar el envejecimiento del comportamiento Instinct.
        window._selection_changed(creature)
        assert window.creature_inspector.pages.currentIndex() == 1
        creature.age = first.lifespan - 1
        window.step_button.click()
        assert window.creature_inspector.pages.currentIndex() == 0
        assert not window.population_panel.counts
        controller.reset()
        assert not window.population_panel.counts
    finally:
        controller.timer.stop()
        window.close()
        app.processEvents()

    print("Application startup and step verified.")


if __name__ == "__main__":
    test_app_startup()
