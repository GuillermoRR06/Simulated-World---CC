from instinct.src.lexer.lexer import Lexer
from instinct.src.nodes.nodes import DumpAst
from instinct.src.parser.parser import Parser
from instinct.src.semantic.semantic import SemanticAnalyzer, SemanticError

def run_test(title, code_str):
    print(f"\n----- Pruebas: {title} ----")
    lex = Lexer()
    tokens = lex.tokenize(code_str)
    pars = Parser(tokens)
    ast = pars.parse()
    analyzer = SemanticAnalyzer()
    analyzer.analyze(ast)
    DumpAst(ast)

test_code = """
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
"""

run_test("Caso del pdf", test_code)
