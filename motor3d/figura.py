"""Base de montagem dos personagens: junta corpo, rosto, cabelo e roupas num Boneco."""
import numpy as np, cv2, math
import vrm, chibi, motor as m, boneco, costura as K, pintura as Pt, rosto as Rt
from vrm import Malha
import os; VR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base', 'vroid', '')
_img = {}
ALONGA = {}   # None = proporcao antiga (cabecudo de perna curta)
def _limpa(img):
    """espalha a cor para fora do recorte, evita halo"""
    a = img[..., 3] > 8
    if a.all() or not a.any(): return img
    o = img.copy(); r = cv2.inpaint(img[..., :3], (~a).astype(np.uint8), 3, cv2.INPAINT_TELEA) if img.shape[0] <= 512 else img[..., :3]; o[..., :3] = r; return o

def muda_iris(img, cor, brilho=1.15):
    """troca a cor da iris mantendo o degrade"""
    h = cv2.cvtColor(img[..., :3], cv2.COLOR_RGB2HSV_FULL).astype(np.float32); c = cv2.cvtColor(np.uint8([[np.array(Pt.rgb(cor)) * 255]]), cv2.COLOR_RGB2HSV_FULL)[0, 0].astype(float); s = h[..., 1] > 30; h[..., 0] = np.where(s, c[0], h[..., 0]); h[..., 1] = np.where(s, np.clip(h[..., 1] * .35 + c[1] * .65, 0, 255), h[..., 1]); h[..., 2] = np.clip(h[..., 2] * brilho, 0, 255); return np.dstack([cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2RGB_FULL), img[..., 3]])

def brilho_olho(sh):
    """dois reflexos brancos, grande em cima e pequeno embaixo"""
    h, w = sh[:2]; o = np.zeros((h, w, 4), np.uint8); o[..., :3] = 255; a = np.zeros((h, w), np.float32)
    for cx in (.245, .755): cv2.ellipse(a, (int((cx - .034) * w), int((.5 - .105) * h)), (int(.033 * w), int(.082 * h)), 0, 0, 360, 1., -1, cv2.LINE_AA); cv2.ellipse(a, (int((cx + .036) * w), int((.5 + .105) * h)), (int(.014 * w), int(.032 * h)), 0, 0, 360, .85, -1, cv2.LINE_AA)
    o[..., 3] = (cv2.GaussianBlur(a, (0, 0), 1.6) * 255).astype(np.uint8); return o

def linha_boca(im, base, cor=(112, 38, 36), grosso=1.):
    """risco da boca mais escuro e grosso, afinando nas pontas (estilo anime), sem o brilho branco no labio"""
    im = im.copy(); H, W = im.shape[:2]; y, x0, x1 = (.7588, .420, .580) if base != 'Vivi' else (.7579, .4505, .5465); yy, xx = np.mgrid[0:H, 0:W]
    if base != 'Vivi':  # apaga o brilho do labio
        k = np.exp(-(((xx / W - .5) / .030) ** 2 + ((yy / H - .7755) / .0075) ** 2) ** 2)[..., None]; cop = im[int(.7755 * H), int(.545 * W), :3].astype(np.float32); im[..., :3] = (im[..., :3] * (1 - k) + cop * k).astype(np.uint8)
    u = np.clip((xx / W - x0) / (x1 - x0), 0, 1); esp = (.0021 + .0021 * np.sin(np.pi * u) ** .6) * grosso * (1. if base != 'Vivi' else .85); dentro = np.clip((xx / W - x0) * W + .5, 0, 1) * np.clip((x1 - xx / W) * W + .5, 0, 1); a = np.clip((esp - np.abs(yy / H - y)) * H + .5, 0, 1) * dentro; a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), .6)[..., None] * .92
    im[..., :3] = (im[..., :3] * (1 - a) + np.array(cor, np.float32) * a).astype(np.uint8); return im

class Figura:
    def __init__(s, base='HairSample_Male', prop=None, rosto=None, forma='heroi', nariz=None):
        s.M = vrm.carregar(f'{VR}{base}.vrm'); chibi.aplicar(s.M, prop); s.mats = []; s.partes = {}; s.grupos = []; chibi.rosto_chibi(s.M, rosto); Rt.resculpe(s.M, forma, nariz); s.M.corpo = s.M.malhas['Body']; s.H = s.M.humano; s.base = base; s.idx = {k['nome']: i for i, k in enumerate(s.M.materiais)}
    def no(s, h): return s.H[h]
    def p(s, h): return s.M.osso[s.H[h]].astype(float)
    def mat(s, img=None, **k):
        if img is not None: k['tex'] = m.textura(img)
        s.mats.append(m.material(**k)); return len(s.mats) - 1
    def img(s, trecho):
        i = [i for n, i in s.idx.items() if trecho in n][0]; return vrm.imagem_de(s.M, s.M.materiais[i]['img'])
    def original(s, trecho, malha='Body'):
        """recorta da malha original so o material pedido"""
        ids = [i for n, i in s.idx.items() if trecho in n]; return s.M.malhas[malha].so(ids)
    def poe(s, nome, malha, mat=None):
        if mat is not None: malha.mat = np.full(len(malha.tri), mat, np.int32)
        s.partes[nome] = malha; return malha
    # ---- rosto
    def rosto(s, iris='#2f7bff', sobr='#3a2b2b', cilio='#2a1c20', pele=(1., 1., 1.), ruga=None, brilho=1.15, fundo_sobr=0, boca=None):
        F = s.M.malhas['Face']; ordem = [('EyeWhite', dict(cont=0, recebe=.35, sombra=(.72, .66, .74), rim=0, projeta=0)), ('FaceMouth', dict(cont=0, recebe=.3, rim=0, projeta=0)), ('Face_00_SKIN', None), ('EyeIris', dict(camada=1, semluz=1)), ('EyeHighlight', dict(camada=2, semluz=1)), ('Eyeline', dict(camada=3)), ('Eyelash', dict(camada=4)), ('FaceBrow', dict(camada=5, fundo=fundo_sobr)), ('EyeExtra', None)]
        mapa = {}; s.pele = pele
        for t, k in ordem:
            i = [i for n, i in s.idx.items() if t in n][0]; im = vrm.imagem_de(s.M, s.M.materiais[i]['img'])
            if t in ('EyeExtra', 'FaceMouth'): continue
            if t == 'Face_00_SKIN':
                im = im.copy()
                if ruga: im = ruga(im)
                im = Rt.limpa_pele(im, s.M.uv_nariz); s.im_rosto = im
                mapa[i] = s.mat(im, cor=(*pele, 1), sombra=(.80, .58, .58), rim=.35, cont=.0013, contcor=(.40, .18, .16), pele=.9, recebe=.72, rampa=(-.35, .30)); s.mat_pele = mapa[i]; continue
            if t == 'EyeIris': im = muda_iris(im, iris, brilho)
            if t == 'EyeHighlight' and s.base != 'Vivi': im = brilho_olho(im.shape)
            k = dict(k)
            if k.get('camada'): k.update(cont=0, projeta=0, rim=0)
            if t == 'FaceMouth' and Pt.ANIME: k['cor'] = (.50, .30, .32, 1); k['semluz'] = 1
            if t == 'FaceBrow': k['cor'] = (*m.lin(sobr), 1)
            if t in ('Eyeline', 'Eyelash'): k['cor'] = (*m.lin(cilio), 1)
            if t in ('EyeIris', 'EyeHighlight'): s.mat_olho = getattr(s, 'mat_olho', []) + [len(s.mats)]
            mapa[i] = s.mat(im, dupla=int(t in ('Eyeline', 'Eyelash', 'FaceBrow', 'EyeHighlight')), **k)
        f = F.so(mapa); f.mat = np.array([mapa[x] for x in f.mat], np.int32); k0 = s.mats[s.mat_pele]; k1 = type(k0).from_buffer_copy(k0); k1.cont = 0; s.mats.append(k1); ce = f.pos[f.tri].mean(1); f.mat = np.where((f.mat == s.mat_pele) & ((ce[:, 2] < .055) | (ce[:, 1] > float(s.p('head')[1]) + .30)), len(s.mats) - 1, f.mat).astype(np.int32); # placa da boca desenhada
        s.boca = Rt.Boca(s.M.sup, **(boca or {})); tx = m.textura(s.boca.pinta(Rt.FALA['X'])); mt = s.mat(tex=tx, semluz=1, camada=1, cont=0, projeta=0, rim=0); s.boca.tex = tx; pl = s.boca.malha(s.H['head'], mt); pl.morfos = {**{k: np.zeros_like(pl.pos) for k in f.morfos}, 'QUEIXO': pl.morfos['QUEIXO']}; mf = {k: np.concatenate([f.morfos[k], pl.morfos[k]]) for k in f.morfos}; f = K.emenda([f, pl]); f.morfos = mf
        s.partes['Face'] = f; return f
    def corpo_pele(s, regra, pele=None):
        """pele do corpo, so onde a regra(pos) deixar"""
        b = s.original('Body_00_SKIN'); c = b.pos[b.tri].mean(1); b = b._corta(regra(c)); im = s.img('Body_00_SKIN'); s.im_corpo = im; kw = dict(cor=(*(pele or s.pele), 1), sombra=(.80, .58, .58), rim=.35, contcor=(.40, .18, .16), pele=.9, recebe=.8, rampa=(-.30, .32), corte=.4); t0 = m.textura(im); a_, b_ = s.mat(tex=t0, cont=.0013, **kw), s.mat(tex=t0, cont=0, **{**kw, 'rampa': (-.35, .30), 'recebe': .72}); s.partes['Pele'] = b; s.mat_couro = b_; b.mat = np.where(b.pos[b.tri].mean(1)[:, 1] > float(s.p('head')[1]) + .01, b_, a_).astype(np.int32); return b
        s.poe('Pele', b, s.mat(im, cor=(*(pele or s.pele), 1), sombra=(.80, .58, .58), rim=.35, cont=.0013, contcor=(.40, .18, .16), pele=.9, recebe=.8, rampa=(-.30, .32), corte=.4)); return b
    # ---- cabelo de qualquer um dos modelos
    def cabelo(s, de=None, cor='#2a2540', ponta=None, regra=None, escala=1., brilho=.35, contraste=1., desl=(0, 0, 0), mexe=None, solto=1.):
        M2 = s.M if de in (None, s.base) else _mod(de); H = M2.malhas['Hair001']; ids = [i for i, k in enumerate(M2.materiais) if '_Hair_' in k['nome']]; h = H.so(ids); h0 = M2.osso[M2.humano['head']]; h1 = s.p('head')
        if regra is not None: c = h.pos[h.tri].mean(1) - h0; h = h._corta(regra(c))
        # nos do cabelo
        mapa = {}; esc = np.asarray(escala if np.ndim(escala) else (escala,) * 3, float); novo = lambda p: (np.asarray(p) - h0) * esc + h1 + np.asarray(desl)
        if M2 is s.M and esc.max() == 1 and not np.any(desl): mapa = {int(j): int(j) for j in np.unique(h.junta)}
        else:
            usa = set(int(j) for j in np.unique(h.junta[h.peso > 0]))
            def cria(i):
                if i in mapa: return mapa[i]
                if i == M2.humano['head'] or i in M2.humano.values() or M2.pai[i] < 0: mapa[i] = s.H['head']; return mapa[i]
                p = cria(int(M2.pai[i])); mapa[i] = K.novo_no(s.M, M2.nomes[i], p, novo(M2.osso[i])); return mapa[i]
            for j in sorted(usa): cria(j)
            for i, p in enumerate(M2.pai):
                if p in mapa and i not in mapa and M2.nomes[i].startswith('HairJoint'): cria(i)
        h.pos = novo(h.pos).astype(np.float32); h.junta = np.vectorize(lambda j: mapa.get(int(j), s.H['head']))(h.junta).astype(np.int32)
        if mexe is not None: h.pos = mexe(h.pos - h1).astype(np.float32) + h1.astype(np.float32); h.nor = m.normais(h.pos, h.tri).astype(np.float32) if False else h.nor
        im = vrm.imagem_de(M2, M2.materiais[ids[0]]['img']); t = Pt.tinge(im, cor, contraste); 
        if ponta: g = np.linspace(0, 1, t.shape[0])[:, None]; g = np.clip((g - .45) / .45, 0, 1); t2 = Pt.tinge(im, ponta, contraste); t[..., :3] = (t[..., :3] * (1 - g[..., None]) + t2[..., :3] * g[..., None]).astype(np.uint8)
        t[..., 3] = 255; mt = s.mat(t, sombra=(.50, .44, .56), rim=.55, spec=brilho, specpow=26, dupla=1, cont=.0018, contcor=(.30, .26, .30), rampa=(-.25, .45)); s.poe('Cabelo', h, mt)
        gr = []
        for g in M2.molas['boneGroups']:
            if g['comment'] in ('Bust', 'Skirt', 'Sleeve', 'Hood', 'HoodString'): continue
            bs = [mapa.get(b, b if M2 is s.M else None) for b in g['bones']]; bs = [b for b in bs if b is not None and b != s.H['head']]
            if bs: st = min(g['stiffiness'], 1.); gr.append((bs, dict(k=(.045 + .11 * st) / solto, g=.004 * solto, a=.16, r=.012, col=1 | 2)))
        s.grupos += gr; return h
    # ---- moletom vira varias roupas
    def moletom(s, img, capuz=True, cordao=True, regra=None, mexe=None, **k):
        """malha do moletom com outra pintura. regra(centro) corta partes; mexe(pos) deforma"""
        t = s.original('Tops_01_CLOTH'); uv = t.uv[t.tri].mean(1); fica = np.ones(len(t.tri), bool); u, v = uv[:, 0], uv[:, 1]; cz = ((u > .24) & (u < .76) & (v < .305)) | ((u > .325) & (u < .675) & (v > .305) & (v < .425)); cd = ((np.abs(u - .351) < .008) | (np.abs(u - .649) < .008)) & (v > .42) & (v < .625)
        cz &= np.abs(t.pos[t.tri].mean(1)[:, 0]) < .12   # um pedaco das mangas divide a mesma faixa da textura: nao e capuz
        if not capuz: fica &= ~cz
        if not cordao: fica &= ~cd
        if cordao and cordao < 1:   # cordao mais curto, para nao cruzar o logo do peito
            P = t.pos.astype(float).copy()
            for lado in (u < .5, u > .5):
                i = np.unique(t.tri[cd & lado]); y = P[i, 1]; yt, yb = y.max(), y.min(); ys = np.linspace(yb, yt, 14); li = lambda q: np.interp(q, ys, [np.interp(0, [0], [np.mean(P[i[np.abs(y - b) < (yt - yb) / 9 + 1e-4], c]) if (np.abs(y - b) < (yt - yb) / 9 + 1e-4).any() else 0]) for b in ys]); y2 = yt - (yt - y) * cordao; o = P[i].copy()
                for c in (0, 2): P[i, c] = li(y2) + (o[:, c] - li(y))
                P[i, 1] = y2
            t.pos = P.astype(np.float32)
        if not capuz:   # fecha a boca do bolso canguru, que virava um risco na cintura das roupas de epoca
            for ui, uo in (((.3867, .7937), (.3903, .7950)), ((.3775, .8231), (.3811, .8231)), ((.3713, .8424), (.3740, .8430))):
                for esp in (0, 1):
                    g_ = lambda z: int(np.argmin(np.hypot(t.uv[:, 0] - (1 - z[0] if esp else z[0]), t.uv[:, 1] - z[1]))); i, o = g_(ui), g_(uo); t.pos[i] = t.pos[o]; n_ = t.nor[i] + t.nor[o]; t.nor[i] = t.nor[o] = n_ / max(np.linalg.norm(n_), 1e-6); t.junta[i] = t.junta[o]; t.peso[i] = t.peso[o]
        if regra is not None: fica &= regra(t.pos[t.tri].mean(1))
        t = t._corta(fica)
        if mexe is not None: t.pos = mexe(t.pos.astype(float)).astype(np.float32); t.nor = K.m.normais(t.pos, t.tri).astype(np.float32) if False else t.nor
        k = {**dict(sombra=(.55, .47, .60), rim=.45, dupla=1, corte=.4, cont=.0016), **k}; s.poe('Roupa', t, s.mat(img, **k))
        if capuz: s.grupos.append(([s.M.nomes.index('J_Sec_C_Hood')], dict(k=.16, g=0, a=.25, r=.01, col=0)))
        if cordao: s.grupos.append(([s.M.nomes.index('J_Sec_L_HoodString2'), s.M.nomes.index('J_Sec_R_HoodString2')], dict(k=.012, g=.03, a=.10, r=.012, col=2)))
        return t
    def calca(s, img, **k): return s.poe('Calca', s.original('Bottoms_01_CLOTH'), s.mat(img, **{**dict(sombra=(.55, .47, .60), rim=.35, dupla=1, corte=.4), **k}))
    def sapato(s, img, **k): return s.poe('Sapato', s.original('Shoes_01_CLOTH'), s.mat(img, **{**dict(sombra=(.5, .42, .5), rim=.4, spec=.25, specpow=30, dupla=1, corte=.4), **k}))
    def pronto(s, nome='', ao=True, alonga=None, liso=('Roupa', 'Calca', 'Sapato', 'Pele', 'Face')):
        usa = {'EYE_Close', 'EYE_Joy', 'EYE_Fun', 'EYE_Angry', 'EYE_Sorrow', 'EYE_Surprised', 'BRW_Joy', 'BRW_Fun', 'BRW_Angry', 'BRW_Sorrow', 'BRW_Surprised', 'MTH_A', 'MTH_I', 'MTH_U', 'MTH_E', 'MTH_O', 'MTH_Joy', 'MTH_Fun', 'MTH_Angry', 'MTH_Sorrow', 'MTH_Surprised', 'MTH_Sorriso', 'EYE_Close_L', 'EYE_Close_R', 'QUEIXO'}
        if 'Pele' in s.partes and 'Face' in s.partes:  # emenda da careca: mesma normal dos dois lados, para nao abrir risquinho
            from scipy.spatial import cKDTree as KD
            a, b_ = s.partes['Pele'], s.partes['Face']; ok = np.unique(b_.tri[np.isin(b_.mat, np.unique(b_.mat[b_.mat >= 0]))]); vf = np.unique(b_.tri[(b_.mat == s.mat_pele) | (b_.mat == b_.mat[np.argmax(b_.pos[b_.tri].mean(1)[:, 1])])]); d, i = KD(b_.pos[vf]).query(a.pos); q = (d < 2e-4) & (a.pos[:, 1] > float(s.p('head')[1]) + .02); a.nor[q] = b_.nor[vf[i[q]]]; a.pos[q] = b_.pos[vf[i[q]]]
            for ml, bd in ((a, np.flatnonzero(q)), (b_, np.unique(vf[i[q]]))):  # na emenda a textura e lida um pouco para dentro da ilha
                bd = bd[ml.pos[bd, 1] > float(s.p('head')[1]) + .20]; eh = np.zeros(len(ml.pos), bool); eh[bd] = True; t = ml.tri[eh[ml.tri].any(1)]; so, ct = np.zeros((len(ml.pos), 2)), np.zeros(len(ml.pos))
                for x, y, z in ((0, 1, 2), (1, 0, 2), (2, 0, 1)):
                    for o in (y, z): k = eh[t[:, x]] & ~eh[t[:, o]]; np.add.at(so, t[k, x], ml.uv[t[k, o]]); np.add.at(ct, t[k, x], 1)
                k = eh & (ct > 0); ml.uv[k] = ml.uv[k] * .35 + (so[k] / ct[k][:, None]) * .65
        for k in liso:
            if k not in s.partes: continue
            p = s.partes[k]
            if p.morfos: p.morfos = {a: v for a, v in p.morfos.items() if a in usa}
            if k == 'Face': ok = p.mat == s.mat_pele; ok |= p.mat == p.mat[np.argmax(p.pos[p.tri].mean(1)[:, 1])]; s.partes[k] = vrm.alisa(p, .7, ok)
            else: s.partes[k] = vrm.alisa(p, .7)
        if ALONGA is not None: chibi.alonga(s.M, s.partes, {**ALONGA, **(alonga or {})})
        b = boneco.Boneco(s.M, s.mats, s.partes, ao); b.nome = nome; b.boca = getattr(s, 'boca', None); b.mat_olho = getattr(s, 'mat_olho', []); b.fisica(s.grupos); return b

_cache = {}
def _mod(n):
    if n not in _cache: M = vrm.carregar(f'{VR}{n}.vrm'); chibi.aplicar(M); chibi.rosto_chibi(M); _cache[n] = M
    return _cache[n]
def dobra_de(fig, trecho, forca=1.): return Pt.dobras(fig.img(trecho), forca)
