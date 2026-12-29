from unittest.mock import Mock

from simulation.abilities.ability import Ability
from simulation.abilities.ability_state import AbilityState

from simulation.model.world import World
from simulation.model.creature import Creature


# ============================================================
# CLASE AUXILIAR DE PRUEBA
# ============================================================

class DummyAbility(Ability):

    def __init__(
        self,
        name: str,
        duration: int,
        cooldown: int
    ):

        super().__init__(
            name,
            duration,
            cooldown
        )

        self.activation_count = 0
        self.tick_count = 0
        self.deactivation_count = 0

    def _on_activate(
        self,
        world: World,
        creature: Creature
    ) -> None:

        self.activation_count += 1

    def _on_tick(
        self,
        world: World,
        creature: Creature
    ) -> None:

        self.tick_count += 1

    def _on_deactivate(
        self,
        world: World,
        creature: Creature
    ) -> None:

        self.deactivation_count += 1


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def check_invalid_ability(name, duration, cooldown):

    try:
        DummyAbility(name, duration, cooldown)

    except ValueError:
        return

    raise AssertionError(
        "Expected ValueError for invalid ability"
    )


# ============================================================
# OBJETOS SIMULADOS
# ============================================================

world = Mock(spec=World)
creature = Mock(spec=Creature)


# ============================================================
# TEST 1 - Inicialización
# ============================================================

ability = DummyAbility("test", 5, 10)

assert ability.name == "test"

assert ability.duration == 5
assert ability.cooldown == 10

assert ability.remaining_duration == 0
assert ability.remaining_cooldown == 0

assert ability.state == AbilityState.READY

assert ability.is_ready() is True
assert ability.is_active() is False
assert ability.is_on_cooldown() is False

assert ability.activation_count == 0
assert ability.tick_count == 0
assert ability.deactivation_count == 0

print("[OK] Ability initialization")


# ============================================================
# TEST 2 - Activación temporal
# ============================================================

result = ability.activate(world, creature)

assert result is True

assert ability.state == AbilityState.ACTIVE

assert ability.remaining_duration == 5
assert ability.remaining_cooldown == 0

assert ability.is_ready() is False
assert ability.is_active() is True
assert ability.is_on_cooldown() is False

assert ability.activation_count == 1
assert ability.tick_count == 0
assert ability.deactivation_count == 0

print("[OK] Temporal activation")


# ============================================================
# TEST 3 - Activación repetida
# ============================================================

result = ability.activate(world, creature)

assert result is False

assert ability.is_active() is True

assert ability.remaining_duration == 5
assert ability.remaining_cooldown == 0

assert ability.activation_count == 1

print("[OK] Repeated activation rejected")


# ============================================================
# TEST 4 - Habilidad instantánea
# ============================================================

instant = DummyAbility("instant", 0, 3)

result = instant.activate(world, creature)

assert result is True

assert instant.state == AbilityState.COOLDOWN

assert instant.remaining_duration == 0
assert instant.remaining_cooldown == 3

assert instant.is_ready() is False
assert instant.is_active() is False
assert instant.is_on_cooldown() is True

assert instant.activation_count == 1
assert instant.tick_count == 0
assert instant.deactivation_count == 0

print("[OK] Instant ability activation")


# ============================================================
# TEST 5 - Activación durante el enfriamiento
# ============================================================

result = instant.activate(world, creature)

assert result is False

assert instant.is_on_cooldown() is True

assert instant.remaining_duration == 0
assert instant.remaining_cooldown == 3

assert instant.activation_count == 1

print("[OK] Activation during cooldown rejected")


# ============================================================
# TEST 6 - Habilidad instantánea sin enfriamiento
# ============================================================

immediate = DummyAbility("immediate", 0, 0)

result = immediate.activate(world, creature)

assert result is True

assert immediate.is_ready() is True

assert immediate.remaining_duration == 0
assert immediate.remaining_cooldown == 0

assert immediate.activation_count == 1

result = immediate.activate(world, creature)

assert result is True

assert immediate.activation_count == 2

assert immediate.tick_count == 0
assert immediate.deactivation_count == 0

print("[OK] Instant ability without cooldown")


# ============================================================
# TEST 7 - Independencia entre habilidades
# ============================================================

ability_a = DummyAbility("test", 5, 10)
ability_b = DummyAbility("test", 5, 10)

ability_a.activate(world, creature)

assert ability_a.is_active() is True
assert ability_b.is_ready() is True

assert ability_a.activation_count == 1
assert ability_b.activation_count == 0

assert ability_a.remaining_duration == 5
assert ability_b.remaining_duration == 0

ability_a.advance_tick(world, creature)

assert ability_a.remaining_duration == 4
assert ability_b.remaining_duration == 0

assert ability_a.tick_count == 1
assert ability_b.tick_count == 0

print("[OK] Independent ability instances")


# ============================================================
# TEST 8 - Validaciones del constructor
# ============================================================

check_invalid_ability("", 5, 10)
check_invalid_ability("    ", 5, 10)
check_invalid_ability("test", -1, 10)
check_invalid_ability("test", 5, -1)

trimmed = DummyAbility("  test  ", 5, 10)

assert trimmed.name == "test"

print("[OK] Constructor validations")


# ============================================================
# TEST 9 - Clase abstracta
# ============================================================

try:
    Ability("test", 5, 10)

except TypeError:
    pass

else:
    raise AssertionError(
        "Ability should be abstract"
    )

print("[OK] Abstract class validation")


# ============================================================
# TEST 10 - Avanzar mientras está disponible
# ============================================================

ready = DummyAbility("ready", 5, 10)

for _ in range(100):

    ready.advance_tick(world, creature)

    assert ready.is_ready() is True

    assert ready.remaining_duration == 0
    assert ready.remaining_cooldown == 0

    assert ready.activation_count == 0
    assert ready.tick_count == 0
    assert ready.deactivation_count == 0

print("[OK] READY state remains unchanged")


# ============================================================
# TEST 11 - Primer tick activo
# ============================================================

temporal = DummyAbility("temporal", 5, 10)

result = temporal.activate(world, creature)

assert result is True

assert temporal.is_active() is True

assert temporal.remaining_duration == 5

assert temporal.activation_count == 1
assert temporal.tick_count == 0
assert temporal.deactivation_count == 0

temporal.advance_tick(world, creature)

assert temporal.is_active() is True

assert temporal.remaining_duration == 4
assert temporal.remaining_cooldown == 0

assert temporal.activation_count == 1
assert temporal.tick_count == 1
assert temporal.deactivation_count == 0

print("[OK] First active tick")


# ============================================================
# TEST 12 - Reactivación con duración parcialmente consumida
# ============================================================

result = temporal.activate(world, creature)

assert result is False

assert temporal.is_active() is True

assert temporal.remaining_duration == 4
assert temporal.remaining_cooldown == 0

assert temporal.activation_count == 1
assert temporal.tick_count == 1
assert temporal.deactivation_count == 0

print("[OK] Reactivation does not reset duration")


# ============================================================
# TEST 13 - Ticks activos intermedios
# ============================================================

for expected_duration in range(3, 0, -1):

    temporal.advance_tick(world, creature)

    assert temporal.is_active() is True

    assert temporal.remaining_duration == expected_duration

    assert temporal.remaining_cooldown == 0

    assert temporal.tick_count == 5 - expected_duration

    assert temporal.activation_count == 1
    assert temporal.deactivation_count == 0

assert temporal.remaining_duration == 1

assert temporal.tick_count == 4

print("[OK] Intermediate active ticks")


# ============================================================
# TEST 14 - Último tick activo
# ============================================================

temporal.advance_tick(world, creature)

assert temporal.state == AbilityState.COOLDOWN

assert temporal.is_active() is False
assert temporal.is_ready() is False

assert temporal.remaining_duration == 0
assert temporal.remaining_cooldown == 10

assert temporal.activation_count == 1
assert temporal.tick_count == 5
assert temporal.deactivation_count == 1

print("[OK] Last active tick and cooldown transition")


# ============================================================
# TEST 15 - Avanzar durante el enfriamiento
# ============================================================

for expected_cooldown in range(9, 0, -1):

    temporal.advance_tick(world, creature)

    assert temporal.is_on_cooldown() is True

    assert temporal.remaining_duration == 0

    assert temporal.remaining_cooldown == expected_cooldown

    assert temporal.activation_count == 1
    assert temporal.tick_count == 5
    assert temporal.deactivation_count == 1

assert temporal.remaining_cooldown == 1

print("[OK] Cooldown progression")


# ============================================================
# TEST 16 - Activación cuando queda un tick de enfriamiento
# ============================================================

result = temporal.activate(world, creature)

assert result is False

assert temporal.is_on_cooldown() is True

assert temporal.remaining_cooldown == 1

assert temporal.activation_count == 1
assert temporal.tick_count == 5
assert temporal.deactivation_count == 1

print("[OK] Premature activation rejected")


# ============================================================
# TEST 17 - Último tick de enfriamiento
# ============================================================

temporal.advance_tick(world, creature)

assert temporal.is_ready() is True

assert temporal.is_active() is False
assert temporal.is_on_cooldown() is False

assert temporal.remaining_duration == 0
assert temporal.remaining_cooldown == 0

assert temporal.activation_count == 1
assert temporal.tick_count == 5
assert temporal.deactivation_count == 1

print("[OK] Cooldown completed")


# ============================================================
# TEST 18 - Segunda activación
# ============================================================

result = temporal.activate(world, creature)

assert result is True

assert temporal.is_active() is True

assert temporal.duration == 5
assert temporal.cooldown == 10

assert temporal.remaining_duration == 5
assert temporal.remaining_cooldown == 0

assert temporal.activation_count == 2
assert temporal.tick_count == 5
assert temporal.deactivation_count == 1

print("[OK] Ability reactivation")


# ============================================================
# TEST 19 - Habilidad de duración mínima positiva
# ============================================================

short = DummyAbility("short", 1, 3)

short.activate(world, creature)

assert short.is_active() is True

assert short.remaining_duration == 1

short.advance_tick(world, creature)

assert short.is_on_cooldown() is True

assert short.remaining_duration == 0
assert short.remaining_cooldown == 3

assert short.activation_count == 1
assert short.tick_count == 1
assert short.deactivation_count == 1

print("[OK] Single tick duration")


# ============================================================
# TEST 20 - Habilidad temporal sin enfriamiento
# ============================================================

no_cooldown = DummyAbility("no_cooldown", 3, 0)

no_cooldown.activate(world, creature)

for _ in range(3):

    no_cooldown.advance_tick(world, creature)

assert no_cooldown.is_ready() is True

assert no_cooldown.remaining_duration == 0
assert no_cooldown.remaining_cooldown == 0

assert no_cooldown.activation_count == 1
assert no_cooldown.tick_count == 3
assert no_cooldown.deactivation_count == 1

result = no_cooldown.activate(world, creature)

assert result is True

assert no_cooldown.is_active() is True

assert no_cooldown.remaining_duration == 3

assert no_cooldown.activation_count == 2

print("[OK] Temporal ability without cooldown")


# ============================================================
# TEST 21 - Ciclo completo de una habilidad instantánea
# ============================================================

instant_tick = DummyAbility("instant_tick", 0, 3)

instant_tick.activate(world, creature)

assert instant_tick.is_on_cooldown() is True

assert instant_tick.remaining_cooldown == 3

assert instant_tick.activation_count == 1
assert instant_tick.tick_count == 0
assert instant_tick.deactivation_count == 0

for expected_cooldown in range(2, -1, -1):

    instant_tick.advance_tick(world, creature)

    assert (
        instant_tick.remaining_cooldown
        == expected_cooldown
    )

    if expected_cooldown > 0:
        assert instant_tick.is_on_cooldown() is True

    else:
        assert instant_tick.is_ready() is True

    assert instant_tick.tick_count == 0
    assert instant_tick.deactivation_count == 0

assert instant_tick.is_ready() is True

assert instant_tick.remaining_duration == 0
assert instant_tick.remaining_cooldown == 0

assert instant_tick.activation_count == 1

print("[OK] Instant ability lifecycle")


# ============================================================
# TEST 22 - Múltiples ciclos completos
# ============================================================

repeated = DummyAbility("repeated", 5, 10)

for cycle in range(1, 101):

    result = repeated.activate(world, creature)

    assert result is True

    assert repeated.is_active() is True

    assert repeated.remaining_duration == 5

    for _ in range(5):

        repeated.advance_tick(world, creature)

    assert repeated.is_on_cooldown() is True

    assert repeated.remaining_cooldown == 10

    for _ in range(10):

        repeated.advance_tick(world, creature)

    assert repeated.is_ready() is True

    assert repeated.remaining_duration == 0
    assert repeated.remaining_cooldown == 0

    assert repeated.duration == 5
    assert repeated.cooldown == 10

    assert repeated.activation_count == cycle

    assert repeated.tick_count == cycle * 5

    assert repeated.deactivation_count == cycle

assert repeated.activation_count == 100
assert repeated.tick_count == 500
assert repeated.deactivation_count == 100

print("[OK] 100 complete ability cycles")


# ============================================================
# RESULTADO FINAL
# ============================================================

print()
print("========================================")
print("All 22 ability test sections passed")
print("========================================")