"""Read-only, cardinal connectivity of Wall, Tower and Gate objects."""
from .terrain_autotile import N, E, S, W

FORTIFICATIONS = frozenset(('wall', 'tower', 'gate'))
WALL_MASKS = tuple(range(16))
DIRECTIONS = ((0, -1, N), (1, 0, E), (0, 1, S), (-1, 0, W))


def is_fortification(obj):
    return obj is not None and obj.name.lower() in FORTIFICATIONS


def wall_mask(world, x, y):
    mask = 0
    for dx, dy, bit in DIRECTIONS:
        nx, ny = x + dx, y + dy
        if world.is_inside(nx, ny):
            if is_fortification(world.get_cell(nx, ny).world_object):
                mask |= bit
    return mask


def fortification_asset_name(name, mask):
    name = name.lower()
    if name not in FORTIFICATIONS or mask not in WALL_MASKS:
        raise ValueError('Invalid fortification type or four-bit mask')
    return f'{name}_{mask:02x}'
