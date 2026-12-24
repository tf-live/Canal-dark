"""Elenco do Infinito_X em 3D. Todos originais, sem armas. Bases de corpo/cabelo CC0 (VRoid beta), roupas e aderecos nossos."""
import numpy as np, cv2, math, functools
import figura as F, costura as K, pintura as Pt, motor as m, vrm
from scipy.ndimage import gaussian_filter1d
from pintura import Tela2D
from rosto import ss as Rt_ss
R = np.random.RandomState
PELE = dict(clara=(1.03, .96, .93), morena=(.86, .72, .62), negra=(.60, .42, .33), idoso=(1.0, .92, .88), rosada=(1.04, .93, .90))
MAO = lambda c: (c[:, 1] > .735) & (np.abs(c[:, 0]) < .2) & ~((c[:, 1] < .79) & (np.abs(c[:, 0]) > .118)) | (np.abs(c[:, 0]) > .36)   # sem a pele de cima do ombro (furava a manga com o braco no alto); o couro cabeludo fica

def _logo(n=1024):
    """so o simbolo (infinito + X) do logo do canal, com alfa tirado do brilho"""
    im = cv2.imread(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'marca', 'logo.png'))[295:655, 165:1105]; im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB); im = cv2.resize(im, (n, int(n * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA); v = im.max(2).astype(np.float32); a = np.clip((v - 60) / 60, 0, 1); k = cv2.morphologyEx((a > .5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5))); q, l, st, _ = cv2.connectedComponentsWithStats(k); 
    fica = np.zeros_like(k); [fica.__setitem__(l == i, 1) for i in range(1, q) if st[i, 4] > 2500]; fica = cv2.dilate(fica, np.ones((5, 5))); h, w = k.shape; yy, xx = np.mgrid[0:h, 0:w]; fica[(yy < h * .06)] = 0; a = a * cv2.GaussianBlur(fica.astype(np.float32), (0, 0), 1.5); return np.dstack([im, (a * 255).astype(np.uint8)])
def cola(img, adesivo, cx, cy, larg):
    """cola uma imagem RGBA na textura (coordenadas 0..1)"""
    H, W = img.shape[:2]; w = int(larg * W); h = int(w * adesivo.shape[0] / adesivo.shape[1]); s = cv2.resize(adesivo, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32); x, y = int(cx * W - w / 2), int(cy * H - h / 2); a = s[..., 3:4] / 255; r = img[y:y + h, x:x + w, :3].astype(np.float32); img[y:y + h, x:x + w, :3] = (r * (1 - a) + s[..., :3] * a).astype(np.uint8); return img
def rosa(img, x, y, r, forca=.35, cor=(255, 120, 110)):
    """blush suave na textura do rosto"""
    H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; w = np.exp(-(((xx / W - x) / r) ** 2 + ((yy / H - y) / (r * .62)) ** 2) * 1.6)[..., None] * forca; img[..., :3] = (img[..., :3] * (1 - w) + np.array(cor) * w).astype(np.uint8); return img
def limpa_olheira(img):
    """tira o roxo/laranja pesado em volta do olho e deixa a pele lisa"""
    f = img[..., :3].astype(np.float32); base = np.array([250, 226, 204.]); h, w = img.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; k = np.exp(-(((np.abs(xx / w - .5) - .165) / .13) ** 2 + ((yy / h - .53) / .075) ** 2) * 1.2)[..., None] * .55; img = img.copy(); img[..., :3] = np.clip(f * (1 - k) + (f * .45 + base * .55) * k, 0, 255).astype(np.uint8); return img

# ------------------------------------------------------------------ apresentador
def apresentador():
    f = F.Figura('HairSample_Male', rosto=dict(olho_x=1.30, olho_y=1.56, olho_desce=.10, queixo=.86, boca=1.0, iris=1.20, sobr=2.7)); 
    def pele(im): im = limpa_olheira(im); rosa(im, .30, .635, .075, .22); rosa(im, .70, .635, .075, .22); return im
    f.rosto(iris='#1f8dff', sobr='#1d2348', cilio='#141526', pele=PELE['clara'], ruga=pele, brilho=1.25); f.corpo_pele(MAO); f.cabelo(None, '#232a55', '#2fa8ff', brilho=.45)
    d = F.dobra_de(f, 'Tops_01', .95); t = Tela2D(2048, cor='#2645b8'); AZ = '#35c4ff'
    # mangas: punho e faixa neon
    for x0 in (.0, .70):
        t.grad(x0, .08, .30, .36, '#2c4fca', '#2140a8'); t.ret(x0, .385, .30, .10, '#14205c'); t.ret(x0, .372, .30, .010, AZ); t.ret(x0, .352, .30, .005, '#7fd4ff')
    # capuz: fora escuro, forro azul
    t.ret(.23, .0, .54, .125, '#2fb4f5'); t.ret(.23, .125, .54, .185, '#2645b8'); t.ret(.32, .305, .36, .13, '#2fb4f5')
    # barra e bolso
    t.ret(.09, .905, .82, .10, '#14205c'); t.ret(.09, .895, .82, .008, AZ)
    t.poli([(.405, .765), (.595, .765), (.637, .868), (.363, .868)], '#203a9c', borda='#152767', w=.003); t.costura([(.407, .775), (.369, .864)], AZ, a=.7); t.costura([(.593, .775), (.631, .864)], AZ, a=.7); t.costura([(.41, .772), (.59, .772)], AZ, a=.7)
    for x in (.347, .655 - .012): t.ret(x - .004, .42, .018, .21, '#e9f4ff')
    im = Pt.tecido(t.img(), np.clip(d * 1.05, .3, 1.15), .045, 3); im = cola(im, _logo(), .5, .652, .205)
    e = np.zeros((1024, 1024, 4), np.uint8); lg = _logo(); az = lg.copy(); hs = cv2.cvtColor(lg[..., :3], cv2.COLOR_RGB2HSV); az[..., 3] = (az[..., 3] * (hs[..., 1] > 110)).astype(np.uint8); e = cola(np.dstack([np.zeros((1024, 1024, 3), np.uint8), np.full((1024, 1024), 255, np.uint8)]), az, .5, .652, .205)
    for x0 in (.0, .70): e[int(.372 * 1024):int(.382 * 1024), int(x0 * 1024):int((x0 + .3) * 1024), :3] = (20, 110, 200)
    e[int(.895 * 1024):int(.903 * 1024), 95:932, :3] = (20, 110, 200)
    f.moletom(im, cordao=.46, texemi=m.textura(e), emi=.75, rim=.7, sombra=(.50, .48, .66))
    c = Pt.tecido(Tela2D(1024, cor='#4a5674').img(), None, .06, 5); base = f.img('Bottoms').astype(np.float32); g = base[..., :3].mean(2, keepdims=True); g = g / np.percentile(g, 80); c[..., :3] = np.clip(c[..., :3] * np.clip(g, .35, 1.5), 0, 255); c[..., 3] = 255; f.calca(c)
    s = f.img('Shoes'); g = s[..., :3].astype(np.float32).mean(2); g = np.clip(g / np.percentile(g, 82), .25, 1.7)[..., None]; q = np.clip(np.array([232, 238, 246.]) * g ** .55, 0, 255); s2 = np.dstack([q.astype(np.uint8), s[..., 3]]); s2[int(.78 * 512):, :, :3] = (s2[int(.78 * 512):, :, :3] * np.array([.25, .62, 1.])).astype(np.uint8); f.sapato(s2, spec=.15)
    return f.pronto('apresentador')

# ------------------------------------------------------------------ pecas
def frente_z(f, x, y):
    """z e normal da pele do rosto num ponto visto de frente"""
    F_ = f.partes['Face']; v = np.unique(F_.tri[F_.mat == f.mat_pele]); p = F_.pos[v]; n = F_.nor[v]; k = p[:, 2] > .02; p, n = p[k], n[k]; d = (p[:, 0] - x) ** 2 + (p[:, 1] - y) ** 2; i = np.argsort(d)[:6]; w = 1 / (d[i] + 1e-6); w /= w.sum(); return float((p[i, 2] * w).sum()), (n[i] * w[:, None]).sum(0)
def corte_cabeca(f, y, h=.02):
    P = np.concatenate([f.partes['Face'].pos, f.partes['Pele'].pos] if 'Pele' in f.partes else [f.partes['Face'].pos]); k = np.abs(P[:, 1] - y) < h; q = P[k]; return float(np.abs(q[:, 0]).max()), float(q[:, 2].min()), float(q[:, 2].max())
def tex_cabelo(cor, ponta=None, contraste=1.):
    M2 = F._mod('HairSample_Male'); im = vrm.imagem_de(M2, [k for k in M2.materiais if '_Hair_' in k['nome']][0]['img']); t = Pt.tinge(im, cor, contraste); t[..., 3] = 255
    if ponta: g = np.clip((np.linspace(0, 1, t.shape[0]) - .35) / .55, 0, 1)[:, None, None]; t[..., :3] = (t[..., :3] * (1 - g) + Pt.tinge(im, ponta, contraste)[..., :3] * g).astype(np.uint8)
    return t
def tex_fios(cor, ponta=None, n=512, forca=.16, seed=3):
    """fios pintados: faixas finas, raiz mais escura e um brilho em faixa"""
    r = R(seed); a = r.rand(n).astype(np.float32); s = np.zeros(n, np.float32)
    for w, k in ((1, .5), (3, .9), (9, 1.2), (25, .8)): q = np.convolve(np.tile(r.rand(n), 3), np.ones(w) / w, 'same')[n:2 * n]; s += (q - q.mean()) / (q.std() + 1e-6) * k
    s = s / np.abs(s).max(); v = np.linspace(0, 1, n)[:, None]; on = cv2.GaussianBlur(r.rand(n, n).astype(np.float32), (0, 0), 14); on = (on - on.mean()) / on.std() * .10; k = 1 + s[None] * forca * (1 + on * 2) - .20 * np.exp(-(v / .16) ** 2) + .16 * np.exp(-((v - .34 + on * .3) / .10) ** 2) * (.6 + .8 * (s[None] > 0)); c0 = np.array(Pt.rgb(cor)) * 255; c1 = np.array(Pt.rgb(ponta or cor)) * 255; g = np.clip((v - .30) / .6, 0, 1)[..., None]; o = np.clip((c0 * (1 - g) + c1 * g) * k[..., None], 0, 255); return np.dstack([o.astype(np.uint8), np.full((n, n), 255, np.uint8)])
def mat_fios(f, cor, ponta=None, brilho=.10, sombra=(.66, .60, .72)): return f.mat(Pt.pincel(tex_fios(cor, ponta), 5, 2) if Pt.ANIME else tex_fios(cor, ponta), sombra=sombra, rim=.45, spec=brilho, specpow=18, dupla=1, cont=.0015, contcor=(.50, .44, .50), rampa=(-.40, .45))
def mat_cabelo(f, cor, ponta=None, brilho=.25, contraste=1.): return f.mat(tex_cabelo(cor, ponta, contraste), sombra=(.52, .46, .58), rim=.5, spec=brilho, specpow=22, dupla=1, cont=.0016, contcor=(.34, .28, .32), rampa=(-.25, .45))
def barba(f, cor='#f1efe9', ponta='#d9d6d2', comp=.30, larg=1., bigode=True, cheia=3, onda=.012, seed=4):
    r = R(seed); mt = mat_fios(f, cor, ponta); hd = f.no('head'); q = f.M.rosto['queixo'] + .012; arco = [(-.196, .165, -.005), (-.186, .105, .045), (-.150, .045, .100), (-.080, .006, .148), (0, -.006, .166), (.080, .006, .148), (.150, .045, .100), (.186, .105, .045), (.196, .165, -.005)]; A_ = K.curva(np.array(arco) + [0, q, 0], 101); fim = np.array([0, q - comp, .185]); nos = K.corda(f.M, [(0, q + .01, .12), (0, q - comp * .5, .185), fim], 'barba', hd, 3); lst, inf = [], []
    for c in range(cheia):
        nn = 15 - c * 2
        for i in range(nn):
            s = -1 + 2 * (i + .5 * (c % 2)) / (nn - 1) if nn > 1 else 0; s = max(-1, min(1, s + r.uniform(-.03, .03))); p0 = A_[int((s + 1) * 50)].copy(); k = 1 - abs(s); L = comp * (.20 + .80 * k ** .75) * r.uniform(.88, 1.06) * (1 - .10 * c) * larg; p0 += np.array([0, .012 + .016 * c, .010 - .012 * (cheia - 1 - c)]); fora = np.array([np.sign(s) * (1 - k) * .030, 0, .020 + .010 * c]); e = np.array([p0[0] * (.42 + .20 * r.rand()), p0[1] - L, p0[2] + .020 * k + .008 * c]); m1 = p0 * .7 + e * .3 + fora; m2 = p0 * .32 + e * .68 + fora * .9 + [r.uniform(-1, 1) * onda, 0, 0]
            lst.append(K.mecha([p0 + [0, .012, -.012], p0, m1, m2, e], .070 * (.75 + .5 * k) * r.uniform(.9, 1.15), .030, 10, normal=(s * .8, 0, 1), u0=r.uniform(0, .7), u1=0)); u = r.uniform(0, .72); lst[-1][2][:, 0] = u + lst[-1][2][:, 0] * .0 + np.tile(np.linspace(0, .22, 7), 10); inf.append(k)
    def pesos(p, t, i): return K.pesos_cadeia(p, np.clip((q + .0 - p[:, 1]) / comp, 0, 1) * min(1, inf[i] * 1.8), nos, hd, preso=.25)
    b = K.conjunto(lst, mt, pesos, centro=(0, q + .02, -.03), mistura=.60); S_ = f.M.sup; k_ = Rt_ss(.60, .84, S_.t(b.pos[:, 1])) * (1 - Rt_ss(.45, .98, np.abs(b.pos[:, 0]) / S_.W0)); lb = Rt_ss(.66, .78, S_.t(b.pos[:, 1])) * (1 - Rt_ss(.88, 1.10, S_.t(b.pos[:, 1]))) * (1 - Rt_ss(.16, .42, np.abs(b.pos[:, 0]) / S_.W0)); b.pos[:, 1] -= (.055 * S_.W0 * lb).astype(np.float32); b.morfos = dict(QUEIXO=np.stack([0 * k_, -.150 * S_.W0 * k_, -.015 * S_.W0 * k_], 1).astype(np.float32)); f.poe('Barba', b); f.grupos.append(([nos[0]], dict(k=.050, g=.010, a=.16, r=.045, col=2)))
    if bigode: f.poe('Bigode', bigode_(f, mt, hd, r, .13 * larg))
    return b
def bigode_(f, mt, hd, r, larg=.13, cai=.045, alto=.030, grosso=.030):
    q = f.M.rosto['queixo']; yb = q + .097; lst = []
    for sg in (-1, 1):
        for i in range(5):
            y0 = yb + .010 * (i % 3) - .006; z0, _ = frente_z(f, sg * .012, y0); x1 = larg * (.62 + .40 * r.rand()); z1, _ = frente_z(f, sg * x1 * .55, y0 - .006); z2, _ = frente_z(f, sg * min(x1, .15), y0 - cai * .5); lst.append(K.mecha([(sg * .002, y0, z0 + .004), (sg * .022, y0 + .004, z0 + .014), (sg * x1 * .55, y0 - .004 - .003 * i, z1 + .015), (sg * x1, y0 - cai * (.6 + .5 * r.rand()), z2 + .012)], alto * r.uniform(.8, 1.15), grosso * .6, 9, normal=(sg * .3, 0, 1)))
            lst[-1][2][:, 0] = r.uniform(0, .7) + np.tile(np.linspace(0, .2, 7), 9)
    return K.conjunto(lst, mt, lambda p, t, i: K.pesos_rigidos(len(p), hd), centro=(0, yb, .02), mistura=.45)
def cabelo_lados(f, cor, ponta=None, y0=1.03, y1=.80, comp=.17, n=26, seed=3, abre=1.0, cam=3, contraste=.55):
    """so a coroa de cabelo dos lados e atras (careca em cima)"""
    r = R(seed); mt = mat_fios(f, cor, ponta); hd = f.no('head'); lst = []; pf = lambda t: np.sin(np.clip(t * 1.05 + .10, 0, 1) * np.pi) ** .62 * (1 - .25 * t)
    for c in range(cam):
        for i in range(n - 2 * c):
            a = math.radians(np.interp(i + .5 * (c % 2), [0, n - 2 * c - 1], [-101, 101])); yy = y0 - .050 * c + r.uniform(-.016, .016) - .030 * max(0, abs(math.degrees(a)) - 70) / 30; rx, zm, zM = corte_cabeca(f, yy); cz = (zm + min(zM, .12)) / 2 - .01; rz = cz - zm; q = lambda ang, y_, fo: np.array([math.sin(ang) * (rx + fo), y_, cz - math.cos(ang) * (rz + fo)]); d = np.array([math.sin(a), 0, -math.cos(a)]); L = comp * r.uniform(.80, 1.15); va = -np.sign(a) * .16 * min(1, abs(a) / 1.0) * r.uniform(.6, 1.3)
            lst.append(K.mecha([q(a, yy + .010, -.006), q(a + va * .2, yy - L * .18, .008), q(a + va * .5, yy - L * .45, .017 * abre), q(a + va * .85, yy - L * .75, .018 * abre), q(a + va, yy - L, .008 * abre)], .078 * r.uniform(.85, 1.15), .026, 10, perfil=pf, normal=d)); lst[-1][2][:, 0] = r.uniform(0, .7) + np.tile(np.linspace(0, .22, 7), 10)
    f.poe('Cabelo', K.conjunto(lst, mt, lambda p, t, i: K.pesos_rigidos(len(p), hd), centro=(0, .93, -.02), mistura=.72))
def oculos(f, cor='#2a2a30', raio=.066, redondo=True):
    hd = f.no('head'); lado, ey, ez = f.M.rosto['olho']; ey = ey - .13 * f.M.rosto['H'] * .9; mt = f.mat(None, cor=(*m.lin(cor), 1), spec=1.2, specpow=60, rim=.8, cont=0); lente = f.mat(None, cor=(.80, .92, 1., .07), camada=7, projeta=0, cont=0, spec=2.5, specpow=90, recebe=0, dupla=1); ms = []; z = max(frente_z(f, s * lado, ey)[0] for s in (-1, 1)) + .030
    for sg in (-1, 1):
        a = np.linspace(0, 2 * np.pi, 25)[:-1]; C = np.stack([sg * lado * 1.02 + np.cos(a) * raio * 1.04, ey + np.sin(a) * raio, z - .022 * np.abs(np.cos(a) * raio + sg * 0) / raio * (np.cos(a) * sg > 0) * np.abs(np.cos(a))], 1); C2 = np.vstack([C, C[:2]]); ms.append(K.faz(K.tubo(C2, .0050, 8, 60), mt, hd)); p = np.vstack([[C.mean(0)], C]); t = np.array([[0, i + 1, (i + 1) % 24 + 1] for i in range(24)]); ms.append(K.faz((p.astype(np.float32), np.tile([0, 0, 1.], (25, 1)).astype(np.float32), np.zeros((25, 2), np.float32), t), lente, hd))
        ms.append(K.faz(K.tubo([(sg * (lado * 1.02 + raio), ey + .01, z - .02), (sg * (lado + raio + .03), ey + .016, z - .07), (sg * .222, ey + .012, .03)], .0045, 6, 16), mt, hd))
    ms.append(K.faz(K.tubo([(-(lado * 1.02 - raio), ey + .006, z), (0, ey + .018, z + .008), (lado * 1.02 - raio, ey + .006, z)], .0045, 6, 14), mt, hd)); f.poe('Oculos', K.emenda(ms))
def rugas(im, idade=1.):
    H, W = im.shape[:2]; ov = np.zeros((H, W), np.float32); P = lambda pts, w, a: cv2.polylines(ov, [np.int32([(x * W * 8, y * H * 8) for x, y in K.curva(pts, 24)])], False, a, w, cv2.LINE_AA, 3)
    for sg in (-1, 1):
        g = lambda x: .5 + sg * x
        P([(g(.045), .655), (g(.095), .70), (g(.115), .755)], 5, .55 * idade); P([(g(.085), .592), (g(.150), .612), (g(.215), .590)], 4, .50 * idade)
        for k in range(3): P([(g(.262), .515 + .020 * k), (g(.300), .505 + .032 * k)], 3, .45 * idade)
    for k in range(3): P([(.36, .335 + .035 * k), (.5, .325 + .035 * k), (.64, .335 + .035 * k)], 4, .38 * idade)
    ov = cv2.GaussianBlur(ov, (0, 0), 2.2)[..., None]; im = im.copy(); im[..., :3] = (im[..., :3] * (1 - ov * .55) + np.array([168, 104, 84.]) * ov * .55).astype(np.uint8); return im
def terno_tela(cor='#36456b', gravata='#c43a3a', camisa='#f7f5f0', risca=True, colete=None):
    t = Tela2D(2048, cor=cor); esc = '#1f2944'
    if risca:
        for i in range(120): t.ret(i / 120, 0, .0011, 1, '#8c9bc4', .30)
    # camisa e gravata no V
    t.poli([(.420, .455), (.580, .455), (.512, .775), (.488, .775)], camisa); t.poli([(.420, .455), (.470, .50), (.500, .535), (.500, .455)], camisa, borda='#c9c4bb', w=.003); t.poli([(.580, .455), (.530, .50), (.500, .535), (.500, .455)], camisa, borda='#c9c4bb', w=.003)
    t.poli([(.482, .520), (.518, .520), (.512, .556), (.488, .556)], gravata, borda='#7c1f23', w=.002); t.poli([(.489, .556), (.511, .556), (.526, .735), (.500, .775), (.474, .735)], gravata, borda='#7c1f23', w=.002)
    lg = lambda y: min(.026, .0095 + .015 * (y - .556) / .179)
    for k in range(5): y = .600 + k * .032; t.poli([(.5 - lg(y), y + .010), (.5 + lg(y), y - .010), (.5 + lg(y), y - .002), (.5 - lg(y), y + .018)], '#f1c65a', .75)
    # lapelas
    for sg in (-1, 1):
        g = lambda x: .5 + sg * x
        t.poli([(g(.082), .455), (g(.128), .555), (g(.092), .580), (g(.104), .600), (g(.010), .785), (g(.030), .64)], esc, borda='#141b30', w=.0035); t.costura([(g(.120), .556), (g(.088), .580), (g(.098), .602), (g(.016), .772)], '#aab6da', a=.35)
        t.poli([(g(.080), .845), (g(.140), .835), (g(.140), .862), (g(.080), .872)], esc, borda='#141b30', w=.0025)
    t.linha_ = None; t.cam([(.503, .78), (.505, .88), (.520, 1.0)], False); t.linha('#141b30', .0045); 
    for y in (.800, .858): t.circ(.487, y, .0085, '#20263a', borda='#0c0f1c', w=.002); t.circ(.485, y - .002, .003, '#7d8bb5')
    t.poli([(.575, .640), (.625, .632), (.622, .605), (.606, .622), (.596, .600), (.584, .622)], '#f7f5f0', borda='#c9c4bb', w=.002)
    for x0 in (.0, .70): t.ret(x0, .418, .30, .07, camisa); [t.circ(x0 + .15 + .02 * k, .395, .006, '#20263a') for k in range(3)]
    return t
def corpo_barriga(k=.20, y=.545, s=.095, lado=.12):
    def fz(p):
        c = np.abs(p[:, 0]) < .175; w = np.exp(-((p[:, 1] - y) / s) ** 2) * c; p[:, 2] = np.where(p[:, 2] > 0, p[:, 2] * (1 + k * 1.35 * w), p[:, 2] * (1 + k * .3 * w)); p[:, 0] = p[:, 0] * (1 + lado * w); return p
    return fz

# ------------------------------------------------------------------ chefe
def chefe():
    f = F.Figura('HairSample_Male', rosto=dict(olho_x=1.06, olho_y=1.10, olho_desce=.10, queixo=.90, maxilar=.02, bochecha=.10, boca=.95, iris=.92, sobr=2.6), forma='velho', nariz=(.165, .110, .385))
    f.rosto(iris='#6b4a2f', sobr='#54433a', cilio='#33241f', pele=PELE['rosada'], ruga=lambda im: rosa(rosa(rugas(limpa_olheira(im), .55), .29, .645, .08, .30), .71, .645, .08, .30)); f.corpo_pele(MAO)
    d = F.dobra_de(f, 'Tops_01', .9); f.moletom(Pt.tecido(terno_tela().img(), d, .035, 8), capuz=False, cordao=False, mexe=corpo_barriga(.26), sombra=(.50, .46, .62)); b = f.img('Bottoms'); f.calca(Pt.tinge(b, '#36456b', .8)); f.sapato(Pt.tinge(f.img('Shoes'), '#4a2f22', .7), spec=.8, specpow=40)
    # colarinho
    cam = f.mat(None, cor=(*m.lin('#f7f5f0'), 1), sombra=(.62, .58, .70), dupla=1); g = K.torno([(.070, .782), (.076, .770), (.090, .752)], 36, 1.0, .92, (0, 0, .004)); f.poe('Colarinho', K.faz(g, cam, jw=K.pesos_perto(g[0], f.partes['Roupa'])))
    cabelo_lados(f, '#8f867f', '#aaa199', y0=1.03, comp=.165, n=20); r = R(5); f.poe('Bigode', bigode_(f, mat_fios(f, '#8d837b', '#a89e95'), f.no('head'), r, .092, .030, .034, .036)); oculos(f, '#3a2c22', .062)
    return f.pronto('chefe')

# ------------------------------------------------------------------ foliao
def foliao():
    f = F.Figura('HairSample_Male', rosto=dict(olho_x=1.30, olho_y=1.56, olho_desce=.10, queixo=.86, boca=1.0, iris=1.20, sobr=2.7))
    def pele(im):
        im = limpa_olheira(im); rosa(im, .30, .635, .08, .30); rosa(im, .70, .635, .08, .30); t = Tela2D(1024, alfa=0); 
        x, y = .725, .625; pts = [(x + (.034 if k % 2 == 0 else .015) * math.sin(k * math.pi / 5), y - (.034 if k % 2 == 0 else .015) * math.cos(k * math.pi / 5)) for k in range(10)]; t.poli(pts, '#ffd23c', borda='#c98a10', w=.003); a = t.img().astype(np.float32); al = a[..., 3:4] / 255; im[..., :3] = (im[..., :3] * (1 - al) + a[..., :3] * al).astype(np.uint8); return im
    f.rosto(iris='#29b36b', sobr='#7a3a18', cilio='#3a1f14', pele=PELE['clara'], ruga=pele, brilho=1.2); f.corpo_pele(MAO)
    f.cabelo(None, '#ff7a2a', '#ffc05a', regra=lambda c: c[:, 1] < .305, contraste=.75, mexe=_aba)
    CO = ['#7b2fbf', '#18b5a4', '#ffc72e', '#e8307a']; t = Tela2D(2048, cor='#7b2fbf'); lx, ly = .0667, .098
    for i in range(-1, 17):
        for j in range(-1, 12):
            cx, cy = i * lx, j * ly; [t.poli([(cx + ox, cy - ly / 2 + oy), (cx + lx / 2 + ox, cy + oy), (cx + ox, cy + ly / 2 + oy), (cx - lx / 2 + ox, cy + oy)], CO[(i + 2 * j + q * 2) % 4]) for q, (ox, oy) in enumerate(((0, 0), (lx / 2, ly / 2)))]
    for i in range(-20, 42):
        for sg in (-1, 1): t.cam([(i * lx, 0), (i * lx + sg * lx * (1 / ly), 1)], False); t.linha('#ffe9a8', .0022, .85)
    t.ret(.09, .915, .82, .09, '#ffc72e'); [t.ret(x0, .395, .30, .09, '#ffc72e') for x0 in (0, .70)]
    im = Pt.tecido(t.img(), F.dobra_de(f, 'Tops_01', .85), .03, 9); f.moletom(im, capuz=False, cordao=False, sombra=(.55, .45, .62)); q = f.partes['Roupa']; vrm.amacia(q, 7, K.suav((np.abs(q.pos[:, 0]) - .15) / .05) * K.suav((.40 - np.abs(q.pos[:, 0])) / .03))
    b = f.img('Bottoms'); c = Pt.tinge(b, '#e8307a', .55); c2 = Pt.tinge(b, '#18b5a4', .55); w = b.shape[1]; c[:, w // 2:] = c2[:, w // 2:]; 
    for k in range(0, 1024, 128): c[k:k + 64, :, :3] = (c[k:k + 64, :, :3] * .82 + np.array([255, 235, 170]) * .18).astype(np.uint8)
    f.calca(c); f.sapato(Pt.tinge(f.img('Shoes'), '#7b2fbf', .6), spec=.6)
    # gola de babados
    n = 168; a = np.linspace(0, 2 * np.pi, n, endpoint=False); ms = []; q_ = np.linspace(0, 1, 8)
    for cam_, (r0, r1, y0, cor, fo) in enumerate(((.050, .158, .722, '#ffc72e', .007), (.048, .132, .732, '#ffffff', .014))):
        P = np.stack([np.stack([np.sin(a) * rr, y0 + np.zeros(n) - .020 * q ** 2 - .036 * q * np.cos(a), np.cos(a) * rr * .92 + .012], 1) for q, rr in zip(q_, r0 + (r1 - r0) * q_)]); P = K.por_fora(P, f.partes['Roupa'], fo + .004 * q_, 6)
        for _ in range(3): P = K.por_fora(gaussian_filter1d(gaussian_filter1d(P, 3.5, axis=1, mode='wrap'), .8, axis=0, mode='nearest'), f.partes['Roupa'], fo * .8 + .003 * q_, 2)
        P = gaussian_filter1d(P, 1.6, axis=1, mode='wrap')
        P[..., 1] += (.5 + .5 * np.sin(a * 14 + 1.6 * cam_))[None] * .017 * q_[:, None] ** 1.3   # as ondas do babado so sobem, nunca entram na blusa
        g = K.grade(P, True); mt = f.mat(None, cor=(*m.lin(cor), 1), sombra=(.62, .50, .60), dupla=1); ms.append(K.faz(g, mt, jw=K.pesos_perto(g[0], f.partes['Roupa'])))
    f.poe('Gola', K.emenda(ms)); ouro = f.mat(None, cor=(*m.lin('#ffcb3d'), 1), sombra=(.55, .36, .22), spec=2.2, specpow=36, rim=.9)
    f.poe('Botoes', K.emenda([K.faz(K.esfera((0, y, _z(f, y) + .010), .017), ouro, jw=K.pesos_perto(np.array([[0, y, _z(f, y)]]) + np.zeros((160, 3)), f.partes['Roupa'])) if False else _bola(f, (0, y, _z(f, y) + .010), .017, ouro) for y in (.66, .59, .52)])); chapeu_bobo(f, ouro)
    return f.pronto('foliao')
def _aba(p):
    """na altura do chapeu o cabelo nao passa da aba"""
    q = p.copy(); k = K.suav((p[:, 1] - .215) / .05); r = np.hypot(p[:, 0] / .262, (p[:, 2] + .010) / .272); f = np.where(r > 1, 1 / r, 1); f = 1 + (f - 1) * k; q[:, 0] *= f; q[:, 2] = (p[:, 2] + .010) * f - .010; return q
def _achata(p, y, sobra):
    """encolhe o topo do cabelo para caber no chapeu"""
    q = p.copy(); k = np.clip((p[:, 1] - y) / .10, 0, 1); r = np.hypot(p[:, 0], p[:, 2]); q[:, 0] *= 1 - .16 * k; q[:, 2] *= 1 - .16 * k; q[:, 1] = np.where(p[:, 1] > y, y + (p[:, 1] - y) * .62, p[:, 1]); return q
def _z(f, y):
    p = f.partes['Roupa'].pos; k = (np.abs(p[:, 0]) < .03) & (np.abs(p[:, 1] - y) < .03) & (p[:, 2] > 0); return float(p[k, 2].max())
def _bola(f, c, r, mat): g = K.esfera(c, r, 14); return K.faz(g, mat, jw=K.pesos_perto(np.repeat([c], len(g[0]), 0), f.partes['Roupa']))
def chapeu_bobo(f, ouro):
    hd = f.no('head'); y0 = 1.070; cz = -.004; rx, rz = .276, .290; CO = ['#7b2fbf', '#ffc72e', '#18b5a4', '#e8307a']; t = Tela2D(1024, cor='#7b2fbf'); 
    for i in range(6): t.ret(i / 6, 0, 1 / 6 + .002, 1, CO[i % 4 if i < 4 else i - 4]); t.ret(i / 6 - .002, 0, .004, 1, '#ffe9a8')
    im = Pt.tecido(t.img(), None, .05, 3); mt = f.mat(im, sombra=(.55, .45, .62), rim=.6, dupla=1); per = [(.10, 1.235), (.60, 1.215), (.90, 1.165), (1.0, 1.11), (1.0, y0)]; pf = K.curva([(.001, 1.246, 0)] + [(r, y, 0) for r, y in per], 26)[:, :2]; pf[:, 0] = np.maximum(pf[:, 0], .001); g = K.torno([tuple(q) for q in pf], 60, rx, rz, (0, 0, cz)); ms = [K.faz(g, mt, hd)]
    faixa = f.mat(None, cor=(*m.lin('#ffc72e'), 1), sombra=(.6, .42, .30), dupla=1); a = np.linspace(0, 2 * np.pi, 60, endpoint=False); P = np.stack([np.stack([np.sin(a) * rx * k, np.full(60, y), np.cos(a) * rz * k + cz], 1) for k, y in ((1.0, y0 + .030), (1.05, y0 + .022), (1.06, y0), (1.05, y0 - .022), (1.0, y0 - .028))]); ms.append(K.faz(K.grade(P, True), faixa, hd))
    # tres pontas com guizo
    for i, (dx, dz, cor) in enumerate(((-1, .10, '#e8307a'), (1, .10, '#18b5a4'), (0, -1, '#ffc72e'))):
        b = np.array([dx * .13, 1.175, dz * .13 + cz]); pts = [b, b + np.array([dx * .11, .125, dz * .11]), b + np.array([dx * .235, .120, dz * .235]), b + np.array([dx * .315, .000, dz * .315])]; nos = K.corda(f.M, pts, f'ponta{i}', hd, 4); C = K.curva(pts, 22); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.array([0, 0, 1.]) if dx else np.array([1., 0, 0]); B = np.cross(T, up); aa = np.linspace(0, 2 * np.pi, 20, endpoint=False); rr = K.lerp(.118, .020, np.linspace(0, 1, 22) ** .80)
        P = C[:, None] + (up[None, None] * np.cos(aa)[None, :, None] + B[:, None] * np.sin(aa)[None, :, None]) * rr[:, None, None]; g = K.grade(P, True, inv=bool(dx) or True); tt = np.repeat(np.linspace(0, 1, 22), 21); mc = f.mat(None, cor=(*m.lin(cor), 1), sombra=(.55, .45, .62), rim=.6, dupla=1); ms.append(K.faz(g, mc, jw=K.pesos_cadeia(g[0], tt, nos, hd, preso=.12))); e = K.esfera(C[-1] + T[-1] * .018, .034, 16); ms.append(K.faz(e, ouro, jw=K.pesos_cadeia(e[0], np.ones(len(e[0])), nos, hd))); f.grupos.append(([nos[0]], dict(k=.060, g=.012, a=.10, r=.02, col=0)))
    f.poe('Chapeu', K.emenda(ms))

# ------------------------------------------------------------------ batina / bispo
def pano_liso(cor, n=1024, barra=None, seed=2, pregas=26, forca=.16, claro='#ffffff'):
    """tecido de saia: u em volta, v de cima para baixo, com pregas pintadas"""
    r = R(seed); u = np.linspace(0, 1, n, endpoint=False); s = np.zeros(n)
    for k in range(6): q = r.randint(int(pregas * .6), int(pregas * 1.7)); s += np.sin(2 * np.pi * (q * u + r.rand())) / (k + 1.6)
    s = s / np.abs(s).max(); v = np.linspace(0, 1, n)[:, None]; k = 1 + s[None] * forca * (.35 + .65 * v) - .10 * (1 - v) ** 3; c = np.array(Pt.rgb(cor)) * 255; o = np.clip(c[None, None] * k[..., None], 0, 255); t = Tela2D(n, alfa=0); barra and barra(t); a = t.img().astype(np.float32); al = a[..., 3:4] / 255; o = o * (1 - al) + a[..., :3] * al * (1 + s[None, :, None] * forca * .4); o = np.clip(o * Pt.trama(n, n, .035, seed), 0, 255); return np.dstack([o.astype(np.uint8), np.full((n, n), 255, np.uint8)])
def barra_ouro(y=.90, h=.055, cor='#e9b93c', esc='#a8741a', enf='#fff0b8', n=36):
    def fz(t):
        t.ret(0, y, 1, h, cor); t.ret(0, y, 1, h * .12, esc); t.ret(0, y + h * .88, 1, h * .12, esc)
        for i in range(n): x = (i + .5) / n; t.poli([(x - .008, y + h / 2), (x, y + h * .24), (x + .008, y + h / 2), (x, y + h * .76)], enf); t.circ(x + .5 / n, y + h / 2, h * .10, esc)
    return fz
def barra_dentro(f, y=.516, rx=.147, rz=.125, fecha=.034):
    """a barra da blusa entra para dentro da saia (nao escapa quando o corpo gira) e o bolso do moletom some"""
    q = f.partes['Roupa']; vrm.amacia(q, 8, K.suav((.625 - q.pos[:, 1]) / .04) * K.suav((q.pos[:, 2] - .03) / .03) * K.suav((.155 - np.abs(q.pos[:, 0])) / .02)); p = q.pos.astype(float); k = np.clip((y - p[:, 1]) / .040, 0, 1); ra = np.hypot(p[:, 0] / (rx - fecha * k), (p[:, 2] - .004) / (rz - fecha * k)); g = np.where((k > 0) & (ra > 1), 1 / np.maximum(ra, 1e-6), 1); p[:, 0] *= g; p[:, 2] = (p[:, 2] - .004) * g + .004; q.pos = p.astype(np.float32)
def batina(f, cor='#f4efe2', barra=True, manga=1.55, sobe=.50, abre=(.215, .19), pinta=None, dob=.75, cadeias=10):
    """bata longa com mangas largas: aproveita o moletom em cima e uma saia com fisica embaixo"""
    ay = float(f.p('leftLowerArm')[1]) - .004; az = .014
    def mexe(p):
        ax = np.abs(p[:, 0]); k = 1 + (manga - 1) * K.suav((ax - .20) / .20); br = ax > .165; p[br, 1] = ay + (p[br, 1] - ay) * k[br]; p[br, 2] = az + (p[br, 2] - az) * k[br]; p[br, 0] = np.sign(p[br, 0]) * (np.minimum(ax[br], .385) + np.maximum(ax[br] - .385, 0) * .3); ct = (ax < .17) & (p[:, 1] < .60); kk = K.suav((.60 - p[:, 1]) / .10); lim = np.hypot(p[:, 0] / .146, (p[:, 2] - .004) / .124); g = np.where(ct & (lim > 1), 1 + (1 / np.maximum(lim, 1e-6) - 1) * kk, 1); p[:, 0] *= g; p[:, 2] = (p[:, 2] - .004) * g + .004; return p
    t = Tela2D(2048, cor=cor); 
    if barra:
        for x0 in (.0, .70): barra_ouro(.385, .05)(_janela(t, x0, .30))
    pinta and pinta(t); im = Pt.tecido(t.img(), F.dobra_de(f, 'Tops_01', dob), .03, 6); f.moletom(im, capuz=False, cordao=False, regra=lambda c: c[:, 1] > .462, mexe=mexe, sombra=(.60, .52, .62)); barra_dentro(f)
    ms, ra = K.saia(f.M, (sobe + .012, .150, .128), (.030, *abre), f.mat(pano_liso(cor, barra=barra_ouro(.905, .06) if barra else None), sombra=(.60, .52, .62), rim=.45, dupla=1), f.no('hips'), cadeias=cadeias, seg=3, pregas=13, amp=.035, cz=.004, solta=.10); f.poe('Saia', ms); f.grupos.append((ra, dict(k=.050, g=.012, a=.20, r=.012, col=4 | 8)))
class _janela:
    """desenha numa faixa horizontal da textura como se fosse 0..1"""
    def __init__(s, t, x0, w): s.t, s.x0, s.w = t, x0, w
    def ret(s, x, y, w, h, *a, **k): s.t.ret(s.x0 + x * s.w, y, w * s.w, h, *a, **k)
    def poli(s, p, *a, **k): s.t.poli([(s.x0 + x * s.w, y) for x, y in p], *a, **k)
    def circ(s, x, y, r, *a, **k): s.t.circ(s.x0 + x * s.w, y, r, *a, **k)
def sobre_roupa(f): return K.emenda([f.partes[k] for k in ('Roupa', 'Saia') if k in f.partes])
def fita_corpo(f, caminho, larg, mat, sobra=.008, n=40, nu=5, ponta=False):
    """faixa de tecido que acompanha a frente do corpo. caminho = [(x, y)], z sai da roupa"""
    base = sobre_roupa(f); C = K.curva([(x, y, 0) for x, y in caminho], n); from_ = base.pos; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); B = np.stack([-T[:, 1], T[:, 0], T[:, 2]], 1); P = C[:, None] + B[:, None] * np.linspace(-.5, .5, nu)[None, :, None] * larg; fr = from_[from_[:, 2] > .0]; tr = K.cKDTree(fr[:, :2]); q = P.reshape(-1, 3); d, i = tr.query(q[:, :2], k=10); z = fr[i, 2]; w = np.exp(-(d / .022) ** 2) + 1e-6; zz = (z * w).sum(1) / w.sum(1); zz = np.maximum(zz, np.where(d < .03, z, -1).max(1) - .006); P[..., 2] = zz.reshape(n, nu) + sobra; P[..., 2] = F.cv2.GaussianBlur(P[..., 2].astype(np.float32), (1, 5), 1.2); g = K.grade(P, inv=False); 
    if (g[1][:, 2].mean()) < 0: g = K.grade(P, inv=True)
    return K.faz(g, mat, jw=K.pesos_perto(g[0], base, 6))
def mitra(f, cor='#fbf8f0', y0=1.055, alt=.36, lateral=.10, ouro=True, cruz='#e2ae2c'):
    hd = f.no('head'); rx, zm, zM = corte_cabeca(f, y0 + .01); cz = (zm + zM) / 2; rz = (zM - zm) / 2 + .016; rx += .016; n = 64; a = np.linspace(0, 2 * np.pi, n, endpoint=False) - np.pi; h = lateral + (alt - lateral) * np.maximum(0, 1 - np.abs(np.sin(a)) ** 1.05) ** .95; v = np.linspace(0, 1, 20); P = np.zeros((20, n, 3))
    for i, q in enumerate(v): inc = 1 + .10 * math.sin(q * math.pi * .7); P[i, :, 0] = np.sin(a) * rx * inc; P[i, :, 1] = y0 + h * q; P[i, :, 2] = cz + np.cos(a) * rz * (1 - .50 * q ** 1.4 * np.abs(np.cos(a))) * (1 + .03 * math.sin(q * math.pi))
    t = Tela2D(2048, cor=cor); t.ret(0, .80, 1, .20, '#e4b136'); t.ret(0, .795, 1, .014, '#a8741a'); t.ret(0, .985, 1, .015, '#a8741a')
    for i in range(24): x = (i + .5) / 24; t.c.save(); t.c.translate(x, .892); t.c.scale(.27, 1); t.circ(0, 0, .045, ['#c9283a', '#2a62c9', '#1f9a5b'][i % 3], borda='#fff0b8', w=.012); t.c.restore()
    for x in (.5, .0, 1.0): t.ret(x - .024, 0, .048, .80, '#e4b136'); t.ret(x - .026, 0, .004, .80, '#a8741a'); t.ret(x + .022, 0, .004, .80, '#a8741a')
    for x in (.405, .595, .095, .905): t.c.save(); t.c.translate(x, .50); t.c.scale(.27, 1); t.cruz(0, 0, .30, cruz, '#8f5f10'); t.c.restore()
    im = Pt.tecido(t.img(), None, .035, 4)[::-1]; mt = f.mat(im, sombra=(.60, .52, .62), rim=.5, spec=.35, specpow=22, dupla=1); g = K.grade(P, True, inv=True); f.poe('Mitra', K.faz(g, mt, hd))
def bispo(roupa='#f4efe2', capa='#8c1f3a', estola='#8c1f3a', barba_='#f3f1ec', pele='idoso', seed=4, mitra_=True, comp=.29):
    f = F.Figura('HairSample_Male', rosto=dict(olho_x=1.08, olho_y=1.16, olho_desce=.10, queixo=.92, maxilar=.04, bochecha=.07, boca=.95, iris=.95, sobr=3.0), forma='velho')
    f.rosto(boca=dict(folga=(.022, .070)), iris='#5b7fae', sobr='#e9e6df', cilio='#4a3c38', pele=PELE[pele], ruga=lambda im: rosa(rosa(rugas(limpa_olheira(im), 1.), .29, .645, .08, .22), .71, .645, .08, .22)); f.corpo_pele(MAO); batina(f, roupa); f.sapato(Pt.tinge(f.img('Shoes'), '#6e2230', .7), spec=.5)
    ouro = f.mat(None, cor=(*m.lin('#f0bd3e'), 1), sombra=(.52, .34, .20), spec=1.8, specpow=34, rim=.8)
    # estola com cruzes, por cima da bata
    t = Tela2D(256, 1024, cor=estola); t.ret(0, 0, .10, 1, '#efc04a'); t.ret(.90, 0, .10, 1, '#efc04a')
    for y in (.30, .62, .90): t.c.save(); t.c.translate(.5, y); t.c.scale(1, .25); t.cruz(0, 0, .62, '#f6cf63', '#9a6a14'); t.c.restore()
    for k in range(16): t.ret(k / 16 + .01, .965, .03, .035, '#efc04a')
    me = f.mat(Pt.tecido(t.img(), None, .04, 5), sombra=(.55, .42, .55), rim=.5, dupla=1); f.poe('Estola', K.emenda([fita_corpo(f, [(s * .050, .765), (s * .066, .70), (s * .064, .58), (s * .068, .44), (s * .080, .20)], .050, me) for s in (-1, 1)]))
    # capa atras, com barra dourada e fecho
    t = Tela2D(1024, cor=capa); [t.ret(*q, '#efc04a') for q in ((0, 0, .045, 1), (.955, 0, .045, 1), (0, .94, 1, .06))]; [t.ret(*q, '#a8741a') for q in ((.045, 0, .007, .94), (.948, 0, .007, .94), (.045, .933, .91, .007))]
    for i in range(5):
        for j in range(7): t.cruz(.15 + .175 * i + .0875 * (j % 2), .10 + .13 * j, .045, '#c4566c' if capa != '#2f3f8f' else '#5f72c9')
    mc = f.mat(Pt.tecido(t.img(), None, .045, 7), sombra=(.52, .42, .56), rim=.55, dupla=1); ln = [(-.150, .742, .066), (-.158, .762, .010), (-.108, .778, -.075), (0, .785, -.105), (.108, .778, -.075), (.158, .762, .010), (.150, .742, .066)]; cp, ra = K.capa(f.M, ln, .66, mc, f.no('upperChest'), cadeias=7, seg=5, abre=1.55, afasta=.10, ondas=5, amp=.016); f.poe('Capa', cp); f.grupos.append((ra, dict(k=.022, g=.020, a=.13, r=.035, cresce=.030, col=2 | 4 | 8 | 16)))
    ms = [K.faz(K.tubo([(-.148, .742, .070), (-.07, .712, .118), (0, .700, .135), (.07, .712, .118), (.148, .742, .070)], .0085, 8, 30), ouro, jw=None, no=f.no('upperChest')), K.faz(K.esfera((0, .698, .140), .021, 14, (1, 1, .6)), ouro, f.no('upperChest'))]; rub = f.mat(None, cor=(*m.lin('#d6243c'), 1), sombra=(.5, .3, .4), spec=2.2, specpow=60); ms.append(K.faz(K.esfera((0, .698, .152), .012, 12, (1, 1, .6)), rub, f.no('upperChest'))); f.poe('Fecho', K.emenda(ms))
    # cinto
    g = K.torno([(.150, .530), (.163, .522), (.165, .494), (.154, .484)], 48, 1.0, .86, (0, 0, .004)); f.poe('Cinto', K.faz(g, ouro, jw=K.pesos_perto(g[0], f.partes['Roupa'])))
    cabelo_lados(f, barba_, '#e2ddd6', y0=1.045, comp=.22, n=26, seed=seed, contraste=.42); barba(f, barba_, '#dcd7d0', comp, seed=seed); mitra_ and mitra(f)
    return f.pronto('bispo')

# ------------------------------------------------------------------ a mulher da panqueca (Inglaterra, 1445)
def saia_longa(f, cor='#8f4a38', avental='#fbf4e4', barra='#e9c46a'):
    """vestido ate o tornozelo, com avental pintado na frente e barra bordada"""
    def pinta(t):
        t.ret(0, .885, 1, .050, barra); t.ret(0, .880, 1, .006, '#6d3226'); t.ret(0, .930, 1, .006, '#6d3226')
        for i in range(40): x = (i + .5) / 40; t.poli([(x - .007, .910), (x, .895), (x + .007, .910), (x, .925)], '#a8432f')
        # avental: mais estreito em cima, canto redondo embaixo, renda na volta
        L = [(.405, -.02), (.372, .30), (.352, .62), (.362, .70), (.392, .735), (.5, .748), (.608, .735), (.638, .70), (.648, .62), (.628, .30), (.595, -.02)]; P = K.curva([(x, y, 0) for x, y in L], 60)[:, :2]
        for x, y in P[3:-3]: t.circ(x, y, .0125, avental, borda='#d9c7a6', w=.0025)
        t.poli([tuple(p) for p in P], avental, borda='#d9c7a6', w=.003); Q = (P - [.5, .30]) * [.86, .90] + [.5, .30]; t.costura([tuple(p) for p in Q[4:-4]], '#c98a5a', a=.8)
        t.poli([(.545, .36), (.605, .36), (.600, .52), (.550, .52)], '#f4e8cf', borda='#c9b48c', w=.003); t.costura([(.548, .385), (.602, .385)], '#c98a5a', a=.8)
        for x, y, r, c in ((.565, .455, .010, '#d9482f'), (.585, .455, .010, '#e9a23a'), (.575, .478, .010, '#4c8f5a')): t.circ(x, y, r, c)
    ms, ra = K.saia(f.M, (.446, .096, .102), (.050, .205, .195), f.mat(pano_liso(cor, barra=pinta, pregas=22, forca=.13, seed=7), sombra=(.60, .48, .58), rim=.5, dupla=1), f.no('hips'), cadeias=12, seg=3, pregas=14, amp=.030, cz=.016, solta=.12, meio=.62); f.poe('Saia', ms); f.grupos.append((ra, dict(k=.060, g=.012, a=.24, r=.012, col=4 | 8)))
    g = K.torno([(.93, .474), (1.03, .470), (1.07, .456), (1.07, .438), (1.03, .424), (.96, .420)], 48, .096, .102, (0, 0, .016)); w = np.clip((g[0][:, 1] - .430) / .06, 0, .5); hp, sp = f.no('hips'), f.no('spine'); f.poe('Faixa', K.faz(g, f.mat(None, cor=(*m.lin('#fbf4e4'), 1), sombra=(.66, .58, .64), rim=.5, dupla=1), jw=(np.tile([hp, sp, 0, 0], (len(w), 1)), np.stack([1 - w, w, 0 * w, 0 * w], 1))))

def panqueca():
    f = F.Figura('Vivi', rosto=dict(olho_x=1.24, olho_y=1.34, iris=1.06, boca=1.0, boca_sobe=.04), forma='moca')
    f.rosto(iris='#3f8f5a', sobr='#8a4526', cilio='#5a2a1c', pele=(1.03, .95, .92), brilho=1.15); f.corpo_pele(lambda c: (c[:, 1] > .50) | (np.abs(c[:, 0]) > .20))
    im = f.img('Tops_01'); im = Pt.troca_matiz(im, 95, 14, 60, 1.05, .80, 25); im = Pt.troca_matiz(im, 135, 350, 34, 1.0, .85, 40); f.poe('Roupa', f.original('Tops_01_CLOTH'), f.mat(im, sombra=(.58, .46, .58), rim=.45, dupla=1, corte=.4)); f.poe('Sapato', f.original('Shoes_01_CLOTH'), f.mat(f.img('Shoes'), sombra=(.5, .42, .5), rim=.4, spec=.3, dupla=1, corte=.4))
    q = f.partes['Roupa']; c = q.pos[q.tri].mean(1); f.partes['Roupa'] = q = q._corta(~((c[:, 1] < .440) & (np.abs(c[:, 0]) < .30))); saia_longa(f)
    f.cabelo(None, '#a8481f', '#e08a45', contraste=.8, brilho=.4, regra=lambda c: c[:, 1] < .385)
    for g in f.M.molas['boneGroups']:
        if g['comment'] == 'Sleeve': f.grupos.append((g['bones'], dict(k=.07, g=.02, a=.22, r=.004, col=0)))
    # lenco na cabeca
    hd = f.no('head'); h = f.p('head'); C = f.partes['Cabelo'].pos; topo = float(C[:, 1].max()); a = np.linspace(0, 2 * np.pi, 56, endpoint=False) - np.pi; lin_ = 15; P = np.zeros((lin_, 56, 3)); cy = h[1] + .245; cz = -.030; rx, ry, rz = .222, .205, .232
    for i, q in enumerate(np.linspace(0, 1, lin_)):
        fr = np.cos(a); fim = np.interp(fr, [-1, 0, .55, 1], [2.05, 1.62, 1.10, .98]); th = q * fim; P[i] = np.stack([np.sin(th) * np.sin(a) * rx, cy + np.cos(th) * ry, np.sin(th) * np.cos(a) * rz + cz], 1); P[i, :, 1] += .006 * np.sin(a * 9 + q * 3) * q
    t = Tela2D(1024, cor='#fbf6ea'); [t.circ((i + .5 * (j % 2)) / 24, j / 14, .008, '#d9482f') for i in range(25) for j in range(14)]; t.ret(0, .945, 1, .03, '#d9482f'); t.costura([(0, .925), (1, .925)], '#b9a98c'); mt = f.mat(Pt.tecido(t.img(), None, .05, 4), sombra=(.64, .56, .66), rim=.5, dupla=1); g = K.grade(P, True); ms = [K.faz(g, mt, hd)]
    # no do lenco atras
    b = np.array([0, cy + math.cos(2.05) * ry + .012, cz - math.sin(2.05) * rz - .012]); ms.append(K.faz(K.esfera(b, .024, 12, (1.2, .9, .8)), mt, hd))
    for sg in (-1, 1):
        pts = [b, b + [sg * .035, -.030, -.012], b + [sg * .060, -.085, -.010], b + [sg * .070, -.130, .0]]; nos = K.corda(f.M, pts, f'lenco{sg}', hd, 2); q = K.mecha(pts, .055, .012, 9, perfil=lambda t: .35 + .65 * np.minimum(1, t * 1.4), normal=(0, 0, -1)); ms.append(K.faz(q[:4], mt, jw=K.pesos_cadeia(q[0], q[2][:, 1], nos, hd, preso=.15))); f.grupos.append(([nos[0]], dict(k=.035, g=.015, a=.12, r=.01, col=2)))
    f.poe('Lenco', K.emenda(ms)); return f.pronto('panqueca')
