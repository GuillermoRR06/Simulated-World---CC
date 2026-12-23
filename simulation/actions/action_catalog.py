from .action import Action
from .move_action import MoveAction
from .attack_action import AttackAction
from .consume_action import ConsumeAction
from .reproduce_action import ReproduceAction
from .wait_action import WaitAction
from .roar_action import RoarAction
from .say_action import SayAction
from .shoot_action import ShootAction

from ..model.world import World
from ..model.creature import Creature
from ..model.combat_event import CombatEvent, CombatSnapshot
from ..model.communication_event import CommunicationEvent


class ActionCatalog:

    def __init__(self):

        self._actions = {}
        self.on_action = None
        self.combat_events: list[CombatEvent] = []
        self.communication_events: list[CommunicationEvent] = []

        self.register(
            "move", MoveAction(), (int, int, int)
        )

        self.register(
            "attack", AttackAction(), (int, int, int)
        )

        self.register(
            "consume", ConsumeAction(),
            (int, int, int, int)
        )

        self.register(
            "reproduce", ReproduceAction(),
            (int, int, int)
        )

        self.register(
            "wait", WaitAction(), (int,) # Tupla de un solo elemento
        )

        self.register(
            "roar", RoarAction(), ((int, str),) # Tupla de un elemento que puede recibir un str o un int
        )

        self.register(
            "say", SayAction(), ((int, str),)
        )

        self.register("shoot", ShootAction(), (int, int, int, int))

    def register(
        self,
        name: str,
        action: Action,
        parameter_types: tuple
    ):

        if name in self._actions:
            raise ValueError(
                f"Action already registered: {name}"
            )

        self._actions[name] = (
            action,
            parameter_types
        )


    def _get_entry(self, name: str):

        if name not in self._actions:
            raise ValueError(
                f"Unknown action: {name}"
            )

        return self._actions[name]


    def execute(
        self,
        name: str,
        world: World,
        creature: Creature,
        args: list[int | str]
    ):

        action, parameter_types = self._get_entry(name)

        if len(args) != len(parameter_types):

            raise ValueError(
                f"{name} expects {len(parameter_types)} arguments, "
                f"received {len(args)}"
            )

        for index, (value, expected) in enumerate(
            zip(args, parameter_types),
            start=1
        ):

            if isinstance(expected, tuple):
            
                allowed = expected
            
            else:
            
                allowed = (expected,)

            if type(value) not in allowed:

                names = " or ".join(
                    t.__name__ for t in allowed
                )

                raise ValueError(
                    f"{name}: argument {index} must be {names}"
                )

        snapshot = None
        if name in ("attack", "consume", "shoot"): # Acciones de ataque
            snapshot = CombatSnapshot.capture(
                world, creature, args[0], args[1]
            )

        origin = (creature.x, creature.y)
        result = action.execute(world, creature, *args)

        if snapshot is not None:
            self.combat_events.append(snapshot.finish(name, creature))

        # La comunicacion visual no cambia la semantica de las acciones.
        if name == "say" and creature.x is not None and creature.y is not None:
            self.communication_events.append(
                CommunicationEvent("say", (creature.x, creature.y), result)
            )
        elif name == "roar":
            self.communication_events.append(
                CommunicationEvent("roar", (result.x, result.y), result.value)
            )

        if self.on_action is not None:
            combat = self.combat_events[-1] if snapshot is not None else None
            target = snapshot.target_object if snapshot and snapshot.target_kind == "creature" else None
            self.on_action(name, creature, origin, result, combat, target)

        return result


    def consumes_turn(self, name: str) -> bool:

        action, _ = self._get_entry(name)

        return action.consumes_turn
