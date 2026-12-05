"""Visual communication data, independent of Qt and of world perception."""
from dataclasses import dataclass


@dataclass(frozen=True)
class CommunicationEvent:
    action: str
    origin: tuple[int, int]
    message: str
