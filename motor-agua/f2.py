"""Filme da cheia, cenas 7 a 12."""
from f1 import *
import f1
from f1 import _tit, _esq, _dir, _liso, _tela, _img
QF = lambda t: qd(t) / FPS
def serio(l1, l2, x, y, t0, t1=99., tam=130):
    """numero grande e sobrio, sem pulo: para falar de gente que sofreu"""
    s, c = _tela(1500, int(tam * 2.4)); texto(c, l1, 750, tam * .75, tam, '#ffffff'); texto(c, l2, 750, tam * 1.62, int(tam * .40), '#d8dfef', C.FONT_WEIGHT_NORMAL); return Fica(sombra2(_img(s), dy=4, s=12, f=.8), x, y, t0, t1)
# ================================================================ 7. A VIRADA: UM RIO TRAVA O OUTRO
@plano(t0(40) - .30, p(40, 'So') - .12)
def f_briga(q): return usi(C3((0, (-500, 70, 1150), (-330, 62, 60), 48), (q.dur + .1, (-480, 60, 950), (-330, 64, 60), 48))), None
@plano(p(40, 'So') - .12, t0(41) - .20)
def f_vira(q): return usi(C3((0, (-330, 150, -120), (-400, 90, 600), 50), (q.dur + .1, (-330, 330, 260), (-420, 60, 1900), 50))), None
def _hl(*k): return MapaSat(gr_hls(), *k)
from gr import _hls as gr_hls
VERDE = (120, 240, 170)
@plano(t0(41) - .20, t0(42) - .15)
def f_mapa(q):
    m_ = _hl((0, 1300, 700, 2300), (3.2, 1180, 640, 1900), (6.0, 1300, 940, 2100), (q.dur, 1180, 960, 1500)); a, b, c_ = q.t(41, 'Itaipu') - .1, q.t(41, 'Rio') - .1, q.t(41, 'Cataratas') - .1; d, e = q.t(41, 'Iguacu') - .1, q.t(41, 'entra') - .1
    return m_, J(Rio(m_, PAR_, b, 1.6), Rio(m_, IGU_, d, 1.8, VERDE), Pino(m_, (1045, 436), 'ITAIPU', 190, -90, a, tam=54), Pino(m_, (1522, 1372), 'CATARATAS', 200, -110, c_, e, VERDE and '#78f0aa', 54), Pino(m_, (935, 632), 'RIO PARANÁ', -250, 60, b + .5, e, '#46c8ff', 48), Pino(m_, (1690, 1110), 'RIO IGUAÇU', 210, 60, d + .5, e, '#78f0aa', 48), Mira(lambda t: m_.xy((1015, 1048)), '', e + .5, 99, 70))
@plano(t0(42) - .15, QF(t0(43) - .20))
def f_trava(q):
    c_, v, f_, s_ = q.t(42, 'cheio') - .1, q.t(42, 'passar'), q.t(42, 'freia') - .05, q.t(42, 'sobe') - .1; m_ = _hl((0, 1160, 950, 1450), (q.dur, 1080, 900, 1150)); k = lambda t: sv(v - .4, f_ + .3, t); return m_, J(Rio(m_, PAR_, -9, .1, lambda t: tuple(np.array([70, 200, 255]) * (1 - k(t)) + np.array([255, 92, 70]) * k(t)), lambda t: 12 + 16 * k(t), lambda t: 90 * (1 - .88 * k(t)), b=.47), Rio(m_, PAR_, -9, .1, larg=12, vel=95, a=.47), Rio(m_, IGU_, -9, .1, VERDE, lambda t: 11 + 13 * sv(c_ - .3, c_ + .5, t), lambda t: 60 + 190 * sv(c_ - .3, c_ + .5, t)), ET('FREIA', 420, 300, f_, 99, '#e5403c', '#ffffff', 96, '#ffffff'), ET('E SOBE', 420, 476, s_, 99, AM, '#1b2350', 96))
@plano(QF(t0(43) - .20), QF(t0(45) - .12))
def m11(q): return toon('m11')(q), ET('REMANSO', 960, 130, q.t(44, 'remanso') - .06, 99, AM, '#1b2350', 100, giro=-1.5)
class Pousada:
    def __call__(s, t):
        def f(c, _):
            g_ = C.LinearGradient(0, 0, 0, H); g_.add_color_stop_rgb(0, .55, .80, .93); g_.add_color_stop_rgb(.7, .97, .90, .74); c.set_source(g_); c.paint(); c.arc(1500, 330, 105, 0, TAU); c.set_source_rgb(1, .93, .62); c.fill(); r = np.random.default_rng(2)
            for k, (y, co) in enumerate(((700, (.38, .62, .50)), (800, (.28, .52, .38)))): c.move_to(0, H); [c.line_to(x, y + 40 * math.sin(x * .004 + k * 2) + 16 * math.sin(x * .013 + k)) for x in range(0, W + 20, 20)]; c.line_to(W, H); c.close_path(); c.set_source_rgb(*co); c.fill()
            for x0, hh, s_ in ((250, 560, 1), (1690, 620, -1)):
                c.set_line_cap(C.LINE_CAP_ROUND); c.move_to(x0, 900); c.curve_to(x0 + 20 * s_, 900 - hh * .4, x0 + 60 * s_, 900 - hh * .7, x0 + 90 * s_, 900 - hh); c.set_source_rgb(.42, .29, .18); c.set_line_width(30); c.stroke()
                for i in range(8): a = i * TAU / 8 + .06 * math.sin(t * 1.4 + i); x, y = x0 + 90 * s_, 900 - hh; c.move_to(x, y); c.curve_to(x + 90 * math.cos(a), y + 60 * math.sin(a) - 60, x + 170 * math.cos(a), y + 90 * math.sin(a) - 30, x + 220 * math.cos(a), y + 130 * math.sin(a) + 50); c.set_source_rgb(.16, .42, .26); c.set_line_width(26); c.stroke()
            c.save(); c.translate(960, 250); c.rotate(.012 * math.sin(t * 1.6)); [(c.rectangle(x, -400, 9, 480), c.set_source_rgb(.36, .25, .15), c.fill()) for x in (-380, 372)]; redondo(c, -520, 40, 1040, 370, 40); c.set_source_rgb(.33, .20, .11); c.fill(); redondo(c, -500, 60, 1000, 330, 30); c.set_source_rgb(.63, .42, .24); c.fill(); c.set_source_rgba(.3, .18, .08, .35); c.set_line_width(3); [(c.move_to(-490, y), c.curve_to(-160, y + 12, 160, y - 12, 490, y), c.stroke()) for y in range(110, 380, 46)]
            texto(c, 'POUSADA', 0, 140, 72, '#fff3d6'); texto(c, 'Remanso', 0, 245, 150, '#ffffff', contorno='#5a3518', w=10); texto(c, 'café da manhã incluso', 0, 345, 42, '#fff3d6', C.FONT_WEIGHT_NORMAL); c.restore()
        return Anim(f)(np.zeros((H, W, 3), np.uint8), t)
@plano(QF(t0(45) - .12), p(45, 'efeito') - .10)
def f_pousada(q): return Pousada(), None
def c_transito(q):
    r = np.random.default_rng(6); L_ = []
    for f_ in range(4):
        z = -4.6 + 3.05 * f_; x = -70.
        while x < 160: b = r.random() < .14; l = 10.5 if b else 4.2; x += l / 2; L_.append((x, z, int(r.integers(0, 6)), b, 1 if f_ < 2 else -1)); x += l / 2 + r.uniform(1.0, 2.2)
    def f(t, x):
        U.dia(t, 'noite'); t.ceu(sol=(-.35, .62, .70), csol=(.16, .20, .30), zen=(.016, .022, .045), hor=(.075, .075, .095), amb=(.030, .034, .048), fogd=700., fogmax=.93, exp=1.45); cam(t, x); t.tempo = x; t.poe(g('ponte', Ca.ponte))
        for a, z, i, b, s_ in L_: t.poe(g(f'car{i}{int(b)}', functools.partial(carro, i, b)), T(a + .25 * math.sin(x * .7 + a) * (1 if s_ > 0 else -1), 46.05, z) @ R('y', 90 * s_))
        t.sombra((20, 46, 0), 90)
    cam = C3((0, (-34, 55, 9), (16, 46.6, -1), 38), (q.dur + .1, (-30, 53.5, 8), (18, 46.6, -1), 38)); return E3(f, 30, **KS)
@plano(p(45, 'efeito') - .10, t0(46) - .15)
def f_transito(q): return c_transito(q), Chuva(1.1, .10)
@plano(t0(46) - .15, p(46, 'fecharam') - .15)
def f_dez(q): return Video('v_iguacu_arg', 20., q.dur + .1), J(faixa('OUTUBRO', 'Rio Iguaçu', .1), grande('+ DE 10 VEZES', 960, 300, q.t(46, 'dez') - .1, 99, 160), ET('O NORMAL', 960, 440, q.t(46, 'normal') - .1, 99, AM, '#1b2350', 66))
@plano(p(46, 'fecharam') - .15, t0(47) - .15)
def f_passarela(q): return Video('v_iguacu_garganta', 26.6, q.dur + .1), ET('PASSARELA FECHADA', 960, 190, q.t(46, 'passarela') - .1, 99, '#e5403c', '#ffffff', 84, '#ffffff', giro=-1.5)
@plano(t0(47) - .15, p(47, 'normal') - .28)
def f_ponte(q): return Foto(F(I0 + '.jpg'), q.dur, (.5, .52, 1.0), (.56, .62, 1.16)), faixa('PONTE DA AMIZADE', 'dezembro de 2026', .2)
class Regua:
    """regua em pe na agua, presa no 3D; marca o nivel"""
    def __init__(s, niv, x=-60, z=70): s.n, s.x, s.z, s.pj = niv, x, z, proj3(None)
    def __call__(s, im, t):
        im = np.ascontiguousarray(im); k = lambda y: s.pj((s.x, y, s.z), t); w = abs(s.pj((s.x + 8.0, 0, s.z), t)[0] - k(0)[0]); n = s.n(t)
        for y in range(-10, 26, 2):
            (_, ya), (_, yb) = k(y), k(y + 2); x0 = k(6)[0]; co = (245, 245, 245) if (y // 2) % 2 else (229, 64, 60); cv2.rectangle(im, (int(x0 - w / 2), int(yb)), (int(x0 + w / 2), int(ya)), co, -1, cv2.LINE_AA)
        _, yt = k(26); _, yb = k(-10); x0 = k(6)[0]; cv2.rectangle(im, (int(x0 - w / 2), int(yt)), (int(x0 + w / 2), int(yb)), (24, 28, 60), 4, cv2.LINE_AA); _, y = k(n); cv2.line(im, (int(x0 - w * .9), int(y)), (int(x0 + w * .9), int(y)), (255, 206, 60), 10, cv2.LINE_AA); tx = f'{100 + n:.2f} m'.replace('.', ','); sp = _tit(tx, 96, '#ffd02e'); return cola(im, sp, x0 + w * .9 + sp.shape[1] / 2 + 6, y, 1.)
VILA = dict(vila=True)
@plano(p(47, 'normal') - .28, t0(48) - .15)
def f_regua(q):
    a = q.t(47, 'Marcou') - .2; niv = lambda t: 2 + 19.67 * sv(a, a + 2.6, t); return can(C3((0, (30, 40, 205), (2, 13, 0), 40), (q.dur + .1, (22, 38, 190), (2, 14, 0), 40)), niv, raio=300, barro=lambda t: .5 + .3 * sv(a, a + 2.6, t)), J(Regua(niv, -28, 60), ET('O NORMAL', 640, 200, .2, a - .1, AZ, '#ffffff', 60, NE_), ET('DEZEMBRO DE 2026', 640, 200, a + .1, 99, '#e5403c', '#ffffff', 60, '#ffffff'))
@plano(t0(48) - .15, t0(49) - .20)
def f_oitenta(q): a, b = q.t(48, 'Na') - .1, q.t(48, 'quarta') - .1; return Foto(F(I3 + '.jpg'), q.dur, (.50, .56, 1.0), (.50, .66, 1.20)), J(Conta(conta_ate(0, 80, a + .3, q.t(48, 'dias') + .1), 1420, 330, a + .3, 99, 270, sub='DIAS DE CHEIA', subtam=.24), ET('A 4ª MAIS LONGA DESDE 1983', 1330, 690, b, 99, AM, '#1b2350', 54))
@plano(t0(49) - .20, t0(50) - .35)
def f_pergunta(q):
    m_ = _hl((0, 1150, 760, 1700), (q.dur, 1080, 860, 1350)); a, b = q.t(49, 'Nao') - .1, q.t(49, 'quem') - .15; return m_, J(Rio(m_, PAR_, -9, .1, larg=14, vel=80), Rio(m_, IGU_, -9, .1, VERDE, 14, 80), Escurece(.45, a - .1, 99, .3), ET('QUANTA ÁGUA O MURO SEGURA?', 960, 330, a, 99, '#6b7694', '#ffffff', 66, '#ffffff'), Risca(960, 330, 1290, q.t(49, 'segura') + .05), ET('QUEM ORGANIZA O CRUZAMENTO?', 960, 520, b, 99, AM, '#1b2350', 76))
class Risca:
    def __init__(s, x, y, w, t0): s.p = (x, y, w, t0)
    def __call__(s, im, t):
        x, y, w, a = s.p; u = sv(a, a + .25, t)
        if u <= 0: return im
        im = np.ascontiguousarray(im); cv2.line(im, (int(x - w / 2), y + 6), (int(x - w / 2 + w * u), y - 6), (229, 64, 60), 15, cv2.LINE_AA); return im
# ================================================================ 8. A BRIGA QUE VIROU USINA
@plano(t0(50) - .35, QF(t0(51) - .25))
def h_porque(q): return Foto(F('f_iha1.jpg'), q.dur, (.50, .52, 1.0), (.56, .56, 1.20)), None
@plano(QF(t0(51) - .25), QF(p(51, 'era') - .10))
def m12(q): return toon('m12')(q), ET('ANOS 60', 960, 130, q.t(51, 'sessenta') - .1, 99, AM, '#1b2350', 90)
SQ = ll(-54.28, -24.06)
@plano(QF(p(51, 'era') - .10), t0(52) - .20)
def h_fronteira(q):
    m_ = MapaSat(regiao(), (0, SQ[0], SQ[1] + 40, 1500), (q.dur, SQ[0], SQ[1] + 10, 780)); a, b = q.t(51, 'pedaco') - .1, q.t(51, 'Sete') - .1
    def area(im, t):
        u = sv(a, a + .5, t)
        if u <= 0: return im
        x, y = m_.xy(SQ); L_ = im.copy(); cv2.circle(L_, (int(x), int(y)), int(150 * u), (229, 64, 60), -1, cv2.LINE_AA); im = cv2.addWeighted(L_, .30 + .10 * math.sin(t * 6), im, .70 - .10 * math.sin(t * 6), 0); cv2.circle(im, (int(x), int(y)), int(150 * u), (255, 235, 230), 5, cv2.LINE_AA); return im
    return m_, J(area, ET('PARAGUAI', 420, 560, .1, 99, AZ, '#ffffff', 62, NE_), ET('BRASIL', 1480, 330, .1, 99, AZ, '#ffffff', 62, NE_), Pino(m_, SQ, 'SETE QUEDAS', 330, 190, b, 99, AM, 62))
@plano(t0(52) - .20, p(52, 'Em') - .12)
def h_sete(q): return Foto(F('q_1982.jpg'), q.dur, (.55, .45, 1.02), (.45, .55, 1.22)), ET('SETE QUEDAS', 960, 150, .2, 99, AM, '#1b2350', 84)
@plano(p(52, 'Em') - .12, t0(53) - .15)
def h_1965(q): return Foto(F('q_guayra2.jpg'), q.dur, (.35, .55, 1.0), (.62, .55, 1.0)), grande('1965', 960, 260, .12, 99, 220)
class Acordo:
    """folha assinada pelos dois lados e a energia partida ao meio"""
    def __init__(s, q): s.a, s.b = q.t(53, 'Ninguem') - .1, q.t(53, 'repartiam') - .1; s.m = q.t(53, 'meio') - .1; s.f = Fundo((44, 30, 20), (92, 62, 40), False)
    def __call__(s, t):
        def f(c, _):
            v = sv(s.b - .2, s.b + .4, t); x0 = 960 - 420 * v; e = 1 - (1 - min(1, t / .4)) ** 3; c.save(); c.translate(x0, 480 + 700 * (1 - e)); c.rotate(-.035); c.rectangle(-330, -390, 676, 860); c.set_source_rgba(0, 0, 0, .28); c.fill(); c.rectangle(-345, -405, 676, 860); c.set_source_rgb(.97, .94, .86); c.fill(); texto(c, 'ATA DO IGUAÇU', -8, -310, 58, '#2a2118'); texto(c, '22 de junho de 1966', -8, -240, 38, '#5a4a38'); r = np.random.default_rng(3)
            for i in range(7): redondo(c, -285, -180 + i * 48, float(r.uniform(430, 550)), 15, 7); c.set_source_rgba(.30, .24, .18, .38); c.fill()
            for k, (x, a) in enumerate(((-280, .7), (30, 1.3))):
                n = int(60 * sv(a, a + .7, t)); c.set_source_rgb(.10, .16, .46); c.set_line_width(5)
                for i in range(n): w = i / 60; xx, yy = x + 240 * w, 245 + 34 * math.sin(w * 21 + k) * math.exp(-w * 1.2) - 16 * w; (c.line_to if i else c.move_to)(xx, yy)
                c.stroke(); c.rectangle(x, 300, 250, 3); c.set_source_rgb(.3, .25, .2); c.fill(); texto(c, ('Brasil', 'Paraguai')[k], x + 125, 338, 34, '#2a2118')
            c.restore()
            if v > 0:
                R_ = 235; X, Y = 1400, 470; m_ = sv(s.m, s.m + .4, t) * 26
                for a0, co, dx in ((math.pi / 2, '#2f9e5b', -1), (-math.pi / 2, '#d8433b', 1)): c.move_to(X + dx * m_, Y); c.arc(X + dx * m_, Y, R_ * v, a0, a0 + math.pi); c.close_path(); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(7); c.stroke(); texto(c, '50%', X + dx * (m_ + R_ * .47), Y, 74 * v + .1, '#ffffff')
                texto(c, 'BRASIL', X - 175, Y + R_ + 62, 44 * v + .1, '#ffffff'); texto(c, 'PARAGUAI', X + 175, Y + R_ + 62, 44 * v + .1, '#ffffff')
        return Anim(f)(s.f(t), t)
@plano(t0(53) - .15, QF(t0(54) - .25))
def h_acordo(q): return Acordo(q), None
@plano(QF(t0(54) - .25), QF(t0(55) - .30))
def m13(q): return toon('m13')(q), None
@plano(QF(t0(55) - .30), QF(t0(56) - .35))
def m14(q): return toon('m14')(q), None
@plano(QF(t0(56) - .35), p(56, 'Foi') - .12)
def h_paredao(q):
    s_ = lambda t: .02 + .98 * sv(.25, q.dur - .1, t)
    def f(t, x):
        U.dia(t, 'tarde'); cam(t, x); t.tempo = x; k = s_(x); t.poe(g('terreno', U.terreno), par={0: -6, 1: 8.}); t.poe(g('rio0_seco', functools.partial(U.agua_rio_calmo, -4)), T(0, -6, 0), {0: 3., 1: .12, 2: .1, 3: .3, 4: 1.}, semsombra=1); A = T(0, -20 * (1 - k), 0) @ S((1, k, 1))
        for n, h in (('barragem', U.barragem), ('alas', U.alas), ('condutos', U.condutos), ('casa', U.casa_forca), ('vert', U.vertedouro)): t.poe(g(n, h), A)
        for a, z in ((-250, 6), (180, 6)): t.poe(g('portico', U.portico), T(a, 125 * k - 20 * (1 - k), z))
        t.poe(g('mata', U.mata)); t.sombra((-330, 40, 420), 1500)
    cam = C3((0, (470, 190, 900), (-160, 40, 60), 48), (q.dur + .1, (420, 180, 860), (-160, 50, 60), 47)); return E3(f, 30, **KS), None
@functools.lru_cache(None)
def _maraca():
    s, c = _tela(420, 260); 
    for r_, co in ((1, '#dfe5f2'), (.86, '#9fb0cf'), (.60, '#2f9e5b')): c.save(); c.translate(210, 130); c.scale(185 * r_, 100 * r_); c.arc(0, 0, 1, 0, TAU); c.restore(); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgb(.08, .10, .22); c.set_line_width(5); c.stroke()
    c.rectangle(130, 90, 160, 80); c.set_source_rgba(1, 1, 1, .9); c.set_line_width(4); c.stroke(); c.move_to(210, 90); c.line_to(210, 170); c.stroke(); c.arc(210, 130, 22, 0, TAU); c.stroke(); return sombra2(_img(s))
@functools.lru_cache(None)
def _torre():
    s, c = _tela(300, 560); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_cap(C.LINE_CAP_ROUND)
    for w, co in ((26, '#0f1738'), (13, '#d9b27a')):
        c.set_source_rgba(*cor(co)); c.set_line_width(w); [(c.move_to(150 + s_ * 118, 520), c.curve_to(150 + s_ * 60, 380, 150 + s_ * 26, 250, 150 + s_ * 7, 60), c.stroke()) for s_ in (-1, 1)]; c.move_to(150, 60); c.line_to(150, 28); c.stroke(); [(c.move_to(150 - a, y), c.line_to(150 + a, y), c.stroke()) for y, a in ((400, 66), (262, 34), (150, 18))]; c.arc(150, 520, 58, math.pi, TAU); c.stroke()
    return sombra2(_img(s))
@plano(p(56, 'Foi') - .12, p(56, 'Por') - .12)
def h_concreto(q):
    a, b = q.t(56, 'duzentos') - .15, q.t(56, 'trezent') - .15; return Borra(Foto(F('f_deni_17173517650.jpg'), q.dur, (.55, .45, 1.0), (.50, .45, 1.15)), 2.2, .66), J(Fica(_maraca(), 560, 270, a - .1, 99, 1, 1.15), Conta(conta_ate(0, 210, a, a + .9), 560, 500, a - .1, 99, 170, sub='MARACANÃS DE CONCRETO', subtam=.25), Fica(_torre(), 1370, 245, b - .1, 99, 1, .78), Conta(conta_ate(0, 380, b, b + .9), 1370, 560, b - .1, 99, 170, sub='TORRES EIFFEL DE FERRO', subtam=.25))
@plano(p(56, 'Por') - .12, t0(57) - .15)
def h_potente(q): return Foto(F('f_geradores.jpg'), q.dur, (.30, .5, 1.0), (.62, .5, 1.0)), J(ET('A MAIS POTENTE DO MUNDO', 960, 190, q.t(56, 'mais') - .1, q.t(56, 'ate') - .1, AM, '#1b2350', 74), ET('ATÉ A CHINA FAZER UMA MAIOR', 960, 190, q.t(56, 'ate') - .05, 99, AZ, '#ffffff', 60, NE_))
@plano(t0(57) - .15, p(57, 'Sem') - .12)
def h_fecha(q): return Borra(Foto(F('q_guayra3.jpg'), q.dur, (.40, .55, 1.0), (.56, .55, 1.0)), 1.2, .8), J(Pop(G.folha(10, 13, '1982', '#e5403c') if False else G.folha('OUTUBRO', '13', '1982'), 960, 420, .15, 99, -2, 1.45))
@plano(p(57, 'Sem') - .12, t0(58) - .20)
def h_sobe(q): return can(C3((0, (60, 62, 210), (-20, 14, -90), 44), (q.dur + .1, (54, 66, 196), (-20, 22, -90), 43)), lambda t: -6 + 36 * sv(.1, q.dur, t), com_ponte=False, sol=ANTIGA, barro=.35, raio=320, vel=.6), None
class Cala:
    """Sete Quedas some devagar debaixo da agua escura"""
    def __init__(s, q): s.f = Foto(F('q_1982.jpg'), q.dur, (.50, .42, 1.05), (.46, .52, 1.30)); s.a = q.t(58, 'parou'); s.z = q.dur; s.ag = fundo_azul((10, 26, 34), (4, 10, 16), False)
    def __call__(s, t):
        im = s.f(t); c = sv(.2, s.a + 1.2, t); gz = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB); im = cv2.addWeighted(im, 1 - .85 * c, gz, .85 * c, 0); u = sv(s.a + .1, s.z - .55, t); y = int(H * (1.02 - 1.06 * u)); xs = np.arange(W); o = im.copy()
        if u > 0: L_ = (y + 7 * np.sin(xs * .012 + t * 1.6) + 4 * np.sin(xs * .031 - t * 2.3)).astype(int); M_ = np.arange(H)[:, None] >= L_[None]; q = cv2.addWeighted(cv2.GaussianBlur(im, (0, 0), 3), .20, s.ag, .92, 0); o[M_] = q[M_]; b = np.abs(np.arange(H)[:, None] - L_[None]) < 3; o[b] = (170, 200, 205)
        return o
@plano(t0(58) - .20, t0(59) - .30)
def h_silencio(q): return Cala(q), None
def c_barcos(q, cam, **k): return E3(lambda t, x: (U.dia(t, 'ocaso'), cam(t, x), t.poe(g('lagoP', lago_plano), None, {0: .5, 1: .05, 3: .45, 4: 1.}, 1), t.poe(g('copasA', copas_alagadas)), poe_barco(t, 1.5 - .5 * x, -2 + .9 * x, 28, x), poe_barco(t, -7 - .3 * x, -26 + .8 * x, 14, x, ((0, -1.7, 2), (.1, 1.9, 4))), poe_barco(t, 9 - .3 * x, -44 + .8 * x, 20, x, ((0, -1.7, 5),)), t.__setattr__('tempo', x), t.sombra((0, 0, -8), 60)), 30, **KS)
@plano(t0(59) - .30, t0(60) - .15)
def h_barcos(q): a = q.t(59, 'mais') - .1; return c_barcos(q, C3((0, (-9, 4.0, 15), (.5, 1.1, -8), 38), (q.dur + .1, (-7.5, 3.6, 14), (-.5, 1.1, -7), 37))), J(Conta(conta_ate(0, 36000, a, a + 1.2), 960, 200, a, 99, 150, sub='ANIMAIS RESGATADOS', fmt=lambda n: f'+{int(round(n / 100) * 100):,}'.replace(',', '.'), subtam=.30))
@plano(t0(60) - .15, t0(61) - .25)
def h_gente(q): return can(C3((0, (-58, 34, 112), (-120, 19, 40), 38), (q.dur + .1, (-62, 32, 104), (-120, 19, 40), 37)), lambda t: 12.5 + 7.5 * sv(0, q.dur, t), 'ocaso', vila=True, com_ponte=False, extra=lambda t, x: poe_casas(t), barro=.45, vel=.5, sombra=(-115, 15, 40), raio=170), serio('40 mil pessoas', 'deixaram casa, roça, escola, igreja', 960, 230, q.t(60, 'quarenta') - .15)
@plano(t0(61) - .25, t1(61) + .65)
def h_ava(q): return E3(lambda t, x: (U.dia(t, 'ocaso'), t.camera((0, 5.2 + .1 * x, 26), (2, 5.2, -80), 40 - .5 * x), t.poe(g('lagoP', lago_plano), None, {0: .4, 1: .045, 3: .35, 4: 1.}, 1), t.poe(g('copasA', copas_alagadas)), t.__setattr__('tempo', x), t.sombra((0, 0, -8), 60)), 30, **KS), serio('Avá-Guarani', 'o povo da língua que deu nome à usina', 960, 250, q.t(61, 'Ava') - .1)
class Luz:
    def __init__(s, q): s.a, s.b = q.t(62, 'mais') - .15, q.dur
    def __call__(s, im, t):
        def f(c, _):
            u = sv(s.a, s.a + .8, t)
            if u <= 0: return
            painel(c, 1110, 170, 660, 640, 34, '#0f1738', .86, NE_, 5); X, Y, R_ = 1440, 440, 165; c.set_line_width(62); c.arc(X, Y, R_, 0, TAU); c.set_source_rgba(1, 1, 1, .14); c.stroke(); c.arc(X, Y, R_, -math.pi / 2, -math.pi / 2 + TAU * .78 * u); c.set_source_rgba(*cor('#ffc72e')); c.stroke(); texto(c, 'mais de', X, Y - 58, 42, '#ffffff'); texto(c, '3/4', X, Y + 22, 104, '#ffffff'); texto(c, 'da luz do Paraguai', X, 700, 52, '#ffffff'); texto(c, 'sai de Itaipu', X, 758, 42, '#ffc72e')
        return Anim(f)(im, t)
@plano(t1(61) + .65, t0(63) - .40)
def h_metade(q): return Foto(F('f_deni_17335056486.jpg'), q.dur, (.50, .55, 1.0), (.42, .60, 1.16)), J(ET('METADE PARA CADA PAÍS', 560, 200, q.t(62, 'metade') - .1, 99, AM, '#1b2350', 54), Luz(q))
# ================================================================ 9. O RIO DE DOIS HUMORES
@plano(t0(63) - .40, t0(64) - .12)
def i_pronto(q): return Foto(F('f_iha2.jpg'), q.dur, (.55, .40, 1.15), (.50, .45, 1.0)), None
SECA = lambda: sat('vs_2021-08-26', (0, 1180, 600, 2050), (9, 1100, 600, 1750), ganho=1.12)
CHEIA = lambda: sat('vc_2026-12-23', (0, 1180, 600, 2050), (9, 1100, 600, 1750), ganho=1.12)
@plano(t0(64) - .12, p(64, 'regua') - .30)
def i_2021(q): return SECA(), J(grande('2021', 400, 210, q.t(64, 'dois') - .1, 99, 190, '#ffd9a0'), ET('FALTOU', 400, 380, q.t(64, 'faltou') - .06, 99, '#c9822e', '#ffffff', 80, '#ffffff'))
@plano(p(64, 'regua') - .30, t0(65) - .12)
def i_regua(q): niv = lambda t: -7.73; return can(C3((0, (30, 36, 205), (2, 8, 0), 42), (q.dur + .1, (22, 32, 190), (2, 8, 0), 42)), -8., extra=povo_longe, sol=MANSO, barro=.2, raio=300), Regua(niv, -28, 60)
@plano(t0(65) - .12, p(65, 'O') - .12)
def i_2026(q): a = q.t(65, 'sobrou') - .5; return Cortina(CHEIA(), SECA(), lambda t: sv(.25, a + .5, t)), J(grande('2026', 400, 210, q.t(65, 'dois') - .1, 99, 190, '#9fe0ff'), ET('SOBROU', 400, 380, q.t(65, 'sobrou') - .06, 99, '#1f6fc4', '#ffffff', 80, '#ffffff'))
@plano(p(65, 'O') - .12, t0(66) - .40)
def i_muro(q): return usi(C3((0, (90, 40, 560), (-130, 74, 20), 50), (q.dur + .1, (60, 36, 520), (-130, 78, 20), 50)), 'chuva', nev=.5), Chuva(1.2, .12)
# ================================================================ 10. QUEM MORA NA BEIRA
VC = dict(vila=True, extra=lambda t, x: poe_casas(t), sombra=(-115, 15, 40), raio=170)
@plano(t0(66) - .40, t0(67) - .25)
def j_beira(q): return can(C3((0, (-66, 27, 104), (-124, 20, 30), 38), (q.dur + .1, (-70, 26, 96), (-124, 20, 30), 37)), 20.6, 'chuva', **VC), Chuva(.7, .10)
@plano(t0(67) - .25, p(67, 'No', 2) - .15)
def j_cde(q):
    m_ = _hl((0, 1000, 700, 1500), (q.dur, 965, 840, 900)); a = [q.t(67, w) - .05 for w in ('San', 'Agustin', 'Remansito')]; nomes = ('San Rafael', 'San Agustín', 'Remansito')
    def bair(im, t):
        for i, (n, k) in enumerate(zip(nomes, a)): im = Fica(_lin(n), 1500, 470 + 92 * i, k, 99, dx=40)(im, t)
        return im
    return m_, J(Rio(m_, PAR_, -9, .1, (200, 130, 80), 15, 50), faixa('CIUDAD DEL ESTE', 'Paraguai', q.t(67, 'Ciudad') - .1), Fica(_quadro(560, 330), 1500, 560, a[0] - .3, 99), bair)
@functools.lru_cache(None)
def _lin(n): s, c = _tela(560, 100); texto(c, n, 280, 50, 60, '#ffffff'); return _img(s)
@functools.lru_cache(None)
def _quadro(w, h): s, c = _tela(w + 40, h + 40); painel(c, 20, 20, w, h, 26, '#0f1738', .84, '#8fa6d8', 4); return sombra2(_img(s))
@plano(p(67, 'No', 2) - .15, t0(68) - .25)
def j_abrigo(q): return can(C3((0, (-78, 30, 92), (-126, 20.5, 30), 36), (q.dur + .1, (-82, 28.5, 82), (-126, 20.5, 26), 35)), 21.67, 'ocaso', **VC), serio('+ de 170 famílias', 'em abrigos, no dia 22', 960, 220, q.t(67, 'mais', 2) - .1)
@plano(t0(68) - .25, p(68, 'Sao') - .18)
def j_catastrofe(q): m_ = MapaSat(regiao(), (0, *ll(-57.6, -23.6), 2300), (q.dur, *ll(-57.2, -24.2), 1750), escuro=.25); return m_, J(Rio(m_, rio_reg('paraguai'), .0, 1.6, (200, 130, 80), 10, 60), Rio(m_, rio_reg('parana'), .0, 1.6, (200, 130, 80), 10, 60), serio('Catástrofe climática', 'decretada em todo o Paraguai', 960, 240, q.t(68, 'catastrofe') - .15))
@plano(p(68, 'Sao') - .18, t0(69) - .45)
def j_mortos(q): b = q.t(68, 'Mais') - .15; return can(C3((0, (0, 7.5 + 21, 60), (0, 26, -140), 44), (q.dur + .1, (0, 7. + 21, 50), (0, 26, -140), 43)), 21.67, 'noite', com_ponte=False, barro=.6, raio=300), J(Chuva(.55, .06), serio('26 mortos', 'pelo menos, até o fechamento deste vídeo', 960, 330, q.t(68, 'vinte') - .15, b - .12, 150), serio('+ de 200 mil pessoas', 'fora de casa', 960, 330, b, 99, 112))
@plano(t0(69) - .45, t0(70) - .25)
def j_argentina(q): return sat('vc_2026-12-23', (0, 1180, 640, 2100), (q.dur, 1010, 760, 1500), ganho=1.05, escuro=.18), J(faixa('ARGENTINA', 'o Rio Paraná visto do espaço, 23 de dezembro', .3), serio('quase 10 mil', 'longe da própria cama no Natal', 1330, 430, q.t(69, 'quase') - .1, tam=120))
@plano(t0(70) - .25, t0(71) - .50)
def j_rios(q): m_ = ChuvaNASA(lambda t: 14 + t * .55, (0, *ll(-55.8, -23.6), 2350), (q.dur, *ll(-56.4, -24.6), 1900), forca=.55, escuro=.2); a = q.t(70, 'Paraguai') - .3; return m_, J(Rio(m_.m, rio_reg('parana'), .2, 1.6, larg=13, vel=60), Pino(m_.m, ll(-54.59, -25.41), 'ITAIPU', 170, -80, .5), Rio(m_.m, rio_reg('paraguai'), a, 1.6, (255, 190, 90), 13, 60), Pino(m_.m, ll(-57.35, -23.9), 'RIO PARAGUAI', 250, -60, a + .5, 99, '#ffbe5a'), Pino(m_.m, ll(-52.95, -22.5), 'RIO PARANÁ', 220, -40, .9, 99, '#46c8ff'))
# ================================================================ 11. ELA ESCOLHE A HORA
@plano(t0(71) - .50, t1(71) + .30)
def k_entao(q): return usi(C3((0, (180, 60, 820), (-160, 66, 40), 46), (q.dur + .1, (120, 54, 700), (-160, 70, 40), 46)), 'ocaso'), None
@plano(t1(71) + .30, t0(73) - .30)
def k_hora(q): return usi(C3((0, (-560, 130, 420), (-860, 92, 140), 44), (q.dur + .1, (-590, 124, 390), (-870, 92, 140), 43)), 'ocaso'), grande('ELA ESCOLHE A HORA', 960, 230, q.t(72, 'Ela') - .05, 99, 140)
@plano(t0(73) - .30, p(73, 'Assim') - .12)
def k_baixou(q): a = q.t(73, 'baixaram') - .2; return Corte(lambda t: 220.5 - .97 * sv(a, a + 2.4, t), lambda t: sv(a - .3, a + .3, t)), J(faixa('OUTUBRO', 'antes da chuva', .15), ET('DE PROPÓSITO', 600, 210, q.t(73, 'proposito') - .08, 99, AM, '#1b2350', 70, giro=-1.5))
class Picos:
    """as duas cheias: juntas na mesma hora, ou uma de cada vez"""
    def __init__(s, q): s.a, s.b, s.c = .1, q.t(73, 'ideia') - .1, q.t(73, 'juntos') - .5; s.f = Fundo()
    def __call__(s, t):
        d = 330 * sv(s.b, s.c + .6, t)
        def f(c, _):
            y0 = 760; u = sv(s.a, s.a + 1., t); c.set_line_width(6); c.set_source_rgba(1, 1, 1, .85); c.move_to(230, 150); c.line_to(230, y0); c.line_to(1730, y0); c.stroke(); texto(c, 'tempo', 1660, y0 + 44, 36, '#bcd0ff')
            on = lambda x, m_, h: h * math.exp(-((x - m_) / 170) ** 2); X = range(236, 236 + int(1480 * u), 8); m1, m2 = 960 + d, 960 - d * .55
            for fn, co, al in ((lambda x: on(x, m2, 300), '#78f0aa', .55), (lambda x: on(x, m1, 260), '#46c8ff', .55)):
                c.move_to(236, y0 - 4); [c.line_to(x, y0 - 4 - fn(x)) for x in X]; c.line_to(236 + int(1480 * u), y0 - 4); c.close_path(); c.set_source_rgba(*cor(co, al)); c.fill()
            c.set_line_width(9); c.set_source_rgba(*cor('#e5403c' if d < 150 else '#ffc72e')); [(c.line_to if i else c.move_to)(x, y0 - 4 - on(x, m1, 260) - on(x, m2, 300)) for i, x in enumerate(X)]; c.stroke()
            if u >= 1: texto(c, 'Rio Iguaçu', m2 - 40 * (d > 100), y0 - 96, 44, '#0f1738' if d < 150 else '#0f3a26'); d > 150 and texto(c, 'Itaipu', m1, y0 - 96, 44, '#0d2c46'); texto(c, 'os dois juntos' if d < 150 else 'um de cada vez', 960 if d < 150 else 1010, 150 if d < 150 else 330, 62, '#ff9a96' if d < 150 else '#ffc72e')
        return Anim(f)(s.f(t), t)
@plano(p(73, 'Assim') - .12, t0(74) - .15)
def k_picos(q): return Picos(q), None
class Hora:
    """relogio pequeno no canto com a hora escrita"""
    def __init__(s, h, t0=0., t1=99., x=1640, y=250): s.h, s.t0, s.t1, s.x, s.y = h, t0, t1, x, y
    def __call__(s, im, t):
        if not s.t0 <= t <= s.t1: return im
        h = s.h(t); im = Anim(lambda c, _: relogio(c, s.x, s.y, 130, h))(im, t); return cola(np.ascontiguousarray(im), _tit(f'{int(h) % 24:02d}h{int(h % 1 * 60 / 10) * 10:02d}', 76, '#ffffff'), s.x, s.y + 205, 1.)
def ceu_hora(t, h):
    """luz do dia pela hora: 5 a 7 amanhece, 17,5 a 19 anoitece"""
    ks = [(0, 'noite'), (5.2, 'noite'), (6.6, 'manha'), (8.6, 'tarde'), (16.2, 'tarde'), (17.9, 'ocaso'), (19.3, 'noite'), (24, 'noite')]; h = h % 24; i = max(j for j, k in enumerate(ks) if k[0] <= h); a, b = ks[i], ks[min(i + 1, len(ks) - 1)]; u = (h - a[0]) / max(1e-6, b[0] - a[0]); U.dia(t, a[1]); q = t.q; c = [('sol', 3), ('csol', 3), ('zen', 3), ('hor', 3), ('amb', 3), ('nuv', 12)]; A = {n: np.array(getattr(q, n)[:k]) for n, k in c}; A.update(fogd=q.fogd, fogmax=q.fogmax, exp=q.exp); U.dia(t, b[1]); B = {n: np.array(getattr(q, n)[:k]) for n, k in c}; B.update(fogd=q.fogd, fogmax=q.fogmax, exp=q.exp)
    for n, k in c: v = A[n] * (1 - u) + B[n] * u; v = un(v) if n == 'sol' else v; getattr(q, n)[:] = [float(x) for x in v]
    for n in ('fogd', 'fogmax', 'exp'): setattr(q, n, float(A[n] * (1 - u) + B[n] * u))
def usi_hora(cam, h, luzes=True, ac=None, **k):
    def f(t, x): ceu_hora(t, h(x)); cam(t, x); U.poe_usina(t, x, **{n: fx(v, x) for n, v in k.items()}); luzes and (h(x) % 24 > 18 or h(x) % 24 < 6.3) and luzes_usina(t, x)
    return E3(f, 30, **{**KS, **(ac or {})})
@plano(t0(74) - .15, p(74, 'E', 1) - .12)
def k_fecha(q):
    a = q.t(74, 'fechar') - .3; h = lambda t: 17.2 + .8 * sv(.3, q.t(74, 'tarde') + .15, t); v = lambda t: 1 - sv(a, q.dur - .5, t); return usi_hora(C3((0, (-600, 140, 460), (-880, 92, 130), 46), (q.dur + .1, (-620, 136, 440), (-880, 92, 130), 46)), h, vaz=lambda t: (0, v(t), v(t)), gates=GF(lambda i, t: v(t) if i >= 4 else 0.), nev=v), J(faixa('NOVEMBRO', 'o plano', .15), Hora(h))
@plano(p(74, 'E', 1) - .12, t0(75) - .15)
def k_abre(q): h = lambda t: 5.2 + 2.6 * sv(0, q.dur - .2, t); v = lambda t: sv(q.dur * .40, q.dur - .15, t); return usi_hora(C3((0, (-620, 136, 440), (-880, 92, 130), 46), (q.dur + .1, (-630, 134, 430), (-880, 92, 130), 46)), h, vaz=lambda t: (0, v(t), v(t)), gates=GF(lambda i, t: v(t) if i >= 4 else 0.), nev=v), None
class Agenda:
    """25, 26, 27 e 28 de dezembro, com chuva marcada nos tres ultimos"""
    def __init__(s, q): s.a, s.b = q.t(75, 'vinte') - .3, q.t(75, 'Abriram') - .1
    def __call__(s, im, t):
        def f(c, _):
            for i, d in enumerate((25, 26, 27, 28)):
                u = sv(.05 + .1 * i, .4 + .1 * i, t); x, y = 470 + 330 * i, 330 + 300 * (1 - u) - 0; chu = i > 0 and t > s.a + .22 * (i - 1)
                if u <= 0: continue
                redondo(c, x - 140, y - 165, 280, 330, 30); c.set_source_rgba(1, 1, 1, u); c.fill(); redondo(c, x - 140, y - 165, 280, 84, 30); c.set_source_rgba(*cor('#e5403c' if i == 0 else '#2f6fc4', u)); c.fill(); c.rectangle(x - 140, y - 110, 280, 30); c.fill(); texto(c, 'DEZEMBRO', x, y - 124, 36, '#ffffff'); texto(c, str(d), x, y - 12 if chu else y + 40, 110 if chu else 150, '#1b2350')
                if chu:
                    for k in range(3): xx = x - 60 + 60 * k; yy = y + 92 + 10 * math.sin(t * 6 + k); c.move_to(xx, yy - 34); c.curve_to(xx + 22, yy, xx + 22, yy + 26, xx, yy + 26); c.curve_to(xx - 22, yy + 26, xx - 22, yy, xx, yy - 34); c.set_source_rgba(*cor('#35a8ff')); c.fill()
        return Anim(f)(im, t)
@plano(t0(75) - .15, p(75, 'Abriram') - .12)
def k_natal(q): return Borra(Foto(F(I9 + '.jpg'), q.dur, (.5, .6, 1.0), (.5, .6, 1.15)), 3., .62), Agenda(q)
@plano(p(75, 'Abriram') - .12, t0(76) - .20)
def k_espaco(q): return Corte(lambda t: 220.3 - .77 * sv(.1, q.dur - .2, t), lambda t: 1.), ET('ESPAÇO ANTES DA CHUVA', 540, 200, .25, 99, AM, '#1b2350', 60)
class Aviso:
    """pagina de aviso tecnico: linhas de texto so no desenho, e um trecho marcado"""
    def __init__(s, q): s.a, s.b = q.t(76, 'ninguem') - .5, q.dur; r = np.random.default_rng(12); s.w = [[float(r.uniform(30, 150)) for _ in range(9)] for _ in range(16)]; s.f = Fundo((26, 34, 62), (50, 66, 112), False)
    def __call__(s, t):
        z = 1 + .55 * sv(.8, s.b, t)
        def f(c, _):
            c.translate(960, 560); c.scale(z, z); c.rotate(-.02); c.translate(-960, -600); c.rectangle(560, 60, 800, 1100); c.set_source_rgb(.98, .98, .96); c.fill(); redondo(c, 630, 130, 420, 30, 8); c.set_source_rgb(.16, .22, .42); c.fill()
            for j, L_ in enumerate(s.w):
                x = 630; y = 215 + j * 46
                for k, w in enumerate(L_):
                    if x + w > 1290: break
                    m_ = j == 8 and k >= 1; u = sv(s.a, s.a + .5, t)
                    if m_ and u > 0 and x < 630 + 660 * u: c.rectangle(x - 9, y - 12, w + 18, 38); c.set_source_rgb(1, .86, .22); c.fill()
                    redondo(c, x, y, w, 15, 7); c.set_source_rgb(.42, .46, .56) if not m_ else c.set_source_rgb(.12, .15, .30); c.fill(); x += w + 16
        return Anim(f)(s.f(t), t)
def _pe(im, t):   # escurece o pe da folha para a legenda aparecer
    im = im.copy(); y0 = 760; k = np.linspace(0, 1, 1080 - y0) ** .7; g_ = (255 * (1 - .78 * k)).astype(np.uint8); m = np.repeat(np.repeat(g_[:, None], 1920, 1)[..., None], 3, 2); im[y0:] = cv2.multiply(im[y0:], m, scale=1 / 255); return im
@plano(t0(76) - .20, p(76, 'Quando') - .12)
def k_aviso(q): return Aviso(q), _pe
class DiaNoite:
    """barra das 24 horas; os aumentos caem todos de dia"""
    def __init__(s, q): s.a = q.t(76, 'aumento') - .6
    def __call__(s, t):
        def f(c, _):
            g_ = C.LinearGradient(160, 0, 1760, 0); [g_.add_color_stop_rgb(k / 24, *co) for k, co in ((0, (.05, .08, .22)), (5.3, (.07, .10, .28)), (6.6, (.93, .62, .40)), (8.5, (.50, .78, .96)), (16.5, (.50, .78, .96)), (18.2, (.93, .52, .32)), (19.5, (.07, .10, .28)), (24, (.05, .08, .22)))]; c.set_source_rgb(.06, .08, .18); c.paint(); redondo(c, 160, 220, 1600, 480, 40); c.set_source(g_); c.fill(); X = lambda h: 160 + h / 24 * 1600
            for h in (0, 6, 12, 18, 24): texto(c, f'{h}h', X(h), 758, 48, '#ffffff')
            c.arc(X(12), 320, 54, 0, TAU); c.set_source_rgb(1, .87, .35); c.fill(); [(c.move_to(X(12) + 72 * math.cos(a), 320 + 72 * math.sin(a)), c.line_to(X(12) + 96 * math.cos(a), 320 + 96 * math.sin(a)), c.set_source_rgb(1, .87, .35), c.set_line_width(9), c.stroke()) for a in np.arange(0, TAU, TAU / 10)]
            for h in (2.4, 21.6): c.arc(X(h), 320, 42, 0, TAU); c.set_source_rgb(.93, .94, .99); c.fill(); c.arc(X(h) + 19, 308, 36, 0, TAU); c.set_source_rgb(.06, .09, .25); c.fill()
            for i, h in enumerate((8, 9.6, 11.2, 12.8, 14.4, 16)):
                u = pop(t, s.a + .13 * i, 99, .25)
                if u > .02: x = X(h); hh = 170 * u; c.move_to(x, 640 - hh); c.line_to(x + 40, 640 - hh + 52); c.line_to(x + 17, 640 - hh + 52); c.line_to(x + 17, 640); c.line_to(x - 17, 640); c.line_to(x - 17, 640 - hh + 52); c.line_to(x - 40, 640 - hh + 52); c.close_path(); c.set_source_rgb(.76, .36, .16); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(5); c.stroke()
        return Anim(f)(np.zeros((H, W, 3), np.uint8), t)
@plano(p(76, 'Quando') - .12, QF(t0(77) - .25))
def k_barra(q): return DiaNoite(q), ET('OS AUMENTOS, DURANTE O DIA', 960, 130, q.t(76, 'durante') - .15, 99, AM, '#1b2350', 62)
@plano(QF(t0(77) - .25), QF(t0(77) + 1.24 + .75))
def m15(q): return toon('m15')(q), None
@plano(QF(t0(77) + 1.24 + .75), t0(79) - .45)
def k_noite(q): return can(C3((0, (-52, 27, 112), (-122, 19.5, 26), 37), (q.dur + .1, (-60, 25, 96), (-122, 19.5, 26), 35)), 9.5, 'noite', vila=True, extra=lambda t, x: poe_casas(t, 1.), barro=.6, vel=1.1, sombra=(-115, 15, 40), raio=170), None
# ================================================================ 12. AMANHECER
@plano(t0(79) - .45, p(79, 'No') - .15)
def l_pedra(q): return pedra(C3((0, (-24, 9, 58), (0, 4.6, 0), 36), (q.dur + .1, (-20, 8, 52), (0, 4.6, 0), 35))), None
@plano(p(79, 'No') - .15, t0(80) - .20)
def l_paredao(q): return usi(C3((0, (330, 120, 900), (-160, 60, 40), 46), (q.dur + .1, (300, 112, 850), (-160, 62, 40), 46)), 'manha', vaz=(0, 0, 0)), None
@plano(t0(80) - .20, t0(81) - .15)
def l_canta(q): return Foto(F(I6 + '.jpg'), q.dur, (.36, .74, 1.55), (.46, .50, 1.12)), None
@plano(t0(81) - .15, t0(82) - .45)
def l_amanhece(q):
    a = q.t(81, 'amanhecer') - .2; h = lambda t: 4.9 + 2.2 * sv(.3, q.dur - .6, t); v = lambda t: sv(a, a + 2.4, t); return usi_hora(C3((0, (430, 260, 1250), (-420, 60, 200), 44), (q.dur + .1, (380, 235, 1130), (-420, 64, 200), 43)), h, vaz=lambda t: (0, v(t), v(t)), gates=GF(lambda i, t: v(t) if i >= 4 else 0.), nev=lambda t: .85 * v(t), ac=dict(ksol=1.0, kceu=.9, ks=.62)), None
@plano(t0(82) - .45, t0(83) - .20)
def l_voce(q): return Foto(F(I1 + '.jpg'), q.dur, (.5, .45, 1.0), (.5, .60, 1.18)), J(ET('E O RIO AÍ PERTO DE VOCÊ?', 960, 190, .5, q.t(82, 'Se') - .1, AM, '#1b2350', 74), ET('DEFESA CIVIL: 199', 960, 190, q.t(82, 'Defesa') - .3, 99, '#e5403c', '#ffffff', 84, '#ffffff'))
class Fim:
    """tela final: logo, inscreva-se e lugar para o proximo video"""
    def __init__(s, q): import abertura_infinito as AB; im, m_ = AB._logo_rgba(); k = 400 / im.shape[0]; im, m_ = [cv2.resize(x, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) for x in (im, m_)]; a = m_.astype(np.float32) / 255; s.lg = np.dstack([(im[..., ::-1] * a[..., None]).astype(np.uint8), m_]); s.f = Borra(Foto(F(I6 + '.jpg'), q.dur, (.5, .5, 1.1), (.5, .5, 1.25)), 7., .42)
    def __call__(s, t): return cola(np.ascontiguousarray(s.f(t)), s.lg, 560, 380 + 5 * math.sin(t * 1.8), pop(t, .05, 99, .4))
@plano(t0(83) - .20, TOTAL)
def l_fim(q): return Fim(q), J(ET('INSCREVA-SE', 560, 690, q.t(83, 'inscreve') - .1, 99, '#e5403c', '#ffffff', 84, '#ffffff'), Preto(q.dur - .7, q.dur - .05))
