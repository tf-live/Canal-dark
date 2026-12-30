"""Folhas de prova do filme inteiro: 3 quadros por plano, 22 planos por folha (duas colunas). uso: folhas.py pasta [com legenda: 1]"""
import sys, os, cv2, numpy as np
import filme as M
sai = sys.argv[1]; leg = len(sys.argv) > 2; M.RES[:] = [960, 540]; nomes = [x[0] for x in M.PL]; os.makedirs(sai, exist_ok=True); k = 0
for i in range(0, len(nomes), 22):
    cols = []
    for j in (i, i + 11):
        l = nomes[j:j + 11]
        if not l: continue
        f = f'{sai}/_c.jpg'; os.path.exists(f) and os.remove(f); M.folha(l, f, 3, 320, leg)
        im = cv2.imread(f) if os.path.exists(f) else None; im = im if im is not None else np.zeros((180, 960, 3), np.uint8); cols.append(im)
    h = max(c.shape[0] for c in cols); cols = [cv2.copyMakeBorder(c, 0, h - c.shape[0], 0, 0, cv2.BORDER_CONSTANT) for c in cols]; cv2.imwrite(f'{sai}/f{k}.jpg', np.hstack(cols), [1, 84]); k += 1
