"""Malhas do filme: Super Heavy V3, nave Starship V3, motores, torre com os bracos, base, satelite. Tudo feito por nos, medidas publicas."""
import math, numpy as np
import espaco as E
M = E.material; RB_ = 4.5
ACO = M('aco', (.66, .65, .64), .27, 1., tipo=1, par=(1.83, RB_ * math.radians(147), 26.2, 5.4, 6.8)); TEL = M('telha', (.030, .031, .034), .46, 0., tipo=2, par=(0, 12, 58, -9, 21)); ESC = M('escuro', (.055, .056, .060), .55, .3); PRETO = M('preto', (.012, .012, .014), .8, 0.)
TORRE = M('torre', (.150, .152, .158), .62, .35, tipo=6); TORREC = M('torre_c', (.25, .25, .255), .6, .3, tipo=6); CONC = M('concreto', (.36, .345, .32), .9, 0., tipo=6); BRANCO = M('branco', (.55, .56, .57), .42, 0., tipo=6)
SINO = M('sino', (.36, .30, .26), .33, 1., tipo=3, par=(0,)); SINOI = M('sino_dentro', (.10, .085, .08), .6, .5, tipo=3, par=(1, 13., 8.2, 4.6)); GRADE = M('grade', (.34, .335, .33), .42, .9); LUZB = M('luz', (1., .93, .80), 1, 0, 6., tipo=4); FOLHA = M('ouro', (.62, .47, .22), .35, 1.); PAINEL = M('painel', (.030, .035, .060), .25, .4); AMAR = M('amarelo', (.72, .48, .04), .5, 0., tipo=6); VERM = M('vermelho', (.55, .04, .03), .5, 0.)

def une(gs):
    gs = [g for g in gs if len(g[3])]; o = np.cumsum([0] + [len(g[0]) for g in gs]); return tuple(np.concatenate([g[k] for g in gs]) for k in range(3)) + (np.concatenate([g[3] + o[i] for i, g in enumerate(gs)]), np.concatenate([g[4] for g in gs]))
def move(g, M_): p, n, a, t, m = g; return p @ M_[:3, :3].T + M_[:3, 3], n @ np.linalg.inv(M_[:3, :3]), a, t, m
def revol(perf, n, mat, t0=0., t1=360., ao=1., ext=None, vira=False, Rref=None, uoff=0.):
    """superficie de revolucao: perf = [(raio, altura)], de t0 a t1 graus (0 = +x, 90 = +z)"""
    pf = np.array(perf, float); k = len(pf); th = np.radians(np.linspace(t0, t1, n + 1)); r, y = pf[:, 0], pf[:, 1]
    d = np.gradient(pf, axis=0); nn = np.c_[d[:, 1], -d[:, 0]]; nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
    if vira: nn = -nn
    c, s = np.cos(th), np.sin(th); p = np.stack([np.outer(r, c), np.repeat(y[:, None], n + 1, 1), np.outer(r, s)], -1).reshape(-1, 3); N = np.stack([np.outer(nn[:, 0], c), np.repeat(nn[:, 1][:, None], n + 1, 1), np.outer(nn[:, 0], s)], -1).reshape(-1, 3)
    Rr = Rref or max(r.max(), 1e-3); a = np.zeros((len(p), 4)); a[:, 0] = np.tile(th * Rr, k) + uoff; a[:, 1] = np.repeat(y, n + 1); a[:, 2] = np.repeat(np.broadcast_to(ao, k), n + 1); a[:, 3] = np.repeat(ext if ext is not None else np.zeros(k), n + 1)
    i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing='ij'); A = (i * (n + 1) + j).ravel(); B = A + 1; C_ = A + n + 1; D = C_ + 1; t = np.concatenate([np.c_[A, C_, B], np.c_[B, C_, D]]); return p, N, a, t.astype(np.int32), np.full(len(t), mat, np.int32)
def disco(r0, r1, y, n, mat, cima=1, ao=1.): g = revol([(r0, y), (r1, y)], n, mat, ao=ao); g[1][:] = (0, cima, 0); return g
def poli(vs, mat, nor=None, ao=1., uv=None):
    v = np.array(vs, float); n = np.cross(v[1] - v[0], v[2] - v[0]) if nor is None else np.array(nor, float); n = n / np.linalg.norm(n); k = len(v); a = np.zeros((k, 4)); a[:, 2] = ao; a[:, 0] = v[:, 0] + v[:, 2]; a[:, 1] = v[:, 1]
    if uv is not None: a[:, :2] = uv
    t = np.array([[0, i, i + 1] for i in range(1, k - 1)], np.int32); return v, np.repeat(n[None], k, 0), a, t, np.full(len(t), mat, np.int32)
def caixa(c, s, mat, ao=1., R_=None):
    c, h = np.array(c, float), np.array(s, float) / 2; gs = []
    for e in range(3):
        for sg in (-1, 1):
            u, w = (e + 1) % 3, (e + 2) % 3; q = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v = np.zeros(3); v[e] = sg * h[e]; v[u] = a * h[u]; v[w] = b * h[w]; q.append(v)
            n = np.zeros(3); n[e] = sg; gs.append(poli(q, mat, n, ao))
    g = une(gs); p = g[0]; nn = g[1]
    if R_ is not None: p = p @ R_.T; nn = nn @ R_.T
    p = p + c; a = g[2]; a[:, 0] = p[:, 0] + p[:, 2]; a[:, 1] = p[:, 1]; return p, nn, a, g[3], g[4]
def viga(a, b, l, mat, h=None, ao=1., pontas=False):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L_ = np.linalg.norm(d); d = d / L_; up = np.array([0, 1., 0]) if abs(d[1]) < .9 else np.array([1., 0, 0]); x = E.un(np.cross(up, d)); y = np.cross(d, x); h = h or l; gs = []
    for s, o, ws, wo in ((x, y, l / 2, h / 2), (-x, y, l / 2, h / 2), (y, x, h / 2, l / 2), (-y, x, h / 2, l / 2)): gs.append(poli([a + s * ws - o * wo, b + s * ws - o * wo, b + s * ws + o * wo, a + s * ws + o * wo], mat, s, ao))
    if pontas: gs += [poli([a + x * l / 2 * i + y * h / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], mat, -d, ao), poli([b + x * l / 2 * i + y * h / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], mat, d, ao)]
    return une(gs)
def tubo(a, b, r, mat, n=8, ao=1.):
    a, b = np.array(a, float), np.array(b, float); d = b - a; g = revol([(r, 0), (r, np.linalg.norm(d))], n, mat, ao=ao); return move(g, E.T(*a) @ E.olha(d, (1, .01, .02)))
def chapa(contorno, esp, mat_f, mat_t, mat_b=None, eixo=2, uvR=None):
    """contorno 2D (x, y) com espessura no eixo z; face +z = mat_f, face -z = mat_t"""
    c = np.array(contorno, float); ar = .5 * np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]); c = c if ar > 0 else c[::-1]; f = np.c_[c, np.full(len(c), esp / 2)]; t = np.c_[c, np.full(len(c), -esp / 2)]; gs = [poli(f, mat_f, (0, 0, 1), uv=c), poli(t, mat_t, (0, 0, -1), uv=c)]
    for i in range(len(c)): j = (i + 1) % len(c); e = c[j] - c[i]; gs.append(poli([f[i], t[i], t[j], f[j]], mat_b if mat_b is not None else mat_t, (e[1], -e[0], 0)))
    return une(gs)

# ------------------------------------------------------------------ motores
def sino(re=.65, h=2.0, rt=.13):
    x = np.linspace(0, 1, 9); r = re - (re - rt) * (x ** 1.75); y = x * h; f = revol(list(zip(r + .02, y)) + [(rt + .16, h + .05), (rt + .20, h + .5), (rt + .05, h + .9)], 20, SINO, ext=np.r_[x * .0, 0, 0, 0]); d = revol(list(zip(r - .015, y + .005)), 20, SINOI, ext=x, vira=True, ao=np.linspace(.9, .3, 9)); return une([f, d, disco(re - .03, re + .035, 0, 20, SINO, -1)])
# ------------------------------------------------------------------ Super Heavy (bloco 3): 72,3 m, 33 motores, 3 grades
RB, HB, SB = 4.5, 72.3, 1.7
def aneis(R, y0, y1, passo=1.83): return [(R, y) for y in np.r_[np.arange(y0, y1, passo * 2), y1]]
def booster():
    gs = [revol(aneis(RB, SB, 68.7), 96, ACO), revol([(RB - .05, SB), (RB - .05, SB + 2.3)], 64, ESC, vira=True, ao=.5), disco(RB - .05, RB, SB, 64, ACO, -1), disco(0, RB - .05, SB + 2.0, 48, ESC, -1, .35)]
    gs += [revol([(RB, 68.7), (RB + .06, 68.75), (RB + .06, 69.15), (RB, 69.2)], 96, ACO), revol([(RB, 71.5), (RB + .05, 71.55), (RB + .05, 72.25), (RB, 72.3)], 96, ACO), disco(RB - .45, RB, 72.3, 96, ACO, 1), revol([(RB - .45, 71.5), (RB - .45, 72.3)], 64, ESC, vira=True)]
    gs += [revol([(4.3, 69.2), (4.0, 69.6), (3.0, 70.5), (1.6, 71.0), (.01, 71.2)], 48, ESC, ao=.6), disco(4.2, RB, 69.2, 64, ESC, 1, .6)]
    for k in range(40): # treliça da separacao a quente
        t0, t1 = 2 * math.pi * k / 40, 2 * math.pi * (k + 1) / 40; r = RB - .14; a = (r * math.cos(t0), 69.15, r * math.sin(t0)); b = (r * math.cos(t1), 71.55, r * math.sin(t1)); a2 = (r * math.cos(t1), 69.15, r * math.sin(t1)); b2 = (r * math.cos(t0), 71.55, r * math.sin(t0)); gs += [viga(a, b, .13, ACO), viga(a2, b2, .13, ACO)]
    for az in (45, 135, 225, 315): # carenagens laterais
        c, s = math.cos(math.radians(az)), math.sin(math.radians(az)); g = revol([(.05, 3.0), (.55, 4.4), (.80, 6.5), (.80, 21.), (.5, 23.6), (.05, 25.0)], 14, ACO); gs.append(move(g, E.T((RB + .02) * c, 0, (RB + .02) * s)))
    c, s = math.cos(math.radians(200)), math.sin(math.radians(200)); gs.append(caixa(((RB + .1) * c, 45, (RB + .1) * s), (.3, 44, .42), ACO, R_=None))
    return une(gs)
def motores_sh():
    v = [(.92 * math.cos(math.radians(a)), .92 * math.sin(math.radians(a))) for a in (90, 210, 330)] + [(2.42 * math.cos(2 * math.pi * (k + .5) / 10), 2.42 * math.sin(2 * math.pi * (k + .5) / 10)) for k in range(10)] + [(3.80 * math.cos(2 * math.pi * k / 20), 3.80 * math.sin(2 * math.pi * k / 20)) for k in range(20)]; return np.array(v)
def grade_aleta(l=5.0, c=5.0, e=.62, n=7):
    """aleta em grade: raiz em x=0, sai em +x; largura em z"""
    gs = []; w = l / 2; gs += [caixa((c / 2 + .35, 0, sg * w), (c, e, .10), GRADE) for sg in (-1, 1)] + [caixa((.35, 0, 0), (.12, e * 1.15, l), GRADE), caixa((c + .35, 0, 0), (.10, e, l), GRADE)]
    for k in range(-n, 2 * n + 1): # grade em losango
        for sg in (-1, 1):
            p = l / n; z0 = -w + k * p; pts = []
            for x in (0, c): z = z0 + sg * x if sg > 0 else z0 + c - x; pts.append((x, z))
            (xa, za), (xb, zb) = pts
            if max(za, zb) < -w or min(za, zb) > w: continue
            d = zb - za
            def cort(x, z, zl): return x + (zl - z) * (xb - xa) / d, zl
            if za < -w: xa, za = cort(xa, za, -w)
            if za > w: xa, za = cort(xa, za, w)
            if zb < -w: xb, zb = cort(xb, zb, -w)
            if zb > w: xb, zb = cort(xb, zb, w)
            if math.hypot(xb - xa, zb - za) < .15: continue
            gs.append(viga((xa + .35, 0, za), (xb + .35, 0, zb), .055, GRADE, e * .92))
    gs += [tubo((-.4, 0, 0), (.5, 0, 0), .42, ESC, 12), caixa((.05, -.55, 0), (.75, .5, 1.5), ESC)]; return une(gs)
# ------------------------------------------------------------------ nave (bloco 3): 52,1 m. Barriga (telhas) = +x; costas = -x
HN, YO = 52.1, 37.3
def ogiva(y):
    Lo = HN - YO + .55; ro = (RB ** 2 + Lo ** 2) / (2 * RB); return np.sqrt(np.maximum(ro ** 2 - (np.asarray(y, float) - YO) ** 2, 0)) - (ro - RB)
def nave():
    ys = np.r_[np.linspace(YO, 50.6, 17), np.linspace(50.8, 51.9, 6)]; per = [(RB, 0)] + aneis(RB, 1.83, YO)[:-1] + [(float(ogiva(y)), float(y)) for y in ys] + [(.02, 52.1)]
    tp = [(r + .055, y) for r, y in per[:-1]] + [(.02, 52.16)]; A = 97.
    tb = revol(tp, 72, TEL, -A, A, Rref=RB); tb[2][:, 3] = np.clip(np.cos(tb[2][:, 0] / RB) * 1.15, 0, 1) * np.interp(tb[2][:, 1], [0, 3, 40, 52], [1, .85, .95, 1.1]); gs = [revol(per, 64, ACO, A, 360 - A), tb]
    pf = np.array(per); pt = np.array(tp)
    for sg in (-1, 1): # borda das telhas
        a = math.radians(sg * A); c, s = math.cos(a), math.sin(a); q = []
        for i in range(len(pf) - 1): gs.append(poli([(pf[i, 0] * c, pf[i, 1], pf[i, 0] * s), (pt[i, 0] * c, pt[i, 1], pt[i, 0] * s), (pt[i + 1, 0] * c, pt[i + 1, 1], pt[i + 1, 0] * s), (pf[i + 1, 0] * c, pf[i + 1, 1], pf[i + 1, 0] * s)], TEL, (-s * sg, 0, c * sg)))
    gs += [revol([(RB - .05, 0), (RB - .05, 4.2)], 64, ESC, vira=True, ao=.45), disco(RB - .05, RB + .02, 0, 64, ACO, -1), disco(0, RB - .05, 3.9, 48, ESC, -1, .3)]
    gs += [caixa((-(RB + .10), 19, 0), (.28, 34, .5), ACO), caixa((-RB * .92, 20, -RB * .42), (.2, 26, .3), ACO)]
    for sg in (-1, 1): # carenagem das dobradicas de tras e pinos da captura
        gs.append(move(revol([(.05, .4), (.52, 1.2), (.58, 3.), (.58, 12.), (.5, 13.4), (.05, 14.8)], 14, ACO), E.T(-.25, 0, sg * (RB + .05)))); gs += [tubo((-.9, 38.4, sg * (RB - .3)), (-.9, 38.4, sg * (RB + .72)), .20, ESC, 12), caixa((-.9, 38.4, sg * (RB + .02)), (.9, .9, .22), ACO)]
    return une(gs)
def _quente(g): g[2][:, 3] = .8; return g
def aba_tras(): # raiz em x=0 (dobradica no eixo y), sai em +x
    return _quente(chapa([(0, .7), (0, 13.3), (1.3, 13.0), (4.6, 7.4), (4.75, 1.6), (4.2, .7)], .42, TEL, ACO, TEL))
def aba_frente(): return _quente(chapa([(0, 0), (.9, 6.9), (1.7, 6.6), (3.35, 2.9), (3.3, .5), (2.9, 0)], .32, TEL, ACO, TEL))
def porta(): g = revol([(RB + .03, 35.2), (RB + .03, 36.0)], 20, PRETO, 180 - 48, 180 + 48, ao=.6); return g
def satelite():
    gs = [caixa((0, 0, 0), (6.6, .16, 3.1), BRANCO), caixa((0, .10, 0), (6.5, .05, 3.0), PAINEL), caixa((0, -.12, 0), (6.2, .10, 2.7), ESC)] + [caixa((x, -.2, z), (1.15, .07, 1.0), BRANCO) for x in (-2.2, -.7, .8, 2.3) for z in (-.7, .7)] + [caixa((x, .14, 0), (.04, .02, 3.0), GRADE) for x in np.linspace(-2.8, 2.8, 8)]; return une(gs)
# ------------------------------------------------------------------ torre e base. Foguete no eixo x=z=0; torre em -x
XT, WT, HT = -19.5, 5.9, 141.
def torre(det=1):
    gs = []; ns = 17; ys = np.linspace(0, HT - 5, ns + 1); q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for a, b in q: gs.append(viga((XT + a * WT, 0, b * WT), (XT + a * WT, HT - 5, b * WT), .95, TORRE))
    for i, y in enumerate(ys):
        for k in range(4):
            a, b = q[k], q[(k + 1) % 4]; A = np.array((XT + a[0] * WT, y, a[1] * WT)); B = np.array((XT + b[0] * WT, y, b[1] * WT))
            if y > 0: gs.append(viga(A, B, .55, TORRE, .75))
            if i < ns:
                dy = ys[i + 1] - y; Mc = (A + B) / 2
                if k == 1 or k == 3 or True: gs += [viga(A + (0, .2, 0), Mc + (0, dy, 0), .34, TORRE), viga(B + (0, .2, 0), Mc + (0, dy, 0), .34, TORRE)]
        if det and 0 < i < ns: gs.append(caixa((XT - 1.5, y + .1, 0), (7.4, .12, 10.6), TORRE, .8))
    gs += [caixa((XT - 2.6, (HT - 6) / 2, 1.8), (3.0, HT - 6, 3.2), TORREC, .8)]
    for z in (-3.6, -2.7, -1.9): gs.append(tubo((XT - 4.9, 0, z), (XT - 4.9, HT - 8, z), .27, TORREC, 8))
    for z in (4.2, 4.8): gs.append(tubo((XT + WT + .3, 0, z), (XT + WT + .3, HT - 6, z), .16, TORREC, 6))
    gs += [caixa((XT, HT - 4.2, 0), (13.6, 1.0, 13.6), TORRE), caixa((XT + 1, HT - 2.0, 0), (10.5, 3.6, 6.0), TORREC), caixa((XT + 5.5, HT - 1.6, 0), (3.2, 2.6, 8.6), TORRE)]
    for a, b in q: gs += [viga((XT + a * 6.6, HT - 3.7, b * 6.6), (XT + a * 6.6, HT - 2.5, b * 6.6), .10, TORREC)]
    for k in range(4): a, b = q[k], q[(k + 1) % 4]; gs += [viga((XT + a[0] * 6.6, HT - h_, a[1] * 6.6), (XT + b[0] * 6.6, HT - h_, b[1] * 6.6), .08, TORREC) for h_ in (2.5, 3.1)]
    gs += [tubo((XT, HT, 0), (XT, HT + 9, 0), .09, TORREC, 6)]; return une(gs)
def carro(): # carrinho que sobe e desce na torre (y local 0 = topo do trilho dos bracos)
    x = XT + WT + .9; gs = []
    for y in (-8.5, 1.2): gs += [viga((x, y, -7.2), (x, y, 7.2), 1.0, TORRE, 1.2)]
    for z in (-7.0, -2.4, 2.4, 7.0): gs.append(viga((x, -8.5, z), (x, 1.2, z), .8, TORRE))
    gs += [viga((x, -8.5, -7), (x, 1.2, -2.4), .4, TORRE), viga((x, -8.5, 7), (x, 1.2, 2.4), .4, TORRE), viga((x, 1.2, -2.4), (x, -8.5, 2.4), .4, TORRE)]
    for sg in (-1, 1): gs += [viga((x, 1.2, sg * 6.8), (XT - WT - .8, 1.2, sg * 6.8), .6, TORRE), viga((x, -8.5, sg * 6.8), (XT - WT - .8, -8.5, sg * 6.8), .6, TORRE), tubo((x + .9, -8.8, sg * 5.6), (x + .9, 1.6, sg * 5.6), .55, TORREC, 12)]
    gs += [tubo((x - .2, 1.2, 0), (x - .2, 60, 0), .10, ESC, 6)]; return une(gs)
XP, ZP, LB = XT + WT + 1.8, 5.6, 21.5
def braco(): # um braco: dobradica na origem, sai em +x; face de dentro em -z ... trilho em cima
    gs = []; n = 7; hs = np.linspace(7.2, 3.0, n + 1); xs = np.linspace(0, LB, n + 1); w = 2.3
    for z in (0, w): gs += [viga((xs[i], 0, z), (xs[i + 1], 0, z), .55, TORRE) for i in range(n)] + [viga((xs[i], -hs[i], z), (xs[i + 1], -hs[i + 1], z), .5, TORRE) for i in range(n)] + [viga((xs[i], 0, z), (xs[i], -hs[i], z), .36, TORRE) for i in range(n + 1)] + [viga((xs[i], 0 if i % 2 else -hs[i], z), (xs[i + 1], -hs[i + 1] if i % 2 else 0, z), .30, TORRE) for i in range(n)]
    gs += [viga((xs[i], y, 0), (xs[i], y, w), .3, TORRE) for i in range(n + 1) for y in (0, -hs[i])] + [viga((xs[i], 0, 0), (xs[i + 1], 0, w), .22, TORRE) for i in range(n)]
    gs += [caixa((LB * .60, .55, -.15), (LB * .72, .55, .95), TORREC), caixa((LB * .60, .95, -.15), (LB * .70, .22, .55), ESC), caixa((LB * .60, -.9, -.42), (LB * .70, .9, .30), AMAR if False else TORREC)]; return une(gs)
def mesa(): # mesa de lancamento da base 2
    h = 17.2; gs = [caixa((sx * 11., h / 2 - .5, 0), (5.5, h - 1, 24), CONC) for sx in (-1, 1)] + [caixa((0, h - 1.4, sz * 9.6), (17, 2.4, 5.0), TORRE) for sz in (-1, 1)] + [caixa((sx * 7.6, h - 1.4, 0), (3.4, 2.4, 15), TORRE) for sx in (-1, 1)]
    gs += [revol([(5.6, h - 1.2), (5.6, h + .5), (6.7, h + .5), (6.7, h - 1.2)], 48, TORREC), revol([(5.0, h - 2.2), (5.6, h - 1.2)], 48, ESC, vira=True)]
    for k in range(20): a = 2 * math.pi * k / 20; gs.append(caixa((5.2 * math.cos(a), h + .15, 5.2 * math.sin(a)), (.5, .9, .5), ESC))
    for sg in (-1, 1): gs.append(poli([(-8, .2, sg * 22), (8, .2, sg * 22), (8, 9.5, 0), (-8, 9.5, 0)], ESC, (0, .9, sg * .44)))
    for x, z in ((-13.9, -9), (-13.9, 9), (13.9, -9), (13.9, 9)): gs.append(tubo((x, 0, z), (x, h - 1, z), .45, TORREC, 10))
    return une(gs)
def braco_nave(): # braco que abastece a nave: recolhe girando
    gs = []; L_ = 11.5
    for y in (0, -3.4):
        for z in (-1.4, 1.4): gs.append(viga((0, y, z), (L_, y, z), .4, TORRE))
    for i in range(6): x = L_ * i / 5; gs += [viga((x, 0, z), (x, -3.4, z), .26, TORRE) for z in (-1.4, 1.4)] + [viga((x, y, -1.4), (x, y, 1.4), .26, TORRE) for y in (0, -3.4)]
    gs += [viga((L_ * i / 5, 0, z), (L_ * (i + 1) / 5, -3.4, z), .22, TORRE) for i in range(5) for z in (-1.4, 1.4)] + [caixa((L_ + .5, -1.7, 0), (1.2, 4.2, 3.4), TORREC)]; return une(gs)
def tanques(sem=3):
    r = np.random.default_rng(sem); gs = []
    for i in range(7):
        for j in range(2): x, z = -78 - j * 15, -60 + i * 14; gs.append(move(revol([(0.01, 0), (5.2, 0), (5.2, 24), (4.6, 26), (2.5, 27.3), (.01, 27.8)], 28, BRANCO), E.T(x, 0, z)))
    for i in range(6): gs.append(move(revol([(.01, 0), (2.2, .6), (2.2, 25), (.01, 25.6)], 18, BRANCO), E.T(-128 - i * 7.5, 3.2, -30) @ E.R('x', 90)))
    for _ in range(26): x, z = -r.uniform(60, 260), r.uniform(-170, 170); s = (r.uniform(5, 22), r.uniform(3, 9), r.uniform(5, 18)); gs.append(caixa((x, s[1] / 2, z), s, [CONC, BRANCO, TORREC][r.integers(3)]))
    for x, z in ((-45, -48), (-45, 48), (30, -60), (34, 62), (-110, 90), (-110, -100)): gs += [viga((x, 0, z), (x, 34, z), .5, TORREC), caixa((x, 34.5, z), (2.4, 1.2, 2.4), TORREC)]
    return une(gs)
