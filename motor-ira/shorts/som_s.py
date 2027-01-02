"""Mapa de som (VanHalen) dos Shorts de EUA vs IRA: uso som_s.py bomba|datas|bolso. Voz seca e na frente; cada efeito nasce na hora em que a peca entra na tela.
Tema serio: nenhuma sirene, nenhum tiro; na explosao, so um grave seco no quadro em que ela acontece."""
import sys, os, json, importlib
import numpy as np, soundfile as sf
n = sys.argv[1]; sys.argv = ['x', 'nada']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); V = importlib.import_module(n); S, p, t0, t1, TOT = V.S, V.p, V.t0, V.t1, V.TOT; S.confere()
RP = '/home/claude/canal-dark'; OUT = f'{RP}/saida/short-ira-{n}'; os.makedirs(OUT + '/vozes', exist_ok=True); D = f'{V.SH}/{n}'
A = {x[0]: x[1] for x in S.pl}; Z = {x[0]: x[2] for x in S.pl}; x, sr = sf.read(D + '/voz.wav', dtype='float32'); bl = S.L.bl; vozes = []
sf.write(f'{OUT}/vozes/narrador.wav', x, sr, subtype='PCM_24')
for i, b in enumerate(bl): a, z = max(0, b['t0'] - .02), b['t1'] + .03; vozes.append(dict(quem='narrador', arquivo=f'{OUT}/vozes/narrador.wav', em=round(a, 3), de=round(a, 3), ate=round(z, 3), jeito='narracao', lado=0, cena=i))
EV = []; base = [0.]
def grava(nome, tipo, i):
    o = getattr(V, nome)
    def f(*a, **k):
        t = k.get('t0', a[i] if len(a) > i else None)
        if isinstance(t, (int, float)) and 0 <= t < 60: EV.append((base[0] + t, tipo))
        return o(*a, **k)
    setattr(V, nome, f)
for nome, tipo, i in (('TV', 'texto', 2), ('LV', 'faixa', 2), ('CV', 'carimbo', 2), ('Num', 'numero', 3), ('FI', 'ficha', 3), ('DIA', 'folhinha', 5), ('PinoMapa', 'pino', 3)):
    if hasattr(V, nome): grava(nome, tipo, i)
for nm, a, z, f, _ in S.pl: base[0] = a; f(V.QS(S.L, a, z)); EV.append((a + .04, 'corte'))
LUG = dict(bomba=('noite', -8), datas=('estudio', -3), bolso=('estudio', -3))[n]; AR = dict(bomba=dict(hiro=('estudio', -3), peso=('estudio', -3), fura=('estudio', -3), assusta=('estudio', -3)), datas=dict(espelho=('mar', -9), moss=('rua', -12), golpe=('rua', -12), embaixada=('rua', -12)), bolso=dict(abre=('mar', -9), ormuz=('mar', -11), trava=('mar', -11), frete=('rua', -11), novo=('noite', -8)))[n]
amb = []
for nm, a, z, *_ in S.pl:
    lu, nv = AR.get(nm, LUG)
    if amb and (amb[-1]['nome'], amb[-1]['nivel']) == (lu, nv): amb[-1]['ate'] = round(z, 3)
    else: amb.append(dict(nome=lu, de=round(a, 3), ate=round(z, 3), nivel=nv))
tr = []
def T(clima, a, z, forca, fecho='seco', **k): a = A[a] if isinstance(a, str) else a; z = A[z] - .05 if isinstance(z, str) else z; tr.append(dict(clima=clima, de=round(max(.05, a), 3), ate=round(z, 3), forca=forca, marcos=[round(m, 3) for m in A.values() if a + 1.2 < m < z - 1.2], fecho=fecho, **k))
if n == 'bomba': T('tensao', 0, 'peso', [.44, .62], semente=3); T('tecnico', 'peso', 'atomica', [.34, .52], semente=4); T('suspense', 'atomica', 'assusta', [.40, .60], semente=5); T('misterio', 'assusta', 'alvo', [.34, .50], semente=2); T('tensao', 'alvo', A['fim'] - .35, [.38, .54], semente=6); T('misterio', A['fim'] + .2, TOT - .08, [.46, .60], 'nota', semente=7); calas = [p(3, 'Não') - .06, A['fim'] - .02]; graves = [(.05, -1), (A['ar'] + (12.8 - 12.35) / .85, 0), (A['fim'] + .03, 0)]
if n == 'datas': T('misterio', 0, 'trump', [.38, .56], semente=3); T('suspense', 'trump', 'antes', [.34, .54], semente=4); T('epoca', 'antes', 'golpe', [.34, .50], semente=5); T('tensao', 'golpe', 'conta', [.38, .58], semente=2); T('misterio', 'conta', A['fim'] - .35, [.36, .54], semente=6); T('misterio', A['fim'] + .1, TOT - .08, [.44, .56], 'nota', semente=7); calas = [p(4, 'Não') - .06, A['fim'] - .02]; graves = [(A['espelho'] + .1, -6)]
if n == 'bolso': T('tensao', 0, 'ormuz', [.42, .58], semente=3); T('tecnico', 'ormuz', 'diesel', [.34, .54], semente=4); T('suspense', 'diesel', 'petro', [.36, .54], semente=5); T('curioso', 'petro', 'novo', [.34, .48], semente=2); T('tensao', 'novo', A['fim'] - .30, [.40, .58], semente=6); T('misterio', A['fim'] + .05, TOT - .08, [.46, .56], 'nota', semente=7); calas = [A['novo'] - .02, A['fim'] - .02]; graves = [(.08, -5), (A['novo'] + .03, 0)]
FAM = dict(texto=(('baque', -5), ('baque-grao', -5), ('tecla', -2)), faixa=(('papel', -4), ('mouse', -4)), carimbo=(('baque-mesa', -2), ('trava', -2)), numero=(('tecla', -1), ('baque-grao', -4)), ficha=(('botao', -3), ('papel', -3)), folhinha=(('pagina', 0),), pino=(('botao', -4),), corte=(('ar-fino', -4), ('ar-sobe', -5)))
PESO = dict(carimbo=9, folhinha=8, numero=7, texto=6, ficha=5, faixa=3, pino=3, corte=1); ef, rod, oc = [], {}, []
for t, nv in graves: ef.append(dict(nome='grave-cai', t=round(t, 3), nivel=nv, lado=0, cena=False)); oc.append(t)
for t, tp in sorted(EV, key=lambda e: (-PESO[e[1]], e[0])):
    t += .05
    if any(abs(t - u) < .75 for u in oc) or any(c - .42 < t < c for c in calas): continue
    oc.append(t); i = rod.get(tp, 0); rod[tp] = i + 1; nome, nv = FAM[tp][i % len(FAM[tp])]; k = dict(dur=1.2) if nome in ('papel', 'pagina') else {}
    ef.append(dict(nome=nome, t=round(t, 3), nivel=nv, lado=(0, -.2, .2)[i % 3], cena=False, var=i % 3, **k))
ef.sort(key=lambda e: e['t']); sil = [dict(de=round(c - .38, 3), ate=round(c, 3)) for c in calas]
json.dump(dict(video=f'short-ira-{n}', canal='dark', duracao=round(TOT, 3), semente=5, vozes=vozes, ambientes=amb, trilha=tr, efeitos=ef, silencios=sil, fim=.6), open(f'{RP}/som/short-ira-{n}.json', 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print(n, len(vozes), 'falas', len(amb), 'lugares', len(tr), 'trilhas', len(ef), 'efeitos', TOT, Counter(e['nome'] for e in ef).most_common(6))
