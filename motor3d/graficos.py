"""Graficos 2D animados por cima do 3D: folhinhas que viram, contadores, barra do ano, carimbo, linha do tempo, etiquetas, brilho e botao."""
import numpy as np, cv2, math, functools
import cairocffi as C
import camadas as Cm
from camadas import _tela, _img, cor, redondo, texto, sombra, cola, pop
AZ, VM, VD, AM, RX, RS = '#1b2350', '#e5403c', '#1f9a5b', '#ffc72e', '#7b2fbf', '#e8307a'
def _suav(t): t = min(1., max(0., t)); return t * t * (3 - 2 * t)
def _cabe(c, t, tam, larg):
    c.select_font_face(Cm.FAM, C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD); c.set_font_size(tam); w = c.text_extents(t)[2]; return tam if w <= larg else tam * larg / w
@functools.lru_cache(None)
def folha(mes, dia, pe='', faixa=VM, w=390, h=430, m=60, riscado=False, cor_dia=AZ):
    """folhinha de calendario grande: mes em cima, dia no meio, observacao embaixo"""
    s, c = _tela(w + 2 * m, h + 2 * m); redondo(c, m, m, w, h, 36); c.set_source_rgba(1, 1, 1, 1); c.fill(); c.save(); redondo(c, m, m, w, h, 36); c.clip(); c.rectangle(m, m, w, 112); c.set_source_rgba(*cor(faixa)); c.fill(); c.rectangle(m, m + 112, w, 7); c.set_source_rgba(0, 0, 0, .12); c.fill()
    if pe: c.rectangle(m, m + h - 74, w, 74); c.set_source_rgba(*cor('#eef1fb')); c.fill()
    c.restore()
    for x in (.25, .75): redondo(c, m + w * x - 12, m - 28, 24, 58, 12); c.set_source_rgba(*cor('#2a315a')); c.fill()
    redondo(c, m + 2.5, m + 2.5, w - 5, h - 5, 34); c.set_source_rgba(*cor(AZ, .95)); c.set_line_width(5.5); c.stroke(); texto(c, mes, m + w / 2, m + 66, _cabe(c, mes, 56, w - 56), '#ffffff'); y1 = m + h - (74 if pe else 0); texto(c, dia, m + w / 2, (m + 119 + y1) / 2, _cabe(c, dia, 205, w - 60), cor_dia)
    if pe: texto(c, pe, m + w / 2, m + h - 38, _cabe(c, pe, 38, w - 40), '#3a4470')
    if riscado:
        for a, b in (((m + 60, m + 150), (m + w - 60, m + h - 46)), ((m + w - 60, m + 150), (m + 60, m + h - 46))): c.move_to(*a); c.line_to(*b)
        c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgba(*cor('#d3202c', .92)); c.set_line_width(26); c.stroke()
    return sombra(_img(s))
@functools.lru_cache(None)
def etiqueta(t, fundo=AM, letra=AZ, tam=56, m=40, borda=AZ):
    """plaquinha colorida com texto"""
    s, c = _tela(10, 10); c.select_font_face(Cm.FAM, C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD); c.set_font_size(tam); w = int(c.text_extents(t)[2]) + int(tam * 1.1); h = int(tam * 1.62); s, c = _tela(w + 2 * m, h + 2 * m); redondo(c, m, m, w, h, h * .30); c.set_source_rgba(*cor(fundo)); c.fill_preserve(); c.set_source_rgba(*cor(borda)); c.set_line_width(6); c.stroke(); texto(c, t, m + w / 2, m + h / 2, tam, letra); return sombra(_img(s), dy=8, s=9, f=.32)
@functools.lru_cache(None)
def titulo(t, tam=150, co='#ffd02e', borda='#1a1230', w=None, linhas=None):
    """texto grande de impacto com contorno grosso"""
    w = w or tam * .16; L = t.split('\n'); s, c = _tela(10, 10); c.select_font_face(Cm.FAM, C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD); c.set_font_size(tam); W = int(max(c.text_extents(x)[2] for x in L) + w * 2 + 60); H = int(tam * 1.12 * len(L) + w * 2 + 50); s, c = _tela(W, H); [texto(c, x, W / 2, H / 2 + (i - (len(L) - 1) / 2) * tam * 1.08, tam, co, contorno=borda, w=w) for i, x in enumerate(L)]; return sombra(_img(s), dy=9, s=8, f=.35)
@functools.lru_cache(None)
def marca(certo=True, h=190):
    """certo verde ou xis vermelho"""
    s, c = _tela(h + 30, h + 30); c.arc((h + 30) / 2, (h + 30) / 2, h / 2, 0, 6.2832); c.set_source_rgba(*cor('#22b45e' if certo else '#e0303a')); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(h * .06); c.stroke(); o = (h + 30) / 2; k = h / 2; c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_width(h * .14)
    if certo: c.move_to(o - k * .45, o + k * .02); c.line_to(o - k * .12, o + k * .36); c.line_to(o + k * .48, o - k * .34)
    else: c.move_to(o - k * .36, o - k * .36); c.line_to(o + k * .36, o + k * .36); c.move_to(o + k * .36, o - k * .36); c.line_to(o - k * .36, o + k * .36)
    c.stroke(); return sombra(_img(s), dy=6, s=7, f=.3)
@functools.lru_cache(None)
def carimbo_img(t, tam=190, co='#e0252f'):
    s, c = _tela(10, 10); c.select_font_face(Cm.FAM, C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD); c.set_font_size(tam); w = int(c.text_extents(t)[2] + tam * .7); h = int(tam * 1.5); s, c = _tela(w + 60, h + 60); redondo(c, 30, 30, w, h, 26); c.set_source_rgba(1, 1, 1, .94); c.fill_preserve(); c.set_source_rgba(*cor(co)); c.set_line_width(tam * .085); c.stroke(); redondo(c, 30 + tam * .13, 30 + tam * .13, w - tam * .26, h - tam * .26, 16); c.set_line_width(tam * .03); c.stroke(); texto(c, t, 30 + w / 2, 30 + h / 2, tam, co); return sombra(_img(s), dy=8, s=9, f=.3)
class Vira:
    """folhinha que entra com um pulinho e vira de uma data para a outra em tv"""
    def __init__(s, a, b, x, y, t0, tv, t1=99., esc=1., giro=0.): s.a, s.b, s.p = a, b, (x, y, t0, tv, t1, esc, giro)
    def __call__(s, im, t):
        x, y, t0, tv, t1, esc, giro = s.p
        if not t0 <= t <= t1: return im
        im = np.ascontiguousarray(im); k = im.shape[1] / 1920; e = pop(t, t0, t1) * esc; u = (t - tv) / .34; sp = s.a if u < .5 else s.b
        if 0 < u < 1: q = abs(math.cos(math.pi * u)); q = max(q, .06); h, w = sp.shape[:2]; sp = cv2.resize(sp, (max(2, int(w * q)), h), interpolation=cv2.INTER_AREA); e *= 1 + .10 * math.sin(math.pi * u)
        elif 1 <= u < 2.6: e *= 1 + .16 * math.exp(-(u - 1) * 2.6) * math.cos((u - 1) * 9)
        return cola(im, sp, x * k, (y + 5 * math.sin((t - t0) * 2.4)) * k, e * k, giro)
class Contador:
    """numero que corre de v0 a v1"""
    def __init__(s, x, y, t0, dur, v0, v1, t1=99., tam=300, co='#ffd02e', suf='', borda='#1a1230'): s.p = (x, y, t0, dur, v0, v1, t1, tam, co, suf, borda)
    def __call__(s, im, t):
        x, y, t0, dur, v0, v1, t1, tam, co, suf, bo = s.p
        if not t0 <= t <= t1: return im
        im = np.ascontiguousarray(im); k = im.shape[1] / 1920; u = min(1, (t - t0) / dur); v = int(round(v0 + (v1 - v0) * (1 - (1 - u) ** 3))); e = 1 if u < 1 else 1 + .22 * math.exp(-(t - t0 - dur) * 7) * math.cos((t - t0 - dur) * 20); e *= min(1, (t - t0) / .10) * (1 if t < t1 - .14 else max(0, (t1 - t) / .14)); return cola(im, titulo(f'{v}{suf}', tam, co, bo), x * k, y * k, e * k)
class Carimbo:
    """bate de cima para baixo e fica"""
    def __init__(s, t, x, y, t0, t1=99., tam=190, giro=-11, co='#e0252f'): s.sp = carimbo_img(t, tam, co); s.p = (x, y, t0, t1, giro)
    def __call__(s, im, t):
        x, y, t0, t1, g = s.p
        if not t0 <= t <= t1: return im
        im = np.ascontiguousarray(im); k = im.shape[1] / 1920; u = min(1, (t - t0) / .13); e = 1 + 1.5 * (1 - u) ** 2 + (.05 * math.exp(-(t - t0 - .13) * 14) * math.cos((t - t0 - .13) * 40) if u >= 1 else 0); return cola(im, s.sp, x * k, y * k, e * k, g, min(1, u * 1.6) * min(1, max(0, (t1 - t) / .14)))
MESES = ('JAN', 'FEV', 'MAR', 'ABR', 'MAI', 'JUN', 'JUL', 'AGO', 'SET', 'OUT', 'NOV', 'DEZ')
class BarraAno:
    """faixa com os 12 meses; extras = [(depois do mes i, rotulo, tempo)] entram empurrando os outros"""
    def __init__(s, t0, extras=(), y=880, x0=150, x1=1770, h=120, t1=99., meses=MESES): s.p = (t0, extras, y, x0, x1, h, t1, meses); s.cs = ['#3f8fd9', '#4fb0e0', '#3fae7a', '#7bc05a', '#c9c93f', '#f0b83a', '#f08a3a', '#e8603a', '#c9508a', '#9a5fd0', '#6a6fd9', '#4a7fd9']
    def __call__(s, im, t):
        t0, ex, y, x0, x1, h, t1, ms = s.p
        if not t0 <= t <= t1: return im
        W, H = x1 - x0 + 80, h + 150; sf, c = _tela(W, H); a = _suav((t - t0) / .3) * min(1, max(0, (t1 - t) / .15)); it = []
        for i, mm in enumerate(ms):
            it.append((mm, s.cs[i], 1., None))
            for (j, r, te) in ex:
                if j == i: u = _suav((t - te) / .30); it.append((r, '#e0303a', u * 1.12, t - te)) if t > te else None
        tot = sum(q[2] for q in it); u = (x1 - x0) / tot; x = 40.; Y = 90
        redondo(c, 32, Y - 8, x1 - x0 + 16, h + 16, 24); c.set_source_rgba(*cor('#121a45', .94)); c.fill()
        for r, co, w, dt in it:
            L = w * u; e = 0 if dt is None else 14 * math.exp(-dt * 5) * abs(math.cos(dt * 15)) + 8
            if L > 6: redondo(c, x + 3, Y - e, L - 6, h + e, 14); c.set_source_rgba(*cor(co)); c.fill()
            if L > 34: texto(c, r, x + L / 2, Y - e / 2 + h / 2, _cabe(c, r, 40 if dt is None else 46, L - 16), '#ffffff')
            x += L
        im = np.ascontiguousarray(im); k = im.shape[1] / 1920; return cola(im, _img(sf), (x0 + x1) / 2 * k, (y + (1 - a) * 160) * k, k, 0, a)
class LinhaTempo:
    """marcos = [(rotulo, legenda, t, cor)]"""
    def __init__(s, marcos, t0, y=830, x0=190, x1=1730, t1=99.): s.p = (marcos, t0, y, x0, x1, t1)
    def __call__(s, im, t):
        ms, t0, y, x0, x1, t1 = s.p
        if not t0 <= t <= t1: return im
        W, H = x1 - x0 + 360, 330; sf, c = _tela(W, H); a = _suav((t - t0) / .35) * min(1, max(0, (t1 - t) / .15)); c.set_line_cap(C.LINE_CAP_ROUND); X = lambda i: 180 + (x1 - x0) * i / max(1, len(ms) - 1); feito = max([0] + [i + min(1, max(0, (t - ms[i + 1][2] + .30) / .30)) if t > ms[i + 1][2] - .30 else i if t > ms[i][2] else 0 for i in range(len(ms) - 1)])
        for w, co, b in ((22, '#121a45', len(ms) - 1), (12, '#35c4ff', feito)): c.move_to(X(0), 165); c.line_to(X(b), 165); c.set_source_rgba(*cor(co, .95)); c.set_line_width(w); c.stroke()
        im = np.ascontiguousarray(im); k = im.shape[1] / 1920; im = cola(im, _img(sf), (x0 + x1) / 2 * k, y * k, k, 0, a)
        for i, (r, l, tm, co) in enumerate(ms):
            e = pop(t, tm, t1) if t >= tm else 0
            if e > 0: x = x0 + (x1 - x0) * i / max(1, len(ms) - 1); im = cola(im, _bola(co), x * k, y * k, e * k); im = cola(im, etiqueta(r, co, '#ffffff' if co not in (AM,) else AZ, 46), x * k, (y - 92) * k, e * k); im = cola(im, etiqueta(l, '#ffffff', AZ, 34), x * k, (y + 84) * k, e * k)
        return im
@functools.lru_cache(None)
def _bola(co, r=25): s, c = _tela(2 * r + 16, 2 * r + 16); c.arc(r + 8, r + 8, r, 0, 6.2832); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(7); c.stroke(); return _img(s)
class Clarao:
    """flash branco rapido"""
    def __init__(s, *ts, forca=.85, dura=.22): s.a = (ts, forca, dura)
    def __call__(s, im, t):
        ts, f, d = s.a; k = max([0] + [f * (1 - (t - q) / d) ** 1.6 for q in ts if 0 <= t - q < d]); return im if k <= .01 else cv2.addWeighted(im, 1 - k, np.full_like(im, 255), k, 0)
class Tremor:
    """tela treme no impacto"""
    def __init__(s, *ts, amp=14, dura=.45): s.a = (ts, amp, dura)
    def __call__(s, im, t):
        ts, a, d = s.a; k = max([0] + [(1 - (t - q) / d) ** 2 for q in ts if 0 <= t - q < d])
        if k <= .02: return im
        q = a * k * im.shape[1] / 1920; dx, dy = q * math.sin(t * 71), q * math.cos(t * 57); return cv2.warpAffine(im, np.float32([[1, 0, dx], [0, 1, dy]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REPLICATE)
class Escurece:
    """de a ate b vai a fator (0 = preto)"""
    def __init__(s, a, b, f0=1., f1=0.): s.a = (a, b, f0, f1)
    def __call__(s, im, t):
        a, b, f0, f1 = s.a
        if t < a and f0 == 1.: return im
        k = f0 + (f1 - f0) * _suav((t - a) / (b - a)); return im if k >= .999 else cv2.convertScaleAbs(im, alpha=k)
class Botao:
    """INSCREVA-SE com sininho e clique do dedo"""
    def __init__(s, x, y, t0, tc, t1=99.): s.p = (x, y, t0, tc, t1)
    def __call__(s, im, t):
        x, y, t0, tc, t1 = s.p
        if not t0 <= t <= t1: return im
        im = np.ascontiguousarray(im); k = im.shape[1] / 1920; ap = math.exp(-((t - tc) / .09) ** 2); im = cola(im, _botao(t > tc), x * k, y * k, pop(t, t0, t1) * (1 - .10 * ap) * k); u = _suav((t - tc + .55) / .50); v = _suav((t - tc - .25) / .40)
        if tc - .55 < t < tc + .65: im = cola(im, _dedo(), (x + 150 + 330 * (1 - u) + 260 * v) * k, (y + 92 + 260 * (1 - u) + 240 * v) * k, k * (1 - .08 * ap))
        return im
@functools.lru_cache(None)
def _botao(on):
    w, h, m = 640, 150, 50; s, c = _tela(w + 2 * m, h + 2 * m); redondo(c, m, m, w, h, 75); c.set_source_rgba(*cor('#8a8f9c' if on else '#ff1f2d')); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(8); c.stroke(); texto(c, 'INSCRITO' if on else 'INSCREVA-SE', m + w / 2 - 44, m + h / 2, 62, '#ffffff'); X, Y = m + w - 84, m + h / 2; c.set_source_rgba(1, 1, 1, 1); c.move_to(X - 34, Y + 24); c.curve_to(X - 22, Y + 12, X - 24, Y - 12, X - 18, Y - 24); c.curve_to(X - 10, Y - 38, X + 10, Y - 38, X + 18, Y - 24); c.curve_to(X + 24, Y - 12, X + 22, Y + 12, X + 34, Y + 24); c.close_path(); c.fill(); c.arc(X, Y + 30, 10, 0, 6.2832); c.fill(); return sombra(_img(s), dy=10, s=12, f=.36)
@functools.lru_cache(None)
def _dedo():
    s, c = _tela(150, 190); c.scale(1.5, 1.5); c.translate(8, 6); c.move_to(24, 62); c.line_to(24, 14); c.curve_to(24, 2, 42, 2, 42, 14); c.line_to(42, 46); c.curve_to(46, 38, 58, 40, 58, 50); c.curve_to(62, 42, 73, 45, 73, 55); c.curve_to(77, 49, 86, 52, 86, 61); c.line_to(86, 84); c.curve_to(86, 104, 74, 112, 58, 112); c.line_to(44, 112); c.curve_to(30, 112, 24, 102, 18, 92); c.line_to(6, 72); c.curve_to(0, 60, 14, 52, 24, 62); c.close_path(); c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); c.set_source_rgba(*cor('#1a1230')); c.set_line_width(5); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke(); return sombra(_img(s), dy=5, s=6, f=.3)
P = lambda sp, x, y, t0, t1=99., giro=0, esc=1., treme=0: Cm.Camadas([(sp, x, y, t0, t1, 'pop', dict(giro=giro, esc=esc, treme=treme))])
def lugar(t, t0=.35, t1=4.2, x=90, y=110, tam=62): sp = Cm.rotulo(t, tam); return Cm.Camadas([(sp, x + sp.shape[1] / 2, y, t0, t1, 'desliza', {})])

class Portal:
    """viagem no tempo: relogio gigante girando para tras com aneis, cresce ate engolir a tela e estoura em branco"""
    def __init__(s, t0, t1, sentido=-1, cx=960, cy=500): s.a = (t0, t1, sentido, cx, cy)
    def __call__(s, im, t):
        t0, t1, sn, cx, cy = s.a
        if not t0 <= t <= t1: return im
        u = (t - t0) / (t1 - t0); H, W = im.shape[:2]; w, h = 960, 540; sf, c = _tela(w, h); X, Y = cx / 2, cy / 2; a = _suav(u / .25); R = 60 + 560 * u ** 1.6; ang = sn * (u * 3 + u ** 3 * 9) * 6.2832; c.set_source_rgba(.04, .06, .22, .60 * a); c.paint()
        for k in range(9): r = (((k / 9) + u * 1.7) % 1) ** 1.8 * 720; c.arc(X, Y, max(1, r), 0, 6.2832); c.set_source_rgba(.21, .77, 1, .55 * a * (1 - r / 760)); c.set_line_width(2 + r * .020); c.stroke()
        for k in range(26): b = k / 26 * 6.2832 + ang * .12; r0 = R * 1.12; c.move_to(X + math.cos(b) * r0, Y + math.sin(b) * r0); c.line_to(X + math.cos(b - sn * .10) * 900, Y + math.sin(b - sn * .10) * 900); c.set_source_rgba(1, .84, .36, .34 * a); c.set_line_width(2.5); c.stroke()
        c.arc(X, Y, R, 0, 6.2832); c.set_source_rgba(.98, .96, .88, .96 * a); c.fill_preserve(); c.set_source_rgba(.94, .72, .22, a); c.set_line_width(R * .085); c.stroke()
        for k in range(12): b = k / 12 * 6.2832; g = R * (.70 if k % 3 == 0 else .78); c.move_to(X + math.cos(b) * g, Y + math.sin(b) * g); c.line_to(X + math.cos(b) * R * .88, Y + math.sin(b) * R * .88); c.set_source_rgba(.13, .16, .36, a); c.set_line_width(R * (.050 if k % 3 == 0 else .028)); c.stroke()
        for q, L, lw in ((ang, .74, .045), (ang / 6 + 1, .48, .070)): c.move_to(X - math.sin(q) * R * -.12, Y + math.cos(q) * R * .12); c.line_to(X + math.sin(q) * R * L, Y - math.cos(q) * R * L); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgba(.13, .16, .36, a); c.set_line_width(R * lw); c.stroke()
        c.arc(X, Y, R * .06, 0, 6.2832); c.set_source_rgba(.88, .24, .22, a); c.fill(); sp = cv2.resize(_img(sf), (W, H), interpolation=cv2.INTER_LINEAR); k = 255 - sp[..., 3:4].astype(np.uint16); o = ((im.astype(np.uint16) * k + 127) // 255 + sp[..., :3]).clip(0, 255).astype(np.uint8); b = _suav((u - .80) / .20); return cv2.addWeighted(o, 1 - b, np.full_like(o, 255), b, 0) if b > 0 else o
class Voando:
    """folhinhas voando pela tela"""
    def __init__(s, sprites, t0, dur=1.2, n=9, seed=3, sentido=1): r = np.random.RandomState(seed); s.a = (sprites, t0, dur, sentido); s.r = [(r.randint(len(sprites)), r.uniform(0, .45), r.uniform(80, 860), r.uniform(-260, 260), r.uniform(.30, .60), r.uniform(-260, 260), r.uniform(-40, 40)) for _ in range(n)]
    def __call__(s, im, t):
        sp, t0, dur, sn = s.a
        if not t0 <= t <= t0 + dur + .5: return im
        im = np.ascontiguousarray(im); k = im.shape[1] / 1920
        for i, d, y, vy, e, w, g in s.r:
            u = (t - t0 - d * dur) / (dur * .62)
            if 0 < u < 1: x = -260 + 2440 * u if sn > 0 else 2180 - 2440 * u; im = cola(im, sp[i], x * k, (y + vy * u + 60 * math.sin(u * 7)) * k, e * k, g + w * u, .95)
        return im
class Risco:
    """linha que risca um texto ou uma folha: (x0, y0) -> (x1, y1)"""
    def __init__(s, x0, y0, x1, y1, t0, t1=99., co='#e0303a', w=22): s.a = (x0, y0, x1, y1, t0, t1, co, w)
    def __call__(s, im, t):
        x0, y0, x1, y1, t0, t1, co, w = s.a
        if not t0 <= t <= t1: return im
        u = _suav((t - t0) / .16) if t < t1 - .12 else 1; k = im.shape[1] / 1920; im = np.ascontiguousarray(im); q = tuple(int(co[i:i + 2], 16) for i in (1, 3, 5)); p = lambda x, y: (int(x * k * 16), int(y * k * 16)); b = (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u); cv2.line(im, p(x0, y0), p(*b), (255, 255, 255), max(1, int((w + 12) * k)), cv2.LINE_AA, 4); cv2.line(im, p(x0, y0), p(*b), q, max(1, int(w * k)), cv2.LINE_AA, 4); return im
class Sobe:
    """texto grande que entra com tranco: t(linha), co, posicao"""
    def __init__(s, t, x, y, t0, t1=99., tam=120, co='#ffd02e', giro=0, borda='#1a1230'): s.a = (titulo(t, tam, co, borda), x, y, t0, t1, giro)
    def __call__(s, im, t):
        sp, x, y, t0, t1, g = s.a
        if not t0 <= t <= t1: return im
        im = np.ascontiguousarray(im); k = im.shape[1] / 1920; u = t - t0; e = min(1, u / .09) * (1 + .45 * math.exp(-u * 9) * math.cos(u * 21)) * (1 if t < t1 - .14 else max(0, (t1 - t) / .14)); return cola(im, sp, x * k, y * k, e * k, g)

class Folhas:
    """uma folhinha que vai virando: [(tempo, sprite)]; a primeira entra com pulinho em t0"""
    def __init__(s, lista, x, y, t0, t1=99., esc=1., giro=0.): s.l, s.p = lista, (x, y, t0, t1, esc, giro)
    def __call__(s, im, t):
        x, y, t0, t1, esc, giro = s.p
        if not t0 <= t <= t1: return im
        im = np.ascontiguousarray(im); k = im.shape[1] / 1920; e = pop(t, t0, t1) * esc; i = max([0] + [j for j, (a, _) in enumerate(s.l) if t >= a + .17]); sp = s.l[i][1]; u = min([9.] + [(t - a) / .34 for a, _ in s.l[1:] if t >= a])
        if 0 < u < 1: q = max(abs(math.cos(math.pi * u)), .06); h, w = sp.shape[:2]; sp = cv2.resize(sp, (max(2, int(w * q)), h), interpolation=cv2.INTER_AREA); e *= 1 + .10 * math.sin(math.pi * u)
        elif 1 <= u < 2.6: e *= 1 + .16 * math.exp(-(u - 1) * 2.6) * math.cos((u - 1) * 9)
        return cola(im, sp, x * k, (y + 5 * math.sin((t - t0) * 2.4)) * k, e * k, giro)

class Progresso:
    """barra que enche: rotulos nas pontas e contador em cima. marcas = quantos anos ao todo"""
    def __init__(s, x0, x1, y, t0, ta, tb, total=128, pre='ANO ', fim='1 DIA', t1=99., cheio=None): s.p = (x0, x1, y, t0, ta, tb, total, pre, fim, t1, cheio or tb)
    def __call__(s, im, t):
        x0, x1, y, t0, ta, tb, total, pre, fim, t1, tc = s.p
        if not t0 <= t <= t1: return im
        im = np.ascontiguousarray(im); k = im.shape[1] / 1920; W, H = x1 - x0 + 60, 150; sf, c = _tela(W, H); a = _suav((t - t0) / .25) * min(1, max(0, (t1 - t) / .14)); u = min(1, max(0, (t - ta) / (tb - ta))); u = u * u * (3 - 2 * u); w = x1 - x0; redondo(c, 30, 40, w, 70, 35); c.set_source_rgba(*cor('#121a45', .95)); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .95); c.set_line_width(6); c.stroke()
        if u > .005: c.save(); redondo(c, 38, 48, w - 16, 54, 27); c.clip(); c.rectangle(38, 48, (w - 16) * u, 54); c.set_source_rgba(*cor('#ffc72e' if u < 1 else '#ff5a4a')); c.fill(); [(c.move_to(38 + j * 44 + (t * 60) % 44 - 60, 102), c.line_to(38 + j * 44 + (t * 60) % 44 - 26, 48), c.set_source_rgba(1, 1, 1, .22), c.set_line_width(13), c.stroke()) for j in range(int((w - 16) * u / 44) + 3)]; c.restore()
        im = cola(im, _img(sf), (x0 + x1) / 2 * k, (y + 0) * k, k, 0, a); n = int(round(u * total)); X = x0 + (x1 - x0) * u; im = cola(im, etiqueta(f'{pre}{max(1, n)}', '#ffffff', AZ, 50), max(x0 + 60, min(x1 - 40, X)) * k, (y - 95) * k, k * a)
        if t > tc: e = pop(t, tc, t1); im = cola(im, etiqueta(fim, '#e0303a', '#ffffff', 88), (x0 + x1) / 2 * k, (y - 5) * k, e * k, -3)
        return im

class AnoCurto:
    """barra do ano que perde meses: ficam = [(mes, tamanho, cor)], saem = [(mes, tamanho)] caem em tc"""
    def __init__(s, ficam, saem, t0, tc, y=790, x0=150, x1=1770, h=120, t1=99.): s.p = (ficam, saem, t0, tc, y, x0, x1, h, t1)
    def __call__(s, im, t):
        fi, sa, t0, tc, y, x0, x1, h, t1 = s.p
        if not t0 <= t <= t1: return im
        W, H = x1 - x0 + 80, h + 420; sf, c = _tela(W, H); a = _suav((t - t0) / .3) * min(1, max(0, (t1 - t) / .15)); tot = sum(q[1] for q in fi) + sum(q[1] for q in sa); u = (x1 - x0) / tot; Y = 60; v = max(0, t - tc); lf = sum(q[1] for q in fi) * u; k2 = _suav(v / .5); larg = (x1 - x0) + (lf - (x1 - x0)) * k2; off = ((x1 - x0) - lf) / 2 * k2
        redondo(c, 32 + off, Y - 8, larg + 16, h + 16, 24); c.set_source_rgba(*cor('#121a45', .94)); c.fill(); x = 40. + off
        for r, w, co in fi: L = w * u; redondo(c, x + 3, Y, L - 6, h, min(14, L / 3)); c.set_source_rgba(*cor(co)); c.fill(); L > 60 and texto(c, r, x + L / 2, Y + h / 2, _cabe(c, r, 42, L - 18), '#ffffff'); x += L
        x = 40. + lf
        for i, (r, w) in enumerate(sa):
            L = w * u; d = max(0, v - .07 * i)
            if d < 1.0: c.save(); c.translate(x + L / 2 + d * (90 + 60 * i), Y + h / 2 + 620 * d * d); c.rotate(d * (1.2 + .5 * i)); redondo(c, -L / 2 + 3, -h / 2, L - 6, h, 14); c.set_source_rgba(*cor('#8a8f9c' if v > 0 else '#4f9fd9', max(0, 1 - d))); c.fill(); texto(c, r, 0, 0, _cabe(c, r, 42, L - 18), '#ffffff'); c.restore()
            x += L
        im = np.ascontiguousarray(im); k = im.shape[1] / 1920; return cola(im, _img(sf), (x0 + x1) / 2 * k, (y - Y - h / 2 + H / 2 + (1 - a) * 160) * k, k, 0, a)
class Relogio:
    """relogio marcando 23:59 e virando meia-noite em tm"""
    def __init__(s, x, y, t0, tm, t1=99., r=190): s.p = (x, y, t0, tm, t1, r)
    def __call__(s, im, t):
        x, y, t0, tm, t1, r = s.p
        if not t0 <= t <= t1: return im
        m_ = 60; sf, c = _tela(2 * r + 2 * m_, 2 * r + 2 * m_); o = r + m_; c.arc(o, o, r, 0, 6.2832); c.set_source_rgba(*cor('#fbf6e8')); c.fill_preserve(); c.set_source_rgba(*cor('#e9b740')); c.set_line_width(22); c.stroke()
        for k in range(12): b = k / 12 * 6.2832; g = r * (.70 if k % 3 == 0 else .77); c.move_to(o + math.cos(b) * g, o + math.sin(b) * g); c.line_to(o + math.cos(b) * r * .86, o + math.sin(b) * r * .86); c.set_source_rgba(*cor('#2a2f55')); c.set_line_width(12 if k % 3 == 0 else 7); c.stroke()
        f = 0 if t >= tm else -6. * max(0.06, min(1, (tm - t) / 1.6)); c.set_line_cap(C.LINE_CAP_ROUND)
        for g, L, w in ((f / 12, .48, 17), (f, .72, 11)): b = math.radians(g); c.move_to(o - math.sin(b) * 18, o + math.cos(b) * 18); c.line_to(o + math.sin(b) * r * L, o - math.cos(b) * r * L); c.set_source_rgba(*cor('#2a2f55')); c.set_line_width(w); c.stroke()
        c.arc(o, o, 13, 0, 6.2832); c.set_source_rgba(*cor('#e0303a')); c.fill(); e = pop(t, t0, t1) * (1 if t < tm else 1 + .22 * math.exp(-(t - tm) * 5) * math.cos((t - tm) * 24)); im = np.ascontiguousarray(im); k = im.shape[1] / 1920; im = cola(im, sombra(_img(sf)), x * k, y * k, e * k, 0 if t < tm else 7 * math.exp(-(t - tm) * 3) * math.sin((t - tm) * 38)); return cola(im, etiqueta('23:59' if t < tm else '00:00!', '#ffffff' if t < tm else AM, AZ, 66), x * k, (y + r + 60) * k, e * k)
