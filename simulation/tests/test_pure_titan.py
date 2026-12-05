from pathlib import Path

from instinct.src.compiler import Compiler

from simulation.model.creature import Creature
from simulation.model.species import Species
from simulation.model.terrain import Terrain
from simulation.model.world import World
from simulation.model.world_object import WorldObject
from simulation.simulator import Simulator


compiler = Compiler()

root = Path(__file__).resolve().parents[2]

program = compiler.Compile(
    (root / "creatures" / "pure_titans.ins").read_text(
        encoding="utf-8-sig"
    )
)

titan_species = Species(
    "PureTitan",
    "titans",
    200,
    5,
    300,
    program=program
)

human_species = Species(
    "Human", "eldia", 100, 4, 200
)


def scenario(enemy=None, titan_health=200):

    world = World(
        8, 8,
        Terrain("Grass", ".", 100, 2)
    )

    titan = Creature(titan_species)
    titan.health = titan_health

    world.place_creature(titan, 2, 2)

    human = None

    if enemy is not None:

        human = Creature(human_species)

        world.place_creature(human, *enemy)

    simulator = Simulator(
        world,
        seed=42,
        language_catalog=compiler.catalog
    )

    return simulator, titan, human


sim, titan, human = scenario(enemy=(5, 2))

sim.advance_tick()

assert (titan.x, titan.y) == (3, 2)

sim.advance_tick()

assert (titan.x, titan.y) == (4, 2)

sim.advance_tick()

assert human.health == 62

assert titan.health == 197

assert (titan.x, titan.y) == (4, 2)

sim, titan, human = scenario(
    enemy=(3, 3),
    titan_health=150
)

sim.advance_tick()

assert titan.health == 161

assert human.health == 64

sim, titan, human = scenario(enemy=(5, 2))

wall = WorldObject("Wall", "W", 80)

sim.world.get_cell(3, 2).place_object(wall)

sim.advance_tick()

assert wall.resource == 40

assert (titan.x, titan.y) == (2, 2)

sim.advance_tick()

assert sim.world.get_cell(3, 2).world_object is None

sim.advance_tick()

assert (titan.x, titan.y) == (3, 2)

sim, titan, _ = scenario()

for dx in (-1, 0, 1):

    for dy in (-1, 0, 1):

        if dx != 0 or dy != 0:

            sim.world.get_cell(
                2 + dx,
                2 + dy
            ).place_object(
                WorldObject("Wall", "W", 80)
            )

sim.advance_tick()

assert (titan.x, titan.y) == (2, 2)

assert titan.is_alive()

assert sim.events == []


print("Pure Titan behavior tests passed")