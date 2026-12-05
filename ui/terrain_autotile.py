"""Pure rendering topology. No Qt, RNG, or mutations of the world."""

N, E, S, W = 1, 2, 4, 8
NE, SE, SW, NW = 16, 32, 64, 128
NEIGHBORS = ((0, -1, N), (1, 0, E), (0, 1, S), (-1, 0, W),
             (1, -1, NE), (1, 1, SE), (-1, 1, SW), (-1, -1, NW))
CORNERS = ((NE, N | E), (SE, S | E), (SW, S | W), (NW, N | W))


def canonical_mask(mask: int) -> int:
    """A diagonal matters only when both adjacent cardinal neighbors exist."""
    if not 0 <= mask <= 255:
        raise ValueError('Expected an eight-bit mask')
    for diagonal, sides in CORNERS:
        if (mask & sides) != sides:
            mask &= ~diagonal
    return mask


ROAD_MASKS = tuple(sorted({canonical_mask(m) for m in range(256)}))


def road_asset_name(mask: int) -> str:
    return f'road_{canonical_mask(mask):02x}'


def is_road_surface(world, x: int, y: int) -> bool:
    if not world.is_inside(x, y):
        return False
    cell = world.get_cell(x, y)
    if cell.terrain.name.lower() == 'road':
        return True
    # Cosmetic foundation under a gate connected to a real road. Never
    # change the cell's terrain or its resources. Baked at map load time.
    if cell.world_object is None or cell.world_object.name.lower() != 'gate':
        return False
    for dx, dy, _ in NEIGHBORS[:4]:
        nx, ny = x + dx, y + dy
        if world.is_inside(nx, ny):
            if world.get_cell(nx, ny).terrain.name.lower() == 'road':
                return True
    return False


def road_mask(world, x: int, y: int) -> int:
    mask = 0
    for dx, dy, bit in NEIGHBORS:
        if is_road_surface(world, x + dx, y + dy):
            mask |= bit
    return canonical_mask(mask)
