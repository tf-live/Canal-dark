"""Assa a luz dos interiores: monta cada bloco (que se repete ao longo do salao ou do tunel) em triangulos, joga raios com o Embree
e guarda em cada vertice a luz que chega nele (lampada com sombra + 3 rebatidas). O navegador so pinta: fica realista e rapido.
Formato de dados/<bloco>.bin: por vertice pos(3 f32) normal(3 f16) cor(3 f16) metal(f16) luz(3 f16) emite(f16) + folga(f16); indices u32 em <bloco>.idx"""
import sys, json, time, numpy as np
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
SAI = 'dados/'
class Malha:
    def __init__(s): s.p, s.n, s.c, s.m, s.e, s.f, s.k = [], [], [], [], [], [], 0
    def junta(s, p, n, f, cor, metal=0., emite=0.):
        p = np.asarray(p, 'f4'); q = len(p); s.p.append(p); s.n.append(np.asarray(n, 'f4')); s.c.append(np.broadcast_to(np.asarray(cor, 'f4'), (q, 3)).copy()); s.m.append(np.full(q, metal, 'f4')); s.e.append(np.full(q, emite, 'f4')); s.f.append(np.asarray(f, 'i4') + s.k); s.k += q
    def grade(s, P, cor, inverte=False, metal=0., emite=0.):
        """P: (a, b, 3) pontos; normal pela geometria"""
        a, b = P.shape[:2]; du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; n = -n if inverte else n
        i = np.arange(a * b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3); q = q[:, ::-1] if inverte else q
        s.junta(P.reshape(-1, 3), n.reshape(-1, 3), q, cor if np.ndim(cor) == 1 else np.asarray(cor).reshape(-1, 3), metal, emite)
    def cilindro(s, x, z, y0, y1, r, cor, metal=.9, seg=16, aneis=5, tampa=True, r1=None):
        r1 = r if r1 is None else r1; a = np.linspace(0, 2 * np.pi, seg + 1); ys = np.linspace(y0, y1, aneis); rr = np.linspace(r, r1, aneis)
        P = np.stack([x + rr[:, None] * np.cos(a), np.repeat(ys[:, None], seg + 1, 1), z + rr[:, None] * np.sin(a)], -1); i = np.arange(aneis * (seg + 1)).reshape(aneis, seg + 1)
        n = np.stack([np.cos(a), np.zeros_like(a), np.sin(a)], -1); N = np.repeat(n[None], aneis, 0); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)
        s.junta(P.reshape(-1, 3), N.reshape(-1, 3), q, cor, metal)
        if tampa: p = np.concatenate([[[x, y1, z]], np.stack([x + r1 * np.cos(a), np.full_like(a, y1), z + r1 * np.sin(a)], -1)]); f = [[0, k + 2, k + 1] for k in range(seg)]; s.junta(p, np.tile([0, 1, 0], (len(p), 1)), f, cor, metal)
    def cano(s, a, b, r, cor, metal=.85, seg=8, n=None):
        """cano reto de a ate b"""
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d /= L; u = np.cross(d, [0, 1, 0]); u = np.array([1., 0, 0]) if np.linalg.norm(u) < 1e-3 else u / np.linalg.norm(u); w = np.cross(d, u); n = n or max(2, int(L / 1.2) + 1)
        t = np.linspace(0, 2 * np.pi, seg + 1); dirs = np.cos(t)[:, None] * u + np.sin(t)[:, None] * w; P = a + np.linspace(0, L, n)[:, None, None] * d + dirs[None] * r; i = np.arange(n * (seg + 1)).reshape(n, seg + 1)
        q = np.stack([i[:-1, :-1], i[1:, 1:], i[1:, :-1], i[:-1, :-1], i[:-1, 1:], i[1:, 1:]], -1).reshape(-1, 3); s.junta(P.reshape(-1, 3), np.repeat(dirs[None], n, 0).reshape(-1, 3), q, cor, metal)
    def caixa(s, c, t, cor, metal=0., emite=0., div=.6):
        c, t = np.asarray(c, float), np.asarray(t, float) / 2
        for e in range(3):
            for g in (-1, 1):
                u, v = [(1, 2), (2, 0), (0, 1)][e]; nu, nv = max(2, int(2 * t[u] / div) + 1), max(2, int(2 * t[v] / div) + 1); U, V = np.meshgrid(np.linspace(-t[u], t[u], nu), np.linspace(-t[v], t[v], nv), indexing='ij'); P = np.zeros((nu, nv, 3)); P[..., u], P[..., v], P[..., e] = U, V, g * t[e]; s.grade(P + c, cor, inverte=g < 0, metal=metal, emite=emite)
    def fecha(s):
        return [np.concatenate(x) for x in (s.p, s.n, s.c, s.m, s.e, s.f)]
def raios(n, sem=3):
    """n direcoes no hemisferio, com peso do cosseno (Fibonacci)"""
    i = np.arange(n) + .5; r = np.sqrt(i / n); a = np.pi * (1 + 5 ** .5) * i; return np.stack([r * np.cos(a), np.sqrt(1 - r * r), r * np.sin(a)], -1).astype('f4')
def assa(M, lamps, L, nr=72, rebate=3, nlamp=3, alcance=17., fundo=(.05, .052, .055), nome=''):
    """lamps: (x, y, z, meio comprimento em z, forca rgb); o bloco se repete a cada L metros em z"""
    t0 = time.time(); p, n, c, m, e, f = M.fecha(); V = len(p); S = rtcs.EmbreeScene(); T = len(f); k3 = np.concatenate([p + [0, 0, k * L] for k in (-1, 0, 1)]).astype('f4'); f3 = np.concatenate([f + k * V for k in range(3)]).astype('i4'); fe = f3[np.tile(e[f].mean(1) <= 0, 3)]; quem = np.nonzero(np.tile(e[f].mean(1) <= 0, 3))[0] % T; TriangleMesh(S, k3, fe)
    o = (p + n * .012).astype('f4'); E = np.zeros((V, 3), 'f4')
    for (x, y, z, h, cor) in lamps:
        for kk in (-1, 0, 1):
            for u in (np.arange(nlamp) + .5) / nlamp * 2 - 1:
                q = np.array([x, y, z + kk * L + u * h], 'f4'); d = q - o; r2 = (d * d).sum(1); r = np.sqrt(r2); ok = np.nonzero(r < alcance)[0]
                if not len(ok): continue
                dd = d[ok] / r[ok, None]; co = (dd * n[ok]).sum(1); g = co > 0; ok, dd, co = ok[g], dd[g], co[g]; cl = np.clip(.45 + .55 * np.maximum(dd[:, 1], 0), 0, 1)   # a calha joga a luz para baixo
                vis = S.run(o[ok], dd.astype('f4'), dists=(r[ok] - .03).astype('f4'), query='DISTANCE') >= (r[ok] - .05); w = co / (r2[ok] + .05) * cl * vis / nlamp; E[ok] += w[:, None] * np.asarray(cor, 'f4')
    D = raios(nr); up = np.where(np.abs(n[:, 1:2]) < .95, [[0, 1, 0]], [[1, 0, 0]]).astype('f4'); t = np.cross(up, n); t /= np.linalg.norm(t, axis=1, keepdims=True); b = np.cross(n, t); gi = np.random.default_rng(5).random(V) * 2 * np.pi; hit = np.zeros((nr, V), 'i4')
    for k in range(nr):
        x, y, z = D[k]; xx = x * np.cos(gi) - z * np.sin(gi); zz = x * np.sin(gi) + z * np.cos(gi); hit[k] = S.run(o, (t * xx[:, None] + n * y + b * zz[:, None]).astype('f4'), query='INTERSECT')
    alb = c * np.where(m > .5, .55, 1.)[:, None]; I = np.zeros_like(E); F = np.asarray(fundo, 'f4')
    for _ in range(rebate):
        R = ((E + I) * alb); Rt = R[f].mean(1); ac = np.zeros_like(E)
        for k in range(nr): h = hit[k]; ac += np.where((h >= 0)[:, None], Rt[quem[np.maximum(h, 0)]], F)
        I = ac / nr
    # tira o granulado: media com os vizinhos do mesmo triangulo
    L_ = E + I
    for _ in range(2):
        s = np.zeros_like(I); q = np.zeros(V, 'f4'); md = I[f].mean(1)
        for k in range(3): np.add.at(s, f[:, k], md); np.add.at(q, f[:, k], 1)
        I = np.where(q[:, None] > 0, s / np.maximum(q, 1)[:, None], I)
    L_ = E + I; dt = np.dtype([('p', '<f4', 3), ('h', '<f2', 12)]); a = np.zeros(V, dt); a['p'] = p; a['h'][:, 0:3] = n; a['h'][:, 3:6] = c; a['h'][:, 6] = m; a['h'][:, 7:10] = L_; a['h'][:, 10] = e; a.tofile(f'{SAI}{nome}.bin'); f.astype('<u4').tofile(f'{SAI}{nome}.idx'); print(nome, 'vertices', V, 'triangulos', T, 'luz media', L_.mean(0).round(3), 'max', L_.max().round(2), round(time.time() - t0, 1), 's', flush=True); return V, T
# ------------------------------------------------------------------ pecas
LB = 27.5; MEIA, PAR, ARCO = 6.5, 3.4, 3.4
BRANCO, FAIXA, PISO, AMAR, ALUM, ACO, CANO, CRU = (.72, .705, .67), (.25, .32, .37), (.33, .34, .335), (.72, .52, .08), (.83, .84, .86), (.60, .63, .68), (.72, .73, .75), (.37, .35, .32)
def casca(M, L, meia, par, arco, passo=.4, teto=BRANCO, faixa=FAIXA, piso=PISO, hf=1.25, mancha=None):
    nz = int(round(L / passo)) + 1; zs = np.linspace(0, L, nz); xs = np.linspace(-meia, meia, int(round(2 * meia / passo)) + 1); X, Z = np.meshgrid(xs, zs, indexing='ij'); r = np.random.default_rng(3); sj = 1 + r.normal(size=X.shape) * .018
    M.grade(np.stack([X, np.zeros_like(X), Z], -1), np.asarray(piso)[None, None] * sj[..., None], inverte=True)
    ys = np.concatenate([np.linspace(0, hf, 4), np.linspace(hf, par, max(3, int((par - hf) / passo) + 1))[1:]])
    for g in (-1, 1):
        for y0, y1, cor in ((0, hf, faixa), (hf, par, teto)):
            yy = ys[(ys >= y0 - 1e-6) & (ys <= y1 + 1e-6)]; Y, Z = np.meshgrid(yy, zs, indexing='ij'); M.grade(np.stack([np.full_like(Y, g * meia), Y, Z], -1), cor, inverte=g > 0)
    a = np.linspace(np.pi, 0, int(np.pi * (meia + arco) / 2 / passo) + 1); A, Z = np.meshgrid(a, zs, indexing='ij'); P = np.stack([meia * np.cos(A), par + arco * np.sin(A), Z], -1); cor = np.broadcast_to(np.asarray(teto, 'f4'), P.shape).copy()
    if mancha: cor = mancha(P, cor)
    M.grade(P, cor, inverte=False)
def cascata(M, lado, tipo, z0=1.7):
    """174 maquinas: 4 fileiras (44, 43, 44, 43)"""
    alt, r, cor = (1.95, .10, ALUM) if tipo == 'A' else (1.38, .118, ACO); xs = [lado * q for q in (2.55, 3.15, 3.75, 4.35)]; hc = alt + .42; pas = .56
    for k, x in enumerate(xs):
        for j in range(44 if k % 2 == 0 else 43):
            z = z0 + j * pas + (0 if k % 2 == 0 else pas / 2); M.cilindro(x, z, .10, alt, r, cor, .92, 18, 5); M.cilindro(x, z, alt - .16, alt - .09, r * 1.09, (.16, .30, .52) if tipo == 'B' else (.55, .56, .58), .3, 18, 2, False); M.cilindro(x, z, 0, .10, r * 1.45, (.30, .32, .34), .3, 12, 2); M.cano((x, alt, z), (x, hc, z), .014, CANO, .8, 4, 2); M.cano((x, hc - .10, z), (x + lado * .30, hc - .10, z), .012, CANO, .8, 4, 2)
        for dx, rr in ((-.06, .034), (.09, .026)): M.cano((x + lado * dx, hc, z0 - .9), (x + lado * dx, hc, z0 + 43.5 * pas + .9), rr, CANO, .85, 8, 24)
    for j in range(9): z = z0 - .5 + j * 3.1; M.caixa((lado * 3.45, hc + .07, z), (2.5, .05, .05), (.20, .30, .42), .2); M.caixa((lado * 2.22, (hc + .07) / 2, z), (.05, hc + .07, .05), (.20, .30, .42), .2); M.caixa((lado * 4.68, (hc + .07) / 2, z), (.05, hc + .07, .05), (.20, .30, .42), .2)
def servico(M, L, duto=True):
    for g in (-1, 1):
        if duto: M.cano((g * 5.35, 4.55, 0), (g * 5.35, 4.55, L), .42, (.66, .68, .70), .75, 14, int(L / .7))
        M.caixa((g * 5.9, 3.15, L / 2), (.55, .09, L), (.33, .35, .37), .4, div=.7); M.caixa((g * 2.02, .004, L / 2), (.11, .006, L), AMAR, div=.7)
def luzes(L, n, x, y, h, forca):
    return [(g * x, y, (k + .5) * L / n, h, forca) for k in range(n) for g in ((-1, 1) if x else (1,))]
def calhas(M, lp):
    for x, y, z, h, _ in lp: M.caixa((x, y + .05, z), (.30, .07, 2 * h + .1), (.62, .62, .60), 0, 0, 2); M.caixa((x, y, z), (.17, .05, 2 * h), (1, .97, .90), 0, 9., 2); M.cano((x, y + .08, z - h * .7), (x, y + 1.2, z - h * .7), .008, (.3, .3, .3), .2, 4, 2)
QUENTE = (9.4, 9.0, 8.1)
def salao(nome, tipo):
    M = Malha(); casca(M, LB, MEIA, PAR, ARCO); lp = luzes(LB, 8, 2.9, 5.35, .72, QUENTE); calhas(M, lp); servico(M, LB); [cascata(M, g, tipo) for g in (-1, 1)]; return assa(M, lp, LB, nome=nome)
def meio(nome='meio'):
    M = Malha(); casca(M, LB, MEIA, PAR, ARCO); lp = luzes(LB, 8, 2.9, 5.35, .72, QUENTE); calhas(M, lp); servico(M, LB); AZ, CZ, VD = (.13, .25, .42), (.46, .48, .50), (.20, .34, .28)
    for g in (-1, 1):
        for j in range(3):   # autoclaves: cilindros deitados em bercos
            z = 2.6 + j * 2.5; M.cano((g * 2.9, 1.05, z), (g * 5.7, 1.05, z), .62, CZ, .8, 22, 8); M.cano((g * 2.86, 1.05, z), (g * 2.9, 1.05, z), .70, AZ, .3, 22, 2); M.caixa((g * 2.84, 1.05, z), (.06, .9, .9), AZ, .2); [M.caixa((g * x, .25, z), (.18, .5, 1.1), (.22, .24, .26), .2) for x in (3.5, 5.1)]; M.cano((g * 4.3, 1.65, z), (g * 4.3, 2.9, z), .05, CANO, .85)
        M.cano((g * 4.3, 2.9, .5), (g * 4.3, 2.9, 11.), .06, CANO, .85, 8, 12)
        for j in range(8): M.cilindro(g * (5.55 - (j % 2) * .55), 11.6 + (j // 2) * .6, .05, 1.15, .19, (.55, .57, .55) if j % 3 else VD, .5, 16, 4); M.cilindro(g * (5.55 - (j % 2) * .55), 11.6 + (j // 2) * .6, 1.15, 1.32, .07, CANO, .8, 8, 2)
        for j in range(7): z = 15.6 + j * .95; M.caixa((g * 5.5, 1.05, z), (.75, 2.1, .9), (.40, .42, .43), .15, div=.5); M.caixa((g * 5.11, 1.45, z), (.02, .55, .62), (.05, .07, .09), .2, div=.5); M.caixa((g * 5.10, 1.58, z - .1), (.02, .06, .24), (.15, .75, .45), 0, .7, 1); M.caixa((g * 5.10, 1.38, z + .1), (.02, .05, .16), (.85, .45, .10), 0, .7, 1)
        for j in range(3): M.cano((g * 3.2, .0, 23.4 + j * 1.1), (g * 3.2, 1.9, 23.4 + j * 1.1), .30, CZ, .85, 18, 6); M.cano((g * 3.2, 1.9, 23.4 + j * 1.1), (g * 3.2, 2.37, 23.4 + j * 1.1), .05, CANO, .85)
    return assa(M, lp, LB, nome=nome)
def vazio(nome, canos=True, teto=CRU):
    """o salao em outubro de 2009, sem maquina: so o encanamento pronto no alto (canos=True) ou nem isso"""
    M = Malha(); casca(M, LB, MEIA, PAR, ARCO, teto=teto if not canos else BRANCO, faixa=FAIXA if canos else CRU); lp = luzes(LB, 8, 2.9, 5.35, .72, QUENTE); calhas(M, lp); servico(M, LB, True)
    if canos:
        for g in (-1, 1):
            for x in (2.55, 3.15, 3.75, 4.35):
                for dx, rr in ((-.06, .034), (.09, .026)): M.cano((g * (x + dx), 2.37, .6), (g * (x + dx), 2.37, LB - .6), rr, CANO, .85, 8, 24)
                for j in range(44): z = 1.7 + j * .56; M.cano((g * x, 2.37, z), (g * x, 2.02, z), .014, CANO, .8, 4, 2); M.cilindro(g * x, z, 0, .10, .145, (.30, .32, .34), .3, 10, 2)
            for j in range(9): z = 1.2 + j * 3.1; M.caixa((g * 3.45, 2.44, z), (2.5, .05, .05), (.20, .30, .42), .2); M.caixa((g * 2.22, 1.22, z), (.05, 2.44, .05), (.20, .30, .42), .2); M.caixa((g * 4.68, 1.22, z), (.05, 2.44, .05), (.20, .30, .42), .2)
    else:
        r = np.random.default_rng(2)
        for g in (-1, 1):
            for j in range(9): z = 1.2 + j * 3.1; M.caixa((g * 2.22, 1.22, z), (.05, 2.44, .05), (.20, .30, .42), .2); M.caixa((g * 4.68, 1.22, z), (.05, 2.44, .05), (.20, .30, .42), .2)
            for j in range(16): z = r.uniform(1, LB - 6); x = g * r.uniform(2.5, 4.4); a = r.uniform(-.25, .25); l = r.uniform(2.5, 5.5); M.cano((x, .05 + r.uniform(0, .18), z), (x + np.sin(a) * l, .05 + r.uniform(0, .18), z + np.cos(a) * l), r.uniform(.026, .04), CANO, .85, 8)
    return assa(M, lp, LB, nome=nome)
def limpo(nome='limpo'):
    """o segundo salao duas semanas depois: nem cano, nem suporte; teto sem pintura"""
    M = Malha(); casca(M, LB, MEIA, PAR, ARCO, teto=CRU, faixa=CRU); lp = luzes(LB, 8, 2.9, 5.35, .72, QUENTE); calhas(M, lp); servico(M, LB, True)
    for g in (-1, 1):
        for x in (2.55, 3.15, 3.75, 4.35):
            for j in range(44): M.cilindro(g * x, 1.7 + j * .56, 0, .02, .05, (.16, .16, .16), .2, 8, 2)   # furos dos chumbadores
    return assa(M, lp, LB, nome=nome)
def balde(nome='balde'):
    """trecho do teto que 'faltou pintar': andaime, escada, lata de tinta e o pedaco branco recem-comecado"""
    M = Malha(); fx = [(-.1, .35, 12.3, 14.9), (.25, .62, 12.0, 15.2), (.62, .99, 12.5, 15.0), (.99, 1.36, 12.1, 14.6), (1.36, 1.72, 12.4, 15.3), (1.72, 2.09, 12.2, 14.2), (2.09, 2.40, 12.9, 14.7)]; mancha = lambda P, c: np.where(np.any([(P[..., 0] >= x0) & (P[..., 0] < x1) & (P[..., 2] >= z0) & (P[..., 2] < z1) for x0, x1, z0, z1 in fx], 0)[..., None], np.asarray((.80, .79, .75), 'f4'), c)   # passadas de rolo
    casca(M, LB, MEIA, PAR, ARCO, passo=.11, teto=CRU, faixa=CRU, mancha=mancha); lp = luzes(LB, 8, 2.9, 5.35, .72, QUENTE); calhas(M, lp); servico(M, LB, True); AM, MAD = (.66, .46, .07), (.46, .33, .19)
    for x in (.2, 2.2):
        for z in (12.4, 14.8): M.cano((x, 0, z), (x, 4.1, z), .028, AM, .3, 10, 12)
        for y in (.5, 1.5, 2.5, 3.5): M.cano((x, y, 12.4), (x, y, 14.8), .022, AM, .3, 8, 6)
        M.cano((x, .5, 12.4), (x, 2.5, 14.8), .018, AM, .3, 8, 6)
    for z in (12.4, 14.8):
        for y in (.5, 2.5, 3.5): M.cano((.2, y, z), (2.2, y, z), .022, AM, .3, 8, 5)
    for k in range(5): M.caixa((.38 + k * .41, 3.02, 13.6), (.38, .05, 2.7), MAD, 0, 0, .3)
    for bx, bz, ab in ((-.55, 15.2, 0), (-.95, 14.75, 1), (-.62, 14.55, 1)):
        M.cilindro(bx, bz, .01, .36, .15, (.70, .71, .73), .75, 24, 6, bool(ab)); M.cilindro(bx, bz, .10, .26, .1515, (.74, .72, .66), 0, 24, 2, False)
        if not ab: M.cilindro(bx, bz, .31, .315, .142, (.86, .85, .81), 0, 24, 2); M.cilindro(bx + .33, bz + .1, .005, .02, .15, (.70, .71, .73), .75, 24, 2)
    M.cano((-.55, .33, 15.1), (-.10, 1.45, 15.6), .016, MAD, 0, 8, 5); M.cano((-.70, .40, 15.02), (-.44, .36, 15.14), .045, (.84, .83, .79), 0, 12, 4)
    M.cilindro(.75, 13.0, 3.045, 3.40, .15, (.70, .71, .73), .75, 24, 6, False); M.cilindro(.75, 13.0, 3.36, 3.365, .142, (.86, .85, .81), 0, 24, 2); M.cilindro(1.15, 12.75, 3.045, 3.40, .15, (.70, .71, .73), .75, 24, 6); M.cano((1.5, 3.07, 12.7), (1.9, 3.07, 13.9), .016, MAD, 0, 8, 5); M.cano((1.78, 3.11, 13.95), (2.02, 3.11, 13.86), .045, (.84, .83, .79), 0, 12, 4)
    for g, x in ((-1, 2.9), (1, 3.3)):
        r = np.random.default_rng(4 + g)
        for j in range(12): z = r.uniform(1, LB - 6); xx = g * r.uniform(2.6, 4.2); a = r.uniform(-.2, .2); l = r.uniform(2.5, 5.5); M.cano((xx, .05 + r.uniform(0, .18), z), (xx + np.sin(a) * l, .05 + r.uniform(0, .18), z + np.cos(a) * l), r.uniform(.026, .04), CANO, .85, 8)
    return assa(M, lp, LB, nome=nome)
def sucata(nome='sucata'):
    """o salao depois do tranco: estimativa. Maquinas tombadas, canos soltos, po por cima"""
    M = Malha(); r = np.random.default_rng(12); PO = np.array((.33, .29, .235)); casca(M, LB, MEIA, PAR, ARCO, teto=(.40, .37, .33), faixa=(.24, .235, .22), piso=(.30, .265, .215)); lp = luzes(LB, 8, 2.9, 5.35, .72, tuple(.9 * q for q in QUENTE)); SJ = lambda c, k=.55: tuple(np.asarray(c) * (1 - k) + PO * k)
    for g in (-1, 1):
        y = lambda z: 4.55 - .9 * np.clip(np.sin((z + g * 3) * .23), 0, 1); zz = np.linspace(0, LB, 12); [M.cano((g * 5.35, y(zz[k]), zz[k]), (g * (5.35 - .5 * np.clip(np.sin((zz[k + 1] + g * 3) * .23), 0, 1)), y(zz[k + 1]), zz[k + 1]), .42, SJ((.66, .68, .70)), .3, 14, 2) for k in range(11)]
        for k, x in enumerate((2.55, 3.15, 3.75, 4.35)):
            for j in range(44 if k % 2 == 0 else 43):
                z = 1.7 + j * .56 + (0 if k % 2 == 0 else .28); X = g * x; q = r.random(); M.cilindro(X, z, 0, .10, .17, SJ((.30, .32, .34)), .2, 12, 2); cor = SJ(ACO if r.random() < .6 else ALUM, r.uniform(.25, .65)); met = .85 if r.random() < .5 else .3
                if q < .20: a = r.uniform(0, 6.28); i = r.uniform(.05, .22); M.cano((X, .10, z), (X + np.cos(a) * i, 1.38, z + np.sin(a) * i), .118, cor, met, 16, 5); M.cilindro(X + np.cos(a) * i, z + np.sin(a) * i, 1.375, 1.385, .118, cor, met, 16, 2)
                elif q < .78: a = r.uniform(0, 6.28); h = r.uniform(.12, .42); l = 1.3; c0 = np.array([X + r.uniform(-.3, .3), h, z + r.uniform(-.3, .3)]); d = np.array([np.cos(a) * l / 2, r.uniform(-.16, .16), np.sin(a) * l / 2]); p0, p1 = c0 - d, c0 + d; p0[1], p1[1] = max(p0[1], .12), max(p1[1], .12); p0[0], p1[0] = g * np.clip(abs(p0[0]), 1.95, 5.6), g * np.clip(abs(p1[0]), 1.95, 5.6); M.cano(p0, p1, .118, cor, met, 16, 5)
                else: M.cano((X, .1, z), (X + r.uniform(-.1, .1), r.uniform(.3, .8), z + r.uniform(-.1, .1)), .118, cor, met, 14, 3)
        for j in range(16): z = r.uniform(0, LB - 5); x = g * r.uniform(1.6, 4.9); h0, h1 = r.uniform(.3, 2.2), r.uniform(.05, .8); a = r.uniform(-.5, .5); l = r.uniform(2, 5); M.cano((x, h0, z), (x + np.sin(a) * l * .5, h1, z + l), r.uniform(.026, .036), SJ(CANO, .4), .8, 8)
        for j in range(9): z = 1.2 + j * 3.1; i = r.uniform(-.35, .35); M.cano((g * 2.22, 0, z), (g * (2.22 + i), 2.2, z + r.uniform(-.4, .4)), .03, SJ((.20, .30, .42)), .2, 4, 3)
        for j in range(5): z = r.uniform(2, LB - 2); M.cano((g * 2.9, 5.3, z), (g * 2.9 + r.uniform(-.5, .5), 3.6, z + 1.3), .05, SJ((.62, .62, .60)), 0, 4, 3)
    for j in range(190): x, z = r.uniform(-6, 6), r.uniform(0, LB); t = r.uniform(.03, .22) * (1 if r.random() < .9 else 2.2); M.caixa((x, t * .4, z), (t, t * .8, t * r.uniform(.6, 1.6)), SJ((.40, .36, .31), .4), 0, 0, 1)
    return assa(M, lp, LB, nome=nome)
def deposito(nome='deposito'):
    """estimativa: maquinas novas ainda na caixa, num salao sem uso"""
    M = Malha(); r = np.random.default_rng(6); casca(M, LB, MEIA, PAR, ARCO, teto=(.52, .50, .46)); lp = luzes(LB, 8, 2.9, 5.35, .72, QUENTE); calhas(M, lp); servico(M, LB); MAD, MA2 = np.array((.47, .33, .185)), np.array((.36, .25, .14))
    def engradado(x, z, y, aberto=False):
        w, h, l = .92, .62, 1.9; t = r.uniform(.88, 1.12); c = MAD * t
        if not aberto: M.caixa((x, y + h / 2, z), (w, h, l), c, 0, 0, .45)
        else:
            M.caixa((x, y + .03, z), (w, .06, l), c, 0, 0, .45); [M.caixa((x + q * (w / 2 - .02), y + h / 2, z), (.04, h, l), c, 0, 0, .45) for q in (-1, 1)]; [M.caixa((x, y + h / 2, z + q * (l / 2 - .02)), (w, h, .04), c, 0, 0, .45) for q in (-1, 1)]; M.caixa((x, y + .18, z), (w - .1, .22, l - .1), (.13, .14, .15), 0, 0, .3)
            for q in (-.26, 0, .26): M.cano((x + q, y + .40, z - .69), (x + q, y + .40, z + .69), .115, ACO, .92, 20, 6); [M.cano((x + q, y + .40, z + k * .5 - .035), (x + q, y + .40, z + k * .5 + .035), .124, (.16, .30, .52), .3, 20, 2) for k in (-1, 1)]; [M.cano((x + q, y + .40, z + k * .69), (x + q, y + .40, z + k * .71), .06, (.3, .32, .34), .3, 14, 2) for k in (-1, 1)]
        for q in (-.7, 0, .7):
            for u in (-1, 1): M.caixa((x + u * (w / 2 + .012), y + h / 2, z + q), (.025, h, .09), MA2 * t, 0, 0, .5)
            if not aberto: M.caixa((x, y + h + .012, z + q), (w, .025, .09), MA2 * t, 0, 0, .5)
        for q in (-1, 1): M.caixa((x, y - .05, z + q * .6), (w, .10, .10), MA2, 0, 0, .5)
    for g in (-1, 1):
        for k in range(12):
            z = 1.35 + k * 2.15
            for col, x in enumerate((2.6, 3.72, 4.84)):
                n = (3 if col == 2 else 2 if col == 1 else 1) if not (g > 0 and k in (5, 6) and col < 2) else 0
                for a in range(n): engradado(g * x, z + r.uniform(-.05, .05), .10 + a * .74)
    engradado(2.75, 1.35 + 5 * 2.15 + .2, .10, True); M.caixa((3.95, .55, 1.35 + 5 * 2.15 + .9), (.05, .92, 1.9), MAD, 0, 0, .45)
    return assa(M, lp, LB, nome=nome)
def cilindros(nome='cilindros', L=9.):
    """estimativa: poucos cilindros bastam para o uranio a 60%"""
    M = Malha(); casca(M, L, 3.4, 2.5, .9, .22, teto=(.50, .49, .46), faixa=(.30, .36, .40), piso=(.34, .345, .34), hf=1.1); lp = [(-1.3, 2.95, 3.0, .6, (4.3, 4.1, 3.7)), (1.3, 2.95, 6.0, .6, (4.3, 4.1, 3.7)), (0, 2.95, 7.9, .6, (3.4, 3.2, 2.9))]; calhas(M, lp); X, Y = np.meshgrid(np.linspace(-3.4, 3.4, 30), np.linspace(0, 3.4, 16), indexing='ij'); M.grade(np.stack([X, Y, np.full_like(X, L - .02)], -1), (.50, .49, .46), inverte=False); AZ = (.17, .29, .44)
    for f, z in enumerate((5.6, 7.1)):
        for k in range(6):
            x = -2.25 + k * .9 + (f * .0); M.cilindro(x, z, .16, .80, .115, (.62, .65, .67), .85, 28, 8, False); a = np.linspace(0, np.pi / 2, 6); [M.cilindro(x, z, .80 + .09 * np.sin(a[q]), .80 + .09 * np.sin(a[q + 1]), .115 * np.cos(a[q]) + .012, (.62, .65, .67), .85, 28, 2, False, .115 * np.cos(a[q + 1]) + .012) for q in range(5)]
            M.cilindro(x, z, .885, .96, .028, (.72, .55, .22), .85, 14, 2); M.cano((x - .05, .935, z), (x + .07, .935, z), .018, (.72, .55, .22), .85, 10, 2); M.cilindro(x, z, .55, .62, .1165, (.74, .55, .07), .0, 28, 2, False); M.cilindro(x, z, .10, .16, .15, (.24, .26, .28), .3, 20, 2)
            for u in (-1, 1):
                for w in (-1, 1): M.caixa((x + u * .29, .58, z + w * .29), (.035, 1.16, .035), AZ, .2, 0, .3)
                for y in (.08, .62, 1.15): M.caixa((x + u * .29, y, z), (.035, .035, .58), AZ, .2, 0, .3); M.caixa((x, y, z + u * .29), (.58, .035, .035), AZ, .2, 0, .3)
    return assa(M, lp, L, nome=nome, alcance=12)
def sala(nome='sala', L=32.):
    """casa de maquinas da ventilacao, entre o poco e o salao: estimativa"""
    M = Malha(); casca(M, L, 6., 6.6, 1.8, .5, teto=(.50, .48, .44), faixa=(.34, .36, .37), piso=(.31, .315, .31)); lp = luzes(L, 6, 2.6, 7.2, .72, (13., 12.2, 10.6)); calhas(M, lp)
    for g in (-1, 1):
        for z in (14., 20., 26.): M.cano((g * 3.2, 1.9, z - 1.7), (g * 3.2, 1.9, z + 1.7), 1.45, (.42, .47, .50), .7, 26, 6); M.cano((g * 3.2, 1.9, z - 1.75), (g * 3.2, 1.9, z - 1.68), 1.58, (.16, .28, .45), .3, 26, 2); M.cano((g * 3.2, 1.9, z + 1.68), (g * 3.2, 1.9, z + 1.75), 1.58, (.16, .28, .45), .3, 26, 2); M.caixa((g * 3.2, .25, z), (1.8, .5, 2.6), (.24, .25, .26), .2)
        M.cano((g * 3.2, 5.3, 8.), (g * 3.2, 5.3, L), .75, (.60, .62, .64), .75, 16, 18); M.caixa((g * 4.9, 1.1, 6.), (1.2, 2.2, 4.), (.40, .42, .43), .15)
    return assa(M, lp, L, nome=nome, alcance=20)
def tunel(nome='tunel', L=12.):
    M = Malha(); casca(M, L, 3.1, 2.7, 2.6, .35, teto=(.46, .44, .41), faixa=(.40, .385, .36), piso=(.25, .245, .24), hf=.9); lp = [(.0, 5.02, L / 2, .72, (11.5, 10.2, 8.0))]; calhas(M, lp)
    M.cano((-2.82, 2.55, 0), (-2.82, 2.55, L), .16, (.58, .60, .62), .6, 12, 18); M.cano((-2.88, 2.10, 0), (-2.88, 2.10, L), .09, (.50, .18, .12), .3, 10, 18); M.caixa((2.85, 2.75, L / 2), (.35, .08, L), (.33, .35, .37), .4, div=.5)
    for z in (0., 3., 6., 9.):
        for g in (-1, 1): M.caixa((g * 3.06, 1.35, z + .02), (.06, 2.7, .09), (.30, .285, .265), div=.5)
    for g in (-1, 1): M.caixa((g * 2.85, .09, L / 2), (.5, .18, L), (.40, .39, .37), div=.5); M.caixa((g * 2.55, .184, L / 2), (.09, .006, L), AMAR, div=.5)
    return assa(M, lp, L, alcance=20, nome=nome)
if __name__ == '__main__':
    q = sys.argv[1:] or ['salaoA', 'salaoB', 'meio', 'montado', 'arrancado', 'tunel', 'limpo', 'balde', 'sucata', 'deposito', 'cilindros', 'sala']; J = {}
    try: J = json.load(open(SAI + 'blocos.json'))
    except Exception: pass
    for x in q: J[x] = {'salaoA': lambda: salao('salaoA', 'A'), 'salaoB': lambda: salao('salaoB', 'B'), 'montado': lambda: vazio('montado', True), 'arrancado': lambda: vazio('arrancado', False), 'tunel': tunel, 'meio': meio, 'limpo': limpo, 'balde': balde, 'sucata': sucata, 'deposito': deposito, 'cilindros': cilindros, 'sala': sala}[x]()
    json.dump(J, open(SAI + 'blocos.json', 'w'))
