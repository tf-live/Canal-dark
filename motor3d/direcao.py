"""Direcao: atores (movimento, olhar, boca, expressao), camera, objetos e filmagem."""
import numpy as np, cv2, math, subprocess, time, ctypes as CT
from scipy.ndimage import gaussian_filter1d as gf
import motor as m, anim as A, costura as K
from anim import I, qmul, qinv, qrot, eixo, entre, slerp, qn, qmat, matq
m.L.r_compoe.argtypes = [CT.c_void_p] * 4 + [CT.c_float] * 6 + [CT.c_void_p, CT.c_float, CT.c_void_p]
FPS = 60
ANIME = dict(liga=0, traco=2.3, tinta=(1., .60, 1.3, 1.), pintura=(4, 0.), sat=1.14, exp=1.03, brilho=.22, vin=.10)  # visual de desenho: ligar com direcao.ANIME['liga'] = 1
def yaw_de(q): f = qrot(q, np.array([0, 0, 1.])); return np.arctan2(f[..., 0], f[..., 2])
def acelera(c, v):
    """muda a velocidade do clipe"""
    if v == 1: return c
    n = int((len(c) - 1) / v) + 1; t = np.arange(n) * v; i = np.minimum(t.astype(int), len(c) - 2); f = t - i; return A.Clip(slerp(c.q[i], c.q[i + 1], f), c.raiz[i] * (1 - f)[:, None] + c.raiz[i + 1] * f[:, None], FPS)
def parado(c, dur):
    """segura o ultimo quadro"""
    n = int(dur * FPS); return A.Clip(np.concatenate([c.q, np.repeat(c.q[-1:], n, 0)]), np.concatenate([c.raiz, np.repeat(c.raiz[-1:], n, 0)]), FPS)
def vaivem(c, dur):
    """estica um clipe curto indo e voltando, com as pontas suaves"""
    n = int(dur * FPS) + 1; L = len(c) - 1; t = np.arange(n) / L; k = np.abs(((t + 1) % 2) - 1) if False else (1 - np.cos(np.pi * t)) / 2; x = k * L; i = np.minimum(x.astype(int), L - 1); f = x - i; return A.Clip(slerp(c.q[i], c.q[i + 1], f), c.raiz[i] * (1 - f)[:, None] + c.raiz[i + 1] * f[:, None], FPS)
def _trecho(n, B, a, b, k):
    """captura (CMU pelo numero, ou biblioteca de atores 'rb:nome' / 'ov:nome') -> clipe com os dedos junto"""
    if isinstance(n, A.Clip): k.pop('espelha', None); r = A.Clip(n.q.copy(), n.raiz.copy(), FPS); r.dedos = None if getattr(n, 'dedos', None) is None else n.dedos.copy(); return r
    if ':' in n:
        import captura as Cp
        R = Cp.pega(n); R = Cp.espelha(R) if k.pop('espelha', False) else R; k.setdefault('cabeca', .30); c = A.levar(R, B.esq, a, b, FPS, **k); i = int(a * FPS); c.dedos = R['dedos'][i:i + len(c)].astype(float)
    else: k.pop('espelha', None); c = A.levar(n, B.esq, a, b, FPS, **k); c.dedos = None
    return c
def _dd(c):
    if getattr(c, 'dedos', None) is None:
        import captura as Cp
        return np.repeat(Cp.pose_mao('relaxado')[None], len(c), 0)
    return c.dedos
def _estica_d(d, n, L=None):
    x = np.linspace(0, len(d) - 1, n) if L is None else np.clip(L, 0, len(d) - 1); i = np.minimum(x.astype(int), len(d) - 2); f = (x - i)[:, None, None]; return d[i] * (1 - f) + d[i + 1] * f
def sequencia(B, partes, pos=(0, 0), vira=0., fade=.4, limpa=True, no_lugar=0.):
    """emenda trechos de captura: (nome, a, b, opcoes). Cada um comeca onde o anterior parou, na mesma direcao. O clipe sai com .dedos (F, 2, 25)."""
    q = raiz = dd = None
    for i, x in enumerate(partes):
        n, a, b, *r = x; k = dict(r[0]) if r else {}; v = k.pop('vel', 1.); gi = k.pop('vira', None); fd = k.pop('fade', fade); est = k.pop('dura', None); rumo = k.pop('rumo', 0.); preso = k.pop('no_lugar', no_lugar); ritmo = k.pop('ritmo', None); c = _trecho(n, B, a, b, k); d = _dd(c)
        if ritmo is not None:  # casa o gesto com a fala: [(tempo no trecho, tempo na cena)]
            tn = np.arange(int(round(ritmo[-1][1] * FPS)) + 1) / FPS; xo = np.interp(tn, [z[1] for z in ritmo], [z[0] for z in ritmo]); xo = gf(xo, .10 * FPS, mode='nearest') * FPS; xo = np.clip(xo, 0, len(c) - 1.001); j = xo.astype(int); f = xo - j; d = _estica_d(d, 0, xo); c = A.Clip(slerp(c.q[j], c.q[np.minimum(j + 1, len(c) - 1)], f), c.raiz[j] * (1 - f)[:, None] + c.raiz[np.minimum(j + 1, len(c) - 1)] * f[:, None], FPS)
        if v != 1.: c = acelera(c, v); d = _estica_d(d, len(c))
        if preso: s = gf(c.raiz, .8 * FPS, axis=0, mode='nearest'); c.raiz[:, [0, 2]] -= (s - s[:1])[:, [0, 2]] * preso
        if rumo: yy = np.unwrap(yaw_de(c.q[:, 0])); sy = gf(yy, .5 * FPS, mode='nearest'); dg = eixo([0, 1, 0], -(sy - sy[0]) * rumo); c.q[:, 0] = qmul(dg, c.q[:, 0]); c.raiz[:, :] = np.concatenate([c.raiz[:1], c.raiz[:1] + np.cumsum(qrot(dg[1:], np.diff(c.raiz, axis=0)), 0)])
        if est: c = vaivem(c, est); d = _estica_d(d, 0, (1 - np.cos(np.pi * np.arange(len(c)) / max(len(d) - 1, 1))) / 2 * (len(d) - 1))
        if q is None:
            y0 = yaw_de(c.q[0, 0]); al = math.radians(vira) if gi is None else math.radians(gi); g = eixo([0, 1, 0], al - y0); q = c.q.copy(); q[:, 0] = qmul(np.broadcast_to(g, q[:, 0].shape), q[:, 0]); o = c.raiz[0] * [1, 0, 1]; raiz = qrot(g, c.raiz - o) + [pos[0], 0, pos[1]]; dd = d; continue
        h = max(2, int(fd * FPS)); h = min(h, len(q) - 1, len(c) - 1); y1 = yaw_de(q[-h, 0]) if gi is None else math.radians(gi); g = eixo([0, 1, 0], y1 - yaw_de(c.q[0, 0])); cq = c.q.copy(); cq[:, 0] = qmul(np.broadcast_to(g, cq[:, 0].shape), cq[:, 0]); cr = qrot(g, c.raiz - c.raiz[0] * [1, 0, 1]) + raiz[-h] * [1, 0, 1]; w = K.suav(np.linspace(0, 1, h)); mq = slerp(q[-h:], cq[:h], w); mr = raiz[-h:] * (1 - w)[:, None] + cr[:h] * w[:, None]; md = dd[-h:] * (1 - w)[:, None, None] + d[:h] * w[:, None, None]; q = np.concatenate([q[:-h], mq, cq[h:]]); raiz = np.concatenate([raiz[:-h], mr, cr[h:]]); dd = np.concatenate([dd[:-h], md, d[h:]])
    c = A.Clip(A.continuo(q), raiz, FPS); c = B.limpar(c) if limpa else c; c.dedos = dd; return c
def corta(c, dur, ini=0.):
    a = int(ini * FPS); n = int(round(dur * FPS)) + 2; d = _dd(c)[a:a + n]; c = A.Clip(c.q[a:a + n], c.raiz[a:a + n], FPS); c = parado(c, (n - len(c)) / FPS + .02) if len(c) < n else c; c.dedos = np.concatenate([d, np.repeat(d[-1:], len(c) - len(d), 0)]) if len(c) > len(d) else d[:len(c)]; return c

def olhar(B, c, alvo, peso=1., suave=.16, maxy=62, maxp=30, corpo=.0):
    """vira cabeca e pescoco para o alvo (funcao do tempo, em metros). Devolve o clipe e os olhos."""
    G, P = B.esq.fk(c.q, c.raiz); F = len(c); T = np.arange(F) / FPS; alv = np.array([alvo(t) for t in T], float) if callable(alvo) else np.broadcast_to(np.asarray(alvo, float), (F, 3)); w = np.array([peso(t) for t in T]) if callable(peso) else np.full(F, float(peso)); oc = P[:, 5] + qrot(G[:, 5], np.array([0, .10, .12])); d = alv - oc; d /= np.linalg.norm(d, axis=1, keepdims=True); f = qrot(G[:, 5], np.array([0, 0, 1.])); f = f / np.linalg.norm(f, axis=1, keepdims=True)
    # limites em relacao ao peito
    ch = yaw_de(G[:, 3]); dy = (np.arctan2(d[:, 0], d[:, 2]) - ch + np.pi) % (2 * np.pi) - np.pi; dp = np.arcsin(np.clip(d[:, 1], -1, 1)); dy = np.clip(dy, -math.radians(maxy), math.radians(maxy)); dp = np.clip(dp, -math.radians(maxp), math.radians(maxp)); dl = np.stack([np.sin(ch + dy) * np.cos(dp), np.sin(dp), np.cos(ch + dy) * np.cos(dp)], 1)
    q = entre(f, dl); ang = 2 * np.arccos(np.clip(q[:, 0], -1, 1)); ax = q[:, 1:] / np.maximum(np.linalg.norm(q[:, 1:], axis=1, keepdims=True), 1e-9); rv = ax * (ang * w)[:, None]; rv = gf(rv, suave * FPS, axis=0, mode='nearest'); an = np.linalg.norm(rv, axis=1); ax = rv / np.maximum(an[:, None], 1e-9)
    for n, k in ((4, .45), (5, 1.)): G[:, n] = qn(qmul(eixo(ax, an * k), G[:, n]))
    q2 = B.esq.locais(G); c2 = A.Clip(A.continuo(q2), c.raiz, FPS); l = qrot(qinv(G[:, 5]), d); ey = np.degrees(np.arctan2(l[:, 0], l[:, 2])); ep = np.degrees(np.arcsin(np.clip(l[:, 1], -1, 1))); return c2, (gf(np.clip(ey, -26, 26), 2.0), gf(np.clip(ep, -14, 14), 2.0))
def mao(B, c, lado, alvo, peso, cot=None, orient=None):
    """leva a mao a um ponto do mundo (funcao do quadro ou vetor F x 3), com peso no tempo; orient = quaternio global (F,4)"""
    G, P = B.esq.fk(c.q, c.raiz); F = len(c); t = np.broadcast_to(np.asarray(alvo, float), (F, 3)); w = np.broadcast_to(np.asarray(peso, float), (F,)); sg = 1 if lado == 'left' else -1; cot = (sg * .80, -.55, -.35) if cot is None else cot; A.ik2(G, P, B.esq, lado + 'UpperArm', lado + 'LowerArm', lado + 'Hand', t, w, polo=qrot(G[:, I['upperChest']], np.broadcast_to(np.asarray(cot, float), (F, 3))))
    if orient is not None: i = I[lado + 'Hand']; G[:, i] = slerp(G[:, i], np.broadcast_to(orient, (F, 4)), w)
    return A.Clip(A.continuo(B.esq.locais(G)), c.raiz, FPS)

def trava_pes(B, c, tol=.035, chao=.012, passo=.17):
    """pe no chao fica parado; quando o corpo sai do lugar o pe da um passinho em vez de escorregar"""
    from scipy.ndimage import binary_closing, binary_opening
    E = B.esq; G, P = E.fk(c.q, c.raiz); F = len(c); h = int(passo * FPS); lat = None
    for sd in ('left', 'right'):
        i = I[sd + 'Foot']; gf_ = G[:, i].copy(); t = P[:, i].copy(); y = np.min([t[:, 1] + qrot(gf_, np.broadcast_to(z, (F, 3)))[:, 1] for z in E.sola], 0); t[:, 1] += np.maximum(-y, 0); y = np.maximum(y, 0); on = binary_opening(binary_closing(np.pad(y < chao, 6, mode='edge'), np.ones(5)), np.ones(5))[6:-6]; xz = t[:, [0, 2]]; ps = gf(xz, 1.5, axis=0, mode='nearest'); anc = []  # (ini, fim, posicao)
        ids = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
        for u, v in zip(ids[::2], ids[1::2]):
            k = u
            while k < v:
                far = np.flatnonzero(np.linalg.norm(ps[k:v] - ps[k], axis=1) > tol)
                if not len(far): anc.append([k, v, np.median(ps[k:v], 0)]); break
                j = k + int(far[0]); e = max(k + 1, j - h); anc.append([k, e, np.median(ps[k:e], 0)]); k = min(v, j + h)
                if v - k < 4: break
        if not anc: continue
        # juntas muito perto viram uma so
        an = [anc[0]]
        for u, v, p in anc[1:]:
            q = an[-1]
            if np.linalg.norm(p - q[2]) < .012 and u - q[1] < .5 * FPS and y[q[1]:u].max(initial=0) < .02: an[-1] = [q[0], v, (q[2] * (q[1] - q[0]) + p * (v - u)) / (q[1] - q[0] + v - u)]
            else: an.append([u, v, p])
        off = np.zeros((F, 2)); arco = np.zeros(F)
        for u, v, p in an: off[u:v] = p - xz[u:v]
        off[:an[0][0]] = off[an[0][0]]; off[an[-1][1]:] = off[an[-1][1] - 1]
        for (u0, v0, p0), (u1, v1, p1) in zip(an[:-1], an[1:]):
            n = u1 - v0; s = K.suav((np.arange(n) + 1) / (n + 1)); off[v0:u1] = off[v0 - 1] * (1 - s)[:, None] + off[u1] * s[:, None]; dist = np.linalg.norm(p1 - p0); falta = max(0, min(.045, .35 * dist + .012) - y[v0:u1].max(initial=0)) if dist > .010 else 0; arco[v0:u1] = falta * np.sin(np.pi * (np.arange(n) + 1) / (n + 1))
        t[:, [0, 2]] += off; t[:, 1] += arco; A.ik2(G, P, E, sd + 'UpperLeg', sd + 'LowerLeg', sd + 'Foot', t); G[:, i] = gf_; G[:, I[sd + 'Toes']] = gf_
    return A.Clip(A.continuo(E.locais(G)), c.raiz, FPS)
def alisa_bracos(c, s=2.0, ossos=('Shoulder', 'UpperArm', 'LowerArm', 'Hand')):
    q = A.continuo(c.q)
    for sd in ('left', 'right'):
        for o in ossos: i = I[sd + o]; q[:, i] = qn(gf(q[:, i], s, axis=0, mode='nearest'))
    for o in ('spine', 'chest', 'upperChest', 'neck', 'head'): i = I[o]; q[:, i] = qn(gf(q[:, i], max(s, 2.6) if o in ('neck', 'head') else 1.5, axis=0, mode='nearest'))
    return A.Clip(q, c.raiz, FPS)
def rosto_livre(B, c, forca=.9):
    """o braco do bonequinho e curto e a cabeca e grande: quando a captura leva a mao para a frente da boca, ela desce ou abre para o lado"""
    G, P = B.esq.fk(c.q, c.raiz); F = len(c); R_ = B.M.rosto; hd = B.J[B.M.humano['head']]; yc = (R_['queixo'] + R_['olho'][1]) / 2 - .02 - hd[1]; ry = (R_['olho'][1] - R_['queixo']) / 2 + .085; rx = .235
    for sd, sg in (('left', 1), ('right', -1)):
        h = P[:, I[sd + 'Hand']] + qrot(G[:, I[sd + 'Hand']], np.broadcast_to([sg * .06, 0, 0], (F, 3))); l = qrot(qinv(G[:, I['head']]), h - P[:, I['head']]); fr = K.suav((l[:, 2] - .04) / .08); u, v = l[:, 0] / rx, (l[:, 1] - yc) / ry; dd = np.hypot(u, v); w = fr * np.clip((1 - dd) / .5, 0, 1) ** .7 * forca; du, dv = u + sg * .10, v - .55 * np.exp(-(np.maximum(v, 0) / .5) ** 2); n = np.maximum(np.hypot(du, dv), 1e-6); alvo = l.copy(); alvo[:, 0] = du / n * rx; alvo[:, 1] = yc + dv / n * ry; nl = l + (alvo - l) * w[:, None]; mv = gf(qrot(G[:, I['head']], nl - l), 3.0, axis=0, mode='nearest'); A.ik2(G, P, B.esq, sd + 'UpperArm', sd + 'LowerArm', sd + 'Hand', P[:, I[sd + 'Hand']] + mv)
    return A.Clip(A.continuo(B.esq.locais(G)), c.raiz, FPS)
def apruma(B, c, k=.5, maxg=16.):
    """tira parte do tombo lateral da cabeca (cabeca grande tomba feio)"""
    G, P = B.esq.fk(c.q, c.raiz); f = qrot(G[:, 5], np.array([0, 0, 1.])); u = qrot(G[:, 5], np.array([0, 1., 0])); up = np.array([0, 1., 0]) - f * f[:, 1:2]; up /= np.maximum(np.linalg.norm(up, axis=1, keepdims=True), 1e-6); a = np.arctan2((np.cross(up, u) * f).sum(1), (up * u).sum(1)); lim = math.radians(maxg); a2 = lim * np.tanh(a * k / lim); da = gf(a2 - a, 2., mode='nearest'); G[:, 5] = qn(qmul(eixo(f, da), G[:, 5])); r = A.Clip(A.continuo(B.esq.locais(G)), c.raiz, FPS); r.dedos = getattr(c, 'dedos', None); return r
def v_alto(B, c, w, abre=.66, sobe=.86, frente=.10, lados=('left', 'right'), balanco=None):
    """bracos comemorando em V, na medida do braco do boneco (as maos nao encostam no chapeu nem no rosto)"""
    L_ = np.linalg.norm(B.esq.off[I['leftLowerArm']]) + np.linalg.norm(B.esq.off[I['leftHand']]); F = len(c); G, P = B.esq.fk(c.q, c.raiz); r = G[:, I['upperChest']]; bal = np.zeros(F) if balanco is None else balanco
    for sd, sg in (('left', 1), ('right', -1)):
        if sd in lados: c = mao(B, c, sd, P[:, I[sd + 'UpperArm']] + qrot(r, np.stack([sg * (abre + .10 * bal) * L_, (sobe + .05 * bal) * L_, np.full(F, frente * L_)], 1)), w, orient=orienta((sg * .55, .82, .08), (0, .0, 1.), sd, r))
    return c
def tchau(B, c, w, lado='right', fase=0., hz=2.0):
    """acena com uma mao aberta, longe do rosto"""
    L_ = np.linalg.norm(B.esq.off[I['leftLowerArm']]) + np.linalg.norm(B.esq.off[I['leftHand']]); F = len(c); t = np.arange(F) / FPS; s = np.sin(2 * np.pi * hz * t + fase); sg = 1 if lado == 'left' else -1; G, P = B.esq.fk(c.q, c.raiz); r = G[:, I['upperChest']]; alvo = P[:, I[lado + 'UpperArm']] + qrot(r, np.stack([sg * (.62 + .10 * s) * L_, .62 * L_ - .03 * L_ * np.abs(s), np.full(F, .30 * L_)], 1)); return mao(B, c, lado, alvo, w, orient=qmul(qmul(r, eixo([0, 0, 1], -sg * np.radians(20 * s + 8))), np.broadcast_to(orienta((0, 1., .05), (0, 0, 1.), lado), (F, 4))))
def desloca_maos(B, c, d, w=1.):
    """empurra as duas maos (metros, no quadro do peito) sem mexer no resto do gesto"""
    G, P = B.esq.fk(c.q, c.raiz); r = G[:, I['upperChest']]; dv = qrot(r, np.broadcast_to(np.asarray(d, float), (len(c), 3)))
    for sd in ('left', 'right'): G, P = B.esq.fk(c.q, c.raiz); c = mao(B, c, sd, P[:, I[sd + 'Hand']] + dv, w)
    return c
def reparte_giro(c, k=.5):
    """metade do giro da mao vai para o antebraco, para o punho nao torcer sozinho"""
    q = c.q.copy(); F = len(q)
    for sd, sg in (('left', 1.), ('right', -1.)):
        a, b = I[sd + 'LowerArm'], I[sd + 'Hand']; h = q[:, b]; ax = np.array([sg, 0, 0]); tw = np.arctan2((h[:, 1:] * ax).sum(1), h[:, 0]) * 2; tw = (tw + np.pi) % (2 * np.pi) - np.pi; tw = gf(np.unwrap(tw), 1.5, mode='nearest') * k; T = eixo(np.broadcast_to(ax, (F, 3)), tw); q[:, a] = qmul(q[:, a], T); q[:, b] = qmul(qinv(T), h)
    r = A.Clip(A.continuo(qn(q)), c.raiz, FPS); r.dedos = getattr(c, 'dedos', None); return r
def acentos(c, falas, forca=1., cabeca=4.2, tronco=1.6):
    """a cabeca e o tronco marcam as silabas fortes da fala (por cima da captura)"""
    F = len(c); v = np.zeros(F); t = np.arange(F) / FPS
    for t0, cur in falas:
        ult = -9
        for a, k in sorted(cur.get('enfase', [])):
            if k < .42 or a - ult < .30: continue
            ult = a; u = t - (t0 + a - .035); v += k * (np.exp(-(u / .075) ** 2) - .45 * np.exp(-((u + .17) / .085) ** 2) - .25 * np.exp(-((u - .20) / .12) ** 2))
    q = c.q.copy(); X = np.array([1., 0, 0])
    for o, g in (('head', cabeca), ('neck', cabeca * .4), ('chest', tronco)): i = I[o]; q[:, i] = qmul(q[:, i], eixo(np.broadcast_to(X, (F, 3)), np.radians(v * g * forca)))
    r = A.Clip(A.continuo(qn(q)), c.raiz, FPS); r.dedos = getattr(c, 'dedos', None); return r
def freia(c, lim=dict(Shoulder=330., UpperArm=600., LowerArm=860., Hand=860.), voltas=26):
    """nenhum braco da tranco: onde a junta gira rapido demais, o movimento se espalha por mais quadros"""
    from scipy.ndimage import maximum_filter1d as mx
    q = A.continuo(c.q).copy()
    for sd in ('left', 'right'):
        for o, L_ in lim.items():
            i = I[sd + o]; x = q[:, i]
            for _ in range(voltas):
                v = 2 * np.degrees(np.arccos(np.clip(np.abs((x[:-1] * x[1:]).sum(1)), 0, 1))) * FPS
                if v.max(initial=0) <= L_: break
                w = gf(np.clip((mx(np.append(v, v[-1]), 15) / L_ - 1) * 3, 0, 1), 3., mode='nearest')[:, None]; x = qn(x * (1 - w) + qn(gf(x, 2.6, axis=0, mode='nearest')) * w)
            q[:, i] = x
    r = A.Clip(A.continuo(q), c.raiz, FPS); r.dedos = getattr(c, 'dedos', None); return r
def acaba(B, c, pes=True, s=2.0, livre=True):
    """ultimo passe: pes plantados, braco fora do corpo e movimento sem tranco"""
    if pes: c = trava_pes(B, c)
    if livre: c = rosto_livre(B, c)
    return reparte_giro(alisa_bracos(apruma(B, B.limpar(c)), s))
def orienta(dedos, palma, lado, base=None):
    """rotacao global da mao a partir de para onde apontam os dedos e para onde olha a palma (F x 3 ou 3). base = quaternio (F,4) quando as direcoes sao locais (ex.: da cabeca)"""
    f = np.atleast_2d(np.asarray(dedos, float)); p = np.atleast_2d(np.asarray(palma, float)); f, p = np.broadcast_arrays(f, p); f = f / np.linalg.norm(f, axis=1, keepdims=True); p = p - f * (p * f).sum(1, keepdims=True); p = p / np.linalg.norm(p, axis=1, keepdims=True); f0 = np.array([1. if lado == 'left' else -1., 0, 0]); p0 = np.array([0, -1., 0]); A0 = np.stack([f0, p0, np.cross(f0, p0)], 1); A1 = np.stack([f, p, np.cross(f, p)], 2); q = matq(A1 @ A0.T); return q if base is None else qmul(base, np.broadcast_to(q, base.shape))
def passo_curto(B, c, k=.75):
    """diminui a abertura das pernas (corrida de vestido comprido) e mantem a altura da sola em relacao ao chao"""
    def sola(c):
        G, P = B.esq.fk(c.q, c.raiz); return np.min([np.min([(P[:, I[s + 'Foot']] + qrot(G[:, I[s + 'Foot']], np.broadcast_to(z, (len(c), 3))))[:, 1] for z in B.esq.sola], 0) for s in ('left', 'right')], 0)
    y0 = sola(c); q = c.q.copy()
    for h in ('leftUpperLeg', 'rightUpperLeg', 'leftLowerLeg', 'rightLowerLeg'): i = I[h]; md = qn(np.where((q[:, i] * q[:1, i]).sum(1, keepdims=True) < 0, -q[:, i], q[:, i]).mean(0)); q[:, i] = slerp(np.broadcast_to(md, q[:, i].shape), q[:, i], k)
    c2 = A.Clip(A.continuo(q), c.raiz.copy(), FPS); c2.raiz[:, 1] += y0 - sola(c2); return c2
def chaves(ks, n, fps=FPS, suave=.07):
    """[(t, {nome: valor})] -> curvas suaves (cada estado vale ate o proximo)"""
    nomes = sorted({k for _, d in ks for k in d}); o = {}
    for k in nomes: v = np.zeros(n); [v.__setitem__(slice(int(t * fps), None), d.get(k, 0.)) for t, d in ks]; o[k] = gf(v, suave * fps, mode='nearest')
    return o
def piscadas(n, seed=0, media=3.2, fps=FPS, evita=()):  # evita = [(a, b)] em segundos
    r = np.random.RandomState(seed); v = np.zeros(n); t = r.uniform(.6, 2.)
    fz = [np.r_[np.linspace(0, 1, 4), np.ones(2), np.linspace(1, 0, 8)]][0]
    while t * fps < n:
        i = int(t * fps); e = min(n, i + len(fz)); livre = not any(a - .25 < t < b for a, b in evita)
        if livre: v[i:e] = np.maximum(v[i:e], fz[:e - i])
        t += r.uniform(.55, 1.5) * media if r.rand() > .15 else .32
    return v

def feliz(e):
    """FELIZ=k vira olho sorrindo + boca aberta + cantos para cima"""
    e = dict(e); k = e.pop('FELIZ', 0)
    if k:
        for n, v in (('EYE_Joy', 1.), ('MTH_Joy', .55), ('MTH_Sorriso', 1.), ('BRW_Fun', 1.)): e[n] = max(e.get(n, 0), v * k)
    return e

class Ator:
    def __init__(s, B, clip, dedos=('relaxado', 'relaxado'), olhos=None, falas=(), expr=((0, {}),), seed=1, escala=1., vento=None, boca=1.5, pisca=True, olho_aberto=(), esteira=None, vida=dict(EYE_Surprised=.20, BRW_Fun=.25)):
        """falas = [(t0, curvas de formas())]"""
        s.B, s.c = B, clip; n = len(clip); s.n = n; dq = {}
        dl = dedos if callable(dedos) else None
        if isinstance(dedos, np.ndarray):
            import captura as Cp
            d = dedos[:n] if len(dedos) >= n else np.concatenate([dedos, np.repeat(dedos[-1:], n - len(dedos), 0)]); dq.update(Cp.dedos_nos(B, gf(d, 1.2, axis=0, mode='nearest')))
        elif dl is None: dq.update(B.dedos(*dedos))
        else:  # dedos(t) -> [(t, esq, dir)]
            ks = dl(); base = [B.dedos(a, b) for _, a, b in ks]; tt = [int(t * FPS) for t, _, _ in ks]
            for no in base[0]:
                W = np.zeros((len(ks), n)); [W[i].__setitem__(slice(tt[i], tt[i + 1] if i + 1 < len(ks) else None), 1) for i in range(len(ks))]; W = gf(W, .07 * FPS, axis=1, mode='nearest'); qs = np.stack([matq(b[no].astype(float)) for b in base]); qs = np.where((qs * qs[:1]).sum(-1, keepdims=True) < 0, -qs, qs); dq[no] = qmat(qn(np.einsum('kf,kq->fq', W, qs))).astype(np.float32)
        r = np.random.RandomState(seed + 50); ey, ep = olhos if olhos is not None else (np.zeros(n), np.zeros(n)); sac = np.zeros((n, 2)); t = 0
        while t < n: d = int(r.uniform(.5, 1.7) * FPS); sac[t:t + d] = r.normal(0, [2.6, 1.3]); t += d
        sac = gf(sac, 1.1, axis=0); ey = np.clip(ey + sac[:, 0], -30, 30); ep = np.clip(ep + sac[:, 1], -16, 16); qo = qmat(qmul(eixo([0, 1, 0], np.radians(ey * .62)), eixo([1, 0, 0], np.radians(-ep * .62)))).astype(np.float32)
        for h in ('leftEye', 'rightEye'):
            if h in B.M.humano: dq[B.M.humano[h]] = qo
        if esteira is None: s.K = B.simular(clip, dq, vento=vento)
        else:  # corre no lugar para a fisica e depois devolve o deslocamento
            dx = esteira[:n] if isinstance(esteira, np.ndarray) else np.arange(n)[:, None] / FPS * np.array([esteira[0], 0, esteira[1]]); s.K = B.simular(A.Clip(clip.q, clip.raiz - dx, FPS), dq, vento=vento); s.K[:, :, [3, 7, 11]] += dx[:, None].astype(np.float32)
        s.dq = dq; mo = chaves([(t, feliz(e)) for t, e in expr], n); fe0 = np.clip(sum((mo.get(k, np.zeros(n)) for k in ('EYE_Close', 'EYE_Joy')), np.zeros(n)), 0, 1)
        for k, v in vida.items(): mo[k] = np.maximum(mo.get(k, np.zeros(n)), v * (1 - fe0))
        fala = np.zeros(n); s.morf = {k: v for k, v in mo.items() if not k.startswith('MTH')}; import rosto as Rt
        X_ = Rt.FALA['X']; sor = mo.get('MTH_Sorriso', np.zeros(n)); V = np.repeat(X_[None], n, 0)
        for k, f in (('MTH_A', 'A'), ('MTH_O', 'O'), ('MTH_E', 'EH'), ('MTH_I', 'I'), ('MTH_U', 'U')):
            if k in mo: V += (Rt.FALA[f] - X_)[None] * mo[k][:, None]
        if 'MTH_Joy' in mo: V += (Rt.RISO - X_)[None] * np.clip(mo['MTH_Joy'] * 1.8, 0, 1.15)[:, None]
        Vf = np.zeros((n, 9)); env = np.zeros(n)
        for t0, cur in falas:
            i = int(round(t0 * FPS)); e = min(n, i + len(cur['V'])); Vf[i:e] = cur['V'][:e - i]; env[i:e] = 1
            for a_, k in cur.get('enfase', []):  # sobrancelha sobe junto com a silaba forte
                if k > .5: j = np.arange(n) / FPS - (t0 + a_); s.morf['BRW_Surprised'] = s.morf.get('BRW_Surprised', np.zeros(n)) + (k - .3) * .7 * np.exp(-np.where(j < 0, (j / .07) ** 2, (j / .20) ** 2))
        fala = gf(env, .035 * FPS); m_ = np.where(env > 0, 1., 0.); m_ = np.maximum(m_, fala * (env > 0)); V = V * (1 - m_)[:, None] + Vf * m_[:, None]; ab = np.clip(V[:, 2] / .10, 0, 1); V[:, 3] += sor * (.034 - .016 * ab) * (1 - .8 * V[:, 8]); V[:, 0] *= 1 + .10 * sor * (1 - V[:, 8]); V[:, 0] = np.maximum(V[:, 0], .03); s.boca = V; s.morf['QUEIXO'] = np.clip(V[:, 2] / .25, 0, 1.15) * .95
        fe = np.clip(sum((s.morf.get(k, np.zeros(n)) for k in ('EYE_Close', 'EYE_Joy')), np.zeros(n)), 0, 1); bl = piscadas(n, seed, evita=list(olho_aberto) + [((n - 24) / FPS, n / FPS)]) * (1 - fe) if pisca else np.zeros(n); s.morf['EYE_Close'] = s.morf.get('EYE_Close', np.zeros(n)) + bl; s.fecha = np.clip(fe + bl, 0, 1); s.escala = escala; s.presos = []
    def prende(s, lote, no, pos=(0, 0, 0), rot=None, janela=None): s.presos.append((lote, no, np.asarray(pos, float), np.eye(3) if rot is None else rot, janela)); return s
    def quadro(s, f):
        f = min(f, s.n - 1); mo = {k: float(v[f]) for k, v in s.morf.items() if abs(v[f]) > .004}; lo = s.B.posar(s.K[f], mo); bo = s.B.boca
        if bo is not None:
            v = np.round(s.boca[f], 4)
            if bo.ult is None or np.abs(v - bo.ult).max() > 2e-4: m.troca(bo.tex, bo.pinta(v)); bo.ult = v
        for i in s.B.mat_olho: s.B.mats[i].cor[3] = 0. if s.fecha[f] > .80 else 1.
        r = [dict(lo, mats=[type(x).from_buffer_copy(x) for x in s.B.mats], p=lo['p'].copy(), n=lo['n'].copy())]
        for lt, no, pos, rot, jan in s.presos:
            if jan is not None and not jan[0] <= f / FPS <= jan[1]: continue
            M_ = s.K[f, no].reshape(3, 4); R_ = M_[:, :3]; j = R_ @ s.B.J[no] + M_[:, 3]; r.append(dict(lt, p=(((lt['p'] @ rot.T) + pos) @ R_.T + j).astype(np.float32), n=((lt['n'] @ rot.T) @ R_.T).astype(np.float32)))
        return r
    def no_mundo(s, no, f, desl=(0, 0, 0)): M_ = s.K[min(f, s.n - 1), no].reshape(3, 4); return M_[:, :3] @ (s.B.J[no] + np.asarray(desl)) + M_[:, 3]

def solto(partes, mats): return dict(p=np.ascontiguousarray(np.concatenate([p[0] for p in partes]), np.float32), n=np.ascontiguousarray(np.concatenate([p[1] for p in partes]), np.float32), uv=np.ascontiguousarray(np.concatenate([p[2] for p in partes]), np.float32), ao=np.ones(sum(len(p[0]) for p in partes), np.float32), tri=np.ascontiguousarray(np.concatenate([p[3] + o for p, o in zip(partes, np.cumsum([0] + [len(q[0]) for q in partes[:-1]]))]), np.int32), tm=np.concatenate([np.full(len(p[3]), p[4]) for p in partes]).astype(np.int32), mats=mats)

def caminho(ks):
    """camera por quadros-chave: [(t, olho, alvo, fov)] com curva suave"""
    T = np.array([k[0] for k in ks], float); V = np.array([[*k[1], *k[2], k[3]] for k in ks], float)
    if len(ks) == 1: return lambda t: (V[0, :3], V[0, 3:6], V[0, 6])
    from scipy.interpolate import PchipInterpolator as PI; p = PI(T, V, axis=0)
    def f(t): v = p(np.clip(t, T[0], T[-1])); return v[:3], v[3:6], v[6]
    return f

class Plano:
    def __init__(s, cen, atores, cam, dur, extras=None, luz=None, sombra=None, dof=(1.2, 9., .85), treme=.004, exp=1.04, tinta=(1.02, 1., .97), sat=1.08, vin=.22, brilho=.5, foco=None, balanco=True):
        s.cen, s.at, s.cam, s.dur, s.extras, s.luz, s.sombra, s.dof, s.treme, s.exp, s.tinta, s.sat, s.vin, s.brilho, s.foco = cen, atores, cam, dur, extras, luz or {}, sombra, dof, treme, exp, np.array(tinta, np.float32), sat, vin, brilho, foco
    def desenha(s, T, t):
        f = int(round(t * FPS)); lot = []
        for a in s.at: lot += a.quadro(f)
        if ANIME['liga']:
            for l in lot:
                for x in l['mats']: x.pad = 1
        ex = s.extras(t, s.at) if s.extras else []
        if ANIME['liga']:
            for l in ex:
                for x in l['mats']: x.pad = 2
        lot += ex; m.L.r_desenho(ANIME['liga'], ANIME['traco'])
        cl = s.cen.lote if s.cen is not None else None
        if cl is not None and getattr(s.cen, 'balanco', None):
            p = cl['p'].copy()
            for a, b, tp, fa in s.cen.balanco: h = p[a:b, 1].max() - p[a:b, 1]; p[a:b, 2] += h * (.38 * math.sin(t * 3.1 + fa) + .18 * math.sin(t * 5.3 + fa * 1.7)); p[a:b, 0] += h * .14 * math.sin(t * 2.3 + fa)
            cl = dict(cl, p=p)
        T.luz(**s.luz); o, al, fv = s.cam(t); nz = lambda k: math.sin(t * 1.3 + k) * .6 + math.sin(t * 2.9 + k * 2.1) * .4; o = np.array(o, float) + s.treme * np.array([nz(0), nz(2), 0]); T.camera(o, al, fv); ce, ra = s.sombra(t) if callable(s.sombra) else (s.sombra or ((al[0], .8, al[2]), 3.2)); T.sombra(ce, ra, bias=.004 + .0012 * ra, maciez=5.0 if ANIME['liga'] else 2.4); T.desenha(m.junta(([cl] if cl is not None else []) + lot))
        if ANIME['liga']: return s.compoe_anime(T, o, al, t)
        return s.compoe(T, o, al, t)
    def compoe_anime(s, T, o, al, t):
        w, h = T.w, T.h; k = ANIME
        if k['pintura'][1] > 0: m.L.r_pintura(max(1, int(round(k['pintura'][0] * h / 1080))), k['pintura'][1])
        m.L.r_tinta(*k['tinta']); m1 = cv2.resize(T.cor, (w // 4, h // 4), interpolation=cv2.INTER_AREA); b4 = np.maximum(m1[..., :3] - .86, 0); bl = np.ascontiguousarray(cv2.GaussianBlur(b4, (0, 0), 9 * h / 1080)); out = np.empty((h, w, 3), np.uint8); z = np.zeros((1, 1), np.float32); m.L.r_compoe(None, m.P(z), m.P(z), m.P(bl), 0., 1., 0., k['brilho'], k['vin'], k['exp'] * s.exp / 1.04, m.P(s.tinta), k['sat'], m.P(out)); return out
    def compoe(s, T, o, al, t):
        w, h = T.w, T.h; ao = np.empty((h // 2, w // 2), np.float32); m.L.r_ssao(m.P(T.prof), m.P(T.nor), m.P(T.cor), m.P(ao), .055, T.fy, .85); ao = cv2.blur(ao, (4, 4)); zf = s.foco(t) if s.foco else float(np.linalg.norm(np.asarray(al) - o)); m1 = cv2.resize(T.cor, (w // 2, h // 2), interpolation=cv2.INTER_AREA); z = 1 / np.maximum(T.prof[::2, ::2], 1e-3); mk = np.clip((z - zf - s.dof[0] * .6) / .5, 0, 1).astype(np.float32); q = np.dstack([m1[..., :3] * mk[..., None], mk]); b1 = cv2.GaussianBlur(q, (0, 0), 2.6 * h / 1080); q4 = cv2.resize(q, (w // 4, h // 4), interpolation=cv2.INTER_AREA); b2 = cv2.GaussianBlur(q4, (0, 0), 3.6 * h / 1080); b1 = np.ascontiguousarray(b1[..., :3] / np.maximum(b1[..., 3:], 1e-3)); b2 = np.ascontiguousarray(b2[..., :3] / np.maximum(b2[..., 3:], 1e-3))
        b4 = np.maximum(cv2.resize(m1[..., :3], (w // 4, h // 4), interpolation=cv2.INTER_AREA) - .82, 0); bl = np.ascontiguousarray(cv2.GaussianBlur(b4, (0, 0), 5 * h / 1080) * .6 + cv2.GaussianBlur(b4, (0, 0), 18 * h / 1080) * .4); out = np.empty((h, w, 3), np.uint8); m.L.r_compoe(m.P(ao), m.P(b1), m.P(b2), m.P(bl), zf + s.dof[0], zf + s.dof[1], s.dof[2], s.brilho, s.vin, s.exp, m.P(s.tinta), s.sat, m.P(out)); return out

_TELA = {}
def filma(plano, arq, fps=30, w=1920, h=1080, ini=0., fim=None, pos=None, crf=17, log=True):
    T = _TELA.get((w, h)) or _TELA.setdefault((w, h), m.Tela(w, h, 4, 4096)); fim = plano.dur if fim is None else fim; n = int(round((fim - ini) * fps)); tmp = arq.replace('.mp4', '.tmp.mp4'); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-g', '120', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', tmp], stdin=subprocess.PIPE); t0 = time.time()
    for i in range(n):
        t = ini + i / fps; im = plano.desenha(T, t); im = pos(im, t) if pos else im; p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); import os; os.rename(tmp, arq); log and print(arq.split('/')[-1], n, 'quadros', round((time.time() - t0) / max(n, 1), 3), 's/quadro', flush=True)

def ciclo(B, nome, a=.15, vira=0., **k):
    """acha um ciclo de passada (dois passos) na captura e devolve (clip de 1 ciclo, deslocamento)"""
    c = A.levar(nome, B.esq, 0, None, FPS, **k); q = c.q; ig = [I[n] for n in ('leftUpperLeg', 'leftLowerLeg', 'rightUpperLeg', 'rightLowerLeg', 'spine')]; i0 = int(a * FPS); melhor = (9e9, 0, 0)
    for i in range(i0, min(i0 + 14, len(q) - 30)):
        for j in range(i + 26, min(len(q) - 3, i + 90)):
            d = (1 - np.abs((q[i, ig] * q[j, ig]).sum(-1))).sum() + (1 - np.abs((q[i + 2, ig] * q[j + 2, ig]).sum(-1))).sum(); d += abs(c.raiz[i, 1] - c.raiz[j, 1]) * 2
            if d < melhor[0]: melhor = (d, i, j)
    _, i, j = melhor; q, r = c.q[i:j + 1].copy(), c.raiz[i:j + 1].copy(); n = len(q); w = np.linspace(0, 1, n)
    # vira para a direcao pedida (a direcao e a do deslocamento)
    v = (r[-1] - r[0]) * [1, 0, 1]; ang = math.atan2(v[0], v[2]); dd = eixo([0, 1, 0], math.radians(vira) - ang); q[:, 0] = qmul(np.broadcast_to(dd, q[:, 0].shape), q[:, 0]); r = qrot(dd, r - r[0] * [1, 0, 1]); des = qrot(dd, v)
    # fecha o ciclo: a diferenca entre o fim e o comeco entra aos poucos
    e = qmul(qinv(q[-1]), q[0]); q = slerp(q, qmul(q, np.broadcast_to(e, q.shape)), np.repeat(w[:, None], 22, 1)); r[:, 1] += (r[0, 1] - r[-1, 1]) * w; r[:, 0] += (des[0] - (r[-1, 0] - r[0, 0])) * w; r[:, 2] += (des[2] - (r[-1, 2] - r[0, 2])) * w; return A.Clip(q[:-1], r[:-1], FPS), des
def repete(cic, dur, vel=1., pos=(0, 0), passo=1.):
    c, des = cic; n = len(c); N = int(dur * FPS) + 2; x = np.arange(N) * vel; k = (x // n).astype(int); f = x - k * n; i = f.astype(int); g = f - i; j = (i + 1) % n; volta = (i + 1 >= n)[:, None]; q = slerp(c.q[i], c.q[j], g); r = c.raiz[i] * (1 - g)[:, None] + (c.raiz[j] + volta * des) * g[:, None] + k[:, None] * des; r[:, [0, 2]] = r[:, [0, 2]] * passo + np.asarray(pos); return A.Clip(A.continuo(q), r, FPS)
def soma(c, ossos):
    """gira ossos a mais: {osso: (F,4) ou (4,)} rotacao local extra antes da captura"""
    q = c.q.copy()
    for h, e in ossos.items(): q[:, I[h]] = qmul(q[:, I[h]], np.broadcast_to(e, (len(q), 4)))
    return A.Clip(A.continuo(qn(q)), c.raiz, FPS)
