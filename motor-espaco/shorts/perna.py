"""Short 2: o foguete que nao tem perna. Tudo narrador: 0 abre, 1 torre pega, 2 parte de baixo, 3 pegaram, 4 a nave, 5 dezoito segundos, 6 as duas, 7 baliza."""
from sh_base import *
S = Short('perna'); L = S.L; p, t0, t1 = L.p, L.t0, L.t1; TOT = L.dur
TC = t0(3) - .36            # batida dos bracos no Super Heavy
TB = t0(6) - .34            # batida dos bracos na nave
def CronoV(f, t0_=-1., t1_=99., casas=1, y=400, rot='SEGUNDOS'): return Crono(540, y, f, t0_, t1_, 150, casas, rot=rot, borda=AM)
def sobe_tela(o, al, px, fov):
    """mira mais baixo para a cena subir px na tela"""
    o, al = np.array(o, float), np.array(al, float); d = al - o; L_ = np.linalg.norm(d); n = d / L_; up = np.array([0, 1., 0]) - n * n[1]; up /= np.linalg.norm(up); return al - up * L_ * px * math.tan(math.radians(fov / 2)) / (H / 2)
@S.plano(0, p(0, 'nenhuma') - .10)
def foto16(q): return Foto('f16_pilha', q.dur, (.52, .40, 1.0), (.60, .74, 1.62)), J(Vert(.25, .25), FOTOV('voo 16 · Shujianyang · CC BY 4.0'), T_('CADÊ A PERNA?', -.2, 99, 112, 330))
@S.plano(p(0, 'nenhuma') - .10, p(1, 'entao') - .12)
def sem_perna(q):
    y0 = 44.
    def f(t, x): dia(t, TARDE, (2600, 9000, .34, .22, 0, 0, .85, 14000, .4, 9000, 0, 0)); t.tempo = x; Pa.super_heavy(t, T(-430, y0, -330) @ R('y', 24 + 5 * x), gelo=.2, fuligem=.75); t.sombra((-430, y0 + 14, -330), 60); Cam((0, (-396, 16, -280), (-430, y0 + 2.5, -330), 62), (q.dur + .1, (-401, 12, -286), (-430, y0 + .5, -330), 62))(t, x)
    return E3(f), J(RECV(), Pernas((-430, y0, -330), .0, 99), EV_('PERNA = PESO', q.t(1, 'pesa') - .05, 99, 340, 74, VM, '#ffffff', '#ffffff'), EV_('MENOS CARGA', q.t(1, 'menos') - .05, 99, 480, 66, '#ffffff', '#1b2350', giro=1))
TA = p(1, 'pega', fim=True) + .01  # os bracos fecham no vazio, logo depois da palavra
@S.plano(p(1, 'entao') - .12, t0(2) - .03)
def torre_pega(q):
    tp = TA - q.a
    def f(t, x):
        dia(t, TARDE); t.tempo = x; Pa.base(t, 1); a = float(rampa(x, (0, 52), (tp - .55, 40), (tp, 2.0), (tp + .1, 3.4), (tp + .22, 2.0), (tp + .5, 2.4))); Pa.torre(t, y=RAIL, abre=(a, a), braco_nave=95); t.sombra((-8, 90, 0), 122); F3._sb(Cam((0, (112, 58, 34), (-14, 96, 0), 66), (tp, (76, 84, 8), (-10, 96, 0), 62), (q.dur + .1, (68, 86, 5), (-10, 96.5, 0), 62)))(t, x, 1.0 * math.exp(-max(0, x - tp) * 5) if x > tp else 0)
    return E3(f), J(Pancada(tp, f=.8), RECV(), T_('A TORRE PEGA!', q.t(1, 'pega') - .05, 99, 112, 340))
@S.plano(t0(2) - .03, p(2, 'vinte') - .12)
def baixo(q):
    X, Zz = GRAMA; pj = proj3(None)
    def f(t, x):
        dia(t, TARDE, (2600, 9000, .30, .22, 0, 0, .8, 14000, .4, 9000, 0, 0)); t.tempo = x; k = sv(.15, 1.0, x); y0 = 260.; G_ = T(X, y0, Zz) @ R('y', 20 + 9 * x); Pa.super_heavy(t, G_ @ T(0, -9 * k, 0), gelo=.1); Pa.nave(t, G_ @ T(0, 72.3 + 15 * k, 0) @ R('y', 120), abas=(12, 12, 10, 10)); t.sombra((X, y0 + 62, Zz), 90); Cam((0, (X + 128, y0 + 72, Zz + 160), (X, y0 + 66, Zz), 50), (q.dur + .1, (X + 120, y0 + 60, Zz + 158), (X, y0 + 66, Zz), 52))(t, x)
    return E3(f), J(RECV(), EV_('SUPER HEAVY: 72 m', q.t(2, 'parte') - .05, 99, 866, 66))
@S.plano(p(2, 'vinte') - .12, p(2, 'um') - .14)
def queda(q):
    ini = -29.6
    def f(t, x):
        tau = ini + x * 1.0; dia(t, {**TARDE, 'fogd': 60000.}, (3000, 9000, .0, .20, 0, 0, .0, 14000, .3, 14000, 0, 0)); t.tempo = x + 3; M, n = booster_cai(tau); Pa.base(t, 1); Pa.torre(t, y=RAIL, abre=(27, 27), braco_nave=95); Pa.super_heavy(t, M, acesos(n), fuligem=.95, calor=.25); n and fogo_sh(t, M, 1., n); nuvens_baixas(t, 9, 26, 3200, 1500, (150, 380), (1500, -900)); c = (M @ np.array([0, 60, 0, 1.]))[:3]; t.sombra(c - (0, 24, 0), 60); u = x / q.dur; w = np.array([sn(x * 21) * .25, sn(x * 27 + 1) * .25, sn(x * 24 + 2) * .25]); base_ = np.array([-8., 60., 0.]); o = c + mix((30, 66, 34), (22, 54, 27), u); al = c + (0, -49, 0); al = sobe_tela(o, al, 300, 62); t.camera(o + w, al, 62)
    pj = proj3(None); return E3(f), J(RECV(), EV_('24 ANDARES', q.t(2, 'vinte') - .02, 99, 800, 84), Mira(lambda t: pj((0, 40, 0), t), 'TORRE', q.t(2, 'torre') - .3, 99, 54))
RESERVA = min(range(3, 13), key=lambda i: (VM33[i][0] - VM33[0][0]) ** 2 + (VM33[i][1] - VM33[0][1]) ** 2)      # o motor do anel do meio mais perto do que falhou
def _m16V(falha, assume):
    """treze ligados; um dos tres do centro falha; no fim ficam os dois do centro e o reserva"""
    def e(t):
        g = np.zeros(33); g[:13] = 1; g[0] = 2 if t >= falha else 1
        if t >= assume: g[3:13] = 0; g[RESERVA] = 1
        return g
    return e
@S.plano(p(2, 'um') - .14, p(2, 'lugar') + .28)
def falha(q):
    tf = q.t(2, 'falha') + .08; to = q.t(2, 'outro'); ini = -7.2
    def f(t, x): tau = ini + x * .92; cena_captura_sh(t, tau, TARDE); M = booster_cai(tau)[0]; c = (M @ np.array([0, 30, 0, 1.]))[:3]; o = np.array([128., 8., 150.]); t.camera(o, c + (0, -12 - 6 * x / q.dur, 0) + np.array([sn(x * 9) * .5, sn(x * 11 + 1) * .5, 0]), 58)
    return E3(f, bloom=.06), J(RECV(), Motores(_m16V(q.t(2, 'motor') + .02, to), 290, 640, 168, .05, titulo='', pulsa=(0, RESERVA)), EV_('1 MOTOR FALHOU', q.t(2, 'motor') - .02, to + .02, 345, 76, VM, '#ffffff', '#ffffff'), EV_('OUTRO ASSUMIU', to + .02, 99, 345, 76, VD, '#ffffff', '#ffffff', giro=1))
@S.plano(p(2, 'lugar') + .28, t0(4) - .12)
def pega_sh(q):
    tc = TC - q.a; return c_captura_sh(q, -tc, Cam((0, (58, 72, 50), (-2, 98, 0), 68), (tc, (46, 88, 38), (-3, 95, 0), 66), (q.dur + .1, (50, 92, 42), (-3, 93, 0), 66)), treme=.5), J(Pancada(tc, f=1.2), RECV(), T_('PEGARAM!', q.t(3, 'pegaram') - .03, 99, 158, 360))
@S.plano(t0(4) - .12, p(4, 'no') - .12)
def facil(q): return c_captura_sh(q, 1.2, Cam((0, (104, 34, 142), (-4, 82, 0), 62), (q.dur + .1, (120, 48, 158), (-4, 82, 0), 60))), J(RECV(), EV_('E ESSA ERA A METADE FÁCIL', q.t(4, 'metade') - .1, 99, 340, 54))
@S.plano(p(4, 'no') - .12, p(4, 'dezessete') - .12)
def nave_vem(q): return c_plasma(q, cams=Cam((0, (-26, 40, 112), (-14, 0, 0), 60, -34), (q.dur + .1, (18, 24, 92), (-9, 0, 0), 58, -30), treme=.45), lat=22, lon=-148, forca=1.1, cal=1.02), J(RECV(), EV_('NO DIA SEGUINTE', .08, 99, 340, 74))
@S.plano(p(4, 'dezessete') - .12, p(4, 'sem') - .10)
def barriga_a(q): return barrigaV(q, -50., 1., lambda u: ((100 - 8 * u, 30 - 8 * u, 74 - 4 * u), (3, 3, 0), 38, -8 + 5 * u)), J(RECV(), EV_('A NAVE: 17 ANDARES', q.t(4, 'dezessete') - .02, 99, 340, 68))
@S.plano(p(4, 'sem') - .10, t0(5) - .14)
def barriga_b(q): return barrigaV(q, -38., 1., lambda u: ((-16 + 8 * u, 84, 26 - 6 * u), (0, -10, 0), 46, 62 - 6 * u), nuv=(3, (700, 0))), J(RECV(), EV_('SEM MOTOR', q.t(4, 'sem') - .02, 99, 340, 88, VM, '#ffffff', '#ffffff', giro=-2))
@S.plano(t0(5) - .14, p(5, 'tres') - .10)
def faltam(q): return barrigaV(q, -20.5, 1., lambda u: ((62, -40 + 5 * u, 86), (1, 2, 0), 53, 14 - 4 * u)), J(RECV(), CronoV(lambda t: 18., q.t(5, 'dezoito') - .08, casas=0))
def segueV(a, b, fov, d, ya=-3):
    def f(t, x, tr=0.):
        M = nave_cai(t.tempo - 60)[0]; c = (M @ np.array([0, 24, 0, 1.]))[:3]; u = min(1., x / d); o = c + mix(a, b, u); w = tr * np.array([sn(x * 23), sn(x * 31 + 1), 0]); o[1] = max(o[1], 3.); t.camera(o, c + w + (0, ya, 0), fov)
    return f
RELO = lambda ini, vel: CronoV(lambda t: max(0., -(ini + t * vel)))
@S.plano(p(5, 'tres') - .10, p(5, 'ela') - .08)
def acendem(q): ta = q.t(5, 'acendem') + .10; return c_captura_nave(q, -18.05 - ta, segueV((104, -40, 112), (92, -30, 100), 52, q.dur), treme=.35), J(RECV(), RELO(-18.05 - ta, 1.))
@S.plano(p(5, 'ela') - .08, p(5, 'os') - .10)
def levanta(q): return c_captura_nave(q, -16.3, segueV((104, -26, 118), (86, -18, 112), 54, q.dur), 1.9, treme=.35), J(RECV(), RELO(-16.3, 1.9))
@S.plano(p(5, 'os') - .10, t1(5) + .75)
def bracos(q): return c_captura_nave(q, -8.6, Cam((0, (-46, 168, 58), (4, 112, 0), 66), (q.dur + .1, (-40, 146, 50), (0, 100, 0), 62)), 1.45, treme=.4), J(RECV(), RELO(-8.6, 1.45))
@S.plano(t1(5) + .75, t0(6) + 1.32)
def pega_nave(q):
    tb = TB - q.a; return c_captura_nave(q, -tb, Cam((0, (66, 58, 60), (-3, 104, 0), 68), (tb, (48, 88, 40), (-4, 98, 0), 65), (q.dur + .1, (54, 92, 46), (-4, 96, 0), 65)), treme=.6), J(Pancada(tb, f=1.3), RECV(), CronoV(lambda t: max(0., tb - t), -1, tb + .16), T_('AS DUAS!', q.t(6, 'duas') - .06, 99, 168, 360))
class Pilha2:
    """duas cenas uma em cima da outra, com um risco inclinado; a de baixo entra deslizando"""
    def __init__(s, a, b, dya=0, dyb=0, incl=46): s.a, s.b, s.d = a, b, (dya, dyb); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); s.m = yy - (H * .5 + incl * (W / 2 - xx) / (W / 2))
    def __call__(s, t):
        sh = lambda im, d: cv2.warpAffine(im, np.float32([[1, 0, 0], [0, 1, d]]), (W, H), borderMode=cv2.BORDER_REPLICATE); A, B_ = sh(s.a(t), s.d[0]), sh(s.b(t), s.d[1]); off = (1 - suav((t + .04) / .30)) * (H * .5 - 380); m = cv2.merge([(np.clip(s.m - off + .5, 0, 1) * 255).astype(np.uint8)] * 3); o = cv2.add(cv2.multiply(A, 255 - m, scale=1 / 255.), cv2.multiply(B_, m, scale=1 / 255.)); k = cv2.merge([(np.clip(7 - np.abs(s.m - off), 0, 1) * 255).astype(np.uint8)] * 3); return cv2.add(cv2.multiply(o, 255 - k, scale=1 / 255.), cv2.multiply(np.broadcast_to(np.array(FG.cor(NE_)[:3]) * 255, o.shape).astype(np.uint8).copy(), k, scale=1 / 255.))
@S.plano(t0(6) + 1.32, p(6, 'pela') - .10)
def duas(q):
    a = c_pendurada(q, 'nave', 12., Cam((0, (72, 84, 84), (-4, 92, 0), 58), (q.dur + .1, (66, 88, 78), (-4, 92, 0), 57))); b = c_pendurada(q, 'sh', 60., Cam((0, (92, 60, 110), (-4, 84, 0), 60), (q.dur + .1, (86, 64, 102), (-4, 84, 0), 59))); return Pilha2(a, b, -330, 330), J(RECV(), EV_('A NAVE · 22/12', .12, 99, 830, 56, NE_, '#0f1738', '#0f1738', giro=0), EV_('SUPER HEAVY · 21/12', .30, 99, 1790, 56, AM, giro=0))
@S.plano(p(6, 'pela') - .10, t0(7) - .16)
def historia(q): return c_captura_nave(q, 2.4, Cam((0, (112, 40, 150), (-4, 90, 0), 58), (q.dur + .1, (134, 70, 176), (-4, 92, 0), 56))), J(RECV(), T_('PELA 1ª VEZ\nNA HISTÓRIA', q.t(6, 'primeira') - .10, 99, 128, 420))
# ---------------------------------------------------------------- a baliza
def _carro(c, x, y, ang, co, esc=1., vidro='#20304e'):
    """carro visto de cima, frente para cima"""
    c.save(); c.translate(x, y); c.rotate(math.radians(ang)); c.scale(esc, esc); redondo(c, -86, -176, 172, 352, 52); c.set_source_rgba(0, 0, 0, .28); c.save(); c.translate(10, 12); c.fill(); c.restore()
    for sx in (-1, 1):
        for sy in (-108, 104): redondo(c, sx * 86 - 12, sy - 34, 24, 68, 9); c.set_source_rgba(*cor('#11131c')); c.fill()
    redondo(c, -86, -176, 172, 352, 52); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgba(*cor('#151a30')); c.set_line_width(7); c.stroke()
    c.move_to(-62, -70); c.curve_to(-40, -100, 40, -100, 62, -70); c.line_to(54, -26); c.line_to(-54, -26); c.close_path(); c.set_source_rgba(*cor(vidro)); c.fill(); c.move_to(-56, 104); c.line_to(56, 104); c.line_to(48, 72); c.line_to(-48, 72); c.close_path(); c.fill(); redondo(c, -54, -18, 108, 82, 16); c.set_source_rgba(1, 1, 1, .16); c.fill()
    for sx in (-1, 1): redondo(c, sx * 56 - 20, -170, 40, 20, 8); c.set_source_rgba(*cor('#fff2b8')); c.fill(); redondo(c, sx * 56 - 20, 152, 40, 18, 8); c.set_source_rgba(*cor('#ff4a4a')); c.fill()
    c.restore()
from perna_bate import BATE     # batidas na hora da baliza (a partir do comeco do plano)
KB = .80
def MB(x, y): return 750 + (x - 720) * KB, 372 + (y - 372) * KB
class Baliza:
    def __call__(s, t):
        im = np.empty((H, W, 3), np.uint8); im[:] = (74, 80, 98)
        def f(c, t_):
            c.rectangle(850, 0, 230, H); c.set_source_rgba(*cor('#b9b4a8')); c.fill(); [(c.rectangle(850, y, 230, 5), c.set_source_rgba(*cor('#97928a')), c.fill()) for y in range(60, H, 150)]; c.rectangle(838, 0, 14, H); c.set_source_rgba(*cor('#e9e6de')); c.fill()
            for y in range(-60 + int(0), H, 230): c.rectangle(150, y, 16, 120); c.set_source_rgba(*cor('#f4f1e4', .85)); c.fill()
            _carro(c, *MB(720, 372), 0, '#3f7be0', KB); _carro(c, *MB(720, 1130), 0, '#8a93a8', KB); b = BATE; tt = max(0., t); k = [(0, 520, 560, 0), (.30, 560, 620, 24), (b[0], 640, 772, 34), (b[0] + .10, 636, 756, 33), (1.0, 610, 700, 20), (b[1], 640, 596, 12), (b[1] + .10, 638, 612, 12), (1.70, 628, 660, 22), (b[2], 652, 800, 27), (b[2] + .10, 648, 786, 26), (2.6, 648, 784, 26), (9, 648, 784, 26)]; X = [float(rampa(tt, *[(q[0], q[j]) for q in k])) for j in (1, 2, 3)]; tr = sum(6 * math.exp(-(tt - a) * 9) * math.sin((tt - a) * 70) for a in b if tt >= a); _carro(c, *MB(X[0] + tr, X[1]), X[2], '#e5403c', KB)
            for n, a in enumerate(b): 
                if 0 <= tt - a < .55: mx, y = MB(700, (980, 545, 985)[n]); r = 48 + 72 * suav((tt - a) / .3); al = 1 - (tt - a) / .55; c.set_source_rgba(*cor(AM, al)); c.set_line_width(12); c.set_line_cap(C.LINE_CAP_ROUND); [(c.move_to(mx + math.cos(w) * r * .6, y + math.sin(w) * r * .6), c.line_to(mx + math.cos(w) * r, y + math.sin(w) * r), c.stroke()) for w in np.arange(0, 6.28, .785)]
        return Anim(f)(im, t)
@S.plano(t0(7) - .16, TOT)
def baliza(q):
    ts = q.t(7, 'sofrendo'); tb = q.t(7, 'baliza'); c = cl((0, (0, .90, 3.3), (0, 1.13, 0), 50), (q.dur + .1, (0, .92, 3.15), (0, 1.13, 0), 50)); a = eu(q, (-.34, 0), 8, c, 'neutro', 31, [(0, SOR), (ts - .05, TRISTE), (tb - .1, dict(BRW_Sorrow=.9, MTH_Sorriso=.5, EYE_Close=.15))], [P.ombros(ts - .1, tb + .7)])
    return Sobre(Baliza(), Plano(None, [a], c, q.dur, **INTERNO)), J(Vert(.0, .22), SeloV('VÍDEO COMPLETO NO CANAL', 'real', tb + .1, 99))
if __name__ == '__main__':
    a = sys.argv; S.confere()
    if a[1] == 'tempos': [print(f'{x[1]:6.2f} {x[2]:6.2f} {x[2] - x[1]:5.2f} {x[0]}') for x in S.pl]
    if a[1] == 'folha': S.folha(a[2].split(',') if len(a) > 2 and a[2] != '-' else None, a[3], int(a[4]) if len(a) > 4 else 3)
    if a[1] == 'foto': S.foto(a[2], [float(x) for x in a[3].split(',')], a[4])
    if a[1] == 'render': S.render(a[2].split(',') if len(a) > 2 else None)
