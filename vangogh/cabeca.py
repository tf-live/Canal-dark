"""Cabeça do molde: crânio, bochecha, queixo, nariz, orelhas, pescoço e a casca onde o cabelo nasce.
As curvas saíram das duas imagens de referência (contorno do rosto do TiCo e da Polly)."""
import numpy as np, math
import malha as M
from malha import Malha, suav, ss, un, curva

CY = 1.000  # altura do centro da cabeça
# meia largura vista de frente, perfil da frente e da nuca: (altura, medida)
LARG = [(.7451, 0), (.7490, .042), (.7565, .078), (.7700, .108), (.7965, .1435), (.8360, .1735), (.8850, .1890), (.930, .2000), (.980, .2080), (1.030, .2120), (1.080, .2090), (1.130, .1985), (1.180, .1760), (1.220, .1430), (1.250, .1000), (1.267, .0500), (1.272, 0)]
FRENTE = [(.7451, 0), (.7480, .050), (.7540, .090), (.7680, .126), (.7900, .150), (.8220, .1690), (.8550, .1790), (.8900, .1840), (.930, .1870), (.980, .1910), (1.030, .1935), (1.080, .1900), (1.130, .1770), (1.180, .1530), (1.220, .1200), (1.250, .0800), (1.267, .0400), (1.272, 0)]
NUCA = [(.7451, 0), (.7520, .030), (.7700, .058), (.8000, .092), (.8400, .130), (.9000, .170), (.9700, .1960), (1.040, .2050), (1.100, .1980), (1.160, .1740), (1.210, .1360), (1.250, .0800), (1.267, .0400), (1.272, 0)]
ROSTO = dict(nariz=(0., .880, .0215, .0200), bochecha=.006, orbita=.0045, olho=(.0985, .9265), queixo=.003, testa=.0, boca_y=.822)

def _polar(tab):
    t = np.array(tab, float); y, r = t[:, 0] - CY, t[:, 1]; a = np.arctan2(y, r); R = np.hypot(y, r); o = np.argsort(a); a, R = a[o], R[o]
    # simétrica nas pontas, para fechar redondo em cima e embaixo
    a2 = np.r_[-np.pi - a[1:6][::-1], a, np.pi - a[-6:-1][::-1]]; R2 = np.r_[R[1:6][::-1], R, R[-6:-1][::-1]]; from scipy.interpolate import PchipInterpolator
    g = np.linspace(-np.pi / 2 - .5, np.pi / 2 + .5, 400); f = PchipInterpolator(a2, R2)(g); f = M.gf(f, 6, mode='nearest')
    # as três curvas chegam ao polo com o mesmo raio (senão aparece um bico no topo e no queixo)
    for q, r0 in ((-np.pi / 2, CY - tab[0][0]), (np.pi / 2, tab[-1][0] - CY)): f = f + (r0 - np.interp(q, g, f)) * np.exp(-((g - q) / .26) ** 2)
    return lambda x: np.interp(x, g, f)

class Cabeca:
    def __init__(s, larg=None, frente=None, nuca=None, rosto=None, p=2.28, topo=1.):
        """topo < 1 abaixa o alto da cabeça sem mexer no rosto"""
        ab = lambda t: [(y if y < CY else CY + (y - CY) * topo, r) for y, r in t]; s.fx, s.ff, s.fb = (_polar(ab(t)) for t in (larg or LARG, frente or FRENTE, nuca or NUCA)); s.r = {**ROSTO, **(rosto or {})}; s.p = p; s.C = np.array([0, CY, 0.])
        nx, ny, nr, nh = s.r['nariz']; s.nariz = (nx, ny, nr, nh)
    def raio(s, d):
        """distância do centro até a pele na direção d (vetores unitários)"""
        d = np.asarray(d, float); el = np.arcsin(np.clip(d[..., 1], -1, 1)); h = np.hypot(d[..., 0], d[..., 2]); polo = h < 1e-7; h = np.maximum(h, 1e-9); cx, cz = np.where(polo, 1., np.abs(d[..., 0]) / h), np.where(polo, 0., d[..., 2] / h); rx = s.fx(el); rz = np.where(cz > 0, s.ff(el), s.fb(el)); p = np.where(cz > 0, s.p, 2.12); p = 2 + (p - 2) * np.clip(np.cos(el) * 1.25 - .15, 0, 1) ** 2; return ((cx / rx) ** p + (np.abs(cz) / rz) ** p) ** (-1 / p)
    def relevo(s, x, y):
        """nariz, bochecha, órbita e queixo: quanto a pele sai para a frente (m)"""
        nx, ny, nr, nh = s.nariz; q = np.hypot((x - nx) / 1.10, (y - ny) * np.where(y > ny, .80, 1.12)) / nr; n = nh * 1.08 * np.exp(-(q ** 3.3) * .95) + nh * .22 * np.exp(-((x - nx) / (nr * .8)) ** 2 - ((y - ny - .030) / .030) ** 2); ox, oy = s.r['olho']; ax = np.abs(x)
        b = s.r['bochecha'] * np.exp(-((ax - .112) / .048) ** 2 - ((y - (oy - .070)) / .036) ** 2); o = -s.r['orbita'] * np.exp(-(((ax - ox) / .060) ** 2 + ((y - oy) / .054) ** 2) ** 1.6); q = s.r['queixo'] * np.exp(-(x / .045) ** 2 - ((y - .772) / .020) ** 2); by = s.r['boca_y']; l = .0022 * np.exp(-(x / .034) ** 2 - ((y - by + .011) / .0085) ** 2) - .0016 * np.exp(-(x / .040) ** 2 - ((y - by + .026) / .009) ** 2); return n + b + o + q + l
    def ponto(s, d, fora=0.):
        """pele na direção d, com o relevo do rosto; fora = quanto afasta da pele"""
        d = un(d); q = s.C + d * (s.raio(d) + fora)[..., None]; k = ss(.02, .09, q[..., 2]); q = q.copy(); q[..., 2] += s.relevo(q[..., 0], q[..., 1]) * k; return q
    def casca(s, phi, theta, fora=0.):
        """ponto do couro cabeludo por ângulo: phi = giro (0 na frente, + para a esquerda dele), theta = altura (90 no topo). graus"""
        f, t = np.radians(phi), np.radians(theta); d = np.stack(np.broadcast_arrays(np.sin(f) * np.cos(t), np.sin(t), np.cos(f) * np.cos(t)), -1); return s.C + d * (s.raio(d) + fora)[..., None]
    def z_frente(s, x, y, relevo=True):
        """z da pele do rosto no ponto (x, y) visto de frente"""
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); lo = np.zeros(x.shape); hi = np.full(x.shape, .30)
        for _ in range(34): m = (lo + hi) / 2; v = np.stack([x, y - CY, m], -1); r = np.linalg.norm(v, axis=-1); dentro = r < s.raio(v / np.maximum(r, 1e-9)[..., None]); lo = np.where(dentro, m, lo); hi = np.where(dentro, hi, m)
        z = (lo + hi) / 2; return z + (s.relevo(x, y) * ss(.02, .09, z) if relevo else 0)
    def no_rosto(s, x, y, fora=0.):
        """ponto e normal na pele do rosto"""
        e = 1.5e-3; z = s.z_frente(x, y); zx = (s.z_frente(np.asarray(x) + e, y) - s.z_frente(np.asarray(x) - e, y)) / (2 * e); zy = (s.z_frente(x, np.asarray(y) + e) - s.z_frente(x, np.asarray(y) - e)) / (2 * e); n = un(np.stack([-zx, -zy, np.ones_like(z)], -1)); x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return np.stack([x, y, z], -1) + n * np.asarray(fora)[..., None] if np.ndim(fora) else np.stack([x, y, z], -1) + n * fora, n
    def malha(s, nb=160, na=104):
        """rosto e crânio. O polo fica na ponta do nariz, onde a malha é mais fina"""
        a = np.linspace(0, 1, na) ** 1.12 * np.pi; b = np.linspace(0, 2 * np.pi, nb, endpoint=False); c0 = np.array([0, s.nariz[1] - CY, 0.]); dz = np.stack([np.sin(a)[:, None] * np.cos(b), np.sin(a)[:, None] * np.sin(b), np.cos(a)[:, None] * np.ones(nb)], -1)
        # inclina o polo para o nariz
        t = math.atan2(c0[1], .19); R = np.array([[1, 0, 0], [0, math.cos(t), math.sin(t)], [0, -math.sin(t), math.cos(t)]]); d = dz @ R.T; P = s.ponto(d); m = M.grade(P, True, mat='rosto').fora(s.C); m.uv = s.uv(m.p); return m
    def uv(s, p):
        """frente: projeção direta; do lado a textura continua dando a volta, sem esticar"""
        x, z = p[:, 0], p[:, 2]; f = np.arctan2(np.abs(x), z); f1 = math.radians(50); r = np.hypot(x, z); u = np.where(f < f1, np.abs(x), r * (math.sin(f1) + math.cos(f1) * (f - f1))); u = np.minimum(u, UVX * .985); g = np.degrees(f); k = ss(96, 112, g); u = u * (1 - k) + UVX * .985 * k; y = p[:, 1]; k = ss(114, 132, g); y = y * (1 - k) + (UVY - .004) * k; u = u * (1 - ss(134, 166, g)); return np.clip(np.stack([(np.sign(x) * u + UVX) / (2 * UVX), (UVY - y) / (2 * UVX)], 1), .001, .999)
UVX, UVY = .262, 1.262  # o rosto ocupa a textura inteira: x de -.262 a .262, y de .738 a 1.262
def px(x, y, n): return (np.asarray(x) + UVX) / (2 * UVX) * n, (UVY - np.asarray(y)) / (2 * UVX) * n

def peso_mandibula(p, boca_y=.822):
    """quanto cada ponto do rosto acompanha a mandíbula (0..1)"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]; v = ss(boca_y + .006, boca_y - .020, y); lat = 1 - ss(.075, .185, np.abs(x)) * .85; fr = ss(-.01, .07, z); return v * lat * fr

def orelha(cab, cor=(1., .985, .975), escala=1., y=None, fora=0.):
    """orelha esquerda, grande e em concha, colada na cabeça. Virada 45 graus: aparece bem de frente e também de lado"""
    yo = (cab.r['olho'][1] - .030) if y is None else y; xs = float(cab.raio(un(np.array([[1., (yo - CY) / .19, .0]])))[0]) * math.cos(math.asin((yo - CY) / .22)); c = np.array([xs + .021 + fora, yo, -.010]); a = math.radians(40); tz = math.radians(-8)
    Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); Rz = np.array([[math.cos(tz), -math.sin(tz), 0], [math.sin(tz), math.cos(tz), 0], [0, 0, 1]]); R = Ry @ Rz; k = 1 / escala
    def f(p):
        q = (p - c) @ R * k; x, yy, z = q[:, 0], q[:, 1], q[:, 2]; w = 1 - .22 * ss(.0, -.066, yy); xw = np.stack([x / w, yy, z], 1); e = M.d_elip(xw, (-.004, 0, 0), (.0535, .0670, .0225)); concha = M.d_elip(xw, (-.005, .003, .0215), (.0365, .0490, .0215)); d = M.tira(e, concha, .014)
        dobra = M.d_caps(q, (.012, .030, .006), (-.004, -.012, .004), .0065, .0050); d = M.funde(d, dobra, .010); haste = M.d_caps(q, (-.040, .030, -.010), (-.040, -.030, -.010), .022); d = M.funde(d, haste, .016); tr = M.d_elip(q, (-.032, -.008, .013), (.0095, .0130, .0090)); return M.funde(d, tr, .012) / k
    r = .094 * escala; m = M.iso(f, c - r, c + r, .0032, 'pele', None, 3); l = (m.p - c) @ R * k; dentro = ss(1.10, .60, np.hypot((l[:, 0] + .005) / .0365, (l[:, 1] - .003) / .0490)) * ss(-.004, .004, l[:, 2]); m.cor[:] = cor; m.pinta((.90, .60, .50), dentro * .55); borda_ = ss(.70, 1.05, np.hypot(l[:, 0] / .0535, l[:, 1] / .0670)) * ss(-.03, .01, l[:, 0]); m.pinta((1.0, .84, .77), borda_ * .45); return m

def pescoco(esq, cor=(1, .97, .95), raio=.052, topo=.86, base=.655, abre=.30):
    y = np.linspace(topo, base, 16); t = np.linspace(0, 1, 16); b = np.linspace(0, 2 * np.pi, 40, endpoint=False); r = raio * (1 + .10 * np.abs(t - .55) ** 1.5 * 2 + abre * ss(.62, 1.1, t) ** 1.4); z0 = -.014 + 0 * t; P = np.stack([r[:, None] * np.cos(b) * 1.02, np.repeat(y[:, None], 40, 1), z0[:, None] + r[:, None] * np.sin(b) * .96], -1); m = M.grade(P, True, mat='pele', cor=cor).fora((0, .75, -.014)); yy = m.p[:, 1]; a = ss(esq.J[4][1] - .03, esq.J[5][1] + .02, yy); j = np.zeros((len(yy), 4), int); w = np.zeros((len(yy), 4)); j[:, 0] = esq.id['upperChest']; j[:, 1] = esq.id['neck']; j[:, 2] = esq.id['head']; g = ss(.0, .35, a); h = ss(.55, 1., a); w[:, 0] = 1 - g; w[:, 1] = g - h; w[:, 2] = h; m.j, m.w = j, np.clip(w, 0, 1); m.p[:, 1] -= m.w[:, 2] * esq.sobe_cab; m.pinta((.55, .38, .29), ss(esq.J[5][1] - .080, esq.J[5][1] - .025, yy) * .95); return m  # embaixo do queixo o pescoço fica na sombra, como nas imagens
