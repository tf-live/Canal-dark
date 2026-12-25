"""Movimento: captura de atores reais no nosso esqueleto, emenda de gestos, olhar, mãos, pés plantados, peso, respiração e vida.
Partes desta base vieram do motor3d (captura.py e direcao.py) e foram adaptadas ao esqueleto do VanGogh."""
import numpy as np, math, os
from scipy.ndimage import gaussian_filter1d as gf, binary_closing, binary_opening
import anim as A
from anim import I, HUM, qmul, qinv, qrot, qn, eixo, entre, slerp, continuo, matq, qmat, Clip
from esqueleto import DEDOS, FAL, LADOS
FPS = 60; AQ = os.path.dirname(os.path.abspath(__file__))
ATORES = os.environ.get('ATORES', next((p for p in (os.path.join(AQ, 'atores'), os.path.join(AQ, '..', 'motor3d', 'base', 'atores')) if os.path.isdir(p)), ''))
suav = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
def _nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def janela(t, a, b, sobe=.22, desce=.22): return suav((np.asarray(t) - a) / sobe) * suav((b - np.asarray(t)) / desce)

# ---------------------------------------------------------------- captura de atores
_mem = {}
def lista(): return sorted(f[:-4].replace('_', ':', 1) for f in os.listdir(ATORES) if f.endswith('.npz'))
def pega(nome):
    """'rb:m_wave_01' -> movimento neutro. A captura vem a 30 quadros; uma suavizada curta tira o degrau sem comer o gesto"""
    if nome not in _mem:
        z = np.load(os.path.join(ATORES, nome.replace(':', '_') + '.npz'), allow_pickle=True); R = {k: z[k] for k in z.files}; q = continuo(R['q'].astype(float)); sg = np.full(22, 1.25); sg[[I['hips'], I['spine'], I['chest']]] = 1.9; sg[[I['leftHand'], I['rightHand']]] = 1.1; R['q'] = qn(np.stack([gf(q[:, i], sg[i], axis=0, mode='nearest') for i in range(22)], 1))
        for k, s in (('quadril', 1.7), ('tz', 1.2), ('toe', 1.2)): R[k] = gf(R[k].astype(float), s, axis=0, mode='nearest')
        d = gf(R['dedos'].astype(float), 1.4, axis=0, mode='nearest')
        for j in (16, 19, 22): d[:, :, j:j + 3] = _nrm(d[:, :, j:j + 3])
        R['dedos'] = d; _mem[nome] = R
    return _mem[nome]
def espelha(R):
    """troca esquerda e direita"""
    par = [I[n.replace('left', '#').replace('right', 'left').replace('#', 'right')] for n in HUM]; m = np.array([-1., 1, 1]); d = R['dedos'][:, ::-1].copy()
    for k in (16, 19, 22): d[:, :, k] *= -1
    return dict(R, q=R['q'][:, par] * np.array([1, 1, -1, -1.]), quadril=R['quadril'] * m, tz=R['tz'][:, ::-1] * m, toe=R['toe'][:, ::-1] * m, dedos=d)

# ---------------------------------------------------------------- dedos: (F, 2 mãos, 25) = 4 dedos x (abre, 3 dobras) + polegar (3 direções)
POSES = dict(pousada=((5, 9, 6), (6, 10, 6), (8, 12, 7), (11, 15, 9), 5, ((.52, -.84, .14), (.74, -.66, -.10), (.84, -.52, -.16))), encaixa=((38, 40, 22), (40, 42, 22), (42, 44, 24), (44, 46, 24), 0, ((.50, -.85, .10), (.72, -.68, -.12), (.82, -.54, -.18))), descansa=((10, 14, 8), (12, 17, 9), (14, 19, 10), (17, 22, 12), 1, ((.72, -.48, .50), (.86, -.50, .06), (.92, -.38, -.06))), apontar=((0, 3, 2), (72, 96, 56), (75, 98, 56), (77, 96, 52), 1, ((.78, -.50, .38), (.70, -.42, -.58), (.42, -.02, -.91))), punho=((70, 94, 56), (73, 96, 56), (75, 98, 56), (76, 96, 52), 0, ((.78, -.50, .38), (.70, -.42, -.58), (.42, -.02, -.91))), aberto=((4, 8, 5), (6, 10, 6), (8, 12, 7), (8, 12, 8), 7, ((.55, -.18, .82), (.70, -.16, .70), (.76, -.14, .63))), relaxado=((18, 24, 14), (24, 30, 18), (28, 34, 20), (30, 34, 20), 3, ((.66, -.38, .65), (.80, -.40, .44), (.84, -.42, .34))), joinha=((72, 95, 55), (74, 98, 55), (76, 98, 55), (76, 96, 50), 0, ((.35, .30, .89), (.22, .40, .89), (.12, .48, .87))), festa=((-2, 2, 2), (-2, 2, 2), (-2, 2, 2), (-2, 2, 2), 13, ((.40, -.05, .91), (.52, -.02, .85), (.58, 0, .81))), espalmado=((0, 3, 2), (0, 3, 2), (0, 3, 2), (2, 4, 2), 1, ((.80, -.20, .56), (.93, -.16, .33), (.96, -.12, .25))), segurar=((56, 62, 30), (60, 66, 32), (64, 70, 34), (66, 70, 34), 0, ((.55, -.62, .56), (.62, -.76, .20), (.55, -.83, -.05))), concha=((30, 28, 16), (32, 30, 16), (34, 30, 16), (36, 30, 16), 1, ((.70, -.45, .55), (.82, -.46, .34), (.86, -.45, .24))), abraca=((10, 14, 10), (11, 15, 10), (12, 16, 10), (14, 18, 12), 1, ((.86, -.30, .40), (.95, -.24, .16), (.98, -.16, .06))))
def pose_mao(nome):
    P_ = POSES[nome]; o = np.zeros((2, 25)); ab = P_[4]
    for f in range(4): o[:, 4 * f] = ab * (1.5 - f); o[:, 4 * f + 1:4 * f + 4] = P_[f]
    for k, sg in ((0, 1), (1, -1)): o[k, 16:25] = np.concatenate([_nrm(np.array(v) * [sg, 1, 1]) for v in P_[5]])
    return o
def mistura_mao(d, lado, pose, w):
    """pose pronta de mão entra com peso w(F) por cima da captura"""
    k = 0 if lado == 'left' else 1; d = d.copy(); p = pose_mao(pose)[k] if isinstance(pose, str) else pose; w = np.broadcast_to(np.asarray(w, float), (len(d),))[:, None]; d[:, k] = d[:, k] * (1 - w) + p * w
    for j in (16, 19, 22): d[:, k, j:j + 3] = _nrm(d[:, k, j:j + 3])
    return d
def mexe_dedos(d, lado, w, freq=1.5, base=16., vai=34.):
    """dedos em onda, do indicador para o mínimo (tamborilar no ar, testar a mão). w(F) = peso"""
    k = 0 if lado == 'left' else 1; d = d.copy(); F = len(d); t = np.arange(F) / FPS; w = np.broadcast_to(np.asarray(w, float), (F,)); p = pose_mao('aberto')[k]; q = np.repeat(p[None], F, 0)
    for f in range(4): s = .5 + .5 * np.sin(2 * np.pi * freq * t - f * .75); q[:, 4 * f + 1] = base + vai * s; q[:, 4 * f + 2] = base * 1.1 + vai * 1.1 * s; q[:, 4 * f + 3] = base * .6 + vai * .6 * s
    d[:, k] = d[:, k] * (1 - w[:, None]) + q * w[:, None]
    for j in (16, 19, 22): d[:, k, j:j + 3] = _nrm(d[:, k, j:j + 3])
    return d
def dedos_q(esq, d, solta=1.):
    """ângulos -> {nome do osso: quatérnio local (F, 4)}"""
    o = {}; F = len(d); z = np.array([0, 0, 1.]); y = np.array([0, 1., 0]); J = esq.J; id_ = esq.idx
    for k, (sd, sg) in enumerate(LADOS):
        for f, nm in enumerate(('Index', 'Middle', 'Ring', 'Little')):
            ab, a1, a2, a3 = (d[:, k, 4 * f + j] for j in range(4))
            for j, a in zip(FAL, (a1, a2, a3)):
                q = eixo(np.broadcast_to(z, (F, 3)), np.radians(-sg * np.clip(a, -20, 100)))
                if j == 'Proximal': q = qmul(eixo(np.broadcast_to(y, (F, 3)), np.radians(-sg * np.clip(ab, -20, 20) * solta)), q)
                o[f'{sd}{nm}{j}'] = q
        n = [id_[f'{sd}Thumb{j}'] for j in FAL]; r1, r2 = _nrm(J[n[1]] - J[n[0]]), _nrm(J[n[2]] - J[n[1]]); ant = np.broadcast_to([1., 0, 0, 0], (F, 4))
        for j, r, v in zip(FAL, (r1, r2, r2), (d[:, k, 16:19], d[:, k, 19:22], d[:, k, 22:25])): g = entre(np.broadcast_to(r, (F, 3)), v); o[f'{sd}Thumb{j}'] = qmul(qinv(ant), g); ant = g
    return o

# ---------------------------------------------------------------- emenda de trechos
def yaw_de(q): f = qrot(q, np.array([0, 0, 1.])); return np.arctan2(f[..., 0], f[..., 2])
def _estica(d, x): i = np.minimum(np.clip(x, 0, len(d) - 1).astype(int), len(d) - 2); f = (np.clip(x, 0, len(d) - 1) - i)[:, None, None]; return d[i] * (1 - f) + d[i + 1] * f
def trecho(n, B, a, b, k): R = pega(n); R = espelha(R) if k.pop('espelha', False) else R; k.setdefault('cabeca', .55); c = A.levar(R, B.esq, a, b, FPS, **k); i = int(a * FPS); c.dedos = R['dedos'][i:i + len(c)].astype(float); return c
def ritmo(*ps):
    """[(tempo na captura, tempo na cena)]: casa o gesto com a fala"""
    a = ps[0][0]; t0 = ps[0][1]; return [(max(0., x - a), y - t0) for x, y in ps]
def sequencia(B, partes, pos=(0, 0), vira=0., fade=.36, limpa=True, no_lugar=0.):
    """emenda trechos: (nome, início, fim, opções). Cada um começa onde o anterior parou, na mesma direção. Sai com .dedos"""
    q = raiz = dd = None
    for x in partes:
        n, a, b, *r = x; k = dict(r[0]) if r else {}; v = k.pop('vel', 1.); gi = k.pop('vira', None); fd = k.pop('fade', fade); rumo = k.pop('rumo', 0.); preso = k.pop('no_lugar', no_lugar); rt = k.pop('ritmo', None); c = trecho(n, B, a, b, k); d = c.dedos
        if rt is not None: tn = np.arange(int(round(rt[-1][1] * FPS)) + 1) / FPS; xo = np.interp(tn, [z[1] for z in rt], [z[0] for z in rt]); xo = np.clip(gf(xo, .10 * FPS, mode='nearest') * FPS, 0, len(c) - 1.001); j = xo.astype(int); f = xo - j; j2 = np.minimum(j + 1, len(c) - 1); d = _estica(d, xo); c = Clip(slerp(c.q[j], c.q[j2], f), c.raiz[j] * (1 - f)[:, None] + c.raiz[j2] * f[:, None], FPS)
        if v != 1.: xo = np.arange(int((len(c) - 1) / v) + 1) * v; j = np.minimum(xo.astype(int), len(c) - 2); f = xo - j; d = _estica(d, xo); c = Clip(slerp(c.q[j], c.q[j + 1], f), c.raiz[j] * (1 - f)[:, None] + c.raiz[j + 1] * f[:, None], FPS)
        if preso: s = gf(c.raiz, .8 * FPS, axis=0, mode='nearest'); c.raiz[:, [0, 2]] -= (s - s[:1])[:, [0, 2]] * preso
        if rumo: yy = np.unwrap(yaw_de(c.q[:, 0])); sy = gf(yy, .5 * FPS, mode='nearest'); dg = eixo(np.array([0, 1., 0]), -(sy - sy[0]) * rumo); c.q[:, 0] = qmul(dg, c.q[:, 0]); c.raiz[:, :] = np.concatenate([c.raiz[:1], c.raiz[:1] + np.cumsum(qrot(dg[1:], np.diff(c.raiz, axis=0)), 0)])
        if q is None: y0 = yaw_de(c.q[0, 0]); al = math.radians(vira) if gi is None else math.radians(gi); g = eixo(np.array([0, 1., 0]), al - y0); q = c.q.copy(); q[:, 0] = qmul(np.broadcast_to(g, q[:, 0].shape), q[:, 0]); raiz = qrot(g, c.raiz - c.raiz[0] * [1, 0, 1]) + [pos[0], 0, pos[1]]; dd = d; continue
        h = min(max(2, int(fd * FPS)), len(q) - 1, len(c) - 1); y1 = yaw_de(q[-h, 0]) if gi is None else math.radians(gi); g = eixo(np.array([0, 1., 0]), y1 - yaw_de(c.q[0, 0])); cq = c.q.copy(); cq[:, 0] = qmul(np.broadcast_to(g, cq[:, 0].shape), cq[:, 0]); cr = qrot(g, c.raiz - c.raiz[0] * [1, 0, 1]) + raiz[-h] * [1, 0, 1]; w = suav(np.linspace(0, 1, h)); mq = slerp(q[-h:], cq[:h], w); mr = raiz[-h:] * (1 - w)[:, None] + cr[:h] * w[:, None]; md = dd[-h:] * (1 - w)[:, None, None] + d[:h] * w[:, None, None]; q = np.concatenate([q[:-h], mq, cq[h:]]); raiz = np.concatenate([raiz[:-h], mr, cr[h:]]); dd = np.concatenate([dd[:-h], md, d[h:]])
    c = Clip(continuo(q), raiz, FPS); c = limpar(B, c) if limpa else c; c.dedos = dd; return c
def passos(n, para=True, vel=1.):
    """n passos de caminhada (120 por minuto) emendados sem fim aparente; com para=True termina parando em pé. Devolve partes para sequencia()"""
    f = .10; k = n - 2 if para else n; o = [('rb:m_walk_stop', 4 / 60, 40 / 60, dict(espelha=(k - 1 - i) % 2 == 0, fade=f, vel=vel)) for i in range(k)]; return o + ([('rb:m_walk_stop', 4 / 60, 2.0, dict(espelha=False, fade=f, vel=vel))] if para else [])
def corta(c, dur, ini=0.):
    a = int(ini * FPS); n = int(round(dur * FPS)) + 2; f = lambda x: x[a:a + n] if len(x[a:a + n]) == n else np.concatenate([x[a:], np.repeat(x[-1:], n - len(x[a:]), 0)]); r = Clip(f(c.q).copy(), f(c.raiz).copy(), FPS); r.dedos = f(c.dedos).copy(); return r
def _com(c, q, raiz=None): r = Clip(continuo(qn(q)), c.raiz.copy() if raiz is None else raiz, FPS); r.dedos = getattr(c, 'dedos', None); r.estica = getattr(c, 'estica', None); r.encaixe = getattr(c, 'encaixe', None); return r

# ---------------------------------------------------------------- corpo do boneco: medidas usadas para não atravessar
def limpar(B, c):
    """braço e mão não atravessam tronco nem cabeça"""
    e = B.esq; G, P = e.fk(c.q, c.raiz, getattr(c, 'estica', None)); rx, rz = B.tronco; ce, r = B.volume_cabeca; A.desvia(G, P, e, rx, rz, cabeca=(ce, r)); return _com(c, e.locais(G))
def mao(B, c, lado, alvo, peso=1., cot=None, orient=None):
    """leva o punho a um ponto do mundo (3 ou F x 3), com peso no tempo; orient = rotação global da mão; cot = para onde aponta o cotovelo"""
    e = B.esq; G, P = e.fk(c.q, c.raiz, getattr(c, 'estica', None)); F = len(c); t = np.broadcast_to(np.asarray(alvo, float), (F, 3)); w = np.broadcast_to(np.asarray(peso, float), (F,)); sg = 1 if lado == 'left' else -1; cot = (sg * .80, -.55, -.35) if cot is None else cot; A.ik2(G, P, e, lado + 'UpperArm', lado + 'LowerArm', lado + 'Hand', t, w, polo=qrot(G[:, I['upperChest']], np.broadcast_to(np.asarray(cot, float), (F, 3))), estica=(getattr(c, 'estica', None) or {}).get(lado, 1.))
    if orient is not None: i = I[lado + 'Hand']; G[:, i] = slerp(G[:, i], np.broadcast_to(orient, (F, 4)), w)
    return _com(c, e.locais(G))
def orienta(dedos, palma, lado, base=None):
    """rotação global da mão a partir de para onde apontam os dedos e para onde olha a palma"""
    f = np.atleast_2d(np.asarray(dedos, float)); p = np.atleast_2d(np.asarray(palma, float)); f, p = np.broadcast_arrays(f, p); f = _nrm(f); p = _nrm(p - f * (p * f).sum(1, keepdims=True)); f0 = np.array([1. if lado == 'left' else -1., 0, 0]); p0 = np.array([0, -1., 0]); A0 = np.stack([f0, p0, np.cross(f0, p0)], 1); A1 = np.stack([f, p, np.cross(f, p)], 2); q = matq(A1 @ A0.T); return q if base is None else qmul(base, np.broadcast_to(q, base.shape))
def no_peito(B, c, v):
    """ponto dado no quadro do peito (x para a esquerda dele, y para cima, z para a frente), em metros, a partir da base do pescoço"""
    G, P = B.esq.fk(c.q, c.raiz, getattr(c, 'estica', None)); return P[:, I['neck']] + qrot(G[:, I['upperChest']], np.broadcast_to(np.asarray(v, float), (len(c), 3)))
def peito(B, c): return B.esq.fk(c.q, c.raiz, getattr(c, 'estica', None))[0][:, I['upperChest']]

def olhar(B, c, alvo, peso=1., suave=.14, maxy=58, maxp=28, olho_antes=.09, cabeca=1., camera=None, abre=48.):
    """olho chega primeiro, a cabeça vem atrás e o pescoço divide o giro. Devolve o clipe e o olhar das pupilas (F, 2) em -1..1.
    alvo = ponto (3), F x 3 ou função do tempo. cabeca = parte do giro que a cabeça faz; a pupila completa o resto.
    camera = posição da câmera (3 ou função do tempo): o rosto nunca passa de 'abre' graus dela, para a boca de quem conversa continuar visível.
    Só o rumo lento da cabeça muda: os acenos rápidos que o ator fez continuam"""
    e = B.esq; G, P = e.fk(c.q, c.raiz, getattr(c, 'estica', None)); F = len(c); T = np.arange(F) / FPS; pt = lambda a: np.array([a(t) for t in T], float) if callable(a) else np.broadcast_to(np.asarray(a, float), (F, 3)); nu = lambda a: np.array([float(a(t)) for t in T]) if callable(a) else np.full(F, float(a)); alv, w, hk = pt(alvo), nu(peso), nu(cabeca); oy = B.cab.r['olho'][1] - e.cab0[1]; oc = P[:, 5] + qrot(G[:, 5], np.array([0, oy, .15])); d = _nrm(alv - oc); f = _nrm(gf(qrot(G[:, 5], np.array([0, 0, 1.])), .30 * FPS, axis=0, mode='nearest')); ch = gf(np.unwrap(yaw_de(G[:, 3])), .25 * FPS, mode='nearest'); vai = lambda a: (a + np.pi) % (2 * np.pi) - np.pi; dy = vai(np.arctan2(d[:, 0], d[:, 2]) - ch); dp = np.arcsin(np.clip(d[:, 1], -1, 1)); my, mp = math.radians(maxy), math.radians(maxp); yh = ch + my * np.tanh(dy / my * 1.1) * hk; ph = mp * np.tanh(dp / mp * 1.1) * (.4 + .6 * hk)
    if camera is not None: vc = pt(camera) - oc; yc = np.arctan2(vc[:, 0], vc[:, 2]); mc = math.radians(abre); de = vai(yh - yc); lim = np.where(np.abs(de) > mc * .6, np.sign(de) * (mc * .6 + mc * .4 * np.tanh((np.abs(de) - mc * .6) / (mc * .4))), de); yh = yc + lim
    dl = np.stack([np.sin(yh) * np.cos(ph), np.sin(ph), np.cos(yh) * np.cos(ph)], 1); q = entre(f, dl); ang = 2 * np.arccos(np.clip(q[:, 0], -1, 1)); ax = q[:, 1:] / np.maximum(np.linalg.norm(q[:, 1:], axis=1, keepdims=True), 1e-9); rv = ax * (ang * w * .92)[:, None]; k = int(olho_antes * FPS); rv = np.concatenate([np.repeat(rv[:1], k, 0), rv[:F - k]]) if k else rv; rv = gf(rv, suave * FPS, axis=0, mode='nearest'); an = np.linalg.norm(rv, axis=1); ax = rv / np.maximum(an[:, None], 1e-9)
    for n, kk in ((4, .42), (5, 1.)): G[:, n] = qn(qmul(eixo(ax, an * kk), G[:, n]))
    l = qrot(qinv(G[:, 5]), d); ey = np.degrees(np.arctan2(l[:, 0], l[:, 2])) * w; ep = np.degrees(np.arcsin(np.clip(l[:, 1], -1, 1))) * w; return _com(c, e.locais(G)), np.stack([gf(np.clip(ey / 26, -1, 1), 1.6), gf(np.clip(ep / 16, -1, 1), 1.6)], 1)
def soma(c, ossos):
    """gira ossos a mais: {osso: (F, 4) ou (4,)}"""
    q = c.q.copy()
    for h, e in ossos.items(): q[:, I[h]] = qmul(q[:, I[h]], np.broadcast_to(e, (len(q), 4)))
    return _com(c, q)

def mistura(a, b, w, lado=None):
    """passa de um clipe para outro junta por junta (w = 0 é a, 1 é b). A mão anda em arco, como num braço de verdade, em vez de cortar caminho.
    lado = 'left' ou 'right' mexe só naquele braço"""
    n = [I[lado + o] for o in ('Shoulder', 'UpperArm', 'LowerArm', 'Hand')] if lado else range(22); q = a.q.copy(); w = np.broadcast_to(np.asarray(w, float), (len(q),))
    for i in n: q[:, i] = slerp(a.q[:, i], b.q[:, i], w)
    r = _com(a, q, a.raiz if lado else a.raiz * (1 - w)[:, None] + b.raiz * w[:, None]); d = a.dedos.copy(); k = {'left': [0], 'right': [1], None: [0, 1]}[lado]; d[:, k] = a.dedos[:, k] * (1 - w)[:, None, None] + b.dedos[:, k] * w[:, None, None]
    for j in (16, 19, 22): d[:, :, j:j + 3] = _nrm(d[:, :, j:j + 3])
    r.dedos = d; return r
# ---------------------------------------------------------------- pernas: joelho é dobradiça
def _frente(a, b): return np.stack([a, b, np.cross(a, b)], -1)
def pernas(e, G, P, raiz, t, gq, estica=.980):
    """resolve as duas pernas de uma vez. t = tornozelos {lado: (F, 3)}, gq = rotação dos pés. O quadril desce o que faltar para a perna
    alcançar sem travar esticada (é isso que dá o tranco no joelho), e o joelho só dobra no próprio eixo, entre a direção da bacia e a do pé"""
    from scipy.ndimage import maximum_filter1d as mx
    F = len(raiz); l1, l2 = np.linalg.norm(e.off[I['leftLowerLeg']]), np.linalg.norm(e.off[I['leftFoot']]); L_ = (l1 + l2) * estica; falta = np.zeros(F)
    for sd, _ in LADOS: d = P[:, I[sd + 'UpperLeg']] - t[sd]; r2 = (d[:, [0, 2]] ** 2).sum(1); falta = np.maximum(falta, d[:, 1] - np.sqrt(np.maximum(L_ ** 2 - r2, (.55 * L_) ** 2)))
    desce = gf(mx(np.maximum(falta, 0), 19, mode="nearest"), 4.5, mode="nearest"); raiz = raiz - np.stack([0 * desce, desce, 0 * desce], 1); P = P - np.stack([0 * desce, desce, 0 * desce], 1)[:, None]; G = G.copy(); bx = qrot(G[:, 0], np.array([1., 0, 0]))
    for sd, _ in LADOS:
        a, b, c = I[sd + 'UpperLeg'], I[sd + 'LowerLeg'], I[sd + 'Foot']; fx = qrot(gq[sd], np.array([1., 0, 0])); X = gf(_nrm((bx * .5 + fx * .5) * [1, .3, 1]), 3., axis=0, mode='nearest'); p = P[:, a]; w = t[sd] - p; d = np.linalg.norm(w, axis=1, keepdims=True); u = w / np.maximum(d, 1e-9); mxd = (l1 + l2) * .9992; sm = .010 * (l1 + l2); dm = np.where(d > mxd - sm, mxd - sm * np.exp(-(d - mxd + sm) / sm), d); dm = np.maximum(dm, abs(l1 - l2) * 1.05 + 1e-4); k = _nrm(np.cross(u, X)); H = np.cross(k, u); x = (l1 ** 2 - l2 ** 2 + dm ** 2) / (2 * dm); h = np.sqrt(np.maximum(l1 ** 2 - x ** 2, 0)); j = p + u * x + k * h; q = p + u * dm
        for i, o, v in ((a, b, _nrm(j - p)), (b, c, _nrm(q - j))): d0 = e.off[o] / np.linalg.norm(e.off[o]); x0 = np.array([1., 0, 0]); x0 = x0 - d0 * (x0 @ d0); x0 /= np.linalg.norm(x0); G[:, i] = matq(_frente(H, v) @ _frente(x0, d0).T)
        G[:, c] = gq[sd]; G[:, I[sd + 'Toes']] = gq[sd]
    return G, raiz
# ---------------------------------------------------------------- acabamento
def trava_pes(B, c, tol=.030, chao=.013, passo=.18, sobe_ponta=17., rapido=.40, folga=.014, morto=2.5):
    """o pé rola no chão como o de gente: encosta o calcanhar, assenta, e sai pela ponta. O ponto de apoio não anda nem um milímetro.
    Quando o corpo sai do lugar, o pé dá um passinho em vez de escorregar; no ar, ele nunca raspa o chão"""
    E = B.esq; G, P = E.fk(c.q, c.raiz, getattr(c, 'estica', None)); F = len(c); h = int(passo * FPS); tt, gg = {}, {}; X = np.array([1., 0, 0]); Y = np.array([0, 1., 0]); cal, pon = E.sola; yq = lambda a: eixo(np.broadcast_to(Y, (len(a), 3)), a); xq = lambda a: eixo(np.broadcast_to(X, (len(a), 3)), -a); em = lambda q, p: qrot(q, np.broadcast_to(p, (len(q), 3)))
    for sd, sg in LADOS:
        i = I[sd + 'Foot']; q0 = G[:, i]; t = P[:, i].copy(); f, lx = em(q0, [0, 0, 1.]), em(q0, [1., 0, 0]); yaw = np.unwrap(np.arctan2(-lx[:, 2], lx[:, 0])); pit = np.arctan2(f[:, 1], f[:, 0] * np.sin(yaw) + f[:, 2] * np.cos(yaw)); rol = qmul(qinv(qmul(yq(yaw), xq(pit))), q0); mx = math.radians(sobe_ponta); hp = t + em(q0, cal); p2 = np.where(pit > 0, mx * np.tanh(pit / mx), pit); gq = qmul(qmul(yq(yaw), xq(p2)), rol); t = hp - em(gq, cal)
        H, T = t + em(gq, cal), t + em(gq, pon); lo = np.minimum(H[:, 1], T[:, 1]); t[:, 1] += np.maximum(-lo, 0); H[:, 1] += np.maximum(-lo, 0); T[:, 1] += np.maximum(-lo, 0); vel = lambda p: np.linalg.norm(np.gradient(gf(p[:, [0, 2]], 1.5, axis=0, mode='nearest'), axis=0), axis=1) * FPS
        on = ((H[:, 1] < chao) & (vel(H) < rapido)) | ((T[:, 1] < chao) & (vel(T) < rapido)); on = binary_opening(binary_closing(np.pad(on, 6, mode='edge'), np.ones(5)), np.ones(5))[6:-6]
        # onde o pé estaria se estivesse chapado: o calcanhar ou a ponta, o que estiver no chão, dá a posição
        fl = np.stack([np.sin(yaw), np.cos(yaw)], 1); w = suav((np.degrees(p2) + 3) / 6)[:, None]; base = (H[:, [0, 2]] - fl * cal[2]) * w + (T[:, [0, 2]] - fl * pon[2]) * (1 - w); ps = gf(base, 1.5, axis=0, mode='nearest'); anc = []; ids = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
        for u, z in zip(ids[::2], ids[1::2]):
            k = u
            if z - u < .9 * FPS and np.linalg.norm(np.ptp(ps[u:z], axis=0)) < .17: anc.append([k, z]); continue  # apoio curto de caminhada: um ponto só
            while k < z:
                far = np.flatnonzero(np.linalg.norm(ps[k:z] - ps[k], axis=1) > tol)
                if not len(far): anc.append([k, z]); break
                j = k + int(far[0]); e = max(k + 1, j - h); anc.append([k, e]); k = min(z, j + h)
                if z - k < 4: break
        an = []
        for u, z in anc:
            p, y = np.median(ps[u:z], 0), float(np.median(yaw[u:z]))
            if an and np.linalg.norm(p - an[-1][2]) < .014 and u - an[-1][1] < .5 * FPS and lo[an[-1][1]:u].max(initial=0) < .02: a0 = an[-1]; n0, n1 = a0[1] - a0[0], z - u; an[-1] = [a0[0], z, (a0[2] * n0 + p * n1) / (n0 + n1), (a0[3] * n0 + y * n1) / (n0 + n1)]
            else: an.append([u, z, p, y])
        if not an: tt[sd], gg[sd] = t, gq; continue
        # apoio: gira em volta do calcanhar (ponta no ar) ou da ponta (calcanhar no ar)
        dead = math.radians(morto); ps_ = np.sign(p2) * np.maximum(np.abs(p2) - dead, 0); off = np.zeros((F, 3)); oy = np.zeros(F); op = np.zeros(F); kr = np.ones(F)
        for u, z, p, y in an:
            n = z - u; q = qmul(yq(np.full(n, y)), xq(ps_[u:z])); fd = np.array([math.sin(y), 0, math.cos(y)]); g0 = np.array([p[0], 0, p[1]]); tg = np.where((ps_[u:z] >= 0)[:, None], g0 + fd * cal[2] - em(q, cal), g0 + fd * pon[2] - em(q, pon)); off[u:z] = tg - t[u:z]; oy[u:z] = y - yaw[u:z]; op[u:z] = ps_[u:z] - p2[u:z]; kr[u:z] = 0
        a0, a1 = an[0][0], an[-1][1]
        for x in (off, oy, op, kr): x[:a0] = x[a0]; x[a1:] = x[a1 - 1]
        cl = np.zeros(F); jn = np.zeros(F)
        for (u0, z0, _, _), (u1, z1, _, _) in zip(an[:-1], an[1:]):
            n = u1 - z0; r = (np.arange(n) + 1) / (n + 1); s = suav(r)
            for x in (off, oy, op): s_ = s.reshape((-1,) + (1,) * (x.ndim - 1)); x[z0:u1] = x[z0 - 1] * (1 - s_) + x[u1] * s_
            kr[z0:u1] = np.sin(np.pi * r); d = np.linalg.norm(ps[min(u1, F - 1)] - ps[z0 - 1]); cl[z0:u1] = min(folga * 1.6, .35 * d + .004) * np.sin(np.pi * r ** 1.1) ** 1.6; jn[z0:u1] = 1
        jn[:a0] = suav((a0 - np.arange(a0)) / 6); jn[a1:] = suav((np.arange(F - a1) + 1) / 6)
        if a0 > 0: cl[:a0] = folga * np.sin(np.pi * np.clip((np.arange(a0) + a0 * .6) / (a0 * 1.6), 0, 1)) ** .7
        if a1 < F: n = F - a1; cl[a1:] = folga * np.sin(np.pi * np.clip((np.arange(n) + 1) / (n * 1.6), 0, 1)) ** .7
        t = t + off; yw, pt = yaw + oy, p2 + op; seg = [(z0, u1) for (_, z0, _, _), (u1, _, _, _) in zip(an[:-1], an[1:])]
        for z0, u1 in seg:  # chega e sai do chão sem tranco: a velocidade do pé no ar casa com a do apoio nas duas pontas
            n = u1 - z0 + 1; r = (np.arange(n + 1)) / n; f0, f1 = r ** 3 - 2 * r ** 2 + r, r ** 3 - r ** 2; w = slice(z0 - 1, u1 + 1)
            for x in (t, yw, pt):
                v0 = x[z0 - 1] - x[max(z0 - 2, 0)]; v1 = x[min(u1 + 1, F - 1)] - x[u1]; m = min(3, n); a0_ = (x[z0 - 1 + m] - x[z0 - 1]) / m; a1_ = (x[u1] - x[u1 - m]) / m; sh = (-1,) + (1,) * (x.ndim - 1); x[w] = x[w] + ((v0 - a0_) * n) * f0.reshape(sh) + ((v1 - a1_) * n) * f1.reshape(sh)
        gq = qmul(qmul(yq(yw), xq(pt)), slerp(np.broadcast_to([1., 0, 0, 0], (F, 4)), rol, np.clip(kr, 0, 1))); lo = np.minimum((t + em(gq, cal))[:, 1], (t + em(gq, pon))[:, 1]); t[:, 1] += gf(np.maximum(cl - lo, 0), 1.6, mode='nearest') * jn + np.maximum(-lo, 0) * (kr == 0); tt[sd], gg[sd] = t, gq
    for sd in tt: tt[sd] = gf(tt[sd], .8, axis=0, mode='nearest'); gg[sd] = qn(gf(continuo(gg[sd]), .8, axis=0, mode='nearest'))
    G, raiz = pernas(E, G, P, c.raiz, tt, gg); return _com(c, E.locais(G), raiz)
def ponta_do_pe(B, c):
    """no fim do passo o calcanhar sobe e os dedos ficam no chão"""
    E = B.esq; G, P = E.fk(c.q, c.raiz, getattr(c, 'estica', None))
    for sd in ('left', 'right'):
        f = qrot(G[:, I[sd + 'Foot']], np.array([0, 0, 1.])); inc = np.degrees(np.arcsin(np.clip(-f[:, 1], -1, 1))); tp = P[:, I[sd + 'Toes']][:, 1]; k = np.clip(inc, 0, 55) * suav((.075 - tp) / .04); G[:, I[sd + 'Toes']] = qmul(G[:, I[sd + 'Foot']], eixo(np.array([1., 0, 0]), -np.radians(k)))
    return _com(c, E.locais(G))
def alisa(c, bracos=2.0, tronco=1.5, cabeca=2.6):
    q = continuo(c.q)
    for sd in ('left', 'right'):
        for o in ('Shoulder', 'UpperArm', 'LowerArm', 'Hand'): i = I[sd + o]; q[:, i] = qn(gf(q[:, i], bracos, axis=0, mode='nearest'))
    for o, s in (('spine', tronco), ('chest', tronco), ('upperChest', tronco), ('neck', cabeca), ('head', cabeca)): i = I[o]; q[:, i] = qn(gf(q[:, i], s, axis=0, mode='nearest'))
    return _com(c, q)
def amacia(c, lim=100., voltas=3, juntas=('Shoulder', 'UpperArm', 'LowerArm', 'Hand')):
    """tranco de braço (mudança brusca de velocidade em um quadro) é alisado só onde acontece; o resto do gesto fica como o ator fez"""
    q = continuo(c.q)
    for _ in range(voltas):
        for sd, _s in LADOS:
            for o in juntas:
                i = I[sd + o]; x = q[:, i]; v = np.degrees(2 * np.arccos(np.clip(np.abs((x[1:] * x[:-1]).sum(1)), -1, 1))) * FPS; a = np.zeros(len(x)); a[1:-1] = np.abs(np.diff(v)); m = np.clip((a - lim * .7) / (lim * .5), 0, 1)
                if m.max() <= 0: continue
                m = np.clip(gf(np.maximum.reduce([np.roll(m, k) for k in range(-4, 5)]), 2.5, mode='nearest') * 1.3, 0, 1); q[:, i] = slerp(x, qn(gf(x, 5., axis=0, mode='nearest')), m)
    return _com(c, q)
def rosto_livre(B, c, forca=.95, folga=.050):
    """braço curto e cabeça grande: quando a captura leva a mão para a frente do rosto ou para cima da orelha, ela abre para o lado (ou desce). O gesto precisa ser lido na silhueta"""
    e = B.esq; G, P = e.fk(c.q, c.raiz, getattr(c, 'estica', None)); F = len(c); hy = e.cab0[1]; ce, r = B.volume_cabeca; o = B.cab.r['olho'][1]; yc = (.745 + o) / 2 - .02 - hy; ry = (o - .745) / 2 + .105; rx = r[0] / 1.08 + .040 + folga
    for sd, sg in LADOS: h = P[:, I[sd + 'Hand']] + qrot(G[:, I[sd + 'Hand']], np.broadcast_to([sg * .055, 0, 0], (F, 3))); l = qrot(qinv(G[:, 5]), h - P[:, 5]); fr = suav((l[:, 2] + .10) / .10); u, v = l[:, 0] / rx, (l[:, 1] - yc) / ry; dd = np.hypot(u, v); w = fr * suav((1.02 - dd) / .22) * forca; du, dv = u + sg * .25, np.where(v > 0, v * .45, v); n = np.maximum(np.hypot(du, dv), 1e-6); alvo = l.copy(); alvo[:, 0] = du / n * rx; alvo[:, 1] = yc + dv / n * ry; nl = l + (alvo - l) * w[:, None]; mv = gf(qrot(G[:, 5], nl - l), 4.0, axis=0, mode='nearest'); A.ik2(G, P, e, sd + 'UpperArm', sd + 'LowerArm', sd + 'Hand', P[:, I[sd + 'Hand']] + mv)
    return _com(c, e.locais(G))
def apruma(B, c, k=.55, maxg=14.):
    """cabeça grande tomba feio: tira parte do tombo lateral"""
    e = B.esq; G, P = e.fk(c.q, c.raiz, getattr(c, 'estica', None)); f = qrot(G[:, 5], np.array([0, 0, 1.])); u = qrot(G[:, 5], np.array([0, 1., 0])); up = _nrm(np.array([0, 1., 0]) - f * f[:, 1:2]); a = np.arctan2((np.cross(up, u) * f).sum(1), (up * u).sum(1)); lim = math.radians(maxg); a2 = lim * np.tanh(a * k / lim); G[:, 5] = qn(qmul(eixo(f, gf(a2 - a, 2., mode='nearest')), G[:, 5])); return _com(c, e.locais(G))
def reparte_giro(c, k=.5):
    """metade do giro da mão vai para o antebraço: rádio e ulna giram juntos, o punho não torce sozinho"""
    q = c.q.copy(); F = len(q)
    for sd, sg in LADOS: a, b = I[sd + 'LowerArm'], I[sd + 'Hand']; h = q[:, b]; ax = np.array([sg, 0, 0]); tw = np.arctan2((h[:, 1:] * ax).sum(1), h[:, 0]) * 2; tw = (tw + np.pi) % (2 * np.pi) - np.pi; tw = gf(np.unwrap(tw), 1.5, mode='nearest') * k; T = eixo(np.broadcast_to(ax, (F, 3)), tw); q[:, a] = qmul(q[:, a], T); q[:, b] = qmul(qinv(T), h)
    return _com(c, q)
def limita(B, c):
    """cotovelo, tornozelo e punho não passam do limite de cena"""
    from esqueleto import CENA
    e = B.esq; q = c.q.copy(); F = len(q); Pq = e.fk(c.q, c.raiz, getattr(c, 'estica', None))[1]
    for sd, sg in LADOS:
        for o, d0, mx in (('LowerArm', np.array([sg, 0, 0]), CENA['cotovelo']),): i = I[sd + o]; d = qrot(q[:, i], np.broadcast_to(d0, (F, 3))); a = np.degrees(np.arccos(np.clip((d * d0).sum(1), -1, 1))); x = np.maximum(a - mx, 0); ax = _nrm(np.cross(d, np.broadcast_to(d0, d.shape))); q[:, i] = qmul(eixo(ax, np.radians(gf(x, 2., mode='nearest'))), q[:, i])
        # tornozelo: no ar a ponta do pé cai em vez de ficar puxada para a canela
        i = I[sd + 'Foot']; y = Pq[:, i, 1]; ar = suav((y - e.tz - .008) / .022); an = 2 * np.degrees(np.arctan2(q[:, i, 1], q[:, i, 0])); an = (an + 180) % 360 - 180; x = np.maximum(-an - CENA['pe_no_ar'], 0) * ar; q[:, i] = qmul(q[:, i], eixo(np.broadcast_to([1., 0, 0], (F, 3)), np.radians(gf(x, 2.5, mode='nearest'))))
        # punho: até CENA['punho'] graus sem quebrar; o que passa volta para o antebraço
        i = I[sd + 'Hand']; d0 = np.array([sg, 0, 0]); d = qrot(q[:, i], np.broadcast_to(d0, (F, 3))); a = np.degrees(np.arccos(np.clip((d * d0).sum(1), -1, 1))); mx = CENA['punho']; x = np.maximum(a - np.where(a > mx * .7, mx * .7 + mx * .3 * np.tanh((a - mx * .7) / (mx * .3)), a), 0); ax = _nrm(np.cross(d, np.broadcast_to(d0, d.shape))); q[:, i] = qmul(eixo(ax, np.radians(gf(x, 2., mode='nearest'))), q[:, i])
    return _com(c, q)
def vida(B, c, seed=1, resp=1., peso=1.):
    """ninguém fica parado: respiração (12 a 16 por minuto) no peito e nos ombros e balanço lento do peso"""
    F = len(c); t = np.arange(F) / FPS; r = np.random.RandomState(seed); f = r.uniform(.21, .27); fa = r.uniform(0, 6.28); w = 2 * np.pi * f * t + fa; s = np.sin(w) + .22 * np.sin(2 * w + .6); X = np.array([1., 0, 0]); Z = np.array([0, 0, 1.]); o = dict(chest=eixo(np.broadcast_to(X, (F, 3)), np.radians(-.7 * s * resp)), upperChest=eixo(np.broadcast_to(X, (F, 3)), np.radians(-.8 * s * resp)), neck=eixo(np.broadcast_to(X, (F, 3)), np.radians(.9 * s * resp)))
    for sd, sg in LADOS: o[sd + 'Shoulder'] = eixo(np.broadcast_to(Z, (F, 3)), np.radians(sg * 1.3 * s * resp))
    c = soma(c, o); sw = np.stack([np.sin(2 * np.pi * .13 * t + fa * 1.7) * .0050 + np.sin(2 * np.pi * .31 * t + fa) * .0014, .0012 * s, np.sin(2 * np.pi * .19 * t + fa * .6) * .0028], 1) * peso; e = B.esq; G, P = e.fk(c.q, c.raiz, getattr(c, 'estica', None)); pe = {sd: P[:, I[sd + 'Foot']].copy() for sd in ('left', 'right')}; gp = {sd: G[:, I[sd + 'Foot']].copy() for sd in pe}; raiz = c.raiz + sw; G, P = e.fk(c.q, raiz)
    G, raiz = pernas(e, G, P, raiz, pe, gp); return _com(c, e.locais(G), raiz)
def solta_maos(B, c, poupa=None, voltas=3, passo=4, limite=.0025, teto=.05):
    """mão nenhuma entra na manga do outro braço, no corpo da roupa, na gola, no rosto ou no cabelo, e a boca da manga não entra no casaco: mede na malha vestida, de `passo` em `passo` quadros, e afasta o punho só onde precisa, sem tranco.
    poupa = {lado: peso (F)} de quem está encaixado de propósito (braços cruzados): ali a mão volta para o lugar aos poucos"""
    import toque as Tq
    from scipy.ndimage import maximum_filter1d as mx
    F = len(c); q = np.unique(np.r_[np.arange(0, F, passo), F - 1]); T = np.arange(F); G0, P0 = B.esq.fk(c.q, c.raiz, getattr(c, 'estica', None)); U = {sd: np.zeros((F, 3)) for sd, _s in LADOS}; pos = {sd: P0[:, I[sd + 'Hand']] for sd in U}; gir = {sd: G0[:, I[sd + 'Hand']] for sd in U}
    def poe(U):
        e = B.esq; G, P = G0.copy(), P0.copy(); es = getattr(c, 'estica', None) or {}
        for sd in U:  # o cotovelo continua apontando para onde o ator apontou: sem desvio, a pose é a mesma
            if np.abs(U[sd]).max() > 1e-4: a, b, h = (I[sd + o] for o in ('UpperArm', 'LowerArm', 'Hand')); A.ik2(G, P, e, sd + 'UpperArm', sd + 'LowerArm', sd + 'Hand', pos[sd] + U[sd], np.ones(F), polo=_nrm(P0[:, b] - (P0[:, a] + P0[:, h]) / 2), estica=es.get(sd, 1.)); G[:, h] = gir[sd]
        return _com(c, e.locais(G))
    x = c; ativo = np.ones(len(q), bool)
    for _ in range(voltas):
        D = {sd: np.zeros((len(q), 3)) for sd in U}
        for k, f in enumerate(q):
            if not ativo[k]: continue
            if poupa is not None and min(float(poupa[sd][f]) for sd in U) > .995: continue
            p, n = Tq.malha(B, x, int(f)); m = (Tq.maos(B, p, n), Tq.mao_cabeca(B, p, n), Tq.boca_manga(B, p, n))
            for sd in U:
                for fu, d, nn in (q_[sd] for q_ in m):
                    if fu > limite: D[sd][k] += _nrm((nn * np.maximum(-d, 0)[:, None]).sum(0) + 1e-9) * min(fu - limite * .4, teto)
        if max(np.abs(v).max() for v in D.values()) < limite * .5: break
        for sd in U:
            if np.abs(D[sd]).max() < 1e-4: continue
            u = gf(D[sd], 1.2, axis=0, mode='nearest'); m_ = np.stack([np.interp(T, q, u[:, i]) for i in range(3)], 1); t = gf(np.interp(T, q, mx(np.linalg.norm(D[sd], axis=1), 3)), 4., mode='nearest'); U[sd] = U[sd] + _nrm(m_) * t[:, None] * (np.linalg.norm(m_, axis=1, keepdims=True) > 1e-5)
        x = poe(U); ativo = mx(np.max([np.abs(v).max(1) for v in D.values()], axis=0), 9) > 0  # na volta seguinte só interessa a vizinhança de onde houve contato
    return x if poupa is None else poe({sd: U[sd] * (1 - poupa[sd])[:, None] for sd in U})
def acaba(B, c, pes=True, s=2.0, livre=True, seed=1, respira=1., peso=1.):
    """último passe: pés plantados, braço fora do corpo, giro repartido, vida e juntas dentro do limite"""
    if pes: c = trava_pes(B, c)
    if livre: c = rosto_livre(B, c)
    c = reparte_giro(alisa(apruma(B, limpar(B, c)), s)); c = vida(B, c, seed, respira, peso); return ponta_do_pe(B, amacia(limita(B, solta_maos(B, c))))

# ---------------------------------------------------------------- posturas feitas à mão
def parado(B, dur, pos=(0, 0), vira=0., pes=20., afasta=1.04):
    """em pé, relaxado, pés abertos como nas imagens"""
    e = B.esq; F = int(dur * FPS) + 2; q = np.zeros((F, 22, 4)); q[..., 0] = 1; g = eixo(np.array([0, 1., 0]), math.radians(vira)); q[:, 0] = g; raiz = np.tile(e.pos[0], (F, 1)) + [pos[0], -.004, pos[1]]; G, P = e.fk(q, raiz)
    tt = {sd: np.broadcast_to(np.array([pos[0], 0, pos[1]]) + qrot(g, np.array([sg * e.largura * afasta, 0, e.pos[I['leftFoot']][2]])) + [0, e.tz, 0], (F, 3)) for sd, sg in LADOS}; gg = {sd: np.broadcast_to(qmul(g, eixo(np.array([0, 1., 0]), math.radians(sg * pes))), (F, 4)) for sd, sg in LADOS}; G, raiz = pernas(e, G, P, raiz, tt, gg)
    c = Clip(continuo(e.locais(G)), raiz, FPS); c.dedos = np.repeat(pose_mao('relaxado')[None], F, 0)
    for sd, sg in LADOS: c = mao(B, c, sd, no_peito(B, c, (sg * (B.tronco[0] + .060), -.300, .030)), 1., cot=(sg * .9, -.2, -.6), orient=orienta((sg * .10, -1., .10), (-sg, 0, -.15), sd, peito(B, c)))
    return c
def acena(B, c, lado, w, camera=None, vezes=2.2, abre=17., alto=.105, folga=.016):
    """tchau: mão aberta ao lado do rosto, palma para a câmera, e o antebraço balança `vezes` por segundo. w (F) = peso no tempo; camera = ponto ou função do tempo, já dividido por B.escala.
    folga = ar que sobra entre a mão e a orelha, o cabelo ou o brinco no ponto mais perto do balanço (medido na malha: se faltar, o cotovelo abre)"""
    import toque as Tq
    e = B.esq; F = len(c); T = np.arange(F) / FPS; w = np.broadcast_to(np.asarray(w, float), (F,)); sg = 1. if lado == 'left' else -1.; G, P = e.fk(c.q, c.raiz, getattr(c, 'estica', None)); ce, r = B.volume_cabeca; pt = np.array([camera(t) for t in T], float) if callable(camera) else np.broadcast_to(np.asarray(camera if camera is not None else P[:, 5] + qrot(G[:, 3], np.array([0, .1, 2.])), float), (F, 3))
    a, b, h = (I[lado + o] for o in ('UpperArm', 'LowerArm', 'Hand')); m = np.maximum.accumulate(w > .80); fase = np.cumsum(m) / FPS; bal = suav(fase / .30) * suav((w - .75) / .25); th = np.radians(abre) * np.sin(2 * np.pi * vezes * fase) * bal; lx = _nrm(qrot(G[:, 3], np.array([sg, 0, 0])) * [1, 0, 1]); fr = _nrm(qrot(G[:, 3], np.array([0, 0, 1.])) * [1, 0, 1]); up = np.array([0, 1., 0])
    arco = (lx * .10 + fr * .13) * (np.sin(np.pi * np.clip(w, 0, 1)) ** 1.0)[:, None]  # a mão sobe em curva, por fora e pela frente, em vez de cortar caminho pelo ombro
    polo = _nrm(P[:, b] - (P[:, a] + P[:, h]) / 2) * (1 - w)[:, None] + _nrm(lx * .75 - up * .65 - fr * .15) * w[:, None]; ded = _nrm(up + lx * (np.tan(th) + .10)[:, None]); x = 0.
    for _ in range(4):
        q = P[:, 5] + lx * (r[0] / 1.08 + .070 + x) + up * (alto - .45 * x) + fr * (.085 + .25 * x) + lx * (.075 * np.sin(th))[:, None]; pos = P[:, h] * (1 - w)[:, None] + q * w[:, None] + arco; G2, P2 = G.copy(), P.copy(); A.ik2(G2, P2, e, lado + 'UpperArm', lado + 'LowerArm', lado + 'Hand', pos, np.ones(F), polo=polo, estica=(getattr(c, 'estica', None) or {}).get(lado, 1.)); G2[:, h] = slerp(G[:, h], orienta(ded, _nrm(pt - q), lado), w); o = _com(c, e.locais(G2)); o.dedos = mistura_mao(c.dedos, lado, 'aberto', w); o = amacia(limita(B, reparte_giro(o, .4))); k = np.flatnonzero(w > .9)
        if not len(k): break
        k = k[np.argsort(th[k])[:max(len(k) // 6, 1)]][::3]; falta = folga - min(Tq.folga_cabeca(B, *Tq.malha(B, o, int(f)), lado) for f in k[:6])  # os quadros em que a mão está mais perto do rosto
        if falta < .002 or x > .09: break
        x += falta * 1.15
    return o

CRUZA = dict(dir=(.056, -.098, .022), esq=(-.070, -.104, .010), giro_dir=((.96, .24, -.06), (-.05, .05, -1.)), giro_esq=((-.45, .0, -.89), (.89, .04, -.45)), dedos_dir='pousada', dedos_esq='encaixa', cot_dir=(-1., -.36, -.20), cot_esq=(.90, -.45, .50))
BRACO_FINO = dict(cot_esq=(1., -.36, -.20), esq=(-.052, -.100, .020), giro_esq=((-.94, .10, -.30), (.30, -.04, -.94)), dedos_esq='descansa')  # manga curta: a mão não tem onde se encaixar, então descansa em cima do outro braço
def _mede_cruza(B, estica, voltas=7):
    """acerta a pose no corpo e na roupa de cada boneco, medindo na malha: a mão direita encosta na manga sem afundar; a esquerda se encaixa na dobra do outro braço
    até sumirem os dedos (ou descansa em cima, se o braço for fino). Faz uma vez só por boneco"""
    import toque as Tq
    if getattr(B, '_cruza', None) and B._cruza[0] == estica: return B._cruza[1]
    S = Tq.partes(B); fino = B.manga[1] < .045; k = {**CRUZA, **(BRACO_FINO if fino else {})}; k = {n: np.array(v, float) + [0, getattr(B, 'cruza_desce', (0., 0.))[n == 'esq'], 0] if n in ('dir', 'esq') else v for n, v in k.items()}; teto = k['dir'][1] + .014; c0 = parado(B, .05); on = {'right': np.concatenate([S['alto_left'], S['sobre'], S['tronco']]), 'left': np.concatenate([S['right'], S['sobre'], S['tronco']])}
    for _ in range(voltas):
        c = _cruza(B, c0, np.ones(len(c0)), 0., estica, k); p, n = Tq.malha(B, c, 0); R = qmat(peito(B, c)[0])
        for sd, nm in (('right', 'dir'), ('left', 'esq')):
            if sd == 'right' or fino:  # descansa: os dedos ficam encostados no pano; o mindinho da mão direita pode sumir atrás do antebraço que passa na frente
                v = S['dedos_' + sd]; d, nn = Tq.distancia(p, n, v, on[sd]); q = float(np.percentile(d, 2 if fino else 11)); nb = _nrm(nn[d < q + .008].sum(0) @ R * [.3, 1, 1] + [0, 0, .3]); k[nm] = k[nm] + nb * np.clip(-.001 - q, -.02, .02) * .9
                if not fino: k[nm][1] = min(k[nm][1], teto)
            else:  # encaixa: o punho passa por cima da manga, encostado nela, e a mão mergulha na dobra do braço
                G, P = B.esq.fk(c.q[:1], c.raiz[:1], {s_: e[:1] for s_, e in c.estica.items()}); q = float(Tq.ponto(p, n, P[0, I['leftHand']], S['right'])); k[nm][2] += np.clip(B.punho * .55 - q, -.03, .03) * .8
    B._cruza = (estica, k); return k
def _cruza(B, c, w, folga, estica, k):
    """o braço direito (o de dentro) chega primeiro; o esquerdo vem pela frente e só então assenta. Para descruzar, a ordem se inverte sozinha"""
    rx, rz = B.tronco; ro, rc, rp = B.manga; r = peito(B, c); W = dict(right=1 - (1 - w) ** 1.35, left=w ** 1.6); c = _com(c, c.q.copy()); c.estica = {sd: 1 + estica * W[sd] for sd in W}; z = rz + rc * .45 + folga
    alvo = dict(right=np.array(k['dir']) + [0, 0, z], left=np.array(k['esq']) + [0, 0, z + 1.05 * rp]); mao_ = dict(right=orienta(*k['giro_dir'], 'right', r), left=orienta(*k['giro_esq'], 'left', r))
    for sd, frente in (('right', .10), ('left', .15)): x = W[sd]; arco = frente * suav(x * 2.6) * (1 - x ** 2.5); c = mao(B, c, sd, no_peito(B, c, alvo[sd] + np.stack([0 * x, 0 * x, arco], 1)), x, cot=k['cot_dir' if sd == 'right' else 'cot_esq'], orient=mao_[sd])
    c.dedos = mistura_mao(mistura_mao(c.dedos, 'left', k['dedos_esq'], W['left']), 'right', k['dedos_dir'], W['right']); c = limita(B, reparte_giro(c, .35)); c.encaixe = {sd: gf(suav((W[sd] - .82) / .18), 6., mode='nearest') if len(c) > 6 else suav((W[sd] - .82) / .18) for sd in W}; return c
def cruza_bracos(B, c, w, folga=0., estica=.35, onde=None):
    """braços cruzados como nas imagens do TiCo e da Polly: cotovelos baixos ao lado do corpo, o antebraço esquerdo na frente tapando o punho direito,
    a mão esquerda encaixada na dobra do outro braço e a direita aberta, descansando em cima da manga.
    O boneco tem braço curto: ele cresce até `estica` só nesta pose, por baixo da manga. onde = troca medidas de CRUZA (sem isso, a pose se mede sozinha em cada boneco)"""
    d = c.dedos; c = _cruza(B, c, np.broadcast_to(np.asarray(w, float), (len(c),)), folga, estica, {**_mede_cruza(B, estica), **(onde or {})}); e = c.encaixe
    if len(c) > 6 and min(x.min() for x in e.values()) < .9: c = limita(B, solta_maos(B, c, poupa=e))
    c.encaixe = e; return c
