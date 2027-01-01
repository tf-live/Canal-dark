"""Junta tudo que os planos escrevem na tela (para a ortografia e para o exame): python3 textos_tela.py saida.json"""
import ast, json, sys, re, os
os.environ.setdefault('RASCUNHO', '1')
PULA = {'t', 'p', 'M', 'FK', 'FR', 'AN', 'BO', 'PR', 'SO', 'IC', 'icone', 'TOON', 'P0', 'P1', 'P', 'Base', 'toon', 'I', 'hexrgb', 'getattr', 'get', 'setdefault'}
def nome(f): return f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ''
achados = []
class V(ast.NodeVisitor):
    def __init__(s, arq): s.arq, s.fn = arq, ''
    def visit_FunctionDef(s, n): a = s.fn; s.fn = n.name; s.generic_visit(n); s.fn = a
    def visit_Call(s, n):
        if nome(n.func) in PULA:
            for a in list(n.args)[1:] + [k.value for k in n.keywords]: s.visit(a)      # a 1a palavra e chave (midia, icone, palavra da fala); o resto pode ser texto
            return
        s.generic_visit(n)
    def visit_Constant(s, n):
        if isinstance(n.value, str): achados.append((s.arq, s.fn, n.value))
for arq in ('f_m.py', 'f_m2.py', 'f_m3.py', 'f_m4.py', 'f_m5.py', 'gm.py'):
    V(arq).visit(ast.parse(open(arq).read()))
import gm
chaves = set(gm.CID) | set(gm.ICS) | {'real', 'fundo', 'desenho', '3d', 'noite', 'right', 'left', 'Anton'}
textos = []
for arq, fn, v in achados:
    v2 = v.lstrip('!').strip()
    if not v2 or v2 in chaves or v2.startswith('#') or re.fullmatch(r'[a-z0-9_./-]+', v2) and ('_' in v2 or '.' in v2 or v2.isdigit()): continue
    if re.fullmatch(r'[A-Z]{2,3}', v2) and arq != 'gm.py' and fn in ('', 'w_mundo', 'x_tres', 'x_ceu', 'x_reserva', 'k_ucrania') : continue   # siglas de pais
    if arq == 'gm.py' and not re.search(r'[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{3}', v2): continue       # do kit, so os letreiros
    if not re.search(r'[A-Za-zÀ-ÿ]{2}', v2): continue
    textos.append((arq, fn, v2))
json.dump({'cenas': [{'fala': t, 'onde': f'{a}:{f}'} for a, f, t in textos]}, open(sys.argv[1], 'w'), ensure_ascii=False, indent=0)
print(len(textos), 'textos de tela')
