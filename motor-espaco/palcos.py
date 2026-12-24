"""Junta as pecas: foguete, nave, torre, base, mar, nuvens, fogo e fumaca."""
import math, os, numpy as np, cv2
import espaco as E, modelos as Mo
from espaco import T, R, S, mix, suave
_c = {}
def m(nome, *a):
    if (nome,) + a not in _c: _c[(nome,) + a] = E.malha(getattr(Mo, nome)(*a))
    return _c[(nome,) + a]
VH = Mo.motores_sh()
VS = np.array([(.98 * math.cos(math.radians(a)), .98 * math.sin(math.radians(a))) for a in (90, 210, 330)]); VV = np.array([(2.95 * math.cos(math.radians(a)), 2.95 * math.sin(math.radians(a))) for a in (30, 150, 270)])

def super_heavy(t, M=np.eye(4), motores=None, gelo=0., fuligem=0., calor=0., aletas=1, gira=0.):
    """motores: brilho 0..1 de cada um dos 33"""
    par = {0: gelo, 1: fuligem, 2: 2., 3: 26.}; G = M @ R('y', gira); t.poe(m('booster'), G, par); g = np.zeros(33) if motores is None else np.broadcast_to(np.asarray(motores, float), 33)
    for (x, z), b in zip(VH, g): t.poe(m('sino'), G @ T(x, 0, z), {6: b, 7: max(calor, b * .25)})
    if aletas: # tres grades: -z, +z e +x (longe da torre)
        for a in (90, -90, 0): t.poe(m('grade_aleta'), G @ R('y', a) @ T(4.45, 63.6, 0), {})
def nave(t, M=np.eye(4), sl=(0, 0, 0), vac=(0, 0, 0), abas=(0, 0, 0, 0), calor=0., fuligem=0., gelo=0., porta=0, soltas=1, letreiro=-1):
    """abas em graus: 0 = aberta, 90 = recolhida para as costas (tras esq, tras dir, frente esq, frente dir)"""
    par = {0: gelo, 1: fuligem, 2: .5, 3: 6., 4: calor, 5: soltas, 6: letreiro + 1}; t.poe(m('nave'), M, par)
    for (x, z), b in zip(VS, sl): t.poe(m('sino'), M @ T(x, .9, z), {6: b, 7: b * .2})
    for (x, z), b in zip(VV, vac): t.poe(m('sino_vac'), M @ T(x, .25, z), {6: b * .8, 7: b * .2})
    for k, sg in enumerate((-1, 1)): t.poe(m('aba_tras'), M @ T(-.25, 0, sg * 4.85) @ R('y', -sg * abas[k]) @ R('y', -90 * sg) @ (np.eye(4) if sg > 0 else S((1, 1, 1))) @ (T() if sg > 0 else R('y', 0)), {4: calor * .9, 1: fuligem * .5, 3: 6}) if sg > 0 else t.poe(m('aba_tras_e'), M @ T(-.25, 0, sg * 4.85) @ R('y', -sg * abas[k]) @ R('y', 90), {4: calor * .9, 1: fuligem * .5, 3: 6})
    for k, sg in enumerate((-1, 1)):
        y0 = 40.0; incl = -14.; B = M @ R('y', -sg * 116) @ T(4.32, y0, 0) @ R('z', 13.5); a = abas[2 + k]
        t.poe(m('aba_frente' if sg > 0 else 'aba_frente_e'), B @ R('y', sg * (a + 0)) , {4: calor * .8, 3: 6})
    if porta: t.poe(m('porta'), M, {})
def torre(t, y=100., abre=(24., 24.), dy=0., braco_nave=80.):
    t.poe(m('torre')); t.poe(m('carro'), T(0, y - .55 - 1.2, 0))
    for sg, a in ((1, abre[0]), (-1, abre[1])): t.poe(m('braco') if sg > 0 else m('braco_e'), T(Mo.XP, y - 1.1, sg * 5.35) @ R('y', -sg * a))
    if braco_nave is not None: t.poe(m('braco_nave'), T(Mo.XT + Mo.WT, 17.2 + 72.3 + 9.5, 3.8) @ R('y', -braco_nave))
def base(t, tanques=1): t.poe(m('mesa')); (t.poe(m('tanques')) if tanques else None)
# espelhos das pecas de um lado so
def _esp(nome):
    def fz(): p, n, a, tr, mt = getattr(Mo, nome)(); k = np.array([1, 1, -1.]); return p * k, n * k, a, tr[:, ::-1].copy(), mt
    return fz
Mo.braco_e = _esp('braco'); Mo.aba_tras_e = _esp('aba_tras'); Mo.aba_frente_e = _esp('aba_frente'); Mo.sino_vac = lambda: Mo.sino(1.12, 3.0, .15)

# ------------------------------------------------------------------ chao pintado (base, mangue, praia, mar): y=0, +x = mar (leste), +z = sul
def _fbm(n, sem, o=6, b=4):
    r = np.random.default_rng(sem); s = np.zeros((n, n), np.float32); a = 1.; tt = 0
    for k in range(o):
        g = b << k
        if g > n: break
        q = r.random((g + 3, g + 3), dtype=np.float32); s += a * cv2.resize(q, (n, n), interpolation=cv2.INTER_CUBIC); tt += a; a *= .55
    s /= tt; return (s - s.min()) / (s.max() - s.min())
def pinta_chao(meia, n, longe=False, sem=5):
    """devolve RGBA uint8 sRGB; alfa 0 = agua"""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); X = (x + .5) / n * 2 * meia - meia; Zz = (y + .5) / n * 2 * meia - meia; f1, f2, f3 = _fbm(n, sem), _fbm(n, sem + 1, 7, 9), _fbm(n, sem + 2, 7, 24); r = np.random.default_rng(sem)
    capim = np.stack([mix(112, 138, f2), mix(110, 128, f2), mix(80, 92, f1)], -1); lama = np.stack([mix(156, 180, f2), mix(144, 164, f2), mix(122, 138, f3)], -1); areia = np.stack([mix(202, 222, f2), mix(186, 204, f2), mix(152, 170, f2)], -1); verde = np.stack([mix(84, 104, f3), mix(94, 110, f3), mix(62, 72, f3)], -1)
    k = E.suave(.44, .60, f1 * .6 + f2 * .4)[..., None]; c = capim * (1 - k) + lama * k; k = E.suave(.56, .72, f3)[..., None] * .8; c = c * (1 - k) + verde * k; agua = np.zeros((n, n), np.float32)
    lag = E.suave(.60, .64, f1) * E.suave(150, 420, np.hypot(X, Zz)); agua = np.maximum(agua, lag)
    pr = 430 + 26 * np.sin(Zz / 900) + 22 * (f1 - .5) + 9 * (f2 - .5) # linha da praia
    s = E.suave(pr - 95, pr - 55, X + 30 * (f2 - .5))[..., None]; c = c * (1 - s) + areia * s; mo = E.suave(pr - 16, pr - 2, X)[..., None]; c = c * (1 - mo * .30); mar = E.suave(pr - 1, pr + 5, X); agua = np.maximum(agua, mar)
    prof = np.clip((X - pr) / 900, 0, 1)[..., None]; cm = mix(np.array([112, 142, 128.]), np.array([28, 70, 96.]), prof ** .55); lg = np.array([92, 100, 84.]); cz = np.where((mar > .02)[..., None], cm, lg)
    for d, l in ((14, 5), (34, 6), (62, 8), (100, 7)): es = np.exp(-((X - pr - d - 10 * (f3 - .5) - 6 * np.sin(Zz / 41 + d)) / l) ** 2) * (f2 > .40) * (.95 if d < 40 else .6); cz = cz * (1 - es[..., None]) + 238 * es[..., None]; agua = agua * (1 - es * .8)
    c = np.where((np.maximum(lag, mar) > .5)[..., None], cz, c)
    def faixa(d, l, cor, o=.95): nonlocal c, agua; k = 1 - E.suave(l / 2 - .8, l / 2 + .8, np.abs(d)); k = k * o; c = c * (1 - k[..., None]) + np.array(cor, float) * k[..., None]; agua = agua * (1 - k)
    est = Zz - (118 + 10 * np.sin(X / 700)); faixa(np.where(X < pr - 60, est, 1e6), 11, (108, 106, 104)); faixa(np.where(X < pr - 60, est, 1e6), .6, (205, 180, 90), .8 if not longe else 0)
    if not longe:
        def ret(x0, z0, x1, z1, cor, v=6): 
            nonlocal c, agua; d = np.maximum(np.maximum(x0 - X, X - x1), np.maximum(z0 - Zz, Zz - z1)); k = 1 - E.suave(-.6, .6, d); cc = np.array(cor, float) + (f3[..., None] - .5) * v * 6; c = c * (1 - k[..., None]) + cc * k[..., None]; agua = agua * (1 - k)
        ret(-150, -95, 75, 100, (166, 160, 150)); ret(-60, -52, 48, 52, (186, 182, 174)); ret(-34, -30, 32, 30, (150, 147, 142), 9); ret(-290, -80, -150, 90, (158, 150, 138)); ret(-240, 170, -90, 330, (164, 158, 148))
        for zz in (-60, -20, 20, 60): faixa(np.where(np.abs(X + 20) < 90, Zz - zz, 1e6), .35, (120, 116, 110), .6)
        for xx in (-100, -60, -20, 20, 60): faixa(np.where(np.abs(Zz) < 95, X - xx, 1e6), .35, (120, 116, 110), .6)
        d = np.hypot(X, Zz); q = np.exp(-(d / 34) ** 2) * .55 * (.6 + .8 * f3); c = c * (1 - q[..., None]) + np.array([92, 84, 76.]) * q[..., None]
        for _ in range(130): a, b = r.uniform(-280, 60), r.uniform(-90, 95); w, h = r.uniform(1.5, 5, 2); i0, i1 = int((b + meia) / (2 * meia) * n), int((b + h + meia) / (2 * meia) * n) + 1; j0, j1 = int((a + meia) / (2 * meia) * n), int((a + w + meia) / (2 * meia) * n) + 1; c[i0:i1, j0:j1] = c[i0:i1, j0:j1] * .4 + np.array([[196, 192, 186], [118, 118, 118], [150, 140, 122], [104, 108, 114]][r.integers(4)]) * .6
    return np.dstack([np.clip(c, 0, 255), np.clip((1 - agua) * 255, 0, 255)]).astype(np.uint8)
CACHE = '/home/claude/work/starship/cache'
def chao(t, brilho=1., ondas=1.):
    if 'chao' not in _c:
        os.makedirs(CACHE, exist_ok=True); ids = []
        for nome, meia, n, lg in (('perto', 700, 4096, False), ('longe', 24000, 4096, True)):
            p = f'{CACHE}/chao_{nome}.png'
            if not os.path.exists(p): cv2.imwrite(p, cv2.cvtColor(pinta_chao(meia, n, lg), cv2.COLOR_RGBA2BGRA))
            ids.append((E.textura(cv2.cvtColor(cv2.imread(p, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)), meia))
        _c['chao'] = ids
    (a, ma), (b, mb) = _c['chao']; t.q.chao[:] = [a, ma, 0, 0, b, mb, 0, 0, brilho, 1, ondas] + [0] * 5
