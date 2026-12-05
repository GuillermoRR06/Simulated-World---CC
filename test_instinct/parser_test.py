from instinct.src.lexer.lexer import Lexer
from instinct.src.nodes.nodes import DumpAst
from instinct.src.parser.parser import Parser

test_code = """ # eren.ins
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
goto march """

lex = Lexer()
tokens = lex.tokenize(test_code)
pars = Parser(tokens)
program = pars.parse()
print("=== AST GENERADO CON ÉXITO ===")
DumpAst(program)