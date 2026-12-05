<div align="center">

# ⚔️ Attack on Instinct

### *An artificial-life simulator where every creature thinks in its own language.*

Inspired by the universe of **Attack on Titan** · Built in **Python** with **PySide6**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Qt](https://img.shields.io/badge/UI-PySide6-41CD52?logo=qt&logoColor=white)
![OOP](https://img.shields.io/badge/Paradigm-OOP-8A2BE2)
![License](https://img.shields.io/badge/License-MIT-blue)

[🇪🇸 Español](README.es.md) · 🇬🇧 **English**

</div>

---

## 📖 Table of Contents

- [What is this?](#-what-is-this)
- [Features](#-features)
- [The universe: from Paradis to code](#-the-universe-from-paradis-to-code)
- [Installation and running](#-installation-and-running)
- [User guide](#-user-guide)
- [The Instinct language in 2 minutes](#-the-instinct-language-in-2-minutes)
- [Adding your own content](#-adding-your-own-content)
- [Architecture](#-architecture)
- [Authors](#-authors)
- [License and credits](#-license-and-credits)

---

## 🏰 What is this?

**Attack on Instinct** is the implementation of the *Instinto* project from the Object-Oriented Programming course. It has three parts working together:

| | Part | What it does |
|---|---|---|
| 📜 | **Instinct compiler and interpreter** | Reads `.ins` files, checks that they are lexically, syntactically and semantically correct, and reports errors **with line numbers**. |
| 🌍 | **Simulated world** | A 2D grid that advances in *ticks*. Terrains, objects and creatures live on it: they fight, feed, reproduce and die. |
| 🖥️ | **Visual application** | You play God: pick a map, place creatures, hit *Start* and watch the story unfold from above. |

Each creature is, in essence, **a loop of conditionals** that decides what to do based on what it perceives. When different factions share a map, behaviors nobody explicitly programmed begin to emerge. That's the WOW effect. 🤯

> *Eldians, Marleyans and Pure Titans share one world, and none of them knows how the story will end.*

---

## ✨ Features

- 🧠 **Custom language (Instinct)**.
- 🌳 **AST-walking interpreter**.
- ⚙️ **Seven basic actions** (`move`, `attack`, `consume`, `reproduce`, `roar`, `say`, `wait`).
- 👁️ **Perceptions and vision functions** (`see`, `name`).
- 🎲 **Reproducible simulation**.
- 🛡️ **Resilient loading**.
- 🎨 **Dark interface with pixel-art sprites**.
- 🔌 **Simulator independent from the UI**.
- 🧪 **30+ test scripts**.

---

## 🧱 The universe: from Paradis to code

The project adapts the theme of *Attack on Titan* to the rules of the simulator. Every species, object and map in the repository has its nod to the series.

### Included factions and species

| Species | File | Faction | Health | Vision | Lifespan |
|---|---|---|:---:|:---:|:---:|
| 🟢 **Eldian** | `creatures/eldian.ins` | `eldia` | 100 | 4 | 200 |
| 🔵 **Marleyan** | `creatures/marleyan.ins` | `marley` | 100 | 4 | 200 |
| 🟠 **PureTitan** | `creatures/pure_titans.ins` | `titans` | 200 | 5 | 300 |

> Since two creatures are allies only if they share a faction, **Eldians, Marleyans and Titans are enemies of one another** by default. The creatures that ship with the project are simple (they walk in a straight line) and serve as a starting point. [The Instinct language](#-the-instinct-language-in-2-minutes) section has examples with more interesting behavior.

### Terrains and objects

| Char | Name | Type | Reserve | Inspiration |
|:---:|---|---|:---:|---|
| `.` | `Grass` | Terrain (regen 2/tick) | 100 | The fields of Paradis |
| `#` | `Rock` | Object | 100 | Boulders |
| `T` | `Tree` | Object | 100 | The forest of giant trees 🌲 |
| `W` | `Wall` | Object | 200 | The Walls 🧱 |
| `H` | `House` | Object | 150 | District houses 🏠 |

### Maps

| Map | Size | Description |
|---|:---:|---|
| `Plain with rocks` | 10 × 5 | A plain with a few rocks. Ideal for testing. |
| `Campo de entrenamiento` | 12 × 6 | A walled enclosure. This is where recruits train. |
| `Muralla y bosque` | 24 × 16 | A walled area with houses, surrounded by trees. The main course. |

<details>
<summary>🗺️ View the <code>Muralla y bosque</code> map</summary>

```text
TT.....TT.....TT.....TT.
.....TT.....TT.....TT...
...TT.....TT.....TT.....
.TT...................TT
T.....WWWWWWWWWWWW..TT..
....T.W..........W.T....
..TT..W..H....H..W.....T
TT....W..........W...TT.
......W.....H....W.TT...
...TT.W..H.......W......
.TT...W..........W....TT
T.....WWWWWWWWWWWW..TT..
....T..............T....
..TT.....TT.....TT.....T
TT.....TT.....TT.....TT.
.....TT.....TT.....TT...
```

</details>

### Thematic interpretation of the actions

The mechanics are the same for everyone; the interpretation comes from the theme:

| Action | In the simulator | In Attack on Instinct |
|---|---|---|
| `move` | Advance up to *speed* cells | Walk, run or chase 🏃 |
| `attack` | Remove health or reserve from the target | A blade slash, a titan's punch ⚔️ |
| `consume` | Attack and gain health | Devour enemies, chop down a tree, harvest grass 🍖 |
| `reproduce` | Create an adjacent creature | Let the population grow 👶 |
| `roar` | Emit a message others can hear | A titan's roar or an alarm signal 📣 |
| `say` | Show text without spending the turn | A soldier's inner thoughts 💭 |
| `wait` | Do nothing for *n* turns | Keeping watch from the wall 🔭 |

---

## 🚀 Installation and running

### Requirements

- **Python 3.10** or higher
- **PySide6** (the graphical interface)

### Steps

```bash
# 1. Clone the repository
git clone <repository-url>
cd <project-folder>

# 2. (Optional) create a virtual environment
python -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate

# 3. Install the dependencies
pip install -r requirements.txt  # or simply: pip install PySide6

# 4. Launch the application (from the project root folder)
python -m ui.app
```

> 💡 Always run commands **from the root folder**: the application looks for the `terrains/`, `objects/`, `maps/` and `creatures/` directories there.

---

## 🎮 User guide

The application has two phases:

### 1️⃣ Preparation

1. **Choose a map** in the preparation panel. You will see its dimensions and the seed (42 by default).
2. **Select a species** from the units list.
3. Use one of the three modes:

   | Mode | What it does |
   |---|---|
   | 🔍 **Inspect** | Selects a creature and shows its data in the inspector. |
   | ➕ **Place** | Places the chosen species on the cell you click (not allowed on objects or other creatures). |
   | ➖ **Remove** | Removes a creature you placed by mistake. |

### 2️⃣ Simulation

Press **Start**. From that moment on you can no longer add or remove creatures: **your only power is over time**.

| Control | Function |
|---|---|
| ▶️ **Start** | Starts or resumes the simulation. |
| ⏸️ **Pause** | Pauses the simulation. |
| ⏭️ **Step** | Advances a single tick. |
| 🔄 **Reset** | Returns to the preparation phase. |
| ⏩ **Speed** | Slow (2 ticks/s), Normal (10 ticks/s) or Fast (30 ticks/s). |

### Visual aids

- 🔎 **Zoom** with the mouse wheel and **pan** by dragging the map.
- 🧭 **Minimap** to find your way around large maps, plus a button to **center** the view.
- 🪪 **Creature inspector**: portrait, faction, health and age bars, position, vision and lifespan.
- 📋 **Event log**: load errors at startup, creature runtime errors (with their line), `say` messages and roars.

---

## 📜 The Instinct language in 2 minutes

Each species is defined in an `.ins` file with a **header** (five mandatory keys) and a **body** (its behavior), which starts at the `start:` label.

### Example: a Survey Corps scout

```text
# scout.ins
creature Scout
faction eldia
health 90
vision 6
lifespan 400

start:
    if health < 25 goto retreat
    if enemy_dist == 1 goto slash
    if enemy_dist > 1 and allies_near >= 2 goto charge
    if roars_near > 0 goto regroup
wander:
    move(random % 3 - 1, random % 3 - 1, 1)
    goto start
slash:
    attack(enemy_dx, enemy_dy, 25)
    goto start
charge:
    roar("Tatakae!")
    move(enemy_dx, enemy_dy, 2)
    goto start
regroup:
    move(ally_dx, ally_dy, 1)
    goto start
retreat:
    move(-enemy_dx, -enemy_dy, 3)
    goto start
```

### Example: a Pure Titan

```text
# pure_titan.ins
creature PureTitan
faction titans
health 200
vision 5
lifespan 300

start:
    if enemy_dist == 1 goto devour
    if enemy_dist > 1 goto hunt
wander:
    move(random % 3 - 1, random % 3 - 1, 1)
    goto start
hunt:
    move(enemy_dx, enemy_dy, 1)
    goto start
devour:
    consume(enemy_dx, enemy_dy, 40, 20)
    goto start
```

Save either one in `creatures/`, restart the application and you can place them on the map. Try pitting a squad of scouts against a couple of titans and see who comes out on top. ⚔️

### Cheat sheet

| Element | Detail |
|---|---|
| **Body lines** | `# comment` · `label:` · `goto label` · `if expr goto label` · `variable = expr` · `action(args)` |
| **Reserved words** | `if`, `goto`, `and`, `or`, `not` |
| **Types** | Integers and text |
| **Operators** | `+ - * / %` (integer division), `< <= > >= == !=`, `and or not` |
| **Actions** | `wait(n)` · `move(dx, dy, speed)` · `attack(dx, dy, damage)` · `consume(dx, dy, damage, heal)` · `reproduce(dx, dy, health)` · `roar(value)` · `say(value)` |
| **Functions** | `see(x, y)` and `name(x, y)` |
| **`see` constants** | `NONE` (-1) · `GROUND` (0) · `OBJECT` (1) · `ALLY` (2) · `ENEMY` (3) |

**Perceptions** (read-only variables the simulator fills in at the start of every turn):

- 🧍 **About itself**: `health`, `age`, `lifespan`, `vision`, `species`, `faction`, `x`, `y`, `terrain_here`, `reserve_here`
- 🌍 **About the world**: `width`, `height`, `tick`, `total_creatures`, `total_allies`, `total_enemies`, `random`
- 👀 **About its surroundings**: `allies_near`, `enemies_near`, `objects_near`, `enemy_dist/dx/dy`, `ally_dist/dx/dy`, `object_dist/dx/dy`, `roars_near`, `last_roar`

### Turn rules

1. On every tick, **each living creature gets a turn**, in random order.
2. A turn ends when an action is executed (except `say`, which is free). At most **100 lines per turn**.
3. At the end of the tick, every creature **loses 1 health and gains 1 age**. It dies if its health reaches 0 or its age reaches its lifespan.
4. A runtime error (division by zero, unassigned variable, mixed types...) **kills the creature** and is logged with its line.

📚 The full language guide (in Spanish) is at [`instinct/docs/language_spec.md`](instinct/docs/language_spec.md).

---

## 🧩 Adding your own content

Everything is loaded automatically at startup from its directory. The formats are simple text files:

<table>
<tr>
<th>Terrain <code>terrains/*.te</code></th>
<th>Object <code>objects/*.ob</code></th>
</tr>
<tr>
<td>

```text
terrain Grass
char .
resource_max 100
regen 2
```

</td>
<td>

```text
object Wall
char W
resource_max 200
```

</td>
</tr>
</table>

**Map** (`maps/*.map`): the first line is the name; each following line is a row of cells, all the same length, and each character is the `char` of a terrain or an object.

```text
My first map
....T....
.WWWWWWW.
.W.....W.
.WWWWWWW.
```

> ⚠️ The `char` of every terrain and object must be unique. If a map uses an unknown character, it is rejected with a message stating which character it is and on which line, and the application carries on with the others.

---

## 🏗️ Architecture

This project is graded not only on what it does but on **how it is built internally**. These are the main design decisions:

```mermaid
flowchart LR
    A["📄 .ins file"] --> B["Lexer"]
    B --> C["Parser"]
    C --> D["SemanticAnalyzer"]
    D --> E["Program (AST)"]
    E --> F["RuntimeEngine / Executor"]
    F <--> G["SimulationEnvironment"]
    G --> H["ActionCatalog"]
    G --> I["PerceptionCatalog"]
    H --> J["World"]
    I --> J
    K["Simulator"] --> F
    K --> J
    L["🖥️ UI (PySide6)"] --> K
```

### Repository structure

```text
.
├── creatures/            # Species (.ins)
├── terrains/             # Terrains (.te)
├── objects/              # Objects (.ob)
├── maps/                 # Maps (.map)
├── assets/               # Pixel-art sprites (creatures, objects and terrains)
│
├── instinct/             # 📜 Language compiler and interpreter
│   ├── docs/             #    Language guide
│   └── src/
│       ├── lexer/        #    Lexical analysis (hand-written)
│       ├── parser/       #    Syntactic analysis
│       ├── nodes/        #    AST hierarchy
│       ├── semantic/     #    Semantic analysis and language catalog
│       ├── interpreter/  #    Expression evaluator and instruction executor
│       ├── runtime/      #    Turn engine, state and creature environment
│       ├── errors/       #    Compile-time and runtime errors
│       └── compiler.py   #    Lexer → Parser → Semantic
│
├── simulation/           # 🌍 The simulated world (no UI dependencies)
│   ├── actions/          #    The seven actions and their catalog
│   ├── perceptions/      #    Perceptions and vision functions
│   ├── model/            #    World, Cell, Terrain, WorldObject, Creature, Species...
│   ├── loaders/          #    Loading of terrains, objects, maps and creatures
│   ├── tests/            #    Simulator tests
│   └── simulator.py      #    Tick loop and end-of-tick rules
│
├── ui/                   # 🖥️ Graphical interface (PySide6)
│   ├── app.py            #    Entry point
│   ├── main_window.py    #    Main window
│   ├── world_view.py     #    World view with zoom and panning
│   ├── minimap.py        #    Minimap
│   ├── creature_inspector.py
│   ├── preparation_panel.py
│   ├── log_panel.py
│   ├── simulation_controller.py
│   └── styles/dark.qss   #    Dark theme
│
└── test_instinct/        # Lexer, parser and semantic analyzer tests
```

---

## 👥 Authors

- **Guillermo Rodríguez Rodríguez** · [@GuillermoRR06](https://github.com/GuillermoRR06)
- **Héctor Sebastián Rodríguez Chacón** · [@hectorsebastian2025](https://github.com/hectorsebastian2025)

---

## 📄 License and credits

Distributed under the **MIT** license. See the [`LICENSE`](LICENSE) file for more information.

- The project statement (*Instinto*) belongs to the professors of the Programming course.
- The initial sprites were generated with an image-generation tool; the prompts are kept in [`assets/GENERACION.txt`](assets/GENERACION.txt).
- *Attack on Titan* (*Shingeki no Kyojin*) is the work of **Hajime Isayama**. This is a non-profit academic project, **not affiliated** with its creators or publishers. All rights to the original universe belong to their respective owners.

<div align="center">

*Tatakae. Tatakae.* ⚔️

</div>
