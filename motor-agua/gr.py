"""Graficos so deste video: mapas de satelite, chuva, corte da barragem, contadores, relogio, grades de janelas."""
from fg import *
SAT = SD + '/sat'; TAU = 2 * math.pi
class Conta:
    """numero que muda: v(t) -> valor; fmt(valor) -> texto"""
    def __init__(s, v, x, y, t0, t1=99., tam=150, co='#ffd02e', sub='', fmt=None, subtam=.36): s.v, s.p, s.co, s.sub, s.fmt, s.st = v, (x, y, t0, t1, tam), co, sub, fmt or (lambda n: f'{int(round(n)):,}'.replace(',', '.')), subtam
    def __call__(s, im, t):
        x, y, t0, t1, tam = s.p
        if not t0 <= t <= t1: return im
        im = np.ascontiguousarray(im); e = pop(t, t0, t1, .24); im = cola(im, _tit(s.fmt(s.v(t)), tam, s.co), x, y, e); return cola(im, _tit(s.sub, int(tam * s.st), '#ffffff'), x, y + tam * .80, e) if s.sub else im
@functools.lru_cache(600)
def _tit(t, tam, co): return G.titulo(t, tam, co, '#1a1230')
def conta_ate(v0, v1, a, b): return lambda t: v0 + (v1 - v0) * (1 - (1 - lp(a, b, t)) ** 3)
class Chuva:
    """riscos de chuva em tres distancias + escurece um pouco; raio = [tempos dos clarões]"""
    def __init__(s, forca=1., vento=.16, raios=(), t0=-1., t1=99., escuro=.0, sem=1):
        s.f, s.ve, s.ra, s.t0, s.t1, s.es = forca, vento, raios, t0, t1, escuro; r = np.random.default_rng(sem); s.cam = []
        for n, l, w, br in ((900, 26, 1, 60), (520, 54, 1, 95), (190, 120, 2, 120)):
            q = np.zeros((H + 400, W + 300), np.uint8)
            for _ in range(n): x, y = r.integers(0, W + 300), r.integers(0, H + 400); cv2.line(q, (int(x), int(y)), (int(x - vento * l), int(y + l)), int(br * r.uniform(.5, 1)), w, cv2.LINE_AA)
            s.cam.append(np.hstack([q, q[:, :300]]))
        s.h = H + 400
    def __call__(s, im, t):
        if not s.t0 <= t <= s.t1: return im
        im = cv2.convertScaleAbs(im, alpha=1 - s.es) if s.es else np.ascontiguousarray(im); a = np.zeros((H, W), np.uint8)
        for (c, v) in zip(s.cam, (1900, 2700, 4200)):
            o = int(-t * v) % s.h; b = np.vstack([c[o:], c[:o]])[:H]; dx = int(t * v * s.ve) % 300; a = cv2.add(a, b[:, dx:dx + W])
        a = cv2.convertScaleAbs(a, alpha=s.f * .62); im = cv2.add(im, cv2.merge([a, a, a]))
        for r in s.ra:
            d = t - r
            if 0 <= d < .5: k = (1 if d < .05 else .25 if d < .10 else .85 * math.exp(-(d - .10) * 9)); im = cv2.addWeighted(im, 1 + .9 * k, np.full_like(im, (190, 205, 255)), .22 * k, 0)
        return im
# ---------------------------------------------------------------- satelite de Foz do Iguacu
@functools.lru_cache(4)
def _hls(): im = cv2.imread(SAT + '/hs_2026-07-28.jpg')[..., ::-1]; return np.ascontiguousarray(cv2.convertScaleAbs(im, alpha=1.22, beta=4))
PARANA = np.array([(1018, 436), (1000, 500), (985, 545), (945, 575), (925, 600), (935, 640), (975, 670), (990, 700), (992, 772), (1003, 830), (1013, 900), (1013, 980), (1015, 1048), (1007, 1100), (1007, 1150), (1015, 1190), (1040, 1235), (1055, 1275), (1040, 1300), (990, 1308), (930, 1295), (880, 1275), (830, 1285), (805, 1320), (805, 1380), (835, 1440), (860, 1480)], float)
IGUACU = np.array([(2000, 935), (1910, 965), (1880, 1000), (1865, 1060), (1840, 1095), (1810, 1100), (1770, 1065), (1730, 1055), (1700, 1065), (1685, 1095), (1692, 1140), (1680, 1190), (1650, 1230), (1600, 1255), (1575, 1270), (1565, 1320), (1570, 1370), (1560, 1395), (1530, 1385), (1518, 1360), (1505, 1300), (1470, 1240), (1430, 1195), (1390, 1160), (1350, 1135), (1320, 1125), (1280, 1145), (1245, 1170), (1210, 1145), (1208, 1080), (1170, 1050), (1130, 1030), (1090, 1042), (1018, 1048)], float)
def _liso(P, n=700):
    from scipy.interpolate import splprep, splev
    tck, _ = splprep(P.T, s=0, k=3); q = np.array(splev(np.linspace(0, 1, 4000), tck)).T; d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.linspace(0, d[-1], n); return np.c_[np.interp(u, d, q[:, 0]), np.interp(u, d, q[:, 1])], d[-1]
PAR_, IGU_ = _liso(PARANA), _liso(IGUACU)
class MapaSat:
    """imagem com camera: chaves (t, cx, cy, largura em pixels da imagem)"""
    def __init__(s, im, *k, escuro=0.): s.im, s.k, s.es = im, k, escuro; s.M = np.eye(3)[:2]
    def __call__(s, t):
        q = [k for k in s.k if k[0] <= t] or [s.k[0]]; a = q[-1]; b = next((k for k in s.k if k[0] > t), a); u = sv(a[0], b[0], t) if b is not a else 0; cx, cy = a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u; w = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u); e = W / w; h, l = s.im.shape[:2]; cx = min(max(cx, w / 2), l - w / 2); cy = min(max(cy, H / 2 / e), h - H / 2 / e)
        s.M = np.float32([[e, 0, W / 2 - cx * e], [0, e, H / 2 - cy * e]]); o = cv2.warpAffine(s.im, s.M, (W, H), flags=cv2.INTER_CUBIC if e > 1.1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); s.e = e; return cv2.convertScaleAbs(o, alpha=1 - s.es) if s.es else o
    def xy(s, p): return s.M[0, 0] * p[0] + s.M[0, 2], s.M[1, 1] * p[1] + s.M[1, 2]
class Rio:
    """rio aceso em cima do mapa, com a agua andando. cresce de t0 a t0+d; vel(t) = pixels da imagem por segundo; larg em pixels da tela"""
    def __init__(s, mapa, trilho, t0, d=1.2, co=(70, 200, 255), larg=11, vel=60., t1=99., a=0., b=1.): s.m, (s.P, s.L), s.t0, s.d, s.co, s.w, s.v, s.t1, s.a, s.b = mapa, trilho, t0, d, co, larg, vel, t1, a, b; s.fase = 0; s.ta = None
    def __call__(s, im, t):
        if not s.t0 <= t <= s.t1: return im
        n = len(s.P); i0, i1 = int(s.a * (n - 1)), int(s.b * (n - 1)); k = i0 + int((i1 - i0) * sv(0, 1, (t - s.t0) / s.d)); q = s.P[i0:k + 1]
        if len(q) < 2: return im
        x, y = s.m.xy(q.T); pt = np.round(np.stack([x, y], 1) * 8).astype(np.int32)[None]; w = s.w(t) if callable(s.w) else s.w; co = s.co(t) if callable(s.co) else s.co; al = min(1, (s.t1 - t) / .3); L_ = im.copy(); cv2.polylines(L_, pt, False, tuple(int(c * .30) for c in co), int(w + 9), cv2.LINE_AA, 3); cv2.polylines(L_, pt, False, tuple(int(c) for c in co), int(w), cv2.LINE_AA, 3)
        v = s.v(t) if callable(s.v) else s.v; dt = 0 if s.ta is None else max(0, t - s.ta); s.fase += v * dt; s.ta = t; ps = s.L / n; gap = 46.; f = s.fase if not callable(s.v) else s.fase; u = (np.arange(i0, k + 1) * ps - f) % gap; on = u < 17
        for j in np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]) == 1):
            e = j
            while e < len(on) and on[e]: e += 1
            if e - j > 1: cv2.polylines(L_, pt[:, j:e], False, (235, 250, 255), max(2, int(w * .38)), cv2.LINE_AA, 3)
        return cv2.addWeighted(L_, .92 * al, im, 1 - .92 * al, 0)
class Pino:
    """nome de lugar com ponto e risco, preso no mapa"""
    def __init__(s, mapa, p, tx, dx, dy, t0, t1=99., co=AM, tam=46): s.a = Aponta(lambda t: mapa.xy(p), tx, dx, dy, t0, t1, co, tam)
    def __call__(s, im, t): return s.a(im, t)
# ---------------------------------------------------------------- mapa da regiao (Blue Marble) com a chuva da NASA
BB = (-60.5, -28.5, -42.5, -17.5)
def ll(lon, lat, w=2880, h=1760): return (lon - BB[0]) / (BB[2] - BB[0]) * w, (BB[3] - lat) / (BB[3] - BB[1]) * h
@functools.lru_cache(2)
def regiao(divisas=True):
    im = cv2.imread(SAT + '/bm.jpg').astype(np.float32); im = np.clip(im / 255, 0, 1) ** .62 * 255 * .92; im = np.ascontiguousarray(np.clip(im, 0, 255).astype(np.uint8)[..., ::-1])
    if divisas:
        o = im.copy()
        for nome, w, c in (('rivers', 3, (90, 170, 215)), ('countries', 5, (255, 236, 190))):
            for ti, P in Mp.linhas(nome, 'i', BB if False else (BB[0] - 2, BB[1] - 2, BB[2] + 2, BB[3] + 2)): x, y = ll(P[:, 0], P[:, 1]); cv2.polylines(o, [np.round(np.stack([x, y], 1) * 8).astype(np.int32)], False, c, w, cv2.LINE_AA, 3)
        im = cv2.addWeighted(o, .80, im, .20, 0)
    return im
def rio_reg(nome):
    R = dict(parana=[(-51.0, -20.05), (-51.5, -20.7), (-52.0, -21.5), (-52.9, -22.4), (-53.3, -22.9), (-54.0, -23.6), (-54.28, -24.06), (-54.35, -24.7), (-54.57, -25.40), (-54.60, -25.75), (-54.65, -26.35), (-55.1, -26.95), (-55.75, -27.35), (-56.6, -27.40), (-57.6, -27.30), (-58.6, -27.30), (-58.9, -27.6), (-59.0, -28.5)], paraguai=[(-57.6, -19.0), (-57.9, -20.5), (-57.9, -22.1), (-57.4, -23.4), (-57.3, -24.4), (-57.6, -25.25), (-57.9, -26.2), (-58.3, -26.95), (-58.6, -27.30)], iguacu=[(-49.6, -25.5), (-50.5, -25.95), (-51.7, -26.05), (-52.8, -25.75), (-53.7, -25.55), (-54.2, -25.6), (-54.44, -25.69), (-54.59, -25.59)]); return _liso(np.array([ll(*p) for p in R[nome]], float), 500)
@functools.lru_cache(40)
def _chuva_dia(d):
    """cores da NASA -> intensidade 0..1 lisa"""
    im = cv2.imread(f'{SAT}/ch_2026-12-{d:02d}.jpg'); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); m = (hsv[..., 2] > 60).astype(np.float32); hu = hsv[..., 0].astype(np.float32); hu[hu > 150] = 0; v = np.clip(1 - hu / 80., .05, 1) * m; v = cv2.GaussianBlur(v, (0, 0), 5); return cv2.resize(v, (720, 440), interpolation=cv2.INTER_AREA)
RAMPA = np.array([(0, (60, 150, 230)), (.30, (50, 190, 255)), (.55, (120, 235, 255)), (.75, (255, 255, 255)), (.90, (255, 170, 210)), (1., (255, 90, 140))], dtype=object)
_lut = np.stack([np.interp(np.linspace(0, 1, 256), [r[0] for r in RAMPA], [r[1][k] for r in RAMPA]) for k in range(3)], 1).astype(np.uint8)
class ChuvaNASA:
    """mapa da regiao com um retrato da chuva por dia: dia(t) fracionario"""
    def __init__(s, dia, *k, forca=.86, escuro=.12): s.dia, s.f = dia, forca; s.m = MapaSat(regiao(), *k, escuro=escuro)
    def __call__(s, t):
        o = s.m(t); d = min(21., max(1., s.dia(t))); a, b = int(d), min(21, int(d) + 1); u = sv(0, 1, d - a); v = _chuva_dia(a) * (1 - u) + _chuva_dia(b) * u; M_ = s.m.M.copy(); M_[:, :2] *= 4; q = cv2.warpAffine(v, M_, (W, H), flags=cv2.INTER_LINEAR); i = np.clip(q * 255, 0, 255).astype(np.uint8); co = _lut[i]; al = np.clip(q * 1.9, 0, 1) * s.f; al = (al * 255).astype(np.uint8); A = cv2.merge([al] * 3); return cv2.add(cv2.multiply(o, 255 - A, scale=1 / 255.), cv2.multiply(co, A, scale=1 / 255.))
# ---------------------------------------------------------------- corte da barragem (desenho)
class Corte:
    """perfil: lago a esquerda, muro, rio a direita. nivel(t) em metros (219..221,5); solta(t) 0..1; entra(t) 0..1"""
    def __init__(s, nivel, solta=lambda t: 0., entra=lambda t: 0., regua=True, topo=None, zoom=1.): s.n, s.so, s.en, s.r, s.tp, s.z = nivel, solta, entra, regua, topo, zoom; s.bg = fundo_azul((16, 26, 60), (40, 66, 120), False)
    Y = staticmethod(lambda m: 470 - (m - 219.5) * 170.)
    def __call__(s, t):
        def f(c, _):
            y = s.Y(s.n(t)); g = C.LinearGradient(0, y, 0, H); g.add_color_stop_rgba(0, .78, .47, .27, 1); g.add_color_stop_rgba(1, .42, .22, .12, 1); c.move_to(0, H); c.line_to(0, y)
            for x in range(0, 1221, 20): c.line_to(x, y + 4.5 * math.sin(x * .021 + t * 2.2) + 2.5 * math.sin(x * .05 - t * 3.1))
            c.line_to(1220, H); c.close_path(); c.set_source(g); c.fill(); c.set_line_width(5); c.set_source_rgba(1, .90, .76, .9)
            for x in range(0, 1221, 20): (c.line_to if x else c.move_to)(x, y + 4.5 * math.sin(x * .021 + t * 2.2) + 2.5 * math.sin(x * .05 - t * 3.1))
            c.stroke(); yr = 880; k = s.so(t); g = C.LinearGradient(0, yr, 0, H); g.add_color_stop_rgba(0, .70, .42, .24, 1); g.add_color_stop_rgba(1, .40, .21, .12, 1); c.rectangle(1500, yr, 420, 200); c.set_source(g); c.fill()
            c.move_to(1180, H); c.line_to(1180, 265); c.line_to(1262, 265); c.line_to(1262, 330); c.line_to(1620, H); c.close_path(); g = C.LinearGradient(1180, 0, 1620, 0); g.add_color_stop_rgb(0, .56, .53, .48); g.add_color_stop_rgb(1, .36, .33, .30); c.set_source(g); c.fill_preserve(); c.set_source_rgb(.12, .12, .20); c.set_line_width(5); c.stroke(); c.set_line_width(2); c.set_source_rgba(0, 0, 0, .14)
            for yy in range(330, H, 62): c.move_to(1184, yy); c.line_to(1262 + (yy - 330) * .477, yy); c.stroke()
            if k > .01:
                c.set_line_cap(C.LINE_CAP_ROUND)
                for i in range(9):
                    o = i * 5.2; c.move_to(1268 + o * .3, 338 + o * .1); c.curve_to(1330 + o, 440, 1540 + o, 800, 1640 + o * 2.2, 884); c.set_source_rgba(1, .95 - .05 * (i % 3), .86, .75 * k); c.set_line_width(9 * k + 1); c.set_dash([70, 26], -t * 620 - i * 37); c.stroke()
                c.set_dash([])
                for i in range(14): u = (t * 1.1 + i / 14) % 1; c.arc(1650 + 150 * math.sin(i * 2.4) * u + 60 * u, 884 - 130 * u * k, 26 + 58 * u, 0, TAU); c.set_source_rgba(1, .97, .92, .30 * (1 - u) * k); c.fill()
            if s.r:
                c.set_source_rgba(1, 1, 1, .95); c.rectangle(1010, 190, 86, 520); c.fill(); c.set_source_rgb(.10, .13, .30); c.set_line_width(3); c.rectangle(1010, 190, 86, 520); c.stroke()
                for m_ in np.arange(218.2, 221.11, .1):
                    yy = s.Y(m_); gr = abs(m_ - round(m_)) < .01; me = abs(m_ * 2 - round(m_ * 2)) < .02; c.set_line_width(4 if gr else 2); c.move_to(1096, yy); c.line_to(1096 - (52 if gr else 34 if me else 18), yy); c.stroke()
                c.move_to(990, y); c.line_to(948, y - 22); c.line_to(948, y + 22); c.close_path(); c.set_source_rgb(1, .78, .18); c.fill()
            e = s.en(t)
            if e > .01:
                for i in range(3): u = (t * .8 + i / 3) % 1; x = 60 + 420 * u; c.set_source_rgba(1, .93, .80, e * min(1, 4 * u, 4 * (1 - u))); c.set_line_width(20); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); yy = y + 130; c.move_to(x, yy); c.line_to(x + 120, yy); c.stroke(); c.move_to(x + 78, yy - 40); c.line_to(x + 122, yy); c.line_to(x + 78, yy + 40); c.stroke()
        return Anim(f)(s.bg.copy(), t)
def relogio(c, x, y, r, h, borda='#1b2350', fundo='#ffffff', alfa=1.):
    """relogio de ponteiro: h em horas"""
    c.arc(x, y, r + 14, 0, TAU); c.set_source_rgba(*cor(borda, alfa)); c.fill(); c.arc(x, y, r, 0, TAU); c.set_source_rgba(*cor(fundo, alfa)); c.fill(); c.set_source_rgba(*cor(borda, alfa)); c.set_line_cap(C.LINE_CAP_ROUND)
    for k in range(12): a = k * TAU / 12; c.set_line_width(9 if k % 3 == 0 else 4); c.move_to(x + math.sin(a) * r * .82, y - math.cos(a) * r * .82); c.line_to(x + math.sin(a) * r * .93, y - math.cos(a) * r * .93); c.stroke()
    for a, l, w in ((h % 12 * TAU / 12, .50, 15), (h % 1 * TAU, .74, 9)): c.set_line_width(w); c.move_to(x, y); c.line_to(x + math.sin(a) * r * l, y - math.cos(a) * r * l); c.stroke()
    c.arc(x, y, r * .07, 0, TAU); c.set_source_rgba(*cor('#e5403c', alfa)); c.fill()
class Grade:
    """n janelinhas do mesmo video enchendo a tela, uma por vez"""
    def __init__(s, vid, tempos, cols=5): s.v, s.ts, s.c = vid, tempos, cols; n = len(tempos); s.li = math.ceil(n / cols)
    def __call__(s, t):
        o = np.zeros((H, W, 3), np.uint8); o[:] = (12, 18, 42); n = len(s.ts); f = s.v(t); ls = [s.c] * s.li; ls[-1] = n - s.c * (s.li - 1); gw = 8; w = (W - gw * (s.c + 1)) // s.c; h = (H - gw * (s.li + 1)) // s.li; i = 0
        k = max(w / W, h / H); q0 = cv2.resize(f, (int(W * k) + 1, int(H * k) + 1), interpolation=cv2.INTER_AREA); ox, oy = (q0.shape[1] - w) // 2, (q0.shape[0] - h) // 2; q0 = q0[oy:oy + h, ox:ox + w]
        for r, m_ in enumerate(ls):
            x0 = (W - (m_ * w + (m_ - 1) * gw)) // 2; y = gw + r * (h + gw)
            for j in range(m_):
                a = (t - s.ts[i]) / .22; i += 1
                if a <= 0: continue
                x = x0 + j * (w + gw); q = q0[:, ::-1] if (i % 2) else q0
                if a < 1: e = 1 - (1 - a) ** 3; ww, hh = max(4, int(w * e)), max(4, int(h * e)); q = cv2.resize(q, (ww, hh)); o[y + (h - hh) // 2:y + (h - hh) // 2 + hh, x + (w - ww) // 2:x + (w - ww) // 2 + ww] = q
                else: o[y:y + h, x:x + w] = q
        return o
class Paineis:
    """tres imagens em pe, lado a lado, que entram uma por vez: [(fonte, tempo, numero, titulo)]"""
    def __init__(s, ps): s.ps = ps
    def __call__(s, t):
        o = fundo_azul((10, 15, 38), (24, 38, 84), False).copy(); w = 612; g_ = 21; h = 742; y = 78; ult = max([i for i, p_ in enumerate(s.ps) if t >= p_[1]] or [0])
        for i, (f, a, num, tit) in enumerate(s.ps):
            u = (t - a) / .38
            if u <= 0: continue
            e = 1 - (1 - min(1, u)) ** 3; x = g_ + i * (w + g_); im = f(t - a)[:, (W - 1080 * w // h) // 2:]; k = h / H; im = cv2.resize(im[:, :int(w / k)], (w, h), interpolation=cv2.INTER_AREA); im = im if i == ult else cv2.convertScaleAbs(im, alpha=.52); yy = int(y + (1 - e) * 1000); b = min(H, yy + h)
            if b > yy: o[yy:b, x:x + w] = im[:b - yy]; cv2.rectangle(o, (x, yy), (x + w, yy + h), (255, 199, 46) if i == ult else (80, 98, 150), 7 if i == ult else 3, cv2.LINE_AA)
            o = cola(np.ascontiguousarray(o), _tit(num, 150, '#ffd02e'), x + 92, yy + 104, 1.); L_ = tit.split('\n')
            for j, l in enumerate(L_): o = cola(o, _tit(l, 50, '#ffffff'), x + w / 2, yy + h - 46 - 66 * (len(L_) - 1 - j), 1.)
        return o
class Emenda:
    """passa de uma fonte para outra em d segundos, a partir de tb"""
    def __init__(s, a, b, tb, d=.6): s.a, s.b, s.tb, s.d = a, b, tb, d
    def __call__(s, t):
        u = sv(s.tb, s.tb + s.d, t)
        if u <= 0: return s.a(t)
        if u >= 1: return s.b(t - s.tb)
        return cv2.addWeighted(s.a(t), 1 - u, s.b(max(0, t - s.tb)), u, 0)
class Cortina:
    """divide a tela: esquerda a, direita b, com a linha andando. x(t) em 0..1"""
    def __init__(s, a, b, x): s.a, s.b, s.x = a, b, x
    def __call__(s, t):
        k = int(np.clip(s.x(t), 0, 1) * W); o = s.a(t).copy(); q = s.b(t); o[:, k:] = q[:, k:]
        if 4 < k < W - 4: cv2.line(o, (k, 0), (k, H), (255, 255, 255), 7, cv2.LINE_AA)
        return o
