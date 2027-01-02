"""Pecas em pe dos Shorts de EUA vs IRA (a bomba; as datas; o bolso).
Kit em pe (base_v, pecas_v) + as pecas do filme grande (gn, gm), em 1080x1920.
Regra destes Shorts: nenhuma foto de pessoa. So predio, foguete, cidade, mapa e desenho nosso."""
from pecas_v import *
import gn as G_
import gm as GM
import graficos as GR
import fb as _FB
import cairocffi as C
from camadas import _tela as _tela0, _img as _img0

MID = _FB.MID; GOV = EUA; IRA_, ISR = CUB, '#d8d2c0'; VERDE = '#2f8f5b'; T_VD = hexrgb(VERDE); T_AM = hexrgb(AMB)
HOR = Base('mapa_ormuz.jpg', (50, 22, 62, 31), 1., estados=0, paises=4, costa=3); ORI = Base('mapa_oriente.jpg', (24, 10, 70, 44), 1., estados=0, paises=4, costa=3); IRAB = Base('mapa_ira.jpg', (40, 22, 66, 42), 1., estados=0, paises=4, costa=3)
CID.update(farsi=(50.17, 27.99))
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
    return LV('EUA vs IRÃ', y, -1., t1, sub=sub, tam=tam, co=AMB, de=(0, 0), ts=.46)
def DIA(mes, d, pe, x, y, t0, t1=99., esc=1.5, giro=0., faixa='#e5403c'):
    """folhinha de calendario"""
    return Pop(GR.folha(mes, str(d), pe, faixa), x, y, t0, t1, giro, esc)
def DIAF(mes, d, pe, x, y, esc=1., giro=0., faixa='#e5403c', t0=-1.):
    """folhinha que ja esta na mesa (nao pula de novo no plano seguinte)"""
    return Cola(GR.folha(mes, str(d), pe, faixa), x, y, t0, giro, esc)
def ICO(nome, x, y, t0, tam=190, co=TIN, fundo=PAP, t1=99.): return Pop(icone(nome, tam, co, fundo), x, y, t0, t1, 0., 1., 2.)
@functools.lru_cache(8)
def doc(titulo='ACORDO', sub='compras experimentais', linhas=('Pentágono e SpaceX', '', ''), w=600, tam=82): return GM.folha(titulo, linhas, w=w, tam=tam, sub=sub)


class VF:
    """video deitado na tela em pe: faixa nitida (z = quanto a faixa cresce) e, em volta, ele mesmo escuro e fora de foco. yc = altura do meio da faixa"""
    def __init__(s, arq, ini, q, vel=1., z=1.3, yc=800, cx=.5, brilho=1., corta=0, corta_pe=0):
        """corta = quantos pontos do alto da faixa ficam de fora (codigo de tempo, selo)"""
        s.v = B.Video(arq, ini, q.dur, vel, (.5, .5, 1.), larg=1280); s.p = (z, yc, cx, brilho, corta, corta_pe)
    def __call__(s, t):
        z, yc, cx, br, ct, cb = s.p; s.v(t); im = s.v.q; h, w = im.shape[:2]; e = W / w * z; hb = int(h * e); f = cv2.resize(cv2.GaussianBlur(cv2.resize(im[:, int(w * .30):int(w * .70)], (W // 12, H // 12), interpolation=cv2.INTER_AREA), (0, 0), 6), (W, H), interpolation=cv2.INTER_CUBIC)
        f = cv2.convertScaleAbs(f, alpha=.42); M_ = np.float32([[e, 0, W / 2 - cx * w * e], [0, e, yc - .5 * h * e]]); o = cv2.warpAffine(im, M_, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        y = np.arange(H, dtype=np.float32); k = np.clip(np.minimum(y - (yc - hb / 2 + ct), yc + hb / 2 - cb - y) / 70, 0, 1)[:, None, None]; r = f * (1 - k) + o * k
        return np.clip(r * br, 0, 255).astype(np.uint8)
def VC(arq, ini, q, vel=1., rec=(.5, .5, 1.), **k):
    """video enchendo a tela em pe (corta os lados)"""
    return B.Video(arq, ini, q.dur, vel, rec, **k)
class Pas:
    """corte seco entre fundos dentro do mesmo plano: (hora, fundo), ... cada fundo comeca no seu zero"""
    def __init__(s, *it): s.it = it
    def __call__(s, t):
        a, f = [x for x in s.it if t >= x[0] - 1e-6][-1] if t >= s.it[0][0] else s.it[0]; return f(t - a)
def CARI(y=300, quando='1º JAN 2027', sub='filmagem do Comando Central dos EUA', t0=-1., t1=99., co=AMB): return LV(quando, y, t0, t1, sub=sub, tam=66, co=co, ts=.50, de=(0, 0))
class PinoMapa:
    """ponto preso ao mapa com o nome num letreiro, na tela em pe"""
    def __init__(s, m, onde, tx, t0, t1=99., dx=0, dy=-150, tam=54): s.m, s.o, s.t0, s.t1 = m, CID[onde] if isinstance(onde, str) else onde, t0, t1; s.p = Pin(m, s.o, tx, dx, dy, t0, t1, tam=tam)
    def __call__(s, im, t): return s.p(im, t) if s.t0 <= t <= s.t1 else im
def bolas(ta, tb, x=520, y=640):
    """a forca de cada bomba em area: 11 toneladas de TNT (MOAB) contra 15 mil (Hiroshima). Area do circulo na proporcao certa (raio x 36,9)"""
    def f(c, t):
        R = 290; r = R / math.sqrt(15000 / 11); u = sv(ta, ta + .6, t); v = sv(tb - .2, tb + .2, t)
        if u > 0: c.arc(x, y, R * u, 0, 2 * math.pi); c.set_source_rgba(*cor('#c9482f', .92)); c.fill()
        c.arc(x, y + 0, r + 1, 0, 2 * math.pi); c.set_source_rgba(*cor('#ffd02e', max(u, .0))); c.fill()
        if v > 0:
            c.set_source_rgba(*cor('#ffffff', v)); c.set_line_width(5); c.move_to(x + r + 8, y - 8); c.line_to(x + 150, y - 120); c.stroke(); GR_txt(c, 'MOAB', x + 160, y - 128, 54, v)
    return f
def GR_txt(c, s, x, y, tam, a): c.select_font_face('Anton'); c.set_font_size(tam); c.move_to(x, y); c.text_path(s); c.set_source_rgba(*cor('#0e0d0c', a)); c.set_line_width(12); c.stroke_preserve(); c.set_source_rgba(*cor('#ffd02e', a)); c.fill()
