"""Pure visual animation helpers; no dependency on Qt or the simulator."""
from dataclasses import dataclass
from math import floor

FRAME_SIZE = 64
DIRECTIONS = ('south', 'west', 'east', 'north')
ACTIONS = {'idle': (0, 1), 'walk': (1, 4), 'attack': (5, 3)}
SHEETS = {'eldian': 'eldian', 'marleyan': 'marleyan',
          'puretitan': 'pure_titan', 'pure_titan': 'pure_titan'}


def sheet_rect(direction, action, frame):
    start, count = ACTIONS[action]
    if not 0 <= frame < count:
        raise ValueError('Invalid sprite frame')
    return ((start + frame) * FRAME_SIZE, DIRECTIONS.index(direction) * FRAME_SIZE,
            FRAME_SIZE, FRAME_SIZE)


def facing_for(dx, dy, previous='south'):
    if dx == 0 and dy == 0:
        return previous
    horizontal = 'east' if dx > 0 else 'west'
    vertical = 'south' if dy > 0 else 'north'
    if abs(dx) == abs(dy):
        # Keep the old facing if it is consistent with this diagonal.
        return previous if previous in (horizontal, vertical) else horizontal
    return horizontal if abs(dx) > abs(dy) else vertical


def frame_index(action, progress, duration_ms):
    t = max(0.0, min(1.0, float(progress)))
    if action == 'walk':
        # At least one complete stride cycle in a tick, but repeat at slow speed.
        # Effective interval is at most 150 ms, without an independent timer.
        interval = min(150.0, max(1.0, duration_ms / 4.0))
        return floor(t * duration_ms / interval) % 4
    if action == 'attack':
        return min(2, floor(t * 3))
    return 0


@dataclass
class SpritePose:
    cell: tuple[int, int]
    facing: str = 'south'
    action: str = 'idle'

    def update(self, cell, attack_target=None, residual_motion=False):
        dx, dy = cell[0] - self.cell[0], cell[1] - self.cell[1]
        self.cell = cell
        if attack_target is not None and not (dx or dy):
            self.facing = facing_for(attack_target[0] - cell[0],
                                     attack_target[1] - cell[1], self.facing)
            self.action = 'attack'
        elif dx or dy:
            self.facing = facing_for(dx, dy, self.facing)
            self.action = 'walk'
        elif residual_motion:
            self.action = 'walk'
        else:
            self.action = 'idle'

    def idle(self):
        self.action = 'idle'
