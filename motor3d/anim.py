"""Movimento: leva captura de movimento (BVH da CMU, livre) e poses para o esqueleto do bonequinho."""
import numpy as np, os, hashlib
import bvh
AQUI = os.path.dirname(os.path.abspath(__file__)); CMU = '/home/claude/base3d/cmu-mocap/data'; CACHE = os.path.join(AQUI, 'base', 'movimentos'); os.makedirs(CACHE, exist_ok=True)  # clipes ja convertidos; os outros saem do repositorio una-dinosauria/cmu-mocap

HUM = ['hips', 'spine', 'chest', 'upperChest', 'neck', 'head', 'leftShoulder', 'leftUpperArm', 'leftLowerArm', 'leftHand', 'rightShoulder', 'rightUpperArm', 'rightLowerArm', 'rightHand', 'leftUpperLeg', 'leftLowerLeg', 'leftFoot', 'leftToes', 'rightUpperLeg', 'rightLowerLeg', 'rightFoot', 'rightToes']
PAIH = [-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 3, 10, 11, 12, 0, 14, 15, 16, 0, 18, 19, 20]
I = {n: i for i, n in enumerate(HUM)}
DE = dict(hips='Hips', spine='LowerBack', chest='Spine', upperChest='Spine1', neck='Neck', head='Head', leftShoulder='LeftShoulder', leftUpperArm='LeftArm', leftLowerArm='LeftForeArm', leftHand='LeftHand', rightShoulder='RightShoulder', rightUpperArm='RightArm', rightLowerArm='RightForeArm', rightHand='RightHand',
          leftUpperLeg='LeftUpLeg', leftLowerLeg='LeftLeg', leftFoot='LeftFoot', leftToes='LeftToeBase', rightUpperLeg='RightUpLeg', rightLowerLeg='RightLeg', rightFoot='RightFoot', rightToes='RightToeBase')

# ---- quaternios (w, x, y, z), vetorizados
def qmul(a, b):
    w1, x1, y1, z1 = np.moveaxis(a, -1, 0); w2, x2, y2, z2 = np.moveaxis(b, -1, 0)
    return np.stack([w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2, w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2], -1)
def qinv(q): return q * np.array([1, -1, -1, -1.])
def qn(q): return q / np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-12)
def qmat(q):
    w, x, y, z = np.moveaxis(q, -1, 0); r = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), 2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)
    return r.reshape(q.shape[:-1] + (3, 3))
def matq(m):
    m = np.asarray(m); t = m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2]
    q = np.stack([1 + t, 1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2]], -1); k = np.argmax(q, -1)
    a = m[..., 2, 1] - m[..., 1, 2]; b = m[..., 0, 2] - m[..., 2, 0]; c = m[..., 1, 0] - m[..., 0, 1]; d = m[..., 1, 0] + m[..., 0, 1]; e = m[..., 0, 2] + m[..., 2, 0]; f = m[..., 2, 1] + m[..., 1, 2]
    op = np.stack([np.stack([q[..., 0], a, b, c], -1), np.stack([a, q[..., 1], d, e], -1), np.stack([b, d, q[..., 2], f], -1), np.stack([c, e, f, q[..., 3]], -1)], -2)
    return qn(np.take_along_axis(op, k[..., None, None], -2)[..., 0, :])
def eixo(ax, ang):
    ax = np.asarray(ax, float); ang = np.asarray(ang, float); ax = ax / np.maximum(np.linalg.norm(ax, axis=-1, keepdims=True), 1e-12); return np.concatenate([np.cos(ang / 2)[..., None], np.sin(ang / 2)[..., None] * ax], -1)
def euler(x=0, y=0, z=0):
    """graus; ordem: y * x * z (olhar para o lado, para cima, tombar)"""
    r = np.radians; return qmul(qmul(eixo([0, 1, 0], r(y)), eixo([1, 0, 0], r(x))), eixo([0, 0, 1], r(z)))
def entre(a, b):
    """menor rotacao que leva a -> b"""
    a = a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); b = b / np.maximum(np.linalg.norm(b, axis=-1, keepdims=True), 1e-12); c = np.cross(a, b); d = (a * b).sum(-1, keepdims=True); return qn(np.concatenate([1 + d + 1e-9, c], -1))
def qrot(q, v):
    u = q[..., 1:]; w = q[..., :1]; t = 2 * np.cross(u, v); return v + w * t + np.cross(u, t)
def lado(a, b): return np.where((a * b).sum(-1, keepdims=True) < 0, -b, b)
def slerp(a, b, t):
    b = lado(a, b); t = np.asarray(t, float); t = t.reshape(t.shape + (1,) * (a.ndim - t.ndim)) if t.ndim < a.ndim else t; d = np.clip((a * b).sum(-1, keepdims=True), -1, 1); th = np.arccos(d); s = np.sin(th); k = s < 1e-5
    s = np.where(k, 1, s); wa = np.where(k, 1 - t, np.sin((1 - t) * th) / s); wb = np.where(k, t, np.sin(t * th) / s); return qn(a * wa + b * wb)
def continuo(q):
    """tira trocas de sinal ao longo do tempo (eixo 0)"""
    q = q.copy(); s = np.sign((q[1:] * q[:-1]).sum(-1)); s[s == 0] = 1; q[1:] *= np.cumprod(s, 0)[..., None]; return q
def gsuave(x, s, eixo0=0):
    from scipy.ndimage import gaussian_filter1d
    return gaussian_filter1d(x, s, axis=eixo0, mode='nearest') if s > 0 else x

class Clip:
    """rotacoes locais por quadro (F, 22, 4) e posicao do quadril em unidades de perna"""
    def __init__(s, q, raiz, fps, tornoz=None, contato=None): s.q, s.raiz, s.fps, s.tornoz, s.contato = q, raiz, fps, tornoz, contato
    def __len__(s): return len(s.q)

_mem = {}
def cmu(nome, fps=60):
    """'138_12' -> Clip neutro (rotacoes globais relativas a pose T), guardado em cache"""
    if (nome, fps) in _mem: return _mem[nome, fps]
    f = f'{CACHE}/{nome}_{fps}.npz'
    if not os.path.exists(f):
        B = bvh.ler(f'{CMU}/{nome[:-3].zfill(3)}/{nome}.bvh'); N = {n: i for i, n in enumerate(B['nomes'])}; G, P = B['G'], B['P']; G0, P0 = G[0], P[0]
        k = [N[DE[h]] for h in HUM]; D = G[1:][:, k] @ np.swapaxes(G0[k], -1, -2)[None]  # delta global desde a pose T
        n = len(D); T = np.arange(0, (n - 1) * B['dt'], 1 / fps) / B['dt']; i0 = T.astype(int); fr = T - i0; i1 = np.minimum(i0 + 1, n - 1)
        qd = continuo(matq(D)); q = slerp(qd[i0], qd[i1], fr); Pp = P[1:]; p = Pp[i0] * (1 - fr[:, None, None]) + Pp[i1] * fr[:, None, None]
        # direcoes de descanso da captura
        dirs = {}
        for a, b in (('leftUpperArm', 'LeftForeArm'), ('leftLowerArm', 'LeftHand'), ('rightUpperArm', 'RightForeArm'), ('rightLowerArm', 'RightHand'), ('leftUpperLeg', 'LeftLeg'), ('leftLowerLeg', 'LeftFoot'), ('rightUpperLeg', 'RightLeg'), ('rightLowerLeg', 'RightFoot')):
            v = P0[N[b]] - P0[N[DE[a]]]; dirs[a] = v / np.linalg.norm(v)
        perna = np.mean([np.linalg.norm(P0[N[s + 'UpLeg']] - P0[N[s + 'Leg']]) + np.linalg.norm(P0[N[s + 'Leg']] - P0[N[s + 'Foot']]) for s in ('Left', 'Right')])
        quadril = (p[:, N['LeftUpLeg']] + p[:, N['RightUpLeg']]) / 2; tz = np.stack([p[:, N['LeftFoot']], p[:, N['RightFoot']]], 1); toe = np.stack([p[:, N['LeftToeBase']], p[:, N['RightToeBase']]], 1)
        chao = np.percentile(toe[..., 1], 4); base = np.percentile(np.minimum(tz[:, 0, 1], tz[:, 1, 1]), 8)
        np.savez_compressed(f, q=q.astype(np.float32), quadril=(quadril - [0, base, 0]) / perna, tz=(tz - [0, base, 0]) / perna, toe=(toe - [0, chao, 0]) / perna, dn=list(dirs), dv=np.array(list(dirs.values())))
    z = np.load(f, allow_pickle=True); r = {k: z[k] for k in z.files}; _mem[nome, fps] = r; return r

class Esqueleto:
    """medidas do bonequinho (depois do chibi)"""
    def __init__(s, M):
        s.M = M; s.no = [M.humano[h] for h in HUM]; J = M.osso.astype(float); s.pos = J[s.no]; s.off = s.pos - np.array([s.pos[p] if p >= 0 else [0, 0, 0] for p in PAIH])
        s.quadril = (s.pos[I['leftUpperLeg']] + s.pos[I['rightUpperLeg']]) / 2 - s.pos[0]
        s.perna = np.linalg.norm(s.off[I['leftLowerLeg']]) + np.linalg.norm(s.off[I['leftFoot']]); s.tz = s.pos[I['leftFoot']][1]; s.largura = abs(s.pos[I['leftFoot']][0])
        F = getattr(M, 'corpo', None) or M.malhas['Body']; v = F.pos; jt = F.junta; pe = np.isin(jt[np.arange(len(jt)), F.peso.argmax(1)], [M.humano['leftFoot'], M.humano['leftToes']]); Q = v[pe] - s.pos[I['leftFoot']]
        s.sola = np.array([[0, Q[:, 1].min(), Q[:, 2].min() * .8], [0, Q[:, 1].min(), Q[:, 2].max() * .75]])  # calcanhar e ponta, relativo ao tornozelo
        s.dir = {}
        for a, b in (('leftUpperArm', 'leftLowerArm'), ('leftLowerArm', 'leftHand'), ('rightUpperArm', 'rightLowerArm'), ('rightLowerArm', 'rightHand'), ('leftUpperLeg', 'leftLowerLeg'), ('leftLowerLeg', 'leftFoot'), ('rightUpperLeg', 'rightLowerLeg'), ('rightLowerLeg', 'rightFoot')): s.dir[a] = s.off[I[b]] / np.linalg.norm(s.off[I[b]])
    def fk(s, ql, raiz):
        """rotacoes locais (F,22,4) + posicao do osso do quadril (F,3) -> globais"""
        F = len(ql); G = np.zeros((F, 22, 4)); P = np.zeros((F, 22, 3)); G[:, 0] = ql[:, 0]; P[:, 0] = raiz
        for i in range(1, 22): p = PAIH[i]; G[:, i] = qmul(G[:, p], ql[:, i]); P[:, i] = P[:, p] + qrot(G[:, p], np.broadcast_to(s.off[i], (F, 3)))
        return G, P
    def locais(s, G):
        q = G.copy()
        for i in range(1, 22): q[:, i] = qmul(qinv(G[:, PAIH[i]]), G[:, i])
        return qn(q)

def ik2(G, P, esq, a, b, c, alvo, peso=1., polo=None):
    """leva a junta c (tornozelo/punho) ao alvo dobrando a (coxa/braco) e b (canela/antebraco), mantendo o lado do joelho/cotovelo"""
    ia, ib, ic = I[a], I[b], I[c]; l1 = np.linalg.norm(esq.off[ib]); l2 = np.linalg.norm(esq.off[ic]); p0, p1, p2 = P[:, ia], P[:, ib], P[:, ic]; t = p2 + (alvo - p2) * np.asarray(peso).reshape(-1, 1)
    v = t - p0; d = np.linalg.norm(v, axis=1, keepdims=True); L_ = (l1 + l2) * .9985; sm = .035 * L_; dm = np.where(d > L_ - sm, L_ - sm * np.exp(-(d - (L_ - sm)) / sm), d); dm = np.maximum(dm, abs(l1 - l2) * 1.05 + 1e-4); u = v / np.maximum(d, 1e-9)
    k = p1 - p0; k = k - u * (k * u).sum(1, keepdims=True); kn = np.linalg.norm(k, axis=1, keepdims=True)
    ref = qrot(G[:, ia], np.broadcast_to([0, 0, 1.] if 'Leg' in a else [0, 0, -1.], p0.shape)); ref = ref - u * (ref * u).sum(1, keepdims=True); ref /= np.maximum(np.linalg.norm(ref, axis=1, keepdims=True), 1e-9)
    w = np.clip(kn / (.12 * l1), 0, 1); k = k / np.maximum(kn, 1e-9) * w + ref * (1 - w)
    if polo is not None:  # para onde o cotovelo aponta: entra junto com o peso, para nunca virar de repente
        pk = polo - u * (polo * u).sum(1, keepdims=True); pk /= np.maximum(np.linalg.norm(pk, axis=1, keepdims=True), 1e-9); k = k / np.maximum(np.linalg.norm(k, axis=1, keepdims=True), 1e-9); pw = np.broadcast_to(np.asarray(peso, float).reshape(-1, 1), (len(k), 1)); k = k * (1 - pw) + pk * pw
    k /= np.maximum(np.linalg.norm(k, axis=1, keepdims=True), 1e-9)
    x = (l1 ** 2 - l2 ** 2 + dm ** 2) / (2 * dm); h = np.sqrt(np.maximum(l1 ** 2 - x ** 2, 0)); n1 = p0 + u * x + k * h; n2 = p0 + u * dm
    R1 = entre(p1 - p0, n1 - p0); G[:, ia] = qn(qmul(R1, G[:, ia])); d2 = qrot(G[:, ib], np.broadcast_to(esq.off[ic], p0.shape)); G[:, ib] = qn(qmul(entre(d2, n2 - n1), G[:, ib])); P[:, ib] = n1; P[:, ic] = n2

def contatos(tz, toe, fps, vmax=.55, hmax=.12):
    """pe no chao: devagar e baixo (unidades de perna)"""
    v = np.linalg.norm(np.gradient(toe, axis=0) * fps, axis=-1); c = (v < vmax) & (toe[..., 1] < hmax)
    from scipy.ndimage import binary_closing, binary_opening
    for k in range(2): c[:, k] = binary_opening(binary_closing(c[:, k], np.ones(max(3, int(.08 * fps)))), np.ones(max(3, int(.08 * fps))))
    return c

def levar(clip, esq, a=0, b=None, fps=60, amplia=1.0, trava=True, gira=0., origem=True, estica=.976, cabeca=.85, abre=.012):
    """captura -> Clip do bonequinho. a, b em segundos."""
    R = clip if isinstance(clip, dict) else cmu(clip, fps); s0 = int(a * fps); s1 = len(R['q']) if b is None else min(len(R['q']), int(b * fps)); G = R['q'][s0:s1].astype(float).copy(); quad = R['quadril'][s0:s1].copy(); tz = R['tz'][s0:s1].copy(); toe = R['toe'][s0:s1].copy(); F = len(G)
    dn = [str(x) for x in R['dn']]
    if estica:
        d = np.linalg.norm(quad[:, None] - tz, axis=2).max(1); e = np.percentile(d, 80); vz = np.clip(estica / e, .95, 1.06); quad[:, 1] *= vz
    for h in esq.dir:
        G[:, I[h]] = qmul(G[:, I[h]], np.broadcast_to(entre(esq.dir[h], R['dv'][dn.index(h)]), (F, 4)))
    if gira or origem:
        # vira o clipe para comecar na direcao pedida e na origem
        f = qrot(G[0, 0], np.array([0, 0, 1.])); at = np.arctan2(f[0], f[2]); y = eixo([0, 1, 0], np.radians(gira) - (at if origem else 0)); G = qmul(np.broadcast_to(y, G.shape), G); c0 = quad[0] * [1, 0, 1] if origem else np.zeros(3); quad = qrot(y, quad - c0); tz = qrot(y, tz - c0); toe = qrot(y, toe - c0)
    k = esq.perna; q = esq.locais(G)
    if cabeca:
        # tira a inclinacao media da cabeca (o capacete da captura olha para baixo) sem perder os acenos
        f = qrot(G[:, I['head']], np.array([0, 0, 1.])); pit = np.arctan2(f[:, 1], np.hypot(f[:, 0], f[:, 2])); m = gsuave(pit, 1.1 * fps) * cabeca; ax = qrot(G[:, I['head']], np.array([1., 0, 0])); ax = ax * [1, 0, 1]
        for n, w in (('neck', .4), ('head', 1.)): G[:, I[n]] = qmul(eixo(ax, m * w), G[:, I[n]])
        q = esq.locais(G)
    if amplia != 1.0:
        med = qn(q.mean(0, keepdims=True))
        for n in ('spine', 'chest', 'upperChest', 'neck', 'head', 'leftUpperArm', 'rightUpperArm', 'leftLowerArm', 'rightLowerArm'):
            i = I[n]; m = qn(lado(q[:1, i], q[:, i]).mean(0)); d = lado(np.array([1., 0, 0, 0]), qmul(qinv(m), q[:, i])); ang = 2 * np.arccos(np.clip(d[:, 0], -1, 1)); ax = d[:, 1:] / np.maximum(np.linalg.norm(d[:, 1:], axis=1, keepdims=True), 1e-9); q[:, i] = qmul(np.broadcast_to(m, (F, 4)), eixo(ax, ang * amplia))
        G, _ = esq.fk(q, np.zeros((F, 3)))
    hc = quad * k + [0, esq.tz, 0]; raiz = hc - qrot(G[:, 0], np.broadcast_to(esq.quadril, (F, 3)))
    q = esq.locais(G); G, P = esq.fk(q, raiz)
    # pes: alvo na escala da perna, afastados na largura do bonequinho
    lat = qrot(G[:, 0], np.array([1., 0, 0])) * [1, 0, 1]; lat = gsuave(lat, .25 * fps); lat /= np.maximum(np.linalg.norm(lat, axis=1, keepdims=True), 1e-9); ct = contatos(tz, toe, fps)
    for j, (sd, sg) in enumerate((('left', 1), ('right', -1))):
        src_larg = .09; t = tz[:, j] * k + [0, esq.tz, 0] + lat * sg * (esq.largura - src_larg * k + abre)
        if trava:
            c = ct[:, j]; ids = np.flatnonzero(np.diff(np.r_[0, c.astype(int), 0])); fix = np.zeros((F, 3)); w = np.zeros(F)
            for u, v in zip(ids[::2], ids[1::2]):
                m = np.median(t[u:v], 0); ed = int(.07 * fps); fix[max(0, u - ed):v + ed] = m; w[u:v] = 1
            w = gsuave(w, .025 * fps); w = np.where(np.abs(fix).sum(1) > 0, w, 0)[:, None]; t[:, [0, 2]] = (t * (1 - w) + fix * w)[:, [0, 2]]
        gf = G[:, I[sd + 'Foot']]; pts = np.stack([qrot(gf, np.broadcast_to(esq.sola[z], (F, 3))) for z in (0, 1)], 1); low = t[:, 1] + pts[..., 1].min(1); t[:, 1] += np.maximum(-low, 0)
        ik2(G, P, esq, sd + 'UpperLeg', sd + 'LowerLeg', sd + 'Foot', t); G[:, I[sd + 'Foot']] = gf
        # ponta do pe dobra em vez de furar o chao
        G[:, I[sd + 'Toes']] = gf
    q = esq.locais(G); return Clip(continuo(q), raiz, fps, contato=ct)


def desvia(G, P, esq, rx, rz, y0=-.06, cabeca=None, folga=.012, mao=.045):
    """impede braco e mao de atravessar o tronco (cilindro oval) e a cabeca (elipsoide). Mexe em G e P."""
    F = len(G); q0 = G[:, I['chest']]; base = P[:, 0]; topo = P[:, I['neck']]
    def tira(p, r, sg):
        l = qrot(qinv(q0), p - base); alt = np.linalg.norm(topo - base, axis=1); w = np.clip((l[:, 1] - y0) / .05, 0, 1) * np.clip((alt + .03 - l[:, 1]) / .05, 0, 1)
        ax, az = rx + r, rz + r; x = l[:, 0] / ax; z = l[:, 2] / az; d = np.sqrt(x * x + z * z) + 1e-9
        # quem esta perto do centro sai para o lado do proprio braco
        bx = sg * .34 * np.exp(-(z / .8) ** 2) * np.exp(-(x / .38) ** 2) * np.clip((1 - d) / .12, 0, 1); x2 = x + bx; d2 = np.sqrt(x2 * x2 + z * z) + 1e-9
        f = np.where(d < 1, 1, 0) * w; n = l.copy(); n[:, 0] = np.where(d < 1, x2 / d2 * ax, l[:, 0]); n[:, 2] = np.where(d < 1, z / d2 * az, l[:, 2]); l2 = l + (n - l) * f[:, None]
        return base + qrot(q0, l2)
    def cab(p, r):
        if cabeca is None: return p
        c, rr = cabeca; qh = G[:, I['head']]; l = qrot(qinv(qh), p - P[:, I['head']]) - c; k = rr + r; d = np.linalg.norm(l / k, axis=1, keepdims=True) + 1e-9; l2 = np.where(d < 1, l / d, l); return P[:, I['head']] + qrot(qh, l2 + c)
    for sd, sg in (('left', 1), ('right', -1)):
        a, b, c = I[sd + 'UpperArm'], I[sd + 'LowerArm'], I[sd + 'Hand']
        e = P[:, b]; e2 = cab(tira(e, .030, sg), .02); e2 = P[:, a] + (e2 - P[:, a]) / np.maximum(np.linalg.norm(e2 - P[:, a], axis=1, keepdims=True), 1e-9) * np.linalg.norm(esq.off[b]); Rr = entre(e - P[:, a], e2 - P[:, a]); G[:, a] = qn(qmul(Rr, G[:, a])); wq = P[:, c].copy(); P[:, b] = e2
        # punho: volta para onde a captura queria, fora do corpo
        mc = qrot(G[:, c], np.broadcast_to([sg * .06, 0, 0], (F, 3))); m0 = wq + mc; m1 = cab(tira(m0, mao * .75, sg), mao); w1 = cab(tira(wq + (m1 - m0), .032, sg), .03)
        P[:, c] = P[:, b] + qrot(G[:, b], np.broadcast_to(esq.off[c], (F, 3))); ik2(G, P, esq, sd + 'UpperArm', sd + 'LowerArm', sd + 'Hand', w1)
    return G, P
