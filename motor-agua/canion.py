"""Canion do Rio Parana perto da Ponte da Amizade, com nivel de agua variavel, e a ilhota da pedra que canta. Y = altitude - 100; o rio corre para +z; +x = Brasil."""
from usina import *
import usina as U
MM = M('terreno_canion', (1, 1, 1), .92, tipo=8); ROC = M('basalto', (.075, .062, .055), .8, tipo=6); ROCM = M('basalto_molhado', (.030, .027, .026), .35, tipo=6)
CONCP = M('conc_ponte', (.47, .45, .41), .85, tipo=9, par=(0, 0, .6)); PRE = M('predio', (.33, .27, .205), .8, tipo=6); PRE2 = M('predio_faixa', (.43, .41, .37), .8, tipo=6); VID_ = M('vidro_predio', (.05, .08, .11), .12, .3, tipo=6); CASA = M('casa_par', (.36, .27, .18), .9, tipo=6); CASB = M('casa_par2', (.17, .25, .28), .9, tipo=6); TELH = M('telha', (.34, .115, .055), .9, tipo=6); ZINCO = M('zinco', (.42, .42, .41), .5, .2, tipo=6); BARR = M('barranco', (.24, .10, .05), .95, tipo=6)
PEL = [M(f'pele{i}', c, .7, tipo=6) for i, c in enumerate(((.36, .19, .11), (.17, .085, .05), (.50, .30, .20)))]; CAM_ = [M(f'camisa{i}', c, .85, tipo=6) for i, c in enumerate(((.55, .06, .05), (.05, .17, .42), (.75, .72, .66), (.80, .42, .05), (.06, .28, .15), (.42, .10, .32)))]; CAL = [M(f'calca{i}', c, .9, tipo=6) for i, c in enumerate(((.035, .05, .10), (.10, .085, .065), (.045, .045, .05)))]; CABP = M('cabelo_p', (.02, .015, .012), .6, tipo=6); PALHA = M('chapeu', (.52, .37, .17), .9, tipo=6)
MEIA = 138.       # meia largura do rio cheio perto da ponte
def eixo_c(z): return 60 * np.sin(np.asarray(z, float) / 620.) - 60 * np.sin(0.) + 90 * ss(500, 1700, z) - 120 * ss(-600, -2200, z)
def leito(x, z):
    """fundo de laje: degraus de basalto com canais estreitos; na seca de 92 m a laje fica de fora"""
    u = x - eixo_c(z); n1, n2_, n3 = ru(x, z, 60, 21), ru(x, z, 21, 22), ru(x, z, 6.5, 23); h = -6.2 + 3.4 * (n1 - .5) + 1.6 * (n2_ - .5); deg = .9; q = h / deg; fr = q - np.floor(q); h = (np.floor(q) + ss(.62, .98, fr)) * deg + .34 * (n3 - .5)
    can = np.exp(-((u + 46 + 16 * np.sin(z / 47.) + 9 * np.sin(z / 19.)) / 15.) ** 2) * 8.5 + np.exp(-((u - 52 + 12 * np.sin(z / 38. + 1.)) / 8.) ** 2) * 5.4; return h - can
def relevo_c(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); u = np.abs(x - eixo_c(z)); n1, n2_, n3 = ru(x, z, 420, 1), ru(x, z, 130, 2), ru(x, z, 34, 4); u2 = u + 22 * (n2_ - .5) + 6 * (n3 - .5) - 20 * ss(300, 900, np.abs(z)); mg = -7.5 + 31 * ss(94, 168, u2) + 32 * ss(150, 285, u2) + 14 * (n1 - .5) * ss(220, 480, u2) + 5 * (n2_ - .5) * ss(130, 220, u2) + 26 * ss(700, 2600, u) * n1; b = leito(x, z); cb = ss(38, 10, np.abs(z)) * ss(226, 268, np.abs(x)); mg = mg * (1 - cb) + 45.6 * cb; return np.where(u2 < 94, b, smin(-mg, -b, 2.) * -1 if False else np.maximum(mg, b))
def _malha_xz(xs, zs, f, mat, atr):
    X, Z = np.meshgrid(xs, zs); H = f(X, Z); gz, gx = np.gradient(H, zs, xs); N = np.stack([-gx, np.ones_like(H), -gz], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); a = atr(X, Z, H, N); n, k = len(xs), len(zs); i, j = np.meshgrid(np.arange(k - 1), np.arange(n - 1), indexing='ij'); A = (i * n + j).ravel(); t = np.concatenate([np.c_[A, A + n, A + 1], np.c_[A + 1, A + n, A + n + 1]]); return np.stack([X, H, Z], -1).reshape(-1, 3), N.reshape(-1, 3), a.reshape(-1, 4), t.astype(np.int32), np.full(len(t), mat, np.int32)
def _atr(X, Z, H, N):
    n2_, n3 = ru(X, Z, 90, 12), ru(X, Z, 30, 14); inc = 1 - N[..., 1]; laje = ss(1.5, -2.5, H); roc = np.maximum(laje, ss(.30, .55, inc + .3 * (n3 - .5))); flo = ss(4, 10, H + 5 * (n3 - .5)) * ss(62, 50, H + 22 * (n2_ - .5)) ; flo = np.maximum(flo, ss(.45, .6, n2_) * (H > 6)); flo = flo * (1 - laje); ter = ss(-1, 3, H) * ss(9, 4, H) * .9; b = cv2.GaussianBlur(H.astype(np.float32), (0, 0), 4); oc = np.clip(1 - np.maximum(b - H, 0) / np.where(laje > .5, 2.2, 16.), .30, 1); return np.stack([roc, flo, oc, ter], -1)
def terreno_c():
    f = lambda n, m, p: np.sign(np.linspace(-1, 1, n)) * (np.abs(np.linspace(-1, 1, n)) * m * p + np.abs(np.linspace(-1, 1, n)) ** 3 * m * (1 - p)); return _malha_xz(f(460, 3000, .16), f(460, 3400, .16), relevo_c, MM, _atr)
def laje_perto(): return _malha_xz(np.linspace(-108, 108, 430), np.linspace(-120, 90, 420), lambda X, Z: relevo_c(X, Z) + .02, MM, _atr)
def agua_c(nivel):
    zs = np.r_[-np.linspace(260, 3300, 60)[::-1], np.linspace(-250, 250, 170), np.linspace(262, 3300, 60)]; xs = np.linspace(-420, 420, 210)
    def fu(X, Z): h = relevo_c(X, Z); return Z, X - eixo_c(Z), np.clip((nivel - h) / (9 if nivel > 0 else 2.2), 0, 1.), np.full_like(X, .10 if nivel > 5 else .03)
    return plano_agua(xs, zs, 0, U.RIO, fu, lambda X, Z: relevo_c(X, Z) < nivel + (6 if nivel > 0 else 1.2))
def ponte():
    """Ponte da Amizade: arco de concreto de 290 m, tabuleiro na altitude 146"""
    gs = []; D = 46.; L_, Rr = -430., 430.; vao = 145.; yb = 14.; fl = 28.5; arco = lambda x: yb + fl * (1 - (x / vao) ** 2)
    gs += [caixa(((L_ + Rr) / 2, D - .9, 0), (Rr - L_, 1.8, 13.5), CONCP), caixa(((L_ + Rr) / 2, D + .75, 6.5), (Rr - L_, 1.5, .5), CONCP), caixa(((L_ + Rr) / 2, D + .75, -6.5), (Rr - L_, 1.5, .5), CONCP), caixa(((L_ + Rr) / 2, D + .03, 0), (Rr - L_, .1, 11.5), ASF)]
    xs = np.linspace(-vao, vao, 41)
    for sz in (-1, 1):
        for a, b in zip(xs[:-1], xs[1:]): gs.append(viga((a, arco(a), sz * 3.6), (b, arco(b), sz * 3.6), 2.6, CONCP, 3.4))
    for x in np.linspace(-vao, vao, 17)[1:-1]:
        if abs(x) < 40: continue
        for sz in (-1, 1): gs.append(caixa((x, (arco(x) + D - 1.8) / 2, sz * 3.6), (1.3, D - 1.8 - arco(x), 1.3), CONCP))
    for sx in (-1, 1): gs.append(caixa((sx * (vao + 5), 16, 0), (9, 58, 12), CONCP)); gs.append(caixa((sx * (vao + 5), -6, 0), (17, 40, 18), CONCP))
    for sx in (-1, 1):
        for k in range(1, 7):
            for sz in (-1, 1): gs.append(caixa((sx * (vao + 5 + k * 18.5), 22, sz * 3.6), (1.6, 46, 1.6), CONCP))
    return une(gs)
def predio(andares=10, pe=2.9, w=22., p=13.):
    gs = []; h = andares * pe
    for k in range(andares):
        y = k * pe; gs += [caixa((0, y + .22, 0), (w + .5, .44, p + .5), PRE2), caixa((0, y + .44 + (pe - .44) / 2, 0), (w - .8, pe - .44, p - .8), VID_)]
        ya = y + .44 + (pe - .44) / 2
        for sz in (-1, 1):
            for i in range(9): x = -w / 2 + .55 + i * (w - 1.1) / 8; gs.append(caixa((x, ya, sz * (p / 2 - .3)), (1.1 if i % 2 == 0 else .5, pe - .44, .6), PRE))
            gs.append(caixa((0, y + .92, sz * (p / 2 - .25)), (w, .95, .5), PRE))
        for sx in (-1, 1):
            for i in range(5): z = -p / 2 + .55 + i * (p - 1.1) / 4; gs.append(caixa((sx * (w / 2 - .3), ya, z), (.6, pe - .44, 1.0), PRE))
            gs.append(caixa((sx * (w / 2 - .25), y + .92, 0), (.5, .95, p), PRE))
    gs += [caixa((0, h + .2, 0), (w + .5, .5, p + .5), PRE2), caixa((3, h + 1.6, 0), (6, 2.6, 5), PRE), caixa((0, h + .8, p / 2), (w + .3, .8, .3), PRE2), caixa((0, h + .8, -p / 2), (w + .3, .8, .3), PRE2)]; return une(gs)
def casa(s=0):
    q = np.random.default_rng(s); w, p, h = q.uniform(6, 9), q.uniform(5, 7), q.uniform(2.6, 3.1); m_ = [CASA, CASB, CONCC][s % 3]; r = .9 + .6 * q.random(); t = ZINCO if s % 2 else TELH; gs = [caixa((0, h / 2 - .6, 0), (w, h + 1.2, p), m_), caixa((w * .22, 1.05, p / 2 + .02), (1.0, 2.1, .08), CABP), caixa((-w * .22, 1.5, p / 2 + .02), (1.3, 1.1, .08), VID_), caixa((w / 2 + .02, 1.5, 0), (.08, 1.1, 1.4), VID_)]; o = .45
    for sg in (-1, 1): a = np.array([[-w / 2 - o, h + r, 0], [w / 2 + o, h + r, 0], [w / 2 + o, h - .12, sg * (p / 2 + o)], [-w / 2 - o, h - .12, sg * (p / 2 + o)]]); gs.append(poli(a, t, (0, .9, sg * .5))); gs.append(poli(a - [0, .1, 0], t, (0, -.9, -sg * .5)))
    for sg in (-1, 1): gs.append(poli([[sg * w / 2, h - .1, -p / 2], [sg * w / 2, h + r - .08, 0], [sg * w / 2, h - .1, p / 2]], m_, (sg, 0, 0)))
    return une(gs)
# ---------------------------------------------------------------- gente andando (vista de longe)
def _pes(k):
    cam, cal, pel = CAM_[k % 6], CAL[k % 3], PEL[k % 3]; esf = lambda c, r, m_, e=(1, 1, 1): move(revol([(math.sin(a) * r, -math.cos(a) * r) for a in np.linspace(0, math.pi, 9)], 12, m_), T(*c) @ S(e))
    tr = une([move(revol([(.001, .88), (.145, .90), (.150, 1.02), (.165, 1.22), (.185, 1.38), (.13, 1.47), (.055, 1.50), (.05, 1.56)], 14, cam), S((1.06, 1, .72))), esf((0, 1.66, .01), .112, pel, (.92, 1.16, 1.)), esf((0, 1.705, -.02), .118, CABP, (.95, .98, 1.))] + ([move(revol([(.27, 1.735), (.14, 1.75), (.125, 1.86), (.001, 1.875)], 18, PALHA), T())] if k % 3 == 0 else []) + ([caixa((0, 1.22, -.185), (.30, .40, .16), CAL[(k + 1) % 3])] if k % 3 == 1 else []))
    cx = lambda r0, r1, l, m_: revol([(.001, .0), (r0, -.01), (r1, -l + .02), (.001, -l)], 10, m_); return dict(tr=tr, coxa=cx(.082, .058, .44, cal), perna=une([cx(.056, .042, .42, cal if k % 2 else pel), caixa((0, -.43, .055), (.085, .07, .24), CAL[2])]), braco=cx(.052, .042, .30, cam), ante=une([cx(.040, .030, .27, pel), esf((0, -.30, .01), .042, pel)]))
def gente(t, k, x, y, z, giro, fase, passo=1., anda=1.):
    """boneco simples com passo de verdade: perna, joelho, braco e balanco"""
    ps = {n: g(f'pes{k}_{n}', (lambda n=n: _pes(k)[n])) for n in ('tr', 'coxa', 'perna', 'braco', 'ante')}; f = 2 * math.pi * fase; A = 24 * anda; bob = .028 * anda * abs(math.sin(f)); B = T(x, y + bob - .02, z) @ R('y', giro); t.poe(ps['tr'], B @ R('x', 4 * anda) @ R('y', 5 * anda * math.sin(f)))
    for sg in (-1, 1):
        a = A * math.sin(f + (0 if sg > 0 else math.pi)); jo = 6 + 42 * anda * max(0., math.sin(f + (0 if sg > 0 else math.pi) + 1.9)) ** 1.5; C_ = B @ T(sg * .085, .90, 0) @ R('x', -a); t.poe(ps['coxa'], C_); t.poe(ps['perna'], C_ @ T(0, -.43, 0) @ R('x', jo)); b = -a * .85; D_ = B @ T(sg * .20, 1.40, 0) @ R('z', sg * 6) @ R('x', -b); t.poe(ps['braco'], D_); t.poe(ps['ante'], D_ @ T(0, -.29, 0) @ R('x', -18 - 10 * anda))
# ---------------------------------------------------------------- ilhota: a pedra que canta
def ilhota():
    """pedra de basalto no meio do rio, com fendas e um tufo de mato em cima"""
    n = 220; xs = np.linspace(-30, 30, n); zs = np.linspace(-46, 46, n)
    def f(X, Z): a = np.arctan2(Z / 1.55, X); r = np.hypot(X, Z / 1.55); b = 17.5 * (1 + .16 * np.sin(a * 3 + 1) + .10 * np.sin(a * 5) + .06 * np.sin(a * 9 + 2)); n1, n2_, n3 = ru(X, Z, 11, 31), ru(X, Z, 4, 32), ru(X, Z, 1.6, 33); h = 6.6 * np.clip(1 - (r / b) ** 2.1, -2, 1) + 4.6 * (n1 - .5) * ss(1.4, .5, r / b) + 1.5 * (n2_ - .5); q = h / 1.5 + .9 * n2_; fr = q - np.floor(q); k = (np.floor(q) + ss(.45, .99, fr)) * 1.5 - 1.35 * n2_; fd = np.exp(-((X - 3.4 + Z * .22 + 1.8 * np.sin(Z / 5.)) / .8) ** 2) * 2.6 * ss(1.1, .7, r / b); return np.maximum(k * .62 + h * .38 + .7 * (n3 - .5) - fd, -7)
    def at(X, Z, H, N): inc = 1 - N[..., 1]; v = ss(4.0, 5.2, H + 2.2 * (ru(X, Z, 9, 35) - .5)) * (inc < .4); b = cv2.GaussianBlur(H.astype(np.float32), (0, 0), 5); return np.stack([1 - v, v, np.clip(1 - np.maximum(b - H, 0) / 1.6, .3, 1), 0 * H], -1)
    return _malha_xz(xs, zs, f, MM, at)
def mato(n=46, sem=2):
    q = np.random.default_rng(sem); gs = []; pr = [U._copa(1, s) for s in range(6)]
    for i in range(n):
        a, r = q.uniform(0, 6.28), 8.5 * q.random() ** .5; s_ = q.uniform(.7, 2.3); p, nn, t = pr[i % 6]; gs.append((p * [s_, s_ * 1.1, s_] + [r * math.cos(a), 4.6 + q.random() * .7, r * 1.4 * math.sin(a)], nn, np.c_[np.zeros(17), np.ones(17), np.clip(.35 + .75 * p[:, 1], 0, 1), np.zeros(17)], t, np.full(len(t), U.COPA, np.int32)))
    return une(gs)
def mata_c(n=13000, sem=4, vila=False):
    q = np.random.default_rng(sem); Z = 1500 * q.uniform(-1, 1, n * 4) * q.random(n * 4) ** .5; X = eixo_c(Z) + np.sign(q.uniform(-1, 1, n * 4)) * (95 + 420 * q.random(n * 4) ** 1.5); H = relevo_c(X, Z); cid = (np.abs(Z) < 26); ok = (H > 7.5) & ~cid & ~(vila & (X < 0) & (np.abs(Z - 30) < 135) & (H < 31)) & (q.random(n * 4) < .30 + .70 * ss(330, 170, np.abs(X - eixo_c(Z)))); X, Z, H = X[ok][:n], Z[ok][:n], H[ok][:n]; pr = [U._copa(1, s) for s in range(6)]; P, N_, A, TT = [], [], [], []
    for i in range(len(X)): p, nn, t = pr[i % 6]; r = q.uniform(3.6, 7.5) * (.6 + .4 * float(ss(8, 16, H[i]))); a = q.uniform(0, 6.28); c, s = math.cos(a), math.sin(a); Rr = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); P.append((p * [r, r * 1.15, r]) @ Rr.T + [X[i], H[i] - .8, Z[i]]); N_.append(nn @ Rr.T); A.append(np.c_[np.zeros(17), np.ones(17), np.clip(.35 + .75 * p[:, 1], 0, 1), np.zeros(17)]); TT.append(t + 17 * i)
    t = np.concatenate(TT); return np.concatenate(P), np.concatenate(N_), np.concatenate(A), t.astype(np.int32), np.full(len(t), U.COPA, np.int32)
def arvores_perto(vila=False, n=2600, sem=14):
    q = np.random.default_rng(sem); m_ = n * 6; Z = q.uniform(-330, 330, m_); X = eixo_c(Z) + np.sign(q.uniform(-1, 1, m_)) * (96 + 190 * q.random(m_) ** 1.3); H = relevo_c(X, Z); ok = (H > 7.) & ~(np.abs(Z) < 24) & ~(vila & (X < 0) & (np.abs(Z - 30) < 135) & (H < 31)); X, Z, H = X[ok][:n], Z[ok][:n], H[ok][:n]; pr = [U.arvore(1., s) for s in range(8)]; P, N_, A, TT = [], [], [], []; o = 0
    for i in range(len(X)): p, nn, a, t = pr[i % 8]; r = q.uniform(3.4, 6.6) * (.6 + .4 * float(ss(8, 16, H[i]))); P.append(p * [r, r * 1.1, r] + [X[i], H[i] + r * .25, Z[i]]); N_.append(nn); A.append(a); TT.append(t + o); o += len(p)
    t = np.concatenate(TT); return np.concatenate(P), np.concatenate(N_), np.concatenate(A), t.astype(np.int32), np.full(len(t), U.COPA, np.int32)
def poe_canion(t, tempo, nivel, com_ponte=True, barro=.8, vel=None, perto=False, sombra=(0, 0, 0), raio=420, mata_=True, vila=False):
    """nivel = altitude - 100 (cheia 21.67, normal 2, seca -8)"""
    t.tempo = tempo; t.poe(g('terreno_c', terreno_c), par={0: nivel, 1: 3. if nivel < 0 else 5.}); seco = nivel < -3; ch = int(round(nivel / 2.) * 2); perto and t.poe(g('laje_perto', laje_perto), par={0: nivel, 1: 1.2})
    t.poe(g(f'agc{ch}', functools.partial(agua_c, ch)), T(0, nivel, 0), {0: vel if vel is not None else (.5 if seco else 1.6 if nivel < 8 else 4.2), 1: .05 if seco else .10 if nivel < 8 else .15, 2: .05 if seco else .25 if nivel < 8 else .55, 3: barro, 4: 1., 5: .5, 6: -1}, semsombra=1)
    com_ponte and t.poe(g('ponte', ponte), par={0: nivel, 1: 3.}); mata_ and (t.poe(g(f'mata_c{int(vila)}', functools.partial(mata_c, vila=vila))), t.poe(g(f'arv{int(vila)}', functools.partial(arvores_perto, vila)))); t.sombra(sombra, raio)
if __name__ == '__main__':
    import time; w, h = 1280, 720; tl = E.Tela(w, h)
    def ce1(): dia(tl, 'tarde'); tl.camera((60, 62, 330), (0, 22, 0), 46); poe_canion(tl, 2., 21.67)
    def ce2(): dia(tl, 'tarde'); tl.camera((60, 62, 330), (0, 12, 0), 46); poe_canion(tl, 2., -8, barro=.25)
    def ce3():
        dia(tl, 'manha'); tl.camera((-14, -1.0, 34), (4, -2.6, 0), 34); poe_canion(tl, 2., -8, barro=.2, perto=True, sombra=(0, -5, 0), raio=70)
        for i, (x, z) in enumerate(((-6, 8), (-3.4, 6.6), (-.6, 9.4), (2.6, 7), (5.6, 10), (9.4, 8.2))): gente(tl, i, x, float(leito(np.array(x), np.array(z))) + .03, z, 90, .13 * i + .2)
    def ce4(): dia(tl, 'tarde'); tl.camera((-52, 12, 96), (-8, 9, -10), 42); poe_canion(tl, 2., 4., barro=.7, perto=True, sombra=(0, 0, 0), raio=150); tl.poe(g('predio', predio), T(0, -7.4, -10) @ R('y', -18))
    def ce5(): dia(tl, 'manha'); tl.camera((-46, 9, 92), (0, 3, -400 + 400), 38); poe_canion(tl, 2., 2., com_ponte=False, barro=.25, vel=2.2, sombra=(0, 0, 0), raio=150); tl.poe(g('ilhota', ilhota), T(0, 2., 0), {0: 2., 1: 1.}); tl.poe(g('mato', mato), T(0, 2., 0))
    for n, f in dict(cheia=ce1, seca=ce2, povo=ce3, predio=ce4, pedra=ce5).items(): t0 = time.time(); tl.zera(); f(); t1 = time.time(); im = tl.desenha(ks=.3); print(n, round(t1 - t0, 1), round(time.time() - t1, 2)); cv2.imwrite(f'/tmp/c_{n}.jpg', im[..., ::-1], [1, 90])
