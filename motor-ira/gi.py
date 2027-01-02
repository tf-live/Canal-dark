"""Graficos do video EUA vs IRA (1/1/2027). Tudo aqui e desenho nosso e nada finge ser foto ou documento.
Cores: azul (GOV) = Washington; verde-azulado (IRA_) = Teera; osso (ISR) = Israel; cinza = imprensa e terceiros; ambar = o fato."""
import gm as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})
IRA_, ISR = CUB, '#d8d2c0'; VDE, LAR = '#2e8b57', '#c77f14'
CID.update(teera=(51.39, 35.69), mashhad=(59.61, 36.30), isfahan=(51.67, 32.65), qom=(50.88, 34.64), shiraz=(52.53, 29.59), tabriz=(46.29, 38.07), bandar=(56.27, 27.18), ahvaz=(48.68, 31.32), kerman=(47.06, 34.31), karaj=(50.99, 35.83), bushehr=(50.84, 28.97), urmia=(45.07, 37.55),
  fordow=(50.99, 34.88), natanz=(51.72, 33.72), telaviv=(34.78, 32.08), jerusalem=(35.21, 31.77), beirute=(35.50, 33.89), damasco=(36.29, 33.51), bagda=(44.36, 33.31), riad=(46.72, 24.71), doha=(51.53, 25.29), kuwait=(47.98, 29.37), manama=(50.58, 26.22), dubai=(55.27, 25.20), gaza=(34.45, 31.50), ormuz=(56.45, 26.55), cabul=(69.17, 34.53), islamabad=(73.05, 33.68), nangarhar=(70.45, 34.17), paris=(2.35, 48.86))
TAU = 2 * math.pi
def rgba(c, h, a=1.): c.set_source_rgba(*cor(h, a))
def poli(c, P, fecha=True):
    c.move_to(*P[0]); [c.line_to(*p_) for p_ in P[1:]]; fecha and c.close_path()
def gp(t0, t1, t): return sv(t0, t0 + .3, t) * (1 - sv(t1 - .25, t1, t))
# ---------------------------------------------------------------- a bomba, de lado, nariz para a direita. L = comprimento em pixels (9,1 m)
def bomba(c, x, y, L, ang=0., corpo='#4f6b45', aletas=1., al=1., co2='#2f4229'):
    c.save(); c.translate(x, y); c.rotate(ang); k = L / 9.14; D = 1.03 * k; R_ = D / 2
    c.move_to(-L * .44, -R_ * .62); c.line_to(-L * .36, -R_); c.line_to(L * .26, -R_); c.curve_to(L * .38, -R_ * .96, L * .47, -R_ * .42, L * .5, 0); c.curve_to(L * .47, R_ * .42, L * .38, R_ * .96, L * .26, R_); c.line_to(-L * .36, R_); c.line_to(-L * .44, R_ * .62); c.close_path()
    g = C.LinearGradient(0, -R_, 0, R_); a, b = cor(corpo), cor(co2); m = lambda f: tuple(min(1, v * f) for v in a[:3]); g.add_color_stop_rgba(0, *m(1.15), al); g.add_color_stop_rgba(.28, *m(1.5), al); g.add_color_stop_rgba(1, *b[:3], al); c.set_source(g); c.fill_preserve(); rgba(c, '#12170f', al); c.set_line_width(max(1.5, k * .05)); c.stroke()
    for fx in (-.20, .02, .24): c.move_to(L * fx, -R_); c.line_to(L * fx, R_)
    rgba(c, '#12170f', .45 * al); c.set_line_width(max(1, k * .03)); c.stroke()
    poli(c, [(-L * .10, R_ * .15), (L * .14, R_ * .15), (L * .09, R_ * .55), (-L * .13, R_ * .55)]); rgba(c, co2, al); c.fill_preserve(); rgba(c, '#12170f', al); c.stroke()
    h = R_ * 2.0 * aletas
    for sg in (-1, 1):                    # aletas em grade
        if h < 2: break
        y0, y1 = sg * R_ * .55, sg * (R_ * .55 + h); xa, xb = -L * .43, -L * .385; c.rectangle(xa, min(y0, y1), xb - xa, abs(y1 - y0)); rgba(c, '#9aa68f', .30 * al); c.fill_preserve(); rgba(c, '#c9d2bd', al); c.set_line_width(max(1.5, k * .05)); c.stroke()
        for i in range(1, 5): yy = y0 + (y1 - y0) * i / 5; c.move_to(xa, yy); c.line_to(xb, yy)
        c.move_to((xa + xb) / 2, y0); c.line_to((xa + xb) / 2, y1); c.set_line_width(max(1, k * .03)); c.stroke()
    c.restore()
def pessoa(c, x, yb, h, co='#f1e7d0', a=1.):
    rgba(c, co, a); c.arc(x, yb - h * .91, h * .085, 0, TAU); c.fill(); redondo(c, x - h * .125, yb - h * .80, h * .25, h * .42, h * .07); c.fill(); redondo(c, x - h * .10, yb - h * .42, h * .085, h * .42, h * .03); c.fill(); redondo(c, x + h * .015, yb - h * .42, h * .085, h * .42, h * .03); c.fill()
def onibus(c, x, yb, L, a=1.):
    k = L / 9.; h = 2.9 * k; redondo(c, x - L / 2, yb - h, L, h - .45 * k, .35 * k); rgba(c, '#e7dcc0', a); c.fill_preserve(); rgba(c, '#1d1a16', a); c.set_line_width(4); c.stroke()
    c.rectangle(x - L / 2 + 3, yb - 1.30 * k, L - 6, .22 * k); rgba(c, AMB, a); c.fill()
    for i in range(6): redondo(c, x - L * .44 + i * L * .142, yb - h + .42 * k, L * .118, .95 * k, .1 * k); rgba(c, '#34506a', a); c.fill()
    redondo(c, x + L * .415, yb - h + .42 * k, L * .07, 1.1 * k, .08 * k); c.fill()
    for xx in (-.30, .30): c.arc(x + xx * L, yb - .48 * k, .48 * k, 0, TAU); rgba(c, '#1d1a16', a); c.fill(); c.arc(x + xx * L, yb - .48 * k, .2 * k, 0, TAU); rgba(c, '#9c978c', a); c.fill()
def cota(c, x0, x1, y, t, co='#ffffff', tam=46, a=1.):
    rgba(c, co, a); c.set_line_width(4); c.move_to(x0, y); c.line_to(x1, y); [(c.move_to(x, y - 16), c.line_to(x, y + 16)) for x in (x0, x1)]; c.stroke(); w = larg(t, tam) + 36; redondo(c, (x0 + x1) / 2 - w / 2, y - tam * .7, w, tam * 1.4, 8); rgba(c, '#0e0d0c', .95 * a); c.fill(); tx(c, t, (x0 + x1) / 2, y, tam, co, a=a)
def escala(tb, to, tp, t0=0., t1=99.):
    """bomba, micro-onibus e pessoa na mesma escala"""
    def f(c, t):
        L = 1180; x = 1010
        a = sv(t0, t0 + .4, t); bomba(c, x + (1 - a) * 260, 220, L, al=a); a2 = sv(tb, tb + .3, t)
        if a2 > 0: cota(c, x - L / 2, x + L / 2, 428, '9,1 METROS', a=a2)
        a3 = sv(to, to + .35, t); 
        if a3 > 0: onibus(c, x, 866, L * 9. / 9.14, a3)
        a4 = sv(tp, tp + .3, t)
        if a4 > 0: pessoa(c, 270, 866, L / 9.14 * 1.75, a=a4)
    return f
# ---------------------------------------------------------------- o aviao cargueiro visto de lado (nariz para a esquerda) e a saida pela rampa
def cargueiro(c, x, y, L, rampa=0., co='#39434d', al=1.):
    c.save(); c.translate(x, y); k = L / 30.; w = lambda *P: poli(c, [(a * k, b * k) for a, b in P]); rgba(c, co, al)
    w((8.5, -2.0), (15.2, -9.6), (17.6, -9.6), (16.2, -1.4)); c.fill()                       # deriva
    c.move_to(-14.6 * k, .2 * k); c.curve_to(-14.4 * k, -1.2 * k, -12.8 * k, -1.9 * k, -11.8 * k, -2.5 * k); c.curve_to(-10.5 * k, -3.1 * k, -9 * k, -3.1 * k, -8 * k, -3.1 * k); c.line_to(7 * k, -3.0 * k); c.line_to(16.6 * k, -1.9 * k); c.line_to(16.6 * k, -1.2 * k); c.line_to(6.3 * k, 2.1 * k); c.line_to(-11.5 * k, 2.1 * k); c.curve_to(-13.5 * k, 1.9 * k, -14.6 * k, 1.2 * k, -14.6 * k, .2 * k); c.close_path(); c.fill()
    rgba(c, '#232b33', al); w((-4.5, -3.2), (3.0, -3.2), (2.2, -4.0), (-3.6, -4.0)); c.fill()
    for xx in (-5.2, -3.0): redondo(c, xx * k, -3.6 * k, 4.6 * k, 1.25 * k, .5 * k); c.fill()
    rgba(c, '#cfe3ee', .75 * al); w((-12.9, -1.5), (-11.5, -2.3), (-10.6, -2.3), (-10.9, -1.4)); c.fill()
    if rampa > 0:                                                                            # a rampa abre para baixo, com a luz de dentro
        rgba(c, '#f2b233', .55 * al * rampa); w((6.3, 2.0), (6.3, -.9), (11.5, -.9), (10.6, .7)); c.fill(); c.save(); c.translate(6.3 * k, 2.1 * k); c.rotate(.30 * (1 - rampa) * -2 + .12 * rampa); rgba(c, '#232b33', al); c.rectangle(0, 0, 5.2 * k, .32 * k); c.fill(); c.restore()
    c.restore()
def paraquedas(c, x, y, r, a=1.):
    c.save(); c.translate(x, y); rgba(c, '#e7dcc0', a); c.move_to(0, -r); c.curve_to(r * 1.1, -r, r * 1.1, r, 0, r); c.curve_to(r * .28, r * .3, r * .28, -r * .3, 0, -r); c.close_path(); c.fill_preserve(); rgba(c, '#1d1a16', a); c.set_line_width(3); c.stroke(); c.restore()
def saida(t_avi, t_par, t_berco, t_cai, t0=0., t1=99.):
    """aviao parado no quadro, o berco sai pela rampa puxado pelo paraquedas, solta e a bomba cai guiada"""
    def f(c, t):
        a = sv(t0, t0 + .4, t); dx = 10 * sn(t * .7); dy = 7 * sn(t * 1.1); X, Y, L = 560 + dx, 250 + dy, 860; k = L / 30
        for i in range(9): yy = 120 + i * 83; x = (i * 391 + t * 900) % 2300 - 200; rgba(c, '#ffffff', .07 * a); redondo(c, x, yy, 220 + 40 * (i % 3), 5, 2); c.fill()
        u = lp(t_par, t_berco, t); e = u * u; bx, by = X + 5.5 * k + e * 560, Y + .9 * k + e * 120
        s_ = lp(t_berco, t_berco + 1.6, t); q = lp(t_berco, t_berco + 4.2, t)
        if t >= t_par - .1:
            if s_ < 1:       # berco com a plataforma
                px, py = bx + s_ * 340, by + .55 * k - s_ * 40; c.save(); c.translate(px, py); c.rotate(-.08 - s_ * .5); rgba(c, '#b5803b', 1 - s_ * .6); c.rectangle(-4.4 * k, 0, 8.8 * k, .34 * k); c.fill(); [(c.rectangle((-3.6 + i * 2.2) * k, -.55 * k, .3 * k, .55 * k), c.fill()) for i in range(4)]; c.restore(); cpx, cpy = px + 11 * k, py - 30; rgba(c, '#ffffff', .8 * (1 - s_ * .6)); c.set_line_width(2.5); [(c.move_to(px + 4 * k, py), c.line_to(cpx, cpy + d)) for d in (-50, 0, 50)]; c.stroke(); paraquedas(c, cpx, cpy, 66 * sv(t_par, t_par + .4, t), 1 - s_ * .6)
            bomba(c, bx + q * 60, by + q * q * 560, 9.14 * k, ang=math.pi - .06 - q * 1.15 if True else 0, aletas=sv(t_berco + .3, t_berco + 1.0, t))
        cargueiro(c, X, Y, L, sv(t_avi, t_avi + .7, t), al=a)
    return f
# ---------------------------------------------------------------- a explosao no ar, a onda de pressao e o vale
def chao_(c, perfil, y1=1085, co='#3a3228', bd='#6b5b45'):
    c.move_to(0, y1); [c.line_to(x, y) for x, y in perfil]; c.line_to(1920, y1); c.close_path(); rgba(c, co); c.fill_preserve(); rgba(c, bd); c.set_line_width(5); c.stroke()
def estouro(t_cai, t_exp, modo='plano', t0=0., rot=True):
    """corte de lado: a bomba estoura acima do chao e a pressao se espalha em aneis. modo 'vale': paredes e boca de tunel seguram a onda"""
    vale = modo == 'vale'; P_ = [(0, 790), (1920, 790)] if not vale else [(0, 330), (250, 360), (470, 560), (640, 780), (1220, 780), (1400, 540), (1640, 330), (1920, 300)]
    def f(c, t):
        cx, cy = (960, 640) if not vale else (930, 640)
        if not vale:
            for i, x in enumerate((150, 300, 470, 1420, 1590, 1760)): h = (70, 100, 60, 84, 110, 64)[i]; rgba(c, '#7c6f5c'); c.rectangle(x - 45, 790 - h, 90, h); c.fill(); rgba(c, '#2a241c'); [(c.rectangle(x - 28 + j * 32, 790 - h + 18, 16, 20), c.fill()) for j in range(2)]
        u = t - t_exp
        if u > 0:
            c.save()
            if not vale: c.rectangle(0, 0, 1920, 790); c.clip()
            else: poli(c, [(0, 0), (1920, 0), (1920, 300), (1640, 330), (1400, 540), (1220, 780), (640, 780), (470, 560), (250, 360), (0, 330)]); c.clip()
            for i in range(5):
                v = u - i * .28
                if v <= 0: continue
                r = 1180 * (1 - math.exp(-v * (1.0 if not vale else .8))); k = max(0., 1 - v / (3.6 if not vale else 6.)); rgba(c, '#ffe3a3' if i == 0 else '#f2b233', .75 * k); c.set_line_width(max(3, 30 * k)); c.arc(cx, cy, r, 0, TAU); c.stroke()
            g = C.RadialGradient(cx, cy, 5, cx, cy, 210); b = math.exp(-u * .9); g.add_color_stop_rgba(0, 1, .97, .86, .95 * b); g.add_color_stop_rgba(.5, .95, .70, .25, .6 * b); g.add_color_stop_rgba(1, .9, .5, .1, 0); c.set_source(g); c.arc(cx, cy, 210, 0, TAU); c.fill(); c.restore()
        chao_(c, P_)
        if vale:
            for sg, x, y in ((-1, 560, 672), (1, 1306, 662)):      # bocas de tunel
                c.save(); c.translate(x, y); rgba(c, '#14110d'); c.move_to(0, 46); c.line_to(sg * 330, 60); c.line_to(sg * 330, 6); c.line_to(0, -34); c.close_path(); c.fill()
                if u > .5:
                    for j in range(4): w = ((u * .55 + j * .25) % 1); rgba(c, '#f2b233', .8 * (1 - w) * min(1, u - .5)); c.set_line_width(9); c.move_to(sg * 320 * w, -30 + 34 * w); c.line_to(sg * 320 * w, 46 + 12 * w); c.stroke()
                c.restore()
        if u < .03: v = lp(t_cai, t_exp, t); bomba(c, cx, -140 + v * v * (cy - 100 + 140), 260, ang=math.pi / 2)
    return f
def raios(t_mostra, t135, t450, t1500=None, t_casas=99., t0=0.):
    """visto de cima, em escala: o que se disse em 2017 e o que a empresa Alcis mediu"""
    r_ = np.random.default_rng(5); cs = []
    while len(cs) < 38:
        a, d = r_.uniform(0, TAU), 145 * math.sqrt(r_.uniform(.02, 1)); x, y = d * math.cos(a), d * math.sin(a)
        if all(math.hypot(x - p_, y - q_) > 19 for p_, q_ in cs): cs.append((x, y))
    def f(c, t):
        zo = 1. if t1500 is None else 1 - sv(t1500[1], t1500[1] + .9, t); e0, e1 = .84, .235; E_ = e0 * (e1 / e0) ** (zo if t1500 is not None else 0.); cx, cy = 960, 470
        c.save(); c.rectangle(0, 0, 1920, 1080); c.clip(); rgba(c, '#ffffff', .05); c.set_line_width(2); st = 100 * E_; n = int(1100 / st) + 1; [(c.move_to(cx + i * st, 0), c.line_to(cx + i * st, 1080), c.move_to(0, cy + i * st), c.line_to(1920, cy + i * st)) for i in range(-n, n + 1)]; c.stroke()
        def circ(R, co, a, cheio=0., tr=()): c.arc(cx, cy, R * E_, 0, TAU); rgba(c, co, cheio * a); c.fill_preserve(); rgba(c, co, a); c.set_line_width(5); c.set_dash(tr); c.stroke(); c.set_dash(())
        if t1500 is not None and zo > 0: a = sv(t1500[0], t1500[0] + .5, t); circ(1500, '#c4342b', a * zo, .10, (26, 16)); a > 0 and tx(c, '1,5 KM: O QUE SE DISSE EM 2017', cx, 170, 54, '#ffffff', contorno='#0e0d0c', w=9, a=a * zo)
        a = sv(t450, t450 + .4, t); a > 0 and circ(450, '#8d8778', a, .0, (18, 14)); a2 = sv(t135, t135 + .4, t); a2 > 0 and circ(150, '#f2b233', a2, .22)
        for i, (x, y) in enumerate(cs):
            b = sv(t_casas + i * .03, t_casas + i * .03 + .15, t)
            if b > 0: rgba(c, '#c4342b', b); c.rectangle(cx + x * E_ - 6, cy + y * E_ - 6, 12, 12); c.fill()
        rgba(c, '#ffffff'); c.arc(cx, cy, 7, 0, TAU); c.fill(); c.restore()
    return f
# ---------------------------------------------------------------- 15.000 contra 11, na mesma escala
def hiroshima(ta, tb, t0=0.):
    def f(c, t):
        x0, w = 170, 1580; a = sv(t0, t0 + .3, t); tx(c, 'HIROSHIMA, 1945', x0, 235, 58, '#ffffff', ali=-1, a=a); u = sv(ta, ta + .9, t); redondo(c, x0, 290, max(2, w * u), 120, 8); rgba(c, '#c4342b'); c.fill()
        b = sv(ta + .5, ta + .8, t); b > 0 and tx(c, '15.000 TONELADAS DE TNT', x0 + 40, 350, 72, '#ffffff', ali=-1, a=b)
        d = sv(tb, tb + .3, t)
        if d > 0: tx(c, 'MOAB', x0, 545, 58, '#ffffff', ali=-1, a=d); c.rectangle(x0, 600, w * 11 / 15000, 120); rgba(c, AMB, d); c.fill(); c.move_to(x0 + 16, 660); c.line_to(x0 + 86, 660); rgba(c, '#ffffff', d); c.set_line_width(4); c.stroke(); tx(c, '11 TONELADAS', x0 + 104, 660, 72, AMB, ali=-1, a=d); tx(c, 'as duas barras estão na mesma escala', x0 + 104, 745, 38, '#cfc8b8', FC, ali=-1, a=d)
    return f
# ---------------------------------------------------------------- uranio: 5, 60 e 90 por cento
def enriquece(t5, t60, t90, t0=0.):
    def f(c, t):
        x0, w, y, h = 200, 1520, 430, 120; a = sv(t0, t0 + .3, t); redondo(c, x0, y, w, h, 12); rgba(c, '#ffffff', .12 * a); c.fill(); v = 5 * sv(t5, t5 + .4, t) if t60 > t5 and t < t60 else 60 * sv(t60, t60 + .9, t) if t < 90 else 60
        v = max(5 * sv(t5, t5 + .4, t), 60 * sv(t60, t60 + .9, t)); g = C.LinearGradient(x0, 0, x0 + w, 0); g.add_color_stop_rgba(0, .18, .55, .34, 1); g.add_color_stop_rgba(.5, .95, .70, .20, 1); g.add_color_stop_rgba(1, .77, .20, .17, 1); redondo(c, x0, y, max(3, w * v / 100), h, 12); c.set_source(g); c.fill()
        for p_, tt, n, l, co in ((5, t5, '5%', 'USINA DE ENERGIA', '#7fd1a0'), (60, t60, '60%', 'O QUE O IRÃ FAZIA', AMB), (90, t90, '90%', 'GRAU DE ARMA', '#ff8a7d')):
            b = sv(tt, tt + .3, t)
            if b > 0: x = x0 + w * p_ / 100; rgba(c, '#ffffff', b); c.set_line_width(5); c.move_to(x, y - 34); c.line_to(x, y + h + 34); c.stroke(); tx(c, n, x if p_ != 5 else x + 24, y - 92, 110, co, contorno='#0e0d0c', w=10, a=b); tx(c, l, x if p_ != 5 else x0 - 10, y + h + 74, 44, '#ffffff', ali=0 if p_ != 5 else -1, contorno='#0e0d0c', w=8, a=b)
    return f
# ---------------------------------------------------------------- a linha de 1953 a 2027, com os dois comecos
def historia(evs=(), t0=0., y=520, de=1950, ate_=2028, ini53=None, ini79=None, x0=150, x1=1770, al=1.):
    """evs = [(quando, ano, 'rotulo', cor, lado(-1 cima, 1 baixo), altura)]"""
    X = lambda a: x0 + (a - de) / (ate_ - de) * (x1 - x0)
    def f(c, t):
        a = sv(t0, t0 + .4, t); rgba(c, '#ffffff', .85 * a * al); c.set_line_width(6); c.move_to(x0, y); c.line_to(x0 + (x1 - x0) * a, y); c.stroke()
        for d in range(1950, 2030, 10): rgba(c, '#ffffff', .6 * a * al); c.set_line_width(3); c.move_to(X(d), y - 12); c.line_to(X(d), y + 12); c.stroke()
        for tt, ano, n, co, yy in ((ini53, 1953, '73 ANOS', IRA_, 96), (ini79, 1979, '47 ANOS', GOV, 196)):
            if tt is None: continue
            u = sv(tt, tt + 1.0, t)
            if u > 0: q = X(ano); b = X(2027); rgba(c, co); c.set_line_width(20); c.move_to(q, y + yy); c.line_to(q + (b - q) * u, y + yy); c.stroke(); c.set_line_width(5); c.move_to(q, y); c.line_to(q, y + yy + 10); c.stroke(); tx(c, str(ano), q - 18, y + yy, 54, '#ffffff', ali=1, contorno='#0e0d0c', w=8); u > .6 and tx(c, n, (q + b) / 2, y + yy - 2, 50, '#ffffff', contorno='#0e0d0c', w=12, a=(u - .6) / .4)
        for tt, ano, r, co, la, al_ in evs:
            b = sv(tt, tt + .3, t)
            if b <= 0: continue
            q = X(ano); y2 = y + la * al_; rgba(c, co, b); c.set_line_width(4); c.move_to(q, y); c.line_to(q, y2); c.stroke(); c.arc(q, y, 12 * b, 0, TAU); c.fill(); tm = 44; w_ = larg(r, tm) + 34; xx = min(max(q, x0 - 60 + w_ / 2), x1 + 60 - w_ / 2); redondo(c, xx - w_ / 2, y2 - 34, w_, 68, 8); rgba(c, '#0e0d0c', .94 * b); c.fill_preserve(); rgba(c, co, b); c.set_line_width(4); c.stroke(); tx(c, r, xx, y2 + 1, tm, '#ffffff', a=b)
    return f
# ---------------------------------------------------------------- a montanha: por que a MOAB nao chega la embaixo
def montanha(t_moab, t_gbu=None, t0=0.):
    P_ = [(0, 800), (260, 760), (520, 520), (760, 330), (960, 250), (1180, 340), (1420, 540), (1680, 750), (1920, 800)]
    def f(c, t):
        u = t - t_moab
        if 0 < u:
            c.save(); c.move_to(0, 0); c.line_to(0, 800); [c.line_to(*p_) for p_ in P_[1:-1]]; c.line_to(1920, 800); c.line_to(1920, 0); c.close_path(); c.clip()
            for i in range(4): v = max(0., u - i * .25); k = max(0., 1 - v / 3.); rgba(c, '#f2b233', .8 * k); c.set_line_width(max(2, 24 * k)); c.arc(820, 250, 700 * (1 - math.exp(-v)), 0, TAU); v > 0 and c.stroke()
            c.restore()
        chao_(c, P_, 1085, '#4a4034', '#8a775c')
        redondo(c, 770, 690, 400, 130, 10); rgba(c, '#16120e'); c.fill_preserve(); rgba(c, '#c9bb9a'); c.set_line_width(4); c.stroke()
        for i in range(9): redondo(c, 800 + i * 40, 722, 20, 72, 9); rgba(c, '#9fb3bf'); c.fill()
        rgba(c, '#16120e'); c.set_line_width(34); c.move_to(1170, 760); c.line_to(1560, 748); c.line_to(1690, 760); c.stroke()
        if u < 0: bomba(c, 820, -120 + 320 * lp(t_moab - 1., t_moab, t) ** 2, 190, ang=math.pi / 2)
        if t_gbu is not None and t > t_gbu:
            v = lp(t_gbu, t_gbu + 1.1, t); yy = -120 + v * v * 760; rgba(c, '#16120e', .9); c.set_line_width(20); yy > 290 and (c.move_to(1040, 285), c.line_to(1040, min(610, yy)), c.stroke())
            c.save(); c.translate(1040, min(545, yy)); c.rotate(math.pi / 2); poli(c, [(-95, -13), (60, -13), (100, 0), (60, 13), (-95, 13)]); rgba(c, '#c9c3b4'); c.fill_preserve(); rgba(c, '#1d1a16'); c.set_line_width(3); c.stroke(); c.restore()
    return f
def duas_bombas(ta, tb, t0=0.):
    """MOAB (gorda, casca fina) e GBU-57 (fina, parede de aco), na mesma escala, cortadas ao meio"""
    def f(c, t):
        k = 150; a = sv(ta, ta + .3, t); b = sv(tb, tb + .3, t)
        if a > 0: L = 9.14 * k * .9; bomba(c, 1060, 300, L, al=a); redondo(c, 1060 - L * .33, 300 - .40 * k * .9, L * .62, .80 * k * .9, 12); rgba(c, '#e5533f', .9 * a); c.fill()
        if b > 0:
            L = 6.2 * k * .9; D = .8 * k * .9; x0 = 1060 - L / 2; poli(c, [(x0, 620 - D / 2), (x0 + L * .80, 620 - D / 2), (x0 + L, 620), (x0 + L * .80, 620 + D / 2), (x0, 620 + D / 2)]); rgba(c, '#aeb6bd', b); c.fill_preserve(); rgba(c, '#1d1a16', b); c.set_line_width(4); c.stroke(); redondo(c, x0 + L * .10, 620 - D * .19, L * .55, D * .38, 8); rgba(c, '#e5533f', b); c.fill()
    return f
# ---------------------------------------------------------------- portas do final
def portas(ts, foco=None, rot=('ESCALADA', 'POLÍTICA', 'NEGOCIAÇÃO'), t0=0.):
    """tres portas; ts = hora em que cada uma acende (99 = apagada)"""
    def f(c, t):
        for i, n in enumerate(rot):
            x = 430 + i * 530; a = sv(ts[i], ts[i] + .5, t); w, h, y = 330, 520, 230; redondo(c, x - w / 2 - 22, y - 22, w + 44, h + 22, 8); rgba(c, '#2b241b'); c.fill(); c.rectangle(x - w / 2, y, w, h); rgba(c, '#15110c'); c.fill()
            if a > 0: g = C.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgba(0, .95, .72, .25, .95 * a); g.add_color_stop_rgba(1, .99, .90, .62, .95 * a); c.rectangle(x - w / 2, y, w, h); c.set_source(g); c.fill()
            ab = a * .62; poli(c, [(x - w / 2, y), (x - w / 2 + w * (1 - ab), y + 26 * ab), (x - w / 2 + w * (1 - ab), y + h - 0 + 16 * ab), (x - w / 2, y + h)]); rgba(c, '#6b4a30'); c.fill_preserve(); rgba(c, '#1d140c'); c.set_line_width(5); c.stroke(); c.arc(x - w / 2 + w * (1 - ab) - 30, y + h * .52, 10, 0, TAU); rgba(c, AMB); c.fill()
            tx(c, str(i + 1), x, y - 76, 84, AMB if a > .5 else '#8d8778', contorno='#0e0d0c', w=8); a > 0 and tx(c, n, x, y + h + 62, 58, '#ffffff', contorno='#0e0d0c', w=9, a=a)
    return f
def relogios(t47, t73, t0=0., y=330, vivo=True):
    """os dois calendarios do video: 47 (Trump, desde 1979) e 73 (o Ira, desde 1953)"""
    def f(c, t):
        for x, tt, n, q, s_, co in ((540, t47, 47, 'A CONTA DE TRUMP', 'desde 1979', GOV), (1380, t73, 73, 'A CONTA DO IRÃ', 'desde 1953', IRA_)):
            a = sv(tt, tt + .35, t)
            if a <= 0: continue
            c.save(); c.translate(0, (1 - a) * 40); redondo(c, x - 330, y - 200, 660, 560, 16); rgba(c, '#0e0d0c', .92 * a); c.fill_preserve(); rgba(c, co, a); c.set_line_width(6); c.stroke(); tx(c, q, x, y - 130, 62, '#ffffff', a=a); v = n * (1 - (1 - lp(tt, tt + .9, t)) ** 3); tx(c, str(int(round(v))), x, y + 70, 270, co, a=a); tx(c, 'ANOS', x, y + 246, 66, '#ffffff', a=a); tx(c, s_, x, y + 314, 42, '#cfc8b8', FC, a=a); c.restore()
    return f
def moldura(nome, anos, x=560, y=430, w=640, h=520):
    s, c = _tela(w + 120, h + 120); m = 60; redondo(c, m, m, w, h, 6); rgba(c, '#8a6a34'); c.fill(); redondo(c, m + 22, m + 22, w - 44, h - 44, 4); rgba(c, '#5d4520'); c.fill(); c.rectangle(m + 40, m + 40, w - 80, h - 80); rgba(c, PAP); c.fill(); L_ = nome.split('\n'); tm = min(cabe(l, 110, w - 130) for l in L_)
    for i, l in enumerate(L_): tx(c, l, m + w / 2, m + h * .40 + (i - (len(L_) - 1) / 2) * tm * 1.2, tm, TIN)
    tx(c, anos, m + w / 2, m + h * .76, 58, '#6a5a3a', FC); return som(_img(s), 14, 18, .5)
def MO(nome, anos, t0=.1, x=520, y=450, giro=-1.2): return Pousa(moldura(nome, anos), x, y, t0, 99., giro, (0, -60), 1.)
CONF = lambda x, y, t, tam=92: CB('CONFIRMADO', x, y, t, tam=tam, co=VDE)
DISP = lambda x, y, t, tam=92: CB('EM DISPUTA', x, y, t, tam=tam, co=LAR)
SEMP = lambda x, y, t, tam=80: CB('SEM PROVA PÚBLICA', x, y, t, tam=tam, co=VRM)
