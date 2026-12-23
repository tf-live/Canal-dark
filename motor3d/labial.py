"""Boca sincronizada: letras com tempo (ElevenLabs) + energia da voz -> formas A E I O U a 60 quadros por segundo."""
import numpy as np, json, subprocess, unicodedata, os
SR = 16000
def le(arq, ini=None, dur=None):
    c = ['ffmpeg', '-v', 'error'] + (['-ss', str(ini)] if ini is not None else []) + (['-t', str(dur)] if dur else []) + ['-i', arq, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']; return np.frombuffer(subprocess.check_output(c), np.float32)
def envelope(x, fps=200):
    h = SR // fps; n = len(x) // h; e = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1) + 1e-12); k = np.hanning(7); return np.convolve(e, k / k.sum(), 'same')
VOG = {'a': 'A', 'e': 'E', 'i': 'I', 'y': 'I', 'o': 'O', 'u': 'U', 'w': 'U'}
def _base(c): return unicodedata.normalize('NFD', c.lower())[0]
def letras(pasta, bloco, seg):
    """acha o trecho do bloco dentro da parte narrada (por correlacao) e devolve [(letra, ini, fim)] no tempo do trecho"""
    info = json.load(open(f'{pasta}/info.json')); p = [q for q in info['partes'] if bloco in q['cenas']][0]; j = json.load(open(f"{pasta}/{p['arquivo'].replace('.mp3', '.json')}")); x = le(f"{pasta}/{p['arquivo']}"); d = 4; a, b = x[::d], seg[::d]; n = 1 << int(np.ceil(np.log2(len(a) + len(b)))); cc = np.fft.irfft(np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n)), n); k = int(np.argmax(cc[:len(a)])); s0 = k * d / SR; al = j['alignment']; ini = al.get('character_start_times_seconds') or al['starts']; fim = al.get('character_end_times_seconds') or al['ends']; T = len(seg) / SR; o = []; dentro = False
    for c, u, v in zip(al['characters'], ini, fim):
        if c == '[': dentro = True
        if not dentro and v - s0 > -.25 and u - s0 < T + .25: o.append((c, u - s0, v - s0))
        if c == ']': dentro = False
    return o
def formas(seg, lt, fps=60, dur=None, forca=1.):
    """devolve dict de curvas (A, I, U, E, O, abre) com o tamanho do trecho"""
    T = dur or len(seg) / SR; n = int(T * fps) + 1; env = envelope(seg); ef = len(env) / (len(seg) / SR); db = 20 * np.log10(env + 1e-6); teto = np.percentile(db, 96); ab = np.clip((db - (teto - 30)) / 24, 0, 1); 
    # corrige o atraso do alinhamento: vogais batem com energia
    tt = np.arange(len(env)) / ef; v = np.zeros(len(env)); 
    for c, a, b in lt:
        if _base(c) in VOG: v[(tt >= a) & (tt < b)] = 1
    best, dl = -9, 0
    for q in np.arange(-.30, .31, .01): s = np.interp(tt - q, tt, v, left=0, right=0); r = np.corrcoef(s, ab)[0, 1]; (best, dl) = (r, q) if r > best else (best, dl)
    t = np.arange(n) / fps; o = {k: np.zeros(n) for k in 'AIUEO'}; fecha = np.zeros(n); ult = 'A'
    for i, (c, a, b) in enumerate(lt):
        a, b = a + dl, b + dl; q = _base(c); m = (t >= a - .5 / fps) & (t < max(b, a + 1 / fps)); 
        if q in VOG: ult = VOG[q]; o[ult][m] = 1
        elif q in 'mbp': fecha[m] = 1
        elif q in 'fv': o['I'][m] = .25; fecha[m] = .6
        elif q.isalpha():
            px = next((VOG[_base(z[0])] for z in lt[i + 1:i + 4] if _base(z[0]) in VOG), ult); o[px][m] = .45; o['I'][m] = np.maximum(o['I'][m], .18)
    from scipy.ndimage import gaussian_filter1d as g; e = np.interp(t, tt, ab); e = g(e, 1.0); r = {}
    for k in o: r[k] = g(o[k], 2.0) * (.25 + .75 * e) * (1 - .85 * g(fecha, 1.1)) * forca
    r['abre'] = e; r['atraso'] = dl; r['corr'] = best; return r

# ================================================================ boca nova: som por som (alinha.py) -> formas da boca desenhada (rosto.FALA)
import functools, hashlib
import alinha as Al, rosto as Rt
FORMA = dict(a='A', an='AN', e='E', eh='EH', en='E', i='I', o='O', oh='OH', on='O', u='U', un='U', w='U', j='I', p='M', b='M', m='M', f='F', v='F', s='S', z='S', S='CH', Z='CH', tS='CH', dZ='CH', t='S', d='S', n='S', J='I', l='L', L='L', r='L', R='K', k='K', g='K')
FORMA['in'] = 'I'
#        quanto a consoante manda na boca (o resto vem das vogais vizinhas)
MANDA = dict(p=1., b=1., m=1., f=1., v=1., s=.80, z=.75, S=.95, Z=.92, tS=.92, dZ=.90, t=.62, d=.55, n=.58, J=.55, l=.55, L=.55, r=.34, R=.30, k=.36, g=.34)
@functools.lru_cache(None)
def _parte(arq, voz):
    c = arq.replace('.mp3', '.sons.json'); k = hashlib.md5(open(Al.MOD, 'rb').read()).hexdigest()[:8]
    if os.path.exists(c):
        j = json.load(open(c))
        if j['modelo'] == k: return [tuple(x) for x in j['sons']]
    f = Al.fones(arq, voz); json.dump(dict(modelo=k, sons=f), open(c, 'w')); return f
def sons_do_bloco(pasta, bloco, seg):
    info = json.load(open(f'{pasta}/info.json')); p = [q for q in info['partes'] if bloco in q['cenas']][0]; a = f"{pasta}/{p['arquivo']}"; x = le(a); d = 4; u, b = x[::d], seg[::d]; n = 1 << int(np.ceil(np.log2(len(u) + len(b)))); cc = np.fft.irfft(np.fft.rfft(u, n) * np.conj(np.fft.rfft(b, n)), n); s0 = int(np.argmax(cc[:len(u)])) * d / SR; T = len(seg) / SR; return [(f, max(0, i - s0), min(T, z - s0), w) for f, i, z, w in _parte(a, p.get('voz') or 'narrador') if z - s0 > .005 and i - s0 < T - .005]
def tom(seg, fps=100):
    """altura da voz (Hz) por autocorrelacao; 0 onde nao ha voz"""
    h = SR // fps; n = len(seg) // h; o = np.zeros(n); W = 640; x = np.pad(seg, (W // 2, W)); w = np.hanning(W)
    for i in range(n):
        q = x[i * h:i * h + W] * w; e = (q * q).sum()
        if e < 1e-3: continue
        F = np.fft.rfft(q, 1536); r = np.fft.irfft(np.abs(F) ** 2)[:320]; k = 45 + int(r[45:240].argmax())
        if r[k] > .32 * r[0]: o[i] = SR / k
    return o
def boca(seg, fo, fps=60, dur=None, forca=1., adianta=.022):
    """fo = [(som, ini, fim, palavra)]. Devolve dict(V = (quadros, 9) formas da boca, abre, enfase = [(t, forca)], palavras)"""
    from scipy.ndimage import gaussian_filter1d as g
    T = dur or len(seg) / SR; n = int(T * fps) + 1; env = envelope(seg); ef = len(env) / (len(seg) / SR); db = 20 * np.log10(env + 1e-6); teto = np.percentile(db, 95); ab = np.clip((db - (teto - 26)) / 24, 0, 1); em = lambda a, b: float(ab[int(a * ef):max(int(a * ef) + 1, int(b * ef))].mean()) if b > a else 0.
    fo = [list(x) for x in fo]; X_ = Rt.FALA['X']; ks = []  # (tempo, vetor)
    vog = [i for i, x in enumerate(fo) if x[0] in Al.VOGAIS]; f0 = tom(seg)
    def viz(i, s):
        """vogal vizinha (sem passar por silencio comprido)"""
        j = i + s
        while 0 <= j < len(fo):
            if fo[j][0] == 'sil' and fo[j][2] - fo[j][1] > .10: return None
            if fo[j][0] in Al.VOGAIS: return j
            j += s
        return None
    def vogal(i):
        f, a, b, w = fo[i]; v = Rt.FALA[FORMA[f]].copy(); e = em(a, b); d = b - a; k = (.52 + .58 * e) * np.clip(.50 + d / .13, .62, 1.12) * forca; v[1] *= min(1.1, .5 + .5 * k); v[2] *= k
        if v[2] < .16 and FORMA[f] in ('I', 'E'): v[0] *= .93 + .10 * e
        return v
    for i, (f, a, b, w) in enumerate(fo):
        d = b - a
        if f == 'sil':
            if d < .09: continue
            ks += [(a + min(.10, d * .45), X_), (b - min(.085, d * .40), X_)] if d > .16 else [((a + b) / 2, X_ * .6 + np.array([.14, .012, .03, .01, .4, .3, 0, 0, 0]) * .4)]; continue
        if f in Al.VOGAIS: v = vogal(i); m_ = .30 if d > .07 else .5; ks += [(a + d * m_, v), (b - d * .28, v)] if d > .07 else [((a + b) / 2, v)]; continue
        v = Rt.FALA[FORMA[f]].copy(); q = MANDA[f]; l, r = viz(i, -1), viz(i, 1); vs = [vogal(j) for j in (l, r) if j is not None]
        if vs:
            m_ = vs[-1] * .62 + vs[0] * .38 if len(vs) == 2 else vs[0] * .7 + X_ * .3; bico = m_[8]; u = m_.copy(); u[2] *= .62; u[1] *= .8; v = v * q + u * (1 - q)
            if f in 'ptkbdgmnszlr' and bico > .3: v[0] = v[0] * (1 - .30 * bico) + .09 * .30 * bico; v[8] = max(v[8], bico * .6)   # labio ja vai fazendo bico
        if f in ('p', 'b', 'm'): e_ = min(.012, d * .2); ks += [(a + e_, v), (b - min(.016, d * .25), v)]
        elif f in ('f', 'v', 'S', 'Z', 'tS', 'dZ', 's'): ks += [(a + d * .30, v), (b - d * .25, v)] if d > .06 else [((a + b) / 2, v)]
        else: ks.append(((a + b) / 2, v))
    ks = sorted(ks, key=lambda x: x[0]); tk = np.array([k[0] for k in ks]); VK = np.array([k[1] for k in ks]); 
    for i in range(1, len(tk)): tk[i] = max(tk[i], tk[i - 1] + .004)
    t = np.arange(n * 4) / (fps * 4) + adianta; i = np.clip(np.searchsorted(tk, t) - 1, 0, len(tk) - 2); u = np.clip((t - tk[i]) / (tk[i + 1] - tk[i]), 0, 1); u = u * u * (3 - 2 * u); V = VK[i] * (1 - u)[:, None] + VK[i + 1] * u[:, None]; V = g(V, .010 * fps * 4, axis=0, mode='nearest')[::4]
    # fechamento de verdade em p, b, m
    tq = np.arange(n) / fps + adianta
    for f, a, b, w in fo:
        if f in ('p', 'b', 'm'):
            c = (a + b) / 2; k = np.abs(tq - c) <= max(.5 / fps, (b - a) / 2 - .012); V[k, 1:3] *= .0
    # enfase: vogais que se destacam (energia, duracao, tom)
    q = []; 
    for j in vog:
        f, a, b, w = fo[j]
        if f in ('w', 'j'): continue
        z = f0[int(a * 100):max(int(a * 100) + 1, int(b * 100))]; z = z[z > 0]; q.append((a, b, em(a, b), b - a, float(np.log(np.median(z))) if len(z) else np.nan, w))
    en = []
    if len(q) > 2:
        A_ = np.array([x[:5] for x in q]); zs = lambda v: (v - np.nanmean(v)) / (np.nanstd(v) + 1e-6); s = 1.0 * zs(A_[:, 2]) + .8 * zs(np.minimum(A_[:, 3], .25)) + .8 * np.nan_to_num(zs(A_[:, 4])); s = np.clip((s + .2) / 3.2, 0, 1)
        en = [(float(x[0] + min(.05, x[3] * .4)), float(k)) for x, k in zip(q, s)]
    e = np.interp(np.arange(n) / fps, np.arange(len(env)) / ef, ab); return dict(V=V, abre=g(e, 1.), enfase=en, fones=[tuple(x) for x in fo], tom=f0)
