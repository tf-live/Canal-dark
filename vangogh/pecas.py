"""Mais guarda-roupa: jaleco, cardigã, camisa com gola, gravata borboleta, macacão, moletom e gorro.
As peças nascem da superfície do tronco (ângulo, altura), então bolso, lapela e botão assentam certinho em qualquer corpo."""
import numpy as np, math
from scipy.spatial import cKDTree
import malha as M, roupa as Rp
from malha import ss, un, spline, cor as Hx, ruido3
from roupa import anel, perfil, acerta, empurra, par, _tronco_y, CORPO, _manga, _capuz
from esqueleto import top4, LADOS
PI = math.pi

def alt_y(esq, y):
    """altura do molde -> altura neste corpo (acima da bacia estica com o tronco, abaixo com a perna)"""
    y = np.asarray(y, float); b = esq.J[esq.idx['hips']][1]; return np.where(y >= .365, _tronco_y(esq, y), y * b / .365)
def superf(esq, tab, k=1., z0=-.012):
    """superfície da roupa: (ângulo, altura, afastamento) -> pontos. ângulo 0 = frente, + = lado esquerdo dele"""
    f = perfil(tab)
    def s(a, y, of=0.):
        a, y, of = np.broadcast_arrays(np.asarray(a, float), np.asarray(y, float), np.asarray(of, float)); w = f(y.ravel()).reshape(y.shape + (2,)) * k; W, D = w[..., 0], w[..., 1]; sn, c = np.sin(a), np.cos(a); x, z = np.sign(sn) * np.abs(sn) ** (2 / 2.35) * W, z0 + np.sign(c) * np.abs(c) ** (2 / 2.35) * D; n = un(np.stack([sn / W, c / D], -1)); return np.stack([x + n[..., 0] * of, alt_y(esq, y), z + n[..., 1] * of], -1)
    s.f = f; s.k = k; return s
def _fora(m, c=(0, .5, -.012)): return m.vira() if ((m.p - np.array([0, 1, 0]) * m.p - np.asarray(c) * [1, 0, 1]) * m.n * [1, 0, 1]).sum() < 0 else m
def placa(s, A_, Y_, alto=.004, mat='tecido', cor=(1, 1, 1), borda=.10, base=.0008, grossa=True):
    """remendo com espessura colado na superfície: bolso, lapela, peitilho. A_, Y_ = (linhas, colunas)"""
    A_, Y_ = np.asarray(A_, float), np.asarray(Y_, float); m, n = A_.shape; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); h = base + alto * np.sqrt(np.clip(e / borda, 0, 1) * (2 - np.clip(e / borda, 0, 1))) if grossa else base + alto; return _fora(M.grade(s(A_, Y_, h), mat=mat, cor=cor))
def prende(m, esq, saia=False, **k):
    """pesos do tronco; com saia=True, o pano abaixo da bacia acompanha as coxas"""
    acerta(m, esq, **k)
    if saia:
        hy = esq.J[esq.idx['leftUpperLeg']][1]; y = m.p[:, 1]; w = ss(hy + .015, hy - .085, y) * .82
        if w.max() > 0:
            W = np.zeros((len(y), len(esq.todos) + len(esq.extra_n))); i = np.arange(len(y))[:, None]; np.add.at(W, (i, m.j), m.w * (1 - w)[:, None]); lf = ss(-.055, .055, m.p[:, 0])
            for sd, q in (('left', lf), ('right', 1 - lf)): j, z = esq.membro('perna', sd, hy - y); np.add.at(W, (i, j), z * (w * q)[:, None])
            m.j, m.w = top4(W)
    return m
def costura(cam, nrm, cor, **k): return M.pontos_costura(np.asarray(cam), nrm, cor=Hx(cor) if isinstance(cor, str) else cor, **k)
def botao(p, n, r=.0068, cor='#5b4030', mat='borracha', furos=True):
    n = un(n); a = un(np.cross(n, [0, 1, .01])); b = np.cross(n, a); R = np.stack([a, b, n], 1); o = [M.esfera(p + n * .0018, (r, r, r * .36), 20, mat, Hx(cor), R), M.toro(p + n * .0030, r * .82, r * .16, n, 24, 8, mat, Hx(cor) * 1.15)]
    if furos: o.append(M.une([M.esfera(p + n * .0042 + a * r * .26 * i + b * r * .26 * j, (r * .13, r * .13, r * .08), 8, mat, Hx(cor) * .35, R) for i in (1, -1) for j in (1, -1)]))
    return M.une(o, mat)
def _elastico(s, y0, y1, of, mat, cor, a0=0., a1=2 * PI, n=260, ribs=64, fundo=.0015):
    """barra canelada (punho, cós)"""
    f = abs(a1 - a0 - 2 * PI) < 1e-6; a = np.linspace(a0, a1, n, endpoint=not f); v = np.linspace(0, 1, 11); o = of + .0055 * np.sin(PI * v) ** .5 - .003; P = np.stack([s(a, np.full(n, y0 + (y1 - y0) * t), oo + fundo * np.cos(a * ribs) * math.sin(PI * min(max(t, .04), .96)) ** .4) for t, oo in zip(v, o)]); return _fora(M.grade(P, f, mat=mat, cor=cor))
def punho(sd, sg, esq, mat, cor, x1, comp=.026, r=.040, ribs=26):
    x0, yb, zb = esq.J[esq.idx['leftUpperArm']]; a = np.linspace(0, 2 * PI, 150, endpoint=False); t = np.linspace(0, 1, 12); rr = r + .0050 * np.sin(PI * t) ** .6; q = [np.stack([np.full(150, x0 + x1 - comp + comp * u), yb + (h + .0013 * np.cos(a * ribs)) * np.sin(a), zb + (h + .0013 * np.cos(a * ribs)) * np.cos(a)], 1) for u, h in zip(t, rr)]; q += [np.stack([np.full(150, x0 + x1 - d), yb + r * k * np.sin(a), zb + r * k * np.cos(a)], 1) for d, k in ((.010, .72), (.012, .22))]; m = M.grade(np.array(q), True, mat=mat, cor=cor); m = m.vira() if ((m.p - [0, yb, zb]) * m.n * [0, 1, 1]).sum() < 0 else m; m = m if sg > 0 else m.espelha(); return acerta(m, esq, 'braco', sd)
def _comp_braco(esq): J = esq.J; return np.linalg.norm(J[esq.idx['leftHand']] - J[esq.idx['leftUpperArm']])

def casaco(esq, tab, ys, abre, mat, cor, semente=0, amassa=1., na=210, saia=True, forro=None, borda=.0040):
    """corpo aberto na frente. abre = [(altura, abertura do lado direito dele, abertura do lado esquerdo)]. Devolve (malhas, superfície, ângulos da borda)"""
    s = superf(esq, tab); ys = np.asarray(ys, float); ab = np.array(abre, float); gR, gL = np.interp(ys, ab[:, 0], ab[:, 1]), np.interp(ys, ab[:, 0], ab[:, 2]); W = s.f(ys)[:, 0]; aL, aR = np.arcsin(np.clip(gL / W, 0, .92) ** (2.35 / 2)), np.arcsin(np.clip(gR / W, 0, .92) ** (2.35 / 2)); t = np.linspace(0, 1, na); A_ = aL[:, None] + (2 * PI - aR - aL)[:, None] * t; Y_ = np.broadcast_to(ys[:, None], A_.shape); q = np.stack([np.cos(A_) * 1.1, np.sin(A_) * 1.1, Y_ * 5], -1); lo = ss(.40, .24, Y_)
    d = amassa * (.0040 * ruido3(q, 1.9, semente) + .0022 * np.sin(A_ * 4 + Y_ * 40 + 2 * np.sin(A_ * 2)) * np.exp(-((Y_ - .47) / .05) ** 2) + .0075 * lo * np.sin(A_ * 7 + 1.3 * np.sin(A_ * 3 + semente)) * ss(0, .06, np.minimum(t, 1 - t)[None])); P = s(A_, Y_, d); m = _fora(M.grade(P, mat=mat, cor=cor)); o = [m]; k = ys < .52
    if forro is not None and k.sum() > 3: f = _fora(M.grade(s(A_[k], Y_[k], d[k] - .0035), mat=mat, cor=forro)).vira(); o.append(f)
    if borda:
        for c, sg in ((0, 1), (-1, -1)): cam = P[:, c]; o.append(M.varre(cam, M.elipse(10), un(np.stack([sg * np.full(len(ys), .35), 0 * ys, np.ones(len(ys))], 1)), larg=borda, alt=borda * .75, mat=mat, cor=cor))
        o.append(M.varre(P[0], M.elipse(10), np.array([0, 1., 0]), larg=borda * .8, alt=borda, mat=mat, cor=cor))
    return [prende(x, esq, saia) for x in o], s, (lambda y: (np.interp(y, ys, aL), -np.interp(y, ys, aR)))

# ---------------------------------------------------------------- jaleco
JALECO_F = [(.215, .166, .132), (.290, .160, .124), (.340, .152, .116), (.385, .134, .104), (.440, .112, .091), (.500, .110, .091), (.550, .118, .099), (.600, .117, .092), (.640, .108, .083), (.670, .084, .073), (.692, .066, .066)]
JALECO_M = [(.215, .168, .134), (.290, .163, .128), (.340, .156, .120), (.385, .145, .112), (.440, .132, .105), (.500, .130, .104), (.550, .131, .104), (.600, .130, .100), (.640, .120, .092), (.670, .092, .078), (.692, .070, .069)]
def jaleco(esq, cor='#eeefee', sexo='f', semente=0, mat='tecido', canetas=('#2f63c8', '#c8352f'), hem=.222, cracha=True):
    """jaleco aberto até o joelho, com lapela, bolsos, botões e canetas"""
    c = Hx(cor); tab = JALECO_F if sexo == 'f' else JALECO_M; ys = np.linspace(hem, .690, 120); o, s, an = casaco(esq, tab, ys, [(hem, .030, .026), (.40, .026, .022), (.50, .026, .024), (.58, .036, .036), (.64, .046, .046), (.69, .050, .050)], mat, c, semente, .9, forro=c * .74); lin = c * .72; ex = []
    for sg in (1, -1):  # lapela
        y = np.linspace(.500, .682, 44); w = np.interp(y, [.500, .545, .600, .622, .626, .650, .682], [.002, .024, .041, .050, .036, .032, .024]); a0 = np.array([an(v)[0 if sg > 0 else 1] for v in y]); W = s.f(y)[:, 0]; u = np.linspace(0, 1, 16); A_ = a0[:, None] + sg * (w / W)[:, None] * u; h = np.interp(u, [0, .10, .5, .90, 1], [.002, .0085, .0075, .0060, .0010]); m = _fora(M.grade(s(A_, np.broadcast_to(y[:, None], A_.shape), h), mat=mat, cor=c * 1.0)); ex.append(m)
        a = np.linspace(.40, .92, 22) * sg; y2 = np.linspace(.292, .372, 16); ex.append(placa(s, np.broadcast_to(a, (16, 22)), np.broadcast_to(y2[:, None], (16, 22)), .0040, mat, c * .985)); ex.append(placa(s, np.broadcast_to(a, (5, 22)), np.broadcast_to(np.linspace(.359, .374, 5)[:, None], (5, 22)), .0062, mat, c, .3)); q = np.r_[a[:1].repeat(8) + .02 * sg, a[1:-1], a[-1:].repeat(8) - .02 * sg]; yy = np.r_[np.linspace(.357, .297, 8), np.full(20, .2965), np.linspace(.297, .357, 8)]; cm = s(q, yy, .0052); ex.append(costura(cm, un(cm - s(q, yy, 0)), lin))
    a = np.linspace(.40, .72, 14); y2 = np.linspace(.548, .598, 12); ex.append(placa(s, np.broadcast_to(a, (12, 14)), np.broadcast_to(y2[:, None], (12, 14)), .0038, mat, c * .985))  # bolso do peito
    for i, cc in enumerate(canetas or ()): p = s(.50 + .11 * i, .600, .0040); d = un([.10 - .08 * i, 1, -.06]); ex += [M.varre(p + d * np.linspace(-.018, .020, 8)[:, None], M.elipse(10), None, larg=.0036, alt=.0036, mat='brilho', cor=Hx('#f4f4f2')), M.varre(p + d * np.linspace(.004, .0225, 6)[:, None], M.elipse(10), None, larg=.0042, alt=.0042, mat='brilho', cor=Hx(cc)), M.caixinhas([p + d * .010 + [0, 0, .0048]], [1, 0, 0], d, [0, 0, 1], (.0012, .0090, .0010), 'metal')]
    if cracha: a = np.linspace(-.74, -.44, 8); b_ = placa(s, np.broadcast_to(a, (10, 8)), np.broadcast_to(np.linspace(.545, .590, 10)[:, None], (10, 8)), .0030, 'brilho', Hx('#f7f7f5'), .12, .004); ex.append(b_); ex.append(placa(s, np.broadcast_to(np.linspace(-.72, -.46, 8), (4, 8)), np.broadcast_to(np.linspace(.577, .587, 4)[:, None], (4, 8)), .0010, 'brilho', Hx('#1f8a86'), .3, .0066)); ex.append(placa(s, np.broadcast_to(np.linspace(-.70, -.60, 5), (6, 5)), np.broadcast_to(np.linspace(.552, .571, 6)[:, None], (6, 5)), .0010, 'brilho', Hx('#8a5a40'), .2, .0066)); ex += [placa(s, np.broadcast_to(np.linspace(-.57, -.48 + .02 * i, 5), (3, 5)), np.broadcast_to(np.linspace(y, y + .0025, 3)[:, None], (3, 5)), .0008, 'brilho', Hx('#8f9498'), .3, .0066) for i, y in enumerate((.567, .561, .555))]
    for y in (.300, .370, .440): av = an(y)[0] + .055; ex.append(botao(s(av, y, .001), s(av, y, 1.) - s(av, y, 0.), .0062, '#d9dad6'))
    th = np.linspace(.62, 2 * PI - .62, 90); R0 = s(th, np.full(90, .688)); ce = np.array([0, 0, -.012]); ot = un((R0 - ce) * [1, 0, 1]); G = np.stack([R0 + ot * x + np.array([0, y, 0]) for x, y in ((-.004, -.012), (-.003, .006), (.001, .015), (.007, .016), (.013, .009), (.018, -.006), (.021, -.022), (.019, -.025), (.012, -.018))]); ex.append(_fora(M.grade(G, mat=mat, cor=c)))  # gola atrás
    o += [prende(x, esq, True) for x in ex]; L_ = _comp_braco(esq) - .026; o += par(_manga, esq, mat, cor, L_, .0560, .0495, 1.1, semente + 2, None, 0., 1.2); return o

# ---------------------------------------------------------------- cardigã, camisa e gravata
CARDIGA = [(.326, .146, .108), (.350, .152, .118), (.400, .147, .122), (.460, .135, .115), (.520, .126, .103), (.580, .126, .097), (.620, .124, .091), (.650, .117, .086), (.675, .097, .078), (.692, .076, .070)]
def cardiga(esq, cor='#b9782a', borda='#8f5a1e', cotovelo='#6b4326', cor_botao='#4a2f1f', semente=0, tab=None):
    """cardigã de tricô abotoado, decote em V, bolsos e cotoveleira"""
    c, b = Hx(cor), Hx(borda); mat = 'trico'; ys = np.linspace(.340, .690, 100); o, s, an = casaco(esq, tab or CARDIGA, ys, [(.34, .004, .004), (.50, .004, .004), (.54, .016, .016), (.60, .034, .034), (.65, .046, .046), (.69, .050, .050)], mat, c, semente, .8, saia=False, borda=0); ex = []
    for sg, i in ((1, 0), (-1, 1)):
        y = np.linspace(.334, .690, 90); a = np.array([an(v)[i] for v in y]); k_ = ss(.660, .686, y); cam = s(a, y, .0025 - .0085 * k_); nr = un(s(a, y, 1.) - s(a, y, 0.)); ex.append(M.varre(cam, M.elipse(14, 1, 1, 3), nr, larg=.0098 * (1 - .45 * k_), alt=.0052 * (1 - .5 * k_), mat=mat, cor=b)); aa = np.linspace(.42, .92, 20) * sg; ex.append(placa(s, np.broadcast_to(aa, (14, 20)), np.broadcast_to(np.linspace(.366, .436, 14)[:, None], (14, 20)), .0045, mat, c * .96)); ex.append(placa(s, np.broadcast_to(aa, (5, 20)), np.broadcast_to(np.linspace(.424, .440, 5)[:, None], (5, 20)), .0068, mat, b, .3))
    for y in (.362, .402, .442, .482): ex.append(botao(s(0., y, .0068), [0, 0, 1], .0074, cor_botao))
    th = np.linspace(.66, 2 * PI - .66, 80); R0 = s(th, np.full(80, .690)); ot = un((R0 - [0, 0, -.012]) * [1, 0, 1]); f_ = ss(1.35, .75, np.minimum(th, 2 * PI - th)); ex.append(M.varre(R0 + ot * (.001 - .013 * f_)[:, None] - np.array([0, .006, 0]) * f_[:, None], M.elipse(14, 1, 1, 2.6), ot, larg=.0098 * (1 - .45 * f_), alt=.0054 * (1 - .5 * f_), mat=mat, cor=b)); ex.append(_elastico(s, .326, .352, .0055, mat, b, ribs=58)); o += [prende(x, esq) for x in ex]; L_ = _comp_braco(esq) - .030; iM = len(o); o += par(_manga, esq, 'trico_m', cor, L_ - .018, .0560, .0470, 1., semente + 3, None, 0., 1.1, -.052, 0); o += par(punho, esq, 'trico_m', b, L_, .028, .0385)
    def cot(sd, sg):  # cotoveleira de camurça, costurada nas costas da manga: copia a superfície e os pesos dela, para dobrar junto
        x0, yb, zb = esq.J[esq.idx['leftUpperArm']]; l1 = np.linalg.norm(esq.J[esq.idx['leftLowerArm']] - esq.J[esq.idx['leftUpperArm']]); mg = o[iM + (0 if sg > 0 else 1)]; q = mg.p * [sg, 1, 1] - [x0, yb, zb]; R_ = np.hypot(q[:, 1], q[:, 2]); k = (q[:, 0] > l1 - .05) & (q[:, 0] < l1 + .05) & (q[:, 2] < 0) & (R_ > .036); T = cKDTree(np.c_[q[k, 0], np.arctan2(q[k, 1], -q[k, 2]) * .052])
        r = np.linspace(0, 1, 13)[:, None]; t = np.linspace(0, 2 * PI, 40, endpoint=False)[None]; v = l1 + .030 * r * np.cos(t); an_ = .62 * r * np.sin(t); d, i = T.query(np.c_[v.ravel(), an_.ravel() * .052], 4); w = 1 / (d + 1e-4); w /= w.sum(1, keepdims=True); rr = (R_[k][i] * w).sum(1).reshape(v.shape) + .0006 + .0026 * np.sqrt(np.clip(1 - r ** 5, 0, 1)); m = M.grade(np.stack([x0 + v, yb + rr * np.sin(an_), zb - rr * np.cos(an_)], -1), True, mat='camurca', cor=Hx(cotovelo)); m = m.vira() if m.n[:, 2].mean() > 0 else m; m = m if sg > 0 else m.espelha(); d, i = cKDTree(mg.p).query(m.p, 1); m.j, m.w = mg.j[i].copy(), mg.w[i].copy(); return m
    if cotovelo: o += par(cot)
    return o
def gola_camisa(esq, cor='#f1efe8', mat='tecido', aberta=.10):
    """colarinho com pontas"""
    dy = float(_tronco_y(esq, .70)) - .70; c = Hx(cor); o = []; a = np.linspace(0, 2 * PI, 80, endpoint=False); pe = np.stack([np.stack([r * np.sin(a) * 1.02, np.full(80, y + dy) - .010 * np.clip(np.cos(a), 0, 1), -.012 + r * np.cos(a)], 1) for y, r in ((.680, .0610), (.700, .0590), (.722, .0575), (.728, .0562), (.723, .0545))]); o.append(_fora(M.grade(pe, True, mat=mat, cor=c)))
    u = np.linspace(0, 1, 46); v = np.linspace(0, 1, 12)[:, None]; th = aberta + 3.02 * u; tb = th + .42 * np.exp(-(u / .10) ** 1.3) + .02; T = np.stack([.0580 * np.sin(th) * 1.02, .7290 + dy - .0100 * np.clip(np.cos(th), 0, 1), -.012 + .0580 * np.cos(th)], 1); q = np.interp(u, [0, .06, .22, .5, 1], [.050, .043, .030, .026, .026]); rb = np.interp(u, [0, .10, .3, 1], [.0830, .0875, .0880, .0850]); B = np.stack([rb * np.sin(tb) * 1.04, T[:, 1] - q, -.012 + rb * np.cos(tb) * .98], 1); ot = un((T - [0, 0, -.012]) * [1, 0, 1]); P = T[None] * (1 - v[..., None]) + B[None] * v[..., None] + ot[None] * (.0085 * np.sin(PI * v ** .55))[..., None] + np.array([0, 1, 0]) * (.0045 * np.sin(PI * v ** .5))[..., None]
    f = _fora(M.grade(P, mat=mat, cor=c)); g = f.copia().vira(); g.p = g.p + g.n * .0022; b = M.varre(P[-1], M.elipse(8), np.array([0, 1., 0]), larg=.0013, alt=.0013, mat=mat, cor=c); b0 = M.varre(P[:, 0], M.elipse(8), np.array([0, 0., 1]), larg=.0013, alt=.0013, mat=mat, cor=c); ab = M.une([f, g, b, b0], mat); o += [ab, ab.espelha()]; return [acerta(x, esq, ombro=False, gola=True) for x in o]
def borboleta(esq, cor='#7e2430', bolinha='#d8c4a4', mat='tecido', y=.6930, z=.0640):
    """gravata borboleta"""
    dy = float(_tronco_y(esq, .70)) - .70; c = np.array([0, y + dy, z])
    def f(p):
        q = p - c; ax = np.abs(q[:, 0]); h = np.interp(ax, [0, .010, .022, .040, .048], [.0085, .0100, .0165, .0225, .0215]); t = np.interp(ax, [0, .010, .025, .048], [.0065, .0060, .0090, .0070]); z0 = -.9 * np.maximum(ax - .012, 0) ** 1.35; d = np.maximum(np.hypot(q[:, 1] / h, (q[:, 2] - z0) / t) - 1, 0) * 0 + (np.hypot(q[:, 1] / h, (q[:, 2] - z0) / t) - 1) * np.minimum(h, t); d = np.maximum(d, ax - .047 + .10 * np.abs(q[:, 1])); return M.funde(d, M.d_caixa(p, c + [0, 0, .003], (.0085, .0105, .0085), .005), .003)
    m = M.iso(f, c - [.055, .030, .035], c + [.055, .030, .018], .0021, mat, Hx(cor), 2); q = m.p - c; empurra(m, -.0014 * np.exp(-(np.sin(q[:, 1] * 330) / .35) ** 2) * np.exp(-((np.abs(q[:, 0]) - .016) / .009) ** 2) * (q[:, 2] > -.004))
    if bolinha is not None:
        k = np.zeros(len(m.p))
        for i in range(-5, 6):
            for j in range(-2, 3): cx, cy = i * .0092 + (.0046 if j % 2 else 0), j * .0088; k = np.maximum(k, ss(.0027, .0018, np.hypot(q[:, 0] - cx, q[:, 1] - cy)))
        m.pinta(Hx(bolinha), k * (np.abs(q[:, 0]) > .010))
    return [acerta(m, esq, ombro=False, gola=True)]

# ---------------------------------------------------------------- macacão
def macacao(esq, cor='#41679b', linha='#e3a94a', sexo='m', folga=1.10, barra=.104, semente=4, metal='latao'):
    c = Hx(cor); o = Rp.calca(esq, 'jeans', c, folga=folga, barra=barra, cintura=float(alt_y(esq, .438)), dobra=True, amassa=.9, semente=semente, alto=True); s = superf(esq, [(.36, .114, .094), (.400, .114, .095), (.440, .113, .091), (.540, .119, .093), (.600, .119, .090), (.640, .110, .083)] if sexo == 'm' else [(.36, .112, .092), (.400, .110, .089), (.440, .104, .083), (.490, .100, .081), (.545, .108, .092), (.600, .105, .084), (.640, .094, .073)]); ex = []
    y = np.linspace(.408, .592, 26); w = np.interp(y, [.408, .440, .470, .592], [1.12, .98, .72, .60]); u = np.linspace(-1, 1, 34); ex.append(placa(s, w[:, None] * u, np.broadcast_to(y[:, None], (26, 34)), .0040, 'jeans', c, .06, .0030)); a = np.linspace(0, 2 * PI, 110); cos_ = _elastico(s, .418, .440, .0045, 'jeans', c * .96, ribs=1, fundo=0.); ex.append(cos_)
    cm = lambda yy, k, n=26: s(np.linspace(-1, 1, n) * k, np.full(n, yy), .0082); nn = lambda q: un((q - [0, 0, -.012]) * [1, 0, 1])
    for yy, k in ((.584, .57), (.446, .84)): q = cm(yy, k); ex.append(costura(q, nn(q), linha))
    for sg in (1, -1): yy = np.linspace(.450, .584, 18); q = s(sg * (np.interp(yy, [.440, .470, .592], [.93, .69, .57])), yy, .0082); ex.append(costura(q, nn(q), linha))
    ab = np.linspace(-.36, .36, 20); yb = np.linspace(.478, .548, 14); ex.append(placa(s, np.broadcast_to(ab, (14, 20)), np.broadcast_to(yb[:, None], (14, 20)) + .007 * (np.abs(ab) / .36) ** 2 * (yb[:, None] < .49), .0036, 'jeans', c * 1.05, .10, .0072)); q = np.concatenate([s(np.full(9, -.335), np.linspace(.541, .486, 9), .0118), s(np.linspace(-.32, .32, 14), np.full(14, .4825), .0118), s(np.full(9, .335), np.linspace(.486, .541, 9), .0118)]); ex.append(costura(q, nn(q), linha)); q = s(ab * .92, np.full(20, .5405), .0118); ex.append(costura(q, nn(q), linha))
    J = esq.J; ys_ = lambda y: float(alt_y(esq, y)); fx = J[esq.idx['leftUpperArm']][0] / .122
    for sg in (1, -1):  # alças: sobem do peitilho, passam no ombro e cruzam nas costas
        pt = [s(sg * .50, .572, .0110), s(sg * .50, .610, .0110), np.array([sg * .066 * fx, ys_(.668), .056]), np.array([sg * .071 * fx, ys_(.6985), .014]), np.array([sg * .071 * fx, ys_(.7000), -.030]), np.array([sg * .062 * fx, ys_(.672), -.082]), s(PI - sg * .42, .610, .0110), s(PI - sg * .10, .540, .0110), s(PI + sg * .26, .450, .0100)]; cam = spline(np.array(pt), 60); ce = np.stack([cam[:, 0] * .55, np.minimum(cam[:, 1] - .02, ys_(.640)), np.full(60, -.012)], 1); up = un(cam - ce); ex.append(M.varre(cam, M.elipse(14, 1, 1, 4), up, larg=.0130, alt=.0026, mat='jeans', cor=c * .97)); p = s(sg * .50, .578, .0140); n_ = un((p - [0, 0, -.012]) * [1, 0, 1]); ex += [M.toro(p, .0092, .0018, n_, 28, 8, metal), M.esfera(p + n_ * .0008, (.0062, .0062, .0032), 18, metal, None, np.stack([un(np.cross(n_, [0, 1, 0])), [0, 1, 0], n_], 1))]
    return o + [prende(x, esq) for x in ex]

# ---------------------------------------------------------------- moletom com capuz e bolso canguru
MOLETOM = [(.326, .152, .112), (.350, .160, .122), (.400, .156, .124), (.460, .144, .117), (.530, .136, .109), (.590, .133, .102), (.630, .123, .094), (.660, .100, .082), (.690, .076, .070), (.712, .062, .060)]
def moletom(esq, cor='#4b5d3a', forro='#2f3a26', cordao='#d9d2c2', semente=0, estampa=None, mat='malha', tab=None):
    c = Hx(cor); s = superf(esq, tab or MOLETOM); a = np.linspace(0, 2 * PI, 170, endpoint=False); ys = np.linspace(.342, .712, 90); A_, Y_ = np.meshgrid(a, ys); q = np.stack([np.cos(A_) * 1.1, np.sin(A_) * 1.1, Y_ * 5], -1); d = .0050 * ruido3(q, 2.0, semente) + .0034 * np.sin(Y_ * 95 + A_ * 2 + 2 * ruido3(q, 1.3, semente + 4)) * ss(.46, .37, Y_) + .0016 * np.sin(A_ * 9 + Y_ * 60) * np.exp(-((Y_ - .60) / .05) ** 2); m = _fora(M.grade(s(A_, Y_, d), True, mat=mat, cor=c)); m = estampa(m) if estampa else m; ex = [m, _elastico(s, .326, .356, .0050, mat, c * .88, ribs=60)]
    y = np.linspace(.366, .470, 22); w = np.interp(y, [.366, .392, .455, .470], [.90, .88, .54, .52]); u = np.linspace(-1, 1, 36); ex.append(placa(s, w[:, None] * u, np.broadcast_to(y[:, None], (22, 36)), .0075, mat, c * .97, .10, .0035)); L_ = _comp_braco(esq) - .028; o = [prende(x, esq) for x in ex] + par(_manga, esq, mat, cor, L_ - .020, .0610, .0515, 1.35, semente + 3, None, .003, 1.3, -.052, 0) + par(punho, esq, mat, c * .88, L_, .030, .0390); o += _capuz(esq, cor, forro, mat, semente, None, mat, False, 1., frente=[(-.001, .620, .1035), (-.046, .650, .0995), (-.112, .702, .062)]); dy = float(_tronco_y(esq, .65)) - .65; sol = []
    for sg in (1, -1): p = np.array([[.026, .634, .1050], [.031, .612, .1150], [.034, .586, .1210], [.035, .560, .1235], [.035, .536, .1245]]) * [sg, 1, 1] + [0, dy, 0]; t = M.varre(spline(p, 26), M.elipse(8), None, larg=.0026, alt=.0026, mat='cadarco', cor=Hx(cordao)); b = M.varre(p[-1] + np.array([0, -1, 0]) * np.linspace(-.002, .011, 6)[:, None], M.elipse(8), None, larg=.0034, alt=.0034, mat='cadarco', cor=Hx(cordao) * .9); sol.append((M.une([t, b], 'cadarco'), p, dict(pai='upperChest', rig=.10, cai=.25, peso=.00045, amort=.10, raio=.002))); o.append(acerta(M.toro(p[0], .0044, .0014, (0, .25, 1), 20, 8, 'metal'), esq, ombro=False))
    return o, sol

# ---------------------------------------------------------------- gorro
def gorro(cab, cor='#c4512d', barra='#a53f21', etiqueta='#3a2618', ribs=54, folga=.020, caido=.030):
    """gorro de tricô com a barra dobrada; não aperta a orelha"""
    g = np.linspace(-180, 180, 324, endpoint=False); a0 = np.interp(np.abs(g), [0, 30, 55, 75, 95, 120, 150, 180], [33, 31, 22, 11, 3, -5, -13, -15]); rb = np.cos(np.radians(g) * ribs); t = np.linspace(0, 1, 52)[:, None] ** 1.05; A_ = a0 + (90 - a0) * t; k = np.cos(np.radians(A_)) ** .5; of = folga + .007 * np.sin(PI * np.minimum(t * 1.25, 1)) + caido * ss(.45, 1, t) + .0019 * rb * k; P = cab.casca(np.broadcast_to(g, A_.shape), A_, of); w = ss(.45, 1., t); P = P + np.stack([0 * w, -.006 * w, -.028 * w], -1); m = M.grade(P, True, uv=None, mat='trico', cor=Hx(cor)).fora(cab.C)
    v = np.array([(-1.5, .012), (-2.6, .020), (-1.8, .0275), (.8, .0315), (5, .0325), (9.5, .0320), (12.4, .0285), (13.2, .0225), (12.0, .0150)]); B = np.stack([cab.casca(g, a0 + e, o_ + .0021 * rb) for e, o_ in v]); b = M.grade(B, True, mat='trico', cor=Hx(barra)).fora(cab.C); o = [m, b]
    if etiqueta: gg, vv = np.meshgrid(np.linspace(17, 29, 10), np.linspace(2.2, 9.2, 8)); e = np.minimum(np.minimum(gg - 17, 29 - gg) / 12, np.minimum(vv - 2.2, 9.2 - vv) / 7); o.append(M.grade(cab.casca(gg, np.interp(gg, g, a0) + vv, .0335 + .0030 * np.sqrt(np.clip(e / .12, 0, 1))), mat='couro', cor=Hx(etiqueta)).fora(cab.C))
    return o
