"""Bibliotecas profissionais de movimento humano (corpo inteiro + dedos), com licenca livre para uso comercial:
  Microsoft Rocketbox (MIT, 2020) e Overte (Apache 2.0). Le o FBX, passa para o formato neutro do anim.py e guarda em cache."""
import numpy as np, os, functools
import anim as A
from anim import I, HUM, qmul, qinv, qrot, qn, matq, qmat, eixo, entre, slerp, continuo, Clip
from scipy.ndimage import gaussian_filter1d as gf
AQ = os.path.dirname(os.path.abspath(__file__)); FONTE = os.environ.get('ATORES_FONTE', '/home/claude/base3d/fontes/'); CACHE = os.path.join(AQ, 'base', 'atores'); os.makedirs(CACHE, exist_ok=True)
RB = FONTE + 'rocketbox/Assets/Animations/all_animations_max_motextr_'; OV = FONTE + 'overte/interface/resources/avatar/animations/'
FPS = 60
# colunas = para onde vao os eixos locais X, Y, Z do osso na pose de T
c_ = lambda x, y, z: np.stack([np.array(x, float), np.array(y, float), np.array(z, float)], 1)
_TR = dict(tronco=c_((0, 1, 0), (0, 0, 1), (1, 0, 0)), bracoL=c_((1, 0, 0), (0, 0, -1), (0, 1, 0)), bracoR=c_((-1, 0, 0), (0, 0, -1), (0, -1, 0)), maoL=c_((1, 0, 0), (0, -1, 0), (0, 0, -1)), maoR=c_((-1, 0, 0), (0, -1, 0), (0, 0, 1)), perna=c_((0, -1, 0), (0, 0, 1), (-1, 0, 0)), dedao=c_((0, 0, 1), (0, 1, 0), (-1, 0, 0)))
_RB = dict(hips=('Pelvis', 'tronco'), spine=('Spine', 'tronco'), chest=('Spine1', 'tronco'), upperChest=('Spine2', 'tronco'), neck=('Neck', 'tronco'), head=('Head', 'tronco'))
for h, s in (('left', 'L'), ('right', 'R')):
    _RB.update({h + 'Shoulder': (s + ' Clavicle', 'braco' + s), h + 'UpperArm': (s + ' UpperArm', 'braco' + s), h + 'LowerArm': (s + ' Forearm', 'braco' + s), h + 'Hand': (s + ' Hand', 'mao' + s), h + 'UpperLeg': (s + ' Thigh', 'perna'), h + 'LowerLeg': (s + ' Calf', 'perna'), h + 'Foot': (s + ' Foot', 'perna'), h + 'Toes': (s + ' Toe0', 'dedao')})
_OV = dict(hips='Hips', spine='Spine', chest='Spine1', upperChest='Spine2', neck='Neck', head='Head')
for h, s in (('left', 'Left'), ('right', 'Right')): _OV.update({h + 'Shoulder': s + 'Shoulder', h + 'UpperArm': s + 'Arm', h + 'LowerArm': s + 'ForeArm', h + 'Hand': s + 'Hand', h + 'UpperLeg': s + 'UpLeg', h + 'LowerLeg': s + 'Leg', h + 'Foot': s + 'Foot', h + 'Toes': s + 'ToeBase'})
DIRS = dict(leftUpperArm=(1, 0, 0), leftLowerArm=(1, 0, 0), rightUpperArm=(-1, 0, 0), rightLowerArm=(-1, 0, 0), leftUpperLeg=(0, -1, 0), leftLowerLeg=(0, -1, 0), rightUpperLeg=(0, -1, 0), rightLowerLeg=(0, -1, 0))

def _media(R): U, s, V = np.linalg.svd(R.mean(0)); return U @ np.diag([1, 1, np.linalg.det(U @ V)]) @ V
def _nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
@functools.lru_cache(None)
def _calibra(g):
    """pose de T do esqueleto Rocketbox; cabeca, pescoco e clavicula partem da postura parada do ator"""
    import fbx
    a = fbx.animacao(f'{RB}static/{g}_idle_breathe_01.max.fbx', FPS); N = {n.replace('Bip01 ', ''): i for i, n in enumerate(a['nomes'])}; T = {}
    for h, (n, k) in _RB.items():
        T[h] = _TR[k]
        if h in ('neck', 'head'): M = _media(a['G'][:, N[n]]); an = np.arctan2(M[2, 0], M[1, 0]); c, s = np.cos(an), np.sin(an); T[h] = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]) @ _TR[k]
        if 'Shoulder' in h: T[h] = _media(a['G'][:, N[n]])
    # claviculas simetricas
    m = np.diag([-1., 1, 1]); fl = np.diag([1., 1, -1]); L_, R_ = T['leftShoulder'], T['rightShoulder']; U, s, V = np.linalg.svd(L_ + m @ R_ @ fl); L2 = U @ V; T['leftShoulder'] = L2; T['rightShoulder'] = m @ L2 @ fl; return T

def _dedos(P, G, Rm, base, poleg, sg):
    """angulos dos dedos no quadro da mao. base = [(mcp, pip, dip, eixo local do ultimo osso, osso)] x4; poleg = idem. -> (F, 25): 4 x (abre, dobra1, dobra2, dobra3) graus + 3 direcoes do polegar"""
    F = len(P); o = np.zeros((F, 25)); loc = lambda v: np.einsum('fba,fb->fa', Rm, v)
    for k, (i1, i2, i3, ax) in enumerate(base):
        d1, d2 = _nrm(loc(P[:, i2] - P[:, i1])), _nrm(loc(P[:, i3] - P[:, i2])); d3 = _nrm(loc(np.einsum('fab,b->fa', G[:, i3], ax))); a = [np.degrees(np.arctan2(-d[:, 1], d[:, 0] * sg)) for d in (d1, d2, d3)]; w = lambda x: (x + 100) % 360 - 100
        o[:, 4 * k] = np.degrees(np.arcsin(np.clip(d1[:, 2], -1, 1))); o[:, 4 * k + 1] = w(a[0]); o[:, 4 * k + 2] = w(a[1] - a[0]); o[:, 4 * k + 3] = w(a[2] - a[1])
    i1, i2, i3, ax = poleg; o[:, 16:19] = _nrm(loc(P[:, i2] - P[:, i1])); o[:, 19:22] = _nrm(loc(P[:, i3] - P[:, i2])); o[:, 22:25] = _nrm(loc(np.einsum('fab,b->fa', G[:, i3], ax))); return o

def ator(nome):
    """'rb:m_gestic_talk_excited_01' ou 'ov:talk' -> dict neutro (mesmo formato do anim.cmu) + dedos (F, 2, 25)"""
    f = f"{CACHE}/{nome.replace(':', '_').replace(' ', '_')}.npz"
    if not os.path.exists(f):
        import fbx
        fonte, n = nome.split(':')
        if fonte == 'rb':
            arq = next(p for p in (f'{RB}{q}/{n}.max.fbx' for q in ('static', 'xy', 'xyz')) if os.path.exists(p)); a = fbx.animacao(arq, FPS); N = {x.replace('Bip01 ', ''): i for i, x in enumerate(a['nomes'])}; T = _calibra(n[0]); G, P = a['G'], a['P']; ix = {h: N[b] for h, (b, _) in _RB.items()}; X = np.array([1., 0, 0])
            ded = [([(N[f'{s} Finger{k}'], N[f'{s} Finger{k}1'], N[f'{s} Finger{k}2'], X) for k in (1, 2, 3, 4)], (N[f'{s} Finger0'], N[f'{s} Finger01'], N[f'{s} Finger02'], X)) for s in 'LR']
        else:
            a = fbx.animacao(f'{OV}{n}.fbx', FPS); N = {x: i for i, x in enumerate(a['nomes'])}; G, P = a['G'], a['P']; ix = {h: N[b] for h, b in _OV.items()}; T = {h: a['G0'][ix[h]] for h in ix}; ded = []
            for s in ('Left', 'Right'):
                q = []
                for k in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb'): i = [N[f'{s}Hand{k}{j}'] for j in (1, 2, 3)]; ax = _nrm(a['G0'][i[1]].T @ (a['P0'][i[2]] - a['P0'][i[1]])); q.append((*i, ax))
                ded.append((q[:4], q[4]))
        D = np.stack([G[:, ix[h]] @ T[h].T for h in HUM], 1); q = continuo(matq(D)); H = [_dedos(P, G, D[:, I[h + 'Hand']], b, t, sg) for (b, t), h, sg in zip(ded, ('left', 'right'), (1, -1))]
        j = lambda h: P[:, ix[h]]; perna = np.mean([np.linalg.norm(a['P0'][ix[s + 'UpperLeg']] - a['P0'][ix[s + 'LowerLeg']]) + np.linalg.norm(a['P0'][ix[s + 'LowerLeg']] - a['P0'][ix[s + 'Foot']]) for s in ('left', 'right')])
        quad = (j('leftUpperLeg') + j('rightUpperLeg')) / 2; tz = np.stack([j('leftFoot'), j('rightFoot')], 1); toe = np.stack([j('leftToes'), j('rightToes')], 1); chao = np.percentile(toe[..., 1], 4); bs = np.percentile(np.minimum(tz[:, 0, 1], tz[:, 1, 1]), 8)
        np.savez_compressed(f, q=q.astype(np.float32), quadril=((quad - [0, bs, 0]) / perna).astype(np.float32), tz=((tz - [0, bs, 0]) / perna).astype(np.float32), toe=((toe - [0, chao, 0]) / perna).astype(np.float32), dn=list(DIRS), dv=np.array(list(DIRS.values()), float), dedos=np.stack(H, 1).astype(np.float32))
    z = np.load(f, allow_pickle=True); return {k: z[k] for k in z.files}
_mem = {}
def pega(nome):
    """a captura vem a 30 quadros por segundo: uma suavizada curta tira o degrau entre os quadros sem comer o gesto"""
    if nome not in _mem:
        R = dict(ator(nome)); q = continuo(R['q'].astype(float)); sg = np.full(22, 1.25); sg[[I['hips'], I['spine'], I['chest']]] = 1.9; sg[[I['leftHand'], I['rightHand']]] = 1.1; R['q'] = qn(np.stack([gf(q[:, i], sg[i], axis=0, mode='nearest') for i in range(22)], 1))
        for k, s in (('quadril', 1.7), ('tz', 1.2), ('toe', 1.2)): R[k] = gf(R[k].astype(float), s, axis=0, mode='nearest')
        d = gf(R['dedos'].astype(float), 1.4, axis=0, mode='nearest')
        for j in (16, 19, 22): d[:, :, j:j + 3] = _nrm(d[:, :, j:j + 3])
        R['dedos'] = d; _mem[nome] = R
    return _mem[nome]

def espelha(R):
    """troca esquerda e direita (reflexo no plano x = 0)"""
    par = [I[n.replace('left', '#').replace('right', 'left').replace('#', 'right')] for n in HUM]; q = R['q'][:, par] * np.array([1, 1, -1, -1.]); m = np.array([-1., 1, 1]); d = R['dedos'][:, ::-1].copy()
    for k in (16, 19, 22): d[:, :, k] *= -1
    return dict(R, q=q, quadril=R['quadril'] * m, tz=R['tz'][:, ::-1] * m, toe=R['toe'][:, ::-1] * m, dedos=d)

# ---- dedos no bonequinho
def dedos_nos(B, d, solta=1.):
    """angulos (F, 2, 25) -> {no: (F, 3, 3)} rotacoes locais"""
    o = {}; F = len(d); Hm = B.M.humano; z = np.array([0, 0, 1.]); y = np.array([0, 1., 0])
    for k, (sd, sg) in enumerate((('left', 1), ('right', -1))):
        for f, nm in enumerate(('Index', 'Middle', 'Ring', 'Little')):
            ab, a1, a2, a3 = (d[:, k, 4 * f + j] for j in range(4))
            for j, a in (('Proximal', a1), ('Intermediate', a2), ('Distal', a3)):
                n = Hm.get(f'{sd}{nm}{j}')
                if n is None: continue
                q = eixo(np.broadcast_to(z, (F, 3)), np.radians(-sg * np.clip(a, -25, 105)))
                if j == 'Proximal': q = qmul(eixo(np.broadcast_to(y, (F, 3)), np.radians(-sg * np.clip(ab, -22, 22) * solta)), q)
                o[n] = qmat(q).astype(np.float32)
        nos = [Hm.get(f'{sd}Thumb{j}') for j in ('Proximal', 'Intermediate', 'Distal')]
        if None in nos: continue
        J = B.J; r1, r2 = _nrm(J[nos[1]] - J[nos[0]]), _nrm(J[nos[2]] - J[nos[1]]); ant = np.broadcast_to([1., 0, 0, 0], (F, 4))
        for n, r, v in zip(nos, (r1, r2, r2), (d[:, k, 16:19], d[:, k, 19:22], d[:, k, 22:25])): g = entre(np.broadcast_to(r, (F, 3)), v); o[n] = qmat(qmul(qinv(ant), g)).astype(np.float32); ant = g
    return o
POSES = {}
def pose_mao(nome):
    """pose pronta de mao no mesmo formato (2, 25). indicador, medio, anelar, minimo, abertura, polegar (direcoes no quadro da mao esquerda)"""
    P_ = dict(dois=((0, 3, 2), (0, 3, 2), (75, 98, 56), (77, 96, 52), 6, ((.78, -.50, .38), (.70, -.42, -.58), (.42, -.02, -.91))), tres=((0, 3, 2), (0, 3, 2), (2, 4, 3), (77, 96, 52), 6, ((.78, -.50, .38), (.70, -.42, -.58), (.42, -.02, -.91))), quatro=((0, 3, 2), (0, 3, 2), (2, 4, 3), (4, 5, 3), 6, ((.78, -.50, .38), (.70, -.42, -.58), (.42, -.02, -.91))), apontar=((0, 3, 2), (72, 96, 56), (75, 98, 56), (77, 96, 52), 1, ((.78, -.50, .38), (.70, -.42, -.58), (.42, -.02, -.91))), punho=((70, 94, 56), (73, 96, 56), (75, 98, 56), (76, 96, 52), 0, ((.78, -.50, .38), (.70, -.42, -.58), (.42, -.02, -.91))), aberto=((4, 8, 5), (6, 10, 6), (8, 12, 7), (8, 12, 8), 7, ((.55, -.18, .82), (.70, -.16, .70), (.76, -.14, .63))), relaxado=((18, 24, 14), (24, 30, 18), (28, 34, 20), (30, 34, 20), 3, ((.66, -.38, .65), (.80, -.40, .44), (.84, -.42, .34))), joinha=((72, 95, 55), (74, 98, 55), (76, 98, 55), (76, 96, 50), 0, ((.35, .30, .89), (.22, .40, .89), (.12, .48, .87))), festa=((-2, 2, 2), (-2, 2, 2), (-2, 2, 2), (-2, 2, 2), 13, ((.40, -.05, .91), (.52, -.02, .85), (.58, 0, .81))), espalmado=((0, 3, 2), (0, 3, 2), (0, 3, 2), (2, 4, 2), 1, ((.80, -.20, .56), (.93, -.16, .33), (.96, -.12, .25))), segurar=((56, 62, 30), (60, 66, 32), (64, 70, 34), (66, 70, 34), 0, ((.55, -.62, .56), (.62, -.76, .20), (.55, -.83, -.05))), pinca=((42, 48, 22), (30, 34, 18), (24, 28, 16), (20, 24, 14), 4, ((.62, -.55, .56), (.78, -.56, .28), (.88, -.45, .12))), concha=((30, 28, 16), (32, 30, 16), (34, 30, 16), (36, 30, 16), 1, ((.70, -.45, .55), (.82, -.46, .34), (.86, -.45, .24))))[nome]
    o = np.zeros((2, 25)); ab = P_[4]
    for f in range(4): o[:, 4 * f] = ab * (1.5 - f); o[:, 4 * f + 1:4 * f + 4] = P_[f]
    for k, sg in ((0, 1), (1, -1)): o[k, 16:25] = np.concatenate([_nrm(np.array(v) * [sg, 1, 1]) for v in P_[5]])
    return o
def mistura(d, lado, pose, w):
    """pose de mao entra com peso w(F) por cima da captura"""
    k = 0 if lado == 'left' else 1; d = d.copy(); p = pose_mao(pose)[k] if isinstance(pose, str) else pose; w = np.broadcast_to(np.asarray(w, float), (len(d),))[:, None]; d[:, k] = d[:, k] * (1 - w) + p * w
    for j in (16, 19, 22): d[:, k, j:j + 3] = _nrm(d[:, k, j:j + 3])
    return d
