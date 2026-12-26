"""Envelope da voz (100 por segundo, 0 a 1) para a boca dos personagens abrir no volume real da fala.
Uso: python3 envelope_voz.py voz.wav saida.npy"""
import sys
import wave

import numpy as np

FPS = 100


def calcular(caminho_wav):
    w = wave.open(caminho_wav)
    sr, nc, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
    dados = w.readframes(w.getnframes())
    w.close()
    x = np.frombuffer(dados, dtype=np.int16 if sw == 2 else np.int32).astype(np.float32)
    if nc > 1:
        x = x.reshape(-1, nc).mean(axis=1)
    x /= 32768.0 if sw == 2 else 2147483648.0
    hop = sr // FPS
    jan = int(sr * 0.025)
    n = len(x) // hop
    pad = np.concatenate([np.zeros(jan // 2, np.float32), x, np.zeros(jan, np.float32)])
    q = np.cumsum(np.concatenate([[0.0], pad.astype(np.float64) ** 2]))
    ini = np.arange(n) * hop
    rms = np.sqrt(np.maximum(0.0, (q[ini + jan] - q[ini]) / jan))
    db = 20 * np.log10(rms + 1e-6)
    fala = db[db > -50]
    topo = np.percentile(fala, 97) if len(fala) else -12.0
    v = np.clip((db - (topo - 30.0)) / 26.0, 0.0, 1.0) ** 0.85
    # abre rapido, fecha um pouco mais devagar (boca nao "pisca")
    out = np.zeros_like(v)
    a = 0.0
    for i, s in enumerate(v):
        a += (s - a) * (0.65 if s > a else 0.30)
        out[i] = a
    return out.astype(np.float32)


if __name__ == "__main__":
    env = calcular(sys.argv[1])
    np.save(sys.argv[2], env)
    print(f"envelope: {len(env) / FPS:.1f}s, media {env.mean():.3f}, acima de 0.1: {np.mean(env > 0.1) * 100:.0f}%")
