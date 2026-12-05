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
        creature, x, y
    )

    return creature


simulator = make_simulator()

speaker = spawn(
    simulator,
    "Speaker",
    """start:
    say("Tatakae!")
    say(42)
    roar("Alerta!")
    move(1, 0, 1)
    goto start
""",
    1,
    1
)

listener = spawn(
    simulator,
    "Listener",
    """start:
    heard = last_roar
    count = roars_near
    wait(1)
    goto start
""",
    1,
    2
)


simulator.advance_tick()

assert simulator.current_tick == 1

assert simulator.events == [
    (0, "Speaker (1, 1) dice: Tatakae!"),
    (0, "Speaker (1, 1) dice: 42"),
    (0, "Speaker (1, 1) ruge: Alerta!")
]

assert (speaker.x, speaker.y) == (1, 1)

assert len(simulator.world.current_roars) == 1

assert listener.runtime_state.variables["heard"] == ""

assert listener.runtime_state.variables["count"] == 0

simulator.advance_tick()

assert simulator.current_tick == 2

assert simulator.events == []

assert (speaker.x, speaker.y) == (2, 1)

assert (
    listener.runtime_state.variables["heard"]
    == "Alerta!"
)

assert listener.runtime_state.variables["count"] == 1

assert len(simulator.world.current_roars) == 0

simulator = make_simulator()

bad = spawn(
    simulator,
    "Bad",
    """start:
    say("Antes del error")
    move(2, 0, 1)
""",
    1,
    1
)

simulator.advance_tick()

assert len(simulator.events) == 2

assert simulator.events[0] == (
    0,
    "Bad (1, 1) dice: Antes del error"
)

assert simulator.events[1][0] == 0

assert "linea 8" in simulator.events[1][1]

assert bad.health == 0

assert (bad.x, bad.y) == (None, None)

simulator.advance_tick()

assert simulator.events == []


print("Simulation events tests passed")