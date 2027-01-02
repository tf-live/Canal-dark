"""Mapa de som (VanHalen) do Short de Fordow: uso som_s.py montanha. Voz seca e na frente; cada efeito nasce na hora em que a peca entra na tela.
Tema serio: nenhuma sirene, nenhum tiro; na explosao, so um grave seco no quadro em que ela acontece."""
import sys, os, json, importlib
import numpy as np, soundfile as sf
n = sys.argv[1]; sys.argv = ['x', 'nada']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); V = importlib.import_module(n); S, p, t0, t1, TOT = V.S, V.p, V.t0, V.t1, V.TOT; S.confere()
RP = '/home/claude/canal-dark'; OUT = f'{RP}/saida/short-fordow-{n}'; os.makedirs(OUT + '/vozes', exist_ok=True); D = f'{V.SH}/{n}'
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
LUG = ('deserto', -6); AR = dict(dentro=('espaco', -6), maquinas=('servidor', -8), rocha=('deserto', -8), bombas=('noite', -8), pocos=('espaco', -6), buraco=('caverna', -8), inspetor=('museu', -8), denovo=('noite', -7), sobrou=('espaco', -6), fim=('caverna', -6))
amb = []
for nm, a, z, *_ in S.pl:
    lu, nv = AR.get(nm, LUG)
    if amb and (amb[-1]['nome'], amb[-1]['nivel']) == (lu, nv): amb[-1]['ate'] = round(z, 3)
    else: amb.append(dict(nome=lu, de=round(a, 3), ate=round(z, 3), nivel=nv))
tr = []
def T(clima, a, z, forca, fecho='seco', **k): a = A[a] if isinstance(a, str) else a; z = A[z] - .05 if isinstance(z, str) else z; tr.append(dict(clima=clima, de=round(max(.05, a), 3), ate=round(z, 3), forca=forca, marcos=[round(m, 3) for m in A.values() if a + 1.2 < m < z - 1.2], fecho=fecho, **k))
K = lambda pl, marca: A[pl] + V.C3[dict(buraco='poco', dentro='raiox', rocha='corte', pocos='ventila')[pl]][marca]
b1 = K('buraco', 'b1')
T('misterio', 0, 'dentro', [.42, .58], semente=3); T('suspense', 'dentro', 'rocha', [.44, .62], semente=5); T('tecnico', 'rocha', 'bombas', [.38, .52], semente=4); T('tensao', 'bombas', A['buraco'] + .05, [.46, .66], semente=2); T('suspense', 'buraco', b1 - .45, [.42, .56], semente=6); T('tensao', b1 + .9, 'inspetor', [.48, .64], semente=8); T('misterio', 'inspetor', 'denovo', [.36, .48], semente=9); T('tensao', 'denovo', A['sobrou'] - .40, [.42, .62], semente=10); T('misterio', A['sobrou'] + .05, TOT - .08, [.42, .58], 'nota', semente=7)
calas = [b1 - .02, A['sobrou'] - .02]
graves = [(.05, -3, 'grave-cai'), (K('rocha', 'abre') + .55, -2, 'ar-metal'), (b1, 1, 'grave-cai'), (K('buraco', 'b2') + .75, -3, 'baque'), (K('buraco', 'b4') + .75, -3, 'explosao-longe'), (p(7, 'atacaram') - .1, -2, 'grave-cai')]
FAM = dict(texto=(('baque', -5), ('baque-grao', -5), ('tecla', -2)), faixa=(('mouse', -3), ('ar-fino', -4), ('botao', -3)), carimbo=(('baque-mesa', -2), ('trava', -2)), numero=(('tecla', -1), ('baque-grao', -4)), ficha=(('botao', -3), ('papel', -3)), folhinha=(('pagina', 0),), pino=(('botao', -4),), corte=(('ar-fino', -4), ('ar-sobe', -5)))
PESO = dict(carimbo=9, folhinha=8, numero=7, texto=6, ficha=5, faixa=3, pino=3, corte=1); ef, rod, oc = [], {}, []
for t, nv, nome_ in graves: ef.append(dict(nome=nome_, t=round(t, 3), nivel=nv, lado=0, cena=False)); oc.append(t)
for t, tp in sorted(EV, key=lambda e: (-PESO[e[1]], e[0])):
    t += .05
    if any(abs(t - u) < .75 for u in oc) or any(c - .42 < t < c for c in calas): continue
    oc.append(t); i = rod.get(tp, 0); rod[tp] = i + 1; nome, nv = FAM[tp][i % len(FAM[tp])]; k = dict(dur=1.2) if nome in ('papel', 'pagina') else {}
    ef.append(dict(nome=nome, t=round(t, 3), nivel=nv, lado=(0, -.2, .2)[i % 3], cena=False, var=i % 3, **k))
ef.sort(key=lambda e: e['t']);
ef = [e for e in ef if not (e['nome'] == 'tecla' and A['fim'] - .2 < e['t'])]   # no fim, a trilha cobre a tecla: melhor nao tocar
TROCA = {'ar-fino': ('ar-sobe', -5), 'baque': ('baque-mesa', -6), 'baque-grao': ('baque-mesa', -6)}; CT_ = {}
for e in ef:   # regra da casa: o mesmo efeito toca ate 4 vezes por minuto
    CT_[e['nome']] = CT_.get(e['nome'], 0) + 1
    if CT_[e['nome']] > 4 and e['nome'] in TROCA: CT_[e['nome']] -= 1; e['nome'], e['nivel'] = TROCA[e['nome']]; CT_[e['nome']] = CT_.get(e['nome'], 0) + 1
sil = [dict(de=round(c - .38, 3), ate=round(c, 3)) for c in calas]
json.dump(dict(video=f'short-fordow-{n}', canal='dark', duracao=round(TOT, 3), semente=5, vozes=vozes, ambientes=amb, trilha=tr, efeitos=ef, silencios=sil, fim=.6), open(f'{RP}/som/short-fordow-{n}.json', 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print(n, len(vozes), 'falas', len(amb), 'lugares', len(tr), 'trilhas', len(ef), 'efeitos', TOT, Counter(e['nome'] for e in ef).most_common(6))
