"""Cenas com personagens (motor m3d) do video da Starship."""
from fs_base import *
import palco as P, motor as m, direcao as D, camadas as Cm, graficos as G, captura as Cp
import elenco_star, cenas_star as CS
from palco import ator, lugar, gente, Plano, suav, NOITE, INTERNO, FESTA
SOR = dict(MTH_Sorriso=.8, BRW_Fun=.6); RI = dict(FELIZ=1.); SERIO = dict(BRW_Angry=.35, MTH_Sorriso=.1); SUSTO = dict(BRW_Surprised=1.1, EYE_Surprised=.7, MTH_O=.7); ESPANTO = dict(BRW_Surprised=.9, EYE_Surprised=.4, MTH_Sorriso=.4); DUVIDA = dict(BRW_Sorrow=.9, EYE_Surprised=.2, MTH_Sorriso=-.2); IRONIA = dict(BRW_Fun=.9, MTH_Sorriso=1., EYE_Close=.22); BRAVO = dict(BRW_Angry=1.1, MTH_Sorriso=-.4); TRISTE = dict(BRW_Sorrow=1.2, MTH_Sorriso=-.6); CONTENTE = dict(MTH_Sorriso=1., BRW_Fun=1.); PISCA = dict(EYE_Close_L=1., MTH_Sorriso=1., BRW_Fun=.8); MARAV = dict(BRW_Surprised=.8, EYE_Surprised=.35, MTH_Sorriso=.7)
NOITE_R = dict(luz=dict(dire=(-.45, .70, .75), cor=(.70, .78, 1.08), ceu=(.60, .68, 1.06), chao=(.46, .44, .58)), tinta=(.98, 1., 1.06))
cl = P.cam_livre
def eu(q, pos=(0, 0), vira=0., camera=None, jeito='animado', seed=1, expr=((0, SOR),), acoes=(), fala=True, blocos=None, **k): return ator('apresentador', pos, q.dur, vira, k.pop('faz', 'fala'), q.fala('narrador', blocos) if fala else (), jeito, olha=k.pop('olha', P.nas_cam(camera) if camera else None), expr=list(expr), seed=seed, acoes=list(acoes), **k)
def quem(q, nome, pos, vira=0., faz='escuta', jeito='neutro', camera=None, seed=1, expr=((0, dict(MTH_Sorriso=.5, BRW_Fun=.4)),), acoes=(), voz=None, blocos=None, **k): return ator(nome, pos, q.dur, vira, faz, q.fala(voz, blocos) if voz else (), jeito, olha=k.pop('olha', P.nas_cam(camera) if camera else None), expr=list(expr), seed=seed, acoes=list(acoes), **k)
# ---------------------------------------------------------------- a luz no ceu
@functools.lru_cache(4)
def _leque(n=760):
    """gas aceso pelo Sol, visto do chao: ponta brilhante e um leque enorme, transparente. O bico fica em (.16, .5) da imagem"""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n; dx, dy = x - .16, y - .5; r = np.hypot(dx, dy) + 1e-6; a = np.degrees(np.arctan2(dy, dx)); ab = 62.; k = 1 / (1 + np.exp((np.abs(a) - ab) / (3.5 + 9 * r))); casca = np.exp(-((np.abs(a) - ab + 10) / 11.) ** 2); I_ = k * (.55 * np.exp(-r / .22) + .26 * np.exp(-r / .55)) * (1 + .42 * casca) + .26 * np.exp(-(a / 15.) ** 2) * np.exp(-r / .34); g = np.random.RandomState(3); z = np.zeros_like(I_)
    for f, w in ((9, .5), (23, .3), (47, .2)): q = g.rand(f * 2 + 2).astype(np.float32); z += w * np.interp(a / 180 * f + f, np.arange(len(q)), q)
    I_ *= .86 + .28 * z; ar = .5 + .5 * np.cos(r * 58); I_ *= 1 + .10 * ar * np.exp(-r / .4); I_ *= np.clip((1 - r / .82) * 4, 0, 1) * np.clip(r / .012, 0, 1); bo = np.clip(np.minimum(np.minimum(x, 1 - x) / .10, np.minimum(y, 1 - y) / .26), 0, 1); I_ *= bo * bo * (3 - 2 * bo); b = np.clip(r / .5, 0, 1)[..., None]; c = np.array([1., 1., 1.]) * (1 - b) + np.array([.46, .70, 1.]) * b; return (np.clip(I_, 0, 1.6)[..., None] * c * 255).astype(np.float32)
class LuzNoCeu:
    """desenha a luz so onde ha ceu. caminho(t) = (az, el, tamanho, giro, forca)"""
    def __init__(s, caminho, ponto=1.): s.c, s.p = caminho, ponto
    def __call__(s, im, T_, t):
        az, el, tam, giro, fo = s.c(t); o, r, u, f, k, asp = T_.eixos; a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)]); z = d @ f
        if z <= .05 or fo <= 0: return im
        X = ((d @ r) / z * k / asp * .5 + .5) * W; Y = (.5 - (d @ u) / z * k * .5) * H; px = math.radians(tam) * k * H / 2; sp = _leque(); n = sp.shape[0]; e_ = px / n; c, q = math.cos(math.radians(giro)) * e_, math.sin(math.radians(giro)) * e_; ax, ay = .16 * n, .5 * n; M_ = np.float32([[c, -q, X - c * ax + q * ay], [q, c, Y - q * ax - c * ay]]); L_ = cv2.warpAffine(sp, M_, (W, H), flags=cv2.INTER_LINEAR if e_ > .5 else cv2.INTER_AREA) * fo
        br = 15 * s.p; x0, x1, y0, y1 = max(0, int(X - 130)), min(W, int(X + 130)), max(0, int(Y - 130)), min(H, int(Y + 130))
        if x1 > x0 and y1 > y0: yy, xx = np.mgrid[y0:y1, x0:x1]; dd = np.hypot(xx - X, yy - Y); L_[y0:y1, x0:x1] += (255 * np.exp(-(dd / (br * .42)) ** 2) + 120 * np.exp(-dd / (br * .9)) + 60 * np.exp(-((xx - X) / 1.6) ** 2) * np.exp(-np.abs(yy - Y) / 26) + 60 * np.exp(-((yy - Y) / 1.6) ** 2) * np.exp(-np.abs(xx - X) / 26))[..., None] * np.array([1., 1., 1.]) * min(1., fo * 1.3)
        pr = T_.prof if T_.prof.shape[1] == W else cv2.resize(T_.prof, (W, H), interpolation=cv2.INTER_NEAREST); mk = cv2.blur((pr < 1 / 30.).astype(np.float32), (3, 3))[..., None]; return cv2.add(im, np.clip(L_ * mk, 0, 255).astype(np.uint8))
class ToonCeu:
    def __init__(s, pl, *luzes): s.pl, s.lz = pl, luzes
    def __call__(s, t):
        T_ = tela_m(); im = cheio(s.pl.desenha(T_, t)).copy()
        for l in s.lz: im = l(im, T_, t)
        return im
def segura(at, prop, y=.17, z=.235, incl=0., x=0.): P.no_peito(at, prop, (x, y, z), incl); return at
def filma(a=-1, b=99, y=.17, z=.235, larg=.062, x=0.): return P.ergue(a, b, x=x, y=y - .02, z=z, larg=larg)
def _gente_rua(q, c, alvo, vira=0, alto=.30, celu=True, seeds=0, menos=()):
    """a turma na rua, de celular para cima"""
    G_ = []; L_ = [('moca16', -.80, .55, {}, alto), ('vizinho16', .02, .80, {}, alto + .02), ('tia16', .84, .50, {}, alto - .05), ('rapaz16', 1.62, -.10, {}, alto + .03), ('moca16', -1.62, -.05, dict(cor='#7a4fc0', cab='#5a3a22', ponta='#a5713a', jeans='#3a3f52', pe='clara', listra='#d9c8ff'), alto), ('rapaz16', -.40, -.40, dict(cor='#d9a02e', cab='#3a2a20', ponta='#6a4a34', pe='morena', jeans='#4a5a70'), alto + .04)]
    for k, (n, x, z, cr, al) in enumerate(L_):
        if k in menos: continue
        sg = 1 if vira == 0 else -1; a = quem(q, n, (x * sg, z * sg if vira == 0 else -z + .9), vira + 4 * (-1) ** k, 'escuta', 'neutro' if 'moca' not in n and 'tia' not in n else 'ela', None, 3 + k + seeds, [(0, MARAV if k % 2 == 0 else ESPANTO)], [filma(y=al, z=.20)] if celu else [], olha=alvo, copia=k, maxy=60, **cr); celu and segura(a, CS.celular(), al, .215, -16); G_.append(a)
    return G_
from fs_graf import *
from fs_graf import _esq, _dir, _larg, _tela, _img
RUA = lambda: lugar('rua_natal')
def t_noite(q):
    """gente de costas, celular para cima, e a luz enorme no ceu"""
    c = cl((0, (.10, .62, 4.4), (.15, 3.05, -4), 46), (q.dur * .5, (.05, .70, 4.7), (.12, 2.75, -4), 46), (q.dur + .1, (0, .86, 5.1), (.10, 2.40, -4), 46)); al = np.array([-.6, 6., -9.]); g = []
    for k, (n, x, z, cr) in enumerate((('moca16', -.95, 1.15, {}), ('vizinho16', .12, .95, {}), ('tia16', 1.05, 1.20, {}), ('rapaz16', 1.95, .45, {}), ('moca16', -1.95, .55, dict(cor='#7a4fc0', cab='#5a3a22', ponta='#a5713a', jeans='#3a3f52', pe='clara', listra='#d9c8ff')))): ap = n == 'vizinho16'; sg = 1 if k % 2 else -1; a = quem(q, n, (x, z), 180 + 6 * sg, 'escuta', 'ela' if n in ('moca16', 'tia16') else 'neutro', None, 3 + k, acoes=[P.aponta(1.0, 99, 'right', (-1.2, 6., -9.), .36)] if ap else [filma(y=.40, z=.10, x=-.20 * sg)], olha=al, copia=k, maxy=60, **cr); ap or segura(a, CS.celular(), .40, .115, 0, -.20 * sg); g.append(a)
    return ToonCeu(Plano(RUA(), g, c, q.dur, **NOITE_R), LuzNoCeu(lambda t: (-13 + 1.5 * t, 30.5 - .55 * t, 46, -20 - .8 * t, 1.35 * suav((t + .5) / .8))))
def t_filmando(q):
    c = cl((0, (-1.3, .62, 3.5), (-.1, 1.02, 0), 36), (q.dur + .1, (.9, .66, 3.2), (.1, 1.03, 0), 36)); g = []
    for k, (n, x, z, al, cr) in enumerate((('moca16', -.82, .45, .08, {}), ('vizinho16', .02, .62, .06, {}), ('tia16', .86, .42, .05, {}), ('rapaz16', 1.66, -.20, .10, {}), ('moca16', -1.66, -.15, .10, dict(cor='#7a4fc0', cab='#5a3a22', ponta='#a5713a', jeans='#3a3f52', pe='clara', listra='#d9c8ff')))): a = quem(q, n, (x, z), 5 * (-1) ** k, 'escuta', 'ela' if n in ('moca16', 'tia16') else 'neutro', None, 4 + k, [(0, MARAV if k % 2 == 0 else ESPANTO)], [filma(y=al, z=.255)], olha=np.array([-.4, 5.4, 6.5]), copia=k, maxy=60, **cr); segura(a, CS.celular(), al, .275, -30); g.append(a)
    return Toon(Plano(RUA(), g, c, q.dur, **NOITE_R))
def t_moca(q):
    ta = q.t(1, 'aquilo'); c = cl((0, (.28, 1.02, 2.05), (.02, 1.02, 0), 27), (q.dur + .1, (.10, 1.02, 1.72), (.02, 1.03, 0), 27)); a = quem(q, 'moca16', (0, 0), 6, 'fala', 'ela', c, 3, [(0, ESPANTO), (ta - .5, SUSTO)], [filma(y=-.10, z=.25)], voz='moca', olha=np.array([.5, 4.2, 5.])); segura(a, CS.celular(), -.10, .27, -40); b = quem(q, 'rapaz16', (.92, -.75), -10, 'escuta', 'neutro', None, 6, [(0, ESPANTO)], olha=np.array([.5, 5., 6.]), maxy=60); return Toon(Plano(RUA(), [a, b], c, q.dur, **NOITE_R))
def t_vizinho(q):
    to = q.t(2, 'ovni'); te = q.t(2, 'eu'); c = cl((0, (-.30, .98, 2.35), (0, 1.0, 0), 28), (q.dur + .1, (-.10, 1.0, 2.05), (0, 1.0, 0), 28)); a = quem(q, 'vizinho16', (0, 0), 0, 'fala', 'animado', c, 5, [(0, SUSTO), (te - .1, CONTENTE), (te + .9, RI)], [P.aponta(-.3, te - .05, 'right', (-1.4, 4.6, 4.), .34), P.festa(te + .15, 99, .8)], voz='vizinho', olha=lambda t: np.array([-1., 4.2, 4.5]) if t < te - .1 else np.asarray(c(t)[0]), pula=((te + .35, .10), (te + 1.0, .09))); b = quem(q, 'moca16', (-.95, -.70), 12, 'escuta', 'ela', None, 6, [(0, ESPANTO)], olha=np.array([.5, 5., 6.]), maxy=60); return Toon(Plano(RUA(), [a, b], c, q.dur, **NOITE_R))
def t_tia(q):
    tp = q.t(3, 'papai'); c = cl((0, (.26, 1.0, 2.05), (.02, 1.01, 0), 27), (q.dur + .1, (.08, 1.0, 1.74), (.01, 1.02, 0), 27)); a = quem(q, 'tia16', (0, 0), 4, 'fala', 'ela', c, 4, [(0, MARAV), (tp, RI)], [P.reza(-.4, 99, y=-.02, z=.20)], voz='tia', olha=lambda t: np.array([.4, 4., 4.8]) if t < tp else np.asarray(c(t)[0])); return Toon(Plano(RUA(), [a], c, q.dur, **NOITE_R))
# desenhos que cruzam o ceu
def _cometa(c):
    g = C.LinearGradient(70, 0, 760, 0); g.add_color_stop_rgba(0, .75, .93, 1, .95); g.add_color_stop_rgba(1, .4, .7, 1, 0); c.set_source(g); c.move_to(120, 118); c.curve_to(360, 60, 560, 80, 780, 30); c.line_to(780, 330); c.curve_to(560, 270, 360, 270, 120, 224); c.close_path(); c.fill(); c.arc(125, 171, 62, 0, 6.2832); c.set_source_rgba(*cor('#eaf7ff')); c.fill_preserve(); c.set_source_rgba(*cor('#1b2350')); c.set_line_width(7); c.stroke()
    for x in (100, 142): c.save(); c.translate(x, 162); c.scale(8, 12); c.arc(0, 0, 1, 0, 6.2832); c.restore(); c.set_source_rgba(*cor('#1b2350')); c.fill()
    c.arc(121, 184, 15, .15, 2.99); c.set_line_width(6); c.set_line_cap(C.LINE_CAP_ROUND); c.stroke()
def _disco(c):
    g = C.LinearGradient(0, 190, 0, 520); g.add_color_stop_rgba(0, .65, 1, .75, .62); g.add_color_stop_rgba(1, .65, 1, .75, 0); c.set_source(g); c.move_to(180, 180); c.line_to(320, 180); c.line_to(440, 520); c.line_to(60, 520); c.close_path(); c.fill(); L_ = lambda co: (c.set_source_rgba(*cor(co)), c.fill_preserve(), c.set_source_rgba(*cor('#1b2350')), c.set_line_width(8), c.stroke()); c.arc(250, 130, 78, 3.1416, 6.2832); c.close_path(); L_('#9be8ff'); c.save(); c.translate(250, 152); c.scale(212, 52); c.arc(0, 0, 1, 0, 6.2832); c.restore(); L_('#8b97b5')
    for x in (95, 172, 250, 328, 405): c.arc(x, 156 + 10 * (1 - abs(x - 250) / 160), 14, 0, 6.2832); c.set_source_rgba(*cor('#ffe14d')); c.fill()
def _treno(c):
    co = '#ffe2a0'; c.set_source_rgba(*cor(co)); c.move_to(560, 210); c.curve_to(560, 262, 600, 268, 640, 266); c.line_to(842, 266); c.curve_to(884, 262, 890, 196, 872, 160); c.curve_to(860, 190, 838, 206, 800, 206); c.line_to(640, 206); c.curve_to(612, 206, 600, 180, 566, 172); c.close_path(); c.fill(); c.set_line_width(9); c.set_line_cap(C.LINE_CAP_ROUND); c.move_to(548, 292); c.curve_to(560, 318, 600, 308, 640, 308); c.line_to(870, 308); c.stroke(); [(c.move_to(x, 264), c.line_to(x, 306), c.stroke()) for x in (650, 740, 830)]; c.arc(716, 150, 44, 0, 6.2832); c.fill(); c.rectangle(676, 150, 84, 62); c.fill(); c.arc(716, 88, 26, 0, 6.2832); c.fill(); c.move_to(692, 78); c.line_to(746, 78); c.line_to(772, 40); c.close_path(); c.fill(); c.arc(774, 40, 8, 0, 6.2832); c.fill(); c.arc(826, 150, 46, 0, 6.2832); c.fill()
    for k, x in enumerate((60, 230, 400)): # renas
        y = 214 - 8 * k * 0; c.save(); c.translate(x + 60, y); c.scale(52, 22); c.arc(0, 0, 1, 0, 6.2832); c.restore(); c.fill(); c.set_line_width(9); [(c.move_to(x + 60 + dx, y + 8), c.line_to(x + 60 + dx + ex, y + 62), c.stroke()) for dx, ex in ((-40, -26), (-30, 10), (30, -10), (40, 26))]; c.move_to(x + 22, y - 6); c.line_to(x - 2, y - 46); c.set_line_width(16); c.stroke(); c.save(); c.translate(x - 16, y - 56); c.scale(24, 13); c.arc(0, 0, 1, 0, 6.2832); c.restore(); c.fill(); c.set_line_width(5); [(c.move_to(x - 6, y - 64), c.line_to(x + dx, y - 104), c.stroke()) for dx in (-14, 6, 20)]
    c.set_line_width(4); c.move_to(60, 206); c.line_to(566, 200); c.stroke(); c.arc(22, 156, 9, 0, 6.2832); c.set_source_rgba(*cor('#ff3b3b')); c.fill()
class Voa:
    """sprite que cruza a tela de a para b, balancando"""
    def __init__(s, sp, a, b, t0, t1, esc=1., giro=0., onda=10., vira=False): s.p = (sp[:, ::-1] if vira else sp, a, b, t0, t1, esc, giro, onda)
    def __call__(s, im, t):
        sp, a, b, t0, t1, e, g, o = s.p
        if not t0 <= t <= t1: return im
        u = (t - t0) / (t1 - t0); return cola(np.ascontiguousarray(im), sp, a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + o * math.sin(t * 5), e, g + 2.5 * math.sin(t * 3.3))
def t_internet(q):
    """o ceu com a luz e os palpites da internet passando"""
    th, to, tp = q.t(4, 'cometa'), q.t(4, 'ovni'), q.t(4, 'papai'); c = cl((0, (0, .8, 6), (0, 3.7, -4), 46), (q.dur + .1, (0, .8, 6), (0, 3.8, -4), 45)); b = ToonCeu(Plano(lugar('terreiro'), [], c, q.dur, **NOITE_R), LuzNoCeu(lambda t: (-9 + .8 * t, 29, 42, -22, 1.3)))
    ov = J(Pop(balao('Alguém mais tá vendo isso?!', tam=54), 560, 720, .18, th - .12, -2), Pop(balao('Olha o céu AGORA!', '#d6e8ff', tam=54, lado=1), 1390, 850, .85, th - .02, 2), Voa(desenha(800, 360, _cometa), (2300, 300), (-200, 560), th - .25, th + 1.9, 1.05, -8), Pop(balao('É o cometa Halley!', tam=54), 520, 800, th + .05, to + .9, -2), Voa(desenha(500, 540, _disco), (-260, 430), (2160, 300), to - .25, to + 2.0, .95, 4, 26), Pop(balao('ÓVNI! ÓVNI! ÓVNI!', '#d6ffe0', tam=54, lado=1), 1420, 700, to + .05, tp + 1.0, 2), Voa(desenha(960, 360, _treno), (2350, 200), (-350, 330), tp - .3, tp + 2.6, .92, 3, 14), Pop(balao('Papai Noel passou mais cedo!', '#ffe0e0', tam=54), 700, 860, tp + .08, q.dur, -1.5)); return b, ov
def t_um_segundo(q):
    tu = q.t(6, 'um', 1); t2 = q.t(6, 'um', 2); tf = q.t(6, 'fica'); c = cl((0, (.42, 1.02, 3.1), (.46, 1.03, 0), 29), (q.dur + .1, (.40, 1.04, 2.7), (.44, 1.05, 0), 29)); a = eu(q, (-.10, 0), 10, c, 'firme', 21, [(0, SERIO), (tu, ESPANTO), (t2, SERIO), (tf - .05, PISCA), (tf + .5, IRONIA)], [P.dedo(tu - .12, tf - .15, 'right', 'apontar', bate=[tu, t2]), P.aponta_cam(tf, tf + 1.3)]); pl = Plano(None, [a], c, q.dur, **INTERNO); return Sobre(Fundo((16, 10, 40), (60, 24, 70)), pl), J(Crono(1330, 440, lambda t: min(1., max(0., (t - tu + .1)) * .62), .12, 99, 250, 2, rot='SEGUNDO', borda=AM))
def t_ombros(q, base, ta, jeito='neutro', x=-.62, seed=31, expr=None, blocos=None, vira=14, ini=-1):
    """apresentador na frente de uma cena, dando de ombros em ta"""
    c = cl((0, (.0, 1.02, 3.5), (.0, 1.0, 0), 30), (q.dur + .1, (.0, 1.03, 3.2), (.0, 1.01, 0), 30)); a = eu(q, (x, 0), vira, c, jeito, seed, expr or [(0, SOR), (ta - .05, dict(BRW_Surprised=.6, MTH_Sorriso=.5)), (ta + .8, IRONIA)], [P.ombros(ta, ta + 1.5)], blocos=blocos); return Sobre(base, Plano(None, [a], c, q.dur, **INTERNO), ini=ini, entra=.25 if ini >= 0 else 0)
def _splash(t0, x=3.3, z=.2, n=46, seed=3):
    r = np.random.RandomState(seed); mt = [m.material(-1, (*m.lin(k), 1), sombra=(.8, .9, .97), cont=.0012, contcor=(.25, .45, .65)) for k in ('#ffffff', '#bfe8fa')]; v = np.stack([r.uniform(-1.5, 1.5, n), r.uniform(2.2, 5.2, n), r.uniform(-1.4, 1.4, n)], 1); e = r.uniform(.05, .17, n); g = K_.esfera((0, 0, 0), 1., 10)
    def f(t):
        s = t - t0
        if s <= 0 or s > 2.4: return []
        o = []
        for i in range(n):
            y = -1. + v[i, 1] * s - 4.9 * s * s * .9
            if y < -1.05: continue
            o.append(P.lote((g[0] * e[i] + np.array([x + v[i, 0] * s, y, z + v[i, 2] * s]), g[1], g[2], g[3]), mt[i % 2]))
        return [m.junta(o)] if o else []
    return f
import costura as K_
_AV = {}
def _aviao():
    if 'a' not in _AV: _AV['a'] = CS.aviao()
    return _AV['a']
def _empurra(a, b, y=-.02, z=.33, larg=.13):
    """as duas maos espalmadas empurrando para a frente"""
    def f(B, c, tt, ded):
        w = P.curva_w(tt, a, b, .25, .25); g, Pp = B.esq.fk(c.q, c.raiz); r = g[:, 3]; n = len(c)
        for sd, sg in (('left', 1), ('right', -1)): al = Pp[:, 3] + P.qrot(r, np.stack([np.full(n, sg * larg), y + .012 * np.sin(tt * 7 + sg), np.full(n, z)], 1)); c = P.mao(B, c, sd, al, w * .97, orient=D.orienta((0, 1., .15), (0, 0, 1.), sd, r)); ded = Cp.mistura(ded, sd, 'aberto', w)
        return c, ded
    return f
def t_aviao1(q):
    """aviao chega em Lisboa e os passageiros empurram ele no mar"""
    tl = q.t(11, 'lisboa'); to = q.t(11, 'obrigado'); ta = q.t(11, 'agora'); tm = q.t(11, 'mar'); tq = q.t(11, 'quanto'); tm = tm - .30; X = lambda t: float(rampa(t, (0, -4.6), (tl + .1, -.75), (ta + .05, -.75), (tm - .25, 1.10), (tm + .15, 2.2), (tm + .75, 3.6))); Yv = lambda t: float(rampa(t, (0, 0), (tm - .10, 0), (tm + .75, -2.9))); RZ = lambda t: float(rampa(t, (0, 0), (tm - .2, 0), (tm + .5, -52), (tm + .8, -66))); sp = _splash(tm + .40, 3.5, .1)
    ex = lambda t, at: ([CS.mexe(_aviao(), (X(t), .69 + Yv(t), -.35), rz=RZ(t))] if t < tm + .9 else []) + sp(t); c = cl((0, (-.4, 1.35, 5.9), (-.4, .92, 0), 33), (tl + .3, (-.1, 1.3, 5.9), (0, .92, 0), 33), (max(ta, tl + .5), (.1, 1.3, 5.9), (.1, .90, 0), 33), (tm + .2, (.9, 1.35, 6.1), (.9, .72, 0), 33), (q.dur + .1, (.9, 1.35, 6.2), (.9, .72, 0), 33)); g = []; EM = lambda t: X(t) - 1.72
    for k, (n, dx, z, cr) in enumerate((('moca16', -.20, .02, {}), ('vizinho16', .02, .52, {}), ('rapaz16', -.62, .34, {}))):
        a = quem(q, n, (0, z), 88, [('rb:m_walk_neutral_01', .2, .2 + q.dur + .5)], 'neutro', None, 4 + k, [(0, SOR), (ta, dict(BRW_Angry=.8, MTH_Sorriso=-.3)), (tm + .3, SUSTO)], [_empurra(-.5, tm - .05)], olha=lambda t: np.array([4., .9, 0]), no_lugar=1., copia=k, **cr); nq = a.K.shape[0]; xs = np.array([X(min(i / FPS, tm - .15)) - 1.72 + dx - max(0., ta - .1 - i / FPS) * 1.7 for i in range(nq)]); a.K[:, :, 3] += (xs - a.c.raiz[:nq, 0])[:, None].astype(np.float32); vis = xs > -6.5; a.K[:, :, 7] += np.where(vis, 0, -50.)[:, None].astype(np.float32); g.append(a)
    h = eu(q, (1.55, 1.75), -14, c, 'animado', 41, [(0, SOR), (to, RI), (ta, SOR), (tm + .3, ESPANTO)], [P.acena(to - .1, to + 1.2, 'left'), P.aponta(ta, tm + .3, 'right', (.2, .6, -.3), .33)]); g.append(h); pl = Plano(lugar('pista'), g, c, q.dur, extras=ex, sombra=((.4, .8, .2), 5.2)); return Toon(pl), J(ET('BEM-VINDO A LISBOA!', 960, 120, tl - .05, ta - .1, NE_, '#0f1738', 62, '#0f1738', giro=-1.5), G.Tremor(tm + .40) if tm + .4 < q.dur else None)
def t_preco(q):
    """quanto ia custar a passagem?"""
    c = cl((0, (.35, 1.0, 3.1), (.42, 1.02, 0), 29), (q.dur + .1, (.35, 1.0, 2.8), (.42, 1.02, 0), 29)); a = eu(q, (-.15, 0), 12, c, 'animado', 42, [(0, ESPANTO), (.7, dict(BRW_Sorrow=.7, MTH_Sorriso=.2))], [P.ombros(.35, 9)]); return Toon(Plano(lugar('pista'), [a], c, q.dur)), J(Pop(desenha(820, 420, _bilhete), 1370, 470, .10, 99, 5), G.Contador(1390, 520, .25, 1.0, 1900, 990000, tam=120, co='#ffffff') if False else None)
def _bilhete(c):
    redondo(c, 20, 20, 780, 370, 26); c.set_source_rgba(*cor('#fffdf4')); c.fill(); c.rectangle(20, 20, 780, 92); c.save(); redondo(c, 20, 20, 780, 370, 26); c.clip(); c.rectangle(20, 20, 780, 92); c.set_source_rgba(*cor('#2f6fe0')); c.fill(); c.restore(); _esq(c, 'INFINITO AIR', 50, 66, 42, '#ffffff'); _dir(c, 'SÓ IDA', 770, 66, 34, '#ffe27a'); _esq(c, 'SÃO PAULO  >  LISBOA', 50, 160, 44, '#1b2350'); _esq(c, '1 passageiro + 1 avião inteiro', 50, 214, 32, '#5a6688'); _esq(c, 'R$ 999.999.999', 50, 312, 84, '#e0303a'); c.set_source_rgba(*cor('#c9d0e2')); c.set_line_width(3); c.set_dash([10, 9]); c.move_to(50, 250); c.line_to(770, 250); c.stroke()
def t_hashi(q):
    """pegar mosca com pauzinho: a mosca e um foguetinho"""
    tk = q.t(14, 'karate'); tm = q.t(14, 'mosca'); tp = q.t(14, 'pauzinho'); c = cl((0, (.10, 1.02, 3.0), (.06, 1.06, 0), 30), (tm, (.02, 1.02, 2.5), (.04, 1.07, 0), 29), (q.dur + .1, (0, 1.02, 2.2), (.03, 1.07, 0), 29)); tf = tp + .10; mn = CS.mini_nave()
    B = {}
    def voo(t):
        a = 5.2 * t; r = .62 - .18 * sv(tm - .8, tf, t); p_ = np.array([.05 + r * math.sin(a), 1.16 + .20 * math.sin(a * 1.7 + 1), .18 + .30 * math.cos(a)]); return p_
    def dedo_p(t):
        if 'a' not in B: return np.array([-.27, 1.02, .20])
        h_ = B['a']; f = int(round(t * FPS)); return h_.no_mundo(h_.B.M.humano['rightHand'], f)
    def ponta(t): return dedo_p(t) + np.array([-.13, .27, .12])
    def alvo(t): u = sv(tf - .22, tf, t); return voo(t) * (1 - u) + ponta(t) * u
    a = eu(q, (0, 0), 0, c, 'calmo', 43, [(0, SOR), (tk, SERIO), (tm - .4, dict(BRW_Angry=.5, EYE_Close=.25)), (tf, ESPANTO), (tf + .5, CONTENTE)], [P.dedo(tk - .5, 99, 'right', 'pinca')], olha=lambda t: alvo(t) if t > tk - .3 else np.asarray(c(t)[0])); B['a'] = a; pau = [P.lote(K_.tubo([(0, 0, 0), (0, 0, .40)], lambda u: .0085 - .0045 * u, 8, 6), m.material(-1, (*m.lin('#c9853f'), 1), sombra=(.62, .5, .5), cont=.0014, contcor=(.2, .1, .06))) for _ in range(2)]
    def aponta_z(l, o, d, ro=0): d = d / np.linalg.norm(d); x = np.cross([0, 1., 0], d); x /= np.linalg.norm(x); y = np.cross(d, x); M_ = np.stack([x, y, d], 1); return dict(l, p=(l['p'] @ M_.T + o).astype(np.float32), n=(l['n'] @ M_.T).astype(np.float32), mats=[type(z).from_buffer_copy(z) for z in l['mats']])
    def ex(t, at):
        o = []; p_ = alvo(t); v = voo(t + .02) - voo(t - .02) if t < tf - .1 else np.array([.2, .5, .1]); an = math.degrees(math.atan2(-v[0], max(.05, abs(v[1]) + .25))); o.append(CS.mexe(mn, p_ - np.array([0, .11, 0]), ry=30 * t * 6 % 360 if t < tf - .1 else 20, rz=an * .8 if t < tf - .1 else -12 + 5 * math.sin(t * 22) * math.exp(-(t - tf) * 2), esc=.22))
        if t > tk - .25: h_ = dedo_p(t) + np.array([.02, .045, .03]); d = ponta(t) - h_; op = .055 * (1 - sv(tf - .16, tf, t)) * (1 + .35 * math.sin(t * 13)) + .016; lado = np.cross(d, [0, 0, 1.]); lado /= np.linalg.norm(lado); o += [aponta_z(pau[0], h_ - d * .22, d + lado * op), aponta_z(pau[1], h_ - d * .22, d - lado * op)]
        return o
    return Toon(Plano(lugar('estudio'), [a], c, q.dur, extras=ex, **INTERNO)), J(G.Clarao(tf, forca=.35), Cm.Foco(tm - .5, tf + .3, .52, .42, .40, .46), ET('PEGOU!', 1480, 260, tf + .02, 99, AM, '#1b2350', 80, giro=6))
def t_engenheiro(q):
    """reuniao vazada: engenheiro falando no fone; a fala e real, traduzida"""
    tu = q.t(22, 'um'); c = cl((0, (.22, 1.04, 2.5), (.10, 1.02, 0), 28), (q.dur + .1, (.06, 1.04, 2.1), (.06, 1.03, 0), 28)); a = quem(q, 'engenheiro16', (0, 0), 8, 'fala', 'nervoso', c, 5, [(0, DUVIDA), (tu, dict(BRW_Sorrow=.8, EYE_Surprised=.35)), (q.t(22, 'jogar'), SUSTO)], voz='engenheiro'); pl = Plano(None, [a], c, q.dur, luz=dict(dire=(-.7, .5, .6), cor=(.62, .80, 1.10), ceu=(.55, .66, .95), chao=(.36, .36, .52)), tinta=(.96, 1., 1.06)); F_ = fala(); b = F_.bl[22]; import soundfile as sf; x, sr = sf.read(SD + '/audio/voz.wav', start=int(q.a * 48000) if False else 0, frames=1); 
    env = _onda(q.a, q.dur)
    def onda(c_, t):
        n = 60; 
        for k in range(n): v = env(t - (n / 2 - k) * .035); h = 8 + 150 * v; x_ = 180 + k * 26.6; c_.rectangle(x_, 905 - 120 - h / 2, 14, h); c_.set_source_rgba(*cor('#35c4ff' if k <= n / 2 else '#3d4f86', .95 if k <= n / 2 else .7)); c_.fill()
    return Sobre(Fundo((6, 10, 24), (14, 30, 62)), pl), J(selo('FALA REAL, TRADUZIDA · CENA DRAMATIZADA', 'dra'), faixa('ÁUDIO VAZADO', 'engenheiro da SpaceX, em reunião sobre o voo 5', .1, 99, co=NE_))
@functools.lru_cache(2)
def _env():
    import soundfile as sf; x, sr = sf.read(SD + '/audio/voz.wav', dtype='float32'); x = np.abs(x if x.ndim == 1 else x.mean(1)); n = sr // 100; e = x[:len(x) // n * n].reshape(-1, n).max(1); return np.convolve(e, np.ones(3) / 3, 'same') / max(e.max(), 1e-6)
def _onda(a, dur): e = _env(); return lambda t: float(np.interp((a + t) * 100, np.arange(len(e)), e)) if 0 <= t <= dur else 0.
def t_banana(q):
    tb = q.t(24, 'banana'); tp = min(q.t(24, 'pelucia'), q.dur - .15); bn = CS.banana(); c = cl((0, (.9, 1.0, 3.9), (.1, 1.25, -.6), 36), (tb - .1, (.35, 1.05, 3.2), (0, 1.22, 0), 33), (tp, (.10, 1.10, 2.0), (0, 1.20, 0), 30), (q.dur + .1, (0, 1.12, 1.7), (0, 1.20, 0), 29))
    def ex(t, at):
        u = t - tb; y = 1.12 + .05 * math.sin(t * 1.9) - 2.3 * (1 - sv(tb - .75, tb + .05, t)); return [CS.mexe(bn, (.04 * math.sin(t * 1.3), y, .10), ry=16 * math.sin(t * .9), rz=10 * math.sin(t * 1.15 + .4), esc=1.35)]
    return Toon(Plano(lugar('compartimento'), [], c, q.dur, extras=ex, **INTERNO)), J(ET('CARGA ÚTIL: 1 BANANA', 960, 130, tb - .02, 99, AM, '#1b2350', 60, giro=-1.5), ET('DE PELÚCIA', 1500, 250, tp - .02, 99, '#ffffff', '#1b2350', 56, giro=4))
def t_toalha(q, base):
    """piscada para quem leu o livro, com a toalha no ombro"""
    te = q.t(28, 'entendeu'); c = cl((0, (.30, 1.02, 2.7), (.36, 1.02, 0), 29), (q.dur + .1, (.30, 1.03, 2.45), (.34, 1.03, 0), 29)); a = eu(q, (-.10, 0), 10, c, 'calmo', 44, [(0, SOR), (te - .15, PISCA), (te + .45, IRONIA)], [P.dedo(te - .35, 99, 'left', 'joinha')]); no = a.B.M.humano['upperChest']; n = 14; u = np.linspace(-1, 1, 5); v = np.linspace(0, 1, n); PP = np.array([[[-.150 + .058 * uu, .118 + .028 * math.sin(math.pi * min(1, vv * 1.0)) - .34 * max(0, vv - .55) ** 1.0 * 1.4 - .30 * max(0, .40 - vv) * 1.2, -.150 + .345 * vv + .012 * math.sin(uu * 5)] for uu in u] for vv in v]); mt = lambda co: m.material(-1, (*m.lin(co), 1), sombra=(.62, .66, .80), dupla=1, cont=.0018, contcor=(.05, .20, .28)); [a.prende(P.lote(K_.grade(PP[i:j + 1]), mt(co)), no, (0, 0, 0)) for i, j, co in ((0, 2, '#18b3c7'), (2, 3, '#ffffff'), (3, 5, '#18b3c7'), (5, 6, '#ffffff'), (6, 8, '#18b3c7'), (8, 9, '#ffffff'), (9, 11, '#18b3c7'), (11, 12, '#ffffff'), (12, 13, '#18b3c7'))]; return Sobre(base, Plano(None, [a], c, q.dur, **INTERNO)), None
def t_restaurante(q):
    """libera a mesa, que tem gente esperando: o Super Heavy na cadeira e a nave na porta"""
    tl = q.t(47, 'libera'); tg = q.t(47, 'gente'); c = cl((0, (-.35, 1.25, 4.5), (.35, .92, -1), 33), (tl, (.10, 1.22, 4.0), (.75, .92, -1), 33), (q.dur + .1, (.55, 1.22, 3.9), (1.15, .92, -1), 33)); sh, nv = CS.mini_sh(), CS.mini_nave()
    def ex(t, at): b = .012 * math.sin(t * 9) * (t < tl); s_ = float(rampa(t, (0, 0), (tl + .5, 0), (tl + 2.2, -1.9))); pu = abs(math.sin(t * 7)) * .05 * (t > tl + .6); return [CS.mexe(sh, (.35 + s_, .43 + pu + b, -1.15), rz=5 * math.sin(t * 7) * (t > tl + .6), esc=.86), CS.mexe(nv, (2.62 - .55 * sv(tl + 1.3, tl + 2.4, t), .02 + .03 * abs(math.sin(t * 5)), -1.35), ry=-28, rz=3.5 * math.sin(t * 5), esc=1.12)]
    h = eu(q, (1.22, -.35), -34, None, 'animado', 45, [(0, SOR), (tl - .05, dict(BRW_Angry=.4, MTH_Sorriso=.5)), (tg, IRONIA)], [P.aponta(tl - .05, tl + 1.2, 'right', (-3., .8, -1.0), .33)], olha=lambda t: np.array([.35, 1.0, -1.1]) if t < tg - .1 else np.asarray(c(t)[0]))
    f = [quem(q, n, (3.35 + .62 * k, -1.15 + .34 * k), -40, 'escuta', 'neutro' if n == 'vizinho16' else 'ela', None, 5 + k, [(0, dict(BRW_Angry=.4, MTH_Sorriso=-.2))], [P.cruza(-.5, 99)], olha=np.array([.35, 1., -1.])) for k, n in enumerate(('vizinho16', 'tia16'))]; return Toon(Plano(lugar('restaurante'), [h] + f, c, q.dur, extras=ex, **INTERNO)), J(ET('MESA 1: OCUPADA', 560, 130, .1, tl + .5, VM, '#ffffff', 50, '#ffffff', -2), ET('PRÓXIMO!', 560, 130, tl + .75, 99, VD, '#ffffff', 60, '#ffffff', -2))
def t_importa(q):
    """por que isso importa? apresentador perto, com o aviao atras"""
    ti = q.t(60, 'importa'); tp = q.t(60, 'porque'); ex = lambda t, at: [CS.mexe(_aviao(), (-.3, .69, -1.5))]; c = cl((0, (.10, 1.02, 3.2), (.05, 1.02, 0), 29), (q.dur + .1, (.0, 1.03, 2.75), (.03, 1.03, 0), 29)); a = eu(q, (.0, .1), 0, c, 'animado', 49, [(0, SOR), (ti - .2, dict(BRW_Surprised=.6, MTH_Sorriso=.8)), (tp, SOR)], [P.ombros(ti - .3, ti + .5)]); return Toon(Plano(lugar('pista'), [a], c, q.dur, extras=ex)), None
def t_aviao2(q):
    """aviao de uma viagem so x aviao que abastece e sai de novo"""
    tu = q.t(60, 'viagem'); tv = q.t(60, 'volta'); tc = q.t(60, 'combustivel'); X = lambda t: float(rampa(t, (0, -.3), (tc + .5, -.3), (q.dur + .7, 5.2))); Yv = lambda t: float(rampa(t, (0, 0), (tc + .95, 0), (q.dur + .7, 2.2))); RZ = lambda t: float(rampa(t, (0, 0), (tc + .8, 0), (tc + 1.4, 13)))
    ex = lambda t, at: [CS.mexe(_aviao(), (X(t), .69 + Yv(t), -.45), rz=RZ(t))]; c = cl((0, (-.6, 1.2, 4.9), (-.3, .95, 0), 33), (tv, (-.2, 1.25, 5.5), (-.1, .95, 0), 33), (q.dur + .1, (.4, 1.25, 5.9), (.5, 1.05, 0), 34)); h = eu(q, (1.35, 1.3), -12, c, 'animado', 46, [(0, SOR), (tv, CONTENTE), (tc, IRONIA)], [P.dedo(tc - .1, tc + 1.0, 'right', 'joinha'), P.acena(tc + 1.2, 99, 'left')]); g = [h] + [quem(q, n, (-1.9 - .7 * k, .85 - .1 * k), 40, 'escuta', 'ela' if n != 'vizinho16' else 'neutro', None, 5 + k, [(0, CONTENTE)], [P.acena(tc + .9, 99, 'right', k)], olha=lambda t: np.array([X(t), 1.2 + Yv(t), -.4])) for k, n in enumerate(('moca16', 'vizinho16'))]; return Toon(Plano(lugar('pista'), g, c, q.dur, extras=ex, sombra=((.4, .8, .2), 5.2))), J(ET('1 VIAGEM SÓ = CARO', 960, 130, tu - .05, tv - .1, VM, '#ffffff', 60, '#ffffff', 1), ET('SÓ ABASTECE E REVISA', 960, 130, tc - .05, 99, VD, '#ffffff', 60, '#ffffff', -1))
def t_ceu_de_novo(q):
    tf = q.t(64, 'filma'); tv = q.t(64, 'vai'); c = cl((0, (.10, .66, 4.6), (.10, 2.7, -4), 46), (q.dur + .1, (.05, .74, 4.2), (.10, 2.85, -4), 45)); g = []; al = np.array([.4, 6., -9.])
    for k, (n, x, z, cr) in enumerate((('apresentador', -.05, 1.25, {}), ('moca16', -.98, .95, {}), ('tia16', .92, 1.0, {}), ('vizinho16', 1.80, .55, {}))): sg = 1 if k % 2 else -1; a = quem(q, n, (x, z), 180 + 5 * sg, 'escuta', 'ela' if n in ('moca16', 'tia16') else 'neutro', None, 3 + k, acoes=[filma(tf - .3 if k == 0 else -1, y=.40, z=.10, x=-.20 * sg)], olha=al, copia=k, maxy=60, **cr); segura(a, CS.celular(), .40, .115, 0, -.20 * sg) if k else P.no_peito(a, CS.celular(), (-.20 * sg, .40, .115), 0, (tf - .05, 99)); g.append(a)
    return ToonCeu(Plano(RUA(), g, c, q.dur, **NOITE_R), LuzNoCeu(lambda t: (-14 + 1.9 * t, 29 + .15 * t, 46, -20 - .7 * t, 1.35)))
def t_estudio(q):
    tv = q.t(65, 'voce'); tc = q.t(65, 'cidade'); tj = q.t(65, 'jurou'); c = cl((0, (.10, .98, 3.0), (0, 1.02, .1), 28), (tc, (.05, 1.0, 2.7), (0, 1.0, .1), 28), (q.dur + .1, (0, 1.02, 2.4), (0, 1.0, .1), 28)); a = eu(q, (0, .15), 0, c, 'animado', 47, [(0, SOR), (tv - .1, ESPANTO), (tc, SOR), (tj - .1, IRONIA)], [P.aponta_cam(tv - .1, tv + .9), P.ombros(tj - .1, 99)]); return Toon(Plano(lugar('estudio'), [a], c, q.dur, **INTERNO)), J(ET('VOCÊ VIU A LUZ?', 960, 850, tv - .02, tc - .08, AM, '#1b2350', 66, giro=-2), ET('DE QUAL CIDADE?', 960, 850, tc - .02, tj - .5, NE_, '#0f1738', 66, giro=2), ET('QUEM JUROU QUE ERA ÓVNI?', 960, 850, tj - .3, 99, AM, '#1b2350', 62, giro=-2))
def t_fim(q):
    """inscreve e tchau com a turma; depois a camera sobe para o ceu (lugar dos videos finais)"""
    ti = q.t(66, 'inscreve'); ta = q.t(66, 'ate'); te = q.f(66) + .5; c = cl((0, (0, 1.0, 3.6), (0, 1.0, 0), 30), (te, (0, 1.02, 4.0), (0, 1.06, 0), 31), (te + 1.6, (0, .95, 5.2), (0, 2.45, -2), 42), (q.dur + .1, (0, .92, 5.4), (0, 2.55, -2), 42)); g = [eu(q, (0, .35), 0, c, 'animado', 48, [(0, CONTENTE), (ti, RI), (ta, CONTENTE), (ta + 2, RI)], [P.dedo(ti - .1, ti + 1.4, 'right', 'joinha'), P.acena(ta - .1, 99)])]
    for k, (n, x, z, v) in enumerate((('moca16', -.92, .0, 8), ('tia16', .92, .0, -8), ('vizinho16', 1.75, -.25, -12), ('engenheiro16', -1.75, -.25, 12))): g.append(quem(q, n, (x, z), v, 'escuta', 'ela' if n in ('moca16', 'tia16') else 'animado', c, 5 + k, [(0, CONTENTE), (ta + .6, RI)], [P.acena(ta + .15 * k, 99, 'left' if k % 2 else 'right', k * .7)]))
    return ToonCeu(Plano(RUA(), g, c, q.dur, **NOITE_R), LuzNoCeu(lambda t: (-26 + 1.4 * t, 27, 30, -20, .75 * suav((t - te) / 1.5)))), J(G.Botao(960, 860, ti - .05, ti + 1.05, te + .2), Escurece(.0), Preto(q.dur - .7, q.dur - .05))
