"""Rosto de anime: maxilar em V, narizinho, pele limpa, queixo que desce quando fala e boca DESENHADA por cima (formas de fala)."""
import numpy as np, cv2, math
import cairocffi as cairo
import vrm
from vrm import Malha
from scipy.interpolate import PchipInterpolator as PI
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# contorno do rosto de frente: (altura do olho=0 ao queixo=1, meia largura / largura no olho)
FORMAS = dict(
    heroi=dict(alt=.915, W=[(0, 1.), (.16, .960), (.27, .885), (.38, .822), (.50, .748), (.61, .655), (.72, .530), (.82, .385), (.90, .250), (.96, .135), (1., .0)], Zm=[(0, .940), (.2, .940), (.38, .932), (.52, .918), (.66, .892), (.80, .848), (.90, .785), (1., .690)], nariz=(.040, .055, .45)),
    moca=dict(alt=.880, W=[(0, 1.), (.16, .965), (.27, .895), (.38, .830), (.50, .752), (.61, .650), (.72, .515), (.82, .368), (.90, .236), (.96, .126), (1., .0)], Zm=[(0, .87), (.2, .868), (.38, .866), (.52, .860), (.66, .840), (.80, .798), (.90, .740), (1., .645)], nariz=(.034, .050, .46)),
    velho=dict(alt=.945, W=[(0, 1.), (.16, .970), (.27, .915), (.38, .868), (.50, .812), (.61, .738), (.72, .628), (.82, .488), (.90, .340), (.96, .190), (1., .0)], Zm=[(0, .940), (.2, .940), (.38, .935), (.52, .922), (.66, .900), (.80, .860), (.90, .805), (1., .715)], nariz=(.215, .100, .385)))
ZE = [(0, -.10), (.25, -.05), (.40, .24), (.55, .34), (.70, .41), (.82, .48), (.92, .58), (1., .670)]   # profundidade da beirada do maxilar
BOCA_T = .665   # altura da boca (0 olho, 1 queixo)

def _fatia(a, y):
    s = a[..., 1] - y; o = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        k = s[:, i] * s[:, j] < 0; t = (s[k, i] / (s[k, i] - s[k, j]))[:, None]; o.append(a[k, i] * (1 - t) + a[k, j] * t)
    return np.concatenate(o)

class Superficie:
    """frente do rosto em formula: z e normal para qualquer (x, y)"""
    def __init__(s, ey, W0, hz, forma, nariz=None):
        f = FORMAS[forma]; s.ey, s.W0, s.hz, s.Hn = ey, W0, hz, f['alt'] * W0; g = lambda P: PI([p[0] for p in P], [p[1] for p in P], extrapolate=False); s.W_, s.Z_, s.E_ = g(f['W']), g(f['Zm']), g(ZE); s.nz = nariz or f['nariz']; s.n = 2.3; s.boca = (ey - BOCA_T * s.Hn); s.queixo = ey - s.Hn
    def t(s, y): return (s.ey - y) / s.Hn
    def W(s, t): return s.W_(np.clip(t, 0, 1)) * s.W0
    def E(s, t): return s.E_(np.clip(t, 0, 1)) * s.W0
    def z(s, x, y):
        t = s.t(y); W = np.maximum(s.W(t), 1e-4); u = np.clip(np.abs(x) / W, 0, .9995); e = s.E(t); m_ = s.Z_(np.clip(t, 0, 1)) * s.W0; b = e + (m_ - e) * (1 - u ** s.n) ** (1 / s.n); a, w, h = s.nz; d = (t - h); lado = np.exp(-(x / (w * s.W0)) ** 2); alt = np.where(d < 0, np.exp(-(d / .110) ** 2), np.exp(-(d / .050) ** 2)); return b + a * s.W0 * lado * alt
    def normal(s, x, y, h=6e-4):
        x, y = np.asarray(x, float), np.asarray(y, float); W = np.maximum(s.W(s.t(y)), 1e-4); xl = np.clip(x, -.985 * W, .985 * W); dx = (s.z(xl + h, y) - s.z(xl - h, y)) / (2 * h); dy = (s.z(xl, y + h) - s.z(xl, y - h)) / (2 * h); n = np.stack([-dx, -dy, np.ones_like(dx)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
    def queixo_morfo(s, p):
        """deslocamento de cada ponto quando a boca abre (1 = bem aberta): o queixo desce e volta um pouco"""
        t = s.t(p[:, 1]); k = ss(.60, .97, t) * (1 - ss(.52, .98, np.abs(p[:, 0]) / s.W0)) * ss(-.25, .35, (p[:, 2] - s.hz) / s.W0); return np.stack([-np.sign(p[:, 0]) * .02 * k * np.abs(p[:, 0]), -.150 * s.W0 * k, -.030 * s.W0 * k], 1).astype(np.float32)

def resculpe(M, forma='heroi', nariz=None):
    """refaz a parte de baixo do rosto em cima de uma superficie lisa. Guarda M.sup"""
    idx = {k['nome']: i for i, k in enumerate(M.materiais)}; sk = [i for n, i in idx.items() if 'Face_00_SKIN' in n][0]; bo = [i for n, i in idx.items() if 'FaceMouth' in n][0]; F = M.malhas['Face']
    F = F._corta(F.mat != bo); F = vrm.alisa(F, .7, F.mat == sk); M.malhas['Face'] = F; V = np.unique(F.tri[F.mat == sk]); T = F.pos[F.tri[F.mat == sk]].astype(float); r = M.rosto; ey, H, hz = float(r['olho'][1]), float(r['H']), float(r['hz'])
    P = F.pos[V].astype(float); q = P[(np.abs(P[:, 0]) < .03) & (P[:, 2] > hz + .55 * r['larg'])]; tc = (ey - q[:, 1].min()) / H; tg = np.linspace(-.1, tc - .012, 46); W, E = [], []
    for t in tg: f = _fatia(T, ey - t * H); f = f[f[:, 2] > hz - .30 * r['larg']]; i = np.abs(f[:, 0]).argmax(); W.append(abs(f[i, 0])); E.append(f[i, 2])
    W = np.array(W); W = np.convolve(np.pad(W, 1, mode='edge'), [.25, .5, .25], 'valid'); E = np.array(E); E = np.convolve(np.pad(E, 2, mode='edge'), [.1, .2, .4, .2, .1], 'valid'); W0 = float(np.interp(.05, tg, W)); S = Superficie(ey, W0, hz, forma, nariz); M.sup = S; k0 = .38 * H / S.Hn; g = PI([-1., 0, .38, tc], [-H / S.Hn, 0, k0, 1.], extrapolate=True); desce = S.Hn - H * tc
    def dobra(p, n=None):
        """(posicao, normal) antigos -> novos"""
        x, y, z = p.T; t = (ey - y) / H; sg = np.where(x < 0, -1., 1.); Wo = np.interp(t, tg, W); Eo = np.interp(t, tg, E); u = np.clip(np.abs(x) / np.maximum(Wo, .004), 0, 1.02); fr = ss(Eo - .016, Eo + .004, z) * (t < tc + .02); fall = ss(-.03 * W0 / .212, .055 * W0 / .212, z - hz) * ss(.0, .34, t); tn = np.clip(g(np.minimum(t, tc)), None, 1.); y1 = ey - S.Hn * tn - np.maximum(t - tc, 0) * H; y2 = y + (y1 - y) * fall
        Wn = np.where(tn > 0, S.W(tn), Wo); x1 = sg * u * Wn; x2 = x + (x1 - x) * fall; ax = np.abs(x) / W0; ini = np.interp(ax, [0, .10, .20, .74, .88, 1.], [.08, .10, .37, .37, .26, .22]); fim = np.interp(ax, [0, .10, .20, .74, .88, 1.], [.24, .26, .48, .48, .42, .40]); bl = ss(0, 1, (t - ini) / (fim - ini)) * fr
        zs = S.z(x2, y2); perto = ss(.10, .22, ax) * ss(.86, .76, ax) * (1 - ss(.44, .56, t)); zs = z + (zs - z) * (1 - perto) + np.clip(zs - z, -.0008, .0010) * perto; z2 = z + (zs - z) * bl; atras = (1 - fr) * fall * ss(.38, .60, t); z2 = z2 + (S.E(tn) - Eo) * atras * (1 - bl); o = np.stack([x2, y2, z2], 1)
        if n is None: return o
        nn = S.normal(x2, y2); n2 = n * (1 - bl[:, None]) + nn * bl[:, None]; return o, n2 / np.maximum(np.linalg.norm(n2, axis=1, keepdims=True), 1e-9)
    p0 = F.pos[V].astype(float); p1, n1 = dobra(p0, F.nor[V].astype(float))
    for k in list(F.morfos):
        d = F.morfos[k][V].astype(float)
        if k.startswith('MTH'): F.morfos[k] = np.zeros_like(F.pos); continue
        m_ = np.abs(d).sum(1) > 1e-6; nv = np.zeros_like(d)
        if m_.any(): nv[m_] = dobra(p0[m_] + d[m_]) - p1[m_]
        F.morfos[k] = F.morfos[k].copy(); F.morfos[k][V] = nv.astype(np.float32)
    F.pos[V] = p1.astype(np.float32); F.nor[V] = n1.astype(np.float32); q = np.zeros_like(F.pos); q[V] = S.queixo_morfo(p1); F.morfos['QUEIXO'] = q
    # mascara lisa no lugar da frente de baixo (nariz, labios e queixo da malha antiga saem)
    from scipy.interpolate import LinearNDInterpolator as LI, NearestNDInterpolator as NI
    t1 = S.t(p1[:, 1]); u1 = np.abs(p1[:, 0]) / np.maximum(S.W(t1), 1e-4); fr1 = n1[:, 2] > .02; marca = np.zeros(len(F.pos), bool); marca[V] = fr1 & (t1 > .56) & (u1 < .975) & (p1[:, 2] > hz + .2 * W0); some = (F.mat == sk) & marca[F.tri].all(1); base = V[fr1 & (t1 > .20)]; xy = F.pos[base][:, :2].astype(float); uvb = F.uv[base].astype(float); li, ni = LI(xy, uvb), NI(xy, uvb)
    tt = np.concatenate([np.linspace(.50, .93, 32), [.95, .968, .982, .992, .9985]]); uu = np.sin(np.linspace(-1, 1, 41) * math.pi / 2 * .985) / math.sin(math.pi / 2 * .985); X = uu[None] * S.W(tt)[:, None]; Y = np.repeat((S.ey - tt * S.Hn)[:, None], len(uu), 1); Zs = S.z(X, Y); Ns = S.normal(X, Y); fora = np.exp(-np.abs(np.arange(len(tt)))[:, None] * 9.) * 0; pg = np.stack([X, Y, Zs], -1) + Ns * .0004; M.vmax = float(li(0., S.ey - .80 * S.Hn)[1]) if np.ndim(li(0., S.ey - .80 * S.Hn)) == 1 else float(li(0., S.ey - .80 * S.Hn)[0, 1]); q_ = np.asarray(li(0., S.ey - (S.nz[2] + .035) * S.Hn)).ravel(); M.uv_nariz = (float(q_[0]), float(q_[1])); uvg = li(X.ravel(), Y.ravel()); k = np.isnan(uvg[:, 0]); uvg[k] = ni(X.ravel()[k], Y.ravel()[k]); uvg = uvg.reshape(*X.shape, 2); uvg[..., 1] = np.minimum(uvg[..., 1], M.vmax); uvg = np.stack([cv2.GaussianBlur(uvg[..., c].astype(np.float32), (5, 5), 1.) for c in (0, 1)], -1)
    R, C = X.shape; i = np.arange((R - 1) * C).reshape(R - 1, C)[:, :-1].ravel(); tm = np.concatenate([np.stack([i, i + C, i + 1], 1), np.stack([i + 1, i + C, i + C + 1], 1)]); pg, Ns = pg.reshape(-1, 3), Ns.reshape(-1, 3); jg = np.zeros((len(pg), F.junta.shape[1]), np.int32); jg[:, 0] = M.humano['head']; wg = np.zeros((len(pg), F.junta.shape[1]), np.float32); wg[:, 0] = 1
    F2 = F._corta(~some); n0 = len(F2.pos); mf = {k: np.concatenate([v, np.zeros((len(pg), 3), np.float32)]) for k, v in F2.morfos.items()}; mf['QUEIXO'][n0:] = S.queixo_morfo(pg); F = Malha(np.concatenate([F2.pos, pg]), np.concatenate([F2.nor, Ns]), np.concatenate([F2.uv, uvg.reshape(-1, 2)]), np.concatenate([F2.junta, jg]), np.concatenate([F2.peso, wg]), np.concatenate([F2.tri, tm + n0]), np.concatenate([F2.mat, np.full(len(tm), sk, np.int32)]), mf); M.malhas['Face'] = F; M.mascara = (n0, len(pg))
    # pescoco por baixo do queixo acompanha
    B = M.malhas['Body']; hd = M.humano['head']; k = ((B.junta == hd) * B.peso).sum(1); q = k > .02; B.pos[q] = (B.pos[q] * (1 - k[q, None]) + dobra(B.pos[q].astype(float)) * k[q, None]).astype(np.float32)
    M.rosto = dict(r, queixo=S.queixo, W0=W0, Hn=S.Hn); M.boca = (S.boca, .16 * W0); w0 = M.warp; M.warp = lambda p, frente=None: dobra(w0(p, frente).astype(float)).astype(np.float32); return M

def limpa_pele(im, uvn=(.5, .70), cor=(196, 116, 96), nariz=1., olheira=.6):
    """apaga nariz, risco da boca e brilho do labio da textura e pinta um narizinho de anime"""
    H, W = im.shape[:2]; im = im.copy(); k = W / 1024; m_ = np.zeros((H, W), np.uint8); cv2.ellipse(m_, (W // 2, int(.655 * H)), (int(.055 * W), int(.075 * H)), 0, 0, 360, 255, -1); cv2.ellipse(m_, (W // 2, int(.765 * H)), (int(.115 * W), int(.040 * H)), 0, 0, 360, 255, -1); a = cv2.resize(im[..., :3], (256, 256), interpolation=cv2.INTER_AREA); b = cv2.resize(m_, (256, 256), interpolation=cv2.INTER_AREA); f = cv2.inpaint(a, (b > 20).astype(np.uint8), 5, cv2.INPAINT_TELEA); f = cv2.GaussianBlur(f, (0, 0), 3); f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32); w = cv2.GaussianBlur(m_.astype(np.float32) / 255, (0, 0), 7 * k)[..., None]; im[..., :3] = (im[..., :3] * (1 - w) + f * w).astype(np.uint8)
    if olheira:  # tira o laranja pesado do canto do olho
        yy, xx = np.mgrid[0:H, 0:W]; g = im[int(.60 * H), int(.5 * W), :3].astype(np.float32); w = np.exp(-(((np.abs(xx / W - .5) - .175) / .115) ** 2 + ((yy / H - .545) / .085) ** 2) ** 1.4)[..., None] * olheira; im[..., :3] = (im[..., :3] * (1 - w) + g * w).astype(np.uint8)
    if nariz:  # risquinho curto e uma sombrinha
        x, y = uvn[0] * W, uvn[1] * H; ov = np.zeros((H, W), np.float32); P = np.int32(np.array([(x - 5 * k * nariz, y - 1.5 * k), (x - .5 * k, y + 3.5 * k), (x + 6 * k * nariz, y + 1.0 * k)]) * 16); cv2.polylines(ov, [P], False, 1., max(1, int(round(3.2 * k * nariz))), cv2.LINE_AA, 4); ov = cv2.GaussianBlur(ov, (0, 0), 1.0 * k)[..., None] * .85; im[..., :3] = (im[..., :3] * (1 - ov) + np.array(cor, np.float32) * ov).astype(np.uint8)
    return im

# ------------------------------------------------------------------ a boca desenhada
#            meia largura, sobe labio de cima, desce labio de baixo, canto(+sorri), redondo, dentes cima, dentes baixo, lingua, bico (0..1)
FALA = dict(
    X=(.130, .000, .000, .020, .30, .0, .0, .0, 0.), M=(.122, .000, .000, .004, .30, .0, .0, .0, .1),
    A=(.200, .048, .235, .012, .72, .50, .0, .85, 0.), AN=(.170, .040, .160, .010, .72, .45, .0, .60, 0.), EH=(.208, .044, .190, .018, .62, .60, .0, .65, 0.),
    E=(.215, .038, .130, .022, .55, .80, .0, .45, 0.), I=(.222, .030, .076, .028, .45, 1.0, .55, .10, 0.), OH=(.142, .058, .200, .000, 1.0, .28, .0, .55, .55),
    O=(.112, .055, .160, .000, 1.0, .15, .0, .35, .80), U=(.064, .038, .072, .000, 1.0, .0, .0, .0, 1.0), F=(.142, .026, .030, .004, .45, 1.0, .0, .0, 0.),
    S=(.178, .026, .062, .016, .45, 1.0, 1.0, .0, 0.), CH=(.112, .050, .070, .000, .85, 1.0, 1.0, .0, .8), L=(.160, .032, .110, .010, .60, .50, .0, 1.0, 0.), K=(.160, .034, .100, .010, .62, .50, .0, .40, 0.))
FALA = {k: np.array(v, float) for k, v in FALA.items()}
RISO = np.array([.225, .032, .175, .050, .58, .70, .0, .60, 0.])   # sorriso aberto
CX, CY = .325, .115   # meia largura e quanto a placa sobe acima da linha da boca (em larguras de rosto); desce ate .40
BX = .405
N_W, N_H = 416, 330
class Boca:
    """placa colada no rosto com a boca pintada quadro a quadro"""
    def __init__(s, S, cor_linha=(58, 22, 26), dentro=(96, 22, 34), fundo=(58, 10, 22), lingua=(226, 104, 112), dente=(255, 252, 246), grossa=1., folga=.0016):
        s.S, s.cl, s.cd, s.cf, s.cg, s.ct, s.g = S, cor_linha, dentro, fundo, lingua, dente, grossa; s.ult = None; s.lim = None if np.ndim(folga) else float((S.boca - S.queixo) / S.W0 - .052); s.folga = folga   # folga maior = boca desenhada por cima da barba
    def malha(s, no, mat, nx=22, ny=20, folga=None):
        S = s.S; folga = s.folga if folga is None else folga; W0 = S.W0; X, Y = np.meshgrid(np.linspace(-CX, CX, nx) * W0, S.boca + np.linspace(CY, -BX, ny) * W0); x, y = X.ravel(), Y.ravel(); y = np.maximum(y, S.queixo + .004 * W0); Wd = S.W(S.t(y)); dentro = np.abs(x) < .95 * Wd; xc = np.clip(x, -.95 * Wd, .95 * Wd); z = S.z(xc, y); n = S.normal(xc, y); a, w, h = S.nz
        p = np.stack([xc, y, z], 1) + (n * folga if np.ndim(folga) == 0 else np.array([0, 0, 1.]) * np.interp(np.linspace(0, 1, ny).repeat(nx), [0, .35, 1], [folga[0], folga[0], folga[1]])[:, None]); uv = np.stack(np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny)), -1).reshape(-1, 2); i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel(); t = np.concatenate([np.stack([i, i + nx, i + 1], 1), np.stack([i + 1, i + nx, i + nx + 1], 1)]); t = t[dentro[t].all(1)]; j = np.zeros((len(p), 4), np.int32); j[:, 0] = no; wt = np.zeros((len(p), 4), np.float32); wt[:, 0] = 1
        return Malha(p, n, uv, j, wt, t, np.full(len(t), mat, np.int32), dict(QUEIXO=s.S.queixo_morfo(p)))
    def pinta(s, v):
        """v = vetor de FALA (pode ser mistura) -> imagem RGBA"""
        w, up, dn, c, r, tt, tb, tg, bico = v; q = dn + .6 * c
        if s.lim and q > s.lim * .88: dn = s.lim * (1 - .12 * math.exp(-(q - .88 * s.lim) / (.12 * s.lim))) - .6 * c   # a boca nunca encosta na linha do queixo
        W, H = N_W, N_H; sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); g = cairo.Context(sf); e = W / (2 * CX); g.translate(W / 2, CY / (CY + BX) * H); ey_ = H / (CY + BX); g.scale(e, -ey_); LG = .0155 * s.g; cor = lambda k, a=1.: g.set_source_rgba(k[0] / 255, k[1] / 255, k[2] / 255, a)
        x = np.linspace(-1, 1, 49); ab = up + dn; base = c * 2.2 * (np.abs(x) ** 2.2) - c * .6; ex = 1 - r / 2; su = np.clip(1 - x * x, 0, 1) ** ex; sl = np.clip(1 - np.abs(x) ** (2.25 + .7 * min(1, dn / .2)), 0, 1) ** ex; yu, yl = base + up * su, base - dn * sl; X_ = x * w
        def cam(xs, ys): g.move_to(xs[0], ys[0]); [g.line_to(a, b) for a, b in zip(xs[1:], ys[1:])]
        g.set_line_cap(cairo.LINE_CAP_ROUND); g.set_line_join(cairo.LINE_JOIN_ROUND)
        ap = float(ss(.010, .030, ab))   # 0 fechada, 1 aberta
        if ab > .008:
            g.push_group(); cam(np.r_[X_, X_[::-1]], np.r_[yu, yl[::-1]]); g.close_path(); g.clip(); cor(s.cd); g.paint()
            cor(s.cf); g.save(); g.translate(0, base[24] + up - ab * .46); g.scale(w * .80, ab * .42); g.arc(0, 0, 1, 0, 7); g.fill(); g.restore()   # garganta
            if tg > .02:  # lingua sobe do fundo
                a = .46 * tg * ab; g.save(); g.translate(0, base[24] - dn - .015 + a * .10); g.scale(w * (.66 + .10 * tg), a + .015); g.arc(0, 0, 1, 0, 7); cor(s.cg); g.fill(); g.restore()
                if ab > .10: g.set_line_width(.006); cor((186, 70, 84), .8); g.move_to(0, base[24] - dn + a * .92); g.line_to(0, base[24] - dn + a * .35); g.stroke()
            if tt > .02:  # dentes de cima: faixa que segue o labio
                h = min(.062, ab * (.30 + .28 * tt)) * min(1, tt * 1.6); k = np.abs(x) < .93; xx = X_[k]; top = yu[k] + .02; b = yu[k] - h * (1 - .30 * np.abs(x[k]) ** 3); cam(np.r_[xx, xx[::-1]], np.r_[top, b[::-1]]); g.close_path(); cor(s.ct); g.fill_preserve(); g.set_line_width(.0045); cor((120, 60, 66), .55); g.stroke()
            if tb > .02:
                h = min(.045, ab * .40) * tb; k = np.abs(x) < .90; xx = X_[k]; b = yl[k] - .02; top = yl[k] + h; cam(np.r_[xx, xx[::-1]], np.r_[b, top[::-1]]); g.close_path(); cor((240, 234, 226)); g.fill_preserve(); g.set_line_width(.0045); cor((120, 60, 66), .55); g.stroke()
            g.pop_group_to_source(); g.paint_with_alpha(ap)
        # contorno: risco de cima mais grosso, afinando nos cantos
        def traco(xs, ys, esp, a=1.):
            t = np.linspace(0, 1, len(xs)); q = esp * (.30 + .70 * np.sin(np.pi * t) ** .55); dx, dy = np.gradient(xs), np.gradient(ys); l = np.hypot(dx, dy) + 1e-9; nx, ny = -dy / l, dx / l; cam(np.r_[xs + nx * q / 2, (xs - nx * q / 2)[::-1]], np.r_[ys + ny * q / 2, (ys - ny * q / 2)[::-1]]); g.close_path(); cor(s.cl, a); g.fill_preserve(); g.set_line_width(.003); g.stroke()
        traco(X_, yu, LG * (1.10 + .15 * ap))
        if ab > .008: traco(X_, yl, LG * .72, ap)
        if ab < .03 and dn < .02 and bico < .5:  # sombrinha do labio de baixo com a boca fechada
            k = (1 - ap); xs = np.linspace(-.032, .032, 9); ys = np.full(9, base[24] - .062); traco(xs, ys, LG * .42, .40 * k)
        sf.flush(); a = np.frombuffer(sf.get_data(), np.uint8).reshape(H, W, 4).astype(np.float32); al = np.maximum(a[..., 3:4], 1); o = np.empty((H, W, 4), np.uint8); o[..., :3] = np.clip(a[..., 2::-1] * 255 / al, 0, 255); o[..., 3] = a[..., 3]
        v0 = a[..., 3] < 6; o[v0, :3] = s.cl; return o
