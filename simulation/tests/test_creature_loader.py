from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree

from simulation.loaders.application_loader import ApplicationLoader
from simulation.loaders.map_factory import MapFactory
from simulation.model.creature import Creature
from simulation.simulator import Simulator


root = Path(__file__).resolve().parents[2]

source = """creature Eldian
faction eldia
health 100
vision 4
lifespan 200

start:
    move(1, 0, 1)
    goto start
"""


with TemporaryDirectory() as directory:

    folder = Path(directory)

    # Copiar los recursos existentes

    for name in ("terrains", "objects"):

        copytree(root / name, folder / name)

    copytree(Path(__file__).resolve().parent / "fixtures" / "maps", folder / "maps")

    creatures = folder / "creatures"

    creatures.mkdir()


    # 1. Archivo valido

    (creatures / "eldian.ins").write_text(
        source,
        encoding="utf-8-sig"
    )


    # 2. Error lexico

    (creatures / "bad_lexer.ins").write_text(
        source.replace(
            "move(1, 0, 1)",
            "move(1, 0, 3w0)"
        ),
        encoding="utf-8"
    )


    # 3. Error sintactico

    (creatures / "bad_parser.ins").write_text(
        source.replace("vision 4", "vision 0"),
        encoding="utf-8"
    )


    # 4. Error semantico

    (creatures / "bad_semantic.ins").write_text(
        source.replace("goto start", "goto missing"),
        encoding="utf-8"
    )


    # 5. Cargar los archivos

    loader = ApplicationLoader(str(folder))

    loader.load()

    assert len(loader.species) == 1

    assert len(loader.errors) == 3


    for filename in (
        "bad_lexer.ins",
        "bad_parser.ins",
        "bad_semantic.ins"
    ):

        assert any(
            filename in error
            for error in loader.errors
        )


    # 6. Comprobar la especie cargada

    species = loader.species[0]

    assert species.name == "Eldian"
    assert species.faction == "eldia"
    assert species.initial_health == 100
    assert species.vision == 4
    assert species.lifespan == 200

    assert species.program is not None


    # 7. Ejecutar una criatura cargada desde el archivo

    plain = next(
        m for m in loader.maps
        if m.name == "Plain with rocks"
    )

    world = MapFactory(loader.catalog).create_world(
        plain
    )

    simulator = Simulator(
        world,
        seed=42,
        language_catalog=loader.compiler.catalog
    )

    creature = Creature(species)

    world.place_creature(creature, 0, 0)

    simulator.advance_tick()

    assert (creature.x, creature.y) == (1, 0)

    assert creature.health == 99

    assert creature.age == 1


    # 8. Comprobar que recargar no duplica especies

    loader.load()

    assert len(loader.species) == 1

    assert len(loader.errors) == 3


print("Creature loader tests passed")
