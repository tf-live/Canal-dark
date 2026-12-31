"""Mapa de som (VanHalen) dos Shorts de EUA vs Cuba: uso som_c.py cheque|charutos. Tudo preso na palavra ou no corte."""
import sys, os, json, importlib
import numpy as np, soundfile as sf
n = sys.argv[1]; sys.argv = ['x', 'nada']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); V = importlib.import_module(n); S, p, t0, t1, TOT = V.S, V.p, V.t0, V.t1, V.TOT; S.confere()
RP = '/home/claude/canal-dark'; OUT = f'{RP}/saida/short-cuba-{n}'; os.makedirs(OUT + '/vozes', exist_ok=True); D = f'/home/claude/work/cuba/shorts/{n}'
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
if n == 'cheque':
    # O verbo de cada parte: estranhar (bombardeia e paga aluguel), explicar (o contrato e o valor), ironizar (o cheque parado), fechar (ninguem sai).
    # Tema serio: nenhum efeito na palavra "bombardeiam", nada de sirene nem explosao.
    na = p(3, 'não'); nm = p(7, 'não'); a8, b8, c8 = p(8, 'Um') - .1, p(8, 'O') - .1, p(8, 'E') - .1; n8 = p(8, 'não')
    L('noite', 'abre', None, -6); L('estudio', 'aluguel', None, -3); L('praia', 'base', None, -9); L('biblioteca', 'contrato', None, -4)
    L('estudio', 'hoje', 'nao', -3); L('praia', 'ilegal', None, -9); L('saguao', 'fidel', None, -9); L('estudio', 'c59', 'prazo', -3)
    L('praia', 'acaba', None, -9); L('estudio', 'fim', None, -3)
    T('misterio', .05, A['aluguel'] - .04, [.30, .46], [], 'seco', semente=4)
    T('curioso', A['aluguel'], na - .30, [.30, .48], [A['base'], A['contrato'], A['hoje']], 'seco', semente=6)
    T('suspense', A['ilegal'], A['gaveta'] - .05, [.26, .44], [A['fidel'], A['c59']], 'seco', semente=3)
    T('curioso', A['gaveta'], TOT - .08, [.30, .50], [A['nome'], A['prazo'], A['acaba'], A['fim']], 'nota', semente=5)
    E('ar-passa', .06, -4)
    E('papel', A['aluguel'] + .32, -1, dur=1.2); E('revela', p(0, 'aluguel') - .10, -4); E('tecla', p(0, 'todo') - .08, -1)
    E('ar-sobe', A['base'] + .04, -3); E('baque-grao', p(1, 'base') - .12, -3)
    E('pagina', A['contrato'] + .30, 0, dur=1.3); E('baque-mesa', p(1, 'dois') - .08, 0); E('tecla', p(1, 'por') - .08, -1)
    E('papel', A['hoje'] + .32, -1, dur=1.2, var=1); E('baque', p(2, 'Hoje') - .08, -3); E('tecla', p(2, 'quatro') - .04, -1, var=2); E('tecla', p(2, 'por') - .08, -1, var=1); E('baque-grao', p(2, 'Não'), -3, var=1)
    E('trava', na - .02, -1)
    E('ar-passa', A['ilegal'] + .04, -4, var=1); E('baque-grao', p(3, 'ocupação') - .10, -3, var=2)
    E('camera', A['fidel'] + .12, -1)
    E('papel', A['c59'] + .32, -1, dur=1.2, var=2); E('baque', A['c59'] + .08, -3, var=1); E('baque-mesa', p(4, 'descontado') - .02, 0, var=1)
    E('tecla', p(4, 'mil') - .23, -1, var=2); E('plop', p(4, 'confusão') - .08, -3)
    E('madeira-range', A['gaveta'] + .04, 7, dur=1.0); E('pagina', A['gaveta'] + .75, 0, dur=1.3, var=1); E('pagina', A['gaveta'] + 1.40, 0, dur=1.3, var=2); E('tecla', p(5, 'gaveta') - .13, -1)
    E('papel', A['nome'] + .32, -1, dur=1.2, var=3); E('revela', p(6, 'nome') - .18, -4, var=1); E('tecla', p(6, 'tesoureiro') - .10, -1, var=1); E('trava', p(6, 'deixou') - .02, -1, var=1)
    E('baque-mesa', nm - .02, 0, var=2)
    E('ar-sobe', A['acaba'] + .04, -3, var=1); E('baque-grao', A['acaba'] + .10, -3, var=3); E('tecla', p(7, 'os') - .10, -1, var=2); E('tecla', p(7, 'ou') - .08, -1)
    E('pagina', a8 + .24, 0, dur=1.3, var=3); E('tecla', a8 + .04, -1, var=1); E('tecla', b8, -1, var=2); E('trava', n8 - .02, -1, var=2); E('baque', c8 + .02, -2, var=2)
    sil += [dict(de=round(na - .46, 3), ate=round(na - .16, 3)), dict(de=round(c8 - .40, 3), ate=round(c8 - .02, 3))]
    fim = .60
else:
    # O verbo de cada parte: estranhar (compra e proibe), contar (o pedido e as lojas), apertar (a gaveta e a assinatura), ironizar (o estoque antes da lei).
    pr = p(0, 'proibiu'); mi = p(3, 'mil') + .04; em = p(5, 'embargo') - .24; ass = p(5, 'assina') - .05; co = p(8, 'continua') - .16; a9, b9 = p(9, 'Primeiro') - .1, p(9, 'Depois') - .1
    L('biblioteca', 'abre', None, -4); L('estudio', 'proibiu', 'fev', -3); L('biblioteca', 'assessor', None, -4); L('estudio', 'pedido', None, -3)
    L('rua', 'lojas', None, -9); L('estudio', 'volta', None, -3); L('biblioteca', 'ouve', None, -4); L('estudio', 'gaveta', 'decreto', -3)
    L('praia', 'nenhum', None, -9); L('estudio', 'nem', None, -3); L('biblioteca', 'contou', None, -4); L('estudio', 'anos', 'fim', -3)
    T('curioso', .05, pr - .30, [.30, .48], [], 'seco', semente=7)
    T('epoca', A['fev'], A['ouve'] - .05, [.28, .46], [A['assessor'], A['pedido'], A['lojas'], A['volta']], 'seco', semente=2)
    T('suspense', A['ouve'], A['nenhum'] - .05, [.26, .46], [A['gaveta'], A['decreto']], 'seco', semente=5)
    T('curioso', A['nenhum'], TOT - .08, [.30, .50], [A['contou'], A['anos'], A['fim']], 'nota', semente=3)
    E('camera', .10, -1); E('baque', p(0, 'mil') - .08, -3); E('baque-grao', p(0, 'cubanos') - .08, -3)
    E('ar-passa', A['proibiu'] + .04, -4); E('bambu', A['proibiu'] + .12, 0); E('trava', pr - .02, -1)
    E('baque-mesa', p(1, 'Fevereiro') - .08, 0); E('baque-grao', p(1, 'mil') - .10, -3, var=1)
    E('ar-sobe', A['assessor'] + .04, -3); E('tecla', p(1, 'assessor') - .13, -1); E('revela', p(1, 'pedido') - .08, -4)
    E('baque-mesa', p(2, 'mil') - .13, 0, var=1); E('bambu', p(2, 'mil') + .10, 0, var=1); E('tecla', p(2, 'Pra') - .08, -1, var=1)
    E('ar-passa', A['lojas'] + .04, -4, var=1); E('baque-grao', p(3, 'Washington') - .18, -3, var=2)
    E('bambu', A['volta'] + .05, 0, var=2); E('tensao-catraca', A['volta'] + .12, -5, dur=round(mi - A['volta'] - .12, 2)); E('baque', mi, -3, var=1)
    E('madeira-range', A['gaveta'] + .04, 7, dur=1.0); E('papel', p(4, 'tira') - .06, -1, dur=1.2)
    E('pagina', em + .05, 0, dur=1.3); E('caneta-risco', ass, 2); E('trava', ass + 1.08, -1, var=1)
    E('ar-sobe', A['nenhum'] + .04, -3, var=1); E('baque', p(6, 'nenhum') - .08, -3, var=2); E('baque-grao', p(6, 'cubano') - .08, -3, var=3); E('tecla', p(6, 'entrava') - .10, -1, var=2)
    E('trava', p(6, 'charuto') - .04, -1, var=2)
    E('camera', A['contou'] + .12, -1, var=1); E('tecla', A['contou'] + .14, -1)
    E('tensao-catraca', p(8, 'Sessenta') - .1, -5, var=1); E('baque-mesa', co + .14, 0, var=2)
    E('baque', a9 + .02, -3, var=3); E('pagina', b9 + .16, 0, dur=1.3, var=1); E('baque-mesa', b9 + .02, 0, var=3)
    sil += [dict(de=round(pr - .46, 3), ate=round(pr - .16, 3)), dict(de=round(b9 - .40, 3), ate=round(b9 - .02, 3))]
    fim = .60
ef.sort(key=lambda e: e['t']); m = dict(video=f'short-cuba-{n}', canal='dark', duracao=round(TOT, 3), semente=5, vozes=vozes, ambientes=amb, trilha=tr, efeitos=ef, silencios=sil, fim=fim); json.dump(m, open(f'{RP}/som/short-cuba-{n}.json', 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print(n, len(vozes), 'falas', len(amb), 'lugares', len(tr), 'trilhas', len(ef), 'efeitos', TOT, 'mais repetido:', Counter(e['nome'] for e in ef).most_common(4))
