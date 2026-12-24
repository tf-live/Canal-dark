"""Cabelos esculpidos em mechas, no estilo das imagens de referência. Cada penteado devolve malhas presas à cabeça
e, quando há mecha solta, os ossos que a física balança."""
import numpy as np, math
import malha as M
from malha import Malha, mecha, ss, un, spline, cor as Hx
R_ = np.random.RandomState

def ang(p, cab): d = un(np.asarray(p) - cab.C); return np.degrees(np.arctan2(d[..., 0], d[..., 2])), np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
def fora(cab): return lambda c: un(np.asarray(c) - (cab.C + np.array([0, -.02, -.01])))
def pts(cab, lista):
    """[(giro, altura, afastamento)] -> pontos no espaço"""
    a = np.array(lista, float); return cab.casca(a[:, 0], a[:, 1], a[:, 2])
def corre(cab, giro, alt, rumo, comp, n=9, lev=(.004, .03, .035, .03, .02), baixa=.52):
    """mecha que nasce no couro cabeludo e escorre pela cabeça na direção rumo (vetor ou função da posição)"""
    p = cab.casca(giro, alt); q = [p]; h = comp / (n - 1); f = fora(cab)
    for i in range(n - 1):
        nn = f(p); v = np.asarray(rumo(p, i / (n - 1)) if callable(rumo) else rumo, float); v = un(v - nn * (v @ nn)); d = un(p + v * h - cab.C); p = cab.C + d * float(cab.raio(d[None])[0]); q.append(p)
    q = np.array(q); d = un(q - cab.C); s = np.linspace(0, 1, n); el = np.degrees(np.arcsin(np.clip(d[:, 1], -1, 1))); return q + d * (np.interp(s, np.linspace(0, 1, len(lev)), lev) * (1 - baixa * ss(48, 80, el)))[:, None]

def linha_couro(tab):
    """linha onde o cabelo começa: {giro: altura}. Simétrica se só vierem giros positivos"""
    t = sorted(tab); g = np.array([x[0] for x in t], float); a = np.array([x[1] for x in t], float)
    if g[0] >= 0: g = np.r_[-g[::-1], g]; a = np.r_[a[::-1], a]; g, i = np.unique(g, return_index=True); a = a[i]
    return lambda x: np.interp((np.asarray(x) + 180) % 360 - 180, g, a)
CURTO = [(0, 38), (30, 37.5), (42, 36), (50, 30), (57, 18), (62, 4), (66, -10), (69, -27), (78, -28), (83, -6), (92, 2), (104, -6), (112, -20), (125, -34), (150, -39), (180, -40)]
def capa(cab, linha, alto=.016, borda=.03, cor='#3d2d25', nu=200, nv=46, mat='cabelo', topo=None, vol=None, semente=0):
    """casca de cabelo colada na cabeça, com o afastamento crescendo a partir da linha do couro"""
    g = np.linspace(-180, 180, nu, endpoint=False); a0 = linha(g); t = np.linspace(0, 1, nv) ** 1.25; A = a0[None] + t[:, None] * (90 - a0)[None]; G = np.broadcast_to(g, A.shape); dist = np.radians(A - a0[None]) * .21; h = alto if vol is None else vol(G, A); of = h * np.sqrt(np.clip(dist / borda, 0, 1)) - .0015 * (dist < 1e-6); P = cab.casca(G, A, of); m = M.grade(P, True, uv=np.stack([np.linspace(0, 1, nu)[None] * 3.9 + 4 * (700 + semente) + 0 * A, (90 - A) / 45], -1), mat=mat, cor=Hx(cor)).fora(cab.C); return m
def pelos(P, N, D, comp, larg, cores, mat='pelo', gruda=.35):
    """muitos fios curtos (cones de 3 lados) deitados na direção D"""
    n = len(P); D = un(D - N * (D * N).sum(1, keepdims=True)); d = un(D + N * gruda); a1 = N; a2 = np.cross(d, N); an = np.array([0, 2.094, 4.189]); b = P[:, None] + (a1[:, None] * np.cos(an)[None, :, None] + a2[:, None] * np.sin(an)[None, :, None]) * larg[:, None, None]; tip = P + d * comp[:, None]; V = np.concatenate([b, tip[:, None]], 1).reshape(-1, 3); i = np.arange(n)[:, None] * 4; T = np.concatenate([np.concatenate([i + k, i + (k + 1) % 3, i + 3], 1) for k in range(3)]); m = Malha(V, T, None, np.repeat(cores, 4, 0), mat, n=np.zeros((len(V), 3))); rad = np.concatenate([b - P[:, None], d[:, None] * .001], 1).reshape(-1, 3); fc = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); r = (fc * rad[T[:, 0]]).sum(1) < 0; m.tri[r] = m.tri[r][:, ::-1]; m.n = un(np.repeat(N[:, None], 4, 1).reshape(-1, 3) * .7 + un(rad) * .45); return m
def pelos_capa(cab, linha, n, regiao, rumo, cores, comp=(.010, .018), larg=(.0009, .0016), alto=.018, semente=0, borda=.03):
    """fios curtos por cima da capa: o degradê do lado, a nuca, a barba cheia"""
    r = R_(semente); g = r.uniform(-180, 180, n * 6); a = np.degrees(np.arcsin(r.uniform(-.75, 1, n * 6))); a0 = linha(g); k = (a > a0) & (r.rand(n * 6) < regiao(g, a)); g, a = g[k][:n], a[k][:n]; dist = np.radians(a - linha(g)) * .21; of = alto * np.sqrt(np.clip(dist / borda, 0, 1)); P = cab.casca(g, a, of - .001); N = un(P - cab.C); D = rumo(P, g, a) + r.normal(0, .16, P.shape); m = len(P); return pelos(P, N, D, r.uniform(*comp, m), r.uniform(*larg, m), cores(r, g, a), gruda=.16)

# ---------------------------------------------------------------- TiCo: topete penteado para o lado, lados curtos e grisalhos
def topete(cab, cor='#2e2520', luz='#4a3d35', escuro='#1c1613', grisalho=.85, lado=1, semente=1, alto=1.):
    r = R_(semente); s = lado; c0, c1, ce = Hx(cor), Hx(luz), Hx(escuro); ln = linha_couro(CURTO); ms = []; f = fora(cab); vol = lambda G, A: .0165 + .006 * ss(20, 50, A); ms.append(capa(cab, ln, cor=escuro, vol=vol)); L = lambda p, l, e, **k: ms.append(mecha(p, l, e, fora=f, mat='cabelo', **{**dict(cor0=c0 * r.uniform(.92, 1.12), cor1=c1 * r.uniform(.9, 1.1)), **k})); h = alto
    # 1. redemoinho: mechas que saem do topo e descem por trás e pelos lados, cobrindo tudo
    topo = un(cab.casca(s * 60, 80) - cab.C)
    for anel, (c, l0, n, z) in enumerate(((.24, .025, 15, 0.), (.185, .031, 13, 9.), (.12, .036, 11, 4.))):
        for i in range(n):
            g = -170 + 340 * i / (n - 1) + z + r.uniform(-3, 3)
            if -64 < g * s < 58: continue
            a0 = (80, 66, 76)[anel]; L(corre(cab, g, a0, lambda p, t, g=g: np.array([math.sin(math.radians(g)), -.25 - .5 * t, math.cos(math.radians(g))]), c + r.uniform(-.015, .015), lev=(l0 * h, (l0 + .003) * h, (l0 + .004) * h, (l0 + .001) * h, .020)), .027, .0135, sulcos=4, raiz=.55, barriga=.45)
    # 2. lateral do lado para onde o cabelo vai: nasce na testa e escorre para trás
    for g, a, c, e in [(-34, 41, .20, .026), (-41, 37, .19, .025), (-47, 33, .17, .024), (-53, 27, .155, .022), (-58, 20, .13, .020), (-66, 27, .13, .024), (-80, 31, .13, .025), (-96, 33, .13, .025), (-114, 32, .12, .025), (-134, 30, .11, .024), (-154, 29, .11, .023), (-174, 28, .10, .023)]: L(corre(cab, s * g, a, lambda p, t: np.array([-s * .25, .12 - .62 * t, -.95]), c, lev=(.004, e * .75, e * .90, e * .88, e * .70)), .0235, .0125, sulcos=4, raiz=.60, barriga=.45)
    # 3. do outro lado da risca: cheio, nasce na risca e cai para fora
    for g, a, c, e in [(43, 38, .115, .030), (48, 44, .135, .036), (55, 50, .155, .038), (52, 33, .10, .030), (64, 56, .165, .038), (76, 54, .155, .037), (90, 52, .150, .036), (106, 50, .145, .035), (124, 47, .135, .033), (143, 44, .13, .031), (162, 42, .125, .030), (62, 34, .11, .034), (74, 32, .11, .034), (88, 31, .11, .033), (104, 31, .11, .032), (122, 30, .11, .031), (142, 30, .11, .030)]: L(corre(cab, s * g, a, lambda p, t: np.array([s * (.75 - .55 * t), .20 - 1.05 * t, -.55]), c, lev=(.010, e * .84, e * .98, e * .93, e * .62)), .0235, .0130, sulcos=4, raiz=.62, barriga=.4)
    # 4. o topete: rolos grandes que nascem na linha da testa, sobem com volume e deitam para o lado
    def fluxo(p, t): return np.array([-s * (.50 + .45 * t), .80 - 1.0 * t, -.32 - .50 * t])
    for i, g in enumerate(np.linspace(41, -33, 10)):
        a = 38.0 - 1.0 * abs(g) / 36; c = .265 - .011 * i + r.uniform(-.012, .012); v = h * (1.04 - .28 * (i / 9) ** 1.5) * r.uniform(.94, 1.06); L(corre(cab, s * g, a, fluxo, c, n=10, lev=(.003, .024 * v, .034 * v, .037 * v, .036 * v, .033 * v, .029)), .0245, .0170, sulcos=5, fundo=.22, raiz=.80, barriga=.42, giro=s * .12)
    # 5. por cima: mechas que cruzam o topo e terminam em ponta solta, como massinha
    for g, a, c, e in [(33, 47, .25, .042), (20, 52, .26, .046), (4, 52, .235, .046), (-13, 50, .20, .042), (-27, 47, .165, .036), (46, 56, .26, .043), (38, 68, .23, .042), (66, 68, .22, .040), (-38, 42, .15, .031), (12, 66, .20, .046)]: L(corre(cab, s * g, a, lambda p, t: np.array([-s * (.74 + .1 * t), .50 - .72 * t, -.38 - .35 * t]), c, n=10, lev=(.020, e * .84 * h, e * h, e * h, e * .95 * h, e * .93 * h, e * 1.04 * h)), .0205, .0125, sulcos=4, fundo=.24, raiz=.40, barriga=.40, giro=s * .20)
    # pontas que aparecem no contorno, vistas de frente
    for q, l, e in (([(.140, 1.150, .148), (.105, 1.243, .135), (.052, 1.288, .095), (-.004, 1.306, .055)], .021, .0125), ([(.085, 1.146, .172), (.022, 1.238, .166), (-.042, 1.280, .115), (-.100, 1.300, .070)], .021, .0125), ([(.015, 1.146, .182), (-.044, 1.211, .186), (-.102, 1.250, .134), (-.156, 1.268, .085)], .020, .0120), ([(-.050, 1.143, .176), (-.104, 1.182, .174), (-.156, 1.208, .124), (-.203, 1.224, .072)], .019, .0115), ([(-.108, 1.138, .154), (-.156, 1.150, .138), (-.200, 1.158, .088), (-.232, 1.172, .042)], .018, .0110), ([(.172, 1.170, .110), (.200, 1.196, .070), (.222, 1.188, .025), (.250, 1.160, -.010)], .018, .0110)): L(np.array(q) * [s, 1, 1], l, e, sulcos=4, fundo=.24, perfil=([0, .10, .45, .80, .95, 1], [.80, .95, 1., .84, .60, .30]))
    # lados: fios curtos, grisalhos perto da têmpora
    def cores(q, g, a): n = len(g); base = c0 * .9 + (c1 * 1.15 - c0 * .9) * q.rand(n)[:, None]; t = grisalho * ss(32, 12, a) * (.30 + .70 * ss(150, 70, np.abs(g))) * (.30 + .70 * ss(-26, -12, a)); k = np.clip(t + q.normal(0, .22, n), 0, 1)[:, None] * (q.rand(n)[:, None] < .30 + .62 * t[:, None]); return base * (1 - k) + np.array([.60, .585, .565]) * q.uniform(.75, 1.10, n)[:, None] * k
    ms.append(pelos_capa(cab, ln, 11000, lambda g, a: ss(40, 30, a), lambda P, g, a: np.stack([0 * a, -.95 + 0 * a, -.55 + 0 * a], 1), cores, comp=(.012, .024), larg=(.0007, .0012), alto=.0180, semente=semente + 3)); return ms, []

# ---------------------------------------------------------------- Polly: coque alto bagunçado, risca no meio, franja cortina e mechas soltas
PRESO = [(0, 41.5), (18, 41.5), (30, 38), (42, 31), (54, 18), (62, 2), (67, -14), (74, -18), (82, -4), (92, 4), (104, -8), (112, -24), (125, -36), (150, -40), (180, -41)]
def coque(cab, cor='#2a1a12', luz='#674128', escuro='#170d08', semente=2, esq=None, centro=(.014, 1.262, -.060), tam=1., solto=True):
    r = R_(semente); c0, c1, ce = Hx(cor), Hx(luz), Hx(escuro); ln = linha_couro(PRESO); f = fora(cab); ms = [capa(cab, ln, cor=escuro, vol=lambda G, A: .012 + .008 * ss(60, 0, A))]; ce_ = np.array(centro); d = un(ce_ - cab.C); base = cab.C + d * (float(cab.raio(d[None])[0]) + .014); L = lambda *a, **k: ms.append(mecha(*a, fora=k.pop('fora', f), mat='cabelo', **k))
    # 1. cabelo puxado para o coque: rolos do lado e da nuca subindo até a base dele
    def puxa(g, a, vol, larg, alt, k, cor0=None, of0=.008):
        p0 = cab.casca(g, a, of0); q = [p0]; n = 10; d0, d1 = un(p0 - cab.C), un(base - cab.C); om = math.acos(np.clip(d0 @ d1, -1, 1))
        for i in range(1, n): t = i / (n - 1); u = (math.sin((1 - t) * om) * d0 + math.sin(t * om) * d1) / math.sin(om); u = un(u + np.array([0, -k * math.sin(math.pi * min(t * 1.25, 1)), 0])); q.append(cab.C + u * (float(cab.raio(u[None])[0]) + of0 * (1 - t) + vol * math.sin(math.pi * min(t * .92 + .10, 1)) ** .8 + .006 * t))
        cc = c0 * r.uniform(.88, 1.20) if cor0 is None else cor0; L(np.array(q), larg, alt, cor0=cc, cor1=c0 * .95, sulcos=4, fundo=.24, perfil=([0, .12, .5, .85, 1], [.45, .9, 1., .75, .45]))
    for sg in (1, -1):
        for g, a, v, k in [(60, 40, .017, .10), (66, 30, .024, .16), (71, 20, .031, .22), (75, 10, .036, .27), (79, 1, .038, .30), (84, -5, .036, .28), (102, -2, .034, .20), (112, -14, .032, .16), (124, -26, .030, .12), (140, -34, .028, .08), (160, -38, .026, .04)]: puxa(sg * g, a, v, .0240, .0165, k)
        for g, a, v, k in [(1., 42, .008, 0), (3, 43.5, .009, 0), (7, 45, .011, 0), (14, 47, .013, .01), (24, 48, .016, .02), (36, 47, .019, .04), (48, 44, .023, .07)]: puxa(sg * g, a, v, .0175, .0125, k, of0=.012)
    puxa(180, -38, .026, .024, .016, 0)
    # 2. coque: laços embolados, largo e bagunçado, com fios que escapam
    for i in range(32):
        t = i / 32 * 2 * math.pi + r.uniform(-.2, .2); el = r.uniform(-.4, 1.); k = .55 + .45 * r.rand(); o = ce_ + np.array([math.cos(t) * .098 * k, .010 + .034 * el - .022 * k * abs(math.cos(t)), math.sin(t) * .055 * k]) * tam; e = un(np.array([-math.sin(t) + r.normal(0, .45), r.normal(.10, .50), math.cos(t) + r.normal(0, .45)])); a_ = un(np.cross(e, [0, 1, .01])); b_ = np.cross(e, a_); rr = r.uniform(.036, .056) * tam; w = r.uniform(0, 6.28); an = np.linspace(w, w + r.uniform(3.6, 5.2), 9); q = o + rr * (np.cos(an)[:, None] * a_ + np.sin(an)[:, None] * b_ * .85); u = r.rand(); L(q, .0135 * tam, .0100 * tam, fora=lambda c, o=ce_: un(c - o), cor0=c0 * (.9 + .4 * u), cor1=c0 + (c1 - c0) * (.15 + .85 * u ** 2), sulcos=3, fundo=.2, perfil=([0, .15, .6, 1], [.5, 1, .9, .25]))
    for i in range(18):
        t = r.uniform(0, 2 * math.pi) if i > 9 else r.uniform(.15, 2.99); an = np.linspace(0, r.uniform(2.8, 3.9), 10); a_ = un(np.array([math.cos(t), r.uniform(.25, .9), math.sin(t) * .8])); e = un(np.cross(a_, [r.normal(0, .4), 1, r.normal(0, .4)])); b_ = np.cross(e, a_); rr = r.uniform(.046, .078) * tam; o = ce_ + a_ * [.080, .010, .035] * tam; q = o + rr * (a_ * (np.sin(an) * 1.0)[:, None] + b_ * (-np.cos(an) * .72)[:, None]); L(q, r.uniform(.0026, .0050), .0030, fora=lambda c, o=ce_: un(c - o), cor0=c1 * .75, cor1=c1 * r.uniform(.9, 1.25), sulcos=1, lados=8, n=24, perfil=([0, .1, .7, 1], [.8, 1, .8, .15]))
    # 3. franja cortina: sai da risca, faz a curva e desce pelos lados do rosto
    dentro = np.array([(1.2, 36.2, .003), (9, 38.6, .019), (21, 36.8, .028), (29, 26, .031), (33, 13, .029), (38, 0, .026), (50, -13, .021)]); meio = np.array([(1.2, 39.0, .006), (12, 43.6, .023), (29, 43.0, .032), (45, 29, .036), (55, 11, .034), (61, -6, .030), (67, -24, .024)]); borda = np.array([(1.5, 42.0, .009), (14, 48.6, .025), (34, 49.6, .035), (54, 39, .043), (69, 20, .044), (77, 0, .040), (82, -22, .026)])
    for sg in (1, -1):
        for k in range(11):
            u = k / 10; ls = dentro * (1 - u) * (1 - 2 * u) + meio * 4 * u * (1 - u) + borda * u * (2 * u - 1); ls[:, 0] *= sg; ls[1:] += r.normal(0, [.6, .6, .0008], (len(ls) - 1, 3)); cb = k in (0, 1, 4, 10); L(pts(cab, ls), .0150, .0112, n=34, cor0=c0 * r.uniform(.95, 1.2), cor1=c0 + (c1 - c0) * (.75 if k < 2 else .25), cor_borda=c1 * .80 if cb else None, sulcos=3, fundo=.22, perfil=([0, .10, .40, .75, 1], [.55, .90, 1., .70, .06]))
    # nuca
    for g, a, c in [(118, -30, .07), (132, -36, .075), (150, -38, .07), (-120, -30, .07), (-136, -36, .08), (-154, -38, .07)]: p0 = cab.casca(g, a, .006); ot = un(p0 - cab.C) * [1, 0, 1]; q = np.array([p0, p0 + ot * .012 + [0, -.03, 0], p0 + ot * .010 + [0, -c, 0]]); L(q, .010, .006, cor0=ce, cor1=c0, sulcos=2, perfil=([0, .4, 1], [.8, 1, .1]))
    # fios arrepiados bem finos
    for i in range(16): g = r.choice([-1, 1]) * r.uniform(62, 130); a = r.uniform(5, 50); p = corre(cab, g, a, (r.normal(0, .5), r.normal(-.1, .5), -.7), r.uniform(.09, .16), lev=(.03, .056, .066, .062, .054)); L(p, .0011, .0011, cor0=c1 * .8, cor1=c1, sulcos=1, lados=5, n=18, perfil=([0, .5, 1], [1, 1, .4]))
    # 4. mechas soltas do lado do rosto: têm ossos e balançam
    sol = []
    if solto:
        for sg in (1, -1):
            for q, lg in (([(.158, 1.055, .108), (.186, .985, .112), (.204, .910, .098), (.200, .845, .094), (.190, .790, .100), (.199, .738, .100), (.214, .690, .096), (.198, .640, .092)], .0105), ([(.182, 1.030, .078), (.212, .950, .080), (.226, .880, .070), (.224, .815, .068), (.228, .765, .074), (.246, .722, .074), (.256, .690, .070)], .0085), ([(.140, 1.040, .140), (.160, .985, .140), (.180, .935, .124), (.192, .890, .110), (.196, .850, .104)], .0080)): p = np.array(q) * [sg, 1, 1]; p = p + r.normal(0, .003, p.shape); m = mecha(p, lg, lg * .60, fora=np.array([sg * .45, 0, 1.]), mat='cabelo', cor0=c0 * 1.1, cor1=c0 + (c1 - c0) * .8, sulcos=2, fundo=.20, n=36, lados=12, perfil=([0, .12, .55, .85, 1], [.55, 1., .85, .5, .08]), cor_borda=c1 * .85); sol.append((m, p))
    return ms, sol


# ---------------------------------------------------------------- mais penteados
def calvo(cab, cor='#b9b5ad', luz='#d5d2cb', escuro='#9a968f', semente=5, tufo=1., fios=3):
    """careca no alto, tufos cheios dos lados e atrás"""
    r = R_(semente); c0, c1, ce = Hx(cor), Hx(luz), Hx(escuro); ms = []; f = fora(cab); g = np.linspace(60, 300, 150); q = 180 - np.abs(g - 180); baixo = np.interp(q, [60, 66, 78, 86, 95, 112, 130, 180], [6, -14, -20, -2, 0, -20, -34, -40]); cima = np.interp(q, [60, 66, 80, 100, 130, 180], [12, 22, 30, 32, 29, 25]); v = np.linspace(0, 1, 26)[:, None]; A_ = baixo + (cima - baixo) * v; e = np.minimum(np.minimum(v, 1 - v) / .22, np.minimum(g - 60, 300 - g) / 12); P = cab.casca(np.broadcast_to(g, A_.shape), A_, .0135 * np.sqrt(np.clip(e, 0, 1)) - .001); ms.append(M.grade(P, mat='cabelo', cor=ce, uv=np.stack([np.broadcast_to(np.linspace(0, 3.4, 150), A_.shape) + 4 * 720, v * 1.2 + 0 * A_], -1)).fora(cab.C)); L = lambda p, l, e_, **k: ms.append(mecha(p, l, e_, fora=f, mat='cabelo', **{**dict(cor0=c0 * r.uniform(.93, 1.05), cor1=c1 * r.uniform(.92, 1.02)), **k}))
    for sg in (1, -1):
        for a, esp, c, vol in ((-24, 9, .10, .017), (-12, 9, .12, .021), (0, 9, .14, .025), (12, 8.5, .155, .030), (24, 8.5, .165, .033)):  # de baixo para cima, cada fileira cobre a de baixo
            for g_ in np.arange(64 if a > -6 else 104, 181, esp): hi = float(np.interp(g_, [60, 66, 80, 100, 130, 180], [10, 20, 28, 30, 27, 23])); lo = float(np.interp(g_, [60, 66, 78, 86, 95, 112, 130, 180], [6, -12, -16, 2, 4, -17, -30, -36])); a_ = np.clip(a + r.uniform(-2.5, 2.5), lo + 3, hi); tr = ss(110, 170, g_); L(corre(cab, sg * (g_ + r.uniform(-2, 2)), a_, lambda p, t: np.array([sg * (.30 - .35 * t) * (1 - tr), .16 - (.62 + .5 * tr) * t - .5 * tr, -.95 + .55 * tr]), c * r.uniform(.88, 1.1) * (1 - .25 * tr), n=8, lev=(.004, vol * .8 * tufo, vol * tufo, vol * .92 * tufo, vol * .50), baixa=0), .0205, .0120, sulcos=4, raiz=.58, barriga=.42)
        for g_, a, c, e_ in [(69, 21, .085, .050), (76, 12, .080, .056), (70, 6, .070, .044), (86, 25, .085, .052), (90, 14, .080, .054)]: L(corre(cab, sg * g_, a, lambda p, t: np.array([sg * .85, .50 - .5 * t, -.65]), c, lev=(.010, e_ * .7 * tufo, e_ * tufo, e_ * 1.10 * tufo, e_ * 1.15 * tufo), baixa=0), .0170, .0110, sulcos=3, raiz=.6, barriga=.4)
    for i in range(fios): L(corre(cab, 30 - 9 * i, 60 + 5 * i, (-1, .1, -.25), .17, lev=(.002, .010, .014, .012, .004), baixa=0), .0030, .0022, sulcos=1, lados=6, n=22, cor0=c0, cor1=c1)
    return ms, []
def bigode(cab, cor='#aeaaa2', luz='#c9c6bf', y=.8500, larg=.086, semente=7, ponta=.006):
    """bigodão: mechas que saem de baixo do nariz e abrem para os lados"""
    r = R_(semente); c0, c1 = Hx(cor), Hx(luz); ms = []
    for sg in (1, -1):
        for i, (y0, y1, y2, l, h, z) in enumerate(((.007, .004, -.004, .92, .0095, .0085), (.000, -.004, -.013, 1., .0112, .0135), (-.007, -.012, -.021, .95, .0104, .0115), (.004, -.001, -.004, .60, .0095, .0170), (-.004, -.009, -.013, .64, .0092, .0160))):
            x = np.array([.0015, .018, .038, .058, .074]) / .074 * larg * l; yy = y + np.array([y0, y0 * .7 + y1 * .3, y1, (y1 + y2) / 2 - .003, y2 + ponta * (.4 + .3 * (i < 2))]); zz = cab.z_frente(x, yy) + np.array([.45, .95, 1., .85, .55]) * z; p = np.stack([sg * x, yy, zz], 1); ms.append(mecha(p, h, h * .72, fora=np.array([sg * .15, .1, 1.]), mat='cabelo', cor0=c0 * r.uniform(.94, 1.02), cor1=c1, sulcos=4, fundo=.24, n=26, lados=16, perfil=([0, .12, .45, .8, 1], [.55, .95, 1., .62, .08])))
    return ms
def cachos(cab, cor='#22150e', luz='#6a432e', n=430, semente=3, vol=1., linha=None, tam=1.):
    """cabelão cacheado e redondo: molas gordinhas por cima de uma base fofa"""
    r = R_(semente); c0, c1 = Hx(cor), Hx(luz); ln = linha or linha_couro([(0, 40), (24, 39), (40, 33), (52, 20), (60, 4), (66, -12), (76, -20), (90, -20), (110, -28), (130, -38), (180, -42)]); b = capa(cab, ln, cor=cor, vol=lambda G, A: (.040 + .016 * ss(10, 50, A)) * vol); d = un(b.p - cab.C); b.p = b.p + d * (.010 * M.ruido3(b.p, 26, semente) * ss(.004, .03, np.linalg.norm(b.p - cab.C, axis=1) - cab.raio(d)))[:, None]; b.renormaliza(); ms = [b]
    for cam_, N, of0, e0 in ((0, int(n * 1.15), .012, .75), (1, int(n * 1.75), .034, 1.)):
        for i in range(N):
            y = 1 - 2 * (i + .5) / N; ph = i * 2.399963 + r.uniform(-.16, .16) + cam_ * 1.1; a = math.degrees(math.asin(y)); g = (math.degrees(ph) + 180) % 360 - 180; a0 = float(ln(g))
            if a < a0 + (1.5 if cam_ == 0 else 7): continue
            bo = float(ss(18, 2, a - a0)) * float(ss(75, 40, abs(g))); p = cab.casca(g, a, of0 * vol); nn = un(p - cab.C); ab = un(np.array([0, -1., 0]) - nn * (nn @ [0, -1., 0])) if abs(nn[1]) < .98 else np.array([0, 0, -1.]); tg = np.cross(nn, ab); an = r.uniform(-.9, .9); ax = un(nn * r.uniform(.30, .75) + (ab * math.cos(an) + tg * math.sin(an)) * r.uniform(.6, 1.)); L_ = r.uniform(.050, .074) * vol * e0 * (1 - .25 * bo); rr = r.uniform(.0125, .0170) * tam * e0; e1 = un(np.cross(ax, [.3, 1, .2])); e2 = np.cross(ax, e1); t = np.linspace(0, 1, 15); w = r.uniform(0, 6.28) + t * 2 * math.pi * r.uniform(1.5, 2.1) * r.choice([-1, 1]); pt = p + ax * (L_ * t)[:, None] + (np.cos(w)[:, None] * e1 + np.sin(w)[:, None] * e2) * (rr * (.55 + .45 * np.sin(np.pi * t) ** .5))[:, None] + ab * (.012 * vol * t ** 2)[:, None]; u = r.rand() * (.5 + .5 * cam_); ms.append(mecha(pt, .0125 * tam * e0, .0108 * tam * e0, fora=lambda c, ax=ax, p=p: un(c - (p + ax * ((c - p) @ ax)[:, None]) + 1e-6), mat='cabelo', cor0=c0 + (c1 - c0) * u * .35, cor1=c0 + (c1 - c0) * (.15 + .85 * u), n=22, lados=8, sulcos=1, fundo=.16, perfil=([0, .1, .7, 1], [.8, 1, .92, .40])))
    for g in np.arange(-66, 67, 5.5):  # contorno da testa: cachinhos que escondem a linha do couro
        a = float(ln(g)) + r.uniform(1.5, 5.); p = cab.casca(g, a, .014 * vol); nn = un(p - cab.C); ab = un(np.array([0, -1., 0]) - nn * (nn @ [0, -1., 0])); tg = np.cross(nn, ab); ax = un(nn * .35 + ab * r.uniform(.2, .7) + tg * r.uniform(-.8, .8)); e1 = un(np.cross(ax, nn)); e2 = np.cross(ax, e1); t = np.linspace(0, 1, 15); w = r.uniform(0, 6.28) + t * 2 * math.pi * r.uniform(1.4, 1.9) * r.choice([-1, 1]); pt = p + ax * (.040 * vol * t)[:, None] + (np.cos(w)[:, None] * e1 + np.sin(w)[:, None] * e2) * (.0145 * tam); u = r.rand(); ms.append(mecha(pt, .0115 * tam, .0100 * tam, fora=lambda c, ax=ax, p=p: un(c - (p + ax * ((c - p) @ ax)[:, None]) + 1e-6), mat='cabelo', cor0=c0 + (c1 - c0) * u * .3, cor1=c0 + (c1 - c0) * (.1 + .7 * u), n=22, lados=8, sulcos=1, fundo=.16, perfil=([0, .1, .7, 1], [.8, 1, .92, .40])))
    return ms, []
LISO = [(0, 41), (18, 41), (30, 38), (42, 31), (54, 18), (62, 2), (67, -14), (74, -18), (82, -4), (92, 4), (104, -8), (112, -24), (125, -36), (150, -40), (180, -41)]
def chiquinhas(cab, cor='#3a241a', luz='#6d4730', escuro='#2a1811', elastico=('#e2453c', '#f3c53a'), semente=6, franja=1.):
    """franja reta e duas maria-chiquinhas com ossos, que balançam"""
    r = R_(semente); c0, c1, ce = Hx(cor), Hx(luz), Hx(escuro); ln = linha_couro(LISO); f = fora(cab); ms = [capa(cab, ln, cor=escuro, vol=lambda G, A: .012 + .006 * ss(60, 0, A))]; L = lambda *a, **k: ms.append(mecha(*a, fora=k.pop('fora', f), mat='cabelo', **k)); sol = []
    for sg in (1, -1):
        bs = np.array([sg * .188, 1.062, -.052]); d1 = un(bs - cab.C); base = cab.C + d1 * (float(cab.raio(d1[None])[0]) + .020)
        def puxa(g, a, vol, larg, alt, of0=.010):
            p0 = cab.casca(g, a, of0); q = [p0]; n = 9; d0 = un(p0 - cab.C); om = math.acos(np.clip(d0 @ d1, -1, 1))
            for i in range(1, n): t = i / (n - 1); u = un((math.sin((1 - t) * om) * d0 + math.sin(t * om) * d1) / max(math.sin(om), 1e-3)); q.append(cab.C + u * (float(cab.raio(u[None])[0]) + of0 * (1 - t) + vol * math.sin(math.pi * min(t * .92 + .10, 1)) ** .8 + .010 * t))
            L(np.array(q), larg, alt, cor0=c0 * r.uniform(.90, 1.18), cor1=c0 * .95, sulcos=4, fundo=.24, perfil=([0, .12, .5, .85, 1], [.55, .95, 1., .70, .40]))
        for g, a, v in [(3, 88, .014), (2, 74, .015), (2, 60, .016), (10, 48, .016), (26, 46, .018), (40, 40, .020), (52, 28, .021), (61, 12, .021), (70, -6, .020), (84, 0, .018), (100, 2, .017), (113, -14, .018), (126, -28, .018), (142, -36, .017), (160, -39, .016), (176, -40, .015), (178, -28, .016), (178, -14, .016), (178, 2, .017), (178, 18, .017), (178, 34, .017), (178, 50, .017), (178, 66, .016), (178, 80, .015), (152, -20, .016), (152, 0, .016), (150, 24, .016), (146, 48, .016), (128, 62, .017), (128, 6, .016)]: puxa(sg * g, a, v, .0225, .0150)
        # elástico com bolinhas
        n0 = un(np.array([sg * .92, .10, -.18])); c = base + n0 * .010; ms.append(M.toro(c, .0215, .0068, n0, 40, 12, 'borracha', Hx(elastico[0]))); ms += [M.esfera(c + o_, (.0165,) * 3, 26, 'brilho', Hx(elastico[1])) for o_ in (np.array([sg * .004, .026, .016]), np.array([sg * .010, .008, .030]))]
        cam = np.array([(.205, 1.060, -.056), (.248, 1.052, -.060), (.282, 1.012, -.056), (.300, .955, -.050), (.303, .892, -.046), (.296, .832, -.046), (.284, .780, -.050)]) * [sg, 1, 1]; ct = spline(cam, 22); tg = un(np.gradient(ct, axis=0)); e1 = un(np.cross(tg, [0, 0, 1.])); e2 = np.cross(tg, e1); s = np.linspace(0, 1, 22); gr = np.interp(s, [0, .10, .40, .75, 1], [.010, .021, .030, .022, .003]); bl = []
        for i in range(13):
            a = i * 2.399963 + .4 * sg; rr = math.sqrt((i + .3) / 13); of = (np.cos(a) * e1 + np.sin(a) * e2) * (gr * rr)[:, None]; w = .35 * np.sin(s * 5 + i) * .006; u = r.rand(); bl.append(mecha((ct + of + e1 * w[:, None])[::3], .0165, .0125, fora=lambda c_, i=i, a=a: un(np.cos(a) * np.array([1., 0, 0]) * sg + np.sin(a) * np.array([0, 0, 1.]) + 1e-3) * np.ones((len(c_), 1)), mat='cabelo', cor0=c0 * r.uniform(.95, 1.1), cor1=c0 + (c1 - c0) * (.4 + .6 * u), n=30, lados=12, sulcos=3, fundo=.22, perfil=([0, .10, .5, .85, 1], [.45, .85, 1., .60, .06])))
        sol.append((M.une(bl, 'cabelo'), cam, dict(rig=.20, cai=.25, peso=.00028, mais=.00002, amort=.15, raio=.030)))
    # franja: cai reta na testa, um tico para o lado
    for i, g in enumerate(np.linspace(-46, 46, 13)):
        k = abs(g) / 46; g0 = g * .55 + 2; fim = 10.5 + 1.8 * k * -1 + r.uniform(-1.4, 1.4); L(pts(cab, [(g0, 66, .014), (g * .82 + 1, 50, .030), (g * 1.0 + 1, 34, .036), (g * 1.06, 21, .032), (g * 1.05 - 1.0, fim, .023)]), .0185, .0120, n=30, cor0=c0 * r.uniform(.95, 1.2), cor1=c0 + (c1 - c0) * r.uniform(.3, .7), sulcos=4, fundo=.22, perfil=([0, .12, .5, .86, 1], [.6, .95, 1., .80, .22]))
    for sg in (1, -1):  # fios soltos na frente da orelha
        L(pts(cab, [(sg * 50, 34, .024), (sg * 60, 14, .026), (sg * 64, -6, .020), (sg * 65, -20, .014)]), .0110, .0080, n=26, cor0=c0, cor1=c1 * .8, sulcos=2, perfil=([0, .15, .6, 1], [.7, 1, .8, .06]))
    return ms, sol
def raspado(cab, cor='#1a120d', n=9000, linha=None, semente=4, comp=(.006, .012), alto=.010):
    """cabelo bem curtinho (por baixo do gorro ou máquina)"""
    ln = linha or linha_couro(CURTO); c0 = Hx(cor); cores = lambda q, g, a: c0 * q.uniform(.7, 1.5, len(g))[:, None]; return [capa(cab, ln, cor=cor, alto=alto), pelos_capa(cab, ln, n, lambda g, a: ss(24, 12, a), lambda P, g, a: np.stack([0 * a, -.95 + 0 * a, -.55 + 0 * a], 1), cores, comp=comp, larg=(.0007, .0012), alto=alto + .001, semente=semente)], []
