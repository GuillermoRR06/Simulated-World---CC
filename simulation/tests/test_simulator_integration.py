from instinct.src.compiler import Compiler

from simulation.model.creature import Creature
from simulation.model.species import Species
from simulation.model.terrain import Terrain
from simulation.model.world import World
from simulation.simulator import Simulator


compiler = Compiler()


def make_simulator():

    world = World(
        8, 5,
        Terrain("Grass", ".", 100, 2)
    )

    return Simulator(
        world,
        seed=42,
        language_catalog=compiler.catalog
    )


def spawn(simulator, name, body, x, y):

    source = f"""creature {name}
faction test
health 100
vision 4
lifespan 200
{body}"""

    program = compiler.Compile(source)

    species = Species(
        name,
        "test",
        100,
        4,
        200,
        program=program
    )

    creature = Creature(species)

    simulator.world.place_creature(
        creature,
        x,
        y
    )

    return creature


simulator = make_simulator()

creature = spawn(
    simulator,
    "Walker",
    """start:
    previous_x = x
    move(1, 0, 1)
    goto start
""",
    1,
    1
)

for tick in range(1, 4):

    simulator.advance_tick()

    assert simulator.current_tick == tick

    assert (creature.x, creature.y) == (1 + tick, 1)

    assert (
        creature.runtime_state.variables["previous_x"]
        == tick
    )

    assert creature.health == 100 - tick

    assert creature.age == tick

simulator = make_simulator()

creature = spawn(
    simulator,
    "Sleeper",
    """start:
    wait(3)
    move(1, 0, 1)
    goto start
""",
    1,
    1
)

expected = [
    (1, 2, 1),
    (2, 1, 1),
    (3, 0, 1),
    (4, 0, 2)
]

for tick, sleeping, x in expected:

    simulator.advance_tick()

    assert creature.runtime_state.sleep_turns == sleeping

    assert creature.wait_turns_remaining == 0

    assert creature.x == x

    assert creature.age == tick

    assert creature.health == 100 - tick

for n in (1, 0, -2):

    simulator = make_simulator()

    creature = spawn(
        simulator,
        "ShortWait",
        f"""start:
    wait({n})
    move(1, 0, 1)
    goto start
""",
        1,
        1
    )

    simulator.advance_tick()

    assert creature.x == 1
    assert creature.runtime_state.sleep_turns == 0

    simulator.advance_tick()

    assert creature.x == 2

simulator = make_simulator()

bad = spawn(
    simulator,
    "Bad",
    """start:
    move(2, 0, 1)
""",
    1,
    1
)

good = spawn(
    simulator,
    "Good",
    """start:
    move(1, 0, 1)
    goto start
""",
    1,
    3
)

simulator.advance_tick()

assert (bad.x, bad.y) == (None, None)

assert bad.health == 0

assert simulator.world.get_cell(1, 1).creature is None

assert (good.x, good.y) == (2, 3)

assert good.health == 99

assert simulator.current_tick == 1

assert len(simulator.events) == 1

assert simulator.events[0][0] == 0

assert "linea 7" in simulator.events[0][1]

simulator.advance_tick()

assert simulator.events == []

simulator = make_simulator()

parent = spawn(
    simulator,
    "Parent",
    """start:
    remembered = 99
    reproduce(1, 0, 20)
    goto start
""",
    1,
    1
)

simulator.advance_tick()

child = simulator.world.get_cell(2, 1).creature

assert child is not None

assert parent.runtime_state.variables["remembered"] == 99

assert child.runtime_state.variables == {}

assert (
    child.runtime_state.counter
    == child.species.program.labels["start"]
)

assert child.health == 19

assert child.age == 1

assert parent.health == 79

simulator = make_simulator()

creature = spawn(
    simulator,
    "SelfDamage",
    """start:
    consume(0, 0, 10, -100)
""",
    1,
    1
)

simulator.advance_tick()

assert creature.health == 0

assert (creature.x, creature.y) == (None, None)

assert simulator.world.get_cell(1, 1).creature is None

assert simulator.world.get_cell(1, 1).terrain.resource == 92


print("Simulator integration tests passed")