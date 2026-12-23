"""Pinta texturas de roupa: desenho vetorial (cairo) x dobras do tecido, com costura e trama."""
import numpy as np, cv2, cairocffi as cairo, math
ANIME = 0  # 1 = pintura chapada de desenho (dobra dura, sem trama, fundo com pincelada)
def _ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def pincel(img, R=5, vezes=1):
    """filtro de Kuwahara na propria textura: vira pincelada chapada e nao treme quando a camera anda"""
    a = img[..., 3:].copy(); x = img[..., :3].astype(np.float32); h, w = x.shape[:2]
    for _ in range(vezes):
        q = cv2.copyMakeBorder(x, R, R, R, R, cv2.BORDER_WRAP); l = q @ np.array([.3, .59, .11], np.float32); best = None
        for ax, ay in ((0, 0), (R, 0), (0, R), (R, R)):
            k = dict(ksize=(R + 1, R + 1), anchor=(ax, ay), borderType=cv2.BORDER_REPLICATE); c = cv2.boxFilter(q, -1, **k); m1 = cv2.boxFilter(l, -1, **k); v = cv2.boxFilter(l * l, -1, **k) - m1 * m1
            if best is None: best, bv = c, v
            else: g = v < bv; best = np.where(g[..., None], c, best); bv = np.where(g, v, bv)
        x = best[R:R + h, R:R + w]
    return np.dstack([np.clip(x, 0, 255).astype(np.uint8), a]) if a.size else np.clip(x, 0, 255).astype(np.uint8)
def rgb(c): return tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
class Tela2D:
    def __init__(s, n=2048, h=None, cor='#ffffff', alfa=1.):
        s.w, s.h = n, h or n; s.s = cairo.ImageSurface(cairo.FORMAT_ARGB32, s.w, s.h); s.c = cairo.Context(s.s); s.c.scale(s.w, s.h if h else s.w)
        if alfa: s.c.set_source_rgba(*rgb(cor), alfa); s.c.paint()
    def cam(s, pts, fecha=True):
        c = s.c; c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]
        if fecha: c.close_path()
    def suave(s, pts, fecha=False):
        c = s.c; P = [pts[0]] + list(pts) + [pts[-1]]; c.move_to(*pts[0])
        for i in range(1, len(P) - 2):
            a, b, d, e = P[i - 1], P[i], P[i + 1], P[i + 2]; c.curve_to(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6, d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, *d)
        if fecha: c.close_path()
    def enche(s, cor, a=1.): s.c.set_source_rgba(*rgb(cor), a); s.c.fill()
    def linha(s, cor, w=.003, a=1., trac=None): s.c.set_source_rgba(*rgb(cor), a); s.c.set_line_width(w); s.c.set_dash(trac or []); s.c.set_line_cap(cairo.LINE_CAP_ROUND); s.c.set_line_join(cairo.LINE_JOIN_ROUND); s.c.stroke(); s.c.set_dash([])
    def poli(s, pts, cor, a=1., borda=None, w=.003): s.cam(pts); s.c.set_source_rgba(*rgb(cor), a); (s.c.fill_preserve if borda else s.c.fill)(); borda and s.linha(borda, w)
    def ret(s, x, y, w, h, cor, a=1.): s.c.rectangle(x, y, w, h); s.enche(cor, a)
    def circ(s, x, y, r, cor, a=1., borda=None, w=.002): s.c.arc(x, y, r, 0, 6.2832); s.c.set_source_rgba(*rgb(cor), a); (s.c.fill_preserve if borda else s.c.fill)(); borda and s.linha(borda, w)
    def costura(s, pts, cor='#ffffff', w=.0018, a=.55, curva=False): (s.suave(pts) if curva else s.cam(pts, False)); s.linha(cor, w, a, [w * 3.2, w * 2.6])
    def grad(s, x, y, w, h, c0, c1, a0=1., a1=1., horiz=False):
        g = cairo.LinearGradient(x, y, x + (w if horiz else 0), y + (0 if horiz else h)); g.add_color_stop_rgba(0, *rgb(c0), a0); g.add_color_stop_rgba(1, *rgb(c1), a1); s.c.set_source(g); s.c.rectangle(x, y, w, h); s.c.fill()
    def cruz(s, x, y, t, cor, borda=None):
        c = s.c; k = t * .16; b = t * .34; p = [(x - k * .7, y - k * .7), (x - k * 1.3, y - t / 2), (x + k * 1.3, y - t / 2), (x + k * .7, y - k * .7), (x + t / 2, y - k * 1.3), (x + t / 2, y + k * 1.3), (x + k * .7, y + k * .7), (x + k * 1.3, y + t / 2), (x - k * 1.3, y + t / 2), (x - k * .7, y + k * .7), (x - t / 2, y + k * 1.3), (x - t / 2, y - k * 1.3)]; s.poli(p, cor, borda=borda, w=t * .05)
    def img(s):
        """RGBA uint8 sem pre-multiplicar"""
        s.s.flush(); a = np.frombuffer(s.s.get_data(), np.uint8).reshape(s.h, s.w, 4).astype(np.float32).copy(); al = np.maximum(a[..., 3:4], 1); o = a.copy(); o[..., :3] = np.clip(a[..., :3] * 255 / al, 0, 255); return o[..., [2, 1, 0, 3]].astype(np.uint8)

def dobras(img, forca=1., tom=(.80, .74, .86), branco=None):
    """textura clara de tecido -> mapa de dobras (multiplicador por canal)"""
    g = cv2.cvtColor(img[..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32) / 255; b = branco or np.percentile(g, 85); d = np.clip(g / b, 0, 1.06); d = 1 - (1 - d) * forca; d = np.clip(d, .15, 1.08)[..., None]
    if ANIME: s = max(1., d.shape[0] / 700); d = cv2.GaussianBlur(d[..., 0].astype(np.float32), (0, 0), s)[..., None]; d = 1 - .27 * (1 - _ss(.76, .80, d)) - .10 * (1 - _ss(.56, .60, d))
    t = np.asarray(tom, np.float32); return np.where(d < 1, 1 - (1 - d) * (1.25 - .25 * t / t.max()), d).astype(np.float32)
def trama(h, w, forca=.05, seed=1, fio=2):
    forca = forca * (.10 if ANIME else 1); r = np.random.RandomState(seed); a = r.rand(h, w).astype(np.float32); hz = cv2.blur(a, (max(3, fio * 5), 1)); vt = cv2.blur(a[::-1], (1, max(3, fio * 5))); n = hz + vt - 1; return (1 + n * forca * 4)[..., None]
def tecido(pint, dob=None, tr=.035, seed=1):
    o = pint[..., :3].astype(np.float32)
    if dob is not None: o = o * (cv2.resize(dob, (o.shape[1], o.shape[0])) if dob.shape[:2] != o.shape[:2] else dob)
    if tr: o = o * trama(o.shape[0], o.shape[1], tr, seed)
    return np.dstack([np.clip(o, 0, 255).astype(np.uint8), pint[..., 3]])
def tinge(img, cor, contraste=1., claro=None, satura=0.):
    """recolore uma textura clara/cinza mantendo o desenho"""
    g = cv2.cvtColor(img[..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32) / 255; b = claro or max(np.percentile(g[img[..., 3] > 128] if (img[..., 3] > 128).any() else g, 92), 1e-3); g = np.clip(g / b, 0, 1.25) ** contraste
    if ANIME: n = g.shape[0]; ba = cv2.GaussianBlur(g, (0, 0), n / 26); ra = cv2.GaussianBlur(g, (0, 0), n / 900) / np.maximum(ba, 1e-3); g = ba * (.78 + .22 * _ss(.90, .935, ra) + .15 * _ss(1.10, 1.135, ra))
    c = np.array(rgb(cor), np.float32) * 255; o = c * g[..., None]; o = o + np.maximum(g[..., None] - 1, 0) * 160; return np.dstack([np.clip(o, 0, 255).astype(np.uint8), img[..., 3]])
def troca_matiz(img, de, para, faixa=28, sat=1., val=1., smin=40):
    """troca uma faixa de matiz (graus) por outra cor"""
    h = cv2.cvtColor(img[..., :3], cv2.COLOR_RGB2HSV_FULL).astype(np.float32); H = h[..., 0] * 360 / 255; d = np.abs((H - de + 180) % 360 - 180); w = np.clip((faixa - d) / 8 + .5, 0, 1) * np.clip((h[..., 1] - smin) / 20, 0, 1); n = h.copy(); n[..., 0] = para / 360 * 255; n[..., 1] = np.clip(h[..., 1] * sat, 0, 255); n[..., 2] = np.clip(h[..., 2] * val, 0, 255); r = cv2.cvtColor(n.astype(np.uint8), cv2.COLOR_HSV2RGB_FULL).astype(np.float32); o = img[..., :3] * (1 - w[..., None]) + r * w[..., None]; return np.dstack([o.astype(np.uint8), img[..., 3]])
