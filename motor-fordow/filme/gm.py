"""Graficos do video Projeto Meridian (31/12/2026): o dossie continua em cima da mesa.
Tudo aqui e desenho nosso. A tela repete quem disse cada coisa: azul (GOV) e o Pentagono e quem defende o projeto,
verde-azulado (CRI) sao as entidades e os criticos, cinza (CIN) a imprensa e terceiros, ambar o fato e o destaque."""
import gn as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})
GOV, CRI = EUA, CUB
T_G, T_C2, T_A = hexrgb(GOV), hexrgb(CRI), hexrgb(AMB)
CID.update(quantico=(-77.29, 38.52), baltimore=(-76.61, 39.29), columbus=(-82.99, 39.96), kiev=(30.52, 50.45), genebra=(6.14, 46.20), minacu=(-48.22, -13.53),
           goiania=(-49.25, -16.68), canberra=(149.13, -35.28), teera=(51.39, 35.69), novayork=(-74.0, 40.71))
# ---------------------------------------------------------------- icones novos (desenho de -1 a 1, tinta unica)
def _ic_chip(c):
    redondo(c, -.42, -.42, .84, .84, .10); c.stroke(); redondo(c, -.20, -.20, .40, .40, .05); c.fill()
    for k in (-.24, 0, .24):
        for a, b in ((-.42, -.66), (.42, .66)): c.move_to(k, a); c.line_to(k, b); c.move_to(a, k); c.line_to(b, k)
    c.stroke()
def _ic_drone(c):
    for sx in (-1, 1):
        for sy in (-1, 1): c.move_to(0, 0); c.line_to(sx * .50, sy * .50); c.stroke(); c.arc(sx * .50, sy * .50, .24, 0, TAU); c.stroke()
    redondo(c, -.20, -.16, .40, .32, .08); c.fill()
def _ic_robo(c):
    redondo(c, -.40, -.34, .80, .66, .12); c.stroke(); c.arc(-.17, -.04, .09, 0, TAU); c.fill(); c.arc(.17, -.04, .09, 0, TAU); c.fill(); c.move_to(0, -.34); c.line_to(0, -.62); c.stroke(); c.arc(0, -.66, .07, 0, TAU); c.fill()
    c.move_to(-.18, .46); c.line_to(-.18, .70); c.move_to(.18, .46); c.line_to(.18, .70); c.stroke(); c.move_to(-.16, .16); c.line_to(.16, .16); c.stroke()
def _ic_laser(c):
    redondo(c, -.70, -.16, .52, .32, .06); c.fill(); c.move_to(-.18, 0); c.line_to(.42, 0); c.stroke()
    for a in (-.9, -.45, 0, .45, .9): c.move_to(.50 + .10 * math.cos(a), .10 * math.sin(a) * 2.2); c.line_to(.50 + .26 * math.cos(a), .26 * math.sin(a) * 2.2)
    c.stroke()
def _ic_dna(c):
    n = 28; pa = [(-.34 * math.sin(i / n * TAU * 1.5), -.70 + 1.40 * i / n) for i in range(n + 1)]
    for s_ in (1, -1):
        c.move_to(s_ * pa[0][0], pa[0][1]); [c.line_to(s_ * x, y) for x, y in pa[1:]]; c.stroke()
    for i in range(2, n, 4): x, y = pa[i]; c.move_to(x, y); c.line_to(-x, y)
    c.stroke()
def _ic_pessoa(c): c.arc(0, -.42, .24, 0, TAU); c.fill(); c.move_to(-.44, .70); c.curve_to(-.44, .04, .44, .04, .44, .70); c.close_path(); c.fill()
def _ic_satelite(c):
    c.save(); c.rotate(-.6); redondo(c, -.16, -.20, .32, .40, .05); c.fill(); redondo(c, -.74, -.14, .46, .28, .03); c.stroke(); redondo(c, .28, -.14, .46, .28, .03); c.stroke(); c.move_to(-.28, 0); c.line_to(-.16, 0); c.move_to(.16, 0); c.line_to(.28, 0); c.stroke(); c.restore()
    c.arc(.34, .44, .20, math.pi * 1.1, math.pi * 1.75); c.stroke(); c.arc(.34, .44, .36, math.pi * 1.1, math.pi * 1.75); c.stroke()
def _ic_foguete(c):
    c.move_to(0, -.76); c.curve_to(.30, -.40, .26, .10, .20, .40); c.line_to(-.20, .40); c.curve_to(-.26, .10, -.30, -.40, 0, -.76); c.fill(); c.move_to(-.20, .16); c.line_to(-.46, .50); c.line_to(-.20, .40); c.close_path(); c.fill()
    c.move_to(.20, .16); c.line_to(.46, .50); c.line_to(.20, .40); c.close_path(); c.fill(); c.move_to(-.10, .52); c.line_to(0, .78); c.line_to(.10, .52); c.stroke()
def _ic_submarino(c):
    c.save(); c.scale(1, .5); c.arc(0, .20, .66, 0, TAU); c.restore(); c.fill(); redondo(c, -.14, -.34, .30, .36, .06); c.fill(); c.move_to(.02, -.34); c.line_to(.02, -.60); c.line_to(.20, -.60); c.stroke(); c.move_to(-.64, .10); c.line_to(-.84, -.12); c.line_to(-.84, .32); c.close_path(); c.fill()
def _ic_tanque(c):
    redondo(c, -.66, .10, 1.32, .40, .20); c.fill(); redondo(c, -.34, -.24, .60, .36, .08); c.fill(); c.move_to(.24, -.10); c.line_to(.78, -.22); c.stroke()
def _ic_lupa(c): c.arc(-.12, -.12, .40, 0, TAU); c.stroke(); c.move_to(.18, .18); c.line_to(.62, .62); c.stroke()
def _ic_globo(c):
    c.arc(0, 0, .64, 0, TAU); c.stroke(); c.save(); c.scale(.42, 1); c.arc(0, 0, .64, 0, TAU); c.restore(); c.stroke(); c.move_to(-.64, 0); c.line_to(.64, 0); c.move_to(-.56, -.32); c.line_to(.56, -.32); c.move_to(-.56, .32); c.line_to(.56, .32); c.stroke()
def _ic_antena(c):
    c.save(); c.rotate(-.5); c.save(); c.scale(1, .36); c.arc(0, 0, .56, 0, TAU); c.restore(); c.stroke(); c.move_to(0, 0); c.line_to(0, -.40); c.stroke(); c.arc(0, -.44, .06, 0, TAU); c.fill(); c.restore(); c.move_to(.08, .12); c.line_to(.08, .66); c.move_to(-.22, .66); c.line_to(.38, .66); c.stroke()
def _ic_ima(c):
    c.set_line_width(.26); c.set_line_cap(C.LINE_CAP_BUTT); c.arc(0, -.04, .40, math.pi, TAU); c.stroke(); c.move_to(-.40, -.04); c.line_to(-.40, .56); c.move_to(.40, -.04); c.line_to(.40, .56); c.stroke()
def _ic_lua(c): c.arc(0, 0, .62, .6, .6 + math.pi * 1.5); c.curve_to(.10, .30, -.12, -.20, .51, .35); c.fill()
def _ic_documento(c): redondo(c, -.40, -.60, .80, 1.20, .06); c.stroke(); [(c.move_to(-.22, -.30 + i * .22), c.line_to(.22 if i < 3 else .02, -.30 + i * .22)) for i in range(4)]; c.stroke()
def _ic_megafone(c): c.move_to(-.56, -.16); c.line_to(-.10, -.16); c.line_to(.50, -.52); c.line_to(.50, .52); c.line_to(-.10, .16); c.line_to(-.56, .16); c.close_path(); c.fill(); c.move_to(-.36, .16); c.line_to(-.26, .62); c.stroke()
def _ic_olho(c): c.move_to(-.70, 0); c.curve_to(-.30, -.52, .30, -.52, .70, 0); c.curve_to(.30, .52, -.30, .52, -.70, 0); c.stroke(); c.arc(0, 0, .22, 0, TAU); c.fill()
def _ic_onda(c):
    for r in (.24, .44, .64): c.arc(-.40, 0, r, -.7, .7); c.stroke()
    c.arc(-.40, 0, .10, 0, TAU); c.fill()
def _ic_mundo_pin(c): c.arc(0, -.20, .36, math.pi, TAU); c.line_to(0, .66); c.close_path(); c.fill()
def _ic_tunel(c): c.move_to(-.74, -.30); c.line_to(.74, -.30); c.stroke(); c.arc(0, .40, .46, math.pi, TAU); c.line_to(.46, .62); c.line_to(-.46, .62); c.close_path(); c.fill()
def _ic_fabrica(c): c.move_to(-.64, .60); c.line_to(-.64, -.06); c.line_to(-.24, .22); c.line_to(-.24, -.06); c.line_to(.16, .22); c.line_to(.16, -.56); c.line_to(.40, -.56); c.line_to(.40, .22); c.line_to(.64, .22); c.line_to(.64, .60); c.close_path(); c.fill()
def _ic_cerebro(c):
    c.arc(-.20, -.12, .34, 0, TAU); c.arc(.20, -.12, .34, 0, TAU); c.arc(0, .20, .36, 0, TAU); c.fill(); c.set_source_rgba(*cor(PAP)); c.set_line_width(.07); c.move_to(0, -.40); c.line_to(0, .50); c.move_to(0, -.10); c.line_to(-.30, -.10); c.move_to(0, .16); c.line_to(.30, .16); c.stroke()
def _ic_aperto(c):
    c.arc(-.34, 0, .30, 0, TAU); c.stroke(); c.arc(.34, 0, .30, 0, TAU); c.stroke(); c.move_to(-.04, 0); c.line_to(.04, 0); c.stroke()
ICS.update(chip=_ic_chip, drone=_ic_drone, robo=_ic_robo, laser=_ic_laser, dna=_ic_dna, pessoa=_ic_pessoa, satelite=_ic_satelite, foguete=_ic_foguete, submarino=_ic_submarino, tanque=_ic_tanque,
           lupa=_ic_lupa, globo=_ic_globo, antena=_ic_antena, ima=_ic_ima, lua=_ic_lua, documento=_ic_documento, megafone=_ic_megafone, olho=_ic_olho, onda=_ic_onda, pino=_ic_mundo_pin, fabrica=_ic_fabrica,
           cerebro=_ic_cerebro, aperto=_ic_aperto, tunel=_ic_tunel)
# ---------------------------------------------------------------- a fita do discurso (52 minutos, seis anuncios)
def fita(pos, marcas=(), total=52., t0=0., t1=99., y=250, x0=280, x1=1640, titulo='O DISCURSO', sub='52 minutos'):
    """linha do tempo de um discurso: pos(t) = minuto onde esta o cursor; marcas = [(minuto, 'rotulo', cor, quando)]"""
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            redondo(c, x0 - 70, y - 150, x1 - x0 + 140, 300, 16); c.set_source_rgba(*cor('#0e0d0c', .86)); c.fill(); tx(c, titulo, x0, y - 100, 54, AMB, ali=-1); tx(c, sub, x1, y - 100, 38, '#ffffff', FC, ali=1)
            redondo(c, x0, y - 14, x1 - x0, 28, 14); c.set_source_rgba(1, 1, 1, .16); c.fill(); m = pos(t) if callable(pos) else pos; xm = x0 + (x1 - x0) * min(1., max(0., m / total)); redondo(c, x0, y - 14, max(28, xm - x0), 28, 14); c.set_source_rgba(*cor(AMB)); c.fill()
            for mi, rot, co, tq in marcas:
                a = sv(tq, tq + .25, t)
                if a <= 0: continue
                x = x0 + (x1 - x0) * mi / total; c.arc(x, y, 20, 0, TAU); c.set_source_rgba(*cor(co, a)); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c', a)); c.set_line_width(4); c.stroke()
                if rot: tx(c, rot, x, y + 66, 40, '#ffffff', FC, a=a)
            c.arc(xm, y, 13, 0, TAU); c.set_source_rgba(1, 1, 1, 1); c.fill(); tx(c, f'{int(m):02d}:{int(m % 1 * 60):02d}', xm, y - 46, 40, '#ffffff', FM)
        _grupo(c, k, d, 24)
    return f
# ---------------------------------------------------------------- a linha dos dias (setembro de 2026 a fevereiro de 2027)
_ME = [('SET', 30), ('OUT', 31), ('NOV', 30), ('DEZ', 31), ('JAN', 31), ('FEV', 28)]
def dia_n(d, m):
    """numero do dia contado de 1 de setembro de 2026 (m: 9..12, 1, 2)"""
    k = {9: 0, 10: 1, 11: 2, 12: 3, 1: 4, 2: 5}[m]; return sum(n for _, n in _ME[:k]) + d - 1
def linha(eventos=(), agora=None, faixa=None, t0=0., t1=99., y=300, x0=170, x1=1750, de=(1, 9), ate=(10, 2), fundo=True, rot_y=92):
    """linha do tempo em dias. eventos = [(dia_n, 'rotulo', cor, quando, lado)] (lado: -1 em cima, 1 embaixo); agora(t) = dia do cursor;
    faixa = (dia_a, dia_b(t) ou numero, cor): trecho pintado"""
    d0, d1 = dia_n(*de), dia_n(*ate); X = lambda d: x0 + (x1 - x0) * (d - d0) / (d1 - d0)
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def de_():
            if fundo: redondo(c, x0 - 70, y - 190, x1 - x0 + 140, 400, 16); c.set_source_rgba(*cor('#0e0d0c', .86)); c.fill()
            c.set_source_rgba(1, 1, 1, .30); c.set_line_width(6); c.move_to(x0, y); c.line_to(x1, y); c.stroke(); a = 0
            for i, (n, q) in enumerate(_ME):
                if d0 <= a <= d1: c.set_source_rgba(1, 1, 1, .5); c.set_line_width(3); c.move_to(X(a), y - 16); c.line_to(X(a), y + 16); c.stroke()
                if d0 <= a + q / 2 <= d1: tx(c, n + (' 2027' if i == 4 else ''), X(a + q / 2), y + 42, 30, '#b9b3a3', FC)
                a += q
            if faixa:
                fa, fb, fco = faixa; fb = fb(t) if callable(fb) else fb
                if fb > fa: redondo(c, X(fa), y - 9, X(fb) - X(fa), 18, 9); c.set_source_rgba(*cor(fco)); c.fill()
            for ev in eventos:
                d, rot, co, tq = ev[:4]; lado = ev[4] if len(ev) > 4 else -1; a = sv(tq, tq + .25, t)
                if a <= 0: continue
                x = X(d); yy = y + lado * rot_y; c.set_source_rgba(*cor(co, a)); c.set_line_width(4); c.move_to(x, y); c.line_to(x, yy - lado * 26); c.stroke(); c.arc(x, y, 13, 0, TAU); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c', a)); c.set_line_width(3); c.stroke()
                tx(c, rot, min(max(x, x0 + larg(rot, 36, FC) / 2 - 40), x1 - larg(rot, 36, FC) / 2 + 40), yy, 36, co, FC, contorno='#0e0d0c', w=6, a=a)
            if agora is not None: x = X(agora(t) if callable(agora) else agora); c.set_source_rgba(1, 1, 1, 1); c.arc(x, y, 9, 0, TAU); c.fill()
        _grupo(c, k, de_, 24)
    return f
# ---------------------------------------------------------------- 21 pessoas (19 de fora, 2 do governo)
def grade(n, pintados, t0=0., t1=99., x=960, y=470, cols=7, passo=150, tam=58, co_a=AMB, co_b=GOV, n_b=0, base='#5b5446'):
    """n bonecos em fila; pintados(t) = quantos ja ganharam a cor A (da esquerda para a direita); os n_b ultimos ganham a cor B junto com o ultimo A"""
    lin = (n + cols - 1) // cols
    def f(c, t):
        k = sv(t0, t0 + .3, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            q = pintados(t) if callable(pintados) else pintados
            for i in range(n):
                r, cl = divmod(i, cols); nl = min(cols, n - r * cols); cx = x + (cl - (nl - 1) / 2) * passo; cy = y + (r - (lin - 1) / 2) * passo * 1.12
                co = base
                if i >= n - n_b: co = co_b if q >= n - n_b else base
                elif i < q: co = co_a
                c.save(); c.translate(cx, cy); c.scale(tam, tam); c.set_source_rgba(*cor('#0e0d0c')); c.arc(0, -.42, .30, 0, TAU); c.fill(); c.move_to(-.52, .78); c.curve_to(-.52, -.02, .52, -.02, .52, .78); c.close_path(); c.fill()
                c.set_source_rgba(*cor(co)); _ic_pessoa(c); c.restore()
        _grupo(c, k, d, 24)
    return f
# ---------------------------------------------------------------- setas que crescem (para ligar fichas)
def setas(lista, t1=99., w=9):
    """lista = [(x0, y0, x1, y1, quando, cor)]"""
    def f(c, t):
        k = 1 - sv(t1 - .25, t1, t)
        if k <= 0: return
        def d(): [seta(c, x0, y0, x1, y1, co, w, sv(tq, tq + .45, t)) for x0, y0, x1, y1, tq, co in lista]
        _grupo(c, k, d, 0)
    return f
# ---------------------------------------------------------------- de debaixo da terra ate alem da Lua
def dominios(u, t0=0., t1=99., meio='#ffffff', sobe=30):
    """seis estacoes numa subida: subsolo, fundo do mar, terra, ar, orbita, Lua. u(t) de 0 a 6 = quantas ja acenderam"""
    E_ = [('SUBSOLO', 250, 760, 'tunel'), ('FUNDO DO MAR', 530, 690, 'submarino'), ('TERRA', 810, 590, 'tanque'), ('AR', 1090, 470, 'caca'), ('ÓRBITA', 1370, 340, 'satelite'), ('ALÉM DA LUA', 1650, 210, 'lua')]
    E_ = [(r_, x_, y_ - sobe, i_) for r_, x_, y_, i_ in E_]   # a escada inteira acima da faixa da legenda
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            q = u(t) if callable(u) else u; c.set_line_cap(C.LINE_CAP_ROUND)
            c.set_source_rgba(1, 1, 1, .18); c.set_line_width(10); c.move_to(E_[0][1], E_[0][2]); [c.line_to(x, y) for _, x, y, _ in E_[1:]]; c.stroke()
            for i in range(len(E_) - 1):
                a = min(1., max(0., q - 1 - i))
                if a > 0: (x0, y0), (x1, y1) = E_[i][1:3], E_[i + 1][1:3]; c.set_source_rgba(*cor(AMB)); c.set_line_width(12); c.move_to(x0, y0); c.line_to(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a); c.stroke()
            for i, (rot, x, y, ic) in enumerate(E_):
                a = min(1., max(0., (q - i) * 3)); R = 62
                c.arc(x, y, R, 0, TAU); c.set_source_rgba(*cor(PAP if a > 0 else '#3a362f')); c.fill_preserve(); c.set_source_rgba(*cor(AMB if a > 0 else '#6b6558')); c.set_line_width(6); c.stroke()
                c.save(); c.translate(x, y); c.scale(R * .62, R * .62); c.set_source_rgba(*cor(TIN if a > 0 else '#8d8778')); c.set_line_width(.11); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); ICS[ic](c); c.restore()
                if a > 0: tx(c, rot, x, y + R + 44, 40, '#ffffff' if i in (0, len(E_) - 1) else meio, FC, contorno='#0e0d0c', w=7, a=a)
        _grupo(c, k, d, 24)
    return f
# ---------------------------------------------------------------- o espaco entre a Terra e a Lua
def cislunar(u, t0=0., t1=99., rot=True):
    """Terra a esquerda, Lua a direita; u(t) de 0 a 1 pinta a faixa entre as duas. Fora de escala, e o desenho diz"""
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            q = u(t) if callable(u) else u; xt, xl, y = 360, 1560, 480
            if q > 0:
                g = C.LinearGradient(xt, 0, xt + (xl - xt) * q, 0); g.add_color_stop_rgba(0, *cor(AMB, .50)); g.add_color_stop_rgba(1, *cor(AMB, .16)); c.move_to(xt, y - 150); c.line_to(xt + (xl - xt) * q, y - 40 - 110 * (1 - q)); c.line_to(xt + (xl - xt) * q, y + 40 + 110 * (1 - q)); c.line_to(xt, y + 150); c.close_path(); c.set_source(g); c.fill()
            for r, al in ((200, .34), (270, .22)): c.arc(xt, y, r, -1.1, 1.1); c.set_source_rgba(1, 1, 1, al); c.set_line_width(3); c.set_dash([10, 10]); c.stroke()
            c.set_dash([]); g = C.RadialGradient(xt - 50, y - 50, 20, xt, y, 150); g.add_color_stop_rgba(0, *cor('#6fb1ff')); g.add_color_stop_rgba(1, *cor('#1c4fa8')); c.arc(xt, y, 150, 0, TAU); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c')); c.set_line_width(5); c.stroke()
            g = C.RadialGradient(xl - 16, y - 16, 6, xl, y, 46); g.add_color_stop_rgba(0, *cor('#f1ede2')); g.add_color_stop_rgba(1, *cor('#9a968c')); c.arc(xl, y, 46, 0, TAU); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c')); c.set_line_width(5); c.stroke()
            if rot: tx(c, 'TERRA', xt, y + 212, 46, '#ffffff', FC, contorno='#0e0d0c', w=7); tx(c, 'LUA', xl, y + 108, 46, '#ffffff', FC, contorno='#0e0d0c', w=7); tx(c, 'desenho fora de escala', 960, 800, 30, '#b9b3a3', FC, it=True)
            if q > .6: tx(c, 'ESPAÇO CISLUNAR', (xt + xl) / 2 + 40, y, 76, '#ffffff', contorno='#0e0d0c', w=12, a=sv(.6, 1., q))
        _grupo(c, k, d, 24)
    return f
# ---------------------------------------------------------------- quem pergunta e quem responde
def ciclo(t0=0., fora=99., t1=99.):
    """duas caixas com a mesma etiqueta e duas setas em roda; em `fora`, entra uma terceira caixa pela direita"""
    w, h = 440, 180
    def cx_(c, x, y, tit_, sub, co, a=1.):
        redondo(c, x - w / 2, y - h / 2, w, h, 14); c.set_source_rgba(*cor(PAP, a)); c.fill_preserve(); c.set_source_rgba(*cor(co, a)); c.set_line_width(8); c.stroke(); tx(c, tit_, x, y - 28, cabe(tit_, 52, w - 50), TIN, a=a); tx(c, sub, x, y + 40, 36, co, FC, a=a)
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            e = sv(fora, fora + .6, t); xa, xb, y = 600 - 270 * e, 1320 - 450 * e, 430
            for s_, a0 in ((1, sv(t0 + .5, t0 + 1.1, t)), (-1, sv(t0 + 1.2, t0 + 1.8, t))):
                if a0 <= 0: continue
                c.set_source_rgba(*cor(GOV)); c.set_line_width(12); c.set_line_cap(C.LINE_CAP_ROUND); x0_, x1_ = (xa + 150, xb - 150) if s_ > 0 else (xb - 150, xa + 150); yy = y - s_ * 140; c.move_to(x0_, yy + s_ * 40); c.curve_to(x0_ + (x1_ - x0_) * .25, yy - s_ * 30, x0_ + (x1_ - x0_) * .75, yy - s_ * 30, x0_ + (x1_ - x0_) * a0, yy + s_ * 40 * (1 if a0 >= 1 else .2)); c.stroke()
                if a0 >= 1: c.move_to(x1_, yy + s_ * 56); c.line_to(x1_ - (30 if s_ > 0 else -30), yy + s_ * 10); c.line_to(x1_ + (22 if s_ > 0 else -22), yy + s_ * 8); c.close_path(); c.fill()
            cx_(c, xa, y, 'QUEM PERGUNTA', 'o Pentágono', GOV); cx_(c, xb, y, 'QUEM RESPONDE', 'o Pentágono', GOV)
            if e > 0: xc = 1540 + 300 * (1 - e); cx_(c, xc, y, 'GENTE DE FORA', 'chamada por Hegseth', AMB, e); seta(c, xc - w / 2 - 14, y, xb + w / 2 + 16, y, AMB, 10, sv(fora + .5, fora + 1., t))
        _grupo(c, k, d, 24)
    return f
# ---------------------------------------------------------------- regua do horizonte (dez a vinte anos)
def regua(t0=0., ta=.6, t1=99., y=480):
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            x0, x1 = 260, 1660; X = lambda a: x0 + (x1 - x0) * a / 22; redondo(c, x0 - 80, y - 170, x1 - x0 + 160, 360, 16); c.set_source_rgba(*cor('#0e0d0c', .86)); c.fill()
            u = sv(ta, ta + .9, t); redondo(c, X(10), y - 34, max(2, (X(20) - X(10)) * u), 68, 10); c.set_source_rgba(*cor(AMB, .9)); c.fill()
            c.set_source_rgba(1, 1, 1, .7); c.set_line_width(6); c.move_to(x0, y); c.line_to(x1, y); c.stroke()
            for a, r in ((0, 'HOJE'), (10, '+10 ANOS'), (20, '+20 ANOS')): c.set_source_rgba(1, 1, 1, 1); c.set_line_width(6); c.move_to(X(a), y - 46); c.line_to(X(a), y + 46); c.stroke(); tx(c, r, X(a), y + 96, 46, '#ffffff', FC)
            if u > .5: tx(c, 'O HORIZONTE DO ESTUDO', X(15), y - 100, 50, AMB, a=sv(.5, 1., u))
        _grupo(c, k, d, 24)
    return f
# ---------------------------------------------------------------- pecas de papel
@functools.lru_cache(40)
def camiseta(txt='THIS IS WAR', sub='“Isto é guerra”', w=520):
    """camiseta desenhada por nos, com a frase no peito"""
    h = int(w * 1.02); m = 30; s, c = _tela(w + 2 * m, h + 2 * m + 70); c.translate(m, m); k = w / 10.
    P_ = [(3.2, .2), (4.0, .9), (6.0, .9), (6.8, .2), (10., 1.9), (8.9, 4.0), (7.7, 3.5), (7.7, 10.), (2.3, 10.), (2.3, 3.5), (1.1, 4.0), (0., 1.9)]
    c.move_to(P_[0][0] * k, P_[0][1] * k); [c.line_to(x * k, y * k) for x, y in P_[1:]]; c.close_path(); c.set_source_rgba(*cor('#22261f')); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c')); c.set_line_width(6); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
    c.arc(5 * k, .9 * k, 1.0 * k, 0, math.pi); c.set_source_rgba(*cor('#0e0d0c')); c.set_line_width(5); c.stroke(); tx(c, txt, 5 * k, 5.2 * k, cabe(txt, 1.3 * k, 4.6 * k), '#f1e7d0'); tx(c, sub, 5 * k, h + 36, 46, '#ffffff', FC, contorno='#0e0d0c', w=7)
    return som(_img(s), 8, 10, .42)
@functools.lru_cache(8)
def post_sp(w=560, h=640):
    """publicacao de rede social generica, sem marca: so a mancha, com o lugar da data vazio"""
    m = 30; s, c = _tela(w + 2 * m, h + 2 * m); redondo(c, m, m, w, h, 26); c.set_source_rgba(*cor('#fbfaf6')); c.fill_preserve(); c.set_source_rgba(*cor('#b9ab8c')); c.set_line_width(3); c.stroke()
    c.arc(m + 62, m + 66, 34, 0, TAU); c.set_source_rgba(*cor('#c9c2b0')); c.fill(); redondo(c, m + 112, m + 46, 200, 18, 9); c.fill(); redondo(c, m + 112, m + 74, 120, 14, 7); c.set_source_rgba(*cor('#dcd6c6')); c.fill()
    redondo(c, m + 24, m + 124, w - 48, 300, 14); c.set_source_rgba(*cor('#1d2536')); c.fill(); tx(c, 'PROJETO MERIDIAN', m + w / 2, m + 250, cabe('PROJETO MERIDIAN', 70, w - 110), '#ffffff'); tx(c, 'Musk vai coliderar', m + w / 2, m + 320, 34, '#c9d4ea', FC)
    c.set_source_rgba(*cor('#c9c2b0')); [redondo(c, m + 24, m + 454 + i * 34, (w - 48) * (1, .86, .6)[i], 16, 8) for i in range(3)]; c.fill()
    c.set_dash([10, 8]); redondo(c, m + 24, m + 566, 230, 50, 10); c.set_source_rgba(*cor(VRM)); c.set_line_width(4); c.stroke(); c.set_dash([]); tx(c, 'DATA: ?', m + 139, m + 592, 34, VRM, FC); return som(_img(s), 10, 12, .45)
@functools.lru_cache(60)
def folha(titulo, linhas=(), w=620, h=None, carimbo=None, tam=58, sub='', co=TIN, maq=True):
    """folha datilografada: titulo, subtitulo e linhas escritas (ou riscos de texto, se a linha for '')"""
    hl = 46; h = h or 150 + len(linhas) * hl + 40; m = 30; s, c = _tela(w + 2 * m, h + 2 * m); _papel(c, m, m, w, h, 4, '#f6f1e4', '#b9ab8c'); tx(c, titulo, m + w / 2, m + 56, cabe(titulo, tam, w - 60), co)
    if sub: tx(c, sub, m + w / 2, m + 106, cabe(sub, 28, w - 60, FM), '#5b5446', FM)
    for i, l in enumerate(linhas):
        y = m + 160 + i * hl
        if l: tx(c, l, m + 44, y, cabe(l, 32, w - 88, FM if maq else FC), TIN, FM if maq else FC, ali=-1)
        else: c.set_source_rgba(*cor('#8d8778', .8)); c.set_line_width(5); c.move_to(m + 44, y); c.line_to(m + w - (44 if i % 3 else 160), y); c.stroke()
    return som(_img(s), 8, 9, .42)
def FO(titulo, x, y, t0, linhas=(), t1=99., giro=-1.5, w=620, h=None, tam=58, sub='', co=TIN, de=(0, -70), esc=1.): return Pousa(folha(titulo, tuple(linhas), w, h, None, tam, sub, co), x, y, t0, t1, giro, de, esc, .34, .8)
# ---------------------------------------------------------------- formacao: piloto humano e alas-robo
def formacao(t0=0., ta=.8, t1=99.):
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            for i, (x, y, tam, co, rot, tq) in enumerate(((960, 360, 150, '#e9edf5', 'PILOTO HUMANO', t0), (620, 560, 110, AMB, 'ALA-ROBÔ', ta), (1300, 560, 110, AMB, 'ALA-ROBÔ', ta + .25))):
                a = sv(tq, tq + .3, t)
                if a <= 0: continue
                c.save(); c.translate(x, y + (1 - a) * 60); c.scale(tam, tam); c.set_source_rgba(*cor('#0e0d0c', a)); c.set_line_width(.16); c.set_line_join(C.LINE_JOIN_ROUND); ICS['caca'](c); c.set_source_rgba(*cor(co, a)); c.set_line_width(.05); ICS['caca'](c); c.restore(); tx(c, rot, x, y + tam + 46, 44, co, FC, contorno='#0e0d0c', w=7, a=a)
            for x in (620, 1300):
                a = sv(ta + .5, ta + 1., t)
                if a > 0: c.set_source_rgba(*cor(AMB, .8 * a)); c.set_line_width(5); c.set_dash([14, 12]); c.move_to(960 + (x - 960) * .25, 420); c.line_to(x + (960 - x) * .2, 520); c.stroke(); c.set_dash([])
        _grupo(c, k, d, 24)
    return f
# ---------------------------------------------------------------- rede: um programa no meio, as maquinas em volta
def rede(t0=0., t1=99., centro='O PROGRAMA', nos=('drone', 'caca', 'submarino', 'satelite', 'navio', 'antena')):
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            cx, cy, R = 960, 470, 300
            for i, ic in enumerate(nos):
                a = sv(t0 + .3 + i * .18, t0 + .6 + i * .18, t)
                if a <= 0: continue
                an = -math.pi / 2 + i * TAU / len(nos); x, y = cx + R * 1.75 * math.cos(an), cy + R * math.sin(an); c.set_source_rgba(*cor(AMB, a)); c.set_line_width(6); c.set_dash([4, 14]); c.set_line_cap(C.LINE_CAP_ROUND); c.move_to(cx, cy); c.line_to(cx + (x - cx) * a, cy + (y - cy) * a); c.stroke(); c.set_dash([])
                c.arc(x, y, 66, 0, TAU); c.set_source_rgba(*cor(PAP, a)); c.fill_preserve(); c.set_source_rgba(*cor(TIN, a)); c.set_line_width(5); c.stroke(); c.save(); c.translate(x, y); c.scale(40, 40); c.set_source_rgba(*cor(TIN, a)); c.set_line_width(.11); c.set_line_cap(C.LINE_CAP_ROUND); ICS[ic](c); c.restore()
            redondo(c, cx - 230, cy - 70, 460, 140, 18); c.set_source_rgba(*cor(AMB)); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c')); c.set_line_width(6); c.stroke(); tx(c, centro, cx, cy + 2, cabe(centro, 64, 410), TIN)
        _grupo(c, k, d, 24)
    return f
# ---------------------------------------------------------------- planta: do palco a sala protegida
def planta(t0=0., ta=.8, t1=99.):
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            y = 470; redondo(c, 240, y - 120, 420, 240, 14); c.set_source_rgba(*cor(PAP)); c.fill_preserve(); c.set_source_rgba(*cor(TIN)); c.set_line_width(6); c.stroke(); tx(c, 'PALCO', 450, y - 16, 70, TIN); tx(c, 'do discurso', 450, y + 46, 36, '#5b5446', FC)
            u = sv(ta, ta + .9, t)
            if u > 0:
                c.set_source_rgba(*cor(AMB)); c.set_line_width(8); c.set_dash([18, 14]); c.move_to(680, y); c.line_to(680 + 560 * u, y); c.stroke(); c.set_dash([])
                if u > .5: tx(c, 'MENOS DE 200 METROS', 960, y - 50, 44, AMB, contorno='#0e0d0c', w=8, a=sv(.5, 1., u))
            a = sv(ta + .8, ta + 1.1, t)
            if a > 0:
                redondo(c, 1260, y - 120, 420, 240, 14); c.set_source_rgba(*cor('#2a2f3a', a)); c.fill_preserve(); c.set_source_rgba(*cor(AMB, a)); c.set_line_width(8); c.stroke(); c.save(); c.translate(1470, y - 26); c.scale(60, 60); c.set_source_rgba(*cor(AMB, a)); c.set_line_width(.12); ICS['cadeado'](c); c.restore(); tx(c, 'SALA PROTEGIDA', 1470, y + 76, 44, '#ffffff', a=a)
        _grupo(c, k, d, 24)
    return f
# ---------------------------------------------------------------- foto de fundo com escuro (painel de texto por cima)
def faixa_txt(linhas, t0=0., t1=99., y=420, tam=64, co='#ffffff', vao=1.5, x=960, quando=None):
    """linhas de texto grande, centradas, uma embaixo da outra; quando = [hora de cada linha]"""
    sp = [tit(l, tam, co if not isinstance(co, (list, tuple)) else co[i], '#0e0d0c', FT) for i, l in enumerate(linhas)]
    return J(*[Pop(s_, x, y + i * tam * vao, (quando[i] if quando else t0 + i * .25), t1, 0., 1., 1.5) for i, s_ in enumerate(sp)])
def _ic_engrenagem(c):
    for i in range(8): c.save(); c.rotate(TAU * i / 8); c.rectangle(-.13, -.78, .26, .30); c.fill(); c.restore()
    c.set_line_width(.24); c.arc(0, 0, .42, 0, TAU); c.stroke()
ICS['engrenagem'] = _ic_engrenagem
def trio(sobe=(-1., -1., -1.), cores=None, t0=0., t1=99., x=960, y=470, passo=330, tam=150, plateia=True):
    """a plateia sentada (bonecos pequenos) e tres de pe. sobe[i] = hora em que o boneco i se levanta (-1: ja esta de pe). Desenho nosso: nao e retrato de ninguem"""
    cores = cores or (AMB, AMB, AMB)
    def bon(c, cx, cy, e, co):
        c.save(); c.translate(cx, cy); c.scale(e, e); c.set_source_rgba(*cor('#0e0d0c')); c.arc(0, -.42, .30, 0, TAU); c.fill(); c.move_to(-.52, .78); c.curve_to(-.52, -.02, .52, -.02, .52, .78); c.close_path(); c.fill(); c.set_source_rgba(*cor(co)); _ic_pessoa(c); c.restore()
    def f(c, t):
        k = sv(t0, t0 + .3, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            if plateia:
                for r in range(3):
                    for i in range(15): bon(c, x + (i - 7) * 116 + (r % 2) * 58 - 29, y + 150 + r * 80, 40, '#5b5446')
            for i in range(3):
                u = sv(sobe[i], sobe[i] + .35, t); bon(c, x + (i - 1) * passo, y - 30 - 80 * u, tam * (.60 + .40 * u), cores[i] if u > .5 else '#8d8778')
        _grupo(c, k, d, 24)
    return f
