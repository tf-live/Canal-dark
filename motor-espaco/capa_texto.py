"""Letreiro das capas por cima da base ja desenhada (leve: nao abre o 3D)."""
import sys, os, numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/../m3d', AQ + '/..']
import graficos as G, camadas as Cm
SD = '/home/claude/work/starship'; V_ = {'era_isso': [('ERA', 1600, 632, 215, '#ffffff', -4), ('ISSO!', 1560, 858, 250, '#ffd02e', -4)], 'no_ar': [('PEGARAM', 1545, 640, 128, '#ffffff', -4), ('NO AR!', 1555, 838, 190, '#ffd02e', -4)]}
for n, L in V_.items():
    im = cv2.imread(SD + '/capa_base.png')[..., ::-1].copy()
    for t, x, y, tam, co, gi in L: im = Cm.cola(im, G.titulo(t, tam, co, '#120c26'), x, y, 1., gi)
    cv2.imwrite(f'{SD}/capa_{n}_1080.png', im[..., ::-1]); s = cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{SD}/capa_{n}.jpg', s[..., ::-1], [1, 93]); print(n, os.path.getsize(f'{SD}/capa_{n}.jpg') // 1024, 'KB')
