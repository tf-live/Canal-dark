"""Boneco pronto: junta corpo, rosto, cabelo e roupa no esqueleto, com materiais, física dos fios soltos e a malha de cada quadro."""
import numpy as np, copy
import motor as m, malha as M, rosto as Ro, cabeca as Cb, esqueleto as E, roupa as Rp
from anim import qmat, qmul, qrot
from malha import ss, un, cor as Hx

def materiais(pele='#f0b499', k=None):
    """acabamento de cada material. Os vértices trazem a cor; aqui mora o jeito que a luz bate"""
    b = (1., 1., 1.); d = dict(
        pele=dict(cor=pele, rug=.46, f0=.035, pele=1., rel='pele', relevo=.03, relesc=700), rosto=dict(cor=b, rug=.46, f0=.035, pele=1., rel='pele', relevo=.03, relesc=700, corte=.5),
        olho_e=dict(cor=b, rug=.25, f0=.03, verniz=.45, emi=.42), olho_d=dict(cor=b, rug=.25, f0=.03, verniz=.45, emi=.42), cilio=dict(cor=b, rug=.42, f0=.04), sobrancelha=dict(cor=b, rug=.55, f0=.03, fio=.5, rel='fio', relevo=.55, relesc=9., manchas=.55), barba=dict(cor=b, rug=.6, f0=.03),
        cabelo=dict(cor=b, rug=.50, f0=.035, fio=.55, rel='fio', relevo=.42, relesc=5., manchas=.35), pelo=dict(cor=b, rug=.6, f0=.03),
        nylon=dict(cor=b, rug=.60, f0=.036, veludo=.16, rel='nylon', relevo=.030, relesc=150., manchas=.06), malha=dict(cor=b, rug=.82, f0=.03, veludo=.35, rel='tecido', relevo=.16, relesc=900., manchas=.10), tecido=dict(cor=b, rug=.80, f0=.03, veludo=.25, rel='tecido', relevo=.16, relesc=900., manchas=.10), jeans=dict(cor=b, rug=.74, f0=.03, veludo=.35, rel='tecido', relevo=.22, relesc=800., manchas=.22), trico=dict(cor=b, rug=.88, f0=.03, veludo=.5, rel='trico', relevo=.55, relesc=150., manchas=.22),
        couro=dict(cor=b, rug=.50, f0=.046, verniz=.02, rel='couro', relevo=.035, relesc=420., manchas=.07), couro_tenis=dict(cor=b, rug=.48, f0=.045, rel='couro', relevo=.07, relesc=600., manchas=.05), camurca=dict(cor=b, rug=.92, f0=.03, veludo=.40, rel='camurca', relevo=.10, relesc=520., manchas=.20), sola=dict(cor=b, rug=.70, f0=.04), cadarco=dict(cor=b, rug=.85, f0=.03, rel='tecido', relevo=.3, relesc=1200.), borracha=dict(cor=b, rug=.52, f0=.04), linha=dict(cor=b, rug=.8, f0=.03),
        metal=dict(cor='#c9c4bb', rug=.34, metal=1.), aco=dict(cor=b, rug=.34, f0=.06, metal=.35, verniz=.2), latao=dict(cor='#d2ab70', rug=.34, metal=1., emi=.08), ouro=dict(cor='#f3ae4c', rug=.24, metal=1., emi=.16), tela=dict(cor=b, rug=.10, f0=.05, verniz=.8), armacao=dict(cor=b, rug=.30, f0=.05, verniz=.25), lente=dict(cor=(.9, .95, 1.), alfa=.02, rug=.05, f0=.05, verniz=.45, camada=1, projeta=0), brilho=dict(cor=b, rug=.35, f0=.05, verniz=.35))
    for n, v in (k or {}).items(): d[n] = {**d.get(n, dict(cor=b)), **v}
    return d

FREIO = .60  # 1 = volta sem passar do ponto; abaixo de .4 a ponta do cabelo chicoteia sozinha
class Boneco:
    def __init__(s, nome, esq, cab, rosto, fixos, soltos=(), mats=None, escala=1., pele='#f0b499', queixo=7.0):
        s.nome, s.esq, s.cab, s.rosto, s.escala, s.graus_queixo = nome, esq, cab, rosto, escala, queixo; H = lambda x: esq.rigido('head', len(x.p)); ps = []
        h = cab.malha(); k = Cb.peso_mandibula(h.p, rosto.k['boca']['y']); h.j, h.w = H(h); h.j[:, 1] = esq.id['jaw']; h.w[:, 0], h.w[:, 1] = 1 - k, k; ps.append(h)
        for g in (1, -1): x = rosto.olho_geo(g); x.j, x.w = H(x); ps.append(x)
        if rosto.k['barba']: b = rosto.cerdas(**{a: v for a, v in rosto.k['barba'].items() if a in ('cor', 'cor2', 'comp', 'cinza', 'n')}); q = np.repeat(Cb.peso_mandibula(b.p.reshape(-1, 4, 3)[:, 0], rosto.k['boca']['y']), 4); b.j, b.w = H(b); b.j[:, 1] = esq.id['jaw']; b.w[:, 0], b.w[:, 1] = 1 - q, q; ps.append(b)
        for x in fixos:
            if x.j is None: x.j, x.w = H(x)
            ps.append(x)
        s.cadeias = []
        for i, (x, cam, *op) in enumerate(soltos): ps.append(s._solto(x, cam, f'mecha{i}', **(op[0] if op else {})))
        s.st0 = copy.deepcopy(Ro.NEUTRO); mv = rosto.moveis(s.st0)
        for x in mv: x.j, x.w = H(x)
        nf = sum(len(x.p) for x in ps); ps = [x for x in ps] + mv; s.partes = ps
        # ---- tudo num bloco só
        o = np.cumsum([0] + [len(x.p) for x in ps]); s.ini = o; s.nf = nf; f = lambda a: np.ascontiguousarray(a, np.float32); s.p = f(np.concatenate([x.p for x in ps])); s.n = f(np.concatenate([x.n for x in ps])); s.uv = f(np.concatenate([x.uv for x in ps])); s.tri = np.ascontiguousarray(np.concatenate([x.tri + o[i] for i, x in enumerate(ps)]), np.int32); s.j = np.ascontiguousarray(np.concatenate([x.j for x in ps]), np.uint16); s.w = f(np.concatenate([x.w for x in ps])); s.nm = list(dict.fromkeys(x.mat for x in ps)); s.tm = np.concatenate([np.full(len(x.tri), s.nm.index(x.mat)) for x in ps]).astype(np.int32)
        op = np.array([md_['camada'] == 0 if 'camada' in md_ else True for md_ in (materiais(pele, mats).get(n, {}) for n in s.nm)]); nt = sum(len(x.tri) for x in ps[:len(ps) - len(mv)]); ao = m.oclui(s.p, s.n, s.tri[op[s.tm] & (np.arange(len(s.tri)) < nt)], .13, 56)  # sobrancelha e cílio se mexem: a sombra deles não pode ficar gravada na pele
        ao = np.clip((ao - .06) / .74, 0, 1) ** .9; s.cor = f(np.c_[m.lin(np.clip(np.concatenate([x.cor for x in ps]), 0, 1) * 255), ao]); s.p0, s.n0 = s.p.copy(), s.n.copy(); s.op, s.on = np.empty_like(s.p), np.empty_like(s.n)
        rosto.pinta(s.st0); s.tx = m.textura(rosto.tela); s.te = {g: m.textura(rosto.olho_tex(g, s.st0)) for g in (1, -1)}; md = materiais(pele, mats); s.mats = []
        for n in s.nm: k = dict(md.get(n) or md['tecido']); t = {'rosto': s.tx, 'olho_e': s.te[1], 'olho_d': s.te[-1]}.get(n, k.pop('tex', -1)); s.mats.append(m.material(tex=t, **k))
        s._fisica(); s._ult = None
        # medidas para o braço não entrar no corpo: meia largura e meia fundura do tronco vestido, e o volume da cabeça com cabelo
        J = esq.J; v = s.p[:nf]; d = s.j[np.arange(len(s.j)), s.w.argmax(1)][:nf]; k = np.isin(d, [esq.id[q] for q in ('hips', 'spine', 'chest', 'upperChest')]) & (v[:, 1] > J[0][1] + .03) & (v[:, 1] < J[3][1] + .02); s.tronco = (float(np.percentile(np.abs(v[k, 0]), 95)), float(np.percentile(np.abs(v[k, 2]), 95))); f = h.p; mn, mx = f.min(0), f.max(0); s.volume_cabeca = ((mn + mx) / 2 - esq.cab0, (mx - mn) / 2 * [1.08, 1.02, 1.06])
    def _solto(s, x, cam, nome, pai='head', rig=.34, cai=.62, peso=.00018, mais=.00003, amort=.20, raio=.004, segue=.5):
        """mecha, maria-chiquinha ou cordão com ossos: um em cada ponto do caminho. rig = quanto volta para o lugar, cai = quanto afrouxa
        até a ponta, peso = gravidade, amort = quanto freia, raio = grossura para não entrar no corpo"""
        n = len(cam); ids = []; pa = pai
        for i in range(n - 1): nm = f'{nome}_{i}'; ids.append(s.esq.junta_solta(nm, pa, cam[i])); pa = nm
        s.cadeias.append((ids, np.asarray(cam), nome, (rig, cai, peso, mais, amort, raio))); c = np.asarray(cam); a, b = c[:-1], c[1:]; ab = b - a; t = np.clip(((x.p[:, None] - a) * ab).sum(2) / (ab * ab).sum(1), 0, 1); d = np.linalg.norm(x.p[:, None] - a - t[..., None] * ab, axis=2); k = d.argmin(1); u = t[np.arange(len(k)), k]; j = np.zeros((len(k), 4), int); w = np.zeros((len(k), 4)); I = np.array(ids); j[:, 0] = I[k]; e = np.clip((.5 - u), 0, .5); j[:, 1] = np.where(k > 0, I[np.maximum(k - 1, 0)], s.esq.id[pai]); w[:, 1] = e; f = np.clip(u - .5, 0, .5) * (k < n - 2); j[:, 2] = I[np.minimum(k + 1, n - 2)]; w[:, 2] = f; w[:, 0] = 1 - e - f; x.j, x.w = j, w; return x
    def _fisica(s):
        e = s.esq; J = e.descanso; s.J = J; jt, des, ax, par = [], [], [], []
        for ids, cam, nm, (rig, cai, peso, mais, amort, raio) in s.cadeias:
            for i, no in enumerate(ids): pa = e.extra_p[no - len(e.todos)]; jt.append((no, pa)); des.append(J[no] - J[pa]); ax.append(cam[i + 1] - cam[i]); k = rig / (1 + cai * i); par.append((k, peso + mais * i, max(amort, 2 * FREIO * k ** .5), raio))  # freio perto do crítico: numa corrente de molas, freio fraco vira chicote
        for sd in ('left', 'right'):
            if f'brinco_{sd}' in e.id: no, q = e.id[f'brinco_{sd}'], e.id[f'brinco_{sd}_p']; jt.append((no, e.id['head'])); des.append(J[no] - J[e.id['head']]); ax.append(J[q] - J[no]); par.append((.004, .0011, .06, .002))
        s.fj = np.array(jt, np.int32).reshape(-1, 2); s.fdes, s.fax, s.fpar = (np.ascontiguousarray(np.array(x, np.float32)) for x in (np.array(des).reshape(-1, 3), np.array(ax).reshape(-1, 3), np.array(par).reshape(-1, 4))); h = e.id['head']; hj = J[h]; col = [(h, (0, .22, -.005), .196), (h, (0, .110, .010), .170), (h, (0, .055, .030), .118), (e.id['neck'], (0, .03, 0), .054)]
        for sd, sg in E.LADOS: a = e.id[sd + 'UpperArm']; col += [(a, (-sg * .02, .004, 0), .050), (e.id[sd + 'Shoulder'], (sg * .03, .010, 0), .045)]
        s.cno = np.array([c[0] for c in col], np.int32); s.cof = np.array([[*c[1], c[2]] for c in col], np.float32)
    def matrizes(s, G, P, dedos=None, queixo=None, aquece=260, lugar=None):
        """movimento (22 juntas globais por quadro, 60 q/s) -> (F, n, 12), já com a física"""
        e = s.esq; Q, T = e.ossos(G, P, dedos, None if queixo is None else np.radians(s.graus_queixo) * np.asarray(queixo)); K = e.matrizes(Q, T); s.ultT = T; s.ultQ = Q; ne = len(e.extra_n)
        if ne:
            F = len(G); nt = len(e.todos); R = np.zeros((nt + ne, 3, 3), np.float32); Tt = np.zeros((nt + ne, 3), np.float32); est = np.zeros((len(s.fj), 6), np.float32); X = np.zeros((F, ne, 12), np.float32); Rm = qmat(Q).astype(np.float32); feito = set(s.fj[:, 0].tolist()); J = s.J; calmo = s.fpar.copy(); calmo[:, 2] = np.maximum(calmo[:, 2], .30)
            for f in range(-aquece, F):
                g = max(f, 0); R[:nt] = Rm[g]; Tt[:nt] = T[g]; m.L.molas(len(s.fj), m.P(s.fj), m.P(s.fdes), m.P(s.fax), m.P(calmo if f < -20 else s.fpar), m.P(R), m.P(Tt), m.P(est), len(s.cno), m.P(s.cno), m.P(s.cof), int(f == -aquece))
                if f >= 0:
                    for i in range(ne):
                        no = nt + i
                        if no not in feito: pa = e.extra_p[i]; R[no] = R[pa]; Tt[no] = Tt[pa] + R[pa] @ (J[no] - J[pa])
                    r = R[nt:]; X[f][:, [0, 1, 2, 4, 5, 6, 8, 9, 10]] = r.reshape(ne, 9); X[f][:, [3, 7, 11]] = Tt[nt:] - np.einsum('nab,nb->na', r, J[nt:])
            K = np.concatenate([K, X], 1)
        return K
    def quadro(s, K, st, lugar=((0, 0, 0), 0.)):
        """uma pose + um estado do rosto -> bloco para o motor. lugar = (posição no chão, giro em graus)"""
        r = s.rosto; k = s._chave(st)
        if k != s._ult:
            r.pinta(st); [m.troca(s.tx, r.tela, *q) for q in r.rects]; [m.troca(s.te[g], r.olho_tex(g, st)) for g in s.te]; mv = r.moveis(st); a = s.nf
            for x in mv: b = a + len(x.p); s.p[a:b] = x.p; s.n[a:b] = x.n; a = b
            s._ult = k
        K = np.array(K, np.float32); (x0, y0, z0), g = lugar; g = np.radians(g); c, sn = np.cos(g), np.sin(g); Rg = np.array([[c, 0, sn], [0, 1, 0], [-sn, 0, c]], np.float32) * s.escala; A = K.reshape(-1, 3, 4); A = np.einsum('ab,nbc->nac', Rg, A); A[:, :, 3] += np.array([x0, y0, z0], np.float32); A = np.ascontiguousarray(A.reshape(-1, 12), np.float32)
        m.L.pele(len(s.p), m.P(s.p), m.P(s.n), m.P(s.j), m.P(s.w), m.P(A), m.P(s.op), m.P(s.on)); return dict(p=s.op.copy(), n=s.on.copy(), uv=s.uv, cor=s.cor, p0=s.p0, n0=s.n0, tri=s.tri, tm=s.tm, mats=s.mats)
    @staticmethod
    def _chave(st): return tuple(round(float(v), 4) if not isinstance(v, (tuple, dict)) else (tuple(round(float(x), 4) for x in v) if isinstance(v, tuple) else tuple(round(float(x), 4) for x in v.values())) for v in st.values())
    def pose_t(s): q = np.zeros((1, 22, 4)); q[..., 0] = 1; return s.esq.fk(q, s.esq.pos[:1])
