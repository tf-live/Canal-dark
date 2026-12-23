"""Le BVH (captura de movimento) e devolve rotacoes globais por quadro."""
import numpy as np, os
def _R(ang, eixo):
    c, s = np.cos(ang), np.sin(ang); z = np.zeros_like(c); o = np.ones_like(c)
    if eixo == 'X': m = [o, z, z, z, c, -s, z, s, c]
    elif eixo == 'Y': m = [c, z, s, z, o, z, -s, z, c]
    else: m = [c, -s, z, s, c, z, z, z, o]
    return np.stack(m, -1).reshape(c.shape + (3, 3))
def ler(p):
    L = open(p).read().split('\n'); nomes, pai, off, can = [], [], [], []; pil = []; i = 0; fim = False
    while i < len(L):
        t = L[i].split(); i += 1
        if not t: continue
        if t[0] in ('ROOT', 'JOINT'): nomes.append(t[1]); pai.append(pil[-1] if pil else -1); off.append([0, 0, 0]); can.append([]); cur = len(nomes) - 1
        elif t[0] == 'End': fim = True
        elif t[0] == '{':
            pil.append(-9 if fim else cur)
        elif t[0] == '}': pil.pop(); fim = False
        elif t[0] == 'OFFSET':
            if not fim: off[cur] = [float(x) for x in t[1:4]]
        elif t[0] == 'CHANNELS': can[cur] = t[2:]
        elif t[0] == 'MOTION': break
    nf = int(L[i].split()[1]); dt = float(L[i + 1].split()[-1]); i += 2
    A = np.array([[float(x) for x in l.split()] for l in L[i:i + nf]], np.float64); nf = len(A); J = len(nomes)
    G = np.zeros((nf, J, 3, 3)); P = np.zeros((nf, J, 3)); k = 0; off = np.array(off, float)
    for j in range(J):
        R = np.broadcast_to(np.eye(3), (nf, 3, 3)).copy(); T = np.broadcast_to(off[j], (nf, 3)).copy()
        for c in can[j]:
            v = A[:, k]; k += 1
            if c.endswith('position'): T[:, 'XYZ'.index(c[0])] = v if pai[j] < 0 else v
            else: R = R @ _R(np.radians(v), c[0])
        if pai[j] < 0: G[:, j] = R; P[:, j] = T
        else: G[:, j] = G[:, pai[j]] @ R; P[:, j] = P[:, pai[j]] + np.einsum('fab,fb->fa', G[:, pai[j]], T)
    return dict(nomes=nomes, pai=pai, off=off, dt=dt, G=G, P=P)
