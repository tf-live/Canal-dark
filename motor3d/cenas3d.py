"""Lugares prontos para filmar."""
import numpy as np, math, cv2
import motor as m, costura as K, pintura as Pt
from pintura import Tela2D
from cenario import *
from cenario import C as cor_
R = np.random.RandomState

def janela_tex(tipo='vidro', cor='#5a3a26', n=256):
    t = Tela2D(n, cor='#8fb7cf'); t.grad(0, 0, 1, 1, '#a9d3ea', '#5f8aa8'); t.poli([(.1, 0), (.42, 0), (.02, .8), (0, .8), (0, .3)], '#ffffff', .22); t.poli([(.7, .1), (.85, .1), (.45, 1), (.30, 1)], '#ffffff', .16)
    if tipo == 'losango':
        for i in range(-6, 14):
            for sg in (-1, 1): t.cam([(i / 6, 0), (i / 6 + sg * .9, 1)], False); t.linha('#3a3430', .014)
    else: t.ret(.48, 0, .04, 1, cor); t.ret(0, .48, 1, .04, cor)
    t.ret(0, 0, 1, .06, cor); t.ret(0, .94, 1, .06, cor); t.ret(0, 0, .06, 1, cor); t.ret(.94, 0, .06, 1, cor); return t.img()
def porta_tex(cor='#2f6f8f', n=512, tabuas=5, seed=2, painel=False):
    a = tx_madeira(cor, n, tabuas, seed)[..., :3].astype(np.float32)
    if painel:
        t = Tela2D(n, alfa=0)
        for x in (.10, .54):
            for y, h in ((.07, .26), (.38, .26), (.69, .24)): t.ret(x, y, .36, h, '#000000', .22); t.ret(x + .018, y + .018, .324, h - .036, '#ffffff', .10); t.ret(x + .05, y + .045, .26, h - .09, '#000000', .12)
        q = t.img().astype(np.float32); al = q[..., 3:4] / 255; a = a * (1 - al) + q[..., :3] * al
    im = np.clip(a, 0, 255).astype(np.uint8).copy(); return rgba(im.astype(np.float32))

def casa_enxaimel(s, M, x0, x1, z0, z1, h1=1.75, h2=1.35, porta=None, jan1=(), jan2=(), seed=1, avanca=.14, telha=0, alt=1.7):
    """casa inglesa de madeira aparente. frente em z1."""
    r = R(seed); b = .34; bk = .085
    def viga(a, c, y0, y1, zz, w=.13, pr=.07, mt=None):
        L = math.hypot(c - a, y1 - y0); ang = math.degrees(math.atan2(y1 - y0, c - a)); s.caixa(M['viga'], ((a + c) / 2, (y0 + y1) / 2, zz + pr / 2 - .01), (L, w, pr), rz=ang, uvm=.8)
    for nivel, (y, h, zf, za, js) in enumerate(((b, h1 - b, z1, z0, jan1), (h1 + .10, h2, z1 + avanca, z0 - avanca, jan2))):
        furos = []; X0, X1 = x0 - (avanca if nivel else 0), x1 + (avanca if nivel else 0)
        if porta and not nivel: furos.append((porta - .44 - X0, porta + .44 - X0, -b, 1.52 - b + .0))
        s.parede(M['reboco'], (X0, zf), (X1, zf), h, y=y, uvm=.42, u0=r.rand(), furos=[(f[0], f[1], max(f[2], 0), f[3]) for f in furos]); s.parede(M['reboco'], (X1, zf), (X1, za), h, y=y, uvm=.42); s.parede(M['reboco'], (X0, za), (X0, zf), h, y=y, uvm=.42)
        n = max(2, int(round((X1 - X0) / .92))); xs = np.linspace(X0 + .065, X1 - .065, n + 1)
        for x in xs:
            if porta and not nivel and abs(x - porta) < .42: continue
            viga(x, x + 1e-4, y, y + h, zf, .13)
        viga(X0, X1, y + .06, y + .06, zf, .13) if nivel or not porta else (viga(X0, porta - .44, y + .06, y + .06, zf), viga(porta + .44, X1, y + .06, y + .06, zf)); viga(X0, X1, y + h - .06, y + h - .06, zf, .15)
        meio = y + h * .52
        for i in range(n):
            a, c = xs[i], xs[i + 1]; cx = (a + c) / 2
            if porta and not nivel and (a - .3 < porta < c + .3): continue
            if any(abs(cx - j) < .40 for j in js): continue
            tp = r.randint(3); 
            if tp == 0: viga(a, c, y + .10, y + h - .12, zf, .10, .055)
            elif tp == 1: viga(a, c, y + h - .12, y + .10, zf, .10, .055)
            else: viga(a, c, meio, meio, zf, .10, .055); viga(a, cx, meio, y + h - .12, zf, .09, .05); viga(cx, c, y + h - .12, meio, zf, .09, .05)
        for j in js:
            i = int(np.clip(np.searchsorted(xs, j) - 1, 0, n - 1)); cx = (xs[i] + xs[i + 1]) / 2; w = xs[i + 1] - xs[i] - .16; jy = y + h * .30; jh = h * .46; s.caixa(M['jan'], (cx, jy + jh / 2, zf + .012), (w, jh, .03)); [viga(cx - w / 2, cx + w / 2, yy, yy, zf, .07, .085) for yy in (jy, jy + jh)]
            if nivel or r.rand() < .8:
                s.caixa(M['viga'], (cx, jy - .09, zf + .13), (w + .08, .13, .17), uvm=.8)
                for q in range(6): mt = M['flor'][r.randint(len(M['flor']))]; s.cartao(mt, (cx - w / 2 + (q + .5) * w / 6, jy - .06, zf + .14), .22, .22, r.uniform(-25, 25))
        # base de pedra e portal
        if not nivel:
            fs = [(porta - .44 - X0, porta + .44 - X0, 0, b)] if porta else []; s.parede(M['pedra'], (X0 - .05, zf + .05), (X1 + .05, zf + .05), b, y=0, uvm=.8, furos=fs); s.parede(M['pedra'], (X1 + .05, zf + .05), (X1 + .05, za), b, y=0, uvm=.8); s.parede(M['pedra'], (X0 - .05, za), (X0 - .05, zf + .05), b, y=0, uvm=.8); s.chao(M['pedra'], X0 - .05, X1 + .05, zf - .05, zf + .05, y=b, passo=.4)
            if porta: s.caixa(M['porta'], (porta, .78, zf - .05), (.88, 1.56, .06)); [viga(porta + q * .47, porta + q * .47 + 1e-4, 0, 1.60, zf, .12, .11) for q in (-1, 1)]; viga(porta - .53, porta + .53, 1.60, 1.60, zf, .13, .12); s.poe(K.esfera((porta + .30, .78, zf + .0), .035, 10), M['ferro']); s.caixa(M['pedra'], (porta, .05, zf + .22), (1.1, .10, .42), uvm=.8)
        else: s.caixa(M['viga'], ((X0 + X1) / 2, y - .045, (za + zf) / 2 + .02), (X1 - X0 + .04, .13, zf - za + .06), uvm=.8)
    Y = h1 + .10 + h2; telhado(s, M['telha'][telha % len(M['telha'])], x0 - avanca, x1 + avanca, z0 - avanca, z1 + avanca, Y, alt, .30, 'x', .42); 
    for xx, sg in ((x0 - avanca, -1), (x1 + avanca, 1)):
        zm = (z0 + z1) / 2; p = np.array([[xx, Y, z0 - avanca], [xx, Y, z1 + avanca], [xx, Y + alt, zm]]); s.poe((p, np.tile([sg, 0, 0], (3, 1)), np.array([[0, 1], [1, 1], [.5, .3]]), np.array([[0, 2, 1] if sg > 0 else [0, 1, 2]])), M['reboco'])
def igreja_torre(s, M, x, z, w=2.2, h=7.5):
    s.parede(M['pedra2'], (x - w / 2, z + w / 2), (x + w / 2, z + w / 2), h, uvm=.35, furos=[(w / 2 - .42, w / 2 + .42, h - 2.1, h - .75)], passo=.4); s.parede(M['pedra2'], (x + w / 2, z + w / 2), (x + w / 2, z - w / 2), h, uvm=.35, passo=.6); s.parede(M['pedra2'], (x - w / 2, z - w / 2), (x - w / 2, z + w / 2), h, uvm=.35, passo=.6); s.caixa(M['pedra2'], (x, h + .09, z), (w + .35, .22, w + .35), uvm=.35); s.parede(M['escuro'], (x - w / 2 + .02, z + w / 2 - .75), (x + w / 2 - .02, z + w / 2 - .75), 2.6, y=h - 2.7); s.caixa(M['telha'][1] if False else M['escuro'], (x, h - .82, z + w / 2 - .25), (.92, .09, .12))
    p = np.array([[x - w / 2 - .1, h + .2, z + w / 2 + .1], [x + w / 2 + .1, h + .2, z + w / 2 + .1], [x + w / 2 + .1, h + .2, z - w / 2 - .1], [x - w / 2 - .1, h + .2, z - w / 2 - .1], [x, h + 3.2, z]]); P_, N_, U_, T_ = [], [], [], []
    for i in range(4): a, b, c = p[i], p[(i + 1) % 4], p[4]; n = np.cross(b - a, c - a); n /= np.linalg.norm(n); k = len(P_); P_ += [a, b, c]; N_ += [n] * 3; U_ += [[0, 1.2], [1, 1.2], [.5, 0]]; T_.append([k, k + 1, k + 2])
    s.poe((np.array(P_), np.array(N_), np.array(U_), np.array(T_)), M['telha'][1]); s.caixa(M['ferro'], (x, h + 3.45, z), (.05, .6, .05)); s.caixa(M['ferro'], (x, h + 3.52, z), (.30, .05, .05)); s.sino = (x, h - .85, z + w / 2 - .25)
    s.parede(M['pedra2'], (x + w / 2, z + .2), (x + w / 2 + 4.6, z + .2), 3.0, uvm=.35, passo=.5); telhado(s, M['telha'][1], x + w / 2, x + w / 2 + 4.6, z - 2.6, z + .2, 3.0, 2.0, .2, 'x', .4)

def vila(seed=5):
    s = Cenario(); ceu(s, '#5aa4e8', '#dff0fa', seed=8); M = {}
    M['viga'] = s.mat(tx_madeira('#5b3a26', 512, 1, 3, horiz=True), sombra=(.5, .42, .5)); M['reboco'] = s.mat(tx_reboco('#efe3c8', seed=4, sujo=.35)); M['pedra'] = s.mat(tx_pedras(k=6, tons=('#9c968a', '#857f76', '#aaa294', '#918a7f'), junta='#4c463d', seed=9, jit=.30, junta_w=.010)); M['pedra2'] = s.mat(tx_blocos(1024, 5, 9, '#aaa497', '#6b6558', 14, .10, .005, 3., .10))
    M['telha'] = [s.mat(tx_telha('#a8583c', linhas=10, col=14)), s.mat(tx_telha('#6d6a73', linhas=12, col=16, seed=5)), s.mat(tx_telha('#8f6a44', linhas=14, col=20, seed=8))]; M['jan'] = s.mat(janela_tex('losango'), sombra=(.7, .66, .75), spec=.5); M['porta'] = s.mat(porta_tex('#7a4a2c', tabuas=5)); M['ferro'] = s.cor('#2c2a2c', spec=.6); M['escuro'] = s.cor('#1e1a20')
    k = dict(corte=.42, dupla=1, sombra=(.62, .60, .66), recebe=.8); M['flor'] = [s.mat(tufo_tex(i, flor=f), **k) for i, f in ((1, ['#f5c93b', '#ffdf6b']), (2, ['#f5c93b', '#ffffff']), (3, ['#ef7fa6', '#ffd1df']), (4, ['#b28ae6', '#ffffff']))]; M['capim'] = [s.mat(tufo_tex(10 + i), **k) for i in range(3)]
    r = R(seed); borda = lambda x: .10 * np.sin(x * 1.7) + .07 * np.sin(x * 3.9 + 1)
    s.chao(s.mat(tx_pedras(k=7, grama='#6d8a3c', seed=2)), -9, 14, -1.25, 2.9, passo=.25, uvm=.36); g = s.mat(tx_grama()); s.chao(g, -26, 34, -24, -1.15, y=-.004, passo=.9, uvm=.30); s.chao(g, -26, 34, 2.75, 9, y=-.004, passo=.8, uvm=.30); s.chao(g, -26, -8.9, -1.2, 2.9, y=-.006, passo=.9, uvm=.30); s.chao(g, 13.9, 34, -1.2, 2.9, y=-.006, passo=.9, uvm=.30)
    casa_enxaimel(s, M, -6.6, -1.9, -5.6, -2.35, porta=-3.0, jan1=(-5.4, -4.2), jan2=(-5.6, -4.3, -2.9), seed=2, telha=0); casa_enxaimel(s, M, -.3, 4.4, -5.9, -2.6, porta=3.2, jan1=(.6, 1.7), jan2=(.5, 2.0, 3.5), seed=7, telha=2); casa_enxaimel(s, M, 9.2, 13.6, -5.8, -2.6, porta=10.2, jan1=(11.6, 12.7), jan2=(10.0, 11.4, 12.8), seed=11, telha=0)
    igreja_torre(s, M, 6.9, -15); arvore(s, 5.7, -4.6, 3.1, 1.15, 3); arvore(s, 7.9, -5.6, 3.6, 1.3, 5, ('#6b9a3c', '#86b34e', '#54812d')); arvore(s, -9.0, -4.5, 3.8, 1.5, 6); arvore(s, 16.5, -6.0, 3.8, 1.5, 9); arvore(s, -13, -9, 4.6, 1.9, 12); arvore(s, 2.0, -13, 4.6, 1.8, 13); arvore(s, 12, -12, 4.6, 1.8, 15)
    porta = (-3.0, 3.2, 10.2); ev = lambda x, z: any(abs(x - p) < .62 for p in porta) and z > -2.6
    espalha(s, M['flor'] + M['capim'], (-8.8, 13.8, -2.15, -1.30), 210, (.30, .50), (.24, .48), 3, ev); espalha(s, M['capim'] + M['flor'][:2], (-8.8, 13.8, 2.85, 3.5), 60, (.28, .45), (.18, .30), 5); espalha(s, M['capim'], (4.9, 9.0, -4.2, -2.0), 60, (.3, .5), (.2, .4), 6)
    # barris, caixotes e cerca
    br = s.mat(tx_madeira('#8a5b36', 512, 7, 5)); fe = M['ferro']
    for x, z, k_ in ((-1.35, -1.95, 1), (-1.0, -2.25, .85), (4.95, -2.0, 1), (8.75, -2.2, 1)):
        s.poe(K.torno([(.001, .66), (.20, .66), (.235, .60), (.265, .36), (.235, .06), (.20, 0)], 22), br, (x, 0, z), esc=k_); [s.poe(K.torno([(q + .004, y + .022), (q + .008, y), (q + .004, y - .022)], 22), fe, (x, 0, z), esc=k_) for q, y in ((.249, .50), (.249, .20))]
    for i, x in enumerate(np.arange(5.1, 8.6, .32)): s.caixa(br, (x, .30, -2.75), (.07, .62 + .05 * (i % 2), .05), uvm=.6)
    [s.caixa(br, (6.85, y, -2.72), (3.6, .06, .04), uvm=.6) for y in (.20, .44)]
    return s.pronto(ao=.6)

def casa_colonial(s, M, x0, x1, z, h, cor, porta, jans, seed=1, sobrado=False, portacor='#2f6f8f', prof=4.0):
    r = R(seed); mt = s.mat(tx_reboco(cor, seed=seed, sujo=.45, base='#cfc6b8' if not sobrado else '#7a8aa0')); br = M['branco']; H = h; js = [(j, .52, .72, 1.42) for j in jans]; furos = [(porta - .42 - x0, porta + .42 - x0, 0, 1.72)] + [(j - w / 2 - x0, j + w / 2 - x0, y0, y1) for j, w, y0, y1 in js]; alt = [(j, .56, 2.35, 3.25) for j in list(jans) + [porta]] if sobrado else []; furos += [(j - w / 2 - x0, j + w / 2 - x0, y0, y1) for j, w, y0, y1 in alt]
    s.parede(mt, (x0, z), (x1, z), H, uvm=1 / H, furos=furos); s.parede(mt, (x1, z), (x1, z - prof), H, uvm=1 / H, passo=.5); s.parede(mt, (x0, z - prof), (x0, z), H, uvm=1 / H, passo=.5); pt = s.mat(porta_tex(portacor, painel=True, tabuas=2, seed=seed)); vd = M['jan']
    s.caixa(pt, (porta, .86, z - .07), (.84, 1.72, .05)); s.caixa(br, (porta, 1.77, z + .02), (1.08, .11, .09)); [s.caixa(br, (porta + q * .475, .86, z + .02), (.11, 1.74, .08)) for q in (-1, 1)]; s.caixa(M['pedra'], (porta, .045, z + .14), (1.1, .09, .32), uvm=.8)
    for j, w, y0, y1 in js + alt:
        cy = (y0 + y1) / 2; hh = y1 - y0; s.caixa(vd, (j, cy, z - .06), (w, hh, .03)); s.caixa(br, (j, y1 + .05, z + .02), (w + .22, .10, .08)); s.caixa(br, (j, y0 - .05, z + .03), (w + .26, .09, .12)); [s.caixa(br, (j + q * (w / 2 + .05), cy, z + .02), (.10, hh, .07)) for q in (-1, 1)]; [s.caixa(pt, (j + q * (w * .5 + .235), cy, z + .055), (w * .5, hh, .035), rot=-q * 12) for q in (-1, 1)] if (j, w, y0, y1) in js or sobrado else None
        if sobrado and y0 > 2: s.caixa(M['pedra'], (j, y0 - .12, z + .20), (w + .36, .07, .42), uvm=.8); [s.caixa(M['ferro'], (j - (w + .3) / 2 + k_ * (w + .3) / 7, y0 + .10, z + .39), (.018, .42, .018)) for k_ in range(8)]; s.caixa(M['ferro'], (j, y0 + .32, z + .39), (w + .34, .03, .03))
    s.caixa(br, ((x0 + x1) / 2, H - .07, z + .05), (x1 - x0, .15, .12)); telhado(s, M['telha'], x0 - .02, x1 + .02, z - prof, z, H, .95, .30, 'x', .5)
def bandeirinhas(s, mats, a, b, n=16, cai=.35, tam=.20):
    a, b = np.asarray(a, float), np.asarray(b, float); fio = s.cor('#f4efe4'); C_ = np.array([a + (b - a) * t - [0, cai * 4 * t * (1 - t), 0] for t in np.linspace(0, 1, 25)]); s.poe(K.tubo(C_[::3], .006, 5, 30), fio); d = (b - a) / np.linalg.norm(b - a); ang = -math.degrees(math.atan2(d[2], d[0]))
    for i in range(n): t = (i + .5) / n; p = a + (b - a) * t - [0, cai * 4 * t * (1 - t), 0]; v = np.array([[-tam / 2, 0, 0], [tam / 2, 0, 0], [tam / 2, -tam * 1.25, 0], [0, -tam * .95, 0], [-tam / 2, -tam * 1.25, 0]]); uv = np.array([[0, 0], [1, 0], [1, 1], [.5, .8], [0, 1]]); s.poe((v, np.tile([0, .35, .94], (5, 1)), uv, np.array([[0, 2, 1], [0, 3, 2], [0, 4, 3]])[:, ::-1][:, [0, 2, 1]]), mats[i % len(mats)], p, rot=ang); s.balanco.append((s.nv - 5, s.nv, 'bandeira', p[0] * 2 + p[2]))
def rua1(): return rua(sem=(-.35,))
def rua(seed=4, sem=()):
    """rua colonial brasileira enfeitada para o Carnaval"""
    s = Cenario(); s.balanco = []; ceu(s, '#3f97e6', '#cfeafb', seed=5); M = dict(branco=s.cor('#f7f3ea'), jan=s.mat(janela_tex('vidro', '#f4efe4'), sombra=(.7, .66, .75), spec=.5), pedra=s.mat(tx_pedras(k=8, seed=6, tons=('#a9a294', '#97917f'), junta='#655f52')), telha=s.mat(tx_telha('#c0603c')), ferro=s.cor('#25262c', spec=.6))
    s.chao(s.mat(tx_pedras(k=13, kx=13, tijolo=True, jit=.20, tons=('#a29b8f', '#8d877d', '#b3ab9c', '#98948b'), junta='#857b69', junta_w=.007, seed=3, relevo=2.6)), -12, 12, -1.9, 9, passo=.28, uvm=.42); cal = s.mat(tx_pedras(k=5, jit=.12, tijolo=True, tons=('#cfc7b6', '#c2baa9', '#d8d0c0'), junta='#8a8272', junta_w=.006, seed=12, relevo=2.)); s.chao(cal, -12, 12, -2.75, -1.95, y=.11, passo=.3, uvm=.7); s.caixa(s.cor('#b9b1a1'), (0, .055, -1.92), (24, .115, .09))
    cs = [('#f2b63c', '#1f6f8f'), ('#e8697c', '#2f7d57'), ('#56b4c9', '#c4532f'), ('#f3e3b0', '#2b5fa8'), ('#8fc26a', '#7a3f8f'), ('#f08a4b', '#1f7f86')]; xs = [-11.5, -8.0, -4.55, -1.15, 2.35, 5.85, 9.4]; 
    for i in range(6): a, b = xs[i], xs[i + 1]; sob = i in (1, 4); casa_colonial(s, M, a, b, -2.75, 3.7 if sob else (2.55 + .12 * (i % 3)), cs[i][0], a + (.72 if i % 2 else (b - a) - .72), [a + 1.75, a + 2.72] if i % 2 else [a + .72, a + 1.70], seed=i + 3, sobrado=sob, portacor=cs[i][1])
    fl = [s.cor(c, dupla=1, sombra=(.68, .58, .70), projeta=0) for c in ('#e8307a', '#ffc72e', '#18b5a4', '#7b2fbf', '#ff7a2a', '#2f8bff')]
    for (a, b) in (((-6.5, 2.75, -2.55), (-1.0, 3.35, 3.4)), ((-1.0, 2.9, -2.55), (6.2, 3.3, 3.2)), ((-9.5, 3.0, -2.55), (-3.4, 3.4, 4.0)), ((3.6, 3.1, -2.55), (9.5, 3.3, 2.5)), ((-4.6, 2.42, -2.45), (2.3, 2.5, -2.45)), ((2.4, 2.75, -2.45), (9.3, 2.45, -2.45))): bandeirinhas(s, fl, a, b, 20, .38, .20)
    # lampioes e vasos
    for x in (-4.75, 2.15):
        s.poe(K.torno([(.018, 2.05), (.022, 1.6), (.026, .5), (.05, .42), (.045, .30), (.085, .10), (.095, 0)], 14), M['ferro'], (x, .11, -2.12)); s.poe(K.torno([(.001, 2.52), (.05, 2.46), (.125, 2.40), (.13, 2.38), (.10, 2.10), (.06, 2.05)], 6), s.cor('#ffe9b0', semluz=1, emi=.25), (x, .11, -2.12)); s.poe(K.torno([(.001, 2.62), (.03, 2.56), (.15, 2.41), (.14, 2.39)], 6), M['ferro'], (x, .11, -2.12))
    k = dict(corte=.42, dupla=1, sombra=(.62, .60, .66), recebe=.8); fs = [s.mat(tufo_tex(i, flor=f), **k) for i, f in ((1, ['#ff5c8a', '#ffd1df']), (2, ['#ffb02e', '#fff0a8']), (3, ['#c77dff', '#ffffff']))]; bar = s.mat(tx_reboco('#c56a42', 256, 3, .3)); r = R(3)
    for x in [v for v in (-7.2, -3.7, -.35, 3.1, 6.7) if v not in sem]: s.poe(K.torno([(.17, .34), (.19, .32), (.17, .29), (.12, 0)], 16), bar, (x, .11, -2.45)); [s.cartao(fs[r.randint(3)], (x + r.uniform(-.06, .06), .38, -2.45 + r.uniform(-.05, .05)), .42, .42, a) for a in (0, 60, 120)]
    # confete no chao
    V, Nn, U, T = [], [], [], [[] for _ in fl]; vs = []
    for i in range(900):
        x, z = r.uniform(-8, 8), r.uniform(-1.8, 5.5); a = r.uniform(0, 6.28); e = r.uniform(.012, .024); c, q = math.cos(a) * e, math.sin(a) * e; b = len(vs); vs += [[x + c, .006, z + q], [x - q, .006, z + c], [x - c, .006, z - q], [x + q, .006, z - c]]; T[i % len(fl)] += [[b, b + 1, b + 2], [b, b + 2, b + 3]]
    vs = np.array(vs); 
    for i, mt in enumerate(fl): t = np.array(T[i]); u, inv = np.unique(t, return_inverse=True); s.poe((vs[u], np.tile([0, 1., 0], (len(u), 1)), np.zeros((len(u), 2)), inv.reshape(-1, 3)), mt)
    s.cores_confete = fl; return s.pronto(ao=.6)

def coluna(s, mt, x, z, h=4.2, r_=.27):
    n = 40; a = np.linspace(0, 2 * np.pi, n, endpoint=False); per = [(1.45, h), (1.45, h - .10), (1.25, h - .14), (1.05, h - .26), (.98, h - .32), (1.0, h * .5), (1.06, .42), (1.22, .36), (1.10, .28), (1.38, .20), (1.38, .0)]; P = np.stack([np.stack([np.sin(a) * q * r_ * (1 - (.035 * (np.cos(a * 16) > .2) if .42 < y < h - .3 else 0)), np.full(n, y), np.cos(a) * q * r_ * (1 - (.035 * (np.cos(a * 16) > .2) if .42 < y < h - .3 else 0))], 1) for q, y in per]); s.poe(K.grade(P, True), mt, (x, 0, z))
def salao(seed=3):
    """salao do concilio: marmore, colunas, janelas altas e tapete vermelho"""
    s = Cenario(); par = s.mat(tx_blocos(1024, 4, 7, '#e6d4b0', '#b89f72', 8, .05, .0045, 1.8)); mar = s.mat(tx_reboco('#f3eadb', 512, 5, .2, rachas=0), spec=.25, sombra=(.66, .58, .68)); ouro = s.cor('#e9b740', spec=1.2, specpow=30, sombra=(.55, .38, .25)); s.chao(s.mat(tx_xadrez('#f1e8d8', '#c9a77a', k=4), spec=.35, specpow=40), -9, 9, -6, 6, passo=.3, uvm=.30)
    t = Tela2D(512, cor='#a3202e'); [t.ret(x, 0, w, 1, c) for x, w, c in ((0, .07, '#e9b740'), (.93, .07, '#e9b740'), (.085, .012, '#6b1018'), (.903, .012, '#6b1018'))]; s.chao(s.mat(Pt.tecido(t.img(), None, .08, 3)), -.95, .95, -6, 6, y=.008, passo=.3, uvm=1); uv = s.UV[-1]; p = s.P[-1]; uv[:, 0] = (p[:, 0] + .95) / 1.9; uv[:, 1] = p[:, 2] / 1.9
    H = 5.2; jx = (-6.2, -3.1, 3.1, 6.2); s.parede(par, (-9, -5.2), (9, -5.2), H, uvm=.4, furos=[(x + 9 - .62, x + 9 + .62, 1.35, 3.9) for x in jx]); s.parede(par, (-9, 6), (-9, -5.2), H, uvm=.4, passo=.5); s.parede(par, (9, -5.2), (9, 6), H, uvm=.4, passo=.5)
    vt = Tela2D(256, 512, cor='#ffe7a6'); vt.grad(0, 0, 1, 1, '#fff6d8', '#ffd98a')
    for i in range(1, 4): vt.ret(i / 4 - .008, 0, .016, 1, '#a5763c')
    for i in range(1, 7): vt.ret(0, i / 7 - .005, 1, .010, '#a5763c')
    [vt.ret((i % 4) / 4 + .02, (i // 4) / 7 + .012, .21, .118, ['#e85d5d', '#5d9be8', '#6fbf73', '#f2c14e'][(i * 7) % 4], .28) for i in range(28)]; vi = s.mat(vt.img(), semluz=1, emi=.10, projeta=0)
    for x in jx: s.caixa(vi, (x, 2.62, -5.28), (1.24, 2.56, .02)); [s.caixa(mar, (x + q * .70, 2.62, -5.12), (.16, 2.72, .20)) for q in (-1, 1)]; s.caixa(mar, (x, 1.27, -5.08), (1.66, .16, .30)); s.caixa(mar, (x, 4.0, -5.08), (1.66, .20, .26))
    for x in (-4.65, -1.6, 1.6, 4.65, -7.7, 7.7): coluna(s, mar, x, -4.3, 4.4)
    s.caixa(mar, (0, 4.62, -4.3), (18, .45, .75)); s.caixa(ouro, (0, 4.44, -3.94), (18, .05, .04)); s.caixa(ouro, (0, 4.80, -3.94), (18, .05, .04))
    # estandarte central e cadeira
    e = Tela2D(512, 1024, cor='#7a1f3a'); e.ret(0, 0, .06, 1, '#e9b740'); e.ret(.94, 0, .06, 1, '#e9b740'); e.ret(0, 0, 1, .03, '#e9b740'); e.c.save(); e.c.translate(.5, .38); e.c.scale(1, .5); e.circ(0, 0, .30, '#e9b740'); e.circ(0, 0, .26, '#7a1f3a'); e.cruz(0, 0, .40, '#f6d77a', '#9a6a14'); e.c.restore(); est = s.mat(Pt.tecido(e.img(), None, .06, 5), dupla=1); g = np.array([[[x_, y, .03 * math.sin(x_ * 9 + y * 3)] for x_ in np.linspace(-.62, .62, 12)] for y in np.linspace(3.95, 1.55, 14)]); s.poe(K.grade(g), est, (0, 0, -5.10)); s.caixa(ouro, (0, 3.98, -5.06), (1.40, .06, .06))
    md = s.mat(tx_madeira('#7a4a2a', 512, 4, 6, horiz=True), spec=.3)
    for sg in (-1, 1):
        for z in (-2.9, -1.9): s.caixa(md, (sg * 3.6, .34, z), (2.6, .07, .42), uvm=.6); s.caixa(md, (sg * 3.6, .66, z - .20), (2.6, .58, .06), uvm=.6); [s.caixa(md, (sg * 3.6 + q * 1.2, .17, z), (.09, .34, .40), uvm=.6) for q in (-1, 1)]
    luz = Tela2D(128, 256, alfa=0); g = np.zeros((256, 128, 4), np.uint8); g[..., :3] = (255, 236, 190); yy, xx = np.mgrid[0:256, 0:128]; g[..., 3] = (np.clip(1 - yy / 256, 0, 1) ** 1.2 * np.exp(-(((xx - 64) / 34.) ** 2)) * 62).astype(np.uint8); fx = s.mat(g, semluz=1, camada=1, projeta=0, dupla=1)
    for x in jx: P = np.array([[[x - .6, 3.9, -5.1], [x + .6, 3.9, -5.1]], [[x + .5, .02, -1.6], [x + 2.3, .02, -1.6]]]); s.poe(K.grade(P), fx)
    return s.pronto(ao=.8)

def calendario_tex(n=1024):
    t = Tela2D(n, cor='#fbfaf6'); t.ret(0, 0, 1, .20, '#d33a3a'); c = t.c; c.select_font_face('Montserrat', Pt.cairo.FONT_SLANT_NORMAL, Pt.cairo.FONT_WEIGHT_BOLD)
    def tx(s_, x, y, h, cor='#2a2a30', cen=True): c.set_font_size(h); e = c.text_extents(s_); c.set_source_rgb(*rgb(cor)); c.move_to(x - (e[2] / 2 + e[0] if cen else 0), y); c.show_text(s_)
    tx('FEVEREIRO 2027', .5, .14, .088, '#ffffff'); dias = 'DSTQQSS'
    for i, d in enumerate(dias): tx(d, .10 + i * .133, .29, .055, '#8a8a92')
    for d in range(1, 29):
        k = d - 1 + 1; x, y = .10 + (k % 7) * .133, .40 + (k // 7) * .125
        if d in (8, 9): t.circ(x, y - .028, .055, '#ffc72e')
        tx(str(d), x, y, .062, '#d33a3a' if k % 7 == 0 else '#2a2a30')
    t.cam([(0, 0), (1, 0), (1, 1), (0, 1)]); t.linha('#b8b2a6', .012); return t.img()
def escritorio(seed=2):
    s = Cenario(); pi = s.mat(tx_madeira('#a5744a', 1024, 7, 4, horiz=True), spec=.3, specpow=30); s.chao(pi, -6, 6, -3.4, 6, passo=.3, uvm=.34); t = Tela2D(512, cor='#cfe0dc'); [t.ret(i / 8, 0, .0625, 1, '#c2d6d2') for i in range(8)]; pa = s.mat(Pt.tecido(t.img(), None, .03, 3)); br = s.cor('#f7f3ea'); md = s.mat(tx_madeira('#8a5a36', 512, 1, 4, horiz=True), spec=.35); cz = s.cor('#6f7682', spec=.3); pr = s.cor('#26282e', spec=.5)
    H = 3.4; s.parede(pa, (-6, -3.4), (6, -3.4), H, uvm=.55, furos=[(2.55, 4.75, 1.05, 2.65)]); s.parede(pa, (-6, 6), (-6, -3.4), H, uvm=.55, passo=.5); s.parede(pa, (6, -3.4), (6, 6), H, uvm=.55, passo=.5); s.caixa(br, (0, .10, -3.37), (12, .20, .06)); s.caixa(br, (0, H - .06, -3.36), (12, .12, .10))
    ce = Tela2D(512, cor='#8fc7ef'); ce.grad(0, 0, 1, 1, '#6db4ea', '#d8effb'); [ce.circ(x, y, q, '#ffffff', .92) for x, y, q in ((.25, .30, .08), (.33, .27, .10), (.42, .31, .075), (.75, .5, .06), (.82, .48, .08), (.89, .51, .055))]; [ce.ret(x, 1 - h, w, h, c) for x, w, h, c in ((0, .16, .34, '#c98f6a'), (.16, .12, .50, '#b8c4cf'), (.28, .18, .28, '#e3c06a'), (.46, .13, .44, '#9fb0c4'), (.59, .20, .32, '#d9836f'), (.79, .21, .40, '#a9bfae'))]; [ce.ret(.02 + (i % 9) * .11, .60 + (i // 9) * .09, .035, .045, '#fff3c4', .8) for i in range(36)]; s.caixa(s.mat(ce.img(), semluz=1, projeta=0, emi=.05), (-2.35, 1.85, -3.55), (2.4, 1.8, .02))
    for x in (-3.48, -2.35, -1.22): s.caixa(br, (x, 1.85, -3.36), (.09, 1.72, .12))
    for y in (1.03, 1.85, 2.68): s.caixa(br, (-2.35, y, -3.36), (2.36, .09 if y != 1.03 else .12, .12 if y != 1.03 else .28))
    s.caixa(s.mat(calendario_tex(), spec=.1), (.55, 1.88, -3.35), (.98, 1.05, .03)); s.caixa(pr, (.55, 2.44, -3.34), (.30, .05, .05))
    # relogio
    rl = Tela2D(512, cor='#ffffff', alfa=0); rl.circ(.5, .5, .49, '#26282e'); rl.circ(.5, .5, .44, '#fdfcf8'); [rl.poli([(.5 + math.sin(a) * .40 - .006, .5 - math.cos(a) * .40), (.5 + math.sin(a) * .34, .5 - math.cos(a) * .34 - .006), (.5 + math.sin(a) * .40 + .006, .5 - math.cos(a) * .40)], '#26282e') for a in np.arange(12) * math.pi / 6]; rl.cam([(.5, .5), (.38, .36)], False); rl.linha('#26282e', .03); rl.cam([(.5, .5), (.66, .30)], False); rl.linha('#26282e', .02); rl.circ(.5, .5, .025, '#d33a3a'); s.caixa(s.mat(rl.img(), corte=.5), (2.05, 2.50, -3.33), (.62, .62, .02))
    # mesa do chefe
    X, Z = -1.55, -1.75; s.caixa(md, (X, .70, Z), (2.3, .07, .95), uvm=.5); [s.caixa(md, (X + q * 1.02, .34, Z), (.14, .68, .84), uvm=.5) for q in (-1, 1)]; s.caixa(md, (X, .42, Z + .34), (1.95, .50, .05), uvm=.5); s.caixa(pr, (X - .55, 1.10, Z - .10), (.80, .50, .05), rot=14); s.caixa(s.mat(None, cor=(.10, .28, .55, 1), semluz=1), (X - .555, 1.10, Z - .13), (.74, .44, .02), rot=14); s.caixa(pr, (X - .55, .80, Z - .12), (.08, .16, .06)); s.caixa(pr, (X - .55, .745, Z - .10), (.34, .02, .22))
    r = R(5); pp = s.cor('#fbfaf6'); [s.caixa(pp, (X + .62 + r.uniform(-.02, .02), .745 + i * .014, Z + .05 + r.uniform(-.02, .02)), (.34, .012, .46), rot=r.uniform(-7, 7)) for i in range(12)]; s.poe(K.torno([(.055, .12), (.058, .115), (.055, 0), (.001, 0)], 18), s.cor('#d9473f', spec=.6), (X + .15, .735, Z + .20)); s.poe(K.tubo([(X + .20, .83, Z + .20), (X + .255, .82, Z + .20), (X + .25, .765, Z + .20), (X + .20, .755, Z + .20)], .010, 6, 12), s.cor('#d9473f', spec=.6))
    # arquivo e planta
    s.caixa(cz, (3.35, .72, -3.0), (.72, 1.44, .62)); [s.caixa(s.cor('#838b98', spec=.3), (3.35, .28 + i * .45, -2.68), (.64, .40, .03)) for i in range(3)]; [s.caixa(pr, (3.35, .36 + i * .45, -2.655), (.18, .03, .03)) for i in range(3)]; s.poe(K.torno([(.21, .42), (.23, .40), (.21, .37), (.15, 0)], 18), s.cor('#e9e4d8'), (4.35, 0, -2.75)); k = dict(corte=.42, dupla=1, sombra=(.62, .60, .66)); f = [s.mat(tufo_tex(30 + i, ('#3f8a4a', '#5aa85c', '#2f6f3c'), n=256, folhas=20, alt=1.), **k) for i in range(2)]; [s.cartao(f[a % 2], (4.35, .36, -2.75), 1.05, 1.15, a * 45) for a in range(4)]
    s.balanco = []; return s.pronto(ao=.7)
