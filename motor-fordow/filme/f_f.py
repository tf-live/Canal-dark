"""Filme da usina de Fordow (2/1/2027). A maquete 3D (motor-fordow/maquete) usa o relevo do satelite e a planta publicada em 2019; o resto e estimativa e leva a etiqueta.
Imagem de satelite e sempre a verdadeira, com a data. Nenhuma foto de lider. Azul = Washington, verde = Teera, osso = Israel, cinza = ONU e terceiros, ambar = o fato."""
import gi as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})
from tt_f import T as TT
_ult = [0.]; TIPO = {}; C3 = {}   # C3: cena 3D -> (inicio, fim, marcas)
def P(fim, tipo='3d', fps=30):
    def d(f): a = _ult[0]; assert fim > a + .2, (f.__name__, a, fim); _ult[0] = fim; TIPO[f.__name__] = tipo; return plano(a, fim, fps)(f)
    return d
def PULA(t): _ult[0] = t
def TOON(n, ov=None):
    a, b = TT[n]; assert abs(_ult[0] - a) < .02, (n, _ult[0], a); f = lambda q: (toon(n)(q), ov(q) if ov else None); f.__name__ = n; TIPO[n] = 'toon'; plano(a, b)(f); _ult[0] = b
I = lambda b: t0(b) - .24
M = lambda i: acha_midia(i)
FK = lambda arq, q, a=(.5, .5, 1.05), b=(.5, .5, 1.18), br=1.: FotoK(M(arq), (0, *a), (q.dur, *b), brilho=br)
class Tom:
    def __init__(s, f, cor=(1., 1., 1.), sat=1., esc=1.): s.f, s.g = f, tom(f, cor, sat, esc)
    def __call__(s, t): return s.g(t)
    def xy(s, *a): return s.f.xy(*a)
FR = lambda arq, q, a=(.5, .5, 1.05), b=(.5, .5, 1.17), esc=.88, sat=.85: Tom(FK(arq, q, a, b), (.95, .98, 1.05), sat, esc)
BO = lambda arq, q, e=.42, s=8., z=(1.05, 1.16), c=(.5, .5): Borra(FotoK(M(arq), (0, *c, z[0]), (q.dur, *c, z[1])), s, e)
VI = lambda arq, ini, q, vel=1., rec=(.5, .5, 1.), **k: Video(M(arq), ini, q.dur, vel, rec, **k)
DT = lambda quando, onde='', t0_=.1, t1=99.: Ano(quando, t0_, t1, sub=onde)
VEU = lambda k=.35, t0_=0., t1_=99.: Escurece(k, t0_, t1_)
IRAB = Base('mapa_ira.jpg', (40, 22, 66, 42), 1., estados=0, paises=4, costa=3); ORI = Base('mapa_oriente.jpg', (24, 10, 70, 44), 1., estados=0, paises=4, costa=3)
def MAPA(base, q, k0, k1, esc=.30): return Mapa(base, (0, *k0), (q.dur, *k1), escuro=esc)
w = lambda q, b, p_, n=1: q.t(b, p_, n) - .22
NOITE = lambda: Solido((12, 14, 20), (24, 28, 38))
ESTI = lambda t0_=.3, t1=99., x=1728, y=92: LT('ESTIMATIVA', x, y, t0_, t1, tam=40, co=AMB, de=(60, 0))
_LT = LT
def LT(*a, **k):
    if k.get('sub') and 'ts' not in k: k['ts'] = .56
    return _LT(*a, **k)
class ZO:
    """aproximacao bem lenta da tela inteira (mesa e papeis juntos), para nenhum plano parecer foto parada"""
    def __init__(s, dur, z=1.05, t0=0., c=(.5, .45)): s.p = (dur, z, t0, c)
    def __call__(s, im, t):
        d, z, t0, c = s.p; u = min(1., max(0., (t - t0) / max(.1, d - t0)))
        if u <= 0: return im
        k = 1 + (z - 1) * u; return cv2.warpAffine(np.ascontiguousarray(im), np.float32([[k, 0, W * c[0] * (1 - k)], [0, k, H * c[1] * (1 - k)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
class Ate:
    def __init__(s, t1, o): s.t, s.o = t1, o
    def __call__(s, im, t): return s.o(im, t) if t < s.t else im
class Pulsa:
    """ponto aceso no mapa, com um anel que se abre devagar (sem piscar)"""
    def __init__(s, mapa, onde, t0, co=AMB, r=11): s.m, s.o, s.t, s.co, s.r = mapa, CID[onde] if isinstance(onde, str) else onde, t0, hexrgb(co), r
    def __call__(s, im, t):
        if t < s.t: return im
        x, y = s.m.ll(*s.o); im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy(); e = min(1., (t - s.t) / .25); v = ((t - s.t) * .45) % 1; o = im.copy(); cv2.circle(o, (int(x), int(y)), int(s.r + 46 * v), s.co, 4, cv2.LINE_AA); im = cv2.addWeighted(o, .75 * (1 - v), im, 1 - .75 * (1 - v), 0); cv2.circle(im, (int(x), int(y)), int((s.r + 4) * e), (14, 13, 12), -1, cv2.LINE_AA); cv2.circle(im, (int(x), int(y)), int(s.r * e), s.co, -1, cv2.LINE_AA); return im
# ---------------------------------------------------------------- a maquete
MQ = SD + '/maquete'
def marca(cena, **m):
    """guarda as marcas da cena para o motor 3D: a hora (no plano) em que cada coisa acontece"""
    a, z = _ult[0], None; C3[cena] = dict(a=a, m=m)
class Maq:
    """clipe da maquete, com as ancoras (pontos do 3D na tela) de cada quadro"""
    def __init__(s, cena, q):
        f = f'{MQ}/{cena}.mp4'
        if not os.path.exists(f): raise FileNotFoundError(cena)
        s.v = Video(f, 0., q.dur); j = json.load(open(f'{MQ}/{cena}.json')); s.an, s.fps = j['an'], j['fps']
    def __call__(s, t): return s.v(t)
    def a(s, k, t):
        u = min(max(t, 0.) * s.fps, len(s.an) - 1.001); i = int(u); u -= i; A, B = s.an[i][k], s.an[min(i + 1, len(s.an) - 1)][k]; return A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u
    def n(s, k, t): return s.an[min(int(t * s.fps), len(s.an) - 1)][k]
def _hx(c): return tuple(int(v * 255) for v in cor(c)[:3])
class Rot:
    """rotulo preso a um ponto: bolinha, risco fino e tira com o nome. onde(t) -> (x, y)"""
    def __init__(s, onde, tx_, dx, dy, t0, t1=99., sub='', tam=46, co=AMB, raio=9, ts=.56): s.p = (onde, letreiro(tx_, sub, tam, co, False, ts), dx, dy, t0, t1, _hx(co), raio)
    def __call__(s, im, t):
        on, sp, dx, dy, t0, t1, co, r = s.p
        if not t0 <= t <= t1: return im
        x, y = on(t); u = suav((t - t0) / .32); al = min(1., (t1 - t) / .2); im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy(); X, Y = x + dx * u, y + dy * u; q = lambda a, b: (int(a * 16), int(b * 16)); o = im.copy() if al < 1 else im
        for wd, k in ((8, (14, 13, 12)), (3, co)): cv2.line(o, q(x, y), q(X, Y), k, wd, cv2.LINE_AA, 4)
        for rr, k in ((r + 4, (14, 13, 12)), (r, co)): cv2.circle(o, q(x, y), int(rr * 16), k, -1, cv2.LINE_AA, 4)
        im = cv2.addWeighted(o, al, im, 1 - al, 0) if al < 1 else o
        sx = 0 if abs(dx) < 60 else (sp.shape[1] / 2 - 50) * (1 if dx > 0 else -1); return cola(im, sp, X + sx, Y, 1., 0, min(1., max(0., (t - t0 - .1) / .2)) * al)
class Cota:
    """medida entre dois pontos da maquete: linha com travessas e o valor ao lado"""
    def __init__(s, on0, on1, tx_, t0, t1=99., dx=0, dy=0, tam=60, sub='', co=AMB, d=.6): s.p = (on0, on1, letreiro(tx_, sub, tam, co), t0, t1, dx, dy, _hx(co), d)
    def __call__(s, im, t):
        a, b, sp, t0, t1, dx, dy, co, d = s.p
        if not t0 <= t <= t1: return im
        u = suav((t - t0) / d); al = min(1., (t1 - t) / .2); (x0, y0), (x1, y1) = a(t), b(t); x1, y1 = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy(); o = im.copy() if al < 1 else im; v = np.array([x1 - x0, y1 - y0]); L_ = max(1., float(np.hypot(*v))); n = np.array([-v[1], v[0]]) / L_ * 16; q = lambda a, b: (int(a * 16), int(b * 16))
        for wd, k in ((10, (14, 13, 12)), (4, co)):
            cv2.line(o, q(x0, y0), q(x1, y1), k, wd, cv2.LINE_AA, 4)
            for x, y in ((x0, y0), (x1, y1)): cv2.line(o, q(x - n[0], y - n[1]), q(x + n[0], y + n[1]), k, wd, cv2.LINE_AA, 4)
        im = cv2.addWeighted(o, al, im, 1 - al, 0) if al < 1 else o
        return cola(im, sp, (x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy, 1., 0, min(1., max(0., (t - t0 - d * .5) / .25)) * al)
# ---------------------------------------------------------------- satelite de verdade
TR = '/home/claude/work/fordow/'
def _tomsat(im, ganho=1.0, sat=.66):
    f = (im.astype(np.float32) / 255) ** 2.2; l = f @ np.array([.2126, .7152, .0722], np.float32); f = l[..., None] + (f - l[..., None]) * sat; f = f * np.array([.97, 1., 1.06], np.float32) * ganho; return (np.clip(f, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
class Sat:
    """imagem de satelite (10 m por ponto) com a camera em metros a partir do centro: chaves (t, leste, norte, meia altura)"""
    def __init__(s, arq, *k, ganho=1., sat=.66, raio=None):
        im = cv2.imread(arq if arq.startswith('/') else TR + arq)[..., ::-1]; s.n = im.shape[0]; s.k = k; mx = max(abs(q[1]) + q[3] * W / H for q in k) * 1.05; my = max(abs(q[2]) + q[3] for q in k) * 1.05; mi = min(q[3] for q in k)
        c = s.n / 2; rx, ry = int(min(c, mx / 10 + 4)), int(min(c, my / 10 + 4)); im = im[int(c - ry):int(c + ry), int(c - rx):int(c + rx)]; s.e = e = max(1., min(8., H / (2 * mi / 10) / 1.15)); im = cv2.resize(_tomsat(im, ganho, sat), None, fx=e, fy=e, interpolation=cv2.INTER_LANCZOS4); bl = cv2.GaussianBlur(im, (0, 0), e * .9); s.im = cv2.addWeighted(im, 1.55, bl, -.55, 0); s.r = (rx, ry)
    def cam(s, t):
        q = [k for k in s.k if k[0] <= t] or [s.k[0]]; a = q[-1]; b = next((k for k in s.k if k[0] > t), a); u = sv(a[0], b[0], t) if b is not a else 0; return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u)
    def xy(s, x, n, t): cx, cn, h = s.cam(t); k = H / 2 / h; return W / 2 + (x - cx) * k, H / 2 - (n - cn) * k
    def __call__(s, t):
        cx, cn, h = s.cam(t); k = H / 2 / h * 10 / s.e; X, Y = (cx / 10 + s.r[0]) * s.e, (-cn / 10 + s.r[1]) * s.e; return cv2.warpAffine(s.im, np.float32([[k, 0, W / 2 - X * k], [0, k, H / 2 - Y * k]]), (W, H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA if k < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
HX_ = 412
REDE_ = dict(salao=[(412, -35), (412, -285)], conN=[(405.6, -102), (367, -102)], conM=[(405.6, -168), (333, -168)], conS=[(405.6, -235), (367, -235)], corr=[(367, -102), (367, -235)],
  norte=[(367, -102), (345, -97), (318, -93), (292, -100), (266, -111), (240, -108), (216, -88), (196, -60), (176, -28), (152, 8), (130, 52), (112, 104)], bolN1=[(240, -108), (218, -118), (200, -130)], bolN2=[(196, -60), (212, -40), (224, -22)], oeste2=[(196, -60), (172, -66), (146, -68), (116, -62)],
  sul=[(367, -235), (340, -240), (305, -246), (270, -250), (240, -243), (214, -222), (190, -192), (160, -160), (128, -132), (96, -112)], bolS1=[(270, -250), (246, -262), (226, -272)], bolS2=[(214, -222), (196, -232), (176, -236)], leste=[(418.4, -215), (450, -220), (490, -232), (540, -247), (600, -262), (655, -272)])
class Planta:
    """a planta publicada em 2019, riscada em cima da foto de satelite; cresce do salao para as portas"""
    def __init__(s, sat, t0, d=1.6):
        s.p = (sat, t0, d); s.L = []
        for k, P_ in REDE_.items():
            P_ = np.array(P_, float); n = len(P_)
            if n > 2:
                o = []
                for i in range(n - 1):
                    p0, p1, p2, p3 = P_[max(0, i - 1)], P_[i], P_[i + 1], P_[min(n - 1, i + 2)]
                    for u in np.linspace(0, 1, 9)[:-1]: o.append(.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
                P_ = np.array(o + [P_[-1]])
            ini = 0. if k == 'salao' else .18 if k[:3] in ('con', 'cor') else .62 if k.startswith('bol') or k == 'oeste2' else .30; s.L.append((P_, ini, 13 if k == 'salao' else 6.4))
    def __call__(s, im, t):
        sat, t0, d = s.p
        if t < t0: return im
        u = (t - t0) / d; im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy(); k = H / 2 / sat.cam(t)[2]
        for passo, (wd, co) in enumerate(((5, (8, 22, 30)), (0, (70, 214, 240)))):
            for P_, ini, lg in s.L:
                v = suav((u - ini) / .36)
                if v <= 0: continue
                n = max(2, int(len(P_) * v)) if len(P_) > 2 else 2; Q_ = P_[:n].copy()
                if len(P_) == 2: Q_[1] = P_[0] + (P_[1] - P_[0]) * v
                pts = np.array([sat.xy(x, n_, t) for x, n_ in Q_]); cv2.polylines(im, [np.round(pts * 16).astype(np.int32)], False, co, int(round(lg * k + wd)), cv2.LINE_AA, 4)
        return im
class Desliza:
    """antes e depois: a segunda imagem entra da esquerda para a direita, com a linha no meio"""
    def __init__(s, a, b, t0, d=1.5): s.a, s.b, s.t, s.d = a, b, t0, d
    def __call__(s, t):
        u = sv(s.t, s.t + s.d, t)
        if u <= 0: return s.a(t)
        o = s.b(t)
        if u < 1: x = int(W * u); o = o.copy(); o[:, x:] = s.a(t)[:, x:]; o[:, max(0, x - 3):x + 3] = (255, 255, 255)
        return o
class Dupla:
    """duas fotos de satelite lado a lado, em quadros, com a data embaixo"""
    def __init__(s, fa, fb_, ta, tb, rot_a, rot_b, lado=800, y=440, marca_=None): s.p = (fa, fb_, ta, tb, rot_a, rot_b, lado, y); s.m = marca_; s.la, s.lb = letreiro(rot_a, '', 54, CIN), letreiro(rot_b, '', 54, AMB); s.bg = NOITE()
    def __call__(s, t):
        fa, fb_, ta, tb, ra, rb, L_, y = s.p; o = s.bg(t)
        for f, tt, cx, lt in ((fa, ta, 490, s.la), (fb_, tb, 1430, s.lb)):
            u = suav((t - tt) / .35)
            if u <= 0: continue
            q = f(t); m_ = (W - H) // 2; q = cv2.resize(q[:, m_:m_ + H], (L_, L_), interpolation=cv2.INTER_AREA); x0, y0 = int(cx - L_ / 2), int(y - L_ / 2 + (1 - u) * 60); b = cv2.copyMakeBorder(q, 6, 6, 6, 6, cv2.BORDER_CONSTANT, value=(226, 218, 196)); r = o[y0 - 6:y0 + L_ + 6, x0 - 6:x0 + L_ + 6]; o[y0 - 6:y0 + L_ + 6, x0 - 6:x0 + L_ + 6] = cv2.addWeighted(b, u, r, 1 - u, 0); o = cola(np.ascontiguousarray(o), lt, cx, y0 + L_ - 36, 1., 0, u)
        return o
def SO2(arq, x, y, t0_, w=620, h=460, giro=3., t1=99.): return Solta(f'{SD}/impressos/{arq}.jpg', x, y, t0_, w=w, h=h, giro=giro, t1=t1)
exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/f_f1.py', encoding='utf-8').read(), 'f_f1.py', 'exec'))
