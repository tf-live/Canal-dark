"""Itaipu em 3D: barragem, casa de forca, vertedouro, lago, canion do Rio Parana. Y = altitude - 100 m; +z = rio abaixo (sul), +x = margem brasileira."""
import os, sys, math, functools, numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ]
import espaco as E
from espaco import T, R, S, mix, suave, un
_e2 = os.path.join(AQ, '..', 'espaco'); _e2 in sys.path or sys.path.append(_e2)
from modelos import une, move, revol, disco, poli, caixa, viga, tubo
M = E.material
TERRA = M('terreno', (1, 1, 1), .92, tipo=8); COPA = M('copa', (1, 1, 1), .85, tipo=11); RIO = M('rio', (.030, .062, .052), .1, tipo=7); LAGO = M('lago', (.020, .058, .066), .1, tipo=7); CALHA = M('calha_agua', (1, 1, 1), .5, tipo=10)
CONCB = M('conc_barragem', (.300, .270, .232), .9, tipo=9, par=(34., 0, .9)); CONCC = M('conc_claro', (.44, .42, .385), .9, tipo=9, par=(0, 0, .5)); CONCV = M('conc_vert', (.205, .180, .152), .85, tipo=9, par=(0, 0, 1.)); CANO = M('conduto', (.72, .72, .70), .45, tipo=6); ACOE = M('aco_escuro', (.085, .10, .115), .5, .5, tipo=6); COMP = M('comporta', (.40, .095, .040), .6, tipo=6); LARANJA = M('guindaste', (.62, .15, .03), .5, tipo=6); TELHADO = M('telhado', (.40, .395, .38), .8, tipo=6); LUZ = M('luzinha', (1., .78, .46), 1, 0, 7., tipo=0); ASF = M('asfalto', (.10, .10, .10), .9, tipo=6)
LAGOY, CRISTA = 120., 125.
_c = {}
def g(nome, f):
    if nome not in _c: _c[nome] = E.malha(f())
    return _c[nome]
ss = lambda a, b, x: suave(a, b, x)
# ---------------------------------------------------------------- ruido
@functools.lru_cache(None)
def _tab(sem, n=512):
    r = np.random.default_rng(sem); s = np.zeros((n, n), np.float32); a = 1.; tt = 0
    for k in range(6):
        q = 8 << k; b = r.random((q, q), dtype=np.float32); b = np.pad(b, 2, mode='wrap'); b = cv2.resize(b, None, fx=n / q, fy=n / q, interpolation=cv2.INTER_CUBIC); o = int(2 * n / q); s += a * b[o:o + n, o:o + n]; tt += a; a *= .5
    s /= tt; return (s - s.min()) / (s.max() - s.min())
def ru(x, z, esc, sem=1):
    """ruido liso 0..1; esc = tamanho das manchas em metros (8 manchas por volta da tabela)"""
    t = _tab(sem); n = len(t); u = np.asarray(x, float) / (esc * 8) * n; v = np.asarray(z, float) / (esc * 8) * n; iu, iv = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - iu, v - iv; a, b, c, d = t[iv % n, iu % n], t[iv % n, (iu + 1) % n], t[(iv + 1) % n, iu % n], t[(iv + 1) % n, (iu + 1) % n]; return (a * (1 - fu) + b * fu) * (1 - fv) + (c * (1 - fu) + d * fu) * fv
smin = lambda a, b, k: (lambda h: b * (1 - h) + a * h - k * h * (1 - h))(np.clip(.5 + .5 * (b - a) / k, 0, 1))
# ---------------------------------------------------------------- relevo
XV = -900.; LV = 366.                                  # centro e largura do vertedouro
def eixo(z): return -330. * ss(260, 1150, z) + 260 * ss(1300, 2900, z) - 420 * ss(2900, 5200, z)
def piso_calha(z): return np.interp(z, [-60, 0, 14, 60, 330, 392, 420], [92, 100, 99, 86, 43, 37.5, 40.5])
def rio_d(x, z):
    """distancia assinada ate a borda do leito (negativo = dentro do rio)"""
    larg = 236 + 34 * (ru(z, 0 * z, 420, 3) - .5) * 2 + 60 * ss(1500, 3200, z); a = np.abs(x - eixo(z)) - larg; b = (np.hypot((x - (XV + 60)) / 1.25, (z - 690) / 1.0) - 235); return smin(a, b, 90.)
def relevo(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); n1, n2_, n3 = ru(x, z, 900, 1), ru(x, z, 260, 2), ru(x, z, 70, 4); d = rio_d(x, z) + 16 * (n3 - .5)
    plan = 122 + 26 * (n1 - .5) + 10 * (n2_ - .5) + 2.5 * (n3 - .5) + 26 * ss(1500, 5200, np.hypot(x, z)) * n1
    par = -22 + 74 * ss(-14, 62, d) + 9 * (n3 - .5) * ss(-10, 40, d); enc = par + (plan - 52) * ss(50, 430, d) ** .85
    h = np.minimum(enc, plan); prai = ss(40, 150, z); h = plan * (1 - prai) + h * prai
    # pe da barragem: o canion comeca logo depois da casa de forca
    pe = np.abs(x) < 640; bk = ss(-40, 60, z) * (1 - ss(520, 640, np.abs(x + 20))); h = h * (1 - bk) + np.minimum(h, -20) * bk
    # vertedouro: rampa escavada
    dv = np.abs(x - XV) - LV / 2; f = piso_calha(z) - 5; kv = (1 - ss(6, 40, dv)) * ss(-70, -40, z) * (1 - ss(415, 432, z)); h = h * (1 - kv) + np.minimum(h, f) * kv
    aterro = 124.6 - np.abs(z) * .42; lat = ((x < XV - LV / 2 - 4) & (x > -2700)) | ((x > 560) & (x < 3300)); h = np.where(lat, np.maximum(h, aterro), h)
    # lago
    lg = ss(-12, -60, z) ; marg = np.abs(x + 200) - 2350 - 900 * (ru(z, 0 * z + 77, 1500, 5) - .5) * 2 - 700 * (n1 - .5) + z * .10; ilh = 60 * ss(.80, .95, ru(x, z, 640, 7)) * ss(-900, -1800, z); lago = 88 + 60 * ss(-60, 420, marg) + ilh; h = h * (1 - lg) + lago * lg; h = np.where(z < -5700, h + (np.abs(z) - 5700) * .05, h)
    return h
def grade_xz(n=560):
    """malha mais fina perto da usina"""
    u = np.linspace(-1, 1, n); f = lambda u, m, c: np.sign(u) * (np.abs(u) * m * .24 + np.abs(u) ** 3.0 * m * .76) + c; return f(u, 6200, -330.), f(np.linspace(-1, 1, n), 6200, 330.)
def terreno():
    xs, zs = grade_xz(); X, Z = np.meshgrid(xs, zs); H = relevo(X, Z); gz, gx = np.gradient(H, zs, xs); N = np.stack([-gx, np.ones_like(H), -gz], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); inc = 1 - N[..., 1]
    n2_, n3 = ru(X, Z, 260, 12), ru(X, Z, 90, 14); d = rio_d(X, Z); roc = ss(.27, .52, inc + .30 * (n3 - .5) + .22 * (n2_ - .5)); roc = np.maximum(roc, ss(26, -6, d + 34 * (n3 - .5)) * (Z > 60)); aterro = (np.abs(Z) < 175) & (((X < XV - LV / 2 - 4) & (X > -2700)) | ((X > 560) & (X < 3300))); gr = np.where(aterro & (X < 1500), .55, 0.); roc = np.where(aterro & (X > 1500), 0, np.maximum(roc, gr))
    flo = ss(.42, .58, n2_ * .65 + n3 * .35); flo = np.maximum(flo, ss(190, 120, d) * (Z > 200) * .95); flo = np.where(aterro, 0, flo); urb = np.exp(-(((X - 900) / 520) ** 2 + ((Z - 900) / 420) ** 2)); flo = flo * (1 - .9 * urb)
    ter = ss(.60, .74, ru(X, Z, 340, 15)) * (flo < .4) * .75; b = cv2.GaussianBlur(H.astype(np.float32), (0, 0), 5); oc = np.clip(1 - np.maximum(b - H, 0) / 34, .35, 1)
    a = np.stack([roc, flo, oc, ter], -1); n = len(xs); i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); A = (i * n + j).ravel(); B = A + 1; C_ = A + n; D = C_ + 1; t = np.concatenate([np.c_[A, C_, B], np.c_[B, C_, D]]); return np.stack([X, H, Z], -1).reshape(-1, 3), N.reshape(-1, 3), a.reshape(-1, 4), t.astype(np.int32), np.full(len(t), TERRA, np.int32)
def plano_agua(xs, zs, y, mat, fu, corta=None):
    """superficie de agua: fu(X, Z) -> (ao longo, de lado, margem, agitacao)"""
    X, Z = np.meshgrid(xs, zs); a = np.stack([np.broadcast_to(v, X.shape) for v in fu(X, Z)], -1); n = len(xs); k = len(zs); i, j = np.meshgrid(np.arange(k - 1), np.arange(n - 1), indexing='ij'); A = (i * n + j).ravel(); B = A + 1; C_ = A + n; D = C_ + 1; t = np.concatenate([np.c_[A, C_, B], np.c_[B, C_, D]])
    if corta is not None: ok = corta(X, Z).ravel(); t = t[ok[t].any(1)]
    p = np.stack([X, np.full_like(X, y), Z], -1).reshape(-1, 3); nn = np.zeros_like(p); nn[:, 1] = 1; return p, nn, a.reshape(-1, 4), t.astype(np.int32), np.full(len(t), mat, np.int32)
def agua_rio(nivel):
    zs = np.r_[np.linspace(100, 1500, 190), np.linspace(1520, 6400, 90)]; xs = np.linspace(-1500, 900, 200)
    def fu(X, Z):
        d = rio_d(X, Z); h = relevo(X, Z); marg = np.clip((nivel - h) / 14, 0, 1.); que = np.exp(-(((X - (XV + 40)) / 250) ** 2 + ((Z - 640) / 210) ** 2)); jus = np.exp(-(((X - (XV + 260 + (Z - 700) * .55)) / 260) ** 2)) * ss(640, 800, Z) * (1 - ss(900, 2100, Z)); fuga = np.exp(-((Z - 205) / 60) ** 2) * (np.abs(X) < 420); ag = np.clip(.12 + 1.15 * que + .55 * jus + .42 * fuga + .14 * ss(0, 1, 1 - marg), 0, 1); u = Z; return u, X - eixo(Z), marg, ag
    return plano_agua(xs, zs, 0, RIO, fu, lambda X, Z: (relevo(X, Z) < nivel + 6) & (Z > 95))
def agua_rio_calmo(nivel):
    zs = np.r_[np.linspace(100, 1500, 190), np.linspace(1520, 6400, 90)]; xs = np.linspace(-1500, 900, 200)
    def fu(X, Z): h = relevo(X, Z); marg = np.clip((nivel - h) / 14, 0, 1.); fuga = np.exp(-((Z - 205) / 60) ** 2) * (np.abs(X) < 420); return Z, X - eixo(Z), marg, np.clip(.06 + .40 * fuga, 0, 1)
    return plano_agua(xs, zs, 0, RIO, fu, lambda X, Z: (relevo(X, Z) < nivel + 6) & (Z > 95))
def agua_lago():
    zs = -np.r_[np.linspace(0, 700, 60), np.linspace(760, 6400, 70)][::-1]; xs = np.linspace(-6200, 6200, 170)
    return plano_agua(xs, zs, 0, LAGO, lambda X, Z: (X, Z, np.clip((LAGOY - relevo(X, Z)) / 14, 0, 1), 0 * X + .02), lambda X, Z: relevo(X, Z) < LAGOY + 5)
# ---------------------------------------------------------------- concreto
def _rib(x0, x1, zf, y0, y1, mat, ao=.75):
    """contraforte: caixa cuja face segue a inclinacao da barragem"""
    f = lambda y: zf(y); ys = np.linspace(y0, y1, 9); gs = []
    fr = [[x, y, f(y) + 9.5] for y in ys for x in (x0, x1)]; p = np.array(fr, float); n = np.tile([0, .42, .91], (len(p), 1)); a = np.zeros((len(p), 4)); a[:, 0] = p[:, 0] * 2.3; a[:, 1] = p[:, 1]; a[:, 2] = 1.; t = []
    for i in range(len(ys) - 1): k = i * 2; t += [[k, k + 1, k + 2], [k + 1, k + 3, k + 2]]
    gs.append((p, n, a, np.array(t, np.int32), np.full(len(t), mat, np.int32)))
    for x, sg in ((x0, -1), (x1, 1)):
        p = np.array([[x, y, f(y) + dz] for y in ys for dz in (-2., 9.5)], float); n = np.tile([sg, 0, 0], (len(p), 1)); a = np.zeros((len(p), 4)); a[:, 0] = p[:, 2] + x; a[:, 1] = p[:, 1]; a[:, 2] = np.tile([ao * .6, 1.], len(ys)); gs.append((p, n, a, np.array(t, np.int32), np.full(len(t), mat, np.int32)))
    return une(gs)
ZF = lambda y: 9 + (CRISTA - 6 - np.minimum(y, CRISTA - 6)) * .47
def _pano(xa, za, xb, zb, y0, y1, face, mat, nx=2, ao=.62, esp=17.):
    """trecho de barragem entre dois pontos da crista: montante vertical, crista e face inclinada"""
    a, b = np.array([xa, za], float), np.array([xb, zb], float); d = b - a; L_ = np.hypot(*d); d /= L_; no = np.array([-d[1], d[0]]); no = no if no[1] > 0 else -no; ys = np.linspace(y0, CRISTA, 10); gs = []
    P = lambda s, y, off: np.array([a[0] + d[0] * s + no[0] * off, y, a[1] + d[1] * s + no[1] * off])
    p = np.array([P(s, y, face(y)) for y in ys for s in (0, L_)]); n = np.tile([no[0] * .91, .42, no[1] * .91], (len(p), 1)); A = np.zeros((len(p), 4)); A[:, 0] = np.tile([0, L_], len(ys)) + xa; A[:, 1] = p[:, 1]; A[:, 2] = ao; t = []
    for i in range(len(ys) - 1): k = i * 2; t += [[k, k + 1, k + 2], [k + 1, k + 3, k + 2]]
    gs.append((p, n, A, np.array(t, np.int32), np.full(len(t), mat, np.int32))); f0 = face(CRISTA)
    gs.append(poli([P(0, CRISTA, -esp + f0 + 2), P(L_, CRISTA, -esp + f0 + 2), P(L_, CRISTA, f0), P(0, CRISTA, f0)], CONCC, (0, 1, 0))); gs.append(poli([P(0, y0, -esp + f0 + 2), P(L_, y0, -esp + f0 + 2), P(L_, CRISTA, -esp + f0 + 2), P(0, CRISTA, -esp + f0 + 2)], mat, (-no[0], 0, -no[1])))
    for off in (f0 - .6, -esp + f0 + 2.4): q = [P(0, CRISTA + 1.2, off), P(L_, CRISTA + 1.2, off)]; gs.append(viga(q[0], q[1], .5, CONCC, 1.6))
    return une(gs)
UX = [-323 + 34 * i for i in range(20)]
def barragem():
    gs = [_pano(-532, 0, 532, 0, -24, CRISTA, ZF, CONCB)]
    for i in range(63): x = -532 + 17 * i + 4.; gs.append(_rib(x, x + 9.0, ZF, -20, 112, CONCB))
    for i in range(32): x = -532 + 34 * i; gs.append(caixa((x, CRISTA - 3, 13), (3, 6, 12), CONCC))
    gs.append(caixa((0, CRISTA - 6.5, 11), (1064, 2.2, 9), CONCC)); return une(gs)
def alas():
    f = lambda y: 6 + (CRISTA - 6 - np.minimum(y, CRISTA - 6)) * .42; pt = [(-532, 0), (-580, 26), (-640, 46), (-690, 40), (XV + LV / 2 + 3, 10)]; gs = [_pano(*pt[i], *pt[i + 1], 22, CRISTA, f, CONCB) for i in range(4)]; pt = [(532, 0), (575, 18), (620, 20)]; gs += [_pano(*pt[i], *pt[i + 1], 30, CRISTA, f, CONCB) for i in range(2)]; return une(gs)
def condutos():
    gs = []
    for x in UX:
        cam = [(x, 101, ZF(101) - 2), (x, 96, ZF(96) + 9), (x, 84, ZF(84) + 14.5), (x, 52, ZF(52) + 15.5), (x, 40, ZF(40) + 17)]
        for a, b in zip(cam[:-1], cam[1:]): gs.append(tubo(a, b, 6.0, CANO, 14))
        gs.append(caixa((x, 104, ZF(104) + 4), (15, 13, 12), CONCC))
        for y in (88, 70, 54): z = ZF(y) + 14.8; gs.append(move(revol([(6.0, -.9), (6.55, -.9), (6.55, .9), (6.0, .9)], 14, CONCC), E.T(x, y, z) @ E.olha((0, .905, -.425), (1, .01, .02))))
    return une(gs)
def casa_forca():
    gs = [caixa((0, 14, 116), (968, 66, 92), CONCC), caixa((0, 48.4, 116), (972, 2.4, 96), TELHADO), caixa((-505, 30, 100), (44, 60, 60), CONCC), caixa((506, 30, 100), (48, 60, 60), CONCC)]
    for x in np.arange(-476, 477, 17): gs.append(caixa((x, 22, 163.5), (3.4, 50, 3.4), CONCC))
    for x in UX: gs += [caixa((x, 26, 162.6), (21, 9, 1.4), ACOE), caixa((x, 49.9, 98), (15, 1.4, 20), CONCC)]
    gs += [caixa((0, 38, 163), (968, 1.2, 4), CONCC), caixa((0, 47, 164), (968, 1., 1.), CONCC)]; return une(gs)
def portico(h=26, l=17, p=13):
    gs = []
    for sx in (-1, 1):
        for sz in (-1, 1): gs.append(viga((sx * l / 2, 0, sz * p / 2), (sx * l / 2 * .86, h, sz * p / 2 * .86), 1.7, LARANJA))
        gs += [viga((sx * l / 2, 1.2, -p / 2), (sx * l / 2, 1.2, p / 2), 1.5, LARANJA), viga((sx * l / 2 * .93, h * .5, -p / 2 * .9), (sx * l / 2 * .93, h * .5, p / 2 * .9), 1., LARANJA)]
    gs += [caixa((0, h + 1.4, 0), (l * 1.02, 3.4, p), LARANJA), caixa((0, h + 5.2, 0), (l * .55, 4.4, p * .7), CONCC), viga((-l * .43, h * .55, p * .44), (l * .43, h * .98, p * .44), .8, LARANJA)]; return une(gs)
# ---------------------------------------------------------------- vertedouro: calhas esquerda (6 comportas), central (4) e direita (4)
PASSO = 25.5; NCH = (4, 4, 6); X0V = XV - 14 * PASSO / 2 + PASSO / 2     # da direita (-x) para a esquerda (+x)
GX = [X0V + PASSO * i for i in range(14)]; CH = ((0, 4), (4, 8), (8, 14))
def lim_calha(k): a, b = CH[k]; return GX[a] - PASSO / 2, GX[b - 1] + PASSO / 2
def vertedouro():
    gs = []; zs = np.r_[np.linspace(-58, 60, 14), np.linspace(75, 420, 26)]; xa, xb = lim_calha(0)[0], lim_calha(2)[1]
    p = np.array([[x, piso_calha(z), z] for z in zs for x in (xa, xb)], float); gy = np.gradient(piso_calha(zs), zs); n = np.repeat(np.c_[0 * gy, np.ones_like(gy), -gy], 2, 0); n /= np.linalg.norm(n, axis=1, keepdims=True); a = np.zeros((len(p), 4)); a[:, 0] = p[:, 0]; a[:, 1] = p[:, 2]; a[:, 2] = 1; t = []
    for i in range(len(zs) - 1): k = i * 2; t += [[k, k + 2, k + 1], [k + 1, k + 2, k + 3]]
    gs.append((p, n, a, np.array(t, np.int32), np.full(len(t), CONCV, np.int32))); gs.append(caixa(((xa + xb) / 2, 8, 409), (xb - xa, 62, 22), CONCV)); zf = 420.
    for x in [lim_calha(0)[0] - 3, lim_calha(1)[0], lim_calha(2)[0], lim_calha(2)[1] + 3]: # muros entre as calhas
        for i in range(len(zs) - 1):
            z0, z1 = zs[i], zs[i + 1]
            if z0 < 20: continue
            y0, y1 = piso_calha(z0), piso_calha(z1); h = 9.; w = 2.4; q = lambda sx, z, y: [x + sx * w, y, z]
            for sx in (-1, 1): gs.append(poli([q(sx, z0, y0 - 8), q(sx, z1, y1 - 8), q(sx, z1, y1 + h), q(sx, z0, y0 + h)], CONCC, (sx, 0, 0)))
            gs.append(poli([q(-1, z0, y0 + h), q(1, z0, y0 + h), q(1, z1, y1 + h), q(-1, z1, y1 + h)], CONCC, (0, 1, .15)))
    for i in range(15): x = X0V - PASSO / 2 + PASSO * i; gs += [caixa((x, 111, 4), (5.2, 30, 62), CONCC), caixa((x, 128, -2), (5.2, 6, 26), CONCC)]
    gs += [caixa((XV, 126.5, -14), (LV + 8, 3, 13), CONCC), caixa((XV, 129, 6), (LV + 8, 1.6, 5), CONCC)]
    for x in GX: gs.append(caixa((x, 131.6, 5), (6, 4, 5), CONCC))
    return une(gs)
def comporta():
    """folha curva de aco, 20 x 21,3 m, com bracos"""
    an = np.radians(np.linspace(-6, 58, 12)); r = 20.; p = np.array([[sx * 10., r * math.sin(a) - 1.5, 22 - r * math.cos(a)] for a in an for sx in (-1, 1)]); n = np.array([[0, -math.sin(a), math.cos(a)] for a in an for _ in (0, 1)]) * -1 * -1; A = np.zeros((len(p), 4)); A[:, 0] = p[:, 0]; A[:, 1] = p[:, 1]; A[:, 2] = 1; t = []
    for i in range(len(an) - 1): k = i * 2; t += [[k, k + 1, k + 2], [k + 1, k + 3, k + 2]]
    gs = [(p, n, A, np.array(t, np.int32), np.full(len(t), COMP, np.int32))]
    for a in an[1::3]: gs.append(viga((-10, r * math.sin(a) - 1.5 + .4, 22 - r * math.cos(a) + .8), (10, r * math.sin(a) - 1.5 + .4, 22 - r * math.cos(a) + .8), .9, COMP))
    for sx in (-8, 8):
        for a in (.12, .75): gs.append(viga((sx, r * math.sin(a) - 1.5, 22 - r * math.cos(a) + .6), (sx * .96, -1.5 + 4, 22), 1.1, COMP))
    return une(gs)
def lamina(k):
    """agua que desce a calha k (superficie)"""
    xa, xb = lim_calha(k); xa += 2.6; xb -= 2.6; zs = np.r_[np.linspace(8, 60, 12), np.linspace(70, 420, 40), np.linspace(428, 640, 26)]; xs = np.linspace(xa, xb, 26); fl = lambda z: np.where(z <= 420, piso_calha(z) + np.interp(z, [8, 30, 420], [9.5, 6., 3.6]), 44.1 + (z - 420) * .20 - (z - 420) ** 2 * .00285)
    X, Z = np.meshgrid(xs, zs); esp = 1 + .10 * np.maximum(Z - 420, 0) / 220; X2 = (X - (xa + xb) / 2) * esp + (xa + xb) / 2; Y = fl(Z) + 1.1 * np.sin(X * .33) * ss(60, 200, Z) * .5; gy = np.gradient(fl(zs), zs); N = np.stack([0 * X, np.ones_like(X), -np.broadcast_to(gy[:, None], X.shape)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(zs), np.diff(fl(zs))))]); a = np.stack([X, np.broadcast_to(s[:, None], X.shape), np.minimum(X - xa, xb - X), np.broadcast_to(np.interp(zs, [8, 40, 160, 420, 640], [.05, .28, .62, .86, 1.])[:, None], X.shape)], -1)
    n = len(xs); m_ = len(zs); i, j = np.meshgrid(np.arange(m_ - 1), np.arange(n - 1), indexing='ij'); A = (i * n + j).ravel(); t = np.concatenate([np.c_[A, A + n, A + 1], np.c_[A + 1, A + n, A + n + 1]]).astype(np.int32); return np.stack([X2, Y, Z], -1).reshape(-1, 3), N.reshape(-1, 3), a.reshape(-1, 4), t, np.full(len(t), CALHA, np.int32)
# ---------------------------------------------------------------- mata: copas soltas
def _copa(r, sem):
    q = np.random.default_rng(sem); th = np.linspace(0, 2 * np.pi, 9)[:-1]; ps = [[0, 1.0, 0]] + [[math.cos(a) * .78, .52 + .14 * q.random(), math.sin(a) * .78] for a in th] + [[math.cos(a + .39) * 1.0, .05, math.sin(a + .39) * 1.0] for a in th]; p = np.array(ps) * (1 + .20 * (q.random((17, 1)) - .5)); t = [[0, 1 + (i + 1) % 8, 1 + i] for i in range(8)]
    for i in range(8): j = (i + 1) % 8; t += [[1 + i, 1 + j, 9 + i], [1 + j, 9 + j, 9 + i]]
    n = p - [0, -.2, 0]; n /= np.linalg.norm(n, axis=1, keepdims=True); return p, n, np.array(t, np.int32)
def arvore(r, sem, n=8):
    """copa feita de varios tufos, para ver de perto"""
    q = np.random.default_rng(sem); pr = [_copa(1, s) for s in range(6)]; P_, N_, A_, T_ = [], [], [], []
    for i in range(n):
        a = 2.4 * i + q.uniform(-.3, .3); d = 0 if i == 0 else (.50 if i < 4 else .74); y = .55 if i == 0 else (.36 if i < 4 else .02); s_ = (.62 if i == 0 else .54 if i < 4 else .46) * q.uniform(.88, 1.14); p, nn, t = pr[(i + sem) % 6]; b = q.uniform(0, 6.28); c, s = math.cos(b), math.sin(b); R_ = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); v = (p * s_) @ R_.T + [d * math.cos(a), y, d * math.sin(a)]; P_.append(v * r); N_.append(nn @ R_.T); A_.append(np.c_[np.zeros(17), np.ones(17), np.clip((.30 + .55 * p[:, 1]) * (.62 + .55 * (v[:, 1] + .1)), .05, 1), np.zeros(17)]); T_.append(t + 17 * i)
    return np.concatenate(P_), np.concatenate(N_), np.concatenate(A_), np.concatenate(T_)
def mata(n=15000, sem=3, meio=(-250, 700), raio=2300):
    q = np.random.default_rng(sem); an = q.uniform(0, 2 * np.pi, n * 5); rr = raio * q.random(n * 5) ** .72; X = meio[0] + rr * np.cos(an); Z = meio[1] + rr * np.sin(an); H = relevo(X, Z); d = rio_d(X, Z); n2_, n3 = ru(X, Z, 260, 12), ru(X, Z, 90, 14); flo = ss(.42, .58, n2_ * .65 + n3 * .35); flo = np.maximum(flo, ss(170, 60, d) * (Z > 200) * .95); e = 8.; inc = np.hypot((relevo(X + e, Z) - relevo(X - e, Z)) / 2 / e, (relevo(X, Z + e) - relevo(X, Z - e)) / 2 / e)
    ok = (flo * .95 + .03 > q.random(n * 5)) & (H > 27) & (inc < .75) & ~((np.abs(Z) < 200) & (X > -2700) & (X < 3300)) & (Z > -60) & ~((np.abs(X - XV) < LV / 2 + 30) & (Z < 470)); X, Z, H = X[ok][:n], Z[ok][:n], H[ok][:n]; pr = [_copa(1, s) for s in range(6)]; P, N_, A, TT = [], [], [], []; o = 0
    for i in range(len(X)): p, nn, t = pr[i % 6]; r = q.uniform(5.5, 10.5); a = q.uniform(0, 6.28); c, s = math.cos(a), math.sin(a); Rr = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); P.append((p * [r, r * 1.05, r]) @ Rr.T + [X[i], H[i] - 1., Z[i]]); N_.append(nn @ Rr.T); A.append(np.c_[np.zeros(17), np.ones(17), np.clip(.35 + .75 * p[:, 1], 0, 1), np.zeros(17)]); TT.append(t + o); o += 17
    t = np.concatenate(TT); return np.concatenate(P), np.concatenate(N_), np.concatenate(A), t.astype(np.int32), np.full(len(t), COPA, np.int32)
def torres_linha():
    gs = []
    for i, (x, z) in enumerate([(760 + 210 * k, 260 + 60 * k + 90 * j) for k in range(6) for j in range(3)]):
        y = float(relevo(x, z)); h = 46
        for sx in (-1, 1):
            for sz in (-1, 1): gs.append(viga((x + sx * 5, y - 2, z + sz * 5), (x + sx * .8, y + h, z + sz * .8), .55, ACOE))
        for q, w in ((.72, 11), (.88, 14)): gs.append(viga((x, y + h * q, z - w), (x, y + h * q, z + w), .8, ACOE))
        for q in (.25, .5): w = 5 * (1 - q) + .8 * q; gs += [viga((x - w, y + h * q, z - w), (x + w, y + h * q, z - w), .4, ACOE), viga((x - w, y + h * q, z + w), (x + w, y + h * q, z + w), .4, ACOE)]
    return une(gs)
# ---------------------------------------------------------------- nevoa e respingo
def nevoa(t, vaz=(0, 1, 1), n=250, forca=1., sem=5, barro=.5):
    """tufos no fim das calhas abertas e no poco"""
    r = np.random.default_rng(sem); o = []; cor = mix([.92, .93, .95], [.90, .85, .78], barro * .6)
    for k in range(3):
        if vaz[k] <= .02: continue
        xa, xb = lim_calha(k); m_ = int(n * (xb - xa) / LV * 2.6)
        fase = r.random(m_); vida = r.uniform(4.5, 8.5, m_); x0 = r.uniform(xa, xb, m_); l = r.uniform(-1, 1, (m_, 3)); sp = r.integers(0, 24, m_); u = (t / vida + fase) % 1; ps = np.stack([x0 + l[:, 0] * 60 * u + 26 * u, 16 + 128 * u ** .8 * r.uniform(.35, 1.15, m_), 585 + l[:, 2] * 85 + 150 * u], 1); rad = (26 + 88 * u) * r.uniform(.7, 1.2, m_); al = .30 * np.minimum(u * 6, 1) * (1 - u) ** 1.2 * forca * vaz[k]; o.append(np.c_[ps, rad, l[:, 1] * 3 + t * .1 * l[:, 0], al, np.tile(cor, (m_, 1)), np.zeros(m_), sp, np.ones(m_)])
    return np.concatenate(o) if o else np.zeros((0, 12))
def poe_usina(t, tempo, nivel=20., vaz=(0, 1, 1), lago=LAGOY, gates=None, turb=1., mata_=1, barro=.75, nev=1., sombra=(-330, 40, 420), raio=1500):
    """monta a cena inteira. nivel = altitude do rio - 100; vaz = quanto cada calha solta (direita, central, esquerda)"""
    t.tempo = tempo; t.poe(g('terreno', terreno), par={0: nivel, 1: 10.}); abre = max(vaz) > .02
    t.poe(g(f'rio{int(abre)}_{int(round(nivel))}', functools.partial(agua_rio if abre else agua_rio_calmo, nivel)), T(0, nivel, 0), {0: 7.5 if abre else 2.6, 1: .24 if abre else .13, 2: .6 if abre else .15, 3: barro, 4: 1., 5: .42, 6: -1}, semsombra=1)
    t.poe(g('lago', agua_lago), T(0, lago, 0), {0: .8, 1: .10, 2: 0., 3: barro * .9, 4: 1.}, semsombra=1)
    for n, f in (('barragem', barragem), ('alas', alas), ('condutos', condutos), ('casa', casa_forca), ('vert', vertedouro)): t.poe(g(n, f), par={0: nivel, 1: 9.} if n in ('barragem', 'casa', 'vert') else None)
    for x, z, y in ((-250, 6, 125), (180, 6, 125), (-120, 116, 49.6), (300, 116, 49.6)): t.poe(g('portico', portico), T(x, y, z))
    for i, x in enumerate(GX):
        k = 0 if i < 4 else 1 if i < 8 else 2; a = vaz[k] if gates is None else gates[i]; t.poe(g('comporta', comporta), T(x, 100.5, 0) @ T(0, 3, 22) @ R('x', 46 * a) @ T(0, -3, -22))
    for k in range(3):
        if vaz[k] > .02: t.poe(g(f'lam{k}', functools.partial(lamina, k)), T(0, -3.4 * (1 - min(1, vaz[k])), 0), {0: 34., 3: barro}, semsombra=1)
    if mata_: t.poe(g('mata', mata)); t.poe(g('torres', torres_linha))
    if nev > 0 and abre: t.tufos.append(nevoa(tempo, vaz, forca=nev, barro=barro))
    t.sombra(sombra, raio)
def dia(t, hora='tarde'):
    if hora == 'tarde': t.ceu(sol=(-.52, .50, .69), csol=(3.35, 2.95, 2.40), zen=(.12, .27, .62), hor=(.62, .74, .92), amb=(.20, .19, .16), fogd=9500., fogmax=.90, exp=.60); t.q.nuv[:] = [2600, 9000, .40, .26, 0, 0, .9, 16000, .40, 9000, 0, 0]
    if hora == 'chuva': t.ceu(sol=(-.30, .80, .50), csol=(.95, .98, 1.02), zen=(.30, .34, .40), hor=(.50, .54, .58), amb=(.17, .18, .19), fogd=3600., fogmax=.93, exp=.74); t.q.nuv[:] = [900, 3600, .98, .55, 0, 0, .9, 9000, .9, 5000, 0, 0]
    if hora == 'manha': t.ceu(sol=(.80, .19, .57), csol=(3.7, 2.35, 1.35), zen=(.16, .26, .52), hor=(.98, .70, .50), amb=(.20, .16, .14), fogd=6500., fogmax=.93, exp=.62); t.q.nuv[:] = [1700, 5200, .40, .32, 0, 0, .8, 9000, .55, 7000, 0, 0]
    if hora == 'ocaso': t.ceu(sol=(-.86, .14, .49), csol=(3.4, 1.75, .80), zen=(.13, .17, .36), hor=(.95, .50, .30), amb=(.15, .11, .11), fogd=7000., fogmax=.92, exp=.66); t.q.nuv[:] = [1700, 5200, .42, .32, 0, 0, .8, 9000, .55, 7000, 0, 0]
    if hora == 'noite': t.ceu(sol=(-.35, .62, .70), csol=(.21, .27, .40), zen=(.012, .022, .060), hor=(.040, .058, .115), amb=(.022, .028, .048), fogd=7000., fogmax=.85, exp=1.55); t.q.nuv[:] = [1700, 5200, .32, .32, 0, 0, .5, 9000, .4, 7000, 0, 0]
if __name__ == '__main__':
    import time; w, h = (1280, 720) if len(sys.argv) < 2 else map(int, sys.argv[1].split('x')); tl = E.Tela(w, h); t0 = time.time()
    cams = dict(geral=((620, 330, 1500), (-420, 60, 200), 42), vert=((-330, 150, 900), (-860, 60, 200), 44), frente=((-60, 90, 760), (0, 60, 40), 48), alto=((-300, 900, 2100), (-250, 40, 200), 40))
    for n, (o, a, f) in cams.items():
        tl.zera(); dia(tl, 'tarde'); tl.camera(o, a, f); poe_usina(tl, 3.); t1 = time.time(); im = tl.desenha(); print(n, round(time.time() - t1, 2), 's; preparo', round(t1 - t0, 1)); t0 = time.time(); cv2.imwrite(f'/tmp/u_{n}.jpg', im[..., ::-1], [1, 90])
