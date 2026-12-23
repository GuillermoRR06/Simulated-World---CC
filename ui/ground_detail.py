"""Capa de paisaje estática en bloques. No crea entidades del simulador."""
from functools import lru_cache
from random import Random

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap
from PySide6.QtWidgets import QGraphicsPixmapItem

from .terrain_autotile import is_road_surface

UNIT = 24
BLOCK = 16
PALETTE = {k: QColor(v) for k, v in {
    "s": "#55293c20", "d": "#405828", "m": "#618333", "l": "#95ae43",
    "h": "#c1ce60", "w": "#fff3ce", "y": "#ffcf55", "b": "#a1cef5",
    "r": "#706c55", "g": "#a49e7e", "a": "#d5c7a3"
}.items()}

# Los puntos son píxeles transparentes. El ancla está en el pie de la planta.
BUSH = (
    "....hhh....", "..hllmlhh..", ".hllmmlmlh.", ".mlmddmmml.",
    "hllmmmlmddl", "mmlmdmmmlmd", "dmmddmdmmds", "sdddddddss.", "..ssssss...",
)
TUFT = ("...h...", ".l.m..l", ".mlm.l.", "lmmldm.", ".dmdd.s", "..sss..")
STONE = ("..aa.", ".aggr", "srrrs", ".sss.")
FLOWER = (".w..", "wyy.", ".wmh", "lmd.", ".ss.")


def motif(p, x, y, rows, flip=False, petals="w"):
    for j, row in enumerate(rows):
        for i, mark in enumerate(row[::-1] if flip else row):
            if mark != ".":
                p.fillRect(x + i - len(row)//2, y + j - len(rows) + 1, 1, 1,
                           PALETTE[petals if mark == "w" else mark])


def verge(p, rng, x, y, dx, dy, road):
    """Borde con entrantes de tierra y grava que respeta la dirección del camino."""
    for i in range(UNIT):
        u = (UNIT-1 if dx > 0 else 0) if dx else i
        v = (UNIT-1 if dy > 0 else 0) if dy else i
        depth = rng.randint(2, 5) if road else rng.randint(1, 3)
        for k in range(depth):
            color = QColor(160, 120, 63, 112 - 20*k) if road else QColor(81, 62, 30, 65 - 18*k)
            p.fillRect(x+u-dx*k, y+v-dy*k, 1, 1, color)
        if road and rng.random() < .14:
            p.fillRect(x+u-dx, y+v-dy, 1, 1, rng.choice((PALETTE["g"], PALETTE["a"])))


@lru_cache(maxsize=2048)
def _sample(seed, x, y):
    return Random(f"shade/{seed}/{x}/{y}").uniform(-1, 1)


def shade(seed, x, y):
    """Interpolación bilineal entre cuatro muestras de color del paisaje."""
    i, j = int(x), int(y)
    u, v = x-i, y-j
    top = (1-u)*_sample(seed, i, j) + u*_sample(seed, i+1, j)
    bottom = (1-u)*_sample(seed, i, j+1) + u*_sample(seed, i+1, j+1)
    return (1-v)*top + v*bottom


def meadow(p, world, cx, cy, x, y, seed):
    cell = world.grid[cy][cx]
    rng = Random(f"{seed}/{cx}/{cy}")
    # Coordenadas globales para que los tonos continúen entre bloques.
    for j in range(0, UNIT, 4):
        for i in range(0, UNIT, 4):
            u, v = cx + i/UNIT, cy + j/UNIT
            wave = shade(seed, u/2.4, v/2.4) + .47*shade(seed+1, u*1.6, v*1.6)
            tone = QColor(207, 189, 74) if wave > 0 else QColor(24, 82, 47)
            tone.setAlpha(int(15 + 49*abs(wave)))
            p.fillRect(x+i, y+j, 4, 4, tone)
    trees = 0
    path = False
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = cx+dx, cy+dy
        if not world.is_inside(nx, ny):
            continue
        neighbor = world.grid[ny][nx]
        if neighbor.world_object and neighbor.world_object.name.lower() == "tree":
            trees += 1
        road = is_road_surface(world, nx, ny)
        path |= road
        if road or neighbor.terrain.name.lower() in ("farmland", "devastated"):
            verge(p, rng, x, y, dx, dy, road)

    for _ in range(rng.randint(4, 10)):
        px, py = x+rng.randrange(2,22), y+rng.randrange(2,22)
        p.fillRect(px, py, 2, 1, QColor("#6648622b"))
        p.fillRect(px+1, py-1, 1, 1, QColor("#94bcca5e"))
    if cell.world_object is not None:
        return
    px, py = x+rng.randint(6,17), y+rng.randint(10,20)
    roll = rng.random()
    if roll < (.36 if trees else .045) and not path:
        motif(p, px, py, BUSH, rng.choice((True, False)))
    elif roll < (.53 if trees else .18) and not path:
        petals = rng.choice(("w", "w", "y", "b"))
        for offset in (-4, 0, 4):
            motif(p, px+offset, py+rng.randint(-3, 3), FLOWER, offset < 0, petals)
    elif roll < .29:
        motif(p, px, py, STONE)
    elif roll < .57 or trees:
        motif(p, px, py, TUFT, rng.choice((True, False)))
        if trees:
            motif(p, px-3, py+2, TUFT, True)


def add_ground_detail(scene, world, size, seed):
    for top in range(0, world.height, BLOCK):
        for left in range(0, world.width, BLOCK):
            cols, rows = min(BLOCK, world.width-left), min(BLOCK, world.height-top)
            image = QImage(cols*UNIT, rows*UNIT, QImage.Format.Format_ARGB32_Premultiplied)
            image.fill(Qt.GlobalColor.transparent)
            p = QPainter(image)
            try:
                for j in range(rows):
                    for i in range(cols):
                        x, y = left+i, top+j
                        if (world.grid[y][x].terrain.name.lower() == "grass"
                                and not is_road_surface(world, x, y)):
                            meadow(p, world, x, y, i*UNIT, j*UNIT, seed)
            finally:
                p.end()
            item = scene.addPixmap(QPixmap.fromImage(image))
            item.setShapeMode(QGraphicsPixmapItem.ShapeMode.BoundingRectShape)
            item.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
            item.setPos(left*size, top*size)
            item.setScale(size/UNIT)
            item.setZValue(0.15)
