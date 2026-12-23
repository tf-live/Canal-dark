"""Le um arquivo VRM (licenca CC0) e devolve malhas, esqueleto, texturas e expressoes em numpy.
O modelo sai virado para +Z, com a esquerda dele em +X e a pose de T com rotacoes zeradas."""
import json, struct
import numpy as np, cv2

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def ler_glb(p):
    b = open(p, 'rb').read()
    l = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + l]); o = 20 + l
    if o < len(b):
        n = struct.unpack('<I', b[o:o + 4])[0]; return j, b[o + 8:o + 8 + n]
    return j, b''

def acesso(j, b, i):
    a = j['accessors'][i]; t = CT[a['componentType']]; n = NC[a['type']]; c = a['count']
    if 'bufferView' in a:
        v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0); sz = np.dtype(t).itemsize * n
        if st and st != sz:
            r = np.stack([np.frombuffer(b, t, n, o + k * st) for k in range(c)])
        else:
            r = np.frombuffer(b, t, c * n, o).reshape(c, n)
    else:
        r = np.zeros((c, n), t)
    r = np.array(r)
    if 'sparse' in a:
        s = a['sparse']; iv = j['bufferViews'][s['indices']['bufferView']]; vv = j['bufferViews'][s['values']['bufferView']]
        ii = np.frombuffer(b, CT[s['indices']['componentType']], s['count'], iv.get('byteOffset', 0) + s['indices'].get('byteOffset', 0))
        r[ii] = np.frombuffer(b, t, s['count'] * n, vv.get('byteOffset', 0) + s['values'].get('byteOffset', 0)).reshape(-1, n)
    if a.get('normalized') and t != np.float32:
        r = r.astype(np.float32) / np.iinfo(t).max
    return r

def imagem(j, b, i):
    v = j['bufferViews'][j['images'][i]['bufferView']]; o = v.get('byteOffset', 0)
    a = cv2.imdecode(np.frombuffer(b[o:o + v['byteLength']], np.uint8), cv2.IMREAD_UNCHANGED)
    if a.ndim == 2: a = cv2.cvtColor(a, cv2.COLOR_GRAY2BGRA)
    if a.dtype != np.uint8: a = (a / 257).astype(np.uint8)
    if a.shape[2] == 3: a = cv2.cvtColor(a, cv2.COLOR_BGR2BGRA)
    return cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)

class Malha:
    """Malha com pesos. junta = indice do osso (no), mat = indice do material por triangulo."""
    def __init__(s, pos, nor, uv, junta, peso, tri, mat, morfos=None):
        s.pos = np.asarray(pos, np.float32); s.nor = np.asarray(nor, np.float32); s.uv = np.asarray(uv, np.float32)
        s.junta = np.asarray(junta, np.int32); s.peso = np.asarray(peso, np.float32); s.tri = np.asarray(tri, np.int32); s.mat = np.asarray(mat, np.int32)
        s.morfos = morfos or {}
    def copia(s):
        return Malha(s.pos.copy(), s.nor.copy(), s.uv.copy(), s.junta.copy(), s.peso.copy(), s.tri.copy(), s.mat.copy(), {k: v.copy() for k, v in s.morfos.items()})
    def so(s, mats):
        """fica so com os triangulos dos materiais pedidos"""
        m = np.isin(s.mat, list(mats)); return s._corta(m)
    def _corta(s, m):
        t = s.tri[m]; u, inv = np.unique(t, return_inverse=True)
        return Malha(s.pos[u], s.nor[u], s.uv[u], s.junta[u], s.peso[u], inv.reshape(-1, 3), s.mat[m], {k: v[u] for k, v in s.morfos.items()})

def alisa(M_, alfa=.75, marca=None):
    """divide cada triangulo em 4 arredondando pela normal (Phong), para a silhueta nao ficar quadrada"""
    t = M_.tri; n = len(M_.pos); fica = np.ones(len(t), bool) if marca is None else marca; q = t[fica]; e = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 0]]]); u, inv, ct = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); inv = inv.reshape(3, -1); a, b = u[:, 0], u[:, 1]; pa, pb, na, nb = M_.pos[a], M_.pos[b], M_.nor[a], M_.nor[b]; m = (pa + pb) / 2
    qa = m - ((m - pa) * na).sum(1, keepdims=True) * na; qb = m - ((m - pb) * nb).sum(1, keepdims=True) * nb; al = np.full((len(u), 1), alfa, np.float32); al[(na * nb).sum(1) < .2] = 0
    if marca is not None:  # nas bordas da parte marcada o ponto fica na reta, para nao abrir fresta
        todas = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); k = todas[:, 0].astype(np.int64) * n + todas[:, 1]; uk, uc = np.unique(k, return_counts=True); al[uc[np.searchsorted(uk, a.astype(np.int64) * n + b)] > ct] = 0
    p = m * (1 - al) + (qa + qb) / 2 * al; nn = na + nb; nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
    J = np.concatenate([M_.junta[a], M_.junta[b]], 1); W = np.concatenate([M_.peso[a], M_.peso[b]], 1) * .5; ig = J[:, :, None] == J[:, None, :]; S_ = (ig * W[:, None, :]).sum(2); prim = np.argmax(ig, 2) == np.arange(J.shape[1])[None]; S_ = np.where(prim, S_, 0); o = np.argsort(-S_, 1)[:, :M_.junta.shape[1]]; J2 = np.take_along_axis(J, o, 1); W2 = np.take_along_axis(S_, o, 1); W2 /= np.maximum(W2.sum(1, keepdims=True), 1e-9)
    i0, i1, i2 = inv + n; T = np.concatenate([np.stack([q[:, 0], i0, i2], 1), np.stack([i0, q[:, 1], i1], 1), np.stack([i2, i1, q[:, 2]], 1), np.stack([i0, i1, i2], 1), t[~fica]]); mt = np.concatenate([np.tile(M_.mat[fica], 4), M_.mat[~fica]])
    return Malha(np.concatenate([M_.pos, p]), np.concatenate([M_.nor, nn]), np.concatenate([M_.uv, (M_.uv[a] + M_.uv[b]) / 2]), np.concatenate([M_.junta, J2]), np.concatenate([M_.peso, W2]), T, mt, {k: np.concatenate([x, (x[a] + x[b]) / 2]) for k, x in M_.morfos.items()})

def amacia(M_, vezes=6, marca=None, lam=.55, mu=-.57):
    """tira amassados da malha (Taubin), sem encolher. marca = peso 0..1 por vertice"""
    ch = np.round(M_.pos * 5e4).astype(np.int64); _, ini, inv = np.unique(ch, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); n = len(ini); P = M_.pos[ini].astype(float); w = np.ones(n) if marca is None else np.asarray(marca, float)[ini]; t = inv[M_.tri]; e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0); e = e[e[:, 0] != e[:, 1]]; g = np.bincount(e.ravel(), minlength=n)[:, None]
    for i in range(vezes * 2):
        s = np.zeros_like(P); np.add.at(s, e[:, 0], P[e[:, 1]]); np.add.at(s, e[:, 1], P[e[:, 0]]); P = P + (s / np.maximum(g, 1) - P) * (lam if i % 2 == 0 else mu) * w[:, None] * (g > 0)
    M_.pos = P[inv].astype(np.float32); f = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); N = np.zeros_like(P); [np.add.at(N, t[:, k], f) for k in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); N = N[inv]; k = np.ones(len(M_.pos)) if marca is None else np.asarray(marca, float); s = np.sign((N * M_.nor).sum(1)); s[s == 0] = 1; nn = M_.nor * (1 - k[:, None]) + N * s[:, None] * k[:, None]; M_.nor = (nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)).astype(np.float32); return M_

class Modelo: pass

VIRA = np.array([-1, 1, -1], np.float32)  # gira 180 graus em Y

def carregar(p):
    j, b = ler_glb(p); M = Modelo(); M.json = j; N = j['nodes']
    M.nomes = [n.get('name', str(i)) for i, n in enumerate(N)]; M.pai = np.full(len(N), -1, int)
    for i, n in enumerate(N):
        for c in n.get('children', []): M.pai[c] = i
    loc = np.array([n.get('translation', [0, 0, 0]) for n in N], np.float32)
    mundo = np.zeros_like(loc); feito = np.zeros(len(N), bool)
    def g(i):
        if feito[i]: return mundo[i]
        mundo[i] = loc[i] + (g(M.pai[i]) if M.pai[i] >= 0 else 0); feito[i] = True; return mundo[i]
    for i in range(len(N)): g(i)
    M.osso = mundo * VIRA  # posicao de cada junta na pose de T
    M.malhas = {}
    pele_de = {n['mesh']: n.get('skin') for n in N if 'mesh' in n}
    for mi, me in enumerate(j['meshes']):
        cache = {}; pp = []; base = 0; partes = []
        juntas = np.array(j['skins'][pele_de[mi]]['joints']) if pele_de.get(mi) is not None else np.array([0])
        nomes_m = (me['primitives'][0].get('extras') or {}).get('targetNames') or (me.get('extras') or {}).get('targetNames') or []
        P = Nn = U = J = Wg = None; tris = []; mats = []; arr = []
        for pr in me['primitives']:
            a = pr['attributes']; k = a['POSITION']
            if k not in cache:
                pos = acesso(j, b, k); nv = len(pos); jj = juntas[acesso(j, b, a['JOINTS_0']).astype(int)]; w = acesso(j, b, a['WEIGHTS_0']).astype(np.float32); w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
                mf = {}
                for nm, t in zip(nomes_m, pr.get('targets', [])):
                    mf[nm.split('Fcl_')[-1]] = acesso(j, b, t['POSITION']).astype(np.float32) * VIRA
                arr.append((pos * VIRA, acesso(j, b, a['NORMAL']) * VIRA, acesso(j, b, a['TEXCOORD_0']), jj, w, mf)); cache[k] = base; base += nv
            t = acesso(j, b, pr['indices']).reshape(-1, 3).astype(np.int32) + cache[k]; tris.append(t); mats.append(np.full(len(t), pr['material']))
        mf = {}
        for k in arr[0][5]: mf[k] = np.concatenate([x[5].get(k, np.zeros_like(x[0])) for x in arr])
        M.malhas[me['name'].split('.')[0]] = Malha(*[np.concatenate([x[i] for x in arr]) for i in range(5)], np.concatenate(tris), np.concatenate(mats), mf)
    V = j['extensions']['VRM']; M.materiais = []
    for m, gm in zip(V['materialProperties'], j['materials']):
        f = m['floatProperties']; v = m['vectorProperties']; t = m['textureProperties'].get('_MainTex')
        M.materiais.append(dict(nome=m['name'], img=None if t is None else j['textures'][t]['source'], cor=v.get('_Color', [1, 1, 1, 1]), sombra=v.get('_ShadeColor', [1, 1, 1, 1]), mistura=int(f.get('_BlendMode', 0)), corte=f.get('_Cutoff', .5), dupla=int(f.get('_CullMode', 2)) == 0, fila=m.get('renderQueue', 2000), uv=v.get('_MainTex', [0, 0, 1, 1])))
    M._j, M._b = j, b; M._img = {}
    M.humano = {h['bone']: h['node'] for h in V['humanoid']['humanBones']}
    M.molas = V.get('secondaryAnimation', {})
    return M

def imagem_de(M, i):
    if i not in M._img: M._img[i] = imagem(M._j, M._b, i)
    return M._img[i]
