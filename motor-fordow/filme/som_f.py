"""Mapa de som da usina de Fordow (VanHalen): tudo preso nas palavras, nos cortes e nas marcas da maquete 3D.
Guerra em andamento: nenhuma sirene, nenhum tiro. Na reconstrucao das bombas, o som e um grave seco e curto, no quadro do impacto, sem susto.
A musica cala antes do que pesa: a montanha se abrindo, a primeira bomba, a onda de pressao, 'casa vazia' e a pergunta final."""
import os, sys, json; sys.argv = ['x', 'nada']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filme as V, voz_mapa as VM
from filme import p, t0, t1, ABRE, TOTAL, PL, ROT
F = sys.modules[V.fb.PL[0][3].__module__]; RP = '/home/claude/canal-dark'
N = {n: (a, z) for n, a, z, *_ in PL}; A = lambda n: N[n][0]; Z = lambda n: N[n][1]; C3, CENA_ = F.C3, F.CENA_
K = lambda plano, marca_: A(plano) + C3[CENA_[plano]][marca_]
vz, _ = VM.vozes(V.fb.NOME, f'{RP}/roteiros/{V.fb._V.ROTEIRO}.json', t0, dict(tico=-.12, polly=.06))
AVISO = []
def w(b, palavra, n=1, fim=False):
    try: return p(b, palavra, n, fim=fim)
    except Exception as e: AVISO.append((b, palavra, n, repr(e)[:80])); return t0(b)
# ---------------------------------------------------------------- lugares: um por plano, pelo que se ve
LUG = {('deserto', -5): 'a_voo c_anos e_vira e_arranha r_montes r_cam f_pick1 f_volta f_fim', ('deserto', -8): 'h_hoje h_naosei d_bolsao', ('noite', -8): 'a_noite e_so e_b2', ('caverna', -6): 'a_corte c_tunel d_tunel f_fundo r_maq e_onda', ('caverna', -9): 'e_poco r_ura', ('obra', -13): 'c_arranca', ('bastidor', -8): 'c_teto', ('servidor', -7): 'a_nome d_chega d_centri d_pessoa d_conta f_opin', ('servidor', -12): 'd_campos',
       ('laboratorio', -8): 'd_rotor d_giro d_pct d_part', ('saguao', -10): 'c_onu f_2015 c_vazio r_caixas', ('espaco', -5): 'b_raiox c_olho c_sat c_planta e_junho e_ventila e_dois e_ditos r_cima r_antes r_poeira r_tres h_fordow h_mapa h_chute f_pick2 f_foto', ('biblioteca', -4): 'c_carta c_2007 c_papeis c_ghadir e_cofre f_papel', ('rua', -11): 'c_arquivo d_pacifico f_povo h_lapid', ('mar', -10): 'h_navio', ('deserto', -7): 'e_gbu d_boca', ('museu', -9): 'r_insp h_nyt'}
LG = {n: k for k, v in LUG.items() for n in v.split()}; fora = [n for n in LG if n not in N]; assert not fora, fora
amb = []
for n, a, z, *_ in PL:
    lu, nv = LG.get(n, ('estudio', -3))
    if amb and amb[-1]['nome'] == lu and amb[-1]['nivel'] == nv and abs(amb[-1]['ate'] - a) < .05: amb[-1]['ate'] = round(z, 3)
    else: amb.append(dict(nome=lu, de=round(max(0, a), 3), ate=round(z, 3), nivel=nv))
amb.append(dict(nome='espaco', de=round(ABRE[0], 3), ate=round(ABRE[1], 3), nivel=0)); amb.sort(key=lambda a: a['de'])
# ---------------------------------------------------------------- trilha
tr = []
def T(clima, a, z, forca, fecho='segue', marcos=None, **k):
    if marcos is None:
        marcos = []
        for n, x, _z, *_ in PL:
            if a + 4 < x < z - 4 and (not marcos or x - marcos[-1] >= 7): marcos.append(x)
    if z - a > 1.2: tr.append(dict(clima=clima, de=round(a, 3), ate=round(z, 3), forca=forca, marcos=[round(m, 3) for m in marcos], fecho=fecho, **k))
def TT_(clima, de, ate, forca, fecho='seco', **k): T(clima, A(de) + .02, Z(ate) - .3, forca, fecho, **k)
abre_ = K('a_corte', 'abre'); bate_ = K('e_onda', 'bate'); b1_ = K('e_poco', 'b1')
# 1. gancho
T('misterio', .12, w(2, 'Agora') - .55, [.36, .56], 'seco'); T('suspense', abre_ + .05, Z('a_corte') - .3, [.56, .70], 'seco'); TT_('tensao', 'a_nome', 'a_noite', [.46, .68])
T('epico', ABRE[0], ABRE[1], .85, 'segue', marcos=(), assina=True)
# 2. promessa
T('tecnico', ABRE[1] + .1, Z('b_raiox') - .3, [.32, .52])
# 3. o segredo
T('misterio', A('c_anos') + .02, Z('c_onu') - .3, [.34, .52], 'nota'); TT_('suspense', 'c_olho', 'c_carta', [.38, .60]); TT_('tecnico', 'c_2007', 'c_sat', [.34, .52], 'nota'); TT_('suspense', 'c_tunel', 'c_arranca', [.38, .62])
T('curioso', A('c_teto') + .05, w(25, 'teto') - .55, [.32, .40], 'seco'); T('misterio', A('c_vazio') + .05, w(28, 'urânio') - .5, [.34, .54], 'nota')
TT_('suspense', 'c_arquivo', 'c_papeis', [.36, .52]); TT_('tensao', 'c_ghadir', 'c_ghadir', [.38, .58]); TT_('tecnico', 'c_planta', 'c_planta', [.34, .48], 'nota')
# 4. por dentro
TT_('misterio', 'd_boca', 'd_tunel', [.36, .54]); TT_('tecnico', 'd_bolsao', 'd_bolsao', [.36, .48]); TT_('suspense', 'd_chega', 'd_centri', [.40, .62]); TT_('tecnico', 'd_rotor', 'd_giro', [.34, .54]); TT_('suspense', 'd_pct', 'd_part', [.36, .60]); T('tensao', A('d_conta') + .05, t0(48) - .25, [.40, .60], 'seco'); T('suspense', t0(48) + .0, Z('d_conta') - .3, [.50, .66], 'nota'); TT_('misterio', 'd_material', 'd_pacifico', [.34, .46], 'nota'); TT_('suspense', 'd_caine', 'd_caine', [.36, .58])
# 5. o estopim
TT_('tensao', 'e_vira', 'e_arranha', [.48, .64]); TT_('misterio', 'e_cofre', 'e_cofre', [.36, .52]); TT_('suspense', 'e_ventila', 'e_ventila', [.46, .62]); TT_('tensao', 'e_b2', 'e_gbu', [.52, .70])
T('suspense', A('e_poco') + .05, b1_ - .5, [.42, .60], 'seco'); T('tensao', b1_ + 1.0, Z('e_dois') - .3, [.50, .70], 'seco'); T('misterio', bate_ + 1.5, Z('e_onda') - .3, [.44, .36], 'nota'); TT_('tecnico', 'e_ditos', 'e_ditos', [.34, .48], 'nota')
# 6. o que sobrou
TT_('misterio', 'r_insp', 'r_cima', [.34, .48]); TT_('tecnico', 'r_antes', 'r_poeira', [.34, .52], 'nota'); T('suspense', A('r_montes') + .05, w(77, 'ninguém') - .5, [.38, .56], 'seco'); TT_('misterio', 'r_tres', 'r_tres', [.38, .50]); TT_('suspense', 'r_maq', 'r_caixas', [.36, .54]); TT_('tensao', 'r_ura', 'r_ura', [.36, .58]); TT_('misterio', 'r_cam', 'r_cam', [.34, .48], 'nota')
# 7. hoje
TT_('tensao', 'h_hoje', 'h_mapa', [.44, .66]); TT_('tecnico', 'h_lapid', 'h_navio', [.34, .50], 'nota'); TT_('misterio', 'h_naosei', 'h_nyt', [.36, .54]); T('suspense', A('h_chute') + .05, w(96, 'também') - .45, [.36, .46], 'seco')
# 8. fecho
TT_('tensao', 'f_opin', 'f_papel', [.40, .64]); TT_('misterio', 'f_2015', 'f_2015', [.34, .46], 'nota'); TT_('suspense', 'f_fundo', 'f_pick2', [.38, .60]); T('misterio', A('f_foto') + .05, w(107, 'nunca') - .5, [.36, .52], 'seco')
T('misterio', A('f_fim') + .05, w(109, 'Fordow') - .5, [.36, .42], 'seco'); T('misterio', TOTAL - 4.9, TOTAL - .1, .7, 'segue', marcos=(), assina='fim')
tr.sort(key=lambda q: q['de'])
# ---------------------------------------------------------------- efeitos: os planos contam a hora de cada coisa que entra
EV = []; atual = ['', 0.]
def grava(nome, tipo, i_t=None, kw='t0', padrao=0.):
    orig = getattr(F, nome)
    def wrap(*a, **k):
        t = k.get(kw, a[i_t] if i_t is not None and len(a) > i_t else padrao)
        if isinstance(t, (int, float)) and 0 <= t < 60 and not (a and a[0] == 'ESTIMATIVA' and k.get('tam') == 40): EV.append((atual[1] + t, tipo, atual[0]))
        return orig(*a, **k)
    setattr(F, nome, wrap)
for nome, tipo, i_t in (('FI', 'ficha', 3), ('FO', 'folha', 3), ('CT', 'cita', 4), ('CB', 'carimbo', 3), ('TI', 'titulo', 3), ('Num', 'numero', 3), ('dia', 'dia', 5), ('LT', 'titulo', 3), ('DT', 'selo', 2), ('Rot', 'pino', 4), ('Cota', 'cota', 3), ('SO2', 'foto', 3)):
    if hasattr(F, nome): grava(nome, tipo, i_t)
grava('Pin', 'pino', 5, padrao=.3)
for n, a, z, f, *_ in PL:
    if F.TIPO.get(n) == 'toon': continue
    atual[:] = [n, a]; f(V.fb.Q(a, z))
    if LG.get(n, ('',))[0] == 'espaco' and F.TIPO.get(n) == 'real': EV.append((a + .75, 'mapa', n))
    elif F.TIPO.get(n) == 'real': EV.append((a + .12, 'corte', n))
EV.sort()
FAM = dict(selo=(('mouse', -5), ('botao', -6)), folha=(('papel', 5), ('pagina', 2)), foto=(('papel', 4), ('pagina', 1)), cita=(('pagina', 1), ('papel', 4)), carimbo=(('baque-mesa', -3), ('trava', -2), ('baque', -4)), ficha=(('botao', -2), ('tecla', -1), ('estalo-dedo', -2), ('mouse', -2)), titulo=(('baque', -6), ('baque-grao', -6), ('revela', -8), ('ar-fino', -4)),
           numero=(('tecla', 4), ('baque-grao', -3)), dia=(('pagina', 0), ('papel', -2)), pino=(('botao', -3),), cota=(('ar-fino', -2), ('mouse', -3)), mapa=(('ar-sobe', -4), ('ar-passa', -5)), corte=(('ar-fino', -3),))
ATRASO = dict(selo=.06, folha=.10, foto=.10, cita=.12, carimbo=.08, ficha=.12, titulo=.05, numero=.05, dia=.06, pino=.10, cota=.05, mapa=0., corte=0.)
PESO = dict(selo=1, carimbo=9, dia=7, folha=6, cita=6, numero=6, titulo=5, foto=6, ficha=4, mapa=4, cota=4, pino=2, corte=1)
LIVRES = {'botao', 'tecla', 'mouse', 'interruptor', 'faisca'}; DUR = {'papel': 1.2, 'pagina': 1.3, 'relogio': 3.4, 'cascalho': 1.4, 'estatica': 1.6}
ef = []; usados = {}; rod = {}
def E(nome, t, nivel=0, lado=0, **k):
    if nome in DUR: k.setdefault('dur', DUR[nome])
    ef.append(dict(nome=nome, t=round(t, 3), nivel=nivel, lado=lado, cena=False, **k)); usados.setdefault(nome, []).append(t)
# a mao, pelas marcas da maquete: a montanha que se abre, as bombas, a onda, o cano que cai, a luz que apaga
MAO = [('ar-metal', abre_ - .05, -1, 0), ('grave-cai', abre_ + 1.05, 1, 0), ('grave-cai', w(7, 'madrugada') - .1, -3, 0), ('ar-sobe', K('b_raiox', 'rx'), -2, 0), ('ar-passa', K('b_raiox', 'planta'), -3, .2), ('baque', K('b_raiox', 'estima') + .1, -5, 0),
       ('faisca', A('c_arranca') + .6, -7, -.3), ('faisca', A('c_arranca') + 3.1, -8, .3), ('faisca', A('c_arranca') + 7.4, -8, -.3), ('queda', A('c_arranca') + 1.05, -9, .2), ('queda', A('c_arranca') + 5.0, -10, -.2), ('ar-sobe', K('c_vazio', 'fantasma'), -3, 0),
       ('explosao-longe', K('d_bolsao', 'explode'), -6, -.3), ('ar-passa', K('d_bolsao', 'explode') + 1.2, -3, 0), ('ar-fino', K('d_campos', 'entra'), -2, .2), ('ar-sobe', A('d_rotor') + .1, -4, 0),
       ('explosao-longe', K('e_arranha', 'b1'), -7, -.3), ('explosao-longe', K('e_arranha', 'b2'), -8, .3), ('explosao-longe', K('e_arranha', 'b3'), -8, 0), ('ar-sobe', K('e_ventila', 'acende'), -2, 0),
       ('grave-cai', b1_, 2, 0), ('explosao-longe', b1_ + .02, -4, 0), *[('grave-cai', K('e_poco', f'b{i}') + .9, -4, 0) for i in (2, 4)], *[('baque', K('e_poco', f'b{i}') + .9, -4, 0) for i in (3, 5)], ('grave-cai', bate_, 3, 0), ('ar-rapido', bate_ + .15, -2, 0), ('vibracao', bate_ + .3, -8, 0),
       ('grave-cai', w(53, 'Junho') - .2, -4, 0), ('ar-passa', w(72, 'esta', 2) - .35, -2, 0), ('ar-passa', A('f_pick2') + .9, -3, 0), ('grave-cai', w(109, 'Fordow') - .25, 0, 0)]
ap = K('c_vazio', 'apaga'); fim_ = Z('c_vazio')
for i in range(4): MAO.append(('interruptor', ap + .5 + i * (fim_ - ap - 1.4) / 4, 3, 0))
for nome, t, nv, ld in MAO: E(nome, t, nv, ld)
def antes(b, palavra, n=1, f=.5): x = w(b, palavra, n); return (x - f, x - .06)
CALA = [(w(2, 'Agora') - .5, w(2, 'Agora') - .06), (abre_ - .30, abre_ - .06), antes(28, 'urânio', 1, .45), antes(25, 'teto', 1, .48), antes(55, 'Só'), (b1_ - .42, b1_ - .03), (bate_ - .55, bate_ - .03), antes(68, 'Então', 1, .28), antes(77, 'ninguém', 1, .45), antes(96, 'também', 1, .40), antes(107, 'nunca', 1, .45), antes(109, 'Fordow', 1, .45)]
ocupado = sorted(e['t'] for e in ef); cand = sorted(((t + ATRASO[tp], tp, n) for t, tp, n in EV), key=lambda x: (-PESO[x[1]], x[0])); aceitos = []
for t, tp, n in cand:
    if any(abs(t - u) < (.80 if PESO[tp] >= 6 else 2.4 if PESO[tp] >= 5 else 2.0 if PESO[tp] >= 3 else 3.0) for u in ocupado): continue
    if any(a - .1 <= t <= z + .1 for a, z in CALA): continue
    aceitos.append((t, tp, n)); ocupado.append(t)
for t, tp, n in sorted(aceitos):
    fam = FAM[tp]; i0 = rod.get(tp, 0); escolha = None
    for j in range(len(fam)):
        nome, nv = fam[(i0 + j) % len(fam)]
        if nome in LIVRES or sum(1 for u in usados.get(nome, ()) if t - 60 < u < t + 60) < 3: escolha = (nome, nv); rod[tp] = (i0 + j + 1) % len(fam) if tp in ('ficha', 'titulo') else i0; break
    if not escolha: continue
    lado = {'ficha': (-.3, 0, .3)}.get(tp, (0,)); k_ = len(usados.get(escolha[0], ())); E(escolha[0], t, escolha[1], lado[k_ % len(lado)], **({'var': 1 + k_ % 3} if escolha[0] == 'papel' else {}))
ef = sorted(ef, key=lambda e: e['t']); CALA = sorted((a, z) for a, z in CALA if z - a > .05)
sil = [dict(de=round(a, 3), ate=round(z, 3)) for a, z in CALA]; print('cala', sil)
json.dump(dict(video='usina-fordow', canal='dark', duracao=round(TOTAL, 3), semente=61, vozes=vz, ambientes=amb, trilha=tr, efeitos=ef, silencios=sil, fim=.7), open(f'{RP}/som/usina-fordow.json', 'w'), ensure_ascii=False, indent=1)
print(len(vz), 'falas', len(amb), 'lugares', len(tr), 'musicas', len(ef), 'efeitos (de', len(EV), 'entradas na tela)', len(sil), 'silencios')
print('buracos', [(round(a['ate'], 2), round(b['de'], 2)) for a, b in zip(amb, amb[1:]) if b['de'] - a['ate'] > .06])
print('musicas em cima uma da outra', [(x['clima'], round(x['ate'], 2), y['clima'], round(y['de'], 2)) for x, y in zip(tr, tr[1:]) if y['de'] < x['ate'] - .01])
print('sem musica (mais de 4 s)', [(round(x['ate'], 1), round(y['de'], 1)) for x, y in zip(tr, tr[1:]) if y['de'] - x['ate'] > 4])
por = {}
for e in ef: por.setdefault(e['nome'], []).append(e['t'])
print('efeitos por tipo', sorted(((len(v), k) for k, v in por.items()), reverse=True)); print('por minuto', [sum(1 for e in ef if 60 * i <= e['t'] < 60 * i + 60) for i in range(int(TOTAL // 60) + 1)]); print('palavras nao achadas', AVISO)
