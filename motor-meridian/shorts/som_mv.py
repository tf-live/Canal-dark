"""Mapa de som (VanHalen) dos Shorts do Projeto Meridian: uso som_mv.py oito|brasil. Tudo preso na palavra ou no corte.
Voz seca e na frente; carimbo mais baixo que a palavra; meio segundo de ar antes da virada e do fecho."""
import sys, os, json, importlib
import numpy as np, soundfile as sf
n = sys.argv[1]; sys.argv = ['x', 'nada']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); V = importlib.import_module(n); S, p, t0, t1, TOT = V.S, V.p, V.t0, V.t1, V.TOT; S.confere()
RP = '/home/claude/canal-dark'; OUT = f'{RP}/saida/short-meridian-{n}'; os.makedirs(OUT + '/vozes', exist_ok=True); D = f'/home/claude/work/meridian/shorts/{n}'
A = {x[0]: x[1] for x in S.pl}; Z = {x[0]: x[2] for x in S.pl}; x, sr = sf.read(D + '/voz.wav', dtype='float32'); bl = S.L.bl; vozes = []
for q in sorted({b['voz'] for b in bl}):
    y = np.zeros_like(x)
    for b in bl:
        if b['voz'] == q: a, z = int(max(0, b['t0'] - .03) * sr), int((b['t1'] + .05) * sr); y[a:z] = x[a:z]
    sf.write(f'{OUT}/vozes/{q}.wav', y, sr, subtype='PCM_24')
for i, b in enumerate(bl): a, z = max(0, b['t0'] - .02), b['t1'] + .03; vozes.append(dict(quem=b['voz'], arquivo=f'{OUT}/vozes/{b["voz"]}.wav', em=round(a, 3), de=round(a, 3), ate=round(z, 3), jeito='narracao', lado=0, cena=i))
amb, tr, ef, sil = [], [], [], []
def L(nome, a, z=None, nivel=0, **k): amb.append(dict(nome=nome, de=round(A[a] if isinstance(a, str) else a, 3), ate=round(Z[z or a] if isinstance(z or a, str) else z, 3), nivel=nivel, **k))
def T(clima, a, z, forca, marcos=(), fecho='segue', **k): tr.append(dict(clima=clima, de=round(a, 3), ate=round(z, 3), forca=forca, marcos=[round(m, 3) for m in marcos if a + .8 < m < z - .8], fecho=fecho, **k))
def E(nome, t, nivel=0, lado=0, **k): k.setdefault('cena', False); ef.append(dict(nome=nome, t=round(max(.0, t), 3), nivel=nivel, lado=lado, **k))
if n == 'oito':
    # O verbo de cada parte: estranhar (o acordo sem concorrencia), contar (as duas datas), frear (nenhum registro liga), fechar (oito dias).
    # Tema serio: nada de sirene nem de explosao; o carimbo bate mais baixo que a palavra.
    do = p(0, 'dois') - .10; s1, s2 = p(1, 'Sem') - .05, p(1, 'sem', 2) - .05; o3 = p(3, 'Oito') - .08; pe = p(3, 'pé') - .30; g = p(4, 'guerra') - .12
    at = p(6, 'atenção') - .10; nr = p(6, 'não') - .06; v8 = p(8, 'vinte') - .10; en = p(8, 'encerrado') - .12; nz = p(9, 'não') - .05; o10 = p(10, 'Oito') - .08; n10 = p(10, 'nenhum') - .10
    L('noite', 'abre', None, -6); L('estudio', 'acordo', 'depois', -3); L('plateia', 'depe', None, -10); L('estudio', 'estudo', None, -3); L('noite', 'meridian', None, -7)
    L('estudio', 'dezembro', 'atencao', -3); L('saguao', 'diz', None, -9); L('estudio', 'vinte', None, -3); L('noite', 'spacex', None, -6); L('estudio', 'fim', None, -3)
    T('misterio', .05, A['dia22'] - .05, [.30, .46], [A['acordo'], A['sem']], 'seco', semente=4)
    T('curioso', A['dia22'], A['estudo'] - .05, [.28, .46], [A['depois'], A['depe']], 'seco', semente=6)
    T('tecnico', A['estudo'], A['dezembro'] - .05, [.28, .48], [A['meridian']], 'seco', semente=3)
    T('suspense', A['dezembro'], A['diz'] - .30, [.24, .42], [A['atencao']], 'seco', semente=5)
    T('curioso', A['diz'], o10 - .50, [.26, .44], [A['vinte'], A['spacex']], 'seco', semente=2)
    T('misterio', A['fim'] + .55, TOT - .08, [.30, .48], [], 'nota', semente=7)
    E('ar-passa', .06, -4); E('camera', p(0, 'Spêice') - .12, -3)
    E('papel', A['acordo'] + .06, -1, dur=1.2); E('tecla', p(0, 'pode') - .10, -1); E('tensao-catraca', do, -6, dur=.9); E('baque', do + .9, -3)
    E('trava', s1, -3); E('trava', s2, -3, var=1)
    E('pagina', A['dia22'] + .08, 0, dur=1.3); E('tecla', p(2, 'vinte') + .40, -1, var=1)
    E('tecla', o3, -1, var=2); E('pagina', p(3, 'depois') - .02, 0, dur=1.3, var=1)
    E('ar-sobe', A['depe'] + .04, -4); E('cadeira', pe, -2); E('revela', pe + .42, -4)
    E('tecla', p(4, 'líderes') - .12, -1, var=2); E('baque', g, -3, var=1); E('plop', g + .10, -4); E('plop', g + .25, -4, var=1); E('plop', g + .40, -4, var=2)
    E('baque-mesa', p(4, 'Projeto') - .10, -1); E('grave-cai', p(4, 'Merídian') - .08, -5)
    E('baque-mesa', p(5, 'veio') - .10, -1, var=1); E('pagina', p(5, 'fim') - .10, 0, dur=1.3, var=2)
    E('aviso', at, -6); E('baque-mesa', nr, -2, var=2); E('tecla', p(6, 'ligando') - .10, -1)
    E('ar-sobe', A['diz'] + .04, -4, var=1); E('papel', A['diz'] + .12, -1, dur=1.2, var=1); E('tecla', p(7, 'vários') - .12, -1, var=1); E('tecla', p(7, 'foram') - .06, -1, var=2)
    E('baque-mesa', en, -2, var=3); E('tecla', p(8, 'depois') - .10, -1); E('baque-grao', v8, -3, var=1); E('ar-fino', p(8, 'depois') + .05, -5); E('plop', v8 + .35, -4, var=3)
    E('ar-passa', A['spacex'] + .04, -4, var=2); E('trava', nz, -3, var=2)
    E('baque', o10, -2, var=2); E('tecla', n10, -1, var=1)
    sil += [dict(de=round(at - .44, 3), ate=round(at - .14, 3)), dict(de=round(o10 - .42, 3), ate=round(o10 - .04, 3))]
    fim = .60
else:
    # O verbo de cada parte: situar (Musk e a guerra do futuro), espantar (o Brasil duas vezes), mostrar (o ceu e o chao), pesar (cada um avalia).
    g = p(0, 'guerra') - .12; du = p(0, 'duas') - .10; ce = p(1, 'céu') - .25; um = p(1, 'um') - .10; sg = p(2, 'segundo') - .12; mi = p(3, 'Minaçu') - .25
    im = p(4, 'ímã') - .10; mo, ro, eq = p(4, 'motor') - .10, p(4, 'robô') - .10, p(4, 'equipamento') - .10; pa = p(5, 'passou') - .12; qz = p(6, 'quinze') - .10; st = p(6, 'setecentos') - .10
    c7 = p(7, 'céu') - .20; h7 = p(7, 'chão') - .20; pz = p(7, 'O') - .10
    L('noite', 'abre', None, -6); L('estudio', 'guerra', None, -3); L('espaco', 'duas', 'milhao', -8); L('estudio', 'segundo', None, -3); L('espaco', 'goias', None, -8); L('cerrado', 'unica', None, -9)
    L('estudio', 'ima', 'quinze', -3); L('saguao', 'pent750', None, -9); L('espaco', 'fim', None, -8)
    T('misterio', .05, A['duas'] - .05, [.30, .46], [A['guerra']], 'seco', semente=5)
    T('espaco', A['duas'], A['segundo'] - .05, [.28, .46], [A['ceu'], A['milhao']], 'seco', semente=3)
    T('curioso', A['segundo'], A['dono'] - .05, [.28, .46], [A['goias'], A['unica'], A['ima']], 'seco', semente=6)
    T('suspense', A['dono'], c7 - .50, [.24, .44], [A['quinze'], A['pent750']], 'seco', semente=4)
    T('espaco', A['fim'] + .40, TOT - .08, [.28, .46], [], 'nota', semente=2)
    E('ar-passa', .06, -4); E('camera', p(0, 'Elon') - .12, -3)
    E('tecla', A['guerra'] + .06, -1); E('baque', g, -3); E('plop', g + .10, -4); E('plop', g + .25, -4, var=1); E('plop', g + .40, -4, var=2)
    E('ar-sobe', A['duas'] + .04, -3); E('baque-grao', p(0, 'Brasil') - .10, -3); E('baque-mesa', du, -1)
    E('ar-fino', ce, -4); E('tecla', p(1, 'primeira') - .10, -1, var=1); E('revela', p(1, 'Starlink') - .12, -5)
    E('tecla', p(1, 'passou') - .10, -1, var=2); E('baque', um, -3, var=1); E('tecla', p(1, 'assinantes') - .10, -1)
    E('ar-passa', A['segundo'] + .04, -4, var=1); E('bambu', A['segundo'] + .15, -1); E('bambu', sg, -1, var=1); E('baque-grao', sg + .30, -3, var=1)
    E('ar-sobe', A['goias'] + .04, -3, var=1); E('tecla', p(3, 'segunda') - .10, -1, var=1); E('baque-mesa', p(3, 'não') - .10, -2, var=1); E('baque', p(3, 'mina') - .10, -3, var=2); E('bambu', mi, -2, var=2)
    E('ar-fino', A['unica'] + .06, -4, var=2); E('baque-grao', p(3, 'única') - .10, -3, var=2); E('revela', p(3, 'terras') - .12, -5, var=1)
    E('ar-passa', A['ima'] + .04, -4, var=2); E('tecla', p(4, 'Terra') - .10, -1, var=2); E('conectou', im, -4); E('botao', mo, -4); E('botao', ro, -4, var=1); E('botao', eq, -4, var=2)
    E('pagina', A['dono'] + .08, 0, dur=1.3); E('papel', pa, -1, dur=1.2); E('tecla', p(5, 'empresa') - .05, -1, var=2)
    E('tecla', A['quinze'] + .06, -1); E('baque-mesa', p(6, 'comprador') - .10, -1, var=2); E('tensao-catraca', qz, -6, dur=.6); E('baque', qz + .6, -3, var=3)
    E('ar-sobe', A['pent750'] + .04, -4, var=2); E('baque-grao', p(6, 'Pentágono') - .10, -3, var=3); E('tecla', p(6, 'prometeu') - .10, -1, var=1); E('tensao-catraca', st, -6, dur=.9, var=1); E('baque-mesa', st + .9, -1, var=3)
    E('ar-fino', c7, -4, var=1); E('tecla', c7 + .10, -1, var=2); E('plop', h7, -3, var=3); E('tecla', h7 + .10, -1)
    sil += [dict(de=round(du - .40, 3), ate=round(du - .12, 3)), dict(de=round(c7 - .40, 3), ate=round(c7 - .04, 3))]
    fim = .60
ef.sort(key=lambda e: e['t']); m = dict(video=f'short-meridian-{n}', canal='dark', duracao=round(TOT, 3), semente=5, vozes=vozes, ambientes=amb, trilha=tr, efeitos=ef, silencios=sil, fim=fim); json.dump(m, open(f'{RP}/som/short-meridian-{n}.json', 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print(n, len(vozes), 'falas', len(amb), 'lugares', len(tr), 'trilhas', len(ef), 'efeitos', TOT, 'mais repetido:', Counter(e['nome'] for e in ef).most_common(5))
