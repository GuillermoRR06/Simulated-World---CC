from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from .ability_state import AbilityState


if TYPE_CHECKING:
    from ..model.world import World
    from ..model.creature import Creature


class Ability(ABC):

    def __init__(self, name: str, duration: int, cooldown: int):

        if not name or not name.strip():
            raise ValueError(
                "Ability name cannot be empty"
            )

        if duration < 0:
            raise ValueError(
                "Ability duration cannot be negative"
            )

        if cooldown < 0:
            raise ValueError(
                "Ability cooldown cannot be negative"
            )

        self.name = name.strip()
        self.duration = duration
        self.cooldown = cooldown

        # Tiempo que le queda a la habilidad activa
        self.remaining_duration = 0

        # Tiempo que falta para poder volver a activarla
        self.remaining_cooldown = 0

        self.state = AbilityState.READY

    def is_ready(self) -> bool:
        return self.state == AbilityState.READY

    def is_active(self) -> bool:
        return self.state == AbilityState.ACTIVE

    def is_on_cooldown(self) -> bool:
        return self.state == AbilityState.COOLDOWN

    def activate(self, world: World, creature: Creature) -> bool:

        if not self.is_ready():
            return False

        if self.duration == 0:

            self._on_activate(world, creature)

            self._start_cooldown()

            return True

        self.state = AbilityState.ACTIVE

        self.remaining_duration = self.duration

        self._on_activate(world, creature)

        return True

    @abstractmethod
    def _on_activate(
        self,
        world: World,
        creature: Creature
    ) -> None:
        pass

    def _on_tick(
        self,
        world: World,
        creature: Creature
    ) -> None:
        pass

    def _on_deactivate(
        self,
        world: World,
        creature: Creature
    ) -> None:
        pass


    def _start_cooldown(self) -> None:

        self.remaining_duration = 0

        self.remaining_cooldown = self.cooldown

        if self.cooldown == 0:
            self.state = AbilityState.READY

        else:
            self.state = AbilityState.COOLDOWN

    def advance_tick(self, world: World, creature: Creature) -> None:

        if self.is_ready():
            return

        if self.is_active():

            self._on_tick(world, creature)

            self.remaining_duration -= 1

            if self.remaining_duration == 0:

                self._on_deactivate(world, creature)

                self._start_cooldown()

            return

        if self.is_on_cooldown():

            self.remaining_cooldown -= 1

            if self.remaining_cooldown == 0:

                self.state = AbilityState.READY