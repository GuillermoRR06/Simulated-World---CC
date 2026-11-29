import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication,
    QMessageBox,
)

from simulation.loaders.application_loader import (
    ApplicationLoader,
)
from simulation.loaders.map_factory import (
    MapFactory,
)
from simulation.simulator import Simulator

from .main_window import MainWindow
from .simulation_controller import (
    SimulationController,
)

from .theme import apply_theme

def main() -> int:
    app = QApplication(sys.argv)
    apply_theme(app)

    root_path = (
        Path(__file__).resolve().parents[1]
    )

    loader = ApplicationLoader(
        str(root_path)
    )

    loader.load()

    if not loader.maps:
        details = "\n".join(loader.errors)

        QMessageBox.critical(
            None,
            "No hay mapas disponibles",
            "Revisa los archivos de terrains, "
            "objects y maps.\n\n" + details,
        )

        return 1

    map_factory = MapFactory(
        loader.catalog
    )

    try:
        world = map_factory.create_world(
            loader.maps[0]
        )

    except ValueError as error:
        details = "\n".join(
            loader.errors + [str(error)]
        )

        QMessageBox.critical(
            None,
            "No se pudo crear el mundo",
            details,
        )

        return 1

    simulator = Simulator(
        world,
        seed=42,
        language_catalog=loader.compiler.catalog
    )

    controller = SimulationController(
        simulator,
        map_factory,
        loader.maps[0],
        seed=42
    )



    window = MainWindow(
        controller,
        loader.maps,
        loader.species
    )

    controller.report_event(
        f"Mapas disponibles: {len(loader.maps)}"
    )
    
    controller.report_event(
        f"Mapa inicial: {loader.maps[0].name}"
    )

    controller.report_event(
        f"Especies disponibles: {len(loader.species)}"
    )
    
    for error in loader.errors:
    
        controller.report_event(
            f"ERROR DE CARGA: {error}"
        )


    window.show()

    if loader.errors:
        QMessageBox.warning(
            window,
            "Algunos archivos no se pudieron cargar",
            "\n".join(loader.errors),
        )

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())