"""Mapa de som (VanHalen) dos Shorts do El Nino: uso som_v.py menino|vinte. Tudo preso na palavra ou no corte."""
import sys, os, json, importlib
import numpy as np, soundfile as sf
n = sys.argv[1]; sys.argv = ['x', 'nada']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); V = importlib.import_module(n); S, p, t0, t1, TOT = V.S, V.p, V.t0, V.t1, V.TOT; S.confere()
RP = '/home/claude/canal-dark'; OUT = f'{RP}/saida/short-nino-{n}'; os.makedirs(OUT + '/vozes', exist_ok=True); D = f'/home/claude/work/nino/shorts/{n}'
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
if n == 'menino':
    f = p(3, 'falhava'); so = p(2, 'sumia'); li = p(4, 'ligou'); na = p(8, 'nao'); mo = p(7, 'moderna'); nt = p(7, 'Natal')
    L('mar', 'abre', None, 1); L('igreja', 'jesus', None, 0); L('praia', 'porto', 'costa', 0); L('submarino', 'peixe', None, 2); L('tempestade', 'ceu', None, -7); L('chuva', A['india'], f + .05, -3); L('deserto', f + .05, Z['india'], 1); L('biblioteca', 'pontos', None, 0); L('praia', 'nara', None, -4)
    L('mar', 'mancha', 'natal', 0); L('rua', 'onu', None, -6); L('mar', 'recorde', None, 0); L('igreja', 'crianca', None, 0); L('mar', 'tamanho', None, 2)
    T('misterio', .05, p(0, 'Jesus') - .06, [.50, .70], [], 'seco', semente=3); T('curioso', A['porto'] + .02, so - .04, [.40, .52], [A['costa'], p(2, 'agua')], 'seco', semente=2); T('epoca', A['ceu'], li - .06, [.40, .58], [A['india'], A['pontos']], 'seco', semente=4)
    T('curioso', A['nara'] + .05, p(6, 'mancha') - .30, [.38, .46], [A['mancha']], 'seco', semente=7); T('epico', p(6, 'mancha') - .22, A['onu'] - .04, [.45, .66], [A['chuva'], A['natal']], 'seco', semente=5); T('tensao', A['recorde'], A['crianca'] - .05, [.55, .80], [], 'seco', semente=2)
    E('baque-grao', .06, -5); E('plop', p(0, 'Menino') - .06, -5); E('revela', p(0, 'Jesus') - .08, -5); E('pagina', A['porto'] + .02, 0); E('plop', p(1, 'Paita') - .05, -5, -.1)
    E('pagina', p(2, 'alguns') + .10, 0, -.2); E('papel', p(2, 'depois') - .10, -1, -.2); E('baque-mesa', p(2, 'Natal') - .06, -6, -.2); E('ar-sobe', p(2, 'agua') - .10, -5); E('ar-rapido', so + .02, -1, -.3); E('agua-splash', so + .10, -5, -.2)
    E('trovao', A['ceu'] + .15, 0, .2, longe=.4); E('ar-passa', A['india'] - .05, -4); E('grave-cai', f - .02, -8); E('caneta-risco', f + .06, -3); E('tensao-catraca', p(4, 'mil') - .05, -9); E('baque-mesa', p(4, 'nove', 2) + .20, -6); E('ar-fino', li, -5, .2); E('baque', li + .80, -7)
    E('ar-sobe', p(6, 'mancha') - .55, -3); E('caneta-risco', p(6, 'Peru') + .12, -5, .2); E('ar-passa', A['chuva'] + .02, 3); E('baque-mesa', nt - .06, -4); E('ar-sobe', p(7, 'ta') - .25, -6); E('camera', A['onu'] + .05, -5); E('plop', p(7, 'forte') + .11, -5); E('baque-grao', mo - .04, -4)
    E('ar-metal', A['tamanho'] - .02, -8); E('explosao-longe', na - .04, -4); E('baque', na - .03, -4); sil += [dict(de=round(so + .02, 3), ate=round(A['ceu'] - .02, 3)), dict(de=round(A['crianca'], 3), ate=round(A['tamanho'], 3))]; fim = .45
else:
    u = p(0, 'um', 2) + .02; mil = p(3, 'mil'); fo = p(5, 'forte'); a4 = [p(4, 'aviso') + .34, p(4, 'comida') + .60, p(4, 'vacina') + .42]; h3 = [p(2, 'Tres') - .03 + i * .24 for i in range(3)]; nm = [p(6, 'quatro'), p(6, 'zero'), p(6, 'um'), p(6, 'nove', 1), p(6, 'nove', 2)]
    L('caatinga', 'conta', None, 1); L('caatinga', 'tico', None, -2); L('deserto', 'seca', 'tres', 2); L('noite', 'mil', None, 0); L('caatinga', 'pe', None, 0); L('noite', 'variola', None, -1); L('noite', 'dia1004', None, -2); L('deserto', 'faltou', None, 0)
    L('mar', 'agora', 'chegar', -1); L('mar', 'boia', None, 3); L('rua', 'risco', None, -6); L('quarto', 'celular_', None, 2); L('deserto', 'chance', None, 1)
    T('suspense', .05, A['tico'] - .06, [.50, .72], [], 'seco', semente=3); T('emocao', A['seca'] + .02, A['dia1004'] - .30, [.42, .60], [A['tres'], A['mil'], A['pe'], A['variola']], 'seco', semente=2); T('tensao', A['faltou'], A['agora'] - .06, [.40, .62], [p(4, 'Faltou')], 'seco', semente=4)
    T('epico', A['agora'], A['risco'] - .06, [.45, .68], [A['chegar'], A['boia']], 'seco', semente=6); T('tecnico', A['risco'], A['chance'] - .25, [.38, .50], [A['celular_']], 'seco', semente=3); T('emocao', A['chance'] + .02, TOT - .10, [.45, .60], [], 'nota', semente=5)
    E('baque-grao', .06, -5); E('baque', p(0, 'matou') - .02, -7); E('grave-cai', u - .02, -6); E('ar-areia', A['seca'] - .02, -5); E('baque', p(2, 'mil') - .04, -5)
    for i, h in enumerate(h3): E('baque-mesa', h, -5, (-.1, 0, .1)[i], var=i)
    E('ar-sobe', p(2, 'Perto') - .05, -5); E('cascalho', A['pe'] + .10, -4, -.2); E('passo-cascalho', p(3, 'pe') - .02, 0, -.2); E('passo-cascalho', p(3, 'pe') + .40, 0, 0); E('passo-cascalho', p(3, 'Fortaleza') + .28, 0, .2); E('tensao-vidro', p(3, 'variola') - .05, -6); E('grave-cai', mil - .02, -9)
    E('ar-fino', p(4, 'aviso') - .10, -7); E('ar-fino', p(4, 'comida') - .10, -7); E('ar-fino', p(4, 'vacina') - .10, -7); [E('caneta-risco', a, -1, .25, var=i) for i, a in enumerate(a4)]
    E('ar-sobe', A['agora'] + .25, -6); E('baque-grao', fo - .04, -5); E('plop', A['chegar'] + .12, 1, .3); E('plop', A['chegar'] + .50, 1, 0, var=1); E('plop', A['chegar'] + .88, 1, -.3, var=2); E('agua-splash', A['boia'] + .18, -3, .1); E('ar-passa', A['risco'] - .05, 1)
    E('celular-vibra', p(6, 'Defesa') + .02, -3); E('revela', p(6, 'graca') - .05, -7); E('ar-fino', p(6, 'manda') - .16, -5); E('botao', p(6, 'cep') - .28, -3, var=0); E('ar-rapido', p(6, 'esse') - .06, -8); E('tecla', nm[0] - .03, -1, var=0); E('tecla', nm[1] - .03, -1, var=1); E('mouse', nm[2] - .03, -1, var=0); E('tecla', nm[3] - .03, -1, var=2); E('tecla', nm[4] - .03, -1, var=3); E('conectou', p(6, 'nove', 2, True) + .10, -7)
    E('baque', p(7, 'mil') - .04, -8); E('ar-metal', p(7, 'ninguem') + .15, -9); sil += [dict(de=round(A['tico'], 3), ate=round(A['seca'] - .02, 3)), dict(de=round(A['dia1004'] - .20, 3), ate=round(A['faltou'] - .02, 3))]; fim = .9
ef.sort(key=lambda e: e['t']); m = dict(video=f'short-nino-{n}', canal='dark', duracao=round(TOT, 3), semente=5, vozes=vozes, ambientes=amb, trilha=tr, efeitos=ef, silencios=sil, fim=fim); json.dump(m, open(f'{RP}/som/short-nino-{n}.json', 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print(n, len(vozes), 'falas', len(amb), 'lugares', len(tr), 'trilhas', len(ef), 'efeitos', TOT, 'mais repetido:', Counter(e['nome'] for e in ef).most_common(4))
