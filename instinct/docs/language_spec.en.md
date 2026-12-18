# Instinct Language Guide

Instinct is a small language for programming the **instinct** of creatures living in a simulation. Each species is written in an `.ins` file. Creatures are placed on a map and the simulator runs them in turns (*ticks*) with no user intervention.

This guide covers the base language (mandatory and common to every project), the format of terrains, objects and maps, and the world rules that affect what you write. The examples are themed on *Attack on Titan*.

---

## Table of Contents

1. [Structure of an `.ins` file](#1-structure-of-an-ins-file)
2. [The header](#2-the-header)
3. [The body: line types](#3-the-body-line-types)
4. [Names and reserved words](#4-names-and-reserved-words)
5. [Expressions](#5-expressions)
6. [The seven basic actions](#6-the-seven-basic-actions)
7. [Perceptions, constants and functions](#7-perceptions-constants-and-functions)
8. [Execution model](#8-execution-model)
9. [Errors](#9-errors)
10. [The world](#10-the-world)
11. [Terrains, objects and maps](#11-terrains-objects-and-maps)
12. [Complete example creatures](#12-complete-example-creatures)

---

## 1. Structure of an `.ins` file

A file has two parts:

```
<header>        ← species attributes
start:          ← mandatory label
<body>          ← behavior
```

Everything before `start:` is the header. Everything after it is the body.

Minimal valid template:

```
creature Recruit
faction survey_corps
health 50
vision 3
lifespan 200
start:
wait(1)
goto start
```

---

## 2. The header

Each line has the form `id value`. Rules:

- The **first non-empty line** must be `creature Name`.
- The other four ids may appear in any order.
- All **five keys are mandatory**; if one is missing, the file does not compile.

| Key | Value | Meaning | Constraint |
|---|---|---|---|
| `creature` | Name | Species name. Identifies the file in the application. | — |
| `faction` | Name | Faction. Same string = **allies**; different string = **enemies**. Several species can share a faction. | — |
| `health` | N | Initial health. **There is no maximum health.** Drops by 1 each tick; at 0 the creature dies. | N > 0 |
| `vision` | N | Perception radius (in cells). Also limits how far `see` and `name` can reach. | N ≥ 1 |
| `lifespan` | N | Life expectancy in ticks. When age reaches it, the creature dies of old age. | N > 0 |

Every creature occupies exactly **one cell**.

```
creature Mikasa
faction survey_corps
health 120
vision 6
lifespan 500
```

---

## 3. The body: line types

The body starts at `start:` and is a sequence of lines. Each line is **exactly one** of these forms:

| Line | What it does |
|---|---|
| `# text` | Comment. Ignored. Also valid at the end of any line. |
| `name:` | **Label**. Marks a jump target. Does not consume a turn. |
| `goto name` | Unconditional jump. |
| `if expr goto name` | Conditional jump: jumps if `expr` is true. |
| `name = expr` | **Assignment**. Creates the variable if it did not exist. You cannot assign to a perception or a constant. |
| `action(arg, arg, ...)` | **Action**. A call alone on its line. |

Important details:

- Indentation is free and means nothing.
- Only `if ... goto ...` exists; the base language has no `else`, `while` or blocks.
- An action is a **full line**; it cannot appear inside an expression.

```
start:
if health < 25 goto retreat      # conditional jump
dx = random % 3 - 1              # assignment (free)
move(dx, 0, 1)                   # action (ends the turn)
goto start                       # unconditional jump
retreat:
move(-enemy_dx, -enemy_dy, 2)
goto start
```

---

## 4. Names and reserved words

- A name starts with a **letter or underscore** and continues with letters, digits or underscores.
- Names are **case-sensitive** (`Eren` ≠ `eren`).
- The **only reserved words** are: `if`, `goto`, `and`, `or`, `not`.
- Everything else (actions, functions, perceptions, constants) is a name the interpreter resolves against its catalog.
- You cannot assign to a perception or a constant.

---

## 5. Expressions

### 5.1 Types

The base has only two types: **integers** and **text**. A variable can hold either and may change type when reassigned.

| Literal | Examples |
|---|---|
| Integer | `0`, `42`, `-7` |
| Text (double quotes) | `"Wall Maria"`, `"AWOOO"`, `""` |

### 5.2 Operators

| Category | Operators | Notes |
|---|---|---|
| Arithmetic | `+ - * / %` and unary `-` | `/` is **integer division** (like `//` in Python). `%` is the remainder. |
| Comparison | `< <= > >= == !=` | Return `1` (true) or `0` (false). |
| Logical | `and or not` | Return `0` or `1`. |
| Grouping | `( )` | — |
| Calls | `see(x, y)`, `name(x, y)` | The only functions in the base. |

### 5.3 Precedence (highest to lowest)

| Level | Operators |
|---|---|
| 1 | parentheses and calls |
| 2 | unary `-`, `not` |
| 3 | `*` `/` `%` |
| 4 | `+` `-` |
| 5 | `<` `<=` `>` `>=` `==` `!=` |
| 6 | `and` |
| 7 | `or` |

It is the same as in Python: `if health < 20 and enemy_dist < 3 goto flee` means what you would expect.

### 5.4 Type rules

- All operators **except the logical ones** require **both sides to have the same type**. Otherwise there is a runtime error.
- **Text** only supports `==` and `!=`.
- **Arithmetic** and ordering comparisons (`< <= > >=`) only accept **numbers**.
- Logical operators accept any type. The integer `0` and the text `""` are **false**; everything else is **true**.
- Actions that expect numbers (`move`, `attack`, `consume`, `reproduce`, `wait`) raise an error if they receive text. `roar` and `say` accept any value.

### 5.5 Useful tricks

Sign of a difference (1, 0 or -1) using only the base:

```
# direction toward the rally point, computed with comparisons
dx = (rally_x > x) - (rally_x < x)
dy = (rally_y > y) - (rally_y < y)
move(dx, dy, 1)
```

Random value in {-1, 0, 1}:

```
dx = random % 3 - 1
```

---

## 6. The seven basic actions

Every project must implement them with **exactly** these names, arguments and effects.

**Directions**: given by two numbers `dx`, `dy`, each in `{-1, 0, 1}`.

- `dx = 1` → right, `dx = -1` → left.
- `dy = 1` → **down**, `dy = -1` → up.
- Both non-zero → diagonal.

### Summary table

| Action | Effect |
|---|---|
| `wait(n)` | Does nothing for `n` consecutive turns. If `n < 1` it counts as 1. |
| `move(dx, dy, speed)` | Advances up to `speed` cells in that direction, one by one. Stops before the first cell it cannot step on (outside the map, with an object, or with a creature). **One single turn**, even if it advances several cells. |
| `attack(dx, dy, damage)` | Hits the adjacent cell in that direction. Creature → loses `damage` health. Object → loses `damage` reserve. Terrain only → the terrain loses `damage` reserve. With `(0, 0)` the target is the terrain under the creature itself. Always distance 1. |
| `consume(dx, dy, damage, heal)` | Same as `attack`, and the creature also gains `heal` health. **No cap**, and no required relation between `heal`, `damage` or what the target had. |
| `reproduce(dx, dy, health)` | Creates a creature of the same species and faction in the adjacent cell. Requires that cell to have **terrain only** and the mother to have **more than `health`** health. The mother loses `health`; the offspring is born with that health, age 0, **no variables**, and its program at `start:`. If anything fails, it is a natural miscarriage (nothing happens). |
| `roar(value)` | Emits a roar. Nearby creatures can read it on the **next tick**. The interface must display it. |
| `say(value)` | Shows text above the creature or in the application log. **It is the only action that does not consume a turn.** |

General rules:

- **Every action except `say` consumes the turn**, whether it succeeds or not.
- The quantities (`damage`, `heal`, `speed`, `health`) are chosen by whoever programs the creature. The language imposes no limits.
- Outside the map there is nothing to hit: `attack`/`consume` do nothing.
- The target of `attack`, `consume` and `reproduce` is always an **adjacent** cell (diagonals included).
- If an `attack` or `consume` leaves a creature with health ≤ 0, it dies immediately and its cell is left with terrain only.

### Examples

```
# Levi slices the nape of an adjacent titan
attack(enemy_dx, enemy_dy, 60)

# A titan devours a soldier and recovers health
consume(enemy_dx, enemy_dy, 30, 20)

# A soldier feeds off the terrain under their feet (field rations)
consume(0, 0, 10, 10)

# Advance with the 3D maneuver gear: up to 4 cells in one turn
move(enemy_dx, enemy_dy, 4)

# Recruit: a new soldier is born to the right with 30 health
if see(x + 1, y) != GROUND goto start
reproduce(1, 0, 30)

# Warn the others
roar("Titan at 3 o'clock!")

# Free text, does not consume a turn
say("Shinzou wo Sasageyo!")

# Wait 5 turns
wait(5)
```

> **Two actions = two turns.** If you write `roar(...)` and right below it `move(...)`, the roar runs in one turn and the move in the next. If you want a free message before acting, use `say`.

---

## 7. Perceptions, constants and functions

A creature "sees" the world in two ways:

- **Perceptions**: **read-only** variables that the simulator fills in at the start of every turn.
- **Functions** `see(x, y)` and `name(x, y)`: query any cell within the vision radius.

### 7.1 Distance

The distance between two cells is the **larger** of the displacements in `x` and `y` (Chebyshev distance). The eight neighboring cells are at distance 1.

### 7.2 Perceptions about itself

| Perception | Meaning |
|---|---|
| `health` | Current health. |
| `age` | Age in ticks (never less than 0). |
| `lifespan` | Life expectancy. |
| `vision` | Vision radius (from the header). |
| `species` | Text: name of its species. |
| `faction` | Text: name of its faction. |
| `x`, `y` | Position. The top-left corner is `(0, 0)`; `x` grows to the right, `y` grows downward. |
| `terrain_here` | Text: name of the terrain under the creature. |
| `reserve_here` | Reserve of the terrain under the creature. |

### 7.3 Perceptions about the world

| Perception | Meaning |
|---|---|
| `width`, `height` | Map size in cells. |
| `tick` | Current tick number. |
| `total_creatures`, `total_allies`, `total_enemies` | Living creatures on the whole map, **not counting itself**. |
| `random` | Random integer between 0 and 99, **different every time it is read**. |

> `random` is genuinely evaluated at every occurrence: `random - random` almost never gives 0. If you need the same value twice, store it in a variable (`r = random`).
>
> All the simulator's randomness comes from a single seeded generator, so simulations can be repeated.

### 7.4 Perceptions about nearby things (within `vision`)

| Perception | Meaning |
|---|---|
| `allies_near`, `enemies_near`, `objects_near` | How many there are within the vision radius. |
| `enemy_dist`, `enemy_dx`, `enemy_dy` | Distance to the nearest enemy and direction toward it (`dx`, `dy` in `{-1, 0, 1}`, ready for `move`/`attack`/`consume`). If none is visible: `enemy_dist = -1` and directions `0`. |
| `ally_dist`, `ally_dx`, `ally_dy` | Same for the nearest ally. |
| `object_dist`, `object_dx`, `object_dy` | Same for the nearest object. |
| `roars_near` | How many creatures roared on the previous tick within the vision radius. |
| `last_roar` | Text: what the last of those roars said, or `""` if it heard none. |

Notes:

- If several candidates are at the same distance, any one is chosen, but the same one is kept until the situation changes.
- `enemy_dist == -1` means "I see no enemies". Careful: `enemy_dist > 0` is the safe way to say "a visible enemy exists".
- This set is the **mandatory minimum**; a project may add more perceptions.

### 7.5 Constants (returned by `see`)

| Constant | Value | Meaning |
|---|---|---|
| `NONE` | -1 | Outside the vision radius. Unknown what is there. **Checked before anything else.** |
| `GROUND` | 0 | Terrain only. Can be stepped on. |
| `OBJECT` | 1 | There is an object. Cannot be stepped on. Outside the map but within the radius also returns `OBJECT` (the border is an indestructible wall). |
| `ALLY` | 2 | Creature of the same faction (the creature's own cell returns `ALLY`). |
| `ENEMY` | 3 | Creature of another faction. |

### 7.6 Functions

| Function | Returns |
|---|---|
| `see(x, y)` | One of the five constants above. Uses **map coordinates**, not relative ones. |
| `name(x, y)` | **Text** with the name of what is in the cell: the species if there is a creature, the object if there is an object, the terrain if there is nothing else. Returns `""` if the cell is outside the vision radius or outside the map. |

```
# Is the cell above free ground?
if see(x, y - 1) == GROUND goto go_up

# Is the adjacent object a wall?
if name(x + object_dx, y + object_dy) == "Wall" goto breach

# What is my creature standing on?
if terrain_here == "Forest" goto hide
```

With `see` and `name` you can inspect the whole visible area by iterating over cells, something the perceptions alone do not tell you.

---

## 8. Execution model

1. The world advances in **ticks**. On each tick, every living creature gets **one turn**. The **turn order is randomly shuffled** every tick.
2. At the start of its turn, the simulator **updates all of the creature's perceptions**.
3. The creature executes instructions **from where it left off** in the previous turn (the first time, from `start:`). Assignments, jumps, labels and `say` are free.
4. The turn **ends as soon as it executes an action** (any except `say`). The action is applied to the world and the creature remembers which instruction it stopped at.
5. If the action was `wait(n)`, it lets the next `n - 1` turns pass without executing anything. Sleeping does not protect: it keeps losing health, gaining age, and can be attacked.
6. A creature executes at most **100 lines per turn**. If it reaches that count without performing any action, the turn ends anyway (as if `wait(1)`). This way a badly written loop does not freeze the application.
7. If execution reaches **the end of the file**, it continues from `start:` on the next turn.
8. **Variables keep their value between turns**: they are the creature's memory.
9. A **newborn** creature gets its first turn on the tick after its birth.

### Important consequence: code after an action

Since the creature "remembers where it stopped", the lines after an action run **on the next turn**:

```
devour:
consume(enemy_dx, enemy_dy, 30, 20)   # turn N: ends here
bites = bites + 1                     # turn N+1: starts here (free)
goto loop                             # continues free until the next action
```

### End of each tick (after all turns)

1. Every creature loses 1 health and gains 1 age.
2. Every creature with health ≤ 0, or with age ≥ `lifespan`, dies.
3. Every terrain recovers its `regen` of reserve, up to `resource_max`.
4. Every object with reserve ≤ 0 disappears.

---

## 9. Errors

### 9.1 Compile-time errors (when loading the file)

The application rejects the file, reports **what** happened and on **which line**, and keeps working with the other creatures. They are detected without simulating anything.

| Error |
|---|
| A line that fits no valid form |
| A label used that does not exist |
| Duplicate label |
| Missing one of the five header keys, or missing `start:` |
| Invalid header value (for example `health 0` or `vision 0`) |
| Malformed expression |
| Assignment to a perception or constant |
| Action or function with an unknown name |
| Action or function with the wrong number of arguments |

### 9.2 Runtime errors

When they occur, **the creature dies on the spot** (it "has a stroke") and the message, with its line, appears in the logs.

| Error | Example |
|---|---|
| Division by zero | `x = 10 / 0` |
| Variable read before assignment | `move(dx, 0, 1)` without assigning `dx` first |
| `dx` or `dy` outside `{-1, 0, 1}` | `move(2, 0, 1)` |
| Mixing integer and text in one operator | `if species + 1 > 3 goto x` |
| Text where a number is required | `attack(1, 0, "a lot")` |

---

## 10. The world

The world is a **rectangular grid** of cells. Every cell always has **terrain**, and on top of it there may be **an object or a creature, never both**.

| Element | Walkable? | Reserve | At 0 |
|---|---|---|---|
| **Terrain** | Yes | Starts full and regenerates `regen` per tick up to `resource_max` | Nothing: it stays, with reserve 0, until it regenerates |
| **Object** | No | Starts at `resource_max` and **does not regenerate** | Disappears; the cell is left with terrain only |
| **Creature** | No | Its **health** | Dies and disappears |

The **reserve** is what `attack` and `consume` take from terrains and objects. What it means (grazing, mining, knocking down a wall) depends on the theme.

---

## 11. Terrains, objects and maps

They are defined in text files that the application loads at startup, in this order: `terrains/` → `objects/` → `maps/` → `creatures/`. Whatever loads correctly becomes available; whatever fails is reported with its line and the application keeps running.

### 11.1 Terrains (`.te`, `terrains/` directory)

A terrain declares `resource_max` **and** `regen`.

```
# grass.te  (mandatory base)
terrain Grass
char .
resource_max 100
regen 2
```

Custom terrain example:

```
# forest.te
terrain Forest
char f
resource_max 150
regen 3
```

### 11.2 Objects (`.ob`, `objects/` directory)

An object declares **only** `resource_max`. That is the entire difference from a terrain.

```
# rock.ob  (mandatory base)
object Rock
char #
resource_max 100
```

Custom object example:

```
# wall.ob
object Wall
char W
resource_max 1000
```

### 11.3 File rules

- `char` is the character used for the element in console maps. It **must be unique** among all loaded terrains and objects.
- The name (`Grass`, `Rock`, `Wall`) is what `name(x, y)` returns.
- The mandatory base is **`Grass` and `Rock` with exactly those values**. You may add as many as you like, but you must not break the two basic ones.

### 11.4 Maps (`.map`, `maps/` directory)

- The **first line** is the map's name.
- Each following line is a **row** of cells, all the **same length**.
- Each character is the `char` of a terrain or an object. If it is an object's, the cell holds that object on top of the **first declared terrain**.
- If a character matches no loaded terrain or object, the map is rejected, reporting the character and the line.

```
# shiganshina.map
Shiganshina
....................
.WWWWWWWWWWWWWWWWW..
.W...............W..
.W....##.........W..
.W...............W..
.WWWWWWWWWWWWWWWWW..
..ffff.......ffff...
..ffff.......ffff...
```

(Uses the chars `.` Grass, `#` Rock, `W` Wall and `f` Forest defined above.)

---

## 12. Complete example creatures

### 12.1 Scout: Survey Corps soldier

Charges at titans when comrades are nearby, retreats when wounded, and answers calls for reinforcements.

```
# scout.ins
creature Scout
faction survey_corps
health 100
vision 6
lifespan 500
start:
if health < 25 goto retreat
if enemy_dist == 1 goto slash
if enemy_dist > 1 and allies_near >= 2 goto charge
if enemy_dist > 1 goto retreat
if last_roar == "reinforcements" goto regroup
wander:
move(random % 3 - 1, random % 3 - 1, 1)
goto start
slash:
# strike at the nape
attack(enemy_dx, enemy_dy, 25)
goto start
charge:
say("Shinzou wo Sasageyo!")
move(enemy_dx, enemy_dy, 3)
goto start
retreat:
# two actions = two turns: first roar, then flee
roar("retreat")
move(-enemy_dx, -enemy_dy, 2)
goto start
regroup:
if ally_dist > 1 goto join
goto wander
join:
move(ally_dx, ally_dy, 1)
goto start
```

### 12.2 Titan: wandering titan with memory

Uses a variable (`bites`) as memory: after ten bites it stops to digest.

```
# titan.ins
creature Titan
faction titans
health 200
vision 8
lifespan 800
start:
bites = 0
hunt_loop:
if bites >= 10 goto digest
if enemy_dist == 1 goto devour
if enemy_dist > 1 goto chase
dx = random % 3 - 1
dy = random % 3 - 1
move(dx, dy, 1)
goto hunt_loop
chase:
move(enemy_dx, enemy_dy, 1)
goto hunt_loop
devour:
consume(enemy_dx, enemy_dy, 30, 20)
bites = bites + 1
goto hunt_loop
digest:
say("...")
bites = 0
wait(5)
goto hunt_loop
```

Note that `bites = 0` sits **before** `hunt_loop:`, not inside the main loop. If it were inside the loop, the memory would be wiped on every pass.

### 12.3 Eren: internal state with variables

Changes behavior when he transforms. The `titan_form` variable acts as a switch and modulates damage and speed.

```
# eren.ins
creature Eren
faction survey_corps
health 120
vision 6
lifespan 500
start:
titan_form = 0
loop:
if health < 40 and titan_form == 0 goto transform
if enemy_dist == 1 goto fight
if enemy_dist > 1 goto approach
wait(1)
goto loop
transform:
titan_form = 1
roar("Tatakae!")
goto loop
fight:
attack(enemy_dx, enemy_dy, 10 + titan_form * 30)
goto loop
approach:
move(enemy_dx, enemy_dy, 1 + titan_form)
goto loop
```

Eren shares a faction with the Scout (`survey_corps`): they are allies even though they are different species.

### 12.4 Armin: using `see` before moving

Walks without bumping into rocks or walls and calls for reinforcements instead of fighting. `Scout` soldiers react to his `"reinforcements"` roar.

```
# armin.ins
creature Armin
faction survey_corps
health 70
vision 5
lifespan 450
start:
if enemy_dist >= 0 goto plan
walk:
dx = random % 3 - 1
dy = random % 3 - 1
if see(x + dx, y + dy) == GROUND goto step
wait(1)
goto start
step:
move(dx, dy, 1)
goto start
plan:
roar("reinforcements")
move(-enemy_dx, -enemy_dy, 2)
goto start
```

### 12.5 ColossalTitan: using `name` to tell objects apart

Attacks only walls (`Wall`) and ignores rocks.

```
# colossal.ins
creature ColossalTitan
faction titans
health 500
vision 5
lifespan 2000
start:
if enemy_dist == 1 goto stomp
if object_dist == 1 and name(x + object_dx, y + object_dy) == "Wall" goto breach
if object_dist > 1 goto approach_wall
wait(2)
goto start
stomp:
attack(enemy_dx, enemy_dy, 40)
goto start
breach:
say("BOOOOM")
attack(object_dx, object_dy, 60)
goto start
approach_wall:
move(object_dx, object_dy, 2)
goto start
```