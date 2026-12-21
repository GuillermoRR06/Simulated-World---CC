from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QGroupBox,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QTabWidget,
    QStackedWidget,
    QWidget,
    QScrollArea,
    QPlainTextEdit,
    )

from simulation.model.creature import Creature

from .asset_manager import AssetManager
from .theme_icons import mark
from .unit_panels import faction_color, faction_label
from simulation.perceptions.perceptions import PerceptionContext
from simulation.perceptions.nearby_perceptions import _nearest_creature
from weakref import WeakKeyDictionary


class CreatureInspector(QGroupBox):

    def __init__(self):
        super().__init__("Inspector")
        self.setMinimumWidth(224)

        self.assets = AssetManager()
        self._ids = WeakKeyDictionary()
        self._next_id = 1

        self._build_ui()

        self.clear()


    def _build_ui(self):


        outer_layout = QVBoxLayout(self)

        self.tabs = QTabWidget()

        outer_layout.addWidget(self.tabs)

        # Pestaña de información física

        ficha = QWidget()

        layout = QVBoxLayout(ficha)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(7)

        ficha_scroll = QScrollArea()

        ficha_scroll.setWidgetResizable(True)

        ficha_scroll.setWidget(ficha)

        self.pages = QStackedWidget()
        empty = QWidget()
        empty_layout = QVBoxLayout(empty)
        emblem = QLabel()
        emblem.setPixmap(mark("compass", 68, "#CBB17B"))
        emblem.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint = QLabel("Selecciona una criatura en el mapa para consultar su estado y los enemigos a su alcance.")
        hint.setObjectName("emptyHint")
        hint.setWordWrap(True)
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setMinimumHeight(76)
        empty_layout.addStretch(2)
        empty_layout.addWidget(emblem)
        empty_layout.addSpacing(8)
        empty_layout.addWidget(hint)
        empty_layout.addStretch(3)
        self.pages.addWidget(empty)
        self.pages.addWidget(ficha_scroll)
        self.tabs.addTab(self.pages, "Ficha")

        # Pestaña de ejecución Instinct

        self.runtime_output = QPlainTextEdit()

        self.runtime_output.setReadOnly(True)

        self.tabs.addTab(
            self.runtime_output,
            "Instinct"
        )

        def label(text="", style=""):
            widget = QLabel(text)
            widget.setTextFormat(Qt.TextFormat.PlainText)
            widget.setWordWrap(True)
            widget.setStyleSheet(style)
            return widget

        def section(title):
            layout.addSpacing(10)
            layout.addWidget(label(title, "color:#D9BB83;font-size:11px;font-weight:bold;"))

        def row(title, icon=None):
            line = QHBoxLayout()
            if icon:
                symbol = QLabel()
                symbol.setPixmap(mark(icon, 15, "#A6BBC6"))
                line.addWidget(symbol)
            line.addWidget(label(title, "color:#AFC1CA;"))
            value = label()
            value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            line.addWidget(value, 1)
            layout.addLayout(line)
            return value

        def bar(name):
            widget = QProgressBar()
            widget.setObjectName(name)
            widget.setTextVisible(False)
            layout.addWidget(widget)
            return widget

        identity = QHBoxLayout()
        identity.setSpacing(12)
        self.portrait = label()
        self.portrait.setObjectName("creaturePortrait")
        self.portrait.setFixedSize(72, 80)
        self.portrait.setAlignment(Qt.AlignmentFlag.AlignCenter)
        identity.addWidget(self.portrait)
        names = QVBoxLayout()
        self.number = label("", "color:#AFC1CA;font-size:11px;")
        self.name_label = label()
        self.name_label.setObjectName("creatureName")
        self.faction_label = label()
        for field in (self.number, self.name_label, self.faction_label):
            names.addWidget(field)
        identity.addLayout(names, 1)
        layout.addLayout(identity)

        section("CONDICIÓN")
        self.health_label = row("Vida")
        self.health_bar = bar("healthBar")
        self.health_reference = label("", "color:#AFC1CA;font-size:11px;")
        layout.addWidget(self.health_reference)
        self.age_label = row("Edad")
        self.age_bar = bar("ageBar")
        section("ACTIVIDAD")
        self.status = row("Estado")
        self.action = row("Última acción")
        self.traits = label("", "color:#D9BB83;")
        layout.addWidget(self.traits)
        section("ENTORNO")
        self.position_label = row("Posición", "center")
        self.vision_label = row("Visión", "compass")
        self.enemy = label("", "background:#101C25;padding:8px;border-radius:5px;")
        layout.addWidget(self.enemy)
        layout.addStretch()

    def unit_number(self, creature):
        if creature not in self._ids:
            self._ids[creature] = self._next_id
            self._next_id += 1
        return f"#{self._ids[creature]:03d}"

    def show_creature(self, creature: Creature, simulator=None):
        self.pages.setCurrentIndex(1)
        species = creature.species
        color = faction_color(species.faction)
        self.number.setText("UNIDAD  " + self.unit_number(creature))
        self.name_label.setText(species.name)
        self.faction_label.setText(faction_label(species.faction))
        if self.portrait.property("accent") != color:
            self.portrait.setProperty("accent", color)
            self.portrait.setStyleSheet(f"border:1px solid {color};")
            self.faction_label.setStyleSheet(f"color:{color};font-weight:bold;")
        image = self.assets.get("creature", species.name, 64)
        if image is None:
            self.portrait.setText(species.name[:1].upper())
        else:
            self.portrait.setPixmap(image)

        percent = creature.health * 100 // species.initial_health
        tone = "#EB796B" if percent <= 25 else "#E6B85D" if percent <= 50 else "#70B68C"
        if self.health_bar.property("tone") != tone:
            self.health_bar.setProperty("tone", tone)
            self.health_bar.setStyleSheet(
                f"QProgressBar#healthBar::chunk {{background:{tone};border-radius:4px;}}"
            )
        self.health_label.setText(f"{creature.health} PV")
        self.health_bar.setValue(max(0, min(100, percent)))
        self.health_reference.setText(f"{percent}% de la vida inicial ({species.initial_health} PV)")
        self.age_label.setText(f"{creature.age} / {species.lifespan} ticks")
        self.age_bar.setValue(min(100, 100 * creature.age // species.lifespan))
        state = creature.runtime_state
        wait = state.sleep_turns if state else creature.wait_turns_remaining
        self.status.setText(f"Espera ({wait})" if wait else "Listo" if state else "Sin programa")
        actions = {"attack": "Atacar", "move": "Moverse", "wait": "Esperar",
                   "consume": "Consumir", "say": "Hablar", "roar": "Rugir",
                   "reproduce": "Reproducirse"}
        self.action.setText(actions.get(creature.last_action, creature.last_action or "Sin registro"))
        traits = getattr(creature, "traits", None) or getattr(species, "traits", ())
        self.traits.setVisible(bool(traits))
        if traits:
            names = [traits] if isinstance(traits, str) else traits
            self.traits.setText("Rasgos · " + " · ".join(map(str, names)))
        self.position_label.setText(f"({creature.x}, {creature.y})")
        self.vision_label.setText(f"{species.vision} casillas")
        message = "Sin enemigos visibles" if simulator else "Visión no disponible"
        if simulator and creature.x is not None and creature.y is not None:
            context = PerceptionContext(simulator.world, creature, simulator.current_tick, simulator.rng)
            target = _nearest_creature(context, same_faction=False)
            if target:
                other, x, y, distance = target
                unit = "casilla" if distance == 1 else "casillas"
                message = (f"Enemigo más cercano\n{other.species.name} {self.unit_number(other)}"
                           f"\n{distance} {unit}  ·  ({x}, {y})")
        self.enemy.setText(message)
        self._show_runtime(creature)

    def clear(self):
        self.pages.setCurrentIndex(0)
        for field in (self.portrait, self.name_label, self.faction_label, self.number,
                      self.health_label, self.health_reference, self.age_label,
                      self.position_label, self.vision_label, self.enemy,
                      self.status, self.action, self.traits):
            field.clear()
        self.health_bar.setValue(0)
        self.age_bar.setValue(0)
        self.runtime_output.setPlainText("Sin criatura seleccionada")

    def _show_runtime(self, creature: Creature):

        state = creature.runtime_state

        if state is None:

            self.runtime_output.setPlainText(
                "Sin programa Instinct"
            )

            return

        status = (
            "Esperando"
            if state.sleep_turns > 0
            else "Listo"
        )

        lines = [
            "ESTADO DE EJECUCIÓN",
            f"Estado: {status}",
            f"Espera restante: {state.sleep_turns}",
            f"PC: {state.counter}",
            "",
            "PRÓXIMA INSTRUCCIÓN",
        ]

        # Próxima instrucción

        body = state.program.body

        if 0 <= state.counter < len(body):

            statement = body[state.counter]

            lines.extend([
                f"Línea: {statement.line}",
                statement.format(0)
            ])

        else:

            lines.append(
                "Sin instrucción disponible"
            )

        # Variables

        lines.extend([
            "",
            "VARIABLES"
        ])

        if state.variables:

            for name, value in sorted(
                state.variables.items()
            ):

                lines.append(
                    f"{name} = {value!r}"
                )

        else:

            lines.append(
                "Sin variables asignadas"
            )

        # Percepciones

        lines.extend([
            "",
            "PERCEPCIONES CONSULTADAS"
        ])

        if creature.last_perception_tick is None:

            lines.append(
                "Aún no ha ejecutado un turno"
            )

        else:

            lines.append(
                f"Tick: {creature.last_perception_tick}"
            )

            if creature.last_perceptions:

                for name, value in sorted(
                    creature.last_perceptions.items()
                ):

                    lines.append(
                        f"{name} = {value!r}"
                    )

            else:

                lines.append(
                    "No consultó percepciones"
                )

        # Actualizar el texto

        text = "\n".join(lines)

        if text != self.runtime_output.toPlainText():

            scrollbar = (
                self.runtime_output.verticalScrollBar()
            )

            position = scrollbar.value()

            self.runtime_output.setPlainText(text)

            scrollbar.setValue(position)