#!/usr/bin/env python3
"""acha os trechos colados (separados por silencio digital >= 25 ms) e mede o nivel nas pontas de cada trecho.
ponta alta = corte no meio de uma palavra. uso: checar_cortes.py voz.wav"""
import sys
import numpy as np
import soundfile as sf
v, sr = sf.read(sys.argv[1], dtype="float32")
if v.ndim > 1:
    v = v.mean(axis=1)
w = int(0.005 * sr)
n = len(v) // w
blk = np.abs(v[:n * w]).reshape(n, w).max(axis=1) < 1e-7      # janelas de 5 ms totalmente mudas
segs, k = [], 0
while k < n:
    if not blk[k]:
        j = k
        while j < n and not (blk[j:j + 5].all() if j + 5 <= n else blk[j]):
            j += 1
        segs.append((k * w, j * w))
        k = j
    k += 1
ruins = []
for s0, s1 in segs:
    if s1 - s0 < int(0.25 * sr):
        continue
    def nivel(a, b):
        x = v[a:b]
        return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    ini = nivel(s0 + int(0.014 * sr), s0 + int(0.040 * sr))
    fim = nivel(s1 - int(0.040 * sr), s1 - int(0.014 * sr))
    if ini > -40 or fim > -40:
        ruins.append((round(s0 / sr, 2), round(s1 / sr, 2), round(float(ini), 1), round(float(fim), 1)))
print(len(segs), "trechos;", len(ruins), "com ponta alta (>-40 dB):")
for r in ruins:
    print("  ", r)
