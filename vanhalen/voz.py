"""Voz: iguala o volume frase por frase, corrige o timbre pelo que falta de verdade, segura o S e deixa a fala firme.
Vale para a narracao do ElevenLabs e para a fala que vem dentro do clipe (Ze Banana)."""
import numpy as np

from base import (SR, aplica_ms, ataque_solta, beiras, compressor, convolve, curva_fir, db, filtra, lin, limitador, lufs, rms_ms)
from scipy.ndimage import uniform_filter
from scipy.signal import firwin, sosfilt

# faixas de um terco de oitava
F3 = np.array([63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000, 12500, 16000.])
# espectro medio da fala (media de homens e mulheres, na linha do estudo de Byrne e outros, 1994; valores digitados de memoria,
# nao conferidos na tabela original), em dB, e o acerto de narracao:
# um pouco menos de caixa em 250 a 500 Hz e um pouco mais de clareza em 2 a 5 kHz
FALA = np.array([38.6, 43.5, 54.4, 57.7, 56.8, 60.2, 60.3, 59., 62.1, 62.1, 60.5, 56.8, 53.7, 53., 52., 48.7, 48.1, 46.8, 45.6, 44.5, 44.3, 43.7, 43.4, 41.3, 40.7])
NARRA = np.interp(np.log(F3), np.log([63, 200, 315, 450, 800, 1600, 2500, 4000, 6300, 16000]), [0, 0, -1, -1, 0, .5, 1.5, 1.5, 0, 0])
TRABALHO = -20.   # nivel da fala dentro da cadeia
SAIDA = -19.      # nivel da fala na mesa, medido em um canal; nos dois canais juntos da -16 LUFS


def _meio(L):
    q = (F3 >= 200) & (F3 <= 4000)
    return 10 * np.log10((10 ** (L[q] / 10)).sum())


def espectro_fala(x):
    """espectro medio so de quando alguem fala, em tercos de oitava, com a faixa da fala em 0 dB"""
    n = 4096
    k = (len(x) - n) // (n // 2)
    if k < 2:
        return None
    w = np.hanning(n)
    P = np.array([np.abs(np.fft.rfft(x[i * n // 2:i * n // 2 + n] * w)) ** 2 for i in range(k)])
    e = P.sum(1)
    P = P[e > np.percentile(e, 95) * 10 ** -2.5].mean(0)
    f = np.fft.rfftfreq(n, 1 / SR)
    L = 10 * np.log10(np.array([P[(f >= c / 2 ** (1 / 6)) & (f < c * 2 ** (1 / 6))].sum() + 1e-12 for c in F3]))
    return L - _meio(L)


def curva(x):
    """o que falta e o que sobra na voz, faixa por faixa, em dB. Correcao suave e com limite."""
    L = espectro_fala(x)
    if L is None:
        return np.zeros(len(F3))
    r = rms_ms(x, 30)
    seg = (r > np.percentile(r, 95) - 25).mean() * len(x) / SR
    d = FALA + NARRA - _meio(FALA) - L
    w = np.array([.25, .6, 1, .6, .25])
    d = np.convolve(np.pad(d, 2, "edge"), w / w.sum(), "valid")
    d = np.sign(d) * np.maximum(np.abs(d) - 1.5, 0)   # ate 1,5 dB e o jeito da pessoa: fica
    d *= np.interp(seg, [3, 20], [.6, .85])           # fala curta engana a medida: corrige menos
    d = np.clip(d, -7, 4.5)
    d = np.where(F3 <= 125, np.clip(d, -7, .5), d)    # nao inventa grave
    d = np.where(F3 >= 12500, np.minimum(d, 2), d)
    return d - np.average(d[(F3 >= 200) & (F3 <= 4000)])


def frases(x, pausa=.28, piso=-34.):
    """separa a fala nas pausas. Devolve [(inicio, fim)] em segundos."""
    r = rms_ms(x, 20)
    fala = r > np.percentile(r, 95) + piso
    k = int(pausa * 1000)
    ini = np.flatnonzero(np.diff(np.concatenate([[0], fala.astype(int)])) == 1)
    fim = np.flatnonzero(np.diff(np.concatenate([fala.astype(int), [0]])) == -1) + 1
    L = []
    for a, b in zip(ini, fim):
        if L and a - L[-1][1] < k:
            L[-1][1] = b
        else:
            L.append([a, b])
    return [(max(0, a - 15) / 1000, min(len(r), b + 40) / 1000) for a, b in L if b - a > 60]


def iguala(x, alvo=TRABALHO, forca=.8, solto=1.6, maximo=9.):
    """aproxima o volume das frases sem achatar a emocao: ate 1,6 dB de diferenca e interpretacao e fica como esta"""
    F = frases(x)
    if not F:
        return x, []
    g = np.zeros(len(x) // 48 + 1)
    L = []
    for a, b in F:
        t = x[int(a * SR):int(b * SR)]
        n = lufs(t) if len(t) > .5 * SR else float(np.percentile(rms_ms(t, 60), 85) - 1.5)
        L.append((a, b, n))
    longas = [n for a, b, n in L if b - a > .8] or [n for *_, n in L]
    base = float(np.median(longas))
    for i, (a, b, n) in enumerate(L):
        d = float(np.sign(base - n) * max(0., abs(base - n) - solto))
        k = np.clip((alvo - base) + d * (forca if b - a > .8 else forca * .6), -30, 30)
        k = np.clip(k, alvo - base - maximo, alvo - base + maximo)
        z = L[i + 1][0] if i + 1 < len(L) else len(x) / SR
        g[int((0 if i == 0 else a) * 1000):int(z * 1000) + 1] = k
    j = np.hanning(61)
    g = np.convolve(np.pad(g, 30, "edge"), j / j.sum(), "valid")
    return aplica_ms(x, g), L


def segura_s(x, folga=13., razao=4., maximo=9.):
    """abaixa so a faixa do S quando ele passa do ponto"""
    h = firwin(513, [5000, 10500], fs=SR, pass_zero=False).astype(np.float32)
    s = convolve(x, h)
    r = rms_ms(x, 20)
    v = np.percentile(r, 90)
    n = rms_ms(s, 5)
    d = np.clip((n - (v - folga)) * (1 - 1 / razao), 0, maximo)
    d = ataque_solta(np.maximum.reduce([d, np.roll(d, -1), np.roll(d, -2)]), 1.2, 45, 0.)
    return x - s + aplica_ms(s, -d), d


def respira(x, maximo=8.):
    """abaixa respiracao e ruido entre as palavras, sem cortar"""
    r = rms_ms(x, 25)
    v = np.percentile(r, 90)
    alvo = np.clip((v - 27 - r) * .8, 0, maximo)
    alvo = np.minimum.reduce([np.roll(alvo, -k) for k in (0, 15, 30)] + [np.roll(alvo, 25)])
    return aplica_ms(x, -ataque_solta(alvo, 60, 12, 0.))


def brilho(x, falta):
    """voz abafada: cria harmonicos novos acima de 5 kHz em vez de so subir ruido"""
    if falta <= 0:
        return x
    a = filtra(x, ("hp", 2600, .7), ("hp", 2600, .7))
    a = filtra(np.tanh(a * 14).astype(np.float32), ("hp", 5200, .7), ("hp", 5200, .7), ("lp", 12500, .7))
    return x + a * float(lin(min(falta, 10) - 34))


def tira_ruido(x, maximo=12.):
    """voz que veio dentro de um clipe: baixa o ruido parado (ar, chiado) que existe entre as palavras"""
    n, h = 2048, 512
    if len(x) < n * 6:
        return x
    w = np.hanning(n + 1)[:-1]
    y = np.pad(x, n)
    k = (len(y) - n) // h + 1
    S = np.fft.rfft(np.lib.stride_tricks.sliding_window_view(y, n)[::h][:k] * w, axis=1)
    m = np.abs(S)
    r = np.percentile(m, 8, axis=0)
    r = np.convolve(np.pad(r, 4, "edge"), np.ones(9) / 9, "valid") * 2.2
    g = np.clip((m - r) / (m + 1e-12), lin(-maximo), 1)
    g = uniform_filter(g, (3, 7))
    o = np.fft.irfft(S * g, axis=1) * w
    z = np.zeros((k - 1) * h + n)
    for i in range(k):
        z[i * h:i * h + n] += o[i]
    z /= 1.5
    return z[n:n + len(x)].astype(np.float32)


def so_fala(x, margem=.09, maximo=30.):
    """voz de clipe: fora das frases quase some tudo (clique, passo, pano). Esses sons a mesa refaz no lugar certo"""
    k = len(x) // 48 + 1
    g = np.ones(k)
    for a, b in frases(x):
        g[max(0, int((a - margem) * 1000)):int((b + margem * 1.6) * 1000)] = 0
    j = np.hanning(81)
    return aplica_ms(x, -maximo * np.convolve(np.pad(g, 40, "edge"), j / j.sum(), "valid"))


def gira(x):
    """a onda da voz costuma ter picos para um lado so. Um giro de fase deixa os dois lados iguais: mesmo som, pico menor."""
    f = 200.
    c = (np.tan(np.pi * f / SR) - 1) / (np.tan(np.pi * f / SR) + 1)
    y = sosfilt(np.repeat([[c, 1, 0, 1, c, 0]], 4, 0), x.astype(np.float64)).astype(np.float32)
    k = lambda q: np.percentile(np.abs(q), 99.98)
    return y if k(y) < k(x) * .9 else x


def trata(x, eq=None, relato=None):
    """cadeia inteira, voz mono. eq: curva ja medida para este personagem (dB em cada faixa de F3)."""
    if len(x) < SR * .15:
        return x
    x = filtra(x, ("hp", 72, .54), ("hp", 72, 1.31))
    x, _ = iguala(x)
    d = curva(x) if eq is None else eq
    x = convolve(x, curva_fir(F3, d))
    L = espectro_fala(x)
    if L is not None:
        alto = (F3 >= 8000) & (F3 <= 12500)
        x = brilho(x, float((FALA - _meio(FALA) - L)[alto].mean()) - 6)
    x, s = segura_s(x)
    x = respira(x)
    x = gira(x)
    n = rms_ms(x)
    n = n[n > np.percentile(n, 95) - 30]
    x, c1 = compressor(x, float(np.percentile(n, 62)), 1.6, 25, 260, 8)
    n = rms_ms(x, 3)
    x, c2 = compressor(x, float(np.percentile(n[n > np.percentile(n, 95) - 30], 90)), 4., 1.5, 60, 4)
    q = np.tanh(filtra(x, ("bp", 260, .4)) * 5).astype(np.float32) / 5   # corpo: um pouco de harmonico no medio grave
    x = x + .1 * (q - filtra(x, ("bp", 260, .4)))
    x = x * float(lin(SAIDA - lufs(x)))
    x, l = limitador(x, -5., 2.5, 60)
    x = x * float(lin(SAIDA - lufs(x)))
    if relato is not None:
        relato.update(eq=[round(float(v), 1) for v in d], s=round(float(np.percentile(s, 99)), 1), nivela=round(float(np.percentile(c1, 90)), 1), picos=round(float(np.percentile(c2, 99)), 1), limite=round(l, 1))
    return beiras(x, .004, .03)
