"""Cenas do voo 16 (recriacao nossa em 3D). Cada cena e uma funcao f(tela, t, ...) que deixa a tela pronta para desenhar."""
import math, os, sys, functools, datetime as dt
import numpy as np, cv2
import espaco as E, palcos as Pa, modelos as Mo
from espaco import T, R, S, mix, suave, un
sys.path.insert(0, '/home/claude/work/starship')
import orbita as Or
MID = '/home/claude/work/starship/midia'
YB = 17.6                       # altura do foguete na mesa
RAIL = 127.0                    # altura do trilho dos bracos na captura (de verdade e quase no topo da torre: a ponta da nave empata com o alto dela)
DR = RAIL - 103.                # as cameras foram marcadas com o trilho em 103 m; sobe() acerta
Y_SH = RAIL - 63.0 + .25        # base do Super Heavy pendurado (as grades apoiam no trilho)
Y_NV = RAIL - 38.35             # base da nave pendurada (os pinos apoiam no trilho)
sn, cs = math.sin, math.cos
def lp(a, b, x): return min(1., max(0., (x - a) / (b - a)))
def sv(a, b, x): x = lp(a, b, x); return x * x * (3 - 2 * x)
def rampa(x, *p):
    """interpola liso entre pontos (x, y)"""
    xs = [q[0] for q in p]; ys = [np.asarray(q[1], float) for q in p]
    if x <= xs[0]: return ys[0]
    if x >= xs[-1]: return ys[-1]
    i = int(np.searchsorted(xs, x, 'right')) - 1; return ys[i] + (ys[i + 1] - ys[i]) * sv(xs[i], xs[i + 1], x)
class Cam:
    """caminho de camera: chaves (t, olho, alvo, fov[, rolo]); passa liso por todas"""
    def __init__(s, *k, treme=0., freq=1.1, sem=1):
        s.t = np.array([q[0] for q in k], float); s.v = np.array([list(q[1]) + list(q[2]) + [q[3], q[4] if len(q) > 4 else 0.] for q in k], float); s.tr, s.fr, s.sem = treme, freq, sem
        n = len(k); s.m = np.zeros_like(s.v)
        if n > 1:
            d = np.diff(s.v, axis=0) / np.diff(s.t)[:, None]; s.m[0], s.m[-1] = d[0], d[-1]
            for i in range(1, n - 1): h0, h1 = s.t[i] - s.t[i - 1], s.t[i + 1] - s.t[i]; s.m[i] = (d[i - 1] * h1 + d[i] * h0) / (h0 + h1)
    def sobe(s, dr):
        """a mesma camera, com as partes altas subindo junto com os bracos da torre"""
        q = Cam(*[(t, (v[0], v[1] + dr * min(1., max(0., (v[1] - 6) / 64)), v[2]), (v[3], v[4] + dr * min(1., max(0., v[4] / 80)), v[5]), v[6], v[7]) for t, v in zip(s.t, s.v)], treme=s.tr, freq=s.fr, sem=s.sem); return q
    def __call__(s, tela, t, tremor=0.):
        n = len(s.t); i = min(max(int(np.searchsorted(s.t, t, 'right')) - 1, 0), max(n - 2, 0))
        if n == 1: v = s.v[0].copy()
        else: h = s.t[i + 1] - s.t[i]; u = (t - s.t[i]) / h; u2, u3 = u * u, u * u * u; v = (2 * u3 - 3 * u2 + 1) * s.v[i] + (u3 - 2 * u2 + u) * h * s.m[i] + (-2 * u3 + 3 * u2) * s.v[i + 1] + (u3 - u2) * h * s.m[i + 1]
        o, a, fov, ro = v[:3], v[3:6], v[6], v[7]; k = s.tr + tremor
        if k:
            q = lambda f, p: (sn(t * f * s.fr * 6.28 + p + s.sem) + .5 * sn(t * f * 2.3 * s.fr * 6.28 + p * 2.1)) / 1.5; d = np.linalg.norm(a - o); a = a + d * k * .01 * np.array([q(.9, 0), q(1.1, 2.), q(.8, 4.)]); ro += k * .5 * q(.7, 1.)
        tela.camera(o, a, fov, ro)
TARDE = dict(sol=(-.635, .438, .635), csol=(3.45, 2.95, 2.35), zen=(.12, .28, .70), hor=(.58, .75, .98), amb=(.33, .30, .25), exp=.62)      # decolagem: 15h14 no Texas
MEIODIA = dict(sol=(-.297, .609, .735), csol=(3.35, 3.05, 2.65), zen=(.14, .32, .74), hor=(.66, .80, .98), amb=(.36, .35, .29), exp=.58)   # captura da nave: 13h46 no Texas
AMANHECE = dict(sol=(.90, .10, .42), csol=(3.2, 1.75, .85), zen=(.12, .20, .44), hor=(.95, .60, .42), amb=(.20, .17, .16), exp=.72)
def dia(t, luz=TARDE, nuv=(2600, 9000, .36, .22, 0, 0, .85, 14000, .42, 9000, 0, 0), chao=True, **k):
    t.zera(); t.ceu(**{**luz, **k}); t.q.nuv[:] = nuv
    if chao: Pa.chao(t)
# ------------------------------------------------------------------ fogo
def fogo_sh(t, M, forca=1., n=33, solo=0., longe=False, temp=0.):
    """jato do Super Heavy: M leva o eixo do foguete; n = motores acesos"""
    s = t.tempo; fl = 1 + .05 * sn(s * 41) + .04 * sn(s * 67 + 1); o = (M @ np.array([0, .1, 0, 1.]))[:3]; d = -(M[:3, 1]); q = (n / 33) ** .5; r0 = {33: 4.2, 13: 2.75, 12: 2.7, 5: 1.7, 3: 1.25}.get(n, 4.2 * q); L = 100 * q ** 1.25 * forca ** .5
    t.pluma(o, d, r0, .030, L, 8.5 * forca * fl, (1., .87, .64), (1., .47, .18), r0 * 2.7, .55, 9 * q + 2, 9, .13, .50); t.pluma(o, d, r0 * 1.3, .085, L * 1.55, 1.5 * forca * fl, (1., .60, .30), (1., .34, .12), nesc=14 * q + 3, vel=6, sem=.41, ruido=.95)
    p = o + d * r0 * 5; t.luz(p, np.array([26, 14, 6.]) * forca * fl * q, 24 * q + 4, .10); t.luz(o + d * r0 * 13, np.array([17, 8.5, 3.3]) * forca * fl * q, 30 * q + 4, .10)
def fogo_nave(t, M, n=3, forca=1., vac=False):
    s = t.tempo; fl = 1 + .05 * sn(s * 43) + .04 * sn(s * 71 + 1); d = -(M[:3, 1]); q = (n / 3) ** .5
    if not vac: o = (M @ np.array([0, .6, 0, 1.]))[:3]; t.pluma(o, d, 1.25 * q, .030, 34 * q * forca ** .5, 8.5 * forca * fl, (1., .88, .68), (1., .48, .20), 3.6, .7, 4.2, 9, .2, .5, frio=.35); t.pluma(o, d, 1.7 * q, .085, 52 * q, 1.4 * forca * fl, (1., .6, .32), (1., .34, .13), nesc=6, vel=6, sem=.7, ruido=.95); t.luz(o + d * 7, np.array([20, 11, 5.]) * forca * fl * q, 12, .10)
def fogo_vacuo(t, o, d, r0=1.1, forca=1., comp=60., abre=.42, cor=((.80, .86, 1.), (.42, .50, .95))):
    """jato no vacuo: abre em leque, azulado e transparente"""
    t.pluma(o, d, r0, .10, comp * .22, 7. * forca, (1., .93, .84), (.95, .66, .50), nesc=5, vel=5, ruido=.25, frio=.5); t.pluma(o, d, r0 * 1.5, abre, comp, .42 * forca, cor[0], cor[1], nesc=18, vel=2., sem=.3, ruido=.35, chato=.8)
# ------------------------------------------------------------------ fumaca sem estado (qualquer instante pode ser desenhado sozinho)
def _r(sem, n): return np.random.default_rng(sem), n
def fumaca_base(t, seg, n=1100, dur=9., sem=11, forca=1., quente=1.):
    """vapor que sai pelos dois lados da vala da base; seg = segundos desde a ignicao"""
    g, n = _r(sem, n); tb = np.sort(g.uniform(0, 1, n) ** 1.15 * dur); la = g.integers(0, 2, n) * 2 - 1; an = g.normal(0, .46, n); v = g.uniform(34, 88, n) * forca; k = g.uniform(.42, .8, n); up = g.gamma(2., 1.25, n); r0 = g.uniform(1.6, 4.4, n); gr = g.uniform(2.4, 5.8, n); rot = g.uniform(0, 6.28, n); vr = g.uniform(-.3, .3, n); sp = g.integers(0, 24, n); jx, jy, jz = g.normal(0, 3, n), g.uniform(0, 5, n), g.normal(0, 3, n)
    a = seg - tb; viv = a > 0; a = np.maximum(a, 0); d = v * (1 - np.exp(-k * a)) / k; x = np.sin(an) * d + jx; z = la * (13 + np.cos(an) * d) + jz; y = 3 + up * a + .30 * a ** 1.65 + jy; r = r0 + gr * np.sqrt(a) * 1.25; al = np.clip(a / .30, 0, 1) * np.exp(-np.maximum(a - 7, 0) / 15) * .93
    c = mix(np.array([.95, .935, .91]), np.array([.80, .735, .65]), np.exp(-y / 11)[:, None] * .75); cal = np.exp(-a / .5) * 1.5 * quente; o = np.c_[x, np.maximum(y, r * .5), z, r, rot + vr * a, al * viv, c, cal, sp, np.ones(n)]; t.tufos.append(o[viv])
def fumaca_mesa(t, seg, n=260, sem=5, dur=8.):
    """vapor e poeira subindo em volta da mesa e do pe da torre"""
    g, n = _r(sem, n); tb = g.uniform(0, dur, n); a = seg - tb; viv = a > 0; a = np.maximum(a, 0); an = g.uniform(0, 6.28, n); v = g.uniform(5, 19, n); d = 7 + v * (1 - np.exp(-.6 * a)) / .6; r = g.uniform(1.5, 3.6, n) + g.uniform(1.8, 4.2, n) * np.sqrt(a); y = 13 + g.uniform(0, 5, n) + g.uniform(1., 5.5, n) * a; al = np.clip(a / .3, 0, 1) * np.exp(-a / 7) * .8; t.tufos.append(np.c_[np.cos(an) * d, y, np.sin(an) * d, r, g.uniform(0, 6.28, n) + a * .2, al * viv, np.tile([.93, .92, .90], (n, 1)), np.exp(-a / .4) * 1.2, g.integers(0, 24, n), np.ones(n)][viv])
def poeira_captura(t, seg, pos=(0, 0, 0), n=520, forca=1., sem=21, dur=11., alt=20., cor=((.90, .885, .86), (.74, .67, .575)), quente=.9, fraca=1.):
    """poeira e vapor que o jato levanta quando chega perto do chao; seg = segundos desde que o jato tocou a base"""
    g, n = _r(sem, int(n * 1.7)); tb = g.uniform(0, dur, n); a = seg - tb; viv = a > 0; a = np.maximum(a, 0); an = g.uniform(0, 6.28, n); peq = g.random(n) < .48; v = g.uniform(14, 44, n) * forca * np.where(peq, 1.16, 1.); k = g.uniform(.5, .95, n); d = 6 + v * (1 - np.exp(-k * a)) / k; lobo = .80 + .30 * np.sin(an * 3 + 1.3) + .16 * np.sin(an * 7 + .4); d = d * lobo; r = np.where(peq, .5, 1.) * (g.uniform(2., 4.6, n) + g.uniform(2.4, 5.6, n) * np.sqrt(a)); y = alt * g.uniform(.05, 1., n) * np.where(peq, 1.12, 1.) + np.minimum(g.gamma(2., 1.4, n), 5.2) * a + .20 * a ** 1.6; al = fraca * np.clip(a / .35, 0, 1) * np.exp(-np.maximum(a - 5, 0) / 9) * np.where(peq, .62, .85) * math.exp(-max(0., seg - dur - .3) / 2.4); c = mix(np.array(cor[0]), np.array(cor[1]), np.exp(-y / 16)[:, None]); t.tufos.append(np.c_[pos[0] + np.cos(an) * d, np.maximum(y, r * .45), pos[2] + np.sin(an) * d, r, g.uniform(0, 6.28, n) + a * g.uniform(-.3, .3, n), al * viv, c, np.exp(-a / .45) * quente, g.integers(0, 24, n), np.ones(n)][viv])
def rastro(t, pts, r0, r1, al=.6, cor=(.93, .93, .95), sem=9, calor0=1.2, passo=1., esp=.35):
    """rastro de fumaca por uma lista de pontos (do mais novo ao mais velho)"""
    P_ = np.asarray(pts, float); n = len(P_); u = np.linspace(0, 1, n); g = np.random.default_rng(sem); r = r0 + (r1 - r0) * u ** .7; j = g.normal(0, 1, (n, 3)) * (r * esp)[:, None]; t.tufos.append(np.c_[P_ + j, r, g.uniform(0, 6.28, n), al * (1 - u) ** .8, np.tile(cor, (n, 1)), calor0 * np.exp(-u * 26), g.integers(0, 24, n), np.ones(n)])
@functools.lru_cache(None)
def campo_nuvens(sem=3, n=60, raio=5200, alt=1300, tam=(180, 520), buraco=0.):
    """cumulos espalhados: cada um e um monte de tufos com a base chata e o topo em couve-flor"""
    g = np.random.default_rng(sem); o = []
    for _ in range(n):
        a, d = g.uniform(0, 6.28), raio * math.sqrt(g.uniform(buraco ** 2, 1)); c = np.array([cs(a) * d, alt * g.uniform(.88, 1.14), sn(a) * d]); s = g.uniform(*tam); m = int(34 + 40 * g.random()); torres = [(g.normal(0, .55), g.normal(0, .42), g.uniform(.35, 1.)) for _k in range(4)]
        for _k in range(m): tx, tz, th = torres[g.integers(4)]; h = g.random() ** 1.5 * th; w = (1 - h * .75); e = np.array([tx + g.normal(0, .30) * w, h * .85, tz + g.normal(0, .26) * w]) * s; r = s * g.uniform(.26, .44) * (1 - .45 * h); o.append([*(c + e), r, g.uniform(0, 6.28), .80, .97, .97, .98, 0, g.integers(24), 1.])
    return np.array(o)
# ------------------------------------------------------------------ Terra
_tx = {}
def terra_tex(t):
    if not _tx:
        def le(*nomes, larg=None, cinza=False):
            for a in nomes:
                if a and os.path.exists(a): im = cv2.imread(a, cv2.IMREAD_GRAYSCALE if cinza else cv2.IMREAD_COLOR); im = im if larg is None or im.shape[1] <= larg else cv2.resize(im, (larg, larg // 2), interpolation=cv2.INTER_AREA); return im if cinza else im[..., ::-1]
            return None
        bm = '/tmp/bm/x/mpl_toolkits/basemap_data/bmng.jpg'; d = le(f'{MID}/terra_dia.jpg', bm, larg=10800); _tx['dia'] = E.textura(d); n = le(f'{MID}/terra_noite.jpg', larg=13500); _tx['noite'] = E.textura(n) if n is not None else -1; c = le(f'{MID}/terra_nuvens.jpg', larg=8192, cinza=True); _tx['nuv'] = E.textura(c) if c is not None else -1
        bd, bn = le(f'{MID}/brasil_dia.jpg'), le(f'{MID}/brasil_noite.jpg'); _tx['bd'] = E.textura(bd) if bd is not None else -1; _tx['bn'] = E.textura(bn) if bn is not None else -1
    q = t.q; q.ttex[:] = [_tx['dia'], _tx['noite'], _tx['nuv'], _tx['bd'], _tx['bn'], -1, -1, -1]; q.trec[:] = [-50.4, 0., -19.8, -27., 0, 0, 0, 0]  # recorte: -90+90*.44 .. -90+90*.78 ; 0 .. -90*.30
RT = 6378137.
def sol_fixo(quando):
    """direcao do Sol no referencial preso a Terra"""
    n = (quando - dt.datetime(2000, 1, 1, 12, tzinfo=dt.timezone.utc)).total_seconds() / 86400; L_ = math.radians((280.46 + .9856474 * n) % 360); g = math.radians((357.528 + .9856003 * n) % 360); lam = L_ + math.radians(1.915 * sn(g) + .02 * sn(2 * g)); eps = math.radians(23.439 - 4e-7 * n); ra = math.atan2(cs(eps) * sn(lam), cs(lam)); dec = math.asin(sn(eps) * sn(lam)); gm = math.radians((280.46061837 + 360.98564736629 * n) % 360); lo = ra - gm; return np.array([cs(dec) * cs(lo), cs(dec) * sn(lo), sn(dec)])
def base_local(lat, lon, rumo):
    """matriz local (x = para onde anda, y = para cima, z = direita) -> fixo na Terra"""
    f, l, a = map(math.radians, (lat, lon, rumo)); e = np.array([-sn(l), cs(l), 0]); n = np.array([-sn(f) * cs(l), -sn(f) * sn(l), cs(f)]); u = np.array([cs(f) * cs(l), cs(f) * sn(l), sn(f)]); x = sn(a) * e + cs(a) * n; return np.c_[x, u, np.cross(x, u)]
def espaco(t, lat, lon, rumo, alt, sol=None, quando=None, csol=(3.6, 3.45, 3.25), exp=.60, noite=1., atm=1., giro_nuv=.0, estrela=1.):
    """nave no ponto (0,0,0) local; Terra embaixo"""
    t.zera(); M = base_local(lat, lon, rumo); s = np.array(sol, float) if sol is not None else M.T @ sol_fixo(quando); t.ceu(sol=s, csol=csol, zen=(.02, .03, .05), hor=(.05, .07, .1), amb=(.1, .14, .2), fogd=0, exp=exp); q = t.q; q.fundo = 1; q.terra[:] = [0, -(RT + alt), 0, RT] + list(M.ravel()) + [giro_nuv, noite, atm]; q.estrela = estrela; terra_tex(t); return s
def na_orbita(seg):
    """(lat, lon, rumo) da nave seg segundos depois da decolagem, pela conta da orbita"""
    p = Or.trilha(True); la, lo = p([seg - 1, seg + 1]); a = math.radians((la[0] + la[1]) / 2); dl = (lo[1] - lo[0] + 180) % 360 - 180; return float(la.mean()), float((lo[0] + dl / 2 + 180) % 360 - 180), math.degrees(math.atan2(dl * cs(a), la[1] - la[0]))
T0 = Or.T0
# ------------------------------------------------------------------ reentrada: ar esmagado que vira fogo
def plasma(t, M, vento, forca=1., cauda=1.):
    """vento = para onde o ar passa (contrario da velocidade)"""
    v = un(vento); s = t.tempo; ax = M[:3, 1]; b = M[:3, 0]; p = lambda x, y, z: (M @ np.array([x, y, z, 1.]))[:3]
    lado = un(np.cross(ax, v)); 
    for k, y in enumerate((3, 11, 20, 29, 38, 46)): # lingua de fogo que escorre da barriga para tras
        r = float(Mo.ogiva(max(y, Mo.YO))) if y > Mo.YO else Mo.RB; fl = 1 + .18 * sn(s * (13 + k * 2.3) + k * 1.9)
        t.pluma(p(r * .6, y, 0) - v * 2.2, v, r * 1.12, .055, 30 * cauda, .80 * forca * fl, (1., .66, .40), (1., .27, .30), nesc=7, vel=5.2, sem=.13 * k, ruido=.8, chato=1.25)
    for k, (y, sg) in enumerate(((8, 1), (8, -1), (30, 1), (30, -1), (47, 0))): t.pluma(p(1., y, sg * 4.6) - v * 1., un(v + lado * .10 * sg), 5.2, .085, 78 * cauda, .20 * forca, (.98, .42, .62), (.52, .24, .95), nesc=15, vel=4.2, sem=.31 + .17 * k, ruido=1.05, chato=1.)
    for y in (6, 25, 44): t.luz(p(9, y, 0), np.array([5., 1.9, 1.5]) * forca, 9, .1)
# ------------------------------------------------------------------ descida e captura
def _integra(vel, t0, dt_=.02):
    ts = np.arange(t0, 1e-6 + dt_, dt_); v = np.array([float(rampa(x, *vel)) for x in ts]); h = np.cumsum(v[::-1])[::-1] * dt_; return ts, h - h[-1]
_tn, _hn = _integra([(-60, 82), (-18, 78), (-15.5, 70), (-9, 27), (-5, 9), (-2, 3.2), (-.4, 1.2), (0, 0)], -60)
_tb, _hb = _integra([(-60, 395), (-25, 330), (-13, 125), (-7.5, 42), (-4, 12), (-1.5, 4.5), (-.3, 1.2), (0, 0)], -60)
def assenta(tau, q=.45): return 0. if tau < 0 else -q * (1 - math.exp(-tau * 5) * math.cos(tau * 9))
def nave_cai(tau):
    """tau = segundos ate a captura (negativo antes). Devolve matriz, motores acesos, abas"""
    h = float(np.interp(tau, _tn, _hn)) + assenta(tau); th = float(rampa(tau, (-60, -84), (-17.6, -86), (-15.2, -52), (-13.0, 9), (-11.2, 13), (-8.8, -5), (-6.4, 2.2), (-4.4, 0.), (0, 0))) + (1.3 * sn(tau * 1.7) if tau < -18 else 0); x = float(rampa(tau, (-60, 330), (-18, 196), (-13, 92), (-9, 26), (-5, 4), (-2.4, 0), (0, 0))); z = float(rampa(tau, (-60, 60), (-18, 26), (-9, 7), (-4, 0), (0, 0)))
    n = 0 if tau < -18.05 or tau > .05 else 3 if tau < -8 else 2 if tau < -1 else 1; cm = np.array([x, Y_NV + 20 + h, z]); M = T(*cm) @ R('z', th) @ T(0, -20, 0); w = 6 * sn(tau * 2.3); ab = (32 + w, 32 - w, 30 - w, 30 + w) if tau < -17.5 else [float(rampa(tau, (-17.5, 32), (-15, 78), (-8, 8 + 60)))] * 4; return M, n, ab
def booster_cai(tau):
    h = float(np.interp(tau, _tb, _hb)) + assenta(tau); x = float(rampa(tau, (-60, 420), (-25, 210), (-14, 96), (-8, 30), (-4.2, 6), (-1.8, 0), (0, 0))); z = float(rampa(tau, (-60, 130), (-25, 70), (-12, 24), (-6, 4), (-2, 0), (0, 0))); th = float(rampa(tau, (-60, -9), (-25, -11), (-14, 8), (-9, 9.5), (-5.5, -4), (-3, 1), (-1.4, 0), (0, 0))); tz = float(rampa(tau, (-60, 4), (-20, 5), (-10, -3), (-4, 0), (0, 0))); n = 0 if tau < -25 or tau > .05 else 12 if tau < -13 else 5 if tau < -7 else 3; return T(x, Y_SH + h, z) @ R('z', th) @ R('x', tz), n
def acesos(n):
    g = np.zeros(33); 
    if n == 33: g[:] = 1
    elif n == 13: g[:13] = 1
    elif n == 12: g[1:13] = 1
    elif n == 5: g[[1, 2, 3, 6, 9]] = 1      # um dos tres do meio falhou: quem segura sao os vizinhos
    elif n == 3: g[[1, 2, 5]] = 1
    return g
def fecha(tau, aberto=27.): return float(rampa(tau, (-9, aberto), (-3.6, 11.), (-1.3, 3.2), (-.15, .4), (0, 0)))
def cena_captura_nave(t, tau, luz=MEIODIA, nuv=(1900, 7000, .40, .20, 0, 0, .9, 14000, .35, 9000, 0, 0), tq=1, poeira=True, **k):
    dia(t, luz, nuv, **k); t.tempo = tau + 60; M, n, ab = nave_cai(tau); Pa.base(t, tq); a = fecha(tau); vb = .5 * math.exp(-max(tau, 0) * 3) * sn(tau * 22) if tau > 0 else 0; Pa.torre(t, y=RAIL + assenta(tau, .25), abre=(a + vb, a - vb), braco_nave=95); Pa.nave(t, M, sl=[1.] * n + [0.] * (3 - n), abas=ab, fuligem=.55, calor=0.)
    if n: fogo_nave(t, M, n, 1.)
    if poeira and tau > -5.5: poeira_captura(t, tau + 5.5, n=70, forca=.62, alt=3.5, dur=5.5, fraca=.42, cor=((.86, .83, .78), (.72, .65, .55)), quente=.0)   # la no alto da torre, quase nao levanta poeira
    if tau > 0: # chaminhas que sobram e vapor
        o = (M @ np.array([.8, .5, .8, 1.]))[:3]; q = math.exp(-tau / 4.); t.pluma(o, (0.2, 1, .1), .7, .08, 7, 1.0 * q, (1., .7, .35), (1., .35, .1), nesc=2.4, vel=1.6, ruido=1.); rastro(t, [o + np.array([-2. - 1.2 * i, 2 + i * 2.0, .5 * i]) for i in range(16)], 1., 6, .28 * lp(0, 1.5, tau), (.92, .92, .93), calor0=.1)
    c = (M @ np.array([0, 26, 0, 1.]))[:3]; t.sombra(mix((-8, 92, 0), c, .55 if tau > -14 else 1.), 112 if tau > -9 else 96 + np.linalg.norm(c - np.array([-8, 92, 0])) * .35); return M, n
def cena_captura_sh(t, tau, luz=TARDE, nuv=(2600, 9000, .36, .22, 0, 0, .85, 14000, .42, 9000, 0, 0), tq=1, poeira=True, fogo=1., **k):
    dia(t, luz, nuv, **k); t.tempo = tau + 60; M, n = booster_cai(tau); Pa.base(t, tq); a = fecha(tau); vb = .5 * math.exp(-max(tau, 0) * 3) * sn(tau * 22) if tau > 0 else 0; Pa.torre(t, y=RAIL + assenta(tau, .25), abre=(a + vb, a - vb), braco_nave=95); Pa.super_heavy(t, M, acesos(n), fuligem=.95, calor=.35 * math.exp(-max(tau, 0) / 5) if tau > -26 else .1)
    if n: fogo_sh(t, M, fogo, n)
    if poeira and tau > -8.5: poeira_captura(t, tau + 8.5, n=620, forca=1.15, alt=22, dur=10.5)
    if tau > -.3:
        o = (M @ np.array([2.6, 2.2, 1.6, 1.]))[:3]; q = math.exp(-max(tau, 0) / 5.); t.pluma(o, (0.25, 1, .1), 1.1, .09, 11, 1.2 * q, (1., .72, .36), (1., .35, .1), nesc=3, vel=1.5, ruido=1.); rastro(t, [o + np.array([-2. - 1.6 * i, 2 + i * 2.4, .6 * i]) for i in range(18)], 1.4, 8, .3 * lp(0, 1.5, tau), (.90, .89, .88), calor0=.2)
    c = (M @ np.array([0, 36, 0, 1.]))[:3]; t.sombra(mix((-8, 92, 0), c, .5 if tau > -10 else 1.), 118 if tau > -8 else 100 + np.linalg.norm(c - np.array([-8, 92, 0])) * .3); return M, n
