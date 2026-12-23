"""Curadoria automatica do movimento: tremida, pe escorregando, mao dentro da cabeca/tronco/barba."""
import sys, numpy as np, math
import os, anim as A, direcao as D
import importlib; F = importlib.import_module(os.environ.get('FILME', 'filme2'))
from anim import I, HUM, qmul, qinv, qrot
def ang(q): return 2 * np.degrees(np.arccos(np.clip(np.abs(q[..., 0]), 0, 1)))
def ator(nome, a, dur):
    B, c = a.B, a.c; n = min(len(c), int(dur * 60)); q = c.q[:n]; G, P = B.esq.fk(q, c.raiz[:n]); v = ang(qmul(qinv(q[:-1]), q[1:])) * 60  # graus/s
    ac = np.abs(np.diff(v, axis=0)) * 60; r = []
    for i in range(22):
        k = int(ac[:, i].argmax()); r.append((ac[k, i], HUM[i], k / 60, v[:, i].max()))
    r.sort(reverse=True); pior = [f'{h} {t:.2f}s acel {x:.0f} vel {vv:.0f}' for x, h, t, vv in r[:3] if x > 14000]
    # maos dentro do corpo
    rx, rz = B.tronco(); f = B.malhas['Face'].pos; h0 = B.J[B.M.humano['head']]; mn, mx = f.min(0), f.max(0); ce = (mn + mx) / 2 - h0; rr = (mx - mn) / 2; fu = []
    for sd, sg in (('left', 1), ('right', -1)):
        for nm, p in (('mao', P[:, I[sd + 'Hand']] + qrot(G[:, I[sd + 'Hand']], np.broadcast_to([sg * .06, 0, 0], (n, 3)))), ('punho', P[:, I[sd + 'Hand']]), ('antebraco', (P[:, I[sd + 'Hand']] + P[:, I[sd + 'LowerArm']]) / 2)):
            l = qrot(qinv(G[:, I['head']]), p - P[:, I['head']]) - ce; d = np.linalg.norm(l / rr, axis=1); k = int(d.argmin())
            if d[k] < .93: fu.append(f'{sd} {nm} na cabeca {d[k]:.2f} em {k / 60:.2f}s')
            l = qrot(qinv(G[:, I['chest']]), p - P[:, 0]); alt = np.linalg.norm(P[:, I['neck']] - P[:, 0], axis=1); d = np.where((l[:, 1] > -.02) & (l[:, 1] < alt), np.hypot(l[:, 0] / rx, l[:, 2] / rz), 9); k = int(d.argmin())
            if d[k] < .93: fu.append(f'{sd} {nm} no tronco/barba {d[k]:.2f} em {k / 60:.2f}s')
    # pe no chao que escorrega
    esc = []
    for sd in ('left', 'right'):
        t = P[:, I[sd + 'Foot']]; g_ = G[:, I[sd + 'Foot']]; so = np.stack([t + qrot(g_, np.broadcast_to(z, (n, 3))) for z in B.esq.sola], 1); y = so[..., 1].min(1); on = y < .012; vv = np.linalg.norm(np.diff(t[:, [0, 2]], axis=0), axis=1) * 60; m_ = on[1:] & on[:-1]; esc.append((float(vv[m_].mean()) if m_.any() else 0, float(np.percentile(vv[m_], 95)) if m_.any() else 0, float(y.min())))
    print(f'  {nome}: tremida {pior or "ok"} | maos {fu or "ok"} | pe media {esc[0][0]:.2f}/{esc[1][0]:.2f} m/s p95 {esc[0][1]:.2f}/{esc[1][1]:.2f} fura chao {min(esc[0][2], esc[1][2]):.3f}')
if __name__ == '__main__':
    for i in ([int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else range(len(F.PLANOS))):
        pl, _ = F.PLANOS[i](); print(F.PLANOS[i].__name__)
        for a in pl.at: ator(a.B.nome, a, pl.dur)
