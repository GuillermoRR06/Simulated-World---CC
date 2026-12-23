from instinct.src.runtime.environment import RuntimeEnvironment
from instinct.src.errors.errors import InstinctRuntimeError
from instinct.src.semantic.catalog import Catalog

from .actions.action_catalog import ActionCatalog
from .perceptions.catalog import PerceptionCatalog
from .perceptions.perceptions import PerceptionContext

from collections.abc import Callable

class SimulationEnvironment(RuntimeEnvironment):

    def __init__(
        self,
        context: PerceptionContext,
        actions: ActionCatalog,
        perceptions: PerceptionCatalog,
        language_catalog: Catalog,
        emit_event: Callable[[str], None] | None = None
    ):

        self.context = context

        self.actions = actions

        self.perceptions = perceptions

        self.language_catalog = language_catalog

        self._snapshot = {}

        self.emit_event = emit_event

    def read_perception(self, name: str) -> int | str:

        try:

            if name == "random" or name not in self._snapshot:

                self._snapshot[name] = (
                    self.perceptions.read(
                        name,
                        self.context
                    )
                )

            return self._snapshot[name]

        except KeyError as error:

            raise InstinctRuntimeError(
                str(error),
                None
            ) from error

    def call_function(
        self,
        name: str,
        args: list[int | str]
    ) -> int | str:

        arity = self.language_catalog.function_arity(
            name
        )

        if arity is None:

            raise InstinctRuntimeError(
                f"Unknown function: {name}",
                None
            )

        if len(args) != arity:

            raise InstinctRuntimeError(
                f"{name} expects {arity} arguments",
                None
            )

        if any(
            type(value) is not int
            for value in args
        ):

            raise InstinctRuntimeError(
                f"{name}: arguments must be integers",
                None
            )

        try:

            return self.perceptions.call(
                name,
                self.context,
                *args
            )

        except (KeyError, ValueError) as error:

            raise InstinctRuntimeError(
                str(error),
                None
            ) from error

    def execute_action(
        self,
        name: str,
        args: list[int | str]
    ) -> int | str:

        try:

            result = self.actions.execute(
                name,
                self.context.world,
                self.context.creature,
                args
            )

        except ValueError as error:

            raise InstinctRuntimeError(
                str(error),
                None
            ) from error

        if type(result) in (int, str):

            return result

        return 0

    def execute_action(
        self,
        name: str,
        args: list[int | str]
    ) -> int | str:

        try:

            result = self.actions.execute(
                name,
                self.context.world,
                self.context.creature,
                args
            )

        except ValueError as error:

            raise InstinctRuntimeError(
                str(error),
                None
            ) from error

        self.context.creature.last_action = name

        if self.emit_event is not None:

            creature = self.context.creature

            origin = (
                f"{creature.species.name} "
                f"({creature.x}, {creature.y})"
            )

            if name == "say":

                self.emit_event(
                    f"{origin} dice: {result}"
                )

            elif name == "roar":

                self.emit_event(
                    f"{origin} ruge: {result.value}"
                )

        if type(result) in (int, str):

            return result

        return 0

    def perception_snapshot(self) -> dict[str, int | str]:
    
        return self._snapshot.copy()