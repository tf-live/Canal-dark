"""Leitor enxuto de FBX binario: esqueleto + curvas de animacao -> rotacoes e posicoes globais por quadro."""
import struct, zlib, sys, numpy as np
KT = 46186158000

def _prop(b, o):
    t = b[o:o + 1]; o += 1
    if t == b'Y': return struct.unpack_from('<h', b, o)[0], o + 2
    if t in (b'C', b'B'): return b[o], o + 1
    if t == b'I': return struct.unpack_from('<i', b, o)[0], o + 4
    if t == b'F': return struct.unpack_from('<f', b, o)[0], o + 4
    if t == b'D': return struct.unpack_from('<d', b, o)[0], o + 8
    if t == b'L': return struct.unpack_from('<q', b, o)[0], o + 8
    if t in (b'S', b'R'):
        n = struct.unpack_from('<I', b, o)[0]; v = b[o + 4:o + 4 + n]; return (v.decode('utf8', 'replace') if t == b'S' else v), o + 4 + n
    if t in (b'f', b'd', b'l', b'i', b'b'):
        n, enc, m = struct.unpack_from('<III', b, o); o += 12; d = b[o:o + m] if enc else b[o:o + n * {b'f': 4, b'd': 8, b'l': 8, b'i': 4, b'b': 1}[t]]; o += len(d); d = zlib.decompress(d) if enc else d
        return np.frombuffer(d, {b'f': '<f4', b'd': '<f8', b'l': '<i8', b'i': '<i4', b'b': 'u1'}[t], n), o
    raise ValueError(f'propriedade desconhecida {t}')

class No:
    __slots__ = ('nome', 'p', 'f')
    def __init__(s, nome, p, f): s.nome, s.p, s.f = nome, p, f
    def um(s, n): return next((x for x in s.f if x.nome == n), None)
    def todos(s, n): return [x for x in s.f if x.nome == n]

def ler(arq, so=('Objects', 'Connections', 'GlobalSettings', 'Definitions')):
    b = open(arq, 'rb').read()
    if not b.startswith(b'Kaydara FBX Binary'): raise ValueError('nao e FBX binario')
    ver = struct.unpack_from('<I', b, 23)[0]; g = ver >= 7500; fmt, tam = ('<QQQB', 25) if g else ('<IIIB', 13)
    def no(o, nivel):
        fim, np_, lp, ln = struct.unpack_from(fmt, b, o)
        if fim == 0: return None, o + tam
        nome = b[o + tam:o + tam + ln].decode('ascii', 'replace'); q = o + tam + ln
        if nivel == 0 and nome not in so: return No(nome, [], []), fim
        if nivel == 1 and nome in ('Geometry', 'Material', 'Texture', 'Video', 'Deformer', 'Pose'):
            return No(nome, [], []), fim
        p = []
        for _ in range(np_): v, q = _prop(b, q); p.append(v)
        f = []
        while q < fim:
            x, q = no(q, nivel + 1)
            if x is None: break
            f.append(x)
        return No(nome, p, f), fim
    o = 27; r = {}
    while o < len(b) - 160:
        x, o = no(o, 0)
        if x is None: break
        r[x.nome] = x
    return ver, r

def P70(n):
    q = n.um('Properties70'); return {x.p[0]: x.p[4:] for x in q.f if x.nome == 'P'} if q else {}

# ordem de rotacao do FBX: 0 = XYZ (aplica X, depois Y, depois Z) -> R = Rz Ry Rx
ORD = {0: 'xyz', 1: 'xzy', 2: 'yzx', 3: 'yxz', 4: 'zxy', 5: 'zyx'}
def rot(e, ordem=0):
    e = np.radians(np.asarray(e, float)); R = np.broadcast_to(np.eye(3), e.shape[:-1] + (3, 3)).copy()
    for ax in ORD[ordem]:
        i = 'xyz'.index(ax); c, s = np.cos(e[..., i]), np.sin(e[..., i]); M = np.zeros(e.shape[:-1] + (3, 3)); j, k = (i + 1) % 3, (i + 2) % 3; M[..., i, i] = 1; M[..., j, j] = c; M[..., k, k] = c; M[..., j, k] = -s; M[..., k, j] = s; R = M @ R
    return R

def animacao(arq, fps=60, log=False):
    """-> dict(nomes, pai, G (F,N,3,3), P (F,N,3), G0/P0 = pose parada dos valores Lcl, dur, cima)"""
    ver, d = ler(arq); ob = d['Objects']; con = d['Connections'].todos('C'); gs = P70(d['GlobalSettings']) if 'GlobalSettings' in d else {}
    mod = {x.p[0]: x for x in ob.todos('Model')}; cn = {x.p[0]: x for x in ob.todos('AnimationCurveNode')}; cv = {x.p[0]: x for x in ob.todos('AnimationCurve')}; lay = {x.p[0]: x for x in ob.todos('AnimationLayer')}; stk = {x.p[0]: x for x in ob.todos('AnimationStack')}
    pai, liga, eixo, camada, pilha = {}, {}, {}, {}, {}
    for c in con:
        k, a, b = c.p[0], c.p[1], c.p[2]
        if a in mod and b in mod: pai[a] = b
        elif a in cn and b in mod and k == 'OP': liga.setdefault(b, {}).setdefault(c.p[3], []).append(a)
        elif a in cv and b in cn: eixo.setdefault(b, {})[c.p[3]] = a
        elif a in cn and b in lay: camada[a] = b
        elif a in lay and b in stk: pilha.setdefault(b, []).append(a)
    ids = list(mod); ordem = []; visto = set()
    def vis(i):
        if i in visto: return
        if i in pai: vis(pai[i])
        visto.add(i); ordem.append(i)
    [vis(i) for i in ids]; ix = {i: k for k, i in enumerate(ordem)}; nomes = [mod[i].p[1].split('\x00')[0] for i in ordem]; pp = [ix[pai[i]] if i in pai else -1 for i in ordem]
    t0, t1 = 9e30, -9e30
    for x in cv.values():
        kt = x.um('KeyTime').p[0]
        if len(kt): t0 = min(t0, kt[0]); t1 = max(t1, kt[-1])
    if t1 < t0: t0, t1 = 0, 0
    dur = (t1 - t0) / KT; T = np.arange(0, dur + 1e-6, 1 / fps); F = max(1, len(T)); T = T if len(T) else np.zeros(1)
    def canal(i, prop, padrao):
        o = np.tile(np.asarray(padrao, float), (F, 1))
        for a in liga.get(i, {}).get(prop, []):
            for e, nome in enumerate(('d|X', 'd|Y', 'd|Z')):
                c = eixo.get(a, {}).get(nome)
                if c is None:
                    continue
                kt = (cv[c].um('KeyTime').p[0].astype(np.float64) - t0) / KT; kv = cv[c].um('KeyValueFloat').p[0].astype(np.float64)
                if len(kt) and len(kt) == len(kv): o[:, e] = np.interp(T, kt, kv)
        return o
    N = len(ordem); G = np.zeros((F, N, 3, 3)); Pg = np.zeros((F, N, 3)); G0 = np.zeros((N, 3, 3)); P0 = np.zeros((N, 3)); S0 = np.ones((N, 3)); anim = np.zeros(N, bool); esc = np.ones((N,))
    for k, i in enumerate(ordem):
        m = mod[i]; q = P70(m); g = lambda n, v: np.array(q.get(n, v)[:3], float) if n in q else np.array(v, float)
        t, r, s_ = g('Lcl Translation', (0, 0, 0)), g('Lcl Rotation', (0, 0, 0)), g('Lcl Scaling', (1, 1, 1)); pre, pos = g('PreRotation', (0, 0, 0)), g('PostRotation', (0, 0, 0)); od = int(q.get('RotationOrder', [0])[0]); roff, rpiv = g('RotationOffset', (0, 0, 0)), g('RotationPivot', (0, 0, 0))
        anim[k] = i in liga; tt, rr = canal(i, 'Lcl Translation', t), canal(i, 'Lcl Rotation', r); Rp, Ro = rot(pre, 0), rot(pos, 0).T
        def loc(tt, rr): R = Rp @ rot(rr, od) @ Ro; x = tt + roff + rpiv - np.einsum('...ab,b->...a', R, rpiv); return R, x
        R, x = loc(tt, rr); Rz, xz = loc(t[None], r[None]); p = pp[k]
        if p < 0: G[:, k] = R; Pg[:, k] = x; G0[k] = Rz[0]; P0[k] = xz[0]; S0[k] = s_
        else: G[:, k] = G[:, p] @ R; Pg[:, k] = Pg[:, p] + np.einsum('fab,fb->fa', G[:, p], x * S0[p]); G0[k] = G0[p] @ Rz[0]; P0[k] = P0[p] + G0[p] @ (xz[0] * S0[p]); S0[k] = S0[p] * s_
    return dict(ver=ver, nomes=nomes, pai=pp, G=G, P=Pg, G0=G0, P0=P0, dur=dur, F=F, cima=int(gs.get('UpAxis', [1])[0]), frente=int(gs.get('FrontAxis', [2])[0]), unidade=float(gs.get('UnitScaleFactor', [1.])[0]), anim=anim)

if __name__ == '__main__':
    a = animacao(sys.argv[1]); print('versao', a['ver'], 'dur', round(a['dur'], 2), 's', a['F'], 'quadros; cima', a['cima'], 'frente', a['frente'], 'unidade', a['unidade'], 'ossos', len(a['nomes']), 'animados', int(a['anim'].sum()))
    for i, n in enumerate(a['nomes'][:int(sys.argv[2]) if len(sys.argv) > 2 else 90]): print(i, n, '<-', a['nomes'][a['pai'][i]] if a['pai'][i] >= 0 else '-', np.round(a['P0'][i], 1), np.round(a['P'][0, i], 1), '*' if a['anim'][i] else '')
