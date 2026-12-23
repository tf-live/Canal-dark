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
