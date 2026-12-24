"""Efeitos sonoros do video dos 445 dias no visual novo: tudo sintetizado aqui, na hora exata do que aparece na tela.
Sem nenhum som parecido com moeda (nada de dois toques metalicos agudos).
uso: som_ano3d.py [video_mudo.mp4 saida.mp4]"""
import sys, os, json
import numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQ)); sys.path.insert(0, AQ)
import trilha_jan as J, mixar_ano as MX
from trilha_ano import _bp, _lp, _hp
SR = J.SR; SD = os.environ.get('M3D_TRABALHO', '/home/claude/work') + '/ano3d'; ANT = os.environ.get('M3D_TRABALHO', '/home/claude/work') + '/ano'; EV = json.load(open(SD + '/eventos.json')); PA = json.load(open(SD + '/passos.json')); DUR = 558.834; ABRE = (37.72, 42.22)
ef = J.Trilha(DUR); am = J.Trilha(DUR); R = np.random.default_rng(445)
# ---------------------------------------------------------------- sons novos
def passo(vol=.05, sem=0, tipo='pedra'):
    r = np.random.default_rng(sem); d = .16 if tipo == 'neve' else .075; n = int(d * SR); t = np.arange(n) / SR; f = dict(pedra=(180, 1700), madeira=(110, 900), grama=(400, 2600), neve=(900, 5200))[tipo]; x = _bp(r.standard_normal(n), *f)
    env = np.exp(-t * (55 if tipo != 'neve' else 20)) * np.minimum(1, t / .003); x = vol * x / np.abs(x).max() * env
    if tipo in ('pedra', 'madeira'): x = x + vol * .8 * np.sin(2 * np.pi * (95 if tipo == 'pedra' else 130) * t) * np.exp(-t * 45)
    return x.astype(np.float32)
def fole(x, a=.02, b=.05): n = len(x); i, j = max(1, int(a * SR)), max(1, int(b * SR)); x = x.copy(); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x
def papel(vol=.16, sem=0, dur=.45):
    """papel desenrolando"""
    r = np.random.default_rng(sem); n = int(dur * SR); x = np.zeros(n); t = np.arange(n) / SR
    for _ in range(26): i = int(r.uniform(0, .85) * n); k = min(n - i, int(r.uniform(.006, .03) * SR)); x[i:i + k] += r.uniform(.3, 1) * r.standard_normal(k) * np.exp(-np.arange(k) / SR * 120)
    x = _bp(x, 1400, 6500); return fole((vol * x / (np.abs(x).max() + 1e-9)).astype(np.float32))
def risca(vol=.2, dur=.22):
    """canetao riscando"""
    n = int(dur * SR); t = np.arange(n) / n; x = _bp(R.standard_normal(n), 900, 4200) * (.7 + .3 * np.sin(2 * np.pi * 70 * t * dur)) * np.sin(np.pi * np.minimum(1, t * 1.05)) ** .6; return fole((vol * x / np.abs(x).max()).astype(np.float32), .01, .04)
def madeira(f=430, vol=.12):
    """toque seco de madeira, grave: nada de metal"""
    n = int(.12 * SR); t = np.arange(n) / SR; return (vol * (np.sin(2 * np.pi * f * t) * np.exp(-t * 55) + .5 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 110))).astype(np.float32)
def certo(vol=.14): x = np.zeros(int(.34 * SR), np.float32); a, b = madeira(392, vol), madeira(523, vol * 1.1); x[:len(a)] += a; i = int(.10 * SR); x[i:i + len(b)] += b; return x
def errado(vol=.12):
    n = int(.30 * SR); t = np.arange(n) / SR; x = _lp(np.sign(np.sin(2 * np.pi * 118 * t)) + .6 * np.sign(np.sin(2 * np.pi * 125 * t)), 900); return fole((vol * x / np.abs(x).max() * np.exp(-t * 3)).astype(np.float32), .004, .06)
def tique(vol=.09, alto=True): return madeira(700 if alto else 540, vol)
def corte(vol=.13):
    """tesoura no ar"""
    n = int(.10 * SR); t = np.arange(n) / SR; return fole((vol * _bp(R.standard_normal(n), 2200, 6000) * np.exp(-t * 45) * .5).astype(np.float32), .002, .03)
def vento(dur, vol=.05, sem=1):
    r = np.random.default_rng(sem); n = int(dur * SR); t = np.arange(n) / SR; x = _bp(r.standard_normal(n), 180, 900); m = .55 + .25 * np.sin(2 * np.pi * .23 * t + sem) + .20 * np.sin(2 * np.pi * .37 * t + 2 * sem); return fole((vol * x / (np.abs(x).max() + 1e-9) * m).astype(np.float32), .35, .35)
def mar(dur, vol=.06, sem=2):
    r = np.random.default_rng(sem); n = int(dur * SR); t = np.arange(n) / SR; x = _bp(r.standard_normal(n), 250, 3200); m = .25 + .75 * np.clip(np.sin(2 * np.pi * .19 * t + sem * .7), 0, 1) ** 1.6; return fole((vol * x / (np.abs(x).max() + 1e-9) * m).astype(np.float32), .4, .4)
def burburinho(dur, vol=.05, sem=3, bravo=0.):
    """gente falando ao longe: varias vozes sem palavra, so formantes"""
    r = np.random.default_rng(sem); n = int(dur * SR); t = np.arange(n) / SR; o = np.zeros(n)
    for k in range(9):
        f0 = r.uniform(95, 230) * (1 + .15 * bravo); f = f0 * (1 + .10 * np.interp(t, np.arange(0, dur + 1, .22), r.uniform(-1, 1, len(np.arange(0, dur + 1, .22))))); fase = 2 * np.pi * np.cumsum(f) / SR; g = sum(np.sin(h * fase) / h for h in range(1, 12)); pts = np.arange(0, dur + 1, .13); env = np.interp(t, pts, np.clip(r.uniform(-.55, 1, len(pts)), 0, 1)); a, b = r.uniform(380, 700), r.uniform(1000, 1900); o += (_bp(g, a * .8, a * 1.25) + .6 * _bp(g, b * .85, b * 1.18)) * env
    o = _lp(o, 2600); return fole((vol * o / (np.abs(o).max() + 1e-9)).astype(np.float32), .25, .30)
def grilos(dur, vol=.012, sem=5):
    r = np.random.default_rng(sem); n = int(dur * SR); t = np.arange(n) / SR; x = np.sin(2 * np.pi * 3900 * t) * (np.sin(2 * np.pi * 26 * t) > .2) * (np.sin(2 * np.pi * .9 * t + sem) > .1); x = _lp(x, 5200); return fole((vol * x).astype(np.float32), .5, .5)
def ronco(vol=.09):
    """ronquinho de desenho: puxa e solta"""
    n = int(1.9 * SR); t = np.arange(n) / SR; r = np.random.default_rng(9); a = np.clip(np.sin(np.pi * t / .85), 0, 1) * (t < .85); b = np.clip(np.sin(np.pi * (t - 1.0) / .85), 0, 1) * (t > 1.0); x = _lp(np.sign(np.sin(2 * np.pi * 62 * t)) * a * (.8 + .2 * np.sin(2 * np.pi * 21 * t)), 700) + .30 * _bp(r.standard_normal(n), 500, 1700) * b; return (vol * x / np.abs(x).max()).astype(np.float32)
def apaga(vol=.12): n = int(.35 * SR); t = np.arange(n) / SR; return fole((vol * _bp(R.standard_normal(n), 400, 2600) * np.sin(np.pi * np.minimum(1, t / .3)) ** .7 * .5).astype(np.float32), .03, .1)
def estouro(vol=.13, sem=0):
    """fogo de artificio visto de longe: so o estouro surdo e os estalinhos"""
    r = np.random.default_rng(sem); n = int(1.5 * SR); t = np.arange(n) / SR; x = .9 * _lp(r.standard_normal(n), 750) * np.exp(-t * 7) + .55 * np.sin(2 * np.pi * np.cumsum(55 + 55 * np.exp(-t * 20)) / SR) * np.exp(-t * 6)
    for _ in range(16): i = int((.12 + r.uniform(0, 1.1)) * SR); k = min(n - i, int(.02 * SR)); x[i:i + k] += .22 * r.standard_normal(k) * np.exp(-np.arange(k) / SR * 260)
    return fole((vol * x).astype(np.float32), .002, .2)
def grito_povo(vol=.10, sem=0):
    """'hei!' do povo em coro"""
    n = int(.42 * SR); t = np.arange(n) / SR; r = np.random.default_rng(sem); o = np.zeros(n)
    for k in range(12): f = r.uniform(130, 290) * (1 + .12 * np.exp(-((t - .12) / .09) ** 2)); g = sum(np.sin(h * 2 * np.pi * np.cumsum(f) / SR + k) / h for h in range(1, 14)); d = r.uniform(0, .05); env = np.clip((t - d) / .035, 0, 1) * np.exp(-np.maximum(t - d - .16, 0) * 13); o += (_bp(g, 430, 760) + .8 * _bp(g, 1500, 2300)) * env
    return fole((vol * o / np.abs(o).max()).astype(np.float32), .004, .06)
# ---------------------------------------------------------------- monta
ult = [-9.]; NOTA = [0]
def impacto(t, vol=.22, grave=1.0, folga=.30):
    if t - ult[0] < folga: return
    ult[0] = t; ef.por(t, J.impacto(vol, grave))
FX = dict(roma='pedra', curia='pedra', alexandria='pedra', vila='grama', aldeia='grama', campo='grama', costa='grama', praia='madeira', estudio='madeira', neve='neve', quarto='madeira')
ant = None
for p in EV:
    a, z = p['a'], p['z']; d = z - a; lug = (p['lugar'] or [''])[0]; n = p['nome']; chave = json.dumps(p['lugar'])
    if ant is not None and chave != ant and abs(a - ABRE[1]) > .1: ef.por(max(0, a - .10), J.whoosh(.36, .17, p['i'] % 7))        # mudou de lugar: passa um vento
    ant = chave; ev = sorted(p['ev'], key=lambda e: e[1])
    tem_imp = [e[1] for e in ev if e[0] in ('Carimbo', 'Tremor', 'Clarao')]
    for tipo, t0, t1, x, px in ev:
        if tipo not in ('BarraAno', 'Folhas', 'LinhaTempo') and not -.05 <= t0 < d - .05: continue
        T = a + max(0, t0)
        if tipo == 'folha': ef.por(T, J.thump(.14)); ef.por(T, J.virar_folha(.12))
        elif tipo == 'etiqueta': ef.por(T - .03, J.whoosh(.20, .10, len(x) % 5)); ef.por(T + .02, madeira(300 + 40 * (len(x) % 4), .07))
        elif tipo == 'rotulo': ef.por(T, J.whoosh(.30, .11, len(x) % 5))
        elif tipo == 'marca': ef.por(T, certo() if str(x).startswith('True') else errado())
        elif tipo == 'simbolo': ef.por(T, J.impacto(.13, 1.3) if str(x).startswith('!') else J.boing(.10 if NOTA[0] % 2 else .14)); NOTA[0] += 1
        elif tipo == 'gota': ef.por(T, J.plip(.12))
        elif tipo == 'Carimbo': ef.por(T - .06, J.whoosh(.14, .12, 3)); ef.por(T + .10, J.carimbada(.30)); ult[0] = T + .10
        elif tipo == 'Tremor': impacto(T, .22, 1.0)
        elif tipo == 'Clarao': impacto(T, .12 + .12 * float(x), 1.15)
        elif tipo == 'Foco': ef.por(T - .02, J.whoosh(.30, .17, 11)); impacto(T + .05, .16, 1.1, .5)
        elif tipo == 'Velocidade': ef.por(T, J.whoosh(min(.9, d - t0), .22, 12))
        elif tipo == 'Sobe': ef.por(T - .02, J.whoosh(.26, .13, 5)); ef.por(T + .06, J.thump(.16))
        elif tipo == 'Risco': ef.por(T, risca(.20))
        elif tipo == 'Voando': ef.por(T, J.whoosh(.60, .16, 9)); [ef.por(T + .10 * k + float(R.uniform(0, .05)), J.virar_folha(.13)) for k in range(6)]
        elif tipo == 'Contador': ef.por(T, J.riser(t1 - t0 + .05, .07)); ef.por(a + t1, J.thump(.18))
        elif tipo == 'BarraAno': (t0 >= 0) and ef.por(T, J.whoosh(.28, .10, 2)); [ef.por(a + q, J.thump(.15)) or ef.por(a + q, madeira(330 + 50 * k, .09)) for k, q in enumerate(q for q in x if 0 <= q < d)]
        elif tipo == 'Folhas':
            if 0 <= t0 < d: ef.por(T, J.thump(.12))
            [ef.por(a + q, J.virar_folha(.30)) or ef.por(a + q + .03, J.thump(.10)) for q in x[1:] if 0 <= q < d]
        elif tipo == 'Vira': ef.por(T, J.thump(.14)); ef.por(a + x, J.virar_folha(.34))
        elif tipo == 'LinhaTempo': [ef.por(a + q - .03, madeira(300 + 45 * k, .10)) for k, q in enumerate(x) if 0 <= q < d]
        elif tipo == 'Progresso':
            u = np.linspace(0, 1, 15); [ef.por(a + t0 + (t1 - t0) * float(q) ** .8, tique(.07, k % 2 == 0)) for k, q in enumerate(u[:-1])]
        elif tipo == 'AnoCurto': ef.por(T, J.whoosh(.28, .10, 2)); ef.por(a + t1, risca(.16, .16)); impacto(a + t1 + .10, .20)
        elif tipo == 'Relogio': [ef.por(a + t0 + k * .25, tique(.10, k % 2 == 0)) for k in range(int((x - t0) / .25))]; [ef.por(a + x + .85 * k, J.sino(J.hz(48), 2.6, .13 - .03 * k)) for k in range(3)]
        elif tipo == 'Portal': ef.por(T, J.riser(t1 - t0 + .05, .16)); ef.por(T, J.whoosh(t1 - t0 + .1, .20, 6)); [ef.por(T + .9 * (1 - (1 - k / 9) ** .6), tique(.10, k % 2 == 0)) for k in range(9)]
        elif tipo == 'Botao': ef.por(T, J.whoosh(.2, .10, 3)); ef.por(a + t1, madeira(260, .16))
        elif tipo == 'Escurece' and n in ('pouco',): ef.por(T, J.impacto(.24, .7))
    # pulos dos personagens
    for q in p['at']:
        for t0, h in q['pula']:
            if 0 <= t0 < d: ef.por(a + t0 - .02, J.whoosh(.18, .07, 7)); ef.por(a + t0 + 2 * np.sqrt(2 * h / 7.2), J.thump(.09))
        for ac in q['acoes']:
            if ac[0] == 'le_papel' and 0 <= float(ac[1]) < d - .3 or (ac[0] == 'le_papel' and float(ac[1]) <= 0): ef.por(a + max(.05, float(ac[1])), papel(.13, p['i']))
            if ac[0] == 'tesoura': [ef.por(a + float(ac[1]) + .15 + k / 3.2, corte(.12)) for k in range(6) if float(ac[1]) + .15 + k / 3.2 < d - .05]
            if ac[0] == 'aperta': b = float(ac[-1]) if len(ac) > 5 else float(ac[2]); ef.por(a + min(b, d - .1), J.thump(.14))
    # passos de verdade, medidos no pe de cada um
    for k, w in enumerate(PA.get(n, [])):
        for j, t0 in enumerate(w['t']):
            if t0 < d: ef.por(a + t0, passo((.085 if len(PA[n]) == 1 else .06) * (.8 if n == 'centro' else 1), 7 * k + j, FX.get(lug, 'pedra')))
    # fogos de artificio no fundo
    for nome, l in p['ex']:
        if nome == 'fogos': [ef.por(a + q[0] + .06, estouro(.085, int(abs(q[1]) * 100))) for q in l if .05 <= q[0] < d - .15]
    # som de ambiente, bem baixinho
    if lug == 'neve': am.por(a, vento(d, .050, p['i']))
    if lug == 'costa': am.por(a, mar(d, .060, p['i']))
    if lug == 'praia': am.por(a, mar(d, .030, p['i']))
    if lug == 'alexandria': am.por(a, mar(d, .022, p['i'])); am.por(a, grilos(d, .006, p['i']))
    if lug == 'roma' and n not in ('julho',): am.por(a, burburinho(d, .030, p['i']))
    if lug == 'quarto' and not p['lugar'][1].get('dia'): am.por(a, grilos(d, .008, p['i']))
    if lug in ('campo',) or n == 'acordou': [am.por(a + float(q), J.piado(.030)) for q in np.arange(.5, d - .4, 1.7)]
S = {p['nome']: p['a'] for p in EV}; Z = {p['nome']: p['z'] for p in EV}
# torcida, coro e outros sons de cena
am.por(S['cesar_entra'] + .05, J.torcida(3.7, .10)); am.por(S['guerra_esp'], J.torcida(3.6, .06)); am.por(S['novo_cal'] + 1.9, J.torcida(3.5, .10)); am.por(S['casou'] + 1.1, J.torcida(1.6, .06)); am.por(S['feliz'] + .25, J.torcida(3.4, .10)); am.por(S['colheita'], J.torcida(1.9, .05)); am.por(S['antecipa'] + 2.25, J.torcida(1.5, .05))
for n, t0, vol in (('rebeliao', 2.5, .075), ('protesto', .1, .085)): am.por(S[n] + t0, burburinho(Z[n] - S[n] - t0, vol, 31, 1.)); [ef.por(S[n] + t0 + .12 + .48 * k, grito_povo(.07, k)) for k in range(int((Z[n] - S[n] - t0 - .3) / .48))]
am.por(S['grita'], burburinho(Z['grita'] - S['grita'], .05, 33, 1.)); am.por(S['burocracia'], burburinho(Z['burocracia'] - S['burocracia'], .025, 41))
for q in (0., 1.15): ef.por(S['papa_entra'] + .10 + q, J.sino(J.hz(50), 3.2, .15))
ef.por(S['acordou'] + .02, J.sino(J.hz(53), 2.2, .10)); ef.por(S['teresa'] + 6.0, J.sino(J.hz(47), 3.4, .15)); ef.por(S['teresa3'] + 1.4, J.coro(.0, 1.6, .0) if False else J.sino(J.hz(53), 2.6, .10))
ap = [c for c in EV if c['nome'] == 'dormir'][0]; [ef.por(S['dormir'] + .25 + 2.05 * k, ronco(.075)) for k in range(2)]; ef.por(S['dormir'] + 5.15, apaga(.13))
for k in range(3): ef.por(S['rebeliao'] + .15 + .5 * k, passo(.03, 90 + k, 'grama'))
# cartelas de capitulo e abertura
for t in (42.32, 121.63, 232.12, 290.88, 391.04, 504.38): ef.por(t - .08, J.whoosh(.5, .30, 2)); ef.por(t + .28, J.thump(.20))
ef.por(ABRE[0] + 1.3, J.whoosh(.42, .16, 1)); ef.por(ABRE[0] + 3.45, J.riser(.7, .12))
if __name__ == '__main__':
    x = ef.x[:int(DUR * SR)].astype(np.float32); y = am.x[:int(DUR * SR)].astype(np.float32)
    # quando alguem fala, o ambiente e os efeitos abaixam um pouco
    v, sr = sf.read(f'{ANT}/audio/voz.wav', dtype='float32'); v = v if v.ndim == 1 else v.mean(1); jan = int(.05 * SR); k = int(SR / sr) if SR % sr == 0 else None
    import scipy.signal as ss
    if sr != SR: v = ss.resample_poly(v, SR, sr).astype(np.float32)
    nj = len(v) // jan; rms = np.sqrt((v[:nj * jan].reshape(nj, jan) ** 2).mean(1) + 1e-12); at = 20 * np.log10(rms) > -38; g = np.empty(nj); h = np.empty(nj); c = e = 1.
    for i in range(nj): al, be = (.55, .80) if at[i] else (1., 1.); c += (al - c) * (.5 if al < c else .10); e += (be - e) * (.5 if be < e else .15); g[i] = c; h[i] = e
    q = np.arange(len(x)); X = np.arange(nj) * jan + jan / 2; s = x * np.interp(q, X, h).astype(np.float32) + y * np.interp(q, X, g).astype(np.float32); s = np.tanh(s * 1.28 * 1.1) / 1.1; sf.write(f'{SD}/sfx.wav', s, SR, subtype='FLOAT'); print('efeitos prontos: pico', round(float(np.abs(s).max()), 3), 'rms', round(20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9), 1), 'dB; duracao', round(len(s) / SR, 2))
    if len(sys.argv) > 2: MX.ALVO = -14.; sys.argv = ['x', sys.argv[1], f'{ANT}/audio/voz.wav', f'{ANT}/trilha/musica.wav', f'{SD}/sfx.wav', sys.argv[2]]; MX.main()
