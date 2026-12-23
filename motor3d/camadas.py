"""Camadas 2D por cima do 3D: cartoes de calendario, rotulos de lugar/ano. Desenho nosso em cairo."""
import numpy as np, cv2, math
import cairocffi as C
FAM = 'Montserrat'
def _tela(w, h): s = C.ImageSurface(C.FORMAT_ARGB32, w, h); return s, C.Context(s)
def _img(s):
    s.flush(); a = np.frombuffer(s.get_data(), np.uint8).reshape(s.get_height(), s.get_stride() // 4, 4)[:, :s.get_width()].copy(); return a[..., [2, 1, 0, 3]]  # RGBA premultiplicado
def cor(h, a=1.): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)
def redondo(c, x, y, w, h, r):
    c.new_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2); c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def texto(c, t, cx, cy, tam, co, peso=C.FONT_WEIGHT_BOLD, contorno=None, w=0):
    c.select_font_face(FAM, C.FONT_SLANT_NORMAL, peso); c.set_font_size(tam); x, y, tw, th, *_ = c.text_extents(t); c.move_to(cx - tw / 2 - x, cy - th / 2 - y); c.text_path(t)
    if contorno: c.set_source_rgba(*cor(contorno)); c.set_line_width(w); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*cor(co)); c.fill(); return tw
def sombra(im, dx=0, dy=14, s=14, f=.38):
    a = im[..., 3].astype(np.float32); b = cv2.GaussianBlur(np.roll(a, (dy, dx), (0, 1)), (0, 0), s) * f; k = 1 - a[..., None] / 255; o = im.astype(np.float32); o[..., 3:4] += b[..., None] * k; o[..., :3] += np.array([10, 14, 40.])[None, None] / 255 * b[..., None] * k; return np.clip(o, 0, 255).astype(np.uint8)
def cartao(topo, meio, faixa='#e5403c', cor_meio='#1b2350', tam=190, w=330, h=350, m=60):
    """folhinha de calendario"""
    s, c = _tela(w + 2 * m, h + 2 * m); redondo(c, m, m, w, h, 34); c.set_source_rgba(1, 1, 1, 1); c.fill(); c.save(); redondo(c, m, m, w, h, 34); c.clip(); c.rectangle(m, m, w, 104); c.set_source_rgba(*cor(faixa)); c.fill(); c.rectangle(m, m + 104, w, 7); c.set_source_rgba(0, 0, 0, .12); c.fill(); c.restore()
    for x in (.27, .73): redondo(c, m + w * x - 11, m - 26, 22, 54, 11); c.set_source_rgba(*cor('#2a315a')); c.fill()
    redondo(c, m + 2.5, m + 2.5, w - 5, h - 5, 32); c.set_source_rgba(*cor('#1b2350', .9)); c.set_line_width(5); c.stroke()
    texto(c, topo, m + w / 2, m + 60, 54 if len(topo) < 6 else 47, '#ffffff'); texto(c, meio, m + w / 2, m + 104 + (h - 104) / 2, tam, cor_meio); return sombra(_img(s))
def rotulo(t, tam=62, m=46):
    """lugar e ano: placa azul com borda neon"""
    s, c = _tela(10, 10); c.select_font_face(FAM, C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD); c.set_font_size(tam); w = int(c.text_extents(t)[2]) + 96; h = int(tam * 1.85); s, c = _tela(w + 2 * m, h + 2 * m); redondo(c, m, m, w, h, h / 2); c.set_source_rgba(*cor('#121a45', .93)); c.fill_preserve(); c.set_source_rgba(*cor('#35c4ff')); c.set_line_width(5); c.stroke(); texto(c, t, m + w / 2, m + h / 2, tam, '#ffffff'); return sombra(_img(s), dy=8, s=10, f=.34)
def cola(im, sp, cx, cy, esc=1., ang=0., alfa=1.):
    """cola o sprite premultiplicado no quadro (centro cx, cy)"""
    if esc <= .01 or alfa <= .01: return im
    h, w = sp.shape[:2]; r = math.radians(ang); ca, sa = math.cos(r) * esc, math.sin(r) * esc; bw, bh = int(abs(w * ca) + abs(h * sa)) + 4, int(abs(w * sa) + abs(h * ca)) + 4; x0, y0 = int(math.floor(cx - bw / 2)), int(math.floor(cy - bh / 2)); M = np.array([[ca, -sa, cx - x0 - ca * w / 2 + sa * h / 2], [sa, ca, cy - y0 - sa * w / 2 - ca * h / 2]], np.float32); q = cv2.warpAffine(sp, M, (bw, bh), flags=cv2.INTER_LINEAR); H, W = im.shape[:2]; a, b, c_, d = max(0, x0), max(0, y0), min(W, x0 + bw), min(H, y0 + bh)
    if c_ <= a or d <= b: return im
    q = q[b - y0:d - y0, a - x0:c_ - x0]; f = im[b:d, a:c_]; k = 255 - (q[..., 3:4].astype(np.uint16) * int(alfa * 256) >> 8); im[b:d, a:c_] = ((f.astype(np.uint16) * k + 127) // 255 + (q[..., :3].astype(np.uint16) * int(alfa * 256) >> 8)).clip(0, 255).astype(np.uint8); return im
def pop(t, t0, t1, forte=.34):
    u = t - t0
    if u < 0 or t > t1: return 0.
    e = min(1, u / .10) * (1 + forte * math.exp(-u * 7.5) * math.cos(u * 22)); return e * (1 if t < t1 - .14 else max(0, (t1 - t) / .14))
class Camadas:
    """itens = [(sprite, x, y, t0, t1, modo, opcoes)] em 1920x1080"""
    def __init__(s, itens): s.i = itens
    def __call__(s, im, t):
        im = np.ascontiguousarray(im); k = im.shape[1] / 1920
        for sp, x, y, t0, t1, modo, o in s.i:
            if not t0 <= t <= t1: continue
            if modo == 'pop': e = pop(t, t0, t1); g = o.get('giro', 0) + o.get('treme', 0) * math.sin((t - t0) * 17) * math.exp(-((t - t0) % 1.1) * 3.2); cola(im, sp, x * k, (y + 5 * math.sin((t - t0) * 2.6)) * k, e * k * o.get('esc', 1), g)
            else: u = min(1, (t - t0) / .32); v = min(1, (t1 - t) / .28); a = 1 - (1 - u) ** 3; b = 1 - (1 - v) ** 3; cola(im, sp, (x - (1 - a) * 260) * k, y * k, k * o.get('esc', 1), 0, min(a, b))
        return im

# ------------------------------------------------ efeitos de anime por cima do quadro
def _branco(im, masc, forca, cor_=(255, 255, 255)):
    ys, xs = np.flatnonzero(masc.any(1)), np.flatnonzero(masc.any(0))
    if not len(ys): return im
    a, b, c_, d = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1; k = (masc[a:b, c_:d].astype(np.uint16) * int(forca * 256) >> 8)[..., None]; q = im[a:b, c_:d].astype(np.uint16); im[a:b, c_:d] = ((q * (255 - k) + np.array(cor_, np.uint16) * k + 127) // 255).astype(np.uint8); return im
class Foco:
    """linhas de concentracao: riscos que apontam para o personagem e tremem a 15 quadros por segundo"""
    def __init__(s, t0, t1, cx=.38, cy=.46, rx=.40, ry=.47, n=95, forca=.92): s.a = (t0, t1, cx, cy, rx, ry, n, forca)
    def __call__(s, im, t):
        t0, t1, cx, cy, rx, ry, n, forca = s.a
        if not t0 <= t <= t1: return im
        H, W = im.shape[:2]; r = np.random.RandomState(int((t - t0) * 15) + 77); u = min(1, (t - t0) / .12) * min(1, (t1 - t) / .16); m = np.zeros((H, W), np.uint8); an = np.sort(r.uniform(0, 2 * np.pi, n)); g = r.uniform(.0035, .015, n) * u; k = r.uniform(1.0, 1.42, n) + (1 - u) * .8; X, Y = cx * W, cy * H; L = 1.3 * W
        for a, w, q in zip(an, g, k): p = np.array([[X + math.cos(a) * rx * W * q, Y + math.sin(a) * ry * H * q], [X + math.cos(a - w) * L, Y + math.sin(a - w) * L], [X + math.cos(a + w) * L, Y + math.sin(a + w) * L]]); cv2.fillConvexPoly(m, (p * 16).astype(np.int32), 255, cv2.LINE_AA, 4)
        return _branco(im, m, forca * u)
class Velocidade:
    """riscos de velocidade passando para tras"""
    def __init__(s, t0, t1, n=34, forca=.72, sentido=-1, livre=(.24, .80), seed=5): r = np.random.RandomState(seed); s.t = (t0, t1, forca, sentido); y = r.uniform(0, 1, n * 3); y = y[(y < livre[0]) | (y > livre[1])][:n]; s.r = np.stack([y, r.uniform(0, 1, len(y)), r.uniform(.16, .46, len(y)), r.uniform(1.6, 5.2, len(y)), r.uniform(2.6, 4.6, len(y))], 1)
    def __call__(s, im, t):
        t0, t1, forca, sn = s.t
        if not t0 <= t <= t1: return im
        H, W = im.shape[:2]; m = np.zeros((H, W), np.uint8); u = min(1, (t - t0) / .15) * min(1, (t1 - t) / .15); k = H / 1080
        for y, f, L, e, v in s.r: x = ((f + sn * v * (t - t0)) % 1.7 - .5) * W; q = L * W; h = e * k; Y = y * H; p = np.array([[x, Y], [x + q * .25, Y - h], [x + q, Y], [x + q * .25, Y + h]]); cv2.fillConvexPoly(m, (p * 16).astype(np.int32), 255, cv2.LINE_AA, 4)
        return _branco(im, m, forca * u)
def simbolo(t, tam=210, co='#ffd02e', borda='#1a1230', w=26):
    s, c = _tela(int(tam * 1.4), int(tam * 1.5)); texto(c, t, tam * .7, tam * .75, tam, co, contorno=borda, w=w); return _img(s)
def gota(h=150):
    """gota de suor de anime"""
    w = int(h * .72); s, c = _tela(w + 24, h + 24); x, y = 12 + w / 2, 12; c.move_to(x, y); c.curve_to(x + w * .10, y + h * .28, x + w * .5, y + h * .45, x + w * .5, y + h * .68); c.curve_to(x + w * .5, y + h * .90, x + w * .28, y + h, x, y + h); c.curve_to(x - w * .28, y + h, x - w * .5, y + h * .90, x - w * .5, y + h * .68); c.curve_to(x - w * .5, y + h * .45, x - w * .10, y + h * .28, x, y); c.set_source_rgba(*cor('#8fd3ff')); c.fill_preserve(); c.set_source_rgba(*cor('#1a1230')); c.set_line_width(h * .055); c.stroke(); c.save(); c.translate(x - w * .20, y + h * .66); c.rotate(.35); c.scale(w * .085, h * .13); c.arc(0, 0, 1, 0, 6.2832); c.restore(); c.set_source_rgba(1, 1, 1, .95); c.fill(); return _img(s)
class Preso:
    """sprite preso a um ponto do 3D: onde(t) -> (x, y) em 1920x1080"""
    def __init__(s, sp, onde, t0, t1, giro=0, esc=1., desce=0.): s.a = (sp, onde, t0, t1, giro, esc, desce)
    def __call__(s, im, t):
        sp, onde, t0, t1, giro, esc, desce = s.a
        if not t0 <= t <= t1: return im
        k = im.shape[1] / 1920; x, y = onde(t); im = np.ascontiguousarray(im); return cola(im, sp, x * k, (y + desce * (t - t0)) * k, pop(t, t0, t1) * k * esc, giro + 4 * math.sin((t - t0) * 6))
class Junto:
    def __init__(s, *f): s.f = [x for x in f if x]
    def __call__(s, im, t):
        im = np.ascontiguousarray(im)
        for f in s.f: im = f(im, t)
        return im
def projeta(pl, no, desl, ator=0):
    """ponto do personagem -> tela (1920x1080)"""
    def f(t):
        o, al, fv = pl.cam(t); o, al = np.asarray(o, float), np.asarray(al, float); a = pl.at[ator]; p = a.no_mundo(a.B.M.humano[no], int(round(t * 60))) ; R = a.K[min(int(round(t * 60)), a.n - 1), a.B.M.humano[no]].reshape(3, 4)[:, :3]; p = p + np.asarray(desl); w = al - o; w /= np.linalg.norm(w); r = np.cross(w, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, w); q = p - o; z = q @ w; k = 540 / math.tan(math.radians(fv) / 2); return 960 + (q @ r) / z * k, 540 - (q @ u) / z * k
    return f
