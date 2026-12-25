"""Short 1: por que Itaipu nao fecha a porta. Falas: 0 a pe, 1 vinte e nove metros, 2 muro, 3 piscinas, 4 doze horas, 5 TiCo, 6 Polly, 7 escolhe a hora, 8 de dia."""
from sh_base import *
S = Short('porta'); L = S.L; p, t0, t1 = L.p, L.t0, L.t1; TOT = L.dur
@S.plano(0, t0(1) - .12)
def povo(q):
    gen = [(-6.5 + 2.0 * i + .7 * math.sin(i * 2.1), 5.2 + 3.4 * math.sin(i * 1.7), i) for i in range(7)]
    def ex(t, x):
        for a, z, i in gen: xx = a + 1.22 * x; Ca.gente(t, i, xx, float(Ca.leito(np.array(xx), np.array(z))) + .05, z, 90 + 5 * math.sin(i), .86 * x + i * .37)
    return can(C3((0, (-10, .3, 27), (-1, -1.6, 0), 52), (q.dur + .1, (-5, -.2, 24), (3.0, -1.6, 0), 50)), -8., extra=ex, sol=MANSO, perto=True, barro=.2, sombra=(0, -4, 0), raio=80), J(Vert(), T_('2021', -.3, 99, 210, 330), EV_('DAVA PARA ATRAVESSAR A PÉ', q.t(0, 'atravessar') - .10, 99, 505, 58))
SOBE = (p(1, 'chegou') - .05, p(1, 'predio') + .30)
@S.plano(t0(1) - .12, p(1, 'Só') - .10)
def predio(q):
    a, b = SOBE[0] - q.a, SOBE[1] - q.a; niv = lambda x: -7.8 + 29.3 * sv(a, b, x); cam = C3((0, (-38, 18, 94), (0, 9, -6), 50), (a + .6 * (b - a), (-35, 26, 90), (0, 13, -6), 50), (q.dur + .1, (-30, 33, 84), (0, 15, -6), 49))
    return can(cam, niv, extra=lambda t, x: t.poe(g('predio', Ca.predio), T(0, -7.6, -8) @ R('y', -24)), sol=MANSO, com_ponte=False, barro=lambda x: .3 + .5 * sv(a, b, x), perto=True, sombra=(0, 4, 0), raio=150), J(Vert(), Conta(lambda t: 29 * sv(a, b, t), 540, 340, a + .10, 99, 230, sub='METROS ACIMA', subtam=.29, fmt=lambda n: f'+{int(round(n))}'), EV_('10 ANDARES', q.t(1, 'dez', 2) - .05, 99, 652, 80, AM, giro=1.5))
@S.plano(p(1, 'Só') - .10, t0(2) - .14)
def ponte(q): return Foto(F('i_3_DJI_20261221103509_0315_D.jpg'), q.dur, (.50, .55, 1.0), (.50, .60, 1.12)), J(Vert(), T_('SÓ DE ÁGUA', q.t(1, 'agua') - .12, 99, 140, 380, '#ffffff'))
@S.plano(t0(2) - .14, p(2, 'Então') - .12)
def muro(q): return usi(C3((0, (300, 62, 700), (-70, 66, 40), 56), (q.dur + .1, (130, 50, 440), (-90, 74, 40), 56))), Vert()
@S.plano(p(2, 'Então') - .12, t0(3) - .14)
def fecha(q): return Foto(F(I6 + '.jpg'), q.dur, (.50, .50, 1.0), (.45, .52, 1.22)), J(Vert(), T_('POR QUE NÃO', q.t(2, 'por') - .10, 99, 126, 330, '#ffffff'), T_('FECHA A PORTA?', q.t(2, 'fecha') - .10, 99, 104, 478))
@S.plano(t0(3) - .14, p(3, 'São') - .12)
def trinta(q): a = q.t(3, 'trinta') - .1; return sat('vf_2026-12-17', (0, 915, 330, 470), (q.dur, 925, 330, 640), ganho=1.12), J(Vert(), Conta(conta_ate(0, 30000, a, a + 1.3), 540, 330, a, 99, 215, sub='metros cúbicos', subtam=.32), EV_('POR SEGUNDO', q.t(3, 'segundo') - .12, 99, 640, 88, VM, '#ffffff', '#ffffff'))
@S.plano(p(3, 'São') - .12, t0(4) - .14)
def piscinas(q): b = q.t(3, 'piscinas') - .02; b -= math.floor(b / 1.) if b > 1 else 0; return c_piscinas(q, b % 1. + .0, C3((0, (-120, 330, -640), (-60, 118, -170), 58), (q.dur + .1, (-105, 300, -590), (-60, 120, -170), 57)), k0=-1), J(Vert(), T_('12 PISCINAS', q.t(3, 'doze') - .08, 99, 142, 330), EV_('A CADA SEGUNDO', q.t(3, 'cada') - .10, 99, 500, 80, VM, '#ffffff', '#ffffff'))
class CorteV:
    """perfil da barragem em pe: o lago sobe ate a folga acabar"""
    def __init__(s, n, tr): s.n, s.tr = n, tr; s.bg = fundo_azul((12, 20, 52), (36, 60, 116), False)
    Y = staticmethod(lambda m_: 1010 - m_ * 250.)
    def __call__(s, t):
        def f(c, _):
            y = s.Y(s.n(t)); X = 700; on = lambda x: 5 * math.sin(x * .020 + t * 2.2) + 3 * math.sin(x * .047 - t * 3.1); k = C.LinearGradient(0, y, 0, H); k.add_color_stop_rgb(0, .78, .47, .27); k.add_color_stop_rgb(1, .36, .18, .10); c.move_to(0, H); c.line_to(0, y); [c.line_to(x, y + on(x)) for x in range(0, X + 21, 20)]; c.line_to(X + 20, H); c.close_path(); c.set_source(k); c.fill(); c.set_line_width(7); c.set_source_rgba(1, .90, .76, .95); [(c.line_to if x else c.move_to)(x, y + on(x)) for x in range(0, X + 1, 20)]; c.stroke()
            c.move_to(X, H); c.line_to(X, 690); c.line_to(X + 96, 690); c.line_to(X + 96, 770); c.line_to(1080, 1420); c.line_to(1080, H); c.close_path(); k = C.LinearGradient(X, 0, 1080, 0); k.add_color_stop_rgb(0, .58, .55, .50); k.add_color_stop_rgb(1, .36, .33, .30); c.set_source(k); c.fill_preserve(); c.set_source_rgb(.10, .10, .18); c.set_line_width(6); c.stroke(); c.save(); c.move_to(X, H); c.line_to(X, 690); c.line_to(X + 96, 690); c.line_to(X + 96, 770); c.line_to(1080, 1420); c.line_to(1080, H); c.close_path(); c.clip(); c.set_line_width(3); c.set_source_rgba(0, 0, 0, .14); [(c.move_to(X, yy), c.line_to(1080, yy), c.stroke()) for yy in range(770, H, 84)]; c.restore()
            c.rectangle(560, 640, 92, 560); c.set_source_rgba(1, 1, 1, .95); c.fill_preserve(); c.set_source_rgb(.10, .13, .30); c.set_line_width(4); c.stroke()
            for i in range(0, 23): yy = 660 + i * 25; gr = i % 5 == 0; c.set_line_width(5 if gr else 2.5); c.move_to(652, yy); c.line_to(652 - (52 if gr else 26), yy); c.stroke()
            c.move_to(540, y); c.line_to(490, y - 27); c.line_to(490, y + 27); c.close_path(); c.set_source_rgb(1, .78, .18); c.fill()
            for i in range(3): u = (t * .8 + i / 3) % 1; x = 20 + 260 * u; c.set_source_rgba(1, .93, .80, min(1, 4 * u, 4 * (1 - u))); c.set_line_width(22); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); yy = y + 120; c.move_to(x, yy); c.line_to(x + 110, yy); c.stroke(); c.move_to(x + 66, yy - 42); c.line_to(x + 112, yy); c.line_to(x + 66, yy + 42); c.stroke()
            for (a, m_, tx) in s.tr:
                v = lp(a, a + .4, t)
                if v > 0: yy = s.Y(m_); c.set_dash([26, 16]); c.set_line_width(7); c.set_source_rgba(1, .80, .18, v); c.move_to(30, yy); c.line_to(30 + 670 * v, yy); c.stroke(); c.set_dash([])
        return Anim(f)(s.bg.copy(), t)
@S.plano(t0(4) - .14, t0(5) - .16)
def lago(q):
    a, b = q.t(4, 'subiria') - .1, q.t(4, 'horas') + .25; fo = q.t(4, 'folga') - .1; n = lambda t: 1.0 * sv(a, b, t); hr = lambda t: 12 * sv(a, b, t)
    return CorteV(n, [(fo, 1.02, '')]), J(Vert(.2, .2), Anim(lambda c, t: relogio(c, 250, 370, 150, hr(t)), 0), Conta(lambda t: hr(t), 640, 330, a + .30 * (b - a), 99, 190, sub='HORAS', subtam=.36), EV_('+1 METRO', q.t(4, 'metro') - .08, fo - .05, 640, 70, x=280, giro=0), EV_('ACABOU A FOLGA', q.t(4, 'quase') - .05, 99, 640, 46, VM, '#ffffff', '#ffffff', x=290, giro=0))
@S.plano(t0(5) - .16, t0(6) - .20)
def tico(q): return toonV('v_tico1'), None
@S.plano(t0(6) - .20, t0(7) - .12)
def polly(q): return toonV('v_polly'), None
@S.plano(t0(7) - .12, p(7, 'Ela', 2) - .10)
def nao(q): return Foto(F('i_0_20261216WB-13-scaled.jpg'), q.dur, (.50, .50, 1.0), (.50, .54, 1.14)), J(Vert(), T_('NÃO SEGURA', q.t(7, 'nao') - .06, 99, 128, 360, '#ffffff'))
def comportas(q, h, v, *k, **kk): return usi_hora(C3(*k), h, vaz=lambda t: (0, v(t), v(t)), gates=GF(lambda i, t: v(t) if i >= 4 else 0.), nev=lambda t: .85 * v(t), ac=dict(ksol=1., kceu=.9, ks=.6), **kk)
@S.plano(p(7, 'Ela', 2) - .10, t0(8) - .14)
def hora(q): h = lambda t: 5.3 + 2.7 * sv(0, q.dur, t); v = lambda t: sv(q.dur * .35, q.dur - .1, t); return comportas(q, h, v, (0, (-560, 165, 640), (-870, 84, 130), 54), (q.dur + .1, (-590, 158, 600), (-870, 84, 130), 53)), J(Vert(), T_('ELA ESCOLHE', q.t(7, 'escolhe') - .08, 99, 132, 330), T_('A HORA', q.t(7, 'hora') - .10, 99, 170, 490))
@S.plano(t0(8) - .14, p(8, 'Para') - .12)
def dia_(q): return Foto(F(I6 + '.jpg'), q.dur, (.44, .56, 1.25), (.48, .50, 1.02)), J(Vert(), Anim(lambda c, t: sol(c, 540, 360, 120, t), 0), EV_('SOLTA DE DIA', q.t(8, 'dia') - .15, 99, 590, 84))
def sol(c, x, y, r, t):
    e = max(.02, min(1, t / .25)); c.save(); c.translate(x, y); c.scale(e, e); c.rotate(t * .25); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(20); c.set_source_rgb(1, .80, .20)
    for i in range(12): a = i * TAU / 12; c.move_to(r * 1.0 * math.cos(a), r * 1.0 * math.sin(a)); c.line_to(r * 1.32 * math.cos(a), r * 1.32 * math.sin(a)); c.stroke()
    c.arc(0, 0, r * .74, 0, TAU); c.fill_preserve(); c.set_source_rgb(.10, .12, .30); c.set_line_width(7); c.stroke(); c.restore()
@S.plano(p(8, 'Para') - .12, TOT)
def noite(q): return can(C3((0, (-58, 31, 118), (-121, 18.5, 24), 50), (q.dur + .1, (-70, 26, 92), (-122, 19, 24), 47)), 9.5, 'noite', vila=True, extra=lambda t, x: poe_casas(t, 1.), barro=.6, vel=1.1, sombra=(-115, 15, 40), raio=170), Vert(.25, .25)
if __name__ == '__main__': roda(S)
