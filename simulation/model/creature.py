from .species import Species
from instinct.src.runtime.state import RuntimeState

class Creature:
    def __init__(self, species: Species):
        if species is None:
            raise ValueError("A creature must have a species")

        self.species = species

        self.health = species.initial_health
        self.age = 0

        self.x: int | None = None
        self.y: int | None = None

        self.wait_turns_remaining = 0

        self.runtime_state = (
        RuntimeState(species.program)
        if species.program is not None
        else None
        )
        self.last_action: str | None = None
        self.last_perceptions: dict[str, int | str] = {}

        self.last_perception_tick: int | None = None
        
        self.transformed = "original" # Aquí se almacena el estado de transformación de la criatura, este es el valor predeterminado.

    def take_damage(self, amount: int):
        self.health = max(self.health - amount,0)

    def heal(self, amount: int):
        self.health += amount

    def is_alive(self) -> bool:
        return self.health > 0

    