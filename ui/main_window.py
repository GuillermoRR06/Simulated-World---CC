from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QGroupBox,
    QSlider, QMessageBox, QSizePolicy,
    QGridLayout,

)
from PySide6.QtCore import Qt

from .simulation_controller import (
    SimulationController,
    SimulationState,
)
from .theme_icons import button_icon, mark
from .world_view import WorldView
from .preparation_panel import PreparationPanel
from .unit_panels import PopulationPanel

from simulation.model.map_definition import (
    MapDefinition
)

from simulation.model.species import Species

from .log_panel import LogPanel
from .creature_inspector import CreatureInspector

from simulation.model.creature import Creature
from .minimap import MiniMap

class MainWindow(QMainWindow):
    SPEEDS = (0.5, 1, 2, 5, 10, 15, 20, 30)

    def __init__(
        self,
        controller: SimulationController,
        available_maps: list[MapDefinition],
        available_species: list[Species]
    ):
        super().__init__()
    
        self.controller = controller
    
        self.available_maps = list(
            available_maps
        )

        self.available_species = list(
            available_species
        )
    
        self.setWindowTitle(
            "Attack on Instinct"
        )
    
        self.resize(1000, 700)
    
        self.selected_creature = None
    
        self._build_ui()
        self._connect_signals()
        self._update_state(self.controller.state)

    def _build_ui(self):

        central_widget = QWidget()

        self.setCentralWidget(
            central_widget
        )

        main_layout = QGridLayout(
            central_widget
        )

        main_layout.setContentsMargins(10, 6, 10, 10)
        main_layout.setSpacing(10)

        main_layout.setColumnStretch(0, 1)
        main_layout.setColumnStretch(1, 4)
        main_layout.setColumnStretch(2, 1)

        main_layout.setRowStretch(1, 1)

        # --------------------------------
        # Información
        # --------------------------------

        header = QWidget()
        header.setObjectName("topBand")
        top = QHBoxLayout(header)
        top.setContentsMargins(14, 5, 14, 6)

        left = QHBoxLayout()
        emblem = QLabel()
        emblem.setPixmap(mark("compass", 36, "#D8B875"))
        left.addWidget(emblem)
        location = QVBoxLayout()
        location.setSpacing(1)
        self.map_label = QLabel()
        self.map_label.setTextFormat(Qt.TextFormat.PlainText)
        self.map_label.setObjectName("mapName")
        self.map_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.state_label = QLabel()
        self.state_label.setObjectName("stateLabel")
        location.addWidget(self.map_label)
        location.addWidget(self.state_label)
        left.addLayout(location, 1)
        top.addLayout(left, 1)

        self.title_label = QLabel("INSTINCT")
        self.title_label.setObjectName("gameTitleLabel")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top.addWidget(self.title_label)

        right = QVBoxLayout()
        right.setSpacing(1)
        self.tick_label = QLabel()
        self.tick_label.setObjectName("tickLabel")
        self.population_label = QLabel()
        self.population_label.setObjectName("population")
        for label in (self.tick_label, self.population_label):
            label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            right.addWidget(label)
        top.addLayout(right, 1)
        main_layout.addWidget(header, 0, 0, 1, 3)

        # --------------------------------
        # Panel de preparación
        # --------------------------------

        self.preparation_panel = PreparationPanel(
            self.available_maps,
            self.available_species
        )

        sidebar = QVBoxLayout()
        sidebar.setSpacing(6)
        sidebar.addWidget(self.preparation_panel, 1)
        self.population_panel = PopulationPanel(self.available_species)
        sidebar.addWidget(self.population_panel, 0)
        main_layout.addLayout(sidebar, 1, 0)
        self._refresh_header()

        # --------------------------------
        # Mapa principal
        # --------------------------------

        self.world_view = WorldView(
            self.controller.simulator.world
        )

        main_layout.addWidget(
            self.world_view,
            1, 1
        )

        # --------------------------------
        # Inspector
        # --------------------------------

        self.creature_inspector = CreatureInspector()

        main_layout.addWidget(
            self.creature_inspector,
            1, 2
        )

        # --------------------------------
        # Minimapa
        # --------------------------------

        self.minimap = MiniMap(
            self.world_view, self.available_species
        )

        minimap_panel = QGroupBox("Minimapa táctico")

        minimap_layout = QVBoxLayout(
            minimap_panel
        )

        minimap_layout.addWidget(
            self.minimap
        )

        main_layout.addWidget(
            minimap_panel,
            3, 0
        )


        # --------------------------------
        # Controles
        # --------------------------------

        bar = QWidget()
        bar.setObjectName("playback")
        controls = QHBoxLayout(bar)
        controls.setContentsMargins(8, 6, 8, 6)
        controls.setSpacing(8)
        self.center_button = QPushButton(button_icon("center"), "Centrar cámara")
        self.start_button = QPushButton()
        self.start_button.setObjectName("startButton")
        self.start_button.setMinimumWidth(124)
        self.step_button = QPushButton(button_icon("step"), "Avanzar")
        self.step_button.setToolTip("Avanzar exactamente un tick")
        self.reset_button = QPushButton(button_icon("reset", "#F4B6AA"), "Reiniciar")
        self.reset_button.setObjectName("resetButton")
        controls.addWidget(self.center_button)
        controls.addStretch()
        controls.addWidget(self.start_button)
        controls.addWidget(self.step_button)
        controls.addSpacing(8)
        controls.addWidget(QLabel("Velocidad"))
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setAccessibleName("Velocidad de simulación")
        self.speed_slider.setRange(0, len(self.SPEEDS) - 1)
        self.speed_slider.setPageStep(1)
        self.speed_slider.setMinimumWidth(96)
        self.speed_slider.setMaximumWidth(230)
        interval = self.controller.timer.interval()
        index = min(range(len(self.SPEEDS)),
                    key=lambda i: abs(round(1000 / self.SPEEDS[i]) - interval))
        self.speed_slider.setValue(index)
        controls.addWidget(self.speed_slider, 2)
        self.speed_label = QLabel()
        self.speed_label.setObjectName("speedValue")
        self.speed_label.setMinimumWidth(94)
        self._show_speed(index)
        controls.addWidget(self.speed_label)
        controls.addStretch()
        controls.addWidget(self.reset_button)
        main_layout.addWidget(bar, 2, 0, 1, 3)
        self.log_panel = LogPanel()
        main_layout.addWidget(self.log_panel, 3, 1, 1, 2)

    def _refresh_header(self):
        simulator = self.controller.simulator
        name = self.controller.map_name
        self.map_label.setText(name)
        self.map_label.setToolTip(name)
        self.tick_label.setText(f"Tick: {simulator.current_tick:06d}")
        count = self.population_panel.refresh(simulator.world.get_creatures())
        self.population_label.setText(
            "1 criatura viva" if count == 1 else f"{count} criaturas vivas"
        )

    def _toggle_playback(self):
        if self.controller.state == SimulationState.RUNNING:
            self.controller.pause()
        else:
            self.controller.start()

    def _request_reset(self):
        controller = self.controller
        if controller.state == SimulationState.PREPARATION and not controller.simulator.world.get_creatures():
            controller.reset()
            return

        # El diálogo modal mantiene activo el bucle de eventos de Qt.
        # Detenemos el reloj sin generar cambios de estado ni eventos falsos.
        active = controller.timer.isActive()
        controller.timer.stop()
        dialog = QMessageBox(self)
        dialog.setWindowTitle("Reiniciar simulación")
        dialog.setText("¿Reiniciar el mapa actual?")
        dialog.setInformativeText(
            "Se perderán las criaturas colocadas y el progreso de la simulación."
        )
        confirm = dialog.addButton("Reiniciar", QMessageBox.ButtonRole.DestructiveRole)
        cancel = dialog.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole)
        dialog.setDefaultButton(cancel)
        dialog.setEscapeButton(cancel)
        dialog.exec()
        accepted = dialog.clickedButton() == confirm
        dialog.deleteLater()
        if accepted:
            controller.reset()
        elif active and controller.state == SimulationState.RUNNING:
            controller.timer.start()

    def _connect_signals(self):
        self.controller.population_changed.connect(self._population_changed)

        self.world_view.cell_clicked.connect(
            self._cell_clicked
        )


        self.start_button.clicked.connect(self._toggle_playback)

        self.step_button.clicked.connect(
            self.controller.step
        )


        self.controller.tick_changed.connect(
            self._update_tick
        )

        self.controller.state_changed.connect(
            self._update_state
        )

        self.world_view.selection_changed.connect(
            self._selection_changed
        )
        self.preparation_panel.map_requested.connect(
            self.controller.load_map
        )
        self.controller.world_changed.connect(
            self._world_changed
        )
        self.reset_button.clicked.connect(
            self._request_reset
        )

        self.speed_slider.valueChanged.connect(
            self._change_speed
        )

        self.controller.journal.connect(self._log_event)
        self.log_panel.inspect_requested.connect(self._inspect_event)

        self.center_button.clicked.connect(
            self.world_view.reset_view
        )

        self.world_view.view_changed.connect(
            self.minimap.sync_view
        )

    def _log_event(self, tick, kind, text, actor, target):
        def identify(unit):
            return f"{unit.species.name} {self.creature_inspector.unit_number(unit)}"

        if actor is not None:
            text = f"{identify(actor)}  ·  {text}"
        if target is not None:
            relation = "Progenitor" if kind == "Nacimiento" else "Objetivo"
            text += f"  ·  {relation} {identify(target)}"
        self.log_panel.append_event(tick, kind, text, actor)

    def _inspect_event(self, creature):
        world = self.controller.simulator.world
        if (creature is None or creature.x is None or creature.y is None
                or not world.is_inside(creature.x, creature.y)
                or world.get_cell(creature.x, creature.y).creature is not creature):
            self.statusBar().showMessage("Esta unidad ya no está en el mapa", 3000)
            return
        self.world_view.selected_creature = creature
        self._selection_changed(creature)
        self.creature_inspector.tabs.setCurrentIndex(0)
        self.world_view.draw_world()

    def _population_changed(self):
        self.minimap.refresh()
    
        self._refresh_header()
    
        creature = self.selected_creature
    
        if creature is not None:
        
            if creature.x is None or creature.y is None:
            
                self.selected_creature = None
    
                self.world_view.selected_creature = None
    
                self._clear_creature_info()
    
            else:
            
                self._show_creature_info(
                    creature
                )
    
    def _update_tick(self, tick: int):
        self._population_changed()
        if tick:
            self.minimap.show_events(self.controller.simulator.actions)

        if tick == 0:
        
            self.world_view.draw_world()

        else:
        
            if self.controller.state == SimulationState.RUNNING:
            
                duration = max(
                    1,
                    min(
                        1400,
                        int(self.controller.timer.interval() * 0.85)
                    )
                )
            
            else:
            
                duration = 800

            self.world_view.draw_world(
                animate=True,
                duration=duration,
                combat_events=(
                    self.controller.simulator.actions.combat_events
                ),
                communication_events=(
                    self.controller.simulator.actions.communication_events
                )
            )

    def _update_state(
        self,
        state: SimulationState
    ):

        labels = {
            SimulationState.PREPARATION: "Preparación",
            SimulationState.RUNNING: "En ejecución",
            SimulationState.PAUSED: "En pausa",
        }
        running = state == SimulationState.RUNNING
        self.start_button.setText("Pausar" if running else
                                  "Reanudar" if state == SimulationState.PAUSED else "Iniciar")
        self.start_button.setIcon(button_icon("pause" if running else "play"))
        self.step_button.setEnabled(not running)
        self.state_label.setText(labels.get(state, state.name))
        self.state_label.setProperty("stage", state.name)
        self.state_label.style().unpolish(self.state_label)
        self.state_label.style().polish(self.state_label)
        self.state_label.update()
        self.preparation_panel.setEnabled(state == SimulationState.PREPARATION)

    def _show_creature_info(
        self,
        creature: Creature
    ):
    
        self.selected_creature = creature
    
        self.creature_inspector.show_creature(
            creature, self.controller.simulator
        )

    def _selection_changed(self, creature):
    
        self.selected_creature = creature
    
        if creature is None:
        
            self._clear_creature_info()
    
        else:
        
            self._show_creature_info(creature)
    
    def _clear_creature_info(self):
    
        self.creature_inspector.clear()


    def _world_changed(
    self,
    world
):

        self.selected_creature = None

        self._clear_creature_info()

        self.world_view.set_world(
            world
        )

    def _cell_clicked(self, x: int, y: int):

        if self.controller.state != SimulationState.PREPARATION:
            return

        mode = self.preparation_panel.selected_mode()

        try:

            if mode == "place":

                species = (
                    self.preparation_panel.selected_species()
                )

                if species is None:
                    return

                creature = self.controller.place_creature(
                    species,
                    x,
                    y
                )

                self.statusBar().showMessage(
                    f"{creature.species.name} colocado "
                    f"en ({x}, {y})",
                    3000
                )

            elif mode == "remove":

                creature = self.controller.remove_creature(
                    x,
                    y
                )

                if creature is not None:

                    self.statusBar().showMessage(
                        "Criatura eliminada",
                        3000
                    )

        except (ValueError, IndexError) as error:
        
            self.statusBar().showMessage(
                str(error),
                4000
            )
        
            self.controller.report_event(
                f"ERROR: {error}"
            )


    def _show_speed(self, index: int):
        rate = self.SPEEDS[index]
        text = "1 tick / 2 s" if rate == 0.5 else "1 tick/s" if rate == 1 else f"{rate} ticks/s"
        self.speed_label.setText(text)
        self.speed_slider.setToolTip(text)

    def _change_speed(self, index: int):
        self.controller.set_speed(self.SPEEDS[index])
        self._show_speed(index)
