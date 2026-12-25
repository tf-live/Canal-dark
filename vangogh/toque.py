"""Toque: mede, na malha já vestida, o contato entre mão, manga, corpo e peça que veste por cima (gola, capuz, lapela).
O osso pode estar certo e a roupa errada: aqui a conta é feita no pano que aparece no vídeo."""
import numpy as np
from scipy.spatial import cKDTree
import motor as m
from anim import I
LADOS = (('left', 1.), ('right', -1.)); CORPO_ = ('pele', 'rosto', 'olho_e', 'olho_d', 'cilio', 'sobrancelha', 'barba', 'cabelo', 'pelo', 'lente', 'brilho', 'aco', 'tela')
def _ossos(e):
    o = {}
    for sd, _ in LADOS: o[sd] = [i for n, i in e.id.items() if n.startswith(sd) and any(k in n for k in ('UpperArm', 'LowerArm', '_ombro_', '_cotovelo_', '_antebraco_'))]; o['mao_' + sd] = [i for n, i in e.id.items() if n.startswith(sd) and (n == sd + 'Hand' or any(k in n for k in ('Thumb', 'Index', 'Middle', 'Ring', 'Little')))]
    o['tronco'] = [e.id[n] for n in ('hips', 'spine', 'chest', 'upperChest', 'leftShoulder', 'rightShoulder')]; return o
def _por_fora(k, u, a, r, passo, na, tol):
    """dos vértices k, fica só a casca de fora: o mais afastado do eixo em cada casinha (u = ao longo, a = ângulo)"""
    iu = np.floor(u / passo).astype(int); iu -= iu.min(initial=0); c = iu * na + ((a / (2 * np.pi) + .5) * na).astype(int) % na; mx = np.full(c.max(initial=0) + 1, -1.); np.maximum.at(mx, c, r); return k[r >= mx[c] - tol]
def partes(B):
    """separa os vértices do boneco: manga de cada lado (com o braço de fora, se houver), tronco vestido, mãos e o que veste por cima da manga"""
    if getattr(B, '_toque', None): return B._toque
    e = B.esq; o = _ossos(e); nj = int(B.j.max()) + 1; S = {}; pano = {sd: [] for sd, _ in LADOS}; dono = B.j[np.arange(len(B.j)), B.w.argmax(1)]; eh = {q: np.isin(np.arange(nj), v) for q, v in o.items()}; P0, N0 = B.p, B.n; manga = {sd: [] for sd, _ in LADOS}; tr = []; outras = []
    for i, x in enumerate(B.partes):
        a, b = int(B.ini[i]), int(B.ini[i + 1])
        if a >= B.nf: break
        W = np.zeros(nj); np.add.at(W, B.j[a:b].ravel(), B.w[a:b].ravel()); W /= max(W.sum(), 1e-9); v = np.arange(a, b); d = dono[a:b]
        for sd, _ in LADOS:
            if x.mat == 'pele': manga[sd].append(v[eh[sd][d]]); S.setdefault('mao_' + sd, []).append(v[eh['mao_' + sd][d]])
            elif x.mat not in CORPO_ and W[eh[sd]].sum() > .75: manga[sd].append(v); pano[sd].append(v)
        if x.mat in CORPO_ or 'por_dentro' in x.extra or max(W[eh[sd]].sum() for sd, _ in LADOS) > .75: continue
        if W[eh['tronco']].sum() > .6 and 'por_cima' not in x.extra: tr.append(v[eh['tronco'][d]])
        outras.append((i, v, x))
    for sd, sg in LADOS: k = np.concatenate(manga[sd]); q = (P0[k] - e.J[I[sd + 'UpperArm']]) * [sg, 1, 1]; r = np.hypot(q[:, 1], q[:, 2]); f = (N0[k][:, 1] * q[:, 1] + N0[k][:, 2] * q[:, 2]) / np.maximum(r, 1e-6) > .25; S[sd] = _por_fora(k[f], q[f, 0], np.arctan2(q[f, 1], q[f, 2]), r[f], .008, 20, .0045); S['mao_' + sd] = np.concatenate(S['mao_' + sd])
    for sd, sg in LADOS:  # a boca da manga: os últimos centímetros do pano, do lado de fora
        k = S[sd][np.isin(S[sd], np.concatenate(pano[sd]))] if pano[sd] else np.zeros(0, int); u = (P0[k][:, 0] - e.J[I[sd + 'UpperArm']][0]) * sg; S['boca_' + sd] = k[(u > u.max(initial=0) - .034) & (u.max(initial=0) > np.linalg.norm(e.J[I[sd + 'LowerArm']] - e.J[I[sd + 'UpperArm']]) + .04)]  # manga curta encosta no corpo de verdade: não conta
    k = np.concatenate(tr) if tr else np.zeros(0, int); q = P0[k] + [0, 0, .012]; r = np.hypot(q[:, 0], q[:, 2]); f = (N0[k][:, 0] * q[:, 0] + N0[k][:, 2] * q[:, 2]) / np.maximum(r, 1e-6) > .25; S['tronco'] = _por_fora(k[f], q[f, 1], np.arctan2(q[f, 0], q[f, 2]), r[f], .010, 40, .006)
    # por cima: com o braço solto, o que encosta na manga pelo lado de fora (gola larga, capuz). O corpo da roupa não entra: ele vai do ombro ao quadril
    p, n = _solta(B); S['cima'], S['cima0'] = {}, {}
    for sd, _ in LADOS:
        l, l0 = [], []
        for i, v, x in outras:
            d, nn = distancia(p, n, v, S[sd]); k = (d > -.001) & (d < .014) & ((n[v] * nn).sum(1) > .2) & (p[v][:, 1] > e.J[I[sd + 'UpperArm']][1] - .100)
            if k.sum() >= 12 and ('por_cima' in x.extra or (k.mean() > .04 and np.ptp(P0[v][:, 1]) < .22)): l.append(v[k]); l0.append(d[k])
        S['cima'][sd], S['cima0'][sd] = (np.concatenate(l), np.concatenate(l0)) if l else (np.zeros(0, int), np.zeros(0))
    so = [v for i, v, x in outras if 'por_cima' in x.extra]; S['sobre'] = np.concatenate(so) if so else np.concatenate(list(S['cima'].values()))
    for sd, sg in LADOS:
        u = (P0[S[sd]][:, 0] - e.J[I[sd + 'UpperArm']][0]) * sg; S['alto_' + sd] = S[sd][u < np.linalg.norm(e.J[I[sd + 'LowerArm']] - e.J[I[sd + 'UpperArm']]) + .004]; v = S['mao_' + sd]; ds = [i for nm, i in e.id.items() if nm.startswith(sd) and any(k in nm for k in ('Index', 'Middle', 'Ring', 'Little'))]; S['dedos_' + sd] = v[np.isin(dono[v], ds)]
    B._toque = S; return S
def _solta(B):
    from roupa import _solto_K
    K = _solto_K(B.esq); n = int(B.j.max()) + 1; K = np.concatenate([K, np.repeat(np.eye(3, 4)[None], max(n - len(K), 0), 0)]) if len(K) < n else K; return veste(B, K)
def veste(B, K):
    """malha de um quadro com a roupa assentada, em metros do molde, sem mexer no rosto"""
    A = np.ascontiguousarray(np.asarray(K).reshape(-1, 12), np.float32); op, on = np.empty_like(B.p), np.empty_like(B.n); m.L.pele(len(B.p), m.P(B.p), m.P(B.n), m.P(B.j), m.P(B.w), m.P(A), m.P(op), m.P(on)); [q.assenta(A.reshape(-1, 3, 4), op, on) for q in getattr(B, 'panos', ())]; return op, on
def malha(B, c, f=0):
    """malha vestida do clipe c no quadro f"""
    import movimento as Mv
    s = slice(f, f + 1); es = getattr(c, 'estica', None); G, P = B.esq.fk(c.q[s], c.raiz[s], None if es is None else {k: v[s] for k, v in es.items()}); return veste(B, B.matrizes(G, P, Mv.dedos_q(B.esq, c.dedos[s]), None, aquece=0)[0])
def distancia(p, n, quem, onde, k=3, alcance=.05):
    """distância com sinal de cada vértice de `quem` até a superfície `onde` (negativa = lá dentro) e a normal da superfície ali. Mais longe que `alcance` é só "longe" (9)"""
    if not len(quem) or not len(onde): return np.full(len(quem), 9.), np.zeros((len(quem), 3))
    a, b = p[quem], p[onde]; perto = ((b > a.min(0) - alcance) & (b < a.max(0) + alcance)).all(1)  # só a vizinhança interessa: a conta fica muito mais leve
    if perto.sum() < k: return np.full(len(quem), 9.), np.zeros((len(quem), 3))
    onde, b = onde[perto], b[perto]; d, i = cKDTree(b, leafsize=24, balanced_tree=False, compact_nodes=False).query(a, k, distance_upper_bound=alcance * 2); fora = i[:, -1] >= len(onde); i[fora] = 0; d[fora] = 9.; v = onde[i]; w = 1 / (d + .002); w /= w.sum(1, keepdims=True); nn = n[v]; h = ((a[:, None] - p[v]) * nn).sum(2); s = (h * w).sum(1); pt = d[:, 0]
    return np.where(pt < .045, s, pt), (nn * w[..., None]).sum(1)  # longe da superfície é fora: o sinal do vizinho não vale mais
def ponto(p, n, x, onde, k=6):
    """distância com sinal de um ponto qualquer até a superfície `onde`"""
    d, i = cKDTree(p[onde]).query(np.asarray(x, float), k); v = onde[i]; w = 1 / (d + .004); return float((((np.asarray(x) - p[v]) * n[v]).sum(1) * w).sum() / w.sum())
def maos(B, p, n):
    """quanto cada mão afunda na manga do outro braço, no corpo ou na gola: {lado: (fundura em m, vértice, normal)}"""
    S = partes(B); o = {}
    for sd, ou in (('left', 'right'), ('right', 'left')): on_ = np.concatenate([S[ou], S['tronco'], S['cima'][ou], S['cima'][sd]]); d, nn = distancia(p, n, S['mao_' + sd], on_); i = np.argsort(d)[min(4, len(d) - 1)]; o[sd] = (float(max(-d[i], 0)), d, nn)
    return o
def cabeca(B):
    """vértices presos na cabeça que olham para fora (rosto, orelha, cabelo, gorro, óculos), ralos o bastante para a conta ser rápida"""
    S = partes(B)
    if 'cabeca' not in S: e = B.esq; c = e.J[I['head']] + [0, .20, 0]; k = np.arange(B.nf)[(B.j[np.arange(B.nf), B.w[:B.nf].argmax(1)] == e.id['head'])]; k = k[((B.p[k] - c) * B.n[k]).sum(1) > .15 * np.linalg.norm(B.p[k] - c, axis=1)]; S['cabeca'] = k[::max(len(k) // 14000, 1)]
    return S['cabeca']
def mao_cabeca(B, p, n):
    """quanto cada mão entra no rosto, na orelha ou no cabelo, em metros"""
    S = partes(B); c = cabeca(B); o = {}
    for sd, _ in LADOS: v = S['mao_' + sd][::3]; d, nn = distancia(p, n, v, c); o[sd] = (float(max(-np.sort(d)[min(3, len(d) - 1)], 0)), d, nn)
    return o
def folga_cabeca(B, p, n, sd):
    """menor distância da mão até a cabeça, contando mecha solta e brinco (negativa = entrou)"""
    S = partes(B); fios(B, p, n); return float(np.sort(distancia(p, n, S['mao_' + sd][::3], np.concatenate([cabeca(B), S['fio']]))[0])[2])
def boca_manga(B, p, n):
    """quanto a boca de cada manga entra no corpo da roupa, em metros"""
    S = partes(B); o = {}
    for sd, _ in LADOS: v = S['boca_' + sd]; d, nn = distancia(p, n, v, S['tronco']); o[sd] = (float(max(-np.percentile(d, 8), 0)) if len(v) else 0., d, nn)
    return o
def por_cima(B, p, n):
    """peça que veste por cima da manga: (quanto o braço a engole, quanto ela se solta do braço), em metros. O que encostava na manga com o braço solto tem de continuar encostado"""
    S = partes(B); eng, sol = 0., 0.
    for sd, _ in LADOS:
        v = S['cima'][sd]
        if len(v): d, _n = distancia(p, n, v, S[sd]); eng = max(eng, float(np.percentile(np.maximum(-d, 0), 97))); t, _n = distancia(p, n, v, S['tronco']); sol = max(sol, float(np.percentile(np.maximum(np.minimum(d, np.abs(t)) - S['cima0'][sd], 0), 97)))
    return eng, sol
def fios(B, p, n):
    """quanto a mecha, o cordão, o brinco ou a maria-chiquinha entra no braço vestido ou na mão, em metros"""
    S = partes(B)
    if 'fio' not in S: nt = len(B.esq.todos); k = [np.arange(B.ini[i], B.ini[i + 1]) for i, x in enumerate(B.partes) if B.ini[i] < B.nf and (B.j[B.ini[i]:B.ini[i + 1]].max() >= nt)]; S['fio'] = np.concatenate(k) if k else np.zeros(0, int)
    if not len(S['fio']): return 0.
    d, _ = distancia(p, n, S['fio'], np.concatenate([S['left'], S['right'], S['mao_left'][::2], S['mao_right'][::2]])); return float(np.maximum(-np.sort(d)[min(12, len(d) - 1)], 0))
