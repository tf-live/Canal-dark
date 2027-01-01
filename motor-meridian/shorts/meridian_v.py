"""Pecas em pe dos Shorts do Projeto Meridian (os oito dias; o Brasil nisso).
Kit em pe (base_v, pecas_v) + as pecas do filme grande (gn, gm), em 1080x1920.
Regra destes Shorts: nenhuma foto de pessoa. So predio, foguete, cidade, mapa e desenho nosso."""
from pecas_v import *
import gn as G_
import gm as GM
import graficos as GR
import fb as _FB
import cairocffi as C
from camadas import _tela as _tela0, _img as _img0

MID = _FB.MID; GOV = EUA; VERDE = '#2f8f5b'; T_VD = hexrgb(VERDE); T_AM = hexrgb(AMB)
GOI = Base('mapa_goias.jpg', (-56, -20, -40, -8), 1., estados=3, paises=3, costa=2)
def MAPA(base, q, k0, k1, esc=.10): return Mapa(base, (0, *k0), (q.dur, *k1), escuro=esc)
MESA = lambda tom='cinza': Mesa(tom, (.5, .42), .9)
def FF(arq, q, de=(.5, .5, 1.), para=(.5, .5, 1.08), y0=420, y1=1200, **k):
    """foto deitada na tela em pe: faixa nitida no meio, o resto e ela mesma fora de foco"""
    return FotoF(f'{MID}/{arq}.jpg', q.dur, de, para, y0=y0, y1=y1, **k)
def BO(arq, q, e=.46, s=8., z=(1.02, 1.10), c=(.5, .5)):
    """foto fora de foco e escura, cobrindo a tela em pe (fundo de texto)"""
    return Borra(Foto(f'{MID}/{arq}.jpg', q.dur, (*c, z[0]), (*c, z[1])), s, e)

# Abaixo de y=880 a direita da tela e dos botoes do Shorts: centro em 520 e ate 830 px de largura (como a legenda do kit).
_cx = lambda y, x: x if x is not None else (520 if y > 880 else 540)
_wm = lambda y, alto, baixo: baixo if y > 880 else alto
def LV(t, y, t0, t1=99., sub='', tam=58, co=AMB, x=None, claro=False, de=(-60, 0), ts=.52):
    """letreiro do filme, cabendo na tela em pe"""
    return Pousa(letreiro(t, sub, tam, co, claro, ts, wmax=_wm(y, 880, 760)), _cx(y, x), y, t0, t1, 0., de, 1., .28, .6)
def TV(t, y, t0, t1=99., tam=150, co='#ffffff', x=None, giro=0., wmax=None):
    """texto grande solto, cabendo na tela em pe"""
    tam = min(tam, tam * (wmax or _wm(y, 940, 800)) / max(1., max(larg(l, tam) for l in t.split('\n')))); return Pop(tit(t, tam, co, '#0e0d0c', FT), _cx(y, x), y, t0, t1, giro, 1., 2.)
def CV(t, y, t0, tam=96, giro=-4., x=None, co=VRM, t1=99., sub=''):
    """carimbo de tinta, cabendo na tela em pe"""
    tam = min(tam, tam * _wm(y, 860, 760) / max(1., larg(t, tam) + tam * .9)); return BateV(selo_tinta(t, tam, co, sub), _cx(y, x), y, t0, t1, giro)
def CVF(t, y, tam=96, giro=-4., x=None, co=VRM, esc=1., sub='', ref=None):
    """o mesmo carimbo de CV, ja batido e parado: o papel que volta a aparecer continua carimbado. ref = o y do carimbo original, que decide o tamanho"""
    r = y if ref is None else ref; tam = min(tam, tam * _wm(r, 860, 760) / max(1., larg(t, tam) + tam * .9)); return Cola(selo_tinta(t, tam, co, sub), _cx(y, x), y, -1., giro, esc)
class BateV(Bate):
    """carimbo na tela em pe: desce de grande para o tamanho, mas sem passar da borda em nenhum quadro"""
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
class Troca:
    """troca seca de uma peca por outra no mesmo lugar: (hora, peca), ... - vale a ultima cuja hora ja chegou"""
    def __init__(s, *it): s.it = it
    def __call__(s, im, t):
        o = None
        for t0, f in s.it:
            if t >= t0: o = f
        return o(im, t) if o else im

def SELO(y=150, t1=99., tam=76, sub=''):
    """o nome do assunto, bem evidente, ja no primeiro quadro (pedido do Tiago nos Shorts de Cuba: "ambos precisam estar com nome bem evidente")"""
    return LV('MUSK NO PENTÁGONO', y, -1., t1, sub=sub, tam=tam, co=AMB, de=(0, 0), ts=.46)
def DIA(mes, d, pe, x, y, t0, t1=99., esc=1.5, giro=0., faixa='#e5403c'):
    """folhinha de calendario"""
    return Pop(GR.folha(mes, str(d), pe, faixa), x, y, t0, t1, giro, esc)
def DIAF(mes, d, pe, x, y, esc=1., giro=0., faixa='#e5403c', t0=-1.):
    """folhinha que ja esta na mesa (nao pula de novo no plano seguinte)"""
    return Cola(GR.folha(mes, str(d), pe, faixa), x, y, t0, giro, esc)
def ICO(nome, x, y, t0, tam=190, co=TIN, fundo=PAP, t1=99.): return Pop(icone(nome, tam, co, fundo), x, y, t0, t1, 0., 1., 2.)
@functools.lru_cache(8)
def doc(titulo='ACORDO', sub='compras experimentais', linhas=('Pentágono e SpaceX', '', ''), w=600, tam=82): return GM.folha(titulo, linhas, w=w, tam=tam, sub=sub)

def plateia(sobe, t0=0., t1=99., x=540, y=760, cols=7, lin=4, dx=132, dy=118, tam=50, quem=(1, 3), co=AMB):
    """a plateia sentada (bonecos pequenos, cinza) e UM que fica de pe na hora `sobe` (cresce e sobe um tico).
    Desenho nosso: nao e retrato de ninguem"""
    def bon(c, cx, cy, e, co_):
        c.save(); c.translate(cx, cy); c.scale(e, e); c.set_source_rgba(*cor('#0e0d0c')); c.arc(0, -.42, .30, 0, 2 * math.pi); c.fill(); c.move_to(-.52, .78); c.curve_to(-.52, -.02, .52, -.02, .52, .78); c.close_path(); c.fill()
        c.set_source_rgba(*cor(co_)); GM._ic_pessoa(c); c.restore()
    pos = lambda r, i: (x + (i - (cols - 1) / 2) * dx + ((r % 2) - .5) * dx / 2, y + r * dy)
    def f(c, t):
        k = sv(t0, t0 + .3, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            u = sv(sobe, sobe + .40, t)
            for r in range(lin):
                for i in range(cols):
                    if (r, i) != quem: bon(c, *pos(r, i), tam, '#5b5446')
            px, py = pos(*quem); bon(c, px, py - 84 * u, tam * (1 + 1.25 * u), co if u > .5 else '#8d8778')
        G_._grupo(c, k, d, 24)
    return f
class Sats:
    """satelites passando em fila: pontinhos claros com um rastro curto. Desenho nosso (nao e a posicao real de nenhum satelite)"""
    def __init__(s, filas=((330, 0.), (560, 300.), (800, 620.)), n=7, vao=92, vel=120., ang=-13., t0=0., t1=99., co=(255, 244, 214), ini=0.):
        """ini = quanto tempo a fila ja vinha andando (para nao pular de um plano para o outro)"""
        s.p = (t0, t1, vel, math.radians(ang), co, n, vao); s.f = filas; s.ini = ini
    def __call__(s, im, t):
        t0, t1, vel, an, co, n, vao = s.p
        if not t0 <= t <= t1: return im
        im = np.ascontiguousarray(im); a = min(1., (t - t0) / .4, (t1 - t) / .3); o = im.copy(); dx, dy = math.cos(an), math.sin(an); q = lambda x, y: (int(x * 16), int(y * 16))
        for y0, fase in s.f:
            for i in range(n):
                d = (fase + vel * (t + s.ini) + i * vao) % 1900 - 400; x, y = d * dx + 100, y0 + d * dy + 160
                cv2.line(o, q(x - 58 * dx, y - 58 * dy), q(x, y), tuple(int(c * .62) for c in co), 5, cv2.LINE_AA, 4); cv2.circle(o, q(x, y), int(9 * 16), (14, 13, 12), -1, cv2.LINE_AA, 4); cv2.circle(o, q(x, y), int(6.5 * 16), co, -1, cv2.LINE_AA, 4)
        return cv2.addWeighted(o, a, im, 1 - a, 0)
class Fatia:
    """a barra do teto do acordo com a fatia da primeira fase acesa na ponta: a fatia tem o tamanho certo (frac do comprimento)"""
    def __init__(s, t0, ta, frac, x0=110, x1=930, y=900, h=70, t1=99.): s.p = (t0, ta, frac, x0, x1, y, h, t1)
    def __call__(s, im, t):
        t0, ta, fr, x0, x1, y, h, t1 = s.p
        if not t0 <= t <= t1: return im
        im = np.ascontiguousarray(im); u = sv(t0, t0 + .45, t); o = im.copy(); xf = x0 + (x1 - x0) * u; q = lambda x, yy: (int(x * 16), int(yy * 16))
        cv2.rectangle(o, q(x0 - 5, y - 5), q(xf + 5, y + h + 5), (14, 13, 12), -1, cv2.LINE_AA, 4); cv2.rectangle(o, q(x0, y), q(xf, y + h), (120, 114, 100), -1, cv2.LINE_AA, 4)
        if t >= ta: w = max(7., (x1 - x0) * fr); cv2.rectangle(o, q(x0, y - 12), q(x0 + w, y + h + 12), T_AM, -1, cv2.LINE_AA, 4)
        return o
def podio(t0, tb, t1=99., x=540, y=1010, w=330, h1=430, h2=300):
    """dois degraus de podio: o 1o (cinza-azulado) e o 2o (verde). So a ordem: as alturas nao sao medida de nada"""
    def f(c, t):
        k = sv(t0, t0 + .3, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            for i, (cx, hh, co_, ti) in enumerate(((x - w / 2 - 14, h1, GOV, t0), (x + w / 2 + 14, h2, VERDE, tb))):
                u = sv(ti, ti + .40, t)
                if u <= 0: continue
                redondo(c, cx - w / 2 - 6, y - hh * u - 6, w + 12, hh * u + 12, 12); c.set_source_rgba(*cor('#0e0d0c')); c.fill(); redondo(c, cx - w / 2, y - hh * u, w, hh * u, 8); c.set_source_rgba(*cor(co_)); c.fill()
        G_._grupo(c, k, d, 24)
    return f
