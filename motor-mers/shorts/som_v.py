"""Mapa de som (VanHalen) dos Shorts do MERS: uso som_v.py fechadura|ceara. Tudo preso na palavra ou no corte."""
import sys, os, json, importlib
import numpy as np, soundfile as sf
n = sys.argv[1]; sys.argv = ['x', 'nada']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); V = importlib.import_module(n); S, p, t0, t1, TOT = V.S, V.p, V.t0, V.t1, V.TOT; S.confere()
RP = '/home/claude/canal-dark'; OUT = f'{RP}/saida/short-mers-{n}'; os.makedirs(OUT + '/vozes', exist_ok=True); D = f'/home/claude/work/mers/shorts/{n}'
A = {x[0]: x[1] for x in S.pl}; Z = {x[0]: x[2] for x in S.pl}; x, sr = sf.read(D + '/voz.wav', dtype='float32'); bl = S.L.bl; LADO = dict(tico=-.08, nara=.06); vozes = []
for q in sorted({b['voz'] for b in bl}):
    y = np.zeros_like(x)
    for b in bl:
        if b['voz'] == q: a, z = int(max(0, b['t0'] - .03) * sr), int((b['t1'] + .05) * sr); y[a:z] = x[a:z]
    sf.write(f'{OUT}/vozes/{q}.wav', y, sr, subtype='PCM_24')
for i, b in enumerate(bl): a, z = max(0, b['t0'] - .02), b['t1'] + .03; vozes.append(dict(quem=b['voz'], arquivo=f'{OUT}/vozes/{b["voz"]}.wav', em=round(a, 3), de=round(a, 3), ate=round(z, 3), jeito='narracao', lado=LADO.get(b['voz'], 0), cena=i))
amb, tr, ef, sil = [], [], [], []
def L(nome, a, z=None, nivel=0, **k): amb.append(dict(nome=nome, de=round(A[a] if isinstance(a, str) else a, 3), ate=round(Z[z or a] if isinstance(z or a, str) else z, 3), nivel=nivel, **k))
def T(clima, a, z, forca, marcos=(), fecho='segue', **k): tr.append(dict(clima=clima, de=round(a, 3), ate=round(z, 3), forca=forca, marcos=[round(m, 3) for m in marcos if a + .8 < m < z - .8], fecho=fecho, **k))
def E(nome, t, nivel=0, lado=0, **k): k.setdefault('cena', False); ef.append(dict(nome=nome, t=round(max(.0, t), 3), nivel=nivel, lado=lado, **k))
if n == 'fechadura':
    # O verbo de cada parte: assustar (o numero), explicar (a fechadura), aliviar (o camelo).
    mo = p(0, 'morrem'); pa = p(1, 'pandemia'); t3 = p(2, 'três'); ex = p(3, 'explicação')
    dp = p(4, 'dê'); ga = p(5, 'garganta'); pu = p(6, 'pulmão'); fu = p(7, 'fundo')
    re = p(8, 'resfriado'); na = p(9, 'nariz'); co = p(10, 'coriza')
    L('laboratorio', 'abre', None, 0); L('estudio', 'pandemia', None, -4); L('laboratorio', 'nome', None, -2)
    L('rua', 'china', None, -3); L('estudio', 'explica', 'tosse', -5); L('quarto', 'uti', None, -3)
    L('deserto', 'camelo', 'coriza', 0)
    T('tensao', .05, pa + .10, [.52, .78], [A['pandemia']], 'seco', semente=4)
    T('misterio', A['nome'] - .02, ex + .08, [.42, .62], [A['china'], A['explica']], 'seco', semente=2)
    T('tecnico', A['fechadura_'], fu + .10, [.38, .54], [A['nariz'], A['fundo_'], A['tosse']], 'seco', semente=6)
    T('tensao', A['uti'], A['camelo'] - .06, [.48, .70], [], 'seco', semente=3)
    T('curioso', A['camelo'], TOT - .08, [.40, .58], [A['coriza']], 'nota', semente=5)
    E('baque-grao', .06, -5); E('grave-cai', p(0, 'quatro') - .06, -6); E('baque', mo - .03, -5)
    E('tensao-catraca', A['pandemia'] + .12, -9); E('baque-grao', pa - .05, -5)
    E('revela', p(2, 'MERS') - .07, -5); E('ar-passa', A['china'] - .04, -5)
    for i_, h in enumerate((t3 - .03, t3 + .22, t3 + .44)): E('baque-mesa', h, -6, (-.12, 0, .12)[i_], var=i_)
    E('ar-sobe', A['explica'] + .10, -6); E('plop', p(3, 'passar') - .05, -5, -.15); E('revela', ex - .06, -5)
    E('chave-antiga', dp - .06, -3); E('trava', dp + .34, -4)
    E('ar-fino', A['nariz'] + .08, -7); E('erro', ga - .05, -6, .15)
    E('grave-cai', pu - .06, -7); E('baque', pu + .10, -6)
    E('ar-metal', A['tosse'] + .10, -8); E('baque', fu - .04, -5)
    E('coracao', A['uti'] + .12, 2); E('tensao-vidro', re - .05, -6)
    E('ar-areia', A['camelo'] - .02, -5); E('plop', na - .05, 3, .15)
    E('suspiro', co - .08, -6); E('baque-grao', co + .04, -5)
    sil += [dict(de=round(mo + .06, 3), ate=round(A['pandemia'] - .02, 3)),
            dict(de=round(A['explica'], 3), ate=round(A['explica'] + .55, 3))]
    fim = .55
else:
    br = p(0, 'Brasil'); mo = p(1, 'morcego'); ml = p(2, 'Molossus', 2); ge = p(3, 'genoma')
    hk = p(4, 'Hong'); su = p(5, 'Sul'); se = p(6, 'setenta'); vi = p(7, 'vírus')
    ca = p(8, 'caso'); bo = p(9, 'boa'); qu = p(10, 'quatrocentas'); pr = p(10, 'procurando')
    ol = p(11, 'olhando')
    L('laboratorio', 'abre', None, 0); L('mata', 'morcego', None, 1); L('estudio', 'bicho', None, -4)
    L('laboratorio', 'genoma_', None, -1); L('estudio', 'trio', None, -5); L('mata', 'primeiro', None, 0)
    L('estudio', 'numero', 'ninguem', -5); L('laboratorio', 'boa', None, -1); L('estudio', 'amostras_', 'fim', -4)
    T('misterio', .05, mo + .10, [.50, .72], [A['morcego']], 'seco', semente=3)
    T('curioso', A['bicho'], su + .08, [.40, .58], [A['genoma_'], A['trio'], A['primeiro']], 'seco', semente=7)
    T('tensao', A['numero'], vi + .10, [.48, .70], [A['calma']], 'seco', semente=2)
    T('emocao', A['ninguem'], TOT - .08, [.44, .64], [A['boa'], A['amostras_'], A['fim']], 'nota', semente=5)
    E('baque-grao', .06, -5); E('revela', p(0, 'MERS') - .06, -5); E('baque-mesa', br - .04, -5)
    E('asas', A['morcego'] + .06, -4, -.15); E('baque-mesa', mo - .05, -5)
    E('madeira-range', A['bicho'] + .10, -7); E('bambu', p(2, 'telhado') - .06, -6, .15)
    E('revela', ml - .06, -4)
    E('ventoinha', A['genoma_'] + .08, -9); E('botao', ge - .06, -4)
    E('plop', p(4, 'Unifesp') - .06, -5, -.18, var=0); E('plop', p(4, 'Lacen') - .05, -5, 0, var=1); E('plop', hk - .05, -5, .18, var=2)
    E('ar-sobe', A['primeiro'] + .10, -6); E('baque', su - .04, -5)
    E('tensao-catraca', se - .04, -8); E('baque-mesa', se + .36, -5)
    E('ar-rapido', A['calma'] + .06, -6); E('erro', vi - .05, -5, .12)
    E('revela', p(8, 'América') - .06, -5); E('baque', ca - .04, -5, -.12)
    E('ar-fino', A['boa'] + .06, -7); E('tada', bo - .05, -7)
    E('tecla', qu - .04, -4); E('ar-sobe', qu + .20, -8); E('baque-grao', pr - .04, -5)
    E('ar-metal', A['fim'] + .08, -9); E('baque', ol - .04, -4)
    sil += [dict(de=round(br + .06, 3), ate=round(A['morcego'] - .02, 3)),
            dict(de=round(bo + .10, 3), ate=round(A['amostras_'] - .02, 3))]
    fim = .60
ef.sort(key=lambda e: e['t']); m = dict(video=f'short-mers-{n}', canal='dark', duracao=round(TOT, 3), semente=5, vozes=vozes, ambientes=amb, trilha=tr, efeitos=ef, silencios=sil, fim=fim); json.dump(m, open(f'{RP}/som/short-mers-{n}.json', 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print(n, len(vozes), 'falas', len(amb), 'lugares', len(tr), 'trilhas', len(ef), 'efeitos', TOT, 'mais repetido:', Counter(e['nome'] for e in ef).most_common(4))
