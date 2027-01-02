"""Filme EUA vs IRA (1/1/2027). Imagem de verdade onde existe, com a data e o lugar da foto quando ela nao e do dia narrado; onde nao ha foto livre,
mapa da NASA e desenho nosso. Nenhuma foto de lider. A tela repete quem disse: azul = Washington, verde = Teera, osso = Israel, cinza = imprensa e terceiros."""
import gi as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})
from tt_i import T as TT
import gn as _gn_; ICS.setdefault('numero', _gn_._ic_numero)
P0 = lambda n: TT[n][0]; P1 = lambda n: TT[n][1]
_ult = [0.]; TIPO = {}
def P(fim, tipo='desenho', fps=30):
    def d(f): a = _ult[0]; assert fim > a + .2, (f.__name__, a, fim); _ult[0] = fim; TIPO[f.__name__] = tipo; return plano(a, fim, fps)(f)
    return d
def PULA(t): _ult[0] = t
def TOON(n, ov=None):
    a, b = TT[n]; assert abs(_ult[0] - a) < .02, (n, _ult[0], a); f = lambda q: (toon(n)(q), ov(q) if ov else None); f.__name__ = n; TIPO[n] = '3d'; plano(a, b)(f); _ult[0] = b
I = lambda b: t0(b) - .24
RASC = os.environ.get('RASCUNHO') == '1'
def M(i):
    try: return acha_midia(i)
    except FileNotFoundError:
        if not RASC: raise
        os.makedirs('/tmp/ph', exist_ok=True); f = f'/tmp/ph/{i}.jpg'
        if not os.path.exists(f): im = np.full((1200, 1920, 3), 96, np.uint8); im[::40] = 120; cv2.putText(im, i, (80, 620), 0, 4, (255, 255, 255), 8, cv2.LINE_AA); cv2.imwrite(f, im)
        return f
class Tom:
    def __init__(s, f, cor=(1., 1., 1.), sat=1., esc=1.): s.f, s.g = f, tom(f, cor, sat, esc)
    def __call__(s, t): return s.g(t)
    def xy(s, *a): return s.f.xy(*a)
def FK(arq, q, a=(.5, .5, 1.05), b=(.5, .5, 1.18), br=1.): return FotoK(M(arq), (0, *a), (q.dur, *b), brilho=br)
def FR(arq, q, a=(.5, .5, 1.05), b=(.5, .5, 1.17), esc=.88, sat=.85): return Tom(FK(arq, q, a, b), (.95, .98, 1.05), sat, esc)
def AN(arq, q, a=(.5, .5, 1.05), b=(.5, .5, 1.17), esc=.95): return tom(FK(arq, q, a, b), (1.05, .99, .86), .08, esc)
def BO(arq, q, e=.42, s=8., z=(1.05, 1.16), c=(.5, .5)): return Borra(FotoK(M(arq), (0, *c, z[0]), (q.dur, *c, z[1])), s, e)
def PR(arq, q, **k): return Print(M(arq), q.dur, **k)
def SO(arq, x, y, t0_, **k): return Solta(M(arq), x, y, t0_, **k)
def VI(arq, ini, q, vel=1., rec=(.5, .5, 1.), **k):
    f = M(arq); return Video(f, ini, q.dur, vel, rec, **k) if not f.startswith('/tmp/ph') else FotoK(f, (0, .5, .5, 1.), (q.dur, .5, .5, 1.1))
class De:
    def __init__(s, t0_, o): s.t, s.o = t0_, o
    def __call__(s, im, t): return s.o(im, t - s.t) if t >= s.t else im
NOITE = lambda: Solido((12, 14, 20), (24, 28, 38))
def V27(ini, q, vel=1., z=1.22, cy=.53): return VI('v_moab2027', ini, q, vel, (.5, cy, z))   # a filmagem do Comando Central: zoom tira o selo verde do alto e a borda preta
CC27 = lambda t0_=.1, t1=99.: DT('1º JAN 2027', 'filmagem do Comando Central dos EUA', t0_, t1)
DT = lambda quando, onde='', t0_=.1, t1=99.: Ano(quando, t0_, t1, sub=onde)
VEU = lambda k=.35, t0_=0., t1_=99.: Escurece(k, t0_, t1_)
IRAB = Base('mapa_ira.jpg', (40, 22, 66, 42), 1., estados=0, paises=4, costa=3); ORI = Base('mapa_oriente.jpg', (24, 10, 70, 44), 1., estados=0, paises=4, costa=3); HOR = Base('mapa_ormuz.jpg', (50, 22, 62, 31), 1., estados=0, paises=4, costa=3)
def MAPA(base, q, k0, k1, esc=.30): return Mapa(base, (0, *k0), (q.dur, *k1), escuro=esc)
w = lambda q, b, p_, n=1: q.t(b, p_, n) - .28
AZUL, VERD, OSSO, RUBRO = hexrgb(GOV), hexrgb(IRA_), (226, 218, 196), hexrgb(VRM)
CID.update(farsi=(50.17, 27.99), khorram=(48.36, 33.49), hamadan=(48.52, 34.80), qazvin=(50.0, 36.28), ilam=(46.42, 33.64), marivan=(46.18, 35.52), washington=(-77.04, 38.90))
DOZE = ('teera', 'karaj', 'mashhad', 'isfahan', 'qom', 'tabriz', 'khorram', 'hamadan', 'ahvaz', 'qazvin', 'ilam', 'marivan')
IRV = ((53.2, 32.6, 25.5), (53.2, 32.9, 23.))
class Pulsa:
    """ponto aceso no mapa, com um anel que se abre devagar (sem piscar)"""
    def __init__(s, mapa, onde, t0, co=AMB, r=11): s.m, s.o, s.t, s.co, s.r = mapa, CID[onde] if isinstance(onde, str) else onde, t0, hexrgb(co), r
    def __call__(s, im, t):
        if t < s.t: return im
        x, y = s.m.ll(*s.o); im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy(); e = min(1., (t - s.t) / .25); v = ((t - s.t) * .45) % 1; o = im.copy(); cv2.circle(o, (int(x), int(y)), int(s.r + 46 * v), s.co, 4, cv2.LINE_AA); im = cv2.addWeighted(o, .75 * (1 - v), im, 1 - .75 * (1 - v), 0); cv2.circle(im, (int(x), int(y)), int((s.r + 4) * e), (14, 13, 12), -1, cv2.LINE_AA); cv2.circle(im, (int(x), int(y)), int(s.r * e), s.co, -1, cv2.LINE_AA); return im
class Ate:
    def __init__(s, t1, o): s.t, s.o = t1, o
    def __call__(s, im, t): return s.o(im, t) if t < s.t else im
VT = dict(cai=1.0, chao=10.1, queda2=10.05, estouro=12.1, cogu=15.9, a17=4.4, v17=1., mop=.4, fim=12.1, dep=11.)   # segundo de cada trecho nos videos reais
for _f in ('f_i1', 'f_i2', 'f_i3', 'f_i4', 'f_i5'): exec(compile(open(AQ_ + '/' + _f + '.py', encoding='utf-8').read(), _f + '.py', 'exec')) if (AQ_ := os.path.dirname(os.path.abspath(__file__))) else None
