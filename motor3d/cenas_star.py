"""Cenarios e objetos do video da Starship no traco de anime: rua do Nordeste na noite de 21/12, pista a beira-mar, restaurante, compartimento de carga."""
import math, numpy as np, cv2
import motor as m, costura as K, pintura as Pt, cenas3d as S3, cenas_ano3d as S, palco as P
from cenario import *
from cenas3d import R, Cenario, ceu, casa_colonial, janela_tex, porta_tex
from cenas_ano3d import ceu_noite, estrelas, palmeira
from pintura import Tela2D
lin = lambda c: (*m.lin(c), 1)
def _cs(s, lista): return [s.cor(c, semluz=1, emi=.8, projeta=0) for c in lista]
def rua_natal(seed=4, sem=(), luzinhas=True):
    """a rua colonial de noite: janelas acesas, lampioes, pisca-pisca de Natal e muito ceu"""
    s = Cenario(); s.balanco = []; ceu_noite(s, '#060b2a', '#1d2f78', 520, 11, lua=None, horiz='#4a4a9a'); jl = janela_tex('vidro', '#f4efe4').copy(); g = jl[..., :3].astype(np.float32); lum = g.mean(2, keepdims=True); az = (g[..., 2:3] > g[..., :1] + 8); jl[..., :3] = np.where(az, np.clip(np.array([255, 208, 112.]) * (.62 + .55 * lum / 255), 0, 255), g).astype(np.uint8)
    M = dict(branco=s.cor('#cfd2e6'), jan=s.mat(jl, sombra=(.95, .92, .85), emi=.35), pedra=s.mat(tx_pedras(k=8, seed=6, tons=('#a9a294', '#97917f'), junta='#655f52')), telha=s.mat(tx_telha('#c0603c')), ferro=s.cor('#25262c', spec=.6))
    s.chao(s.mat(tx_pedras(k=13, kx=13, tijolo=True, jit=.20, tons=('#a29b8f', '#8d877d', '#b3ab9c', '#98948b'), junta='#857b69', junta_w=.007, seed=3, relevo=2.6)), -12, 12, -1.9, 9, passo=.28, uvm=.42); cal = s.mat(tx_pedras(k=5, jit=.12, tijolo=True, tons=('#cfc7b6', '#c2baa9', '#d8d0c0'), junta='#8a8272', junta_w=.006, seed=12, relevo=2.)); s.chao(cal, -12, 12, -2.75, -1.95, y=.11, passo=.3, uvm=.7); s.caixa(s.cor('#b9b1a1'), (0, .055, -1.92), (24, .115, .09))
    cs = [('#f2b63c', '#1f6f8f'), ('#e8697c', '#2f7d57'), ('#56b4c9', '#c4532f'), ('#f3e3b0', '#2b5fa8'), ('#8fc26a', '#7a3f8f'), ('#f08a4b', '#1f7f86')]; xs = [-11.5, -8.0, -4.55, -1.15, 2.35, 5.85, 9.4]
    for i in range(6): a, b = xs[i], xs[i + 1]; sob = i in (1, 4); casa_colonial(s, M, a, b, -2.75, 3.3 if sob else (2.35 + .12 * (i % 3)), cs[i][0], a + (.72 if i % 2 else (b - a) - .72), [a + 1.75, a + 2.72] if i % 2 else [a + .72, a + 1.70], seed=i + 3, sobrado=False, portacor=cs[i][1])
    for x in (-4.75, 2.15): s.poe(K.torno([(.018, 2.05), (.022, 1.6), (.026, .5), (.05, .42), (.045, .30), (.085, .10), (.095, 0)], 14), M['ferro'], (x, .11, -2.12)); s.poe(K.torno([(.001, 2.52), (.05, 2.46), (.125, 2.40), (.13, 2.38), (.10, 2.10), (.06, 2.05)], 6), s.cor('#ffe9b0', semluz=1, emi=1.0), (x, .11, -2.12)); s.poe(K.torno([(.001, 2.62), (.03, 2.56), (.15, 2.41), (.14, 2.39)], 6), M['ferro'], (x, .11, -2.12))
    if luzinhas:
        fio = s.cor('#1a1a2a'); lz = _cs(s, ('#ff4d5e', '#ffd23c', '#4dff8a', '#4db8ff', '#ff8af0'))
        for (a, b, n) in (((-4.7, 2.45, -2.2), (2.1, 2.45, -2.2), 26), ((-11.4, 2.5, -2.45), (-4.75, 2.5, -2.2), 24), ((2.2, 2.5, -2.2), (9.4, 2.4, -2.45), 26)):
            a, b = np.array(a, float), np.array(b, float); c = lambda t: a + (b - a) * t - [0, .34 * 4 * t * (1 - t), 0]; s.poe(K.tubo([c(t) for t in np.linspace(0, 1, 9)], .006, 5, 40), fio); [s.poe(K.esfera(c(t) - [0, .035, 0], .032, 8), lz[k % 5]) for k, t in enumerate(np.linspace(.03, .97, n))]
    k = dict(corte=.42, dupla=1, sombra=(.62, .60, .66), recebe=.8); fs = [s.mat(tufo_tex(i, flor=f), **k) for i, f in ((1, ['#ff5c8a', '#ffd1df']), (2, ['#ffb02e', '#fff0a8']))]; bar = s.mat(tx_reboco('#c56a42', 256, 3, .3)); r = R(3)
    for x in [v for v in (-7.2, -3.7, 3.1, 6.7) if v not in sem]: s.poe(K.torno([(.17, .34), (.19, .32), (.17, .29), (.12, 0)], 16), bar, (x, .11, -2.45)); [s.cartao(fs[r.randint(2)], (x + r.uniform(-.06, .06), .38, -2.45 + r.uniform(-.05, .05)), .42, .42, a) for a in (0, 60, 120)]
    return s.pronto(ao=.6)
def terreiro(seed=2):
    """so ceu e chao escuro com morros: para olhar para cima"""
    s = Cenario(); ceu_noite(s, '#050925', '#1a2a6e', 640, 14, lua=None, horiz='#3f4490'); s.chao(s.cor('#2a2a40'), -30, 30, -30, 8, passo=2.); mo = s.cor('#0d1233', sombra=(.8, .8, .9)); [s.poe(K.torno([(.001, h), (.35 * w, h * .93), (.72 * w, h * .6), (w, 0)], 28), mo, (x, -.2, z)) for x, z, w, h in ((-13, -34, 9, 3.4), (-2, -38, 10, 2.4), (11, -35, 10, 3.9))]; lz = _cs(s, ('#ffd98a', '#ffeec0')); r = R(seed); [s.caixa(lz[r.randint(2)], (r.uniform(-16, 16), r.uniform(.2, .8), -24 - r.uniform(0, 3)), (.10, .10, .02)) for _ in range(60)]; return s.pronto(ao=0)
def pista(seed=3):
    """fim da pista, na beira do mar, com Lisboa colorida no fundo"""
    s = Cenario(); ceu(s, '#4aa3ea', '#dff2fc', seed=21); asf = s.mat(tx_reboco('#5d6270', 1024, 4, .22, rachas=2)); s.chao(asf, -14, 2.2, -2.6, 9, passo=.4, uvm=.35); br = s.cor('#f4f4f0'); am = s.cor('#ffc928'); [s.caixa(br, (x, .006, .55), (1.0, .012, .13)) for x in np.arange(-12, 1.0, 1.9)]; s.caixa(am, (0 - 5.9, .006, 2.6), (16.2, .012, .07)); s.caixa(am, (-5.9, .006, -1.75), (16.2, .012, .07)); s.caixa(s.mat(tx_pedras(k=8, seed=6, tons=('#b9b2a4', '#a7a18f'), junta='#756f62')), (2.32, -.62, 3.2), (.30, 1.30, 11.6), uvm=.6); [s.caixa(am if k % 2 else s.cor('#2a2d3a'), (2.32, .07, -2.4 + .5 * k), (.32, .12, .5)) for k in range(22)]
    s.chao(s.cor('#2f9ed0', spec=.9, specpow=36), -46, 46, -44, 12, y=-1.0, passo=2.5); r = R(seed); cs = [s.cor(c) for c in ('#f6e3b8', '#f2b48c', '#f7f0e2', '#e9a0a0', '#bcd7e8', '#f0cf6a')]; tl = s.cor('#c9573a'); jn = s.cor('#4a5a78'); mo = s.cor('#7fb06a', sombra=(.68, .72, .82)); [s.poe(K.torno([(.001, h), (.35 * w, h * .93), (.72 * w, h * .6), (w, 0)], 28), mo, (x, -1.1, z)) for x, z, w, h in ((-9, -27, 11, 3.6), (8, -29, 13, 4.6))]
    for k in range(46):
        x = r.uniform(-17, 19); z = -20 - r.uniform(0, 5); base = -.9 + max(0, 3.0 - .22 * abs(x + 6 if x < 0 else x - 8)) * (-(z + 20) / 5.) * .9; w, h = r.uniform(.9, 1.5), r.uniform(.9, 1.7); s.caixa(cs[r.randint(6)], (x, base + h / 2, z), (w, h, .9)); s.poe(K.torno([(.001, .34), (.74 * w, 0)], 4), tl, (x, base + h, z), rot=45, esc=(1, 1, .8)); [s.caixa(jn, (x + q * w * .27, base + h * .60, z + .46), (.16, .24, .02)) for q in (-1, 1)]
    return s.pronto(ao=.5)
def aviao(cor='#2f6fe0', nome='INFINITO AIR', vira=False):
    """aviaozinho de passageiros, redondinho (3,3 m), virado para +x"""
    import palco as P; W = 2048; t = Tela2D(W, 1024, cor='#fbfcff'); t.c.identity_matrix(); t.c.scale(W, W); hh = .5; t.ret(0, .285, 1, .030, cor); t.ret(0, .322, 1, .010, '#ffb52e')
    for lado in (0, 1):
        for k in range(9): x = (.30 + .052 * k); xx = x; y0 = .25 * hh * 2 - .0 ; yy = (.165 if lado == 0 else .165)
    # u = ao longo do corpo, v = em volta (0 em cima). janelas em v = .22 e .78
    t2 = Tela2D(W, 1024, cor='#fbfcff'); c = t2.c; c.identity_matrix(); c.scale(W, 1024)
    for v in (.33, .67): t2.ret(0, v - .035, 1, .070, cor); t2.ret(0, v + (.045 if v > .5 else -.060), 1, .015, '#ffb52e')
    for v in (.225, .775):
        for k in range(10): x = .27 + .052 * k; t2.ret(x, v - .034, .022, .068, '#24406e'); t2.ret(x + .003, v - .028, .007, .024, '#9fd4ff')
    for v in (.20, .80): t2.ret(.845, v - .05, .05, .10, '#24406e')
    im = t2.img(); mt = [m.material(m.textura(Pt.pincel(im, 4, 2) if Pt.ANIME else im), (1, 1, 1, 1), sombra=(.66, .66, .80), rim=.4, cont=.0022, contcor=(.12, .14, .26)), m.material(-1, lin(cor), sombra=(.60, .58, .76), rim=.4, cont=.0022, contcor=(.12, .14, .26), dupla=1), m.material(-1, lin('#e6e9f2'), sombra=(.62, .60, .74), rim=.4, cont=.0022, contcor=(.12, .14, .26), dupla=1), m.material(-1, lin('#2a2d3a'), sombra=(.6, .55, .7), cont=.0016, contcor=(.1, .1, .16), dupla=1), m.material(-1, lin('#ffb52e'), sombra=(.66, .52, .5), cont=.0016, contcor=(.3, .2, .1), dupla=1)]
    L = 3.3; xs = np.linspace(0, 1, 34); r0 = .43; rr = r0 * np.clip(np.where(xs < .30, .12 + .88 * np.sin(np.clip(xs / .30, 0, 1) * np.pi / 2) ** .85, np.where(xs > .84, np.sqrt(np.clip(1 - ((xs - .84) / .16) ** 2, 0, 1)), 1.)), .004, 1); yc = np.where(xs < .30, .17 * (1 - xs / .30) ** 1.5, 0); n = 36; a = np.linspace(0, 2 * np.pi, n + 1); Pp = np.stack([np.stack([np.full(n + 1, (x - .5) * L), y + np.cos(a) * r, np.sin(a) * r], 1) for x, r, y in zip(xs, rr, yc)]); uv = np.stack(np.meshgrid(xs, np.linspace(0, 1, n + 1), indexing='ij'), -1); g = K.grade(Pp, uv=uv); ce = Pp.mean((0, 1))
    if ((g[1] * (g[0] - ce)).sum(1)).mean() < 0: g = K.grade(Pp, uv=uv, inv=True)
    lt = [P.lote(g, mt[0])]
    def ch(pts, mat, e=.035): # chapa grossa de contorno 3D plano
        p = np.array(pts, float); nn = np.cross(p[1] - p[0], p[2] - p[0]); nn /= np.linalg.norm(nn); A, B = p + nn * e, p - nn * e; k = len(p); V, N, T_ = [], [], []
        for q, sg in ((A, 1), (B, -1)): b = len(V); V += list(q); N += [nn * sg] * k; T_ += [[b, b + i, b + i + 1] for i in range(1, k - 1)]
        for i in range(k): j = (i + 1) % k; b = len(V); V += [A[i], A[j], B[j], B[i]]; f = np.cross(A[j] - A[i], nn); f = f / max(np.linalg.norm(f), 1e-9); N += [f] * 4; T_ += [[b, b + 1, b + 2], [b, b + 2, b + 3]]
        return P.lote((np.array(V), np.array(N), np.zeros((len(V), 2)), np.array(T_)), mat)
    for sg in (-1, 1): lt += [ch([(.42, -.16, sg * .30), (-.28, -.16, sg * .30), (-.72, -.05, sg * 1.55), (-.42, -.05, sg * 1.55)], mt[2]), ch([(-1.22, .12, sg * .10), (-1.56, .14, sg * .10), (-1.70, .20, sg * .62), (-1.52, .20, sg * .62)], mt[2], .025)]; e = K.torno([(.001, .30), (.08, .29), (.125, .20), (.135, .05), (.12, -.12), (.07, -.20)], 18); q = e[0] @ np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]]); nq = e[1] @ np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]]); lt.append(P.lote((q * [1.0, 1, 1] + [-.02, -.30, sg * .82], nq, e[2], e[3]), mt[1]))
    lt += [ch([(-1.05, .34, 0), (-1.62, .30, 0), (-1.78, 1.02, 0), (-1.46, 1.02, 0)], mt[1], .03)]
    for x, z in ((1.08, 0), (-.25, .30), (-.25, -.30)): e = K.esfera((x, -.58, z), .10, 14, (1, 1, .55)); lt += [P.lote(e, mt[3]), P.lote(K.tubo([(x, -.52, z), (x, -.34, z)], .022, 8, 3), mt[2])]
    return m.junta(lt)
def mexe(l, pos=(0, 0, 0), rx=0., ry=0., rz=0., esc=1.):
    """copia de um lote no lugar pedido"""
    M_ = np.eye(3)
    for an, ax in ((rz, 2), (rx, 0), (ry, 1)): c, q = math.cos(math.radians(an)), math.sin(math.radians(an)); R_ = {0: [[1, 0, 0], [0, c, -q], [0, q, c]], 1: [[c, 0, q], [0, 1, 0], [-q, 0, c]], 2: [[c, -q, 0], [q, c, 0], [0, 0, 1]]}[ax]; M_ = np.array(R_) @ M_
    return dict(l, p=(l['p'] * esc @ M_.T + np.asarray(pos)).astype(np.float32), n=(l['n'] @ M_.T).astype(np.float32), mats=[type(x).from_buffer_copy(x) for x in l['mats']])
_mc = lambda c, **k: m.material(-1, lin(c), **{**dict(sombra=(.60, .55, .70), rim=.5, cont=.0016, contcor=(.12, .10, .18)), **k})
def mini_nave(rosto=False, corte=.5):
    """Starship de brinquedo (altura 1): barriga preta para +z"""
    a = np.linspace(0, 2 * np.pi, 33); hs = np.array([0, .02, .25, .5, .70, .78, .86, .93, .975, 1.]); r = .5 * .30 * np.array([1, 1, 1, 1, 1, .95, .80, .55, .28, .01]); Pp = np.stack([np.stack([np.sin(a) * q, np.full(33, h), np.cos(a) * q], 1) for h, q in zip(hs, r)]); g = K.grade(Pp); g = K.grade(Pp, inv=True) if (g[1] * (g[0] - [0, .5, 0])).sum(1).mean() < 0 else g; ce = g[0][g[3]].mean(1); sg_ = np.floor((np.arctan2(ce[:, 0], ce[:, 2]) % (2 * np.pi)) / (2 * np.pi / 32)).astype(int); fr = (sg_ < 8) | (sg_ >= 24); me = [_mc('#cfd6e2', spec=1.4, specpow=40), _mc('#23252d'), _mc('#33363f')]; l = [P.lote((g[0], g[1], g[2], g[3][~fr]), me[0]), P.lote((g[0], g[1], g[2], g[3][fr]), me[1])]
    for sg in (-1, 1): l += [_ch([(sg * .145, .02, 0), (sg * .145, .27, 0), (sg * .19, .25, 0), (sg * .275, .13, 0), (sg * .275, .02, 0)], me[2], .012), _ch([(sg * .120, .75, 0), (sg * .088, .87, 0), (sg * .115, .87, 0), (sg * .185, .80, 0), (sg * .180, .75, 0)], me[2], .010)]
    l.append(P.lote(K.torno([(.05, .0), (.075, -.045), (.001, -.045)], 14), _mc('#4a4038'))); return m.junta(l)
def mini_sh():
    """Super Heavy de brinquedo (altura 1,38, na mesma escala da mini_nave)"""
    H_ = 1.38; me = [_mc('#c6ccd8', spec=1.4, specpow=40), _mc('#4a4d57'), _mc('#33363f')]; l = [P.lote(K.torno([(.001, H_), (.13, H_), (.15, H_ - .012), (.15, H_ - .04), (.15, .02), (.15, 0), (.001, 0)], 32), me[0]), P.lote(K.torno([(.152, H_ - .035), (.152, H_ - .075)], 32), me[2]), P.lote(K.torno([(.152, .20), (.152, .0)], 32), me[1])]
    for an in (0, 90, 180, 270): c, q = math.cos(math.radians(an + 45)), math.sin(math.radians(an + 45)); l.append(_ch([(c * .15 - q * .05, H_ - .15, q * .15 + c * .05), (c * .15 + q * .05, H_ - .15, q * .15 - c * .05), (c * .25 + q * .05, H_ - .15, q * .25 - c * .05), (c * .25 - q * .05, H_ - .15, q * .25 + c * .05)], me[2], .012))
    l.append(P.lote(K.torno([(.13, .0), (.12, -.03), (.001, -.03)], 20), _mc('#3a302a'))); return m.junta(l)
def _ch(pts, mat, e=.035):
    p = np.array(pts, float); nn = np.cross(p[1] - p[0], p[2] - p[0]); nn /= np.linalg.norm(nn); A, B = p + nn * e, p - nn * e; k = len(p); V, N, T_ = [], [], []
    for q, sg in ((A, 1), (B, -1)): b = len(V); V += list(q); N += [nn * sg] * k; T_ += [[b, b + i, b + i + 1] for i in range(1, k - 1)]
    for i in range(k): j = (i + 1) % k; b = len(V); V += [A[i], A[j], B[j], B[i]]; f = np.cross(A[j] - A[i], nn); f = f / max(np.linalg.norm(f), 1e-9); N += [f] * 4; T_ += [[b, b + 1, b + 2], [b, b + 2, b + 3]]
    mat = type(mat).from_buffer_copy(mat); mat.dupla = 1; return P.lote((np.array(V), np.array(N), np.zeros((len(V), 2)), np.array(T_)), mat)
def celular(larg=.092, alt=.175):
    """celular com a tela acesa mostrando a luz no ceu; a tela fica virada para -z (para quem filma)"""
    t = Tela2D(256, 480, cor='#0b1440'); c = t.c; c.identity_matrix(); c.scale(256, 256); t.grad(0, 0, 1, 1.875, '#0a1030', '#26357f'); r = R(4); [t.circ(r.uniform(0, 1), r.uniform(0, 1.4), .008, '#fff6d8') for _ in range(26)]; [t.poli([(.42, .62), (.42 + .62 * math.cos(a0), .62 + .62 * math.sin(a0)), (.42 + .62 * math.cos(a0 + .25), .62 + .62 * math.sin(a0 + .25))], '#cfe6ff', .30) for a0 in np.arange(-.55, .75, .13)]; t.circ(.42, .62, .045, '#ffffff'); t.ret(0, 1.50, 1, .375, '#10142a'); t.circ(.5, 1.69, .10, '#ffffff'); t.circ(.5, 1.69, .075, '#e0303a'); t.circ(.10, .11, .035, '#ff3b46')
    pr = _mc('#1b1d26'); tl = m.material(m.textura(t.img()), (1, 1, 1, 1), semluz=1, emi=.35, cont=0, dupla=1, projeta=0); g = K.caixa((0, 0, 0), (larg, alt, .014)); e = np.array([[[larg * .46, alt * .47, -.0085], [-larg * .46, alt * .47, -.0085]], [[larg * .46, -alt * .47, -.0085], [-larg * .46, -alt * .47, -.0085]]]); q = K.grade(e, uv=np.array([[[0, 0], [1, 0]], [[0, 1], [1, 1]]], float)); return m.junta([P.lote(g, pr), P.lote((q[0], np.tile([0, 0, -1.], (4, 1)), q[2], q[3]), tl)])
def banana():
    """banana de pelucia sorridente (uns 60 cm), com costura"""
    a = np.linspace(-1.05, 1.05, 27); C_ = np.stack([np.sin(a) * .36, .30 - np.cos(a) * .36, 0 * a], 1); r = lambda q: .105 * np.clip(np.sin(np.pi * np.clip(q * .94 + .03, 0, 1)) ** .42, .18, 1); am = _mc('#ffd52e', sombra=(.86, .66, .44), rim=.7); mr = _mc('#6b4a24'); l = [P.lote(K.tubo(C_, r, 22, 60), am)]; pt = m.material(-1, lin('#d9a514'), semluz=1, cont=0)
    for sg in (-1, 1):
        L_ = np.stack([np.sin(a) * (.36), .30 - np.cos(a) * .36, 0 * a], 1); off = np.stack([np.array([math.sin(x) * -.0, 0, 0]) for x in a]); ks = np.array([r((i) / 26.) for i in range(27)]); nn = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); Q_ = L_ + nn * (ks * .55)[:, None] + np.array([0, 0, 1.]) * (ks * .84)[:, None] if sg > 0 else L_ - nn * (ks * .62)[:, None] + np.array([0, 0, 1.]) * (ks * .80)[:, None]; l.append(P.lote(K.tubo(Q_[2:-2], .0035, 5, 60), pt))
    l += [P.lote(K.esfera(C_[0], .036, 12), mr), P.lote(K.tubo([C_[-1], C_[-1] + np.array([.030, .055, 0])], .030, 10, 4), mr)]; pz = .108; pr = m.material(-1, lin('#2a1c14'), semluz=1, cont=0); rs = m.material(-1, lin('#ff9a7a'), semluz=1, cont=0)
    for sg in (-1, 1): l += [P.lote(K.esfera((sg * .050, -.025, pz - .008), .0165, 12, (.8, 1.2, .35)), pr), P.lote(K.esfera((sg * .092, -.052, pz - .020), .016, 10, (1.2, .7, .3)), rs)]
    b = np.linspace(-1, 1, 9); l.append(P.lote(K.tubo(np.stack([b * .024, -.052 - .014 * (1 - b ** 2), np.full(9, pz)], 1), .0042, 6, 18), pr)); return m.junta(l)
def _painel_tex(cor='#98a4bb', risco='#66728a'):
    """chapa lisa com paineis e rebites"""
    t = Tela2D(1024, cor=cor); r = R(4)
    for i in range(4):
        for j in range(4): x, y = i / 4, j / 4; t.ret(x, y, .25, .25, '#ffffff' if r.rand() < .5 else '#2a3350', r.uniform(.02, .09)); t.poli([(x + .012, y + .012), (x + .238, y + .012), (x + .238, y + .238), (x + .012, y + .238)], '#ffffff', 0., borda=risco, w=.004); [t.circ(x + a, y + b, .0045, risco) for a in (.030, .220) for b in (.030, .125, .220)]
    for i in range(5): t.ret(0, i / 4 - .003, 1, .006, risco); t.ret(i / 4 - .003, 0, .006, 1, risco)
    return t.img()
def compartimento(seed=2):
    """compartimento de carga redondo da nave, com luzes em volta"""
    s = Cenario(); ac = s.mat(_painel_tex()); n = 48; a = np.linspace(-np.pi * .96, np.pi * .96, n + 1); ys = np.linspace(-1.2, 5.2, 9); Pp = np.stack([np.stack([np.sin(a) * 4.5, np.full(n + 1, y), -np.cos(a) * 4.5], 1) for y in ys]); g = K.grade(Pp, uv=np.stack(np.meshgrid(np.linspace(0, 6, n + 1), np.linspace(0, 1.6, 9)), -1)); g = K.grade(Pp, uv=np.stack(np.meshgrid(np.linspace(0, 6, n + 1), np.linspace(0, 1.6, 9)), -1), inv=True) if (g[1] * g[0] * [1, 0, 1]).sum(1).mean() > 0 else g; s.poe(g, ac); nv = s.cor('#6b768c'); lz = s.cor('#dff3ff', semluz=1, emi=.9)
    for y in (-.2, 1.2, 2.6, 4.0): s.poe(K.tubo(np.stack([np.sin(a) * 4.42, np.full(n + 1, y), -np.cos(a) * 4.42], 1), .055, 8, 90), nv)
    for y in (.5, 3.3): [s.caixa(lz, (math.sin(b) * 4.36, y, -math.cos(b) * 4.36), (.55, .07, .05), rot=-math.degrees(b)) for b in np.linspace(-1.25, 1.25, 7)]
    s.chao(s.mat(_painel_tex('#7f8aa2', '#5a657d')), -4.4, 4.4, -4.4, 5, y=-1.2, passo=.5, uvm=.3); jv = s.cor('#0a1030', semluz=1); s.poe(K.torno([(.001, 0), (.42, 0)], 32), jv, (0, 1.9, -4.36), rx=90); s.poe(K.tubo(np.stack([np.cos(np.linspace(0, 2 * np.pi, 33)) * .46, 1.9 + np.sin(np.linspace(0, 2 * np.pi, 33)) * .46, np.full(33, -4.33)], 1), .06, 8, 60), nv); return s.pronto(ao=.5)
def restaurante(seed=3):
    """restaurante pequeno e lotado de domingo"""
    s = Cenario(); s.chao(s.mat(tx_xadrez('#f4e6c8', '#c9563c', 1024, 6)), -5, 5, -3.0, 6, passo=.4, uvm=.30); pr = s.mat(tx_reboco('#f0d9a8', 1024, 3, .04, rachas=0)); s.parede(pr, (-5, -2.7), (5, -2.7), 3.4, uvm=.3); s.parede(pr, (-5, 6), (-5, -2.7), 3.4, uvm=.3, passo=.8); s.parede(pr, (5, -2.7), (5, 6), 3.4, uvm=.3, passo=.8); md = s.mat(tx_madeira('#8a5230', 512, 2, 4, horiz=True)); s.caixa(md, (0, .45, -2.66), (10, .9, .06), uvm=.5); s.caixa(md, (0, .93, -2.63), (10, .06, .10), uvm=.5)
    t = Tela2D(512, 320, cor='#1f3a2e'); t.c.identity_matrix(); t.c.scale(512, 512); [t.ret(.07, .20 + .10 * k, .55 - .10 * (k % 2), .018, '#f4f0e0', .8) for k in range(4)]; [t.ret(.78, .20 + .10 * k, .13, .018, '#ffd23c', .9) for k in range(4)]; t.ret(.25, .06, .5, .04, '#ffffff'); s.caixa(md, (-1.55, 2.05, -2.66), (1.66, 1.10, .04), uvm=.5); s.poe(K.grade(np.array([[[-.76, .48, 0], [.76, .48, 0]], [[-.76, -.48, 0], [.76, -.48, 0]]]), uv=np.array([[[0, 0], [1, 0]], [[0, 1], [1, 1]]], float)), s.mat(t.img(), semluz=0), (-1.55, 2.05, -2.63)); lz = s.cor('#ffe9b0', semluz=1, emi=.6); vm = s.cor('#d9402f'); fi = s.cor('#2a2a30')
    for x in (-2.7, 0, 2.7): s.poe(K.tubo([(x, 3.4, -.9), (x, 2.75, -.9)], .008, 5, 3), fi); s.poe(K.torno([(.02, .24), (.10, .20), (.26, .02), (.25, 0)], 20), vm, (x, 2.52, -.9)); s.poe(K.esfera((x, 2.52, -.9), .07, 10), lz)
    def mesa(x, z): s.poe(K.torno([(.001, .62), (.50, .62), (.52, .605), (.50, .59), (.05, .585), (.045, .08), (.24, .03), (.26, 0)], 28), s.cor('#fbf4e6'), (x, 0, z)); s.poe(K.torno([(.505, .626), (.60, .40)], 28), s.cor('#e2574a', dupla=1), (x, 0, z))
    def cad(x, z, ro): 
        c, q = math.cos(math.radians(ro)), math.sin(math.radians(ro)); f = lambda u, w: (x + c * u + q * w, z - q * u + c * w)
        for u, w in ((-.17, -.17), (.17, -.17), (-.17, .17), (.17, .17)): X, Z = f(u, w); s.caixa(md, (X, .20, Z), (.045, .40, .045), rot=ro)
        X, Z = f(0, 0); s.caixa(md, (X, .41, Z), (.42, .045, .42), rot=ro); X, Z = f(0, -.19); s.caixa(md, (X, .68, Z), (.42, .50, .04), rot=ro)
    mesa(-2.9, -1.3); cad(-3.5, -1.5, 60); cad(-2.2, -1.7, -40); mesa(.35, -.55); cad(.35, -1.28, 0); s.mesa = mesa; pl = s.cor('#ffffff', spec=.8); s.poe(K.torno([(.001, .012), (.10, .014), (.15, .03), (.152, .026), (.10, 0)], 24), pl, (.35, .628, -.42)); s.poe(K.torno([(.05, .16), (.052, .16), (.04, .0), (.001, 0)], 16), s.cor('#cfeaff', spec=1.), (.62, .628, -.62)); pt = s.cor('#5a3a28'); s.caixa(pt, (3.6, 1.15, -2.66), (1.15, 2.3, .05)); s.caixa(s.cor('#bfe3f5', semluz=1), (3.6, 1.45, -2.63), (.80, 1.25, .02)); return s.pronto(ao=.7)
for _n in ('rua_natal', 'terreiro', 'pista', 'compartimento', 'restaurante'): setattr(S, _n, globals()[_n])
