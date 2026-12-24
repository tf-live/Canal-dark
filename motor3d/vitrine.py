"""folha de conferencia dos personagens: python3 vitrine.py <modulo> <saida.jpg> nome1 nome2 ..."""
import sys, importlib, math, numpy as np, cv2
import motor as m, direcao as D, anim as A, pintura as Pt, rosto as Rt
D.ANIME['liga'] = 1; Pt.ANIME = 1
def quadro(T, B, vira, alvo, dist, mo=None, bracos=1.18, clip=None):
    q = np.zeros((1, 22, 4)); q[..., 0] = 1; q[:, 0] = A.eixo([0, 1, 0], math.radians(vira))
    for sd, sg in (('left', 1), ('right', -1)): q[:, A.I[sd + 'UpperArm']] = A.eixo([0, 0, 1], -sg * bracos)
    G, P = B.esq.fk(q, np.array([B.esq.pos[0]])); K_ = B.matrizes(G[0], P[0]); K_ = B.matrizes(G[0], P[0]) if not hasattr(B, 'assenta') else B.assenta(K_); L_ = B.posar(K_, mo or {}); L_ = dict(L_, p=L_['p'].copy(), n=L_['n'].copy(), mats=[type(x).from_buffer_copy(x) for x in B.mats])
    for x in L_['mats']: x.pad = 1
    al = np.array([0, alvo, 0.]); T.luz(); T.camera(al + [0, .05, dist], al, 24); T.sombra((0, alvo, 0), 1.0, maciez=5.); m.L.r_desenho(1, 2.0 * T.h / 1080); T.desenha(m.junta([L_])); m.L.r_tinta(1., .6, 1.3, 1.); im = T.final().copy(); im[T.cor[..., 3] < .5] = (205, 216, 228); return im
if __name__ == '__main__':
    M = importlib.import_module(sys.argv[1]); T = m.Tela(540, 540, 4, 2048); T2 = T; o = []
    for n in sys.argv[3:]:
        nm, *ar = n.split(':'); B = getattr(M, nm)(*ar) if ar else getattr(M, nm)(); v = Rt.FALA['A']; l = [quadro(T, B, a, .66, 3.5)[:, 80:460] for a in (0, 38, 180)]; h = float(B.esq.pos[5, 1]) + .10; m.troca(B.boca.tex, B.boca.pinta(Rt.FALA['X'])); l.append(quadro(T2, B, 18, h, 1.35)); m.troca(B.boca.tex, B.boca.pinta(v)); l.append(quadro(T2, B, -22, h, 1.35, dict(QUEIXO=.9))); im = np.hstack(l); cv2.putText(im, n, (8, 24), 0, .7, (20, 20, 20), 2); o.append(im)
    cv2.imwrite(sys.argv[2], np.vstack(o)[..., ::-1], [1, 90])
