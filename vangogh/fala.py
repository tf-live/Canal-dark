"""Boca sincronizada: usa o alinhador do canal (motor3d/alinha.py), que acha o instante de cada som, e transforma em formas da boca do molde."""
import numpy as np, os, json, subprocess, functools, hashlib, importlib.util
from scipy.ndimage import gaussian_filter1d as gf
AQ = os.path.dirname(os.path.abspath(__file__)); SR = 16000
@functools.lru_cache(None)
def _al():
    p = next(q for q in (os.path.join(AQ, 'alinha.py'), os.path.join(AQ, '..', 'motor3d', 'alinha.py')) if os.path.exists(q)); s = importlib.util.spec_from_file_location('alinha_vg', p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
#            abre, largo, bico, dentes, língua
F = dict(X=(0, 0, 0, 0, 0), M=(0, -.06, .05, 0, 0), A=(.86, .10, 0, .50, .60), AN=(.60, .06, .05, .40, .50), EH=(.66, .30, 0, .60, .50), E=(.46, .38, 0, .80, .35), I=(.30, .55, 0, 1., .10), OH=(.66, -.20, .42, .25, .45), O=(.56, -.25, .72, .10, .25), U=(.32, -.20, .98, 0, 0), F=(.13, .05, 0, 1., 0), S=(.22, .30, 0, 1., 0), CH=(.32, -.10, .60, 1., 0), L=(.42, .15, 0, .40, 1.), K=(.38, .15, 0, .40, .30))
F = {k: np.array(v, float) for k, v in F.items()}
FORMA = dict(a='A', an='AN', e='E', eh='EH', en='E', i='I', o='O', oh='OH', on='O', u='U', un='U', w='U', j='I', p='M', b='M', m='M', f='F', v='F', s='S', z='S', S='CH', Z='CH', tS='CH', dZ='CH', t='S', d='S', n='S', J='I', l='L', L='L', r='L', R='K', k='K', g='K'); FORMA['in'] = 'I'
MANDA = dict(p=1., b=1., m=1., f=1., v=1., s=.80, z=.75, S=.95, Z=.92, tS=.92, dZ=.90, t=.62, d=.55, n=.58, J=.55, l=.55, L=.55, r=.34, R=.30, k=.36, g=.34)
def le(arq, ini=None, dur=None):
    c = ['ffmpeg', '-v', 'error'] + (['-ss', str(ini)] if ini else []) + (['-t', str(dur)] if dur else []) + ['-i', arq, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']; return np.frombuffer(subprocess.check_output(c), np.float32)
@functools.lru_cache(None)
def sons(arq, voz='narrador'): return _al().fones(arq, voz)
def palavras(arq):
    """[(palavra, início, fim)] a partir das letras com tempo"""
    o = []; w = []
    for c, a, b in _al().letras(arq.replace('.mp3', '.json')):
        if c.isalpha() or (c in "-'" and w): w.append((c, a, b)); continue
        if w: o.append((''.join(x[0] for x in w), w[0][1], w[-1][2])); w = []
    if w: o.append((''.join(x[0] for x in w), w[0][1], w[-1][2]))
    return o
def boca(arq, ini, fim, voz='narrador', fps=60, forca=1., adianta=.020):
    """trecho [ini, fim] da narração -> dict(V = (quadros, 5) formas, enfase = [(t, força)], dur). A boca se adianta um tico ao som, como na fala de verdade"""
    Al = _al(); T = fim - ini; seg = le(arq, ini, T); fo = [[f, a - ini, b - ini, w] for f, a, b, w in sons(arq, voz) if b > ini and a < fim]; n = int(T * fps) + 1; h = SR // 200; m = len(seg) // h; env = np.sqrt((seg[:m * h].reshape(m, h) ** 2).mean(1) + 1e-12); env = np.convolve(env, np.hanning(9) / np.hanning(9).sum(), 'same'); db = 20 * np.log10(env + 1e-6); te = np.percentile(db, 95); ab = np.clip((db - (te - 26)) / 24, 0, 1); em = lambda a, b: float(ab[max(int(a * 200), 0):max(int(a * 200) + 1, int(b * 200))].mean()) if b > a and int(a * 200) < m else 0.; ks = []
    def viz(i, s):
        j = i + s
        while 0 <= j < len(fo):
            if fo[j][0] == 'sil' and fo[j][2] - fo[j][1] > .10: return None
            if fo[j][0] in Al.VOGAIS: return j
            j += s
    def vogal(i): f, a, b, w = fo[i]; v = F[FORMA[f]].copy(); k = (.52 + .58 * em(a, b)) * np.clip(.52 + (b - a) / .13, .62, 1.12) * forca; v[0] *= k; return v
    for i, (f, a, b, w) in enumerate(fo):
        d = b - a
        if f == 'sil':
            if d >= .16:
                ks += [(a + min(.10, d * .45), F['X']), (b - min(.085, d * .40), F['X'])]; i0, i1 = int((a + (.05 if a > .05 else 0)) * 200), min(int((b - .07) * 200), m); s = ab[i0:i1] > .28; q = np.flatnonzero(np.diff(np.r_[0, s.astype(int), 0]))
                for u, z in zip(q[::2], q[1::2]):  # risada, "hum", "ah": tem som mas não tem letra. A boca abre junto
                    if z - u >= 6: k = float(ab[i0 + u:i0 + z].max()); t0, t1 = (i0 + u) / 200, (i0 + z) / 200; ks += [(max(t0 - .035, 0), F['X']), (t0 + (t1 - t0) * .35, np.array([.40 + .55 * k, .40, 0, .75, .35])), (t0 + (t1 - t0) * .70, np.array([.34 + .45 * k, .40, 0, .75, .35])), (t1 + .045, F['X'])]
            continue
        if f in Al.VOGAIS: v = vogal(i); ks += [(a + d * .30, v), (b - d * .28, v)] if d > .07 else [((a + b) / 2, v)]; continue
        v = F[FORMA[f]].copy(); q = MANDA[f]; vs = [vogal(j) for j in (viz(i, -1), viz(i, 1)) if j is not None]
        if vs: u = vs[-1] * .62 + vs[0] * .38 if len(vs) == 2 else vs[0] * .7; u = u.copy(); u[0] *= .60; v = v * q + u * (1 - q)
        if f in ('p', 'b', 'm'): e = min(.012, d * .2); ks += [(a + e, v), (b - min(.016, d * .25), v)]
        elif f in ('f', 'v', 'S', 'Z', 'tS', 'dZ', 's') and d > .06: ks += [(a + d * .30, v), (b - d * .25, v)]
        else: ks.append(((a + b) / 2, v))
    ks = sorted(ks, key=lambda x: x[0]); ks = [(-.05, F['X'])] + ks + [(T + .10, F['X'])]; tk = np.maximum.accumulate(np.array([k[0] for k in ks]) + np.arange(len(ks)) * 1e-4); VK = np.array([k[1] for k in ks]); t = np.arange(n * 4) / (fps * 4) + adianta; i = np.clip(np.searchsorted(tk, t) - 1, 0, len(tk) - 2); u = np.clip((t - tk[i]) / np.maximum(tk[i + 1] - tk[i], 1e-4), 0, 1); u = u * u * (3 - 2 * u); V = gf(VK[i] * (1 - u)[:, None] + VK[i + 1] * u[:, None], .010 * fps * 4, axis=0, mode='nearest')[::4]; tq = np.arange(n) / fps + adianta
    for f, a, b, w in fo:  # p, b, m: lábio fecha de verdade
        if f in ('p', 'b', 'm'): V[np.abs(tq - (a + b) / 2) <= max(.5 / fps, (b - a) / 2 - .012), 0] = 0
    q = [(a, b, em(a, b) * min(b - a, .25)) for f, a, b, w in fo if f in Al.VOGAIS and f not in ('w', 'j')]; en = []
    if len(q) > 2: z = np.array([x[2] for x in q]); s = np.clip(((z - z.mean()) / (z.std() + 1e-6) + .2) / 2.4, 0, 1); en = [(x[0] + min(.05, (x[1] - x[0]) * .4), float(k)) for x, k in zip(q, s)]
    return dict(V=V, enfase=en, dur=T, arq=arq, ini=ini, fim=fim)
