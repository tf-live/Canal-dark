"""Caixa de ferramentas da mesa do VanHalen: ler, filtrar, medir, comprimir, limitar e dar sala ao som.
So usa numpy, scipy, soundfile e ffmpeg. Tudo em 48 kHz, estereo, float32."""
import os
import subprocess

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, minimum_filter1d
from scipy.signal import firwin, oaconvolve, resample_poly, sosfilt

SR = 48000
AQUI = os.path.dirname(os.path.abspath(__file__))
ACERVO = os.environ.get("VANHALEN_ACERVO") or os.path.join(AQUI, "acervo")


# ---------- numeros ----------
def db(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-9))


def lin(d):
    return 10 ** (np.asarray(d, dtype=np.float64) / 20)


# ---------- ler e gravar ----------
def le(arq, mono=False):
    """le qualquer arquivo com som (wav, ogg, mp3, mp4) em 48 kHz"""
    if arq.lower().endswith((".wav", ".ogg", ".flac")):
        x, sr = sf.read(arq, dtype="float32", always_2d=True)
        if sr == SR:
            x = x if x.shape[1] == 2 else np.repeat(x[:, :1], 2, 1)
            return x.mean(1) if mono else x
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-vn", "-af", "aresample=48000:filter_size=64:phase_shift=10:cutoff=0.97",
                        "-ac", "1" if mono else "2", "-f", "f32le", "-"], capture_output=True)
    if p.returncode:
        raise RuntimeError(f"nao consegui ler {arq}: {p.stderr.decode()[:300]}")
    x = np.frombuffer(p.stdout, np.float32).copy()
    return x if mono else x.reshape(-1, 2)


def grava(arq, x, bits=24):
    os.makedirs(os.path.dirname(os.path.abspath(arq)), exist_ok=True)
    sf.write(arq, x, SR, subtype=f"PCM_{bits}")


def duracao(arq, faixa="v:0"):
    """duracao em segundos da faixa pedida; sem ela, a do arquivo"""
    for alvo in (["-select_streams", faixa, "-show_entries", "stream=duration"], ["-show_entries", "format=duration"]):
        r = subprocess.run(["ffprobe", "-v", "error", *alvo, "-of", "csv=p=0", arq], capture_output=True, text=True).stdout.strip().strip(",")
        try:
            return float(r.split("\n")[0])
        except ValueError:
            pass
    raise RuntimeError(f"sem duracao: {arq}")


# ---------- filtros ----------
def biquad(tipo, f, q=.7071, g=0.):
    w = 2 * np.pi * min(f, SR * .49) / SR
    c, s = np.cos(w), np.sin(w)
    al, A = s / (2 * q), 10 ** (g / 40)
    r = 2 * np.sqrt(A) * al
    if tipo == "hp":
        b, a = [(1 + c) / 2, -(1 + c), (1 + c) / 2], [1 + al, -2 * c, 1 - al]
    elif tipo == "lp":
        b, a = [(1 - c) / 2, 1 - c, (1 - c) / 2], [1 + al, -2 * c, 1 - al]
    elif tipo == "bp":
        b, a = [al, 0, -al], [1 + al, -2 * c, 1 - al]
    elif tipo == "pico":
        b, a = [1 + al * A, -2 * c, 1 - al * A], [1 + al / A, -2 * c, 1 - al / A]
    elif tipo == "grave":
        b = [A * ((A + 1) - (A - 1) * c + r), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - r)]
        a = [(A + 1) + (A - 1) * c + r, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - r]
    elif tipo == "agudo":
        b = [A * ((A + 1) + (A - 1) * c + r), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - r)]
        a = [(A + 1) - (A - 1) * c + r, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - r]
    else:
        raise ValueError(tipo)
    return np.array([[*b, *a]]) / a[0]


def filtra(x, *seq):
    """seq de tuplas (tipo, frequencia, q, ganho). Processa em blocos para caber na memoria."""
    sos = np.vstack([biquad(*s) for s in seq])
    y = np.empty_like(x, dtype=np.float32)
    zi = np.zeros((len(sos), 2) + x.shape[1:])
    for i in range(0, len(x), 1 << 20):
        y[i:i + (1 << 20)], zi = sosfilt(sos, x[i:i + (1 << 20)].astype(np.float64), axis=0, zi=zi)
    return y


def convolve(x, h):
    """convolucao em blocos, sem mudar o tamanho nem atrasar"""
    m = len(h) // 2
    y = np.zeros_like(x, dtype=np.float32)
    B = 1 << 21
    for i in range(0, len(x), B):
        a, z = max(0, i - len(h)), min(len(x), i + B + len(h))
        t = oaconvolve(x[a:z], h[:, None] if x.ndim > 1 else h, mode="full", axes=0)[m:]
        n = min(B, len(x) - i)
        y[i:i + n] = t[i - a:i - a + n]
    return y


def grave_linear(x, f, n=4801):
    """parte grave de x, sem torcer a fase; x menos ela da o resto exato"""
    return convolve(x, firwin(n, f, fs=SR, window="blackman").astype(np.float32))


def curva_fir(freqs, ganhos_db, n=4097):
    """filtro de fase linear que segue uma curva de ganho suave"""
    N = 1 << 15
    f = np.fft.rfftfreq(N, 1 / SR)
    g = lin(np.interp(np.log(np.maximum(f, 10)), np.log(freqs), ganhos_db))
    h = np.roll(np.fft.irfft(g), n // 2)[:n] * np.blackman(n)
    return h.astype(np.float32)


# ---------- medir ----------
_K = np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585],
               [1, -2, 1, 1, -1.99004745483398, .99007225036621]])


def _k_blocos(x, passo=.1):
    """energia ponderada K a cada 100 ms, somando os canais"""
    x = x[:, None] if x.ndim == 1 else x
    h = int(passo * SR)
    k = len(x) // h
    e = np.empty(k)
    zi = np.zeros((2, 2, x.shape[1]))
    B = h * 200
    for i in range(0, k * h, B):
        y, zi = sosfilt(_K, x[i:min(i + B, k * h)].astype(np.float64), axis=0, zi=zi)
        e[i // h:i // h + len(y) // h] = (y ** 2).reshape(-1, h, x.shape[1]).mean(1).sum(1)
    return e


def _janela(e, n):
    if len(e) < n:
        return np.array([e.mean()]) if len(e) else np.array([1e-12])
    c = np.concatenate([[0], np.cumsum(e)])
    return (c[n:] - c[:-n]) / n


def _L(e):
    return -.691 + 10 * np.log10(np.maximum(e, 1e-12))


def lufs(x):
    """volume percebido do trecho todo (ITU-R BS.1770-4). Mono conta como um canal so."""
    e = _janela(_k_blocos(x), 4)
    e1 = e[_L(e) > -70]
    if not len(e1):
        return -99.
    e2 = e1[_L(e1) > _L(e1.mean()) - 10]
    return float(_L(e2.mean()))


def lra(x):
    """quanto o volume respira, em LU (EBU Tech 3342)"""
    s = _janela(_k_blocos(x), 30)
    L = _L(s)
    q = L > -70
    if not q.any():
        return 0.
    q &= L > _L(s[q].mean()) - 20
    a, b = np.percentile(L[q], [10, 95])
    return float(b - a)


def nivel_curto(x, jan=.4):
    """nivel K em cada 100 ms, com janela de jan segundos"""
    return _L(_janela(_k_blocos(x), max(1, round(jan * 10))))


def _pico4(x):
    """maior pico entre as amostras (4x), por amostra e juntando os canais"""
    x = x[:, None] if x.ndim == 1 else x
    y = np.empty(len(x), np.float32)
    B = 1 << 19
    for i in range(0, len(x), B):
        a, z = max(0, i - 64), min(len(x), i + B + 64)
        t = np.abs(resample_poly(x[a:z], 4, 1, axis=0)).max(1)
        t = t[:(z - a) * 4].reshape(z - a, 4).max(1)
        n = min(B, len(x) - i)
        y[i:i + n] = t[i - a:i - a + n]
    return y


def pico_real(x):
    return float(db(_pico4(x).max())) if len(x) else -99.


def rms_ms(x, jan=8):
    """nivel em dB a cada 1 ms, com janela de jan ms"""
    x = x if x.ndim == 1 else np.sqrt((x ** 2).mean(1))
    k = len(x) // 48
    p = (x[:k * 48].reshape(k, 48) ** 2).mean(1).astype(np.float64)
    w = np.ones(jan) / jan
    return 10 * np.log10(np.convolve(p, w, "same") + 1e-12)


# ---------- dinamica ----------
def ataque_solta(alvo, ataque, solta, inicio=None):
    """segue a curva alvo (um valor por ms) subindo no tempo de ataque e descendo no de soltura, ambos em ms"""
    ka, ks = 1 - np.exp(-1 / max(ataque, .01)), 1 - np.exp(-1 / max(solta, .01))
    v = float(alvo[0] if inicio is None else inicio)
    y = np.empty(len(alvo))
    for i, a in enumerate(alvo.tolist()):
        v += (a - v) * (ka if a > v else ks)
        y[i] = v
    return y


def aplica_ms(x, ganho_db):
    """aplica uma curva de ganho em dB (um valor por ms)"""
    g = lin(ganho_db).astype(np.float32)
    t = np.arange(len(g)) * 48 + 24
    y = np.empty_like(x, dtype=np.float32)
    B = 1 << 20
    for i in range(0, len(x), B):
        n = min(B, len(x) - i)
        k = np.interp(np.arange(i, i + n), t, g).astype(np.float32)
        y[i:i + n] = x[i:i + n] * (k[:, None] if x.ndim > 1 else k)
    return y


def compressor(x, limiar, razao, ataque, solta, joelho=6., lado=None, maximo=24.):
    """devolve (som comprimido, reducao em dB por ms). lado: som que comanda"""
    n = rms_ms(x if lado is None else lado)
    d = n - limiar
    r = np.where(d <= -joelho / 2, 0., np.where(d >= joelho / 2, d * (1 - 1 / razao), (1 - 1 / razao) * (d + joelho / 2) ** 2 / (2 * joelho)))
    r = ataque_solta(np.minimum(r, maximo), ataque, solta, 0.)
    return aplica_ms(x, -r), r


def limitador(x, teto=-1.5, olha=4., solta=90.):
    """segura o pico real sem raspar: ve o pico chegando olha ms antes. Devolve (som, reducao maxima em dB)."""
    T, B = lin(teto - .05), 24
    p = _pico4(x)
    k = -(-len(p) // B)
    m = np.pad(p, (0, k * B - len(p))).reshape(k, B).max(1)
    alvo = np.minimum(1., T / np.maximum(m, 1e-9))
    j = int(olha * SR / 1000 / B)
    alvo = minimum_filter1d(alvo, 2 * j + 1)
    c = 1 - np.exp(-B / (solta * SR / 1000))
    g, v = np.empty(k), 1.
    for i, a in enumerate(alvo.tolist()):
        v = a if a < v else v + (a - v) * c
        g[i] = v
    w = np.hanning(j + 2)[1:-1]
    g = np.convolve(np.pad(g, (len(w), len(w)), "edge"), w / w.sum(), "same")[len(w):-len(w)]
    g = np.minimum(g, minimum_filter1d(np.minimum(1., T / np.maximum(m, 1e-9)), 3))
    y = np.empty_like(x, dtype=np.float32)
    t = np.arange(k) * B + B / 2
    for i in range(0, len(x), 1 << 20):
        n = min(1 << 20, len(x) - i)
        q = np.interp(np.arange(i, i + n), t, g).astype(np.float32)
        y[i:i + n] = x[i:i + n] * (q[:, None] if x.ndim > 1 else q)
    return y, float(-db(g.min()))


# ---------- posicao ----------
def poe(pista, x, t, ganho=1.):
    """soma x na pista a partir do segundo t"""
    i = int(round(t * SR))
    a = max(0, -i)
    n = min(len(x) - a, len(pista) - max(i, 0))
    if n > 0:
        i = max(i, 0)
        pista[i:i + n] += x[a:a + n] * ganho


def pan(x, p):
    """p de -1 (esquerda) a 1 (direita), sem mudar o volume"""
    if not p:
        return x
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4
    e, d = np.sqrt(2) * np.cos(a), np.sqrt(2) * np.sin(a)
    if x.ndim == 1:
        return np.stack([x * e, x * d], 1).astype(np.float32)
    m = x.mean(1)
    s = 1 - abs(p)
    return np.stack([(m + (x[:, 0] - m) * s) * e, (m + (x[:, 1] - m) * s) * d], 1).astype(np.float32)


def beiras(x, entra=.005, sai=.02):
    """entrada e saida suaves, para nao estalar"""
    x = x.copy()
    a, s = min(int(entra * SR), len(x) // 2), min(int(sai * SR), len(x) // 2)
    f = (lambda r: r[:, None]) if x.ndim > 1 else (lambda r: r)
    if a > 1:
        x[:a] *= f(np.sin(np.linspace(0, np.pi / 2, a)) ** 2).astype(np.float32)
    if s > 1:
        x[-s:] *= f(np.cos(np.linspace(0, np.pi / 2, s)) ** 2).astype(np.float32)
    return x


# ---------- salas ----------
# medidas em metros, absorcao por faixa (grave, medio, agudo), tempo de reverberacao por faixa, distancia de quem fala
SALAS = {
    "estudio": ((4, 3.2, 2.6), (.5, .7, .8), (.18, .14, .1), 1.),
    "quarto": ((4.2, 3.4, 2.7), (.25, .4, .55), (.45, .35, .25), 1.4),
    "sala": ((6.5, 5, 2.9), (.18, .28, .4), (.65, .55, .38), 1.8),
    "escritorio": ((9, 7, 3), (.2, .35, .5), (.6, .5, .35), 2.),
    "corredor": ((14, 2.4, 3), (.08, .1, .2), (1.2, 1.1, .7), 3.),
    "bastidor": ((12, 9, 5), (.2, .3, .45), (1., .85, .55), 2.2),
    "saguao": ((26, 16, 7), (.1, .12, .25), (1.9, 1.7, 1.), 4.),
    "auditorio": ((30, 20, 10), (.2, .3, .45), (1.6, 1.3, .8), 5.),
    "galpao": ((40, 25, 11), (.08, .1, .2), (3., 2.6, 1.3), 6.),
    "igreja": ((45, 20, 18), (.05, .06, .16), (4.6, 3.8, 1.9), 7.),
    "caverna": ((18, 9, 8), (.04, .07, .2), (3.2, 2.6, 1.), 4.),
    "palacio": ((24, 14, 9), (.06, .08, .2), (2.8, 2.3, 1.2), 4.),
    "concerto": ((34, 22, 16), (.16, .2, .32), (2.3, 2., 1.25), 9.),
}
_IR = {}


def _faixas(x):
    lo = np.apply_along_axis(lambda c: oaconvolve(c, firwin(1025, 400, fs=SR), "same"), 0, x)
    hi = x - np.apply_along_axis(lambda c: oaconvolve(c, firwin(513, 3000, fs=SR), "same"), 0, x)
    return lo, x - lo - hi, hi


def resposta(nome):
    """resposta de impulso estereo: primeiras reflexoes calculadas pela geometria da sala, cauda difusa por faixa"""
    if nome in _IR:
        return _IR[nome]
    if nome in ("rua", "floresta", "praia"):
        return _IR.setdefault(nome, _ar_livre(nome))
    (X, Y, Z), ab, rt, dist = SALAS[nome]
    rng = np.random.default_rng(sum(map(ord, nome)))
    n = int((max(rt) * 1.15 + .05) * SR)
    fonte = np.array([X * .5, Y * .46, 1.6])
    mics = [np.array([min(X * .5 + dist, X - .3), Y * .46 + s, 1.5]) for s in (-.12 - dist * .03, .12 + dist * .03)]
    N = 7
    g = np.arange(-N, N + 1)
    out = np.zeros((n, 2, 3))
    for c, m in enumerate(mics):
        for u in (0, 1):
            for v in (0, 1):
                for w in (0, 1):
                    ix, iy, iz = np.meshgrid(g, g, g, indexing="ij")
                    p = np.stack([(1 - 2 * u) * fonte[0] + 2 * ix * X, (1 - 2 * v) * fonte[1] + 2 * iy * Y, (1 - 2 * w) * fonte[2] + 2 * iz * Z], -1) - m
                    d = np.sqrt((p ** 2).sum(-1)).ravel()
                    nr = (np.abs(ix - u) + np.abs(ix) + np.abs(iy - v) + np.abs(iy) + np.abs(iz - w) + np.abs(iz)).ravel()
                    q = (nr > 0) & (d < 343 * .09)
                    i = np.minimum((d[q] / 343 * SR + rng.uniform(-6, 6, q.sum())).astype(int).clip(0), n - 1)
                    for b in range(3):
                        np.add.at(out[:, c, b], i, (1 - ab[b]) ** (nr[q] / 2) / d[q] * rng.choice([1, 1, 1, -1], q.sum()))
    d0 = np.linalg.norm(fonte - mics[0]) / 343
    t = np.arange(n) / SR
    ruido = rng.normal(size=(n, 2))
    F = _faixas(ruido)
    ir = np.zeros((n, 2))
    mix = .035 + X / 343
    sobe = np.clip((t - d0 - mix * .35) / mix, 0, 1) ** 1.5
    for b in range(3):
        e = _faixas(out[:, :, b])[b]
        cauda = F[b] * (np.exp(-6.91 * t / rt[b]) * sobe)[:, None]
        ref = np.sqrt((e[: int((d0 + mix * 1.6) * SR)] ** 2).sum() + 1e-12)
        ir += e * np.exp(-6.91 * t / rt[b])[:, None] + cauda * ref * .9 / np.sqrt((cauda ** 2).sum() + 1e-12) * np.sqrt(max(rt[b], .15) / .6)
    ir = ir[int(d0 * SR):]
    ir = np.apply_along_axis(lambda c: sosfilt(biquad("hp", 90), c), 0, ir)
    ir /= np.sqrt((ir ** 2).sum() / 2)
    f = int(.05 * SR)
    ir[-f:] *= np.linspace(1, 0, f)[:, None]
    return _IR.setdefault(nome, ir.astype(np.float32))


def _ar_livre(nome):
    """fora de casa quase nao ha sala: poucas reflexoes soltas e moles"""
    rng = np.random.default_rng(len(nome))
    dur, qt, lp, ini = {"rua": (.7, 46, 3800, .022), "floresta": (.9, 140, 2600, .03), "praia": (.35, 14, 2200, .03)}[nome]
    n = int(dur * SR)
    ir = np.zeros((n, 2))
    for c in range(2):
        t = ini + rng.exponential(dur / 4.5, qt)
        t = t[t < dur - .02]
        np.add.at(ir[:, c], (t * SR).astype(int), rng.normal(size=len(t)) * np.exp(-t * 6.2 / dur))
    if nome == "rua":
        for c, t in ((0, .061), (1, .083), (0, .131), (1, .148)):
            ir[int(t * SR), c] += 1.6 * np.exp(-t * 7)
    ir = np.apply_along_axis(lambda c: sosfilt(np.vstack([biquad("lp", lp), biquad("hp", 180)]), c), 0, ir)
    return (ir / np.sqrt((ir ** 2).sum() / 2)).astype(np.float32)


def na_sala(x, nome, molhado):
    """soma a sala ao som. molhado em dB em relacao ao som direto. O som ganha a cauda no fim."""
    x = np.repeat(x[:, None], 2, 1) if x.ndim == 1 else x
    if not nome or molhado is None:
        return x
    ir = resposta(nome)
    m = x.mean(1)
    w = np.stack([oaconvolve(m, ir[:, c]) for c in (0, 1)], 1).astype(np.float32)
    w *= lin(molhado)
    w[:len(x)] += x
    return w


def molha(x, ir):
    """so o som da sala (sem o direto), do tamanho de x, em blocos"""
    y = np.zeros_like(x, dtype=np.float32)
    B = 1 << 20
    for i in range(0, len(x), B):
        for c in (0, 1):
            t = oaconvolve(x[i:i + B, c], ir[:, c]).astype(np.float32)
            n = min(len(t), len(x) - i)
            y[i:i + n, c] += t[:n]
    return y
