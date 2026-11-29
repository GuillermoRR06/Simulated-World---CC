from pathlib import Path

from instinct.src.compiler import Compiler

from simulation.model.species import Species


class CreatureLoader:

    def __init__(self, compiler: Compiler):

        self.compiler = compiler

    def load(self, file_path: str) -> Species:

        source = Path(file_path).read_text(
            encoding="utf-8-sig"
        )

        program = self.compiler.Compile(source)

        header = program.head

        return Species(
            header.creature,
            header.faction,
            header.health,
            header.vision,
            header.lifespan,
            program=program
        )