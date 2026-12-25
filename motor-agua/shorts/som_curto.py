"""Mapa de som (VanHalen) dos Shorts da Itaipu: uso som_curto.py porta|cachoeira"""
import sys, os, json, importlib
import numpy as np, soundfile as sf
n = sys.argv[1]; sys.argv = ['x', 'nada']; V = importlib.import_module(n); S, p, t0, t1, TOT = V.S, V.p, V.t0, V.t1, V.TOT; S.confere()
RP = '/home/claude/canal-dark'; OUT = f'{RP}/saida/short-itaipu-{n}'; os.makedirs(OUT + '/vozes', exist_ok=True); D = f'/home/claude/work/itaipu/shorts/{n}'
A = {x[0]: x[1] for x in S.pl}; Z = {x[0]: x[2] for x in S.pl}; x, sr = sf.read(D + '/voz.wav', dtype='float32'); bl = S.L.bl; LADO = dict(tico=-.08, polly=.06, nino=.08); vozes = []
for q in sorted({b['voz'] for b in bl}):
    y = np.zeros_like(x)
    for b in bl:
        if b['voz'] == q: a, z = int(max(0, b['t0'] - .03) * sr), int((b['t1'] + .05) * sr); y[a:z] = x[a:z]
    sf.write(f'{OUT}/vozes/{q}.wav', y, sr, subtype='PCM_24')
for i, b in enumerate(bl): a, z = max(0, b['t0'] - .02), b['t1'] + .03; vozes.append(dict(quem=b['voz'], arquivo=f'{OUT}/vozes/{b["voz"]}.wav', em=round(a, 3), de=round(a, 3), ate=round(z, 3), jeito='narracao', lado=LADO.get(b['voz'], 0), cena=i))
amb, tr, ef, sil = [], [], [], []
def L(nome, a, z=None, nivel=0, **k): amb.append(dict(nome=nome, de=round(A[a] if isinstance(a, str) else a, 3), ate=round(Z[z or a] if isinstance(z or a, str) else z, 3), nivel=nivel, **k))
def T(clima, a, z, forca, marcos=(), fecho='segue', **k): tr.append(dict(clima=clima, de=round(a, 3), ate=round(z, 3), forca=forca, marcos=[round(m, 3) for m in marcos if a + .8 < m < z - .8], fecho=fecho, **k))
def E(nome, t, nivel=0, lado=0, **k): ef.append(dict(nome=nome, t=round(max(.0, t), 3), nivel=nivel, lado=lado, **k))
seco = dict(cena=False)
if n == 'porta':
    L('deserto', 'povo', None, 2); L('rio', 'predio', 'ponte', 2); L('mar', 'muro', None, -3); L('mar', 'fecha', None, 2); L('rio', 'trinta', None, 2); L('mar', 'piscinas', None, 0); L('sala', 'lago', None, -4); L('rio', 'tico', 'polly', -2); L('rio', 'nao', None, 2); L('mar', 'hora', 'dia_', 0); L('noite', 'noite', None, 4)
    T('tensao', .05, Z['lago'] - .10, [.42, .70], [A['predio'], A['ponte'], A['muro'], A['fecha'], A['trinta'], A['piscinas'], A['lago']], 'seco', semente=6)
    T('epico', t0(7) + .75, A['noite'] - .05, [.42, .62], [A['hora'], A['dia_']], 'segue', semente=9); T('emocao', A['noite'], TOT - .1, [.5, .6], [], 'nota', semente=3)
    E('baque-grao', .06, -4, **seco); E('ar-sobe', V.SOBE[0] - .35, -3, **seco); E('baque', V.SOBE[1] - .05, -4, **seco); E('ar-passa', A['muro'] - .05, -5, **seco); E('portao', p(2, 'fecha') - .12, 10, **seco); E('ar-sobe', p(3, 'trinta') - .2, -5, **seco); E('baque-grao', p(3, 'segundo') - .06, -8, **seco)
    b = p(3, 'piscinas') - .02 - A['piscinas']; b = b % 1.
    for i, k in enumerate(np.arange(b, Z['piscinas'] - A['piscinas'] - .1, 1.)): E('agua-splash', A['piscinas'] + k, 2, (-.2, .2, 0)[i % 3])
    E('relogio', A['lago'] + .5, 4, .3); E('ar-metal', p(4, 'quase') - .3, -6, **seco); E('grave-cai', p(4, 'metro', 2) - .02, -3, **seco); E('bonk', t1(6) + .10, -7, .1); E('ar-rapido', p(7, 'nao') - .15, -5, **seco); E('portao', p(7, 'escolhe') - .1, 11, .1); E('ar-passa', A['noite'] - .10, -5, **seco); E('coruja', p(8, 'escuro') + .35, -1, -.5, longe=.5)
    sil += [dict(de=round(Z['lago'] - .1, 3), ate=round(t0(5) - .02, 3)), dict(de=round(t1(6) + .05, 3), ate=round(t0(7) - .04, 3))]; fim = .5
else:
    L('mar', 'some', None, 5); L('museu', 'onde', None, -3); L('mar', 'maiores', None, 5); L('museu', 'briga', None, -3); L('mar', 'tropa', None, 0); L('biblioteca', 'acordo', None, -1); L('rio', 'tico', 'nino', -3); L('museu', 'fecharam', None, -3); L('rio', 'sobe', None, 3)
    pr = p(6, 'parou'); L('mar', A['cala'], pr + .7, 6, sai=2.2); L('quarto', pr + .7, Z['cala'], -7, entra=1.6); L('mata', 'bichos', None, 1); L('rio', 'gente', None, -2); L('mar', 'itaipu', None, 0); L('rio', 'canta', None, 1)
    T('epoca', .05, Z['acordo'] - .12, [.45, .65], [A['onde'], A['maiores'], A['briga'], A['tropa'], A['acordo']], 'nota', semente=2); T('suspense', A['fecharam'], t1(6) + .05, [.45, .85], [A['sobe'], A['cala']], 'seco', semente=5); T('emocao', A['bichos'] + .1, A['canta'] - .1, [.35, .55], [A['gente'], A['itaipu']], 'nota', semente=4)
    tr.append(dict(arquivo='som/pedra-que-canta-2.wav', de=round(p(8, 'canta') - .37, 3), ate=round(TOT - .05, 3)))
    E('baque-grao', .06, -4, **seco); E('plop', A['onde'] + .62, -4, **seco); E('ar-sobe', p(1, 'entre') - .3, -6, **seco); E('ar-passa', A['briga'], -5, **seco); E('baque', p(2, 'tropa') - .06, -3, **seco); E('papel', A['acordo'] + .30, 0, -.2); E('caneta', A['acordo'] + .62, -1, -.3); E('caneta', A['acordo'] + 1.12, -1, .1, var=1); E('baque-mesa', p(2, 'energia') + .02, -4, .2)
    E('pagina', A['fecharam'] + .14, 0); E('portao', p(5, 'fecharam') - .08, 5, **seco); E('ar-sobe', p(5, 'subir') - .5, -4, **seco); E('ar-passa', A['itaipu'] - .1, -5, **seco); E('baque-grao', p(8, 'Itaipu') - .06, -5, **seco)
    sil += [dict(de=round(t1(6) + .05, 3), ate=round(t0(7) - .10, 3))]; fim = .9
ef.sort(key=lambda e: e['t']); m = dict(video=f'short-itaipu-{n}', canal='dark', duracao=round(TOT, 3), semente=5, vozes=vozes, ambientes=amb, trilha=tr, efeitos=ef, silencios=sil, fim=fim); json.dump(m, open(f'{RP}/som/short-itaipu-{n}.json', 'w'), ensure_ascii=False, indent=1); print(n, len(vozes), 'falas', len(amb), 'lugares', len(tr), 'trilhas', len(ef), 'efeitos', TOT)
