#!/usr/bin/env python3
"""Voz-guia (Kokoro, gratis) so para marcar o ritmo da previa. Nao vai no video final.
uso: voz_guia.py modelo.onnx voices.bin roteiro.json saida.wav
Grava tambem saida.frases.json com o inicio real de cada frase (para testar o alinhamento)."""
import json
import re
import sys

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

model, voices, rot_path, saida = sys.argv[1:5]
roteiro = json.load(open(rot_path, encoding="utf-8"))
k = Kokoro(model, voices)
sr = 24000
partes, frases, t = [], [], 0.0
for cena in roteiro["cenas"]:
    texto = re.sub(r"\[[^\]]*\]", " ", cena["fala"])
    for frase in re.split(r"(?<=[.!?])\s+", texto.strip()):
        s, sr = k.create(frase, voice="pm_alex", speed=1.0, lang="pt-br")
        idx = np.where(np.abs(s) > 0.008)[0]
        s = s[max(0, idx[0] - 240): idx[-1] + 1200].astype(np.float32)
        frases.append({"frase": frase, "ini": round(t, 3)})
        pausa = 0.32
        partes += [s, np.zeros(int(pausa * sr), np.float32)]
        t += len(s) / sr + pausa
audio = np.concatenate(partes)
sf.write(saida, audio, sr)
json.dump(frases, open(saida + ".frases.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"voz-guia: {len(audio)/sr:.1f}s, {len(frases)} frases")
