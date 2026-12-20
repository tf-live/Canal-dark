#!/usr/bin/env python3
"""Curadoria do audio de um Short cortado: confere cada corte por dois caminhos independentes.
1) energia medida direto no audio original (+-30 ms do corte tem de ser silencio);
2) a transcricao da voz (whisper, feita na fabrica): nenhuma palavra pode atravessar um corte.
Tambem confere que nenhum trecho se repete. Sai com erro se algo falhar.
uso: conferir_cortes.py narracao_original.wav pasta_narracoes prefixo_short [prefixo_short ...]"""
import glob
import json
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

wav, pasta = sys.argv[1], sys.argv[2]
x, sr = sf.read(wav, dtype="float32")
x = x.astype(np.float64) if x.ndim == 1 else x.mean(axis=1).astype(np.float64)
ref = np.percentile([np.sqrt(np.mean(x[i:i + 882] ** 2)) for i in range(0, len(x) - 882, 441)], 75)


def db(a, b):
    s = x[max(0, int(a * sr)):max(1, int(b * sr))]
    return 20 * np.log10(np.sqrt(np.mean(s ** 2)) / ref + 1e-12)


# palavras da transcricao no tempo da narracao inteira (partes emendadas na ordem)
palavras, desloc = [], 0.0
for mp3 in sorted(glob.glob(f"{pasta}/parte_*.mp3")):
    tr = json.load(open(mp3[:-4] + ".transcricao.json", encoding="utf-8"))
    for s in tr["segmentos"]:
        for w in s["palavras"]:
            palavras.append((desloc + w["ini"], desloc + w["fim"], w["w"].strip()))
    desloc += float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3],
                                   capture_output=True, text=True).stdout)

falhas = 0
for pref in sys.argv[3:]:
    cortes = [tuple(map(float, re.findall(r"corte ([\d.]+)s -> ([\d.]+)s", l)[0]))
              for l in open(pref + "_cortes.txt", encoding="utf-8") if "corte" in l]
    print(f"== {pref}")
    for i, (a, z) in enumerate(cortes):
        if i and a <= cortes[i - 1][1]:
            print(f"  FALHA: trecho {i + 1} repete audio do anterior"); falhas += 1
        for c, lado in ((a, "inicio"), (z, "fim")):
            if (lado == "inicio" and c == 0.0) or (lado == "fim" and c >= len(x) / sr - 0.01):
                continue
            nivel = db(c - 0.03, c + 0.03)
            cruza = [w[2] for w in palavras if w[0] + 0.03 < c < w[1] - 0.03]
            ok = nivel < -26 and not cruza
            falhas += not ok
            print(f"  {lado:6s} {c:8.3f}s: {nivel:6.1f} dB {'(silencio)' if nivel < -26 else '(TEM VOZ)'}"
                  f" | palavra atravessando: {', '.join(cruza) if cruza else 'nenhuma'} {'OK' if ok else 'FALHA'}")
        dentro = [w[2] for w in palavras if w[0] >= a - 0.1 and w[1] <= z + 0.1]
        print(f"         trecho: \"{' '.join(dentro[:4])} ... {' '.join(dentro[-4:])}\"")
print("TUDO CERTO" if not falhas else f"{falhas} PROBLEMA(S)")
sys.exit(1 if falhas else 0)
