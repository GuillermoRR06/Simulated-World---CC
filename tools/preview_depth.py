"""Offline preview of Trost with the same sprite sizes/anchors/depth as WorldView.
Run from repository root with Pillow installed: python -m tools.preview_depth
"""
from pathlib import Path
from PIL import Image, ImageDraw
from ui.terrain_autotile import is_road_surface, road_mask, road_asset_name
from ui.fortification_autotile import is_fortification, wall_mask, fortification_asset_name
from ui.visual_geometry import sprite_extent, sprite_offset, shadow_rect, depth_z
from simulation.loaders.resource_catalog import ResourceCatalog
from simulation.loaders.terrain_loader import TerrainLoader
from simulation.loaders.object_loader import ObjectLoader
from simulation.loaders.map_loader import MapLoader
from simulation.loaders.map_factory import MapFactory

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
SIZE = 40
catalog = ResourceCatalog()
for p in sorted((ROOT / 'terrains').glob('*.te')):
    catalog.add_terrain(TerrainLoader().load(str(p)))
for p in sorted((ROOT / 'objects').glob('*.ob')):
    catalog.add_object(ObjectLoader().load(str(p)))
world = MapFactory(catalog).create_world(MapLoader(catalog).load(str(ROOT / 'maps/trost_district.map')))
cache = {}


def load(path, extent):
    key = path, extent
    if key not in cache:
        im = Image.open(path).convert('RGBA')
        scale = extent / max(im.size)
        im = im.resize(tuple(max(1, round(d * scale)) for d in im.size), Image.Resampling.NEAREST)
        cache[key] = im
    return cache[key]


def render(depth=True):
    margin = SIZE if depth else 0
    image = Image.new('RGBA', (world.width * SIZE + margin * 2, world.height * SIZE + margin * 2), '#26352d')
    def draw_sprite(path, category, name, x, y):
        extent = sprite_extent(category, name, SIZE) if depth else SIZE
        sprite = load(path, extent)
        dx, dy = sprite_offset(category, name, sprite.width, sprite.height, SIZE) if depth else ((SIZE - sprite.width) / 2, (SIZE - sprite.height) / 2)
        image.alpha_composite(sprite, (round(x * SIZE + dx + margin), round(y * SIZE + dy + margin)))
        return dy
    for y, row in enumerate(world.grid):
        for x, cell in enumerate(row):
            road = is_road_surface(world, x, y)
            base = 'grass' if road else cell.terrain.name.lower()
            path = ASSETS / 'terrains' / (base + '.png')
            if base == 'grass':
                path = ASSETS / 'terrains/autotile/grass_soft.png'
            draw_sprite(path, 'terrain', base, x, y)
            if road:
                name = road_asset_name(road_mask(world, x, y))
                draw_sprite(ASSETS / 'terrains/autotile' / (name + '.png'), 'terrain', name, x, y)
    entities = []
    for y, row in enumerate(world.grid):
        for x, cell in enumerate(row):
            obj = cell.world_object
            if obj is not None:
                name = obj.name.lower()
                path = ASSETS / 'objects' / (name + '.png')
                if is_fortification(obj):
                    name = fortification_asset_name(name, wall_mask(world, x, y))
                    path = ASSETS / 'objects/fortification' / (name + '.png')
                entities.append(('object', name, x, y, path))
    # Illustrative creatures placed on actual free cells, not a simulation result.
    for name, x, y in [('eldian', 10, 9), ('eldian', 11, 10), ('marleyan', 14, 12),
                       ('eldian', 20, 11), ('marleyan', 19, 9), ('pure_titan', 17, 8),
                       ('pure_titan', 24, 15), ('eldian', 13, 16)]:
        assert not world.get_cell(x, y).is_occupied()
        path = ASSETS / 'creatures' / (name + '.png')
        entities.append(('creature', name, x, y, path))
    if depth:
        entities.sort(key=lambda a: depth_z(a[3] * SIZE, SIZE, world.height, a[0] == 'creature'))
    else:
        entities.sort(key=lambda a: a[0] == 'creature')
    for category, name, x, y, path in entities:
        geometry = shadow_rect(category, name, SIZE) if depth else None
        if geometry:
            sx, sy, sw, sh = geometry
            width, height = round(sw) + 2, round(sh) + 2
            shadow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
            ImageDraw.Draw(shadow).ellipse((0, 0, width - 2, height - 2), fill=(23, 34, 20, 85))
            image.alpha_composite(shadow, (round(x * SIZE + sx + margin), round(y * SIZE + sy + margin)))
        top = draw_sprite(path, category, name, x, y)
        if category == 'creature':
            left = round(x * SIZE + 0.1 * SIZE + margin)
            by = round(y * SIZE + (min(0, top) - SIZE * 0.1 if depth else SIZE * 0.035) + margin)
            d = ImageDraw.Draw(image)
            d.rectangle((left, by, left + 31, by + 2), fill='#202820')
            d.rectangle((left, by, left + 26, by + 2), fill='#9ed280')
    return image.convert('RGB'), margin


if __name__ == '__main__':
    for depth in (False, True):
        image, pad = render(depth)
        tag = 'after' if depth else 'before'
        image.save(ROOT / f'depth_{tag}.png')
        image.crop((7 * SIZE + pad, 4 * SIZE + pad, 29 * SIZE + pad, 20 * SIZE + pad)).save(ROOT / f'depth_{tag}_detail.png')
    print('Depth previews generated')
