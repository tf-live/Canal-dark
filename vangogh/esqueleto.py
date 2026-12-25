"""Esqueleto base do VanGogh: um só para todos os personagens.
Pose de descanso em T, de frente para +Z, lado esquerdo do personagem em +X, chão em y = 0, medidas em metros.
22 juntas de comando (bacia, coluna, pescoço, cabeça, clavículas, braços, pernas), 30 dos dedos, mandíbula e
ossos auxiliares que dobram ombro, cotovelo, quadril e joelho em arco, para a manga e a calça não amassarem."""
import numpy as np
import anim as A
from anim import HUM, PAIH, I, qmul, qinv, qrot, qn, qmat, matq, eixo, entre, slerp

LADOS = (('left', 1.), ('right', -1.)); DEDOS = ('Thumb', 'Index', 'Middle', 'Ring', 'Little'); FAL = ('Proximal', 'Intermediate', 'Distal')

# medidas tiradas da imagem do TiCo (1,30 m com o cabelo). Só o lado esquerdo; o direito é espelho
MOLDE = dict(hips=(0, .365, -.004), spine=(0, .425, -.008), chest=(0, .505, -.012), upperChest=(0, .588, -.014), neck=(0, .694, -.014), head=(0, .772, -.006),
             Shoulder=(.038, .652, -.014), UpperArm=(.122, .650, -.012), LowerArm=(.122 + .143, .650, -.013), Hand=(.122 + .143 + .155, .650, -.012),
             UpperLeg=(.076, .335, -.004), LowerLeg=(.080, .207, .004), Foot=(.083, .082, -.014), Toes=(.086, .024, .066))
# mão aberta, palma para baixo: posição das juntas a partir do punho (lado esquerdo)
MAO = dict(Thumb=((.016, -.004, .020), (.034, -.008, .038), (.050, -.009, .049), (.064, -.010, .057)), Index=((.054, .001, .0232), (.074, .001, .0246), (.089, .000, .0252), (.102, -.001, .0254)), Middle=((.056, .002, .0077), (.078, .002, .0082), (.094, .001, .0084), (.108, .000, .0085)),
           Ring=((.054, .001, -.0078), (.075, .001, -.0082), (.090, .000, -.0083), (.103, -.001, -.0084)), Little=((.050, -.001, -.0230), (.067, -.001, -.0244), (.079, -.002, -.0248), (.090, -.003, -.0250)))

# amplitude de cada articulação, em graus, em adulto saudável. Fontes: tabela 3.5.1 do GARP (Departamento de Veteranos da Austrália),
# tabela de valores normais da Physiopedia, estudo de amplitude do CDC (tornozelo) e tabela 1 do PMC9218764 (dedos). O animador trabalha dentro disso
LIMITES = dict(
    coluna=dict(flexao=90, extensao=30, lado=30, giro=30),          # bacia até o peito, somando os três trechos
    pescoco=dict(flexao=45, extensao=45, lado=45, giro=80),
    ombro=dict(eleva=180, extensao=50, giro_dentro=90, giro_fora=90),
    cotovelo=dict(flexao=150, extensao=0, prona=80, supina=80),
    punho=dict(flexao=70, extensao=60, radial=20, ulnar=30),
    quadril=dict(flexao=100, extensao=30, abre=40, fecha=20, giro_dentro=40, giro_fora=50),
    joelho=dict(flexao=150, extensao=0),
    tornozelo=dict(ponta=40, calcanhar=20),                          # crianças e mulheres passam disso: até 67 e 25 no estudo do CDC
    dedos=dict(base=90, meio=100, ponta=70))
# o que fica bonito no bonequinho cabeçudo: a cabeça pesa muito e o braço é curto, então o limite de cena é menor
CENA = dict(cabeca_giro=62, cabeca_cima=30, cabeca_baixo=28, cabeca_tomba=16, olho_lado=26, olho_alto=14, cotovelo=138, joelho=125, punho=68, pe_no_ar=16)
# parte do peso do corpo em cada região (usada para achar o centro de massa e conferir o equilíbrio)
MASSA = dict(hips=.142, spine=.10, chest=.10, upperChest=.155, head=.081, UpperArm=.028, LowerArm=.016, Hand=.006, UpperLeg=.100, LowerLeg=.0465, Foot=.0145)

def _nomes():
    n = list(HUM); p = [(-1 if x < 0 else x) for x in PAIH]
    for sd, _ in LADOS:
        for d in DEDOS:
            for k, f in enumerate(FAL): p.append(n.index(sd + 'Hand') if k == 0 else len(n) - 1); n.append(sd + d + f)
    n.append('jaw'); p.append(I['head']); return n, p

class Esq:
    """esqueleto com medidas. prop = {'braco': 1.05, 'perna': .95, 'ombro': .9, 'tronco': 1., 'mao': 1.}"""
    ARCO = (('ombro', 'Shoulder', 'UpperArm', .050, 4), ('cotovelo', 'UpperArm', 'LowerArm', .050, 4), ('quadril', 'hips', 'UpperLeg', .042, 3), ('joelho', 'LowerLeg_', 'LowerLeg', .048, 4))
    def __init__(s, prop=None, molde=None):
        k = {**dict(braco=1., perna=1., ombro=1., tronco=1., mao=1., quadril=1.), **(prop or {})}; m = {a: np.array(v, float) for a, v in {**MOLDE, **(molde or {})}.items()}; s.prop = k
        pe = m['Foot'][1]; f = lambda y: pe + (y - pe) * k['perna']; dy = f(m['UpperLeg'][1]) - m['UpperLeg'][1]; yh = m['hips'][1]
        for a in ('LowerLeg', 'UpperLeg'): m[a][1] = f(m[a][1])
        for a in ('UpperLeg', 'LowerLeg', 'Foot', 'Toes'): m[a][0] *= k['quadril']
        for a in ('hips', 'spine', 'chest', 'upperChest', 'neck', 'head', 'Shoulder', 'UpperArm', 'LowerArm', 'Hand'): m[a][1] = yh + dy + (m[a][1] - yh) * k['tronco']
        x0 = m['UpperArm'][0]; m['Shoulder'][0] *= k['ombro']; nx = x0 * k['ombro']
        for a in ('LowerArm', 'Hand'): m[a][0] = nx + (m[a][0] - x0) * k['braco']
        m['UpperArm'][0] = nx; s.m = m
        s.nomes, s.pai = _nomes(); s.idx = {n: i for i, n in enumerate(s.nomes)}; pos = np.zeros((len(s.nomes), 3))
        for i, n in enumerate(s.nomes):
            if n in m: pos[i] = m[n]; continue
            if n == 'jaw': pos[i] = m['head'] + [0, .055, .03]; continue
            sg = 1. if n.startswith('left') else -1.; b = n.replace('left', '').replace('right', ''); v = m.get(b)
            if v is None: d = next(q for q in DEDOS if b.startswith(q)); v = m['Hand'] + np.array(MAO[d][FAL.index(b[len(d):])]) * k['mao']
            pos[i] = v * [sg, 1, 1]
        s.J = pos; s.nc = len(s.nomes)
        # ---- interface usada pelo anim.py
        s.pos = pos[:22]; s.off = s.pos - np.array([s.pos[p] if p >= 0 else [0, 0, 0] for p in PAIH]); s.quadril = (s.pos[I['leftUpperLeg']] + s.pos[I['rightUpperLeg']]) / 2 - s.pos[0]
        s.perna = np.linalg.norm(s.off[I['leftLowerLeg']]) + np.linalg.norm(s.off[I['leftFoot']]); s.tz = s.pos[I['leftFoot']][1]; s.largura = abs(s.pos[I['leftFoot']][0]); s.sola = np.array([[0, -s.tz, -.040], [0, -s.tz, .085]]); s.dir = {}
        for a, b in (('leftUpperArm', 'leftLowerArm'), ('leftLowerArm', 'leftHand'), ('rightUpperArm', 'rightLowerArm'), ('rightLowerArm', 'rightHand'), ('leftUpperLeg', 'leftLowerLeg'), ('leftLowerLeg', 'leftFoot'), ('rightUpperLeg', 'rightLowerLeg'), ('rightLowerLeg', 'rightFoot')): s.dir[a] = s.off[I[b]] / np.linalg.norm(s.off[I[b]])
        # ---- ossos auxiliares: arcos nas dobras e torção do antebraço
        s.aux = []
        for sd, sg in LADOS:
            for nome, pa, fi, dl, n in s.ARCO:
                if nome == 'joelho': pa = 'UpperLeg'
                p_, f_ = (pa if pa == 'hips' else sd + pa), sd + fi; dc = np.array([sg, 0, 0]) if nome in ('ombro', 'cotovelo') else np.array([0, -1., 0]); dc2 = s._dir(f_, dc); dp = dc if nome in ('ombro', 'quadril') else s._dir(p_, dc)
                for t in np.arange(1, n + 1) / (n + 1): s.aux.append(('arco', f'{sd}_{nome}_{t:.2f}', s.idx[p_], s.idx[f_], dp, dc2, dl, t))
            for t in (1 / 3, 2 / 3, 1.): s.aux.append(('torce', f'{sd}_antebraco_{t:.2f}', s.idx[sd + 'LowerArm'], s.idx[sd + 'Hand'], np.array([sg, 0, 0]), None, 0, t))
        r = []
        for tp, n, a, b, dp, dc, dl, t in s.aux:
            if tp == 'arco': j = s.J[b]; A_, B_ = j - dp * dl, j + dc * dl; r.append((1 - t) ** 2 * A_ + 2 * t * (1 - t) * j + t * t * B_)
            else: r.append(s.J[a] + (s.J[b] - s.J[a]) * t)
        s.Jaux = np.array(r); s.naux = [x[1] for x in s.aux]; s.todos = s.nomes + s.naux; s.R0 = np.concatenate([s.J, s.Jaux]); s.cab0 = np.array(MOLDE['head'], float); s.sobe_cab = float(s.J[I['head']][1] - s.cab0[1]); s.R0[I['head']] = s.cab0; s.R0[s.nomes.index('jaw')] = s.cab0 + [0, .055, .03];  # a cabeça (e tudo que vai nela) é desenhada sempre no mesmo lugar do molde
        s.id = {n: i for i, n in enumerate(s.todos)}; s.extra_n, s.extra_p, s.extra_j = [], [], []
    def _dir(s, n, d):
        f = {'UpperArm': 'LowerArm', 'LowerArm': 'Hand', 'UpperLeg': 'LowerLeg', 'LowerLeg': 'Foot'}; b = n.replace('left', '').replace('right', '')
        if b not in f: return d
        v = s.J[s.idx[n.replace(b, f[b])]] - s.J[s.idx[n]]; return v / np.linalg.norm(v)
    def junta_solta(s, nome, pai, pos):
        """osso a mais (mecha solta, brinco, cordão). A física cuida dele"""
        s.extra_n.append(nome); s.extra_p.append(s.id[pai]); s.extra_j.append(np.asarray(pos, float)); s.id[nome] = len(s.todos) + len(s.extra_n) - 1; return s.id[nome]
    @property
    def descanso(s): return np.concatenate([s.R0, np.array(s.extra_j).reshape(-1, 3)])
    def fk(s, ql, raiz, estica=None):
        """rotações locais (F, 22, 4) + posição da bacia (F, 3) -> globais. estica = {'left': (F,), 'right': (F,)}: quanto o braço cresce em cada quadro (1 = nada)"""
        F = len(ql); G = np.zeros((F, 22, 4)); P = np.zeros((F, 22, 3)); G[:, 0] = ql[:, 0]; P[:, 0] = raiz; k = {I[sd + j]: np.asarray(v, float)[:, None] for sd, v in (estica or {}).items() for j in ('LowerArm', 'Hand')}
        for i in range(1, 22): p = PAIH[i]; G[:, i] = qmul(G[:, p], ql[:, i]); P[:, i] = P[:, p] + qrot(G[:, p], np.broadcast_to(s.off[i], (F, 3)) * k.get(i, 1.))
        return G, P
    def locais(s, G):
        q = G.copy()
        for i in range(1, 22): q[:, i] = qmul(qinv(G[:, PAIH[i]]), G[:, i])
        return qn(q)
    def ossos(s, G, P, dedos=None, queixo=None):
        """globais das 22 juntas -> rotação (F, n, 4) e posição (F, n, 3) de todos os ossos, com dedos, mandíbula e auxiliares"""
        F = len(G); n = len(s.todos); Q = np.zeros((F, n, 4)); T = np.zeros((F, n, 3)); Q[:, :22] = G; T[:, :22] = P; dq = dedos or {}
        for i in range(22, s.nc):
            p = s.pai[i]; T[:, i] = T[:, p] + qrot(Q[:, p], np.broadcast_to(s.J[i] - s.J[p], (F, 3))); d = dq.get(s.nomes[i])
            if s.nomes[i] == 'jaw' and queixo is not None: d = eixo(np.broadcast_to([1., 0, 0], (F, 3)), np.asarray(queixo))
            Q[:, i] = Q[:, p] if d is None else qmul(Q[:, p], np.broadcast_to(d, (F, 4)))
        for k, (tp, nm, a, b, dp, dc, dl, t) in enumerate(s.aux):
            i = s.nc + k
            if tp == 'arco':
                u0 = qrot(Q[:, a], np.broadcast_to(dp, (F, 3))); u1 = qrot(Q[:, b], np.broadcast_to(dc, (F, 3))); j = T[:, b]; A_, B_ = j - u0 * dl, j + u1 * dl; T[:, i] = (1 - t) ** 2 * A_ + 2 * t * (1 - t) * j + t * t * B_; q = slerp(Q[:, a], Q[:, b], np.full(F, t)); d0 = (1 - t) * dp + t * dc; d0 = d0 / np.linalg.norm(d0); tg = (1 - t) * u0 + t * u1; Q[:, i] = qn(qmul(entre(qrot(q, np.broadcast_to(d0, (F, 3))), tg), q))
            else:
                l = qmul(qinv(Q[:, a]), Q[:, b]); tw = np.arctan2((l[:, 1:] * dp).sum(1), l[:, 0]) * 2; tw = (tw + np.pi) % (2 * np.pi) - np.pi; Q[:, i] = qmul(Q[:, a], eixo(np.broadcast_to(dp, (F, 3)), tw * t)); T[:, i] = T[:, a] + (T[:, b] - T[:, a]) * t
        return Q, T
    def matrizes(s, Q, T):
        """(F, n, 12) que levam da pose de descanso para a pose"""
        R = qmat(Q); K = np.zeros(Q.shape[:2] + (12,), np.float32); tr = T - np.einsum('fnab,nb->fna', R, s.descanso[:Q.shape[1]]); K[..., [0, 1, 2, 4, 5, 6, 8, 9, 10]] = R.reshape(R.shape[:2] + (9,)); K[..., [3, 7, 11]] = tr; return K
    # ---- pesos
    def membro(s, qual, sd, v):
        """pesos ao longo do braço ou da perna. v = distância (m) do ombro/quadril, positiva para a ponta. -> j (N, 4), w (N, 4)"""
        v = np.asarray(v, float).ravel(); br = qual == 'braco'; a, b, c, pa = (sd + 'UpperArm', sd + 'LowerArm', sd + 'Hand', sd + 'Shoulder') if br else (sd + 'UpperLeg', sd + 'LowerLeg', sd + 'Foot', 'hips'); l1 = np.linalg.norm(s.J[s.idx[b]] - s.J[s.idx[a]]); l2 = np.linalg.norm(s.J[s.idx[c]] - s.J[s.idx[b]]); no = []
        d1, n1, k1 = (.050, 4, 'ombro') if br else (.042, 3, 'quadril'); d2, n2, k2 = (.050, 4, 'cotovelo') if br else (.048, 4, 'joelho'); no.append((-d1, pa)); no += [(-d1 + 2 * d1 * t, f'{sd}_{k1}_{t:.2f}') for t in np.arange(1, n1 + 1) / (n1 + 1)]; no += [(d1, a), (l1 - d2, a)]; no += [(l1 - d2 + 2 * d2 * t, f'{sd}_{k2}_{t:.2f}') for t in np.arange(1, n2 + 1) / (n2 + 1)]; no.append((l1 + d2, b))
        if br: no += [(max(l1 + l2 * t, l1 + d2 + .004 * (i + 1)), f'{sd}_antebraco_{t:.2f}') for i, t in enumerate((1 / 3, 2 / 3, 1.)) if l1 + l2 * t > l1 + d2]
        else: no.append((l1 + l2, b))
        x = np.array([q[0] for q in no]); ids = np.array([s.id[q[1]] for q in no]); k = np.clip(np.searchsorted(x, v) - 1, 0, len(x) - 2); f = np.clip((v - x[k]) / np.maximum(x[k + 1] - x[k], 1e-9), 0, 1); j = np.zeros((len(v), 4), int); w = np.zeros((len(v), 4)); j[:, 0], j[:, 1] = ids[k], ids[k + 1]; w[:, 0], w[:, 1] = 1 - f, f; return j, w
    def tronco(s, p, ombro=True, gola=False):
        """pesos do tronco pela altura; perto do ombro a clavícula ajuda"""
        p = np.asarray(p, float); y = p[:, 1]; n = ['hips', 'spine', 'chest', 'upperChest', 'neck']; h = [s.J[s.idx[k]][1] for k in n]; c = [h[0] + .005, (h[1] + h[2]) / 2 - .005, (h[2] + h[3]) / 2, (h[3] + h[4]) / 2 - .01, h[4] + .035]; N = len(p); W = np.zeros((N, len(s.todos) + len(s.extra_n)))
        k = np.clip(np.searchsorted(c, y) - 1, 0, 3); f = np.clip((y - np.take(c, k)) / np.take(np.diff(c), k), 0, 1); f = f * f * (3 - 2 * f); i = np.array([s.id[q] for q in n]); r = np.arange(N); W[r, i[k]] = 1 - f; W[r, i[k + 1]] = f
        if not gola: W[:, s.id['upperChest']] += W[:, s.id['neck']]; W[:, s.id['neck']] = 0
        if ombro:
            for sd, sg in LADOS: jx = abs(s.J[s.idx[sd + 'UpperArm']][0]); jy = s.J[s.idx[sd + 'UpperArm']][1]; u = np.clip((p[:, 0] * sg - jx * .45) / (jx * .55), 0, 1) * np.clip((y - (jy - .10)) / .08, 0, 1); u = u * u * (3 - 2 * u) * .85; W *= (1 - u)[:, None]; W[:, s.id[sd + 'Shoulder']] += u
        return top4(W)
    def rigido(s, nome, n): j = np.zeros((n, 4), int); w = np.zeros((n, 4)); j[:, 0] = s.id[nome]; w[:, 0] = 1; return j, w
    def mao(s, sd, p):
        """pesos da mão: cada dedo segue as suas falanges, a palma segue o punho"""
        p = np.asarray(p, float); N = len(p); W = np.zeros((N, len(s.todos) + len(s.extra_n))); h = s.J[s.idx[sd + 'Hand']]; sg = 1. if sd == 'left' else -1.; d = []; nm = []; mk = s.prop['mao']
        for f in DEDOS:
            q = [h + np.array(v) * [sg, 1, 1] * mk for v in MAO[f]]
            for k in range(3): a, b = q[k], q[k + 1]; ab = b - a; t = np.clip((p - a) @ ab / (ab @ ab), 0 if k else -.2, 1); d.append(np.linalg.norm(p - a - t[:, None] * ab, axis=1)); nm.append(sd + f + FAL[k])
        d = np.array(d).T; pal = np.maximum(np.linalg.norm((p - (h + np.array([.030, 0, 0]) * [sg, 1, 1] * mk)) / (np.array([.026, .030, .030]) * mk), axis=1) - 1, 0) * .02; D_ = np.c_[d, pal]; dm = D_.min(1, keepdims=True); df = d.reshape(N, len(DEDOS), 3).min(2); pen = np.repeat(np.exp(-(df - df.min(1, keepdims=True)) / (.0013 * mk)), 3, 1)  # dedo não puxa a pele do vizinho
        w = np.exp(-(D_ - dm) / (.0032 * mk)); w[:, :-1] *= pen; w[w < .02] = 0; w /= w.sum(1, keepdims=True)
        for k, n in enumerate(nm): W[:, s.id[n]] += w[:, k]
        W[:, s.id[sd + 'Hand']] += w[:, -1]; return top4(W)
def top4(W):
    o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); return o, w / np.maximum(w.sum(1, keepdims=True), 1e-9)

# ---------------------------------------------------------------- medir as articulações (graus) a partir das rotações locais
def _tw(q, ax): ax = np.asarray(ax, float); return np.degrees((np.arctan2((q[..., 1:] * ax).sum(-1), q[..., 0]) * 2 + np.pi) % (2 * np.pi) - np.pi)
def angulos(esq, q):
    """q = rotações locais (F, 22, 4) -> {medida: graus por quadro}"""
    F = len(q); v = lambda i, d: qrot(q[:, i], np.broadcast_to(np.asarray(d, float), (F, 3))); r = {}; o = q[:, I['spine']]; o = qmul(qmul(o, q[:, I['chest']]), q[:, I['upperChest']]); pc = qmul(q[:, I['neck']], q[:, I['head']])
    for n, c in (('coluna', o), ('cabeca', pc)): f = qrot(c, np.broadcast_to([0, 0, 1.], (F, 3))); u = qrot(c, np.broadcast_to([0, 1., 0], (F, 3))); r[n + '_giro'] = np.degrees(np.arctan2(f[:, 0], f[:, 2])); r[n + '_frente'] = np.degrees(np.arctan2(u[:, 2], u[:, 1])); r[n + '_lado'] = np.degrees(np.arcsin(np.clip(-u[:, 0], -1, 1)))
    for sd, sg in LADOS:
        a, b, h = I[sd + 'UpperArm'], I[sd + 'LowerArm'], I[sd + 'Hand']; s_ = qmul(q[:, I[sd + 'Shoulder']], q[:, a]); d = qrot(s_, np.broadcast_to(esq.dir[sd + 'UpperArm'], (F, 3))); r[sd + '_braco_eleva'] = np.degrees(np.arccos(np.clip(-d[:, 1], -1, 1))); r[sd + '_braco_atras'] = np.degrees(np.arcsin(np.clip(-d[:, 2], -1, 1))) * (d[:, 1] < .3); f = v(b, [sg, 0, 0]); r[sd + '_cotovelo'] = np.degrees(np.arccos(np.clip(f[:, 0] * sg, -1, 1))); w = v(h, [sg, 0, 0]); r[sd + '_punho'] = np.degrees(np.arccos(np.clip(w[:, 0] * sg, -1, 1))); r[sd + '_punho_giro'] = _tw(q[:, h], [sg, 0, 0])
        a, b, h = I[sd + 'UpperLeg'], I[sd + 'LowerLeg'], I[sd + 'Foot']; d = v(a, [0, -1., 0]); r[sd + '_quadril_frente'] = np.degrees(np.arctan2(d[:, 2], -d[:, 1])); r[sd + '_quadril_abre'] = np.degrees(np.arcsin(np.clip(d[:, 0] * sg, -1, 1))); k = v(b, [0, -1., 0]); r[sd + '_joelho'] = np.degrees(np.arctan2(-k[:, 2], -k[:, 1])); r[sd + '_tornozelo'] = _tw(q[:, h], [1., 0, 0])
    return r
# o que a conferência aceita: a tabela acima com 5 graus de folga (quadril e tornozelo com um pouco mais, porque a perna do boneco é curta)
FAIXA = dict(coluna_giro=(-35, 35), coluna_frente=(-35, 80), coluna_lado=(-35, 35), cabeca_giro=(-80, 80), cabeca_frente=(-50, 50), cabeca_lado=(-45, 45), braco_eleva=(0, 180), braco_atras=(-91, 55), cotovelo=(0, 150), punho=(0, 75), punho_giro=(-85, 85), quadril_frente=(-35, 120), quadril_abre=(-25, 45), joelho=(-6, 150), tornozelo=(-28, 52))
def fora_da_faixa(esq, q):
    """lista o que passou da amplitude de uma pessoa: (medida, pior valor, limite, segundos fora a 60 q/s)"""
    o = []
    for n, v in angulos(esq, q).items():
        k = n.replace('left_', '').replace('right_', ''); a, b = FAIXA[k]; x = np.maximum(a - v, v - b);
        if x.max() > .5: i = int(x.argmax()); o.append((n, float(v[i]), (a, b), float((x > .5).sum() / 60), i / 60))
    return o
def centro_massa(esq, P):
    """centro de massa por quadro (F, 3)"""
    c = np.zeros((len(P), 3)); t = 0; m = lambda a, b, k=.5: P[:, I[a]] * (1 - k) + P[:, I[b]] * k
    for a, b, w, k in (('hips', 'spine', MASSA['hips'], .2), ('spine', 'chest', MASSA['spine'], .5), ('chest', 'upperChest', MASSA['chest'], .5), ('upperChest', 'neck', MASSA['upperChest'], .5), ('neck', 'head', MASSA['head'], 1.6)): c += m(a, b, k) * w; t += w
    for sd, _ in LADOS:
        for a, b, w, k in (('UpperArm', 'LowerArm', MASSA['UpperArm'], .436), ('LowerArm', 'Hand', MASSA['LowerArm'], .43), ('LowerArm', 'Hand', MASSA['Hand'], 1.2), ('UpperLeg', 'LowerLeg', MASSA['UpperLeg'], .433), ('LowerLeg', 'Foot', MASSA['LowerLeg'], .433), ('Foot', 'Toes', MASSA['Foot'], .5)): c += m(sd + a, sd + b, k) * w; t += w
    return c / t
