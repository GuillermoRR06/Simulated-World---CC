from instinct.src.compiler import Compiler

from simulation.model.species import Species
from simulation.model.creature import Creature
from simulation.model.terrain import Terrain
from simulation.model.world import World
from simulation.actions.reproduce_action import ReproduceAction


# 1. Compilar un programa Instinct

source = """creature Eldian
faction eldia
health 100
vision 4
lifespan 200

start:
    steps = 0
    move(1, 0, 1)
    goto start
"""

compiler = Compiler()

program = compiler.Compile(source)


# 2. Crear una especie con el programa

species = Species(
    "Eldian",
    "eldia",
    100,
    4,
    200,
    program=program
)


# 3. Crear dos criaturas de la misma especie

first = Creature(species)

second = Creature(species)


# 4. Comprobar las referencias

assert first.species is second.species

assert first.runtime_state is not second.runtime_state

assert first.runtime_state.program is program

assert second.runtime_state.program is program


# 5. Comprobar el estado inicial

assert first.runtime_state.counter == program.labels["start"]

assert second.runtime_state.counter == program.labels["start"]

assert first.runtime_state.variables == {}

assert second.runtime_state.variables == {}

assert first.runtime_state.sleep_turns == 0

assert second.runtime_state.sleep_turns == 0


# 6. Modificar el estado de la primera criatura

first.runtime_state.variables["steps"] = 7

first.runtime_state.counter += 1

first.runtime_state.sleep_turns = 2


# 7. Comprobar que la segunda no ha cambiado

assert second.runtime_state.variables == {}

assert second.runtime_state.counter == program.labels["start"]

assert second.runtime_state.sleep_turns == 0


# 8. Comprobar la reproduccion

world = World(
    5,
    5,
    Terrain("Grass", ".", 100, 2)
)

world.place_creature(first, 1, 1)

child = ReproduceAction().execute(
    world,
    first,
    1,
    0,
    20
)

assert child is not None

assert child.species is species

assert child.runtime_state is not first.runtime_state

assert child.runtime_state.program is program

assert child.runtime_state.variables == {}

assert child.runtime_state.counter == program.labels["start"]

assert child.runtime_state.sleep_turns == 0

assert child.health == 20

assert first.health == 80

assert world.get_cell(2, 1).creature is child


# 9. Comprobar la compatibilidad anterior

legacy = Creature(
    Species("Test", "test", 100, 4, 200)
)

assert legacy.species.program is None

assert legacy.runtime_state is None


print("Runtime state tests passed")