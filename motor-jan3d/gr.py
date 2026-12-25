"""Graficos herdados do video da Itaipu: mapas de satelite, chuva, corte da barragem, contadores, relogio, grades de janelas."""
import fg as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})   # traz tambem os nomes com _ na frente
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
