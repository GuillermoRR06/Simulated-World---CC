# Guía del lenguaje Instinct

Instinct es un lenguaje pequeño para programar el **instinto** de criaturas que viven en una simulación. Cada especie se escribe en un archivo `.ins`. Las criaturas se colocan en un mapa y el simulador las ejecuta por turnos (*ticks*) sin intervención del usuario.

Esta guía cubre el lenguaje base (obligatorio y común a todos los proyectos), el formato de terrenos, objetos y mapas, y las reglas del mundo que afectan a lo que escribes. Los ejemplos están ambientados en *Attack on Titan*.

---

## Índice

1. [Estructura de un archivo `.ins`](#1-estructura-de-un-archivo-ins)
2. [La cabecera](#2-la-cabecera)
3. [El cuerpo: tipos de línea](#3-el-cuerpo-tipos-de-línea)
4. [Nombres y palabras reservadas](#4-nombres-y-palabras-reservadas)
5. [Expresiones](#5-expresiones)
6. [Las siete acciones básicas](#6-las-siete-acciones-básicas)
7. [Percepciones, constantes y funciones](#7-percepciones-constantes-y-funciones)
8. [Modelo de ejecución](#8-modelo-de-ejecución)
9. [Errores](#9-errores)
10. [El mundo](#10-el-mundo)
11. [Terrenos, objetos y mapas](#11-terrenos-objetos-y-mapas)
12. [Criaturas de ejemplo completas](#12-criaturas-de-ejemplo-completas)

---

## 1. Estructura de un archivo `.ins`

Un archivo tiene dos partes:

```
<cabecera>      ← atributos de la especie
start:          ← etiqueta obligatoria
<cuerpo>        ← comportamiento
```

Todo lo anterior a `start:` es la cabecera. Todo lo posterior es el cuerpo.

Plantilla mínima válida:

```
creature Recluta
faction survey_corps
health 50
vision 3
lifespan 200
start:
wait(1)
goto start
```

---

## 2. La cabecera

Cada línea tiene la forma `id valor`. Reglas:

- La **primera línea no vacía** debe ser `creature Nombre`.
- Los otros cuatro ids pueden ir en cualquier orden.
- Las **cinco claves son obligatorias**; si falta una, el archivo no compila.

| Clave | Valor | Significado | Restricción |
|---|---|---|---|
| `creature` | Nombre | Nombre de la especie. Identifica el archivo en la aplicación. | — |
| `faction` | Nombre | Facción. Misma cadena = **aliadas**; distinta = **enemigas**. Varias especies pueden compartir facción. | — |
| `health` | N | Vida inicial. **No hay vida máxima**. Baja 1 por tick; al llegar a 0 muere. | N > 0 |
| `vision` | N | Radio (en casillas) de percepción. También limita hasta dónde llegan `see` y `name`. | N ≥ 1 |
| `lifespan` | N | Esperanza de vida en ticks. Cuando la edad la alcanza, muere de vieja. | N > 0 |

Toda criatura ocupa exactamente **una casilla**.

```
creature Mikasa
faction survey_corps
health 120
vision 6
lifespan 500
```

---

## 3. El cuerpo: tipos de línea

El cuerpo empieza en `start:` y es una secuencia de líneas. Cada línea es **una** de estas formas:

| Línea | Qué hace |
|---|---|
| `# texto` | Comentario. Se ignora. También vale al final de cualquier línea. |
| `nombre:` | **Etiqueta**. Marca un punto al que se puede saltar. No consume turno. |
| `goto nombre` | Salto incondicional. |
| `if expr goto nombre` | Salto condicional: salta si `expr` es verdadera. |
| `nombre = expr` | **Asignación**. Crea la variable si no existía. No se puede asignar a una percepción ni a una constante. |
| `accion(arg, arg, ...)` | **Acción**. Una llamada sola en su línea. |

Detalles importantes:

- La indentación es libre y no significa nada.
- Solo existe `if ... goto ...`; el lenguaje base no tiene `else`, `while` ni bloques.
- Una acción es una **línea completa**; no puede aparecer dentro de una expresión.

```
start:
if health < 25 goto retirada     # salto condicional
dx = random % 3 - 1              # asignación (gratis)
move(dx, 0, 1)                   # acción (termina el turno)
goto start                       # salto incondicional
retirada:
move(-enemy_dx, -enemy_dy, 2)
goto start
```

---

## 4. Nombres y palabras reservadas

- Un nombre empieza por **letra o guion bajo** y sigue con letras, dígitos o guiones bajos.
- Se distingue entre **mayúsculas y minúsculas** (`Eren` ≠ `eren`).
- Las **únicas palabras reservadas** son: `if`, `goto`, `and`, `or`, `not`.
- Todo lo demás (acciones, funciones, percepciones, constantes) son nombres que el intérprete resuelve contra su catálogo.
- No se puede asignar a una percepción ni a una constante.

---

## 5. Expresiones

### 5.1 Tipos

Solo hay dos tipos en la base: **enteros** y **texto**. Una variable puede guardar cualquiera y cambiar de tipo al reasignarse.

| Literal | Ejemplos |
|---|---|
| Entero | `0`, `42`, `-7` |
| Texto (comillas dobles) | `"Wall Maria"`, `"AWOOO"`, `""` |

### 5.2 Operadores

| Categoría | Operadores | Notas |
|---|---|---|
| Aritméticos | `+ - * / %` y `-` unario | `/` es **división entera** (como `//` en Python). `%` es el resto. |
| Comparación | `< <= > >= == !=` | Devuelven `1` (cierto) o `0` (falso). |
| Lógicos | `and or not` | Devuelven `0` o `1`. |
| Agrupación | `( )` | — |
| Llamadas | `see(x, y)`, `name(x, y)` | Únicas funciones de la base. |

### 5.3 Precedencia (de mayor a menor)

| Nivel | Operadores |
|---|---|
| 1 | paréntesis y llamadas |
| 2 | `-` unario, `not` |
| 3 | `*` `/` `%` |
| 4 | `+` `-` |
| 5 | `<` `<=` `>` `>=` `==` `!=` |
| 6 | `and` |
| 7 | `or` |

Es la misma que en Python: `if health < 20 and enemy_dist < 3 goto huir` significa lo esperable.

### 5.4 Reglas de tipos

- Todos los operadores, **salvo los lógicos**, exigen que **ambos lados tengan el mismo tipo**. Si no, hay error en tiempo de ejecución.
- El **texto** solo admite `==` y `!=`.
- La **aritmética** y las comparaciones de orden (`< <= > >=`) solo aceptan **números**.
- Los operadores lógicos aceptan cualquier tipo. Son **falsos** el entero `0` y el texto `""`; todo lo demás es **verdadero**.
- Las acciones que esperan números (`move`, `attack`, `consume`, `reproduce`, `wait`) dan error si reciben texto. `roar` y `say` aceptan cualquier valor.

### 5.5 Trucos útiles

Signo de una diferencia (1, 0 o -1) usando solo la base:

```
# dirección hacia el punto de reunión, calculada con comparaciones
dx = (punto_x > x) - (punto_x < x)
dy = (punto_y > y) - (punto_y < y)
move(dx, dy, 1)
```

Aleatorio en {-1, 0, 1}:

```
dx = random % 3 - 1
```

---

## 6. Las siete acciones básicas

Todos los proyectos deben implementarlas con **exactamente** estos nombres, argumentos y efectos.

**Direcciones**: se dan con dos números `dx`, `dy`, cada uno en `{-1, 0, 1}`.

- `dx = 1` → derecha, `dx = -1` → izquierda.
- `dy = 1` → **abajo**, `dy = -1` → arriba.
- Ambos distintos de 0 → diagonal.

### Tabla resumen

| Acción | Efecto |
|---|---|
| `wait(n)` | No hace nada durante `n` turnos seguidos. Si `n < 1` cuenta como 1. |
| `move(dx, dy, speed)` | Avanza hasta `speed` casillas en esa dirección, una a una. Se detiene antes de la primera casilla que no pueda pisar (fuera del mapa, con objeto o con criatura). **Un solo turno**, aunque avance varias. |
| `attack(dx, dy, damage)` | Golpea la casilla adyacente en esa dirección. Criatura → pierde `damage` de vida. Objeto → pierde `damage` de reserva. Solo terreno → el terreno pierde `damage` de reserva. Con `(0, 0)` el objetivo es el terreno bajo la propia criatura. Siempre distancia 1. |
| `consume(dx, dy, damage, heal)` | Igual que `attack`, y además la criatura gana `heal` de vida. **Sin tope** y sin relación obligatoria entre `heal`, `damage` ni lo que tenía el objetivo. |
| `reproduce(dx, dy, health)` | Crea una criatura de la misma especie y facción en la casilla adyacente. Requiere que esa casilla tenga **solo terreno** y que la madre tenga **más de `health`** de vida. La madre pierde `health`; la cría nace con esa vida, edad 0, **sin variables** y con su programa en `start:`. Si algo falla, es un aborto natural (no pasa nada). |
| `roar(value)` | Emite un rugido. Las criaturas cercanas lo pueden leer en el **tick siguiente**. La interfaz debe mostrarlo. |
| `say(value)` | Muestra un texto sobre la criatura o en el registro. **Es la única acción que no consume turno.** |

Reglas generales:

- **Toda acción salvo `say` consume el turno**, tenga éxito o no.
- Las cantidades (`damage`, `heal`, `speed`, `health`) las decide quien programa la criatura. El lenguaje no impone límites.
- Fuera del mapa no hay a qué golpear: `attack`/`consume` no hacen nada.
- El objetivo de `attack`, `consume` y `reproduce` siempre es una casilla **adyacente** (diagonales incluidas).
- Si un `attack` o `consume` deja a una criatura con vida ≤ 0, muere en el acto y su casilla queda solo con terreno.

### Ejemplos

```
# Levi corta la nuca de un titán adyacente
attack(enemy_dx, enemy_dy, 60)

# Un titán devora a un soldado y recupera vida
consume(enemy_dx, enemy_dy, 30, 20)

# Un soldado se alimenta del terreno bajo sus pies (ración de campaña)
consume(0, 0, 10, 10)

# Avanzar con el equipo de maniobras tridimensionales: hasta 4 casillas en un turno
move(enemy_dx, enemy_dy, 4)

# Reclutar: nace un nuevo soldado a la derecha con 30 de vida
if see(x + 1, y) != GROUND goto start
reproduce(1, 0, 30)

# Avisar a los demás
roar("Titan a las 3!")

# Texto gratis, no consume turno
say("Shinzou wo Sasageyo!")

# Esperar 5 turnos
wait(5)
```

> **Dos acciones = dos turnos.** Si escribes `roar(...)` y justo debajo `move(...)`, el rugido se ejecuta en un turno y el movimiento en el siguiente. Si quieres mensaje gratis antes de actuar, usa `say`.

---

## 7. Percepciones, constantes y funciones

La criatura "ve" el mundo de dos maneras:

- **Percepciones**: variables de **solo lectura** que el simulador rellena al comienzo de cada turno.
- **Funciones** `see(x, y)` y `name(x, y)`: consultan cualquier casilla dentro del radio de visión.

### 7.1 Distancia

La distancia entre dos casillas es el **mayor** de los desplazamientos en `x` e `y` (distancia de Chebyshev). Las ocho casillas vecinas están a distancia 1.

### 7.2 Percepciones sobre sí misma

| Percepción | Significado |
|---|---|
| `health` | Vida actual. |
| `age` | Edad en ticks (nunca menor que 0). |
| `lifespan` | Esperanza de vida. |
| `vision` | Radio de visión (de la cabecera). |
| `species` | Texto: nombre de su especie. |
| `faction` | Texto: nombre de su facción. |
| `x`, `y` | Posición. La esquina superior izquierda es `(0, 0)`; `x` crece a la derecha, `y` hacia abajo. |
| `terrain_here` | Texto: nombre del terreno bajo la criatura. |
| `reserve_here` | Reserva del terreno bajo la criatura. |

### 7.3 Percepciones sobre el mundo

| Percepción | Significado |
|---|---|
| `width`, `height` | Tamaño del mapa en casillas. |
| `tick` | Número del tick actual. |
| `total_creatures`, `total_allies`, `total_enemies` | Criaturas vivas en todo el mapa, **sin contarse a sí misma**. |
| `random` | Entero aleatorio entre 0 y 99, **distinto cada vez que se lee**. |

> `random` se evalúa de verdad en cada aparición: `random - random` casi nunca da 0. Si necesitas el mismo valor dos veces, guárdalo en una variable (`r = random`).
>
> Toda la aleatoriedad del simulador sale de un mismo generador con semilla, para poder repetir simulaciones.

### 7.4 Percepciones sobre lo cercano (dentro de `vision`)

| Percepción | Significado |
|---|---|
| `allies_near`, `enemies_near`, `objects_near` | Cuántos hay dentro del radio de visión. |
| `enemy_dist`, `enemy_dx`, `enemy_dy` | Distancia al enemigo más cercano y dirección hacia él (`dx`, `dy` en `{-1, 0, 1}`, listos para `move`/`attack`/`consume`). Si no hay ninguno: `enemy_dist = -1` y direcciones `0`. |
| `ally_dist`, `ally_dx`, `ally_dy` | Lo mismo para el aliado más cercano. |
| `object_dist`, `object_dx`, `object_dy` | Lo mismo para el objeto más cercano. |
| `roars_near` | Cuántas criaturas rugieron en el tick anterior dentro del radio de visión. |
| `last_roar` | Texto: lo que decía el último de esos rugidos, o `""` si no oyó ninguno. |

Notas:

- Si hay varios candidatos a la misma distancia se elige uno cualquiera, pero se mantiene el mismo hasta que cambie la situación.
- `enemy_dist == -1` significa "no veo enemigos". Ojo: `enemy_dist > 0` es la forma segura de decir "hay un enemigo visible".
- Este conjunto es el **mínimo obligatorio**; un proyecto puede añadir más percepciones.

### 7.5 Constantes (devueltas por `see`)

| Constante | Valor | Significado |
|---|---|---|
| `NONE` | -1 | Fuera del radio de visión. No se sabe qué hay. **Se comprueba antes que todo lo demás.** |
| `GROUND` | 0 | Solo hay terreno. Se puede pisar. |
| `OBJECT` | 1 | Hay un objeto. No se puede pisar. Fuera del mapa pero dentro del radio también devuelve `OBJECT` (el borde es un muro indestructible). |
| `ALLY` | 2 | Criatura de la misma facción (la propia casilla devuelve `ALLY`). |
| `ENEMY` | 3 | Criatura de otra facción. |

### 7.6 Funciones

| Función | Devuelve |
|---|---|
| `see(x, y)` | Una de las cinco constantes anteriores. Usa **coordenadas del mapa**, no relativas. |
| `name(x, y)` | **Texto** con el nombre de lo que hay en la casilla: la especie si hay criatura, el objeto si hay objeto, el terreno si no hay nada. Devuelve `""` si la casilla está fuera del radio de visión o fuera del mapa. |

```
# ¿La casilla de arriba es suelo libre?
if see(x, y - 1) == GROUND goto subir

# ¿El objeto adyacente es una muralla?
if name(x + object_dx, y + object_dy) == "Wall" goto romper

# ¿Qué pisa mi criatura?
if terrain_here == "Forest" goto esconderse
```

Con `see` y `name` se puede inspeccionar toda la zona visible recorriendo casillas, algo que las percepciones por sí solas no cuentan.

---

## 8. Modelo de ejecución

1. El mundo avanza en **ticks**. En cada tick, cada criatura viva recibe **un turno**. El **orden se sortea al azar** en cada tick.
2. Al comenzar su turno, el simulador **actualiza todas las percepciones** de la criatura.
3. La criatura ejecuta instrucciones **desde donde se quedó** en el turno anterior (la primera vez, desde `start:`). Asignaciones, saltos, etiquetas y `say` son gratis.
4. El turno **termina en cuanto ejecuta una acción** (cualquiera salvo `say`). La acción se aplica al mundo y la criatura recuerda en qué instrucción se quedó.
5. Si la acción fue `wait(n)`, deja pasar los siguientes `n - 1` turnos sin ejecutar nada. Dormir no protege: sigue perdiendo vida, sumando edad y puede ser atacada.
6. Una criatura ejecuta como mucho **100 líneas por turno**. Si llega a esa cuenta sin haber hecho ninguna acción, el turno termina igual (como `wait(1)`). Así un ciclo mal escrito no congela la aplicación.
7. Si la ejecución llega **al final del archivo**, continúa desde `start:` en el próximo turno.
8. Las **variables propias conservan su valor entre turnos**: son la memoria de la criatura.
9. Una criatura **recién nacida** recibe su primer turno en el tick siguiente al de su nacimiento.

### Consecuencia importante: el código después de una acción

Como la criatura "recuerda dónde se quedó", las líneas posteriores a una acción se ejecutan **en el turno siguiente**:

```
devorar:
consume(enemy_dx, enemy_dy, 30, 20)   # turno N: termina aquí
mordiscos = mordiscos + 1             # turno N+1: empieza aquí (gratis)
goto bucle                            # sigue gratis hasta la próxima acción
```

### Fin de cada tick (después de todos los turnos)

1. Toda criatura pierde 1 de vida y suma 1 de edad.
2. Muere toda criatura con vida ≤ 0 o con edad ≥ `lifespan`.
3. Todo terreno recupera su `regen` de reserva, sin pasar de `resource_max`.
4. Todo objeto con reserva ≤ 0 desaparece.

---

## 9. Errores

### 9.1 Errores de compilación (al cargar el archivo)

La aplicación rechaza el archivo, informa **qué** pasó y en **qué línea**, y sigue funcionando con las demás criaturas. Se detectan sin simular nada.

| Error |
|---|
| Línea que no encaja en ninguna forma válida |
| Etiqueta usada que no existe |
| Etiqueta duplicada |
| Falta alguna de las cinco claves de la cabecera, o falta `start:` |
| Valor inválido en la cabecera (por ejemplo `health 0` o `vision 0`) |
| Expresión mal formada |
| Asignación a una percepción o constante |
| Acción o función con nombre desconocido |
| Acción o función con número de argumentos incorrecto |

### 9.2 Errores en tiempo de ejecución

Cuando ocurren, **la criatura muere en el acto** (le da "un ictus") y el mensaje, con su línea, aparece en los logs.

| Error | Ejemplo |
|---|---|
| División por cero | `x = 10 / 0` |
| Variable leída antes de asignarse | `move(dx, 0, 1)` sin haber asignado `dx` |
| `dx` o `dy` fuera de `{-1, 0, 1}` | `move(2, 0, 1)` |
| Mezclar entero y texto en un operador | `if species + 1 > 3 goto x` |
| Texto donde hace falta un número | `attack(1, 0, "mucho")` |

---

## 10. El mundo

El mundo es una **rejilla rectangular** de casillas. En cada casilla siempre hay **terreno**, y sobre él puede haber **un objeto o una criatura, nunca los dos**.

| Elemento | ¿Se pisa? | Reserva | Al llegar a 0 |
|---|---|---|---|
| **Terreno** | Sí | Empieza llena y se regenera `regen` por tick hasta `resource_max` | Nada: sigue ahí con reserva 0 hasta que regenere |
| **Objeto** | No | Empieza en `resource_max` y **no se regenera** | Desaparece; la casilla queda solo con terreno |
| **Criatura** | No | Su **vida** | Muere y desaparece |

La **reserva** es lo que `attack` y `consume` le quitan a terrenos y objetos. Lo que signifique (pastar, minar, derribar una muralla) depende de la temática.

---

## 11. Terrenos, objetos y mapas

Se definen en archivos de texto que la aplicación carga al arrancar, en este orden: `terrains/` → `objects/` → `maps/` → `creatures/`. Lo que carga bien queda disponible; lo que falla se reporta con su línea y la aplicación sigue.

### 11.1 Terrenos (`.te`, directorio `terrains/`)

Un terreno declara `resource_max` **y** `regen`.

```
# grass.te  (base obligatoria)
terrain Grass
char .
resource_max 100
regen 2
```

Terreno propio de ejemplo:

```
# forest.te
terrain Forest
char f
resource_max 150
regen 3
```

### 11.2 Objetos (`.ob`, directorio `objects/`)

Un objeto declara **solo** `resource_max`. Esa es toda la diferencia con un terreno.

```
# rock.ob  (base obligatoria)
object Rock
char #
resource_max 100
```

Objeto propio de ejemplo:

```
# wall.ob
object Wall
char W
resource_max 1000
```

### 11.3 Reglas de los archivos

- `char` es el carácter con el que aparece en los mapas de consola. **Debe ser distinto** para cada terreno y objeto cargado.
- El nombre (`Grass`, `Rock`, `Wall`) es lo que devuelve `name(x, y)`.
- La base obligatoria es **`Grass` y `Rock` con exactamente esos valores**. Se pueden añadir los que se quiera, pero no romper los dos básicos.

### 11.4 Mapas (`.map`, directorio `maps/`)

- La **primera línea** es el nombre del mapa.
- Cada línea siguiente es una **fila** de casillas, todas del **mismo largo**.
- Cada carácter es el `char` de un terreno o de un objeto. Si es de un objeto, la casilla lleva ese objeto sobre el **primer terreno declarado**.
- Si un carácter no corresponde a ningún terreno u objeto cargado, el mapa se rechaza indicando el carácter y la línea.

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

(Usa los chars `.` Grass, `#` Rock, `W` Wall y `f` Forest definidos arriba.)

---

## 12. Criaturas de ejemplo completas

### 12.1 Scout: soldado del Cuerpo de Exploración

Carga contra los titanes cuando hay compañeros cerca, se retira si está herido y acude a los llamados de refuerzo.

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
if last_roar == "refuerzos" goto regroup
wander:
move(random % 3 - 1, random % 3 - 1, 1)
goto start
slash:
# golpe a la nuca
attack(enemy_dx, enemy_dy, 25)
goto start
charge:
say("Shinzou wo Sasageyo!")
move(enemy_dx, enemy_dy, 3)
goto start
retreat:
# dos acciones = dos turnos: primero rugir, luego huir
roar("retirada")
move(-enemy_dx, -enemy_dy, 2)
goto start
regroup:
if ally_dist > 1 goto join
goto wander
join:
move(ally_dx, ally_dy, 1)
goto start
```

### 12.2 Titan: titán errante con memoria

Usa una variable (`bites`) como memoria: tras diez mordiscos se detiene a digerir.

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

Observa que `bites = 0` está **antes** de `hunt_loop:`, no tras `start:` en el bucle principal. Si estuviera dentro del bucle, la memoria se borraría en cada vuelta.

### 12.3 Eren: estado interno con variables

Cambia de comportamiento cuando se transforma. La variable `titan_form` actúa como interruptor y modula el daño y la velocidad.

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

Eren comparte facción con el Scout (`survey_corps`): son aliados aunque sean especies distintas.

### 12.4 Armin: usar `see` antes de moverse

Camina sin chocar con rocas ni murallas y pide refuerzos en lugar de pelear. Los soldados `Scout` reaccionan a su rugido `"refuerzos"`.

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
roar("refuerzos")
move(-enemy_dx, -enemy_dy, 2)
goto start
```

### 12.5 ColossalTitan: usar `name` para distinguir objetos

Ataca solo las murallas (`Wall`) e ignora las rocas.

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