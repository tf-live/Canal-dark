#!/usr/bin/env python3
"""folha de conferencia: 2 quadros por plano (480x270), 4 por linha, 8 linhas por pagina.
uso: folha_jan.py cenas roteiro.json tempos.json pasta [planos 3,4,10]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np
import render_jan as RJ
import anime as AN

cenas, rot_p, tem_p, pasta = sys.argv[1:5]
sel = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
RJ.carregar(cenas)
rot, tempos = json.load(open(rot_p)), json.load(open(tem_p))
env = os.path.join(os.path.dirname(os.path.abspath(tem_p)), "envelope_voz.npy")
if os.path.exists(env):
    AN.carregar_envelope(env)
m = RJ.Motor(rot, tempos)
print(len(m.planos), "planos")
os.makedirs(pasta, exist_ok=True)
imgs, rots = [], []
for k, p in enumerate(m.planos):
    if sel and k not in sel:
        continue
    for u in (0.4, 0.9):
        t = p["t0"] + (p["t1"] - p["t0"]) * u
        im = cv2.resize(m.quadro(t, int(t * 30)), (480, 270), interpolation=cv2.INTER_AREA)
        cv2.putText(im, f"{k} {p['nome'][2:]} {t:.1f}", (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 4)
        cv2.putText(im, f"{k} {p['nome'][2:]} {t:.1f}", (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 1)
        imgs.append(im)
for pg in range(0, len(imgs), 32):
    lote = imgs[pg:pg + 32]
    while len(lote) % 4:
        lote.append(np.zeros_like(lote[0]))
    cv2.imwrite(os.path.join(pasta, f"folha_{pg // 32:02d}.jpg"), np.vstack([np.hstack(lote[r:r + 4]) for r in range(0, len(lote), 4)]),
                [cv2.IMWRITE_JPEG_QUALITY, 80])
print("ok", len(imgs))
