"""Short 2: a cachoeira que sumiu em 14 dias. Falas: 0 sumiu, 1 Sete Quedas, 2 briga e acordo, 3 TiCo, 4 Vo Nino, 5 fecharam, 6 silencio, 7 bichos e gente, 8 a pedra que canta."""
from sh_base import *
from fg import _tela, _img
S = Short('cachoeira'); L = S.L; p, t0, t1 = L.p, L.t0, L.t1; TOT = L.dur
Q82 = F('q_1982.jpg'); OC = dict(sol=ANTIGA)
@S.plano(0, t0(1) - .14)
def some(q): return FotoF(Q82, q.dur, (.52, .40, 1.0), (.56, .44, 1.22)), J(Vert(.3, .2), T_('SUMIU EM', q.t(0, 'sumiu') - .10, 99, 130, 250, '#ffffff'), T_('14 DIAS', q.t(0, 'catorze') - .08, 99, 210, 430))
SQ = ll(-54.28, -24.06)
@S.plano(t0(1) - .14, p(1, 'Pela') - .12)
def onde(q):
    m_ = MapaSat(regiao(), (0, SQ[0], SQ[1] + 60, 900), (q.dur + .3, SQ[0], SQ[1] + 40, 520)); a = q.t(1, 'Quedas') - .3
    return m_, J(Vert(), Pino(m_, SQ, 'SETE QUEDAS', -20, -330, a, 99, AM, 56), ET('BRASIL', 830, 760, q.t(1, 'Brasil') - .08, 99, AZ, '#ffffff', 66, NE_), ET('PARAGUAI', 260, 1140, q.t(1, 'Paraguai') - .08, 99, AZ, '#ffffff', 60, NE_))
@S.plano(p(1, 'Pela') - .12, t0(2) - .14)
def maiores(q): return FotoF(Q82, q.dur, (.66, .60, 1.30), (.50, .40, 1.04)), J(Vert(.3, .2), T_('ENTRE AS MAIORES', q.t(1, 'entre') - .08, 99, 90, 260), T_('DO MUNDO', q.t(1, 'mundo') - .12, 99, 150, 410, '#ffffff'))
@S.plano(t0(2) - .14, p(2, 'Teve') - .12)
def briga(q):
    m_ = MapaSat(regiao(), (0, SQ[0], SQ[1] + 40, 520), (q.dur + .2, SQ[0], SQ[1] + 20, 330)); a = q.t(2, 'pedaco') - .25
    def area(im, t):
        u = sv(a, a + .35, t); x, y = m_.xy(SQ)
        if u <= 0: return im
        L_ = im.copy(); cv2.circle(L_, (int(x), int(y)), int(240 * u), (229, 64, 60), -1, cv2.LINE_AA); k = .32 + .10 * math.sin(t * 7); im = cv2.addWeighted(L_, k, im, 1 - k, 0); cv2.circle(im, (int(x), int(y)), int(240 * u), (255, 235, 230), 7, cv2.LINE_AA); return im
    return m_, J(area, Vert(), T_('DE QUEM É?', q.t(2, 'brigavam') - .10, 99, 140, 340, '#ffffff'))
@S.plano(p(2, 'Teve') - .12, p(2, 'Aí') - .12)
def tropa(q): return Foto(F('q_guayra2.jpg'), q.dur, (.52, .5, 1.0), (.68, .5, 1.0)), J(Vert(), T_('1965', .10, 99, 230, 320), EV_('TROPA NA ÁREA', q.t(2, 'tropa') - .08, 99, 520, 80, VM, '#ffffff', '#ffffff'))
class AcordoV:
    """folha assinada pelos dois paises; depois a energia partida ao meio"""
    def __init__(s, q): s.b = q.t(2, 'Os', 2) - .15; s.n = q.t(2, 'ninguem') - .05; s.m = q.t(2, 'energia') - .1; s.f = Fundo((44, 30, 20), (92, 62, 40), False)
    def __call__(s, t):
        def f(c, _):
            v = sv(s.b - .1, s.b + .45, t); e = 1 - (1 - min(1, max(0, t - .26) / .4)) ** 3; c.save(); c.translate(540, 690 - 250 * v + 1200 * (1 - e)); c.rotate(-.035); k = 1.12 - .34 * v; c.scale(k, k); c.rectangle(-330, -390, 676, 860); c.set_source_rgba(0, 0, 0, .28); c.fill(); c.rectangle(-345, -405, 676, 860); c.set_source_rgb(.97, .94, .86); c.fill(); texto(c, 'ATA DO IGUAÇU', -8, -310, 58, '#2a2118'); texto(c, '22 de junho de 1966', -8, -240, 38, '#5a4a38'); r = np.random.default_rng(3)
            for i in range(7): redondo(c, -285, -180 + i * 48, float(r.uniform(430, 550)), 15, 7); c.set_source_rgba(.30, .24, .18, .38); c.fill()
            for j, (x, a) in enumerate(((-280, .55), (30, 1.05))):
                n = int(60 * sv(a, a + .6, t)); c.set_source_rgb(.10, .16, .46); c.set_line_width(5)
                for i in range(n): w = i / 60; xx, yy = x + 240 * w, 245 + 34 * math.sin(w * 21 + j) * math.exp(-w * 1.2) - 16 * w; (c.line_to if i else c.move_to)(xx, yy)
                c.stroke(); c.rectangle(x, 300, 250, 3); c.set_source_rgb(.3, .25, .2); c.fill(); texto(c, ('Brasil', 'Paraguai')[j], x + 125, 338, 34, '#2a2118')
            c.restore()
            if v > 0:
                R_ = 225; X, Y = 540, 1010; m_ = sv(s.m, s.m + .35, t) * 30
                for a0, co, dx in ((math.pi / 2, '#2f9e5b', -1), (-math.pi / 2, '#d8433b', 1)): c.move_to(X + dx * m_, Y); c.arc(X + dx * m_, Y, R_ * v, a0, a0 + math.pi); c.close_path(); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(8); c.stroke(); texto(c, '50%', X + dx * (m_ + R_ * .47), Y, 74 * v + .1, '#ffffff')
                texto(c, 'BRASIL', 165, Y, 44 * v + .1, '#ffffff'); texto(c, 'PARAGUAI', 932, Y, 40 * v + .1, '#ffffff')
        return Anim(f)(s.f(t), t)
@S.plano(p(2, 'Aí') - .12, t0(3) - .16)
def acordo(q): return AcordoV(q), None
@S.plano(t0(3) - .16, t0(4) - .20)
def tico(q): return toonV('v_tico2'), None
@S.plano(t0(4) - .20, t0(5) - .14)
def nino(q): return toonV('v_nino'), None
@S.plano(t0(5) - .14, p(5, 'agua') - .34)
def fecharam(q): return Borra(Foto(F('q_guayra3.jpg'), q.dur, (.60, .5, 1.0), (.72, .5, 1.05)), 1.4, .72), J(Vert(), Pop(G.folha('OUTUBRO', '13', '1982'), 540, 640, .12, 99, -2, 1.75))
@S.plano(p(5, 'agua') - .34, t0(6) - .20)
def sobe(q): return can(C3((0, (36, 44, 128), (-62, 4, -40), 54), (q.dur + .1, (32, 48, 120), (-62, 10, -40), 53)), lambda t: -7 + 33 * sv(.05, q.dur, t), com_ponte=False, sol=ANTIGA, barro=.35, raio=320, vel=.6), Vert()
class CalaV:
    """Sete Quedas perde a cor e some debaixo da agua escura"""
    def __init__(s, q): s.f = FotoF(Q82, q.dur, (.52, .40, 1.0), (.54, .46, 1.18)); s.a = q.t(6, 'parou'); s.z = q.dur; s.ag = fundo_azul((10, 26, 34), (4, 10, 16), False)
    def __call__(s, t):
        im = s.f(t); c = sv(.2, s.a + 1.0, t); gz = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB); im = cv2.addWeighted(im, 1 - .85 * c, gz, .85 * c, 0); u = sv(s.a - .9, s.z - .45, t); y = int(H * (.90 - .93 * u)) if u > 0 else H + 50; xs = np.arange(W); o = im.copy(); L_ = (y + 9 * np.sin(xs * .014 + t * 1.6) + 5 * np.sin(xs * .035 - t * 2.3)).astype(int); Y = np.arange(H)[:, None]; M_ = Y >= L_[None]; q = cv2.addWeighted(cv2.resize(cv2.GaussianBlur(cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 1.6), (W, H)), .20, s.ag, .92, 0); o[M_] = q[M_]; b = np.abs(Y - L_[None]) < 4; o[b] = (170, 200, 205); return o
@S.plano(t0(6) - .20, t0(7) - .30)
def cala(q): d = q.t(6, 'dias'); return CalaV(q), J(Conta(lambda t: 2 + 12 * sv(.1, d, t), 540, 300, .05, q.t(6, 'fazer') - .1, 230, sub='DIAS', subtam=.36, fmt=lambda n: str(int(round(n)))))
@S.plano(t0(7) - .30, p(7, 'cerca') - .30)
def bichos(q): a = q.t(7, 'mais') - .1; return c_barcos(q, C3((0, (-9.5, 5.4, 20), (2.4, .3, -8), 50), (q.dur + .1, (-8, 4.8, 18.5), (2.0, .3, -7), 49))), J(Vert(), Conta(conta_ate(0, 36000, a, a + 1.2), 540, 330, a, 99, 205, sub='ANIMAIS RESGATADOS', fmt=lambda n: f'+{int(round(n / 100) * 100):,}'.replace(',', '.'), subtam=.29))
@S.plano(p(7, 'cerca') - .30, t0(8) - .20)
def gente(q): return can(C3((0, (-60, 40, 128), (-122, 17, 34), 50), (q.dur + .1, (-66, 37, 116), (-122, 17, 34), 49)), lambda t: 12.5 + 7.5 * sv(0, q.dur, t), 'ocaso', vila=True, com_ponte=False, extra=lambda t, x: poe_casas(t), barro=.45, vel=.5, sombra=(-115, 15, 40), raio=170), J(Vert(), SerioV('40 mil pessoas', 'deixaram casa, roça, escola, igreja', q.t(7, 'quarenta') - .12))
def SerioV(a, b, t0_): s, c = _tela(1080, 330); texto(c, a, 540, 90, 118, '#ffffff'); texto(c, b, 540, 205, 48, '#d8dfef'); return Fica(sombra2(_img(s), dy=4, s=12, f=.8), 540, 400, t0_, 99)
@S.plano(t0(8) - .20, p(8, 'Um') - .12)
def itaipu(q): return Foto(F('f_aerea2013.jpg'), q.dur, (.42, .5, 1.0), (.34, .46, 1.16)), J(Vert(), T_('ITAIPU', q.t(8, 'Itaipu') - .10, 99, 230, 360))
@S.plano(p(8, 'Um') - .12, TOT)
def canta(q): b = q.t(8, 'canta') - .02; return pedra(C3((0, (-26, 33, 100), (0, 3.0, 4), 52), (q.dur + .1, (-17, 27, 84), (0, 3.0, 4), 50))), J(Ondas([b, b + .42, b + .84]), Vert(), T_('A PEDRA', q.t(8, 'a', 1) - .02 if False else q.t(8, 'pedra') - .12, 99, 142, 330), T_('QUE CANTA', q.t(8, 'canta') - .12, 99, 142, 480))
if __name__ == '__main__': roda(S)
