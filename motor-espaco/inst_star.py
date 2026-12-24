"""Orquestra do filme da Starship: instrumentos sintetizados aqui (estereo, 48 kHz), sem gravacao de ninguem.
Nada de som parecido com moeda: nenhum toque metalico agudo em dupla."""
import numpy as np, functools
from scipy.signal import butter, sosfilt, oaconvolve
SR = 48000; hz = lambda m: 440. * 2 ** ((m - 69) / 12)
def _sos(tipo, f, ordem=2): return butter(ordem, np.clip(np.asarray(f, float) / (SR / 2), 1e-4, .98), tipo, output='sos')
def lp(x, f, o=2): return sosfilt(_sos('low', f, o), x, axis=0).astype(np.float32)
def hp(x, f, o=2): return sosfilt(_sos('high', f, o), x, axis=0).astype(np.float32)
def bp(x, a, b, o=2): return sosfilt(_sos('band', (a, b), o), x, axis=0).astype(np.float32)
def ruido(n, sem=0, c=1): r = np.random.default_rng(sem); return r.standard_normal((n, c) if c > 1 else n).astype(np.float32)
def env(n, a, s, r=None):
    """sobe em a, segura, desce em s (segundos)"""
    e = np.ones(n, np.float32); i, j = max(1, min(n, int(a * SR))), max(1, min(n, int(s * SR))); e[:i] *= .5 - .5 * np.cos(np.linspace(0, np.pi, i)); e[-j:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, j)); return e
def ex(n, k): return np.exp(-np.arange(n, dtype=np.float32) / SR * k)
def pan(x, p=0.): a = (p + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], 1).astype(np.float32) * 1.2
TAB = 4096
@functools.lru_cache(None)
def tabela(tipo, f):
    """uma volta da onda, so com os harmonicos que cabem"""
    t = np.arange(TAB) / TAB; o = np.zeros(TAB); H_ = max(1, int(min(40, 15000 / f)))
    for h in range(1, H_ + 1):
        F = f * h
        if tipo == 'corda': a = 1 / h * np.exp(-F / 3200)
        elif tipo == 'corda2': a = 1 / h ** .85 * np.exp(-F / 6500)
        elif tipo == 'escura': a = 1 / h * np.exp(-F / 900)
        elif tipo == 'metal': a = (h ** .15) * np.exp(-F / 1500)
        elif tipo == 'metal2': a = (h ** .1) * np.exp(-F / 3400)
        elif tipo == 'trompa': a = np.exp(-((h - 1.6) / 2.0) ** 2) + .25 * np.exp(-F / 1200)
        elif tipo == 'coro': a = 1 / h * (np.exp(-((F - 700) / 260) ** 2) * 2.0 + np.exp(-((F - 1150) / 300) ** 2) * 1.3 + .35 * np.exp(-((F - 2700) / 500) ** 2) + (1. if h == 1 else .25 * np.exp(-F / 900)))
        elif tipo == 'coro_u': a = 1 / h * (np.exp(-((F - 340) / 200) ** 2) * 2.0 + .5 * np.exp(-((F - 800) / 260) ** 2) + (.9 if h == 1 else .12 * np.exp(-F / 900)))
        else: a = 1. if h == 1 else 0.
        o += a * np.sin(2 * np.pi * h * t + (h * h * .37 if tipo in ('coro', 'coro_u', 'corda', 'escura') else h * .4))
    return (o / (np.sqrt((o ** 2).mean()) + 1e-9)).astype(np.float32)
def onda(tipo, f, n, det=0., vib=0., vf=5.3, fase=0., glis=None):
    t = np.arange(n, dtype=np.float64) / SR; k = f * 2 ** (det / 1200); fr = np.full(n, k) if vib == 0 and glis is None else k * (1 + vib * np.sin(2 * np.pi * vf * t + fase * 7) * np.clip((t - .15) / .5, 0, 1))
    if glis is not None: fr = fr * glis
    ph = np.cumsum(fr) / SR + fase; return tabela(tipo, round(float(f), 2))[((ph % 1.) * TAB).astype(np.int32)]
def naipe(tipo, midis, dur, vol=.1, a=.25, s=.5, vozes=5, det=9., vib=.0025, larg=.8, sem=0, claro=None, abre=0.):
    """um naipe inteiro (cordas, coro, metais): varias vozes desafinadas e abertas no estereo. claro: segunda cor que entra em `abre` segundos"""
    n = int((dur + s) * SR); o = np.zeros((n, 2), np.float32); r = np.random.default_rng(sem + int(sum(midis)))
    for m in midis:
        for v in range(vozes):
            d = (v - (vozes - 1) / 2) / max(1, (vozes - 1) / 2) * det + r.uniform(-1.5, 1.5); fs, vf = r.random(), r.uniform(4.6, 6.); x = onda(tipo, hz(m), n, d, vib * r.uniform(.6, 1.3), vf, fs)
            if claro: y = onda(claro, hz(m), n, d, vib, vf, fs); u = np.clip(np.arange(n, dtype=np.float32) / SR / max(abre, .02), 0, 1); x = x * (1 - u) + y * u
            p_ = larg * ((v / max(1, vozes - 1)) * 2 - 1) * (1 if m % 2 else -1); o += pan(x, p_)
    return o * (vol / np.sqrt(len(midis) * vozes)) * env(n, a, s)[:, None]
def spic(m, vol=.1, dur=.20, p=0., sem=0, ac=1.):
    """corda curtinha, arco que pula"""
    n = int((dur + .16) * SR); t = np.arange(n, dtype=np.float32) / SR; r = np.random.default_rng(sem); x = np.zeros((n, 2), np.float32)
    for v in range(4): x += pan(onda('corda2' if ac > 1.05 else 'corda', hz(m), n, r.uniform(-8, 8), 0, 5, r.random()), p + (v - 1.5) * .22)
    e = np.minimum(1, t / .008) * (np.exp(-t * 9) * .85 + .15 * np.exp(-t * 3)); i = int(dur * SR); e[i:] *= np.exp(-(t[i:] - t[i]) * 32); g = bp(ruido(n, sem + 5), 1500, 5000) * np.exp(-t * 90) * .35; return ((x * .5 + g[:, None]) * e[:, None] * vol * ac).astype(np.float32)
def baixo_s(m, dur, vol=.14, corte=420):
    n = int((dur + .08) * SR); t = np.arange(n, dtype=np.float32) / SR; f = hz(m); x = np.sin(2 * np.pi * f * t) * .8 + .55 * lp(onda('corda2', f, n, 4) + onda('corda2', f, n, -5), corte); x = np.tanh(x * 1.2); e = np.minimum(1, t / .006) * (.35 + .65 * np.exp(-t * 3.5)); i = int(dur * SR); e[i:] *= np.exp(-(t[i:] - t[i]) * 60); return pan(x * e * vol)
def sub(dur, f=36., vol=.2, a=.4, s=.6): n = int(dur * SR); t = np.arange(n, dtype=np.float32) / SR; return pan((np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 2 * f * t + .6)) * vol * env(n, a, s))
def dedo(m, vol=.1, dur=1.4, p=0., brilho=1., sem=0):
    """corda pincada macia (harpa/violao)"""
    n = int(dur * SR); t = np.arange(n, dtype=np.float32) / SR; f = hz(m); x = np.zeros(n, np.float32)
    for h in range(1, 9):
        if f * h > 9000: break
        x += np.sin(2 * np.pi * f * h * (1 + .00018 * h * h) * t + h * 1.3) * np.exp(-t * (2.6 + 1.5 * h)) * (brilho ** (h - 1)) / h ** 1.15
    return pan(x * np.minimum(1, t / .003) * env(n, .001, .1) * vol, p)
def pizz(m, vol=.12, p=0.): n = int(.5 * SR); t = np.arange(n, dtype=np.float32) / SR; f = hz(m); x = sum(np.sin(2 * np.pi * f * h * t + h) * np.exp(-t * (8 + 5 * h)) / h for h in range(1, 7)); return pan((x + .15 * bp(ruido(n, m), 300, 2000) * np.exp(-t * 80)) * np.minimum(1, t / .002) * vol, p)
def piano(m, vol=.12, dur=3.2, p=0.):
    n = int(dur * SR); t = np.arange(n, dtype=np.float32) / SR; f = hz(m); x = np.zeros(n, np.float32)
    for h in range(1, 14):
        fh = f * h * np.sqrt(1 + .0004 * h * h)
        if fh > 8000: break
        x += np.sin(2 * np.pi * fh * t + h * .9) * np.exp(-t * (.9 + .32 * h + f / 900)) * np.exp(-h / 4.2)
    return pan((x + .10 * lp(ruido(n, m), 900) * np.exp(-t * 60)) * np.minimum(1, t / .003) * env(n, .001, .25) * vol, p)
def marimba(m, vol=.12, p=0.): n = int(.6 * SR); t = np.arange(n, dtype=np.float32) / SR; f = hz(m); return pan((np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .30 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t * 32) + .08 * lp(ruido(n, m), 1500) * np.exp(-t * 120)) * np.minimum(1, t / .002) * vol, p)
# ---------------------------------------------------------------- pele e prato
@functools.lru_cache(64)
def taiko(vol=.5, f=58., sem=0, dur=1.3):
    n = int(dur * SR); t = np.arange(n, dtype=np.float32) / SR; x = np.sin(2 * np.pi * np.cumsum(f + f * 1.5 * np.exp(-t * 26)) / SR) * np.exp(-t * 4.6) + .45 * np.sin(2 * np.pi * np.cumsum(f * 1.62 + 40 * np.exp(-t * 40)) / SR) * np.exp(-t * 8); r = ruido(n, sem, 2); y = lp(r, 1100) * np.exp(-t * 17)[:, None] * .9 + bp(r, 1500, 5200) * np.exp(-t * 70)[:, None] * .30; return (np.tanh((x[:, None] + y) * 1.4) * vol * env(n, .001, .2)[:, None]).astype(np.float32)
@functools.lru_cache(64)
def tom(vol=.3, f=105., p=0., sem=0): n = int(.6 * SR); t = np.arange(n, dtype=np.float32) / SR; return pan((np.sin(2 * np.pi * np.cumsum(f + f * .8 * np.exp(-t * 30)) / SR) * np.exp(-t * 9) + .5 * lp(ruido(n, sem), 1600) * np.exp(-t * 30)) * vol, p)
@functools.lru_cache(64)
def bumbo(vol=.4): n = int(.4 * SR); t = np.arange(n, dtype=np.float32) / SR; return pan((np.sin(2 * np.pi * np.cumsum(46 + 130 * np.exp(-t * 34)) / SR) * np.exp(-t * 8) + .18 * hp(ruido(n, 3), 2200) * np.exp(-t * 240)) * vol)
@functools.lru_cache(64)
def caixa(vol=.22, sem=0): n = int(.32 * SR); t = np.arange(n, dtype=np.float32) / SR; r = bp(ruido(n, sem, 2), 700, 8500); c = np.sin(2 * np.pi * np.cumsum(185 + 70 * np.exp(-t * 45)) / SR) * np.exp(-t * 26); return ((r * np.exp(-t * 15)[:, None] * .8 + c[:, None] * .55) * vol).astype(np.float32)
@functools.lru_cache(64)
def chimbal(vol=.04, ab=False, sem=0): n = int((.28 if ab else .06) * SR); t = np.arange(n, dtype=np.float32) / SR; return (hp(ruido(n, 40 + sem, 2), 6800) * np.exp(-t * (11 if ab else 80))[:, None] * vol).astype(np.float32)
@functools.lru_cache(64)
def prato(vol=.16, dur=3.2, sem=0): n = int(dur * SR); t = np.arange(n, dtype=np.float32) / SR; return (bp(ruido(n, 60 + sem, 2), 2600, 15000) * (np.exp(-t * 1.5) * .7 + .3 * np.exp(-t * 9))[:, None] * vol * env(n, .002, .5)[:, None]).astype(np.float32)
@functools.lru_cache(64)
def estalo(vol=.16, sem=0): n = int(.22 * SR); t = np.arange(n, dtype=np.float32) / SR; e = sum(np.where(t >= d, np.exp(-np.maximum(t - d, 0) * (90 if d < .02 else 22)), 0) for d in (0, .010, .021)); return (bp(ruido(n, 70 + sem, 2), 900, 4200) * e[:, None] * vol * .6).astype(np.float32)
@functools.lru_cache(64)
def chocalho(vol=.03, sem=0): n = int(.09 * SR); t = np.arange(n, dtype=np.float32) / SR; return (bp(ruido(n, 80 + sem, 2), 4500, 12000) * (np.minimum(1, t / .02) * np.exp(-np.maximum(t - .02, 0) * 60))[:, None] * vol).astype(np.float32)
def sobe(dur, vol=.12, sem=0, tom_=True):
    """subida de tensao: vento que abre e acaba em cima do acontecimento"""
    n = int(dur * SR); u = np.linspace(0, 1, n, dtype=np.float32); r = ruido(n, 90 + sem, 2); a, b, c = lp(r, 700), bp(r, 700, 2600), bp(r, 2600, 9000); x = a * (1 - u)[:, None] * .7 + b * (u * 1.0)[:, None] + c * (u ** 3)[:, None] * 1.1
    if tom_: ph = np.cumsum(70 * 2 ** (2.6 * u)) / SR; x += (np.sin(2 * np.pi * ph) * .22 + .12 * np.sin(2 * np.pi * ph * 1.5))[:, None] * u[:, None]
    return (x * (u ** 2.2)[:, None] * vol * env(n, .02, .012)[:, None]).astype(np.float32)
def prato_rev(dur=1.6, vol=.12, sem=0): return prato(vol, dur, sem)[::-1].copy()
def baque(vol=.5, f=44., dur=2.6, sem=0):
    """pancada grande de cinema"""
    n = int(dur * SR); t = np.arange(n, dtype=np.float32) / SR; x = np.sin(2 * np.pi * np.cumsum(f * .75 + f * 2.2 * np.exp(-t * 16)) / SR) * np.exp(-t * 2.4); r = ruido(n, 110 + sem, 2); return (np.tanh((x[:, None] * 1.1 + lp(r, 1800) * np.exp(-t * 7)[:, None] * .7 + bp(r, 2000, 7000) * np.exp(-t * 28)[:, None] * .25) * 1.3) * vol * env(n, .001, .5)[:, None]).astype(np.float32)
def braam(m=38, dur=2.6, vol=.3):
    """metal grave gigante"""
    n = int((dur + .8) * SR); t = np.arange(n, dtype=np.float32) / SR; o = np.zeros((n, 2), np.float32); r = np.random.default_rng(m); u = np.minimum(1, t / .10) * (.55 + .45 * np.exp(-t * 1.6))
    for mm, w in ((m - 12, .9), (m, 1.), (m + 7, .55), (m + 12, .5)):
        for v in range(4): d = r.uniform(-14, 14); fs = r.random(); o += pan((onda('metal', hz(mm), n, d, .001, 5, fs) * (1 - u * .6) + onda('metal2', hz(mm), n, d, .001, 5, fs) * u * .6) * w, (v - 1.5) * .5)
    return np.tanh(o * .22) * vol * env(n, .03, .9)[:, None] * (.5 + .5 * np.exp(-t * .9))[:, None]
def pancada_metais(midis, vol=.2, dur=.5): return naipe('metal', midis, dur, vol, .012, .35, 4, 11, .0, .7, 7, 'metal2', .06)
def batimento(vol=.3): n = int(.62 * SR); t = np.arange(n, dtype=np.float32) / SR; b = lambda d, v: np.where(t >= d, np.sin(2 * np.pi * (48 * np.maximum(t - d, 0) + 1.6 * (1 - np.exp(-np.maximum(t - d, 0) * 30)))) * np.exp(-np.maximum(t - d, 0) * 15) * v, 0); return pan((b(0, 1.) + b(.21, .72)) * vol)
def tique_m(vol=.05, alto=True): n = int(.05 * SR); t = np.arange(n, dtype=np.float32) / SR; f = 980 if alto else 720; return pan((np.sin(2 * np.pi * f * t) * np.exp(-t * 130) + .5 * bp(ruido(n, 5), 1200, 3800) * np.exp(-t * 210)) * vol, .15 if alto else -.15)
# ---------------------------------------------------------------- pista
class Pista:
    """trilha estereo com envio para a sala (reverberacao)"""
    def __init__(s, dur): s.n = int(dur * SR) + SR; s.x = np.zeros((s.n, 2), np.float32); s.r = np.zeros((s.n, 2), np.float32)
    def por(s, t, x, g=1., rev=.25):
        i = int(round(t * SR)); x = x if x.ndim == 2 else pan(x)
        if i < 0: x = x[-i:]; i = 0
        n = min(len(x), s.n - i)
        if n <= 0: return
        s.x[i:i + n] += x[:n] * g
        if rev: s.r[i:i + n] += x[:n] * (g * rev)
    def volume(s, a, z, g, ra=.05, rz=.05):
        """abaixa ou levanta um trecho, com rampa"""
        i, j = int(a * SR), min(s.n, int(z * SR)); n = j - i; e = np.ones(n, np.float32) * g; k = min(n, int(ra * SR)); e[:k] = np.linspace(1, g, k); k2 = min(n, int(rz * SR)); e[-k2:] = np.linspace(g, 1, k2) if k2 else e[-k2:]; s.x[i:j] *= e[:, None]; s.r[i:j] *= e[:, None]
    def sala(s, dur=2.4, sem=0, claro=5200, bloco=30):
        """some a sala na pista: convolucao em blocos, para gastar pouca memoria"""
        n = int(dur * SR); t = np.arange(n) / SR; ir = ruido(n, 200 + sem, 2) * np.exp(-t * 6.9 / dur)[:, None]; ir = hp(lp(ir, claro), 160); k = int(.018 * SR); ir[:k] *= np.linspace(0, 1, k)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); B = bloco * SR
        for i in range(0, s.n, B):
            p = s.r[i:i + B]
            if np.abs(p).max() < 1e-6: continue
            for c in (0, 1): y = oaconvolve(p[:, c], ir[:, c]); e = min(len(y), s.n - i); s.x[i:i + e, c] += y[:e].astype(np.float32)
        s.r[:] = 0
