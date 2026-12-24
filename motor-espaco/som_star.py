"""Efeitos sonoros do filme da Starship: tudo sintetizado aqui, na hora exata da imagem. Som real so em dois trechos:
a torcida do voo 5 (TimBunning1, CC0) e a decolagem do voo 3 (jackyuan08, CC BY 3.0). Nenhum som parecido com moeda.
uso: som_star.py saida.wav"""
import sys, json, os
import numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/..']
from inst_star import *
from trilha_star import p, TOTAL, ABRE, SD
import trilha_jan as J
EV = {q['nome']: q for q in json.load(open(SD + '/som/eventos.json'))}; X = Pista(TOTAL); A = {n: q['a'] for n, q in EV.items()}; Z = {n: q['z'] for n, q in EV.items()}; D = {n: Z[n] - A[n] for n in A}
_rs = {}
def j48(x):
    """sons antigos (outra taxa) para 48 kHz"""
    if J.SR == SR: return x
    import scipy.signal as ss; from math import gcd; g = gcd(SR, J.SR); return ss.resample_poly(x, SR // g, J.SR // g).astype(np.float32)
def por(t, x, g=1., pn=0., rev=.12): x = np.asarray(x, np.float32); X.por(t, pan(x, pn) if x.ndim == 1 else x, g, rev)
def curva(n, pts): t = np.arange(n) / SR; a = np.array(pts, float); return np.interp(t, a[:, 0], a[:, 1]).astype(np.float32)
def lfo(n, f, sem, lo=.6, hi=1.): r = np.random.default_rng(sem); k = max(4, int(n / SR * f) + 3); return np.interp(np.arange(n), np.linspace(0, n, k), r.uniform(lo, hi, k)).astype(np.float32)
def foguete(dur, vol=.5, pts=None, longe=0., vacuo=False, sem=0, estala=1.):
    """ronco de motor de foguete: grave que treme, corpo rouco e os estalos secos que so foguete grande tem"""
    n = int(dur * SR); r = ruido(n, 300 + sem, 2); g = lp(r, 75) * 3.4; m_ = bp(ruido(n, 310 + sem, 2), 80, 420) * 1.25; a = bp(ruido(n, 320 + sem, 2), 420, 2600) * (.50 * (1 - .75 * longe))
    x = g * lfo(n, 7, sem + 1, .7, 1.)[:, None] + m_ * lfo(n, 13, sem + 2, .55, 1.)[:, None]
    if not vacuo:
        x += a * lfo(n, 21, sem + 3, .4, 1.)[:, None]; q = np.random.default_rng(330 + sem); k = int(dur * 95 * estala); i = np.sort(q.integers(0, max(1, n - 400), k)); im = np.zeros((n, 2), np.float32); w = (q.random(k) ** 3.2 * 2.2).astype(np.float32); im[i, 0] = w * q.uniform(.4, 1, k); im[i, 1] = w * q.uniform(.4, 1, k); e = np.exp(-np.arange(int(.012 * SR)) / SR * 420) * np.sign(np.sin(np.arange(int(.012 * SR)) / SR * 2 * np.pi * 95 + .3)); es = np.stack([np.convolve(im[:, c], e)[:n] for c in (0, 1)], 1); x += bp(es, 120, 3200 - 1900 * longe) * 1.9 * lfo(n, 5, sem + 4, .1, 1.)[:, None] * estala
    else: x = lp(x, 260)
    if longe: x = lp(x, 2600 - 1900 * longe)
    x = np.tanh(x * 1.1) * vol; e = curva(n, pts) if pts else env(n, .25, .35); return (x * e[:, None] * env(n, .02, .05)[:, None]).astype(np.float32)
def explosao_s(vol=.5, dur=3.4, sem=0, longe=0.):
    n = int(dur * SR); t = np.arange(n, dtype=np.float32) / SR; r = ruido(n, 400 + sem, 2); x = np.sin(2 * np.pi * np.cumsum(32 + 85 * np.exp(-t * 11)) / SR)[:, None] * np.exp(-t * 2.4)[:, None] * 1.1 + lp(r, 420) * (np.exp(-t * 2.0) * np.minimum(1, t / .004))[:, None] * 2.0 + bp(r, 400, 3800) * np.exp(-t * 7)[:, None] * (.9 - .7 * longe); q = np.random.default_rng(sem)
    for _ in range(26): i = int(q.uniform(.12, .75) * n); k = min(n - i, int(.03 * SR)); x[i:i + k] += (bp(q.standard_normal((k, 2)).astype(np.float32), 600, 3200) * np.exp(-np.arange(k) / SR * 170)[:, None] * q.uniform(.1, .5) * (1 - longe) * np.array([q.uniform(.3, 1), q.uniform(.3, 1)])).astype(np.float32)
    if longe: x = lp(x, 1500 - 1000 * longe)
    return (np.tanh(x * 1.2) * vol * env(n, .001, .8)[:, None]).astype(np.float32)
def garra(vol=.6, sem=0):
    """a torre agarra: pancada de aco gigante, grave e abafada (nada de sininho), e o rangido depois"""
    n = int(3.0 * SR); t = np.arange(n, dtype=np.float32) / SR; q = np.random.default_rng(500 + sem); x = np.zeros((n, 2), np.float32)
    for k, f in enumerate((47, 71, 104, 139, 187, 246, 318, 402)): x += pan(np.sin(2 * np.pi * f * (1 + .004 * np.exp(-t * 9)) * t + k) * np.exp(-t * (1.7 + .010 * f)) * (1. / (1 + k * .38)), .5 * np.sin(k * 2.1))
    r = ruido(n, 510 + sem, 2); x += lp(r, 900) * np.exp(-t * 15)[:, None] * 2.2 + bp(r, 700, 2200) * np.exp(-t * 34)[:, None] * .7; x[int(.13 * SR):] += .55 * (lp(r, 600) * np.exp(-t * 19)[:, None] * 1.8)[:n - int(.13 * SR)]
    ra = np.sin(2 * np.pi * np.cumsum(118 + 26 * np.sin(2 * np.pi * 1.7 * t) + 14 * lfo(n, 9, sem, -1, 1)) / SR); ra = np.sign(ra) * np.abs(ra) ** .5; x += pan(lp(ra, 700) * np.clip((t - .45) / .3, 0, 1) * np.exp(-np.maximum(t - .8, 0) * 2.2) * .10, .2)
    return (np.tanh(x * .75) * vol * env(n, .0015, .9)[:, None]).astype(np.float32)
def vento_s(dur, vol=.2, sem=0, a=140, b=1100, treme=0., ent=.4, sai=.4):
    n = int(dur * SR); x = bp(ruido(n, 600 + sem, 2), a, b) * lfo(n, 2.2, sem, .45, 1.)[:, None] + bp(ruido(n, 610 + sem, 2), b * .8, b * 3.2) * lfo(n, 3.1, sem + 9, .05, .35)[:, None]
    if treme: x *= (1 - treme + treme * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(11 + 5 * lfo(n, 2, sem + 3, 0, 1)) / SR)))[:, None]
    return (x * vol * 2.4 * env(n, ent, sai)[:, None]).astype(np.float32)
def plasma_s(dur, vol=.35, sem=0, ent=.3, sai=.3, chia=1.):
    n = int(dur * SR); x = lp(ruido(n, 700 + sem, 2), 110) * 2.6 * lfo(n, 9, sem, .55, 1.)[:, None] + bp(ruido(n, 710 + sem, 2), 110, 620) * 1.5 * lfo(n, 16, sem + 1, .35, 1.)[:, None] + bp(ruido(n, 720 + sem, 2), 1800, 6000) * .20 * chia * (lfo(n, 26, sem + 2, 0, 1.) ** 2)[:, None]; return (np.tanh(x) * vol * env(n, ent, sai)[:, None]).astype(np.float32)
def gas(dur, vol=.08, sem=0, a=1500, b=6500, ent=.15, sai=.3): n = int(dur * SR); return (bp(ruido(n, 800 + sem, 2), a, b) * lfo(n, 6, sem, .6, 1.)[:, None] * vol * env(n, ent, sai)[:, None]).astype(np.float32)
def agua(dur, vol=.25, sem=0, ent=.05, sai=.8): n = int(dur * SR); t = np.arange(n) / SR; return (np.tanh(bp(ruido(n, 820 + sem, 2), 220, 3800) * lfo(n, 11, sem, .4, 1.)[:, None] * 1.4 + lp(ruido(n, 830 + sem, 2), 180) * 2.2) * vol * (env(n, ent, sai) * (.45 + .55 * np.exp(-t * 1.3)))[:, None]).astype(np.float32)
def pedras(dur, vol=.2, sem=0):
    n = int(dur * SR); x = np.zeros((n, 2), np.float32); q = np.random.default_rng(840 + sem)
    for _ in range(int(dur * 16)): i = int(q.uniform(0, .92) * n); k = min(n - i, int(.09 * SR)); tt = np.arange(k) / SR; f = q.uniform(90, 420); y = (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 55) + .8 * bp(q.standard_normal(k).astype(np.float32), 300, 1800) * np.exp(-tt * 70)) * q.uniform(.1, 1) ** 2; x[i:i + k] += pan(y.astype(np.float32), q.uniform(-.8, .8))
    return x * vol * env(n, .02, .3)[:, None]
def hidraulico(dur, vol=.08, sem=0): n = int(dur * SR); t = np.arange(n, dtype=np.float32) / SR; f = 62 + 10 * np.sin(2 * np.pi * .7 * t); ph = np.cumsum(f) / SR; x = np.tanh(2 * np.sin(2 * np.pi * ph)) * .5 + .35 * np.sin(2 * np.pi * ph * 3.01) + .25 * np.sin(2 * np.pi * ph * 5.02); x = lp(x, 520) + bp(ruido(n, 860 + sem), 300, 1400) * .22; return pan(x * vol * env(n, .25, .3), .1)
def grilos(dur, vol=.010, sem=5): n = int(dur * SR); t = np.arange(n) / SR; x = np.sin(2 * np.pi * 3900 * t) * (np.sin(2 * np.pi * 26 * t) > .2) * (np.sin(2 * np.pi * .9 * t + sem) > .1); return pan((lp(x.astype(np.float32), 5200) * vol * env(n, .5, .5)), .4)
def burburinho(dur, vol=.05, sem=3):
    r = np.random.default_rng(sem); n = int(dur * SR); t = np.arange(n) / SR; o = np.zeros((n, 2), np.float32); pt = np.arange(0, dur + 1, .22); pts = np.arange(0, dur + 1, .13)
    for k in range(9):
        f = r.uniform(95, 230) * (1 + .10 * np.interp(t, pt, r.uniform(-1, 1, len(pt)))); fase = np.cumsum(f) / SR; g = tabela('corda', 160.)[((fase % 1) * TAB).astype(int)]; e = np.interp(t, pts, np.clip(r.uniform(-.55, 1, len(pts)), 0, 1)); a = r.uniform(380, 700); o += pan((bp(g, a, a * 1.7) + .5 * bp(g, a * 2.6, a * 3.6)) * e.astype(np.float32), r.uniform(-.8, .8))
    o = lp(o, 2600); return o * (vol / (np.abs(o).max() + 1e-9) * 1.6) * env(n, .3, .35)[:, None]
def madeira(f=430, vol=.12): n = int(.12 * SR); t = np.arange(n) / SR; return (vol * (np.sin(2 * np.pi * f * t) * np.exp(-t * 55) + .5 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 110))).astype(np.float32)
def certo(vol=.14): x = np.zeros(int(.34 * SR), np.float32); a, b = madeira(392, vol), madeira(523, vol * 1.1); x[:len(a)] += a; i = int(.10 * SR); x[i:i + len(b)] += b; return x
def errado(vol=.12): n = int(.30 * SR); t = np.arange(n) / SR; x = lp((np.sign(np.sin(2 * np.pi * 118 * t)) + .6 * np.sign(np.sin(2 * np.pi * 125 * t))).astype(np.float32), 900); return (vol * x / np.abs(x).max() * np.exp(-t * 3) * env(n, .004, .06)).astype(np.float32)
def camera_s(vol=.12): n = int(.16 * SR); t = np.arange(n, dtype=np.float32) / SR; r = ruido(n, 7); c = lambda d, k: np.where(t >= d, np.exp(-np.maximum(t - d, 0) * k), 0); return pan((bp(r, 900, 4200) * (c(0, 150) + .8 * c(.075, 130)) + .5 * np.sin(2 * np.pi * 180 * t) * (c(0, 60) + c(.075, 60))).astype(np.float32) * vol)
def disco_voador(dur=1.9, vol=.05): n = int(dur * SR); t = np.arange(n) / SR; f = 420 + 160 * np.sin(np.pi * t / dur) + 26 * np.sin(2 * np.pi * 6.5 * t); x = np.sin(2 * np.pi * np.cumsum(f) / SR) + .25 * np.sin(4 * np.pi * np.cumsum(f) / SR); y = np.zeros((n, 2), np.float32); u = np.linspace(-.9, .9, n); a = (u + 1) * np.pi / 4; y[:, 0] = x * np.cos(a); y[:, 1] = x * np.sin(a); return y * vol * env(n, .25, .35)[:, None]
def desliga_s(vol=.16, dur=.9): n = int(dur * SR); t = np.arange(n, dtype=np.float32) / SR; f = 150 * np.exp(-t * 2.6) + 24; return pan((np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * .6 + .4 * lp(ruido(n, 9), 500)) * np.exp(-t * 3) * vol)
def aviao(dur, vol=.14): n = int(dur * SR); u = np.linspace(0, 1, n, dtype=np.float32); x = bp(ruido(n, 880, 2), 120, 900) * 1.3 + bp(ruido(n, 881, 2), 900, 3500) * .35 * u[:, None]; f = 210 + 170 * u; x += (np.sin(2 * np.pi * np.cumsum(f) / SR) * .10)[:, None]; return (x * vol * (.25 + .75 * u)[:, None] * env(n, .2, .4)[:, None]).astype(np.float32)
def passa_ar(dur=.6, vol=.2, de=-.8, ate=.8, sem=0): x = j48(J.whoosh(dur, vol, sem)); n = len(x); a = (np.linspace(de, ate, n) + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], 1).astype(np.float32) * 1.25
def bolhas(dur, vol=.05, sem=0):
    n = int(dur * SR); x = np.zeros((n, 2), np.float32); q = np.random.default_rng(890 + sem)
    for _ in range(int(dur * 5)): i = int(q.uniform(0, .95) * n); k = min(n - i, int(.09 * SR)); tt = np.arange(k) / SR; f = q.uniform(260, 620); x[i:i + k] += pan((np.sin(2 * np.pi * np.cumsum(f * (1 + 3.5 * tt)) / SR) * np.exp(-tt * 38) * np.minimum(1, tt / .004)).astype(np.float32) * q.uniform(.3, 1), q.uniform(-.7, .7))
    return x * vol
def real(arq, ini, dur, vol, ent=.2, sai=.3):
    import subprocess
    w = '/tmp/f/_real_%s.wav' % os.path.basename(arq); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ini), '-t', str(dur), '-i', arq, '-ac', '2', '-ar', str(SR), w], check=True); x, _ = sf.read(w, dtype='float32', always_2d=True); return x * vol * env(len(x), ent, sai)[:, None]
# ---------------------------------------------------------------- o que aparece escrito na tela
px = lambda x: 0. if x is None else max(-.6, min(.6, (float(x) - 960) / 960 * .6))
def grafismos():
    n_ = 0
    for q in EV.values():
        a, d, nm = q['a'], q['z'] - q['a'], q['nome']; ant = -9
        for tipo, ar, kw in q['ev']:
            n_ += 1
            def ok(t): return isinstance(t, (int, float)) and -.04 <= t < d - .06
            if tipo in ('ET', 'grande') and ok(ar[3]):
                t0 = ar[3]; pn = px(ar[1])
                if tipo == 'ET': por(a + t0 - .03, passa_ar(.20, .085, pn - .2, pn + .1, n_ % 5)); por(a + t0 + .02, madeira(290 + 38 * (n_ % 4), .065), 1, pn)
                else: por(a + t0 - .05, passa_ar(.26, .13, pn - .3, pn, n_ % 5)); por(a + t0 + .04, j48(J.thump(.17)), 1, pn * .5)
            elif tipo == 'faixa': t0 = ar[2] if len(ar) > 2 and isinstance(ar[2], (int, float)) else .2; ok(t0) and por(a + t0, passa_ar(.30, .09, -.8, -.4, n_ % 5))
            elif tipo == 'Carimbo' and ok(ar[3]): por(a + ar[3] - .06, passa_ar(.14, .12, 0, px(ar[1]), 3)); por(a + ar[3] + .10, j48(J.carimbada(.30)), 1, px(ar[1]) * .6)
            elif tipo == 'MarcaV' and ok(ar[3]): por(a + ar[3], certo(.15) if ar[0] else errado(.11), 1, px(ar[1]))
            elif tipo == 'Aponta': t0 = ar[4] if len(ar) > 4 else .3; ok(t0) and por(a + t0, j48(J.pop(.8 + .1 * (n_ % 3), .10)))
            elif tipo == 'PontoG' and ok(ar[6]): por(a + ar[6], j48(J.pop(.85, .10)))
            elif tipo == 'Mira' and ok(ar[2]): por(a + ar[2], madeira(360, .10)); por(a + ar[2] + .09, madeira(300, .07))
            elif tipo == 'Clique': [ok(t) and por(a + t, camera_s(.13)) for t in ar]
            elif tipo == 'Janela' and ok(ar[4]): por(a + ar[4], passa_ar(.30, .10, 0, px(ar[1]), 4))
            elif tipo == 'Medida' and ok(ar[4]): por(a + ar[4], passa_ar(.45, .08, -.1, .1, 6))
            elif tipo in ('Tremor', 'Clarao') and ok(ar[0]): por(a + ar[0], j48(J.impacto(.14, 1.2)))
def cena():
    a, z, d = A, Z, D; F = foguete
    # gancho: rua de noite, a luz e a volta
    for n in ('noite', 'filmando', 'moca', 'vizinho', 'tia', 'nordeste', 'ceu_de_novo'): por(a[n], grilos(d[n], .0075, len(n))); por(a[n], burburinho(d[n], .020 if n in ('moca', 'vizinho', 'tia') else .035, 3 + len(n)))
    [por(a['nove'] + .12 + .10 * k, madeira(250 + 22 * k, .055), 1, -.4 + .1 * k) for k in range(9)]
    e = EV['internet']['ev']; bl = [x for x in e if x[0] == 'Pop']; [por(a['internet'] + x[1][3], j48(J.pop(.85 + .12 * k, .13)), 1, px(x[1][1])) for k, x in enumerate(bl)]; vo = [x for x in e if x[0] == 'Voa']; por(a['internet'] + vo[0][1][3], passa_ar(1.6, .16, .8, -.8, 2)); por(a['internet'] + vo[1][1][3], disco_voador(1.9, .045)); por(a['internet'] + vo[2][1][3], passa_ar(1.5, .13, .8, -.6, 5))
    por(a['leque'], F(d['leque'], .16, [(0, 0), (1.4, .35), (1.8, 1), (9.2, .7)], .5, True, 1)); por(a['volta_fogo'], plasma_s(d['volta_fogo'] + .2, .34, 1, .1, .25)); por(a['despenca'], vento_s(d['despenca'] + .2, .25, 1, treme=.3, ent=.08, sai=.2)); por(a['agarrada'], F(d['agarrada'] + .1, .34, [(0, .3), (3.4, 1)], .35, False, 2)); por(a['predio17'], vento_s(d['predio17'], .035, 2)); por(a['quase'], F(1.24, .42, [(0, .7), (1.24, 1)], .1, False, 3)); por(a['quase'] + 1.2, j48(J.impacto(.20, .8)), 1, 0, .5)
    por(ABRE[0] + 1.3, j48(J.whoosh(.42, .16, 1))); por(ABRE[0] + 3.45, j48(J.riser(.7, .12)))
    # 1. gigante
    por(a['apresenta'], gas(d['apresenta'], .030, 1, ent=.6)); por(a['pilha_real'], vento_s(d['pilha_real'], .04, 3)); por(a['campo'] + 3.7, sobe(1.3, .10, 11, False)); por(a['campo'] + 5.0, j48(J.thump(.26))); por(a['duas'] + .1, passa_ar(.7, .10, -.2, .2, 3)); [por(a['motores33'] + t, j48(J.thump(.13 + .03 * k))) for k, t in enumerate((.35, .75, 1.25))]; por(a['motores33'] + 2.98, F(1.25, .42, [(0, 0), (.12, 1), (.85, .8), (1.25, 0)], .1, False, 4))
    por(a['parede'] + 3.1, passa_ar(1.5, .13, -.3, .3, 6)); por(a['latinha'] + 1.86, gas(.55, .10, 2, 2200, 8000, .01, .35)); por(a['cinco_mil'], gas(d['cinco_mil'], .030, 3)); tj = p(10, 'jogou'); por(a['problema'], F(d['problema'] + .2, .16, None, .4, True, 5)); por(a['joga_fora'], F(d['joga_fora'], .16, [(0, .7), (tj - a['joga_fora'] - .1, 1), (tj - a['joga_fora'], .1), (tj - a['joga_fora'] + .5, .9), (5.1, .4)], .4, True, 6)); por(tj - .08, explosao_s(.18, 1.6, 1, .6)); por(tj, gas(1.0, .06, 4)); por(a['sputnik'], passa_ar(.5, .10, .5, -.2, 4)); por(a['tanque'], vento_s(d['tanque'], .035, 4)); por(a['tanque'] + 2.85, passa_ar(.4, .10, -.6, .6, 1))
    por(a['empurra'], burburinho(3.6, .025, 21)); por(a['empurra'] + 4.6, hidraulico(2.3, .045, 2)); por(a['empurra'] + 7.02, agua(1.9, .30, 1)); por(a['preco'] + .08, j48(J.virar_folha(.20))); por(a['falcon'], F(d['falcon'], .10, None, .9, False, 7)); por(a['queima'], plasma_s(d['queima'] + .1, .26, 2, .08, .2))
    # 2. torre
    por(a['sem_perna'], vento_s(d['sem_perna'], .040, 5)); tp = p(13, 'pega'); por(tp - 1.5, hidraulico(1.5, .075, 3)); por(tp + .04, garra(.24, 1)); por(a['recado'] + .1, j48(J.pop(.9, .15))); por(a['hashi'] + 4.95, madeira(560, .20)); por(a['hashi'] + 4.99, madeira(500, .14)); por(a['mechazilla'], F(d['mechazilla'], .10, None, .8, False, 8)); por(a['guindaste'] + .1, hidraulico(d['guindaste'] - .5, .055, 4)); por(z['guindaste'] - .28, garra(.16, 2)); por(a['goleiro'] + .8, F(1.45, .16, [(0, .4), (1.38, 1), (1.45, 0)], .5, False, 9)); por(a['goleiro'] + 2.2, garra(.22, 3)); por(a['starbase'], vento_s(d['starbase'], .035, 6)); por(a['starbase'] + 4.45, passa_ar(.4, .10, -.6, .6, 2))
    # 3. estilo
    por(a['loucura'], F(d['loucura'], .17, [(0, .15), (3, .7), (7.4, 1)], .85, False, 10)); por(a['voo1'], F(d['voo1'], .30, [(0, .7), (1.2, 1), (4.1, .55)], .55, False, 11)); por(a['cratera'], pedras(d['cratera'], .22, 1)); por(a['cratera'], F(1.2, .20, [(0, 1), (1.2, 0)], .6, False, 12)); por(a['explodiu1'], vento_s(2.0, .15, 7, ent=.05)); por(p(18, 'explodiu') - .12, explosao_s(.52, 3.2, 2)); por(a['voo2'], F(d['voo2'], .36, [(0, .2), (.35, 1), (2.2, .75), (4.8, .3)], .25, False, 13)); [por(p(19, w) + .05, explosao_s(.17, 1.8, 3 + k, .7), 1, (-.4, .4)[k]) for k, w in enumerate(('uma', 'cada'))]
    por(a['voo3'], real(SD + '/midia/v03_decola.webm', 84.6, d['voo3'] + .1, .42, .08, .25)); por(a['desmancha'], plasma_s(d['desmancha'], .24, 3, .05, .5)); por(p(19, 'desmanchou') + .1, explosao_s(.34, 2.6, 5, .4)); por(a['treino'], F(4.25, .24, [(0, .8), (3.9, 1), (4.2, 0)], .5, False, 14)); por(a['treino'] + .3, agua(4.9, .20, 2, .6, 1.4))
    por(a['voo5'], F(d['voo5'], .42, [(0, .35), (.6, 1), (3.0, .75), (7.9, .35)], .35, False, 15)); por(a['pega5'] + .9, explosao_s(.17, 1.5, 6, .8)); por(a['pega5'] + 1.12, explosao_s(.14, 1.5, 7, .8)); por(a['pega5'], F(9.5, .30, [(0, .25), (3.5, .6), (8.9, 1), (9.2, .7), (9.5, 0)], .55, False, 16)); por(a['pega5'], real(SD + '/midia/v05_bunning.webm', 35.75, 9.6, .62, .5, .06)); por(a['pega5'] + 8.95, garra(.20, 4)); por(a['primeira'] - .04, real(SD + '/midia/v05_bunning.webm', 41.3, 4.0, .62, .03, 2.2))
    x = np.random.default_rng(5); [por(a['jogo'] + t, passa_ar(.22, .06, x.uniform(-.6, .2), x.uniform(-.2, .6), k % 5)) for k, t in enumerate(np.arange(.25, d['jogo'] - .2, .62))]; [por(a['jogo'] + t, j48(J.grr(.030))) for t in (.9, 2.3, 3.4)]; por(a['jogo'] + 4.8, burburinho(d['jogo'] - 4.8, .06, 23)); por(a['engenheiro'], burburinho(d['engenheiro'], .018, 24))
    por(a['voo6'], passa_ar(.4, .10, -.6, .6, 3)); por(a['voo6'] + 3.5, passa_ar(.4, .10, -.6, .6, 4)); por(a['banana'] + .06, j48(J.boing(.15))); por(a['banana_real'], j48(J.pop(.9, .14)))
    ta, tb = p(25, 'tres'), p(25, 'quarta'); por(ta - .1, plasma_s(1.1, .16, 4, .05, .1)); por(ta - .1 + .9, explosao_s(.30, 2.4, 8, .4), 1, -.4); por(ta + .45, j48(J.pop(.8, .12)), 1, .4); por(ta + 1.0 + 2.1, explosao_s(.26, 2.4, 9, .4), 1, -.4); por(tb - .1 + 1.2, explosao_s(.52, 3.4, 10, .1), 1, .3)
    por(a['desliga'], F(d['desliga'], .13, [(0, .7), (6, 1), (8.6, .9), (9.3, 0), (11.8, 0)], .6, False, 17)); por(p(26, 'desligaram') - .02, desliga_s(.18)); por(a['desliga'] + 5.5, agua(5., .08, 3, 1., 1.5))
    # 4. milagre
    por(a['voo15'], F(d['voo15'], .50, [(0, .9), (1.4, 1), (2.6, .5), (8, .2)], .4, False, 18)); tc = a['nave15'] + (p(27, 'pegou') - a['nave15']) + .1; por(a['nave15'], F(tc - a['nave15'] + .12, .30, [(0, .5), (tc - a['nave15'], 1), (tc - a['nave15'] + .12, 0)], .3, False, 19)); por(tc, garra(.40, 5)); por(tc + .3, gas(2.4, .035, 5)); por(a['casco42'], vento_s(d['casco42'], .035, 8))
    td, te = p(29, 'desviou'), p(29, 'destruido') + .25; por(a['desvia'], vento_s(te - a['desvia'], .13, 9, treme=.2)); por(td - .42, F(te - td + .45, .30, [(0, 0), (.12, 1), (te - td + .4, .9)], .3, False, 20)); por(te, explosao_s(.55, 3.6, 11, .1)); por(a['conserto'] + 3.15, passa_ar(.7, .13, .2, .9, 5)); [por(a['dois_tempos'] + t, j48(J.thump(.15))) for t in (.37, 5.43, 6.2, 8.57, 9.40)]
    # 5. emocao
    tv = p(32, 'vazamento'); por(a['espera'], gas(tv - a['espera'], .032, 6)); por(tv - .05, gas(3.2, .10, 7, 1800, 7000, .06, 1.6)); por(p(32, 'para'), desliga_s(.20)); por(a['onze'], F(d['onze'], .11, None, .8, False, 21)); por(a['onze'] + .2, j48(J.virar_folha(.22))); por(a['onze'] + 3.68, j48(J.virar_folha(.22))); por(a['garantida'] + .15, j48(J.virar_folha(.16))); por(a['garantida'] + 6.95, passa_ar(.35, .12, -.5, .5, 2))
    T = a['ignicao']; por(T, F(16.4, .92, [(0, 0), (.35, .10), (1.0, .35), (2.2, .80), (3.0, 1), (6.4, 1), (8.0, .92), (9.6, .50), (12.6, .30), (16.4, 0)], .0, False, 22, 1.25)); por(T + .6, F(9.0, .40, [(0, 0), (1.6, 1), (7, 1), (9, 0)], .7, False, 23)); por(T + 2.9, explosao_s(.40, 3., 12, .2)); por(a['titanic'], sub(d['titanic'], 41., .06, .8, .8)); por(a['titanic'], bolhas(d['titanic'], .045, 1)); por(a['titanic'], F(d['titanic'], .06, None, 1., True, 24))
    ts = p(36, 'liga') + .5; por(a['separa'], F(ts - a['separa'] + .1, .20, [(0, .8), (4.6, 1), (5.0, .35), (6.5, .35)], .3, True, 25)); por(ts - .04, explosao_s(.42, 2.8, 13, .35)); por(ts, F(z['separa'] - ts, .44, [(0, .6), (.3, 1), (2.9, .8)], .25, True, 26)); tt = p(36, 'sopra') + .1; por(tt - .04, explosao_s(.46, 2.8, 14, .3)); por(tt, F(z['sopra'] - tt + .15, .46, [(0, .6), (.2, 1), (2.5, .7), (4.6, .25)], .2, True, 27)); tr = p(37, 'religa'); [por(a['cambalhota'] + t, gas(.5, .055, 30 + k, 900, 4200, .03, .3), 1, (-.4, .4)[k % 2]) for k, t in enumerate((.2, .95, 1.7, 2.4, 3.1))]; por(tr, explosao_s(.22, 1.8, 15, .5)); por(tr, F(z['cambalhota'] - tr + .1, .30, [(0, .3), (.3, 1), (z['cambalhota'] - tr, .7)], .3, True, 28))
    TC = 480.28; por(a['queda'], vento_s(d['queda'] + .3, .26, 10, 160, 1300, .35, .2, .3)); por(TC - 25.0, explosao_s(.26, 2.2, 16, .4)); por(TC - 25.0, F(4.6, .40, [(0, .2), (.4, 1), (3.0, .85), (4.6, .15)], .45, False, 29)); por(p(39, 'nao') - .02, desliga_s(.20)); por(a['do_meio'], F(d['do_meio'] + d['lembra'], .055, None, .9, False, 30))
    por(a['assumiu'], F(TC - a['assumiu'] + .30, .82, [(0, .30), (3.0, .60), (6.6, .95), (7.6, 1), (7.75, .55), (8.0, 0)], .12, False, 31, 1.1)); por(TC, garra(.85, 6)); por(TC + .10, explosao_s(.20, 1.8, 17, .8)); por(TC + .25, gas(5.5, .060, 8, 900, 5200, .2, 2.5)); por(TC + .62, real(SD + '/midia/v05_bunning.webm', 41.3, 4.0, .30, .12, 2.6)); [por(a['miojos'] + 1.12 + .45 * k, j48(J.pop(.8 + .15 * k, .14)), 1, (.1, .5)[k]) for k in (0, 1)]; por(a['facil'], vento_s(d['facil'], .05, 11))
    # 6. nordeste
    por(a['rota'] + 9.9, passa_ar(1.0, .11, -.3, .4, 3)); por(a['sombra'] + 5.3, passa_ar(.9, .12, .8, -.4, 4)); por(a['brilhou'], F(d['brilhou'], .10, None, .6, True, 32)); tl, tf = p(45, 'ligou'), p(45, 'pronto') - .1; por(tl, F(tf - tl + .2, .26, [(0, 0), (.25, 1), (tf - tl, 1), (tf - tl + .2, 0)], .4, True, 33)); ts = p(45, 'soltando'); [por(ts + 3.2 * (k / 24) , madeira(230 + 7 * k, .050), 1, -.3 + .025 * k) for k in range(24)]; por(a['voltas'], passa_ar(2.2, .07, -.8, .8, 1)); por(a['voltas'] + 3.2, passa_ar(2.2, .07, -.8, .8, 2)); por(a['sp_rio'] + 1.9, passa_ar(1.8, .17, -.8, .8, 3))
    por(a['ocupada'], vento_s(d['ocupada'], .035, 12)); por(a['tira'] + .1, hidraulico(d['tira'] * .82, .060, 5)); por(a['tira'] + d['tira'] * .80, garra(.14, 7)); por(a['restaurante'], burburinho(d['restaurante'], .050, 25)); [por(a['restaurante'] + t, madeira(f, .11), 1, .2) for t, f in ((2.95, 210), (3.10, 180), (3.32, 240))]
    # 7. dezoito
    tl = p(48, 'liga') + .1; zd = z['desorbita'] - .6; por(tl, F(zd - tl + .3, .26, [(0, 0), (.3, 1), (zd - tl, 1), (zd - tl + .3, 0)], .35, True, 34)); por(a['vira'] + .3, passa_ar(1.6, .08, -.6, .6, 4)); por(z['vira'] - 1.7, plasma_s(1.8, .15, 5, 1.5, .1)); por(a['fogo_a'], plasma_s(d['fogo_a'] + .2, .38, 6, .2, .3)); por(a['fogo_b'], plasma_s(d['fogo_b'] + .2, .42, 7, .1, .3)); por(a['telhas'], plasma_s(d['telhas'] + d['telhas2'] + .2, .33, 8, .1, .3, 1.4)); por(a['aba24'], plasma_s(d['aba24'] + .1, .38, 9, .1, .3, 1.6)); por(a['faltavam'], vento_s(d['faltavam'], .035, 13)); por(a['malandragem'] + 3.8, passa_ar(2.4, .07, -.5, .5, 5)); por(a['malandragem'] + 6.4, passa_ar(2.2, .07, .5, 0, 6))
    por(a['barriga_a'], vento_s(z['faltam'] - a['barriga_a'] + .2, .24, 14, 130, 1050, .30, .15, .25)); por(a['barriga_c'], vento_s(d['barriga_c'], .10, 15, 700, 2400, .2, .1, .2))
    TB = 681.29; TA = 663.19; por(TA - .02, explosao_s(.36, 2.4, 18, .3)); por(TA, F(TB - TA + .22, .90, [(0, .15), (.35, .62), (4.8, .55), (5.0, .34), (10.3, .45), (10.5, .62), (14.6, .80), (14.8, .90), (17.9, 1), (18.05, .45), (18.22, 0)], .10, False, 35, 1.15)); por(TB, garra(.80, 8)); por(TB + .06, explosao_s(.16, 1.6, 19, .85)); por(TB + .3, gas(6.0, .045, 9, 900, 5200, .3, 3.)); por(TB + 1.1, real(SD + '/midia/v05_bunning.webm', 41.3, 4.0, .20, .5, 2.4)); por(a['quatro46'], vento_s(d['quatro46'] + d['aquela_luz'], .030, 16))
    # 8. agora
    tc = p(60, 'combustivel') + .5; por(tc - .4, aviao(z['aviao2'] - tc + .6, .17)); por(a['reusar'], vento_s(d['reusar'] + d['ainda_nao'], .035, 17)); por(a['novidade'], grilos(d['novidade'], .007, 6)); por(a['abastece'] + 2.15, garra(.13, 9)); por(a['abastece'], sub(d['abastece'], 47., .035, .8, .8))
    tk = [p(63, w) for w in ('cratera', 'explosao', 'banana', 'reuniao')]; por(a['recapitula'], F(tk[0] - a['recapitula'], .30, [(0, .5), (.4, 1), (2.4, .8)], .3, False, 36)); por(tk[0] - .1, pedras(tk[1] - tk[0], .24, 2)); por(tk[1] - .1, explosao_s(.42, 2.6, 20, .1)); por(tk[2] - .08, j48(J.boing(.15))); [por(tk[3] + t, passa_ar(.22, .06, -.4, .4, k)) for k, t in enumerate((.1, .7, 1.3))]; por(tk[3], burburinho(1.9, .05, 26)); por(a['diferenca'], F(2.2, .26, [(0, .8), (2.2, 1)], .3, False, 37)); por(a['diferenca'] + 2.2, explosao_s(.46, 3.4, 21, .1)); por(p(64, 'filma') - .1, passa_ar(.3, .08, .2, -.2, 2))
    por(a['fim'] + .28, passa_ar(.25, .10, .4, 0, 3)); por(a['fim'] + 1.38, madeira(260, .16)); por(a['fim'], burburinho(4., .03, 27)); 
    for t in [z_ for z_ in (62.85, 149.1, 200.75, 306.0, 365.65, 492.75, 572.63, 701.63)]: por(t - .08, passa_ar(.5, .26, -.8, .8, 2)); por(t + .28, j48(J.thump(.20)))
if __name__ == '__main__':
    import time; t_ = time.time(); os.makedirs('/tmp/f', exist_ok=True); grafismos(); cena(); X.sala(1.9, 3, 5200); x = hp(X.x[:int(TOTAL * SR)], 24); x = np.tanh(x * 1.02); sf.write(sys.argv[1], x, SR, subtype='FLOAT'); print('efeitos:', x.shape, 'pico', round(float(np.abs(x).max()), 2), 'rms dB', round(20 * np.log10(np.sqrt((x ** 2).mean())), 1), round(time.time() - t_), 's')
