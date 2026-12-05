<div align="center">

# ⚔️ Attack on Instinct

### *Un simulador de vida artificial donde cada criatura piensa con su propio lenguaje.*

Inspirado en el universo de **Attack on Titan** · Hecho en **Python** con **PySide6**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Qt](https://img.shields.io/badge/UI-PySide6-41CD52?logo=qt&logoColor=white)
![POO](https://img.shields.io/badge/Paradigma-POO-8A2BE2)
![Licencia](https://img.shields.io/badge/Licencia-MIT-blue)

🇪🇸 **Español** · [🇬🇧 English](README.en.md)

</div>

---

## 📖 Índice

- [¿Qué es esto?](#-qué-es-esto)
- [Características](#-características)
- [El universo: de Paradis al código](#-el-universo-de-paradis-al-código)
- [Instalación y ejecución](#-instalación-y-ejecución)
- [Guía de uso](#-guía-de-uso)
- [El lenguaje Instinct en 2 minutos](#-el-lenguaje-instinct-en-2-minutos)
- [Añadir tu propio contenido](#-añadir-tu-propio-contenido)
- [Arquitectura](#-arquitectura)
- [Autores](#-autores)
- [Licencia y créditos](#-licencia-y-créditos)

---

## 🏰 ¿Qué es esto?

**Attack on Instinct** es la implementación del proyecto *Instinto*, de la asignatura de Programación Orientada a Objetos. Consta de tres partes que trabajan juntas:

| | Parte | Qué hace |
|---|---|---|
| 📜 | **Compilador e intérprete de Instinct** | Lee archivos `.ins`, comprueba que estén bien escritos (léxica, sintáctica y semánticamente) y reporta los errores **con número de línea**. |
| 🌍 | **Mundo simulado** | Una grilla 2D que avanza por *ticks*. Sobre ella viven terrenos, objetos y criaturas que pelean, se alimentan, se reproducen y mueren. |
| 🖥️ | **Aplicación visual** | Tú juegas a ser Dios: eliges un mapa, colocas criaturas, pulsas *Start* y observas desde las alturas cómo se desarrolla la historia. |

Cada criatura es, en esencia, **un ciclo de condicionales** que decide qué hacer según lo que percibe. Cuando facciones distintas conviven en un mismo mapa, aparecen comportamientos que nadie programó explícitamente. Ese es el efecto WAO. 🤯

> *Eldianos, marleyanos y titanes puros comparten un mismo mundo, y ninguno de ellos sabe cómo terminará la historia.*

---

## ✨ Características

- 🧠 **Lenguaje propio (Instinct)**.
- 🌳 **Intérprete que recorre el AST**.
- ⚙️ **Siete acciones básicas** (`move`, `attack`, `consume`, `reproduce`, `roar`, `say`, `wait`).
- 👁️ **Percepciones y funciones de visión** (`see`, `name`).
- 🎲 **Simulación reproducible**.
- 🛡️ **Carga resiliente**.
- 🎨 **Interfaz oscura con sprites en pixel-art**.
- 🔌 **Simulador independiente de la interfaz**.
- 🧪 **Más de 30 scripts de prueba**.

---

## 🧱 El universo: de Paradis al código

El proyecto adapta la temática de *Attack on Titan* a las reglas del simulador. Cada especie, objeto y mapa del repositorio tiene su guiño.

### Facciones y especies incluidas

| Especie | Archivo | Facción | Vida | Visión | Esperanza de vida |
|---|---|---|:---:|:---:|:---:|
| 🟢 **Eldian** (eldiano) | `creatures/eldian.ins` | `eldia` | 100 | 4 | 200 |
| 🔵 **Marleyan** (marleyano) | `creatures/marleyan.ins` | `marley` | 100 | 4 | 200 |
| 🟠 **PureTitan** (titán puro) | `creatures/pure_titans.ins` | `titans` | 200 | 5 | 300 |

> Como dos criaturas son aliadas solo si comparten facción, **eldianos, marleyanos y titanes son enemigos entre sí** por defecto. Las criaturas que vienen de serie son sencillas (caminan en línea recta) y sirven como punto de partida. En [El lenguaje Instinct](#-el-lenguaje-instinct-en-2-minutos) tienes ejemplos con comportamiento más interesante.

### Terrenos y objetos

| Carácter | Nombre | Tipo | Reserva | Inspiración |
|:---:|---|---|:---:|---|
| `.` | `Grass` | Terreno (regen. 2/tick) | 100 | Los campos de Paradis |
| `#` | `Rock` | Objeto | 100 | Rocas del terreno |
| `T` | `Tree` | Objeto | 100 | El bosque de árboles gigantes 🌲 |
| `W` | `Wall` | Objeto | 200 | Las murallas 🧱 |
| `H` | `House` | Objeto | 150 | Las casas del distrito 🏠 |

### Mapas

| Mapa | Tamaño | Descripción |
|---|:---:|---|
| `Plain with rocks` | 10 × 5 | Llanura con unas pocas rocas. Ideal para pruebas. |
| `Campo de entrenamiento` | 12 × 6 | Un recinto cerrado por muros. Aquí se entrenan los reclutas. |
| `Muralla y bosque` | 24 × 16 | Una zona amurallada con casas, rodeada de árboles. El plato fuerte. |

<details>
<summary>🗺️ Ver el mapa <code>Muralla y bosque</code></summary>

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

### Interpretación temática de las acciones

La mecánica es la misma para todos; la interpretación la pone la temática:

| Acción | En el simulador | En Attack on Instinct |
|---|---|---|
| `move` | Avanzar hasta *speed* casillas | Caminar, correr o perseguir 🏃 |
| `attack` | Quitar vida o reserva al objetivo | Un tajo de cuchillas, un puñetazo titánico ⚔️ |
| `consume` | Atacar y ganar vida | Devorar enemigos, talar un árbol, cosechar hierba 🍖 |
| `reproduce` | Crear una criatura adyacente | Que la población crezca 👶 |
| `roar` | Emitir un mensaje que otros oyen | El rugido de un titán o la señal de alarma 📣 |
| `say` | Mostrar un texto sin gastar turno | Los pensamientos del soldado 💭 |
| `wait` | No hacer nada durante *n* turnos | Vigilar desde la muralla 🔭 |

---

## 🚀 Instalación y ejecución

### Requisitos

- **Python 3.10** o superior
- **PySide6** (la interfaz gráfica)

### Pasos

```bash
# 1. Clona el repositorio
git clone <url-del-repositorio>
cd <carpeta-del-proyecto>

# 2. (Opcional) crea un entorno virtual
python -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate

# 3. Instala las dependencias
pip install -r requirements.txt  # o, directamente: pip install PySide6

# 4. Lanza la aplicación (desde la carpeta raíz del proyecto)
python -m ui.app
```

> 💡 Ejecuta siempre los comandos **desde la carpeta raíz**: la aplicación busca los directorios `terrains/`, `objects/`, `maps/` y `creatures/` allí.

---

## 🎮 Guía de uso

La aplicación tiene dos fases:

### 1️⃣ Preparación

1. **Elige un mapa** en el panel de preparación. Verás sus dimensiones y la semilla (42 por defecto).
2. **Selecciona una especie** en la lista de unidades.
3. Usa uno de los tres modos:

   | Modo | Qué hace |
   |---|---|
   | 🔍 **Inspeccionar** | Selecciona una criatura y muestra sus datos en el inspector. |
   | ➕ **Colocar** | Coloca la especie elegida en la casilla donde hagas clic (no se puede sobre objetos ni otras criaturas). |
   | ➖ **Eliminar** | Quita una criatura colocada por error. |

### 2️⃣ Simulación

Pulsa **Start**. A partir de ese momento ya no puedes añadir ni quitar criaturas: **el único poder que tienes es el del tiempo**.

| Control | Función |
|---|---|
| ▶️ **Start** | Inicia o reanuda la simulación. |
| ⏸️ **Pause** | Pausa la simulación. |
| ⏭️ **Step** | Avanza un solo tick. |
| 🔄 **Reset** | Vuelve a la fase de preparación. |
| ⏩ **Velocidad** | Lenta (2 ticks/s), Normal (10 ticks/s) o Rápida (30 ticks/s). |

### Ayudas visuales

- 🔎 **Zoom** con la rueda del ratón y **desplazamiento** arrastrando el mapa.
- 🧭 **Minimapa** para ubicarte en mapas grandes y un botón para **centrar** la vista.
- 🪪 **Inspector de criatura**: retrato, facción, barras de vida y edad, posición, visión y esperanza de vida.
- 📋 **Registro de eventos**: errores de carga al arrancar, errores de ejecución de las criaturas (con su línea), mensajes de `say` y rugidos.

---

## 📜 El lenguaje Instinct en 2 minutos

Cada especie se define en un archivo `.ins` con **cabecera** (cinco claves obligatorias) y **cuerpo** (su comportamiento), que empieza en la etiqueta `start:`.

### Ejemplo: un explorador del Cuerpo de Exploración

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

### Ejemplo: un titán puro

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

Guarda cualquiera de los dos en `creatures/`, reinicia la aplicación y ya podrás colocarlos en el mapa. Prueba a enfrentar a un grupo de exploradores con un par de titanes y observa quién gana. ⚔️

### Cheat sheet

| Elemento | Detalle |
|---|---|
| **Líneas del cuerpo** | `# comentario` · `etiqueta:` · `goto etiqueta` · `if expr goto etiqueta` · `variable = expr` · `accion(args)` |
| **Palabras reservadas** | `if`, `goto`, `and`, `or`, `not` |
| **Tipos** | Enteros y texto |
| **Operadores** | `+ - * / %` (división entera), `< <= > >= == !=`, `and or not` |
| **Acciones** | `wait(n)` · `move(dx, dy, speed)` · `attack(dx, dy, damage)` · `consume(dx, dy, damage, heal)` · `reproduce(dx, dy, health)` · `roar(valor)` · `say(valor)` |
| **Funciones** | `see(x, y)` y `name(x, y)` |
| **Constantes de `see`** | `NONE` (-1) · `GROUND` (0) · `OBJECT` (1) · `ALLY` (2) · `ENEMY` (3) |

**Percepciones** (variables de solo lectura que el simulador rellena al inicio de cada turno):

- 🧍 **De sí misma**: `health`, `age`, `lifespan`, `vision`, `species`, `faction`, `x`, `y`, `terrain_here`, `reserve_here`
- 🌍 **Del mundo**: `width`, `height`, `tick`, `total_creatures`, `total_allies`, `total_enemies`, `random`
- 👀 **De lo cercano**: `allies_near`, `enemies_near`, `objects_near`, `enemy_dist/dx/dy`, `ally_dist/dx/dy`, `object_dist/dx/dy`, `roars_near`, `last_roar`

### Reglas del turno

1. En cada tick, **todas las criaturas vivas reciben un turno** en orden aleatorio.
2. El turno termina al ejecutar una acción (excepto `say`, que es gratis). Máximo **100 líneas por turno**.
3. Al final del tick, toda criatura **pierde 1 de vida y suma 1 de edad**. Muere si su vida llega a 0 o su edad alcanza su esperanza de vida.
4. Un error en tiempo de ejecución (división por cero, variable sin asignar, tipos mezclados...) **mata a la criatura** y queda registrado con su línea.

📚 La guía completa del lenguaje está en [`instinct/docs/language_spec.md`](instinct/docs/language_spec.md).

---

## 🧩 Añadir tu propio contenido

Todo se carga automáticamente al arrancar desde su directorio. Los formatos son archivos de texto sencillos:

<table>
<tr>
<th>Terreno <code>terrains/*.te</code></th>
<th>Objeto <code>objects/*.ob</code></th>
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

**Mapa** (`maps/*.map`): la primera línea es el nombre; cada línea siguiente es una fila de casillas, todas del mismo largo, y cada carácter es el `char` de un terreno o de un objeto.

```text
Mi primer mapa
....T....
.WWWWWWW.
.W.....W.
.WWWWWWW.
```

> ⚠️ El `char` de cada terreno y objeto debe ser único. Si un mapa usa un carácter desconocido, se rechaza con un mensaje que indica cuál es y en qué línea, y la aplicación continúa con los demás.

---

## 🏗️ Arquitectura

Este proyecto se evalúa tanto por lo que hace como por **cómo está armado por dentro**. Estas son las decisiones de diseño principales:

```mermaid
flowchart LR
    A["📄 archivo .ins"] --> B["Lexer"]
    B --> C["Parser"]
    C --> D["SemanticAnalyzer"]
    D --> E["Programa (AST)"]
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

### Estructura del repositorio

```text
.
├── creatures/            # Especies (.ins)
├── terrains/             # Terrenos (.te)
├── objects/              # Objetos (.ob)
├── maps/                 # Mapas (.map)
├── assets/               # Sprites en pixel art (criaturas, objetos y terrenos)
│
├── instinct/             # 📜 Compilador e intérprete del lenguaje
│   ├── docs/             #    Guía del lenguaje
│   └── src/
│       ├── lexer/        #    Análisis léxico (hecho a mano)
│       ├── parser/       #    Análisis sintáctico
│       ├── nodes/        #    Jerarquía del AST
│       ├── semantic/     #    Análisis semántico y catálogo del lenguaje
│       ├── interpreter/  #    Evaluador de expresiones y ejecutor de instrucciones
│       ├── runtime/      #    Motor de turnos, estado y entorno de la criatura
│       ├── errors/       #    Errores de compilación y de ejecución
│       └── compiler.py   #    Lexer → Parser → Semántico
│
├── simulation/           # 🌍 El mundo simulado (sin dependencias de UI)
│   ├── actions/          #    Las siete acciones y su catálogo
│   ├── perceptions/      #    Percepciones y funciones de visión
│   ├── model/            #    World, Cell, Terrain, WorldObject, Creature, Species...
│   ├── loaders/          #    Carga de terrenos, objetos, mapas y criaturas
│   ├── tests/            #    Pruebas del simulador
│   └── simulator.py      #    Bucle de ticks y reglas de fin de tick
│
├── ui/                   # 🖥️ Interfaz gráfica (PySide6)
│   ├── app.py            #    Punto de entrada
│   ├── main_window.py    #    Ventana principal
│   ├── world_view.py     #    Vista del mundo con zoom y desplazamiento
│   ├── minimap.py        #    Minimapa
│   ├── creature_inspector.py
│   ├── preparation_panel.py
│   ├── log_panel.py
│   ├── simulation_controller.py
│   └── styles/dark.qss   #    Tema oscuro
│
└── test_instinct/        # Pruebas del lexer, parser y analizador semántico
```

---

## 👥 Autores

- **Guillermo Rodríguez Rodríguez** · [@GuillermoRR06](https://github.com/GuillermoRR06)
- **Héctor Sebastián Rodríguez Chacón** · [@hectorsebastian2025](https://github.com/hectorsebastian2025)

---

## 📄 Licencia y créditos

Distribuido bajo la licencia **MIT**. Consulta el archivo [`LICENSE`](LICENSE) para más información.

- El enunciado del proyecto (*Instinto*) pertenece a los profesores de la asignatura de Programación.
- Los sprites iniciales se generaron con una herramienta de generación de imágenes; los prompts se conservan en [`assets/GENERACION.txt`](assets/GENERACION.txt).
- *Attack on Titan* (*Shingeki no Kyojin*) es una obra de **Hajime Isayama**. Este es un proyecto académico y sin ánimo de lucro, **no afiliado** a sus creadores ni a sus editores. Todos los derechos del universo original pertenecen a sus respectivos propietarios.

<div align="center">

*Tatakae. Tatakae.* ⚔️

</div>
