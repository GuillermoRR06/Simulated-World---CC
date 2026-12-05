"""Generate 48 deterministic, seamless 48x48 RGBA pixel-art assets.
Run from the project root: python tools/generate_fortifications.py
Only this generator requires Pillow. The game uses the included PNG files.
"""
from pathlib import Path
from PIL import Image, ImageDraw

SIZE = 48
PADDING = 4
N, E, S, W = 1, 2, 4, 8
KINDS = ('wall', 'tower', 'gate')
DEST = Path(__file__).resolve().parents[1] / 'assets' / 'objects' / 'fortification'


def footprint(mask, kind):
    # Extend the arms beyond tile boundaries so their edges have no end cap.
    pad = PADDING
    img = Image.new('L', (SIZE + pad * 2, SIZE + pad * 2), 0)
    draw = ImageDraw.Draw(img)

    def rect(x1, y1, x2, y2):
        draw.rectangle((x1 + pad, y1 + pad, x2 + pad, y2 + pad), fill=255)

    rect(10, 10, 37, 37)
    if mask & N:
        rect(10, -pad, 37, 24)
    if mask & E:
        rect(24, 10, SIZE + pad - 1, 37)
    if mask & S:
        rect(10, 24, 37, SIZE + pad - 1)
    if mask & W:
        rect(-pad, 10, 24, 37)
    if kind == 'tower':
        rect(4, 4, 43, 43)
    return img


def masonry(x, y):
    # 12x8 staggered bricks, periodic at all tile boundaries.
    row = y // 8
    u = (x + (row % 2) * 6) % 12
    v = y % 8
    if u == 0 or v == 0:
        return (104, 105, 96, 255)
    if u == 1 or v == 1:
        return (185, 183, 164, 255)
    palette = ((160, 159, 146), (169, 167, 153), (153, 154, 141))
    tone = palette[((x + (row % 2) * 6) // 12 + row) % 3]
    # A little grain, repeatable; never use the simulation RNG.
    delta = ((x * 13 + y * 7) % 5) - 2
    return tuple(c + delta for c in tone) + (255,)


def stone_base(mask, kind):
    shape = footprint(mask, kind)
    img = Image.new('RGBA', (SIZE, SIZE))
    p = PADDING
    for y in range(SIZE):
        for x in range(SIZE):
            sx, sy = x + p, y + p
            if not shape.getpixel((sx, sy)):
                continue
            # Lit north/west rim, dark south/east rim; faux depth inside tile.
            if not shape.getpixel((sx, sy + 1)) or not shape.getpixel((sx + 1, sy)):
                color = (69, 75, 68, 255)
            elif not shape.getpixel((sx, sy - 1)) or not shape.getpixel((sx - 1, sy)):
                color = (204, 201, 181, 255)
            elif not shape.getpixel((sx, sy + 3)):
                color = (114, 116, 104, 255)
            else:
                color = masonry(x, y)
            img.putpixel((x, y), color)
    return img


def tower_detail(img):
    d = ImageDraw.Draw(img)
    d.rectangle((8, 8, 39, 39), fill='#727b70', outline='#555e54')
    d.rectangle((10, 10, 37, 37), fill='#a3a595', outline='#c4c2aa')
    d.rectangle((15, 15, 32, 32), fill='#838c80', outline='#626e63')
    d.rectangle((17, 17, 30, 30), fill='#969b89')
    # Roof tiles and hatch in the tower's center.
    for y in (20, 25):
        d.line((17, y, 30, y), fill='#747e70')
    d.rectangle((21, 20, 27, 29), fill='#78664e', outline='#4e4d40')
    d.line((24, 21, 24, 28), fill='#b29b72')
    # Crenellations stay in the center, away from the shared edge profiles.
    for q in (6, 16, 26, 36):
        for x, y in ((q, 6), (q, 36), (6, q), (36, q)):
            d.rectangle((x, y, x + 5, y + 5), fill='#bbbca7', outline='#626b5e')
            d.line((x + 1, y + 1, x + 4, y + 1), fill='#ddd6bd')
            d.line((x + 1, y + 4, x + 4, y + 4), fill='#858d7e')


def gate_detail(img, mask):
    # The gate is aligned with the wall, not with the direction of passage.
    horizontal = (bool(mask & E) + bool(mask & W) >= bool(mask & N) + bool(mask & S))
    panel = Image.new('RGBA', (28, 28))
    d = ImageDraw.Draw(panel)
    d.rectangle((1, 1, 26, 26), fill='#626b5c', outline='#d1cbb0')
    d.rectangle((4, 3, 23, 24), fill='#453f33', outline='#898476')
    d.rectangle((6, 5, 21, 23), fill='#94734d')
    for x in (8, 12, 16, 20):
        d.line((x, 6, x, 22), fill='#c09a63')
        d.line((x + 1, 6, x + 1, 22), fill='#705437')
    d.line((13, 5, 13, 23), fill='#433c30', width=2)
    for y in (8, 19):
        d.rectangle((6, y, 21, y + 2), fill='#515449')
        for x in (8, 18):
            d.point((x, y + 1), fill='#d0bd8c')
    d.rectangle((3, 1, 24, 3), fill='#b2b19b', outline='#6b7164')
    d.rectangle((3, 24, 24, 26), fill='#92988a', outline='#636c60')
    if not horizontal:
        panel = panel.transpose(Image.Transpose.ROTATE_90)
    img.alpha_composite(panel, (10, 10))


def generate():
    DEST.mkdir(parents=True, exist_ok=True)
    # Boundary profiles are generated once and shared by every kind. Both
    # sides of a joined tile use exactly the same RGBA pixels on their seam.
    horizontal = stone_base(E | W, 'wall')
    vertical = stone_base(N | S, 'wall')
    for kind in KINDS:
        for mask in range(16):
            img = stone_base(mask, kind)
            if kind == 'tower':
                tower_detail(img)
            elif kind == 'gate':
                gate_detail(img, mask)
            # One-pixel common seam, even across differently shaped objects.
            if mask & N:
                img.paste(vertical.crop((0, 0, SIZE, 1)), (0, 0))
            if mask & S:
                img.paste(vertical.crop((0, 0, SIZE, 1)), (0, SIZE - 1))
            if mask & E:
                img.paste(horizontal.crop((0, 0, 1, SIZE)), (SIZE - 1, 0))
            if mask & W:
                img.paste(horizontal.crop((0, 0, 1, SIZE)), (0, 0))
            img.save(DEST / f'{kind}_{mask:02x}.png')
    print(f'Generated {len(KINDS) * 16} fortification tiles in {DEST}')


if __name__ == '__main__':
    generate()
