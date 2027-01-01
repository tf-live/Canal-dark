"""Capa do video Projeto Meridian: foto real do Pentagono (dominio publico), um personagem nosso em duvida e a pergunta do video.
uso: capa_m.py [a|b]   (a = "MUSK NO PENTAGONO?" com o TiCo; b = "A GUERRA DO FUTURO" com a Polly)
Regras: texto de ate 4 palavras, com 2026; nada importante no canto de baixo a direita; sem seta vermelha e sem tom de panico; sem foto de pessoa."""
import os, sys
VAR = sys.argv[1] if len(sys.argv) > 1 else 'a'; sys.argv = ['x', 'nada']; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
CP = '/home/claude/work/meridian/capa'; MID = '/home/claude/work/meridian/midia'
_l = open(AQ + '/capa_n.py').read().split('\n'); exec('\n'.join(x[4:] for x in _l[16:18] + _l[19:27]), globals())
f_ = cv2.imread(f'{MID}/m_pentagono2.jpg')[..., ::-1]; im = enche(f_, W, H, .50, .62, 1.16); im = cv2.convertScaleAbs(im, alpha=1.18, beta=-6)
hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(np.int16); hsv[..., 1] = np.clip(hsv[..., 1] * 1.35, 0, 255); im = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
g_ = (np.clip(1 - xx / 1350, 0, 1) ** 1.1 * .78 + np.clip((yy - 800) / 300, 0, 1) ** 1.2 * .45 + np.clip(1 - yy / 260, 0, 1) ** 1.4 * .40)[..., None]; im = np.ascontiguousarray(np.clip(im * (1 - np.clip(g_, 0, .90)), 0, 255).astype(np.uint8))
if VAR == 'a':
    for f in (tx('2026', 120, '#5b93ea', 230, 150), tx('MUSK NO', 200, '#ffffff', 590, 390), tx('PENTÁGONO?', 158, '#ffd02e', 670, 640), bon('tico_b', 1610, 1080, .78)): im = f(im)
else:
    for f in (tx('PENTÁGONO 2026', 96, '#5b93ea', 560, 150), tx('A GUERRA', 200, '#ffffff', 630, 390), tx('DO FUTURO', 176, '#ffd02e', 670, 640), bon('polly_b', 1610, 1080, .78)): im = f(im)
salva(im, 'capa-meridian-' + VAR)
