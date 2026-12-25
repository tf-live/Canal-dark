"""Short 1: a luz no ceu do Nordeste. Fala: 0 moca, 1 vizinho, 2 tia, 3..8 narrador."""
from sh_base import *
S = Short('luz'); L = S.L; p, t0, t1 = L.p, L.t0, L.t1; TOT = L.dur
RUA_ = lambda: lugar('rua_natal')
LILAS = dict(cor='#7a4fc0', cab='#5a3a22', ponta='#a5713a', jeans='#3a3f52', pe='clara', listra='#d9c8ff')
def rua_costas(q, tt=0., aponta=1.0, luz=None, cam=None):
    """gente de costas embaixo, a luz enorme em cima. tt = segundos que a cena ja andou (para o fim emendar no comeco)"""
    c = cam or cl((0, (.05, .86, 4.75), (.05, 2.85, -4), 60), (q.dur + .1, (.02, .92, 4.50), (.05, 2.78, -4), 60)); al = np.array([-.3, 6., -9.]); g = []
    for k, (n, x, z, cr) in enumerate((('moca16', -.62, 1.30, {}), ('vizinho16', .30, 1.05, {}), ('tia16', 1.10, 1.25, {}), ('moca16', -1.42, .55, LILAS))):
        ap = n == 'vizinho16'; sg = 1 if k % 2 else -1; a = quem(q, n, (x, z), 180 + 6 * sg, 'escuta', 'ela' if n in ('moca16', 'tia16') else 'neutro', None, 3 + k, acoes=[P.aponta(aponta, 99, 'right', (-.6, 6., -9.), .36)] if ap else [filma(y=.40, z=.10, x=-.20 * sg)], olha=al, copia=k, maxy=60, **cr); ap or segura(a, CS.celular(), .40, .115, 0, -.20 * sg); g.append(a)
    return ToonCeu(Plano(RUA_(), g, c, q.dur, **NOITE_R), LuzNoCeu(luz or (lambda t: (-8.6 + .8 * t, 21.6 - .2 * t, 35, -24 - 1.2 * t, 1.5 * suav((t + .8) / .8)))))
def larga(f, k=1.5, dy=0., rec=0.):
    """usa uma cena do filme deitado com a camera aberta para a tela em pe"""
    ori = FT.cl
    def cl_(*ks): return ori(*[(a, (o[0], o[1], o[2] + rec), (v[0], v[1] + dy, v[2]), fv * k, *r) for a, o, v, fv, *r in ks])
    FT.cl = cl_
    try: return f()
    finally: FT.cl = ori
@S.plano(0, t0(1) - .10)
def rua(q): return rua_costas(q, aponta=.7), J(Vert(.10, .20), T_('O QUE ERA ISSO?!', -.2, 99, 98, 318))
@S.plano(t0(1) - .10, t0(2) - .08)
def vizinho(q): r = larga(lambda: t_vizinho(q.filme(1)), 1.42, -.06); return r, Vert(.0, .25)
@S.plano(t0(2) - .08, t0(3) - .16)
def tia(q): r = larga(lambda: t_tia(q.filme(2)), 1.42, -.06); return r, Vert(.0, .25)
class VisorV:
    """tela de celular gravando em pe"""
    def __call__(s, im, t):
        def f(c, t_):
            c.set_line_width(7); c.set_source_rgba(1, 1, 1, .92); a0, b0, a1, b1, L_ = 70, 330, W - 70, 1560, 110
            for x, y, a, b in ((a0, b0, 1, 1), (a1, b0, -1, 1), (a0, b1, 1, -1), (a1, b1, -1, -1)): c.move_to(x + a * L_, y); c.line_to(x, y); c.line_to(x, y + b * L_); c.stroke()
            redondo(c, W / 2 - 130, 300, 260, 62, 31); c.set_source_rgba(*cor('#e5403c', .95)); c.fill(); texto(c, f'00:00:{12 + int(t):02d}', W / 2, 331, 36, '#ffffff')
        return Anim(f)(im, t)
@S.plano(t0(3) - .16, p(3, 'os') - .12)
def visor(q):
    c = cl((0, (0, .8, 6), (0, 3.5, -4), 52), (q.dur + .1, (0, .8, 6), (.25, 3.6, -4), 46)); return ToonCeu(Plano(lugar('terreiro'), [], c, q.dur, **NOITE_R), LuzNoCeu(lambda t: (-8.4 + .7 * t, 19.5, 33, -26 - t, 1.5))), J(VisorV(), EV_('21 DE DEZEMBRO DE 2026', q.t(3, 'vinte') - .05, 99, 440, 54, giro=0))
# ---------------------------------------------------------------- mapa do Nordeste em pe
@functools.lru_cache(1)
def mapaV():
    m_ = Mp.Mapa(-52.0, -32.6, -9.6, W, H); t = m_.terra(); st = m_.traco('states', 2.0); r = m_.regiao(list(Mp.NE.values())); gl = cv2.GaussianBlur(t, (0, 0), 18)[..., None] / 255.; mar = np.clip(np.array([10, 20, 50.]) + gl * np.array([12, 34, 66.]), 0, 255); a = t[..., None] / 255.; im = mar * (1 - a) + np.array([34, 46, 84.]) * a; k = st[..., None] / 255. * .5; im = im * (1 - k) + np.array([120, 140, 190.]) * k; return m_, im.astype(np.uint8), dict(zip(Mp.NE, r))
LABV = dict(MA=(-45.4, -5.0), PI=(-42.7, -7.6), CE=(-39.55, -5.2), RN=(-36.55, -5.75), PB=(-36.6, -7.15), PE=(-37.9, -8.35), AL=(-36.6, -9.55), SE=(-37.45, -10.6), BA=(-41.7, -12.4))
class MapaV:
    def __init__(s, t0, passo, dur): s.p = (t0, passo, dur); s.m, s.im, s.r = mapaV(); s.k = {}; r = np.random.RandomState(5); s.pt = [(r.uniform(-46.5, -36), r.uniform(-14.5, -3.5)) for _ in range(60)]
    def __call__(s, t):
        a0, pa, dur = s.p; im = s.im.copy(); acesos = []
        for k, (n, q) in enumerate(s.r.items()):
            u = (t - a0 - pa * k) / .20
            if u <= 0: continue
            co = np.array(cor(CNE[n])[:3]) * 255; br = 1 + .8 * math.exp(-max(0, u - 1) * 1.1) if u > 1 else 1.4; ys, xs = np.nonzero(q); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; A = cv2.merge([(q[y0:y1, x0:x1] * min(1, u) * .93).astype(np.uint8)] * 3); im[y0:y1, x0:x1] = cv2.add(cv2.multiply(im[y0:y1, x0:x1], 255 - A, scale=1 / 255.), cv2.multiply(np.broadcast_to(np.clip(co * min(br, 1.25), 0, 255).astype(np.uint8), A.shape).copy(), A, scale=1 / 255.)); acesos.append(n)
        e = 1.0 + .07 * min(1, t / dur); cx, cy = s.m.xy(-41.4, -9.4); M_ = np.float32([[e, 0, W * .5 - cx * e], [0, e, H * .465 - cy * e]]); im = cv2.warpAffine(im, M_, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        for k, n in enumerate(s.r):
            if t - a0 - pa * k > .05: x, y = s.m.xy(*LABV[n]); im = cola(im, G.titulo(n, 50 if n in ('SE', 'AL', 'PB', 'RN') else 74, '#ffffff'), x * e + M_[0, 2], y * e + M_[1, 2], pop(t, a0 + pa * k + .05, 99, .3))
        return im
@S.plano(p(3, 'os') - .12, p(3, 'e nao') - .10 if False else p(3, 'nao') - .24)
def mapa(q): return MapaV(.12, .10, q.dur), T_('9 ESTADOS', q.t(3, 'mesma') - .05, 99, 140, 270)
@S.plano(p(3, 'nao') - .24, t0(4) - .14)
def nada(q):
    """ovni, cometa e treno passam e levam um xis"""
    c = cl((0, (0, .8, 6), (0, 3.7, -4), 54), (q.dur + .1, (0, .8, 6), (0, 3.8, -4), 52)); b = ToonCeu(Plano(lugar('terreiro'), [], c, q.dur, **NOITE_R), LuzNoCeu(lambda t: (-9 + .5 * t, 34.5, 20, -24, .9))); to, tc, tr = q.t(3, 'ovni'), q.t(3, 'cometa'), q.t(3, 'treno')
    D_, C_, R_ = desenha(500, 540, FT._disco), desenha(800, 360, FT._cometa), desenha(960, 360, FT._treno)
    return b, J(Vert(.05, .2), Voa(D_, (-200, 620), (560, 560), to - .55, to + .28, .95, 4, 12), Pop(D_, 560, 560, to + .28, tc - .08, 4, .95), MarcaV(False, 700, 700, to + .18, tc - .08, 230), Voa(C_, (1500, 520), (540, 640), tc - .40, tc + .25, .95, -8, 8), Pop(C_, 540, 640, tc + .25, tr - .06, -8, .95), MarcaV(False, 640, 720, tc + .20, tr - .06, 230), Voa(R_, (1700, 480), (540, 600), tr - .40, tr + .22, .92, 2, 8), Pop(R_, 540, 600, tr + .22, 99, 2, .92), MarcaV(False, 620, 700, tr + .18, 99, 230))
# ---------------------------------------------------------------- o foguete la em cima
def lequeV(q, cam, dt0=21.6 * 60, exp=.86, giro=58, noite=2.1, lado=335):
    """a nave sobre o Nordeste, com o lado de aco virado para a camera e o gas aceso pelo Sol"""
    def f(t, x):
        t.tempo = x + 20; nave_espaco(t, dt0 + x * 1.0, csol=(3.9, 3.6, 3.2), exp=exp, noite=noite); M = R('y', giro + x * .6) @ R('z', -86) @ R('y', lado) @ T(0, -22, 0); Pa.nave(t, M, abas=(20, 20, 20, 20)); o = (M @ np.array([0, -1, 0, 1.]))[:3]; d = -M[:3, 1]; k = 1 + .06 * sn(x * 3.1); t.luz((-70, 60, -70), (1.5, 1.7, 2.1), 170, 0)
        t.pluma(o, d, 2.2, .62, 1500, .105 * k, (.80, .90, 1.), (.34, .55, 1.), nesc=120, vel=5, sem=.3, ruido=.55, chato=.8); t.pluma(o, d, 1.8, .30, 700, .17 * k, (.95, .97, 1.), (.50, .70, 1.), nesc=60, vel=7, sem=.6, ruido=.6, chato=.8); t.pluma(o, d, 1.2, .14, 160, .7 * k, (1., 1., 1.), (.7, .85, 1.), nesc=16, vel=9, sem=.1, ruido=.5); cam(t, x)
    return E3(f, bloom=.075)
@S.plano(t0(4) - .14, p(4, 'passando') - .10)
def leque(q): return lequeV(q, Cam((0, (-330, 210, -235), (-26, -4, 40), 60, 62), (q.dur + .1, (-150, 92, -104), (0, 1, 2), 56, 66))), J(RECV(), T_('ERA UM FOGUETE!', q.t(4, 'foguete') - .06, 99, 98, 330))
@S.plano(p(4, 'passando') - .10, t0(5) - .14)
def nave(q): return lequeV(q, Cam((0, (-104, 52, -86), (0, 0, 0), 56, 58), (q.dur + .1, (-80, 32, -94), (0, 0, 0), 54, 50)), 21.7 * 60), J(RECV(), EV_('+ DE 200 km DE ALTURA', q.t(4, 'duzentos') - .05, 99, 350, 66, NE_, '#0f1738', '#0f1738'))
class SombraV:
    """corte de lado, em pe: chao no escuro embaixo, sol la em cima, a nave no meio do caminho"""
    def __init__(s, tn, ts, tb): s.p = (tn, ts, tb); s.b = fundo_azul((6, 10, 30), (8, 14, 40), False)
    def __call__(s, t):
        tn, ts, tb = s.p; R_ = 1500; cx, cy = 540, 1180 + R_; Y = lambda x: cy - math.sqrt(R_ * R_ - (x - cx) ** 2)
        def f(c, t_):
            r = np.random.RandomState(3); [(c.arc(r.uniform(0, W), r.uniform(0, 1150), r.uniform(1., 3.), 0, 6.2832), c.set_source_rgba(1, 1, 1, r.uniform(.3, .9)), c.fill()) for _ in range(150)]
            u = suav((t - ts + .35) / .7)
            if u > 0:
                g = C.LinearGradient(W, 0, W - W * 1.15 * u, 120); g.add_color_stop_rgba(0, 1, .86, .45, .85); g.add_color_stop_rgba(.7, 1, .80, .40, .46); g.add_color_stop_rgba(1, 1, .8, .4, 0 if u < 1 else .30); c.set_source(g); c.move_to(W, -10); c.line_to(W, 1010); c.line_to(0, 700); c.line_to(0, -10); c.close_path(); c.fill()
                for k in range(5): y = 330 + 118 * k; a = .55 * u; c.set_source_rgba(1, .93, .62, a); c.set_line_width(7); c.set_line_cap(C.LINE_CAP_ROUND); x0 = W + 40 - ((t * 420 + k * 170) % 700); c.move_to(x0, y + 62); c.line_to(x0 - 150, y + 20); c.stroke()
            c.arc(cx, cy, R_ + 46, 0, 6.2832); c.set_source_rgba(*cor('#2f62c9', .35)); c.fill(); c.arc(cx, cy, R_, 0, 6.2832); g = C.LinearGradient(0, 0, W, 0); g.add_color_stop_rgb(0, .03, .05, .13); g.add_color_stop_rgb(.72, .05, .09, .22); g.add_color_stop_rgb(1, .16, .32, .60); c.set_source(g); c.fill()
            a = min(1, max(0, (t - tn) / .25))
            for k, h in enumerate((70, 112, 84, 140, 62, 96, 74)): x = 250 + 62 * k; y = Y(x + 26); c.rectangle(x, y - h, 52, h + 30); c.set_source_rgba(*cor('#0b1330')); c.fill(); [(c.rectangle(x + 9 + 20 * i, y - h + 14 + 26 * j, 12, 14), c.set_source_rgba(*cor('#ffd98a', a if (k + i + j) % 3 else .15)), c.fill()) for i in (0, 1) for j in range(int(h / 32))]
            x = 190; y = Y(x); c.arc(x, y - 78, 22, 0, 6.2832); c.set_source_rgba(*cor('#ffd9b0')); c.fill(); redondo(c, x - 19, y - 56, 38, 58, 13); c.set_source_rgba(*cor('#ff7a59')); c.fill(); c.set_line_width(11); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgba(*cor('#ff7a59')); c.move_to(x + 13, y - 46); c.line_to(x + 46, y - 92); c.stroke()
            nx, ny = 560 - 26 * t, 560 + 6 * math.sin(t * 2); b = suav((t - tb) / .5); c.set_source_rgba(1, 1, 1, .75); c.set_line_width(5); c.set_dash([16, 14]); c.move_to(nx, ny + 60); c.line_to(nx, 1160); c.stroke(); c.set_dash([])
            if b > 0: g = C.RadialGradient(nx + 80, ny, 4, nx + 80, ny, 430); g.add_color_stop_rgba(0, .94, .98, 1, .95 * b); g.add_color_stop_rgba(.35, .6, .8, 1, .45 * b); g.add_color_stop_rgba(1, .4, .6, 1, 0); c.set_source(g); c.move_to(nx + 80, ny); c.arc(nx + 80, ny, 430, -.85, .85); c.close_path(); c.fill()
            c.save(); c.translate(nx, ny); c.scale(-1, 1); L_ = 210; h = 30; c.move_to(-L_ / 2, -h); c.line_to(L_ * .28, -h); c.curve_to(L_ * .45, -h * .9, L_ * .56, -h * .35, L_ * .60, 0); c.curve_to(L_ * .56, h * .35, L_ * .45, h * .9, L_ * .28, h); c.line_to(-L_ / 2, h); c.close_path(); c.set_source_rgba(*cor('#eef3ff')); c.fill(); c.rectangle(-L_ / 2, 4, L_ * .92, h - 5); c.set_source_rgba(*cor('#2a2d38')); c.fill(); c.restore()
        o = Anim(f)(s.b(t) if callable(s.b) else s.b.copy(), t); o = EV_('NO CHÃO: NOITE', tn, 99, 1100, 50, '#ffffff', '#1b2350', giro=0, x=700)(o, t)
        return EV_('LÁ EM CIMA: SOL', ts, 99, 330, 66, giro=1.5)(o, t)
@S.plano(t0(5) - .14, p(5, 'ai') - .16)
def sombra(q): return SombraV(q.t(5, 'chao') - .05, q.t(5, 'cima') - .05, q.t(5, 'sol') - .05), None
@S.plano(p(5, 'ai') - .16, t0(6) - .12)
def acendeu(q):
    ta = q.t(5, 'acendeu'); c = cl((0, (0, .8, 6), (0, 3.5, -4), 58), (q.dur + .1, (0, .8, 6), (0, 3.35, -4), 60)); return ToonCeu(Plano(lugar('terreiro'), [], c, q.dur, **NOITE_R), LuzNoCeu(lambda t: (-3.5 + .5 * t, 18.5, 12 + 42 * suav((t - ta + .35) / 1.0), -74 - 1.5 * t, .75 + .95 * suav((t - ta + .1) / .5)))), J(Vert(.0, .2), EV_('GÁS ILUMINADO PELO SOL', q.t(5, 'escuro') - .05, 99, 330, 58, NE_, '#0f1738', '#0f1738'))
@S.plano(t0(6) - .12, p(6, 'vinte') - .12)
def seguem(q):
    c = cl((0, (-.35, .80, 3.9), (-.02, 1.12, 0), 44), (q.dur + .1, (.25, .82, 3.6), (.03, 1.14, 0), 44)); g = []; ol = lambda t: np.array([-2.4 + 2.6 * t, 5.2, 5.4])
    for k, (n, x, z, ac, cr) in enumerate((('vizinho16', .02, .62, [P.aponta(-.4, 99, 'right', (.6, 4.6, 4.), .36)], {}), ('moca16', -.74, .22, [P.reza(-.4, 99, y=-.02, z=.20)], {}), ('tia16', .76, .20, [P.reza(-.4, 99, y=0., z=.20)], {}))): g.append(quem(q, n, (x, z), 5 * (-1) ** k, 'escuta', 'ela' if n in ('moca16', 'tia16') else 'neutro', None, 4 + k, [(0, MARAV if k % 2 == 0 else ESPANTO)], ac, olha=ol, copia=k, maxy=60, **cr))
    return Toon(Plano(RUA_(), g, c, q.dur, **NOITE_R)), J(Vert(.1, .2), T_('E DEPOIS?', q.t(6, 'parar') - .3, 99, 130, 330))
@S.plano(p(6, 'vinte') - .12, p(6, 'de barriga') - .10 if False else p(6, 'barriga') - .22)
def fogo(q): return c_plasma(q, cams=Cam((0, (92, -30, 104), (-14, 6, 0), 64, 62), (q.dur + .1, (62, -14, 76), (-8, 2, 0), 60, 56), treme=.4), forca=1.05), J(RECV(), T_('22 HORAS\nDEPOIS', .06, 99, 140, 430))
@S.plano(p(6, 'barriga') - .22, p(6, 'foi', 2) - .22)
def cai(q): return barrigaV(q, -41., 1., lambda u: ((104 - 10 * u, 34 - 10 * u, 70 - 4 * u), (4, 3, 0), 37, -10 + 6 * u)), J(RECV(), EV_('DE BARRIGA', .08, 99, 400, 80, VM, '#ffffff', '#ffffff'))
@S.plano(p(6, 'foi', 2) - .22, t0(7) - .14)
def chega(q): return c_captura_nave(q, -5.2, Cam((0, (96, 34, 118), (-2, 112, 0), 66), (q.dur + .1, (74, 62, 92), (-4, 101, 0), 58)), 1.35, treme=.25), RECV()
TP = p(7, 'pego') - .07             # hora em que a torre pega a nave
@S.plano(t0(7) - .14, TP - .46)
def predio(q):
    X0, Zz = GRAMA; pj = proj3(None)
    def f(t, x): dia(t, MEIODIA); t.q.chao[2] = t.q.chao[3] = 0; t.tempo = x; t.poe(m2('predio'), T(X0 + 11.5, 0, Zz)); Pa.nave(t, T(X0 - 8.5, 0, Zz) @ R('y', 140 + 6 * x), abas=(20, 20, 20, 20), fuligem=.3); t.sombra((X0, 24, Zz), 62); Cam((0, (X0 + 14, 5, Zz + 84), (X0 + 1.5, 33, Zz), 54), (q.dur + .1, (X0 + 4, 8, Zz + 78), (X0 + 1.5, 33, Zz), 54))(t, x)
    return E3(f), J(RECV(), T_('17 ANDARES', q.t(7, 'dezessete') - .06, 99, 130, 330))
@S.plano(TP - .46, t0(8) - .22)
def pegou(q): tp = TP - q.a; return c_captura_nave(q, -tp, Cam((0, (44, 92, 36), (-4, 101, 0), 68), (tp, (38, 95, 30), (-4, 100, 0), 66), (q.dur + .1, (42, 97, 34), (-4, 98, 0), 66)), treme=.45), J(Pancada(tp, f=1.2), RECV(), T_('PEGO NO AR!', q.t(7, 'pego') - .03, 99, 124, 330))
@S.plano(t0(8) - .22, TOT)
def fim(q):
    d = q.dur; return rua_costas(q, aponta=-1, cam=cl((0, (.02, .98, 4.2), (.05, 2.65, -4), 60), (d, (.05, .86, 4.75), (.05, 2.85, -4), 60)), luz=lambda t: (-8.6 + .8 * (t - d), 21.6 - .2 * (t - d), 35, -24 - 1.2 * (t - d), 1.5)), J(Vert(.10, .20), EV_('E VOCÊ, VIU?', q.t(8, 'filma') + .25, 99, 330, 84), EV_('DE QUAL CIDADE?', q.t(8, 'filma') + .55, 99, 470, 66, '#ffffff', '#1b2350', giro=1))
if __name__ == '__main__':
    a = sys.argv; S.confere()
    if a[1] == 'tempos': [print(f'{x[1]:6.2f} {x[2]:6.2f} {x[2] - x[1]:5.2f} {x[0]}') for x in S.pl]
    if a[1] == 'folha': S.folha(a[2].split(',') if len(a) > 2 and a[2] != '-' else None, a[3], int(a[4]) if len(a) > 4 else 3)
    if a[1] == 'foto': S.foto(a[2], [float(x) for x in a[3].split(',')], a[4])
    if a[1] == 'render': S.render(a[2].split(',') if len(a) > 2 else None)
