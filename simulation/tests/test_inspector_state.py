from random import Random

from instinct.src.compiler import Compiler

from simulation.model.creature import Creature
from simulation.model.species import Species
from simulation.model.terrain import Terrain
from simulation.model.world import World
from simulation.simulator import Simulator


compiler = Compiler()

source = """creature Observer
faction test
health 100
vision 4
lifespan 200
start:
    old_x = x
    old_health = health
    first = random
    second = random
    wait(3)
    move(1, 0, 1)
    goto start
"""

program = compiler.Compile(source)

species = Species(
    "Observer",
    "test",
    100,
    4,
    200,
    program=program
)

world = World(
    8, 5,
    Terrain("Grass", ".", 100, 2)
)

simulator = Simulator(
    world,
    seed=42,
    language_catalog=compiler.catalog
)

creature = Creature(species)

world.place_creature(creature, 1, 1)


# Estado inicial

assert creature.last_perceptions == {}

assert creature.last_perception_tick is None

assert (
    Creature(species).last_perceptions
    is not creature.last_perceptions
)


# Primer tick

simulator.advance_tick()

state = creature.runtime_state

expected_rng = Random(42)

assert state.variables["first"] == expected_rng.randint(0, 99)

assert state.variables["second"] == expected_rng.randint(0, 99)

assert simulator.rng.getstate() == expected_rng.getstate()

assert creature.last_perception_tick == 0

assert creature.last_perceptions == {
    "x": 1,
    "health": 100,
    "random": state.variables["second"]
}

assert creature.health == 99

assert state.sleep_turns == 2

assert state.program.body[state.counter].line == 12

assert state.program.body[state.counter].name == "move"


# Turnos de espera

for _ in range(2):

    simulator.advance_tick()

    assert creature.last_perception_tick == 0

    assert creature.last_perceptions["health"] == 100


# Reanudar el programa

assert state.sleep_turns == 0

simulator.advance_tick()

assert (creature.x, creature.y) == (2, 1)

assert creature.last_perception_tick == 3

assert creature.last_perceptions == {}

assert state.variables["old_x"] == 1

assert simulator.rng.getstate() == expected_rng.getstate()


print("Inspector state tests passed")