"""Graficos so do fim do filme EUA x Cuba (aliados, Brasil e a volta, falas 120 a 160).
O mapa-mundi com o Pacifico no meio (a China de um lado, as Americas do outro), a tela em dois tempos (1898 | 2026),
o desenho que anda em cima de uma rota (aviao, navio), o taco da sinuca, as barras com hora propria e o cadeado aberto.
Todo nome daqui termina em _fim (ou e unico), para nao trombar com os graficos dos outros montadores."""
from gn import *
import gn as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})   # traz tambem os nomes com _ na frente
__all__ = ['PAC', 'BasePac', 'Metades', 'Com', 'Anda', 'taco_fim', 'barras_fim', 'TEM', 'placa_fim', 'Acende_fim', 'aneis_fim']
def TEM(i):
    """a midia com esse id ja chegou? (para o plano ter saida enquanto um pedido de foto nao e atendido)"""
    try: acha_midia(i); return True
    except FileNotFoundError: return False
# ---------------------------------------------------------------- o mundo com o Pacifico no meio
class BasePac(Base):
    """o mapa-mundi da casa (mundo.jpg) virado: longitude de 0 a 360, com o Pacifico no meio. Aceita longitude negativa (soma 360)"""
    def im(s):
        if s._im is None: q = MUN.im(); s.h, s.w = q.shape[:2]; s._im = np.ascontiguousarray(np.roll(q, -(s.w // 2), 1))
        return s._im
    def px(s, lon, lat): lo = np.asarray(lon, float); lo = np.where(lo < 0, lo + 360., lo); c = s.cx; return (lo - c[0]) / (c[2] - c[0]) * s.w, (c[3] - np.asarray(lat, float)) / (c[3] - c[1]) * s.h
PAC = BasePac('mundo.jpg', (0., -58., 360., 76.), 1., estados=0, paises=2, costa=2)
# ---------------------------------------------------------------- a tela em dois tempos
class Com:
    """uma fonte com a sobreposicao ja colada nela (para entrar inteira dentro de outra fonte: metade de tela, emenda)"""
    def __init__(s, f, ov): s.f, s.ov = f, ov
    def __call__(s, t): return s.ov(np.ascontiguousarray(s.f(t)), t)
class Metades:
    """tela dividida em pe: a esquerda o MEIO da fonte a, a direita o MEIO da fonte b (cada lado mostra o centro do seu quadro,
    nao a beirada). x(t) = onde esta a linha, de 0 a 1 (1 = so a fonte a). O que estiver ate 480 px do centro de cada fonte fica visivel"""
    def __init__(s, a, b, x, linha=(246, 242, 232), larg_=8): s.a, s.b, s.x, s.l = a, b, x, (linha, larg_)
    def __call__(s, t):
        k = int(round(min(1., max(0., s.x(t))) * W)); A = s.a(t)
        if k >= W - 2: return A
        B = s.b(t)
        if k <= 2: return B
        o = np.empty_like(A); da = (W - k) // 2; db = k // 2; o[:, :k] = A[:, da:da + k]; o[:, k:] = B[:, k - db:W - db]
        cv2.line(o, (k, 0), (k, H), (14, 13, 12), s.l[1] + 8, cv2.LINE_AA); cv2.line(o, (k, 0), (k, H), s.l[0], s.l[1], cv2.LINE_AA); return o
@functools.lru_cache(40)
def placa_fim(t, tam=120, co=AMB):
    """ano grande em placa escura (para marcar cada metade da tela)"""
    w = int(larg(t, tam) + tam * .9); h = int(tam * 1.36); m = 30; s, c = _tela(w + 2 * m, h + 2 * m); redondo(c, m, m, w, h, 12); c.set_source_rgba(*cor('#0e0d0c', .9)); c.fill_preserve(); c.set_source_rgba(*cor(co)); c.set_line_width(5); c.stroke(); tx(c, t, m + w / 2, m + h / 2 + 2, tam, co); return som(_img(s), 8, 10, .42)
# ---------------------------------------------------------------- Russia e Ucrania com a fronteira reconhecida
def _crimeia_fim(r): lo, la = r[:, 0], r[:, 1]; return lo.min() > 32. and lo.max() < 37. and la.min() > 44. and la.max() < 46.6
def aneis_fim(a3):
    """aneis de um pais, com a Crimeia do lado da Ucrania: e a fronteira reconhecida pela ONU e pelo Brasil
    (o arquivo do Natural Earth traz a peninsula como um anel solto da Russia)"""
    if a3 == 'RUS': return [r for r in pais('RUS') if not _crimeia_fim(r)]
    if a3 == 'UKR': return pais('UKR') + [r for r in pais('RUS') if _crimeia_fim(r)]
    return pais(a3)
class Acende_fim(AcendePais):
    """o AcendePais do gn, com os aneis de aneis_fim (use este quando a Russia ou a Ucrania acendem)"""
    def __call__(s, im, t):
        t0, t1, co, f, bo = s.p
        if not t0 <= t <= t1: return im
        a = min(1, (t - t0) / .4, (t1 - t) / .3); o = im.copy(); P_ = []
        for n in s.n:
            for r in aneis_fim(n):
                lo = r[:, 0]
                if lo.max() - lo.min() > 180: lo = np.where(lo < 0, lo + 360, lo)
                x, y = s.m.ll(lo, r[:, 1]); P_.append(np.round(np.stack([x, y], 1) * 8).astype(np.int32))
        cv2.fillPoly(o, P_, co, cv2.LINE_AA, 3); im = cv2.addWeighted(o, f * a, im, 1 - f * a, 0); o = im.copy(); cv2.polylines(o, P_, True, tuple(int(min(255, c + 40)) for c in co), bo, cv2.LINE_AA, 3); return cv2.addWeighted(o, a, im, 1 - a, 0)
# ---------------------------------------------------------------- o que anda em cima de uma rota
class Anda:
    """desenho pequeno (aviao, navio) que anda em cima de uma Rota do mapa, de t0 a t0+d. u1 = ate onde vai (1 = ate o fim);
    vira = o desenho gira junto com a curva (o bico do icone aponta para cima)"""
    def __init__(s, rota, sp, t0, d=1.2, t1=99., u1=1., vira=True, esc=1.): s.r, s.sp, s.p = rota, sp, (t0, d, t1, u1, vira, esc)
    def __call__(s, im, t):
        t0, d, t1, u1, vira, esc = s.p
        if not t0 <= t <= t1: return im
        X, Y = s.r._pts(t); u = sv(0, 1, (t - t0) / d) * u1; k = min(len(X) - 2, max(0, int(u * (len(X) - 1)))); ang = math.degrees(math.atan2(Y[k + 1] - Y[k], X[k + 1] - X[k])) + 90 if vira else 0.
        return cola(np.ascontiguousarray(im), s.sp, float(X[k]), float(Y[k]), esc * max(.02, min(1., (t - t0) / .15)), ang, min(1., max(0., (t1 - t) / .25)))
# ---------------------------------------------------------------- o taco da sinuca (a tacada que nao sai)
def taco_fim(ang, t0=0., bx=560, by=500, comp=520, folga=None, t1=99.):
    """taco atras da bola branca da sinuca do gn: ang(t) em graus (0 = mirando para a direita; negativo = para cima);
    folga(t) = distancia da ponta ate a bola (o taco recua e volta, sem bater)"""
    def f(c, t):
        k = sv(t0, t0 + .4, t) * (1 - sv(t1 - .3, t1, t))
        if k <= 0: return
        def d():
            g = folga(t) if folga else 50.; c.save(); c.translate(bx, by); c.rotate(math.radians(ang(t))); c.translate(-g, 0)
            c.move_to(-4, 13); c.line_to(-comp, 24); c.line_to(-comp, 40); c.line_to(-4, 21); c.close_path(); c.set_source_rgba(0, 0, 0, .30); c.fill()   # sombra no pano
            gr = C.LinearGradient(0, 0, -comp, 0); [gr.add_color_stop_rgba(p_, *cor(h)) for p_, h in ((0, '#f0dfb4'), (.55, '#d9b877'), (.56, '#5a3418'), (1, '#2e1a0c'))]
            c.move_to(0, -5); c.line_to(-comp, -11); c.line_to(-comp, 11); c.line_to(0, 5); c.close_path(); c.set_source(gr); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c')); c.set_line_width(3); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
            c.rectangle(-16, -5.6, 16, 11.2); c.set_source_rgba(*cor('#3f78b8')); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c')); c.set_line_width(2.5); c.stroke(); c.restore()
        _grupo(c, k, d, 0)
    return f
# ---------------------------------------------------------------- barras com hora separada para o nome e para o valor
def barras_fim(itens, x0=330, y0=330, w=1260, hb=110, vao=120, maxv=100., t0=0., t1=99., tam=44, d=.8):
    """barras deitadas, como gn.barras, mas o nome entra numa hora e a barra com o valor em outra (o numero so aparece quando e falado).
    itens = [(quando o nome, quando a barra, 'nome', valor, cor, 'texto do valor')]"""
    def f(c, t):
        k = sv(t0, t0 + .3, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def de():
            for i, (tr, tb, rot, v, co, vt) in enumerate(itens):
                y = y0 + i * (hb + vao); a = sv(tr, tr + .25, t)
                if a <= 0: continue
                tx(c, rot, x0, y - 32, tam, '#ffffff', FC, ali=-1, contorno='#0e0d0c', w=7, a=a); redondo(c, x0, y, w, hb, 10); c.set_source_rgba(1, 1, 1, .10 * a); c.fill()
                b = sv(tb, tb + .2, t)
                if b <= 0: continue
                u = 1 - (1 - lp(tb, tb + d, t)) ** 3; ww = max(20., w * v / maxv * u); redondo(c, x0, y, ww, hb, 10); c.set_source_rgba(*cor(co, b)); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c', b)); c.set_line_width(4); c.stroke()
                tw = larg(vt, hb * .72); dentro = ww > tw + 60; tx(c, vt, x0 + ww - 26 if dentro else x0 + ww + 24, y + hb / 2 + 1, hb * .72, TIN if dentro else co, ali=1 if dentro else -1, contorno=None if dentro else '#0e0d0c', w=8, a=min(1., u * 1.6) * b)
        _grupo(c, k, de, 20)
    return f
# ---------------------------------------------------------------- icone: cadeado aberto (liberdade), no mesmo traco dos icones do gn
def _ic_aberto_fim(c):
    redondo(c, -.42, -.02, .84, .74, .10); c.fill(); c.arc(0, -.34, .28, math.pi, TAU); c.stroke(); c.move_to(-.28, -.34); c.line_to(-.28, .02); c.stroke(); c.move_to(.28, -.34); c.line_to(.28, -.20); c.stroke()
ICS.update(aberto_fim=_ic_aberto_fim)
