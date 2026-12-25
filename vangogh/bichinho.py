"""Bichos de vinil para cena sem foto: rato-candango (nao existe foto livre dele vivo). Pelo escuro, rabo curto e grosso."""
import functools, math, numpy as np, cv2
import malha as M, cabelo as K, direcao as D, motor as m, boneco as Bo
from malha import ss, un, cor as Hx, ruido3
MATS = Bo.materiais('#c08a72'); MATS.update(pelagem=dict(cor=(1., 1., 1.), rug=.86, f0=.03, veludo=.55, rel='camurca', relevo=.18, relesc=420., manchas=.16), molhado=dict(cor=(1., 1., 1.), rug=.12, f0=.05, verniz=.8), nu=dict(cor=(1., 1., 1.), rug=.55, f0=.035, pele=.6, rel='pele', relevo=.05, relesc=500.))
@functools.lru_cache(None)
def rato(cor='#4b3627', barriga='#8a705a', sem=3):
    """olha para +x, 26 cm do focinho ao rabo (tamanho de brinquedo)"""
    E, C, F, V = M.d_elip, M.d_caps, M.funde, np.array
    def corpo(p):
        d = E(p, (-.010, .080, 0), (.098, .062, .060)); d = F(d, E(p, (-.060, .078, 0), (.062, .066, .064)), .03); d = F(d, E(p, (.092, .112, 0), (.056, .048, .046)), .030); d = F(d, C(p, (.110, .104, 0), (.160, .092, 0), .031, .015), .022)
        for s in (1, -1): d = F(d, E(p, (-.062, .045, s * .040), (.042, .040, .026)), .020); d = F(d, C(p, (.048, .052, s * .034), (.060, .018, s * .040), .018, .011), .016); d = F(d, E(p, (.118, .098, s * .024), (.024, .020, .018)), .012)
        return d
    b = M.iso(corpo, (-.15, -.01, -.10), (.19, .19, .10), .0032, 'pelagem', Hx(cor), 2); y = b.p[:, 1]; b.pinta(Hx(barriga), ss(.055, .022, y) * ss(-.12, -.05, b.p[:, 0]) * .8); b.p += b.n * (.0016 * ruido3(b.p, 90, sem))[:, None]; b.renormaliza(); r = np.random.RandomState(sem); o = [b]
    a = b.p[b.tri]; ar = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1); k = r.choice(len(ar), 15000, p=ar / ar.sum()); u = r.dirichlet((1, 1, 1), len(k)); P = (a[k] * u[..., None]).sum(1); N = un((b.n[b.tri[k]] * u[..., None]).sum(1)); ok = (P[:, 1] > .022) & ~((P[:, 0] > .150)); P, N = P[ok], N[ok]; dr = un(np.stack([-np.ones(len(P)), -.25 + 0 * P[:, 0], 0 * P[:, 0]], 1) + r.normal(0, .22, P.shape)); L_ = np.interp(P[:, 0], [-.1, .06, .12, .16], [.013, .012, .007, .003]) * r.uniform(.7, 1.25, len(P)); cc = (Hx(cor) * (1 - ss(.055, .022, P[:, 1])[:, None]) + Hx(barriga) * ss(.055, .022, P[:, 1])[:, None]) * r.uniform(.62, 1.55, len(P))[:, None]
    o.append(K.pelos(P, N, dr, L_, r.uniform(.0007, .0012, len(P)), np.clip(cc, 0, 1), mat='pelo'))
    cam = M.spline(V([(-.100, .074, 0), (-.128, .066, .006), (-.158, .050, .018), (-.186, .034, .030)]), 26); t = np.linspace(0, 1, 26); rb = M.varre(cam, M.elipse(20), None, larg=(.0205 - .0105 * t) * (1 + .03 * np.cos(t * 95)), alt=(.0205 - .0105 * t) * (1 + .03 * np.cos(t * 95)), mat='nu', cor=Hx('#5a4032')); o.append(rb); o.append(M.esfera(cam[-1], (.0102,) * 3, 16, 'nu', Hx('#5a4032')))
    for s in (1, -1):
        c = V([.066, .152, s * .036]); n = un(V([.55, .25, s * .8])); e1 = un(np.cross(n, [0, 1, 0])); e2 = np.cross(e1, n); R = np.stack([e1, e2, n], 1); o += [M.esfera(c, (.024, .025, .0055), 26, 'nu', Hx('#6d4c3d'), R), M.esfera(c + n * .0030, (.0175, .0185, .0045), 22, 'nu', Hx('#b07c68'), R)]
        ey = V([.120, .124, s * .0345]); o += [M.esfera(ey, (.0135,) * 3, 28, 'molhado', Hx('#120b08')), M.esfera(ey + un(V([.6, .55, s * .75])) * .0118, (.0032,) * 3, 12, 'brilho', Hx('#ffffff'))]
        for i, (dy, dz) in enumerate(((.006, .9), (-.004, 1.), (-.013, .85))): q = V([[.158, .090 + dy * .3, s * .010], [.166, .092 + dy, s * .034 * dz], [.160, .088 + dy * 2.0, s * .062 * dz]]); o.append(M.tubo(M.spline(q, 10), .00055, 5, mat='borracha', cor=Hx('#d9cfc4')))
        for x, z, l in ((.064, s * .042, .020), (-.040, s * .050, .030)): o.append(M.esfera((x + l * .45, .0065, z), (l, .0070, .0105), 18, 'nu', Hx('#b98a76'))); o += [M.esfera((x + l * 1.25, .0050, z + j * .0062), (.0085, .0042, .0030), 10, 'nu', Hx('#b98a76')) for j in (-1, 0, 1)]
    o.append(M.esfera((.1745, .0935, 0), (.0078, .0068, .0080), 18, 'molhado', Hx('#7d4a42'))); return D.lote_solto(o, MATS)
def poe(l, x=0., y=0., z=0., giro=0., esc=1., rola=0.):
    """copia do bloco no lugar certo"""
    a, b = math.radians(giro), math.radians(rola); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) @ np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]]); f = lambda v: np.ascontiguousarray(v, np.float32); return dict(l, p=f(l['p'] @ R.T * esc + [x, y, z]), n=f(l['n'] @ R.T))
def desenha(T, lotes, o, al, fv, luz, exp=None, raio=.30, centro=(0, .08, 0)):
    """so bichos, sem boneco: devolve imagem e alfa"""
    T.luz(**luz); T.camera(o, al, fv); T.area_sombra(np.array(centro, float), raio); per = m.junta(lotes); T.projeta_sombra(per); T.desenha(per); T.oclusao(.03, .9, .8); im = T.acaba(None, .12, 0., 1.06, exp=exp); return im, np.clip(T.cor[..., 3] * 255, 0, 255).astype(np.uint8)
