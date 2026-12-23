"""Personagem pronto: modelo + texturas + esqueleto + malha posada."""
import numpy as np, math
import vrm, chibi, motor as m, anim as A
from anim import I, HUM, PAIH

#            indicador, medio, anelar, minimo, polegar, abertura
MAOS = dict(relaxado=(18, 26, 32, 38, 14, 2), aberto=(6, 6, 9, 12, -4, 6), espalmado=(2, 0, 2, 4, -14, 7), punho=(82, 88, 90, 92, 48, 0), apontar=(2, 84, 88, 90, 46, 0), joinha=(84, 88, 90, 92, -38, 0), segurar=(58, 62, 66, 70, 34, 0), concha=(30, 32, 34, 38, 22, 0), pinca=(52, 40, 34, 30, 40, 4), vitoria=(2, 2, 86, 90, 50, 12), festa=(0, -2, 0, 2, -22, 13))

class Boneco:
    def __init__(s, M, mats, malhas=None, ao=True):
        s.M, s.mats = M, mats; s.esq = A.Esqueleto(M); s.malhas = malhas or M.malhas
        n = len(M.nomes); s.n = n; s.J = M.osso.astype(np.float64); s.ordem = sorted(range(n), key=lambda i: s._prof(i)); s.hum = {M.humano[h]: I[h] for h in HUM}
        nm = list(s.malhas); s.nv = np.cumsum([0] + [len(s.malhas[k].pos) for k in nm]); s.nomes_malha = nm
        s.pos = np.ascontiguousarray(np.concatenate([s.malhas[k].pos for k in nm]), np.float32); s.nor = np.ascontiguousarray(np.concatenate([s.malhas[k].nor for k in nm]), np.float32); s.uv = np.ascontiguousarray(np.concatenate([s.malhas[k].uv for k in nm]), np.float32)
        s.jt = np.ascontiguousarray(np.concatenate([s.malhas[k].junta for k in nm]), np.uint16); s.ps = np.ascontiguousarray(np.concatenate([s.malhas[k].peso for k in nm]), np.float32); s.tri = np.ascontiguousarray(np.concatenate([s.malhas[k].tri + s.nv[i] for i, k in enumerate(nm)]), np.int32); s.tm = np.ascontiguousarray(np.concatenate([s.malhas[k].mat for k in nm]), np.int32)
        s.ao = np.ones(len(s.pos), np.float32)
        if ao: s._ao()
        s.op = np.empty_like(s.pos); s.on = np.empty_like(s.nor); s.morf = s.malhas['Face'].morfos if 'Face' in s.malhas else {}
        s.iface = (s.nv[nm.index('Face')], s.nv[nm.index('Face') + 1]) if 'Face' in nm else (0, 0)
        s.outros = [(s.nv[i], s.nv[i + 1], s.malhas[k].morfos) for i, k in enumerate(nm) if k != 'Face' and s.malhas[k].morfos and any(np.abs(v).max() > 0 for v in s.malhas[k].morfos.values())]
    def _prof(s, i):
        d = 0
        while s.M.pai[i] >= 0: i = s.M.pai[i]; d += 1
        return d
    def _ao(s):
        op = np.array([x.camada == 0 and not x.semluz for x in s.mats]); t = np.ascontiguousarray(s.tri[op[s.tm]], np.int32); o = np.ones(len(s.pos), np.float32); a = s.pos; b = s.nor
        m.L.ao_vert(len(a), m.P(a), m.P(b), len(t), m.P(t), len(a), m.P(a), m.P(b), .16, 48, m.P(o)); s.ao = np.ascontiguousarray(np.clip((o - .12) / .62, 0, 1) ** .9, np.float32)
        if 'Pele' in s.nomes_malha: i = s.nomes_malha.index('Pele'); f = slice(s.nv[i], s.nv[i + 1]); s.ao[f] = np.where(s.pos[f, 1] > s.J[s.M.humano['head']][1] + .13, 1, s.ao[f])  # couro cabeludo sem risco na emenda
    # ---- fisica e dedos
    def fisica(s, grupos=None, col=None):
        """grupos: lista de (nos raiz, dict(k=, g=, a=, r=, col=mascara)); usa os do VRM quando nao vier nada"""
        M = s.M; filhos = {}
        for i, p in enumerate(M.pai): filhos.setdefault(p, []).append(i)
        if grupos is None:
            grupos = []
            for g in M.molas.get('boneGroups', []):
                c = g['comment']; st = g['stiffiness']
                if c == 'Bust': continue
                if c == 'Skirt': d = dict(k=.075, g=.010, a=.22, r=.012, col=4 | 8)
                elif c == 'Sleeve': d = dict(k=.07, g=.02, a=.22, r=.004, col=0)
                elif c.startswith('Hood') and 'String' in c: d = dict(k=.012, g=.030, a=.10, r=.012, col=2)
                elif c == 'Hood': d = dict(k=.16, g=0, a=.25, r=.01, col=0)
                else: d = dict(k=.05 + .11 * min(st, 1.), g=.004, a=.17, r=.012, col=1 | 2)
                grupos.append((g['bones'], d))
        jt, des, ax, par, gr = [], [], [], [], []
        def desce(i, d, prof):
            p = M.pai[i]; f = [c for c in filhos.get(i, [])]; 
            if f: v = s.J[f[0]] - s.J[i]
            else:
                if prof > 0 and M.nomes[i].endswith('_end'): return
                v = s.J[i] - s.J[p] if prof > 0 else np.array([0, -.06, 0.]); 
            if np.linalg.norm(v) < .02: v = v / max(np.linalg.norm(v), 1e-6) * .05 if np.linalg.norm(v) > 1e-5 else np.array([0, -.05, 0.])
            jt.append((i, p)); des.append(s.J[i] - s.J[p]); ax.append(v); mu = 1. / (1 + .25 * prof); par.append((d['k'] * mu, d['g'], d['a'], d['r'] + d.get('cresce', 0) * prof)); gr.append(d.get('col', 0))
            for c in f: desce(c, d, prof + 1)
        for bs, d in grupos:
            for b0 in bs: desce(b0, d, 0)
        s.fj = np.array(jt, np.int32).reshape(-1, 2); s.fdes = np.array(des, np.float32).reshape(-1, 3); s.fax = np.array(ax, np.float32).reshape(-1, 3); s.fpar = np.array(par, np.float32).reshape(-1, 4); s.fgr = np.array(gr, np.int32); s.fest = np.zeros((len(jt), 6), np.float32); s.fset = set(int(i) for i in s.fj[:, 0])
        H = M.humano; J = s.J; cn, cf = [], []
        def cap(a, oa, b1, ob, r, bit): cn.append((H[a], H[b1], 0, bit)); cf.append((*oa, *ob, r))
        if col is None:
            tq = s.tam_cabeca(); cap('head', tq[0], 'head', tq[1], tq[2], 0)
            w = abs(J[H['leftUpperArm']][0]) * .62; cap('hips', (0, 0, 0), 'upperChest', (0, .02, 0), w, 1)
            for sd in ('left', 'right'):
                cap(sd + 'UpperLeg', (0, 0, 0), sd + 'LowerLeg', (0, 0, 0), .062, 2); cap(sd + 'LowerLeg', (0, 0, 0), sd + 'Foot', (0, 0, 0), .055, 3); cap(sd + 'UpperArm', (0, 0, 0), sd + 'LowerArm', (0, 0, 0), .036, 4)
        s.cno = np.array(cn, np.int32).reshape(-1, 4); s.cof = np.array(cf, np.float32).reshape(-1, 7)
    def tam_cabeca(s):
        F = s.malhas['Face'].pos; h = s.J[s.M.humano['head']]; mn, mx = F.min(0), F.max(0); c = (mn + mx) / 2; r = (mx[0] - mn[0]) / 2 * .93; return (c + [0, r * .25, 0] - h, c + [0, -r * .05, 0] - h, r)
    def simular(s, clip, dedos=None, vento=None, aquece=40):
        """clip a 60 q/s -> matrizes de pele de todos os quadros, com cabelo, roupa e dedos"""
        G, P = s.esq.fk(clip.q, clip.raiz); F = len(G); saida = np.empty((F, s.n, 12), np.float32); H = A.qmat(G); pai = s.M.pai; fis = getattr(s, 'fset', set()); ordem = [i for i in s.ordem if i not in fis]; dq = dedos or {}
        s.RT = []
        for f in range(-aquece, F):
            g = max(f, 0); R = np.zeros((s.n, 3, 3), np.float32); T = np.zeros((s.n, 3), np.float32); Hg, Pg = H[g], P[g]
            for i in ordem:
                h = s.hum.get(i)
                if h is not None: R[i] = Hg[h]; T[i] = Pg[h]; continue
                p = pai[i]
                if p < 0: R[i] = np.eye(3); T[i] = s.J[i]; continue
                if p in fis: continue
                T[i] = T[p] + R[p] @ (s.J[i] - s.J[p]); d = dq.get(i); R[i] = R[p] if d is None else R[p] @ (d[g] if d.ndim == 3 else d)
            if len(fis):
                R = np.ascontiguousarray(R); v = None if vento is None else np.asarray(vento(g / 60.), np.float32)
                m.L.molas(len(s.fj), m.P(s.fj), m.P(s.fdes), m.P(s.fax), m.P(s.fpar), m.P(R), m.P(T), m.P(s.fest), len(s.cno), m.P(s.cno), m.P(s.cof), int(f == -aquece), 1, None if v is None else m.P(v), m.P(s.fgr))
                for i in s.ordem:
                    if i not in fis and i not in s.hum and pai[i] in fis: p = pai[i]; R[i] = R[p]; T[i] = T[p] + R[p] @ (s.J[i] - s.J[p])
            if f >= 0:
                tr = T - np.einsum('nab,nb->na', R, s.J); K = saida[f]; K[:, 0:3] = R[:, 0]; K[:, 4:7] = R[:, 1]; K[:, 8:11] = R[:, 2]; K[:, [3, 7, 11]] = tr
        return saida
    def tronco(s):
        """meia largura e meia profundidade do tronco vestido, na altura da cintura/peito"""
        if not hasattr(s, '_tr'):
            v = s.pos; y0, y1 = s.J[s.M.humano['hips']][1], s.J[s.M.humano['upperChest']][1]; d = s.jt[np.arange(len(s.jt)), s.ps.argmax(1)]; cen = np.isin(d, [s.M.humano[h] for h in ('hips', 'spine', 'chest', 'upperChest')]); k = cen & (v[:, 1] > y0) & (v[:, 1] < y1)
            s._tr = (float(np.percentile(np.abs(v[k, 0]), 96)), float(np.percentile(np.abs(v[k, 2]), 95)))
            if 'Barba' in s.malhas: q = s.malhas['Barba'].pos; q = q[(q[:, 1] < y1 + .02) & (np.abs(q[:, 0]) < .08)]; s._tr = (s._tr[0], max(s._tr[1], float(np.percentile(q[:, 2], 85)) if len(q) else 0))  # a mao passa por fora da barba
        return s._tr
    def mover(s, clip, a=0, b=None, **k):
        """captura -> clip ja sem atravessar corpo e cabeca"""
        c = A.levar(clip, s.esq, a, b, 60, **k); return s.limpar(c)
    def limpar(s, c):
        G, P = s.esq.fk(c.q, c.raiz); rx, rz = s.tronco(); F = s.malhas['Face'].pos; h = s.J[s.M.humano['head']]; mn, mx = F.min(0), F.max(0); ce = (mn + mx) / 2 - h; r = (mx - mn) / 2 * [1.02, 1.0, 1.0]
        A.desvia(G, P, s.esq, rx, rz, cabeca=(ce, r)); return A.Clip(A.continuo(s.esq.locais(G)), c.raiz, c.fps, contato=c.contato)
    def dedos(s, esq='relaxado', dir='relaxado'):
        """poses prontas de mao -> {no: matriz 3x3 local}"""
        o = {}
        for sd, pose in (('left', esq), ('right', dir)):
            sg = -1 if sd == 'left' else 1; pz = MAOS[pose] if isinstance(pose, str) else pose
            for f, k in (('Index', 0), ('Middle', 1), ('Ring', 2), ('Little', 3)):
                ang, abre = pz[k], pz[5] if len(pz) > 5 else 0
                for j, w in (('Proximal', 1.), ('Intermediate', 1.15), ('Distal', .8)):
                    n = s.M.humano.get(f'{sd}{f}{j}')
                    if n is None: continue
                    q = A.eixo([0, 0, 1.], np.radians(sg * ang * w)); 
                    if j == 'Proximal' and abre: q = A.qmul(A.eixo([0, 1., 0], np.radians(sg * abre * (1.5 - k))), q)
                    o[n] = A.qmat(q).astype(np.float32)
            t = pz[4]
            for j, w in (('Proximal', .5), ('Intermediate', .8), ('Distal', .8)):
                n = s.M.humano.get(f'{sd}Thumb{j}')
                if n is not None: o[n] = A.qmat(A.eixo([.25, sg * -1., sg * .55], np.radians(t * w))).astype(np.float32)
        return o
    def matrizes(s, G, P, extra=None):
        """G (22,4) globais, P (22,3); extra = {no: (quat global, pos)} vindos da fisica"""
        R = np.zeros((s.n, 3, 3)); T = np.zeros((s.n, 3)); H = A.qmat(G); extra = extra or {}
        for i in s.ordem:
            p = s.M.pai[i]
            if i in s.hum: h = s.hum[i]; R[i] = H[h]; T[i] = P[h]
            elif i in extra: R[i], T[i] = extra[i]
            elif p >= 0: R[i] = R[p]; T[i] = T[p] + R[p] @ (s.J[i] - s.J[p])
            else: R[i] = np.eye(3); T[i] = s.J[i]
        s.R, s.T = R, T; K = np.zeros((s.n, 12), np.float32); K[:, [0, 1, 2, 4, 5, 6, 8, 9, 10]] = R.reshape(-1, 9); tr = T - np.einsum('nab,nb->na', R, s.J); K[:, [3, 7, 11]] = tr; return K
    def posar(s, K, morfos=None, raiz=None):
        p = s.pos
        if morfos:
            p = s.pos.copy(); a, b = s.iface
            for k, w in morfos.items():
                if w and k in s.morf: p[a:b] += s.morf[k] * w
                for u, v, mf in s.outros:
                    if w and k in mf: p[u:v] += mf[k] * w
        m.L.pele(len(p), m.P(p), m.P(s.nor), m.P(s.jt), m.P(s.ps), m.P(np.ascontiguousarray(K, np.float32)), m.P(s.op), m.P(s.on))
        return dict(p=s.op, n=s.on, uv=s.uv, ao=s.ao, tri=s.tri, tm=s.tm, mats=s.mats)
