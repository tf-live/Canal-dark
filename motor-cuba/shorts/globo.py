"""O globo dos Shorts do El Nino: a Terra da NASA (Blue Marble) com o calor medido no mar por cima, vista de qualquer lugar do espaco.
G = Globo(chaves, calor=...); G(t) -> quadro 1080x1920. chaves = (t, lon, lat, raio em pixels, centro x, centro y). G.ll(lon, lat) -> x, y, na frente?"""
import math, functools, numpy as np, cv2
MID = '/home/claude/work/nino/midia'; CAL = '/home/claude/work/shnino/calor'; W, H = 1080, 1920
def sv(a, b, x): x = min(1., max(0., (x - a) / (b - a))) if b > a else float(x >= a); return x * x * (3 - 2 * x)
@functools.lru_cache(1)
def terra():
    """textura de -270 a 90 de longitude, clareada para o azul do mar aparecer"""
    o, l = cv2.imread(f'{MID}/g_base_o.jpg')[..., ::-1], cv2.imread(f'{MID}/g_base_l.jpg')[..., ::-1]; im = np.hstack([l[:, 2048:], o, l[:, :2048]]); f = im.astype(np.float32) / 255; f = f ** .74; m = f.mean(-1, keepdims=True); f = np.clip(m + (f - m) * 1.18, 0, 1) * np.array([1.04, 1.06, 1.12], np.float32); mar = np.clip((f[..., 2] - f[..., 0]) * 5, 0, 1)[..., None]; f = f * (1 - mar) * 1.10 + (f * .92 + np.array([.004, .030, .075], np.float32)) * mar; return np.ascontiguousarray((np.clip(f, 0, 1) * 255).astype(np.uint8))
RAMPA = [(1.1, (120, 14, 24), 0.), (1.7, (168, 22, 26), .42), (2.4, (214, 38, 24), .78), (3.1, (244, 76, 22), .95), (3.9, (255, 132, 32), 1.), (4.7, (255, 190, 70), 1.), (5.3, (255, 226, 138), 1.)]
def pinta(g):
    """graus -> cor premultiplicada (RGBA)"""
    x = [r[0] for r in RAMPA]; g = g.astype(np.float32); a = np.interp(g, x, [r[2] for r in RAMPA]); c = [np.interp(g, x, [r[1][k] for r in RAMPA]) * a for k in range(3)]; return np.ascontiguousarray(np.stack(c + [a * 255], -1).astype(np.uint8))
ESC = 700.                                            # graus guardados em inteiro: 700 por grau
TAB = pinta(np.arange(4096, dtype=np.float32) / ESC)
@functools.lru_cache(12)
def calor(nome, larg=3600):
    """graus acima do normal (inteiro de 16 bits). A cor so entra no fim: assim a agua esquenta passando pelo vermelho, sem virar cinza no meio"""
    g = np.load(f'{CAL}/calor_{nome}.npy').astype(np.float32); g = cv2.resize(g, (larg, larg // 2), interpolation=cv2.INTER_AREA) if g.shape[1] != larg else g; return np.clip(cv2.GaussianBlur(g, (0, 0), 1.2) * ESC, 0, 4095).astype(np.uint16)
@functools.lru_cache(1)
def ceu():
    """estrelas"""
    r = np.random.default_rng(4); im = np.zeros((H + 200, W + 200, 3), np.float32); y = np.linspace(0, 1, H + 200)[:, None, None]; im += np.array([6, 9, 22], np.float32) * (1 - y) + np.array([3, 5, 14], np.float32) * y
    for n, s, b in ((900, .7, 90), (260, 1.0, 150), (60, 1.6, 215)):
        q = np.zeros(im.shape[:2], np.float32); q[r.integers(0, H + 200, n), r.integers(0, W + 200, n)] = r.uniform(.4, 1, n) * b * s * s * 6.3; im += cv2.GaussianBlur(q, (0, 0), s)[..., None] * np.array([.92, .96, 1.08], np.float32)
    return np.clip(im, 0, 255).astype(np.uint8)
class Globo:
    def __init__(s, *k, calor_=(('1224', 0., 0.),), pulso=0., luz=(-.42, .40, .82), escuro=0.):
        """calor_ = [(nome do mapa, hora em que comeca a aparecer, segundos para entrar)]: cada um cobre o anterior"""
        s.k, s.c, s.pu, s.es = k, calor_, pulso, escuro; s.luz = np.array(luz, np.float32) / np.linalg.norm(luz)
    def cam(s, t):
        k = s.k; i = max([j for j, q in enumerate(k) if q[0] <= t] or [0]); a = k[i]; b = k[i + 1] if i + 1 < len(k) else a; u = sv(a[0], b[0], t) if b is not a else 0.; v = [a[j] + (b[j] - a[j]) * u for j in range(1, 6)]; v[2] = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u); return v
    def ll(s, lon, lat, t):
        lo, la, R, cx, cy = s.cam(t); d = math.radians(lon - lo); p, p0 = math.radians(lat), math.radians(la); x = math.cos(p) * math.sin(d); y = math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(d); z = math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(d); return cx + R * x, cy - R * y, z > .06
    def __call__(s, t):
        lo, la, R, cx, cy = s.cam(t); e = 2; w, h = W // e, H // e; x = ((np.arange(w, dtype=np.float32) + .5) * e - cx) / R; y = (cy - (np.arange(h, dtype=np.float32) + .5) * e) / R; X, Y = np.meshgrid(x, y); r2 = X * X + Y * Y; dentro = r2 < 1.; Z = np.sqrt(np.maximum(1 - r2, 0)); r = np.sqrt(r2)
        k = np.where(r2 > .9999, .99995 / np.maximum(r, 1e-6), 1.).astype(np.float32); Xs, Ys = X * k, Y * k; Zs = np.sqrt(np.maximum(1 - Xs * Xs - Ys * Ys, 1e-6)); p0 = math.radians(la); lat = np.arcsin(np.clip(Zs * math.sin(p0) + Ys * math.cos(p0), -1, 1)); dl = np.arctan2(Xs, Zs * math.cos(p0) - Ys * math.sin(p0)); U = ((lo + 270) + np.degrees(dl)) / 360; V = .5 - np.degrees(lat) / 180
        U, V = cv2.resize(U.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR), cv2.resize(V.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); T_ = terra(); th, tw = T_.shape[:2]; U = np.mod(U, 1.); im = cv2.remap(T_, U * tw - .5, V * th - .5, cv2.INTER_LINEAR if R < 1500 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
        L = np.clip(.20 + 1.02 * (X * s.luz[0] + Y * s.luz[1] + Z * s.luz[2]), .10, 1.16); im = im.astype(np.float32) * cv2.resize(L.astype(np.float32), (W, H))[..., None]
        q = None
        for nome, a, d in s.c:
            u = sv(a, a + d, t) if d else float(t >= a)
            if u <= 0: continue
            c = calor(nome); ch, cw = c.shape[:2]; c = cv2.remap(c, U * cw - .5, V * ch - .5, cv2.INTER_LINEAR if R < 1500 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP).astype(np.float32); q = c * u if q is None else q * (1 - u) + c * u
        if q is not None: q = TAB[np.clip(q, 0, 4095).astype(np.uint16)].astype(np.float32); g = cv2.resize(np.clip(.52 + .52 * L, .4, 1.08).astype(np.float32), (W, H))[..., None] * (1 + s.pu * math.sin(t * 3.0)); im = im * (1 - q[..., 3:] / 255) + q[..., :3] * g
        F = cv2.resize(np.where(dentro, (1 - Z) ** 2.6, 0).astype(np.float32), (W, H))[..., None]; im += F * np.array([70, 135, 235], np.float32) * .95
        dx, dy = int(100 + (lo % 7) * 2), 100; fundo = ceu()[dy:dy + H, dx:dx + W].astype(np.float32); ha = np.where(r >= 1, np.exp(-(r - 1) * 15.) * np.clip(.55 + .6 * (X * s.luz[0] + Y * s.luz[1]) / np.maximum(r, 1e-3), .12, 1), 0).astype(np.float32); fundo += cv2.resize(ha, (W, H))[..., None] * np.array([62, 128, 235], np.float32) * .85
        ys = (np.arange(H, dtype=np.float32) + .5 - cy)[:, None]; xs = (np.arange(W, dtype=np.float32) + .5 - cx)[None]; m = np.clip(R - np.sqrt(xs * xs + ys * ys) + .5, 0, 1)[..., None]; im = im * m + fundo * (1 - m); return np.clip(im * (1 - s.es), 0, 255).astype(np.uint8)
if __name__ == '__main__':
    import time
    G = Globo((0, -82, -5, 3300, 540, 960), (1, -118, -2, 640, 540, 860), pulso=.05); o = []
    for t in (0, .35, .55, 1.0): h = time.time(); im = G(t); print(round(time.time() - h, 3), 's'); o.append(cv2.resize(im, (540, 960), interpolation=cv2.INTER_AREA))
    cv2.imwrite('/tmp/globo.jpg', np.hstack(o)[..., ::-1], [1, 90])
