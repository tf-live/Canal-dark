#!/usr/bin/env python3
"""Monta um Short a partir de blocos do video longo, reaproveitando a mesma narracao (sem gastar credito).
uso: cortar_short.py roteiro.json tempos.json narracao.wav "0,22,23,24" saida_prefixo [texto_cartao_final]
Gera <prefixo>_roteiro.json, <prefixo>_tempos.json e <prefixo>_narracao.wav."""
import json
import subprocess
import sys

import numpy as np
import soundfile as sf

rot_p, tem_p, wav, blocos_txt, pref = sys.argv[1:6]
cartao = sys.argv[6] if len(sys.argv) > 6 else "VÍDEO COMPLETO NO CANAL"
roteiro = json.load(open(rot_p, encoding="utf-8"))
pal = json.load(open(tem_p, encoding="utf-8"))["palavras"]
blocos = [int(x) for x in blocos_txt.split(",")]
audio, sr = sf.read(wav, dtype="float32")
if audio.ndim > 1:
    audio = audio.mean(axis=1)
pedacos, novas, cenas, t = [], [], [], 0.25
pedacos.append(np.zeros(int(0.25 * sr), np.float32))
for k, b in enumerate(blocos):
    ps = [p for p in pal if p["cena"] == b]
    a, z = max(0.0, ps[0]["ini"] - 0.06), ps[-1]["fim"] + 0.12
    seg = audio[int(a * sr): int(z * sr)]
    for p in ps:
        novas.append({"w": p["w"], "cena": k, "ini": round(t + p["ini"] - a, 3), "fim": round(t + p["fim"] - a, 3)})
    pedacos += [seg, np.zeros(int(0.32 * sr), np.float32)]
    t += len(seg) / sr + 0.32
    c = dict(roteiro["cenas"][b])
    c["secao"] = None if k else "inicio"
    cenas.append(c)
sf.write(pref + "_narracao.wav", np.concatenate(pedacos), sr)
json.dump({"duracao_audio": t, "palavras": novas}, open(pref + "_tempos.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump({"titulo": roteiro.get("titulo"), "formato": "vertical", "cenas": cenas,
           "fim_card": {"texto": cartao, "duracao": 2.4, "cor": "#ff3b3b"}},
          open(pref + "_roteiro.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"short com {len(blocos)} blocos, {t + 2.8:.1f}s")
