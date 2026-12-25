"""Filme da cheia, cenas 1 a 6. Cada plano devolve (fonte, sobreposicao)."""
from ce import *
from gr import *
IT = MID; F = lambda n: f'{IT}/{n}'
I6, I0, I1, I3, I9 = 'i_6_DJI_20261221091018_0303_D-1', 'i_0_20261216WB-13-scaled', 'i_1_20261216WB-7', 'i_3_DJI_20261221103509_0315_D', 'i_9_DJI_20261221103425_0311_D-sc'
def toon(n):
    def f(q):
        if not os.path.exists(f'{SD}/toon/{n}.mp4'): raise FileNotFoundError(n)
        return Video(f'{SD}/toon/{n}.mp4', 0., q.dur)
    return f
VX = lambda T0, T1: plano(T0, T1, 30)
MANHA = 'manha'
def sat(nome, *k, ganho=1.1, escuro=0.): im = cv2.imread(f'{SAT}/{nome}.jpg'); return MapaSat(np.ascontiguousarray(cv2.convertScaleAbs(im, alpha=ganho)[..., ::-1]), *k, escuro=escuro)
# ================================================================ 1. GANCHO
@plano(0, p(0, 'De', 2) - .12)
def a_povo(q): return c_povo(q), faixa('SECA DE 2021', 'Rio Paraná, entre o Brasil e o Paraguai', .35, q.dur + 9)
@plano(p(0, 'De', 2) - .12, t0(1) - .10)
def a_larga(q): return can(ABERTA(q.dur), -8., extra=povo_longe, sol=MANSO, barro=.2, raio=300), J(ET('PARAGUAI', 330, 330, q.t(0, 'pais') - .1, 99, AZ, '#ffffff', 58, NE_), ET('BRASIL', 1590, 330, q.t(0, 'outro') - .1, 99, AZ, '#ffffff', 58, NE_))
@plano(t0(1) - .10, p(1, 'É', 2) - .10)
def a_sobe(q):
    a, b = q.t(1, 'chegou') - .1, q.t(1, 'daquilo') + .35; u = lambda t: sv(a, b, t); return can(C3((0, (70, 66, 268), (0, 12, -30), 43), (q.dur + .1, (58, 64, 250), (0, 16, -30), 42)), lambda t: -8 + 29.67 * u(t), sol=MANSO, barro=lambda t: .2 + .6 * u(t), raio=300), J(faixa('DEZEMBRO DE 2026', 'o mesmo rio', .15), Conta(lambda t: 29 * u(t), 1500, 250, q.t(1, 'vinte') - .25, 99, 190, sub='METROS ACIMA', fmt=lambda n: f'+{n:.0f}', subtam=.30))
@plano(p(1, 'É', 2) - .10, t0(2) - .12)
def a_predio(q):
    a, b = .45, q.t(1, 'andares', fim=True) + .5; pj = proj3(None); return c_predio(q, (a, b)), J(Medida(pj, (-14.5, -7.6, 2), (-14.5, 21.4, 2), '29 m', .15, lado=-1, tam=92), ET('10 ANDARES', 1500, 250, q.t(1, 'dez') - .08, 99, AM, '#1b2350', 74, giro=-1.5))
@plano(t0(2) - .12, t0(3) - .40)
def a_muro(q): return usi(C3((0, (260, 54, 760), (-40, 62, 40), 50), (q.dur + .1, (120, 46, 520), (-60, 66, 40), 50))), None
@plano(t0(3) - .40, ABRE[0])
def a_nao(q): return Foto(F(I6 + '.jpg'), q.dur, (.52, .62, 1.0), (.47, .52, 1.26)), J(grande('NÃO SEGURA', 960, 230, q.t(3, 'Nao') - .04, 99, 170, '#ffffff'))
# ================================================================ 3. A PEDRA QUE CANTA
@plano(ABRE[1], qd(p(5, 'Quer') - .10) / FPS)
def m01(q): return toon('m01')(q), None
@plano(qd(p(5, 'Quer') - .10) / FPS, t0(6) - .35)
def m02(q): return toon('m02')(q), None
ANTIGA = dict(sol=(.60, .30, .74), csol=(3.5, 2.55, 1.6), zen=(.15, .26, .54), hor=(.90, .74, .62), amb=(.22, .18, .15), fogd=4200., fogmax=.93, exp=.62)
def pedra(cam, sol=ANTIGA, nivel=2., **k):
    def ex(t, x): t.poe(g('ilhota', Ca.ilhota), T(0, nivel, 0), {0: nivel, 1: 1.}); t.poe(g('mato', Ca.mato), T(0, nivel, 0))
    return can(cam, nivel, extra=ex, sol=sol, com_ponte=False, **{**dict(barro=.30, vel=2.0, sombra=(0, 2, 0), raio=140), **k})
class Ondas:
    """aneis de som saindo da pedra, deitados na agua"""
    def __init__(s, tempos, t1=99., y=2.15, co=(1., .86, .45)): s.ts, s.t1, s.y, s.co, s.pj = tempos, t1, y, co, proj3(None)
    def __call__(s, im, t):
        L_ = None
        for a in s.ts:
            u = (t - a) / 2.6
            if not 0 < u < 1 or t > s.t1: continue
            L_ = im.copy() if L_ is None else L_; r = 21 + 62 * u; an = np.linspace(0, TAU, 90); ps = []
            for w in an:
                x, y, z = tela().projeta((r * math.cos(w), s.y, r * 1.3 * math.sin(w)))
                if z > .5: ps.append((x * W / tela().w, y * W / tela().w))
            if len(ps) > 8: cv2.polylines(L_, [np.round(np.array(ps) * 8).astype(np.int32)], len(ps) == 90, tuple(int(255 * c) for c in s.co), max(1, int(9 * (1 - u))), cv2.LINE_AA, 3); im = cv2.addWeighted(L_, .75 * (1 - u) ** .7, im, 1 - .75 * (1 - u) ** .7, 0); L_ = im.copy()
        return im
@plano(t0(6) - .35, p(6, 'A') - .12)
def b_ilha(q): return pedra(C3((0, (-62, 26, 128), (0, 4, -10), 40), (q.dur + .1, (-46, 19, 104), (0, 4, -6), 38))), None
@plano(p(6, 'A') - .12, p(6, 'Guarda') - .12)
def b_canta(q): b = q.t(6, 'batia'); return pedra(C3((0, (-24, 7.2, 52), (0, 4.6, 4), 36), (q.dur + .1, (-16, 6.0, 46), (0, 4.6, 4), 34))), Ondas([b, b + .42, b + .84, b + 1.26, b + 1.68])
@plano(p(6, 'Guarda') - .12, t0(7) - .15)
def b_guarda(q): b = q.t(6, 'final') - .1; return pedra(C3((0, (30, 15, 78), (0, 4, 0), 36), (q.dur + .1, (20, 10, 60), (0, 4.6, 0), 32))), Ondas([b])
@plano(t0(7) - .15, t0(8) - .12)
def b_perguntas(q):
    a = [q.t(7, 'De') - .1, q.t(7, 'Por') - .1, q.t(7, 'E') - .1]; ch = ChuvaNASA(lambda t: 8.2 + t * .35, (0, 1050, 1060, 1900), (9, 1000, 1100, 1700), forca=.70); po = Video('v_todas_comportas', 18.2, 6, recorte=(.42, .5, 1.05)); ve = Foto(F(I6 + '.jpg'), 5., (.40, .55, 1.15), (.45, .5, 1.35)); return Paineis([(ch, a[0], '1', 'DE ONDE\nSAIU TANTA ÁGUA?'), (po, a[1], '2', 'POR QUE NÃO\nFECHA A PORTA?'), (ve, a[2], '3', 'O QUE ELA FAZ,\nENTÃO?')]), grande('TRÊS PERGUNTAS', 960, 440, q.t(7, 'tres') - .1, a[0] - .05, 150)
@plano(t0(8) - .12, t0(9) - .40)
def b_checar(q): c = q.t(8, 'tudo') - .02; return usi(C3((0, (560, 330, 1350), (-400, 60, 200), 42), (q.dur + .1, (500, 310, 1260), (-400, 62, 200), 41))), J(G.Carimbo('É TUDO VERDADE', c, 960, 420, 190, 99) if False else Pop(G.carimbo_img('É TUDO VERDADE', 170, '#1fa34d'), 960, 400, c, 99, -5))
# ================================================================ 4. DE ONDE VEIO TANTA AGUA
class Registro:
    """a torneira gira, gira e o volante sai voando"""
    def __init__(s, solta): s.s = solta
    def __call__(s, t):
        def f(c, _):
            u = max(0, t - s.s); jor = 1 if u > 0 else lp(0, s.s, t) * .35; r = np.random.default_rng(int(t * 30)); c.set_line_join(C.LINE_JOIN_ROUND)
            def met(x, y, w, h, v=False): g_ = C.LinearGradient(x, y, x + (0 if not v else w), y + (h if not v else 0)); [g_.add_color_stop_rgb(k, *q) for k, q in ((0, (.42, .47, .54)), (.3, (.86, .89, .93)), (.62, (.58, .63, .70)), (1, (.26, .29, .36)))]; c.set_source(g_); redondo(c, x, y, w, h, 16); c.fill_preserve(); c.set_source_rgb(.09, .11, .24); c.set_line_width(6); c.stroke()
            met(-40, 520, 900, 130); met(820, 480, 60, 210); met(860, 500, 250, 170); met(945, 360, 80, 170, True); met(925, 340, 120, 50)
            if jor:
                for i in range(int(10 + 90 * jor)):
                    v = r.uniform(.2, 1); a = r.uniform(-.34, .34) * (.5 + jor) - (.10); l = v * (260 + 760 * jor); x0, y0 = 1112, 585 + r.uniform(-52, 52); x, y = x0 + l * math.cos(a), y0 + l * math.sin(a) + 260 * v * v; c.set_line_cap(C.LINE_CAP_ROUND); c.move_to(x0 + l * .55 * math.cos(a), y0 + l * .55 * math.sin(a) + 260 * (v * .55) ** 2); c.line_to(x, y); c.set_source_rgba(.62, .86, 1, r.uniform(.4, .95)); c.set_line_width(r.uniform(5, 26) * (.4 + .6 * jor)); c.stroke()
            cx, cy = 985 + 560 * u, 318 - 1500 * u + 1700 * u * u; an = (t * 5.5 + 9 * t * t) if u <= 0 else 40 + u * 16; sq = .30 if u <= 0 else abs(math.sin(u * 9)) * .8 + .2; c.save(); c.translate(cx, cy); c.rotate(0 if u <= 0 else u * 5); c.scale(1, sq); c.set_line_width(40); c.arc(0, 0, 150, 0, TAU); c.set_source_rgb(.09, .11, .24); c.set_line_width(56); c.stroke_preserve(); c.set_source_rgb(.90, .20, .17); c.set_line_width(40); c.stroke()
            for k in range(5): a = an + k * TAU / 5; c.move_to(0, 0); c.line_to(140 * math.cos(a), 140 * math.sin(a)); c.set_source_rgb(.09, .11, .24); c.set_line_width(42); c.stroke_preserve(); c.set_source_rgb(.90, .20, .17); c.set_line_width(28); c.stroke()
            c.arc(0, 0, 44, 0, TAU); c.set_source_rgb(.72, .12, .11); c.fill_preserve(); c.set_source_rgb(.09, .11, .24); c.set_line_width(7); c.stroke(); c.restore()
        return Anim(f)(fundo_azul((24, 60, 104), (60, 128, 170), False).copy(), t)
@plano(t0(9) - .40, p(9, 'como') - .06)
def c_chove(q): return usi(C3((0, (300, 120, 980), (-420, 60, 200), 46), (q.dur + .1, (270, 112, 930), (-420, 62, 200), 45)), 'chuva'), Chuva(1.1)
@plano(p(9, 'como') - .06, t0(10) - .12)
def c_registro(q): return Registro(q.t(9, 'perdido')), None
@plano(t0(10) - .12, t0(11) - .12)
def c_mapachuva(q):
    m_ = ChuvaNASA(lambda t: 1 + 19 * lp(.2, q.t(10, 'Teve') + .2, t), (0, 1440, 880, 2880), (q.dur, 1180, 960, 2050)); a, b = q.t(10, 'trezentos') - .1, q.t(10, 'quatrocentos') - .1
    return m_, J(Conta(lambda t: 1 + 19 * lp(.2, q.t(10, 'Teve') + .2, t), 230, 150, .1, 99, 130, '#ffffff', 'DE DEZEMBRO', lambda n: f'{int(n)}', .30), Pino(m_.m, ll(-54.59, -25.41), 'ITAIPU', -170, 90, q.t(10, 'usina') - .1), Conta(conta_ate(0, 350, a - .3, a + .9), 1480, 300, a - .3, 99, 200, sub='milímetros, na média', fmt=lambda n: f'+{n:.0f}', subtam=.26), Conta(conta_ate(350, 400, b - .2, b + .5), 1480, 620, b - .2, 99, 150, '#ff9aa8', 'em alguns lugares', lambda n: f'+{n:.0f}', .34))
class Quadrado:
    """um metro por um metro; a agua sobe ate 40 cm (400 litros)"""
    def __init__(s, q): s.a, s.b = q.t(11, 'um') - .1, q.t(11, 'quatrocentos') - .15
    def __call__(s, t):
        P_ = lambda x, y, z: (960 + (x - z) * 400, 470 + (x + z) * 200 - y * 470); u = sv(0, .5, t - s.a); h = .40 * sv(0, 1.35, t - s.b)
        def f(c, _):
            def pol(ps, co, w=0, b='#0f1738'): [(c.line_to if i else c.move_to)(*p_) for i, p_ in enumerate(ps)]; c.close_path(); c.set_source_rgba(*co); c.fill_preserve(); c.set_source_rgba(*cor(b)); c.set_line_width(w); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke() if w else c.new_path()
            for i in range(-3, 4):
                for j in range(-3, 4):
                    if (i, j) != (0, 0): pol([P_(i + .02, 0, j + .02), P_(i + .98, 0, j + .02), P_(i + .98, 0, j + .98), P_(i + .02, 0, j + .98)], cor('#c99b62' if (i + j) % 2 else '#bd8d55', 1), 2, '#a87a45')
            pol([P_(0, 0, 0), P_(1, 0, 0), P_(1, 0, 1), P_(0, 0, 1)], cor('#ffe9b8' if u > .02 else '#c99b62'), 3)
            if h > .004:
                w_ = lambda x, z: h + .010 * math.sin(t * 5 + x * 7 + z * 5) * min(1, h * 8); pol([P_(0, 0, 1), P_(1, 0, 1), P_(1, w_(1, 1), 1), P_(0, w_(0, 1), 1)], (.13, .47, .82, .90), 5); pol([P_(1, 0, 0), P_(1, 0, 1), P_(1, w_(1, 1), 1), P_(1, w_(1, 0), 0)], (.09, .36, .68, .92), 5); pol([P_(0, w_(0, 0), 0), P_(1, w_(1, 0), 0), P_(1, w_(1, 1), 1), P_(0, w_(0, 1), 1)], (.42, .78, .98, .92), 5, '#ffffff')
            if 0 < t - s.b < 1.5:
                r = np.random.default_rng(int(t * 24)); x, y = P_(.5, h, .5); c.set_source_rgba(.36, .74, .97, .92); c.move_to(x - 78, -20); c.line_to(x + 78, -20); c.curve_to(x + 60, y * .5, x + 52, y - 60, x + 66, y); c.line_to(x - 66, y); c.curve_to(x - 52, y - 60, x - 60, y * .5, x - 78, -20); c.fill()
                for k in range(26): a = r.uniform(0, TAU); l = r.uniform(30, 190); c.arc(x + l * math.cos(a), y - abs(math.sin(a)) * l * .7, r.uniform(4, 13), 0, TAU); c.set_source_rgba(.75, .92, 1, .9); c.fill()
            if u > .02:
                c.set_line_width(9); c.set_source_rgba(*cor('#e5403c', u)); [(c.line_to if i else c.move_to)(*p_) for i, p_ in enumerate([P_(0, 0, 0), P_(1, 0, 0), P_(1, 0, 1), P_(0, 0, 1)])]; c.close_path(); c.stroke() if h < .004 else c.new_path()
                x, y = P_(.5, 0, 1); texto(c, '1 metro', x - 150, y + 62, 54, '#ffffff', contorno='#1a1230', w=12); x, y = P_(1, 0, .5); texto(c, '1 metro', x + 150, y + 62, 54, '#ffffff', contorno='#1a1230', w=12)
        return Anim(f)(fundo_azul((120, 186, 226), (206, 232, 244), False).copy(), t)
@plano(t0(11) - .12, t0(12) - .15)
def c_quadrado(q): b = q.t(11, 'quatrocentos') - .15; return Quadrado(q), J(ET('1 milímetro de chuva = 1 litro por metro quadrado', 960, 130, .5, q.t(11, 'Agora') - .1, AZ, '#ffffff', 50, NE_), Conta(conta_ate(0, 400, b, b + 1.3), 1530, 240, b, 99, 190, sub='LITROS'))
class Pacifico:
    """El Nino: a lingua de agua quente no Pacifico e o caminho ate o sul do Brasil"""
    def __init__(s, a, b, dur):
        m_ = Mp.Mapa(-178, -30, -8, res='l', area=2000.); s.m = m_; te = m_.terra(); im = np.zeros((H, W, 3), np.float32); y = np.linspace(0, 1, H)[:, None, None]; im[:] = np.array([18, 62, 112]) * (1 - y) + np.array([14, 44, 92]) * y; al = te[..., None].astype(np.float32) / 255; im = im * (1 - al) + np.array([92, 128, 86]) * al; bo = cv2.Canny(te, 50, 150); im[cv2.dilate(bo, np.ones((2, 2))) > 0] = (214, 230, 210); s.im = im.astype(np.uint8); s.te = 1 - al; s.a, s.b, s.dur = a, b, dur
        X, Y = np.meshgrid(np.arange(W), np.arange(H)); lon = X / m_.k + m_.lon0; lat = m_.lat - (Y - H / 2) / m_.kl; s.lon = lon; s.q = np.exp(-(lat / (4.6 + .035 * (lon + 178) * .6)) ** 2) * np.clip((lon + 176) / 12, 0, 1) * np.clip((-74 - lon) / 5, 0, 1)
    def __call__(s, t):
        u = sv(s.a, s.a + 1.5, t); fr = -80 - 98 * u; k = np.clip((s.lon - fr) / 14, 0, 1) * s.q * (.86 + .14 * np.sin(s.lon * .30 + t * 2.4)); k = (k * s.te[..., 0] * u)[..., None]; q = np.clip(k * 1.3, 0, 1); co = np.array([226, 52, 36]) * np.minimum(q * 1.7, 1) + np.array([24, 96, 20]) * np.clip(q * 2 - 1, 0, 1); im = np.clip(s.im * (1 - np.clip(q * 1.25, 0, .94)) + co * np.clip(q * 1.25, 0, .94), 0, 255).astype(np.uint8)
        v = sv(s.b, s.b + 1.1, t)
        if v > 0:
            ps = np.array([s.m.xy(*p_) for p_ in ((-96, 0), (-88, -12), (-78, -24), (-66, -29), (-57, -26.5))]); P_, _ = _liso(ps, 160); n = max(2, int(160 * v)); pt = np.round(P_[:n] * 8).astype(np.int32)[None]
            for w, c in ((34, (20, 24, 54)), (22, (255, 214, 90))): cv2.polylines(im, pt, False, c, w, cv2.LINE_AA, 3)
            e = P_[n - 1]; d = P_[n - 1] - P_[max(0, n - 8)]; d /= max(1e-6, np.hypot(*d)); m_ = np.array([-d[1], d[0]]); tri = np.round(np.array([e + d * 52, e + m_ * 40, e - m_ * 40]) * 8).astype(np.int32); cv2.fillConvexPoly(im, tri, (255, 214, 90), cv2.LINE_AA, 3); cv2.polylines(im, [tri], True, (20, 24, 54), 5, cv2.LINE_AA, 3)
        z = 1 + .16 * sv(0, s.dur, t); cx, cy = s.m.xy(-92, -11); M_ = np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]); return cv2.warpAffine(im, M_, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
from gr import _liso, _tit
@plano(t0(12) - .15, t0(13) - .15)
def c_nino(q): a = q.t(12, 'El') - .1; return Pacifico(a - 1.2, a + .7, q.dur), J(ET('A CULPA TEM NOME DE CRIANÇA', 760, 200, q.t(12, 'nome') - .1, a - .06, AM, '#1b2350', 66), grande('EL NIÑO', 640, 250, a, 99, 170), ET('MUITO FORTE', 640, 420, q.t(12, 'muito') - .06, 99, '#e5403c', '#ffffff', 74, '#ffffff', giro=-1.5))
@plano(t0(13) - .15, p(13, 'Em') - .12)
def c_madrugada(q):
    ra = (.9, 2.3, q.t(13, 'forte') - .02, q.dur - .6); a = q.t(13, 'madrugada') - .1; return usi(C3((0, (330, 96, 1000), (-380, 62, 200), 46), (q.dur + .1, (250, 84, 900), (-380, 64, 200), 45)), 'noite', extra=luzes_usina, nev=.7), J(Chuva(1.25, .22, ra), faixa('SÁBADO, 19 DE DEZEMBRO', 'de madrugada', a, 99))
@plano(p(13, 'Em') - .12, t0(14) - .12)
def c_sentiu(q): return Corte(lambda t: 219.35 + .55 * sv(.2, q.dur - .3, t), lambda t: .8, lambda t: 1.), J(Chuva(.8), Anim(lambda c, t: relogio(c, 330, 250, 130, 1 + 10 * sv(.2, q.dur - .4, t)), 0), ET('10 HORAS', 330, 455, .3, 99, AM, '#1b2350', 52))
@plano(t0(14) - .12, p(14, 'isso') - .20)
def c_trinta(q): a = q.t(14, 'trinta') - .1; return sat('vf_2026-12-17', (0, 900, 330, 900), (q.dur, 930, 330, 1250), ganho=1.12), J(Conta(conta_ate(0, 30555, a, a + 1.9), 1240, 400, a, 99, 230, sub='metros cúbicos', subtam=.30), ET('POR SEGUNDO', 1240, 700, q.t(14, 'Por') - .05, 99, '#e5403c', '#ffffff', 84, '#ffffff', giro=-1.5))
@plano(p(14, 'isso') - .20, qd(t0(15) - .20) / FPS)
def c_media(q): return usi(C3((0, (-900, 420, -1500), (-300, 90, 200), 46), (q.dur + .1, (-820, 380, -1380), (-300, 90, 200), 45))), J(Anim(lambda c, t: relogio(c, 960, 380, 190, 24 * sv(.1, q.dur - .2, t)), 0), ET('A MÉDIA DO DIA INTEIRO', 960, 690, q.t(14, 'media') - .1, 99, AM, '#1b2350', 66))
@plano(qd(t0(15) - .20) / FPS, qd(t0(16) - .08) / FPS)
def m03(q): return toon('m03')(q), None
@plano(qd(t0(16) - .08) / FPS, qd(t0(17) - .08) / FPS)
def c_pisc1(q): return c_piscinas(q, 1.30, k0=0), ET('12 PISCINAS OLÍMPICAS', 960, 170, q.t(16, 'Doze') - .02, 99, AM, '#1b2350', 80)
@plano(qd(t0(17) - .08) / FPS, qd(t0(18) - .10) / FPS)
def m04(q): return toon('m04')(q), None
@plano(qd(t0(18) - .10) / FPS, qd(t0(19) - .10) / FPS)
def c_pisc2(q): return c_piscinas(q, .55, C3((0, (-300, 205, -520), (-40, 140, -160), 48), (q.dur + .1, (-280, 200, -500), (-40, 140, -160), 47))), ET('POR SEGUNDO', 960, 170, q.t(18, 'segundo') - .15, 99, '#e5403c', '#ffffff', 92, '#ffffff', giro=-1.5)
@plano(qd(t0(19) - .10) / FPS, qd(t0(20) - .20) / FPS)
def m05(q): return toon('m05')(q), J(Conta(lambda t: 12 * min(5, 1 + math.floor(max(0, t - .35) / max(.1, (q.t(19, 'sessenta') - .35) / 4))), 160, 300, .3, 99, 132, sub='PISCINAS', subtam=.33))
class Quarta:
    """linha do tempo 1982-2026 com as quatro gotas"""
    def __init__(s, q): s.f = Fundo(); A = lambda w, n=1: q.t(20, w, n); s.d = [(1983, A('oitenta', 2) - .1), (1990, A('noventa', 1) - .1), (1997, A('noventa', 2) - .1), (2026, .9)]; s.l = A('Acima') - .1; s.i = A('oitenta', 1) - .3
    def __call__(s, t):
        X = lambda a: 190 + (a - 1982) / 44 * 1540; Y = 640
        def f(c, _):
            u = sv(.0, .8, t); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgba(1, 1, 1, .9); c.set_line_width(10); c.move_to(X(1982), Y); c.line_to(X(1982) + (X(2026) - X(1982)) * u, Y); c.stroke()
            for a in range(1985, 2026, 5):
                if X(a) < X(1982) + (X(2026) - X(1982)) * u: c.set_line_width(4); c.set_source_rgba(1, 1, 1, .5); c.move_to(X(a), Y - 13); c.line_to(X(a), Y + 13); c.stroke()
            k = sv(s.i, s.i + .3, t)
            if k > 0: _esq(c, '1982: nasce o lago', X(1982) - 20, Y + 150, 40 * k + .1, '#bcd0ff')
            for ano, a in s.d:
                e = pop(t, a, 99, .3)
                if e <= .02: continue
                hj = ano == 2026; r = (74 if hj else 62) * e; x, y = X(ano), Y - 150 - (30 if hj else 0); c.set_source_rgba(1, 1, 1, .6); c.set_line_width(4); c.move_to(x, Y - 12); c.line_to(x, y + r * .7); c.stroke(); c.new_path(); c.move_to(x, y - r * 1.55); c.curve_to(x + r * .5, y - r * .8, x + r, y - r * .4, x + r, y + r * .10); c.arc(x, y + r * .10, r, 0, math.pi); c.curve_to(x - r, y - r * .4, x - r * .5, y - r * .8, x, y - r * 1.55); c.close_path(); c.set_source_rgba(*cor('#ffc72e' if hj else '#35a8ff')); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(6); c.stroke(); texto(c, str(ano), x, Y + 66, 58 * e, '#ffc72e' if hj else '#ffffff')
        return Anim(f)(s.f(t), t)
@plano(qd(t0(20) - .20) / FPS, t0(21) - .35)
def c_quarta(q): return Quarta(q), J(ET('4ª MAIOR DESDE 1982', 960, 160, q.t(20, 'quarta') - .05, q.t(20, 'Acima') - .15, AM, '#1b2350', 74), ET('ACIMA DE 30 MIL', 960, 160, q.t(20, 'Acima') - .05, 99, '#35a8ff', '#ffffff', 74, '#ffffff'))
# ================================================================ 5. POR QUE NAO FECHA A PORTA
@plano(t0(21) - .35, qd(t0(22) - .15) / FPS)
def m06(q): return toon('m06')(q), None
@plano(qd(t0(22) - .15) / FPS, t0(23) - .10)
def d_partes(q): return Foto(F('f_vert_fechado.jpg'), q.dur, (.62, .42, 1.25), (.60, .44, 1.05)), None
@plano(t0(23) - .10, p(23, 'Chegaram') - .12)
def d_turbinas(q): return Video('v_marca', 15.7, q.dur, vel=.8, recorte=(.55, .5, 1.02)), J(Conta(conta_ate(0, 20, q.t(23, 'vinte') - .1, q.t(23, 'turbinas') + .2), 330, 240, q.t(23, 'vinte') - .1, q.t(23, 'engolem') - .15, 210, sub='TURBINAS'), Conta(conta_ate(0, 13000, q.t(23, 'treze') - .3, q.t(23, 'treze') + .5), 480, 240, q.t(23, 'treze') - .3, 99, 180, sub='m³ por segundo, no máximo', subtam=.29))
class Sobra:
    """30 mil chegam; 13 mil cabem nas turbinas; o resto sobra"""
    def __init__(s, b): s.b, s.f = b, Fundo()
    def __call__(s, t):
        def f(c, _):
            x, y1, w, h = 700, 830, 300, 640; u = sv(.05, .75, t); k = 13 / 30.555; H_ = h * u; c.save(); redondo(c, x, y1 - h, w, h, 26); c.set_source_rgba(1, 1, 1, .10); c.fill_preserve(); c.clip(); c.rectangle(x, y1 - H_, w, H_); c.set_source_rgba(*cor('#c77a45')); c.fill(); v = sv(s.b - .5, s.b, t)
            if v > 0: c.rectangle(x, y1 - h * k, w, h * k); c.set_source_rgba(*cor('#2f8f6b', v)); c.fill(); c.rectangle(x, y1 - h, w, h * (1 - k)); c.set_source_rgba(*cor('#e5403c', v * (.86 + .14 * math.sin(t * 8)))); c.fill()
            c.restore(); redondo(c, x, y1 - h, w, h, 26); c.set_source_rgba(1, 1, 1, .95); c.set_line_width(7); c.stroke()
            if v > 0: c.set_line_width(6); c.move_to(x - 26, y1 - h * k); c.line_to(x + w + 26, y1 - h * k); c.stroke(); _esq(c, 'cabe nas turbinas', x + w + 44, y1 - h * k / 2 - 34, 46 * v + .1, '#9fe8c9'); _esq(c, '13 mil', x + w + 44, y1 - h * k / 2 + 26, 76 * v + .1, '#ffffff'); _esq(c, 'SOBROU', x + w + 44, y1 - h * (1 + k) / 2 - 34, 84 * v + .1, '#ff8f8b'); _esq(c, 'mais da metade', x + w + 44, y1 - h * (1 + k) / 2 + 40, 50 * v + .1, '#ffffff')
        return Anim(f)(s.f(t), t)
@plano(p(23, 'Chegaram') - .12, qd(t0(24) - .20) / FPS)
def d_sobra(q): return Sobra(q.t(23, 'Mais')), Conta(conta_ate(0, 30000, .05, .8), 390, 360, .05, 99, 150, sub='chegaram')
@plano(qd(t0(24) - .20) / FPS, qd(t0(25) - .10) / FPS)
def m07(q): return toon('m07')(q), None
@plano(qd(t0(25) - .10) / FPS, p(25, 'Por') - .12)
def d_lago(q): return sat('vf_2026-12-21', (0, 860, 330, 1500), (q.dur, 850, 300, 800), ganho=1.35), J(Conta(conta_ate(0, 1350, .3, 1.5), 1480, 330, .3, 99, 190, sub='km² de lago', subtam=.32), ET('MAIOR QUE A MANCHA URBANA DE SÃO PAULO', 960, 820, q.t(25, 'area') - .1, 99, AM, '#1b2350', 50))
class Conta_:
    """a conta escrita no caderno, linha por linha"""
    def __init__(s, ls, dur): s.ls = ls; y = np.linspace(0, 1, H)[:, None, None]; im = np.zeros((H, W, 3), np.float32); im[:] = np.array([250, 246, 232]) * (1 - .06 * y); im[:, 210:216] = (232, 120, 120); [im.__setitem__((slice(k, k + 3), slice(None)), (176, 202, 226)) for k in range(120, H, 96)]; s.im = im.astype(np.uint8)
    def __call__(s, t):
        def f(c, _):
            for (a, tx, co, tam, y) in s.ls:
                u = lp(a, a + .55, t)
                if u > 0: n = max(1, int(round(len(tx) * u))); _esq(c, tx[:n], 270, y, tam, co)
        return Anim(f)(s.im.copy(), t)
from fg import _esq
@plano(p(25, 'Por') - .12, qd(t0(26) - .20) / FPS)
def d_conta(q): return Conta_([(.05, 'Lago: 1.350 km²', '#1b2350', 78, 200), (.50, 'Subir 1 metro = 1.350.000.000 m³', '#1b2350', 78, 392), (1.05, 'Chegando: 30.555 m³ por segundo', '#1b2350', 78, 584), (1.55, 'Tempo = ?', '#e5403c', 96, 776)], q.dur), None
@plano(qd(t0(26) - .20) / FPS, qd(p(26, 'lago') - .35) / FPS)
def m08(q): return toon('m08')(q), None
@plano(qd(p(26, 'lago') - .35) / FPS, t0(27) - .12)
def d_metro(q): a, b = q.t(26, 'subiria') - .1, q.dur - .35; return Corte(lambda t: 219.5 + 1. * sv(a, b, t), lambda t: 0., lambda t: 1.), J(Anim(lambda c, t: relogio(c, 1560, 300, 170, 12 * sv(a, b, t)), 0), ET('+1 METRO', 640, 210, q.t(26, 'metro') - .1, 99, AM, '#1b2350', 74), ET('12 HORAS', 1560, 560, q.t(26, 'doze') - .1, 99, '#e5403c', '#ffffff', 70, '#ffffff'))
@plano(t0(27) - .12, qd(t0(28) - .20) / FPS)
def d_folga(q):
    def seta(c, t):
        u = sv(q.t(27, 'folga') - .1, q.t(27, 'folga') + .4, t)
        if u <= 0: return
        y0, y1 = Corte.Y(219.53), Corte.Y(220.50); c.set_source_rgba(*cor('#ffc72e')); c.set_line_width(9); c.set_dash([22, 14]); c.move_to(330, y1); c.line_to(1170, y1); c.stroke(); c.set_dash([]); c.set_line_width(12); c.set_line_cap(C.LINE_CAP_ROUND); yy = y0 + (y1 - y0) * u; c.move_to(700, y0); c.line_to(700, yy); c.stroke(); c.move_to(672, yy + 34); c.line_to(700, yy); c.line_to(728, yy + 34); c.stroke()
    return Corte(lambda t: 219.53, lambda t: .8), J(Anim(seta, 0), ET('FOLGA: QUASE 1 METRO', 560, 190, q.t(27, 'quase') - .1, 99, AM, '#1b2350', 66))
@plano(qd(t0(28) - .20) / FPS, qd(t0(30) - .22) / FPS)
def m09(q): return toon('m09')(q), None
@plano(qd(t0(30) - .22) / FPS, t0(31) - .28)
def d_acabou(q): u = lambda t: sv(.8, q.dur, t); return usi(C3((0, (-300, 152, -210), (260, 116, 10), 44), (q.dur + .1, (-250, 146, -170), (260, 119, 10), 43)), 'tarde', lago=lambda t: 120.6 + 3.4 * u(t), vaz=(0, 0, 0), mata_=0), J(ET('MEIO DIA', 960, 200, q.t(30, 'Meio') - .05, q.t(30, 'Depois') - .1, AM, '#1b2350', 110), ET('ACABOU A FOLGA', 960, 200, q.t(30, 'acabou') - .05, 99, '#e5403c', '#ffffff', 96, '#ffffff', giro=-1.5))
# ================================================================ 6. A PORTA DOS FUNDOS
@plano(t0(31) - .28, t0(32) - .12)
def e_fundos(q): return Video('v_lideranca', 29.6, q.dur + .1, recorte=(.52, .5, 1.02)), grande('VERTEDOURO', 960, 210, q.t(31, 'vertedouro') - .08, 99, 170)
GF = lambda ab: (lambda t: [ab(i, t) for i in range(14)])
@plano(t0(32) - .12, p(32, 'Cada') - .12)
def e_quatorze(q):
    a = q.t(32, 'catorze') - .15; pj = proj3(None)
    def nums(im, t):
        for i, x in enumerate(U.GX):
            k = a + i * .085
            if t > k: X, Y = pj((x, 131, 8), t); im = cola(np.ascontiguousarray(im), _tit(str(i + 1), 64, '#ffd02e'), X, Y - 26, pop(t, k, 99, .2))
        return im
    return usi(C3((0, (-790, 176, 330), (-900, 112, 0), 52), (q.dur + .1, (-830, 168, 290), (-900, 113, 0), 52)), vaz=(0, 0, 0), gates=[0.] * 14), nums
def pessoa_porta(t, x): Ca.gente(t, 1, U.GX[7] + 1.6, 100.1, 27, 180, .2, anda=.1); Ca.gente(t, 3, U.GX[7] - 1.2, 100.1, 28.2, 160, .3, anda=.1)
@plano(p(32, 'Cada') - .12, p(32, 'predio') - .34)
def e_medida(q):
    pj = proj3(None); X = U.GX[7]; return usi(C3((0, (X + 3, 107, 82), (X + 1, 111.5, 6), 36), (q.dur + .1, (X + 1, 106, 72), (X + 1, 111.5, 6), 36)), vaz=(0, 0, 0), gates=[0.] * 14, extra=pessoa_porta, sombra=(X, 105, 20), raio=130), J(Medida(pj, (X - 10, 122.6, 9), (X + 10, 122.6, 9), '', q.t(32, 'vinte') - .15, tam=80), ET('20 m', 960, 150, q.t(32, 'vinte') - .1, 99, AM, '#1b2350', 72), Medida(pj, (X + 11.4, 101, 14), (X + 11.4, 122.3, 9), '+21 m', q.t(32, 'mais') - .1, lado=1, tam=84))
@plano(p(32, 'predio') - .34, t0(33) - .25)
def e_levanta(q):
    a = q.t(32, 'levanta') - .45; ab = lambda i, t: sv(a + .06 * abs(i - 9), a + 1.5 + .06 * abs(i - 9), t) if i >= 4 else 0.; return usi(C3((0, (-770, 128, 170), (-850, 112, 0), 46), (q.dur + .1, (-776, 126, 178), (-852, 111, 0), 46)), vaz=lambda t: (0, sv(a + .15, a + 1.6, t), sv(a + .15, a + 1.6, t)), gates=GF(ab), nev=0), ET('7 ANDARES', 480, 200, q.t(32, 'sete') - .1, 99, AM, '#1b2350', 84)
@plano(t0(33) - .25, t0(34) - .35)
def e_dia23(q): a = q.t(33, 'vinte', 2) - .15; return Foto(F(I6 + '.jpg'), q.dur, (.40, .50, 1.42), (.46, .56, 1.05)), J(Conta(conta_ate(0, 21700000, a, a + 2.0), 1210, 700, a, 99, 180, sub='LITROS POR SEGUNDO', subtam=.30))
@plano(t0(34) - .35, qd(t0(35) - .55) / FPS)
def e_cataratas(q): a = .0; return Grade(Video('v_iguacu_arg', 6., q.dur, larg=1280), [a - .15 + i * .10 for i in range(14)]), ET('14 CATARATAS', 960, 540, q.t(34, 'Juntas') - .15, 99, AM, '#1b2350', 120, giro=-1.5)
@plano(qd(t0(35) - .55) / FPS, qd(t0(37) - .12) / FPS)
def m10(q): return toon('m10')(q), None
@plano(qd(t0(37) - .12) / FPS, p(37, 'nem') - .10)
def e_embora(q): return Video('v_lideranca', 23.0, q.dur + .1, recorte=(.5, .30, 1.45)), None
@plano(p(37, 'nem') - .10, t0(38) - .20)
def e_caixa(q): return can(C3((0, (-149, 34.6, 74), (-166, 28.2, 40), 28), (q.dur + .1, (-152, 34.1, 68), (-166, 28.6, 40), 26)), 18., extra=lambda t, x: (t.poe(g('casacx', casa_caixa), T(-166, 26, 40) @ R('y', 60)), t.poe(g('basecx', lambda: caixa((0, -1.6, 0), (9.6, 3.3, 7.6), U.CONCC)), T(-166, 26, 40) @ R('y', 60))), sol=MANSO, vila=True, com_ponte=False, sombra=(-166, 26, 40), raio=60), ET('VAZIA', 960, 170, q.t(37, 'caixa') + .15, 99, '#e5403c', '#ffffff', 90, '#ffffff', giro=-2)
@functools.lru_cache(None)
def _zap():
    w, h = 1180, 620; s, c = _tela(w + 80, h + 80); redondo(c, 40, 40, w, h, 44); c.set_source_rgb(.90, .97, .87); c.fill(); _esq(c, 'Encaminhada muitas vezes', 96, 100, 34, '#6b7a70', C.FONT_WEIGHT_NORMAL); _esq(c, 'URGENTE!!! REPASSEM!!!', 96, 186, 74, '#c22a26')
    r = np.random.default_rng(4); [(redondo(c, 96, 262 + i * 66, float(r.uniform(700, 1040)), 30, 15), c.set_source_rgba(.24, .34, .28, .34), c.fill()) for i in range(5)]; return sombra2(_img(s))
from camadas import _tela, _img
@plano(t0(38) - .20, t0(39) - .15)
def e_alerta(q): a = q.t(38, 'correu') - .25; m_ = q.t(38, 'mentira') - .05; return Fundo((30, 20, 34), (86, 40, 52), False), J(faixa('FIM DE SETEMBRO', '', .1), Pop(_zap(), 960, 520, a, 99, -1.5), Pop(G.carimbo_img('MENTIRA', 260, '#e0252f'), 960, 560, m_, 99, -9))
@plano(t0(39) - .15, p(39, 'essa') - .22)
def e_trabalha(q): return Video('v_lideranca', 14.6, q.dur + .1), None
class Triplo:
    def __init__(s, q): s.a, s.b = .15, q.t(39, 'triplo') - .7
    def __call__(s, im, t):
        def f(c, _):
            painel(c, 210, 250, 1500, 520, 34, '#0f1738', .84, NE_, 5); L_ = 1240
            for y, v, tx, n, co, a in ((400, 21.7, 'saiu neste mês', '21,7 mil m³/s', '#35a8ff', s.a), (620, 62.2, 'o vertedouro aguenta', '62,2 mil m³/s', '#ffc72e', s.b)):
                u = sv(a, a + .8, t)
                if u > 0: redondo(c, 290, y - 6, max(40, L_ * v / 62.2 * u), 82, 20); c.set_source_rgba(*cor(co)); c.fill(); _esq(c, tx, 290, y - 46, 46, '#ffffff'); _dir(c, n, 1610, y - 46, 50, co)
        return Anim(f)(im, t)
from fg import _dir
@plano(p(39, 'essa') - .22, t0(40) - .30)
def e_triplo(q): return Borra(Video('v_lideranca', 15.4, q.dur + .1)), Triplo(q)
class Borra:
    def __init__(s, f, sig=5., br=.6): s.f, s.s, s.b = f, sig, br
    def __call__(s, t): im = cv2.resize(s.f(t), (W // 4, H // 4), interpolation=cv2.INTER_AREA); im = cv2.GaussianBlur(im, (0, 0), s.s); return cv2.convertScaleAbs(cv2.resize(im, (W, H), interpolation=cv2.INTER_LINEAR), alpha=s.b)
