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
