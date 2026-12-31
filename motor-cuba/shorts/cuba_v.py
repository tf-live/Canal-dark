"""Pecas em pe dos Shorts de EUA vs Cuba (o cheque de Guantanamo e os charutos de Kennedy).
Kit em pe (base_v, pecas_v) + os graficos do filme grande (gn.py: cheque, gaveta, decreto, letreiro, carimbo), em 1080x1920."""
from pecas_v import *
import gn as G_
import cairocffi as C
from camadas import _tela as _tela0, _img as _img0

NOI = Base('noite_caribe.jpg', (-92, 17, -68, 32), 1., clara=1.25, gama=.80, estados=0, paises=0, costa=1)
def MAPA(base, q, k0, k1, esc=.10): return Mapa(base, (0, *k0), (q.dur, *k1), escuro=esc)
MESA = lambda: Mesa('cinza', (.5, .42), .9)

def nitido(f, k, *a, **kw):
    """desenha uma peca do gn k vezes maior, no traco (sem esticar bitmap)"""
    orig = G_._tela
    def tela(w, h): s = C.ImageSurface(C.FORMAT_ARGB32, int(w * k), int(h * k)); c = C.Context(s); c.scale(k, k); return s, c
    G_._tela = tela
    try: return getattr(f, '__wrapped__', f)(*a, **kw)
    finally: G_._tela = orig

@functools.lru_cache(16)
def cheque_g(ano, k=2.0, carimbo='', valor='US$ 4.085', co_c=VRM, linha='ALUGUEL DA BASE DE GUANTÁNAMO', rodape='por ano'): return nitido(G_.cheque, k, ano, carimbo=carimbo, valor=valor, co_c=co_c, linha=linha, rodape=rodape)
@functools.lru_cache(8)
def papel_g(titulo, sub, k=1.55): return nitido(G_.decreto_sp, k, 560, 330, titulo, sub)

# Abaixo de y=880 a direita da tela e dos botoes do Shorts: centro em 520 e ate 830 px de largura (como a legenda do kit).
_cx = lambda y, x: x if x is not None else (520 if y > 880 else 540)
_wm = lambda y, alto, baixo: baixo if y > 880 else alto
def LV(t, y, t0, t1=99., sub='', tam=58, co=AMB, x=None, claro=False, de=(-60, 0), ts=.52):
    """letreiro do filme, cabendo na tela em pe. ts = tamanho da linha de baixo (fracao da de cima): linha que precisa ser lida nao fica miuda"""
    return Pousa(letreiro(t, sub, tam, co, claro, ts, wmax=_wm(y, 880, 760)), _cx(y, x), y, t0, t1, 0., de, 1., .28, .6)
def TV(t, y, t0, t1=99., tam=150, co='#ffffff', x=None, giro=0.):
    """texto grande solto, cabendo na tela em pe"""
    tam = min(tam, tam * _wm(y, 940, 800) / max(1., max(larg(l, tam) for l in t.split('\n')))); return Pop(tit(t, tam, co, '#0e0d0c', FT), _cx(y, x), y, t0, t1, giro, 1., 2.)
def CV(t, y, t0, tam=96, giro=-4., x=None, co=VRM, t1=99., sub=''):
    """carimbo de tinta, cabendo na tela em pe"""
    tam = min(tam, tam * _wm(y, 860, 760) / max(1., larg(t, tam) + tam * .9)); return BateV(selo_tinta(t, tam, co, sub), _cx(y, x), y, t0, t1, giro)
class BateV(Bate):
    """carimbo na tela em pe: desce de grande para o tamanho, mas sem passar da borda em nenhum quadro (o Bate comeca em 1,9 vez)"""
    def __call__(s, im, t):
        sp, x, y, t0, t1, gi = s.p
        if not t0 <= t <= t1: return im
        e0 = max(1.05, min(1.9, (2 * min(x, W - x) - 28) / (sp.shape[1] + .14 * sp.shape[0]))); u = min(1., (t - t0) / .16); e = e0 - (e0 - 1) * (1 - (1 - u) ** 3)
        return cola(np.ascontiguousarray(im), sp, x, y, max(.02, e + .012 * math.exp(-(t - t0) * 9) * math.sin((t - t0) * 40)), gi, min(1., u * 2.5) * min(1., (t1 - t) / .15))
class Cola:
    """uma peca parada na tela (entra crescendo um tico em t0)"""
    def __init__(s, sp, x, y, t0=-1., giro=0., esc=1., t1=99.): s.p = (sp, x, y, t0, giro, esc, t1)
    def __call__(s, im, t):
        sp, x, y, t0, gi, es, t1 = s.p
        if not t0 <= t <= t1: return im
        u = min(1., (t - t0) / .26) if t0 > 0 else 1.; e = 1 - (1 - u) ** 3; return cola(np.ascontiguousarray(im), sp, x, y + (1 - e) * -46, es * (1.10 - .10 * e), gi + (1 - e) * 3, min(1., u * 2.4))

PILHA = ((-228, -292, -5), (228, -300, 4), (-232, -122, 3), (226, -130, -4), (-226, 50, -3), (230, 44, 5), (-230, 222, 4), (228, 216, -5), (0, -206, 6), (4, -36, -6), (-4, 136, 4))
def pilha(anos, t_ini=-9., d=.12):
    """cheques empilhados em duas colunas (e uma fileira por cima) dentro da gaveta em pe"""
    return tuple((G_.cheque(a), PILHA[i % 11][0], PILHA[i % 11][1], PILHA[i % 11][2], t_ini + i * d) for i, a in enumerate(anos))
class GavetaV:
    """gaveta aberta vista de cima, na tela em pe: caixa de 980 x 900 e pecas que caem dentro.
    itens = [(sprite, x, y, giro, quando)], com x, y contados do meio do fundo. entra = hora em que ela e puxada (desce de cima)"""
    def __init__(s, itens=(), cx=540, cy=640, w=980, h=900, entra=None): s.g = G_._gaveta_sp(w, h); s.it, s.cx, s.cy, s.en = itens, cx, cy, entra
    def __call__(s, im, t):
        im = np.ascontiguousarray(im); dy = 0.
        if s.en is not None:
            u = min(1., max(0., (t - s.en) / .50))
            if u <= 0: return im
            dy = -((1 - u) ** 3) * 1400
        im = cola(im, s.g, s.cx, s.cy + dy, 1.)
        for sp, x, y, gi, tq in s.it:
            if t < tq: continue
            u = min(1., (t - tq) / .22) if tq > 0 else 1.; e = 1 - (1 - u) ** 3
            im = cola(im, sp, s.cx + x, s.cy - 56 + y + dy, 1.28 - .28 * e, gi + (1 - e) * 5, min(1., u * 2.2))
        return im

@functools.lru_cache(4)
def charuto_sp(w=300, h=46):
    """charuto desenhado por nos, sem marca: corpo de folha, anel vermelho e dourado"""
    m = 14; s, c = _tela0(w + 2 * m, h + 2 * m)
    g = C.LinearGradient(0, m, 0, m + h); g.add_color_stop_rgba(0, *cor('#a8713f')); g.add_color_stop_rgba(.45, *cor('#7c4c27')); g.add_color_stop_rgba(1, *cor('#4b2b15'))
    redondo(c, m, m, w, h, h / 2); c.set_source(g); c.fill(); c.save(); redondo(c, m, m, w, h, h / 2); c.clip(); c.set_line_width(1.3)
    for i in range(9): x = m + 18 + i * (w - 30) / 9; c.set_source_rgba(*cor('#3a200f', .34)); c.move_to(x, m); c.line_to(x + 20, m + h); c.stroke()
    x0 = m + w * .66; c.rectangle(x0, m, w * .11, h); c.set_source_rgba(*cor('#b3261e')); c.fill(); c.rectangle(x0, m + h * .34, w * .11, h * .32); c.set_source_rgba(*cor('#f0c75a')); c.fill()
    c.rectangle(m, m, 10, h); c.set_source_rgba(*cor('#d9d2c4', .85)); c.fill(); c.restore()          # a cinza na ponta cortada
    return som(_img0(s), 5, 6, .42)
class Charutos:
    """charutos deitados em colunas; n(t) = quantos ja estao na mesa (entram um a um)"""
    def __init__(s, n, cx=540, y0=560, cols=3, dx=322, dy=60, maxi=30, esc=1.): s.n, s.cx, s.y0, s.co, s.dx, s.dy, s.mx, s.es = n, cx, y0, cols, dx, dy, maxi, esc; s.sp = charuto_sp(); r = np.random.default_rng(9); s.g = r.uniform(-2.2, 2.2, maxi)
    def __call__(s, im, t):
        k = s.n(t) if callable(s.n) else s.n; im = np.ascontiguousarray(im)
        for i in range(int(min(s.mx, math.ceil(k)))):
            f = min(1., k - i); x = s.cx + (i % s.co - (s.co - 1) / 2) * s.dx; y = s.y0 + (i // s.co) * s.dy; im = cola(im, s.sp, x, y, s.es * (1.16 - .16 * f), float(s.g[i]), min(1., f * 1.6))
        return im
class Risco:
    """assinatura que se escreve, de (x0, y0) a (x1, y1), entre ta e tb"""
    def __init__(s, x0, y0, x1, y1, ta, tb, co=(22, 28, 74), esp=6): s.p = (x0, y0, x1, y1, ta, tb, co, esp)
    def __call__(s, im, t):
        x0, y0, x1, y1, ta, tb, co, esp = s.p
        if t <= ta: return im
        u = min(1., (t - ta) / (tb - ta)); n = max(2, int(80 * u)); k = np.linspace(0, u, n); X = x0 + (x1 - x0) * k; Y = y0 + (y1 - y0) * k + 20 * np.sin(k * 26) * np.sin(k * 3.1416) + 9 * np.sin(k * 61)
        im = np.ascontiguousarray(im); cv2.polylines(im, [np.round(np.stack([X, Y], 1) * 8).astype(np.int32)], False, co, esp, cv2.LINE_AA, 3); return im

@functools.lru_cache(4)
def folha_g(w=868, h=512):
    """o verso de uma folha de papel, sem nada escrito (do tamanho do decreto grande)"""
    m = 46; s, c = _tela0(w + 2 * m, h + 2 * m); G_._papel(c, m, m, w, h, 6, '#f1ecdf', '#b9ab8c'); return som(_img0(s), 12, 14, .42)
class Vira:
    """vira a folha: o verso (a) fecha de lado e a frente (b) abre, entre t0 e t0+d"""
    def __init__(s, a, b, x, y, t0, d=.34): s.p = (a, b, x, y, t0, d)
    def __call__(s, im, t):
        a, b, x, y, t0, d = s.p; u = min(1., max(0., (t - t0) / d)); sp = a if u < .5 else b; k = abs(1 - 2 * u); k = 1 - (1 - k) ** 2 if u >= .5 else k
        if k < .03: return im
        q = sp if k > .995 else cv2.resize(sp, (max(2, int(sp.shape[1] * k)), sp.shape[0]), interpolation=cv2.INTER_AREA); return cola(np.ascontiguousarray(im), q, x, y, 1.)

class Troca:
    """troca seca de uma peca por outra no mesmo lugar: (hora, peca), ... - vale a ultima cuja hora ja chegou.
    Serve para o papel ganhar escrita junto com a voz (o valor do cheque, por exemplo) sem a tela contar antes"""
    def __init__(s, *it): s.it = it
    def __call__(s, im, t):
        o = None
        for t0, f in s.it:
            if t >= t0: o = f
        return o(im, t) if o else im
def TV2(esq, dir_, y, ta, tb, tam=92, co='#ffffff', x=None, co2=None):
    """uma linha de texto grande em dois tempos: a esquerda entra em ta e o resto (na cor co2) so em tb, junto com a voz"""
    t = esq + ' ' + dir_; tam = min(tam, tam * _wm(y, 940, 800) / max(1., larg(t, tam))); sp = tit(t, tam, co, '#0e0d0c', FT); s2 = tit(t, tam, co2, '#0e0d0c', FT) if co2 else sp; w = sp.shape[1]
    x0 = w / 2 - larg(t, tam) / 2 + larg(esq, tam); x1 = w / 2 + larg(t, tam) / 2 - larg(dir_, tam); col = sp[..., 3].astype(np.float32).sum(0); i0, i1 = int(x0) - 2, int(x1) + 3; xs = i0 + int(np.argmin(col[i0:i1])) if i1 > i0 else int((x0 + x1) / 2)
    a, b = sp.copy(), s2.copy(); a[:, xs:] = 0; b[:, :xs] = 0; return J(Pop(a, _cx(y, x), y, ta, 99., 0., 1., 2.), Pop(b, _cx(y, x), y, tb, 99., 0., 1., 2.))
ASS = (520, 792, 884, 784)       # a linha da assinatura no decreto grande (k=1,55), com o papel em (540, 620)
@functools.lru_cache(4)
def dec_ass(k=1.0, titulo='EMBARGO TOTAL', sub='a Cuba · fevereiro de 1962'):
    """o decreto JA assinado (a assinatura faz parte do papel): e ele que volta em todo plano depois da assinatura"""
    sp = papel_g(titulo, sub, k).copy(); h, w = sp.shape[:2]; f = k / 1.55; x0, y0, x1, y1 = w / 2 + (ASS[0] - 540) * f, h / 2 + (ASS[1] - 620) * f, w / 2 + (ASS[2] - 540) * f, h / 2 + (ASS[3] - 620) * f
    u = np.linspace(0, 1, 80); X = x0 + (x1 - x0) * u; Y = y0 + (y1 - y0) * u + (20 * np.sin(u * 26) * np.sin(u * 3.1416) + 9 * np.sin(u * 61)) * f
    rgb = np.ascontiguousarray(sp[..., :3]); cv2.polylines(rgb, [np.round(np.stack([X, Y], 1) * 8).astype(np.int32)], False, (22, 28, 74), max(2, int(round(6 * f))), cv2.LINE_AA, 3); sp[..., :3] = rgb; return sp

def SELO(y, t1=99., tam=80):
    """o nome do assunto, bem evidente, ja no primeiro quadro (pedido do Tiago em 31/12/2026: "ambos precisam estar com nome bem evidente EUA e Cuba")"""
    return LV('EUA vs CUBA', y, -1., t1, tam=tam, co=AMB, de=(0, 0))
