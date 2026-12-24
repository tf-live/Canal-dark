"""Elenco do video 'O ano que teve 445 dias': gente de Roma, Alexandria, Vaticano, Inglaterra, Suecia, Russia e do Reveillon.
Todos originais, roupa da epoca, sem armas."""
import numpy as np, cv2, math, functools
import figura as F, costura as K, pintura as Pt, motor as m, vrm, elenco as E
from pintura import Tela2D
from elenco import PELE, MAO, R, limpa_olheira, rosa, rugas, cabelo_lados, barba, bigode_, mat_fios, corte_cabeca, frente_z, fita_corpo, pano_liso, batina, sobre_roupa, _bola
from scipy.ndimage import gaussian_filter1d as gf1
lin = lambda c: (*m.lin(c), 1)
OURO = lambda f, cor='#f0bd3e': f.mat(None, cor=lin(cor), sombra=(.52, .34, .20), spec=1.8, specpow=34, rim=.8)
def pano(f, cor, borda=None, forca=.13, seed=3, n=1024, listra=.0, pregas=9):
    """tecido com pregas ao comprido: u = ao longo, v = na largura; borda colorida numa das beiradas"""
    r = R(seed); v = np.linspace(0, 1, n)[:, None]; u = np.linspace(0, 1, n)[None]; s = np.sin(2 * np.pi * (v * pregas + .35 * np.sin(u * 5.1 + 1) + .2 * np.sin(u * 11))) * .6 + np.sin(2 * np.pi * (v * pregas * 2.3 + .4 * np.sin(u * 7.3))) * .4; c = np.array(Pt.rgb(cor)) * 255; o = np.repeat(np.repeat(c[None, None], n, 0), n, 1)
    if borda:
        b = np.array(Pt.rgb(borda)) * 255; w = listra or .16; k = (v > 1 - w); o = np.where(k[..., None], b, o); o = np.where(((v > 1 - w) & (v < 1 - w + .02))[..., None], b * .7, o)
    o = np.clip(o * (1 + s * forca)[..., None] * Pt.trama(n, n, .03, seed), 0, 255); return f.mat(np.dstack([o.astype(np.uint8), np.full((n, n), 255, np.uint8)]), sombra=(.60, .52, .64), rim=.45, dupla=1)
# ------------------------------------------------------------------ pecas romanas
def faixa_volta(f, pts, larg, mat, folga=.010, n=120, nu=11, pregas=4, amp=.010, fecha=True, afina=None, base=None):
    """banda larga de tecido que da a volta no corpo e nunca entra na roupa. pts = curva 3D aproximada"""
    base = base or sobre_roupa(f); C = K.curva(np.vstack([pts, pts[:1]]) if fecha else np.asarray(pts, float), n + 1 if fecha else n); C = C[:-1] if fecha else C; md = 'wrap' if fecha else 'nearest'; C = gf1(C, 2.5, axis=0, mode=md); T = np.gradient(C, axis=0) if not fecha else (np.roll(C, -1, 0) - np.roll(C, 1, 0)); T /= np.linalg.norm(T, axis=1, keepdims=True); eixo = np.array([.0, C[:, 1].mean(), .0]); fo = C - np.stack([0 * C[:, 0], C[:, 1], 0 * C[:, 2]], 1); fo[:, 1] += np.clip((C[:, 1] - .70) / .08, 0, 1) * .16; fo /= np.maximum(np.linalg.norm(fo, axis=1, keepdims=True), 1e-6); fo -= T * (fo * T).sum(1, keepdims=True); fo /= np.maximum(np.linalg.norm(fo, axis=1, keepdims=True), 1e-6); B = np.cross(T, fo); B = np.where((B[:, 1:2] < 0), -B, B) if False else B; w = np.linspace(-.5, .5, nu); lg = larg * (np.ones(n) if afina is None else np.interp(np.linspace(0, 1, n), *afina))
    P = C[None] + B[None] * w[:, None, None] * lg[None, :, None]; P = K.por_fora(P, base, folga, 6); P = gf1(gf1(P, 2.2, axis=1, mode=md), .8, axis=0, mode='nearest'); P = K.por_fora(P, base, folga * .85, 3); P = P + fo[None] * (amp * (.5 + .5 * np.cos(w * 2 * np.pi * pregas)))[:, None, None]; g = K.grade(P, fecha)
    if (g[1] * (g[0] - np.array([0, C[:, 1].mean(), 0]))).sum() < 0: g = K.grade(P, fecha, inv=True)
    return K.faz(g, mat, jw=K.pesos_perto(g[0], base, 8))
def toga(f, cor='#f7f2e6', borda='#8a2a4a', larg=.185, folga=.012, cauda=True, seed=5, listra=.15):
    """toga: faixa larga do quadril direito ao ombro esquerdo, dando a volta, com a ponta caindo atras do ombro"""
    mt = pano(f, cor, borda, seed=seed, listra=listra); V = np.array([(-.118, .500, .085), (-.060, .565, .130), (.020, .640, .132), (.082, .715, .095), (.112, .772, .020), (.092, .752, -.060), (.030, .675, -.108), (-.045, .590, -.112), (-.118, .515, -.070), (-.150, .478, .010)]); f.poe('Toga', faixa_volta(f, V, larg, mt, folga))
    if cauda:
        ln = [(.060, .775, .062), (.098, .790, .020), (.110, .786, -.030), (.085, .772, -.078), (.030, .758, -.108)]; cp, ra = K.capa(f.M, ln, .50, mt, f.no('upperChest'), cadeias=4, seg=4, n=25, abre=1.30, afasta=.085, ondas=3, amp=.018, nome='toga'); f.poe('Cauda', cp); f.grupos.append((ra, dict(k=.030, g=.022, a=.15, r=.032, cresce=.02, col=2 | 4 | 8 | 16)))
    return mt
def cinto(f, cor='#7a4a2a', y=.500, alto=.022, no=True):
    mt = f.mat(None, cor=lin(cor), sombra=(.55, .45, .5), rim=.5, dupla=1); g = K.torno([(.150, y + alto), (.161, y + alto * .7), (.163, y - alto * .7), (.154, y - alto)], 48, 1.0, .86, (0, 0, .004)); g = (K.por_fora(g[0].reshape(4, -1, 3).astype(float), sobre_roupa(f), .013, 5).reshape(-1, 3).astype(np.float32), *g[1:]); f.poe('Cinto', K.faz(g, mt, jw=K.pesos_perto(g[0], f.partes['Roupa'])))
def louro(f, cor='#e9b93c', y=.168, folga=.002, n=17, comp=.066, tomb=.42):
    """coroa de folhas de louro: dois ramos que se encontram na frente"""
    hd = f.no('head'); h = f.p('head'); mt = f.mat(None, cor=lin(cor), sombra=(.55, .40, .22), spec=1.4, specpow=30, rim=.7, dupla=1, cont=.0012); C = f.partes['Cabelo'].pos if 'Cabelo' in f.partes else f.partes['Face'].pos; Y = h[1] + y; k = np.abs(C[:, 1] - Y) < .022; an = np.arctan2(C[k, 0], C[k, 2] - h[2]); ra = np.hypot(C[k, 0], C[k, 2] - h[2]); rx, zm, zM = corte_cabeca(f, Y); ms = []
    def raio(a):
        q = np.abs((an - a + np.pi) % (2 * np.pi) - np.pi) < .22; b = 1 / math.sqrt((math.sin(a) / rx) ** 2 + (math.cos(a) / ((zM - zm) / 2)) ** 2); return max(b, np.percentile(ra[q], 62) if q.sum() > 4 else b) + folga
    RA = gf1(np.array([raio(a) for a in np.linspace(-np.pi, np.pi, 73)]), 2.2, mode='wrap'); rr = lambda a: float(np.interp((a + np.pi) % (2 * np.pi) - np.pi, np.linspace(-np.pi, np.pi, 73), RA))
    pt = lambda a, dy=0., d=0.: np.array([math.sin(a) * (rr(a) + d), Y + dy + .026 * math.cos(a) , h[2] + math.cos(a) * (rr(a) + d)]); ms.append(K.faz(K.tubo([pt(a) for a in np.linspace(-np.pi * .93, np.pi * .93, 25)], .0065, 7, 60), mt, hd))
    for sg in (-1, 1):
        for i in range(n):
            a = sg * (.10 + (math.pi * .86) * (i / (n - 1))); 
            for q in (-1, 1):
                b = pt(a, 0, .004); av = pt(a - sg * .16, 0, .010) - b; av /= np.linalg.norm(av); up = np.array([0, 1., 0]); d = av * .78 + up * q * tomb; d /= np.linalg.norm(d); ou = np.array([math.sin(a), 0, math.cos(a)]); L = comp * (1.05 - .25 * i / n); e = b + d * L + ou * .016; ms.append(K.faz(K.mecha([b, b + d * L * .5 + ou * .014, e], .030, .007, 7, perfil=lambda t: np.sin(np.pi * np.clip(t * .93 + .06, 0, 1)) ** .75, normal=ou, lados=5)[:4], mt, hd))
    f.poe('Louro', K.emenda(ms))
def capuz(f, cor='#f7f2e6', borda='#8a2a4a', aberto=1.02, cai=.34, seed=8, listra=.05, folga=.012, atras=2.30, lado=2.02, solto=1.0):
    """pano por cima da cabeca, deixando o rosto livre; a parte de tras cai solta nos ombros"""
    hd = f.no('head'); h = f.p('head'); n = 84; ln = 30; a = np.linspace(0, 2 * np.pi, n, endpoint=False) - np.pi; ce = np.array([0, h[1] + .170, -.030]); C = np.concatenate([f.partes[k].pos for k in ('Cabelo', 'Face') if k in f.partes]).astype(float); C = C[C[:, 1] > h[1] + .02]; d = C - ce; r = np.linalg.norm(d, axis=1); d /= r[:, None]; fr = np.cos(a); fim = np.interp(fr, [-1, -.2, .40, .70, 1], [atras, atras - .06, lado, 1.42, aberto]); th = np.linspace(0, 1, ln)[:, None] * fim[None]; D_ = np.stack([np.sin(th) * np.sin(a)[None], np.cos(th), np.sin(th) * np.cos(a)[None]], -1); q = D_.reshape(-1, 3) @ d.T; rr = np.where(q > .968, r[None], 0).max(1).reshape(ln, n); rr = np.maximum(rr, .165); rr = gf1(gf1(rr, 3.0, axis=1, mode='wrap'), 1.6, axis=0, mode='nearest'); rr = np.maximum(rr, np.where(q > .985, r[None], 0).max(1).reshape(ln, n) * .985) + folga; rr = gf1(rr, 1.6, axis=1, mode='wrap'); P = ce + D_ * rr[..., None]; P[..., 1] += .004 * np.sin(a * 7)[None] * np.linspace(0, 1, ln)[:, None]
    mt = pano(f, cor, borda, seed=seed, listra=listra, pregas=12); f.poe('Capuz', K.faz(K.grade(P, True), mt, hd)); L = P[-4]; k = np.argsort(np.abs(((a - np.pi + np.pi) % (2 * np.pi)) - np.pi))[:0]; ix = [i for i in range(n) if fr[i] < .30]; esq = sorted([i for i in ix], key=lambda i: (a[i] if a[i] > 0 else a[i] + 2 * np.pi)); pts = L[esq][::-1]; pts = pts[np.linspace(0, len(pts) - 1, 11).astype(int)] * [1.0, 1, 1]; cp, ra = K.capa(f.M, pts, cai, mt, hd, cadeias=7, seg=3, n=49, abre=1.0 + .10 * solto, afasta=.035 * solto, ondas=6, amp=.012, nome='capuz'); f.poe('Veu', cp); f.grupos.append((ra, dict(k=.05, g=.02, a=.16, r=.03, col=2 | 4)))
def pernas(f, pele, meia=None):
    """pernas de fora (tunica curta): a calca vira pele ou meia"""
    c = np.array(Pt.rgb(meia)) * 255 if meia else np.array([250, 214, 186.]) * np.array(pele); b = np.zeros((512, 512, 4), np.uint8); b[..., :3] = np.clip(c, 0, 255); b[..., 3] = 255; f.calca(b, sombra=(.80, .58, .58) if not meia else (.6, .55, .66), rim=.35)
def sapato(f, cor='#7a4a2a', **k): f.sapato(Pt.tinge(f.img('Shoes'), cor, .6), **k)
def coxa_dentro(f, baixo):
    """a coxa fica escondida dentro da saia curta: corta em cima e afina perto da barra, para nunca furar o pano"""
    q = f.partes['Calca']; f.partes['Calca'] = q = q._corta(q.pos[q.tri][:, :, 1].max(1) < baixo + .085); p = q.pos.astype(float); k = K.suav((p[:, 1] - (baixo - .020)) / .055)
    for sd in ('left', 'right'):
        a, b = f.p(sd + 'UpperLeg'), f.p(sd + 'LowerLeg'); c = f.p(sd + 'Foot'); m_ = np.sign(p[:, 0]) == np.sign(a[0]); y = p[:, 1]; t1 = np.clip((a[1] - y) / (a[1] - b[1]), 0, 1); t2 = np.clip((b[1] - y) / (b[1] - c[1]), 0, 1); ex = a[None] + (b - a)[None] * t1[:, None] + (c - b)[None] * t2[:, None]
        for e in (0, 2): p[m_, e] = (ex[:, e] + (p[:, e] - ex[:, e]) * (1 - .52 * k))[m_]
    q.pos = p.astype(np.float32)
def tunica(f, cor='#d9823f', barra='#8f3f2a', barra2='#f0c060', baixo=.215, manga=1.15, pele=PELE['clara'], cinto_='#6b4326', seed=3, abre=(.178, .160)):
    """tunica curta de gente do povo, com cinto de corda"""
    def bd(t): t.ret(0, .885, 1, .060, barra); t.ret(0, .880, 1, .007, barra2); t.ret(0, .940, 1, .007, barra2)
    ay = float(f.p('leftLowerArm')[1]) - .004
    def mexe(p):
        ax = np.abs(p[:, 0]); k = 1 + (manga - 1) * K.suav((ax - .20) / .20); br = ax > .165; p[br, 1] = ay + (p[br, 1] - ay) * k[br]; p[br, 2] = .014 + (p[br, 2] - .014) * k[br]; return p
    t = Tela2D(2048, cor=cor); [(t.ret(x0, .375, .30, .05, barra), t.ret(x0, .372, .30, .006, barra2)) for x0 in (.0, .70)]; im = Pt.tecido(t.img(), F.dobra_de(f, 'Tops_01', .85), .04, 6); f.moletom(im, capuz=False, cordao=False, regra=lambda c: c[:, 1] > .470, mexe=mexe, sombra=(.60, .50, .60)); E.barra_dentro(f)
    ms, ra = K.saia(f.M, (.512, .150, .128), (baixo, *abre), f.mat(pano_liso(cor, barra=bd, seed=seed), sombra=(.60, .50, .60), rim=.45, dupla=1), f.no('hips'), cadeias=18, seg=3, pregas=11, amp=.040, cz=.004, solta=.18); f.poe('Saia', ms); f.grupos.append((ra, dict(k=.075, g=.012, a=.22, r=.017, col=4 | 8))); pernas(f, pele); coxa_dentro(f, baixo); sapato(f); cinto_ and cinto(f, cinto_)   # a coxa fica escondida dentro da saia
def pergaminho(f, lado='right', aberto=False, cor='#f3e3bd'):
    """rolo de papel preso na mao"""
    no = f.no(lado + 'Hand'); h = f.p(lado + 'Hand'); sg = 1 if lado == 'left' else -1; c = h + np.array([sg * .058, -.022, .010]); mt = f.mat(None, cor=lin(cor), sombra=(.66, .54, .50), rim=.4, dupla=1); mv = f.mat(None, cor=lin('#c23a2f'), sombra=(.5, .3, .4)); L = .115
    ms = [K.faz(K.tubo([c + [0, 0, -L], c, c + [0, 0, L]], .019, 14, 6), mt, no), K.faz(K.tubo([c + [0, 0, -.012], c, c + [0, 0, .012]], .0215, 14, 4), mv, no)]
    for z in (-L, L): ms.append(K.faz(K.torno([(.001, 0), (.019, 0.0005)], 14, 1, 1, (0, 0, 0)), mt, no)) if False else None
    f.poe('Rolo' + lado, K.emenda([x for x in ms if x is not None]))
# ------------------------------------------------------------------ corpos
def sobrancelha(f, cor, graus=14., sobe=.0):
    """gira as sobrancelhas para um ar mais leve (positivo = tira a cara de bravo)"""
    F_ = f.partes['Face']; al = np.array(lin(cor)); ids = [i for i, x in enumerate(f.mats) if np.abs(np.array(x.cor[:]) - al).max() < 1e-4 and x.tex >= 0 and (F_.mat == i).any()]
    v = np.unique(F_.tri[np.isin(F_.mat, ids)]); p = F_.pos.astype(float)
    for sg in (-1, 1):
        k = v[p[v, 0] * sg > 0]
        if not len(k): continue
        c = p[k].mean(0); a = math.radians(graus) * sg * -1; d = p[k, :2] - c[:2]; p[k, 0] = c[0] + d[:, 0] * math.cos(a) - d[:, 1] * math.sin(a); p[k, 1] = c[1] + sobe + d[:, 0] * math.sin(a) + d[:, 1] * math.cos(a)
    F_.pos = p.astype(np.float32)
def _homem(forma='heroi', pele='clara', iris='#7a5230', cab='#4a2f20', ponta=None, sobr=None, idade=.0, olho=(1.22, 1.42), queixo=.90, boca_folga=None, cilio='#2a1c18', nariz=None, blush=.24, regra=None, mexe=None, brilho=.28, contraste=1., cabelo=True, maxilar=.0, bochecha=.02, pesc=MAO, leve=0.):
    f = F.Figura('HairSample_Male', rosto=dict(olho_x=olho[0], olho_y=olho[1], olho_desce=.10, queixo=queixo, maxilar=maxilar, bochecha=bochecha, boca=1.0, iris=1.05, sobr=2.8), forma=forma, nariz=nariz)
    def pl(im):
        im = limpa_olheira(im); im = rugas(im, idade) if idade > 0 else im; rosa(im, .30, .635, .078, blush); rosa(im, .70, .635, .078, blush); return im
    f.rosto(iris=iris, sobr=sobr or cab, cilio=cilio, pele=PELE[pele], ruga=pl, brilho=1.15, **(dict(boca=dict(folga=boca_folga)) if boca_folga else {})); f.corpo_pele(pesc); leve and sobrancelha(f, sobr or cab, leve)
    if cabelo: f.cabelo(None, cab, ponta or cab, brilho=brilho, regra=regra, mexe=mexe, contraste=contraste); sem_antena(f)
    return f
CURTO = dict(mexe=lambda p: p * [.965, .955, .955])
def sem_antena(f):
    """tira a mecha espetada do topo (marca do apresentador)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    h = f.partes['Cabelo']; u, inv = np.unique(np.round(h.pos, 4), axis=0, return_inverse=True); T = inv.reshape(-1)[h.tri]; k = len(u); _, lb = connected_components(coo_matrix((np.ones(len(T) * 2), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (k, k)), False); c = lb[int(np.argmax(u[:, 1]))]; f.partes['Cabelo'] = h._corta(lb[T[:, 0]] != c)
def povo(cor='#d9823f', barra='#8f3f2a', cab='#5a3822', ponta='#8a5a30', iris='#7a4a28', pele='clara'):
    f = _homem('heroi', pele, iris, cab, ponta, leve=9., **CURTO); tunica(f, cor, barra, pele=PELE[pele]); return f.pronto('povo')
def romano(cab='#6a4a32', ponta=None, borda='#8a2a4a', cor='#f7f2e6', robe='#efe7d6', iris='#5a6a8a', forma='velho', idade=.55, careca=False, louros=None, veu=False, pele='clara', olho=(1.12, 1.22), listra=.15, sobr=None, segura=None, nome='romano', nariz=(.105, .090, .385)):
    f = _homem(forma, pele, iris, cab, ponta, sobr, idade, olho, .92, cabelo=not careca, nariz=nariz if forma == 'velho' else None, maxilar=.02 if forma == 'velho' else 0, bochecha=.04, **CURTO)
    if careca: cabelo_lados(f, cab, ponta or cab, y0=1.055, comp=.150, n=26, contraste=.5)
    batina(f, robe, barra=False, manga=1.32, abre=(.200, .180), dob=.7); toga(f, cor, borda, listra=listra); sapato(f, '#6e3a2a', spec=.3); veu and capuz(f, cor, borda); louros and louro(f, louros); segura and pergaminho(f, segura); return f.pronto(nome)
def cesar(): return romano(cab='#5a4636', ponta='#7d6650', borda='#b3192f', cor='#fbf6ea', robe='#c22a3a', iris='#4a6fae', idade=.35, louros='#efbb3a', olho=(1.14, 1.26), listra=.20, nome='cesar')
def pontifice(segura=None): return romano(cab='#3a2f3f', ponta='#5a4a62', borda='#6a2a8a', cor='#f4eefa', robe='#ece4f2', iris='#8a4fc9', idade=.40, veu=True, olho=(1.10, 1.08), listra=.18, segura=segura, nome='pontifice')
def cicero(): return romano(cab='#b9b2a8', ponta='#dcd6cc', borda='#8a2a3a', cor='#f6f3ea', robe='#e8e0d0', iris='#5f7a5a', idade=.85, careca=True, olho=(1.06, 1.06), listra=.09, nome='cicero')
def augusto(): return romano(cab='#c9923a', ponta='#f0cc78', borda='#d9a62e', cor='#f3f6ff', robe='#3a5fb8', iris='#3a8fd9', forma='heroi', idade=0, louros='#efbb3a', olho=(1.24, 1.42), listra=.16, nome='augusto')

def sosigenes(segura=None):
    f = _homem('velho', 'morena', '#3a6a8a', '#8f8a86', idade=1., olho=(1.10, 1.16), cabelo=False, boca_folga=(.022, .070), sobr='#b9b4ae', cilio='#2a2624'); cor = '#24407e'
    def pinta(t):
        r = R(4)
        for _ in range(70): x, y, q = r.rand(), r.rand(), r.uniform(.0025, .006); t.poli([(x + (q if k % 2 == 0 else q * .4) * math.sin(k * math.pi / 4), y - (q if k % 2 == 0 else q * .4) * math.cos(k * math.pi / 4)) for k in range(8)], '#f3d77a')
        [t.ret(x0, .385, .30, .05, '#e2b04a') for x0 in (.0, .70)]
    batina(f, cor, barra=True, manga=1.45, pinta=pinta, abre=(.205, .185)); toga(f, '#2f9a93', '#e9c25a', listra=.10); sapato(f, '#8a5a34'); cabelo_lados(f, '#b7b1ab', '#e0dcd6', y0=1.045, comp=.20, n=26, seed=6, contraste=.45); barba(f, '#d8d3cc', '#a9a49e', .25, seed=9)
    hd = f.no('head'); h = f.p('head'); Y = h[1] + .185; rx, zm, zM = corte_cabeca(f, Y); g = K.torno([(1.0, Y + .016), (1.035, Y + .010), (1.035, Y - .010), (1.0, Y - .016)], 60, rx + .006, (zM - zm) / 2 + .006, (0, 0, (zM + zm) / 2)); f.poe('Fita', K.faz(g, f.mat(None, cor=lin('#e2b04a'), sombra=(.55, .40, .3), rim=.6, dupla=1), hd)); segura and pergaminho(f, segura); return f.pronto('sosigenes')
def tiara(f):
    """tiara papal: tres coroas de ouro"""
    hd = f.no('head'); y0 = 1.055; rx, zm, zM = corte_cabeca(f, y0 + .01); cz = (zm + zM) / 2; rz = (zM - zm) / 2 + .016; rx += .016; pf = K.curva([(1.0, 0, 0), (1.10, .10, 0), (1.06, .22, 0), (.80, .33, 0), (.40, .395, 0), (.001, .41, 0)], 30); branco = f.mat(None, cor=lin('#fbf8f0'), sombra=(.60, .52, .62), rim=.5, dupla=1); g = K.torno([(p[0], y0 + p[1]) for p in pf][::-1], 56, rx, rz, (0, 0, cz)); ms = [K.faz(g, branco, hd)]; ou = OURO(f); cores = [f.mat(None, cor=lin(c), sombra=(.5, .3, .4), spec=2., specpow=50) for c in ('#c9283a', '#2a62c9', '#1f9a5b')]
    raio = lambda y: float(np.interp(y, pf[:, 1], pf[:, 0]))
    for q, y in enumerate((.018, .135, .245)):
        a = np.linspace(0, 2 * np.pi, 72, endpoint=False); P = np.stack([np.stack([np.sin(a) * rx * raio(y + d) * e, np.full(72, y0 + y + d) + (.030 * np.maximum(0, np.cos(a * 9)) if d > .04 else 0), np.cos(a) * rz * raio(y + d) * e + cz], 1) for d, e in ((0, 1.0), (.003, 1.035), (.044, 1.035), (.047, 1.01))]); ms.append(K.faz(K.grade(P, True, inv=True), ou, hd))
        for i in range(12): b = 2 * np.pi * i / 12; c = (math.sin(b) * rx * raio(y + .022) * 1.045, y0 + y + .022, math.cos(b) * rz * raio(y + .022) * 1.045 + cz); ms.append(K.faz(K.esfera(c, .0125, 10), cores[(i + q) % 3], hd))
    t = y0 + .41; ms += [K.faz(K.esfera((0, t + .012, cz), .018, 12), ou, hd), K.faz(K.tubo([(0, t + .02, cz), (0, t + .05, cz), (0, t + .080, cz)], .006, 8, 6), ou, hd), K.faz(K.tubo([(-.022, t + .058, cz), (0, t + .058, cz), (.022, t + .058, cz)], .006, 8, 6), ou, hd)]; f.poe('Tiara', K.emenda(ms))
def mozeta(f, cor='#b3202f', baixo=.60, forro='#fbf6ea', esconde=0., solto=0.):
    """capinha curta nos ombros"""
    n = 96; a = np.linspace(0, 2 * np.pi, n, endpoint=False); q = np.linspace(0, 1, 12); base = f.partes['Roupa']; P = np.stack([np.stack([np.sin(a) * K.lerp(.050, .205, k ** .8), np.full(n, K.lerp(.788, baixo, k ** 1.25)) - .020 * np.cos(a) * k, np.cos(a) * K.lerp(.050, .165, k ** .8) + .010], 1) for k in q]); P = K.por_fora(P, base, .010 + .012 * q, 6); P = gf1(gf1(P, 2.4, axis=1, mode='wrap'), .8, axis=0, mode='nearest'); P = K.por_fora(P, base, .010 + (.010 + solto) * q, 3); P[..., [0, 2]] *= 1 + (.012 * q[:, None, None] * (.5 + .5 * np.cos(a * 16))[None, :, None]); g = K.grade(P, True)
    if esconde:   # a roupa que fica embaixo da capinha sai, para nao furar o pano quando o braco sobe
        from scipy.spatial import cKDTree as KD
        c = base.pos[base.tri].mean(1); d, i = KD(P.reshape(-1, 3)).query(c); b2 = base._corta(~((d < .055) & (q[i // n] < esconde))); d, i = KD(P.reshape(-1, 3)).query(b2.pos); k = np.clip((.060 - d) / .020, 0, 1) * (1 - .75 * np.clip((q[i // n] - .85) / .15, 0, 1)); b2.pos = (b2.pos - b2.nor * (.017 * k)[:, None]).astype(np.float32); f.partes['Roupa'] = b2
    f.poe('Mozeta', K.faz(g, f.mat(None, cor=lin(cor), sombra=(.55, .42, .52), rim=.5, dupla=1), jw=K.pesos_perto(g[0], base, 8))); bt = OURO(f); f.poe('BotM', K.emenda([K.faz(K.esfera(P[k, 0] + [0, 0, .004], .0085, 10), bt, jw=K.pesos_perto(np.repeat([P[k, 0]], 77, 0), base)) for k in (3, 6, 9)])) if False else None
def papa(segura=None):
    f = _homem('velho', 'idoso', '#6a86ae', '#f1eee8', idade=.9, olho=(1.06, 1.10), cabelo=False, boca_folga=(.022, .070), sobr='#d9d5ce', cilio='#4a3c38', blush=.30); batina(f, '#fdfaf2', barra=True, manga=1.50); mozeta(f); sapato(f, '#b3202f'); ou = OURO(f)
    t = Tela2D(256, 1024, cor='#c9283a'); t.ret(0, 0, .10, 1, '#efc04a'); t.ret(.90, 0, .10, 1, '#efc04a'); [(t.c.save(), t.c.translate(.5, y), t.c.scale(1, .25), t.cruz(0, 0, .62, '#f6cf63', '#9a6a14'), t.c.restore()) for y in (.25, .55, .85)]; me = f.mat(Pt.tecido(t.img(), None, .04, 5), sombra=(.55, .42, .55), rim=.5, dupla=1)
    b0 = f.partes['Roupa']; f.partes['Roupa'] = K.emenda([b0, f.partes['Mozeta']]); f.poe('Estola', K.emenda([fita_corpo(f, [(s * .046, .765), (s * .060, .70), (s * .062, .58), (s * .068, .44), (s * .080, .24)], .050, me, sobra=.010) for s in (-1, 1)])); f.partes['Roupa'] = b0
    c = np.array([0, .640, .185]); f.poe('Cruz', K.emenda([K.faz(K.tubo([(-.052, .752, .090), (-.030, .690, .160), (0, .668, .180), (.030, .690, .160), (.052, .752, .090)], .0042, 7, 26), ou, f.no('upperChest')), K.faz(K.caixa(c, (.016, .070, .010)), ou, f.no('upperChest')), K.faz(K.caixa(c + [0, .012, 0], (.046, .016, .010)), ou, f.no('upperChest'))])); cabelo_lados(f, '#f3f0ea', '#d9d5ce', y0=1.045, comp=.15, n=26, seed=4, contraste=.42); barba(f, '#f6f3ee', '#dcd7d0', .23, seed=12); tiara(f); segura and pergaminho(f, segura); return f.pronto('papa')
# ------------------------------------------------------------------ mulheres (corpo do mesmo molde, rosto e cabelo femininos)
def _mulher(pele='clara', iris='#3f8f5a', cab='#4a2a1c', ponta=None, sobr=None, cilio='#2a1512', blush=.30, regra=None, mexe=None, brilho=.40, olho=(1.30, 1.52), pesc=MAO, cabelo='Vivi', solto=1., antena=2, contraste=1.):
    f = F.Figura('HairSample_Male', rosto=dict(olho_x=olho[0], olho_y=olho[1], olho_desce=.10, queixo=.84, boca=.96, iris=1.16, sobr=2.0), forma='moca')
    def pl(im): im = limpa_olheira(im); rosa(im, .30, .635, .080, blush); rosa(im, .70, .635, .080, blush); return im
    f.rosto(iris=iris, sobr=sobr or cab, cilio=cilio, pele=PELE[pele], ruga=pl, brilho=1.25); f.corpo_pele(pesc); sobrancelha(f, sobr or cab, 24., .004)
    if cabelo: f.cabelo(cabelo, cab, ponta or cab, brilho=brilho, regra=regra, mexe=mexe, solto=solto, escala=(1.075, 1.0, 1.05), desl=(0, .004, .006), contraste=contraste); [sem_antena(f) for _ in range(antena)]
    return f
def cilios(f, cor='#2a1512'):
    """tres cilios no canto de fora de cada olho"""
    lado, ey, ez = f.M.rosto['olho']; hd = f.no('head'); mt = f.mat(None, cor=lin(cor), semluz=1, cont=0, dupla=1, projeta=0); ms = []; W = float(f.M.rosto['W0'])
    for sg in (-1, 1):
        for dx, dy, an, L in ((.31, .105, 24, .070), (.335, .045, 6, .062), (.33, -.015, -12, .048)):
            x, y = sg * (lado + dx * W * .92), ey + dy * W + .012; z, _ = frente_z(f, sg * min(abs(x), lado + .30 * W), y); d = np.array([sg * math.cos(math.radians(an)), math.sin(math.radians(an)), -.55]); b = np.array([x, y, z + .004]); e = b + d * L * W * 1.25; q = np.array([0, 1., 0]) * .0050; P = np.array([b + q, b - q, e]); ms.append(K.faz((P.astype(np.float32), np.tile([0, 0, 1.], (3, 1)).astype(np.float32), np.zeros((3, 2), np.float32), np.array([[0, 1, 2]])), mt, hd))
    f.poe('Cilios', K.emenda(ms))
def coque(f, cor, y=.215, z=-.235, r=.070, fita=None):
    hd = f.no('head'); h = f.p('head'); mt = mat_fios(f, cor, cor, brilho=.3); c = h + np.array([0, y, z]); ms = [K.faz(K.esfera(c, r, 18, (1.05, .95, .85)), mt, hd)]
    if fita: ms.append(K.faz(K.torno([(r * .72, -.012), (r * .80, 0), (r * .72, .012)], 28, 1.05, .9, c + [0, 0, r * .55]), f.mat(None, cor=lin(fita), sombra=(.55, .45, .5), dupla=1), hd)) if False else None
    f.poe('Coque', K.emenda([x for x in ms if x is not None]))
def cidada(cor='#d9705a', xale='#f2d9a0', borda='#a83f3a', cab='#5a2f1e', ponta='#8a5030'):
    f = _mulher('clara', '#5a8a3a', cab, ponta); batina(f, cor, barra=True, manga=1.25, abre=(.198, .178)); toga(f, xale, borda, larg=.13, listra=.12); sapato(f, '#8a5a34'); coque(f, cab); return f.pronto('cidada')
def aperta(y0, rx, rz, cz=-.010, faixa=.05):
    """na altura do gorro/chapeu o cabelo nao passa do raio dado"""
    def fz(p):
        q = p.copy(); k = K.suav((p[:, 1] - y0) / faixa); r = np.hypot(p[:, 0] / rx, (p[:, 2] - cz) / rz); g = np.where(r > 1, 1 / np.maximum(r, 1e-6), 1); g = 1 + (g - 1) * k; q[:, 0] = p[:, 0] * g; q[:, 2] = (p[:, 2] - cz) * g + cz; return q
    return fz
def sob_chapeu(f, Y, rx, rz, cz, folga=.965, corta=.0, desce=.030):
    """tira o cabelo que o chapeu cobre e prende na cabeca o que sai por baixo dele"""
    hd = f.no('head'); cb = f.partes['Cabelo']; q = cb.pos[cb.tri].astype(float); cb = cb._corta(q[:, :, 1].min(1) < Y - corta); q = cb.pos.astype(float); w = K.suav((q[:, 1] - (Y - corta - desce)) / desce); ra = np.hypot(q[:, 0] / rx, (q[:, 2] - cz) / rz); g = 1 + (np.minimum(1, folga / np.maximum(ra, 1e-6)) - 1) * w; q[:, 0] *= g; q[:, 2] = (q[:, 2] - cz) * g + cz; cb.pos = q.astype(np.float32)
    w = K.suav((q[:, 1] - (Y - corta - desce - .055)) / .050).astype(np.float32); k = cb.peso.argmin(1); n = np.arange(len(k)); pe = cb.peso * (1 - w)[:, None]; jt = cb.junta.copy(); pe[n, k] = w; jt[n, k] = hd; pe /= np.maximum(pe.sum(1, keepdims=True), 1e-9); cb.junta, cb.peso = jt, pe.astype(np.float32); f.partes['Cabelo'] = cb
def gorro(f, cor='#8fb4e8', barra_='#ffffff', bolas='#ffffff'):
    """touca de dormir com pompom caido"""
    hd = f.no('head'); h = f.p('head'); C = np.concatenate([f.partes['Cabelo'].pos, f.partes['Face'].pos]).astype(float); Y = h[1] + .205; k = np.abs(C[:, 1] - Y) < .02; rx = float(np.abs(C[k, 0]).max()) + .008; z0, z1 = float(C[k, 2].min()) - .008, float(C[k, 2].max()) + .008; cz, rz = (z0 + z1) / 2, (z1 - z0) / 2; topo = float(C[:, 1].max()) + .02; t = Tela2D(1024, cor=cor); [t.circ((i + .5 * (j % 2)) / 16, j / 10, .010, bolas) for i in range(17) for j in range(10)]; mt = f.mat(Pt.tecido(t.img(), None, .05, 4), sombra=(.58, .52, .66), rim=.5, dupla=1); br = f.mat(None, cor=lin(barra_), sombra=(.66, .60, .70), rim=.5, dupla=1); pf = K.curva([(1.0, Y, 0), (.99, K.lerp(Y, topo, .45), 0), (.80, K.lerp(Y, topo, .88), 0), (.50, topo + .045, 0), (.27, topo + .085, 0)], 16)[:, :2]; g = K.torno([(a, b) for a, b in pf], 52, rx, rz, (0, 0, cz)); ms = [K.faz(g, mt, hd), K.faz(K.torno([(1.0, Y + .030), (1.065, Y + .020), (1.072, Y - .022), (1.0, Y - .034)], 52, rx, rz, (0, 0, cz)), br, hd)]
    b = np.array([0, topo + .070, cz]); pts = [b, b + [.060, .065, -.01], b + [.150, .045, -.02], b + [.215, -.075, -.02]]; nos = K.corda(f.M, pts, 'gorro', hd, 3); C_ = K.curva(pts, 18); g = K.tubo(C_, lambda q: K.lerp(rx * .27, .016, q ** .8), 16, 18); tt = np.repeat(np.linspace(0, 1, 18), 17); ms.append(K.faz(g, mt, jw=K.pesos_cadeia(g[0], tt, nos, hd, preso=.12))); e = K.esfera(C_[-1] + [.006, -.02, 0], .036, 16); ms.append(K.faz(e, br, jw=K.pesos_cadeia(e[0], np.ones(len(e[0])), nos, hd))); f.poe('Gorro', K.emenda(ms)); f.grupos.append(([nos[0]], dict(k=.05, g=.03, a=.12, r=.02, col=2)))
    # o cabelo de baixo da touca nao aparece por cima dela: corta o que ela cobre e prende o alto das mechas na cabeca
    cb = f.partes['Cabelo']; q = cb.pos[cb.tri].astype(float); c = q.mean(1); fr = np.abs(np.degrees(np.arctan2(c[:, 0], c[:, 2] - cz))) < 34; cb = cb._corta((q[:, :, 1].min(1) < Y - .036) & ~(fr & (q[:, :, 1].max(1) > Y - .052)))
    q = cb.pos.astype(float); w = K.suav((q[:, 1] - (Y - .062)) / .034); ra = np.hypot(q[:, 0] / rx, (q[:, 2] - cz) / rz); g = 1 + (np.minimum(1, .965 / np.maximum(ra, 1e-6)) - 1) * w; q[:, 0] *= g; q[:, 2] = (q[:, 2] - cz) * g + cz; cb.pos = q.astype(np.float32)
    w = K.suav((q[:, 1] - (Y - .120)) / .050).astype(np.float32); k = cb.peso.argmin(1); n = np.arange(len(k)); pe = cb.peso * (1 - w)[:, None]; perde = pe[n, k].copy(); pe[n, k] = w; jt = cb.junta.copy(); jt[n, k] = hd; pe /= np.maximum(pe.sum(1, keepdims=True), 1e-9); cb.junta, cb.peso = jt, pe.astype(np.float32); f.partes['Cabelo'] = cb
def dorminhoca():
    f = _mulher('clara', '#8a5ac9', '#6a3f8a', '#c98ad9', mexe=aperta(.165, .212, .222)); batina(f, '#f3ecfb', barra=False, manga=1.30, abre=(.200, .182))
    n = 120; a = np.linspace(0, 2 * np.pi, n, endpoint=False); q = np.linspace(0, 1, 7); P = np.stack([np.stack([np.sin(a) * (.050 + .070 * k), np.full(n, .742 - .018 * k ** 2) - .030 * k * np.cos(a), np.cos(a) * (.050 + .066 * k) + .012], 1) for k in q]); P = K.por_fora(P, f.partes['Roupa'], .008 + .004 * q, 5); P[..., 1] += (.5 + .5 * np.sin(a * 13))[None] * .012 * q[:, None]; g = K.grade(P, True); f.poe('Gola', K.faz(g, f.mat(None, cor=lin('#b79be0'), sombra=(.6, .5, .66), dupla=1), jw=K.pesos_perto(g[0], f.partes['Roupa']))); sapato(f, '#b79be0'); gorro(f, '#9a7fd6', '#ffffff', '#e9defa'); return f.pronto('dorminhoca')
def franzido(f, cor='#ffffff', larg=.075, alto=.030, n=150, voltas=21, y=.752):
    """gola rufo redonda dos anos 1500"""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); q = np.linspace(0, 1, 7); base = f.partes['Roupa']; P = np.stack([np.stack([np.sin(a) * (.052 + larg * k), y + alto * k * np.sin(a * voltas) * .55 - .030 * k * np.cos(a) + .010 * k, np.cos(a) * (.052 + larg * .95 * k) + .010], 1) for k in q]); up = f.no('upperChest'); g = K.grade(P, True); f.poe('Rufo', K.faz(g, f.mat(None, cor=lin(cor), sombra=(.68, .62, .74), rim=.4, dupla=1), jw=K.pesos_rigidos(len(g[0]), f.no('neck'))))
def astronomo(cab='#4a3626', ponta='#6e5238', barba_='#5a4230', cor='#2f2b38', careca=False, segura=None, pele='clara', iris='#5a7a4a'):
    f = _homem('velho', pele, iris, cab, ponta, idade=.45, olho=(1.10, 1.18), cabelo=not careca, boca_folga=(.022, .070), **CURTO); batina(f, cor, barra=False, manga=1.30, abre=(.200, .180)); sapato(f, '#2a2226'); franzido(f, larg=.060)
    if careca: cabelo_lados(f, cab, ponta, y0=1.05, comp=.15, n=26, contraste=.5)
    barba(f, barba_, ponta, .135, seed=5, larg=.86); cinto(f, '#7a5a3a'); segura and pergaminho(f, segura); return f.pronto('astronomo')
def teresa():
    """freira carmelita: habito marrom, veu preto"""
    f = _mulher('clara', '#6a4a30', '#4a3020', cabelo=None); batina(f, '#7a5238', barra=False, manga=1.45, abre=(.205, .188)); sapato(f, '#4a3020'); f.partes['Cabelo'] = f.partes['Pele']; capuz(f, '#fbf8f2', None, aberto=1.30, cai=.16, folga=.008, lado=2.20, atras=2.4); a, b = f.partes.pop('Capuz'), f.partes.pop('Veu'); f.poe('Touca', a); capuz(f, '#2b2730', None, aberto=1.12, cai=.40, folga=.026, lado=2.00, atras=2.3); f.partes.pop('Cabelo'); mozeta(f, '#fbf8f2', baixo=.645, esconde=.80, solto=.008); return f.pronto('teresa')
def tricornio(f, cor='#23232b', fita='#e2b04a'):
    hd = f.no('head'); h = f.p('head'); C = f.partes['Cabelo'].pos.astype(float); Y = h[1] + .235; k = np.abs(C[:, 1] - Y) < .025; rx = float(np.percentile(np.abs(C[k, 0]), 97)) + .004; rz = float(np.percentile(C[k, 2], 97) - np.percentile(C[k, 2], 3)) / 2 + .006; cz = float(np.percentile(C[k, 2], 97) + np.percentile(C[k, 2], 3)) / 2; topo = float(C[:, 1].max()); mt = f.mat(None, cor=lin(cor), sombra=(.42, .40, .52), rim=.7, dupla=1); ou = f.mat(None, cor=lin(fita), sombra=(.55, .40, .3), rim=.6, dupla=1, cont=0); alt = max(.10, topo - Y + .016); g = K.torno([(.001, Y + alt), (.55, Y + alt * .97), (.86, Y + alt * .76), (.97, Y + alt * .35), (1.0, Y)], 56, rx, rz, (0, 0, cz)); ms = [K.faz(g, mt, hd)]
    n = 108; a = np.linspace(0, 2 * np.pi, n, endpoint=False); lado = np.maximum(0, np.cos(1.5 * (((a + np.pi / 3) % (2 * np.pi / 3)) - np.pi / 3 + 0) )) ; dob = np.abs(np.sin(1.5 * a)) ** 1.6   # 1 no meio de cada aba dobrada, 0 nas pontas (frente, tras-esq, tras-dir)
    P = []
    for q in np.linspace(0, 1, 9):
        ex = 1 + q * (.62 * (1 - dob) + .16 * dob); sobe = q * (.135 * dob + .012 * (1 - dob)) ; P.append(np.stack([np.sin(a) * rx * ex, Y - .004 + sobe, np.cos(a) * rz * ex + cz], 1))
    P = np.stack(P); g = K.grade(P, True); ms.append(K.faz(g, mt, hd)); B = P[-1]; ms.append(K.faz(K.tubo(np.vstack([B[::3], B[:1]]), .0070, 7, 110), ou, hd)); f.poe('Tricornio', K.emenda(ms)); sob_chapeu(f, Y, rx, rz, cz, corta=-.004)
def casaca_tela(cor='#8a2f36', colete='#e9c46a', forro=None, botao='#f0d070', gravata='#fbf8f0'):
    """casaca dos anos 1700: colete no meio, botoes dourados, punho largo"""
    t = Tela2D(2048, cor=cor); esc = Pt.escurece(cor, .62) if hasattr(Pt, 'escurece') else '#4a1a22'
    t.poli([(.430, .44), (.570, .44), (.560, 1.0), (.440, 1.0)], colete)
    for k in range(9): y = .50 + k * .055; t.circ(.5, y, .0072, botao, borda='#8a6a20', w=.0016); 
    t.cam([(.5, .46), (.5, 1.0)], False); t.linha('#a88a3a', .0022, .6)
    for sg in (-1, 1):
        g = lambda x: .5 + sg * x
        t.cam([(g(.070), .44), (g(.060), 1.0)], False); t.linha(esc, .0065); t.cam([(g(.078), .44), (g(.068), 1.0)], False); t.linha(botao, .0032, .9)
        for k in range(8): t.circ(g(.092), .50 + k * .062, .0078, botao, borda='#8a6a20', w=.0016)
        t.poli([(g(.095), .845), (g(.150), .845), (g(.150), .880), (g(.095), .880)], esc, borda=botao, w=.002)
    for x0 in (.0, .70): t.ret(x0, .325, .30, .085, colete); t.ret(x0, .321, .30, .006, esc); t.ret(x0, .410, .30, .080, gravata); [t.circ(x0 + .04 + .075 * k, .365, .0085, botao, borda='#8a6a20', w=.0016) for k in range(4)]
    return t
def plastrao(f, cor='#fbf8f0'):
    """lenco branco franzido no pescoco"""
    b = f.partes['Roupa']; mt = f.mat(None, cor=lin(cor), sombra=(.68, .62, .74), rim=.4, dupla=1); g = K.torno([(.060, .792), (.070, .780), (.074, .765), (.066, .752)], 40, 1.0, .95, (0, 0, .004)); ms = [K.faz(g, mt, jw=K.pesos_perto(g[0], b))]
    for i, (w, y0, y1, fo) in enumerate(((.088, .752, .655, .012), (.070, .752, .690, .022))):
        u = np.linspace(-1, 1, 17); v = np.linspace(0, 1, 9); P = np.zeros((9, 17, 3))
        for j, q in enumerate(v): P[j] = np.stack([u * w / 2 * (.55 + .55 * q), np.full(17, K.lerp(y0, y1, q)) - .010 * q * (1 - u ** 2), np.full(17, .10)], 1)
        P = K.por_fora(P, b, fo + .004 * v, 6); P[..., 2] += .007 * v[:, None] * np.cos(u * np.pi * 3)[None]; g = K.grade(P)
        if g[1][:, 2].mean() < 0: g = K.grade(P, inv=True)
        ms.append(K.faz(g, mt, jw=K.pesos_perto(g[0], b)))
    f.poe('Plastrao', K.emenda(ms))
def aba_casaca(f, cor='#8a2f36', baixo=.262):
    """abas da casaca, abertas na frente"""
    mt = f.mat(pano_liso(cor, seed=6, pregas=16, forca=.12), sombra=(.52, .42, .56), rim=.45, dupla=1); n = 40; a = np.linspace(math.radians(30), math.radians(330), n); ln = [(math.sin(x) * .152, .520, math.cos(x) * .131 + .004) for x in a[::4]] ; ms, ra = K.saia(f.M, (.520, .152, .131), (baixo, .205, .185), mt, f.no('hips'), cadeias=10, seg=2, pregas=9, amp=.022, cz=.002, solta=.18, nome='aba'); an = np.degrees(np.arctan2(ms.pos[:, 0], ms.pos[:, 2])); t = ms.tri; vz = (np.abs(an[t]).max(1) < 60) & (an[t].max(1) > .01) & (an[t].min(1) < -.01) | (np.abs(an[t]) <= .01).any(1) & (np.abs(an[t]).max(1) < 60); ms = ms._corta(~vz)
    P = ms.pos.astype(float); an = np.degrees(np.arctan2(P[:, 0], P[:, 2])); lim = 16 + 26 * np.clip((.52 - P[:, 1]) / .26, 0, 1); k = np.abs(an) < lim; r_ = np.hypot(P[:, 0], P[:, 2]); q = np.radians(np.sign(an) * lim); P[k, 0], P[k, 2] = (np.sin(q) * r_)[k], (np.cos(q) * r_)[k]; ms.pos = P.astype(np.float32); f.poe('Aba', ms)   # a beirada acompanha a curva, sem dente de serra
    f.grupos.append((ra, dict(k=.075, g=.012, a=.22, r=.012, col=4 | 8)))
def ingles(cor='#a8343c', colete='#efcf7a', cab='#e9e4da', ponta='#ffffff', iris='#4a7a4a', chapeu=True, pele='rosada', calca_='#efe2c4', forma='heroi', sobr=None, idade=0, contraste=.6, leve=0., brilho=.28):
    f = _homem(forma, pele, iris, cab, ponta, sobr or '#8a6a4a', idade, olho=(1.18, 1.32), contraste=contraste, leve=leve, brilho=brilho, **CURTO); d = F.dobra_de(f, 'Tops_01', .85); f.moletom(Pt.tecido(casaca_tela(cor, colete).img(), d, .035, 8), capuz=False, cordao=False, sombra=(.54, .44, .58)); aba_casaca(f, cor); plastrao(f); pernas(f, PELE[pele], calca_); sapato(f, '#2a2226', spec=.7, specpow=40); chapeu and tricornio(f); return f.pronto('ingles')
def sueco(): return ingles('#2f5aa8', '#f2c53d', '#efbd58', '#f7d27a', '#3a8fd9', False, 'clara', '#f1ead8', sobr='#a8813a', contraste=.5, leve=12., brilho=.15)
def tranca(f, sg, cor, ponta, comp=.30, z=.055, laco='#f2c53d'):
    hd = f.no('head'); h = f.p('head'); mt = mat_fios(f, cor, ponta, brilho=.3); b = h + np.array([sg * .150, .070, .020]); pts = [b, b + [sg * .030, -.090, z * .7], b + [sg * .012, -.200, z], b + [sg * .004, -comp, z]]; nos = K.corda(f.M, pts, f'tranca{sg}', hd, 4); C = K.curva(pts, 9); ms = []
    for i, c in enumerate(C):
        r = .036 * (1 - .40 * (i / 8)); g = K.esfera(c, r, 14, (1.08, .92, .95)); ms.append(K.faz(g, mt, jw=K.pesos_cadeia(g[0], np.full(len(g[0]), i / 8), nos, hd, preso=.12)))
    fi = f.mat(None, cor=lin(laco), sombra=(.55, .42, .4), dupla=1); g = K.esfera(C[-1] + [0, -.006, 0], .026, 12, (1.5, .55, 1.1)); ms.append(K.faz(g, fi, jw=K.pesos_cadeia(g[0], np.ones(len(g[0])), nos, hd))); g = K.esfera(C[-1] + [0, -.034, 0], .024, 12, (.9, 1.3, .9)); ms.append(K.faz(g, mt, jw=K.pesos_cadeia(g[0], np.ones(len(g[0])), nos, hd))); f.poe(f'Tranca{sg}', K.emenda(ms)); f.grupos.append(([nos[0]], dict(k=.04, g=.03, a=.14, r=.03, col=2 | 4 | 16)))
def sueca():
    f = _mulher('clara', '#3a8fd9', '#f2c257', '#f7d27a', sobr='#b98a34', cilio='#5a3a1a', contraste=.55); batina(f, '#fdfaf2', barra=False, manga=1.30, abre=(.215, .200)); f.partes.pop('Saia'); f.grupos.pop()
    def bd(t):
        t.ret(0, .860, 1, .075, '#f2c53d'); t.ret(0, .853, 1, .007, '#c9283a'); t.ret(0, .935, 1, .007, '#c9283a')
        for i in range(28): x = (i + .5) / 28; t.circ(x, .8975, .011, '#c9283a'); t.circ(x, .8975, .005, '#fdfaf2')
    ms, ra = K.saia(f.M, (.512, .150, .128), (.040, .235, .215), f.mat(pano_liso('#2f62b8', barra=bd, pregas=22, forca=.12, seed=7), sombra=(.56, .46, .60), rim=.5, dupla=1), f.no('hips'), cadeias=11, seg=3, pregas=13, amp=.034, cz=.004, solta=.12); f.poe('Saia', ms); f.grupos.append((ra, dict(k=.055, g=.012, a=.22, r=.012, col=4 | 8)))
    q = f.partes['Roupa']; f.partes['Roupa'] = q._corta(q.pos[q.tri][:, :, 1].min(1) > .506)   # a barra da blusa fica por dentro da saia
    b = f.partes['Roupa']; a = np.linspace(0, 2 * np.pi, 96, endpoint=False); P = np.stack([np.stack([np.sin(a) * .150, np.full(96, y) + (.026 * np.abs(np.sin(a)) if y > .6 else 0), np.cos(a) * .128 + .004], 1) for y in np.linspace(.655, .500, 9)]); P = K.por_fora(P, b, .009, 6); P = gf1(P, 1.6, axis=1, mode='wrap'); g = K.grade(P, True, inv=False); t = Tela2D(512, cor='#c9283a'); t.ret(0, .02, 1, .05, '#f2c53d'); t.ret(0, .93, 1, .05, '#f2c53d'); [t.cam([(.47, y), (.53, y + .06)], False) or t.linha('#fdfaf2', .008) for y in np.arange(.14, .85, .12)]; [t.cam([(.53, y), (.47, y + .06)], False) or t.linha('#fdfaf2', .008) for y in np.arange(.14, .85, .12)]; f.poe('Colete', K.faz(g, f.mat(Pt.tecido(t.img(), None, .04, 5), sombra=(.55, .42, .52), rim=.5, dupla=1), jw=K.pesos_perto(g[0], b))); sapato(f, '#3a2a2a', spec=.6); [tranca(f, sg, '#e8b84a', '#f7d880') for sg in (-1, 1)]; coroa_noiva(f); return f.pronto('sueca')
def coroa_noiva(f):
    """coroa de noiva sueca: aro dourado com pontas e pedrinhas"""
    hd = f.no('head'); C = f.partes['Cabelo'].pos.astype(float); topo = float(C[:, 1].max()); y0 = topo - .045; ou = OURO(f); n = 64; a = np.linspace(0, 2 * np.pi, n, endpoint=False); r = .105; cz = -.01; P = np.stack([np.stack([np.sin(a) * r * e, np.full(n, y0 + y) + (.045 * np.maximum(0, np.cos(a * 8)) ** 1.2 if y > .06 else 0), np.cos(a) * r * e + cz], 1) for y, e in ((0, .96), (.004, 1.0), (.050, 1.05), (.070, 1.10))]); ms = [K.faz(K.grade(P, True, inv=True), ou, hd)]; cs = [f.mat(None, cor=lin(c), sombra=(.5, .3, .4), spec=2., specpow=50) for c in ('#c9283a', '#2a62c9', '#ffffff')]
    for i in range(8): b = 2 * np.pi * i / 8; ms += [K.faz(K.esfera((math.sin(b) * r * 1.12, y0 + .125, math.cos(b) * r * 1.12 + cz), .013, 10), cs[2], hd), K.faz(K.esfera((math.sin(b) * r * 1.03, y0 + .030, math.cos(b) * r * 1.03 + cz), .012, 10), cs[i % 2], hd)]
    f.poe('CoroaN', K.emenda(ms))
def russo():
    f = _homem('velho', 'clara', '#4a6a8a', '#7a5030', '#a8743f', idade=.3, olho=(1.12, 1.22), boca_folga=(.022, .070), **CURTO); d = F.dobra_de(f, 'Tops_01', .9); t = Tela2D(2048, cor='#5d6a4a'); t.cam([(.5, .44), (.5, 1.0)], False); t.linha('#39422c', .006); [t.circ(.518, .52 + .085 * k, .0095, '#d9b45a', borda='#6a5220', w=.002) for k in range(6)]; [t.ret(x0, .40, .30, .09, '#8a6a48') for x0 in (.0, .70)]; f.moletom(Pt.tecido(t.img(), d, .05, 8), capuz=False, cordao=False, sombra=(.52, .48, .58)); aba_casaca(f, '#5d6a4a', .205); f.partes['Aba'] = f.partes['Aba']; pernas(f, PELE['clara'], '#4a4036'); sapato(f, '#2f2620', spec=.4); cinto(f, '#6b4326', y=.545, alto=.020); barba(f, '#8a5a34', '#b98250', .15, seed=7, larg=.9); hd = f.no('head'); h = f.p('head'); C = f.partes['Cabelo'].pos.astype(float); Y = h[1] + .225; k = np.abs(C[:, 1] - Y) < .025; rx = float(np.percentile(np.abs(C[k, 0]), 98)) + .008; z0, z1 = float(np.percentile(C[k, 2], 2)) - .008, float(np.percentile(C[k, 2], 98)) + .008; cz, rz = (z0 + z1) / 2, (z1 - z0) / 2; topo = float(C[:, 1].max()); pe = mat_fios(f, '#8a6a4a', '#b9946a', sombra=(.6, .5, .55)); co = f.mat(None, cor=lin('#4a4036'), sombra=(.5, .45, .5), rim=.5, dupla=1); n = 90; a = np.linspace(0, 2 * np.pi, n, endpoint=False); r = R(3); f_ = 1 + .016 * gf1(r.randn(n), 1.0, mode='wrap'); P = np.stack([np.stack([np.sin(a) * rx * e * f_, np.full(n, Y + y), np.cos(a) * rz * e * f_ + cz], 1) for y, e in ((-.030, .99), (-.024, 1.10), (.020, 1.16), (.062, 1.12), (.070, 1.0))]); ms = [K.faz(K.grade(P, True, inv=True), pe, hd), K.faz(K.torno([(.001, topo + .040), (.60, topo + .034), (.92, topo - .010), (1.0, Y + .05)], 56, rx, rz, (0, 0, cz)), co, hd)]
    for sg in (-1, 1): ms.append(K.faz(K.esfera((sg * rx * 1.02, Y - .075, cz + .02), .060, 16, (.42, 1.25, .85)), pe, hd))
    f.poe('Ushanka', K.emenda(ms)); sob_chapeu(f, Y, rx, rz, cz, corta=.026); return f.pronto('russo')
def _festa_tela(cor='#fdfdfd', detalhe='#cfe4ff'):
    t = Tela2D(2048, cor=cor); t.ret(.09, .905, .82, .10, detalhe); [t.ret(x0, .40, .30, .08, detalhe) for x0 in (.0, .70)]; t.cam([(.5, .44), (.5, .62)], False); t.linha('#b8c8dc', .004); [t.circ(.5, .48 + .05 * k, .006, '#e9b93c') for k in range(3)]; return t
def br1():
    f = _homem('heroi', 'negra', '#6a4020', '#1c1618', '#3a2c2a', olho=(1.26, 1.48), blush=.16, leve=14., **CURTO); d = F.dobra_de(f, 'Tops_01', .8); f.moletom(Pt.tecido(_festa_tela().img(), d, .03, 8), capuz=False, cordao=False, sombra=(.66, .62, .78)); f.calca(Pt.tinge(f.img('Bottoms'), '#dfe6f2', .5)); sapato(f, '#f4f4f8'); return f.pronto('br1')
def br2():
    f = _mulher('morena', '#5a3a1e', '#2a1a18', '#5a3a2e', blush=.24); batina(f, '#ffffff', barra=False, manga=1.10, abre=(.215, .200)); cinto(f, '#e9b93c', alto=.012); sapato(f, '#e9b93c')
    hd = f.no('head'); h = f.p('head'); C = f.partes['Cabelo'].pos; ms = []; r = R(2); mt = [f.mat(None, cor=lin(c), sombra=(.62, .5, .62), rim=.4, dupla=1) for c in ('#ffffff', '#ffd4e4')]; mi = f.mat(None, cor=lin('#f2c53d'), sombra=(.6, .45, .3)); d0 = np.array([.74, .42, .52]); d0 /= np.linalg.norm(d0); ce = np.array([0, h[1] + .170, 0]); V_ = C.astype(float) - ce; u_ = V_ / np.linalg.norm(V_, axis=1, keepdims=True); c0 = ce + d0 * (float(np.percentile((V_ @ d0)[(u_ @ d0) > .975], 96)) + .004)
    for k in range(5): b = 2 * np.pi * k / 5; ms.append(K.faz(K.esfera(c0 + [math.cos(b) * .030, math.sin(b) * .030, 0], .024, 12, (1, 1, .55)), mt[0], hd))
    ms.append(K.faz(K.esfera(c0 + [0, 0, .010], .016, 10), mi, hd)); f.poe('Flor', K.emenda(ms)); return f.pronto('br2')
