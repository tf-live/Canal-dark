"""Graficos do video da Starship: selos de fonte, relogio da missao, mapa dos motores, medidas, mapas, tabelas."""
from fs_base import *
import camadas as Cm, graficos as G, cairocffi as C
from camadas import _tela, _img, cor, redondo, texto, sombra as sombra2, cola, pop
J = Cm.Junto; AM, AZ, VM, VD, NE_, BR = '#ffc72e', '#0f1738', '#e5403c', '#22b45e', '#35c4ff', '#ffffff'
suav = lambda t: (lambda x: x * x * (3 - 2 * x))(min(1., max(0., t)))
def _larg(c, t, tam, peso=C.FONT_WEIGHT_BOLD): c.select_font_face(Cm.FAM, C.FONT_SLANT_NORMAL, peso); c.set_font_size(tam); return c.text_extents(t)[2]
def _esq(c, t, x, yc, tam, co, peso=C.FONT_WEIGHT_BOLD, contorno=None, w=0):
    """texto alinhado a esquerda, centrado na altura das maiusculas"""
    c.select_font_face(Cm.FAM, C.FONT_SLANT_NORMAL, peso); c.set_font_size(tam); xb, yb, tw, th, *_ = c.text_extents(t); hh = c.text_extents('H')[3]; c.move_to(x - xb, yc + hh / 2); c.text_path(t)
    if contorno: c.set_source_rgba(*cor(contorno)); c.set_line_width(w); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*cor(co)); c.fill(); return tw
def _dir(c, t, x, yc, tam, co, peso=C.FONT_WEIGHT_BOLD): return _esq(c, t, x - _larg(c, t, tam, peso), yc, tam, co, peso)
def painel(c, x, y, w, h, r=22, fundo=AZ, a=.90, borda=NE_, lb=4):
    redondo(c, x, y, w, h, r); c.set_source_rgba(*cor(fundo, a)); c.fill_preserve()
    if borda: c.set_source_rgba(*cor(borda)); c.set_line_width(lb)
    c.stroke() if borda else c.new_path()
class Fica:
    """sprite parado (centro x, y) que entra e sai suave, sem pulo"""
    def __init__(s, sp, x, y, t0=0., t1=99., alfa=1., esc=1., dx=0, dy=0): s.p = (sp, x, y, t0, t1, alfa, esc, dx, dy)
    def __call__(s, im, t):
        sp, x, y, t0, t1, al, esc, dx, dy = s.p
        if not t0 <= t <= t1: return im
        a = min(1, (t - t0) / .22) * min(1, (t1 - t) / .22); e = 1 - (1 - a) ** 3; return cola(np.ascontiguousarray(im), sp, x + dx * (1 - e), y + dy * (1 - e), esc, 0, al * a)
@functools.lru_cache(None)
def _selo(t, tipo):
    tam = 25; s, c = _tela(10, 10); w = _larg(c, t, tam) + 66; s, c = _tela(int(w) + 20, 64); f, b, p = dict(real=('#0d3b22', '#3dea8a', '#3dea8a'), rec=('#141b3c', '#8fa6d8', NE_), dra=('#3a2708', '#ffc72e', '#ffc72e'))[tipo]; redondo(c, 10, 10, w, 42, 21); c.set_source_rgba(*cor(f, .80)); c.fill_preserve(); c.set_source_rgba(*cor(b, .85)); c.set_line_width(2.4); c.stroke(); c.arc(34, 31, 7.5, 0, 6.2832); c.set_source_rgba(*cor(p)); c.fill(); _esq(c, t, 52, 31, tam, '#ffffff'); return _img(s)
def selo(t, tipo='rec', t0=.0, t1=99., canto='d', y=46): sp = _selo(t, tipo); x = W - 26 - sp.shape[1] / 2 if canto == 'd' else 26 + sp.shape[1] / 2; return Fica(sp, x, y, t0, t1)
REC = lambda t0=-1., t1=99., n='RECRIAÇÃO EM 3D': selo(n, 'rec', t0, t1)
REAL = lambda t, t0=-1., t1=99.: selo('IMAGEM REAL · ' + t, 'real', t0, t1)
FOTO = lambda t, t0=-1., t1=99.: selo('FOTO REAL · ' + t, 'real', t0, t1)
@functools.lru_cache(None)
def _faixa(t, sub, co):
    s, c = _tela(10, 10); w = max(_larg(c, t, 54), _larg(c, sub, 32) if sub else 0) + 74; h = 142 if sub else 92; s, c = _tela(int(w) + 60, h + 60); redondo(c, 30, 30, w, h, 16); c.set_source_rgba(*cor(AZ, .88)); c.fill(); c.rectangle(30, 44, 9, h - 28); c.set_source_rgba(*cor(co)); c.fill(); _esq(c, t, 62, 30 + (50 if sub else h / 2), 54, '#ffffff'); sub and _esq(c, sub, 62, 30 + 104, 32, co); return sombra2(_img(s), dy=7, s=9, f=.3)
def faixa(t, sub='', t0=.2, t1=99., x=44, y=112, co=AM):
    """titulo de lugar/data/voo, alinhado a esquerda no alto"""
    sp = _faixa(t, sub, co); return Fica(sp, x - 30 + sp.shape[1] / 2, y + (25 if sub else 0), t0, t1, dx=-90)
def grande(t, x, y, t0, t1=99., tam=120, co='#ffd02e', borda='#1a1230', giro=0): return G.Sobe(t, x, y, t0, t1, tam=tam, co=co, borda=borda, giro=giro) if False else Pop(G.titulo(t, tam, co, borda), x, y, t0, t1, giro)
class Pop:
    def __init__(s, sp, x, y, t0, t1=99., giro=0., esc=1., bole=3.): s.p = (sp, x, y, t0, t1, giro, esc, bole)
    def __call__(s, im, t):
        sp, x, y, t0, t1, gi, esc, b = s.p
        if not t0 <= t <= t1: return im
        return cola(np.ascontiguousarray(im), sp, x, y + b * math.sin((t - t0) * 2.4), pop(t, t0, t1, .26) * esc, gi)
def et(t, fundo=AM, letra='#1b2350', tam=52, borda='#1b2350'): return G.etiqueta(t, fundo, letra, tam, borda=borda)
def ET(t, x, y, t0, t1=99., fundo=AM, letra='#1b2350', tam=52, borda='#1b2350', giro=0.): return Pop(et(t, fundo, letra, tam, borda), x, y, t0, t1, giro)
# ---------------------------------------------------------------- relogio da missao
_DG = {}
def _dig(tam, co):
    if (tam, co) not in _DG:
        s, c = _tela(10, 10); lw = max(_larg(c, d, tam) for d in '0123456789') * 1.10; o = {}
        for ch in '0123456789:+−T,.-': w = lw if ch.isdigit() else (_larg(c, ch, tam) * (1.35 if ch in ':,.' else 1.15) + 4); s, c = _tela(int(w) + 2, int(tam * 1.2)); texto(c, ch, w / 2, tam * .6 + (tam * .30 if ch in ',.' else 0), tam, co); o[ch] = (_img(s), w)
        _DG[(tam, co)] = o
    return _DG[(tam, co)]
def digitos(im, t, x, y, tam=64, co='#ffffff', centro=False):
    """numeros que nao tremem de largura"""
    d = _dig(tam, co); w = sum(d[ch][1] for ch in t); x = x - w / 2 if centro else x
    for ch in t: sp, l = d[ch]; im = cola(im, sp, x + l / 2, y, 1.); x += l
    return im
def hms(s): n = abs(int(math.floor(s + 1e-6))); return f'{n // 3600:02d}:{n % 3600 // 60:02d}:{n % 60:02d}'
@functools.lru_cache(None)
def _cx(w, h, borda=NE_, r=18, a=.86): s, c = _tela(w + 40, h + 40); painel(c, 20, 20, w, h, r, AZ, a, borda, 3.5); return sombra2(_img(s), dy=6, s=8, f=.28)
@functools.lru_cache(None)
def _linha(t, tam, co): s, c = _tela(10, 10); w = _larg(c, t, tam); s, c = _tela(int(w) + 8, int(tam * 1.3)); _esq(c, t, 4, tam * .65, tam, co); return _img(s)
class Relogio:
    """T+ da missao e o nome da fase. seg(t) = segundos de missao; fases = [(t do plano, texto)]"""
    def __init__(s, seg, fases, t0=0., t1=99., x=44, y=952 - 90, w=None): s.seg, s.fa, s.p = seg, fases, (t0, t1, x, y); s.w = w or int(max([446] + [_linha(f[1], 34, AM).shape[1] + 44 for f in fases]))
    def __call__(s, im, t):
        t0, t1, x, y = s.p
        if not t0 <= t <= t1: return im
        a = min(1, (t - t0) / .25, (t1 - t) / .25); im = np.ascontiguousarray(im); base = im if a >= 1 else im.copy(); v = s.seg(t); im = cola(im, _cx(s.w, 124), x + s.w / 2, y); im = digitos(im, ('T−' if v < 0 else 'T+') + hms(-math.floor(v) if v < 0 else v), x + 20, y - 24, 58); f = [q for q in s.fa if t >= q[0]]
        if f: k = _linha(f[-1][1], 34, AM); im = cola(im, k, x + 22 + k.shape[1] / 2, y + 34)
        return im if a >= 1 else cv2.addWeighted(im, a, base, 1 - a, 0)
# ---------------------------------------------------------------- mapa dos 33 motores
VM33 = Mo.motores_sh() / 4.6
class Motores:
    """estado(t) -> vetor de 33: 0 apagado, 1 aceso, 2 falhou (vermelho), 3 desligado de proposito (amarelo)"""
    def __init__(s, estado, x, y, r=170, t0=0., t1=99., titulo='', pulsa=(), painel_=True): s.e, s.p, s.ti, s.pu, s.pa = estado, (x, y, r, t0, t1), titulo, pulsa, painel_
    def __call__(s, im, t):
        x, y, r, t0, t1 = s.p
        if not t0 <= t <= t1: return im
        a = min(1, (t - t0) / .22, (t1 - t) / .22); e = np.asarray(s.e(t)).astype(float); m_ = 30; tt = 66 if s.ti else 0; w = int(2 * r + 2 * m_ + 24); h = w + tt; sf, c = _tela(w + 40, h + 40)
        if s.pa: painel(c, 20, 20, w, h, 26, AZ, .88, NE_, 3.5)
        cx, cy = 20 + w / 2, 20 + w / 2 + tt; c.arc(cx, cy, r + 12, 0, 6.2832); c.set_source_rgba(*cor('#1d2748')); c.fill_preserve(); c.set_source_rgba(*cor('#5a6da0')); c.set_line_width(3); c.stroke(); rr = r * .118
        for i, (px, pz) in enumerate(VM33):
            X, Y = cx + px * r, cy + pz * r; k = e[i]; co = {0: '#3a4668', 1: '#fff1c4', 2: '#ff3b3b', 3: '#ffc72e'}[int(round(k)) if k in (0, 1, 2, 3) else 1]; pl = 1 + (.22 * math.sin(t * 9) ** 2 if i in s.pu else 0)
            if k == 1: g = C.RadialGradient(X, Y, 0, X, Y, rr * 2.1); g.add_color_stop_rgba(0, 1, .72, .25, .75); g.add_color_stop_rgba(1, 1, .5, .1, 0); c.set_source(g); c.arc(X, Y, rr * 2.1, 0, 6.2832); c.fill()
            c.arc(X, Y, rr * pl, 0, 6.2832); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgba(*cor('#0b1026')); c.set_line_width(2.4); c.stroke()
            if k in (2, 3): q = rr * .5; c.set_source_rgba(*cor('#0b1026')); c.set_line_width(4.6); c.set_line_cap(C.LINE_CAP_ROUND); c.move_to(X - q, Y - q); c.line_to(X + q, Y + q); c.move_to(X + q, Y - q); c.line_to(X - q, Y + q); c.stroke()
        s.ti and texto(c, s.ti, 20 + w / 2, 20 + 44, G._cabe(c, s.ti, 32, w - 40), '#ffffff'); return cola(np.ascontiguousarray(im), _img(sf), x, y, 1., 0, a)
# ---------------------------------------------------------------- medidas no 3D
class Medida:
    """linha de medida entre dois pontos do mundo; proj(p, t) -> x, y"""
    def __init__(s, proj, a, b, tx, t0, t1=99., co=AM, lado=-1, tam=62, folga=0, sub=''): s.a = (proj, a, b, tx, t0, t1, co, lado, tam, folga, sub)
    def __call__(s, im, t):
        proj, a, b, tx, t0, t1, co, lado, tam, fo, sub = s.a
        if not t0 <= t <= t1: return im
        u = suav((t - t0) / .55); al = min(1, (t1 - t) / .2); (xa, ya), (xb, yb) = proj(a, t), proj(b, t); xb, yb = xa + (xb - xa) * u, ya + (yb - ya) * u; im = np.ascontiguousarray(im); d = np.array([xb - xa, yb - ya]); L_ = max(np.hypot(*d), 1.); d /= L_; n = np.array([-d[1], d[0]]); q = lambda x, y: (int(x * 16), int(y * 16)); xa += n[0] * fo; xb += n[0] * fo; ya += n[1] * fo; yb += n[1] * fo
        for w, c in ((11, (26, 18, 48)), (5, tuple(int(v * 255) for v in cor(co)[:3]))):
            cv2.line(im, q(xa, ya), q(xb, yb), c, w, cv2.LINE_AA, 4)
            for x, y in ((xa, ya), (xb, yb)): cv2.line(im, q(x - n[0] * 18, y - n[1] * 18), q(x + n[0] * 18, y + n[1] * 18), c, w, cv2.LINE_AA, 4)
        if u > .5: sp = G.titulo(tx, tam, co); im = cola(im, sp, (xa + xb) / 2 + lado * (sp.shape[1] / 2 + 14) , (ya + yb) / 2, pop(t, t0 + .28, t1, .2))
        if sub and u > .8: sp = G.titulo(sub, int(tam * .52), '#ffffff'); im = cola(im, sp, (xa + xb) / 2 + lado * (sp.shape[1] / 2 + 14), (ya + yb) / 2 + tam * .92, pop(t, t0 + .5, t1, .2))
        return im
def proj3(src, cam_t=None):
    """projeta pontos com a camera do ultimo quadro desenhado pelo motor 'espaco'"""
    def f(pt, t): x, y, z = tela().projeta(pt); k = W / tela().w; return x * k, y * k
    return f
class Aponta:
    """bolinha num ponto do 3D, risco e etiqueta. onde(t) -> x, y da ponta; (dx, dy) = lugar da etiqueta"""
    def __init__(s, onde, tx, dx, dy, t0, t1=99., co=NE_, tam=44, raio=13): s.a = (onde, et(tx, AZ, '#ffffff', tam, co), dx, dy, t0, t1, co, raio)
    def __call__(s, im, t):
        on, sp, dx, dy, t0, t1, co, ra = s.a
        if not t0 <= t <= t1: return im
        x, y = on(t); u = suav((t - t0) / .3); im = np.ascontiguousarray(im); c = tuple(int(v * 255) for v in cor(co)[:3]); q = lambda a, b: (int(a * 16), int(b * 16)); X, Y = x + dx * u, y + dy * u
        for w, k in ((9, (15, 23, 56)), (4, c)): cv2.line(im, q(x, y), q(X, Y), k, w, cv2.LINE_AA, 4)
        for r, k, e in ((ra + 4, (15, 23, 56), -1), (ra, c, -1), (int(ra * .45), (255, 255, 255), -1)): cv2.circle(im, q(x, y), int(r * 16), k, e, cv2.LINE_AA, 4)
        return cola(im, sp, X + (sp.shape[1] / 2 - 46) * (1 if dx > 0 else -1), Y, pop(t, t0 + .12, t1, .2))
class Mira:
    """circulo que marca um ponto que se mexe"""
    def __init__(s, onde, tx, t0, t1=99., r=62, co=AM, lado=1): s.a = (onde, et(tx, co, '#1b2350', 40) if tx else None, t0, t1, r, co, lado)
    def __call__(s, im, t):
        on, sp, t0, t1, r, co, la = s.a
        if not t0 <= t <= t1: return im
        x, y = on(t)
        if not (-200 < x < W + 200 and -200 < y < H + 200): return im
        u = suav((t - t0) / .35); R_ = r * (2.2 - 1.2 * u) * (1 + .04 * math.sin(t * 7)); im = np.ascontiguousarray(im); c = tuple(int(v * 255) for v in cor(co)[:3]); q = (int(x * 16), int(y * 16)); cv2.circle(im, q, int(R_ * 16), (15, 23, 56), 11, cv2.LINE_AA, 4); cv2.circle(im, q, int(R_ * 16), c, 6, cv2.LINE_AA, 4)
        return cola(im, sp, x + la * (R_ + sp.shape[1] / 2 - 26), y, pop(t, t0 + .15, t1, .2)) if sp is not None else im
# ---------------------------------------------------------------- balao de comentario e cartao de mensagem
@functools.lru_cache(None)
def balao(t, co='#ffffff', letra='#1b2350', tam=46, lado=-1, ic=None):
    s, c = _tela(10, 10); L_ = t.split('\n'); w = max(_larg(c, x, tam) for x in L_) + 70; h = len(L_) * tam * 1.25 + 44; s, c = _tela(int(w) + 80, int(h) + 90); redondo(c, 40, 30, w, h, 30); c.set_source_rgba(*cor(co)); c.fill(); x = 40 + (w * .18 if lado < 0 else w * .82); c.move_to(x - 24, 30 + h - 3); c.line_to(x + 24, 30 + h - 3); c.line_to(x + lado * 34, 30 + h + 40); c.close_path(); c.fill(); [_esq(c, x_, 40 + 35, 30 + 22 + tam * (.62 + 1.25 * i), tam, letra) for i, x_ in enumerate(L_)]; return sombra2(_img(s), dy=8, s=9, f=.33)
@functools.lru_cache(None)
def cartao_msg(topo, linhas, pe, w=1240, tam=54):
    h = 190 + len(linhas) * int(tam * 1.32) + 96; s, c = _tela(w + 80, h + 80); painel(c, 40, 40, w, h, 34, '#ffffff', 1., None); c.arc(40 + 84, 40 + 82, 42, 0, 6.2832); c.set_source_rgba(*cor('#c9d3ea')); c.fill(); c.arc(40 + 84, 40 + 70, 16, 0, 6.2832); c.set_source_rgba(*cor('#8b9ac2')); c.fill(); c.save(); c.arc(40 + 84, 40 + 82, 42, 0, 6.2832); c.clip(); c.arc(40 + 84, 40 + 122, 30, 0, 6.2832); c.fill(); c.restore(); _esq(c, topo[0], 40 + 150, 40 + 64, 44, '#12182f'); _esq(c, topo[1], 40 + 150, 40 + 108, 30, '#6a7696', C.FONT_WEIGHT_NORMAL)
    for i, l in enumerate(linhas): _esq(c, l, 40 + 50, 40 + 190 + i * tam * 1.32, tam, '#12182f')
    c.rectangle(40 + 50, 40 + h - 92, w - 100, 2.5); c.set_source_rgba(*cor('#d5dcee')); c.fill(); _esq(c, pe, 40 + 50, 40 + h - 48, 30, '#6a7696'); return sombra2(_img(s), dy=14, s=16, f=.42)
# ---------------------------------------------------------------- cronometro grande
class Crono:
    """valor(t) em segundos, com centesimos: caixa escura com numeros grandes"""
    def __init__(s, x, y, valor, t0, t1=99., tam=190, casas=2, co='#ffffff', rot='', borda=NE_): s.p = (x, y, valor, t0, t1, tam, casas, co, rot, borda)
    def __call__(s, im, t):
        x, y, v, t0, t1, tam, ca, co, ro, bo = s.p
        if not t0 <= t <= t1: return im
        q = max(0., v(t)); tx = f'{q:.{ca}f}'.replace('.', ',') if ca else str(int(math.ceil(q - 1e-6))); d = _dig(tam, co); w = int(max(sum(d[c][1] for c in tx) + tam * .55, (_linha(ro, int(tam * .22), AM).shape[1] + tam * .10) if ro else 0)); h = int(tam * (1.32 if not ro else 1.72)); e = pop(t, t0, t1, .2)
        if e <= .02: return im
        s_ = np.zeros((h + 40, w + 40, 4), np.uint8); bg = _cx(w, h, bo, 30, .92); s_ = bg.copy(); X = 20 + (w - sum(d[c][1] for c in tx)) / 2
        for ch in tx: sp, l = d[ch]; _sobre(s_, sp, X + l / 2, 20 + tam * .66); X += l
        if ro: sp = _linha(ro, int(tam * .22), AM); _sobre(s_, sp, 20 + w / 2, 20 + h - tam * .22)
        return cola(np.ascontiguousarray(im), s_, x, y, e)
def _sobre(d, sp, cx, cy):
    """cola sprite premultiplicado em outro sprite premultiplicado"""
    h, w = sp.shape[:2]; x, y = int(round(cx - w / 2)), int(round(cy - h / 2)); a, b, c_, e = max(0, x), max(0, y), min(d.shape[1], x + w), min(d.shape[0], y + h)
    if c_ <= a or e <= b: return
    q = sp[b - y:e - y, a - x:c_ - x].astype(np.uint16); f = d[b:e, a:c_].astype(np.uint16); d[b:e, a:c_] = np.minimum(q + (f * (255 - q[..., 3:4]) + 127) // 255, 255).astype(np.uint8)
def desenha(w, h, f, sombra_=True):
    """sprite feito por f(c) em cairo"""
    s, c = _tela(w, h); f(c); i = _img(s); return sombra2(i) if sombra_ else i
class Anim:
    """grafico desenhado em cairo quadro a quadro na tela toda: f(c, t)"""
    def __init__(s, f, t0=0., t1=99.): s.f, s.t0, s.t1 = f, t0, t1
    def __call__(s, im, t):
        if not s.t0 <= t <= s.t1: return im
        sf, c = _tela(W, H); s.f(c, t); sf.flush(); a = np.frombuffer(sf.get_data(), np.uint8).reshape(H, W, 4); ys = np.flatnonzero(a[..., 3].any(1)); 
        if not len(ys): return im
        y0, y1 = ys[0], ys[-1] + 1; q = a[y0:y1]; k = 255 - q[..., 3]; im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy(); im[y0:y1] = cv2.add(cv2.multiply(im[y0:y1], cv2.merge([k, k, k]), scale=1 / 255.), q[..., [2, 1, 0]]); return im
class Tela2:
    """fonte de imagem feita so de grafico: fundo + f(c, t)"""
    def __init__(s, fundo, f): s.b, s.g = fundo, Anim(f)
    def __call__(s, t): return s.g(s.b(t).copy(), t)
# ---------------------------------------------------------------- fundo padrao (azul da noite com grade fina)
@functools.lru_cache(4)
def fundo_azul(cima=(9, 13, 34), baixo=(22, 34, 84), grade=True):
    im = Solido(cima, baixo).im.copy()
    if grade: s, c = _tela(W, H); c.set_source_rgba(*cor('#5f86e0', .11)); c.set_line_width(1.5); [(c.move_to(x, 0), c.line_to(x, H)) for x in range(0, W + 1, 96)]; [(c.move_to(0, y), c.line_to(W, y)) for y in range(12, H, 96)]; c.stroke(); q = _img(s); im = cv2.add(cv2.multiply(im, cv2.merge([255 - q[..., 3]] * 3), scale=1 / 255.), q[..., :3])
    g = np.random.default_rng(2).normal(0, 1.3, (H, W, 1)); return np.clip(im + g, 0, 255).astype(np.uint8)
class Fundo:
    def __init__(s, *a, **k): s.im = fundo_azul(*a, **k)
    def __call__(s, t): return s.im.copy()
class Escurece:
    def __init__(s, k=.55, t0=0., t1=99., ent=.3): s.p = (k, t0, t1, ent)
    def __call__(s, im, t):
        k, t0, t1, e = s.p
        if not t0 <= t <= t1: return im
        a = k * min(1, (t - t0) / e) * min(1, (t1 - t) / e); return cv2.convertScaleAbs(im, alpha=1 - a)
class Preto:
    """corta para o preto (entra/sai)"""
    def __init__(s, t0, t1=99.): s.t = (t0, t1)
    def __call__(s, im, t):
        a = suav((t - s.t[0]) / max(1e-3, s.t[1] - s.t[0])); return cv2.convertScaleAbs(im, alpha=1 - a) if a > 0 else im
# ---------------------------------------------------------------- mapas
@functools.lru_cache(4)
def mapa_ne():
    m = Mp.Mapa(-59.5, -26.5, -9.2); t = m.terra(); st = m.traco('states', 1.7); ct = m.traco('countries', 2.8); r = m.regiao(list(Mp.NE.values())); im = np.zeros((H, W, 3), np.uint8); im[:] = (12, 24, 58); gl = cv2.GaussianBlur(t, (0, 0), 14)[..., None] / 255.; im = (im + gl * np.array([10, 30, 58.])).astype(np.uint8); im = np.where(t[..., None] > 127, np.array([38, 50, 88], np.uint8), im); a = cv2.merge([t] * 3); im = cv2.add(cv2.multiply(np.full_like(im, 1) * np.array([38, 50, 88], np.uint8), a, scale=1 / 255.), cv2.multiply(np.clip(np.zeros((H, W, 3)) + (12, 24, 58) + gl * np.array([10, 30, 58.]), 0, 255).astype(np.uint8), 255 - a, scale=1 / 255.)); k = np.maximum((st * .5).astype(np.uint8), (ct * .8).astype(np.uint8)); im = cv2.add(cv2.multiply(im, cv2.merge([255 - k] * 3), scale=1 / 255.), cv2.merge([(k * .55).astype(np.uint8), (k * .65).astype(np.uint8), (k * .95).astype(np.uint8)])); return m, im, dict(zip(Mp.NE, r))
CNE = dict(MA='#ff7a59', PI='#ffc72e', CE='#35c4ff', RN='#22b45e', PB='#e8307a', PE='#8a5fd0', AL='#ff9a2e', SE='#4dd6b8', BA='#5b8cff')
LAB = dict(MA=(-45.4, -5.2), PI=(-42.9, -7.9), CE=(-39.6, -5.2), RN=(-36.75, -5.75), PB=(-36.6, -7.15), PE=(-37.6, -8.45), AL=(-36.55, -9.65), SE=(-37.35, -10.65), BA=(-41.7, -12.6))
class MapaNE:
    """os nove estados acendem um por um"""
    def __init__(s, t0, passo=.13, zoom=(1., 1.10), dur=3., pontos=False): s.p = (t0, passo, zoom, dur); s.m, s.im, s.r = mapa_ne()
    def __call__(s, t):
        t0, pa, z, dur = s.p; im = s.im.copy()
        for k, (n, q) in enumerate(s.r.items()):
            u = (t - t0 - pa * k) / .22
            if u <= 0: continue
            co = np.array(cor(CNE[n])[:3]) * 255; br = 1 + .9 * math.exp(-max(0, u - 1) * 1.2) if u > 1 else 1.4; ys, xs = np.nonzero(q); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; a = (q[y0:y1, x0:x1] * min(1, u) * .92).astype(np.uint8); A = cv2.merge([a] * 3); im[y0:y1, x0:x1] = cv2.add(cv2.multiply(im[y0:y1, x0:x1], 255 - A, scale=1 / 255.), cv2.multiply(np.broadcast_to(np.clip(co * min(br, 1.25), 0, 255).astype(np.uint8), A.shape).copy(), A, scale=1 / 255.))
        e = z[0] + (z[1] - z[0]) * min(1, t / dur); cx, cy = s.m.xy(-40.0, -9.0); M_ = np.float32([[e, 0, W * .5 - cx * e], [0, e, H * .47 - cy * e]]); im = cv2.warpAffine(im, M_, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        for k, n in enumerate(s.r):
            u = t - t0 - pa * k
            if u > .05: x, y = s.m.xy(*LAB[n]); im = cola(im, G.titulo(n, 40 if n in ('SE', 'AL', 'PB', 'RN') else 54, '#ffffff'), x * e + M_[0, 2], y * e + M_[1, 2], pop(t, t0 + pa * k + .05, 99, .3))
        s.M = M_; return im
