"""Arquitectura de Trost. Dibujos en píxeles lógicos, sin objetos de simulación."""
from random import Random
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPixmap

from .visual_geometry import ARCHITECTURE_SCALES as SCALES

VARIANTS = {
    "house": ("house", "house_residence", "house_shop", "house_warehouse", "house_stable"),
    "supplies": ("supplies_stall", "supplies_cart", "supplies_well"),
}
INK = "#31232a"
WOOD = "#65392b"
OAK = "#aa6237"
GOLD = "#ebac58"
PLASTER = "#f4d797"
STONE = "#998675"
RED = ("#792e23", "#b84126", "#d95b2d", "#fa9650")
SLATE = ("#303242", "#465465", "#657789", "#9cabac")
OCHRE = ("#743e28", "#a15d2c", "#cb843a", "#edb651")


def plan(world, seed):
    """Equilibrar las variantes al cargar evitando repetir fila o columna contigua. Una baja no redistribuye los demás edificios."""
    result = {}
    for kind, choices in VARIANTS.items():
        rng = Random(f"town/{seed}/{kind}")
        counts = dict.fromkeys(choices, 0)
        above = {}
        for y, row in enumerate(world.grid):
            previous = None
            for x, cell in enumerate(row):
                if not cell.world_object or cell.world_object.name.lower() != kind:
                    continue
                pool = [n for n in choices if n not in (previous, above.get(x))]
                rng.shuffle(pool)
                previous = min(pool, key=counts.get)
                counts[previous] += 1
                above[x] = previous
                result[kind, x, y] = previous
    return result


class PixelArt:
    def __init__(self, painter):
        self.p = painter

    def rect(self, x, y, w, h, color):
        self.p.fillRect(x, y, w, h, QColor(color))

    def panel(self, x, y, w, h, color):
        self.rect(x, y, w, h, INK)
        self.rect(x+1, y+1, w-2, h-2, color)

    def roof(self, x, y, width, height, palette):
        r = self.rect
        dark, mid, light, glint = palette
        for i in range(height):
            edge = (height-i)//3
            a, b = x+edge, width-2*edge
            r(a, y+i, b, 1, INK)
            r(a+1, y+i, b-2, 1, (light, mid, mid, dark)[i % 4])
            for j in range(3+(i//4 % 2)*2, b-2, 5):
                r(a+j, y+i, 1, 1, dark if i % 4 else glint)
        r(x, y+height, width, 2, INK)
        r(x+1, y+height, width-2, 1, dark)
        r(x+height//3, y, width-2*(height//3), 1, INK)
        r(x+height//3+1, y+1, width-2*(height//3)-2, 1, glint)

    def window(self, x, y):
        r = self.rect
        self.panel(x, y, 6, 8, "#45505a")
        r(x+1, y+1, 2, 2, "#adc5bc")
        r(x+1, y+4, 4, 3, GOLD)
        r(x+3, y+1, 1, 6, WOOD)
        r(x-1, y+8, 8, 1, OAK)

    def gable(self, x, y, palette):
        r = self.rect
        for i in range(13):
            w = i*3//4
            r(x-w-2, y+i, w*2+5, 1, INK)
            r(x-w-1, y+i, w*2+3, 1, palette[2])
            if w >= 2:
                r(x-w+1, y+i, w*2-1, 1, WOOD)
                r(x-w+2, y+i, w*2-3, 1, PLASTER)
        r(x, y+4, 1, 9, WOOD)
        r(x-7, y+12, 15, 2, WOOD)
        self.panel(x-2, y+7, 5, 6, "#5e5551")

    def crate(self, x, y):
        self.panel(x, y, 8, 8, OAK)
        self.rect(x+1, y+1, 6, 1, GOLD)
        for i in range(6):
            self.rect(x+1+i, y+6-i, 1, 1, WOOD)

    def awning(self, x, y, accent):
        for i in range(6):
            a = x+i*4
            self.rect(a, y, 4, 7, INK)
            self.rect(a, y+1, 4, 4, accent if i%2 else "#fff0bf")
            self.rect(a, y+5, 3, 2, "#813b29" if i%2 else "#cea66a")

    def house(self, name):
        r = self.rect
        tall = name == "house_residence"
        shop = name == "house_shop"
        barn = name == "house_warehouse"
        palette = SLATE if shop else OCHRE if not (barn or tall) else RED
        y = 20 if tall else 29
        self.panel(5, y, 32, 48-y, PLASTER if not barn else OAK)
        r(6, y+1, 30, 3, "#be8950" if not barn else WOOD)
        r(32, y+4, 4, 40-y, "#bf905e")
        for i in range(6, 36, 5):
            r(i, 44, 4, 3, STONE)
            r(i, 44, 4, 1, "#d7bc91")
        for i in (6, 15, 25, 34):
            r(i, y+2, 2, 42-y, WOOD)
        r(5, 31, 32, 2, WOOD)
        if tall or shop:
            self.panel(29, y-18, 5, 12, "#b46c4b")
            self.panel(28, y-19, 7, 4, STONE)
        self.roof(1, y-11, 40, 12, palette)
        if tall:
            self.gable(15, 4, palette)
            for i in (8, 18, 27):
                self.window(i, 23)
            r(4, 32, 34, 2, INK)
        if not (barn or tall or shop):
            self.panel(17, 21, 8, 8, WOOD)
            for x in (19, 21, 23):
                r(x, 23, 1, 5, GOLD)
            r(14, 21, 14, 2, INK)
            r(15, 21, 12, 1, OAK)
        if barn:
            self.gable(21, 15, palette)
        if tall or shop:
            self.panel(17, 34, 8, 13, OAK)
            r(19, 35, 1, 11, WOOD)
            r(22, 40, 1, 2, GOLD)
            self.window(8, 35)
            self.window(27, 35)
            if shop:
                self.awning(4, 30, "#c6452c")
                self.crate(30, 40)
                r(4, 43, 13, 4, WOOD)
                for i in range(5, 17, 3):
                    r(i, 41, 2, 2, GOLD if i%2 else "#a1b84f")
            else:
                for i in (8, 27):
                    r(i, 42, 6, 2, "#647433")
                    r(i+2, 41, 2, 2, "#e74d35")
        else:
            self.panel(11, 32, 20, 16, WOOD if barn else "#362226")
            if barn:
                for i in range(12, 30, 3):
                    r(i, 33, 2, 14, OAK)
                for i in range(13):
                    r(14+i, 33+i, 2, 1, INK)
                    r(26-i, 33+i, 2, 1, INK)
                r(20, 33, 2, 14, INK)
                self.crate(31, 40)
            else:
                r(20, 32, 2, 15, OAK)
                for i in (37, 42):
                    r(9, i, 24, 2, OAK)
                    r(9, i, 24, 1, GOLD)
                for i in (3, 10):
                    self.panel(i, 41, 8, 7, "#e8ac42")
                    r(i+3, 42, 1, 5, WOOD)

    def supply(self, name):
        r = self.rect
        if name == "supplies_well":
            self.panel(6, 19, 21, 12, STONE)
            for i in (21, 25, 29):
                for j in range(7+(i//4%2)*3, 24, 6):
                    r(j, i, 5, 1, "#dcc498")
            self.panel(4, 17, 25, 5, "#b5a68f")
            r(8, 18, 17, 2, "#274a50")
            for i in (7, 24):
                r(i, 10, 2, 10, WOOD)
            r(9, 14, 15, 1, WOOD)
            r(16, 14, 1, 6, GOLD)
            self.roof(2, 3, 28, 8, RED)
        elif name == "supplies_cart":
            self.crate(5, 11)
            self.crate(13, 10)
            self.panel(2, 17, 23, 9, OAK)
            r(3, 18, 21, 1, GOLD)
            r(20, 23, 12, 2, WOOD)
            for x in (4, 16):
                self.panel(x, 23, 8, 8, STONE)
                r(x+2, 25, 4, 4, INK)
                r(x+3, 26, 2, 2, GOLD)
        else:
            for x in (6, 24):
                r(x, 9, 2, 21, WOOD)
            self.awning(4, 6, "#b83a24")
            self.panel(4, 20, 24, 10, OAK)
            for i in range(6, 26, 4):
                r(i, 17, 4, 3, GOLD if i%3 else "#a7c05c")
                r(i, 22, 1, 7, WOOD)
            self.crate(22, 24)


def render(name, size):
    width, height = (42, 48) if name.startswith("house_") else (33, 33)
    pixmap = QPixmap(width, height)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    try:
        art = PixelArt(painter)
        if name.startswith("house_"):
            art.house(name)
        else:
            art.supply(name)
    finally:
        painter.end()
    if name in ("house_stable", "house_warehouse", "house_shop"):
        pixmap = pixmap.copy(0, 8, 42, 40)
    return pixmap.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio,
                         Qt.TransformationMode.FastTransformation)
