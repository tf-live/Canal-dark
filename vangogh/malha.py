"""Ferramentas de malha: grades, tubos, mechas, formas arredondadas (iso-superfície), costuras e pesos."""
import numpy as np, math
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter1d as gf

def suav(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def ss(a, b, x): return suav((np.asarray(x, float) - a) / (b - a))
def un(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def curva(xs, ys, suave=True):
    """função que passa pelos pontos (sem ondular)"""
    f = PchipInterpolator(xs, ys, axis=0, extrapolate=False); a, b = xs[0], xs[-1]; return lambda x: f(np.clip(x, a, b))
def spline(pts, n):
    """n pontos igualmente espaçados numa curva macia que passa pelos pontos dados"""
    pts = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(pts, axis=0), axis=1), 1e-9) ** .5)]
    f = CubicSpline(d, pts, bc_type='natural') if len(pts) > 2 else (lambda t: pts[0] + (pts[1] - pts[0]) * (np.asarray(t)[:, None] / d[-1])); q = f(np.linspace(0, d[-1], n * 6)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, q[:, k]) for k in range(q.shape[1])], 1)
def fecha(pts, n):
    """curva fechada macia com n pontos igualmente espaçados"""
    pts = np.asarray(pts, float); q = np.concatenate([pts, pts[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1) ** .5)]; f = CubicSpline(d, q, bc_type='periodic'); q = f(np.linspace(0, d[-1], n * 6)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, s[-1], n + 1)[:-1]; return np.stack([np.interp(t, s, q[:, k]) for k in range(q.shape[1])], 1)

class Malha:
    """p posições, tri triângulos, uv, cor (r, g, b em sRGB 0..1, multiplica o material), mat = nome do material, j/w = ossos e pesos"""
    def __init__(s, p, tri, uv=None, cor=None, mat='pele', n=None, j=None, w=None):
        s.p = np.asarray(p, float); s.tri = np.asarray(tri, np.int32).reshape(-1, 3); N = len(s.p); s.uv = np.zeros((N, 2)) if uv is None else np.asarray(uv, float); s.cor = np.ones((N, 3)) if cor is None else np.broadcast_to(np.asarray(cor, float), (N, 3)).copy(); s.mat = mat; s.n = n if n is not None else normais(s.p, s.tri); s.j = j; s.w = w; s.ao = None; s.extra = {}
    def copia(s): m = Malha(s.p.copy(), s.tri.copy(), s.uv.copy(), s.cor.copy(), s.mat, s.n.copy(), None if s.j is None else s.j.copy(), None if s.w is None else s.w.copy()); m.ao = None if s.ao is None else s.ao.copy(); m.extra = dict(s.extra); return m
    def espelha(s):
        m = s.copia(); m.p[:, 0] *= -1; m.n[:, 0] *= -1; m.tri = m.tri[:, ::-1].copy(); return m
    def move(s, t=(0, 0, 0), R=None, e=1.):
        s.p = s.p * e
        if R is not None: s.p = s.p @ np.asarray(R).T; s.n = s.n @ np.asarray(R).T
        s.p = s.p + np.asarray(t, float); return s
    def renormaliza(s): s.n = normais(s.p, s.tri); return s
    def vira(s): s.tri = s.tri[:, ::-1].copy(); s.n = -s.n; return s
    def pinta(s, cor, peso=None):
        cor = np.asarray(cor, float);
        if peso is None: s.cor[:] = cor
        else: k = np.asarray(peso)[:, None]; s.cor = s.cor * (1 - k) + cor * k
        return s
    def fora(s, centro=None):
        """garante que as faces olham para fora"""
        c = s.p.mean(0) if centro is None else np.asarray(centro); return s.vira() if ((s.p - c) * s.n).sum() < 0 else s
    def corta(s, fica):
        """fica só com os triângulos marcados"""
        t = s.tri[fica]; u, inv = np.unique(t, return_inverse=True); m = Malha(s.p[u], inv.reshape(-1, 3), s.uv[u], s.cor[u], s.mat, s.n[u], None if s.j is None else s.j[u], None if s.w is None else s.w[u]); m.extra = {k: (v[u] if isinstance(v, np.ndarray) and len(v) == len(s.p) else v) for k, v in s.extra.items()}; return m

def cor(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
def une(ms, mat=None):
    ms = [m for m in ms if m is not None and len(m.p)]; o = np.cumsum([0] + [len(m.p) for m in ms]); r = Malha(np.concatenate([m.p for m in ms]), np.concatenate([m.tri + o[i] for i, m in enumerate(ms)]), np.concatenate([m.uv for m in ms]), np.concatenate([m.cor for m in ms]), mat or ms[0].mat, np.concatenate([m.n for m in ms]))
    if all(m.j is not None for m in ms): r.j = np.concatenate([m.j for m in ms]); r.w = np.concatenate([m.w for m in ms])
    return r
def normais(p, tri, solda=True):
    """normal suave; vértices no mesmo lugar dividem a normal (a emenda some)"""
    p = np.asarray(p, float)
    if solda: k = np.round(p * 2e5).astype(np.int64); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel()
    else: inv = np.arange(len(p))
    t = inv[tri]; a, b, c = p[tri[:, 0]], p[tri[:, 1]], p[tri[:, 2]]; f = np.cross(b - a, c - a); m = inv.max() + 1 if len(inv) else 0; n = np.zeros((m, 3))
    for i in range(3):
        for d in range(3): n[:, d] += np.bincount(t[:, i], f[:, d], m)
    return un(n)[inv]

def grade(P, fecha_u=False, uv=None, mat='pele', cor=None, vira=False):
    """P (linhas, colunas, 3) -> malha. fecha_u = a última coluna emenda na primeira"""
    P = np.asarray(P, float); nv, nu = P.shape[:2]
    if fecha_u: P = np.concatenate([P, P[:, :1]], 1); nu += 1
    if uv is None: U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); uv = np.stack([U, V], -1)
    elif fecha_u and uv.shape[1] == nu - 1: uv = np.concatenate([uv, uv[:, :1]], 1)
    i = np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)[None]; a, b, c, d = i, i + 1, i + nu, i + nu + 1; t = np.concatenate([np.stack([a, c, b], -1).reshape(-1, 3), np.stack([b, c, d], -1).reshape(-1, 3)])
    if vira: t = t[:, ::-1]
    return Malha(P.reshape(-1, 3), t, uv.reshape(-1, 2), cor, mat)

def quadros(cam, cima=None):
    """tangente, normal e binormal ao longo do caminho. cima = para onde a normal deve apontar (vetor, lista por ponto ou None = transporte)"""
    cam = np.asarray(cam, float); t = un(np.gradient(cam, axis=0)); n = np.zeros_like(cam)
    if cima is not None: c = np.broadcast_to(np.asarray(cima, float), cam.shape); n = un(c - t * (c * t).sum(1, keepdims=True))
    else:
        r = np.array([0, 1., 0]) if abs(t[0, 1]) < .9 else np.array([1., 0, 0]); n[0] = un(r - t[0] * (r @ t[0]))
        for i in range(1, len(cam)): v = n[i - 1] - t[i] * (n[i - 1] @ t[i]); n[i] = un(v)
    return t, n, np.cross(t, n)
def elipse(n, a=1., b=1., p=2.): t = np.linspace(0, 2 * np.pi, n, endpoint=False); c, s = np.cos(t), np.sin(t); return np.stack([np.sign(c) * np.abs(c) ** (2 / p) * a, np.sign(s) * np.abs(s) ** (2 / p) * b], 1)
def varre(cam, sec, cima=None, larg=1., alt=1., torce=None, tampas=True, mat='pele', cor=None, fechado=False, uvv=None):
    """arrasta um contorno (m, 2) pelo caminho (k, 3). larg/alt = escala por ponto; o contorno pode mudar: sec (k, m, 2)"""
    cam = np.asarray(cam, float); k = len(cam)
    if fechado:
        e = np.concatenate([cam[-2:], cam, cam[:2]]); c2 = None if cima is None else (cima if np.ndim(cima) == 1 else np.concatenate([cima[-2:], cima, cima[:2]])); t, n, b = (x[2:-2] for x in quadros(e, c2))
    else: t, n, b = quadros(cam, cima)
    if torce is not None: a = np.broadcast_to(np.asarray(torce, float), (k,))[:, None]; n, b = n * np.cos(a) + b * np.sin(a), b * np.cos(a) - n * np.sin(a)
    sec = np.broadcast_to(sec, (k,) + np.shape(sec)[-2:]); lx = np.broadcast_to(np.asarray(larg, float), (k,))[:, None]; ly = np.broadcast_to(np.asarray(alt, float), (k,))[:, None]
    P = cam[:, None] + b[:, None] * (sec[..., 0] * lx)[..., None] + n[:, None] * (sec[..., 1] * ly)[..., None]
    cx_ = cam if not fechado else np.concatenate([cam, cam[:1]])
    if fechado: P = np.concatenate([P, P[:1]])
    m = grade(P, True, mat=mat, cor=cor, vira=False)
    d_ = m.p - np.repeat(cx_, sec.shape[1] + 1, 0); m = m.vira() if (d_ * m.n).sum() < 0 else m  # faces sempre para fora do tubo
    if uvv is not None: m.uv[:, 1] = np.repeat(np.r_[uvv, uvv[-1:]] if fechado else uvv, sec.shape[1] + 1)
    if tampas and not fechado:
        q = [m]
        for i, inv in ((0, False), (k - 1, True)):
            c = P[i].mean(0); M_ = sec.shape[1]; a = np.arange(M_); T = np.stack([np.full(M_, M_), a, (a + 1) % M_], 1); x = Malha(np.concatenate([P[i], [c]]), T, None, cor, mat); q.append(x.vira() if (x.n[-1] @ t[i]) * (1 if inv else -1) < 0 else x)
        m = une(q)
    return m
def tubo(cam, r, lados=10, **k): return varre(cam, elipse(lados), larg=r, alt=r, **k)

_nm = [0]
def mecha(pts, larg, alt, fora, n=26, lados=16, ponta=.0, raiz=.55, sulcos=3, fundo=.16, perfil=None, mat='cabelo', cor0=None, cor1=None, giro=None, barriga=.45, semente=None, cor_borda=None, liso=0.):
    """mecha de cabelo esculpida: fita grossa e arredondada que afina na ponta, com sulcos no comprimento.
    pts = pontos do caminho; larg/alt = meia largura e meia espessura; fora = direção (ou função) que aponta para fora da cabeça; liso = trecho da raiz sem sulco (0 a 1)"""
    cam = spline(pts, n); t = np.linspace(0, 1, n); f = fora(cam) if callable(fora) else fora; _nm[0] += 1; idm = _nm[0] if semente is None else semente; R = np.random.RandomState(idm)
    pf = (raiz + (1 - raiz) * ss(0, barriga, t)) * np.maximum(1 - np.clip((t - barriga) / (1 - barriga), 0, 1) ** 2.2, 0) ** .75 if perfil is None else np.interp(t, *perfil); pf = np.maximum(pf, ponta + .02)
    a = np.linspace(0, 2 * np.pi, lados, endpoint=False); fase = R.uniform(0, 6.28); up = np.clip(np.sin(a), 0, 1); on = 1 - fundo * (.5 - .5 * np.cos(sulcos * (np.cos(a) * 1.55 + R.uniform(-.2, .2)) * np.pi + fase)) * up ** .5
    sx = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .9; sy = np.where(np.sin(a) > 0, np.abs(np.sin(a)) ** .8, -np.abs(np.sin(a)) ** .9 * .55); on = on if liso <= 0 else 1 - (1 - on)[None] * ss(.35 * liso, liso, t)[:, None]; sec = np.stack(np.broadcast_arrays(sx * (.92 + .08 * on), sy * on), -1)
    m = varre(cam, sec, f, larg=larg * pf, alt=alt * pf ** .8, torce=giro, tampas=False, mat=mat); nl = lados + 1
    # fecha as pontas
    P = m.p.reshape(n, nl, 3); q = []
    for i, inv in ((0, False), (n - 1, True)): c = P[i, :-1].mean(0); T = np.stack([np.full(lados, lados), np.arange(lados), (np.arange(lados) + 1) % lados], 1); q.append((np.concatenate([P[i, :-1], [c]]), T[:, ::-1] if inv else T, i))
    U = 4 * idm + np.linspace(0, 1, nl) * 2.0; V = t * 3 + R.uniform(0, 3); m.uv = np.stack(np.broadcast_arrays(U[None], V[:, None]), -1).reshape(-1, 2); c0 = np.ones(3) if cor0 is None else np.asarray(cor0); c1 = c0 if cor1 is None else np.asarray(cor1); k = ss(.15, 1., t)[:, None]; C = np.repeat((c0 * (1 - k) + c1 * k)[:, None], nl, 1)
    if cor_borda is not None: e = np.r_[np.abs(np.cos(a)), 1.][None, :, None] ** 3 * .8 * ss(.05, .4, t)[:, None, None]; C = C * (1 - e) + np.asarray(cor_borda) * e
    C = C * R.uniform(.90, 1.08); m.cor = C.reshape(-1, 3); m = m.fora() if False else m; ms = [m]
    for p_, T, i in q: x = Malha(p_, T, np.repeat([[U[0] + 1, V[i]]], len(p_), 0), C[i, 0], mat); ms.append(x)
    m = une(ms); m.renormaliza(); c = cam[n // 2]; g = m.p.reshape(-1, 3)[:n * nl].reshape(n, nl, 3)
    # sentido das faces: confere no meio da mecha
    nn = m.n[:n * nl].reshape(n, nl, 3)[n // 2]; pp = g[n // 2]
    if ((pp - pp[:-1].mean(0)) * nn).sum() < 0: m.vira()
    m.extra = dict(cam=cam); return m

def folha(caminhos, centro, esp=.016, sulco=.28, solta=(.50, .82), ponta=.16, larg_ponta=.40, nu=10, nv=48, q=2.3, raiz=.55, mat='cabelo', cor0=None, cor1=None, semente=None, varia=.08, fios=3, fio_f=.10, borda=.010, desce=0., telha=0., propria=0., fina=0., suave=True, degrau=.50, meia=None, chao=None, solto=None):
    """cabelo penteado em bloco, como massinha: uma folha grossa que passa por todos os caminhos (cada um é a crista de uma mecha), com sulco entre uma crista e a vizinha.
    Da raiz até solta[0] as mechas são coladas (o sulco tem sulco * esp de fundo); de solta[0] a solta[1] o sulco vai atravessando; daí em diante cada crista é uma ponta solta, que acaba redonda.
    esp = espessura; ponta = trecho final que arredonda; larg_ponta = meia largura da ponta solta, em espaços entre cristas (.5 = encosta na vizinha). Os caminhos vêm em ordem, lado a lado.
    borda = largura da beira depois da primeira e da última crista (um número, ou um para cada lado); desce = quanto essa beira afunda para encostar no couro (idem).
    telha (0 a 1) = mechas em degrau, como telha: cada uma sobe até a beira de baixo e cai de uma vez em cima da seguinte. É o que dá cara de mecha grossa esculpida.
    propria (0 a 1) = depois de solta, cada mecha segue o próprio caminho, com a largura que tinha onde soltou, e acaba em língua de ponta redonda (sem isso a ponta sai esticada entre as vizinhas, cortada de viés); fina = quanto a ponta solta afina.
    suave=False: entre uma crista e a vizinha a folha não ondula (para cristas com distâncias muito diferentes). degrau = altura do degrau da telha, em partes da espessura; meia = meia largura máxima da língua solta, em metros (um número ou um por crista).
    chao(pontos) = altura de cada ponto acima do couro com capa: com ele a beira desce até encostar (folha alta de beira curta deixava ver por baixo). solto = (começo, fim) por crista, no lugar de solta"""
    A = np.array([spline(np.asarray(c, float), nv) for c in caminhos]); N = len(A); _nm[0] += 1; idm = _nm[0] if semente is None else semente; R = np.random.RandomState(idm); proprias = propria > 0; u = (np.arange(N)[:, None] + np.linspace(-.5, .5, nu + 1)[None]).ravel() if proprias else np.linspace(-.5, N - .5, N * nu + 1); f = CubicSpline(np.arange(N), A, axis=0, bc_type='natural') if suave else PchipInterpolator(np.arange(N), A, axis=0); C = f(np.clip(u, 0, N - 1)); v = np.linspace(0, 1, nv)
    bd = np.broadcast_to(np.asarray(borda, float), (2,)); ds = np.broadcast_to(np.asarray(desce, float), (2,))
    for j, (k, sg) in enumerate(((0, -1.), (N - 1, 1.))):  # a beira tem largura fixa (borda), não meia distância até a vizinha, e afunda em curva até o couro
        fo = (u < 0) if k == 0 else (u > N - 1); ac = un(f(k, 1)); nk = un(np.cross(ac, np.gradient(A[k], axis=0))); nk = -nk if (nk * (A[k] - np.asarray(centro))).sum() < 0 else nk; x = (np.abs(u[fo] - k) / .5)[:, None, None] * ss(0., .10, v)[None, :, None]  # na raiz não tem beira: ela sairia pela testa
        if chao is None: C[fo] = A[k][None] + sg * ac[None] * (x * bd[j]) - nk[None] * (x ** 2 * ds[j])
        else: cai = np.maximum(ds[j], gf(chao(A[k] + sg * ac * bd[j]), 2)); C[fo] = A[k][None] + sg * ac[None] * (x * bd[j]) - un(A[k] - np.asarray(centro))[None] * (x ** 2 * cai[None, :, None])
    n = un(np.cross(np.gradient(C, axis=0), np.gradient(C, axis=1))); n = -n if (n * (C - np.asarray(centro))).sum() < 0 else n; i = np.repeat(np.arange(N), nu + 1) if proprias else np.clip(np.round(u), 0, N - 1).astype(int); du = np.abs(u - i)[:, None] if proprias else np.abs(u - np.round(u))[:, None]; dentro = ((u >= 0) & (u <= N - 1))[:, None]
    s = ss(solta[0], solta[1], v[None] + R.uniform(-varia, varia, N)[i][:, None]) if solto is None else ss(0, 1, (v[None] - np.asarray(solto, float)[i][:, :1]) / np.maximum(np.asarray(solto, float)[i][:, 1:] - np.asarray(solto, float)[i][:, :1], 1e-3)); fim = (1 - R.uniform(0, varia, N))[i][:, None]; e = np.clip((v[None] / fim - (1 - ponta)) / ponta, 0, 1); cap = np.sqrt(np.maximum(1 - e ** 2, 0)); capw = .30 + .70 * cap
    if propria > 0:  # ponta solta: a língua anda pelo caminho da própria crista, de largura constante, e fecha em meia-lua
        col = np.arange(N) * (nu + 1) + nu // 2; nc = n[col]; ek = un(np.cross(un(np.gradient(A, axis=1)), nc)); ek = ek * np.sign((ek * f(np.arange(N), 1)).sum(-1).mean(1))[:, None, None]; j0 = int(round((solta[0] if solto is None else float(np.mean(np.asarray(solto)[:, 0]))) * (nv - 1))); dd = np.linalg.norm(A[1:, j0] - A[:-1, j0], axis=1) if N > 1 else np.array([esp * 2]); hw = np.array([.5 * np.mean(dd[max(k - 1, 0):min(k, len(dd) - 1) + 1]) for k in range(N)]); hw = np.minimum(hw, np.median(hw) * 1.35); hw = hw if meia is None else np.minimum(hw, np.broadcast_to(np.asarray(meia, float), (N,)))
        av = np.clip(hw * 1.15 / np.linalg.norm(np.diff(A, axis=1), axis=2).sum(1), .012, .30)[i][:, None]; capw = np.sqrt(np.maximum(1 - np.clip((v[None] / fim - (1 - av)) / av, 0, 1) ** 2, 0)); b = (ss(.45, 1., s) * propria)[..., None]; C = C * (1 - b) + (A[i][:, :, :] + ek[i] * ((u - i) * 2 * hw[i])[:, None, None] * ((.5 + (larg_ponta - .5) * s) * capw * 2)[..., None]) * b; n = un(n * (1 - b) + nc[i] * b)
    g0 = (1 - sulco) * (1 - s) * dentro; wl = (.5 + (larg_ponta - .5) * s) * capw; wl = wl if propria <= 0 else wl + (.5 - wl) * s * propria; w = np.where(dentro, wl, .49 if propria <= 0 else .49 * (1 - s) + wl * s)  # com língua própria quem estreita é a malha; o perfil ocupa a faixa inteira
    H = np.maximum(1 - np.minimum(du / np.maximum(w, 1e-4), 1) ** q, 0) ** (1 / q); th = esp * (raiz + (1 - raiz) * ss(0, .16, v))[None] * cap * R.uniform(1 - varia, 1 + varia, N)[i][:, None] * (1 - fina * s); T = th * (g0 + (1 - g0) * H)
    if telha > 0: fr = ((u - i + .5) if proprias else (u - np.floor(u + .5) + .5))[:, None]; Ht = np.where(fr < .88, 1 - degrau + degrau * np.sin(np.minimum(fr / .80, 1) * np.pi / 2) ** 1.2, 1 - degrau * (fr - .88) / .12); tl = telha * (ss(.015, .07, v)[None] if propria > 0 else 1.); T = np.where(dentro, T + (th * Ht * (1 - s) + T * s - T) * tl, T); H = np.where(dentro, H + (Ht * (1 - s) + H * s - H) * tl, H)
    if propria > 0: T = T * (1 - ss(.15, .45, s) * (1 - np.maximum(1 - np.minimum(2 * du, 1) ** q, 0) ** (1 / q)))  # antes de a mecha soltar da vizinha a beira dela fecha (espessura zero): senão ficava aberta de lado, mostrando o oco e os fios em pente
    if propria > 0: fk = (fios + R.choice([-1., 0., 0., 1.], N))[i]; T = T * (1 - fio_f * (.5 - .5 * np.cos(2 * np.pi * fk * u + R.uniform(0, 6.28, N)[i]))[:, None] * R.uniform(.55, 1.15, N)[i][:, None] * (.62 + .38 * np.cos(2 * np.pi * (v[None] * 1.4 + R.rand(N)[i][:, None]))) * ss(.0, .25, H) * ss(.015, .07, v)[None] * (1 - .55 * s) * np.sqrt(cap))  # fios de larguras diferentes, que somem e voltam pelo comprimento, e nenhum na raiz (a linha da testa saía serrilhada)
    else: T = T * (1 - fio_f * (.5 - .5 * np.cos(2 * np.pi * fios * u + R.uniform(0, 6.28, N)[i]))[:, None] * ss(.0, .25, H))
    T[T < esp * .02] = 0. if not proprias else T[T < esp * .02]; T = np.maximum(T, 0); vivo = th > esp * .004; nb = un(n * ss(0., .18, v)[None, :, None] + un(C - np.asarray(centro)) * (1 - ss(0., .18, v))[None, :, None]) if proprias else n; top = C - nb * (th - T)[..., None]; bot = C - nb * th[..., None]  # na raiz a espessura vai para dentro da cabeça (a mecha sai do couro inclinada, e por baixo ela aparecia mais adiante, como um fio solto por cima)
    nt = len(u); ix = np.arange(nt * nv).reshape(nt, nv); a, b, c, d = ix[:-1, :-1], ix[1:, :-1], ix[:-1, 1:], ix[1:, 1:]; tri = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([b, d, c], -1).reshape(-1, 3)]); tri = tri[((vivo if proprias else T > 0).ravel()[tri]).sum(1) >= 2]; tri = tri[(i[tri // nv].min(1) == i[tri // nv].max(1)) | (s.ravel()[tri].max(1) < .45)] if proprias else tri; P = top.reshape(-1, 3); fc = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
    if (fc * n.reshape(-1, 3)[tri[:, 0]]).sum() < 0: tri = tri[:, ::-1]  # (com mechas de colunas próprias, entre uma e a vizinha só tem malha, o degrau, enquanto estão coladas)
    c0 = np.ones(3) if cor0 is None else np.asarray(cor0); c1 = c0 if cor1 is None else np.asarray(cor1); k = ss(.15, 1., v)[None, :, None]; cor_ = (c0 * (1 - k) + c1 * k) * R.uniform(.93, 1.07, N)[i][:, None, None] * (.80 + .20 * H)[..., None]; uv = np.stack(np.broadcast_arrays((4 * idm + (u + .5) / N * 3.9)[:, None], v[None] * 3), -1).reshape(-1, 2)
    trb = tri[(s.ravel()[tri].max(1) > .08) & (T.ravel()[tri].min(1) > esp * .06)] if proprias else tri  # o lado de baixo só existe onde a mecha solta (no trecho colado ninguém vê, e numa dobra apertada ele saía pelo outro lado, como um fio solto) e onde ela tem espessura (na beira fina, cima e baixo ficavam no mesmo lugar e a figura saía em leque riscado)
    m = une([Malha(P, tri, uv, cor_.reshape(-1, 3), mat), Malha(bot.reshape(-1, 3), trb[:, ::-1], uv, cor_.reshape(-1, 3) * (.82 if proprias else .6), mat)]); m.extra = dict(cam=A[N // 2], colada=C[(s < .35) & (T > 0)]); return m  # cima e baixo separados: onde a folha afina, a normal de um lado não anula a do outro (saía preto). colada = pontos da parte presa, para a capa acompanhar por baixo
def iso(f, lo, hi, passo, mat='pele', cor=None, alisa=0):
    """superfície onde f(x, y, z) = 0 (negativo = dentro)"""
    from skimage.measure import marching_cubes
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); n = np.ceil((hi - lo) / passo).astype(int) + 1; X = [lo[i] + np.arange(n[i]) * passo for i in range(3)]; g = np.stack(np.meshgrid(*X, indexing='ij'), -1); v = f(g.reshape(-1, 3)).reshape(n); p, t, nn, _ = marching_cubes(v.astype(np.float32), 0., spacing=(passo,) * 3); p = p + lo; m = Malha(p, t[:, ::-1], None, cor, mat)
    if alisa: suaviza(m, alisa)
    e = passo * .5; q = m.p; gr = np.stack([f(q + np.eye(3)[k] * e) - f(q - np.eye(3)[k] * e) for k in range(3)], 1); m.n = un(gr); a = m.p[m.tri]; fc = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
    if (fc * m.n[m.tri[:, 0]]).sum() < 0: m.tri = m.tri[:, ::-1].copy()
    return m
# distâncias com sinal
def d_elip(p, c, r, R=None): q = p - np.asarray(c); q = q if R is None else q @ np.asarray(R); r = np.asarray(r, float); k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def d_caps(p, a, b, ra, rb=None):
    a, b = np.asarray(a, float), np.asarray(b, float); rb = ra if rb is None else rb; ab = b - a; h = np.clip(((p - a) @ ab) / max(ab @ ab, 1e-12), 0, 1); return np.linalg.norm(p - a - h[:, None] * ab, axis=1) - (ra + (rb - ra) * h)
def d_caixa(p, c, r, arred=.004, R=None): q = p - np.asarray(c); q = q if R is None else q @ np.asarray(R); d = np.abs(q) - (np.asarray(r) - arred); return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0) - arred
def funde(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def tira(a, b, k): h = np.clip(.5 - .5 * (a + b) / k, 0, 1); return a * (1 - h) - b * h + k * h * (1 - h)

def suaviza(m, vezes=6, lam=.55, mu=-.57, marca=None):
    """tira amassado sem encolher (Taubin)"""
    k = np.round(m.p * 2e5).astype(np.int64); _, ini, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); n = len(ini); Pp = m.p[ini]; t = inv[m.tri]; e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0); e = e[e[:, 0] != e[:, 1]]; g = np.maximum(np.bincount(e.ravel(), minlength=n), 1)[:, None]; w = 1. if marca is None else np.asarray(marca)[ini][:, None]
    for i in range(vezes * 2):
        s = np.stack([np.bincount(e[:, 0], Pp[e[:, 1], d], n) + np.bincount(e[:, 1], Pp[e[:, 0], d], n) for d in range(3)], 1); Pp = Pp + (s / g - Pp) * (lam if i % 2 == 0 else mu) * w
    m.p = Pp[inv]; m.renormaliza(); return m

def esfera(c, r, n=24, mat='pele', cor=None, R=None):
    a = np.linspace(0, np.pi, n // 2 + 1); b = np.linspace(0, 2 * np.pi, n, endpoint=False); P_ = np.stack([np.sin(a)[:, None] * np.cos(b), np.cos(a)[:, None] * np.ones(n), np.sin(a)[:, None] * np.sin(b)], -1) * np.asarray(r, float); P_ = P_ if R is None else P_ @ np.asarray(R).T; return grade(P_ + np.asarray(c, float), True, mat=mat, cor=cor).fora()
def toro(c, R1, r, eixo=(0, 0, 1), n=40, m=12, mat='metal', cor=None, achata=1.):
    e = un(eixo); a = un(np.cross(e, [0, 1, 0]) if abs(e[1]) < .9 else np.cross(e, [1, 0, 0])); b = np.cross(e, a); t = np.linspace(0, 2 * np.pi, n, endpoint=False); cam = np.asarray(c, float) + R1 * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * b); mm = varre(cam, elipse(m, 1, achata), np.broadcast_to(e, cam.shape), larg=r, alt=r, fechado=True, mat=mat, cor=cor); q = mm.p - np.asarray(c, float); return mm
_CX = None
def caixinhas(C_, X, Y, Z_, tam, mat='metal', cor=None, chanfro=.25):
    """muitas caixinhas iguais (dente de zíper): centros e eixos por caixa, tam = meia medida"""
    global _CX
    if _CX is None:
        f = [];
        for ax in range(3):
            for sg in (1, -1):
                u, v = (ax + 1) % 3, (ax + 2) % 3; q = []
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): w = np.zeros(3); w[ax] = sg; w[u] = a; w[v] = b; q.append(w)
                f.append((np.array(q)[::sg], ax, sg))
        V, T, N = [], [], []
        for q, ax, sg in f: o = len(V) * 4; V.append(q); T += [[o, o + 1, o + 2], [o, o + 2, o + 3]]; nn = np.repeat([[0., 0, 0]], 4, 0); nn[:, ax] = sg; N.append(un(nn + q * .35))
        _CX = np.concatenate(V), np.array(T), np.concatenate(N)
    V, T, N = _CX; C_ = np.asarray(C_, float); k = len(C_); B = np.stack([np.broadcast_to(X, (k, 3)), np.broadcast_to(Y, (k, 3)), np.broadcast_to(Z_, (k, 3))], 1); p = C_[:, None] + np.einsum('vi,kij->kvj', V * np.asarray(tam), B); n = np.einsum('vi,kij->kvj', N, B); tri = (T[None] + np.arange(k)[:, None, None] * 24).reshape(-1, 3); m = Malha(p.reshape(-1, 3), tri, None, cor, mat, un(n.reshape(-1, 3))); a = m.p[tri]; f = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); r = (f * m.n[tri[:, 0]]).sum(1) < 0; m.tri[r] = m.tri[r][:, ::-1]; return m
def pontos_costura(cam, normal, passo=.0065, comp=.0038, r=.00075, mat='linha', cor=None):
    """linha de costura: tracinhos arredondados ao longo do caminho"""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cam, axis=0), axis=1))]; k = np.arange(passo * .5, s[-1], passo); at = lambda x, a: np.stack([np.interp(x, s, a[:, i]) for i in range(3)], 1); nm = np.broadcast_to(normal, np.shape(cam)); c = at(k, np.asarray(cam)); t = un(at(k + 1e-3, np.asarray(cam)) - at(k - 1e-3, np.asarray(cam))); n = un(at(k, nm)); return caixinhas(c + n * r * .6, t, un(np.cross(n, t)), n, (comp / 2, r, r), mat, cor)

def ruido3(p, f, semente=0):
    """ruído macio 3D, -1..1"""
    p = np.asarray(p, float) * f + semente * 17.31; i = np.floor(p).astype(np.int64); u = p - i; u = u * u * u * (u * (u * 6 - 15) + 10); r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = (i[..., 0] + dx) * 374761393 + (i[..., 1] + dy) * 668265263 + (i[..., 2] + dz) * 1440662683; h = (h ^ (h >> 13)) * 1274126177; h = ((h ^ (h >> 16)) & 0xffffff) / 0xffffff
                r = r + h * np.where(dx, u[..., 0], 1 - u[..., 0]) * np.where(dy, u[..., 1], 1 - u[..., 1]) * np.where(dz, u[..., 2], 1 - u[..., 2])
    return r * 2 - 1
