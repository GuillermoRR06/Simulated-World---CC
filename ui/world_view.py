from PySide6.QtWidgets import (
    QGraphicsView,
    QGraphicsScene,
    QGraphicsItemGroup,
    QGraphicsPixmapItem,
    QGraphicsTextItem,
)

from PySide6.QtGui import (
    QBrush,
    QTransform,
    QPen,
    QColor,
    QFont,
    QFontMetrics,
    QGuiApplication,
)
from . import ramparts
from .asset_manager import AssetManager
from .ground_detail import add_ground_detail
from .architecture import plan
from .terrain_autotile import is_road_surface, road_mask, road_asset_name
from .fortification_autotile import is_fortification, wall_mask, fortification_asset_name
from .sprite_animation import SpritePose, frame_index
from .visual_geometry import (FOOT, sprite_extent, sprite_offset, shadow_rect, depth_z, departure_z)

from PySide6.QtCore import Qt, Signal, QPointF, QVariantAnimation, QEasingCurve

from simulation.model.world import World
from simulation.model.combat_event import CombatEvent
from simulation.model.communication_event import CommunicationEvent


class WorldView(QGraphicsView):

    USE_ARCHITECTURE = True
    USE_GROUND_DETAIL = True
    LANDSCAPE_SEED = 71
    USE_SOFT_GRASS = True  # False to use your existing grass.png
    USE_AUTOTILE_ROADS = True  # False to use your existing road.png
    USE_RAMPARTS = True
    USE_AUTOTILE_WALLS = True  # False to use original wall/tower/gate PNGs
    USE_ENTITY_SHADOWS = True
    USE_LARGER_SPRITES = True
    USE_ANIMATED_SPRITES = True

    selection_changed = Signal(object)
    cell_clicked = Signal(int, int)
    view_changed = Signal()

    def __init__(
        self,
        world: World,
        cell_size: int = 40
    ):
        super().__init__()

        self.world = world
        self.cell_size = cell_size

        self.selected_creature = None

        self.scene = QGraphicsScene(self)

        self.setScene(
            self.scene
        )

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.assets = AssetManager()

        # Cache de representaciones graficas, no de estados del mundo.
        self._terrain_ready = False
        self._rampart_cache = {}
        self._object_items = {}
        self._object_visual_names = {}
        self._creature_items = {}
        self._motion = {}
        self._health_bars = {}
        self._sprite_items = {}
        self._sprite_poses = {}
        self._sprite_keys = {}
        self._effects = []
        self._speech = []
        self._waves = []
        # Efectos visuales de ciclo de vida. Nunca contienen entidades activas
        # que deban intervenir en las reglas del mundo.
        self._births = {}
        self._departures = []
        self._debris = []

        self._animation = QVariantAnimation(self)
        self._animation.setStartValue(0.0)
        self._animation.setEndValue(1.0)
        self._animation.setEasingCurve(QEasingCurve(QEasingCurve.Type.Linear))
        self._animation.valueChanged.connect(self._animate_frame)
        self._animation.finished.connect(self._finish_animation)

        self._pan_last_pos = None

        self.setTransformationAnchor(
            QGraphicsView.ViewportAnchor.AnchorUnderMouse
        )
        self.setMouseTracking(True)

        self.draw_world()
        self.reset_view()

    @property
    def _min_zoom(self) -> float:
        # Usar el viewport sin barras evita que su aparición o desaparición
        # cambie el límite mientras hacemos zoom. Un píxel adicional cubre
        # posibles redondeos de la posición de las barras de desplazamiento.
        size = self.maximumViewportSize()
        width = self.world.width * self.cell_size
        height = self.world.height * self.cell_size
        return max(
            max(1, size.width() + 1) / width,
            max(1, size.height() + 1) / height,
        )

    @property
    def _max_zoom(self) -> float:
        # En mapas pequeños sigue siendo posible acercarse después de cubrir
        # toda la ventana.
        return max(3.0, 3.0 * self._min_zoom)


    def draw_world(
        self, animate: bool = False, duration: int = 240,
        combat_events: list[CombatEvent] | tuple[CombatEvent, ...] = (),
        communication_events: list[CommunicationEvent] | tuple[CommunicationEvent, ...] = (),
    ):
        # El terreno se dibuja una sola vez por mapa.
        if not self._terrain_ready:
            # La cámara solo puede navegar por los límites del terreno.
            # Los sprites pueden ocupar más de una casilla; el viewport
            # recorta las partes que queden fuera del área visible.
            self.scene.setSceneRect(
                0, 0,
                self.world.width * self.cell_size,
                self.world.height * self.cell_size,
            )
            self._low_sections = ramparts.low_sections(self.world)
            self._revealed = set()
            self._architecture = plan(self.world, self.LANDSCAPE_SEED) if self.USE_ARCHITECTURE else {}
            self._draw_terrain()
            self._terrain_ready = True

        # Limpiar efectos anteriores antes de crear los de este tick.
        # Mantener la posicion visible de los sprites vivos.
        if animate:
            self._animation.stop()
            self._motion.clear()
            self._clear_effects()

        self._sync_objects(animate=animate)

        creatures = self.world.get_creatures()
        living = set(creatures)

        # Eliminar las representaciones de las criaturas que ya no existen.
        for creature in list(self._creature_items):
            if creature not in living:
                item, selection = self._creature_items.pop(creature)
                self._motion.pop(creature, None)
                self._births.pop(creature, None)
                self._sprite_items.pop(creature, None)
                self._sprite_poses.pop(creature, None)
                self._sprite_keys.pop(creature, None)
                bars = self._health_bars.pop(creature, ())
                # Una retirada manual durante la preparacion no es una muerte.
                died = (not creature.is_alive() or
                        creature.age >= creature.species.lifespan)
                if animate and died:
                    selection.setVisible(False)
                    for bar in bars:
                        bar.setVisible(False)
                    self._fade_departure(item, drop=self.cell_size * 0.14)
                else:
                    self.scene.removeItem(item)

        if self.selected_creature not in living:
            self.selected_creature = None

        # One action per turn. Only an already-present creature which stayed
        # in the attack origin can be attributed the attack; never a newborn
        # or a different creature that moved into the cell this tick.
        attacks = {event.origin: event.target for event in combat_events
                   if event.action == "attack" and event.origin != event.target} if animate else {}

        for creature in creatures:
            destination = QPointF(
                creature.x * self.cell_size,
                creature.y * self.cell_size,
            )

            # Las criaturas nuevas aparecen en su casilla real.
            if creature not in self._creature_items:
                item, selection = self._create_creature_item(creature)
                item.setPos(destination)
                self._creature_items[creature] = (item, selection)
                self._sprite_poses[creature] = SpritePose((creature.x, creature.y))
                if animate:
                    item.setTransformOriginPoint(self.cell_size / 2, self.cell_size * FOOT)
                    self._births[creature] = item
            else:
                item, selection = self._creature_items[creature]

                if animate:
                    origin = item.pos()
                    if origin != destination:
                        self._motion[creature] = (origin, destination)
                elif creature not in self._motion:
                    item.setPos(destination)

            pose = self._sprite_poses[creature]
            cell = (creature.x, creature.y)
            if animate:
                target = attacks.get(cell) if creature not in self._births else None
                pose.update(cell, target, creature in self._motion)
                if creature in self._births:
                    pose.idle()
            elif cell != pose.cell:
                # Manual changes are not animated; preserve facing of the move.
                pose.update(cell)
                pose.idle()
            self._update_depth(item, creature=True)
            selection.setVisible(creature is self.selected_creature)
            self._update_health_bar(creature)
            if not animate and creature not in self._motion and pose.action == "idle":
                self._show_sprite_frame(creature, 0)

        self._reveal_units()
        # Los efectos no dependen de que haya criaturas desplazandose.
        if animate:
            self._create_combat_effects(combat_events)
            self._create_communication_effects(communication_events)
            if (self._motion or self._effects or self._speech or self._waves
                    or self._births or self._departures or self._debris
                    or any(p.action != "idle" for p in self._sprite_poses.values())):
                self._animation.setDuration(max(1, duration))
                self._animation.setCurrentTime(0)
                self._animate_frame(0.0)
                self._animation.start()

        self.view_changed.emit()

    def _show_sprite_frame(self, creature, progress):
        if not self.USE_ANIMATED_SPRITES:
            return
        sprite = self._sprite_items.get(creature)
        pose = self._sprite_poses.get(creature)
        if sprite is None or pose is None:
            return
        extent = (sprite_extent("creature", creature.species.name, self.cell_size)
                  if self.USE_LARGER_SPRITES else self.cell_size)
        index = frame_index(pose.action, progress, self._animation.duration())
        key = (pose.facing, pose.action, index, extent)
        if self._sprite_keys.get(creature) == key:
            return
        pixmap = self.assets.creature_frame(creature.species.name, *key)
        if pixmap is not None:
            # Frames have the same canvas and anchor. Neither the group nor
            # the selection, shadow, health bar or logical position is changed.
            sprite.setPixmap(pixmap)
            self._sprite_keys[creature] = key

    def _animate_frame(self, progress):
        t = float(progress)

        for creature, (origin, destination) in self._motion.items():
            item, _ = self._creature_items[creature]
            item.setPos(
                origin.x() + (destination.x() - origin.x()) * t,
                origin.y() + (destination.y() - origin.y()) * t,
            )
            self._update_depth(item, creature=True)

        self._reveal_units()
        for creature, pose in self._sprite_poses.items():
            self._show_sprite_frame(creature, t)

        for item, origin, rise in self._effects:
            item.setPos(origin.x(), origin.y() - rise * t)
            item.setOpacity(max(0.0, 1.0 - t))

        # Aparicion de una criatura nueva: escala y opacidad.
        for item in self._births.values():
            item.setOpacity(0.25 + 0.75 * t)
            item.setScale(0.65 + 0.35 * t)

        # Representaciones de muertos/objetos agotados, ya fuera del modelo.
        for item, origin, drop in self._departures:
            item.setPos(origin.x(), origin.y() + drop * t)
            item.setOpacity(1.0 - t)
            item.setScale(1.0 - 0.2 * t)

        # Fragmentos decorativos; sin consultar el RNG de la simulacion.
        for item, origin, delta in self._debris:
            item.setPos(origin.x() + delta.x() * t,
                        origin.y() + delta.y() * t)
            item.setOpacity(1.0 - t)

        # Los mensajes permanecen legibles durante la mayor parte del intervalo.
        for item, origin in self._speech:
            fade = max(0.0, (t - 0.65) / 0.35)
            item.setPos(origin.x(), origin.y() - self.cell_size * 0.08 * fade)
            item.setOpacity(max(0.0, 1.0 - fade))

        # Dos ondas con un pequeno retraso entre ellas.
        for item, center, delay in self._waves:
            q = max(0.0, min(1.0, (t - delay) / (1.0 - delay)))
            radius = self.cell_size * (0.30 + q * 1.10)
            item.setRect(center.x() - radius, center.y() - radius,
                         2 * radius, 2 * radius)
            item.setOpacity(0.0 if t < delay else 0.85 * (1.0 - q))

    def _finish_animation(self):
        for creature, (_, destination) in self._motion.items():
            item, _ = self._creature_items[creature]
            item.setPos(destination)
            self._update_depth(item, creature=True)

        self._motion.clear()
        self._clear_effects()

    def _clear_effects(self):
        for creature, pose in self._sprite_poses.items():
            pose.idle()
            self._show_sprite_frame(creature, 0)
        for item, _, _ in self._effects:
            self.scene.removeItem(item)
        self._effects.clear()
        for item, _ in self._speech:
            self.scene.removeItem(item)
        self._speech.clear()
        for item, _, _ in self._waves:
            self.scene.removeItem(item)
        self._waves.clear()
        # Los nacimientos interrumpidos deben quedar completamente visibles.
        for item in self._births.values():
            item.setScale(1.0)
            item.setOpacity(1.0)
        self._births.clear()
        for item, _, _ in self._departures:
            self.scene.removeItem(item)
        self._departures.clear()
        for item, _, _ in self._debris:
            self.scene.removeItem(item)
        self._debris.clear()

    def _fade_departure(self, item, drop=0.0):
        item.setTransformOriginPoint(self.cell_size / 2, self.cell_size * FOOT)
        item.setOpacity(1.0)
        item.setScale(1.0)
        # Preserve depth, but keep the fading sprite behind a new occupant.
        item.setZValue(departure_z(item.zValue(), self.world.height))
        self._departures.append((item, QPointF(item.pos()), drop))

    def _add_debris(self, position, name):
        size = self.cell_size
        x, y = position
        center = QPointF((x + 0.5) * size, (y + 0.5) * size)
        fragment = max(2.0, size * 0.10)
        palette = ("#A6A6A0", "#C6C0A9", "#777D76")
        if name.lower() in ("tree", "house"):
            palette = ("#97714B", "#C2A477", "#71864D")
        for i, (dx, dy) in enumerate(((-1, -1), (0, -1), (1, -1),
                                     (-1, 0), (1, 0),
                                     (-1, 1), (0, 1), (1, 1))):
            item = self.scene.addRect(
                -fragment / 2, -fragment / 2, fragment, fragment,
                QPen(Qt.PenStyle.NoPen), QBrush(QColor(palette[i % len(palette)])),
            )
            item.setZValue(3)
            item.setRotation(15 + 23 * i)
            origin = center + QPointF(dx * size * 0.12, dy * size * 0.12)
            delta = QPointF(dx * size * 0.40, dy * size * 0.40)
            item.setPos(origin)
            self._debris.append((item, origin, delta))

    def _create_communication_effects(self, events):
        # Una burbuja por casilla y tick: el log conserva todos los mensajes.
        speech = {}
        roars = set()
        for event in events:
            if not self.world.is_inside(*event.origin):
                continue
            if event.action == "say" and event.message:
                speech[event.origin] = event.message
            elif event.action == "roar":
                roars.add(event.origin)

        for origin in sorted(roars):
            self._add_roar_waves(origin)
        for origin, message in speech.items():
            self._add_speech_bubble(origin, message)

    def _add_roar_waves(self, origin):
        size = self.cell_size
        x, y = origin
        center = QPointF((x + 0.5) * size, (y + 0.5) * size)
        pen = QPen(QColor("#F2D48B"))
        pen.setWidthF(max(1.0, size * 0.045))
        for delay in (0.0, 0.22):
            item = self.scene.addEllipse(0, 0, 0, 0, pen)
            item.setZValue(4)
            self._waves.append((item, center, delay))

    def _add_speech_bubble(self, origin, message):
        size = self.cell_size
        font = QFont()
        font.setPixelSize(max(9, int(size * 0.27)))
        padding = max(2.0, size * 0.09)
        map_width = self.world.width * size
        map_height = self.world.height * size
        # No interpretar contenido como HTML ni dibujar textos ilimitados.
        message = " ".join(message.split())
        if not message:
            return
        if len(message) > 160:
            message = message[:159] + "..."
        width_limit = max(1, int(min(3.5 * size, map_width) - 2 * padding))
        message = QFontMetrics(font).elidedText(
            message, Qt.TextElideMode.ElideRight, width_limit
        )
        if not message:
            return

        group = QGraphicsItemGroup()
        self.scene.addItem(group)
        group.setZValue(6)
        text = self.scene.addSimpleText(message, font)
        text.setBrush(QBrush(QColor("#F7E9C5")))
        bounds = text.boundingRect()
        width = bounds.width() + 2 * padding
        height = bounds.height() + 2 * padding
        border = QPen(QColor("#CBB986"))
        border.setWidthF(1.0)
        bg = self.scene.addRect(0, 0, width, height, border,
                                QBrush(QColor("#26343D")))
        group.addToGroup(bg)
        bg.setZValue(0)
        group.addToGroup(text)
        text.setPos(padding, padding)
        text.setZValue(1)

        x, y = origin
        left = max(0.0, min((x + 0.5) * size - width / 2, map_width - width))
        top = y * size - height - 2.0
        if top < 0:
            top = min((y + 1) * size + 2.0, max(0.0, map_height - height))
        position = QPointF(left, top)
        group.setPos(position)
        self._speech.append((group, position))

    def _create_combat_effects(self, events):
        # Coordenadas del instante de la accion, no de posiciones posteriores.
        size = self.cell_size
        slots = {}

        for event in events:
            if event.origin != event.target:
                ox, oy = event.origin
                tx, ty = event.target
                color = "#FFD39A" if event.action == "attack" else "#B9E68D"
                pen = QPen(QColor(color))
                pen.setWidthF(max(1.0, size * 0.075))
                line = self.scene.addLine(
                    (ox + 0.5) * size, (oy + 0.5) * size,
                    (tx + 0.5) * size, (ty + 0.5) * size, pen,
                )
                line.setZValue(4)
                self._effects.append((line, QPointF(0, 0), 0.0))

            if event.target_change:
                color = ("#FF7771" if event.target_change < 0 else "#B5EF88")
                suffix = "" if event.target_kind == "creature" else " R"
                self._add_floating_text(
                    event.target, f"{event.target_change:+d}{suffix}", color, slots
                )

            if event.actor_change:
                color = "#B5EF88" if event.actor_change > 0 else "#FF7771"
                self._add_floating_text(
                    event.origin, f"{event.actor_change:+d}", color, slots
                )

    def _add_floating_text(self, position, value, color, slots):
        size = self.cell_size
        font = QFont()
        font.setPixelSize(max(10, int(size * 0.31)))
        font.setBold(True)
        item = self.scene.addSimpleText(value, font)
        item.setBrush(QBrush(QColor(color)))
        pen = QPen(QColor("#202820"))
        pen.setWidthF(0.5)
        item.setPen(pen)
        item.setZValue(5)

        x, y = position
        slot = slots.get(position, 0)
        slots[position] = slot + 1
        origin = QPointF(
            (x + 0.5) * size - item.boundingRect().width() / 2,
            (y + 0.30) * size + slot * size * 0.32,
        )
        item.setPos(origin)
        self._effects.append((item, origin, size * 0.25))

    def _draw_terrain(self):
        size = self.cell_size
        grass_name = "grass_soft" if self.USE_SOFT_GRASS else "grass"

        for y, row in enumerate(self.world.grid):
            for x, cell in enumerate(row):
                screen_x = x * size
                screen_y = y * size
                name = cell.terrain.name
                road = self.USE_AUTOTILE_ROADS and is_road_surface(self.world, x, y)
                base = "Grass" if road else name
                background = self.scene.addRect(
                    screen_x, screen_y, size, size,
                    QPen(Qt.PenStyle.NoPen),
                    QBrush(self._terrain_color(base)),
                )
                background.setZValue(-1)

                if base.lower() == "grass":
                    item = self._draw_sprite(
                        "terrain", grass_name, screen_x, screen_y, 0,
                    )
                    if item is None and grass_name != "grass":
                        self._draw_sprite("terrain", "grass", screen_x, screen_y, 0)
                else:
                    self._draw_sprite("terrain", base, screen_x, screen_y, 0)

                if road:
                    name = road_asset_name(road_mask(self.world, x, y))
                    item = self._draw_sprite(
                        "terrain", name, screen_x, screen_y, 0.1,
                    )
                    if item is None:
                        self._draw_sprite("terrain", "road", screen_x, screen_y, 0.1)

        if self.USE_GROUND_DETAIL:
            add_ground_detail(self.scene, self.world, size, self.LANDSCAPE_SEED)

    def _sync_objects(self, animate=False):
        objects = {
            (x, y): cell.world_object
            for y, row in enumerate(self.world.grid)
            for x, cell in enumerate(row)
            if cell.world_object is not None
        }

        # Solo retirar los objetos eliminados o reemplazados.
        for position, (obj, item) in list(self._object_items.items()):
            if objects.get(position) is not obj:
                del self._object_items[position]
                self._object_visual_names.pop(position, None)
                if animate and obj.resource <= 0:
                    self._fade_departure(item)
                    self._add_debris(position, obj.name)
                else:
                    self.scene.removeItem(item)

        # Los vecinos pueden cambiar aunque la instancia de objeto sea la misma.
        # Calcular la variante desde el modelo actual, no desde los items de Qt.
        for (x, y), obj in objects.items():
            position = (x, y)
            name = self._object_asset_name(obj, x, y)
            previous = self._object_items.get(position)
            if previous is not None:
                if self._object_visual_names.get(position) == name:
                    continue
                # Cambio topologico, no destruccion: no crear particulas ni fundido.
                _, old_item = previous
                self.scene.removeItem(old_item)

            if isinstance(name, tuple):
                item = self._rampart_item(name)
            else:
                item = self._create_visual(
                    "object", name, obj.char, QColor("#666666"), 1,
                )
            item.setPos(x * self.cell_size, y * self.cell_size)
            self._update_depth(item)
            self._object_items[position] = (obj, item)
            self._object_visual_names[position] = name

    def _object_asset_name(self, obj, x, y):
        variant = self._architecture.get((obj.name.lower(), x, y))
        if variant is not None:
            return variant
        if self.USE_AUTOTILE_WALLS and is_fortification(obj):
            if self.USE_RAMPARTS:
                return ramparts.key(self.world, obj, x, y, self._low_sections)
            name = fortification_asset_name(obj.name, wall_mask(self.world, x, y))
            # Preserve original assets as fallback if a variant is missing.
            if self.assets.get("object", name, self.cell_size) is not None:
                return name
        return obj.name

    def _rampart_item(self, key):
        size = self.cell_size
        if key not in self._rampart_cache:
            self._rampart_cache[key] = ramparts.paint(*key, size)
        pixmap = self._rampart_cache[key]
        group = QGraphicsItemGroup()
        self.scene.addItem(group)
        if self.USE_ENTITY_SHADOWS:
            shadow = self.scene.addRect(0, size*.93, size, size*.19,
                                        QPen(Qt.PenStyle.NoPen), QBrush(QColor(39, 31, 25, 80)))
            group.addToGroup(shadow)
            shadow.setZValue(-1)
        sprite = self.scene.addPixmap(pixmap)
        sprite.setPos(0, size - pixmap.height())
        group.addToGroup(sprite)
        return group

    def _reveal_units(self):
        if not self.USE_RAMPARTS:
            return
        size = self.cell_size
        behind = set()
        for item, _ in self._creature_items.values():
            for x in (int(item.x()/size+.12), int(item.x()/size+.88)):
                behind.add((x, round(item.y()/size)+1))
        for pos in behind | self._revealed:
            if isinstance(self._object_visual_names.get(pos), tuple):
                item = self._object_items[pos][1]
                item.setOpacity(.42 if pos in behind and item.boundingRect().top() < 0 else 1.)
        self._revealed = behind

    def _update_depth(self, item, creature=False):
        item.setZValue(depth_z(item.pos().y(), self.cell_size,
                               self.world.height, creature))

    def _create_visual(self, category, name, text, color, layer):
        group = QGraphicsItemGroup()
        self.scene.addItem(group)
        group.setZValue(layer)

        if self.USE_ENTITY_SHADOWS:
            geometry = shadow_rect(category, name, self.cell_size)
            if geometry is not None:
                shadow = self.scene.addEllipse(
                    *geometry, QPen(Qt.PenStyle.NoPen),
                    QBrush(QColor(23, 34, 20, 85)),
                )
                group.addToGroup(shadow)
                shadow.setZValue(-1)

        extent = (sprite_extent(category, name, self.cell_size)
                  if self.USE_LARGER_SPRITES else self.cell_size)
        sprite = self._draw_sprite(category, name, 0, 0, 0,
                                   extent=extent, anchor_feet=self.USE_LARGER_SPRITES)

        if sprite is not None:
            group.addToGroup(sprite)
            sprite.setZValue(0)
        else:
            margin = min(6 if category == "creature" else 8, self.cell_size / 4)
            size = self.cell_size - 2 * margin
            shape = self.scene.addEllipse if category == "creature" else self.scene.addRect
            item = shape(
                margin, margin, size, size,
                QPen(QColor("#222222")), QBrush(color),
            )
            group.addToGroup(item)
            group.addToGroup(self._draw_centered_text(text, 0, 0))

        return group

    def _create_creature_item(self, creature):
        group = self._create_visual(
            "creature", creature.species.name,
            creature.species.name[:1].upper(),
            self._faction_color(creature.species.faction), 2,
        )

        pen = QPen(Qt.GlobalColor.yellow)
        pen.setWidth(3)
        selection = self.scene.addRect(
            1.5, 1.5, self.cell_size - 3, self.cell_size - 3,
            pen, QBrush(Qt.BrushStyle.NoBrush),
        )
        selection.setZValue(3)
        group.addToGroup(selection)
        selection.setVisible(False)
        sprite = next((item for item in group.childItems()
                       if isinstance(item, QGraphicsPixmapItem)), None)
        if sprite is not None:
            self._sprite_items[creature] = sprite
        self._create_health_bar(creature, group)
        return group, selection

    def _create_health_bar(self, creature, group):
        size = self.cell_size
        # Position the bar above the actual sprite, including taller titans.
        sprite_top = min(0.0, group.boundingRect().top())
        x, y = size * 0.1, sprite_top - size * 0.10
        width, height = size * 0.8, max(2.0, size * 0.085)
        no_pen = QPen(Qt.PenStyle.NoPen)
        background = self.scene.addRect(
            x, y, width, height, no_pen, QBrush(QColor("#202820"))
        )
        group.addToGroup(background)
        background.setZValue(4)
        fill = self.scene.addRect(
            x, y, width, height, no_pen, QBrush(QColor("#9ED280"))
        )
        group.addToGroup(fill)
        fill.setZValue(5)
        self._health_bars[creature] = (background, fill)

    def _update_health_bar(self, creature):
        background, fill = self._health_bars[creature]
        ratio = max(0.0, min(1.0, creature.health / creature.species.initial_health))
        rect = background.rect()
        fill.setRect(rect.x(), rect.y(), rect.width() * ratio, rect.height())
        if ratio > 0.6:
            color = "#9ED280"
        elif ratio > 0.3:
            color = "#E2AF58"
        else:
            color = "#FF7771"
        fill.setBrush(QBrush(QColor(color)))

    def mousePressEvent(self, event):

        if event.button() == Qt.MouseButton.MiddleButton:

            self._pan_last_pos = (
                event.position().toPoint()
            )

            self.viewport().setCursor(
                Qt.CursorShape.ClosedHandCursor
            )

            event.accept()
            return

        if event.button() != Qt.MouseButton.LeftButton:

            super().mousePressEvent(event)
            return

        scene_position = self.mapToScene(
            event.position().toPoint()
        )

        x = int(
            scene_position.x() // self.cell_size
        )

        y = int(
            scene_position.y() // self.cell_size
        )

        if not self.world.is_inside(x, y):
            return

        # Identificar primero el sprite visible, incluso si esta en movimiento.
        clicked_creature = None
        # Ignorar efectos superpuestos para seleccionar el sprite visible.
        for hit in self.items(event.position().toPoint()):
            for creature, (item, _) in self._creature_items.items():
                if hit is item or item.isAncestorOf(hit):
                    clicked_creature = creature
                    break
            if clicked_creature is not None:
                break

        self.cell_clicked.emit(x, y)
        cell = self.world.get_cell(x, y)

        # Durante la preparacion, la senal puede haber retirado la criatura.
        if clicked_creature is not None and clicked_creature.x is not None and clicked_creature.y is not None:
            self.selected_creature = clicked_creature
        else:
            self.selected_creature = cell.creature

        self.selection_changed.emit(
            self.selected_creature
        )

        self.draw_world()

        event.accept()



    def _terrain_color(
    self,
    terrain_name: str
) -> QColor:

        name = terrain_name.lower()

        if name == "grass":
            return QColor("#82965D")

        if name == "forest":
            return QColor("#557A46")

        if name == "water":
            return QColor("#6997B7")

        if name == "sand":
            return QColor("#C8B27D")

        return QColor("#A5A5A5")

    def _faction_color(
    self,
    faction: str
) -> QColor:

        name = faction.lower()

        if name == "eldia":
            return QColor("#4E8ABF")

        if name == "marley":
            return QColor("#B55555")

        if name in (
            "titan",
            "titans",
            "titanes"
        ):
            return QColor("#A66BB7")

        return QColor("#888888")

    def _draw_centered_text(
    self,
    value: str,
    screen_x: float,
    screen_y: float
):

        text = QGraphicsTextItem(
            value
        )

        text.setZValue(2)

        text.setDefaultTextColor(
            Qt.GlobalColor.white
        )

        text_rect = text.boundingRect()

        text_x = (
            screen_x
            + (
                self.cell_size
                - text_rect.width()
            ) / 2
        )

        text_y = (
            screen_y
            + (
                self.cell_size
                - text_rect.height()
            ) / 2
        )

        text.setPos(
            text_x,
            text_y
        )

        self.scene.addItem(text)
        return text

    def set_world(
    self,
    world: World
):

        # Detener callbacks antes de destruir los items de Qt.
        self._animation.stop()
        self._motion.clear()
        self._clear_effects()
        self._health_bars.clear()
        self._sprite_items.clear()
        self._sprite_poses.clear()
        self._sprite_keys.clear()
        self._creature_items.clear()
        self._object_items.clear()
        self._object_visual_names.clear()
        self.scene.clear()
        self._terrain_ready = False

        self.world = world
        self.selected_creature = None
        self.draw_world()
        self.reset_view()

    def wheelEvent(self, event):

        delta = event.angleDelta().y()
        steps = delta / 120.0

        # Algunos dispositivos de precision solo ofrecen desplazamiento
        # en pixeles. En X11, Qt recomienda utilizar el delta angular.
        if delta == 0 and QGuiApplication.platformName() != "xcb":
            steps = event.pixelDelta().y() / 40.0

        if steps == 0:
            super().wheelEvent(event)
            return

        current_zoom = self.transform().m11()

        factor = 1.2 ** steps

        target_zoom = current_zoom * factor

        target_zoom = max(
            self._min_zoom,
            min(self._max_zoom, target_zoom)
        )

        real_factor = target_zoom / current_zoom

        if target_zoom != current_zoom:
            self.scale(
                real_factor,
                real_factor
            )

            # Solicitar el redibujado de la vista tras cambiar la escala.
            self.viewport().update()
            self.view_changed.emit()

        event.accept()

    def mouseMoveEvent(self, event):

        if self._pan_last_pos is None:

            super().mouseMoveEvent(event)
            return

        current_pos = event.position().toPoint()

        delta = current_pos - self._pan_last_pos

        horizontal = self.horizontalScrollBar()
        vertical = self.verticalScrollBar()

        horizontal.setValue(
            horizontal.value() - delta.x()
        )

        vertical.setValue(
            vertical.value() - delta.y()
        )

        self._pan_last_pos = current_pos

        event.accept()


    def mouseReleaseEvent(self, event):

        if event.button() == Qt.MouseButton.MiddleButton:

            self._pan_last_pos = None

            self.viewport().unsetCursor()

            event.accept()
            return

        super().mouseReleaseEvent(event)

    def reset_view(self):

        zoom = max(1.0, self._min_zoom)
        self.setTransform(QTransform.fromScale(zoom, zoom))

        self.centerOn(
            self.sceneRect().center()
        )
        self.viewport().update()
        self.view_changed.emit()

    def _draw_sprite(
        self,
        category: str,
        name: str,
        screen_x: float,
        screen_y: float,
        layer: float,
        *,
        extent: int | None = None,
        anchor_feet: bool = False,
    ):
        size = self.cell_size if extent is None else extent
        pixmap = None
        if category == "creature" and self.USE_ANIMATED_SPRITES:
            pixmap = self.assets.creature_frame(name, "south", "idle", 0, size)
        if pixmap is None:
            pixmap = self.assets.get(category, name, size)

        if pixmap is None:
            return None

        item = self.scene.addPixmap(pixmap)

        item.setTransformationMode(
            Qt.TransformationMode.FastTransformation
        )

        if anchor_feet:
            dx, dy = sprite_offset(category, name, pixmap.width(),
                                   pixmap.height(), self.cell_size)
        else:
            dx = (self.cell_size - pixmap.width()) / 2
            dy = (self.cell_size - pixmap.height()) / 2
        item.setPos(screen_x + dx, screen_y + dy)

        item.setZValue(layer)

        return item

    def scrollContentsBy(self, dx, dy):

        super().scrollContentsBy(dx, dy)

        self.view_changed.emit()

    def resizeEvent(self, event):

        super().resizeEvent(event)

        if getattr(self, "_terrain_ready", False):
            current = self.transform().m11()
            target = max(self._min_zoom, min(self._max_zoom, current))

            if target != current:
                center = self.mapToScene(self.viewport().rect().center())
                factor = target / current
                self.scale(factor, factor)
                self.centerOn(center)
                self.viewport().update()

        self.view_changed.emit()