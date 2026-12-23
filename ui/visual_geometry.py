"""Pure visual geometry. Never changes world coordinates or collisions."""

ARCHITECTURE_SCALES = {"house_residence": 1.55, "house_shop": 1.48, "house_warehouse": 1.47,
          "house_stable": 1.42, "supplies_stall": 1.04, "supplies_cart": .95,
          "supplies_well": 1.02}

FOOT = 0.94
FORTIFICATIONS = frozenset(('wall', 'tower', 'gate'))
OBJECT_SCALES = {'house': 1.65, 'tree': 1.45, 'ruins': 1.18,
                 'rock': 0.95, 'supplies': 0.86}
OBJECT_SCALES.update(ARCHITECTURE_SCALES)
CREATURE_SCALES = {'puretitan': 1.30, 'pure_titan': 1.30,
                   'eldian': 0.90, 'marleyan': 0.90}


def is_fortification_texture(name):
    return name.lower().split('_', 1)[0] in FORTIFICATIONS


def sprite_extent(category, name, cell_size):
    """Maximum width/height of the pixmap, preserving its aspect ratio."""
    scales = OBJECT_SCALES if category == 'object' else CREATURE_SCALES
    scale = scales.get(name.lower(), 1.0) if category in ('object', 'creature') else 1.0
    return max(1, round(cell_size * scale))


def sprite_offset(category, name, width, height, cell_size):
    """Bottom anchor for entities; center anchor for connected tiles."""
    left = (cell_size - width) / 2
    if category == 'terrain' or (category == 'object' and is_fortification_texture(name)):
        return left, (cell_size - height) / 2
    return left, FOOT * cell_size - height


def shadow_rect(category, name, cell_size):
    """Ellipse in local tile coordinates, or None for connected tiles."""
    if category == 'object' and is_fortification_texture(name):
        return None
    if category not in ('creature', 'object'):
        return None
    if category == 'creature':
        width, height = (0.80, 0.22) if name.lower() in ('puretitan', 'pure_titan') else (0.55, 0.16)
    else:
        width, height = {'house': (1.13, 0.28), 'tree': (0.78, 0.25),
                         'ruins': (0.88, 0.22), 'rock': (0.75, 0.20),
                         'supplies': (0.72, 0.18)}.get(name.lower().split('_', 1)[0], (0.74, 0.20))
    return ((1.0 - width) * cell_size / 2, (FOOT - height / 2) * cell_size,
            width * cell_size, height * cell_size)


def depth_z(screen_y, cell_size, world_height, creature=False):
    """Entities occupy (1, 2); terrain is <= 0.1, effects are >= 3.

    Use the interpolated scene position, not the model's destination.
    Tiny bias gives creatures precedence over objects on the same row.
    """
    row = max(0.0, min(world_height - 1.0, screen_y / cell_size))
    return 1.0 + (row + FOOT + (0.01 if creature else 0.0)) / (world_height + 1.0)


def departure_z(current_z, world_height):
    """A fading sprite stays at its original depth, below a new occupant."""
    return max(1.0, current_z - 0.02 / (world_height + 1.0))
