"""Datos de combate independientes de Qt y de los mensajes del log."""
from dataclasses import dataclass

from .creature import Creature
from .terrain import Terrain
from .world_object import WorldObject
from .world import World


@dataclass(frozen=True)
class CombatEvent:
    action: str
    origin: tuple[int, int]
    target: tuple[int, int]
    target_kind: str
    target_change: int
    actor_change: int


@dataclass(frozen=True)
class CombatSnapshot:
    origin: tuple[int, int]
    target: tuple[int, int]
    target_kind: str
    target_object: Creature | Terrain | WorldObject
    target_before: int
    actor_before: int

    @classmethod
    def capture(cls, world: World, creature: Creature, dx: int, dy: int):
        # No interferir con las validaciones de la accion original.
        if dx not in (-1, 0, 1) or dy not in (-1, 0, 1):
            return None
        if creature.x is None or creature.y is None:
            return None

        origin = (creature.x, creature.y)
        target = (creature.x + dx, creature.y + dy)
        if not world.is_inside(*target):
            return None

        cell = world.get_cell(*target)
        if (dx, dy) != (0, 0) and cell.creature is not None:
            obj = cell.creature
            kind = "creature"
            before = obj.health
        elif (dx, dy) != (0, 0) and cell.world_object is not None:
            obj = cell.world_object
            kind = "object"
            before = obj.resource
        else:
            obj = cell.terrain
            kind = "terrain"
            before = obj.resource

        return cls(origin, target, kind, obj, before, creature.health)

    def finish(self, action: str, creature: Creature) -> CombatEvent:
        # La referencia sigue siendo valida aunque el objetivo haya muerto.
        after = (self.target_object.health if self.target_kind == "creature"
                else self.target_object.resource)
        return CombatEvent(
            action=action,
            origin=self.origin,
            target=self.target,
            target_kind=self.target_kind,
            target_change=after - self.target_before,
            actor_change=creature.health - self.actor_before,
        )
