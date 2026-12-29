from enum import Enum, auto


class AbilityState(Enum):

    READY = auto()

    ACTIVE = auto()

    COOLDOWN = auto()