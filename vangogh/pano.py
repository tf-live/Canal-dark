"""Pano: gola larga, capa ou capuz que veste por cima da manga. A cada quadro a peça assenta sobre o braço em vez de atravessar:
a pele do osso dá o palpite de que lado do braço ela está; depois uma grade de poucos pontos volta para o lugar, respeita o comprimento
do tecido e não entra na manga nem no tronco. A peça inteira é remontada em cima dessa grade: cada dente do zíper vai rígido, sem esticar."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import motor as m
from malha import ss, normais, un
from anim import I
def prepara(pecas, P, linhas, passo, manga, tronco, junta=.0105, perto=(.006, .050), firme=(.30, .07), meio=(.020, .065), graus=74., voltas=40, forro=None):
    """pecas = malhas da peça (a primeira é a grade fechada). P = grade de desenho (linhas, colunas, 3), com os braços soltos.
    linhas = linhas da grade que viram controle, da dobra de cima até a borda; passo = de quantas em quantas colunas; manga = (raio no ombro, raio no cotovelo)"""
    nc = P.shape[1] // passo; X0 = P[list(linhas)][:, ::passo][:, :nc].reshape(-1, 3); return dict(P=P, linhas=list(linhas), passo=passo, nc=nc, X0=X0, manga=manga, tronco=tronco, junta=junta, perto=perto, firme=firme, meio=meio, graus=graus, forro=forro, voltas=voltas, pecas=pecas)
def _cr(t): return np.stack([(-t + 2 * t * t - t ** 3) / 2, (2 - 5 * t * t + 3 * t ** 3) / 2, (t + 4 * t * t - 3 * t ** 3) / 2, (-t * t + t ** 3) / 2], 1)
def _dcr(t): return np.stack([(-1 + 4 * t - 3 * t * t) / 2, (-10 * t + 9 * t * t) / 2, (1 + 8 * t - 9 * t * t) / 2, (-2 * t + 3 * t * t) / 2], 1)
class Pano:
    def __init__(s, d, esq, ini, ini_forro=None):
        """ini = onde cada peça começa no bloco do boneco"""
        s.forro = None
        if ini_forro is not None: x, lin, nl = d['forro']; nu_ = d['P'].shape[1] + 1; t = x.tri; s.forro = (ini_forro, nl, nu_, ini[0] + lin * nu_, t[(t < nl * nu_).all(1)])
        s.d, s.esq = d, esq; s.nr, s.nc = len(d['linhas']), d['nc']; P = d['P']; nv, nu = P.shape[:2]; s.X0 = np.ascontiguousarray(d['X0'], np.float32); s.S = {sd: esq.J[I[sd + 'UpperArm']] for sd in ('left', 'right')}; an = np.radians(d['graus'])
        # quem está perto da manga segue a manga; quem está no peito e nas costas fica no peito e nas costas
        g = []; ab = np.linalg.norm(esq.J[I['leftLowerArm']] - esq.J[I['leftUpperArm']])
        for sd, sg in (('left', 1.), ('right', -1.)): a = np.array([sg * np.cos(an), -np.sin(an), 0]); r = s.X0 - s.S[sd]; t = np.clip(r @ a, 0, ab); g.append(np.linalg.norm(r - t[:, None] * a, axis=1) - (d['manga'][0] + (d['manga'][1] - d['manga'][0]) * t / ab))
        g = np.stack(g, 1); s.folga = np.ascontiguousarray(np.clip(g, .0045, d['junta']), np.float32); s.perto = (1 - ss(*d['perto'], g.min(1)))[:, None]; li = np.repeat(np.arange(s.nr), s.nc); f = np.where(li == 0, d['firme'][0], d['firme'][1]); s.forca = np.ascontiguousarray(f + (.9 - f) * (1 - ss(*d['meio'], np.abs(s.X0[:, 0]))), np.float32)
        s.nos = (ini[0] + np.array(d['linhas'])[:, None] * (nu + 1) + np.arange(s.nc) * d['passo']).ravel()  # a grade fechada tem uma coluna repetida no fim
        # lugar de cada vértice na grade de controle: coluna u, linha v e o quanto ele sai da superfície
        H = np.linalg.norm(np.diff(P[d['linhas']], axis=0), axis=2).mean(1); prof = np.r_[0, np.cumsum(H)]; topo = P[d['linhas'][0]][:, 1]; base = P[d['linhas'][-1]][:, 1]; lv = np.zeros((nv, nu))
        for l in range(nv): lv[l] = d['linhas'].index(l) if l in d['linhas'] else np.interp(np.clip((topo - P[l][:, 1]) / np.maximum(topo - base, 1e-6), 0, 1) * prof[-1], prof, np.arange(s.nr))
        arv = cKDTree(P.reshape(-1, 3)); U, V, Q, N0, s.pc = [], [], [], [], []; n = 0
        for k, x in enumerate(d['pecas']):
            q, nq = x.extra.pop('desenho')
            if k == 0: u, v = np.tile(np.r_[np.arange(nu), 0.], nv), np.concatenate([lv, lv[:, :1]], 1).ravel()
            else:  # dente, ponto de costura: um pedaço solto de cada vez, preso pelo centro
                a, b = x.tri[:, [0, 1, 2]].ravel(), x.tri[:, [1, 2, 0]].ravel(); nb, lb = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (len(q), len(q))), False); c = np.stack([np.bincount(lb, q[:, i], nb) for i in range(3)], 1) / np.bincount(lb, minlength=nb)[:, None]; no = arv.query(c)[1][lb]; u, v = (no % nu).astype(float), lv[no // nu, no % nu]
            U.append(u / d['passo']); V.append(v); Q.append(q); N0.append(nq); s.pc.append((ini[k], ini[k] + len(q), n, x.tri if k == 0 else None)); n += len(q)
        s.avesso = np.concatenate([np.repeat(np.arange(nv) < d['linhas'][0], nu + 1), np.zeros(n - nv * (nu + 1), bool)]); U, V, Q, N0 = (np.concatenate(z) for z in (U, V, Q, N0)); V[s.avesso] = 0; u0 = np.floor(U).astype(int); v0 = np.clip(np.floor(V).astype(int), 0, s.nr - 2); tu, tv = U - u0, V - v0; a, da, b, db = _cr(tu), _dcr(tu), _cr(tv), _dcr(tv); cu = (u0[:, None] + np.arange(-1, 3)) % s.nc; no, w, wu, wv = [], [], [], []
        for i in range(4):  # nas pontas a linha que falta é a continuação reta das duas últimas
            r = v0 + i - 1; f = (r < 0) | (r > s.nr - 1); r1 = np.where(r < 0, 0, np.where(f, s.nr - 1, r)); r2 = np.where(r < 0, 1, np.where(f, s.nr - 2, r))
            for rr, p in ((r1, np.where(f, 2., 1.)), (r2, np.where(f, -1., 0.))):
                for j in range(4): no.append(rr * s.nc + cu[:, j]); w.append(a[:, j] * b[:, i] * p); wu.append(da[:, j] * b[:, i] * p); wv.append(a[:, j] * db[:, i] * p)
        lin = np.tile(np.arange(n), len(no)); col = np.concatenate(no); s.W, s.Wu, s.Wv = (coo_matrix((np.concatenate(z), (lin, col)), (n, s.nr * s.nc)).tocsr() for z in (w, wu, wv)); C, F = s._base(d['X0']); s.o = np.einsum('nij,ni->nj', F, Q - C); s.no = np.einsum('nij,ni->nj', F, N0); s.F0 = F[s.avesso]
        W, D, zc, y0, y1 = d['tronco']; s.el = np.array([[0, zc, W, D, y0, y1]], np.float32)
    def _base(s, X): C = s.W @ X; a = un(s.Wu @ X); b = s.Wv @ X; c = un(np.cross(a, b)); return C, np.stack([a, np.cross(c, a), c], 2)
    def assenta(s, A, op, on):
        """A = matrizes do quadro (n, 3, 4), já no mundo. Mexe em op e on"""
        e = s.esq; T = A[e.id['upperChest']].astype(float); R = T[:, :3]; Ri = np.linalg.inv(R); vai = lambda p: (p - T[:, 3]) @ Ri.T; x = np.ascontiguousarray(vai(op[s.nos]), np.float32); alvo = np.ascontiguousarray(s.X0 + (x - s.X0) * s.perto, np.float32); cap = []
        for sd in ('left', 'right'): a, b = (vai(A[e.id[sd + j]][:, :3] @ e.J[I[sd + j]] + A[e.id[sd + j]][:, 3]) for j in ('UpperArm', 'LowerArm')); cap.append([*a, s.d['manga'][0], *b, s.d['manga'][1]])
        cap = np.array(cap, np.float32); y = x.copy(); m.L.pano(s.nr, s.nc, m.P(y), m.P(alvo), m.P(s.forca), m.P(s.X0), m.P(s.folga), len(cap), m.P(cap), len(s.el), m.P(s.el), s.d['voltas']); s.ult = (x, y, cap); C, F = s._base(y.astype(float)); F[s.avesso] = s.F0; p = (C + np.einsum('nij,nj->ni', F, s.o)) @ R.T + T[:, 3]; n = np.einsum('nij,nj->ni', F, s.no) @ un(R.T.copy())
        for a, b, k, tri in s.pc: op[a:b] = p[k:k + b - a]; on[a:b] = n[k:k + b - a] if tri is None else normais(op[a:b], tri)
        if s.forro:  # a parede de dentro acompanha a gola em cima e o corpo embaixo
            a, nl, nu, i0, tri = s.forro; n1 = nl * nu; de, ate = op[i0:i0 + nu].copy(), op[a + n1 - nu:a + n1].copy(); t = np.linspace(0, 1, nl)[:, None, None]; g = (de[None] * (1 - t) + ate[None] * t).reshape(-1, 3); n = normais(g, tri); op[a:a + n1] = g; on[a:a + n1] = n; op[a + n1:a + 2 * n1] = g - n * .0012; on[a + n1:a + 2 * n1] = -n
