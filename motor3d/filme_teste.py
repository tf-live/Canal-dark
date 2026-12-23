"""Teste do elenco novo: trechos reais do video do Carnaval refeitos em 3D."""
import sys, json, math, os, functools
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motor as m, elenco as E, cenas3d as S, direcao as D, anim as A, labial as L, costura as K, pintura as Pt
from anim import eixo, qmul, euler, qrot
import camadas as Cm
from direcao import Ator, Plano, sequencia, olhar, caminho, corta, mao, FPS
if os.environ.get('M3D_ANIME'): D.ANIME['liga'] = 1; Pt.ANIME = 1
VOZ = '/home/claude/work/carnaval/audio/voz.wav'; PAS = '/home/claude/canal-dark/narracoes/carnaval-data'; BL = json.load(open('/home/claude/work/carnaval/audio/tempos.json'))['blocos']
@functools.lru_cache(None)
def fala(b, ini=0., fim=None, forca=1.):
    x = BL[b]; t0 = x['t0'] + ini; d = (x['t1'] - x['t0'] if fim is None else fim) - ini; s = L.le(VOZ, t0, d); return L.formas(s, L.letras(PAS, b, s), forca=forca), d
@functools.lru_cache(None)
def boneco(n, *a): return getattr(E, n)(*a)
@functools.lru_cache(None)
def lugar(n): return getattr(S, n)()
suav = K.suav
def janela(t, a, b, r=.25): return float(suav((t - a) / r) * suav((b - t) / r))
def curva_t(n, a, b, r=.25): t = np.arange(n) / FPS; return suav((t - a) / r) * suav((b - t) / r)

# ---------------------------------------------------------------- 1. apresentador na rua
def p1():
    dur = 10.75; B = boneco('apresentador'); f, d = fala(0); t0 = .30
    c = sequencia(B, [('138_11', .15, 3.3, dict(vira=0)), ('19_08', 4.3, 8.6, dict(no_lugar=.5, rumo=.8)), ('18_08', 10.2, 14.4, dict(rumo=1.))], pos=(-.30, -.95), fade=.5); c = corta(c, dur); n = len(c); cam_ = caminho([(0, (.70, .98, 3.95), (.02, .70, -.3), 25), (3.4, (.45, 1.06, 3.75), (-.10, .78, .4), 25), (6.4, (.28, 1.12, 3.40), (-.13, .88, .5), 24), (10.8, (.02, 1.14, 3.02), (-.12, .93, .5), 23)])
    # aponta para a camera no "Agora me diz"
    G, P = B.esq.fk(c.q, c.raiz); w = curva_t(n, 6.55 + t0, 8.05 + t0, .32); alvo = P[:, 3] + np.array([-.13, .06, .36]); c = mao(B, c, 'right', alvo, w * .92, orient=D.orienta((.30, .22, 1.), (.25, -1., .2), 'right')); c = B.limpar(c)
    c, ol = olhar(B, c, lambda t: np.array(cam_(t)[0]) + [0, -.05, 0], lambda t: .86, suave=.2); c = D.acaba(B, c)
    ex = [(0, dict(MTH_Sorriso=.9, BRW_Fun=.8)), (t0 + .9, dict(BRW_Surprised=.5, EYE_Surprised=.3, MTH_Sorriso=.7)), (t0 + 2.9, dict(MTH_Sorriso=1., BRW_Fun=.9)), (t0 + 3.6, dict(BRW_Surprised=.55, MTH_Sorriso=.6)), (t0 + 5.75, dict(FELIZ=.95)), (t0 + 6.45, dict(BRW_Angry=.35, EYE_Surprised=.2, MTH_Sorriso=.6)), (t0 + 8.1, dict(BRW_Fun=.7, MTH_Sorriso=.7)), (t0 + 9.3, dict(BRW_Surprised=1., EYE_Surprised=.5, MTH_Sorriso=.35))]
    a = Ator(B, c, lambda: [(0, 'relaxado', 'relaxado'), (.5, 'aberto', 'aberto'), (3.0, 'relaxado', 'relaxado'), (6.5 + t0, 'relaxado', 'apontar'), (8.1 + t0, 'aberto', 'aberto')], ol, [(t0, f)], ex, seed=3); return Plano(lugar('rua'), [a], cam_, dur, extras=confete(5), dof=(1.4, 8., .9)), [(0, 0., d, t0)]
def confete(seed=1, n=190, area=(-4.5, 4.5, -2.2, 3.2), topo=3.9):
    r = np.random.RandomState(seed); s = lugar('rua'); mats = [s.mats[i] for i in s.cores_confete]; p0 = np.stack([r.uniform(area[0], area[1], n), r.uniform(0, topo, n), r.uniform(area[2], area[3], n)], 1); vy = r.uniform(.34, .62, n); fa = r.uniform(0, 6.28, (n, 3)); w = r.uniform(2.2, 5.5, (n, 2)); e = r.uniform(.013, .024, n); q = np.array([[-1, -.7, 0], [1, -.7, 0], [1, .7, 0], [-1, .7, 0]])
    def fz(t, at=None):
        y = (p0[:, 1] - vy * t) % topo; x = p0[:, 0] + .16 * np.sin(t * 1.3 + fa[:, 0]); z = p0[:, 2] + .12 * np.cos(t * 1.1 + fa[:, 1]); a, b = fa[:, 1] + w[:, 0] * t, fa[:, 2] + w[:, 1] * t; ca, sa, cb, sb = np.cos(a), np.sin(a), np.cos(b), np.sin(b); u = np.stack([ca, np.zeros(n), -sa], 1); v = np.stack([sa * sb, cb, ca * sb], 1); nn = np.cross(u, v); P = np.stack([x, y, z], 1)[:, None] + (u[:, None] * q[None, :, :1] + v[:, None] * q[None, :, 1:2]) * e[:, None, None]; i = np.arange(n) * 4; tr = np.concatenate([np.stack([i, i + 1, i + 2], 1), np.stack([i, i + 2, i + 3], 1)]); tm = np.tile(np.arange(n) % len(mats), 2)
        return [dict(p=P.reshape(-1, 3).astype(np.float32), n=np.repeat(nn, 4, 0).astype(np.float32), uv=np.zeros((n * 4, 2), np.float32), ao=np.ones(n * 4, np.float32), tri=tr.astype(np.int32), tm=tm.astype(np.int32), mats=mats)]
    return fz
# ---------------------------------------------------------------- 2. o foliao se enrola
def p2():
    dur = 4.95; B = boneco('foliao'); f, d = fala(1); t0 = .18
    c = sequencia(B, [('79_69', .85, 2.25, dict(vira=-6, no_lugar=1.)), ('138_18', 2.1, 3.1, dict(no_lugar=1., vira=-6)), ('18_08', 2.0, 5.2, dict(no_lugar=1., vira=-6, rumo=1.))], pos=(.55, .55), fade=.35); c = corta(c, dur); n = len(c); cam_ = caminho([(0, (.95, 1.08, 3.45), (.55, .90, .5), 25), (2.4, (.82, 1.12, 3.20), (.55, .95, .5), 24), (5., (.66, 1.16, 2.95), (.55, 1.0, .5), 23)])
    G, P = B.esq.fk(c.q, c.raiz); w = curva_t(n, 2.45, 5.6, .50); tt = np.arange(n) / FPS; h = P[:, 5]; alvo = h + qrot(G[:, 5], np.stack([np.full(n, -.268), .010 + .016 * np.sin(tt * 15), np.full(n, .085)], 1)); c = mao(B, c, 'right', alvo, w, orient=D.orienta((.30, .93, .10), (1., -.25, -.15), 'right', G[:, 5])); c = D.soma(c, dict(head=eixo([0, 0, 1], math.radians(-9) * w)))
    c, ol = olhar(B, c, lambda t: np.array(cam_(t)[0]) if t < 1.4 or t > 3.75 else np.array([-1.0 if t < 2.2 else 1.6, 2.0, 3.2]), .8, suave=.15); c = D.acaba(B, c)
    ex = [(0, dict(FELIZ=.9)), (.62, dict(MTH_Sorriso=1., BRW_Fun=1., EYE_Surprised=.3)), (1.40, dict(BRW_Surprised=.9, EYE_Surprised=.45)), (2.45, dict(BRW_Sorrow=1., EYE_Surprised=.25)), (3.75, dict(BRW_Sorrow=1.3, MTH_Sorriso=.5, EYE_Joy=.0))]
    a = Ator(B, c, lambda: [(0, 'aberto', 'aberto'), (2.5, 'relaxado', 'concha')], ol, [(t0, f)], ex, seed=8); return Plano(lugar('rua'), [a], cam_, dur, extras=confete(9), dof=(1.2, 7., .95)), [(1, 0., d, t0)]
# ---------------------------------------------------------------- 3. a mulher da panqueca
def frigideira():
    fe = m.material(None or -1, (*m.lin('#33343a'), 1), sombra=(.5, .5, .56), spec=1.0, specpow=30, rim=.6, cont=.0014, dupla=1); md = m.material(-1, (*m.lin('#8a5530'), 1), sombra=(.55, .45, .5), rim=.4, cont=.0014); pan = K.torno([(.001, .004), (.105, .004), (.128, .034), (.134, .034), (.110, -.006), (.001, -.006)], 28); cabo = K.tubo([(0, .024, .125), (0, .034, .20), (0, .036, .33)], .0125, 8, 12); an = K.esfera((0, .036, .335), .016, 10); return D.solto([(*pan, 0), (*cabo, 1), (*an, 0)], [fe, md])
def panqueca_lote():
    t = Pt.Tela2D(256, cor='#e9b25c'); t.circ(.5, .5, .5, '#c9843a'); t.circ(.5, .5, .455, '#eab865'); r = np.random.RandomState(3); [t.circ(.5 + r.uniform(-.3, .3), .5 + r.uniform(-.3, .3), r.uniform(.03, .10), '#cf8c3f', .55) for _ in range(14)]; mt = m.material(m.textura(t.img()), sombra=(.66, .48, .46), rim=.4, cont=.0014, dupla=1); n = 26; a = np.linspace(0, 2 * np.pi, n, endpoint=False); ps = []
    for rr, y in ((.001, .009), (.05, .009), (.092, .007), (.100, 0), (.092, -.006), (.001, -.006)): ps.append(np.stack([np.sin(a) * rr, np.full(n, y), np.cos(a) * rr], 1))
    P = np.stack(ps); P2 = np.concatenate([P, P[:, :1]], 1); uv = np.stack([P2[..., 0] / .21 + .5, P2[..., 2] / .21 + .5], -1); return D.solto([(*K.grade(P, True, uv=uv), 0)], [mt])
def move(l, R_, p): return dict(l, p=(l['p'] @ R_.T + p).astype(np.float32), n=(l['n'] @ R_.T).astype(np.float32))
def braco_pan(B, c, alvo, w=1., vira=0.):
    """mao direita segura a frigideira na frente; devolve clipe"""
    F = len(c); return mao(B, c, 'right', alvo, w, orient=qmul(eixo([0, 1, 0], np.radians(vira + 90.)), eixo([1, 0, 0], np.radians(0.))))
class PanAtor(Ator):
    """ator com frigideira na mao e panqueca saltando. pulos = [(t, altura, voltas)]"""
    def panela(s, pulos, rumo, base_giro=None):
        s.pan, s.pqc, s.pulos, s.rumo = frigideira(), panqueca_lote(), pulos, rumo; s.tilt = base_giro; return s
    def quadro(s, f):
        r = super().quadro(f); t = min(f, s.n - 1) / FPS; no = s.B.M.humano['rightHand']; p = s.no_mundo(no, f, (-.045, -.012, 0)); y = math.radians(s.rumo(t) if callable(s.rumo) else s.rumo); inc = s.tilt(t) if s.tilt else 0.; R_ = A.qmat(qmul(eixo([0, 1, 0], y), eixo([1, 0, 0], inc))); cen = p + R_ @ np.array([0, -.036, .30]) * 1.0; RP = R_ @ np.diag([1, 1, -1]) @ np.diag([-1, 1, 1]); r.append(move(s.pan, RP, cen)); alt, gir = 0., 0.
        for t1, h, v in s.pulos:
            d = 2 * math.sqrt(2 * h / 7.2); u = (t - t1) / d
            if 0 <= u <= 1: alt = 4 * h * u * (1 - u); gir = v * 2 * math.pi * K.suav(u * 1.05)
        Rq = R_ @ A.qmat(eixo([1, 0, 0], gir)); q = cen + np.array([0, alt + .012, 0]) + (R_ @ np.array([0, 0, .02])); r.append(move(s.pqc, Rq, q)); return r
def exclama(cor='#ffcf2e'):
    """ponto de exclamacao gordinho, estilo anime"""
    mt = m.material(-1, (*m.lin(cor), 1), sombra=(.80, .50, .30), rim=.9, spec=.6, cont=.0035 if Pt.ANIME else .009, contcor=(.35, .10, .08), projeta=0, recebe=0); return D.solto([(*K.torno([(.001, .235), (.030, .232), (.046, .205), (.044, .15), (.026, .035), (.018, .020), (.001, .018)], 22), 0), (*K.esfera((0, -.022, 0), .027, 16), 0)], [mt])
def salta(t, t0, dur):
    """escala com pulinho: entra passando do tamanho e assenta"""
    u = t - t0
    if u < 0 or u > dur: return 0.
    return min(1., u / .10) * (1 + .42 * math.exp(-u * 7.) * math.cos(u * 21.)) * (1. if u < dur - .12 else max(0., (dur - u) / .12))
def p3a():
    dur = 5.35; B = boneco('panqueca'); ini = 2.28; f, d = fala(10, ini, 7.46); t0 = .15; px, pz = -1.9, .35
    c = sequencia(B, [('137_28', 2.0, 7.6, dict(vira=12, no_lugar=1., rumo=.9))], pos=(px, pz)); c = corta(c, dur); n = len(c); t = np.arange(n) / FPS; pul = [(.75, .40, 1), (2.15, .52, 1), (3.55, .32, 1)]; G, P = B.esq.fk(c.q, c.raiz); b = np.zeros(n)
    for a, h, _ in pul: b += .075 * np.exp(-((t - a + .02) / .085) ** 2) - .045 * np.exp(-((t - a + .20) / .12) ** 2) - .040 * np.exp(-((t - a - 2 * math.sqrt(2 * h / 7.2) - .06) / .09) ** 2)
    ru = 38.; dr = np.array([math.sin(math.radians(ru)), 0, math.cos(math.radians(ru))]); alvo = P[:, 0] + np.array([-.150, .085, .0]) + dr * .10 + np.stack([np.zeros(n), b, np.zeros(n)], 1); c = braco_pan(B, c, alvo, 1., ru); G, P = B.esq.fk(c.q, c.raiz); c = mao(B, c, 'left', P[:, 0] + np.array([.150, .045, .055]), .9); cam_ = caminho([(0, (-.75, .92, 3.75), (-1.62, .74, .2), 25.5), (dur, (-1.05, .90, 3.20), (-1.68, .80, .2), 24)])
    def al(t):
        for a, h, _ in pul:
            d_ = 2 * math.sqrt(2 * h / 7.2)
            if a - .1 < t < a + d_: return np.array([px + .12, .70 + 1.4 * h, pz + .8])
        return np.array([px + .22, .45, pz + .55]) if t < 4.35 else np.array([1.6, 2.2, 1.6])
    c, ol = olhar(B, c, al, .85, suave=.09); susto = np.exp(-((t - 4.52) / .11) ** 2) * .035; c.raiz[:, 1] += susto; c = D.acaba(B, c, pes=False, s=1.2, livre=False)
    ex = [(0, dict(MTH_Sorriso=1., BRW_Fun=1.)), (.9, dict(MTH_Joy=.5, MTH_Sorriso=.8, BRW_Fun=1., EYE_Surprised=.35)), (2.95, dict(FELIZ=1.)), (3.45, dict(MTH_Sorriso=1., BRW_Fun=1.)), (4.38, dict(MTH_O=1.1, BRW_Surprised=1.1, EYE_Surprised=.75))]
    a = PanAtor(B, c, ('punho', 'segurar'), ol, [], ex, seed=5); a.panela(pul, ru, lambda t: -.10 * sum(math.exp(-((t - q + .02) / .10) ** 2) for q, _, _ in pul)); fu = fumaca(px, pz, a); ex_ = exclama()
    def extra(t, at):
        L_ = fu(t, at); k = salta(t, 4.42, 1.2)
        if k > .01: p = a.no_mundo(B.M.humano['head'], int(t * FPS), (.02, .50, .02)); L_.append(move(ex_, A.qmat(eixo([0, 0, 1], -.16)) * k, p + [0, .02 * math.sin(t * 9), 0]))
        return L_
    return Plano(lugar('vila'), [a], cam_, dur, dof=(1.6, 12., .8), extras=extra), [(10, ini, d, t0)]
def fumaca(px, pz, ator, n=7):
    g = np.zeros((64, 64, 4), np.uint8); yy, xx = np.mgrid[0:64, 0:64]; g[..., :3] = 255; g[..., 3] = (np.exp(-(((xx - 32) / 13.) ** 2 + ((yy - 32) / 13.) ** 2)) * 70).astype(np.uint8); mt = m.material(m.textura(g), semluz=1, camada=8, projeta=0, cont=0, dupla=1); r = np.random.RandomState(2); fa = r.rand(n); q = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]])
    def fz(t, at):
        c = ator.no_mundo(ator.B.M.humano['rightHand'], int(t * FPS)) + np.array([.30, .05, .34]); L_ = []
        for i in range(n): u = (t * .55 + fa[i]) % 1; e = .05 + .13 * u; p = c + np.array([.05 * math.sin(u * 5 + i * 2) + .26 * u, .34 * u, .04 * math.cos(i * 3.)]); mm = type(mt).from_buffer_copy(mt); mm.cor[3] = .30 * math.sin(math.pi * u) ; L_.append(dict(p=(p + q * e).astype(np.float32), n=np.tile([0, 0, 1.], (4, 1)).astype(np.float32), uv=np.array([[0, 1], [1, 1], [1, 0], [0, 0]], np.float32), ao=np.ones(4, np.float32), tri=np.array([[0, 1, 2], [0, 2, 3]], np.int32), tm=np.zeros(2, np.int32), mats=[mm]))
        return L_
    return fz
def nuvem():
    g = np.zeros((64, 64, 4), np.uint8); yy, xx = np.mgrid[0:64, 0:64]; r = np.hypot(xx - 31.5, yy - 31.5) / 30; g[..., :3] = 255; g[..., 3] = (np.clip((1 - r) * 5, 0, 1) * 235).astype(np.uint8); return m.material(m.textura(g), semluz=1, camada=8, projeta=0, cont=0, dupla=1)
def poeira(passos, vida=.42, cor=(.93, .88, .78), n=5, seed=3):
    """nuvenzinhas de cartum atras do pe. passos = [(t, (x, y, z))]"""
    mt = nuvem(); q = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]]); r = np.random.RandomState(seed); rn = r.rand(len(passos), n, 3)
    def fz(t, at):
        L_ = []
        for k, (t0, p) in enumerate(passos):
            u = (t - t0) / vida
            if not 0 <= u < 1: continue
            for i in range(n): a = rn[k, i]; s_ = (1 - (1 - u) ** 2); e = (.030 + .035 * a[0]) * (.5 + s_) * (1 - max(0, u - .55) / .45); c = np.asarray(p) + np.array([-(.04 + .20 * a[1]) * s_, .03 + (.05 + .09 * a[2]) * s_, .03 * (i - 1.5)]); mm = type(mt).from_buffer_copy(mt); mm.cor[:] = (*cor, 1.); L_.append(dict(p=(c + q * e).astype(np.float32), n=np.tile([0, 0, 1.], (4, 1)).astype(np.float32), uv=np.array([[0, 1], [1, 1], [1, 0], [0, 0]], np.float32), ao=np.ones(4, np.float32), tri=np.array([[0, 1, 2], [0, 2, 3]], np.int32), tm=np.zeros(2, np.int32), mats=[mm]))
        return L_
    return fz
def sino_lote():
    br = m.material(-1, (*m.lin('#d9a13a'), 1), sombra=(.5, .34, .24), spec=1.8, specpow=30, rim=.8, cont=.004, dupla=1); return D.solto([(*K.torno([(.001, .46), (.10, .45), (.17, .38), (.20, .20), (.27, .04), (.34, -.02), (.33, -.05), (.25, .0)], 30), 0), (*K.esfera((0, -.06, 0), .07, 12), 0)], [br])
def p3b():
    ini = 7.40; f, d = fala(10, ini, 8.98); dur = 1.55; x, y, z = lugar('vila').sino; s = sino_lote(); cam_ = caminho([(0, (x - 1.7, y - 2.2, z + 6.4), (x, y - .25, z), 25), (dur, (x - 1.4, y - 1.8, z + 5.2), (x, y - .28, z), 24)])
    def fz(t, at): a = .75 * math.sin(t * 6.2 + .5); R_ = A.qmat(eixo([0, 0, 1], a)); return [move(s, R_, np.array([x, y, z]) + R_ @ np.array([0, -.46, 0]))]
    return Plano(lugar('vila'), [], cam_, dur, extras=fz, sombra=((x, y - 1, z), 5.), dof=(4., 30., .5)), [(10, ini, d, .0)]
def p3c():
    ini = 8.94; f, d = fala(10, ini, 11.28); dur = 3.55; B = boneco('panqueca'); cic = D.ciclo(B, '16_45', vira=90); v = 1.12; x0 = -3.0; c = D.repete(cic, dur + .1, v, (x0, .45), 1.10); c = D.passo_curto(B, c, .72); n = len(c); t = np.arange(n) / FPS; T = len(cic[0]) / FPS / v; vx = (c.raiz[-1, 0] - c.raiz[0, 0]) / (n / FPS); c = D.soma(c, dict(spine=eixo([1, 0, 0], math.radians(5)))); G, P = B.esq.fk(c.q, c.raiz); bob = D.gf(P[:, 0, 1] - P[:, 0, 1].mean(), 2)
    ru = 90.; alvo = P[:, 3] + np.stack([np.full(n, .215), -.085 - bob * 1.2 + .012 * np.sin(t * 4 * np.pi / T), np.full(n, .115)], 1); c = braco_pan(B, c, alvo, 1., ru); cam_ = lambda t_: (np.array([x0 + vx * t_ + 1.10 - .28 * t_, .90, 3.75 - .10 * t_]), np.array([x0 + vx * t_ + .24, .72, .45]), 24.5); pul = [(k * T / 2 + .06, .105 + .05 * (k % 3 == 1), 0 if k % 3 != 1 else 1) for k in range(int(dur / (T / 2)) + 1)]
    c, ol = olhar(B, c, lambda t_: np.array([x0 + vx * t_ + 2.4, 1.0, 1.3]) if t_ < 1.2 or t_ > 2.45 else np.array([x0 + vx * t_ + 1.0, 1.1, 4.0]), .75, suave=.12); c = D.alisa_bracos(c, 1.5); ex = [(0, dict(MTH_O=.8, BRW_Sorrow=.8, EYE_Surprised=.6)), (1.25, dict(MTH_A=1.1, MTH_Sorriso=.6, BRW_Sorrow=1., EYE_Surprised=.6)), (2.35, dict(MTH_E=1., BRW_Sorrow=1.1, EYE_Surprised=.4))]
    a = PanAtor(B, c, ('punho', 'segurar'), ol, [], ex, seed=6, esteira=(vx, 0), vento=lambda t_: (-.012, 0, 0), olho_aberto=[(1.1, 2.6)]); a.panela(pul, ru); yf = P[:, [D.I['leftFoot'], D.I['rightFoot']], 1]; ps = [(i / FPS, (P[i, D.I[('leftFoot', 'rightFoot')[j]], 0] - .06, .0, .55 - .16 * j)) for j in (0, 1) for i in range(3, n - 3) if yf[i, j] == yf[max(0, i - 9):i + 10, j].min()]; a.passos = ps; return Plano(lugar('vila'), [a], cam_, dur, extras=poeira(ps), dof=(1.5, 10., .9), sombra=lambda t_: ((x0 + vx * t_ + .3, .8, 0), 3.4)), [(10, ini, d, .0)]
# ---------------------------------------------------------------- 4. o concilio
def bracos_ao_alto(B, c, w, alto=.200, lado=.335, frente=.06):
    """leva as duas maos para cima, palmas para a frente (comemorar)"""
    G, P = B.esq.fk(c.q, c.raiz); r = G[:, 3]
    for sd, sg in (('left', 1), ('right', -1)): c = mao(B, c, sd, P[:, 3] + qrot(r, np.broadcast_to([sg * lado, alto, frente], (len(c), 3))), w, orient=D.orienta((sg * .72, .72, .08), (0, .0, 1.), sd, r))
    return c
def p4():
    dur = 5.75; f, d = fala(20); t0 = .35; tj = t0 + 4.15; B = boneco('bispo'); c = sequencia(B, [('143_25', 2.95, 3.35, dict(vira=0, no_lugar=1.)), ('138_18', 2.05, 3.1, dict(vira=0, no_lugar=1.)), ('138_16', 2.0, 3.5, dict(vira=0, no_lugar=1.)), ('18_08', 2.0, 5.0, dict(vira=0, no_lugar=1., rumo=1.))], pos=(0, .1), fade=.35); c = corta(c, dur); n = len(c); tt = np.arange(n) / FPS; G, P = B.esq.fk(c.q, c.raiz); r = G[:, 3]; c = mao(B, c, 'right', P[:, 3] + qrot(r, np.stack([np.full(n, -.275), .105 + .018 * np.sin(tt * 9), np.full(n, .13)], 1)), curva_t(n, 2.15, 3.85, .36), orient=D.orienta((-.10, 1., .05), (.30, .0, 1.), 'right', r)); c = bracos_ao_alto(B, c, suav((tt - tj + .20) / .38)); c = B.limpar(c); c.raiz[:, 1] += .045 * np.abs(np.sin((tt - tj) * 7.)) * suav((tt - tj) / .1) * np.exp(-np.maximum(tt - tj, 0) * 1.2)
    cam_ = caminho([(0, (.55, 1.05, 4.75), (.02, .84, 0), 26), (2.6, (.25, 1.10, 4.15), (0, .86, 0), 25.5), (dur, (-.05, 1.12, 3.95), (0, .88, 0), 26)]); c, ol = olhar(B, c, lambda t: np.array(cam_(t)[0]), .85, suave=.2); c = D.acaba(B, c)
    ex = [(0, dict(BRW_Angry=.6)), (t0 + 1.4, dict(BRW_Surprised=.8, MTH_Sorriso=.4)), (t0 + 3.0, dict(BRW_Fun=1., MTH_Sorriso=.8)), (tj, dict(FELIZ=1.))]; ats = [Ator(B, c, lambda: [(0, 'aberto', 'aberto'), (2.1, 'relaxado', 'apontar'), (3.8, 'aberto', 'aberto'), (tj - .1, 'festa', 'festa')], ol, [(t0, f)], ex, seed=4)]
    for k, (nm, arg, x, z, vi, cl, a_) in enumerate((('bispo', ('#efe9dc', '#2f3f8f', '#2f3f8f', '#cfcac2', 'morena', 9, True, .20), -1.18, -.55, 24, '18_08', 1.2), ('bispo', ('#f4efe2', '#2f6b45', '#2f6b45', '#8a7f78', 'clara', 12, False, .24), 1.18, -.55, -24, '18_08', 3.1))):
        B2 = boneco(nm, *arg); q = corta(sequencia(B2, [(cl, a_, a_ + dur + .4, dict(vira=vi, no_lugar=1., rumo=1.))], pos=(x, z)), dur); n = len(q); tt = np.arange(n) / FPS; q = D.soma(q, dict(neck=eixo([1, 0, 0], np.radians(10 * np.exp(-(((tt - 1.1 - .15 * k) % .62 - .31) / .14) ** 2) * suav((tt - .9 - .1 * k) / .2) * suav((3.0 - tt) / .2))))); q = bracos_ao_alto(B2, q, suav((tt - tj - .05 - .07 * k + .1) / .38)); q = B2.limpar(q); q.raiz[:, 1] += .045 * np.abs(np.sin((tt - tj - .12) * 7.)) * suav((tt - tj - .12) / .1) * np.exp(-np.maximum(tt - tj - .12, 0) * 1.2)
        q, o2 = olhar(B2, q, lambda t: np.array([0, 1.05, .3]) if t < tj - .1 else np.array(cam_(t)[0]), .85, maxy=40); q = D.acaba(B2, q); ats.append(Ator(B2, q, lambda: [(0, 'relaxado', 'relaxado'), (tj, 'festa', 'festa')], o2, [], [(0, dict(BRW_Fun=.4, MTH_Sorriso=.4)), (1.8 + .2 * k, dict(MTH_Sorriso=1., BRW_Fun=1.)), (tj + .05 * k, dict(FELIZ=1.))], seed=20 + k))
    return Plano(lugar('salao'), ats, cam_, dur, luz=dict(dire=(-.55, .75, .80), cor=(1.14, 1.03, .88), ceu=(1.0, .98, 1.10), chao=(.86, .74, .64)), dof=(1.6, 7., .9), tinta=(1.04, 1., .94)), [(20, 0., d, t0)]
# ---------------------------------------------------------------- 5. chefe e foliao
def p5():
    f1, d1 = fala(34); f2, d2 = fala(35); t0, t1 = .30, .30 + d1 + .34; dur = t1 + d2 + .55; B = boneco('chefe'); c = sequencia(B, [('18_08', 1.2, 2.9, dict(vira=30, no_lugar=1., rumo=1.)), ('138_18', .05, .95, dict(vira=30, no_lugar=1.)), ('18_08', 3.0, 9.0, dict(vira=30, no_lugar=1., rumo=1.))], pos=(-.58, .15), fade=.35); c = corta(c, dur); n = len(c); G, P = B.esq.fk(c.q, c.raiz); tt = np.arange(n) / FPS
    # dedinho de "nao, nao, nao" e depois dedo apontado para a mesa
    w = curva_t(n, t0 + .50, t0 + 1.95, .24); r = G[:, 3]; ba = 13 * np.sin((tt - t0) * 15.) * w; alvo = P[:, 3] + qrot(r, np.stack([np.full(n, -.245), .075 + 0 * tt, np.full(n, .205)], 1)); c = mao(B, c, 'right', alvo, w, orient=qmul(qmul(r, eixo([0, 0, 1], np.radians(ba))), np.broadcast_to(D.orienta((.08, 1., .12), (.15, -.1, 1.), 'right'), (n, 4))))
    G, P = B.esq.fk(c.q, c.raiz); r = G[:, 3]; w2 = curva_t(n, t0 + 2.72, t0 + 4.0, .22); b2 = -.030 * np.exp(-(((tt - t0 - 2.9) % .34 - .17) / .07) ** 2); alvo = P[:, 3] + qrot(r, np.stack([np.full(n, -.150), -.120 + b2, np.full(n, .255)], 1)); c = mao(B, c, 'right', alvo, w2, orient=D.orienta((.10, -1., .45), (.9, .1, .3), 'right', r)); c = B.limpar(c)
    q3 = suav((tt - t0 - 3.45) / .25) * suav((t1 + .3 - tt) / .4); c = D.soma(c, dict(chest=eixo([1, 0, 0], np.radians(7 * q3)), head=eixo([0, 0, 1], np.radians(6 * q3))))
    c, ol = olhar(B, c, lambda t: np.array([.95, 1.0, 1.55]), .85, suave=.16, maxy=20); c = D.acaba(B, c); ex = [(0, dict(BRW_Surprised=.8, MTH_Sorriso=.4)), (t0 + .5, dict(BRW_Angry=.8)), (t0 + 1.9, dict(BRW_Fun=1., MTH_Sorriso=.8)), (t0 + 3.45, dict(BRW_Surprised=1.2, MTH_Sorriso=1., EYE_Surprised=.4)), (t1, dict(FELIZ=.8))]
    a1 = Ator(B, c, lambda: [(0, 'relaxado', 'relaxado'), (t0 + .4, 'relaxado', 'apontar'), (t0 + 4.0, 'relaxado', 'relaxado')], ol, [(t0, f1)], ex, seed=2)
    B2 = boneco('foliao'); q = sequencia(B2, [('18_08', 8.6, 8.6 + t0 + 2.55, dict(vira=-30, no_lugar=1., rumo=1.)), ('79_74', 1.75, 2.95, dict(vira=-30, no_lugar=1., rumo=1.)), ('18_08', 3.0, 7.5, dict(vira=-30, no_lugar=1., rumo=1.))], pos=(.62, .25), fade=.3); q = corta(q, dur); n = len(q); tt = np.arange(n) / FPS; u = suav((tt - t1 + .10) / .30); q.raiz[:, 1] -= .050 * u - .014 * u * np.sin(tt * 10); G, P = B2.esq.fk(q.q, q.raiz); r = G[:, 3]
    ce = P[:, 3] + qrot(r, np.stack([0 * tt, -.055 + .020 * np.sin(tt * 10), np.full(n, .225)], 1))
    for sd, sg in (('left', 1), ('right', -1)): q = mao(B2, q, sd, ce + qrot(r, np.broadcast_to([sg * .026, 0, 0], (n, 3))), u * .98, orient=D.orienta((sg * -.10, 1., .30), (-sg, 0, 0), sd, r))
    q, o2 = olhar(B2, q, lambda t: np.array([-.95, 1.10, 1.5]) if t < t1 - .2 else np.array([-.75, 1.25, 1.9]), .85, suave=.12, maxy=20); q = D.acaba(B2, q); e2 = [(0, dict(MTH_Sorriso=1., BRW_Fun=.8)), (t0 + 1.0, dict(BRW_Surprised=.9, EYE_Surprised=.5)), (t0 + 2.35, dict(BRW_Sorrow=1.2, MTH_A=.9, EYE_Surprised=.6)), (t1 - .05, dict(BRW_Sorrow=1.5, EYE_Surprised=.35, MTH_Sorriso=-.25)), (t1 + 1.55, dict(BRW_Sorrow=1.5, EYE_Close=1., MTH_Sorriso=-.25))]; a2 = Ator(B2, q, lambda: [(0, 'relaxado', 'relaxado'), (t0 + 2.4, 'aberto', 'aberto'), (t1 - .1, 'espalmado', 'espalmado')], o2, [(t1, f2)], e2, seed=9)
    cam_ = caminho([(0, (.10, 1.02, 4.15), (0, .84, 0), 26), (t0 + 3.6, (-.04, 1.06, 3.80), (-.02, .86, 0), 25.5), (t1 + .15, (.02, 1.10, 3.35), (.30, .92, .1), 25), (dur, (.10, 1.12, 2.90), (.50, .95, .2), 24)]); return Plano(lugar('escritorio'), [a1, a2], cam_, dur, luz=dict(dire=(-.40, .72, .85), cor=(1.10, 1.05, .98)), dof=(1.3, 6., .75)), [(34, 0., d1, t0), (35, 0., d2, t1)]
# ---------------------------------------------------------------- 6. todo mundo junto
def p6():
    dur = 5.0; tj = 1.75; L_ = [('panqueca', (), -1.46, .12, 14, '141_16', .15, 2.3, 'aberto'), ('bispo', (), -.76, -.22, 8, '18_08', 1.5, 4.1, 'relaxado'), ('apresentador', (), 0, .30, 0, '143_25', .2, 3.2, 'aberto'), ('foliao', (), .76, -.12, -8, '79_69', .85, 2.3, 'aberto'), ('chefe', (), 1.46, .10, -14, '137_28', 2.0, 4.6, 'relaxado')]; cam_ = caminho([(0, (-.75, .92, 5.0), (-.05, .70, 0), 25.5), (dur, (.40, 1.0, 4.35), (.0, .72, 0), 26.5)]); ats = []
    for i, (nm, arg, x, z, vi, cl, a_, b_, dd) in enumerate(L_):
        B = boneco(nm, *arg); q = sequencia(B, [(cl, a_, b_, dict(vira=vi, no_lugar=1., rumo=.8)), ('18_08', 3.0 + i * .8, 8.5 + i * .8, dict(vira=vi, no_lugar=1., rumo=1.))], pos=(x, z), fade=.4); q = corta(q, dur); n = len(q); tt = np.arange(n) / FPS; at = tj + (0, .10, .0, .05, .16)[i]
        # pulinho com os bracos para cima
        if nm != 'chefe': q = bracos_ao_alto(B, q, curva_t(n, at - .15, at + 1.55, .30))
        else:  # o chefe so ajeita os oculos e faz joia
            G, P = B.esq.fk(q.q, q.raiz); r = G[:, 3]; q = mao(B, q, 'right', P[:, 3] + qrot(r, np.broadcast_to([-.20, .03, .24], (n, 3))), curva_t(n, at, at + 3.6, .3), orient=D.orienta((.75, .05, .65), (.65, .0, -.75), 'right', r))
        # tchauzinho no fim
        if nm != 'chefe':
            sd = 'left' if nm == 'foliao' else 'right'; sg = 1 if sd == 'left' else -1; G, P = B.esq.fk(q.q, q.raiz); r = G[:, 3]; wa = np.radians(20 * np.sin((tt - 3.3) * 2 * np.pi * 2.1 + i)); q = mao(B, q, sd, P[:, 3] + qrot(r, np.stack([sg * .325 + .045 * np.sin((tt - 3.3) * 2 * np.pi * 2.1 + i), np.full(n, .150), np.full(n, .10)], 1)), curva_t(n, 3.15 + .06 * i, 5.8, .36), orient=qmul(qmul(r, eixo([0, 0, 1], -wa)), np.broadcast_to(D.orienta((sg * .15, 1., .05), (0, 0, 1.), sd), (n, 4))))
        q = B.limpar(q); y = (tt - at - .02) / .46; pulo = np.where((y > 0) & (y < 1), 4 * y * (1 - y), 0) * (.15 if nm not in ('chefe', 'bispo') else .07 if nm == 'bispo' else 0); q.raiz[:, 1] += pulo
        q, ol = olhar(B, q, lambda t: np.array(cam_(t)[0]), .85, suave=.18); y0_ = q.raiz[:, 1].copy(); q.raiz[:, 1] -= pulo; q = D.acaba(B, q); q.raiz[:, 1] = y0_; ats.append(Ator(B, q, (lambda a=at: [(0, 'aberto', 'aberto'), (a - .1, 'festa', 'festa'), (a + 1.6, 'aberto', 'aberto')]) if nm != 'chefe' else (lambda a=at: [(0, 'relaxado', 'relaxado'), (a, 'relaxado', 'joinha')]), ol, [], [(0, dict(MTH_Sorriso=1., BRW_Fun=.8)), (at, dict(FELIZ=1., MTH_A=.5)), (at + 1.5, dict(MTH_Sorriso=1., BRW_Fun=1.))], seed=30 + i))
    return Plano(lugar('vila'), ats, cam_, dur, extras=confete2(at=tj), dof=(1.8, 12., .75)), []
def confete2(at, n=150, seed=4):
    """chuva de confete que comeca no pulo"""
    r = np.random.RandomState(seed); cs = ['#e8307a', '#ffc72e', '#18b5a4', '#7b2fbf', '#ff7a2a', '#2f8bff']; mats = [m.material(-1, (*m.lin(c), 1), dupla=1, sombra=(.68, .58, .70), cont=0, projeta=0) for c in cs]; p0 = np.stack([r.uniform(-2.3, 2.3, n), r.uniform(2.1, 3.6, n), r.uniform(-.9, 1.5, n)], 1); vy = r.uniform(.55, .95, n); fa = r.uniform(0, 6.28, (n, 3)); w = r.uniform(2.5, 6, (n, 2)); e = r.uniform(.014, .026, n); q = np.array([[-1, -.7, 0], [1, -.7, 0], [1, .7, 0], [-1, .7, 0]])
    def fz(t, ats):
        u = t - at
        if u <= 0: return []
        y = p0[:, 1] - vy * u; k = y > .01; x = p0[:, 0] + .16 * np.sin(u * 1.6 + fa[:, 0]); z = p0[:, 2] + .12 * np.cos(u * 1.3 + fa[:, 1]); a, b = fa[:, 1] + w[:, 0] * u * k, fa[:, 2] + w[:, 1] * u * k; ca, sa, cb, sb = np.cos(a), np.sin(a), np.cos(b), np.sin(b); U = np.stack([ca, np.zeros(n), -sa], 1); V = np.stack([sa * sb, cb, ca * sb], 1); nn = np.cross(U, V); P = np.stack([x, np.maximum(y, .012), z], 1)[:, None] + (U[:, None] * q[None, :, :1] + V[:, None] * q[None, :, 1:2]) * e[:, None, None]; i = np.arange(n) * 4; tr = np.concatenate([np.stack([i, i + 1, i + 2], 1), np.stack([i, i + 2, i + 3], 1)]); tm = np.tile(np.arange(n) % len(mats), 2)
        return [dict(p=P.reshape(-1, 3).astype(np.float32), n=np.repeat(nn, 4, 0).astype(np.float32), uv=np.zeros((n * 4, 2), np.float32), ao=np.ones(n * 4, np.float32), tri=tr.astype(np.int32), tm=tm.astype(np.int32), mats=mats)]
    return fz
# ---------------------------------------------------------------- escritos por cima
def camadas(i, pl=None):
    n = PLANOS[i].__name__; t0 = .30; an = Pt.ANIME and pl is not None
    if n == 'p1': return Cm.Junto(Cm.Foco(t0 + 6.45, t0 + 7.75) if an else None, Cm.Camadas([(Cm.cartao('DEZ', '25'), 1330, 430, t0 + .93, t0 + 7.9, 'pop', dict(giro=-5)), (Cm.cartao('OUT', '12', '#1f9a5b'), 1660, 560, t0 + 5.10, t0 + 7.9, 'pop', dict(giro=6)), (Cm.cartao('CARNAVAL', '?', '#7b2fbf', '#e8307a', 230, 370, 370), 1500, 480, t0 + 8.22, 99, 'pop', dict(giro=-3, treme=7))]))
    if n == 'p2' and an: sp = Cm.simbolo('?'); return Cm.Junto(Cm.Preso(sp, Cm.projeta(pl, 'head', (.55, .26, 0)), 2.55, 4.9, 14), Cm.Preso(sp, Cm.projeta(pl, 'head', (.66, .50, 0)), 2.95, 4.9, -10, .62))
    if n == 'p3a': sp = Cm.rotulo('INGLATERRA, 1445'); return Cm.Junto(Cm.Camadas([(sp, 90 + sp.shape[1] / 2, 130, .35, 3.7, 'desliza', {})]))
    if n == 'p3c' and an: return Cm.Junto(Cm.Velocidade(.0, 3.6))
    if n == 'p4' and an: return Cm.Junto(Cm.Foco(t0 + 4.10, 5.70, .5, .50, .52, .56, 80, .80))
    if n == 'p5' and an: return Cm.Junto(Cm.Preso(Cm.gota(), Cm.projeta(pl, 'head', (.235, .19, .06), 1), t0 + 2.35, 4.55, -12, .80, 26.))
    return None
PLANOS = [p1, p2, p3a, p3b, p3c, p4, p5, p6]
if __name__ == '__main__':
    sd = '/home/claude/work/novo3d/' + ('anime' if D.ANIME['liga'] else 'filme'); os.makedirs(sd, exist_ok=True); qual = sys.argv[1]
    if qual == 'folha':
        T = m.Tela(640, 360, 4, 4096)
        for i in ([int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(PLANOS))):
            import time; t0 = time.time(); pl, _ = PLANOS[i](); t1 = time.time(); k = int(sys.argv[3]) if len(sys.argv) > 3 else 12; ims = [pl.desenha(T, t) for t in np.linspace(0, pl.dur - .05, k)]; o = np.vstack([np.hstack(ims[j:j + 4]) for j in range(0, k, 4)]); cv2.imwrite(f'{sd}/folha_{i}.jpg', o[..., ::-1]); print(i, PLANOS[i].__name__, 'dur', round(pl.dur, 2), 'prepara', round(t1 - t0, 1), 's; desenha', round((time.time() - t1) / k, 3), 's/quadro', flush=True)
    if qual == 'foto':   # foto <plano> <t1,t2,..> [w]
        W = int(sys.argv[4]) if len(sys.argv) > 4 else 1920; T = m.Tela(W, W * 9 // 16, 4, 4096); pl, _ = PLANOS[int(sys.argv[2])]()
        cm = camadas(int(sys.argv[2]), pl)
        for t in sys.argv[3].split(','): im = pl.desenha(T, float(t)); im = cm(im, float(t)) if cm else im; cv2.imwrite(f'{sd}/foto_{sys.argv[2]}_{t}.jpg', im[..., ::-1], [1, 93])
    if qual == 'tempos':
        o = []; T0 = 0
        for i, p in enumerate(PLANOS): pl, vz = p(); n = int(round(pl.dur * FPS)); a = pl.at[0] if pl.at else None; o.append(dict(nome=p.__name__, ini=T0 / FPS, n=n, voz=[list(v) for v in vz], pulos=[list(x) for x in getattr(a, 'pulos', [])], passos=[float(x[0]) for x in getattr(a, 'passos', [])])); T0 += n
        json.dump(o, open(f'{sd}/tempos.json', 'w'), indent=1); print('total', T0 / FPS, [(x['nome'], round(x['ini'], 2)) for x in o])
    if qual == 'render':   # render <plano,..> <fps> [w]
        fps = int(sys.argv[3]); W = int(sys.argv[4]) if len(sys.argv) > 4 else 1920
        for i in [int(x) for x in sys.argv[2].split(',')]: pl, _ = PLANOS[i](); pl.dur = int(round(pl.dur * FPS)) / FPS; D.filma(pl, f'{sd}/p_{W}_{fps}_{i}.mp4', fps, W, W * 9 // 16, pos=camadas(i, pl))
