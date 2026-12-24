"""Cenarios 3D: texturas pintadas por codigo e pecas de construcao."""
import numpy as np, cv2, math
from scipy.spatial import cKDTree
import pintura as P2, motor as m, costura as K, pintura as Pt
from pintura import Tela2D, rgb
def C(h): return np.array(rgb(h), np.float32) * 255
def ruido(n, esc, seed=0, oit=4, per=True):
    """ruido suave que emenda nas bordas, media 0, desvio 1"""
    r = np.random.RandomState(seed); o = np.zeros((n, n), np.float32); a = 1.
    for k in range(oit):
        g = max(2, int(esc * 2 ** k)); 
        if g > n: break
        q = r.randn(g, g).astype(np.float32); q = np.pad(q, 2, mode='wrap'); s = n / g; M = np.float32([[1 / s, 0, 2 - .5 + .5 / s], [0, 1 / s, 2 - .5 + .5 / s]]); o += a * cv2.warpAffine(q, M, (n, n), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP); a *= .55
    return (o - o.mean()) / (o.std() + 1e-6)
def assa(alt, cor, forca=1., luz=(-.55, -.65, .75), cav=.55, raio=9):
    """pinta o relevo: luz de cima/esquerda e escuro nas frestas"""
    alt = np.asarray(alt, np.float32)
    gx = cv2.Sobel(alt, cv2.CV_32F, 1, 0, ksize=3, borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT) * forca; gy = cv2.Sobel(alt, cv2.CV_32F, 0, 1, ksize=3) * forca; n = np.dstack([-gx, -gy, np.ones_like(alt)]); n /= np.linalg.norm(n, axis=2, keepdims=True); l = np.array(luz, np.float32); l /= np.linalg.norm(l); d = np.clip((n * l).sum(2), 0, 1) / l[2]; c = alt - cv2.GaussianBlur(alt, (0, 0), raio); c = np.clip(1 + c * cav, .35, 1.2); return np.clip(cor * (.45 + .55 * d)[..., None] * c[..., None], 0, 255)
def rgba(a): return np.dstack([np.clip(a, 0, 255).astype(np.uint8), np.full(a.shape[:2], 255, np.uint8)])
def voronoi(n, pts, rep=True):
    """devolve (id, d1, d2) com emenda nas bordas; pts em 0..1"""
    P = np.concatenate([pts + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]) if rep else pts; ids = np.tile(np.arange(len(pts)), 9) if rep else np.arange(len(pts)); g = (np.arange(n) + .5) / n; X, Y = np.meshgrid(g, g); d, i = cKDTree(P).query(np.stack([X.ravel(), Y.ravel()], 1), k=2, workers=-1); return ids[i[:, 0]].reshape(n, n), d[:, 0].reshape(n, n).astype(np.float32), d[:, 1].reshape(n, n).astype(np.float32)
def pontos(k, seed=0, jit=.38, tijolo=False, kx=None):
    r = np.random.RandomState(seed); kx = kx or k; X, Y = np.meshgrid(np.arange(kx), np.arange(k)); X = X + (.5 * (Y % 2) if tijolo else 0); p = np.stack([(X.ravel() + .5 + r.uniform(-jit, jit, k * kx)) / kx, (Y.ravel() + .5 + r.uniform(-jit, jit, k * kx)) / k], 1); return p % 1
def tx_pedras(n=1024, k=9, tons=('#a59f92', '#8f8b83', '#b5ab98', '#9a9387', '#847f78'), junta='#5a5244', seed=2, jit=.36, kx=None, tijolo=False, junta_w=.012, grama=None, relevo=5.):
    """calcada de pedra irregular"""
    p = pontos(k, seed, jit, tijolo, kx); i, a, b = voronoi(n, p); w = ruido(n, 5, seed + 5) * .0035; e = (b - a) * .5 + w; r = np.random.RandomState(seed + 1); T = np.array([C(t) for t in tons]); base = T[r.randint(0, len(tons), len(p))] * r.uniform(.90, 1.10, (len(p), 1)); cor = base[i]; f = ruido(n, 24, seed + 2)[..., None]; g = ruido(n, 5, seed + 3)[..., None]; cor = cor * (1 + .045 * f + .05 * g)
    s = K.suav(np.clip((e - junta_w * .35) / (junta_w * 1.9), 0, 1)); alt = s * (1 + .10 * ruido(n, 9, seed + 4)) + .05 * ruido(n, 40, seed + 6) * s; jc = C(junta) * (1 + .10 * ruido(n, 30, seed + 7)[..., None])
    if grama: gm = np.clip(ruido(n, 4, seed + 9) * .5 + .5, 0, 1)[..., None]; jc = jc * (1 - gm) + C(grama) * (1 + .22 * ruido(n, 60, seed + 8)[..., None]) * gm
    q = np.clip((e - junta_w * .25) / (junta_w * .55), 0, 1)[..., None]; cor = jc * (1 - q) + cor * q; borda = np.exp(-((e - junta_w * 1.2) / (junta_w * .5)) ** 2)[..., None]; cor = cor * (1 + .05 * borda); return rgba(assa(alt, cor, relevo, raio=n / 110))
def tx_blocos(n=1024, kx=5, ky=8, cor='#e2cfa8', junta='#b09768', seed=3, var=.07, jw=.006, relevo=2.2, aspero=.06):
    """parede de blocos retos de pedra, fiada sim fiada nao"""
    r = np.random.RandomState(seed); X, Y = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n); iy = (Y * ky).astype(int); fy = Y * ky - iy; lx = X * kx + .5 * (iy % 2); ix = lx.astype(int) % kx; fx = lx - lx.astype(int); w = ruido(n, 9, seed) * .0016; e = np.minimum(np.minimum(fx, 1 - fx) / kx, np.minimum(fy, 1 - fy) / ky) + w; t = r.uniform(1 - var, 1 + var, (ky, kx))[iy, ix][..., None]; mz = (r.uniform(-1, 1, (ky, kx))[iy, ix])[..., None] * np.array([5, 0, -7]); c = (C(cor) + mz) * t * (1 + .035 * ruido(n, 12, seed + 1)[..., None]); s = K.suav(np.clip(e / (jw * 2.0), 0, 1)); alt = s * (1 + aspero * ruido(n, 34, seed + 2)); q = np.clip(e / jw, 0, 1)[..., None]; return rgba(assa(alt, C(junta) * (1 - q) + c * q, relevo, raio=n / 120))
def tx_grama(n=1024, cor=('#6f9a3e', '#5c8635', '#86ab4b'), seed=4, flor=True):
    r = np.random.RandomState(seed); a = ruido(n, 4, seed)[..., None]; b = ruido(n, 60, seed + 1, 3)[..., None]; c = C(cor[0]) * (1 + .10 * a + .06 * b); im = np.clip(c, 0, 255).astype(np.uint8).copy()
    for _ in range(9000):
        x, y = r.randint(0, n, 2); l = r.randint(10, 26); q = r.uniform(-.7, .7); co = C(cor[r.randint(0, 3)]) * r.uniform(.72, 1.22); p1 = (int(x + l * math.sin(q)), int(y - l * math.cos(q)))
        for ox in (0, -n if x > n - 30 else n if x < 30 else 0):
            for oy in (0, -n if y > n - 30 else n if y < 30 else 0): cv2.line(im, (x + ox, y + oy), (p1[0] + ox, p1[1] + oy), tuple(float(v) for v in np.clip(co, 0, 255)), r.randint(1, 3), cv2.LINE_AA)
    if flor:
        for _ in range(60): x, y = r.randint(10, n - 10, 2); cv2.circle(im, (int(x), int(y)), r.randint(3, 6), tuple(float(v) for v in C(['#f3e27a', '#ffffff', '#f0b7c9'][r.randint(3)])), -1, cv2.LINE_AA)
    return rgba(im.astype(np.float32))
def tx_reboco(cor='#e9dcc3', n=1024, seed=1, sujo=.5, base=None, rachas=5):
    a = ruido(n, 3, seed); b = ruido(n, 40, seed + 1, 3); c = C(cor) * (1 + .035 * a + .025 * b)[..., None]; v = np.linspace(0, 1, n)[:, None]; s = np.clip((v - .72) / .28, 0, 1) ** 1.5 * (.6 + .4 * np.clip(ruido(n, 6, seed + 2), -1, 1)); c = c * (1 - .28 * sujo * s[..., None]) ; e = np.clip(ruido(n, 5, seed + 3) - 1.1, 0, 1)[..., None]; c = c * (1 - .16 * e); im = np.clip(c, 0, 255).astype(np.uint8).copy(); r = np.random.RandomState(seed + 7)
    for _ in range(rachas):
        p = np.array([r.uniform(0, n), r.uniform(0, n)]); d = r.uniform(0, 6.28); L = [p.copy()]
        for _ in range(r.randint(6, 14)): d += r.uniform(-.7, .7); p = p + np.array([math.cos(d), math.sin(d)]) * r.uniform(8, 26); L.append(p.copy())
        cv2.polylines(im, [np.int32(L)], False, tuple(float(x) for x in C(cor) * .72), 2, cv2.LINE_AA)
    if base: k = np.clip((v - (.86 + .012 * ruido(n, 7, seed + 9)[:, :])) * 60, 0, 1)[..., None]; im = im * (1 - k) + C(base) * (1 + .05 * b[..., None]) * k
    return rgba(im.astype(np.float32))
def tx_madeira(cor='#6b4630', n=512, tabuas=1, seed=1, horiz=False, junta='#2c1a10'):
    r = np.random.RandomState(seed); u = np.linspace(0, tabuas, n, endpoint=False)[None]; q = u.astype(int); f = u - q; v = np.linspace(0, 1, n)[:, None]; w = ruido(n, 3, seed) * .05; g = np.zeros((n, n), np.float32)
    for k in range(tabuas): ph = r.rand(3) * 9; x = f + w; g += np.where(q == k, .5 * np.sin((x * 9 + .35 * np.sin(v * 5 + ph[0]) + ph[1]) * 6.28) + .5 * np.sin((x * 23 + .2 * np.sin(v * 9 + ph[2])) * 6.28), 0)
    t = r.uniform(.86, 1.12, tabuas)[q]; c = C(cor) * (t * (1 + .08 * g + .05 * ruido(n, 50, seed + 2, 2)))[..., None]; 
    if P2.ANIME:  # madeira de desenho: cor chapada e poucos veios riscados
        gn = cv2.GaussianBlur(g, (0, 0), 1.2); li = P2._ss(.62, .74, gn) * P2._ss(-.35, .25, ruido(n, 5, seed + 9)); so_ = P2._ss(.10, .22, cv2.GaussianBlur(ruido(n, 4, seed + 4, 2).astype(np.float32), (0, 0), 5)); c = C(cor) * (t * (1.02 - .17 * li - .07 * so_))[..., None]
    if tabuas > 1: e = np.minimum(f, 1 - f) * n / tabuas; k = np.clip(e / 2.6, 0, 1)[..., None]; c = C(junta) * (1 - k) + c * k; hl = np.exp(-((f * n / tabuas - 5) / 2.5) ** 2)[..., None]; c = c * (1 + .14 * hl)
    o = rgba(c * np.ones((n, 1, 1), np.float32) if c.shape[0] == 1 else c); o = np.ascontiguousarray(np.rot90(o)) if horiz else o; CRU.append(o); return o
def tx_telha(cor='#b5583a', n=1024, linhas=12, col=16, seed=3):
    r = np.random.RandomState(seed); X, Y = np.meshgrid(np.arange(n) / n, np.arange(n) / n); ly = Y * linhas; iy = ly.astype(int); fy = ly - iy; lx = X * col + .5 * (iy % 2); ix = lx.astype(int) % col; fx = lx - lx.astype(int); arco = np.sqrt(np.clip(1 - ((fx - .5) * 2) ** 2, 0, 1)); t = r.uniform(.78, 1.16, (linhas, col))[iy, ix]; mx = r.uniform(-1, 1, (linhas, col))[iy, ix][..., None] * np.array([10, 4, 0]); sh = .55 + .45 * arco - .10 * (fx - .5); q = np.clip((fy) / .16, 0, 1); q = .45 + .55 * q; pe = 1 + .12 * np.exp(-((fy - .9) / .08) ** 2); c = (C(cor) + mx) * (t * sh * q * pe * (1 + .04 * ruido(n, 40, seed + 2)))[..., None]; return rgba(c)
def tx_xadrez(a='#e8e2d6', b='#b9ae9c', n=1024, k=4, veio=True, seed=3, junta='#8d8474'):
    X, Y = np.meshgrid(np.arange(n) * k / n, np.arange(n) * k / n); i, j = X.astype(int), Y.astype(int); q = ((i + j) % 2)[..., None]; c = C(a) * (1 - q) + C(b) * q; r = np.random.RandomState(seed); t = r.uniform(.95, 1.04, (k, k))[j, i][..., None]; v = np.abs(ruido(n, 3, seed + 1, 5) + .4 * ruido(n, 9, seed + 2)); vv = np.exp(-(v / .09) ** 2)[..., None]; c = c * t * (1 - .10 * vv * veio) * (1 + .02 * ruido(n, 6, seed + 4)[..., None]); e = np.minimum(np.minimum(X - i, 1 - X + i), np.minimum(Y - j, 1 - Y + j)) * n / k; k2 = np.clip(e / 2.2, 0, 1)[..., None]; return rgba(C(junta) * (1 - k2) + c * k2)

CRU = []  # texturas que ja nascem chapadas (nao passam pelo pincel)
class Cenario:
    def __init__(s): s.mats = []; s.P, s.N, s.UV, s.T, s.TM = [], [], [], [], []; s.nv = 0; s.dina = []
    def mat(s, img=None, **k):
        k = {**dict(cont=0, rim=0, sombra=(.60, .54, .70), rampa=(-.05, .45)), **k}
        if img is not None:
            if P2.ANIME and not any(img is x for x in CRU): img = P2.pincel(img, max(2, int(round(img.shape[0] / 1024 * 6))), 2)
            k['tex'] = m.textura(img)
        s.mats.append(m.material(**k)); return len(s.mats) - 1
    def cor(s, h, **k): return s.mat(None, cor=(*m.lin(h), 1), **k)
    def poe(s, g, mat, pos=(0, 0, 0), rot=0., esc=1., rx=0., rz=0.):
        p, n, uv, t = g[:4]; e = np.asarray(esc, float); p = p * e; n = n / np.where(np.abs(e) < 1e-6, 1, e); 
        for ang, ax in ((rx, 0), (rz, 2), (rot, 1)):
            if ang: c, q = math.cos(math.radians(ang)), math.sin(math.radians(ang)); R = {0: [[1, 0, 0], [0, c, -q], [0, q, c]], 1: [[c, 0, q], [0, 1, 0], [-q, 0, c]], 2: [[c, -q, 0], [q, c, 0], [0, 0, 1]]}[ax]; R = np.array(R); p = p @ R.T; n = n @ R.T
        n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); s.P.append((p + np.asarray(pos)).astype(np.float32)); s.N.append(n.astype(np.float32)); s.UV.append(np.asarray(uv, np.float32)); s.T.append(np.asarray(t, np.int32) + s.nv); s.TM.append(np.full(len(t), mat, np.int32)); s.nv += len(p); return s
    def chao(s, mat, x0, x1, z0, z1, y=0., passo=.25, uvm=.5, ond=None):
        nx, nz = max(2, int((x1 - x0) / passo) + 1), max(2, int((z1 - z0) / passo) + 1); X, Z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz)); Y = np.full_like(X, y) if ond is None else y + ond(X, Z); g = K.grade(np.stack([X, Y, Z], -1), uv=np.stack([X * uvm, Z * uvm], -1)); 
        if g[1][:, 1].mean() < 0: g = K.grade(np.stack([X, Y, Z], -1), uv=np.stack([X * uvm, Z * uvm], -1), inv=True)
        return s.poe(g, mat)
    def parede(s, mat, a, b, h, y=0., passo=.22, uvm=None, u0=0., furos=(), esp=0.):
        """parede de a (x,z) ate b (x,z) com altura h; a frente fica a direita de quem vai de a para b... furos = [(u0,u1,y0,y1)] em metros"""
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); us = np.unique(np.concatenate([np.linspace(0, L, max(2, int(L / passo) + 1))] + [np.array(f[:2]) for f in furos])); vs = np.unique(np.concatenate([np.linspace(0, h, max(2, int(h / passo) + 1))] + [np.array(f[2:]) for f in furos])); U, V = np.meshgrid(us, vs); X = a[0] + (b[0] - a[0]) * U / L; Z = a[1] + (b[1] - a[1]) * U / L; uvm = uvm or 1 / h; g = K.grade(np.stack([X, V + y, Z], -1), uv=np.stack([u0 + U * uvm, 1 - V * uvm], -1))
        d = (b - a) / L; nd = np.array([-d[1], 0, d[0]]); 
        if (g[1] @ nd).mean() < 0: g = K.grade(np.stack([X, V + y, Z], -1), uv=np.stack([u0 + U * uvm, 1 - V * uvm], -1), inv=True)
        if len(furos): ce = np.stack([U, V], -1).reshape(-1, 2)[g[3]].mean(1); ok = np.ones(len(ce), bool); [ok.__iand__(~((ce[:, 0] > f[0]) & (ce[:, 0] < f[1]) & (ce[:, 1] > f[2]) & (ce[:, 1] < f[3]))) for f in furos]; g = (g[0], g[1], g[2], g[3][ok])
        return s.poe(g, mat)
    def caixa(s, mat, c, t, rot=0., uvm=None, sub=None, rz=0., rx=0.):
        g = list(K.caixa((0, 0, 0), t)); 
        if uvm: p, n = g[0], g[1]; ax = np.abs(n).argmax(1); g[2] = np.where((ax == 0)[:, None], p[:, [2, 1]], np.where((ax == 1)[:, None], p[:, [0, 2]], p[:, [0, 1]])) * [uvm, -uvm]
        return s.poe(g, mat, c, rot, rz=rz, rx=rx)
    def cartao(s, mat, c, w, h, rot=0., incl=0.):
        """placa em pe (folhagem, bandeira), base no ponto c"""
        g = K.grade(np.array([[[-w / 2, 0, 0], [w / 2, 0, 0]], [[-w / 2, h, 0], [w / 2, h, 0]]], float), uv=np.array([[[0, 1], [1, 1]], [[0, 0], [1, 0]]], float)); g = (g[0], np.tile([0, .9, .43], (4, 1)), g[2], g[3]); return s.poe(g, mat, c, rot, rx=incl)
    def pronto(s, ao=.55, raios=40, forca=.95, extra=None):
        p, n, uv, t, tm = (np.ascontiguousarray(np.concatenate(x)) for x in (s.P, s.N, s.UV, s.T, s.TM)); o = np.ones(len(p), np.float32)
        if ao:
            solido = np.array([not x.semluz and x.corte == 0 and x.camada == 0 for x in s.mats]); q = np.ascontiguousarray(t[solido[tm]], np.int32); m.L.ao_vert(len(p), m.P(p), m.P(n), len(q), m.P(q), len(p), m.P(p), m.P(n), ao, raios, m.P(o)); sl = np.zeros(len(p), bool); sl[np.unique(t[~solido[tm]])] = True; o = np.where(sl, 1, np.clip((o - .10) / .80, 0, 1) ** forca).astype(np.float32)
        s.lote = dict(p=p, n=n, uv=np.ascontiguousarray(uv, np.float32), ao=np.ascontiguousarray(o), tri=np.ascontiguousarray(t, np.int32), tm=np.ascontiguousarray(tm, np.int32), mats=s.mats); return s

# ------------------------------------------------------------ pecas prontas
def ceu(s, cima='#5fa7e6', baixo='#d9eefb', nuvem=True, raio=46, seed=3, sol=None):
    n = 1024; v = np.linspace(0, 1, n)[:, None, None]; c = C(cima) * (1 - v ** 1.15) + C(baixo) * v ** 1.15; c = np.repeat(c, n * 2, 1).astype(np.float32)
    if nuvem:
        r = np.random.RandomState(seed); a = np.zeros((n, n * 2), np.float32)
        for _ in range(15):
            x, y = r.uniform(0, 2 * n), r.uniform(.42, .88) * n; k = r.uniform(.5, 1.25)
            for _ in range(16): dx, dy = r.normal(0, 95 * k), -abs(r.normal(0, 26 * k)); rr = int(r.uniform(16, 46) * k); [cv2.circle(a, (int((x + dx) % (2 * n)) + q_ * 2 * n, int(y + dy)), rr, 1., -1, cv2.LINE_AA) for q_ in (-1, 0, 1)]
        b = cv2.GaussianBlur(a, (0, 0), 7); b2 = cv2.GaussianBlur(np.roll(a, 16, 0), (0, 0), 20); al = np.clip(b * 1.25, 0, 1)[..., None] * .92
        if P2.ANIME: aw = np.tile(a, (1, 3)); b = cv2.GaussianBlur(aw, (0, 0), 6)[:, 2 * n:4 * n]; bs = cv2.GaussianBlur(np.roll(aw, 20, 0) * (1 - np.roll(aw, -26, 0) * 0), (0, 0), 12)[:, 2 * n:4 * n]; up = cv2.GaussianBlur(np.roll(aw, -34, 0), (0, 0), 9)[:, 2 * n:4 * n]; al = P2._ss(.44, .54, b)[..., None]; som_ = (1 - P2._ss(.42, .50, up))[..., None]; c = c * (1 - al) + (np.array([255, 255, 255.]) * (1 - som_) + np.array([206, 224, 245.]) * som_) * al; al = np.zeros_like(al)
        tom = np.array([255, 255, 255.]) * (1 - .20 * np.clip(b2[..., None] - .25, 0, 1)) - np.array([22, 12, 0]) * np.clip(b2[..., None] - .25, 0, 1); c = c * (1 - al) + tom * al
    mt = s.mat(rgba(c), semluz=1, projeta=0); a = np.linspace(-np.pi, np.pi, 49); ys = np.linspace(26, -4, 9); P = np.stack([np.stack([np.sin(a) * raio, np.full(49, y), np.cos(a) * raio], 1) for y in ys]); u, w = np.meshgrid(np.linspace(0, 2, 49), np.linspace(0, 1, 9)); s.poe(K.grade(P, uv=np.stack([u, w], -1), inv=True), mt); tampa(s, mt, raio); return s
def tampa(s, mt, raio, y=26.):
    """fecha o ceu em cima, para a camera poder olhar para o alto"""
    a = np.linspace(-np.pi, np.pi, 49); P = np.stack([np.stack([np.sin(a) * r_, np.full(49, h), np.cos(a) * r_], 1) for r_, h in ((.01, y + 24), (raio * .35, y + 20), (raio * .7, y + 12), (raio, y - .05))]); s.poe(K.grade(P, uv=np.full((4, 49, 2), .002), inv=True), mt); return s
def tufo_tex(seed=1, cor=('#5f8f34', '#79a845', '#4a7529'), flor=None, n=256, folhas=34, alt=.9):
    """moita de capim (com ou sem flor) em fundo transparente"""
    r = np.random.RandomState(seed); t = Tela2D(n, cor='#5f8f34', alfa=0); c = t.c
    for k in range(folhas):
        x = r.uniform(.22, .78); h = r.uniform(.45, 1.) * alt; dx = (x - .5) * r.uniform(.6, 1.3) + r.uniform(-.10, .10); w = r.uniform(.018, .034); c.move_to(x - w, 1); c.curve_to(x - w * .7, 1 - h * .5, x + dx * .45 - w * .4, 1 - h * .8, x + dx, 1 - h); c.curve_to(x + dx * .45 + w * .6, 1 - h * .75, x + w, 1 - h * .45, x + w, 1); c.close_path(); t.enche(cor[r.randint(len(cor))])
    if flor:
        for k in range(r.randint(5, 9)):
            x, y = r.uniform(.15, .85), r.uniform(.08, .5); q = r.uniform(.035, .055); co = flor[r.randint(len(flor))]
            for j in range(5): a = j * 1.2566 + r.rand(); t.circ(x + math.cos(a) * q * .8, y + math.sin(a) * q * .8, q * .62, co)
            t.circ(x, y, q * .42, '#ffe27a')
    return t.img()
def espalha(s, mats, regiao, n, w=(.30, .50), h=(.22, .42), seed=1, evita=None):
    r = np.random.RandomState(seed); x0, x1, z0, z1 = regiao
    for _ in range(n):
        x, z = r.uniform(x0, x1), r.uniform(z0, z1)
        if evita and evita(x, z): continue
        a = r.uniform(-35, 35); mt = mats[r.randint(len(mats))]; W, H = r.uniform(*w), r.uniform(*h); s.cartao(mt, (x, -.01, z), W, H, a); s.cartao(mt, (x, -.01, z), W, H, a + 90)
def arvore(s, x, z, h=3.2, r_=1.25, seed=1, cor=('#5d9438', '#76ad48', '#497a2b'), tronco='#6b4a33', cheio=70):
    r = np.random.RandomState(seed); mt = s.mat(tx_madeira(tronco, 256, 1, seed), rim=.1); s.poe(K.tubo([(x, -.1, z), (x + .04, h * .3, z), (x - .05, h * .6, z + .03), (x, h * .8, z)], lambda t: .15 * (1 - .6 * t) + .05 * math.exp(-t * 14), 10, 14), mt); t = Tela2D(256, cor=cor[0], alfa=0)
    for k in range(120): a, q = r.uniform(0, 6.28), r.uniform(0, 1) ** .6 * .44; t.c.save(); t.c.translate(.5 + math.cos(a) * q, .5 + math.sin(a) * q); t.c.rotate(r.uniform(0, 6.28)); t.c.scale(1, .55); t.circ(0, 0, r.uniform(.035, .06), cor[r.randint(3)]); t.c.restore()
    f = s.mat(t.img(), corte=.5, dupla=1, sombra=(.55, .55, .62)); c = np.array([x, h * .92, z]); ps, ns, uv, ts = [], [], [], []
    for k in range(cheio):
        d = r.randn(3); d /= np.linalg.norm(d); d[1] = abs(d[1]) * .9 - .25; q = c + d * r_ * r.uniform(.55, 1.0) * [1, .82, 1]; e = r_ * r.uniform(.55, .85); a = r.uniform(0, 3.14); u = np.array([math.cos(a), r.uniform(-.3, .3), math.sin(a)]); u /= np.linalg.norm(u); v = np.cross(u, [math.sin(a), .2, -math.cos(a)]); v /= np.linalg.norm(v); b = len(ps); ps += [q - u * e / 2 - v * e / 2, q + u * e / 2 - v * e / 2, q + u * e / 2 + v * e / 2, q - u * e / 2 + v * e / 2]; dn = q - c + [0, .35, 0]; dn /= np.linalg.norm(dn); ns += [dn] * 4; uv += [[0, 1], [1, 1], [1, 0], [0, 0]]; ts += [[b, b + 1, b + 2], [b, b + 2, b + 3]]
    s.poe((np.array(ps), np.array(ns), np.array(uv), np.array(ts)), f)
def telhado(s, mat, x0, x1, z0, z1, y, alt, beiral=.25, eixo='x', uvm=.55, tampa=None):
    """duas aguas; cumeeira ao longo de eixo"""
    if eixo == 'x':
        zc = (z0 + z1) / 2; k = (z1 - z0) / 2; e = beiral / k * alt
        for sg in (1, -1):
            zb = zc + sg * (k + beiral); us = np.linspace(x0 - beiral, x1 + beiral, 14); vs = np.linspace(0, 1, 7); U, V = np.meshgrid(us, vs); Z = zc + (zb - zc) * V; Y = y + alt - (alt + e) * V; Lv = math.hypot(k + beiral, alt + e); g = K.grade(np.stack([U, Y, Z], -1), uv=np.stack([U * uvm, V * Lv * uvm], -1)); g = K.grade(np.stack([U, Y, Z], -1), uv=np.stack([U * uvm, V * Lv * uvm], -1), inv=True) if g[1][:, 1].mean() < 0 else g; s.poe(g, mat)
    else:
        xc = (x0 + x1) / 2; k = (x1 - x0) / 2; e = beiral / k * alt
        for sg in (1, -1):
            xb = xc + sg * (k + beiral); us = np.linspace(z0 - beiral, z1 + beiral, 14); vs = np.linspace(0, 1, 7); U, V = np.meshgrid(us, vs); X = xc + (xb - xc) * V; Y = y + alt - (alt + e) * V; Lv = math.hypot(k + beiral, alt + e); q = np.stack([X, Y, U], -1); uv = np.stack([U * uvm, V * Lv * uvm], -1); g = K.grade(q, uv=uv); g = K.grade(q, uv=uv, inv=True) if g[1][:, 1].mean() < 0 else g; s.poe(g, mat)
        if tampa is not None:
            for zz, sg in ((z1, 1), (z0, -1)): p = np.array([[x0, y, zz], [x1, y, zz], [xc, y + alt, zz]]); s.poe((p, np.tile([0, 0, sg], (3, 1)), np.array([[0, 1], [1, 1], [.5, .3]]), np.array([[0, 1, 2]] if sg > 0 else [[0, 2, 1]])), tampa)
