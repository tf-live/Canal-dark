"""Graficos de tela inteira e composicoes do video da Starship."""
from fs_graf import *
from fs_graf import _esq, _dir, _larg, _tela, _img, _sobre
rgb = lambda h: tuple(int(v * 255) for v in cor(h)[:3])
class Dividida:
    """duas fontes lado a lado, com um corte inclinado que entra deslizando"""
    def __init__(s, a, b, incl=70, dxa=0., dxb=0., t0=0., cor_='#35c4ff'): s.a, s.b, s.i, s.dx, s.t0, s.c = a, b, incl, (dxa, dxb), t0, rgb(cor_); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); s.d = xx - (W / 2 + incl * (H / 2 - yy) / (H / 2))
    def __call__(s, t):
        A, B_ = s.a(t), s.b(t); sh = lambda im, d: cv2.warpAffine(im, np.float32([[1, 0, d], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REPLICATE) if d else im; off = (1 - suav((t - s.t0) / .35)) * W * .6 if s.t0 > 0 else 0; A, B_ = sh(A, s.dx[0] * (1 - off / (W * .6))), sh(B_, s.dx[1]); m = np.clip(s.d - off + .5, 0, 1); M_ = cv2.merge([(m * 255).astype(np.uint8)] * 3); o = cv2.add(cv2.multiply(A, 255 - M_, scale=1 / 255.), cv2.multiply(B_, M_, scale=1 / 255.)); k = (np.clip(5.5 - np.abs(s.d - off), 0, 1) * 255).astype(np.uint8); K_ = cv2.merge([k] * 3); return cv2.add(cv2.multiply(o, 255 - K_, scale=1 / 255.), cv2.multiply(np.full_like(o, 1) * np.array(s.c, np.uint8), K_, scale=1 / 255.))
class Quatro:
    """quatro quadros em grade: [(fonte, titulo, sub, hora em que entra, recorte)]"""
    def __init__(s, itens, m=14): s.it, s.m = itens, m; s.f = fundo_azul()
    def __call__(s, t):
        o = s.f.copy(); w, h = (W - 3 * s.m) // 2, (H - 3 * s.m) // 2
        for k, (f, ti, sub, t0, rec) in enumerate(s.it):
            if t < t0: continue
            u = 1 - (1 - min(1, (t - t0) / .28)) ** 3; im = f(t - t0); cx, cy, z = rec; ww, hh = int(W / z), int(H / z); x0 = int(min(max(cx * W - ww / 2, 0), W - ww)); y0 = int(min(max(cy * H - hh / 2, 0), H - hh)); im = cv2.resize(im[y0:y0 + hh, x0:x0 + ww], (w, h), interpolation=cv2.INTER_AREA); X, Y = s.m + (k % 2) * (w + s.m), s.m + (k // 2) * (h + s.m); 
            if u < 1: e = .82 + .18 * u; iw, ih = int(w * e), int(h * e); q = cv2.resize(im, (iw, ih), interpolation=cv2.INTER_AREA); xx, yy = X + (w - iw) // 2, Y + (h - ih) // 2; o[yy:yy + ih, xx:xx + iw] = cv2.addWeighted(q, u, o[yy:yy + ih, xx:xx + iw], 1 - u, 0)
            else: o[Y:Y + h, X:X + w] = im
            if ti: sp = _faixaq(ti, sub); o = cola(o, sp, X + 6 + sp.shape[1] / 2, Y + 6 + sp.shape[0] / 2, 1, 0, u)
        return o
@functools.lru_cache(None)
def _faixaq(t, sub):
    s, c = _tela(10, 10); w = max(_larg(c, t, 40), _larg(c, sub, 26) if sub else 0) + 44; h = 98 if sub else 66; s, c = _tela(int(w) + 20, h + 20); redondo(c, 10, 10, w, h, 12); c.set_source_rgba(*cor('#0f1738', .88)); c.fill(); _esq(c, t, 32, 10 + (34 if sub else h / 2), 40, '#ffffff'); sub and _esq(c, sub, 32, 10 + 74, 26, AM); return _img(s)
# ---------------------------------------------------------------- "esse foguete nao tem perna"
class Pernas:
    """pernas tracejadas que nao existem, com um xis em cima. pts = (centro da base, raio) no mundo"""
    def __init__(s, base, t0, t1=99., tx=None): s.b, s.t = base, (t0, t1, tx)
    def __call__(s, im, t):
        t0, t1, tx = s.t
        if not t0 <= t <= t1: return im
        u = suav((t - t0) / .5); x = t - t0 - .55; P3 = []; b = np.array(s.b, float)
        for a in (20, 160, 250): d = np.array([math.cos(math.radians(a)), 0, math.sin(math.radians(a))]); P3.append([b + d * 4.6 + (0, 9, 0), b + d * 9.5 + (0, -7, 0), b + d * 12.5 + (0, -7, 0), b + d * 4.6 + (0, 2.5, 0)])
        pj = proj3(None)
        def f(c, t_):
            for q in P3:
                p = [pj(v, 0) for v in q]; c.set_line_cap(C.LINE_CAP_ROUND)
                for wd, co, da in ((17, '#0f1738', []), (8, '#ffffff', [20, 17])):
                    c.set_line_width(wd); c.set_dash(da); c.set_source_rgba(*cor(co, .95 * u)); c.move_to(*p[0]); c.line_to(p[0][0] + (p[1][0] - p[0][0]) * u, p[0][1] + (p[1][1] - p[0][1]) * u); c.stroke(); c.move_to(*p[3]); m = ((p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2); c.line_to(p[3][0] + (m[0] - p[3][0]) * u, p[3][1] + (m[1] - p[3][1]) * u); c.stroke()
                    if u > .9: c.move_to(p[1][0] - 26, p[1][1]); c.line_to(p[1][0] + 26, p[1][1]); c.stroke()
                c.set_dash([])
        im = Anim(f)(im, t)
        if x > 0: a = [pj(q[1], 0) for q in P3]; mx, my = np.mean([p[0] for p in a]), np.mean([p[1] for p in a]) - 40; im = cola(np.ascontiguousarray(im), G.marca(False, 210), mx, my, pop(t, t0 + .55, t1, .35), -6)
        return im
# ---------------------------------------------------------------- tela de jogo generica (masmorra vista de cima) com o audio da reuniao vazando
class Jogo:
    def __init__(s, env=None, ta=0.): s.env, s.ta = env, ta; s.b = s._mapa(); r = np.random.RandomState(4); s.mon = [(r.uniform(.30, .78) * W, r.uniform(.30, .74) * H, r.uniform(0, 6.28), r.randint(3)) for _ in range(11)]
    def _mapa(s):
        n = 96; r = np.random.RandomState(8); im = np.zeros((H + 200, W + 400, 3), np.uint8)
        for y in range(0, im.shape[0], n):
            for x in range(0, im.shape[1], n): k = r.uniform(.82, 1.12); im[y:y + n, x:x + n] = np.clip(np.array([52, 44, 58]) * k, 0, 255); cv2.rectangle(im, (x + 3, y + 3), (min(x + n - 4, im.shape[1] - 1), min(y + n - 4, im.shape[0] - 1)), tuple(int(v) for v in np.array([64, 55, 72]) * k), 3)
        for _ in range(26): x, y = r.randint(0, im.shape[1]), r.randint(0, im.shape[0]); cv2.ellipse(im, (x, y), (r.randint(20, 60), r.randint(12, 34)), r.randint(180), 0, 360, (40, 26, 34), -1, cv2.LINE_AA)
        for x, y, w, h in ((0, 0, 2400, 120), (0, 1160, 2400, 130), (0, 0, 150, 1300), (2180, 0, 150, 1300), (560, 120, 90, 360), (1500, 760, 90, 420)): im[y:y + h, x:x + w] = (30, 26, 40); cv2.rectangle(im, (x, y), (min(x + w, im.shape[1] - 1), min(y + h, im.shape[0] - 1)), (92, 80, 110), 6)
        return im
    def __call__(s, t):
        dx, dy = 200 + 60 * math.sin(t * .5), 80 + 30 * math.sin(t * .7); o = s.b[int(dy):int(dy) + H, int(dx):int(dx) + W].copy(); hx, hy = W * .5 + 120 * math.sin(t * 1.3), H * .52 + 70 * math.sin(t * 1.9)
        def f(c, t_):
            for k, (x, y, fa, tp) in enumerate(s.mon):
                X, Y = x + 60 * math.sin(t * 1.1 + fa) + (hx - x) * .10, y + 40 * math.cos(t * 1.4 + fa); viva = ((t * .55 + k * .31) % 1.7) < 1.35; co = ('#7fbf4d', '#c94f5a', '#8f6ad0')[tp]
                if viva: c.arc(X, Y + 20, 24, 0, 6.2832); c.set_source_rgba(0, 0, 0, .35); c.fill(); c.arc(X, Y, 27, 0, 6.2832); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgba(*cor('#160f1e')); c.set_line_width(5); c.stroke(); [(c.arc(X + d, Y - 5, 5.5, 0, 6.2832), c.set_source_rgba(*cor('#ffe27a')), c.fill()) for d in (-9, 9)]
                else: u = ((t * .55 + k * .31) % 1.7 - 1.35) / .35; [(c.arc(X + math.cos(a) * 60 * u, Y + math.sin(a) * 60 * u, 9 * (1 - u) + 1, 0, 6.2832), c.set_source_rgba(*cor(co, 1 - u)), c.fill()) for a in np.linspace(0, 6.28, 9)[:-1]]
            a = t * 9; g = C.RadialGradient(hx, hy, 20, hx, hy, 230); g.add_color_stop_rgba(0, 1, .62, .2, .42); g.add_color_stop_rgba(1, 1, .4, .1, 0); c.set_source(g); c.arc(hx, hy, 230, 0, 6.2832); c.fill()
            for k in range(3): c.set_source_rgba(*cor('#ffd27a', .75 - .2 * k)); c.set_line_width(12 - 3 * k); c.arc(hx, hy, 92 + 16 * k, a + k, a + 1.5 + k); c.stroke()
            c.arc(hx, hy + 24, 30, 0, 6.2832); c.set_source_rgba(0, 0, 0, .4); c.fill(); c.arc(hx, hy, 33, 0, 6.2832); c.set_source_rgba(*cor('#d9dde8')); c.fill_preserve(); c.set_source_rgba(*cor('#160f1e')); c.set_line_width(6); c.stroke(); c.arc(hx, hy - 4, 16, 0, 6.2832); c.set_source_rgba(*cor('#3a62c9')); c.fill()
            # barras de vida, itens e placar inventados
            for x, co, v in ((120, '#c9303a', .72 + .1 * math.sin(t)), (W - 120, '#2f62d9', .55 + .1 * math.cos(t * 1.2))): c.arc(x, H - 330, 74, 0, 6.2832); c.set_source_rgba(*cor('#160f1e', .9)); c.fill(); c.save(); c.arc(x, H - 330, 66, 0, 6.2832); c.clip(); c.rectangle(x - 66, H - 330 + 66 - 132 * v, 132, 132 * v); c.set_source_rgba(*cor(co)); c.fill(); c.restore(); c.arc(x, H - 330, 70, 0, 6.2832); c.set_source_rgba(*cor('#c9a24a')); c.set_line_width(7); c.stroke()
        return Anim(f)(o, t)
class OndaAudio:
    """faixa com a onda do audio que vazou"""
    def __init__(s, t0, t1=99., tx='ÁUDIO DA REUNIÃO', seed=3): s.p = (t0, t1, tx); r = np.random.RandomState(seed); s.v = np.abs(np.convolve(r.randn(4000), np.ones(3) / 3, 'same')) * (.35 + .65 * (np.sin(np.arange(4000) * .13) > -.3))
    def __call__(s, im, t):
        t0, t1, tx = s.p
        if not t0 <= t <= t1: return im
        u = suav((t - t0) / .35) * min(1, (t1 - t) / .2)
        def f(c, t_):
            y = 790; painel(c, 330, y - 82, 1260, 164, 26, '#0f1738', .93 * u, NE_, 4); c.arc(420, y, 40, 0, 6.2832); c.set_source_rgba(*cor('#e5403c', u)); c.fill(); redondo(c, 409, y - 24, 22, 34, 11); c.set_source_rgba(1, 1, 1, u); c.fill(); c.set_line_width(5); c.arc(420, y + 0, 19, .1, 3.04); c.stroke(); c.move_to(420, y + 19); c.line_to(420, y + 29); c.stroke(); _esq(c, tx, 490, y - 46, 30, AM); k0 = int(t * 30)
            for k in range(60): h = 6 + 62 * min(1, s.v[(k0 + k) % 4000]); c.rectangle(490 + k * 17.6, y + 22 - h / 2, 9, h); c.set_source_rgba(*cor(NE_, .95 * u)); c.fill()
        return Anim(f)(im, t)
# ---------------------------------------------------------------- satelites
@functools.lru_cache(None)
def sat_ic(w=190, co='#dfe7fb'):
    k = w / 190; s, c = _tela(int(w + 40), int(110 * k + 40)); c.translate(20, 20); c.scale(k, k); redondo(c, 0, 0, 190, 96, 8); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgba(*cor('#0b1026')); c.set_line_width(5); c.stroke()
    for i in range(6):
        for j in range(3): c.rectangle(10 + i * 28.8, 10 + j * 26, 25, 22); c.set_source_rgba(*cor('#2a4aa0')); c.fill()
    return _img(s)
class Fileira:
    """26 satelites; dois vao embora em tf; o contador muda"""
    def __init__(s, t0, tf): s.t0, s.tf = t0, tf
    def __call__(s, im, t):
        im = np.ascontiguousarray(im); w = 148; sp = sat_ic(w)
        for k in range(26):
            i, j = k % 9, k // 9; n = 9 if j < 2 else 8; x = 960 + (i - (n - 1) / 2) * 176; y = 330 + j * 128; e = pop(t, s.t0 + .018 * k, 99, .2)
            if e <= 0: continue
            if k >= 24 and t > s.tf: u = (t - s.tf - .12 * (k - 24)) / .9; u = max(0, u); x += 700 * u * u; y -= 420 * u - 300 * u * u; im = cola(im, sp, x, y, e, 260 * u, max(0, 1 - u)); continue
            im = cola(im, sp, x, y, e)
        n = 26 if t < s.tf + .15 else 24; im = Pop(G.titulo(f'{n} SATÉLITES', 104, '#ffd02e' if n == 26 else '#7dffb0'), 960, 752, s.t0 + .3 if n == 26 else s.tf + .15)(im, t); return im
class DoisTempos:
    """corte dos motores: 2:19 no voo 15 x 2:18 no voo 16"""
    def __init__(s, ta, tb, td, fa=None, fb=None): s.p = (ta, tb, td); s.f = (fa or ta + .9, fb or tb + .9); s.a = s._cx('VOO 15', '#ff8a7a'); s.b = s._cx('VOO 16', '#7dffb0')
    def _cx(s, ti, co):
        sf, c = _tela(680, 470); painel(c, 30, 30, 620, 400, 34, '#0f1738', .95, co, 6); texto(c, ti, 340, 98, 58, co); texto(c, 'CORTE DOS MOTORES', 340, 380, 34, '#b9c6ea'); return sombra2(_img(sf), dy=10, s=12, f=.35)
    def __call__(s, im, t):
        ta, tb, td = s.p; im = np.ascontiguousarray(im); u = suav((t - td) / .4)
        for sp, x, t0, v, tz in ((s.a, 560, ta, 139, s.f[0]), (s.b, 1360, tb, 138, s.f[1])):
            e = pop(t, t0, 99, .16)
            if e <= 0: continue
            im = cola(im, sp, x, 430 - 60 * u, e); q = v if t >= tz else int(v * (1 - (1 - max(0., t - t0) / (tz - t0)) ** 1.6)); 
            if e > .9: im = digitos(im, f'{q // 60}:{q % 60:02d}', x, 430 - 60 * u + 2, 190, '#ffffff', True)
        if t > td: im = cola(im, G.titulo('1 SEGUNDO', 190), 960, 800, pop(t, td, 99, .5), -3)
        return im
# ---------------------------------------------------------------- contagem oficial
class Contagem:
    def __init__(s, th): s.th = th; s.sp = s._f()
    def _f(s):
        w, h = 1360, 700; sf, c = _tela(w + 80, h + 80); painel(c, 40, 40, w, h, 30, '#f7f9ff', .99, None); redondo(c, 40, 40, w, 110, 30); c.set_source_rgba(*cor('#12182f')); c.fill(); c.rectangle(40, 110, w, 40); c.fill(); _esq(c, 'CONTAGEM REGRESSIVA · VOO 16', 90, 96, 46, '#ffffff'); r = np.random.RandomState(5)
        for k in range(6): y = 205 + k * 76; redondo(c, 90, y - 17, 190, 34, 10); c.set_source_rgba(*cor('#c6cfe6')); c.fill(); redondo(c, 330, y - 17, r.randint(420, 900), 34, 10); c.set_source_rgba(*cor('#dbe1f0')); c.fill(); c.rectangle(90, y + 37, w - 100, 2); c.set_source_rgba(*cor('#e3e8f4')); c.fill()
        return sombra2(_img(sf), dy=14, s=18, f=.45)
    def __call__(s, im, t):
        u = suav((t - s.th + .3) / .7); im = cola(np.ascontiguousarray(im), s.sp, 960, 440, min(1, .92 + .08 * suav(t / .4)) , 0, suav(t / .25)); 
        def f(c, t_):
            y = 440 + 262; redondo(c, 960 - 680, y - 42, 1360, 92, 14); c.set_source_rgba(*cor('#fff3c2')); c.fill(); _esq(c, '00:00:00', 960 - 630, y + 4, 50, '#12182f')
            if t < s.th: _esq(c, '?', 960 - 325, y + 4, 54, '#8b97b5')
            else: _esq(c, 'Excitement guaranteed', 960 - 325, y + 4, 50, '#12182f'); redondo(c, 960 - 680, y - 42, 1360, 92, 14); c.set_source_rgba(*cor('#e5403c')); c.set_line_width(7); c.stroke()
        im = Anim(f, .25)(im, t); return im
# ---------------------------------------------------------------- fundo do mar
class FundoDoMar:
    """desce ate 3.500 m; o Titanic esta um pouco abaixo"""
    def __init__(s, t0, tf, tt): s.p = (t0, tf, tt); h = int(4000 * .62) + H; y = np.linspace(0, 1, h)[:, None]; c = np.array([44, 150, 205.]) * np.exp(-y * 7) + np.array([10, 44, 92.]) * (np.exp(-y * 2.2) - np.exp(-y * 7) * .4) + np.array([4, 10, 26.]); im = np.repeat(c[:, None], W, 1); g = np.random.RandomState(2); im += g.normal(0, 1.2, (h, W, 1)); s.im = np.clip(im, 0, 255).astype(np.uint8); s.h = h; s.bol = [(g.uniform(0, W), g.uniform(0, h), g.uniform(3, 12)) for _ in range(170)]; s.nav = s._navio()
    def _navio(s):
        sf, c = _tela(900, 330); c.set_source_rgba(*cor('#3363a6')); c.move_to(40, 170); c.line_to(820, 120); c.line_to(860, 128); c.line_to(790, 250); c.line_to(110, 268); c.curve_to(70, 250, 50, 215, 40, 170); c.close_path(); c.fill(); c.rectangle(210, 104, 430, 52); c.fill(); [(c.save(), c.translate(x, 100), c.rotate(-.06), c.rectangle(0, -62, 44, 74), c.fill(), c.restore()) for x in (250, 350, 450, 548)]; c.set_line_width(5); [(c.move_to(a, 150), c.line_to(b, 14), c.stroke()) for a, b in ((160, 172), (690, 706))]; c.rectangle(0, 262, 900, 70); c.set_source_rgba(*cor('#15294a')); c.fill(); return _img(sf)
    def __call__(s, t):
        t0, tf, tt = s.p; u = suav((t - t0) / (tf - t0)); prof = 3500 * (u ** .85) + (260 * suav((t - tt) / .8)); k = .62; y = int(min(prof * k, s.h - H)); o = s.im[y:y + H].copy()
        def f(c, t_):
            for bx, by, r in s.bol:
                Y = (by - t * 40) % s.h - y
                if -20 < Y < H + 20: c.arc(bx + 6 * math.sin(t * 2 + by), Y, r, 0, 6.2832); c.set_source_rgba(1, 1, 1, .16); c.fill()
            c.set_line_width(4); c.set_source_rgba(1, 1, 1, .8); c.move_to(300, 0); c.line_to(300, H); c.stroke()
            for m_ in range(0, 4300, 100):
                Y = 480 + (m_ - prof) * k
                if -30 < Y < H + 30: g = m_ % 500 == 0; c.set_line_width(5 if g else 2.5); c.move_to(300, Y); c.line_to(300 + (56 if g else 26), Y); c.stroke(); g and _dir(c, f'{m_:,} m'.replace(',', '.'), 280, Y, 34, '#ffffff')
        Yt = 480 + (3800 - prof) * k; o = Anim(f)(o, t)
        if Yt < H + 200: o = cola(o, s.nav, 1440, Yt + 10, 1., 0, 1.); o = Aponta(lambda t_: (1140, Yt + 40), 'TITANIC · 3.800 m', -70, 150, tt - .1, co=NE_, tam=50)(o, t)
        o = cola(o, _cxp(), 780, 310, 1.); return digitos(o, f'{int(round(min(prof, 3500) / 10) * 10):,} m'.replace(',', '.').replace(' ', '')[:-1], 780, 280, 130, '#ffffff', True)
@functools.lru_cache(None)
def _cxp(): s, c = _tela(760, 300); painel(c, 30, 30, 700, 240, 30, '#0f1738', .88, NE_, 5); texto(c, 'METROS DE PROFUNDIDADE', 380, 222, 36, AM); return _img(s)
# ---------------------------------------------------------------- forca do Saturno 5 x Starship
class Forca:
    def __init__(s, ta, tb): s.p = (ta, tb)
    def __call__(s, im, t):
        ta, tb = s.p
        def f(c, t_):
            for y, no, k, co, t0 in ((800, 'SATURNO 5', 1., '#b9c6ea', ta), (690, 'STARSHIP', 2.2, '#ffb02e', tb)):
                u = suav((t - t0) / .8)
                if t < t0: continue
                painel(c, 70, y - 46, 1780, 92, 20, '#0f1738', .86 * min(1, (t - t0) / .15), None); _esq(c, no, 100, y, 44, '#ffffff'); redondo(c, 420, y - 28, max(30, 600 * k * u), 56, 14); c.set_source_rgba(*cor(co)); c.fill()
                if k > 1 and u > .9: c.set_line_width(4); c.set_source_rgba(*cor('#0f1738')); c.set_dash([10, 8]); c.move_to(1020, y - 28); c.line_to(1020, y + 28); c.move_to(1620, y - 28); c.line_to(1620, y + 28); c.stroke(); c.set_dash([]); texto(c, 'MAIS DE 2X A FORÇA', 1320, y, 36, '#1b2350')
        return Anim(f)(im, t)
# ---------------------------------------------------------------- combustivel
class Tanque:
    def __init__(s, nivel, x, y, t0=0., t1=99.): s.p = (nivel, x, y, t0, t1)
    def __call__(s, im, t):
        nv, x, y, t0, t1 = s.p
        if not t0 <= t <= t1: return im
        def f(c, t_):
            v = nv(t); a = min(1, (t - t0) / .2, (t1 - t) / .2); painel(c, x, y, 250, 520, 28, '#0f1738', .90 * a, NE_ if v > .25 else '#ff4d4d', 5); texto(c, 'COMBUSTÍVEL', x + 125, y + 44, 28, '#ffffff'); redondo(c, x + 70, y + 84, 110, 380, 26); c.set_source_rgba(*cor('#25315c')); c.fill(); h = 372 * v; c.save(); redondo(c, x + 74, y + 88, 102, 372, 22); c.clip(); c.rectangle(x + 74, y + 88 + 372 - h, 102, h); pis = v < .25 and math.sin(t * 12) > 0; c.set_source_rgba(*cor('#ff4d4d' if pis else '#ff8a3a' if v < .25 else '#35d08a')); c.fill(); c.restore()
            for k in range(1, 4): c.set_source_rgba(1, 1, 1, .5); c.rectangle(x + 74, y + 88 + 93 * k, 26, 4); c.fill()
            if v < .25: texto(c, 'POUCO!', x + 125, y + 492, 32, '#ff8a7a')
        return Anim(f)(im, t)
# ---------------------------------------------------------------- por que a luz aparece: sombra da Terra
class Sombra:
    """corte lateral: chao na sombra, nave no sol. t2 = nave brilha"""
    def __init__(s, tn, ta, ts, tb): s.p = (tn, ta, ts, tb); s.b = fundo_azul((5, 8, 24), (10, 18, 52), False)
    def __call__(s, t):
        tn, ta, ts, tb = s.p; o = s.b.copy(); R_ = 2300; cx, cy = 960, 760 + R_
        def f(c, t_):
            r = np.random.RandomState(3); [(c.arc(r.uniform(0, W), r.uniform(0, 640), r.uniform(.8, 2.4), 0, 6.2832), c.set_source_rgba(1, 1, 1, r.uniform(.3, .9)), c.fill()) for _ in range(170)]
            u = suav((t - ts + .5) / .8) # luz do sol: faixa que passa por cima da curva da Terra
            if u > 0: g = C.LinearGradient(1920, 300, 1920 - 1920 * u, 420); g.add_color_stop_rgba(0, 1, .84, .42, .75); g.add_color_stop_rgba(.75, 1, .80, .40, .38); g.add_color_stop_rgba(1, 1, .8, .4, .0 if u < 1 else .22); c.set_source(g); c.move_to(1920, -40); c.line_to(1920, 862); c.line_to(0, 372); c.line_to(0, -40); c.close_path(); c.fill()
            c.arc(cx, cy, R_ + 34, 0, 6.2832); c.set_source_rgba(*cor('#2f62c9', .35)); c.fill(); c.arc(cx, cy, R_, 0, 6.2832); g = C.LinearGradient(0, 0, 1920, 0); g.add_color_stop_rgb(0, .03, .05, .13); g.add_color_stop_rgb(.70, .05, .09, .22); g.add_color_stop_rgb(1, .20, .42, .75); c.set_source(g); c.fill()
            if t > tn: a = min(1, (t - tn) / .3); texto(c, 'NO CHÃO, JÁ É NOITE', 640, 866, 50, '#ffffff'); [(c.rectangle(560 + 34 * k, 752 + (560 + 34 * k - 960) ** 2 / 2 / R_ - h, 28, h + 20), c.set_source_rgba(*cor('#0b1330')), c.fill(), c.rectangle(568 + 34 * k, 762 + (560 + 34 * k - 960) ** 2 / 2 / R_ - h, 11, 11), c.set_source_rgba(*cor('#ffd98a', a)), c.fill()) for k, h in enumerate((38, 60, 44, 76, 34, 52))]; x = 520; y = 752 + (x - 960) ** 2 / 2 / R_; c.arc(x, y - 44, 13, 0, 6.2832); c.set_source_rgba(*cor('#ffd9b0')); c.fill(); redondo(c, x - 11, y - 31, 22, 34, 8); c.set_source_rgba(*cor('#ff7a59')); c.fill(); c.set_line_width(6); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgba(*cor('#ff7a59')); c.move_to(x + 8, y - 26); c.line_to(x + 26, y - 50); c.stroke()
            nx, ny = 700, 300; b = suav((t - tb) / .5)
            if t > ta:
                a = suav((t - ta) / .3); c.set_source_rgba(1, 1, 1, .75 * a); c.set_line_width(3.5); c.set_dash([12, 10]); c.move_to(nx, ny + 40); c.line_to(nx, 742); c.stroke(); c.set_dash([])
                if b > 0: g = C.RadialGradient(nx - 60, ny, 4, nx - 60, ny, 330); g.add_color_stop_rgba(0, .92, .97, 1, .95 * b); g.add_color_stop_rgba(.35, .6, .8, 1, .40 * b); g.add_color_stop_rgba(1, .4, .6, 1, 0); c.set_source(g); c.move_to(nx - 60, ny); c.arc(nx - 60, ny, 330, math.pi - .85, math.pi + .85); c.close_path(); c.fill()
                c.save(); c.translate(nx, ny); L_ = 120; c.move_to(-L_ / 2, -17); c.line_to(L_ * .28, -17); c.curve_to(L_ * .45, -15, L_ * .56, -6, L_ * .60, 0); c.curve_to(L_ * .56, 6, L_ * .45, 15, L_ * .28, 17); c.line_to(-L_ / 2, 17); c.close_path(); c.set_source_rgba(*cor('#eef3ff', a)); c.fill(); c.rectangle(-L_ / 2, 2, L_ * .92, 14); c.set_source_rgba(*cor('#2a2d38', a)); c.fill(); c.restore()
        o = Anim(f)(o, t)
        if t > ta: o = ET('MAIS DE 200 km DE ALTURA', 1080, 560, ta + .25, 99, NE_, '#0f1738', 46, '#0f1738')(o, t)
        if t > ts: o = ET('AINDA BATE SOL', 1500, 160, ts, 99, AM, '#1b2350', 60, giro=2)(o, t)
        return o
# ---------------------------------------------------------------- caminho no globo
class Trilha:
    """caminho da nave por cima do Globo: segundos(t) = ate onde desenhar; ini = de onde"""
    def __init__(s, gl, seg, ini=0., passo=20., co=AM, h=265., ponta=True, larg=6): s.g, s.seg, s.ini, s.pa, s.co, s.h, s.po, s.l = gl, seg, ini, passo, rgb(co), h, ponta, larg; import orbita as Or; s.f = Or.trilha(True)
    def __call__(s, im, t):
        z = s.seg(t)
        if z <= s.ini: return im
        ts = np.arange(s.ini, z, s.pa); ts = np.r_[ts, z]; la, lo = s.f(ts); alt = np.minimum(1, ts / 488.) * s.h; X, Y, v = s.g.pts(t, la, lo, alt); im = np.ascontiguousarray(im); P_ = np.stack([X, Y], 1); ok = v[:-1] & v[1:] & (np.abs(np.diff(X)) < 900) & (np.abs(np.diff(Y)) < 900)
        lay = np.zeros((H, W), np.uint8); i = 0; n = len(ok)
        while i < n:
            if not ok[i]: i += 1; continue
            j = i
            while j < n and ok[j]: j += 1
            cv2.polylines(lay, [(P_[i:j + 1] * 16).astype(np.int32)], False, 255, s.l, cv2.LINE_AA, 4); i = j
        gl_ = cv2.resize(cv2.GaussianBlur(cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 3), (W, H), interpolation=cv2.INTER_LINEAR); c = np.array(s.co, np.uint16)
        im = cv2.add(im, (cv2.merge([gl_] * 3).astype(np.uint16) * c // 420).astype(np.uint8)); A = cv2.merge([lay] * 3); im = cv2.add(cv2.multiply(im, 255 - A, scale=1 / 255.), (A.astype(np.uint16) * c // 255).astype(np.uint8))
        if s.po and v[-1]: q = (int(X[-1] * 16), int(Y[-1] * 16)); [cv2.circle(im, q, int(r * 16), k, -1, cv2.LINE_AA, 4) for r, k in ((15 + 3 * math.sin(t * 8), (15, 23, 56)), (11, (255, 255, 255)), (6, s.co))]
        return im
class PontoG:
    """nome de lugar preso no globo"""
    def __init__(s, gl, la, lo, tx, dx, dy, t0, t1=99., co=NE_, tam=42): s.a = (gl, la, lo, tx, dx, dy, t0, t1, co, tam)
    def __call__(s, im, t):
        gl, la, lo, tx, dx, dy, t0, t1, co, tam = s.a
        if not t0 <= t <= t1: return im
        X, Y, v = gl.pts(t, la, lo, 0.); return Aponta(lambda _: (float(X[0]), float(Y[0])), tx, dx, dy, t0, t1, co, tam, 11)(im, t) if v[0] else im
class BrilhoNE:
    """o Nordeste aceso no globo, com as divisas dos nove estados"""
    def __init__(s, gl, t0, t1=99.):
        s.g, s.t0, s.t1 = gl, t0, t1; m_, _, r = mapa_ne(); un = functools.reduce(np.maximum, r.values()); un = cv2.morphologyEx((un > 90).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); ll = lambda c: (c[:, 0, 0] / m_.k + m_.lon0, m_.lat - (c[:, 0, 1] - m_.h / 2) / m_.kl)
        s.fora = [ll(c) for c in cv2.findContours(un, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0] if cv2.contourArea(c) > 4000]; s.dentro = [ll(c) for q in r.values() for c in cv2.findContours((q > 90).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0] if cv2.contourArea(c) > 1500]
    def __call__(s, im, t):
        if not s.t0 <= t <= s.t1: return im
        a = suav((t - s.t0) / .45); lay = np.zeros((H, W), np.uint8); fio = np.zeros((H, W), np.uint8); im = np.ascontiguousarray(im); pr = lambda c: (np.stack(s.g.pts(t, c[1], c[0], 0.)[:2], 1) * 16).astype(np.int32)
        for c in s.fora: cv2.fillPoly(lay, [pr(c)], 255, cv2.LINE_AA, 4)
        for c in s.dentro: cv2.polylines(fio, [pr(c)], True, 190, 3, cv2.LINE_AA, 4)
        for c in s.fora: cv2.polylines(fio, [pr(c)], True, 255, 5, cv2.LINE_AA, 4)
        gl = cv2.resize(cv2.GaussianBlur(cv2.resize(lay, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 5), (W, H), interpolation=cv2.INTER_LINEAR); k = a * (1 + .10 * math.sin((t - s.t0) * 4)); f = lambda m_, z, co: cv2.merge([(m_ * (z * k * v / 255.)).clip(0, 255).astype(np.uint8) for v in co])
        im = cv2.add(im, f(gl, .30, (255, 170, 40))); im = cv2.add(im, f(lay, .40, (255, 190, 60))); return cv2.add(im, f(fio, .85, (255, 224, 140)))
# ---------------------------------------------------------------- Sao Paulo - Rio
class SPRio:
    def __init__(s, t0, tf): s.p = (t0, tf); m_ = Mp.Mapa(-48.6, -41.2, -23.15, res='i'); s.m = m_; te = m_.terra(); st = m_.traco('states', 2.2); a = cv2.merge([te] * 3); s.im = cv2.add(cv2.multiply(np.full((H, W, 3), (46, 62, 104), np.uint8), a, scale=1 / 255.), cv2.multiply(np.full((H, W, 3), (14, 34, 78), np.uint8), 255 - a, scale=1 / 255.)); k = (st * .55).astype(np.uint8); s.im = cv2.add(s.im, cv2.merge([(k * .4).astype(np.uint8), (k * .5).astype(np.uint8), (k * .8).astype(np.uint8)])); s.a, s.b = np.array(m_.xy(-46.63, -23.55)), np.array(m_.xy(-43.2, -22.91))
    def __call__(s, t):
        t0, tf = s.p; o = s.im.copy(); u = min(1, max(0, (t - t0) / (tf - t0))); p_ = s.a + (s.b - s.a) * u; q = lambda v: (int(v[0] * 16), int(v[1] * 16)); cv2.line(o, q(s.a), q(s.b), (86, 104, 150), 5, cv2.LINE_AA, 4); cv2.line(o, q(s.a), q(p_), rgb(AM), 11, cv2.LINE_AA, 4)
        for v, tx, dx, dy, tt in ((s.a, 'SÃO PAULO', -80, -130, 0.), (s.b, 'RIO DE JANEIRO', -70, 170, .15)): o = Aponta(lambda _, v=v: (v[0], v[1]), tx, dx, dy, tt, co=NE_, tam=54)(o, t)
        o = cola(o, _navezinha(), p_[0], p_[1], 1., math.degrees(math.atan2(s.b[1] - s.a[1], s.b[0] - s.a[0]))); o = Crono(960, 215, lambda _: 50 * u, 0., 99, 150, 0, rot='SEGUNDOS', borda=AM)(o, t); return ET('26 MIL km/h', 960, 840, .1, 99, '#ffffff', '#1b2350', 58)(o, t)
@functools.lru_cache(None)
def _navezinha(L_=150):
    s, c = _tela(L_ + 60, 90); c.translate(30 + L_ / 2, 45); g = C.LinearGradient(-L_ / 2 - 28, 0, -L_ / 2, 0); g.add_color_stop_rgba(0, 1, .6, .2, 0); g.add_color_stop_rgba(1, 1, .8, .4, .95); c.set_source(g); c.rectangle(-L_ / 2 - 28, -12, 28, 24); c.fill(); c.move_to(-L_ / 2, -20); c.line_to(L_ * .20, -20); c.curve_to(L_ * .36, -18, L_ * .46, -7, L_ * .5, 0); c.curve_to(L_ * .46, 7, L_ * .36, 18, L_ * .20, 20); c.line_to(-L_ / 2, 20); c.close_path(); c.set_source_rgba(*cor('#eef3ff')); c.fill_preserve(); c.set_source_rgba(*cor('#0b1026')); c.set_line_width(5); c.stroke(); c.rectangle(-L_ / 2 + 3, 3, L_ * .82, 14); c.set_source_rgba(*cor('#2a2d38')); c.fill(); return _img(s)
# ---------------------------------------------------------------- a curva por cima do mar
class MapaVolta:
    """a nave cruza o Mexico, passa da praia, faz a curva no mar e volta para a torre (trajeto simplificado)"""
    def __init__(s, tr, tm, tv, tf): s.p = (tr, tm, tv, tf); m_ = Mp.Mapa(-99.6, -94.6, 25.98, res='i'); s.m = m_; te = m_.terra(); ct = m_.traco('countries', 2.6); a = cv2.merge([te] * 3); s.im = cv2.add(cv2.multiply(np.full((H, W, 3), (74, 88, 70), np.uint8), a, scale=1 / 255.), cv2.multiply(np.full((H, W, 3), (16, 62, 108), np.uint8), 255 - a, scale=1 / 255.)); gr = cv2.GaussianBlur(te, (0, 0), 16); pr = cv2.subtract(cv2.dilate(te, np.ones((5, 5), np.uint8)), te); s.im = cv2.add(s.im, cv2.merge([(gr * .02).astype(np.uint8), (gr * .10).astype(np.uint8), (gr * .10).astype(np.uint8)])); s.im = cv2.add(s.im, cv2.merge([pr // 2, pr // 2, pr // 3])); k = ct // 2; s.im = cv2.add(s.im, cv2.merge([k // 2] * 3)); s.t = np.array(m_.xy(-97.155, 25.997)); from scipy.interpolate import PchipInterpolator, CubicSpline; x0, y0 = s.t; s.P = np.array([(-120, y0 + 130), (260, y0 + 78), (x0 - 330, y0 + 26), (x0, y0 - 14), (x0 + 210, y0 - 34), (x0 + 360, y0 - 18), (x0 + 418, y0 + 44), (x0 + 350, y0 + 92), (x0 + 190, y0 + 66), (x0 + 4, y0 + 2)], float); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))]; s.L = L_ / L_[-1]; s.cs = CubicSpline(s.L, s.P)
    def __call__(s, t):
        tr, tm, tv, tf = s.p; u = float(rampa(t, (0, .02), (tr, s.L[3]), (tm, s.L[5]), (tv, s.L[7]), (tf, 1.))); o = s.im.copy(); us = np.linspace(0, u, 160); P_ = s.cs(us); q = (P_ * 16).astype(np.int32); cv2.polylines(o, [q], False, (15, 23, 56), 17, cv2.LINE_AA, 4); cv2.polylines(o, [q], False, rgb(AM), 9, cv2.LINE_AA, 4); d = s.cs(min(1, u + .004)) - s.cs(max(0, u - .004)); o = cola(o, _navezinha(), P_[-1][0], P_[-1][1], .82, math.degrees(math.atan2(d[1], d[0]))); o = Aponta(lambda _: tuple(s.t), 'TORRE', -150, 150, .1, co=NE_, tam=50)(o, t)
        def f(c, t_): _esq(c, 'MÉXICO', 180, 800, 52, '#dfe8c8'); _esq(c, 'TEXAS', 250, 250, 52, '#dfe8c8'); _esq(c, 'GOLFO', 1520, 860, 60, '#8fc6ee')
        o = Anim(f)(o, t)
        if t > tv: o = ET('SE FALHAR, CAI NA ÁGUA', 1330, 760, tv, 99, '#ffffff', '#1b2350', 50, giro=0)(o, t)
        return selo('TRAJETO SIMPLIFICADO', 'rec')(o, t)
# ---------------------------------------------------------------- visor de celular / de satelite
class Visor:
    def __init__(s, t0=0., t1=99., tx='REC', sat=False): s.p = (t0, t1, tx, sat)
    def __call__(s, im, t):
        t0, t1, tx, sat = s.p
        if not t0 <= t <= t1: return im
        def f(c, t_):
            m_, L_ = 70, 110; c.set_line_width(7); c.set_source_rgba(1, 1, 1, .92)
            for x, y, a, b in ((m_, m_, 1, 1), (W - m_, m_, -1, 1), (m_, H - m_ - 150, 1, -1), (W - m_, H - m_ - 150, -1, -1)): c.move_to(x + a * L_, y); c.line_to(x, y); c.line_to(x, y + b * L_); c.stroke()
            if math.sin(t * 6) > -.2: c.arc(m_ + 50, m_ + 58, 14, 0, 6.2832); c.set_source_rgba(*cor('#ff3b3b')); c.fill()
            _esq(c, tx, m_ + 78, m_ + 58, 40, '#ffffff')
            if not sat: _dir(c, f'00:0{int(t) % 10}', W - m_ - 40, m_ + 58, 40, '#ffffff')
        return Anim(f)(im, t)
class Clique:
    """foto tirada: clarao e moldura que congela por um instante"""
    def __init__(s, *ts): s.ts = ts
    def __call__(s, im, t):
        for a in s.ts:
            d = t - a
            if 0 <= d < .32: k = math.exp(-d * 13); im = cv2.addWeighted(im, 1 - .85 * k, np.full_like(im, 255), .85 * k, 0)
        return im
class Miojos:
    """dois potes de macarrao instantaneo com vapor e o tempo: 3 + 3"""
    def __init__(s, t0, x=960, y=700): s.t0 = t0; s.sp = [s._p('#e5403c'), s._p('#ffb02e')]; s.x, s.y = x, y
    def _p(s, co):
        sf, c = _tela(420, 430); c.move_to(60, 150); c.line_to(105, 380); c.curve_to(130, 405, 290, 405, 315, 380); c.line_to(360, 150); c.close_path(); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgba(*cor('#2a1020')); c.set_line_width(8); c.stroke(); c.save(); c.translate(210, 150); c.scale(150, 34); c.arc(0, 0, 1, 0, 6.2832); c.restore(); c.set_source_rgba(*cor('#fff4d8')); c.fill_preserve(); c.set_source_rgba(*cor('#2a1020')); c.stroke(); c.set_line_width(9); c.set_source_rgba(*cor('#ffd46a'))
        for k in range(7): c.move_to(110 + 30 * k, 150); c.curve_to(118 + 30 * k, 128, 134 + 30 * k, 172, 142 + 30 * k, 148); c.stroke()
        redondo(c, 118, 215, 184, 96, 18); c.set_source_rgba(1, 1, 1, 1); c.fill(); texto(c, 'LÁMEN', 210, 246, 40, '#2a1020'); texto(c, '3 min', 210, 288, 34, co); return sombra2(_img(sf), dy=8, s=9, f=.35)
    def __call__(s, im, t):
        im = np.ascontiguousarray(im)
        for k, sp in enumerate(s.sp): im = cola(im, sp, s.x + (-210 if k == 0 else 210), s.y, pop(t, s.t0 + .22 * k, 99, .4))
        return im
class Interrogacao:
    def __init__(s, x, y, t0, tam=300): s.f = Pop(Cm.simbolo('?', tam), x, y, t0)
    def __call__(s, im, t): return s.f(im, t)
class MarcaV:
    """certo ou errado que bate na tela"""
    def __init__(s, ok, x, y, t0, t1=99., h=170): s.f = Pop(G.marca(ok, h), x, y, t0, t1, 0)
    def __call__(s, im, t): return s.f(im, t)
@functools.lru_cache(None)
def placa(l1, l2):
    s, c = _tela(1240, 520); redondo(c, 40, 40, 1160, 400, 34); c.set_source_rgba(*cor('#0c6b45')); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(12); c.stroke(); texto(c, l1, 620, 150, 62, '#ffffff'); texto(c, l2, 620, 300, G._cabe(c, l2, 170, 1060), '#ffffff'); return sombra2(_img(s), dy=14, s=16, f=.4)
