"""Prova de roupa: veste o personagem em poses fortes e mostra de frente, de lado e de costas. Personagem novo, ou roupa nova, passa por aqui antes de filmar.
Uso: python3 prova.py folha.jpg polly            -> todas as poses
     python3 prova.py folha.jpg polly cruzados alto   -> só essas"""
import sys, numpy as np, cv2, motor as m, movimento as Mv, direcao as D, personagens as Pe
from anim import I, eixo, qmul
from esqueleto import LADOS
def _gira(B, c, f):
    """f(lado, sinal) -> [(junta, eixo, graus)] a partir da pose em T"""
    q = c.q.copy()
    for sd, sg in LADOS:
        for j in ('UpperArm', 'LowerArm', 'Hand'): q[:, I[sd + j]] = [1, 0, 0, 0]
        for j, ax, g in f(sd, sg): q[:, I[sd + j]] = qmul(eixo(np.array(ax, float), np.radians(g)), q[:, I[sd + j]])
    return Mv._com(c, q)
def _clipe(n, t): return lambda B, c: Mv.acaba(B, Mv.corta(Mv.sequencia(B, [(n, max(t - .25, 0), t + .3)]), .5))
POSES = dict(
    solto=lambda B, c: c,
    cruzados=lambda B, c: Mv.cruza_bracos(B, c, 1.),
    frente=lambda B, c: _gira(B, c, lambda sd, sg: [('UpperArm', (0, 1, 0), -sg * 80)]),
    lado=lambda B, c: _gira(B, c, lambda sd, sg: []),
    alto=lambda B, c: _gira(B, c, lambda sd, sg: [('UpperArm', (0, 0, 1), sg * 55)]),
    aceno=_clipe('rb:f_wave_01', 1.6), comemora=_clipe('rb:f_cheer_01', 1.2), ombros=_clipe('rb:m_gestic_shrug_02', 1.3), ri=_clipe('rb:m_gestic_laugh_loud', 1.5))
VISTAS = dict(frente=0., lado=52., costas=155.)
def pose(B, n): return POSES[n](B, Mv.acaba(B, Mv.parado(B, .5)))
def folha(arq, quem, poses=None, vistas=('frente', 'lado', 'costas'), tam=560, alvo=.56, ab=19., perto=2.55):
    B = Pe.ELENCO[quem]() if isinstance(quem, str) else quem; T = m.Tela(tam, tam); k = B.escala; L = []
    for n in poses or POSES:
        a = D.Ator(B, pose(B, n), None, [(0, 'sorriso')]); l = []
        for v in vistas:
            g = np.radians(VISTAS[v]); al = np.array([0, alvo * k, 0]); o = al + np.array([np.sin(g), .10, np.cos(g)]) * perto; pl = D.Plano(None, [a], lambda t: (o, al, ab), .4, dof=(9, 9, 0), vin=0.); im = pl.quadro(T, .25).copy(); f_ = np.clip(T.cor[:tam, :tam, 3:4], 0, 1); im = (im * f_ + np.array([92, 98, 108.]) * (1 - f_)).astype(np.uint8); im = im[..., ::-1].copy(); cv2.putText(im, f'{n} / {v}', (8, 20), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); l.append(im)
        L.append(cv2.hconcat(l))
    c = 2 if len(L) > 1 else 1; L += [L[-1] * 0] * (-len(L) % c); cv2.imwrite(arq, cv2.vconcat([cv2.hconcat(L[i:i + c]) for i in range(0, len(L), c)]), [1, 90])
if __name__ == '__main__': folha(sys.argv[1], sys.argv[2], sys.argv[3:] or None)
