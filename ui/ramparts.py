"""Fortificaciones en píxeles lógicos. La base ocupa una casilla de 32 px."""
from random import Random

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPixmap

from .fortification_autotile import wall_mask
from .terrain_autotile import N, E, S, W

INK = "#393337"
LIGHT = "#eadbb7"
MORTAR = "#635951"
STONE = ("#b0a089", "#bbaa90", "#a79884", "#c5b499", "#b5a591")


def low_sections(world):
    """Reservar espacio para edificios y caminos en toda la fachada al cargar."""
    low = set()
    for y, row in enumerate(world.grid):
        start = None
        reduce = False
        for x in range(world.width + 1):
            obj = row[x].world_object if x < world.width else None
            if obj and obj.name.lower() in ("wall", "tower", "gate"):
                if start is None:
                    start = x
                above = world.grid[y-1][x] if y else None
                if above is None or above.terrain.name.lower() == "road" or (
                        above.world_object and above.world_object.name.lower() not in ("wall", "tower", "gate")):
                    reduce = True
            elif start is not None:
                if reduce:
                    low.update((i, y) for i in range(start, x)
                               if row[i].world_object.name.lower() == "wall")
                start, reduce = None, False
    return low


def key(world, obj, x, y, low):
    kind = obj.name.lower()
    mask = wall_mask(world, x, y)

    def neighbor(dx, dy):
        if world.is_inside(x+dx, y+dy):
            other = world.grid[y+dy][x+dx].world_object
            if other:
                return other.name.lower()
        return ""

    part = ""
    if kind == "gate":
        for dx, dy, side in ((1, 0, "left"), (-1, 0, "right"),
                             (0, 1, "top"), (0, -1, "bottom")):
            if neighbor(dx, dy) == "gate" and neighbor(-dx, -dy) != "gate":
                part = side
                break
    compact = y == 0 or (x, y) in low or neighbor(0, -1) not in ("", "wall", "tower", "gate")
    return kind, mask, (x*7+y*13) % 5, part, compact


def paint(kind, mask, variant, part, compact, size):
    vertical = bool(mask & (N | S)) and not mask & (E | W)
    side = kind == "wall" and vertical
    tower = kind == "tower"
    gate = kind == "gate"
    height = 32 if side or part in ("top", "bottom") else 61 if tower else 51 if gate else 44
    img = QPixmap(32, height)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    rng = Random(variant)

    def box(x, y, w, h, color):
        p.fillRect(x, y, w, h, QColor(color))

    def blocks(x, y, w, h):
        p.save()
        p.setClipRect(x, y, w, h)
        box(x, y, w, h, MORTAR)
        for j in range(0, h, 5):
            for i in range(-4 if j % 10 else 0, w, 8):
                a, b = x+i, y+j
                box(a, b, 7, 4, rng.choice(STONE))
                box(a, b, 6, 1, "#cabda3")
                box(a, b+3, 7, 1, "#956d6253")
                if rng.randrange(4) == 0:
                    box(a+2, b+2, 2, 1, "#837567")
        p.restore()

    def crest(x, y, width):
        box(x, y+5, width, 6, INK)
        box(x, y+6, width, 2, LIGHT)
        box(x, y+8, width, 2, "#8a7966")
        for i in range(x, x+width, 8):
            box(i, y, 6, 6, INK)
            box(i+1, y+1, 4, 5, "#bca98c")
            box(i+1, y+1, 4, 1, LIGHT)
            box(i+4, y+2, 1, 4, "#897864")

    def slit(x, y):
        box(x-1, y-1, 5, 10, "#837161")
        box(x, y, 3, 8, "#27252b")
        box(x-1, y+8, 5, 1, LIGHT)
        box(x+1, y+4, 1, 3, "#e3a459")

    def portal(width):
        # Una bóveda continua para las dos hojas del portón.
        for x in range(5, width-5):
            d = (x+.5-width/2)/(width/2-5)
            y = 14 + round(15*(1-(1-d*d)**.5))
            box(x, y, 1, height-y, INK)
            box(x, y+1, 1, 5, LIGHT if x % 5 else MORTAR)
            if abs(d) < .88:
                box(x, y+8, 1, height-y-9, ("#603423", "#984b27", "#aa6031", "#804429")[x%4])
        for y in (height-15, height-6):
            box(9, y, width-18, 3, INK)
            for x in range(10, width-9, 5):
                box(x, y+1, 1, 1, "#e8bd76")
        box(width//2-1, 22, 2, height-22, INK)
        box(width//2-2, 13, 4, 7, "#f4d59a")
        for x in (1, width-7):
            box(x, 7, 6, height-7, INK)
            blocks(x+1, 8, 4, height-9)
            box(x, height-5, 6, 3, "#78685b")

    try:
        if side or part in ("top", "bottom"):
            # Parapetos laterales y pasarela vistos desde arriba.
            box(5, 0, 24, 32, "#55232222")
            box(3, 0, 24, 32, INK)
            blocks(4, 0, 22, 32)
            box(8, 0, 14, 32, "#6543342d")
            for x in (4, 21):
                for y in range(0, 32, 8):
                    box(x, y, 5, 7, MORTAR)
                    box(x, y, 4, 5, "#c8b89c")
                    box(x, y, 4, 1, LIGHT)
            if gate:
                p.translate(0, -32 if part == "bottom" else 0)
                box(2, 2, 28, 60, INK)
                for i in range(4, 60, 4):
                    box(4, i, 24, 3, "#a85d31")
                    box(4, i, 24, 1, "#d18d4b")
                for x in (7, 22):
                    box(x, 3, 3, 58, INK)
                    for y in range(6, 62, 7):
                        box(x+1, y, 1, 1, LIGHT)
                box(3, 30, 26, 4, INK)
                for y in (0, 49):
                    box(0, y, 32, 15, INK)
                    blocks(1, y+1, 30, 13)
                    crest(0, y+1, 32)
        else:
            box(0, 5, 32, height-5, INK)
            blocks(0, 8, 32, height-10)
            box(0, 11, 32, 4, "#63352929")
            box(0, height-9, 32, 7, "#53493932")
            for x in (0, 28):
                if tower or gate or not mask & (W if x == 0 else E):
                    box(x, 9, 4, height-10, MORTAR)
                    blocks(x+1, 10, 3, height-12)
            if tower:
                box(0, 11, 32, 20, INK)
                blocks(1, 12, 30, 17)
                for x in (6, 15, 24):
                    slit(x, 16)
                box(0, 29, 32, 1, LIGHT)
                slit(14, 39)
                for x in (3, 26):
                    box(x, 31, 3, 27, "#80655548")
                # Estandarte carmesí con ribete de latón.
                box(5, 32, 6, 15, "#672a25")
                box(6, 32, 4, 13, "#a5422c")
                box(7, 34, 2, 5, "#f1bf64")
                box(4, 31, 8, 1, "#e8b764")
            elif gate:
                p.save()
                if part == "right":
                    p.translate(-32, 0)
                portal(64 if part else 32)
                p.restore()
            else:
                if variant in (0, 3):
                    slit(14, 18)
                if variant == 2:
                    for j, x in enumerate((9, 10, 11, 10, 9, 10, 11, 12)):
                        box(x, 20+j, 1, 1, "#584e48")
                for _ in range(9):
                    box(rng.randrange(29), height-rng.randrange(2, 7), 3, 1, "#657048")
            crest(0, 0, 32)
    finally:
        p.end()
    h = size if compact else round(size*height/32)
    return img.scaled(size, h, Qt.AspectRatioMode.IgnoreAspectRatio,
                      Qt.TransformationMode.FastTransformation)
