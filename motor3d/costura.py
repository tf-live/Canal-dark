"""Ateliê: cria roupas, cabelos, barbas, chapeus e aderecos em 3D para o bonequinho, com pesos e ossos de fisica."""
import numpy as np, math
from scipy.spatial import cKDTree
from vrm import Malha
import motor as m

def lerp(a, b, t): return a + (b - a) * t
def suav(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def curva(pts, n):
    """Catmull-Rom por varios pontos"""
    P = np.asarray(pts, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); k = len(P) - 3; t = np.linspace(0, k, n); i = np.minimum(t.astype(int), k - 1); f = (t - i)[:, None]
    a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]; return .5 * ((2 * b) + (-a + c) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (-a + 3 * b - 3 * c + d) * f ** 3)

def novo_no(M, nome, pai, pos):
    M.nomes.append(nome); M.pai = np.append(M.pai, pai); M.osso = np.vstack([M.osso, np.asarray(pos, np.float32)[None]]); M.dono = list(getattr(M, 'dono', [])) + [None]; return len(M.nomes) - 1

def grade(P, fecha=False, uv=None, inv=False):
    """P (R, N, 3) -> malha de quadros. fecha: emenda a ultima coluna na primeira (repete vertices para o uv)"""
    if fecha: P = np.concatenate([P, P[:, :1]], 1)
    R, N = P.shape[:2]; i = np.arange((R - 1) * N).reshape(R - 1, N)[:, :-1].ravel(); a, b, c, d = i, i + 1, i + N, i + N + 1; t = np.concatenate([np.stack([a, c, b], 1), np.stack([b, c, d], 1)]); t = t[:, ::-1] if inv else t
    if uv is None: u, v = np.meshgrid(np.linspace(0, 1, N), np.linspace(0, 1, R)); uv = np.stack([u, v], -1)
    p = P.reshape(-1, 3).astype(np.float32); n = m.normais(p, t)
    if fecha:  # normal igual na emenda
        n = n.reshape(R, N, 3); s = n[:, 0] + n[:, -1]; s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9); n[:, 0] = s; n[:, -1] = s; n = n.reshape(-1, 3)
    return p, n.astype(np.float32), np.asarray(uv, np.float32).reshape(-1, 2), t.astype(np.int32)

def pesos_rigidos(n, no): j = np.zeros((n, 4), np.int32); j[:, 0] = no; w = np.zeros((n, 4), np.float32); w[:, 0] = 1; return j, w
def junta_pesos(j, w):
    """lista de (no, peso) por vertice em matriz densa -> 4 maiores"""
    k = np.argsort(-w, 1)[:, :4]; W = np.take_along_axis(w, k, 1); J = np.asarray(j)[k] if np.ndim(j) == 1 else np.take_along_axis(j, k, 1)
    if W.shape[1] < 4: W = np.pad(W, ((0, 0), (0, 4 - W.shape[1]))); J = np.pad(J, ((0, 0), (0, 4 - J.shape[1])))
    return J.astype(np.int32), (W / np.maximum(W.sum(1, keepdims=True), 1e-9)).astype(np.float32)
def pesos_perto(p, base, k=8, so=None):
    """copia os pesos da malha base para os pontos p"""
    b = base; idx = np.arange(len(b.pos)) if so is None else np.flatnonzero(so); t = cKDTree(b.pos[idx]); d, i = t.query(p, k=k); i = idx[i]; w = 1 / (d + 1e-3) ** 2; w /= w.sum(1, keepdims=True); nos = np.unique(b.junta[idx]); pos = {n: q for q, n in enumerate(nos)}; D = np.zeros((len(p), len(nos)))
    lut = np.full(nos.max() + 1, -1); lut[nos] = np.arange(len(nos)); jj = lut[b.junta[i]]; ww = b.peso[i] * w[..., None]; r = np.repeat(np.arange(len(p)), k * 4); np.add.at(D, (r, jj.reshape(-1)), ww.reshape(-1)); return junta_pesos(nos, D)

def por_fora(P, base, folga, voltas=5, so=None):
    """empurra a grade P (R, N, 3) para fora da roupa base: nenhum ponto fica a menos de folga (por anel) da superficie"""
    idx = np.arange(len(base.pos)) if so is None else np.flatnonzero(so); t = cKDTree(base.pos[idx]); R, N = P.shape[:2]; Q = np.array(P, float).reshape(-1, 3); fg = np.broadcast_to(np.asarray(folga, float).reshape(-1, 1), (R, N)).ravel()
    for _ in range(voltas):
        d, i = t.query(Q, k=6); i = idx[i]; w = 1 / (d + 2e-3) ** 2; w /= w.sum(1, keepdims=True); n = (base.nor[i] * w[..., None]).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); s = (((Q[:, None] - base.pos[i]) * base.nor[i]).sum(-1) * w).sum(1); Q += n * np.maximum(fg - s, 0)[:, None]
    return Q.reshape(R, N, 3)

def emenda(ms):
    """junta malhas numa so"""
    ms = [x for x in ms if x is not None]; nv = np.cumsum([0] + [len(x.pos) for x in ms])
    return Malha(np.concatenate([x.pos for x in ms]), np.concatenate([x.nor for x in ms]), np.concatenate([x.uv for x in ms]), np.concatenate([x.junta for x in ms]), np.concatenate([x.peso for x in ms]), np.concatenate([x.tri + nv[i] for i, x in enumerate(ms)]), np.concatenate([x.mat for x in ms]))

def faz(pnut, mat, no=None, jw=None):
    p, n, uv, t = pnut; j, w = pesos_rigidos(len(p), no) if jw is None else jw; return Malha(p, n, uv, j, w, t, np.full(len(t), mat, np.int32))

# ---------- formas
def torno(perfil, n=40, eixo_x=1., eixo_z=1., centro=(0, 0, 0), ondas=None, uvv=None):
    """superficie de revolucao; perfil = [(raio, y), ...] de cima para baixo"""
    pf = np.asarray(perfil, float); a = np.linspace(0, 2 * np.pi, n, endpoint=False); r = pf[:, :1]; y = np.repeat(pf[:, 1:2], n, 1); x = r * np.sin(a)[None] * eixo_x; z = r * np.cos(a)[None] * eixo_z
    P = np.stack([x, y, z], -1)
    if ondas is not None: P = ondas(P, a, pf)
    P = P + np.asarray(centro); g = grade(P, True)
    if uvv is not None: uv = g[2].reshape(len(pf), n + 1, 2); uv[..., 1] = np.asarray(uvv)[:, None]; g = (g[0], g[1], uv.reshape(-1, 2), g[3])
    return g

def mecha(pts, larg, esp, n=9, perfil=None, normal=None, gira=0., u0=0., u1=.25, lados=6):
    """uma mecha de cabelo: fita grossa e afinada ao longo da curva"""
    C = curva(pts, n); T = np.gradient(C, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); N = np.broadcast_to(np.asarray(normal, float), C.shape) if normal is not None else np.broadcast_to([0, 0, 1.], C.shape); N = N - T * (N * T).sum(1, keepdims=True); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); B = np.cross(T, N)
    if gira: c, s = math.cos(gira), math.sin(gira); N, B = N * c + B * s, B * c - N * s
    t = np.linspace(0, 1, n); w = np.asarray(perfil(t) if perfil else np.minimum(1, .55 + t * 2.2) * (1 - t ** 2.2) ** .8) ; a = np.linspace(0, 2 * np.pi, lados, endpoint=False); P = C[:, None] + B[:, None] * (np.cos(a)[None, :, None] * (w * larg / 2)[:, None, None]) + N[:, None] * (np.sin(a)[None, :, None] * (w * esp / 2)[:, None, None])
    u = np.linspace(u0, u1, lados + 1); uv = np.stack(np.meshgrid(u, np.linspace(.02, .98, n)), -1); p, nn, uv, tr = grade(P, True, uv=uv); return p, nn, uv, tr, C

def conjunto(lista, mat, pesos, centro=None, mistura=.62):
    """varias mechas -> malha; pesos(p, t, i) -> (juntas, pesos)"""
    r = []
    for i, x in enumerate(lista):
        p, n, uv, t = x[:4]; k = uv[:, 1]; j, w = pesos(p, k, i)
        if centro is not None: d = p - np.asarray(centro, np.float32); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); n = n * (1 - mistura) + d * mistura; n = (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)).astype(np.float32)
        r.append(Malha(p, n, uv, j, w, t, np.full(len(t), mat, np.int32)))
    return emenda(r)

def saia(M, cima, baixo, mat, pai, cadeias=10, seg=3, n=72, linhas=16, pregas=0, amp=.0, cz=0., meio=None, frente_u=.5, nome='saia', solta=.18, voltas=1., ondula=0.):
    """saia/bata com ossos de fisica. cima=(y, rx, rz), baixo=(y, rx, rz)"""
    t = np.linspace(0, 1, linhas); y = lerp(cima[0], baixo[0], t); k = t if meio is None else np.interp(t, [0, .5, 1], [0, meio, 1]); rx = lerp(cima[1], baixo[1], k); rz = lerp(cima[2], baixo[2], k); a = np.linspace(0, 2 * np.pi, n, endpoint=False) - np.pi  # costura atras
    f = 1 + (amp * np.cos(a * pregas)[None] * suav(t * 1.2)[:, None] if pregas else 0); P = np.stack([np.sin(a)[None] * rx[:, None] * f, np.repeat(y[:, None], n, 1), np.cos(a)[None] * rz[:, None] * f + cz], -1)
    p, nn, uv, tr = grade(P, True); uv[:, 0] = uv[:, 0] * voltas
    J = M.osso; nos = np.zeros((cadeias, seg + 1), int); ac = np.linspace(0, 2 * np.pi, cadeias, endpoint=False) - np.pi; ini = solta; raizes = []
    for c in range(cadeias):
        ant = pai
        for s in range(seg + 1):
            q = ini + (1 - ini) * s / seg; kk = np.interp(q, t, k); pos = (math.sin(ac[c]) * lerp(cima[1], baixo[1], kk), lerp(cima[0], baixo[0], q), math.cos(ac[c]) * lerp(cima[2], baixo[2], kk) + cz)
            ant = novo_no(M, f'{nome}{c}_{s}' + ('_end' if s == seg else ''), ant, pos); nos[c, s] = ant
        raizes.append(int(nos[c, 0]))
    N = len(p); ids = np.concatenate([[pai], nos[:, :seg].ravel()]); W = np.zeros((N, len(ids))); an = np.tile(np.r_[a, a[0] + 2 * np.pi], linhas); tt = np.repeat(t, n + 1); pc = (an + np.pi) / (2 * np.pi) * cadeias; c0 = np.floor(pc).astype(int) % cadeias; c1 = (c0 + 1) % cadeias; fc = suav(pc - np.floor(pc)); s = np.clip((tt - ini) / (1 - ini), 0, 1) * seg; r = np.arange(N)
    wpai = 1 - suav(tt / max(ini * 1.6, 1e-3)); W[:, 0] = wpai
    s0 = np.clip(np.floor(s - .0).astype(int), 0, seg - 1); fs = np.clip(s - s0, 0, 1); s1 = np.minimum(s0 + 1, seg - 1); fs = suav((fs - .5) / 1.0 + .0) * .9  # peso do proximo segmento perto da junta
    for cc, wc in ((c0, 1 - fc), (c1, fc)):
        np.add.at(W, (r, 1 + cc * seg + s0), (1 - wpai) * wc * (1 - fs)); np.add.at(W, (r, 1 + cc * seg + s1), (1 - wpai) * wc * fs)
    ml = Malha(p, nn, uv, *junta_pesos(ids, W), tr, np.full(len(tr), mat, np.int32)); return ml, raizes

def capa(M, linha, comp, mat, pai, cadeias=6, seg=5, n=33, linhas=22, abre=1.35, nome='capa', atras=(0, 0, -1), afasta=.05, ondas=4, amp=.010):
    """capa presa nos ombros. linha = pontos da borda de cima (da direita para a esquerda do boneco), comp = comprimento"""
    L = curva(linha, n); cen = L.mean(0); t = np.linspace(0, 1, linhas); P = np.zeros((linhas, n, 3)); u = np.linspace(-1, 1, n); back = np.asarray(atras, float)
    for i, q in enumerate(t):
        e = 1 + (abre - 1) * suav(q * 1.1); P[i] = L; P[i, :, 0] = cen[0] + (L[:, 0] - cen[0]) * e; P[i, :, 1] = L[:, 1] - comp * q - (L[:, 1] - L[:, 1].min()) * q * .5; P[i] += back * (afasta * suav(q * 1.4) + .05 * q * (1 - u ** 2))[:, None] if False else back[None] * (afasta * suav(q * 1.4) + .05 * q * (1 - u ** 2))[:, None]; P[i] += back[None] * (amp * q * np.cos(u * np.pi * ondas))[:, None]
    p, nn, uv, tr = grade(P, False, inv=False); nos = np.zeros((cadeias, seg + 1), int); raizes = []; uc = np.linspace(0, 1, cadeias)
    def ponto(uu, tt): a = uu * (n - 1); i = min(int(a), n - 2); b = tt * (linhas - 1); j = min(int(b), linhas - 2); return lerp(lerp(P[j, i], P[j, i + 1], a - i), lerp(P[j + 1, i], P[j + 1, i + 1], a - i), b - j)
    for c in range(cadeias):
        ant = pai
        for s in range(seg + 1): ant = novo_no(M, f'{nome}{c}_{s}' + ('_end' if s == seg else ''), ant, ponto(uc[c], s / seg)); nos[c, s] = ant
        raizes.append(int(nos[c, 0]))
    N = len(p); ids = np.concatenate([[pai], nos[:, :seg].ravel()]); W = np.zeros((N, len(ids))); uu = np.tile(np.linspace(0, 1, n), linhas) * (cadeias - 1); tt = np.repeat(t, n) * seg; c0 = np.clip(uu.astype(int), 0, cadeias - 2); fc = suav(uu - c0); s0 = np.clip((tt - .5).astype(int), 0, seg - 1); fs = np.clip(tt - .5 - s0, 0, 1); s1 = np.minimum(s0 + 1, seg - 1); r = np.arange(N); wp = np.clip(1 - tt / .35, 0, 1); W[:, 0] = wp
    for cc, wc in ((c0, 1 - fc), (c0 + 1, fc)): np.add.at(W, (r, 1 + cc * seg + s0), (1 - wp) * wc * (1 - fs)); np.add.at(W, (r, 1 + cc * seg + s1), (1 - wp) * wc * fs)
    return Malha(p, nn, uv, *junta_pesos(ids, W), tr, np.full(len(tr), mat, np.int32)), raizes

def corda(M, pts, nome, pai, seg):
    """cadeia de ossos ao longo de uma curva"""
    C = curva(pts, seg + 1); ant = pai; r = []
    for s in range(seg + 1): ant = novo_no(M, f'{nome}_{s}' + ('_end' if s == seg else ''), ant, C[s]); r.append(ant)
    return r

def pesos_cadeia(p, t, nos, pai, preso=.0):
    """t (0..1) ao longo da cadeia"""
    seg = len(nos) - 1; ids = np.array([pai] + list(nos[:seg])); W = np.zeros((len(p), len(ids))); s = np.clip(t, 0, 1) * seg; s0 = np.clip((s - .5).astype(int), 0, seg - 1); fs = suav(np.clip(s - .5 - s0, 0, 1)); s1 = np.minimum(s0 + 1, seg - 1); wp = np.clip(1 - np.clip(t, 0, 1) / max(preso, 1e-3), 0, 1) if preso > 0 else np.zeros(len(p)); r = np.arange(len(p)); W[:, 0] = wp; np.add.at(W, (r, 1 + s0), (1 - wp) * (1 - fs)); np.add.at(W, (r, 1 + s1), (1 - wp) * fs); return junta_pesos(ids, W)

def esfera(c, r, n=14, achata=(1, 1, 1)):
    a = np.linspace(0, np.pi, n // 2 + 2); return torno([(math.sin(x) * r, math.cos(x) * r * achata[1]) for x in a], n, achata[0], achata[2], c)
def tubo(pts, raio, n=8, m_=24):
    """arame/cordao ao longo da curva; raio numero ou funcao de t"""
    C = curva(pts, m_); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.array([0, 0, 1.]) if abs(T[0, 2]) < .9 else np.array([0, 1., 0]); N = np.cross(T, up); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); B = np.cross(T, N); a = np.linspace(0, 2 * np.pi, n, endpoint=False); t = np.linspace(0, 1, m_); r = np.array([raio(x) for x in t]) if callable(raio) else np.full(m_, raio)
    P = C[:, None] + (N[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]) * r[:, None, None]; return grade(P, True, inv=True)
def caixa(c, s):
    """caixa com cantos vivos"""
    c = np.asarray(c, float); s = np.asarray(s, float) / 2; ps, ns, uvs, ts = [], [], [], []
    for ax in range(3):
        for sg in (-1, 1):
            u, v = [(1, 2), (2, 0), (0, 1)][ax]; q = np.zeros((4, 3)); q[:, ax] = sg * s[ax]; q[:, u] = np.array([-1, 1, 1, -1]) * s[u]; q[:, v] = np.array([-1, -1, 1, 1]) * s[v]; n = np.zeros(3); n[ax] = sg; b = len(ps) * 4; ps.append(q + c); ns.append(np.tile(n, (4, 1))); uvs.append([[0, 1], [1, 1], [1, 0], [0, 0]]); ts += [[b, b + 1, b + 2], [b, b + 2, b + 3]] if sg > 0 else [[b, b + 2, b + 1], [b, b + 3, b + 2]]
    return np.concatenate(ps).astype(np.float32), np.concatenate(ns).astype(np.float32), np.concatenate(uvs).astype(np.float32), np.array(ts, np.int32)
