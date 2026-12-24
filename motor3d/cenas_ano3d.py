"""Lugares do video 'O ano que teve 445 dias': estudio do canal, Roma, curia, Alexandria, campo, Vaticano, quarto, neve, praia do Reveillon e espaco."""
import numpy as np, math, cv2, os
import motor as m, costura as K, pintura as Pt
from pintura import Tela2D
from cenario import *
from cenario import C as cor_
from cenas3d import coluna, bandeirinhas, janela_tex, porta_tex, vila, igreja_torre
R = np.random.RandomState
VEG = dict(corte=.42, dupla=1, sombra=(.62, .60, .66), recebe=.8)
def estrelas(s, n=260, raio=43, seed=2, az=(-80, 80), el=(3, 46), tam=(.045, .15), cores=('#fff6d8', '#ffffff', '#cfe4ff')):
    """estrelinhas de quatro pontas e pontinhos, sempre redondas na tela"""
    r = R(seed); ms = [s.cor(c, semluz=1, emi=.25, projeta=0, dupla=1) for c in cores]; L = [[] for _ in cores]
    for k in range(n):
        a, e = math.radians(r.uniform(*az)), math.radians(el[0] + (el[1] - el[0]) * r.uniform(0, 1) ** .8); d = np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)]); q = tam[0] + (tam[1] - tam[0]) * r.uniform(0, 1) ** 3; u = np.cross(d, [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(u, d); br = r.rand() < .16; w = np.linspace(0, 2 * np.pi, 8, endpoint=False); f = np.where(np.arange(8) % 2 == 0, 1.9, .42) if br else np.ones(8); P = d * raio + (np.cos(w) * f)[:, None] * u * q + (np.sin(w) * f)[:, None] * v * q; L[r.randint(len(cores))].append(P)
    for mt, l in zip(ms, L):
        if l: P = np.concatenate(l); t = np.concatenate([[[8 * k, 8 * k + i, 8 * k + i + 1] for i in range(1, 7)] for k in range(len(l))]); s.poe((P, np.tile([0, 0, 1.], (len(P), 1)), np.zeros((len(P), 2)), t), mt)
def lua_(s, az=12., el=18., tam=1.15, raio=42):
    a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)]); c = d * raio; u = np.cross(d, [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(u, d); w = np.linspace(0, 2 * np.pi, 40, endpoint=False); disco = lambda o, q, h: (np.vstack([[o], o + np.cos(w)[:, None] * u * q + np.sin(w)[:, None] * v * q]) - d * h, np.tile([0, 0, 1.], (41, 1)), np.zeros((41, 2)), np.array([[0, i + 1, (i + 1) % 40 + 1] for i in range(40)])); s.poe(disco(c, tam, 0), s.cor('#fff8dc', semluz=1, emi=.35, projeta=0, dupla=1)); k = s.cor('#e9dfbc', semluz=1, emi=.1, projeta=0, dupla=1); [s.poe(disco(c + u * x * tam + v * y * tam, q * tam, .05), k) for x, y, q in ((-.35, .25, .22), (.28, -.30, .16), (.36, .34, .12))]
    g = np.zeros((128, 128, 4), np.uint8); yy, xx = np.mgrid[0:128, 0:128]; z = np.hypot(xx - 63.5, yy - 63.5) / 63.5; g[..., :3] = (190, 205, 255); g[..., 3] = (np.clip(1 - z, 0, 1) ** 2 * 120).astype(np.uint8); q = tam * 3.2; P = np.stack([c - u * q + v * q, c + u * q + v * q, c - u * q - v * q, c + u * q - v * q]) + d * .2; s.poe((P, np.tile([0, 0, 1.], (4, 1)), np.array([[0, 0], [1, 0], [0, 1], [1, 1.]]), np.array([[0, 2, 1], [1, 2, 3]])), s.mat(g, semluz=1, camada=1, projeta=0, dupla=1))
def ceu_noite(s, cima='#0b1440', baixo='#3a4fa0', n_est=260, seed=2, lua=(12., 17., 1.15), raio=46, horiz='#6a6fc0'):
    n = 512; v = np.linspace(0, 1, n)[:, None, None]; c = cor_(cima) * (1 - v) + cor_(baixo) * v; k = np.clip((v - .62) / .38, 0, 1) ** 1.4; c = np.repeat(c * (1 - .55 * k) + cor_(horiz) * .55 * k, n, 1); im_ = rgba(c); CRU.append(im_); mt = s.mat(im_, semluz=1, projeta=0); a = np.linspace(-np.pi, np.pi, 49); ys = np.linspace(26, -4, 9); P = np.stack([np.stack([np.sin(a) * raio, np.full(49, y), np.cos(a) * raio], 1) for y in ys]); u, w = np.meshgrid(np.linspace(0, 2, 49), np.linspace(0, 1, 9)); s.poe(K.grade(P, uv=np.stack([u * .5, w], -1), inv=True), mt); tampa(s, mt, raio); estrelas(s, n_est, seed=seed); lua and lua_(s, *lua); return s
def cipreste(s, x, z, h=3.2, r_=.42, cor=('#3f6b3a', '#335a30', '#528047')):
    mt = s.mat(tx_folha(cor), sombra=(.55, .55, .62)); g = K.torno([(.001, h), (.35 * r_, h * .86), (.80 * r_, h * .55), (r_, h * .28), (.75 * r_, h * .10), (.12, h * .06), (.08, 0)], 18); p = g[0].copy(); f = 1 + .10 * np.sin(p[:, 1] * 9 + np.arctan2(p[:, 0], p[:, 2]) * 3) * (p[:, 1] > h * .07); p[:, 0] *= f; p[:, 2] *= f; s.poe((p, *g[1:]), mt, (x, 0, z))
_TF = {}
def tx_folha(cor, n=512, seed=3):
    if (cor, n) in _TF: return _TF[(cor, n)]
    r = R(seed); im = np.zeros((n, n, 3), np.uint8); im[:] = cor_(cor[0]).astype(np.uint8)
    for _ in range(1600):
        x, y = r.randint(0, n, 2); a = r.uniform(0, 180); c = cor_(cor[r.randint(len(cor))]); [cv2.ellipse(im, (int(x + ox), int(y + oy)), (r.randint(6, 13), r.randint(3, 6)), a, 0, 360, tuple(float(v) for v in c), -1, cv2.LINE_AA) for ox in (0, -n if x > n - 14 else n if x < 14 else 0) for oy in (0, -n if y > n - 14 else n if y < 14 else 0)]
    _TF[(cor, n)] = o = rgba(im.astype(np.float32)); return o
def arco_tex(cor='#2a1c22', moldura='#e9dcc0', n=256, alto=1.5, dentro=None):
    """vao em arco pintado (transparente fora)"""
    t = Tela2D(n, int(n * alto), cor='#000000', alfa=0); t.c.identity_matrix(); t.c.scale(n, n); H = alto
    for w, c in ((.48, moldura), (.38, cor)): t.c.arc(.5, .52, w, math.pi, 0); t.c.line_to(.5 + w, H); t.c.line_to(.5 - w, H); t.c.close_path(); t.enche(c)
    if dentro: t.c.arc(.5, .56, .34, math.pi, 0); t.c.line_to(.84, H); t.c.line_to(.16, H); t.c.close_path(); t.enche(dentro, .55)
    return t.img()
def louro_tex(cor='#a3182c', ouro='#f0c04a', n=512, alt=2):
    """estandarte com coroa de louros"""
    t = Tela2D(n, n * alt, cor=cor); W = 1 / alt; t.c.identity_matrix(); t.c.scale(n, n); H = alt
    for q in ((0, 0, .06, H), (.94, 0, .06, H), (0, H - .10, 1, .10), (0, 0, 1, .05)): t.ret(*q, ouro)
    cy = H * .42
    for sg in (-1, 1):
        for i in range(9): a = math.radians(100 + i * 18.5); x, y = .5 + sg * math.cos(a) * -.27 * -1, cy - math.sin(a) * .27; x = .5 + sg * abs(math.cos(math.radians(-80 + i * 19)) * .27); y = cy - math.sin(math.radians(-80 + i * 19)) * .27; t.c.save(); t.c.translate(x, y); t.c.rotate(sg * math.radians(70 - i * 19)); t.c.scale(.45, 1); t.circ(0, 0, .062, ouro, borda='#8f5f10', w=.01); t.c.restore()
    return t.img()
def predio_romano(s, M, x0, x1, z, h, cor, n=3, prof=3.5, andar2=True, seed=1, toldo=None, lado=0):
    """insula romana: arcos embaixo, janelinhas em cima, telhado de telha"""
    mt = s.mat(tx_reboco(cor, seed=seed, sujo=.4, base='#a8584a')); s.parede(mt, (x0, z), (x1, z), h, uvm=1 / h, passo=.4); s.parede(mt, (x1, z), (x1, z - prof), h, uvm=1 / h, passo=.6); s.parede(mt, (x0, z - prof), (x0, z), h, uvm=1 / h, passo=.6); w = (x1 - x0) / n
    for i in range(n):
        cx = x0 + (i + .5) * w; s.cartao(M['arco'], (cx, 0, z + .012), min(1.05, w * .80), min(1.05, w * .80) * 1.5)
        if andar2: s.caixa(M['jan'], (cx, h * .74, z + .01), (.42, .58, .03)); s.caixa(M['branco'], (cx, h * .74 - .34, z + .05), (.60, .07, .12)); s.caixa(M['branco'], (cx, h * .74 + .33, z + .03), (.56, .06, .08))
        if toldo and i % 2 == lado % 2: g = K.grade(np.array([[[-.58, 1.62, 0], [.58, 1.62, 0]], [[-.62, 1.28, .62], [.62, 1.28, .62]], [[-.62, 1.17, .63], [.62, 1.17, .63]]], float), uv=np.array([[[0, 0], [1, 0]], [[0, .8], [1, .8]], [[0, 1], [1, 1]]], float)); s.poe(g, toldo, (cx, 0, z + .02))
    s.caixa(M['branco'], ((x0 + x1) / 2, h * .53, z + .03), (x1 - x0, .09, .10)); s.caixa(M['branco'], ((x0 + x1) / 2, h - .05, z + .05), (x1 - x0 + .1, .13, .16)); telhado(s, M['telha'], x0 - .02, x1 + .02, z - prof, z, h, .85, .28, 'x', .5)
def templo(s, M, x, z, w=6.4, h=3.6, n=6, prof=3.2):
    """templo com degraus, colunas e frontao"""
    for i in range(4): s.caixa(M['marmore'], (x, .09 + .18 * i, z - prof / 2 - .10 - .0 * i), (w + 1.1 - .26 * i, .18, prof + 1.5 - .34 * i), uvm=.4)
    y = .72; s.parede(M['marmore'], (x - w / 2 + .3, z - prof + .3), (x + w / 2 - .3, z - prof + .3), h, y=y, uvm=.3, passo=.6); s.caixa(M['porta'], (x, y + 1.15, z - prof + .36), (1.25, 2.3, .06)); s.caixa(M['ouro'], (x, y + 2.36, z - prof + .38), (1.5, .10, .10))
    for i in range(n): coluna(s, M['marmore'], x - w / 2 + .32 + i * (w - .64) / (n - 1), z, h, .20) if False else _coluna(s, M['marmore'], x - w / 2 + .32 + i * (w - .64) / (n - 1), y, z, h, .21)
    Y = y + h; s.caixa(M['marmore'], (x, Y + .17, z - prof / 2 + .15), (w + .25, .34, prof + .5), uvm=.4); s.caixa(M['ouro'], (x, Y + .17, z + .42), (w + .1, .07, .03)); s.caixa(M['marmore'], (x, Y + .38, z - prof / 2 + .15), (w + .5, .09, prof + .75), uvm=.4); a = 1.25
    p = np.array([[x - w / 2 - .1, Y + .42, z + .40], [x + w / 2 + .1, Y + .42, z + .40], [x, Y + .42 + a, z + .40]]); s.poe((p, np.tile([0, 0, 1.], (3, 1)), np.array([[0, 1], [1, 1], [.5, 0]]), np.array([[0, 1, 2]])), M['fronta']); telhado(s, M['telha'], x - w / 2 - .1, x + w / 2 + .1, z - prof, z + .42, Y + .42, a, .22, 'z', .5)
    L = math.hypot(w / 2 + .3, a); [s.caixa(M['marmore'], (x + q * (w / 4 + .05), Y + .42 + a / 2 + .05, z + .46), (L + .1, .13, .16), rz=-q * math.degrees(math.atan2(a, w / 2 + .1)), uvm=.4) for q in (-1, 1)]; s.poe(K.esfera((x, Y + .42 + a * .42, z + .43), .30, 18, (1, 1, .22)), M['ouro'])
def _coluna(s, mt, x, y, z, h, r_):
    n = 32; a = np.linspace(0, 2 * np.pi, n, endpoint=False); per = [(1.35, h), (1.35, h - .10), (1.12, h - .15), (.94, h - .26), (.90, h - .30), (1.0, h * .4), (1.02, .24), (1.20, .20), (1.12, .13), (1.36, .08), (1.36, 0)]; P = np.stack([np.stack([np.sin(a) * q * r_ * (1 - (.05 * (np.cos(a * 12) > .2) if .25 < yy < h - .28 else 0)), np.full(n, yy), np.cos(a) * q * r_ * (1 - (.05 * (np.cos(a * 12) > .2) if .25 < yy < h - .28 else 0))], 1) for q, yy in per]); s.poe(K.grade(P, True), mt, (x, y, z))
def mats_roma(s):
    M = dict(marmore=s.mat(tx_reboco('#f1e9da', 512, 5, .22, rachas=2), sombra=(.66, .60, .72)), branco=s.cor('#f3ead8'), telha=s.mat(tx_telha('#c4623c')), ouro=s.cor('#e9b740', spec=1.2, specpow=30, sombra=(.55, .38, .25)), porta=s.mat(porta_tex('#6b3f28', painel=True, tabuas=2)), arco=s.mat(arco_tex(dentro='#6a3f3a'), corte=.5, dupla=1), jan=s.cor('#4a3038'), ferro=s.cor('#5a4030'))
    t = Tela2D(1024, 512, cor='#c8763f' if False else '#3f6fa8'); t.c.identity_matrix(); t.c.scale(1024, 512); M['fronta'] = s.mat(t.img(), sombra=(.6, .54, .7)); return M
def banca(s, x, z, cor1='#d9403a', cor2='#fbf3df', rot=0., seed=1):
    """banca de feira com toldo listrado e frutas"""
    t = Tela2D(512, cor=cor2); [t.ret(i / 8, 0, 1 / 16, 1, cor1) for i in range(8)]; td = s.mat(t.img(), dupla=1); md = s.mat(tx_madeira('#8a5b36', 256, 4, 3)); r = R(seed); c, q = math.cos(math.radians(rot)), math.sin(math.radians(rot)); P = lambda a, b, d: (x + a * c + d * q, b, z - a * q + d * c)
    s.caixa(md, P(0, .34, 0), (1.5, .08, .62), rot, uvm=.7); s.caixa(md, P(0, .17, .26), (1.42, .30, .05), rot, uvm=.7); [s.caixa(md, P(a, .72, d), (.06, 1.44, .06), rot, uvm=.7) for a in (-.72, .72) for d in (-.30, .30)]; g = K.grade(np.array([[[-.85, 1.62, -.40], [.85, 1.62, -.40]], [[-.88, 1.36, .46], [.88, 1.36, .46]], [[-.88, 1.22, .48], [.88, 1.22, .48]]], float), uv=np.array([[[0, 0], [1, 0]], [[0, .85], [1, .85]], [[0, 1], [1, 1]]], float)); s.poe(g, td, (x, 0, z), rot)
    for k in range(3):
        co = s.cor(['#e2572f', '#8fb43a', '#f0b83a'][k]); s.poe(K.torno([(.20, .10), (.18, 0)], 14), md, P(-.48 + .48 * k, .39, .04)); [s.poe(K.esfera((0, 0, 0), .060, 10), co, P(-.48 + .48 * k + r.uniform(-.12, .12), .49 + r.uniform(0, .05), .04 + r.uniform(-.12, .12))) for _ in range(9)]
def roma(seed=3, noite=False):
    """forum de Roma"""
    s = Cenario(); ceu_noite(s) if noite else ceu(s, '#4c9fe8', '#dff1fb', seed=11); M = mats_roma(s); r = R(seed)
    s.chao(s.mat(tx_pedras(k=8, kx=7, tijolo=True, jit=.14, tons=('#e4d6bb', '#d8c8a8', '#eee2ca', '#dccfb4'), junta='#a8946e', junta_w=.007, seed=3, relevo=2.2)), -13, 13, -8, 7, passo=.35, uvm=.36); s.chao(s.mat(tx_grama()), -40, 40, -34, -7.9, y=-.01, passo=1.6, uvm=.3)
    templo(s, M, .6, -6.4); t1 = Tela2D(256, cor='#fbf3df'); [t1.ret(i / 6, 0, 1 / 12, 1, '#d9702f') for i in range(6)]; t2 = Tela2D(256, cor='#fbf3df'); [t2.ret(i / 6, 0, 1 / 12, 1, '#2f7fae') for i in range(6)]; a, b = s.mat(t1.img(), dupla=1), s.mat(t2.img(), dupla=1)
    predio_romano(s, M, -9.6, -4.3, -4.6, 3.5, '#e8b06a', 4, seed=2, toldo=a); predio_romano(s, M, 5.0, 10.6, -4.8, 3.8, '#e08a6a', 4, seed=5, toldo=b, lado=1); predio_romano(s, M, -15.5, -9.9, -4.2, 3.0, '#f0d9a0', 4, seed=8)
    for x, z, h in ((-3.7, -6.2, 3.8), (4.5, -6.6, 4.2), (-4.0, -9.5, 4.6), (11.2, -6.0, 3.8), (4.9, -9.8, 4.8)): cipreste(s, x, z, h)
    es = s.mat(louro_tex(), dupla=1)
    for x in (-3.05, 4.05): s.poe(K.tubo([(x, 0, -3.3), (x, 1.5, -3.3), (x, 3.0, -3.3)], .035, 8, 5), M['ferro']); s.caixa(M['ouro'], (x, 2.92, -3.25), (.78, .05, .05)); s.poe(K.esfera((x, 3.06, -3.3), .065, 12), M['ouro']); s.poe(K.grade(np.array([[[u, y, .03 * math.sin(u * 8 + y * 3)] for u in np.linspace(-.33, .33, 7)] for y in np.linspace(2.88, 1.58, 9)])), es, (x, 0, -3.20))
    # fonte e estatua
    s.poe(K.torno([(.55, .42), (.62, .42), (.66, .36), (.60, .10), (.72, .0)], 32), M['marmore'], (-2.2, 0, -2.75)); s.poe(K.torno([(.001, .36), (.56, .36)], 32), s.cor('#6fc3e0', spec=1.5, specpow=60, semluz=0), (-2.2, 0, -2.75)); s.poe(K.torno([(.001, 1.02), (.30, 1.0), (.33, .95), (.10, .86), (.08, .40)], 24), M['marmore'], (-2.2, 0, -2.75))
    banca(s, 3.25, -2.45, rot=-8); banca(s, -5.4, -3.2, '#2f8f6a', rot=6, seed=4); anf = s.cor('#c0633a', sombra=(.6, .45, .5)); [s.poe(K.torno([(.055, .62), (.075, .60), (.05, .50), (.15, .36), (.12, .12), (.04, 0)], 16), anf, (x, 0, z), esc=k) for x, z, k in ((4.35, -2.35, 1), (4.62, -2.55, .85), (-4.3, -3.4, 1.05), (2.15, -2.75, .8))]
    # aqueduto ao longe
    aq = s.mat(tx_reboco('#d9c3a0', 256, 9, .2, rachas=0)); ar = s.mat(arco_tex('#8fc4ee' if not noite else '#24336e', '#cdb690'), corte=.5, dupla=1); s.parede(aq, (-26, -21), (26, -21), 5.2, passo=3, uvm=.2); [s.cartao(ar, (x, .4, -20.95), 2.0, 3.6) for x in np.arange(-24, 25, 2.5)]
    return s.pronto(ao=.6)
def trono(s, M, x, z, cor='#a3182c'):
    p = s.cor(cor); s.caixa(M['ouro'], (x, .52, z), (.86, .10, .74)); s.caixa(p, (x, .60, z + .02), (.74, .08, .66)); s.caixa(M['ouro'], (x, 1.10, z - .34), (.86, 1.2, .08)); s.caixa(p, (x, 1.10, z - .29), (.70, 1.04, .05)); [s.caixa(M['ouro'], (x + q * .40, .25, z + d), (.07, .5, .07)) for q in (-1, 1) for d in (-.30, .30)]; [s.poe(K.esfera((x + q * .40, 1.76, z - .34), .07, 12), M['ouro']) for q in (-1, 1)]; [s.caixa(M['ouro'], (x + q * .41, .82, z), (.07, .07, .66)) for q in (-1, 1)]
def curia(seed=3, tema='roma'):
    """salao: senado de Roma ou sala do papa"""
    s = Cenario(); M = mats_roma(s); vat = tema == 'vaticano'; par = s.mat(tx_reboco('#c9584a' if not vat else '#e9d3a0', 1024, 4, .12, rachas=0)); rod = s.mat(tx_reboco('#7a2a30' if not vat else '#8a3a34', 512, 6, .1, rachas=0)); s.chao(s.mat(tx_xadrez('#f3eadb', '#d59a7a' if not vat else '#7f9ab8', k=4), spec=.3, specpow=40), -8, 8, -5.4, 6, passo=.35, uvm=.34); H = 4.9
    t = Tela2D(512, cor='#a3182c' if not vat else '#8c1f3a'); [t.ret(x, 0, w, 1, c) for x, w, c in ((0, .07, '#e9b740'), (.93, .07, '#e9b740'), (.085, .012, '#6b1018'), (.903, .012, '#6b1018'))]; s.chao(s.mat(Pt.tecido(t.img(), None, .08, 3)), -.95, .95, -5, 6, y=.008, passo=.35, uvm=1); uv = s.UV[-1]; p = s.P[-1]; uv[:, 0] = (p[:, 0] + .95) / 1.9; uv[:, 1] = p[:, 2] / 1.9
    s.parede(par, (-8, -4.9), (8, -4.9), H, uvm=.3); s.parede(par, (-8, 6), (-8, -4.9), H, uvm=.3, passo=.8); s.parede(par, (8, -4.9), (8, 6), H, uvm=.3, passo=.8); s.caixa(rod, (0, .42, -4.86), (16, .84, .06), uvm=.4); s.caixa(M['ouro'], (0, .87, -4.83), (16, .05, .06)); s.caixa(M['marmore'], (0, H - .16, -4.6), (16, .40, .7), uvm=.4); s.caixa(M['ouro'], (0, H - .40, -4.26), (16, .06, .05))
    for x in (-5.6, -3.1, 3.1, 5.6): _coluna(s, M['marmore'], x, 0, -4.15, H - .3, .27)
    if not vat:  # vaos em arco com ceu e cortina
        ar = s.mat(arco_tex('#7fc0ee', '#f1e6cf', dentro='#dff1fb'), corte=.5, dupla=1, semluz=1); [s.cartao(ar, (x, 1.05, -4.84), 1.55, 2.32) for x in (-4.35, 4.35)]; co = s.cor('#c22a3a', dupla=1, sombra=(.55, .42, .55))
        for x in (-4.35, 4.35):
            for q in (-1, 1): u = np.linspace(0, 1, 9); P = np.array([[[x + q * (.86 - .30 * a * (.35 + .65 * abs(v - .45) * 1.6)), 3.62 - 2.75 * v, -4.70 + .05 * math.sin(a * 14)] for a in u] for v in np.linspace(0, 1, 10)]); s.poe(K.grade(P), co)
        es = s.mat(louro_tex(), dupla=1); s.poe(K.grade(np.array([[[u, y, .03 * math.sin(u * 8 + y * 3)] for u in np.linspace(-.72, .72, 11)] for y in np.linspace(4.2, 1.45, 14)])), es, (0, 0, -4.76)); s.caixa(M['ouro'], (0, 4.24, -4.72), (1.66, .07, .07)); trono(s, M, 0, -3.9)
        for sg in (-1, 1):
            for k in range(3): s.caixa(M['marmore'], (sg * (3.05 + .62 * k), .16 + .20 * k, -.9), (.62, .32 + .40 * k, 5.2), uvm=.4)
    else:  # estante, globo, mesa com papeis, quadro
        fr = Tela2D(512, 768, cor='#2f4f8f'); fr.c.identity_matrix(); fr.c.scale(512, 512); fr.ret(0, 0, 1, .07, '#e9b740'); fr.ret(0, 1.43, 1, .07, '#e9b740'); fr.ret(0, 0, .07, 1.5, '#e9b740'); fr.ret(.93, 0, .07, 1.5, '#e9b740'); fr.circ(.5, .62, .26, '#f6d77a'); fr.circ(.5, .62, .22, '#2f4f8f'); [fr.circ(.5 + math.cos(a) * .36, .62 + math.sin(a) * .36, .018, '#fff3c0') for a in np.arange(0, 6.28, .52)]; fr.cruz(.5, .62, .36, '#fdf3d0', '#c98a20'); qd = s.mat(fr.img()); [s.caixa(qd, (x, 2.55, -4.84), (1.35, 2.0, .04)) for x in (-1.55, 1.55)]
        md = s.mat(tx_madeira('#7a4a2a', 512, 4, 6, horiz=True), spec=.3); livro = [s.cor(c) for c in ('#8c2f39', '#2f5a8c', '#3f7a4f', '#c9923a', '#5a3f7a')]; r = R(4)
        for x in (-4.35, 4.35):
            s.caixa(md, (x, 1.35, -4.72), (1.7, 2.7, .30), uvm=.5)
            for k in range(4):
                u = x - .76
                while u < x + .70: w = r.uniform(.07, .13); h = r.uniform(.36, .50); s.caixa(livro[r.randint(5)], (u + w / 2, .30 + .62 * k + h / 2, -4.55), (w * .92, h, .20)); u += w
        s.caixa(md, (0, .60, -2.15), (2.5, .09, .95), uvm=.5); [s.caixa(md, (q * 1.10, .29, -2.15), (.12, .58, .80), uvm=.5) for q in (-1, 1)]; s.caixa(md, (0, .34, -1.80), (2.1, .48, .05), uvm=.5); pa = s.cor('#f6ecd0'); [s.caixa(pa, (x, .655 + .008 * i, -2.05 + .05 * i), (.42, .012, .32), rot=a) for i, (x, a) in enumerate(((-.75, 12), (-.55, -8), (.35, 5), (.80, -14)))]; s.poe(K.esfera((-1.0, .95, -2.35), .20, 20), s.cor('#4f8fc9')); s.poe(K.tubo([(-1.0, .65, -2.35), (-1.0, .75, -2.35)], .03, 8, 4), M['ouro']); s.poe(K.tubo([(-1.0 + .23 * math.cos(a), .95 + .23 * math.sin(a), -2.35) for a in np.linspace(0, 6.28, 17)], .012, 6, 40), M['ouro'])
    return s.pronto(ao=.75)
def palmeira(s, x, z, h=3.0, seed=1):
    r = R(seed); s.poe(K.tubo([(x, 0, z), (x + .10, h * .5, z), (x + .28, h, z)], lambda t: .13 - .05 * t, 10, 14), s.mat(tx_madeira('#8a6242', 256, 1, seed))); f = s.cor('#4f9a4a', dupla=1, sombra=(.5, .55, .62)); c = np.array([x + .28, h, z])
    for k in range(11): a = k * .571 + r.uniform(-.15, .15); L = r.uniform(1.0, 1.35); d = np.array([math.cos(a), 0, math.sin(a)]); g = K.mecha([c, c + d * L * .45 + [0, .30, 0], c + d * L * .85 + [0, .05, 0], c + d * L * 1.05 + [0, -.42, 0]], .30, .02, 10, perfil=lambda t: np.sin(np.pi * np.clip(t * .95 + .05, 0, 1)) ** .7, normal=(0, 1, 0)); s.poe(g[:4], f)
def armilar(s, x, y, z, r_=.36, M=None):
    ou = M['ouro']; an = np.linspace(0, 2 * np.pi, 33)
    for ax in range(4): b = [(0, 0), (0, 90), (66, 0), (90, 30)][ax]; P = np.stack([np.cos(an) * r_, np.sin(an) * r_, 0 * an], 1); cx, sx = math.cos(math.radians(b[0])), math.sin(math.radians(b[0])); cy, sy = math.cos(math.radians(b[1])), math.sin(math.radians(b[1])); P = P @ np.array([[1, 0, 0], [0, cx, sx], [0, -sx, cx]]) @ np.array([[cy, 0, -sy], [0, 1, 0], [sy, 0, cy]]); s.poe(K.tubo(P, .015, 7, 64), ou, (x, y + r_ + .16, z))
    s.poe(K.esfera((0, 0, 0), .085, 16), s.cor('#4f8fc9'), (x, y + r_ + .16, z)); s.poe(K.torno([(.02, .16), (.03, .10), (.10, .03), (.14, 0)], 20), ou, (x, y, z))
def alexandria(seed=2, tema='egito'):
    """terraco do observatorio de Alexandria, a noite, com o farol ao fundo"""
    s = Cenario(); ceu_noite(s, '#0a1238', '#3f4fa8', 340, 5, lua=(15., 9.5, 1.0)); M = mats_roma(s); s.chao(s.mat(tx_xadrez('#d9c49a', '#b98f62', k=4, seed=6)), -9, 9, -3.4, 6, passo=.4, uvm=.36); eg = tema == 'egito'; mar = s.cor('#234a86', spec=1.0, specpow=40) if eg else s.cor('#26315e'); s.chao(mar, -46, 46, -44, -3.4, y=-1.2, passo=3.0)
    s.caixa(M['marmore'], (0, .74, -3.30), (18, .12, .36), uvm=.4); s.caixa(M['marmore'], (0, .06, -3.30), (18, .12, .36), uvm=.4); [s.poe(K.torno([(.07, .68), (.05, .60), (.10, .36), (.05, .14), (.08, .10)], 12), M['marmore'], (x, 0, -3.30)) for x in np.arange(-8.8, 8.9, .42)]
    for x in (-4.6, 4.4): _coluna(s, M['marmore'], x, 0, -2.9, 4.0, .26); s.caixa(M['ouro'], (x, 4.06, -2.9), (.95, .14, .95))
    s.caixa(M['marmore'], (-6.6, 4.30, -2.9), (4.9, .34, .9), uvm=.4); s.caixa(M['marmore'], (6.4, 4.30, -2.9), (4.9, .34, .9), uvm=.4)
    # farol
    fx, fz = -1.9, -27 if eg else 60; pe = s.mat(tx_blocos(512, 5, 9, '#c9b48c', '#8a7550', 14, .08, .005, 2.)); [s.caixa(pe, (fx, y, fz), (w, h, w), uvm=.25) for y, h, w in ((.7, 3.4, 1.9), (3.15, 1.6, 1.25), (4.35, .85, .80))]; s.poe(K.esfera((fx, 5.05, fz), .34, 16), s.cor('#ffe08a', semluz=1, emi=1.2)); s.poe(K.torno([(.001, 6.0), (.52, 5.42), (.52, 5.36)], 14), s.cor('#a8584a'), (fx, 0, fz)); gl = np.zeros((128, 128, 4), np.uint8); yy, xx = np.mgrid[0:128, 0:128]; gl[..., :3] = (255, 214, 120); gl[..., 3] = (np.clip(1 - np.hypot(xx - 63.5, yy - 63.5) / 63.5, 0, 1) ** 2.2 * 215).astype(np.uint8); s.cartao(s.mat(gl, semluz=1, camada=1, projeta=0, dupla=1), (fx, 5.05 - 2.2, fz + 1.0), 4.4, 4.4); [s.caixa(pe, (x, -.75, z), (w, .9, 2), uvm=.2) for x, z, w in ((-5.4, -27, 8), (1.6, -27.5, 6))]
    r = R(3); pc = [s.cor(c, sombra=(.70, .66, .82)) for c in ('#8f7fa0', '#a88f8f', '#7f7499')]; lz = s.cor('#ffd98a', semluz=1, emi=.6); cu = s.cor('#5f7fb8')
    for k, (x, h, w) in enumerate(((5.2, 1.5, 1.7), (7.0, 2.3, 1.5), (8.8, 1.7, 1.9), (10.8, 2.6, 1.6), (12.6, 1.8, 1.8), (14.6, 2.2, 1.7), (-8.4, 1.4, 1.8), (-10.4, 2.1, 1.7), (-12.5, 1.6, 2.0), (-14.8, 2.4, 1.8)) + (() if eg else ((-6.2, 1.9, 1.6), (-3.9, 1.3, 1.8), (-1.6, 1.7, 1.5), (.9, 1.25, 1.9), (3.1, 1.8, 1.4)))):
        z = -22 - 1.6 * (k % 2); s.caixa(pc[k % 3], (x, h / 2 - .55, z), (w, h + .3, 1.6)); s.caixa(pc[(k + 1) % 3], (x, h - .36, z), (w + .16, .12, 1.76)); k % 3 == 1 and s.poe(K.esfera((x, h - .30, z), w * .36, 16), cu)
        for a in range(3):
            for b in range(int(h / .55)):
                if r.rand() < .72: s.caixa(lz, (x - w * .28 + w * .28 * a, -.15 + b * .55, z + .82), (.17, .24, .03))
    md = s.mat(tx_madeira('#8a5b36', 512, 4, 3, horiz=True)); s.caixa(md, (2.65, .58, -1.9), (1.7, .08, .80), uvm=.6); [s.caixa(md, (2.65 + q * .74, .27, -1.9), (.10, .55, .66), uvm=.6) for q in (-1, 1)]; armilar(s, 2.95, .62, -1.9, .30, M); pa = s.cor('#f3e3bd'); [s.poe(K.tubo([(-.22, 0, 0), (0, 0, 0), (.22, 0, 0)], .045, 12, 5), pa, (x, y, z), rot=a) for x, y, z, a in ((2.20, .665, -1.75, 20), (2.28, .665, -1.95, 8), (2.24, .745, -1.86, 14))]; [palmeira(s, x, z, h, k) if eg else cipreste(s, x, z - 3.4, h + 1.6) for k, (x, z, h) in enumerate(((-6.0, -2.4, 2.9), (6.3, -2.2, 2.6)))]
    fg = s.cor('#ffb84a', semluz=1, emi=.9); [(s.poe(K.torno([(.20, 1.10), (.05, .95), (.05, .10), (.18, 0)], 14), M['ferro'], (x, 0, -2.5)), s.poe(K.torno([(.001, 1.55), (.10, 1.30), (.14, 1.16), (.06, 1.08)], 10), fg, (x, 0, -2.5))) for x in (-3.4, 3.95 if False else 5.2)]
    return s.pronto(ao=.6)
def campo(seed=2, maduro=False):
    """plantacao de trigo perto de Roma"""
    s = Cenario(); ceu(s, '#58aae8', '#eaf6fb', seed=14); M = mats_roma(s); r = R(seed); g = s.mat(tx_grama()); mor = lambda X, Z: 1.9 * np.clip((-Z - 9) / 14, 0, 1) ** 1.3 * (1 + .6 * np.sin(X * .22 + 1) + .3 * np.sin(X * .5)); s.chao(g, -36, 36, -34, 8, passo=1.0, uvm=.28, ond=mor); s.chao(s.mat(tx_reboco('#cfa36e', 512, 3, .1, rachas=0)), -14, 14, -1.0, 1.6, y=.006, passo=.7, uvm=.4)
    ct = ('#e9c04a', '#f3d778', '#c9962e') if maduro else ('#7fae3e', '#9cc552', '#5f8f34'); tx = []
    for k in range(3):
        t = Tela2D(256, 384, cor=ct[0], alfa=0); t.c.identity_matrix(); t.c.scale(256, 256); q = R(20 + k)
        for _ in range(26):
            x = q.uniform(.10, .90); h = q.uniform(.9, 1.42); dx = q.uniform(-.10, .10); t.c.move_to(x, 1.5); t.c.curve_to(x, 1.5 - h * .5, x + dx * .5, 1.5 - h * .8, x + dx, 1.5 - h); t.linha(ct[2], .016)
            for j in range(6): yy = 1.5 - h + j * .035; [t.circ(x + dx + e * .018, yy, .016, ct[(j + _) % 2]) for e in (-1, 1)]
        tx.append(s.mat(t.img(), **VEG))
    for z in np.arange(-8.6, -1.2, .42):
        for x in np.arange(-10, 10, .46): xx, zz = x + r.uniform(-.12, .12), z + r.uniform(-.1, .1); s.cartao(tx[r.randint(3)], (xx, -.02, zz), .56, .84 * r.uniform(.85, 1.1), r.uniform(-14, 14))
    [cipreste(s, x, z, h) for x, z, h in ((-7.5, -12, 4.2), (-6.2, -13, 4.8), (9.5, -12, 4.4))]; arvore(s, 7.2, -10.5, 3.6, 1.6, 4); arvore(s, -11, -11, 3.8, 1.8, 7); mt = s.mat(tx_reboco('#f0d9a8', seed=3)); X, Z = 2.6, -12.5; s.caixa(mt, (X, 1.6, Z), (3.4, 2.4, 2.4), uvm=.3); telhado(s, M['telha'], X - 1.7, X + 1.7, Z - 1.2, Z + 1.2, 2.8, .9, .25, 'x', .5); s.caixa(M['porta'], (X - .4, 1.15, Z + 1.21), (.7, 1.4, .05)); s.caixa(M['jan'], (X + .8, 1.9, Z + 1.21), (.5, .5, .05))
    ce = s.mat(tx_madeira('#a8793f', 256, 6, 3)); fr = [s.cor(c) for c in ('#e2572f', '#c9a03a', '#8a3f7a')]
    for x, z in ((-2.35, -.85), (2.55, -.75)): s.poe(K.torno([(.24, .26), (.27, .25), (.20, 0)], 20), ce, (x, 0, z)); 
    return s.pronto(ao=.5)
def cabana(s, x, z, r_=1.0, h=1.05, palha='#d9b45a', par='#cdb48c', rot=0., seed=1):
    """cabana redonda com telhado de palha"""
    mp = s.mat(tx_blocos(512, 6, 11, par, '#8a7550', 14, .08, .006, seed)); s.poe(K.torno([(r_, h), (r_ * 1.02, 0)], 30), mp, (x, 0, z)); t = Tela2D(512, cor=palha); q = R(seed)
    for _ in range(420): a = q.uniform(0, 1); y = q.uniform(0, 1); t.c.move_to(a, y); t.c.line_to(a + q.uniform(-.01, .01), min(1, y + q.uniform(.08, .22))); t.linha(('#b98f3c', '#ecd080', '#c9a24a')[q.randint(3)], .006)
    s.poe(K.torno([(.001, h + r_ * 1.10), (r_ * .55, h + r_ * .58), (r_ * 1.24, h - .10), (r_ * 1.16, h - .16), (r_ * .9, h - .02)], 30), s.mat(t.img(), sombra=(.62, .50, .52)), (x, 0, z)); a = math.radians(rot); px, pz = x + math.sin(a) * r_ * .99, z + math.cos(a) * r_ * .99; s.caixa(s.cor('#3f2a22'), (px, h * .42, pz), (.56, h * .84, .10), rot); s.caixa(s.mat(tx_madeira('#7a5230', 256, 2, 3)), (px, h * .87, pz), (.72, .10, .14), rot)
def aldeia(tema='galia', seed=5):
    """Galia (bosque verde) ou Hispania (morros secos, 153 a.C.)"""
    s = Cenario(); hi = tema == 'hispania'; ceu(s, '#5fb0ea' if not hi else '#6fb4e6', '#eaf6fb' if not hi else '#fdf0d8', seed=17); r = R(seed); mor = lambda X, Z: 2.6 * np.clip((-Z - 7) / 12, 0, 1) ** 1.25 * (1 + .55 * np.sin(X * .21 + (0 if not hi else 2)) + .30 * np.sin(X * .47 + 1)); g = s.mat(tx_grama(cor=('#d3b866', '#c2a453', '#e0c87c')) if hi else tx_grama()) if 'cor' in tx_grama.__code__.co_varnames else (s.mat(tx_reboco('#d6bb6e', 1024, 5, .12, rachas=0)) if hi else s.mat(tx_grama())); s.chao(g, -36, 36, -32, 8, passo=1.0, uvm=.28, ond=mor); s.chao(s.mat(tx_reboco('#c99a62' if not hi else '#e2c190', 512, 3, .1, rachas=0)), -16, 16, -1.1, 1.8, y=.006, passo=.7, uvm=.4)
    if hi: cabana(s, -3.6, -4.3, 1.15, 1.15, '#d9b45a', '#d9c39a', 24, 2); cabana(s, 3.5, -4.6, 1.3, 1.2, '#cfa64c', '#cdb48c', -18, 3); cabana(s, -7.4, -5.6, 1.2, 1.1, '#d9b45a', '#d9c39a', 30, 4); cabana(s, 7.8, -6.4, 1.2, 1.1, '#cfa64c', '#d9c39a', -30, 5); [cipreste(s, x, z, h) for x, z, h in ((-1.3, -8.6, 3.4), (5.9, -9.5, 3.9), (-9.8, -9.0, 4.0))]; [arvore(s, x, z, h, w, k) for k, (x, z, h, w) in enumerate(((1.2, -9.0, 2.6, 1.3), (10.5, -8.5, 3.0, 1.5), (-5.6, -9.8, 2.8, 1.4)))]
    else:
        cabana(s, 4.6, -5.4, 1.2, 1.1, '#cfa64c', '#b9a482', -20, 3)
        for k, (x, z, h) in enumerate(((-6.4, -4.4, 3.8), (-4.4, -6.2, 4.4), (-2.4, -8.0, 4.4), (-8.6, -6.6, 4.8), (7.6, -5.4, 4.2), (9.6, -7.0, 4.8), (2.0, -9.4, 4.6), (12.4, -6.2, 4.4), (-11.6, -5.4, 4.4), (.2, -11.5, 4.6), (6.0, -10.5, 4.8))): pinheiro(s, x, z, h, False, k)
        [arvore(s, x, z, h, w, k) for k, (x, z, h, w) in enumerate(((-3.2, -4.6, 3.0, 1.4), (6.4, -4.2, 3.2, 1.5), (-13.6, -5.0, 3.4, 1.7), (14.5, -5.4, 3.4, 1.7)))]
    pd = s.cor('#a89f94' if not hi else '#d9c9a8', sombra=(.62, .58, .70)); [s.poe(K.esfera((0, 0, 0), q, 9), pd, (x, q * .25, z)) for x, z, q in ((-2.4, -1.9, .22), (-2.05, -1.75, .14), (3.0, -2.1, .26), (3.35, -1.9, .13), (-6.2, -1.8, .2), (6.6, -2.0, .24))]
    if hi:  # fogueira apagada com pedras em volta
        [s.poe(K.esfera((0, 0, 0), .10, 8), pd, (-.05 + .42 * math.cos(a), .05, -3.2 + .30 * math.sin(a))) for a in np.arange(0, 6.2, .7)]; md = s.mat(tx_madeira('#6b4326', 256, 2, 2)); [s.caixa(md, (-.05, .12, -3.2), (.62, .08, .08), a) for a in (20, 80, 140)]
    return s.pronto(ao=.55)
def caravela(s, x, z, esc=1., M=None):
    """caravela portuguesa: casco, tres mastros e velas com a cruz"""
    n0 = len(s.P); md = s.mat(tx_madeira('#7a4a28', 512, 7, 3, horiz=True)); m2 = s.mat(tx_madeira('#5a3520', 512, 3, 4, horiz=True)); u = np.linspace(-1, 1, 25); yb = lambda a: .42 + .62 * np.abs(a) ** 2.6 + .16 * (a < 0) * np.abs(a) ** 2
    for sg in (1, -1): P_ = np.array([[[a * (1.9 + .28 * v), -.30 + (yb(a) + .30) * v, sg * (.10 + .52 * v ** .6) * (1 - np.abs(a) ** 2.4) ** .75] for a in u] for v in np.linspace(1, 0, 8)]); g = K.grade(P_, inv=sg < 0); s.poe(g, md)
    P_ = np.array([[[a * 2.12, yb(a) - .10, sg * .60 * (1 - np.abs(a) ** 2.4) ** .75] for a in u] for sg in (-1, 1)]); g = K.grade(P_); s.poe(g, m2); s.caixa(m2, (-1.55, .98, 0), (.95, .36, .56)); s.caixa(md, (-1.55, 1.19, 0), (1.05, .06, .64)); s.poe(K.tubo([(1.9, .92, 0), (2.7, 1.30, 0)], .035, 8, 3), m2)
    t = Tela2D(512, cor='#fbf6e8'); t.cruz(.5, .47, .52, '#d3202c', '#d3202c') if hasattr(t, 'cruz') else None; ve = s.mat(Pt.tecido(t.img(), None, .05, 4), dupla=1, sombra=(.78, .72, .82))
    for X, H, w, h in ((-1.05, 2.5, .95, 1.05), (.10, 3.3, 1.35, 1.45), (1.10, 2.7, .95, 1.05)):
        s.poe(K.tubo([(X, .3, 0), (X, H + .55, 0)], .04, 8, 4), m2); s.caixa(m2, (X, H + .25, .06), (w * 1.12, .05, .05)); P_ = np.array([[[X + (a - .5) * w * (1 - .10 * math.sin(b * 3.14)), H + .22 - b * h, .10 + .30 * math.sin(b * math.pi) * (1 - (2 * a - 1) ** 2 * .5)] for a in np.linspace(0, 1, 11)] for b in np.linspace(0, 1, 11)]); s.poe(K.grade(P_, uv=np.array([[[a, b] for a in np.linspace(0, 1, 11)] for b in np.linspace(0, 1, 11)])), ve)
    [s.P.__setitem__(i, (s.P[i] * esc + [x, 0, z]).astype(np.float32)) for i in range(n0, len(s.P))]
def costa(seed=4):
    """praia do Brasil colonia, de dia, com a caravela chegando"""
    s = Cenario(); ceu(s, '#3f9fe6', '#e4f5fb', seed=23); s.chao(s.mat(tx_reboco('#f0dfb4', 1024, 4, .05, rachas=0)), -20, 20, -4.6, 8, passo=.5, uvm=.3, ond=lambda X, Z: .03 * np.sin(X * 1.7 + Z) + .02 * np.sin(X * 3.1 - Z * 2.2)); s.chao(s.cor('#2fb0c4', spec=.9, specpow=36), -46, 46, -44, -4.4, y=-.06, passo=2.5); es = s.cor('#ffffff', sombra=(.82, .90, .96)); g = K.grade(np.array([[[x, .014, z + .22 * math.sin(x * .9) + .10 * math.sin(x * 2.3)] for x in np.linspace(-20, 20, 90)] for z in (-4.30, -4.66)])); s.poe(g, es)
    if s.N[-1][:, 1].mean() < 0: s.T[-1] = s.T[-1][:, ::-1]; s.N[-1] *= -1
    mo = s.cor('#4f9a5a', sombra=(.62, .66, .78)); m2 = s.cor('#6fb074', sombra=(.66, .70, .80)); [s.poe(K.torno([(.001, h), (.35 * w, h * .93), (.72 * w, h * .6), (w, 0)], 28), q, (x, -.2, z)) for x, z, w, h, q in ((-11, -34, 5.4, 8.0, mo), (-17, -36, 9.0, 4.6, m2), (15, -38, 12, 5.2, m2), (6.5, -41, 9, 3.0, m2))]
    caravela(s, 2.6, -13.5, 1.05); [palmeira(s, x, z, h, k + 3) for k, (x, z, h) in enumerate(((-4.0, -3.0, 3.1), (5.4, -3.3, 3.4), (-7.0, -2.6, 2.9), (8.4, -3.0, 3.0), (-2.9, -3.7, 2.4)))]; v = s.cor('#4f9a4a', dupla=1, sombra=(.5, .55, .62)); r = R(seed)
    for x, z in ((-4.4, -2.3), (4.9, -2.6), (-6.2, -1.9), (7.2, -2.2)):
        for k in range(9): a = k * .698 + r.uniform(-.2, .2); L = r.uniform(.45, .70); d = np.array([math.cos(a), 0, math.sin(a)]); c = np.array([x, .02, z]); s.poe(K.mecha([c, c + d * L * .35 + [0, L * .7, 0], c + d * L * .8 + [0, L * .85, 0], c + d * L * 1.05 + [0, L * .5, 0]], .15, .012, 8, perfil=lambda q: np.sin(np.pi * np.clip(q * .95 + .05, 0, 1)) ** .7, normal=(0, 1, 0))[:4], v)
    pd = s.cor('#a8a095', sombra=(.62, .60, .74)); [s.poe(K.esfera((0, 0, 0), q, 10), pd, (x, q * .3, z)) for x, z, q in ((-2.2, -2.9, .24), (-1.9, -2.7, .13), (3.5, -3.1, .28))]
    return s.pronto(ao=.45)
def vazio(cor_ceu='#ffd34a', baixo='#ff9a2e'):
    """fundo liso para os raios de impacto"""
    s = Cenario(); t = Tela2D(64, cor=cor_ceu); t.grad(0, 0, 1, 1, cor_ceu, baixo); s.poe(K.grade(np.array([[[-16, 11, -9.], [16, 11, -9.]], [[-16, -8, -9.], [16, -8, -9.]]]), uv=np.array([[[0, 0], [1, 0]], [[0, 1], [1, 1]]], float)), s.mat(t.img(), semluz=1, projeta=0, dupla=1)); return s.pronto(ao=0)
def quarto(dia=False, tema='1582', seed=2):
    """quarto de 1582 (noite ou dia) ou cela de convento"""
    s = Cenario(); cela = tema == 'cela'; M = mats_roma(s); par = s.mat(tx_reboco('#e2cfa8' if not cela else '#cdbb9c', 1024, 3, .25, rachas=3)); md = s.mat(tx_madeira('#7a4a2a', 512, 5, 6)); mh = s.mat(tx_madeira('#6b3f24', 512, 2, 4, horiz=True)); s.chao(md, -5, 5, -3.0, 6, passo=.4, uvm=.42); s.parede(par, (-5, -2.6), (5, -2.6), 3.4, uvm=.3, furos=[(5 + 1.15 - .52, 5 + 1.15 + .52, 1.05, 2.35)]); s.parede(par, (-5, 6), (-5, -2.6), 3.4, uvm=.3, passo=.8); s.parede(par, (3.9, -2.6), (3.9, 6), 3.4, uvm=.3, passo=.8); [s.caixa(mh, (x, 1.7, -2.55), (.15, 3.4, .12), uvm=.5) for x in (-3.4, -.35, 2.65)]; s.caixa(mh, (0, 3.02, -2.54), (10, .17, .13), uvm=.5); s.caixa(mh, (0, .09, -2.55), (10, .18, .10), uvm=.5)
    t = Tela2D(512, cor='#10194a' if not dia else '#8fd0f6')
    if dia: t.grad(0, 0, 1, 1, '#6fbdf0', '#eaf6fd'); [t.circ(x, y, q, '#ffffff') for x, y, q in ((.25, .60, .10), (.36, .56, .13), (.48, .61, .10))]; t.circ(.78, .22, .11, '#ffe27a')
    else: t.grad(0, 0, 1, 1, '#0b1440', '#3a4fa0'); [t.circ(x, y, q, '#fff6d8') for x, y, q in ((.2, .2, .010), (.34, .42, .007), (.5, .15, .009), (.62, .5, .007), (.15, .6, .007), (.85, .62, .009))]; t.circ(.74, .26, .10, '#fff3c8')
    s.caixa(s.mat(t.img(), semluz=1, projeta=0), (1.15, 1.70, -2.72), (1.2, 1.5, .03)); [s.caixa(mh, (1.15 + q * .56, 1.70, -2.54), (.10, 1.42, .14), uvm=.6) for q in (-1, 1)]; [s.caixa(mh, (1.15, y, -2.54), (1.24, .10, .16), uvm=.6) for y in (1.02, 2.38)]; s.caixa(mh, (1.15, 1.70, -2.60), (.05, 1.3, .05), uvm=.6); s.caixa(mh, (1.15, 1.70, -2.60), (1.04, .05, .05), uvm=.6)
    # criado-mudo com vela
    nx = 1.15 if not cela else -1.15; s.caixa(mh, (nx, .30, -2.05), (.62, .60, .48), uvm=.7); s.caixa(mh, (nx, .62, -2.05), (.70, .05, .56), uvm=.7); s.poe(K.torno([(.001, .27), (.032, .27), (.034, 0)], 14), s.cor('#fbf3df'), (nx, .665, -2.05)); s.poe(K.torno([(.09, .02), (.10, .0)], 18), M['ouro'], (nx, .65, -2.05)); s.vela = (nx, .98, -2.05)
    if not cela:
        # cama: cabeceira a esquerda; quem deita fica de barriga para cima com a cabeca em x=-1.75
        s.caixa(mh, (-.95, .20, -1.35), (2.35, .16, 1.10), uvm=.6); s.caixa(mh, (-2.16, .62, -1.35), (.10, 1.24, 1.20), uvm=.6); s.caixa(mh, (.26, .40, -1.35), (.10, .80, 1.20), uvm=.6); [s.poe(K.esfera((x, y, z), .075, 12), mh) for x, y in ((-2.16, 1.30), (.26, .85)) for z in (-1.92, -.78)]; g = K.grade(_almofada(2.26, 1.04, .20, 26, 14)); s.poe(g, s.cor('#f7f1e4', sombra=(.66, .60, .72)), (-.95, .27, -1.35)); g = K.grade(_almofada(.52, .82, .20, 16, 16, 2.6)); s.poe(g, s.cor('#ffffff', sombra=(.68, .62, .76)), (-1.80, .45, -1.35)); tp = Tela2D(512, cor='#a3402f'); [tp.ret(x, y, .10, .10, c) for x, y, c in ((.1, .1, '#e9c46a'), (.8, .8, '#e9c46a'), (.45, .45, '#2f5a8c'))]; tp.ret(0, 0, 1, .06, '#e9c46a'); tp.ret(0, .94, 1, .06, '#e9c46a'); s.chao(s.mat(tp.img()), -.6, 1.9, -.55, 1.15, y=.012, passo=.5, uvm=.5)
    else:
        s.caixa(M['ferro'], (-.10, 2.05, -2.52), (.06, .74, .06)); s.caixa(M['ferro'], (-.10, 2.18, -2.52), (.42, .06, .06)); s.caixa(mh, (.95, .46, -1.75), (1.3, .07, .62), uvm=.6); [s.caixa(mh, (.95 + q * .56, .22, -1.75), (.08, .44, .52), uvm=.6) for q in (-1, 1)]; pa = s.cor('#f6ecd0'); s.caixa(pa, (.80, .505, -1.72), (.40, .012, .30), rot=8); s.caixa(s.cor('#7a2f39'), (1.28, .53, -1.80), (.26, .07, .34), rot=-10)
    return s.pronto(ao=.8)
def _almofada(L, W, H, nx, nz, e=6.):
    X, Z = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, nz)); Y = H * np.maximum(0, 1 - np.abs(X) ** e) ** (1 / 2.4) * np.maximum(0, 1 - np.abs(Z) ** e) ** (1 / 2.4); P = np.stack([X * L / 2, Y, Z * W / 2], -1); g = K.grade(P); return P if g[1][:, 1].mean() > 0 else P[:, ::-1]
def pinheiro(s, x, z, h=2.6, neve=True, seed=1):
    v = s.cor('#3f7a55', sombra=(.5, .55, .66)); b = s.cor('#f6fbff', sombra=(.72, .76, .90)); s.poe(K.tubo([(x, 0, z), (x, h * .25, z)], .09, 8, 3), s.cor('#6b4a33'))
    for k in range(4): y = h * (.16 + .20 * k); r_ = h * (.30 - .062 * k); hh = h * .34; s.poe(K.torno([(.001, hh), (r_ * .62, hh * .32), (r_, 0), (r_ * .55, .02)], 16), v, (x, y, z)); neve and s.poe(K.torno([(.001, hh * 1.03), (r_ * .50, hh * .46), (r_ * .72, hh * .24)], 16), b, (x, y + .012, z))
def casa_neve(s, M, x0, x1, z, h, cor='#b8322f', seed=1, prof=3.2, porta=None, jans=()):
    """casa de madeira pintada, cantos brancos e neve no telhado"""
    mt = s.mat(tx_madeira(cor, 512, 9, seed)); br = M['bco']; s.parede(mt, (x0, z), (x1, z), h, uvm=.5, passo=.4); s.parede(mt, (x1, z), (x1, z - prof), h, uvm=.5, passo=.6); s.parede(mt, (x0, z - prof), (x0, z), h, uvm=.5, passo=.6); [s.caixa(br, (x, h / 2, z + .02), (.13, h, .08)) for x in (x0 + .05, x1 - .05)]
    if porta is not None: s.caixa(M['pt'], (porta, .80, z + .02), (.78, 1.60, .05)); [s.caixa(br, (porta + q * .43, .80, z + .03), (.10, 1.66, .08)) for q in (-1, 1)]; s.caixa(br, (porta, 1.66, z + .03), (.98, .11, .10)); s.caixa(M['nv'], (porta, .05, z + .30), (1.1, .10, .5))
    for j in jans: s.caixa(M['jl'], (j, 1.18, z + .015), (.56, .70, .03)); [s.caixa(br, (j + q * .31, 1.18, z + .03), (.08, .80, .07)) for q in (-1, 1)]; [s.caixa(br, (j, y, z + .03), (.72, .08, .09)) for y in (.80, 1.56)]; s.caixa(M['nv'], (j, .86, z + .07), (.66, .06, .10)); s.caixa(br, (j, 1.18, z + .035), (.035, .7, .03)); s.caixa(br, (j, 1.18, z + .035), (.56, .035, .03))
    telhado(s, M['tl'], x0, x1, z - prof, z, h, 1.15, .28, 'x', .5); telhado(s, M['nv'], x0 - .03, x1 + .03, z - prof - .02, z + .02, h + .085, 1.15, .30, 'x', .5)
    for xx, sg in ((x0, -1), (x1, 1)): zm = z - prof / 2; p = np.array([[xx, h, z - prof], [xx, h, z], [xx, h + 1.15, zm]]); s.poe((p, np.tile([sg, 0, 0], (3, 1)), np.array([[0, 1], [1, 1], [.5, .3]]), np.array([[0, 2, 1] if sg > 0 else [0, 1, 2]])), mt)
def neve(tema='suecia', seed=3):
    """vila coberta de neve: Suecia (casas vermelhas) ou Russia (torres de cebola)"""
    s = Cenario(); rus = tema == 'russia'; ceu(s, '#7fb2e2' if not rus else '#93a9cc', '#eef6fc' if not rus else '#e6e9f4', seed=21); M = dict(bco=s.cor('#fbfaf5'), nv=s.cor('#f8fcff', sombra=(.74, .79, .93)), pt=s.mat(porta_tex('#2f6f5a' if not rus else '#7a3f2a', painel=True, tabuas=2)), jl=s.cor('#ffd98a', semluz=1, emi=.15), tl=s.mat(tx_telha('#5a4a50')), ouro=s.cor('#f0bd3e', spec=1.6, specpow=34, sombra=(.55, .38, .25)), ferro=s.cor('#3a3238'))
    fl = lambda X, Z: .05 * np.sin(X * 1.1 + Z * .7) + .04 * np.sin(X * 2.3 - Z * 1.3) + .55 * np.clip((-Z - 3.0) / 8, 0, 1); s.chao(M['nv'], -30, 30, -26, 8, y=-.05, passo=.5, uvm=.2, ond=fl); cam = s.mat(tx_reboco('#dfe7f2', 512, 5, .1, rachas=0)); s.chao(cam, -12, 12, -.9, 2.2, y=.05, passo=.6, uvm=.3)
    cs = ('#b8322f', '#c8452f', '#a82f3a') if not rus else ('#d9a24a', '#6f93b8', '#8fae7a'); casa_neve(s, M, -6.2, -2.7, -3.0, 2.2, cs[0], 2, porta=-3.6, jans=(-5.3, -4.6)); casa_neve(s, M, 2.5, 6.4, -3.1, 2.3, cs[1], 5, porta=3.4, jans=(4.5, 5.5)); casa_neve(s, M, -11.5, -7.2, -3.4, 2.4, cs[2], 7, jans=(-10.4, -9.2, -8.1)); casa_neve(s, M, 7.4, 11.2, -3.6, 2.2, cs[0], 9, jans=(8.4, 9.8))
    if rus:
        pe = s.mat(tx_reboco('#f3ead8', 512, 3, .1, rachas=0)); X, Z = .1, -15.; E_ = .60; n0 = len(s.P); s.caixa(pe, (X, 1.9, Z), (4.6, 3.8, 3.2), uvm=.25)
        for dx, h, r_, c in ((0, 6.3, .86, '#2f8f7a'), (-1.75, 4.9, .60, '#2f62b8'), (1.75, 4.9, .60, '#c9403a'), (-.9, 4.4, .42, '#f0bd3e'), (.95, 4.4, .42, '#8a4fb8')):
            s.poe(K.torno([(r_ * .72, h), (r_ * .72, 3.4)], 20), pe, (X + dx, 0, Z + .4)); t = Tela2D(256, cor=c); [t.poli([(i / 8, 0), (i / 8 + .06, 0), (i / 8 + .26, 1), (i / 8 + .20, 1)], '#fff3d0', .85) for i in range(-3, 9)]; s.poe(K.torno([(.001, h + r_ * 2.35), (.05, h + r_ * 1.95), (.34 * r_, h + r_ * 1.45), (.92 * r_, h + r_ * .85), (r_, h + r_ * .50), (.72 * r_, h)], 24), s.mat(t.img(), spec=.4), (X + dx, 0, Z + .4)); s.caixa(M['ouro'], (X + dx, h + r_ * 2.55, Z + .4), (.045, .42, .045)); s.caixa(M['ouro'], (X + dx, h + r_ * 2.60, Z + .4), (.20, .045, .045))
        s.caixa(M['pt'], (X, 1.0, Z + 1.62), (.9, 1.7, .05)); [s.P.__setitem__(i, ((s.P[i] - [X, 0, Z]) * E_ + [X, .55, Z]).astype(np.float32)) for i in range(n0, len(s.P))]
    else:
        pe = s.mat(tx_madeira('#b8322f', 512, 9, 4)); X, Z = .3, -13.; E_ = .62; n0 = len(s.P); s.caixa(pe, (X, 1.7, Z - 1.5), (2.8, 3.0, 4.2), uvm=.3); telhado(s, M['nv'], X - 1.4, X + 1.4, Z - 3.6, Z + .6, 3.2, 1.3, .2, 'z', .4, tampa=pe); s.caixa(pe, (X, 2.6, Z + 1.0), (1.5, 5.0, 1.5), uvm=.3); s.poe(K.torno([(.001, 8.2), (.30, 6.6), (1.12, 5.1)], 4), M['tl'], (X, 0, Z + 1.0), rot=45); s.caixa(M['ouro'], (X, 8.4, Z + 1.0), (.06, .55, .06)); s.caixa(M['ouro'], (X, 8.48, Z + 1.0), (.28, .06, .06)); s.caixa(M['jl'], (X, 3.6, Z + 1.77), (.5, .8, .04)); s.caixa(M['pt'], (X, 1.0, Z + 1.77), (.8, 1.6, .05)); [s.caixa(M['bco'], (X + q * .74, 2.6, Z + 1.77), (.10, 5.0, .06)) for q in (-1, 1)]; [s.P.__setitem__(i, ((s.P[i] - [X, 0, Z]) * E_ + [X, .55, Z]).astype(np.float32)) for i in range(n0, len(s.P))]
    [pinheiro(s, x, z, h) for x, z, h in ((-1.9, -4.6, 2.5), (1.75, -5.0, 2.8), (-6.8, -5.6, 3.2), (6.9, -5.8, 3.3), (-2.2, -8.5, 3.6), (3.6, -9.0, 3.8), (-12.5, -4, 3.4), (12.4, -4.2, 3.2), (-5, -13, 4.2), (6, -14, 4.4))]
    for x, z, q in ((-2.05, -1.7, .30), (2.0, -1.9, .26)): s.poe(K.esfera((x, q * .8, z), q, 18), M['nv']); s.poe(K.esfera((x, q * 2.05, z), q * .70, 16), M['nv']); s.poe(K.esfera((x, q * 3.0, z), q * .48, 14), M['nv']); [s.poe(K.esfera((x + e * q * .16, q * 3.10, z + q * .42), .016, 8), M['ferro']) for e in (-1, 1)]; g = K.torno([(.001, .15), (.022, 0)], 8); s.poe(g, s.cor('#f08a2f'), (x, q * 2.98, z + q * .46), rx=90)
    return s.pronto(ao=.6)
def praia(seed=2):
    """praia na virada do ano: mar, predios acesos e morros"""
    s = Cenario(); ceu_noite(s, '#0a0f36', '#3b3f94', 150, 8, lua=None, horiz='#a05fa8'); ar = s.mat(tx_reboco('#ecd9ac', 1024, 4, .05, rachas=0)); s.chao(ar, -20, 20, -4.6, 8, passo=.5, uvm=.3, ond=lambda X, Z: .03 * np.sin(X * 1.7 + Z) + .02 * np.sin(X * 3.1 - Z * 2.2)); s.chao(s.cor('#25468f', spec=.9, specpow=36), -46, 46, -44, -4.4, y=-.06, passo=2.5); es = s.cor('#eaf6ff', sombra=(.8, .84, .95)); s.poe(K.grade(np.array([[[x, .012, z + .22 * math.sin(x * .9) + .10 * math.sin(x * 2.3)] for x in np.linspace(-20, 20, 90)] for z in (-4.62, -4.30)]), inv=False) if False else K.grade(np.array([[[x, .014, z + .22 * math.sin(x * .9) + .10 * math.sin(x * 2.3)] for x in np.linspace(-20, 20, 90)] for z in (-4.30, -4.62)])), es)
    if s.N[-1][:, 1].mean() < 0: s.T[-1] = s.T[-1][:, ::-1]; s.N[-1] *= -1
    mo = s.cor('#1c2358', sombra=(.8, .8, .9)); [s.poe(K.torno([(.001, h), (.35 * w, h * .93), (.72 * w, h * .6), (w, 0)], 28), mo, (x, -.2, z)) for x, z, w, h in ((-9.5, -34, 5.0, 8.4), (-15, -36, 8.0, 5.0), (12, -38, 11, 5.6), (3, -40, 10, 3.6))]; r = R(seed); pr = [s.cor(c, sombra=(.8, .78, .9)) for c in ('#39427e', '#444a8a', '#313a72')]; lz = [s.cor(c, semluz=1, emi=.6) for c in ('#ffe08a', '#ffd06a', '#fff3c8', '#9fd8ff')]
    for sg in (-1, 1):
        for k in range(9):
            x = sg * (6.2 + k * 1.75 + r.uniform(-.2, .2)); h = r.uniform(2.6, 5.4); z = -24 - r.uniform(0, 2); s.caixa(pr[r.randint(3)], (x, h / 2 - .1, z), (1.5, h, 1.2))
            for i in range(3):
                for j in range(int(h / .42)):
                    if r.rand() < .62: s.caixa(lz[r.choice([0, 0, 1, 2, 3])], (x - .48 + .48 * i, .25 + j * .42, z + .62), (.20, .20, .03))
    # quiosque com luzinhas e coqueiros
    [palmeira(s, x, z, h, k + 3) for k, (x, z, h) in enumerate(((-4.4, -3.4, 3.1), (4.7, -3.7, 3.4), (-7.4, -3.0, 2.9), (7.8, -3.2, 3.0)))]; fio = s.cor('#2a2a3a')
    for a, b in (((-4.1, 2.62, -3.3), (4.9, 2.72, -3.6)),):
        a, b = np.array(a), np.array(b); c = lambda t: a + (b - a) * t - [0, .52 * 4 * t * (1 - t), 0]; s.poe(K.tubo([c(t) for t in np.linspace(0, 1, 9)], .008, 5, 40), fio); [s.poe(K.esfera(c(t) - [0, .05, 0], .042, 10), lz[k % 3]) for k, t in enumerate(np.linspace(.03, .97, 25))]
    return s.pronto(ao=.45)
def terra_tex(n=1024, seed=5):
    a = ruido(n, 4, seed, 5); t = np.clip((a - .15) / .12, 0, 1)[..., None]; ag = cor_('#2f7fd0') * (1 + .05 * ruido(n, 3, seed + 2)[..., None]); te = cor_('#5fae4f') * (1 + .08 * ruido(n, 9, seed + 3)[..., None]); de = np.clip((ruido(n, 3, seed + 5) - .8) / .3, 0, 1)[..., None]; te = te * (1 - de) + cor_('#d9b56a') * de; c = ag * (1 - t) + te * t; v = np.abs(np.linspace(-1, 1, n))[:, None, None]; g = np.clip((v + .06 * ruido(n, 7, seed + 7)[..., None] - .84) / .03, 0, 1); c = c * (1 - g) + 250 * g; nv = np.clip((ruido(n, 5, seed + 9) - .95) / .18, 0, 1)[..., None] * .88; return rgba(c * (1 - nv) + 255 * nv)
def espaco(seed=4):
    """so o ceu do espaco; Sol e Terra sao desenhados quadro a quadro em extras"""
    s = Cenario(); n = 2048; r = R(seed); c = np.zeros((n // 2, n, 3), np.float32); c[:] = cor_('#0a0c2e'); q = ruido(1024, 3, seed, 4); q = np.hstack([q, q])[: n // 2, :n]; c += np.clip(q, 0, 2)[..., None] * np.array([34, 14, 58.]) + np.clip(np.roll(q, 300, 1), 0, 2)[..., None] * np.array([4, 22, 50.]); im = np.clip(c, 0, 255).astype(np.uint8).copy(); [cv2.circle(im, (r.randint(0, n), r.randint(0, n // 2)), int(r.choice([1, 1, 2, 2, 3])), tuple(float(v) for v in np.array([255, 248, 230]) * r.uniform(.5, 1)), -1, cv2.LINE_AA) for _ in range(900)]; im_ = rgba(im.astype(np.float32)); CRU.append(im_); mt = s.mat(im_, semluz=1, projeta=0); a = np.linspace(-np.pi, np.pi, 49); b = np.linspace(np.pi / 2 - .05, -np.pi / 2 + .05, 19); P = np.stack([np.stack([np.sin(a) * math.cos(x) * 46, np.full(49, math.sin(x) * 46), np.cos(a) * math.cos(x) * 46], 1) for x in b]); u, w = np.meshgrid(np.linspace(0, 1, 49), np.linspace(0, 1, 19)); s.poe(K.grade(P, uv=np.stack([u, w], -1), inv=True), mt); return s.pronto(ao=0)
def estudio(seed=3):
    """sala do tempo do Infinito_X: relogios, livros, ampulheta, calendario e o simbolo em neon"""
    import elenco as E
    s = Cenario(); M = mats_roma(s); az = s.mat(tx_reboco('#24336f', 1024, 4, .10, rachas=0), sombra=(.60, .56, .78)); s.chao(s.mat(tx_madeira('#8a5a3a', 512, 6, 5), spec=.25), -5, 5, -3.2, 6, passo=.4, uvm=.42); s.parede(az, (-5, -2.9), (5, -2.9), 3.8, uvm=.27); s.parede(az, (-5, 6), (-5, -2.9), 3.8, uvm=.27, passo=.8); s.parede(az, (5, -2.9), (5, 6), 3.8, uvm=.27, passo=.8); br = s.cor('#e9eefb'); s.caixa(br, (0, .08, -2.86), (10, .16, .06)); rp = s.cor('#1a2553', sombra=(.6, .56, .78)); [s.caixa(rp, (x, 1.9, -2.875), (.035, 3.7, .03)) for x in np.arange(-4.6, 4.7, .92)]
    # neon
    lg = E._logo(1024); h = lg.shape[0] / lg.shape[1]; W = 2.05; ne = s.mat(lg, semluz=1, emi=.55, corte=.35, dupla=1, projeta=0); P = np.array([[[-W / 2, W * h / 2, 0], [W / 2, W * h / 2, 0]], [[-W / 2, -W * h / 2, 0], [W / 2, -W * h / 2, 0]]]); s.poe(K.grade(P, uv=np.array([[[0, 0], [1, 0]], [[0, 1], [1, 1]]], float)), ne, (-.10, 2.02, -2.80)); gl = np.zeros((256, 512, 4), np.uint8); yy, xx = np.mgrid[0:256, 0:512]; gl[..., :3] = (70, 150, 255); gl[..., 3] = (np.exp(-(((xx - 256) / 170.) ** 2 + ((yy - 128) / 70.) ** 2) ** .9) * 95).astype(np.uint8); s.poe(K.grade(P * [1.7, 1.8, 1], uv=np.array([[[0, 0], [1, 0]], [[0, 1], [1, 1]]], float)), s.mat(gl, semluz=1, camada=1, projeta=0, dupla=1), (-.10, 2.02, -2.84))
    # estante com livros, ampulheta e globo
    md = s.mat(tx_madeira('#6b4028', 512, 3, 6, horiz=True)); livro = [s.cor(c) for c in ('#e2572f', '#2f8fd0', '#3fae7a', '#f0b83a', '#8a5fd0', '#e8e2d2')]; r = R(seed)
    for X in (-3.35, 3.35):
        s.caixa(md, (X, 1.25, -2.74), (1.9, 2.5, .05), uvm=.5); [s.caixa(md, (X + q * .95, 1.25, -2.58), (.07, 2.5, .40), uvm=.5) for q in (-1, 1)]; [s.caixa(md, (X, .05 + .61 * k, -2.58), (1.9, .06, .40), uvm=.5) for k in range(5)]
        for k in range(4):
            u = X - .86; lim = X + (.86 if (k + (X > 0)) % 2 else .10)
            while u < lim: w = r.uniform(.07, .13); hh = r.uniform(.34, .50); s.caixa(livro[r.randint(6)], (u + w / 2, .09 + .61 * k + hh / 2, -2.56), (w * .92, hh, .26), rz=0); u += w
    am = s.cor('#bfe6ff', cor=None) if False else s.cor('#cfeaff', spec=1.5, specpow=50); ou = M['ouro']; X, Y = -2.85, .70 if False else .69
    for (X, Y) in ((-2.95, .70), (3.72, 1.31)): s.poe(K.torno([(.13, .40), (.13, .37), (.02, .20), (.13, .03), (.13, 0)], 18), am, (X, Y, -2.55)); s.poe(K.torno([(.10, .12), (.12, .035), (.001, .034)], 18), s.cor('#f0c04a'), (X, Y, -2.55)); [s.poe(K.torno([(.001, y + .025), (.16, y + .025), (.16, y), (.001, y)], 20), ou, (X, Y, -2.55)) for y in (-.02, .39)]
    s.poe(K.esfera((-2.90, 2.05, -2.55), .21, 20), s.mat(terra_tex(256))); s.poe(K.tubo([(-2.90, 1.92 - .10, -2.55), (-2.90, 1.88, -2.55)], .02, 8, 3), ou)
    # relogio redondo grande e calendario de parede
    t = Tela2D(512, cor='#fbf6e8'); t.circ(.5, .5, .5, '#e9b740'); t.circ(.5, .5, .455, '#fbf6e8')
    for k in range(12): a = math.radians(30 * k); t.c.save(); t.c.translate(.5, .5); t.c.rotate(a); t.ret(-.012, -.43, .024, .085 if k % 3 == 0 else .05, '#2a2f55'); t.c.restore()
    for a, L, w in ((-32, .24, .030), (42, .34, .020)): t.c.save(); t.c.translate(.5, .5); t.c.rotate(math.radians(a)); t.ret(-w / 2, -L, w, L + .05, '#2a2f55'); t.c.restore()
    t.circ(.5, .5, .03, '#d9403a'); s.poe(K.grade(np.array([[[-.46, .46, 0], [.46, .46, 0]], [[-.46, -.46, 0], [.46, -.46, 0]]]), uv=np.array([[[0, 0], [1, 0]], [[0, 1], [1, 1]]], float)), s.mat(_redondo(t.img()), corte=.5, dupla=1, projeta=0), (1.80, 1.30, -2.82)); tp = Tela2D(512, cor='#2f62b8'); tp.circ(.5, .5, .46, '#f2f6ff'); tp.circ(.5, .5, .40, '#2f62b8'); tp.circ(.5, .5, .20, '#35c4ff'); s.poe(K.torno([(.001, 0.002), (1.45, 0.0)], 48), s.mat(_tapete(), sombra=(.6, .55, .72)), (0, .012, .15)); uv, p = s.UV[-1], s.P[-1]; uv[:, 0] = p[:, 0] / 2.9 + .5; uv[:, 1] = (p[:, 2] - .15) / 2.9 + .5
    pl = s.cor('#3fae6a', dupla=1, sombra=(.5, .55, .66)); vs = s.cor('#f4f1ea'); X, Z = -1.95, -2.35; s.poe(K.torno([(.17, .34), (.19, .33), (.13, 0)], 18), vs, (X, 0, Z)); r = R(6)
    for k in range(9): a = k * .698 + r.uniform(-.2, .2); L = r.uniform(.42, .62); d = np.array([math.cos(a), 0, math.sin(a)]); c = np.array([X, .32, Z]); s.poe(K.mecha([c, c + d * L * .35 + [0, L * .7, 0], c + d * L * .8 + [0, L * .95, 0], c + d * L * 1.05 + [0, L * .72, 0]], .16, .012, 9, perfil=lambda q: np.sin(np.pi * np.clip(q * .95 + .05, 0, 1)) ** .7, normal=(0, 1, 0))[:4], pl)
    return s.pronto(ao=.75)
def _redondo(im):
    h = im.shape[0]; yy, xx = np.mgrid[0:h, 0:h]; im = im.copy(); im[..., 3] = np.where(np.hypot(xx - h / 2, yy - h / 2) < h * .495, 255, 0); return im
def _tapete(n=1024):
    t = Tela2D(n, cor='#1c2a66'); t.circ(.5, .5, .50, '#1c2a66'); t.circ(.5, .5, .47, '#35c4ff'); t.circ(.5, .5, .45, '#2645b8'); t.circ(.5, .5, .30, '#35c4ff'); t.circ(.5, .5, .285, '#1c2a66')
    for k in range(12): a = math.radians(30 * k); t.circ(.5 + math.sin(a) * .375, .5 - math.cos(a) * .375, .020 if k % 3 else .034, '#f2f6ff')
    return Pt.tecido(t.img(), None, .08, 3)
