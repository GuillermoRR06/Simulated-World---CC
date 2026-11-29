from random import Random

from instinct.src.compiler import Compiler
from instinct.src.runtime.engine import RuntimeEngine, TurnEnd
from instinct.src.errors.errors import InstinctRuntimeError

from simulation.actions.action_catalog import ActionCatalog
from simulation.perceptions.catalog import PerceptionCatalog
from simulation.perceptions.perceptions import PerceptionContext

from simulation.simulation_environment import SimulationEnvironment

from simulation.model.world import World
from simulation.model.terrain import Terrain
from simulation.model.species import Species
from simulation.model.creature import Creature


compiler = Compiler()

actions = ActionCatalog()

perceptions = PerceptionCatalog()

rng = Random(42)


world = World(
    5, 5,
    Terrain("Grass", ".", 100, 2)
)


source = """creature Eldian
faction eldia
health 100
vision 4
lifespan 200
start:
    previous_x = x
    target = see(x + 1, y)
    move(1, 0, 1)
    goto start
"""


program = compiler.Compile(source)

species = Species(
    "Eldian",
    "eldia",
    100,
    4,
    200,
    program=program
)

creature = Creature(species)

world.place_creature(creature, 1, 1)


def make_environment(creature, tick):

    context = PerceptionContext(
        world,
        creature,
        tick,
        rng
    )

    return SimulationEnvironment(
        context,
        actions,
        perceptions,
        compiler.catalog
    )


# 1. Comprobar percepciones

env = make_environment(creature, 0)

assert env.read_perception("health") == 100

assert env.read_perception("x") == 1

assert env.read_perception("tick") == 0


# 2. Comprobar funciones

assert env.call_function("see", [2, 1]) == 0

assert env.call_function("name", [2, 1]) == "Grass"


# 3. Comprobar que random no se almacena en cache

expected_rng = Random(42)

assert [
    env.read_perception("random")
    for _ in range(5)
] == [
    expected_rng.randint(0, 99)
    for _ in range(5)
]


# 4. Funcion auxiliar para comprobar errores

def expect_error(operation):

    try:

        operation()

    except InstinctRuntimeError as error:

        return error

    raise AssertionError(
        "Expected InstinctRuntimeError"
    )


# 5. Comprobar argumentos invalidos

expect_error(
    lambda: env.call_function(
        "see", ["bad", 1]
    )
)

expect_error(
    lambda: env.execute_action(
        "move", [2, 0, 1]
    )
)

expect_error(
    lambda: env.execute_action(
        "consume", [0, 0, 25, "bad"]
    )
)

assert creature.health == 100

assert world.get_cell(1, 1).terrain.resource == 100

assert (creature.x, creature.y) == (1, 1)


# 6. Ejecutar el primer turno real

engine = RuntimeEngine(compiler.catalog)

result = engine.execute_turn(
    creature.runtime_state,
    make_environment(creature, 0)
)

assert result == TurnEnd.ACTION

assert (creature.x, creature.y) == (2, 1)

assert creature.runtime_state.variables["previous_x"] == 1

assert creature.runtime_state.variables["target"] == 0


# 7. Ejecutar el segundo turno real

result = engine.execute_turn(
    creature.runtime_state,
    make_environment(creature, 1)
)

assert result == TurnEnd.ACTION

assert (creature.x, creature.y) == (3, 1)

assert creature.runtime_state.variables["previous_x"] == 2


# 8. Comprobar la propagacion de errores

bad_program = compiler.Compile(
    source.replace(
        "move(1, 0, 1)",
        "move(2, 0, 1)"
    )
)

bad = Creature(
    Species(
        "Eldian",
        "eldia",
        100,
        4,
        200,
        program=bad_program
    )
)

world.place_creature(bad, 0, 0)

error = expect_error(
    lambda: engine.execute_turn(
        bad.runtime_state,
        make_environment(bad, 2)
    )
)

assert error.line == 9

assert (bad.x, bad.y) == (0, 0)


print("Simulation environment tests passed")