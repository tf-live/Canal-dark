"""Cenas 3D do video da cheia: cada funcao devolve uma fonte de imagem (E3) para um plano."""
from fg import *
import usina as U, canion as Ca
from usina import une, move, revol, disco, poli, caixa, viga, tubo, g, M
KS = dict(ks=.30, grao=.010, vin=.13); fx = lambda v, t: v(t) if callable(v) else v
def C3(*k, treme=.18, freq=.5): return Cam(*k, treme=treme, freq=freq)
def usi(cam, hora='tarde', t_=0., extra=None, fps=30, **k):
    """plano da usina. k = argumentos de poe_usina, que podem ser funcoes do tempo"""
    def f(t, x): U.dia(t, fx(hora, x)); cam(t, x); U.poe_usina(t, x + t_, **{n: fx(v, x) for n, v in k.items()}); extra and extra(t, x)
    return E3(f, fps, **KS)
def can(cam, nivel, hora='tarde', t_=0., extra=None, sol=None, fps=30, **k):
    def f(t, x):
        U.dia(t, fx(hora, x)); sol and t.ceu(**sol) ; cam(t, x); Ca.poe_canion(t, x + t_, fx(nivel, x), **{n: fx(v, x) for n, v in k.items()}); extra and extra(t, x)
    return E3(f, fps, **KS)
MANSO = dict(sol=(.52, .42, .74), csol=(3.4, 2.75, 1.95), zen=(.14, .28, .60), hor=(.74, .76, .86), amb=(.24, .21, .17), fogd=5200., fogmax=.92, exp=.62)
# ---------------------------------------------------------------- pecas novas
AZC = M('caixa_dagua', (.02, .10, .34), .45, tipo=6); AGP = M('agua_piscina', (.02, .34, .52), .15, tipo=6); BRP = M('borda_piscina', (.62, .64, .62), .5, tipo=6); RAI = M('raia', (.70, .10, .05), .6, tipo=6); BARCO_ = M('barco', (.42, .30, .16), .8, tipo=6); BARCA = M('barco_azul', (.05, .16, .30), .7, tipo=6); PNEU = M('pneu', (.012, .012, .013), .8, tipo=6); FAR = M('farol', (1., .92, .75), 1, 0, 9., tipo=0); LAN = M('lanterna', (1., .05, .03), 1, 0, 5., tipo=0); JAN = M('janela_acesa', (1., .66, .30), 1, 0, 5.5, tipo=0)
CAR = [M(f'carro{i}', c, .28, .35, tipo=6) for i, c in enumerate(((.55, .55, .56), (.03, .03, .035), (.36, .03, .025), (.03, .09, .26), (.62, .60, .55), (.30, .32, .34)))]
def casa_caixa(): return une([Ca.casa(1), move(revol([(.001, 0), (.62, 0), (.80, 1.05), (.84, 1.05), (.84, 1.12)], 28, AZC), T(-1.2, 4.55, 0)), move(revol([(.90, 1.10), (.90, 1.18), (.5, 1.30), (.001, 1.34)], 28, AZC), T(-1.2, 4.55, 0)), *[caixa((-1.2 + a, 4.0, b), (.16, 1.2, .16), U.CONCC) for a in (-.55, .55) for b in (-.55, .55)], caixa((-1.2, 4.52, 0), (1.7, .10, 1.7), U.CONCC)])
def piscina():
    gs = [caixa((0, 0, 0), (51.6, 2.6, 26.6), BRP), caixa((0, .75, 0), (50, 1.4, 25), AGP)]; [gs.append(caixa((0, 1.5, -12.5 + 2.5 * k), (50, .16, .22), RAI if k % 2 else BRP)) for k in range(1, 10)]; return une(gs)
def carro(i, bus=False):
    c = CAR[i % 6]; w, l, h = (2.4, 10.5, 2.7) if bus else (1.75, 4.2, .72); gs = [caixa((0, .32 + h / 2, 0), (w, h, l), c)]
    if bus: gs += [caixa((0, 2.15, 0), (w + .04, .9, l - .8), Ca.VID_)]
    else: a = [(-.76, 1.02, 1.05), (.76, 1.02, 1.05), (.62, 1.48, .45), (-.62, 1.48, .45), (-.62, 1.48, -1.1), (.62, 1.48, -1.1), (.76, 1.02, -1.75), (-.76, 1.02, -1.75)]; v = np.array(a, float); gs += [poli(v[[0, 1, 2, 3]], Ca.VID_, (0, .6, .8)), poli(v[[3, 2, 5, 4]], c, (0, 1, 0)), poli(v[[4, 5, 6, 7]], Ca.VID_, (0, .7, -.7)), poli(v[[1, 6, 5, 2]], Ca.VID_, (.95, .3, 0)), poli(v[[0, 3, 4, 7]], Ca.VID_, (-.95, .3, 0))]
    for sx in (-1, 1):
        for z in (-l * .31, l * .31): gs.append(caixa((sx * (w / 2 - .08), .32, z), (.22, .62, .62), PNEU))
        gs += [caixa((sx * w * .36, .72, l / 2 + .02), (.34, .16, .06), FAR), caixa((sx * w * .38, .78, -l / 2 - .02), (.30, .16, .06), LAN)]
    return une(gs)
def barco():
    n = 15; z = np.linspace(-3.2, 3.2, n); w = .98 * np.sqrt(np.clip(1 - (np.maximum(z, 0) / 3.25) ** 2.6, 0, 1)) * np.interp(z, [-3.2, -2.6], [.86, 1]); gs = []
    for sg in (-1, 1):
        for a in range(n - 1): gs.append(poli([[sg * w[a], .55, z[a]], [sg * w[a + 1], .55 + .1 * max(z[a + 1], 0) / 3.2, z[a + 1]], [sg * w[a + 1] * .62, -.25, z[a + 1]], [sg * w[a] * .62, -.25, z[a]]], BARCA, (sg, -.3, .2)))
        for a in range(n - 1): gs.append(poli([[sg * w[a] * .93, .53, z[a]], [sg * w[a + 1] * .93, .53, z[a + 1]], [sg * w[a + 1] * .58, .02, z[a + 1]], [sg * w[a] * .58, .02, z[a]]], BARCO_, (-sg, .4, 0)))
    gs += [caixa((0, .0, -.2), (1.2, .06, 5.4), BARCO_), caixa((0, .30, -.2), (6., .20, .001), BARCA) if False else caixa((0, .30, -3.18), (1.7, .56, .08), BARCA)]; gs += [caixa((0, .34, zz), (1.62, .06, .30), BARCO_) for zz in (-1.7, .2, 1.5)]; return une(gs)
def bichos_barco():
    """silhuetas simples: anta, tamandua e um macaco na proa (de longe)"""
    PEB = M('pelo_escuro', (.045, .036, .030), .9, tipo=6); PEM = M('pelo_marrom', (.17, .085, .035), .9, tipo=6); E_ = lambda c, r, m_: move(revol([(math.sin(a), -math.cos(a)) for a in np.linspace(0, math.pi, 10)], 14, m_), T(*c) @ S(r)); gs = [E_((0, .62, .85), (.30, .30, .55), PEB), E_((.0, .80, 1.45), (.17, .18, .28), PEB), E_((0, .70, 1.72), (.08, .08, .14), PEB)]; gs += [viga((sx * .16, .1, .85 + dz), (sx * .16, .55, .85 + dz), .11, PEB) for sx in (-1, 1) for dz in (-.34, .34)]; gs += [E_((.0, .52, -.75), (.22, .24, .46), PEM), E_((0, .60, -.22), (.10, .11, .26), PEM), E_((0, .55, -1.35), (.10, .20, .36), PEM)]; gs += [E_((.30, .74, 2.35), (.11, .15, .11), PEM), E_((.30, .94, 2.38), (.09, .09, .09), PEM)]; return une(gs)
def copas_alagadas(n=1300, sem=8):
    q = np.random.default_rng(sem); pr = [U.arvore(1., s) for s in range(8)]; P, N_, A, TT = [], [], [], []; o = 0
    for i in range(n):
        x, z = q.uniform(-210, 210), 26 - 340 * q.random() ** .75
        if (abs(x - 4 - .10 * z) < 15 + .05 * abs(z) and z > -190) or (z > -34 and abs(x) < 30): continue
        r = q.uniform(2.2, 5.2); p, nn, a, t = pr[i % 8]; P.append(p * r + [x, -r * q.uniform(.0, .45), z]); N_.append(nn); A.append(a); TT.append(t + o); o += len(p)
    t = np.concatenate(TT); return np.concatenate(P), np.concatenate(N_), np.concatenate(A), t.astype(np.int32), np.full(len(t), U.COPA, np.int32)
CAIXOTE = M('caixote', (.30, .17, .07), .9, tipo=6); CAIXOTE2 = M('caixote2', (.40, .25, .11), .9, tipo=6)
def caixotes():
    gs = []
    for x, y, z, w in ((-.30, .05, .55, .62), (.36, .05, .70, .55), (.02, .05, -.55, .80), (-.05, .70, .60, .50)):
        gs.append(caixa((x, y + w * .5, z), (w * .9, w, w * .9), CAIXOTE))
        for k in range(4): gs += [caixa((x, y + w * (.12 + .25 * k), z), (w, w * .13, w), CAIXOTE2)]
        for sx in (-1, 1):
            for sz in (-1, 1): gs.append(caixa((x + sx * w * .47, y + w * .5, z + sz * w * .47), (w * .12, w * 1.02, w * .12), CAIXOTE2))
    return une(gs)
def poe_barco(t, x, z, giro, tt, gente=((0, -1.7, 1), (0, 2.0, 3)), caixas=True):
    B = T(x, .10 + .05 * math.sin(tt * 1.7 + x), z) @ R('y', giro) @ R('z', 1.4 * math.sin(tt * 1.3 + z)); t.poe(g('barco', barco), B); caixas and t.poe(g('caixotes', caixotes), B)
    for gx, gz, k in gente: a = math.radians(giro); Ca.gente(t, k, x + gx * math.cos(a) + gz * math.sin(a), .22 + .05 * math.sin(tt * 1.7 + x), z - gx * math.sin(a) + gz * math.cos(a), giro + (0 if gz > 0 else 8), .25 + .02 * math.sin(tt), anda=.18)
def lago_plano(esc=1.):
    xs = np.linspace(-900, 900, 60); zs = np.r_[-np.linspace(60, 2600, 50)[::-1], np.linspace(-56, 160, 30)]; return U.plano_agua(xs, zs, 0, U.LAGO, lambda X, Z: (X, Z, 0 * X + 1, 0 * X + .02))
# ---------------------------------------------------------------- casas na beira
@functools.lru_cache(None)
def lotes(n=34, y0=11.5, y1=27., lado=-1, z0=-90, z1=150, sem=5):
    q = np.random.default_rng(sem); o = []
    for _ in range(4000):
        z = q.uniform(z0, z1); y = y0 + (y1 - y0) * q.random(); us = np.linspace(96, 200, 240); h = Ca.relevo_c(Ca.eixo_c(z) + lado * us, np.full(240, z)); k = np.flatnonzero(h > y)
        if not len(k) or abs(z) < 16: continue
        x = float(Ca.eixo_c(z)) + lado * us[k[0]]
        if all(math.hypot(x - a, z - b) > 11.5 for a, _, b, *_ in o): o.append((x, float(Ca.relevo_c(np.array(x), np.array(z))) - .1, z, 90 * lado * -1 + q.uniform(-14, 14) , int(q.integers(0, 6)))); 
        if len(o) >= n: break
    return o
def poe_casas(t, noite=0., **k):
    for i, (x, y, z, gi, s) in enumerate(lotes(**k)):
        A = T(x, y, z) @ R('y', gi); t.poe(g(f'casa{s}', functools.partial(Ca.casa, s)), A)
        if noite and i % 3 != 1: t.poe(g('acesa', lambda: une([caixa((-1.7, 1.5, sg * 3.62), (1.25, 1.05, .10), JAN) for sg in (-1, 1)] + [caixa((sg * 4.6, 1.5, 0), (.10, 1.0, 1.3), JAN) for sg in (-1, 1)])), A)
def luzes_usina(t, x):
    """noite: fio de luz na crista e na casa de forca"""
    t.poe(g('luzes_u', lambda: une([caixa((a, 127.5, 9), (1.6, 1.6, 1.6), U.LUZ) for a in np.arange(-520, 521, 26)] + [caixa((a, 52.5, 155), (1.6, 1.6, 1.6), U.LUZ) for a in np.arange(-470, 471, 34)] + [caixa((a, 134, 8), (1.8, 1.8, 1.8), U.LUZ) for a in np.arange(-1070, -725, 25.5)])), semsombra=1)
# ---------------------------------------------------------------- planos do gancho
def c_povo(q):
    cam = C3((0, (-15, -1.2, 30), (-1, -2.9, 0), 33), (q.dur + .1, (-8, -1.6, 27), (4, -2.9, 0), 31)); gen = [(-9 + 2.3 * i + .7 * math.sin(i * 2.1), 6.2 + 2.6 * math.sin(i * 1.7), i) for i in range(8)]
    def ex(t, x):
        for a, z, i in gen: xx = a + 1.22 * x; t.luzes; Ca.gente(t, i, xx, float(Ca.leito(np.array(xx), np.array(z))) + .05, z, 90 + 5 * math.sin(i), .86 * x + i * .37)
    return can(cam, -8., extra=ex, sol=MANSO, perto=True, barro=.2, sombra=(0, -4, 0), raio=80)
ABERTA = lambda d, k=0.: C3((0, (92, 74, 300), (0, 10, -30), 44), (d + .1, (70, 66, 268), (0, 12, -30), 43))
def povo_longe(t, x):
    for i in range(26): z = 52 + 34 * math.sin(i * 2.3) + 10 * math.sin(i * .7); xx = -60 + 5.4 * i + 1.2 * x * (1 if i % 5 else .8); t.poe(g(f'longe{i % 6}', functools.partial(lambda k: une([v for v in (Ca._pes(k)['tr'], move(Ca._pes(k)['coxa'], T(.09, .9, 0) @ R('x', 16)), move(Ca._pes(k)['coxa'], T(-.09, .9, 0) @ R('x', -16)), move(Ca._pes(k)['perna'], T(.09, .47, -.12) @ R('x', 22)), move(Ca._pes(k)['perna'], T(-.09, .47, .12) @ R('x', -8)))]), i % 6)), T(xx, max(float(Ca.leito(np.array(xx), np.array(z))), -8.) + .05, z) @ R('y', 90) @ S(1.9))
def c_predio(q, T_sobe):
    a, b = T_sobe; niv = lambda x: -7.8 + 29.3 * sv(a, b, x); cam = C3((0, (-46, 13, 76), (-2, 5, -6), 44), (a + .55 * (b - a), (-42, 24, 73), (-2, 8, -6), 43), (q.dur + .1, (-38, 34, 68), (-2, 13, -6), 42))
    return can(cam, niv, extra=lambda t, x: t.poe(g('predio', Ca.predio), T(0, -7.6, -8) @ R('y', -24)), sol=MANSO, com_ponte=False, barro=lambda x: .3 + .5 * sv(a, b, x), perto=True, sombra=(0, 4, 0), raio=150)
def c_piscinas(q, bate, cam=None, k0=-1):
    """doze piscinas caem no lago a cada segundo; a primeira turma bate na agua no tempo `bate`"""
    r = np.random.default_rng(3); jx, gi = r.uniform(-6, 6, (99, 12)), r.uniform(-24, 24, (99, 12)); cam = cam or C3((0, (-150, 285, -560), (-60, 128, -150), 44), (q.dur + .1, (-130, 262, -520), (-60, 130, -150), 43))
    def ex(t, x):
        for k in range(k0, int(q.dur) + 3):
            tb = bate + k; d = tb - x
            if d > 1.6 or d < -1.6: continue
            for i in range(12):
                X, Z = -265 + 82 * (i % 6) + jx[k, i] + 30 * (i // 6), -150 - 78 * (i // 6); de = (i * 7 % 12) * .022
                if d + de > 0: y = 121 + 165 * (d + de) + 55 * (d + de) ** 2; t.poe(g('pisc', piscina), T(X, y, Z) @ R('x', -40 * min(1, d + de)) @ R('z', gi[k, i] * min(1, d + de)))
                else:
                    u = min(1., -(d + de) / 1.5); n = 12; an = np.linspace(0, 6.28, n, endpoint=False) + i; ra = 20 + 34 * u; al = .36 * (1 - u) ** 1.3; t.tufos.append(np.c_[X + ra * np.cos(an) * 1.3, 122 + 46 * (u * 2.2) * (1.15 - u) * (.5 + .5 * np.sin(an * 3 + i) ** 2), Z + ra * np.sin(an) * .8, np.full(n, 13 + 20 * u), an, np.full(n, al), np.tile([.93, .94, .95], (n, 1)), np.zeros(n), (np.arange(n) + i) % 24, np.ones(n)])
    return usi(cam, extra=ex, nev=.6, sombra=(-60, 120, -190), raio=420)
if __name__ == '__main__':
    class QQ: dur = 4.
    RES[:] = [960, 540]; q = QQ(); tl = {}
    F = dict(povo=(c_povo(q), 2.), larga=(can(ABERTA(4.), -8., extra=povo_longe, sol=MANSO, barro=.2), 2.), predio=(c_predio(q, (.3, 3.)), 1.4), predio2=(c_predio(q, (.3, 3.)), 3.),
      casas=(can(C3((0, (-48, 40, 108), (-122, 19, 34), 40)), 21.67, vila=True, extra=lambda t, x: poe_casas(t), sombra=(-110, 15, 20), raio=170), 1.), noite=(can(C3((0, (-30, 26, 110), (-118, 20, 20), 40)), 14., hora='noite', vila=True, extra=lambda t, x: poe_casas(t, 1.), sombra=(-110, 15, 20), raio=170), 1.),
      caixa=(can(C3((0, (-112, 33, 70), (-126, 29.3, 40), 30)), 14., extra=lambda t, x: t.poe(g('casacx', casa_caixa), T(-126, 26, 40) @ R('y', 60)), sol=MANSO, sombra=(-126, 26, 40), raio=60), 1.),
      barco=(E3(lambda t, x: (U.dia(t, 'ocaso'), t.camera((-7, 3.2, 13), (1, .9, -6), 36), t.poe(g('lagoP', lago_plano), None, {0: .5, 1: .05, 3: .45, 4: 1.}, 1), t.poe(g('copasA', copas_alagadas)), poe_barco(t, 1.5, -2, 28, x), poe_barco(t, -7, -26, 14, x, ((0, -1.7, 2),)), poe_barco(t, 9, -44, 20, x, ((0, -1.7, 5),)), t.sombra((0, 0, -8), 60)), 30, **KS), 1.),
      noiteU=(usi(C3((0, (420, 210, 1050), (-420, 60, 200), 44)), 'noite', extra=luzes_usina, vaz=(0, 0, 0)), 1.), pisc=(c_piscinas(q, 0.), 1.35))
    ims = []
    for n, (s, t) in F.items(): h = time.time(); im = s(t); print(n, round(time.time() - h, 2)); ims.append(cv2.resize(im, (960, 540))[..., ::-1].copy()); cv2.putText(ims[-1], n, (8, 24), 0, .8, (0, 255, 255), 2)
    while len(ims) % 3: ims.append(ims[0] * 0)
    cv2.imwrite('/tmp/ce.jpg', np.vstack([np.hstack(ims[i:i + 3]) for i in range(0, len(ims), 3)]), [1, 88])
