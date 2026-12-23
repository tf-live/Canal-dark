"""Transforma um corpo anime de proporcao adulta em bonequinho cabecudo (~2,5 cabecas), mexendo osso por osso."""
import numpy as np

PROP = dict(tronco=(.92, .60, 1.0), ombro=(.78, .75, .95), braco=(.62, 1.0), antebraco=(.60, 1.0), mao=1.08, coxa=(.42, .98), canela=(.42, 1.02), pe=(1.08, .95, 1.08), pescoco=(.95, .35, .95), cabeca=1.9, saia=(1.0, .62, 1.0), cabelo=1.0)

def escala_ossos(M, pr):
    H = {v: k for k, v in M.humano.items()}; n = len(M.nomes); S = np.ones((n, 3), np.float32); dono = [None] * n
    def de(i):
        while i >= 0 and i not in H: i = M.pai[i]
        return H.get(i)
    for i in range(n):
        h = de(i); dono[i] = h; nm = M.nomes[i]
        if h is None: S[i] = 1; continue
        l = h.lower()
        if h in ('head', 'leftEye', 'rightEye', 'jaw'): s = (pr['cabeca'],) * 3
        elif h == 'neck': s = pr['pescoco']
        elif 'shoulder' in l: s = pr['ombro']
        elif 'upperarm' in l: a, t = pr['braco']; s = (a, t, t)
        elif 'lowerarm' in l: a, t = pr['antebraco']; s = (a, t, t)
        elif 'hand' in l or 'thumb' in l or 'index' in l or 'middle' in l or 'ring' in l or 'little' in l: s = (pr['mao'],) * 3
        elif 'upperleg' in l: a, t = pr['coxa']; s = (t, a, t)
        elif 'lowerleg' in l: a, t = pr['canela']; s = (t, a, t)
        elif 'foot' in l or 'toe' in l: s = pr['pe']
        else: s = pr['tronco']
        if 'Skirt' in nm or 'Coat' in nm: s = pr['saia']
        S[i] = s
    return S, dono

def aplicar(M, pr=None):
    pr = {**PROP, **(pr or {})}; S, dono = escala_ossos(M, pr); n = len(M.nomes); J = M.osso; K = np.zeros_like(J); ok = np.zeros(n, bool)
    def g(i):
        if ok[i]: return
        p = M.pai[i]
        if p < 0: K[i] = J[i]
        else: g(p); K[i] = K[p] + S[p] * (J[i] - J[p])
        ok[i] = True
    for i in range(n): g(i)
    novas = {}
    for k, m in M.malhas.items():
        q = m.copia(); w = m.peso[..., None]; j = m.junta
        q.pos = ((K[j] + S[j] * (m.pos[:, None] - J[j])) * w).sum(1).astype(np.float32)
        nn = ((m.nor[:, None] / S[j]) * w).sum(1); q.nor = (nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)).astype(np.float32)
        for a in q.morfos: q.morfos[a] = ((S[j] * m.morfos[a][:, None]) * w).sum(1).astype(np.float32)
        novas[k] = q
    # chao em y = 0
    sobe = -min(m.pos[:, 1].min() for m in novas.values())
    K[:, 1] += sobe
    for m in novas.values(): m.pos[:, 1] += sobe
    M.osso = K; M.malhas = novas; M.dono = dono; M.escala = S; return M

def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

ROSTO = dict(redondo=.9, boca_sobe=.06, olho_x=1.24, olho_y=1.36, olho_desce=.13, bochecha=.05, queixo=.86, maxilar=.16, boca=.80, larg=1.0, iris=1.0, sobr=1.0)

def rosto_chibi(M, rp=None):
    """aumenta os olhos, arredonda a bochecha, encurta e afina o queixo. M.warp guarda a mesma deformacao para colar barba, oculos etc."""
    r = {**ROSTO, **(rp or {})}; F = M.malhas['Face']; idx = {k['nome']: i for i, k in enumerate(M.materiais)}
    acha = lambda t: [i for n, i in idx.items() if t in n][0]
    v = np.unique(F.tri[F.mat == acha('EyeIris')]); P = F.pos[v]; ce = P[P[:, 0] > 0].mean(0); cd = P[P[:, 0] < 0].mean(0)
    lado = (abs(ce[0]) + abs(cd[0])) / 2; ey = (ce[1] + cd[1]) / 2; hz = M.osso[M.humano['head']][2]
    vp = np.unique(F.tri[F.mat == acha('Face_00_SKIN')]); Q = F.pos[vp]; ff = (np.abs(Q[:, 0]) < .25 * lado) & (Q[:, 2] > ce[2] - .02); yq = Q[ff][:, 1].min(); H = ey - yq; larg = np.abs(Q[:, 0]).max()
    olhos = np.zeros(len(F.pos), bool)
    for t in ('EyeIris', 'EyeWhite', 'EyeHighlight', 'Eyeline', 'Eyelash', 'FaceBrow', 'EyeExtra'): olhos[np.unique(F.tri[F.mat == acha(t)])] = True
    M.rosto = dict(olho=(lado, ey, float((ce[2] + cd[2]) / 2)), queixo=yq, H=H, larg=larg, hz=hz)
    def w(p, frente=None):
        p = p.astype(np.float64); x, y, z = p[:, 0], p[:, 1], p[:, 2]; s = np.where(x < 0, -1., 1.); ax = np.abs(x)
        fr = suave(-.05 * H, .30 * H, z - hz)
        if frente is not None: fr = np.where(frente, 1., fr)
        dx = ax - lado; dy = y - ey; fx = np.exp(-(dx / (1.10 * lado)) ** 2); bx = 1 - suave(-.85 * H, -.30 * H, dy); f = fx * np.exp(-(dy / (.50 * H)) ** 2) * fr; fy = (fx * (1 - bx) + .78 * bx) * np.exp(-(dy / (.50 * H)) ** 2) * fr
        nx = dx * (r['olho_x'] - 1) * f; ny = dy * (r['olho_y'] - 1) * fy - r['olho_desce'] * H * np.exp(-(dy / (.95 * H)) ** 2) * fr
        nx = np.where(ax < lado, np.maximum(nx, -(ax * .5)), nx); ax2 = ax + nx; y2 = y + ny
        by = yq + .30 * H; fb = np.exp(-(ax / (.55 * lado)) ** 2 - ((y - by) / (.20 * H)) ** 2) * fr; ax2 = ax2 * (1 - (1 - r['boca']) * fb)
        y2 = y2 + r['boca_sobe'] * H * np.exp(-(ax / (1.0 * lado)) ** 2 - ((y - by + .02 * H) / (.21 * H)) ** 2) * fr
        t = np.clip((ey - y) / H, 0, 1.6); q = suave(.25, 1.0, t); y2 = y2 + (1 - r['queixo']) * H * q * np.minimum(t, 1.0)
        lat = suave(-.35 * H, .25 * H, z - hz); bo = np.exp(-((t - .42) / .30) ** 2) * suave(0, .6, ax / larg) * lat; mx = suave(.55, 1.05, t) * suave(0, .35, ax / larg) * lat
        ax2 = ax2 * (1 + r['bochecha'] * bo) * (1 - r['maxilar'] * mx) * r['larg']
        if fundo is not None:  # queixo mais redondo: desce o meio da mandibula ate uma curva de elipse
            u = ax2 / fundo[2]; dj = np.interp(u, fundo[0], fundo[1]); de = fundo[1][0] * np.sqrt(np.clip(1 - u ** 2, .02, 1)); d = (ey - y2) / H; dl = np.clip(de - dj, 0, .16) * r['redondo'] * suave(.74, 1.0, d / np.maximum(dj, .1)) * suave(-.10, .10, z - hz) * (1 - np.exp(-(ax2 / (.62 * lado)) ** 2 - ((y2 - fundo[3]) / (.10 * H)) ** 2)); y2 = y2 - dl * H
        return np.stack([s * ax2, y2, z], 1).astype(np.float32)
    fundo = None
    if r['redondo']:
        q = w(F.pos, olhos); v = np.unique(F.tri[F.mat == acha('Face_00_SKIN')]); q = q[v]; q = q[q[:, 2] - hz > -.02]; ax_ = np.abs(q[:, 0]); L_ = ax_.max(); us = np.arange(.05, .80, .10); dj = np.array([((ey - q[(ax_ >= (u - .05) * L_) & (ax_ < (u + .05) * L_), 1]) / H).max() for u in us]); vb = np.unique(F.tri[F.mat == acha('FaceMouth')]); qb = w(F.pos[vb], olhos[vb]); fb_ = qb[:, 2] > np.percentile(qb[:, 2], 60); fundo = (us, np.convolve(np.pad(dj, 1, mode='edge'), [.2, .6, .2], 'valid'), L_, float(np.median(qb[fb_, 1])))
    b = w(F.pos, olhos)
    for k in F.morfos: F.morfos[k] = w(F.pos + F.morfos[k], olhos) - b
    F.pos = b
    # iris maior e sobrancelha mais grossa, por lado
    for nomes, kx, ky in ((('EyeIris', 'EyeHighlight'), r['iris'], r['iris']), (('FaceBrow',), 1.0 + (r['sobr'] - 1) * .15, r['sobr'])):
        if kx == 1 and ky == 1: continue
        for nm in nomes:
            v = np.unique(F.tri[F.mat == acha(nm)])
            for sg in (1, -1):
                q = v[F.pos[v, 0] * sg > 0]; ref = np.unique(F.tri[F.mat == acha(nomes[0])]); ref = ref[F.pos[ref, 0] * sg > 0]; c = (F.pos[ref].min(0) + F.pos[ref].max(0)) / 2
                if nomes[0] == 'EyeIris': F.pos[q, 0] = c[0] + (F.pos[q, 0] - c[0]) * kx; F.pos[q, 1] = c[1] + (F.pos[q, 1] - c[1]) * ky; F.pos[q, 2] += .0012
                else:
                    x = F.pos[q, 0]; co = np.polyfit(x, F.pos[q, 1], 2); y0 = np.polyval(co, x); F.pos[q, 1] = y0 + (F.pos[q, 1] - y0) * ky; F.pos[q, 0] = c[0] + (x - c[0]) * kx
    # sorriso nosso: levanta os cantos da boca (peso negativo = boca triste)
    vb = np.unique(F.tri[F.mat == acha('FaceMouth')]); q = F.pos[vb]; fr_ = q[:, 2] > np.percentile(q[:, 2], 60); my = float(np.median(q[fr_, 1])); mw = float(np.percentile(np.abs(q[fr_, 0]), 90)); x, y, z = F.pos.T; u = np.abs(x) / mw; k = np.exp(-((y - my) / np.where(y > my, .13 * H, .055 * H)) ** 2) * suave(0, .06, z - hz); env = np.where(u < 1, 1., np.exp(-((u - 1) / .55) ** 2)); d = np.zeros_like(F.pos); d[:, 1] = .098 * H * (np.minimum(u, 1.15) ** 2 - .16) * k * env; d[:, 0] = np.sign(x) * mw * .16 * np.minimum(u, 1) * k * env; d[olhos] = 0; F.morfos['MTH_Sorriso'] = d.astype(np.float32); M.boca = (my, mw)
    M.warp = w
    # a nuca (malha do corpo) acompanha a deformacao do rosto, para nao abrir fresta
    B = M.malhas['Body']; hd = M.humano['head']; k = ((B.junta == hd) * B.peso).sum(1); q = k > .02; B.pos[q] = (B.pos[q] * (1 - k[q, None]) + w(B.pos[q]) * k[q, None]).astype(np.float32); return M

ALONGA = dict(cabeca=.88, pescoco=(.92, 1.75, .92), tronco=(.93, 1.12, .92), ombro=(.97, 1., .95), braco=(1.20, .90), antebraco=(1.20, .90), mao=.95, coxa=(1.38, .92), canela=(1.38, .92), pe=(.95, .95, .95), saia=(.96, 1.30, .96), capa=(.96, 1.20, .96), altura=1.03)
def alonga(M, partes, pr=None):
    """segunda passada, com a roupa ja montada: perna, braco e pescoco mais compridos e cabeca um pouco menor (movimento de gente aparece melhor). Mantem a altura total x altura"""
    pr = {**ALONGA, **(pr or {})}; H = {v: k for k, v in M.humano.items()}; n = len(M.nomes); S = np.ones((n, 3))
    def de(i):
        while i >= 0 and i not in H: i = M.pai[i]
        return H.get(i)
    for i in range(n):
        h = de(i); nm = M.nomes[i]
        if h is None: continue
        l = h.lower()
        if h in ('head', 'leftEye', 'rightEye', 'jaw'): s = (pr['cabeca'],) * 3
        elif h == 'neck': s = pr['pescoco']
        elif 'shoulder' in l: s = pr['ombro']
        elif 'upperarm' in l: a, t = pr['braco']; s = (a, t, t)
        elif 'lowerarm' in l: a, t = pr['antebraco']; s = (a, t, t)
        elif any(k in l for k in ('hand', 'thumb', 'index', 'middle', 'ring', 'little')): s = (pr['mao'],) * 3
        elif 'upperleg' in l: a, t = pr['coxa']; s = (t, a, t)
        elif 'lowerleg' in l: a, t = pr['canela']; s = (t, a, t)
        elif 'foot' in l or 'toe' in l: s = pr['pe']
        else: s = pr['tronco']
        if nm.startswith('saia') or 'Skirt' in nm or 'Coat' in nm: s = pr['saia']
        if nm.startswith('capa'): s = pr['capa']
        S[i] = s
    J = M.osso.astype(float); K = np.zeros_like(J); ok = np.zeros(n, bool); alt0 = max(p.pos[:, 1].max() for p in partes.values())
    def g(i):
        if ok[i]: return
        p = M.pai[i]
        if p < 0: K[i] = J[i]
        else: g(p); K[i] = K[p] + S[p] * (J[i] - J[p])
        ok[i] = True
    [g(i) for i in range(n)]
    for m in partes.values():
        w = m.peso[..., None]; j = m.junta; nn = ((m.nor[:, None] / S[j]) * w).sum(1); m.pos = ((K[j] + S[j] * (m.pos[:, None] - J[j])) * w).sum(1).astype(np.float32); m.nor = (nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)).astype(np.float32)
        for a in m.morfos: m.morfos[a] = ((S[j] * m.morfos[a][:, None]) * w).sum(1).astype(np.float32)
    y0 = min(p.pos[:, 1].min() for p in partes.values()); y1 = max(p.pos[:, 1].max() for p in partes.values()); e = alt0 * pr['altura'] / (y1 - y0); vis = set()
    for m in partes.values():
        m.pos = ((m.pos - [0, y0, 0]) * e).astype(np.float32)
        for a in m.morfos: m.morfos[a] = (m.morfos[a] * e).astype(np.float32)
    M.osso = ((K - [0, y0, 0]) * e).astype(np.float32); M.along = dict(S=S, e=e, y0=y0, cab=pr['cabeca'] * e, J0=J)
    if getattr(M, 'corpo', None) is not None:  # so para achar a sola do pe
        c = M.corpo; w = c.peso[..., None]; j = c.junta; c.pos = (((K[j] + S[j] * (c.pos[:, None] - J[j])) * w).sum(1) - [0, y0, 0]) * e; c.pos = c.pos.astype(np.float32)
    h = M.humano['head']; f = lambda p: M.osso[h] + (np.asarray(p, float) - J[h]) * pr['cabeca'] * e; r = dict(M.rosto); o = r['olho']; q = f([o[0], o[1], o[2]]); r['olho'] = (float(q[0]), float(q[1]), float(q[2])); r['queixo'] = float(f([0, r['queixo'], 0])[1])
    for k in ('H', 'larg', 'W0', 'Hn'):
        if k in r: r[k] = float(r[k]) * pr['cabeca'] * e
    r['hz'] = float(f([0, 0, r['hz']])[2]); M.rosto = r; return M
