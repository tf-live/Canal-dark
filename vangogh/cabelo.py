"""Cabelos esculpidos em mechas, no estilo das imagens de referência. Cada penteado devolve malhas presas à cabeça
e, quando há mecha solta, os ossos que a física balança."""
import numpy as np, math
import malha as M
from malha import Malha, mecha, folha, ss, un, spline, cor as Hx
R_ = np.random.RandomState

def ang(p, cab): d = un(np.asarray(p) - cab.C); return np.degrees(np.arctan2(d[..., 0], d[..., 2])), np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
def fora(cab): return lambda c: un(np.asarray(c) - (cab.C + np.array([0, -.02, -.01])))
def pts(cab, lista):
    """[(giro, altura, afastamento)] -> pontos no espaço"""
    a = np.array(lista, float); return cab.casca(a[:, 0], a[:, 1], a[:, 2])
def corre(cab, giro, alt, rumo, comp, n=9, lev=(.004, .03, .035, .03, .02), baixa=.52, sobe=None):
    """mecha que nasce no couro cabeludo e escorre pela cabeça na direção rumo (vetor ou função da posição)"""
    p = cab.casca(giro, alt); q = [p]; h = comp / (n - 1); f = fora(cab)
    for i in range(n - 1):
        nn = f(p); v = np.asarray(rumo(p, i / (n - 1)) if callable(rumo) else rumo, float); v = un(v - nn * (v @ nn)); d = un(p + v * h - cab.C); p = cab.C + d * float(cab.raio(d[None])[0]); q.append(p)
    q = np.array(q); d = un(q - cab.C); s = np.linspace(0, 1, n); el = np.degrees(np.arcsin(np.clip(d[:, 1], -1, 1))); of = np.interp(s, np.linspace(0, 1, len(lev)), lev) * (1 - baixa * ss(48, 80, el))
    if sobe is not None: gi = np.degrees(np.arctan2(d[:, 0], d[:, 2])); ex, k = sobe(gi, el); of = of * (1 - .88 * k) + ex  # sobe = (quanto a capa está mais alta ali, quanto a mecha está por baixo de outra peça)
    return q + d * of[:, None]

# as mechas do TiCo e da Polly foram riscadas em cima das imagens do Tiago, em pixels delas: (meio dos olhos, pixels por metro, altura do olho, centro da imagem, distância da câmera)
IMAGEM = dict(tico=((340.0, 467.4), 1096.5, .9269, (349.5, 780.5), 3.70), polly=((350.0, 540.4), 1232.5, .9085, (372.5, 833.0), 3.874))
def da_imagem(quem, lista, cab=None, exato=False, z_fora=0.):
    """[(x, y, z)] com x, y em pixels da imagem e z = profundidade -> pontos no espaço. Com cab, o terceiro número é quanto a mecha afasta do couro.
    exato: o ponto que cai fora do contorno da cabeça fica onde a imagem manda, em vez de ser puxado para dentro (é assim que a ponta da mecha sai do contorno); z_fora = a que profundidade ele fica (0 = no meio da cabeça), ou (onde começa, onde acaba) para a ponta ir dando a volta na cabeça.
    Ponto (x, y, None, z): profundidade dada à mão. É para o ponto que fica perto do contorno: ali um ponto de imagem a mais ou a menos muda a profundidade em centímetros, e a mecha saía em zigue-zague"""
    (mx, my), pm, yo, (cx, cy), D = IMAGEM[quem]; zx = np.array([p[3] if len(p) > 3 else np.nan for p in lista], float); a = np.array([[p[0], p[1], p[2] if p[2] is not None else 0.] for p in lista], float); X = (a[:, 0] - mx) / pm; Y = yo - (a[:, 1] - my) / pm; xc, yc = (cx - mx) / pm, yo - (cy - my) / pm; vai = lambda z: (xc + (X - xc) * (D - z) / (D - .165), yc + (Y - yc) * (D - z) / (D - .165))
    if cab is None: x, y = vai(a[:, 2]); return np.stack([x, y, a[:, 2]], 1)
    z = np.full(len(a), .12); dentro = lambda x, y, m: (lambda v: np.linalg.norm(v, axis=1) < cab.raio(un(v)) + a[:, 2])(np.stack([x, y - cab.C[1], m], 1))
    for _ in range(5):  # a casca pode entrar e sair no caminho (perto da têmpora): vale a passagem mais da frente
        x, y = vai(z); zs = np.linspace(0, .34, 35); D_ = np.array([dentro(x, y, np.full(len(a), q)) for q in zs]); u = np.where(D_.any(0), len(zs) - 1 - D_[::-1].argmax(0), 0); lo = zs[u]; hi = np.where(D_.any(0), lo + .01, 0.)
        for _ in range(18): m = (lo + hi) / 2; k = dentro(x, y, m); lo, hi = np.where(k, m, lo), np.where(k, hi, m)
        z = (lo + hi) / 2
    if exato:
        za, zb = (z_fora, z_fora) if np.isscalar(z_fora) else z_fora; f = (z < 1e-3) & np.isnan(zx); c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a[:, :2], axis=0), axis=1) * (f[1:] & f[:-1]))]; t_ = c / max(c[-1], 1e-9); z = np.where(f, za + (zb - za) * t_, np.maximum(z, za)); z = np.where(np.isnan(zx), z, zx); x, y = vai(z)
    v = np.stack([x, y - cab.C[1], z], 1); d = un(v); return cab.C + (v if exato else d * np.minimum(np.linalg.norm(v, axis=1), cab.raio(d) + a[:, 2])[:, None])

def vol_da_folha(cab, folhas, base, cai=9., desce=False):
    """volume da capa que acompanha as folhas de mechas por baixo. folhas = [(pontos da parte presa, folga abaixo dela)]. Fora delas volta ao volume base em 'cai' graus. Sem isso a folha alta fica oca: de lado vira barbatana.
    Devolve vol(G, A) para a capa e sobe(G, A) = (quanto subiu, quanto está coberto) para as mechas que nascem por baixo"""
    from scipy.spatial import cKDTree
    P = np.concatenate([p for p, _ in folhas]); fg = np.concatenate([np.full(len(p), float(g)) for p, g in folhas]); d = un(P - cab.C); of = np.linalg.norm(P - cab.C, axis=1) - cab.raio(d) - fg; T = cKDTree(d)
    def olha(G, A):
        g, a = np.radians(np.asarray(G, float)), np.radians(np.asarray(A, float)); q = np.stack(np.broadcast_arrays(np.sin(g) * np.cos(a), np.sin(a), np.cos(g) * np.cos(a)), -1); sh = q.shape[:-1]; dist, i = T.query(q.reshape(-1, 3), k=8); an = np.degrees(2 * np.arcsin(np.clip(dist / 2, 0, 1))); w = 1 / (an + .7) ** 2; o = (of[i] * w).sum(1) / w.sum(1); b = np.broadcast_to(base(G, A), sh).reshape(-1); k = ss(cai, 3., an[:, 0]); perto = ss(7., 2., an[:, 0]); olha.o = (of + fg)[i[:, 0]].reshape(sh); return b, np.maximum(o - b, 0) * k + (np.minimum(o - b, 0) * perto if desce else 0.), k, sh
    def vol(G, A): b, ex, k, sh = olha(G, A); return np.maximum(b + ex, .004).reshape(sh)
    def sobe(G, A):
        b, ex, k, sh = olha(G, A); g, a = np.radians(np.asarray(G, float)), np.radians(np.asarray(A, float)); q = np.stack(np.broadcast_arrays(np.sin(g) * np.cos(a), np.sin(a), np.cos(g) * np.cos(a)), -1).reshape(-1, 3); an = np.degrees(2 * np.arcsin(np.clip(T.query(q)[0] / 2, 0, 1))); return np.maximum(ex, 0).reshape(sh), ss(3., .8, an).reshape(sh)  # coberto = bem embaixo da folha (a mecha que nasce ali só aparece onde a folha acaba)
    sobe.nivel = lambda G, A: (olha(G, A), olha.o)[1]  # afastamento da folha mais próxima
    return vol, sobe
def escorre(cab, g0, a0, a1, giro=0., n=14, lev=([0, .05, .13, .5, .8, 1.], [.002, .022, .032, .038, .034, .026]), sobe=None):
    """caminho que desce pela cabeça de (g0, a0) até a altura a1, girando 'giro' graus no caminho. lev = (trechos, afastamento do couro em cada um): sobe depressa logo na raiz, para a risca ficar fechada"""
    t = np.linspace(0, 1, n); g = g0 + giro * t ** 1.3; a = a0 + (a1 - a0) * t; of = np.interp(t, *lev)
    if sobe is not None: ex, k = sobe(g, a); of = of * (1 - .88 * k) + ex
    return cab.casca(g, a, of)
def roda_x(cab, P, graus, f=1., chao=.030):
    """caminho rodado para trás em volta do eixo de orelha a orelha; f encolhe a altura acima do couro para perto de 'chao'"""
    v = P - cab.C; d = un(v); of = np.linalg.norm(v, axis=1) - cab.raio(d); t = math.radians(graus); d2 = np.stack([d[:, 0], d[:, 1] * math.cos(t) + d[:, 2] * math.sin(t), d[:, 2] * math.cos(t) - d[:, 1] * math.sin(t)], 1); return cab.C + d2 * (cab.raio(d2) + np.where(of > chao, chao + (of - chao) * f, of))[:, None]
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
# topete do TiCo, riscado em cima da imagem: da raiz (na linha da testa) até a ponta (x, y, profundidade), meia largura, meia espessura
TOPETE = [
    # lado da risca: caem para fora e para baixo
    ([(540, 200, .118), (562, 176, .112), (590, 182, .092), (612, 206, .062), (625, 240, .030), (630, 280, .004)], .0165, .0130), ([(536, 212, .128), (560, 194, .128), (586, 206, .110), (606, 232, .084), (618, 268, .054), (621, 312, .030)], .0160, .0130), ([(532, 224, .136), (556, 212, .142), (580, 225, .126), (598, 252, .100), (608, 288, .070), (610, 326, .052)], .0155, .0130),
    ([(528, 234, .140), (551, 229, .148), (573, 245, .134), (589, 273, .110), (597, 306, .086), (598, 338, .072)], .0150, .0125), ([(530, 246, .138), (551, 247, .144), (568, 265, .130), (579, 294, .110), (583, 326, .094)], .0135, .0115),
    ([(547, 173, .100), (559, 164, .090), (573, 161, .076), (586, 166, .062)], .0105, .0090),
    ]
# o topete: cada linha é a crista de uma mecha, da raiz (na testa, do lado da risca) até a ponta (do outro lado). (x, y da imagem, altura acima do couro)
LEQUE_TICO = [  # sete mechas grossas, riscadas em cima da imagem (pontos da imagem, afastamento do couro). Nascem enterradas na linha da testa, da risca para o meio; saltam para fora logo acima dela (o rolo que faz sombra na testa), sobem e deitam para o lado. As de trás acabam em ponta no alto; as da frente descem e acabam na têmpora. Cada ponta sai do contorno num lugar diferente
    [(522, 238, None, .090), (526, 227, .016), (538, 208, .030), (548, 188, None, .082), (551, 162, None, .062), (544, 139, None, .048), (524, 119, None, .042), (497, 103, None, .040), (460, 87, None, .040), (425, 75, None, .040), (392, 66, None, .040), (350, 62, None, .040), (310, 66, None, .040), (270, 68, None, .040), (244, 72, None, .040)],  # a de cima é o próprio contorno do topete; a ponta curta que a imagem mostra lá no alto é a mecha PONTA_TICO, deitada por cima dela
    [(502, 239, -.014), (504, 228, .016), (516, 205, .034), (524, 180, .042), (524, 152, None, .100), (512, 128, None, .084), (490, 110, None, .078), (455, 96, None, .075), (410, 84, None, .075), (360, 75, None, .075), (310, 70, None, .075), (268, 68, None, .072), (244, 70, None, .066)],
    [(478, 239, -.014), (478, 228, .016), (486, 205, .035), (490, 180, .041), (486, 155, .043), (470, 133, .043), (442, 118, .043), (400, 106, .043), (350, 99, .043), (300, 96, .043), (250, 97, .043), (212, 99, .041), (186, 101, .039)],
    [(452, 238, -.014), (451, 227, .016), (454, 205, .032), (454, 182, .038), (446, 160, .040), (428, 143, .040), (398, 131, .040), (355, 124, .040), (305, 122, .040), (255, 126, .040), (205, 134, .040), (160, 144, .038), (132, 151, .036)],
    [(424, 238, -.014), (422, 227, .016), (420, 206, .029), (414, 186, .035), (400, 170, .037), (374, 158, .037), (338, 152, .037), (296, 152, .037), (252, 158, .037), (208, 168, .037), (166, 180, .037), (130, 192, .035), (108, 201, .033)],
    [(396, 239, -.014), (393, 228, .016), (386, 210, .028), (372, 195, .033), (348, 186, .035), (314, 182, .035), (276, 184, .035), (238, 190, .035), (198, 200, .035), (158, 212, .035), (122, 223, .033), (92, 231, .031)],
    [(366, 241, -.014), (360, 231, .016), (344, 220, .024), (318, 212, .028), (286, 210, .030), (250, 213, .030), (214, 220, .030), (178, 230, .030), (144, 240, .030), (112, 248, .030), (88, 253, .028)]]
LEQUE_Z = [.040, .075, (.045, .020), (.045, .000), (.040, -.012), (.035, -.022), (.030, -.028)]  # a que profundidade fica a parte de cada mecha que sai do contorno. O ponto mais alto do topete fica em cima da testa, não no meio da cabeça; as mechas da frente vão dando a volta na têmpora
PONTA_TICO = [(486, 101, None, .040), (462, 91, None, .045), (430, 80, None, .050), (402, 71, None, .052), (376, 64, None, .052), (354, 60, None, .050)]  # a ponta rombuda da mecha mais alta, que a imagem mostra deitada em cima da segunda
COURO_TICO = [(-180, -40), (-150, -39), (-125, -34), (-112, -20), (-104, -6), (-92, 2), (-83, -6), (-79, -38), (-70, -37), (-66, -12), (-63, 4), (-60, 16), (-55, 26), (-46, 33), (-34, 36), (-20, 38), (0, 37.6), (8, 37), (22, 39.5), (38, 38.3), (50, 34.8), (59, 27.5), (65, 18), (67, 4), (68, -12), (70, -37), (79, -38), (83, -6), (92, 2), (104, -6), (112, -20), (125, -34), (150, -39), (180, -40)]
def topete(cab, cor='#2b1d14', luz='#44332a', escuro='#17110e', grisalho=.85, lado=1, semente=1, alto=1.):
    r = R_(semente); s = lado; c0, c1, ce = Hx(cor), Hx(luz), Hx(escuro); ln = linha_couro(COURO_TICO); ms = []; f = fora(cab); base = lambda G, A: .0225 + .004 * ss(20, 50, A); L = lambda p, l, e, **k: ms.append(mecha(p, l, e, fora=f, mat='cabelo', **{**dict(cor0=c0 * r.uniform(.92, 1.12), cor1=c0 + (c1 - c0) * r.uniform(.2, .7), lados=26), **k})); h = alto
    # 1. o topete: mechas grossas riscadas em cima da imagem do Tiago. Atrás da de cima vêm três que a imagem não mostra (a de contorno, rodada para trás e cada vez mais baixa): sem elas o topete de lado é uma barbatana
    def chao(P): v = P - cab.C; d = un(v); return np.linalg.norm(v, axis=1) - cab.raio(d) - base(np.degrees(np.arctan2(d[:, 0], d[:, 2])), np.degrees(np.arcsin(np.clip(d[:, 1], -1, 1)))) + .004
    img = lambda l, zf: da_imagem('tico', l, cab, exato=True, z_fora=zf); fr = [img(l, zf) for l, zf in zip(LEQUE_TICO, LEQUE_Z)]; nt = 8; tras = [roda_x(cab, fr[0], 5.5 * k, 1 - .65 * (k / nt) ** 1.2) for k in range(nt, 0, -1)]
    leq = folha([c * [s, 1, 1] for c in tras + fr], cab.C, esp=.024, sulco=.45, solta=(.74, .94), solto=[(.86, .98)] * nt + [(.86, .98)] + [(.74, .94)] * 6, ponta=.22, larg_ponta=.49, q=2.6, varia=.02, nv=84, nu=20, fios=3, fio_f=.18, borda=(.012, .010), desce=(.014, .016), telha=1., degrau=.42, propria=1., fina=.82, meia=[.014] * nt + [.014, .014, .015, .019, .015, .014, .012], chao=chao, suave=False, cor0=c0, cor1=c0 + (c1 - c0) * .5); vol1, sobe = vol_da_folha(cab, [(leq.extra['colada'], .020)], base)
    # 2. atrás e dos lados: uma folha só, de mechas que nascem por baixo do topete e descem até onde o cabelo fica curto, penteadas para trás. (Eram mechas avulsas: de trás pareciam telhas, com a capa lisa aparecendo entre elas.)
    cs = []
    for g in np.linspace(62, 300, 27):
        aa = np.arange(20., 86., 2.); k = sobe(np.full(len(aa), g * s), aa)[1]; am = aa[k > .9].min() if (k > .9).any() else 82.; a0 = float(np.clip(am + 8, 40, 84));  # nasce bem para dentro do topete, já com altura: na risca ela cobre a raiz das mechas dele, e o topete aparece onde passa por cima dela (sem isso ficava um vão liso de capa entre os dois)
        gg = abs((g + 180) % 360 - 180); a1 = 26 - 12 * ss(100, 170, gg) + r.uniform(-3.5, 3.5); e = h * (.70 + .30 * ss(64, 88, g)); cs.append(escorre(cab, g * s, a0, a1, giro=s * 18 * float(np.clip((180 - g) / 40, -1, 1)), lev=([0, .04, .10, .32, .55, .8, 1.], [.002, .020 * e, .026 * e, .029 * e, .037 * e, .034 * e, .026 * e]), sobe=lambda G, A: (sobe(G, A)[0], 0.)))  # as primeiras (logo atrás da folha do lado) são mais baixas: entram por baixo dela
    nuca = folha(cs, cab.C, esp=.016, sulco=.42, solta=(.70, .95), ponta=.25, larg_ponta=.46, q=2.4, varia=.05, nv=44, nu=14, fios=3, fio_f=.18, borda=(.012, .012), desce=(.014, .014), telha=.8, degrau=.35, propria=1., fina=.40, meia=.012, chao=chao, suave=False, cor0=c0 * .96, cor1=c0 + (c1 - c0) * .4); vol, _ = vol_da_folha(cab, [(leq.extra['colada'], .020), (nuca.extra['colada'], .012)], base, desce=True); ms.append(capa(cab, ln, cor=cor, vol=vol)); ms.append(nuca)
    # 3. o topete: rolos grossos que nascem na linha da testa, sobem com volume, deitam para o lado e acabam em ponta solta
    cm = [da_imagem('tico', l) * [s, 1, 1] for l, lg, al in TOPETE]; ms.append(folha(cm[:5], cab.C, esp=.018, sulco=.36, solta=(.88, .99), ponta=.20, larg_ponta=.49, nu=16, nv=48, fios=3, fio_f=.16, telha=.6, degrau=.35, propria=1., fina=.45, meia=.014, borda=(.010, .010), desce=(.012, .012), chao=chao, cor0=c0, cor1=c0 + (c1 - c0) * .5)); L(cm[5], .0088, .0085, sulcos=3, perfil=([0, .2, .6, .9, 1], [.9, 1., .88, .62, .30])); ms.append(leq); L(img(PONTA_TICO, 0.) * [s, 1, 1], .0100, .0062, sulcos=4, raiz=.8, perfil=([0, .3, .8, .95, 1], [.80, 1., 1., .80, .42]))
    # lados: fios curtos, grisalhos perto da têmpora
    def cores(q, g, a): n = len(g); base = c0 * .9 + (c1 * 1.15 - c0 * .9) * q.rand(n)[:, None]; t = grisalho * ss(32, 12, a) * (.30 + .70 * ss(150, 70, np.abs(g))) * (.30 + .70 * ss(-26, -12, a)); k = np.clip(t + q.normal(0, .22, n), 0, 1)[:, None] * (q.rand(n)[:, None] < .30 + .62 * t[:, None]); return base * (1 - k) + np.array([.60, .585, .565]) * q.uniform(.75, 1.10, n)[:, None] * k
    ms.append(pelos_capa(cab, ln, 12500, lambda g, a: ss(40, 30, a) * ss(46, 55, np.abs(g)), lambda P, g, a: np.stack([0 * a, -.95 + 0 * a, -.55 + 0 * a], 1), cores, comp=(.012, .024), larg=(.0007, .0012), alto=.0240, semente=semente + 3)); return ms, []

# ---------------------------------------------------------------- Polly: coque alto bagunçado, risca no meio, franja cortina e mechas soltas
PRESO = [(0, 41.5), (18, 41.5), (30, 38), (42, 31), (54, 18), (62, 2), (67, -14), (74, -18), (82, -4), (92, 4), (104, -8), (112, -24), (125, -36), (150, -40), (180, -41)]
# franja da Polly, riscada em cima da imagem: caminho (x, y, afastamento), meia largura, meia espessura, tom
FRANJA = [
    ([(377, 268, .002), (350, 265, .009), (320, 264, .012), (293, 272, .013), (273, 293, .012), (258, 325, .010)], .0085, .0090, 'e'), ([(378, 261, .003), (350, 249, .015), (318, 247, .020), (287, 260, .022), (264, 290, .021), (248, 335, .016), (236, 380, .010)], .0115, .0110, 'e'),
    ([(381, 214, .008), (350, 188, .028), (310, 178, .034), (265, 188, .037), (225, 215, .039), (180, 262, .041), (145, 320, .041), (115, 385, .038), (101, 440, .035), (92, 500, .031), (85, 548, .025), (80, 585, .016)], .0135, .0120, 'l'), ([(381, 222, .008), (345, 200, .030), (300, 195, .039), (255, 212, .042), (210, 250, .044), (172, 305, .044), (146, 365, .041), (126, 430, .037), (111, 500, .033), (99, 552, .027), (94, 592, .018)], .0140, .0130, 'c'),
    ([(381, 232, .007), (345, 213, .030), (302, 208, .040), (260, 228, .044), (222, 272, .046), (192, 328, .045), (170, 385, .042), (146, 445, .037), (125, 505, .033), (113, 550, .028), (109, 580, .020)], .0140, .0130, 'c'), ([(380, 242, .006), (346, 226, .028), (306, 221, .039), (268, 240, .044), (238, 283, .046), (215, 335, .045), (194, 388, .041), (165, 445, .037), (139, 500, .032), (122, 545, .026)], .0130, .0125, 'm'),
    ([(379, 252, .005), (350, 237, .025), (315, 233, .036), (282, 250, .042), (256, 288, .044), (238, 335, .044), (226, 383, .041), (211, 425, .036), (189, 466, .029), (158, 494, .019)], .0105, .0110, 'l'),
    ([(381, 266, .002), (408, 264, .009), (436, 268, .012), (458, 281, .013), (474, 303, .012), (487, 335, .010)], .0085, .0090, 'e'), ([(381, 259, .003), (408, 252, .015), (438, 253, .020), (464, 270, .022), (486, 303, .021), (503, 348, .017), (516, 395, .012)], .0115, .0110, 'e'),
    ([(384, 214, .008), (415, 201, .028), (455, 198, .034), (500, 212, .037), (540, 245, .040), (573, 290, .041), (597, 340, .040), (611, 400, .036), (619, 460, .033), (625, 520, .028), (631, 565, .018)], .0135, .0120, 'l'), ([(384, 224, .008), (418, 211, .030), (458, 212, .039), (498, 233, .043), (534, 272, .044), (563, 322, .044), (584, 380, .040), (599, 440, .036), (610, 500, .032), (619, 550, .026), (625, 592, .017)], .0140, .0130, 'c'),
    ([(383, 234, .007), (415, 222, .030), (454, 226, .040), (490, 250, .044), (521, 293, .046), (546, 343, .045), (566, 397, .041), (583, 452, .036), (597, 508, .032), (604, 552, .027), (608, 585, .019)], .0140, .0130, 'c'), ([(382, 245, .006), (413, 235, .028), (447, 240, .039), (479, 263, .044), (507, 307, .046), (529, 357, .044), (547, 407, .040), (565, 458, .036), (582, 505, .032), (595, 545, .026)], .0130, .0125, 'm'),
    ([(381, 256, .005), (410, 246, .025), (441, 252, .036), (469, 276, .042), (493, 319, .044), (510, 365, .043), (525, 411, .040), (545, 457, .036), (572, 503, .034), (604, 548, .034), (629, 592, .026)], .0112, .0112, 'l')]
# rolos dos lados: saem da risca, descem pelo lado e dão a volta para o coque (lado direito da imagem; o esquerdo é espelhado)
ROLOS = [([(420, 190, .014), (470, 165, .052), (520, 158, .058), (553, 172, .056)], 58), ([(455, 190, .016), (515, 182, .054), (565, 190, .060), (592, 215, .058)], 48), ([(495, 208, .016), (555, 210, .056), (598, 228, .062), (620, 255, .058)], 38), ([(530, 238, .016), (580, 245, .056), (620, 265, .062), (640, 295, .058)], 28), ([(560, 272, .016), (602, 285, .056), (636, 308, .062), (653, 336, .058)], 18), ([(582, 308, .016), (618, 325, .056), (648, 348, .062), (662, 374, .058)], 8), ([(596, 345, .016), (628, 366, .056), (655, 388, .062), (668, 408, .058)], -1), ([(606, 385, .016), (635, 408, .054), (657, 425, .058), (666, 442, .056)], -9), ([(612, 425, .014), (638, 447, .050), (655, 462, .054), (660, 480, .052)], -17)]
# mechas soltas do lado do rosto (x, y, profundidade): têm ossos e balançam
SOLTAS = [([(138, 440, .128), (124, 495, .126), (108, 548, .120), (95, 600, .114), (98, 650, .108), (120, 692, .104), (141, 732, .102), (144, 772, .100), (130, 803, .099), (110, 822, .098)], .0104, 'c'), ([(122, 455, .118), (110, 505, .117), (97, 548, .111), (80, 590, .105), (72, 635, .099), (79, 678, .097), (96, 713, .097), (107, 748, .097), (102, 772, .096), (92, 784, .095)], .0064, 'l'), ([(130, 520, .112), (124, 565, .104), (125, 605, .098), (129, 642, .094)], .0066, 'e'),
          ([(584, 455, .130), (595, 512, .122), (603, 570, .113), (606, 620, .107), (600, 668, .103), (583, 712, .101), (565, 752, .100), (564, 786, .099), (578, 806, .098), (602, 814, .097)], .0104, 'c'), ([(588, 440, .130), (597, 490, .127), (614, 535, .119), (632, 580, .112), (641, 622, .106), (634, 664, .102), (616, 702, .100), (607, 735, .099), (613, 760, .098), (625, 778, .097)], .0072, 'l'), ([(584, 520, .118), (582, 560, .114), (574, 604, .112)], .0060, 'e')]
def coque(cab, cor='#251710', luz='#70492b', escuro='#140b07', semente=2, esq=None, centro=(.014, 1.274, -.060), tam=1.10, solto=True):
    r = R_(semente); c0, c1, ce = Hx(cor), Hx(luz), Hx(escuro); ln = linha_couro(PRESO); f = fora(cab); ms = [capa(cab, ln, cor=escuro, vol=lambda G, A: .012 + .008 * ss(60, 0, A))]; ce_ = np.array(centro); d = un(ce_ - cab.C); base = cab.C + d * (float(cab.raio(d[None])[0]) + .014); L = lambda *a, **k: ms.append(mecha(*a, **{**dict(fora=f, mat='cabelo', lados=26, sulcos=4, fundo=.20), **k})); im = lambda l: da_imagem('polly', l, cab); vira = lambda l: [(716 - x, y, h) for x, y, h in l]; cm = c0 + (c1 - c0) * .30
    # 1. rolos dos lados: da risca, pelo lado da cabeça, até a base do coque
    for lado in (0, 1):
        s = -1 if lado else 1; ms.append(folha([np.concatenate([im(vira(l) if lado else l), pts(cab, [(s * 101, a + 1, .058), (s * 122, a + 11, .054), (s * 146, a + (62 - a) * .55, .038)]), [base]]) for l, a in ROLOS], cab.C, esp=.017, sulco=.42, solta=(2., 3.), ponta=.05, raiz=.8, nv=56, borda=.009, fio_f=.08, cor0=c0 * 1.45, cor1=c0 * 1.15))
        for g, a, k in [(108, -14, .10), (120, -23, .08), (133, -32, .06), (147, -36, .04), (162, -38, .02)]:  # da nuca para cima
            s = -1 if lado else 1; p0 = cab.casca(s * g, a, .008); d0, d1 = un(p0 - cab.C), un(base - cab.C); om = math.acos(np.clip(d0 @ d1, -1, 1)); q = [p0]
            for i in range(1, 10): t = i / 9; u = (math.sin((1 - t) * om) * d0 + math.sin(t * om) * d1) / math.sin(om); u = un(u + np.array([0, -k * math.sin(math.pi * min(t * 1.25, 1)), 0])); q.append(cab.C + u * (float(cab.raio(u[None])[0]) + .008 * (1 - t) + .030 * math.sin(math.pi * min(t * .92 + .10, 1)) ** .8 + .006 * t))
            L(np.array(q), .0200, .0150, cor0=c0 * r.uniform(.90, 1.12), cor1=c0, perfil=([0, .12, .5, .85, 1], [.45, .9, 1., .75, .45]))
    p0 = cab.casca(180, -38, .008); L(np.array([p0, cab.casca(180, 0, .034), cab.casca(180, 40, .032), base]), .022, .016, cor0=c0, cor1=c0)
    # 2. leque entre a risca e o coque
    for x, y in [(262, 146), (290, 126), (319, 113), (348, 106), (377, 104), (406, 106), (434, 112), (464, 123), (496, 141)]: m_ = (.5 * (381 + x), .52 * 212 + .48 * y); L(np.concatenate([im([(381 + (x - 381) * .03, 211, .004), (381 + (x - 381) * .28, 211 + (y - 211) * .28, .018), (*m_, .026), (x, y, .030)]), [base + [0, .004, .004]]]), .0142, .0115, n=30, cor0=c0 * r.uniform(.95, 1.18), cor1=c0, cor_borda=cm, sulcos=3, perfil=([0, .15, .45, .8, 1], [.16, .48, .95, 1., .6]))
    # 3. coque: laços embolados, largo e bagunçado, com fios que escapam
    for i in range(32):
        t = i / 32 * 2 * math.pi + r.uniform(-.2, .2); el = r.uniform(-.4, 1.); k = .55 + .45 * r.rand(); o = ce_ + np.array([math.cos(t) * .098 * k, .010 + .034 * el - .022 * k * abs(math.cos(t)), math.sin(t) * .055 * k]) * tam; e = un(np.array([-math.sin(t) + r.normal(0, .45), r.normal(.10, .50), math.cos(t) + r.normal(0, .45)])); a_ = un(np.cross(e, [0, 1, .01])); b_ = np.cross(e, a_); rr = r.uniform(.036, .056) * tam; w = r.uniform(0, 6.28); an = np.linspace(w, w + r.uniform(3.6, 5.2), 9); q = o + rr * (np.cos(an)[:, None] * a_ + np.sin(an)[:, None] * b_ * .85); u = r.rand(); L(q, .0140 * tam, .0105 * tam, fora=lambda c, o=ce_: un(c - o), cor0=c0 * (.9 + .4 * u), cor1=c0 + (c1 - c0) * (.10 + .55 * u ** 2), sulcos=3, lados=20, perfil=([0, .15, .6, 1], [.5, 1, .9, .25]))
    for i in range(18):
        t = r.uniform(0, 2 * math.pi) if i > 9 else r.uniform(.15, 2.99); an = np.linspace(0, r.uniform(2.8, 3.9), 10); a_ = un(np.array([math.cos(t), r.uniform(.25, .9), math.sin(t) * .8])); e = un(np.cross(a_, [r.normal(0, .4), 1, r.normal(0, .4)])); b_ = np.cross(e, a_); rr = r.uniform(.046, .078) * tam; o = ce_ + a_ * [.080, .010, .035] * tam; q = o + rr * (a_ * (np.sin(an) * 1.0)[:, None] + b_ * (-np.cos(an) * .72)[:, None]); L(q, r.uniform(.0052, .0088), .0056, fora=lambda c, o=ce_: un(c - o), cor0=c0 * 1.5, cor1=c0 + (c1 - c0) * r.uniform(.35, .8), sulcos=2, lados=14, n=26, perfil=([0, .1, .7, 1], [.8, 1, .8, .15]))
    for l in ([(147, 184, .010), (151, 160, .034), (172, 136, .046), (203, 122, .044), (226, 119, .030)], [(440, 104, .034), (488, 105, .044), (530, 118, .046), (562, 143, .044), (580, 170, .036), (584, 194, .010)]): L(im(l), .0062, .0052, cor0=c0 * 1.5, cor1=c0 + (c1 - c0) * .7, sulcos=2, lados=14, n=30, perfil=([0, .1, .7, 1], [.8, 1, .9, .3]))
    # 4. franja cortina: sai da risca, faz o rolo na testa e desce pelos lados do rosto
    tons = dict(e=(ce * 1.25, c0 * .9, None), c=(c0 * 1.05, c0 * 1.25, cm), m=(c0 * 1.1, cm, c0 + (c1 - c0) * .5), l=(c0 * 1.1 + (c1 - c0) * .06, c0 + (c1 - c0) * .62, c1 * .85))
    for l, lg, al, tom in FRANJA: a, b, bo = tons[tom]; L(im(l), lg, al, n=46, lados=32, cor0=a, cor1=b, cor_borda=bo, sulcos=4, fundo=.17, perfil=([0, .08, .22, .60, .85, 1], [.30, .70, 1., 1., .72, .07]))
    # nuca: pontas escuras que aparecem embaixo do queixo
    for q, l in (([(214, 672, -.070), (212, 700, -.078), (203, 730, -.082), (183, 757, -.080)], .0135), ([(182, 640, -.060), (177, 676, -.066), (182, 702, -.066)], .0090), ([(484, 672, -.070), (490, 702, -.078), (504, 728, -.082), (527, 742, -.080)], .0135), ([(508, 660, -.066), (515, 692, -.072), (527, 714, -.075), (545, 727, -.074)], .0105), ([(250, 690, -.080), (249, 716, -.086), (256, 734, -.088)], .0080)): L(da_imagem('polly', q), l, l * .62, cor0=ce * 1.2, cor1=c0 * 1.1, sulcos=2, lados=16, perfil=([0, .4, .75, 1], [.85, 1, .7, .06]))
    # fios arrepiados bem finos
    for l in ([(152, 176, .020), (108, 218, .050), (78, 268, .056), (60, 330, .056), (50, 395, .050), (44, 448, .044)], [(120, 205, .030), (88, 245, .050), (66, 300, .052), (49, 352, .050)], [(560, 205, .030), (622, 240, .054), (656, 296, .058), (660, 345, .054), (674, 402, .054), (680, 455, .050), (670, 500, .040)], [(600, 235, .030), (640, 262, .052), (662, 312, .054)], [(650, 360, .040), (672, 420, .052), (684, 478, .050), (678, 540, .040)], [(80, 440, .036), (58, 500, .044), (44, 560, .040), (48, 620, .034)]): L(im(l), .0011, .0011, cor0=c1 * .7, cor1=c1, sulcos=1, lados=5, n=24, perfil=([0, .5, 1], [1, 1, .3]))
    for i in range(12): g = r.choice([-1, 1]) * r.uniform(62, 130); a = r.uniform(5, 50); p = corre(cab, g, a, (r.normal(0, .5), r.normal(-.1, .5), -.7), r.uniform(.09, .16), lev=(.03, .056, .066, .062, .054)); L(p, .0010, .0010, cor0=c1 * .7, cor1=c1 * .9, sulcos=1, lados=5, n=18, perfil=([0, .5, 1], [1, 1, .4]))
    # 5. mechas soltas do lado do rosto
    sol = []
    if solto:
        for l, lg, tom in SOLTAS: a, b, bo = tons[tom]; p = da_imagem('polly', l); sg = np.sign(p[:, 0].mean()); sol.append((mecha(p, lg, lg * .72, fora=np.array([sg * .45, 0, 1.]), mat='cabelo', cor0=a, cor1=b, sulcos=2, fundo=.20, n=44, lados=16, perfil=([0, .14, .50, .82, 1], [.30, 1., .90, .55, .05]), cor_borda=bo), p))
    return ms, sol


# ---------------------------------------------------------------- mais penteados
def calvo(cab, cor='#b9b5ad', luz='#d5d2cb', escuro='#9a968f', semente=5, tufo=1., fios=3):
    """careca no alto, tufos cheios dos lados e atrás"""
    r = R_(semente); c0, c1, ce = Hx(cor), Hx(luz), Hx(escuro); ms = []; f = fora(cab); g = np.linspace(60, 300, 150); q = 180 - np.abs(g - 180); baixo = np.interp(q, [60, 66, 78, 86, 95, 112, 130, 180], [8, 1, -1, 5, 3, -16, -33, -40]); cima = np.interp(q, [60, 66, 80, 100, 130, 180], [12, 22, 30, 32, 29, 25]); v = np.linspace(0, 1, 26)[:, None]; A_ = baixo + (cima - baixo) * v; e = np.minimum(np.minimum(v, 1 - v) / .22, np.minimum(g - 60, 300 - g) / 12); P = cab.casca(np.broadcast_to(g, A_.shape), A_, .0135 * np.sqrt(np.clip(e, 0, 1)) - .001); ms.append(M.grade(P, mat='cabelo', cor=ce, uv=np.stack([np.broadcast_to(np.linspace(0, 3.4, 150), A_.shape) + 4 * 720, v * 1.2 + 0 * A_], -1)).fora(cab.C)); L = lambda p, l, e_, **k: ms.append(mecha(p, l, e_, fora=f, mat='cabelo', **{**dict(cor0=c0 * r.uniform(.93, 1.05), cor1=c1 * r.uniform(.92, 1.02)), **k}))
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
