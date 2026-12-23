from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

from . import architecture
from .sprite_animation import FRAME_SIZE, DIRECTIONS, ACTIONS, SHEETS, sheet_rect

from .terrain_autotile import ROAD_MASKS, road_asset_name
from .fortification_autotile import FORTIFICATIONS, WALL_MASKS, fortification_asset_name


class AssetManager:
    def __init__(self):
        self.assets_dir = (
            Path(__file__).resolve().parents[1] / "assets"
        )

        self._files = {
            ("terrain", "grass"): "terrains/grass.png",
            ("terrain", "road"): "terrains/road.png",
            ("terrain", "farmland"): "terrains/farmland.png",
            ("terrain", "devastated"): "terrains/devastated.png",
            ("object", "tower"): "objects/tower.png",
            ("object", "gate"): "objects/gate.png",
            ("object", "supplies"): "objects/supplies.png",
            ("object", "ruins"): "objects/ruins.png",
            ("object", "rock"): "objects/rock.png",
            ("creature", "eldian"): "creatures/eldian.png",
            ("object", "wall"): "objects/wall.png",
            ("object", "tree"): "objects/tree.png",
            ("creature", "marleyan"): "creatures/marleyan.png",
            ("creature", "puretitan"): "creatures/pure_titan.png",
            ("object", "house"): "objects/house.png",
        }

        # Keep the old grass.png and road.png as optional fallbacks.
        self._files[("terrain", "grass_soft")] = "terrains/autotile/grass_soft.png"
        for mask in ROAD_MASKS:
            name = road_asset_name(mask)
            self._files[("terrain", name)] = f"terrains/autotile/{name}.png"

        # Fortification variants. Keep the old single images as fallbacks.
        for kind in sorted(FORTIFICATIONS):
            for mask in WALL_MASKS:
                name = fortification_asset_name(kind, mask)
                self._files[("object", name)] = f"objects/fortification/{name}.png"

        self._sheets = {}
        self._frame_cache = {}

        self._cache: dict[tuple[str, int], QPixmap | None] = {}

    def get(
        self,
        category: str,
        name: str,
        size: int,
    ) -> QPixmap | None:
        if size <= 0:
            raise ValueError("Image size must be positive")

        if category == "object" and name in architecture.SCALES:
            key = (name, size)
            if key not in self._cache:
                self._cache[key] = architecture.render(name, size)
            return self._cache[key]

        relative_path = self._files.get(
            (category, name.lower())
        )

        if relative_path is None:
            return None

        key = (relative_path, size)

        if key in self._cache:
            return self._cache[key]

        path = self.assets_dir / relative_path
        pixmap = QPixmap(str(path))

        if pixmap.isNull():
            print(f"[Assets] No se pudo cargar: {path}")
            self._cache[key] = None
            return None

        pixmap = pixmap.scaled(
            size,
            size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.FastTransformation,
        )

        self._cache[key] = pixmap
        return pixmap


    def creature_frame(self, name, direction, action, frame, size):
        """Return a cached square frame, or None for static-sprite fallback."""
        if size <= 0:
            raise ValueError("Image size must be positive")
        species = SHEETS.get(name.lower())
        if species is None:
            return None
        key = (species, direction, action, frame, size)
        if key in self._frame_cache:
            return self._frame_cache[key]
        if species not in self._sheets:
            path = self.assets_dir / "creatures" / "animated" / f"{species}.png"
            sheet = QPixmap(str(path))
            if (sheet.isNull() or sheet.width() != 8 * FRAME_SIZE
                    or sheet.height() != len(DIRECTIONS) * FRAME_SIZE):
                sheet = None
            self._sheets[species] = sheet
        sheet = self._sheets[species]
        if sheet is None:
            return None
        pixmap = sheet.copy(*sheet_rect(direction, action, frame)).scaled(
            size, size, Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.FastTransformation,
        )
        self._frame_cache[key] = pixmap
        return pixmap
