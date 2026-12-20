"""Efeitos sonoros sintetizados na hora (sem direitos autorais): pop, whoosh, batida de coracao, bipe, impacto, ding."""
import numpy as np

SR = 44100


def _env(n, ataque, decaimento):
    t = np.arange(n) / SR
    a = np.clip(t / ataque, 0, 1) if ataque > 0 else 1.0
    return a * np.exp(-t / decaimento)


def _sweep(n, f):
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def pop(tom=1.0):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    f = 900 * tom * np.exp(-t * 18) + 260 * tom
    return (0.55 * _sweep(n, f) * _env(n, 0.002, 0.035)).astype(np.float32)


def whoosh(dur=0.36, seed=7):
    n = int(dur * SR)
    x = np.random.default_rng(seed).standard_normal(n)
    u = np.arange(n) / n
    fc = 300 + 3600 * np.sin(np.pi * u) ** 2
    alpha = 1 - np.exp(-2 * np.pi * fc / SR)
    y = np.empty(n)
    acc = 0.0
    for i in range(n):
        acc += alpha[i] * (x[i] - acc)
        y[i] = acc
    y *= np.sin(np.pi * u) ** 1.5
    y /= np.max(np.abs(y)) + 1e-9
    return (0.32 * y).astype(np.float32)


def _batida():
    n = int(0.2 * SR)
    t = np.arange(n) / SR
    return 0.9 * _sweep(n, 70 * np.exp(-t * 8) + 45) * _env(n, 0.003, 0.06)


def coracao():
    a = _batida()
    gap = int(0.17 * SR)
    out = np.zeros(len(a) + gap)
    out[: len(a)] += a
    out[gap:] += 0.7 * a
    return out.astype(np.float32)


def bipe_reto(dur=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.08)
    return (0.18 * np.sin(2 * np.pi * 1000 * t) * env).astype(np.float32)


def impacto():
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    y = 0.8 * _sweep(n, 120 * np.exp(-t * 12) + 50) * _env(n, 0.002, 0.08)
    y += 0.25 * np.random.default_rng(3).standard_normal(n) * _env(n, 0.001, 0.015)
    return y.astype(np.float32)


def ding():
    n = int(1.3 * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 1318.5 * t) + 0.5 * np.sin(2 * np.pi * 2637 * t) + 0.2 * np.sin(2 * np.pi * 3955 * t)
    return (0.3 * y * np.exp(-t * 3.0)).astype(np.float32)


def mixar(eventos, duracao):
    """eventos: lista de (tempo_s, amostra, ganho). Devolve trilha float32 mono."""
    trilha = np.zeros(int((duracao + 2) * SR), np.float32)
    for t, amostra, ganho in eventos:
        i = int(max(0.0, t) * SR)
        j = min(len(trilha), i + len(amostra))
        trilha[i:j] += ganho * amostra[: j - i]
    trilha = np.tanh(trilha * 1.1) / 1.1
    return trilha[: int(duracao * SR)]


def notificacao():
    n = int(0.07 * SR)
    t = np.arange(n) / SR
    env = np.minimum(1, t / 0.004) * np.exp(-t * 30)
    a = np.sin(2 * np.pi * 880 * t) * env
    b = np.sin(2 * np.pi * 1320 * t) * env
    gap = np.zeros(int(0.03 * SR))
    return (0.45 * np.concatenate([a, gap, b])).astype(np.float32)


_NOTAS = {"G2": 98.0, "A2": 110.0, "C3": 130.81, "F2": 87.31, "G4": 392.0, "A4": 440.0, "B4": 493.88,
          "C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46, "G5": 783.99, "A5": 880.0}


def _sino(f, dur=1.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4)
         + 0.2 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 6) + 0.07 * np.sin(2 * np.pi * 4.2 * f * t) * np.exp(-t * 9))
    return (y * np.exp(-t * 3.2) * np.minimum(1, t / 0.004)).astype(np.float32)


def _pad(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.4)
    y = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 1.5 * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    return (0.25 * y * env).astype(np.float32)


def caixinha_de_musica(duracao, bpm=92):
    """Trilha original (melodia propria, sem direitos de terceiros): caixinha de musica + base suave."""
    mel = ["E5", "G5", "C5", "G5", "D5", "G5", "B4", "G5", "C5", "E5", "A4", "E5", "B4", "E5", "G4", "B4",
           "F5", "A5", "C5", "A5", "E5", "G5", "C5", "G5", "D5", "F5", "B4", "D5", "G4", "B4", "D5", "G5"]
    baixo = ["C3", "A2", "F2", "G2"]
    colcheia = 60 / bpm / 2
    ciclo = len(mel) * colcheia
    n = int((duracao + 2) * SR)
    trilha = np.zeros(n, np.float32)
    t0 = 0.0
    while t0 < duracao + 1:
        for k, nota in enumerate(mel):
            i = int((t0 + k * colcheia) * SR)
            if i >= n:
                break
            s = _sino(_NOTAS[nota]) * (0.55 if k % 2 else 0.75)
            j = min(n, i + len(s))
            trilha[i:j] += s[: j - i]
        for b, nota in enumerate(baixo):
            i = int((t0 + b * 8 * colcheia) * SR)
            if i >= n:
                break
            s = _pad(_NOTAS[nota], 8 * colcheia)
            j = min(n, i + len(s))
            trilha[i:j] += s[: j - i]
        t0 += ciclo
    trilha = trilha[: int(duracao * SR)]
    m = np.max(np.abs(trilha)) + 1e-9
    trilha = trilha / m * 0.5
    fade = int(1.5 * SR)
    trilha[:fade] *= np.linspace(0, 1, fade)
    trilha[-2 * fade:] *= np.linspace(1, 0, 2 * fade)
    return trilha.astype(np.float32)


def toc(seed=0):
    """batida seca de madeira (bastao no tronco)"""
    rng = np.random.default_rng(seed)
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    corpo = (np.sin(2 * np.pi * 520 * t) * 0.7 + np.sin(2 * np.pi * 1180 * t) * 0.35) * np.exp(-t * 38)
    ruido = rng.standard_normal(n) * np.exp(-t * 120) * 0.5
    ruido = np.convolve(ruido, np.ones(6) / 6, mode="same")
    x = corpo + ruido
    return (x / np.max(np.abs(x)) * 0.9).astype(np.float32)
