from instinct.src.compiler import Compiler
from instinct.src.nodes.nodes import DumpAst

def run_test(title, code_str):
    print(f"\n----- Pruebas: {title} ----")
    comp = Compiler()
    program = comp.Compile(code_str)
    DumpAst(program)

test_codes = [
"""# scout.ins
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
""",

"""# pure_titan.ins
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
""",

"""# eldian.ins
creature Eldian
faction eldia
health 100
vision 4
lifespan 200
start:
move(1, 0, 1)
goto start
""",

"""# # marleyan.ins
creature Marleyan
faction marley
health 100
vision 4
lifespan 200
start:
move(-1, 0, 1)
goto start
""",

"""
# levi.ins
creature Levi
faction eldia
health 120
vision 7
lifespan 600
start:
kills = 0
home_x = x
home_y = y
patrol:
if health < 30 goto retreat
if enemy_dist == 1 goto slash
if enemy_dist > 1 and enemy_dist <= 4 goto dash
if roars_near > 0 and last_roar == "Sasageyo!" goto regroup
if object_dist == 1 and name(x + object_dx, y + object_dy) == "Tree" goto cut
if x != home_x or y != home_y goto return_home
wait(2)
goto patrol
slash:
attack(enemy_dx, enemy_dy, 35)
kills = kills + 1
if kills % 5 == 0 goto cheer
goto patrol
cheer:
say("Tch. Filthy.")
goto patrol
dash:
move(enemy_dx, enemy_dy, 3)
goto patrol
cut:
consume(object_dx, object_dy, 20, 5)
goto patrol
regroup:
move(ally_dx, ally_dy, 2)
goto patrol
retreat:
roar("Retirada!")
move(-enemy_dx, -enemy_dy, 3)
goto patrol
return_home:
dx = (home_x > x) - (home_x < x)
dy = (home_y > y) - (home_y < y)
move(dx, dy, 1)
goto patrol
""",

"""
# eren.ins
creature Eren
faction eldia
health 150
vision 6
lifespan 800
start:
state = "walking"
march:
if state == "rumbling" goto stomp
if tick > 300 goto begin_rumbling
if enemy_dist == 1 goto punch
if enemy_dist > 1 goto charge
move(random % 3 - 1, random % 3 - 1, 1)
goto march
begin_rumbling:
state = "rumbling"
roar("Tatakae! Tatakae!")
goto march
stomp:
if see(x + 1, y) == OBJECT goto smash
move(1, 0, 3)
goto march
smash:
if name(x + 1, y) == "Wall" goto break_wall
wait(1)
goto march
break_wall:
attack(1, 0, 200)
goto march
punch:
attack(enemy_dx, enemy_dy, 30)
goto march
charge:
move(enemy_dx, enemy_dy, 2)
goto march
"""
]

for test in test_codes:
    run_test("Tatakae", test)