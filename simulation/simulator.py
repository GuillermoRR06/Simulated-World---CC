import random

from instinct.src.runtime.engine import RuntimeEngine, TurnEnd

from instinct.src.errors.errors import InstinctRuntimeError

from instinct.src.semantic.catalog import (
    Catalog,
    default_catalog
)

from .model.world import World
from .model.creature import Creature

from .actions.action_catalog import ActionCatalog

from .perceptions.catalog import PerceptionCatalog

from .perceptions.perceptions import PerceptionContext

from .simulation_environment import SimulationEnvironment

class Simulator:
    def __init__(
        self,
        world: World,
        seed: int | None = None,
        language_catalog: Catalog | None = None
    ):

        self.world = world

        self.current_tick = 0

        self.rng = random.Random(seed)

        self.language_catalog = (
            language_catalog
            if language_catalog is not None
            else default_catalog()
        )

        self.actions = ActionCatalog()

        self.perceptions = PerceptionCatalog()

        self.engine = RuntimeEngine(
            self.language_catalog
        )

        self.events: list[tuple[int, str]] = []

    def advance_tick(self):

        self.events.clear()

        self.actions.combat_events.clear()

        self.actions.communication_events.clear()

        self.world.rotate_roars()

        turn_order = self.world.get_creatures()

        self.rng.shuffle(turn_order)

        for creature in turn_order:

            if not creature.is_alive():
                continue

            if creature.x is None or creature.y is None:
                continue

            if (
                creature.runtime_state is None
                and creature.wait_turns_remaining > 0
            ):

                creature.wait_turns_remaining -= 1

                continue

            self._run_turn(creature)

        self._apply_end_of_tick_rules()

        self.current_tick += 1

    def _run_turn(self, creature: Creature):
    
        if creature.runtime_state is None:
            return
    
        context = PerceptionContext(
            self.world,
            creature,
            self.current_tick,
            self.rng
        )
    
        environment = SimulationEnvironment(
            context,
            self.actions,
            self.perceptions,
            self.language_catalog,
            emit_event=self.report_event
        )
    
        try:
        
            result = self.engine.execute_turn(
                creature.runtime_state,
                environment
            )

            if result != TurnEnd.WAITING:
            
                creature.last_perceptions = (
                    environment.perception_snapshot()
                )

                creature.last_perception_tick = (
                    self.current_tick
                )
    
        except InstinctRuntimeError as error:
        
            message = (
                f"{creature.species.name} "
                f"({creature.x}, {creature.y}): {error}"
            )
    
            self.report_event(message)
    
            creature.health = 0
    
        if not creature.is_alive():
        
            if creature.x is not None and creature.y is not None:
            
                self.world.remove_creature(
                    creature.x,
                    creature.y
                )

    def _apply_end_of_tick_rules(self):
        creatures = self.world.get_creatures()

        # Fase 1: todas envejecen y pierden vida
        for creature in creatures:
            creature.age += 1
            creature.health -= 1

        # Fase 2: eliminar las que murieron
        for creature in creatures:
            if (
                creature.health <= 0
                or creature.age >= creature.species.lifespan
            ):
                self.world.remove_creature(
                    creature.x,
                    creature.y
                )

        # Fase 3 y 4: terreno y objetos
        for row in self.world.grid:
            for cell in row:
                cell.terrain.regenerate()

                if (
                    cell.world_object is not None
                    and cell.world_object.resource <= 0
                ):
                    cell.remove_object()

    def report_event(self, message: str) -> None:

        self.events.append(
            (self.current_tick, message)
        )