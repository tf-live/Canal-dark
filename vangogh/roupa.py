"""Corpo e guarda-roupa do molde: mãos, colo, calças, sapatos, jaquetas, camisetas e acessórios.
Cada peça já sai presa ao esqueleto (pesos nos ossos), então serve em qualquer personagem da base."""
import numpy as np, math
import malha as M
from malha import Malha, ss, suav, un, spline, cor as Hx, ruido3
from esqueleto import top4, MAO, DEDOS, LADOS
from pano import prepara
R_ = np.random.RandomState

# ---------------------------------------------------------------- ajuda
def anel(W, D, z0, a, p=2.35):
    """ponto na secção do tronco: a = 0 na frente, cresce para o lado esquerdo dele"""
    s, c = np.sin(a), np.cos(a); return np.stack([np.sign(s) * np.abs(s) ** (2 / p) * W, z0 + np.sign(c) * np.abs(c) ** (2 / p) * D], -1)
def perfil(tab):
    t = np.array(tab, float); f = M.PchipInterpolator(t[:, 0], t[:, 1:], axis=0, extrapolate=True); return lambda y: f(np.clip(y, t[0, 0], t[-1, 0]))
def acerta(m, esq, quem='tronco', sd=None, **k):
    """prende a peça ao esqueleto"""
    if quem == 'tronco': m.j, m.w = esq.tronco(m.p, **k)
    elif quem == 'braco': sg = 1. if sd == 'left' else -1.; m.j, m.w = esq.membro('braco', sd, m.p[:, 0] * sg - abs(esq.J[esq.idx[sd + 'UpperArm']][0]))
    elif quem == 'perna': m.j, m.w = esq.membro('perna', sd, esq.J[esq.idx[sd + 'UpperLeg']][1] - m.p[:, 1])
    else: m.j, m.w = esq.rigido(quem, len(m.p))
    return m
def empurra(m, d): m.p = m.p + m.n * np.asarray(d)[:, None]; return m.renormaliza()
def par(f, *a, **k):
    """faz a peça dos dois lados"""
    return [f(sd, sg, *a, **k) for sd, sg in LADOS]

# ---------------------------------------------------------------- mãos
def maos(esq, cor=(1, .985, .975), unha=(1, .90, .86), gordo=1., manga=.085):
    """mãos com cinco dedos arredondados; o punho entra por dentro da manga"""
    k = esq.prop['mao']; h0 = esq.J[esq.idx['leftHand']]; q = {d: [np.array(v) * k for v in MAO[d]] for d in DEDOS}; r = dict(Thumb=(.0112, .0106, .0094), Index=(.0085, .0083, .0078), Middle=(.0086, .0084, .0079), Ring=(.0085, .0082, .0076), Little=(.0079, .0076, .0071))
    def f(p):
        d = M.d_elip(p, (.031 * k, .000, .001), (.0300 * k, .0138 * k, .0305 * k)); d = M.funde(d, M.d_elip(p, (.020 * k, -.002, .013 * k), (.022 * k, .0125 * k, .016 * k)), .010); d = M.funde(d, M.d_caps(p, (-manga, 0, 0), (.010 * k, 0, 0), .0225 * k, .0190 * k), .016)
        u = None  # os dedos se encostam com um vinco entre eles; só a base se funde na palma
        for n in DEDOS:
            a = q[n]; rr = [x * k * gordo for x in r[n]]; e = np.minimum(M.d_caps(p, a[0], a[1], rr[0], rr[1]), np.minimum(M.d_caps(p, a[1], a[2], rr[1], rr[2]), M.d_caps(p, a[2], a[3], rr[2], rr[2] * .90))); 
            if n == 'Thumb': d = M.funde(d, e, .010)
            else: u = e if u is None else M.funde(u, e, .0012)
        return M.funde(d, u, .0062)
    m = M.iso(f, (-manga + .006, -.034, -.048), (.128 * k, .034, .080 * k), .0019, 'pele', cor, 2); dist = np.full(len(m.p), 9.)
    for n in DEDOS: c = q[n][3] + np.array([-.001, .0058, 0 if n != 'Thumb' else .001]) * k; dist = np.minimum(dist, np.linalg.norm((m.p - c) / np.array([.0085, .0065, .0068]) / k, axis=1))
    m.pinta(unha, ss(1.05, .80, dist) * .75)
    for n in DEDOS: c = q[n][3]; m.pinta((1, .86, .80), np.exp(-(np.linalg.norm(m.p - c, axis=1) / (.012 * k)) ** 2) * .5)
    m.p = m.p + h0; e = m.espelha(); o = []
    for x, sd in ((m, 'left'), (e, 'right')):
        x.j, x.w = esq.mao(sd, x.p); sg = 1 if sd == 'left' else -1; v = (x.p[:, 0] - esq.J[esq.idx[sd + 'Hand']][0]) * sg; b = ss(.006, -.022, v); j2, w2 = esq.membro('braco', sd, x.p[:, 0] * sg - abs(esq.J[esq.idx[sd + 'UpperArm']][0])); W = np.zeros((len(x.p), len(esq.todos) + len(esq.extra_n))); i = np.arange(len(x.p))[:, None]; np.add.at(W, (i, x.j), x.w * (1 - b)[:, None]); np.add.at(W, (i, j2), w2 * b[:, None]); x.j, x.w = top4(W); o.append(x)
    return o

# ---------------------------------------------------------------- pernas
def calca(esq, mat='jeans', cor=(1, 1, 1), folga=1., barra=.110, boca=1., cintura=.395, dobra=True, boca_larga=0., amassa=1., costura=None, cinto=None, semente=0, alto=False):
    """calça inteira. barra = altura da bainha; boca_larga = abertura embaixo (pantalona)"""
    hx, hy, hz = esq.J[esq.idx['leftUpperLeg']]; kx, ky, kz = esq.J[esq.idx['leftLowerLeg']]; ax, ay, az = esq.J[esq.idx['leftFoot']]; e = esq.prop.get('quadril', 1.); r0, r1, r2 = .0665 * folga * e, .0600 * folga, (.0600 + boca_larga) * folga * boca
    def f(p):
        y = p[:, 1]; b = M.d_elip(p, (0, hy + .020, hz + .002), (.112 * e * (.45 + .55 * folga), .098, .084 * (.45 + .55 * folga))); d = b
        for sg in (1, -1):
            t = np.clip((hy - y) / (hy - ky), 0, 1); u = np.clip((ky - y) / (ky - ay), 0, 1.2); cx = sg * (hx + (kx - hx) * t + (ax - kx) * u); cz = hz + (kz - hz) * t + (az - kz) * np.minimum(u, 1) * .55 + .006 * u; r = r0 + (r1 - r0) * t + (r2 - r1) * np.minimum(u, 1.) ** 1.6; q = np.hypot((p[:, 0] - cx) / 1.0, (p[:, 2] - cz) / 1.06) - r; q = np.maximum(q, y - (hy + .03)); d = M.funde(d, q, .022 if True else 0)
        if alto: d = M.funde(d, np.maximum((np.hypot(p[:, 0] / (.1130 * e * (.45 + .55 * folga)), (p[:, 2] - hz - .002) / (.0960 * (.45 + .55 * folga))) - 1) * .095, np.abs(y - (hy + cintura) / 2) - (cintura - hy) / 2 - .01), .02)
        return np.maximum(np.maximum(d, barra - y), y - cintura)
    m = M.iso(f, (-.165, barra - .006, -.125), (.165, cintura + .006, .125), .0042, mat, cor, 3); p = m.p; y = p[:, 1]; sg = np.sign(p[:, 0]); a = np.arctan2(p[:, 2] - hz, p[:, 0] - sg * hx)
    # dobras: joelho, virilha e acima da bainha
    am = amassa * .0042; q = np.stack([p[:, 0] * .55, y * 2.3, p[:, 2] * .55], 1); d = am * ruido3(q, 24, semente) * ss(cintura - .01, cintura - .06, y); d += am * 1.25 * np.sin((y - barra) * 190 + 2.2 * np.sin(a * 1.5 + sg) + ruido3(p, 18, semente + 2) * 2.4) * np.exp(-((y - barra - .030) / .030) ** 2) * .8; d += am * .9 * np.sin(y * 170 + a * 1.6) * np.exp(-((y - ky) / .028) ** 2) * ss(-.2, .8, -np.sin(a)); d *= ss(barra + .001, barra + .012, y); empurra(m, d); ms = [m]
    if dobra:  # barra virada
        for sg in (1, -1):
            t = np.linspace(0, 2 * np.pi, 72, endpoint=False); cx, cz = sg * ax, hz + (kz - hz) + (az - kz) * .55 + .006; ys = np.array([0, .10, .30, .5, .70, .90, 1.0, .97, .85]); rs = np.array([.0005, .0075, .0110, .0115, .0112, .0085, .0035, -.004, -.006]); P = []
            for v, o in zip(ys, rs): rr = r2 + o + .0018 * np.sin(t * 3 + 1.5 * sg) + .0012 * np.sin(t * 7 + v * 4); P.append(np.stack([cx + rr * np.cos(t), np.full(72, barra - .006 + v * .034) + .0016 * np.sin(t * 2 + 1), cz + rr * 1.06 * np.sin(t)], 1))
            b = M.grade(np.array(P), True, mat=mat, cor=np.asarray(cor) * 1.12).fora((cx, barra + .01, cz)); ms.append(b)
    else:
        for sg in (1, -1):  # bainha com espessura
            t = np.linspace(0, 2 * np.pi, 64, endpoint=False); cx, cz = sg * ax, hz + (kz - hz) + (az - kz) * .55 + .006 + .006 * 0; b = M.varre(np.stack([cx + r2 * np.cos(t), np.full(64, barra + .004), cz + r2 * 1.06 * np.sin(t)], 1), M.elipse(10, 1, 1), np.array([0, 1., 0]), larg=.0042, alt=.0060, fechado=True, mat=mat, cor=np.asarray(cor) * .95); ms.append(b)
            if costura is not None: yb = barra + .022; rr = r1 + (r2 - r1) * min(max((ky - yb) / (ky - ay), 0), 1.) ** 1.6 + .0012; ms.append(M.pontos_costura(np.stack([cx + rr * np.cos(np.r_[t, 0]), np.full(65, yb), cz + rr * 1.06 * np.sin(np.r_[t, 0])], 1), np.stack([np.cos(np.r_[t, 0]), 0 * np.r_[t, 0], np.sin(np.r_[t, 0])], 1), mat='linha', cor=costura))
    r = M.une([x for x in ms if x.mat == mat], mat); li = [x for x in ms if x.mat != mat]; out = [r] + ([M.une(li, 'linha')] if li else [])
    if cinto is not None:
        t = np.linspace(0, 2 * np.pi, 90, endpoint=False); c = anel(.1085 * e * (.45 + .55 * folga), .0820 * (.45 + .55 * folga), hz + .002, t, 2.1); b = M.varre(np.stack([c[:, 0], np.full(90, cintura - .014), c[:, 1]], 1), M.elipse(12, 1, 1, 4), np.array([0, 1., 0]), larg=.0035, alt=.013, fechado=True, mat=cinto.get('mat', 'couro'), cor=Hx(cinto['cor'])); out.append(b)
        if cinto.get('fivela'): out.append(M.caixinhas([[0, cintura - .014, hz + .002 + .0870 * (.45 + .55 * folga)]], [1, 0, 0], [0, 1, 0], [0, 0, 1], (.014, .0125, .003), 'ouro'))
    for x in out:
        W = np.zeros((len(x.p), len(esq.todos) + len(esq.extra_n))); i = np.arange(len(x.p))[:, None]; lf = ss(-.018, .018, x.p[:, 0])
        for sd, k in (('left', lf), ('right', 1 - lf)): j, w = esq.membro('perna', sd, hy - x.p[:, 1]); np.add.at(W, (i, j), w * k[:, None])
        x.j, x.w = top4(W)
    return out

def meias(esq, cor='#e8e4da', alto=.128, r=.0350):
    """meia: fecha o vão entre o sapato e a barra da calça"""
    def f(sd, sg): c = _pe(esq, sg); y = np.linspace(.040, alto, 14); t = np.linspace(0, 2 * np.pi, 48, endpoint=False); rr = r + .0012 * np.cos(y * 520); P = np.stack([np.stack([c[0] + q * np.cos(t), np.full(48, v), c[2] - .008 * ss(.04, .10, v) + q * np.sin(t)], 1) for v, q in zip(y, rr)]); m = M.grade(P, True, mat='malha', cor=Hx(cor)).fora((c[0], .09, c[2])); k = ss(.070, .110, m.p[:, 1]); j = np.zeros((len(k), 4), int); w = np.zeros((len(k), 4)); j[:, 0] = esq.id[sd + 'Foot']; j[:, 1] = esq.id[sd + 'LowerLeg']; w[:, 0], w[:, 1] = 1 - k, k; m.j, m.w = j, w; return m
    return par(f)
def bracos(esq, cor=(1, .985, .975), r0=.0350):
    """braço de fora, para manga curta"""
    def f(sd, sg): x0, yb, zb = esq.J[esq.idx['leftUpperArm']]; L_ = np.linalg.norm(esq.J[esq.idx['leftHand']] - esq.J[esq.idx['leftUpperArm']]); l1 = np.linalg.norm(esq.J[esq.idx['leftLowerArm']] - esq.J[esq.idx['leftUpperArm']]); s = np.linspace(-.03, L_ - .012, 60); a = np.linspace(0, 2 * np.pi, 56, endpoint=False); k = esq.prop['mao']; r = np.interp(s, [-.03, .02, l1 * .75, l1, l1 + .035, L_ - .052, L_ - .030, L_ - .012], [r0 * .9, r0, r0 * .90, r0 * .84, r0 * .84, .0242 * k, .0222 * k, .0198 * k]); r = M.gf(r, 2., mode='nearest'); P = np.stack([np.repeat((x0 + s)[:, None], 56, 1), yb + r[:, None] * np.sin(a), zb + r[:, None] * np.cos(a)], -1); m = M.grade(P, True, mat='pele', cor=cor).fora((x0 + .1, yb, zb)); m.pinta((1, .84, .77), np.exp(-((m.p[:, 0] - x0 - l1) / .020) ** 2) * ss(0, -.03, m.p[:, 2] - zb) * .5); m = m if sg > 0 else m.espelha(); return acerta(m, esq, 'braco', sd)
    return par(f)
def _pe(esq, sg): f = esq.J[esq.idx['leftFoot']]; return np.array([f[0] * sg, 0, f[2]])
def _prende_pe(m, esq, sd): z = m.p[:, 2] - esq.J[esq.idx[sd + 'Foot']][2]; k = ss(.052, .088, z); j = np.zeros((len(z), 4), int); w = np.zeros((len(z), 4)); j[:, 0] = esq.id[sd + 'Foot']; j[:, 1] = esq.id[sd + 'Toes']; w[:, 0], w[:, 1] = 1 - k, k; m.j, m.w = j, w; return m
def tenis(esq, cor='#181a1e', sola='#d6d2cc', cadarco='#2b2d33', mat='couro_tenis', cano=.098, listra=None):
    o = []
    for sd, sg in LADOS:
        c = _pe(esq, sg); f = lambda p: _sapato(p - c, cano); m = M.iso(f, c + [-.076, .014, -.086], c + [.076, cano + .012, .138], .0033, mat, Hx(cor), 3); q = m.p - c
        # biqueira e recortes: vincos rasos
        v = np.minimum(np.abs(np.hypot(q[:, 0] / .056, (q[:, 2] - .118) / .058) - 1) * .05, 9); s2 = np.abs(q[:, 2] - (-.004 + .55 * np.abs(q[:, 0])) + .25 * (q[:, 1] - .05)); g = np.where(q[:, 1] > .026, 1, 0) * (np.exp(-(v / .0022) ** 2) * (np.abs(q[:, 0]) < .055) + np.exp(-(s2 / .0022) ** 2) * (np.abs(q[:, 0]) > .024) * (q[:, 1] < .080)); empurra(m, -.0016 * np.clip(g, 0, 1)); m.pinta(Hx(cor) * .55, np.clip(g, 0, 1) * .8)
        if listra is not None: s3 = np.abs(q[:, 2] - .012 - .55 * (q[:, 1] - .05)); m.pinta(Hx(listra), ss(.008, .006, s3) * (np.abs(q[:, 0]) > .030) * ss(.030, .034, q[:, 1]) * ss(.078, .074, q[:, 1]))
        so = M.iso(lambda p: _sola(p - c, 0, .0235, .0035), c + [-.082, -.004, -.092], c + [.082, .030, .144], .0032, 'sola', Hx(sola), 2); y = so.p[:, 1]; so.pinta(Hx(sola) * .72, np.exp(-((y - .0155) / .0014) ** 2) * .8); ms = [m, so]
        for i, z in enumerate((.056, .043, .030, .017)):  # cadarço
            x = np.linspace(-.021, .021, 9); y0 = _topo(f, c, x, z); cam = np.stack([c[0] + x, y0 + .0022, c[2] + z + .0030 * np.sin(x * 80 + i)], 1); ms.append(M.varre(cam, M.elipse(8, 1, 1, 3), np.array([0, 1., .35]), larg=.0042, alt=.0021, mat='cadarco', cor=Hx(cadarco)))
        x = np.linspace(-.0175, .0175, 9); zl = np.linspace(.066, .004, 10); tg = np.stack([np.stack([c[0] + x, _topo(f, c, x, z) + .0006, np.full(9, c[2] + z)], 1) for z in zl]); lg = M.grade(tg, mat=mat, cor=Hx(cor) * .8); ms.append(lg.vira() if lg.n[:, 1].mean() < 0 else lg)
        o += [_prende_pe(x, esq, sd) for x in ms]
    return o
def _sola(p, y0, y1, arr, sobra=0.): x, y, z = p.T; t = np.clip((z + .030) / .096, 0, 1); r = .0530 + (.0630 - .0530) * suav(t) + sobra; d = np.hypot(x, z - (-.030 + .096 * t)) - r; dy = np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2; q = np.stack([d + arr, dy + arr], 1); return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - arr
def _sapato(p, cano=.098):
    a = M.d_elip(p, (0, .026, .069), (.0590, .0380, .0540)); b = M.d_elip(p, (0, .032, .022), (.0540, .0500, .0660)); c = M.d_caps(p, (0, .030, -.030), (0, cano, -.024), .0470, .0430); d = M.funde(M.funde(a, b, .022), c, .026); oco = M.d_caps(p, (0, cano - .020, -.022), (0, cano + .06, -.022), .0345); d = np.maximum(d, p[:, 1] - cano); return np.maximum(M.tira(d, oco, .006), .018 - p[:, 1])
def _topo(f, c, x, z):
    lo = np.full(len(x), .02); hi = np.full(len(x), .13)
    for _ in range(26): m = (lo + hi) / 2; d = f(np.stack([c[0] + x, m, np.full(len(x), c[2] + z)], 1)); hi = np.where(d > 0, m, hi); lo = np.where(d > 0, lo, m)
    return (lo + hi) / 2
def bota(esq, cor='#6e4931', sola='#46322a', mat='camurca', cano=.118, salto=.020, elastico=None):
    o = []
    for sd, sg in LADOS:
        c = _pe(esq, sg)
        def f(p):
            q = p - c; a = M.d_elip(q, (0, .032, .069), (.0600, .0430, .0540)); b = M.d_elip(q, (0, .044, .018), (.0550, .0580, .0620)); d = M.funde(M.funde(a, b, .024), M.d_caps(q, (0, .035, -.028), (0, cano + .02, -.022), .0480, .0460), .030); return np.maximum(np.maximum(d, q[:, 1] - cano), .018 - q[:, 1])
        m = M.iso(f, c + [-.078, .014, -.088], c + [.078, cano + .006, .140], .0034, mat, Hx(cor), 3); q = m.p - c; empurra(m, .0014 * ruido3(q * [1, 1.8, 1], 34, 3) + .0016 * np.sin(q[:, 1] * 230 + 1.5 * np.sin(np.arctan2(q[:, 2], q[:, 0]) * 2)) * np.exp(-((q[:, 1] - .078) / .016) ** 2) * ss(-.02, .03, q[:, 2]))
        def fs(p): q = p - c; s = _sola(q, .006, .0215, .0030, .0015); h = np.maximum(_sola(q, -.0005, .0215, .0025, .0010), q[:, 2] + .018); return np.minimum(s, h) if salto else s
        so = M.iso(fs, c + [-.084, -.004, -.094], c + [.084, .030, .146], .0032, 'sola', Hx(sola), 2); ms = [m, so]
        if elastico is not None: k = ss(.016, .012, np.abs(q[:, 2] + .020)) * (np.abs(q[:, 0]) > .02) * ss(.045, .050, q[:, 1]); m.pinta(Hx(elastico), k)
        o += [_prende_pe(x, esq, sd) for x in ms]
    return o

# ---------------------------------------------------------------- tronco de pano
CORPO = dict(m=[(.330, .106, .082), (.380, .106, .083), (.450, .106, .084), (.540, .113, .087), (.600, .114, .084), (.640, .106, .078), (.670, .088, .070), (.698, .068, .062), (.722, .0565, .0555)], f=[(.330, .104, .082), (.375, .100, .079), (.430, .087, .070), (.490, .090, .073), (.545, .101, .085), (.590, .099, .078), (.630, .088, .067), (.662, .070, .059), (.690, .054, .053), (.710, .0500, .0500)])
def _tronco_y(esq, y): J = esq.J; k = esq.prop['tronco']; b = J[esq.idx['hips']][1]; return b + (np.asarray(y) - .365) * k
def camiseta(esq, mat='malha', cor='#26262a', sexo='m', folga=1.04, hem=.352, gola='careca', manga=0., cor_gola=None, amassa=1., semente=0, estampa=None):
    """camiseta. manga em metros a partir do ombro (0 = sem manga, só o corpo)"""
    f = perfil(CORPO[sexo]); ys = np.linspace(hem, .710 if sexo == 'f' else .722, 66); a = np.linspace(0, 2 * np.pi, 128, endpoint=False); P = []
    for y in ys: W, D = f(y); fg = folga * (1 + .05 * ss(.45, .36, y)); c = anel(W * fg, D * fg, -.012, a); P.append(np.stack([c[:, 0], np.full(128, float(_tronco_y(esq, y))), c[:, 1]], 1))
    m = M.grade(np.array(P), True, mat=mat, cor=Hx(cor)).fora((0, .5, 0)); p = m.p; q = np.stack([p[:, 0] * 1.3, p[:, 1] * .55, p[:, 2] * 1.3], 1); d = amassa * .0032 * ruido3(q, 26, semente) * ss(.67, .60, p[:, 1]) + amassa * .0022 * np.sin(p[:, 1] * 120 + np.arctan2(p[:, 0], p[:, 2]) * 3 + ruido3(p, 14, semente + 5) * 3) * ss(.50, .42, p[:, 1]); empurra(m, d)
    cf = np.clip(np.cos(np.arctan2(m.p[:, 0], m.p[:, 2] + .012)), 0, 1) ** 1.5; ty = _tronco_y(esq, ys[-1]); m.p[:, 1] -= (.016 * cf - .004 * (1 - cf)) * ss(ty - .055, ty, m.p[:, 1]); m.renormaliza()
    if estampa is not None: m = estampa(m)
    ms = [m]; yt = float(_tronco_y(esq, ys[0])); W, D = f(hem); c = anel(W * folga * 1.05, D * folga * 1.05, -.012, a); ms.append(M.varre(np.stack([c[:, 0], np.full(128, yt + .003), c[:, 1]], 1), M.elipse(8, 1, 1), np.array([0, 1., 0]), larg=.0026, alt=.0046, fechado=True, mat=mat, cor=Hx(cor) * .9))
    if gola == 'careca': y = .704 if sexo == 'f' else .715; W, D = f(y); t = np.linspace(0, 2 * np.pi, 80, endpoint=False); c = anel(W * folga * .98, D * folga * .98, -.012, t, 2.1); ms.append(M.varre(np.stack([c[:, 0], _tronco_y(esq, y + .0035 - .0165 * np.clip(np.cos(t), 0, 1) ** 1.5), c[:, 1]], 1), M.elipse(10, 1, 1), np.array([0, 1., 0]), larg=.0042, alt=.0085, fechado=True, mat=mat, cor=Hx(cor_gola or cor) * .92))
    r = M.une(ms, mat); acerta(r, esq); o = [r]
    if manga: o += par(_manga, esq, mat, cor, manga, .056 if sexo == 'm' else .050, .050 if sexo == 'm' else .045, amassa, semente, cor_gola)
    return o
def avesso(esq, x1, r, mat, cor, fundo=.015):
    """parte de dentro da boca da manga: parede escura que fecha em volta do braço, para o cenário não aparecer através dela"""
    x0, yb, zb = esq.J[esq.idx['leftUpperArm']]; a = np.linspace(0, 2 * np.pi, 72, endpoint=False); P = [np.stack([np.full(72, x0 + x1 - d * fundo), yb + r * k * np.sin(a), zb + r * k * .98 * np.cos(a)], 1) for d, k in ((.04, .985), (.30, .95), (.60, .88), (.85, .72), (1.00, .44), (1.08, .20), (1.12, .07))]; return M.grade(np.array(P), True, mat=mat, cor=(Hx(cor) if isinstance(cor, str) else np.asarray(cor)) * .66).fora((x0 + x1, yb, zb)).vira()
def _manga(sd, sg, esq, mat, cor, comp, r0, r1, amassa=1., semente=0, cor_punho=None, larga=0., dobras=1., ini=-.052, barra=.0042):
    """manga reta com caimento e dobra no cotovelo"""
    x0 = abs(esq.J[esq.idx['leftUpperArm']][0]); yb, zb = esq.J[esq.idx['leftUpperArm']][1:]; l1 = np.linalg.norm(esq.J[esq.idx['leftLowerArm']] - esq.J[esq.idx['leftUpperArm']]); n = max(14, int(comp / .0042)); s = np.linspace(ini, comp, n); a = np.linspace(0, 2 * np.pi, 72, endpoint=False); t = (s - s[0]) / (s[-1] - s[0]); r = r0 + (r1 - r0) * ss(0, 1, np.clip(s / comp, 0, 1)) + larga * ss(.5, 1, t); r = r * (.42 + .58 * np.sqrt(np.clip((s - s[0]) / .040, 0, 1))); P = np.stack([np.repeat((x0 + s)[:, None], 72, 1), yb + r[:, None] * np.sin(a) * 1.0, zb + r[:, None] * np.cos(a) * .98], -1); m = M.grade(P, True, mat=mat, cor=Hx(cor) if isinstance(cor, str) else cor).fora((x0 + .05, yb, zb)); v = m.p[:, 0] - x0; an = np.arctan2(m.p[:, 1] - yb, m.p[:, 2] - zb); w = amassa * (.0030 * ruido3(m.p * [.7, 1.2, 1.2], 30, semente + 7) + dobras * .0036 * np.sin(v * 165 + 1.6 * np.sin(an + .6) + ruido3(m.p, 16, semente) * 2.2) * (np.exp(-((v - l1) / .034) ** 2) + .55 * np.exp(-((v - comp + .022) / .020) ** 2) + .45 * np.exp(-((v - .02) / .03) ** 2))) * ss(comp, comp - .006, v); empurra(m, w); ms = [m]
    if barra: ms.append(M.varre(np.stack([np.full(72, x0 + comp - .002), yb + (r1 + larga) * np.sin(a), zb + (r1 + larga) * .98 * np.cos(a)], 1), M.elipse(8), np.array([1., 0, 0]), larg=.0026, alt=barra, fechado=True, mat=mat, cor=(Hx(cor_punho) if cor_punho else (Hx(cor) if isinstance(cor, str) else np.asarray(cor)) * .92)))
    ms.append(avesso(esq, comp, r1 + larga, mat, cor)); r_ = M.une(ms, mat); r_ = r_ if sg > 0 else r_.espelha(); return acerta(r_, esq, 'braco', sd)

def colo(esq, cor=(1, .985, .975), sexo='f'):
    """pele do colo, dos ombros e do começo dos braços (roupa de ombro de fora)"""
    J = esq.J; ux, uy, uz = J[esq.idx['leftUpperArm']]
    def f(p):
        d = M.d_elip(p, (0, .565, -.012), (.099, .105, .080)); d = M.funde(d, M.d_elip(p, (0, .652, -.013), (.092, .044, .056)), .030); q = p * [1, 1, 1]; ax = np.abs(p[:, 0]); P = np.stack([ax, p[:, 1], p[:, 2]], 1); d = M.funde(d, M.d_caps(P, (.030, uy + .004, -.010), (ux, uy - .002, uz), .036, .0400), .024); d = M.funde(d, M.d_caps(P, (ux, uy - .002, uz), (ux + .075, uy - .001, uz), .0400, .0360), .012); d = M.funde(d, M.d_caps(p * [1 / 1.02, 1, 1 / .96], (0, .650, -.014 / .96), (0, .760, -.014 / .96), .0510, .0480), .050)
        for sg in (1, -1): d = M.funde(d, M.d_elip(p, (sg * .040, .548, .036), (.044, .042, .032)), .022)
        cl = M.d_caps(P, (.018, .664, .040), (.082, .672, .018), .0065); d = M.funde(d, cl, .012); return np.maximum(d, .50 - p[:, 1])
    m = M.iso(f, (-.205, .495, -.105), (.205, .738, .100), .0044, 'pele', cor, 3); p = m.p; m.pinta((1, .88, .81), np.exp(-((p[:, 1] - .668) / .018) ** 2) * ss(.02, .05, p[:, 2]) * .35); m.pinta((.92, .74, .66), np.exp(-(p[:, 0] / .010) ** 2) * ss(.575, .545, p[:, 1]) * ss(.02, .05, p[:, 2]) * .55); a = np.abs(p[:, 0]); W = np.zeros((len(p), len(esq.todos) + len(esq.extra_n))); i = np.arange(len(p))[:, None]; j, w = esq.tronco(p, gola=True); k = ss(ux - .045, ux + .010, a) * ss(uy - .085, uy - .035, p[:, 1]); np.add.at(W, (i, j), w * (1 - k)[:, None])
    for sd, sg in LADOS: s = (p[:, 0] * sg > 0); j, w = esq.membro('braco', sd, p[:, 0] * sg - ux); np.add.at(W, (i, j), w * (k * s)[:, None])
    m.pinta((1, .97, .95), ss(.690, .712, p[:, 1])); m.pinta((.55, .38, .29), ss(J[5][1] - .080, J[5][1] - .025, p[:, 1]) * .95); m.extra['emenda'] = (.690, .775, .075); m.j, m.w = top4(W); return m

# ---------------------------------------------------------------- jaqueta puffer do TiCo
def ziper(cam, normal, lado, mat='metal', passo=.0050, tam=(.0024, .0015, .0014), cor=None, puxador=None, fita=None, mat_fita='tecido'):
    """dentes de metal ao longo do caminho; lado = direção (para dentro da abertura)"""
    cam = np.asarray(cam, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cam, axis=0), axis=1))]; k = np.arange(passo / 2, s[-1], passo); at = lambda x, a: np.stack([np.interp(x, s, a[:, i]) for i in range(3)], 1); n = un(at(k, np.broadcast_to(normal, cam.shape))); c = at(k, cam); t = un(at(k + 1e-3, cam) - at(k - 1e-3, cam)); l = un(np.cross(n, t)); ref = at(k, np.broadcast_to(lado, cam.shape)); l = l * np.sign((l * ref).sum(1, keepdims=True)); o = [M.caixinhas(c + l * tam[0] * .4 + n * .0012, l, t, n, tam, mat, cor)]
    if fita is not None: L_ = un(np.cross(un(np.broadcast_to(normal, cam.shape)), un(np.gradient(cam, axis=0)))); L_ = L_ * np.sign((L_ * np.broadcast_to(lado, cam.shape)).sum(1, keepdims=True)); o.append(M.varre(cam - L_ * .0045, M.elipse(8, 1, 1, 3), np.broadcast_to(normal, cam.shape), larg=.0056, alt=.0016, mat=mat_fita, cor=Hx(fita)))
    if puxador is not None:
        i = 0 if puxador == 'baixo' else -1; p = cam[i]; nn = un(np.broadcast_to(normal, cam.shape)[i]); tt = np.array([0, -1., 0]); tt = un(tt - nn * (tt @ nn)); ll = np.cross(nn, tt); o.append(M.caixinhas([p + nn * .0035 + tt * .002], ll, tt, nn, (.0048, .0062, .0032), mat, cor)); q = p + nn * .0062 + tt * .016; o.append(M.une([M.caixinhas([q + ll * .0042, q - ll * .0042], ll, tt, nn, (.0013, .0105, .0013), mat, cor), M.caixinhas([q - tt * .0095, q + tt * .0095], ll, tt, nn, (.0052, .0016, .0013), mat, cor)], mat))
    return o
def _marquinhas(m, n=150, cor=(.34, .40, .53), semente=3, f=.55):
    """rabiscos claros espalhados na jaqueta, como na estampa da referência: pinta por vértice"""
    r = R_(semente); i = r.choice(len(m.p), n); k = np.zeros(len(m.p))
    from scipy.spatial import cKDTree
    T = cKDTree(m.p)
    for c in m.p[i]:
        for _ in range(3): d = un(r.normal(0, 1, 3)); q = c + d * r.uniform(-.008, .008); L_ = np.linspace(-.006, .006, 7)[:, None] * un(r.normal(0, 1, 3)) + q; g = T.query_ball_point(L_, .0022); g = np.unique(np.concatenate([np.array(x, int) for x in g])) if any(len(x) for x in g) else []; k[np.asarray(g, int)] = np.maximum(k[np.asarray(g, int)], r.uniform(.3, 1.))
    m.pinta(cor, k * f); return m
def puffer(esq, cor='#1a1e28', forro='#2c2b2c', borda='#20283a', estampa=True, mat='nylon', capuz=True, aberta=1., semente=0):
    """jaqueta de gomos, aberta na frente, com capuz caído, zíper e punho elástico"""
    r = R_(semente + 5); prof = perfil([(.334, .130, .100), (.346, .148, .114), (.360, .160, .122), (.400, .166, .127), (.460, .161, .122), (.520, .153, .116), (.580, .143, .109), (.620, .131, .101), (.648, .110, .090), (.670, .082, .078), (.688, .066, .070)]); ym = lambda y: _tronco_y(esq, y); ys = np.linspace(.334, .688, 150); na = 230; t = np.linspace(0, 1, na); gapL = np.interp(ys, [.322, .42, .56, .640, .688], [.066, .058, .044, .040, .050]) * aberta; gapR = np.interp(ys, [.322, .42, .56, .640, .688], [.052, .048, .040, .040, .050]) * aberta; P = np.zeros((150, na, 3)); sd_ = np.array([.362, .420, .479, .538, .596, .646]); k = np.clip(np.searchsorted(sd_, ys) - 1, -1, 5); h = np.zeros(150); per = np.zeros(150); q = np.zeros(150)
    for i, y in enumerate(ys):
        j = k[i]; a, b = (.334, sd_[0]) if j < 0 else (sd_[j], sd_[j + 1] if j + 1 < 6 else .700); u = (y - a) / (b - a); h[i] = (.0065 if j < 0 else .0150) * (4 * u * (1 - u)) ** .42 * (1 if j < 5 else .5); q[i] = min(u, 1 - u); per[i] = j
    for i, y in enumerate(ys):
        W, D = prof(y); aL = math.asin(min(gapR[i] / W, .9) ** (2.35 / 2)); aR = math.asin(min(gapL[i] / W, .9) ** (2.35 / 2)); a = aL + (2 * np.pi - aR - aL) * t; e = np.minimum(t, 1 - t) * 2 * np.pi; fl = ss(.02, .22, e); pin = .0018 * np.sin(a * 34 + per[i] * 2.1 + 2.5 * np.sin(a * 5 + per[i])) * np.exp(-q[i] / .12) + .0032 * ruido3(np.stack([np.cos(a) * 3.2, np.sin(a) * 3.2, np.full(na, y * 16)], 1), 1.5, semente); d = h[i] * (.30 + .70 * fl) + pin * fl; c = anel(W, D, -.012, a); nn = un(np.stack([np.sin(a) / W, np.cos(a) / D], 1)); P[i] = np.stack([c[:, 0] + nn[:, 0] * d, np.full(na, float(ym(y))), c[:, 1] + nn[:, 1] * d], 1)
    m = M.grade(P, mat=mat, cor=Hx(cor)).fora((0, .5, -.012)); m.pinta(Hx(cor) * .45, np.repeat(np.exp(-(q / .045) ** 2) * (h > 0), na) * .75); m = _marquinhas(m, 190, f=.62, semente=semente + 1) if estampa else m; o = [acerta(m, esq)]
    # forro: a jaqueta aberta mostra o lado de dentro, não o cenário
    iy = np.arange(0, 150, 3); PF = np.zeros((len(iy), 116, 3))
    for q_, i in enumerate(iy): y = ys[i]; W, D = prof(y); aL = math.asin(min(gapR[i] / W, .9) ** (2.35 / 2)); aR = math.asin(min(gapL[i] / W, .9) ** (2.35 / 2)); a = aL + (2 * np.pi - aR - aL) * np.linspace(0, 1, 116); c = anel(W - .004, D - .004, -.012, a); PF[q_] = np.stack([c[:, 0], np.full(116, float(ym(y))), c[:, 1]], 1)
    ff = M.grade(PF, mat='malha', cor=Hx(forro) * .55).fora((0, .5, -.012)).vira(); o.append(acerta(ff, esq))
    # borda de dentro da abertura (espessura) e zíper
    for lado, col in ((1, 0), (-1, -1)):
        cam = P[:, col].copy(); cam[:, 2] -= .001; nrm = un(np.stack([lado * np.linspace(.30, .45, 150), 0 * ys, np.ones(150)], 1)); b = M.varre(cam, M.elipse(12, 1, 1, 2.6), nrm, larg=.0070, alt=.0058, mat=mat, cor=Hx(borda)); o.append(acerta(b, esq)); z = ziper(cam[4:132] + nrm[4:132] * .0052 + np.array([-lado * .0038, 0, 0]), nrm[4:132], np.array([-lado, 0, 0]), puxador='baixo' if lado < 0 else None, cor=(.62, .60, .57)); o += [acerta(x, esq) for x in z]
        for y0 in (.40,):  # bolso com vista
            a0 = lado * np.array([.62, .82]); W, D = prof(.372); W2, D2 = prof(.452); c0, c1 = anel(W + .015, D + .015, -.012, np.array([a0[0]])), anel(W2 + .015, D2 + .015, -.012, np.array([a0[1]])); cam = spline([[c0[0, 0], float(ym(.372)), c0[0, 1]], [c1[0, 0], float(ym(.452)), c1[0, 1]]], 14); nm_ = un(np.stack([cam[:, 0], 0 * cam[:, 0], cam[:, 2] + .012], 1)); o.append(acerta(M.varre(cam, M.elipse(10, 1, 1, 3), nm_, larg=.0085, alt=.0050, mat=mat, cor=Hx(cor) * .85), esq))
    # mangas de gomo
    def mg(sd, sg):
        x0, yb, zb = esq.J[esq.idx['leftUpperArm']]; L_ = np.linalg.norm(esq.J[esq.idx['leftHand']] - esq.J[esq.idx['leftUpperArm']]) - .030; s = np.linspace(-.056, L_ - .024, 120); a = np.linspace(0, 2 * np.pi, 96, endpoint=False); cs = np.array([-.056, .010, .072, .132, .190, L_ - .024]); kk = np.clip(np.searchsorted(cs, s, 'right') - 1, 0, len(cs) - 2); u = (s - cs[kk]) / (cs[kk + 1] - cs[kk]); r = np.interp(s, [-.056, -.036, 0, .06, .14, .20, L_ - .024], [.022, .048, .0610, .0640, .0615, .0560, .0455]); hh = .0135 * (4 * u * (1 - u)) ** .42; qq = np.minimum(u, 1 - u); pin = .0013 * np.sin(a[None] * 13 + kk[:, None] * 1.7 + 1.8 * np.sin(a[None] * 3 + kk[:, None])) * np.exp(-qq / .12)[:, None] + .0024 * ruido3(np.stack(np.broadcast_arrays(s[:, None] * 16, np.cos(a)[None] * 1.4, np.sin(a)[None] * 1.4), -1), 1.4, semente + 9); rr = r[:, None] + hh[:, None] + pin; Q = np.stack([np.repeat((x0 + s)[:, None], 96, 1), yb + rr * np.sin(a), zb + rr * np.cos(a)], -1); m = M.grade(Q, True, mat=mat, cor=Hx(cor)).fora((x0 + .08, yb, zb)); m.pinta(Hx(cor) * .45, np.repeat(np.exp(-(qq / .05) ** 2), 97) * .75); m = _marquinhas(m, 64, f=.62, semente=semente + (2 if sg > 0 else 3)) if estampa else m
        s2 = np.linspace(L_ - .030, L_, 16); a2 = np.linspace(0, 2 * np.pi, 150, endpoint=False); t2 = np.linspace(0, 1, 16); r2 = .0345 + .0062 * np.sin(np.pi * t2) ** .6 + .0004; Q2 = np.stack([np.repeat((x0 + s2)[:, None], 150, 1), yb + (r2[:, None] + .0016 * np.cos(a2 * 26)) * np.sin(a2), zb + (r2[:, None] + .0016 * np.cos(a2 * 26)) * np.cos(a2)], -1); pu = M.grade(Q2, True, mat=mat, cor=Hx(cor) * .80).fora((x0 + L_, yb, zb)); eix = Q2[-1] * [1, 0, 0] + [0, yb, zb]; rad = (Q2[-1] - [0, yb, zb]) * [0, 1, 1]; bo = M.grade(np.stack([Q2[-1], eix + rad * .62 - [.012, 0, 0], eix + rad * .20 - [.014, 0, 0]]), True, mat=mat, cor=Hx(cor) * .35); m = M.une([m, pu, bo, avesso(esq, L_ - .024, .0450, mat, cor, .012)], mat); m = m if sg > 0 else m.espelha(); return acerta(m, esq, 'braco', sd)
    o += par(mg)
    if capuz: o += _capuz(esq, cor, forro, mat, semente, borda)
    return o
def _capuz(esq, cor, forro, mat, semente=0, borda=None, mat_forro='malha', ziper_=True, alto=1., frente=None):
    """capuz caído em volta do pescoço: rolo de fora, forro escuro por dentro e o saco nas costas"""
    dy = float(_tronco_y(esq, .65)) - .65; base = [(-.043, .618, .098), (-.082, .664, .092), (-.124, .710, .058), (-.143, .738, -.006), (-.118, .748, -.074), (-.060, .742, -.112), (0, .738, -.122)]; base = (frente + base[3:]) if frente else base; pts_ = np.array(base + [(-x, y, z) for x, y, z in base[-2::-1]]) * [1, 1, 1] + [0, dy, 0]; cam = spline(pts_, 90); u = np.linspace(0, 1, 90); ce = np.array([0, .69 + dy, -.02]); up = un(cam - ce + [0, .02, 0]); lg = np.interp(u, [0, .10, .25, .5, .75, .90, 1], [.010, .018, .030, .036, .030, .018, .010]); al = np.interp(u, [0, .10, .25, .5, .75, .90, 1], [.0085, .014, .021, .025, .021, .014, .0085]); m = M.varre(cam, M.elipse(26, 1, 1, 2.2), up, larg=lg, alt=al, mat=mat, cor=Hx(cor)); empurra(m, .0040 * ruido3(m.p, 26, semente) + .0020 * np.sin(np.arctan2(m.p[:, 0], m.p[:, 2]) * 24 + ruido3(m.p, 20) * 3) * ss(.70 + dy, .74 + dy, m.p[:, 1])); o = [acerta(m, esq, ombro=False, gola=False)]
    # forro: do rolo até a gola da camiseta
    fr = ss(.70, .96, np.abs(u - .5) * 2)[:, None] * (frente is not None)  # moletom fechado: na ponta do V o forro fica atrás do rolo, sem aparecer por baixo
    n = 90; cin = cam - up * al[:, None] * .55 * (1 - 1.6 * fr) + np.array([0, .010, 0]) * np.sin(np.pi * u)[:, None]; al2 = np.stack([np.interp(u, [0, .5, 1], [-.034, 0, .034]) * 0 + cam[:, 0] * .42, np.interp(np.abs(u - .5) * 2, [0, .6, 1], [.664, .656, .600 if frente is None else .628]) + dy, -.012 + (cam[:, 2] + .012) * .62], 1); G = np.stack([cin * (1 - t) + al2 * t - np.array([0, .012, 0]) * math.sin(math.pi * t) * (1 - 1.5 * fr) for t in np.linspace(0, 1, 14)]); f = M.grade(G, mat=mat_forro, cor=Hx(forro)); c = (f.p * [0, 1, 0]); v = (np.array([0, .75 + dy, -.012]) - f.p); f = f.vira() if (v * f.n).sum() < 0 else f; o.append(acerta(f, esq, ombro=False)); f2 = f.copia().vira(); f2.p = f2.p + f2.n * .003; o.append(f2)
    # saco nas costas
    def fs(p): d = M.d_elip(p, (0, .668 + dy, -.108), (.118, .078, .046)); return np.maximum(M.funde(d, M.d_elip(p, (0, .610 + dy, -.122), (.070, .050, .030)), .03), p[:, 2] + .062)
    s = M.iso(fs, (-.135, .545 + dy, -.175), (.135, .760 + dy, -.055), .0055, mat, Hx(cor), 3); empurra(s, .0045 * ruido3(s.p * [1.2, .7, 1], 24, semente + 4) + .0030 * np.sin(np.hypot(s.p[:, 0] * .8, s.p[:, 1] - .76 - dy) * 150)); o.append(acerta(s, esq, ombro=False));
    if ziper_:
        for sg in (1, -1):
            i = slice(0, 26) if sg < 0 else slice(64, 90); c = cam[i]; nn = up[i]; q = c - np.array([sg, 0, 0]) * 0 + nn * al[i][:, None] * .62 + un(np.stack([-np.sign(c[:, 0]) * .6, 0 * c[:, 0], np.full(len(c), .8)], 1)) * lg[i][:, None] * .72; o += [acerta(x, esq, ombro=False) for x in ziper(q, un(np.stack([-np.sign(c[:, 0]) * .25, .15 + 0 * c[:, 0], np.ones(len(c))], 1)), np.array([-sg, .3, 0]), cor=(.62, .60, .57))]
    return o

def relogio(esq, lado='left', cor='#e2570f', caixa='#1d1c1b', tela='#0c0d10'):
    """relógio de pulso: pulseira de gomos e caixa redonda"""
    h = esq.J[esq.idx['leftHand']]; x = h[0] - .0155; r = .0228; a = np.linspace(0, 2 * np.pi, 120, endpoint=False); s = np.linspace(-.0105, .0105, 9); gom = .0010 * np.sign(np.sin(a * 22)) * (np.cos(a - np.pi / 2) < .55); P = np.stack([np.stack([np.full(120, x + v), h[1] + (r + .0030 * (1 - (v / .0112) ** 4) + gom) * np.sin(a), h[2] + (r + .0030 * (1 - (v / .0112) ** 4) + gom) * 1.02 * np.cos(a)], 1) for v in s]); m = M.grade(P, True, mat='borracha', cor=Hx(cor)).fora((x, h[1], h[2])); c = np.array([x, h[1] + r + .0042, h[2]]); t = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    def disco(y0, r0, y1, r1, mat, c_): return M.grade(np.stack([np.stack([c[0] + rr * np.cos(t), np.full(48, c[1] + yy), c[2] + rr * np.sin(t)], 1) for yy, rr in ((y0, r0), ((y0 + y1) / 2, max(r0, r1) * 1.02), (y1, r1), (y1 + .0002, r1 * .55), (y1 + .0002, .0002))]), True, mat=mat, cor=c_).fora(c - [0, .01, 0])
    ms = [m, disco(-.006, .0150, .0042, .0158, 'aco', Hx(caixa)), M.toro(c + [0, .0046, 0], .0140, .0018, (0, 1, 0), 48, 10, 'aco', Hx('#2e2c2a')), disco(.003, .0124, .0050, .0124, 'tela', Hx(tela))]; ms += [M.caixinhas([c + [0, -.001, .0172], c + [.0085, -.001, .0150], c + [-.0085, -.001, .0150]], [1, 0, 0], [0, 1, 0], [0, 0, 1], (.0018, .0018, .0016), 'aco', Hx('#4a4744'))]
    sg = 1 if lado == 'left' else -1; o = []
    for q in ms: q = q if sg > 0 else q.espelha(); j, w = esq.rigido(f'{lado}_antebraco_1.00', len(q.p)); q.j, q.w = j, w; o.append(q)
    return o

# ---------------------------------------------------------------- jaqueta de couro ombro a ombro da Polly
def recolhe(m, s, esq, y0, folga=.010, altura=.012):
    """roupa que veste por baixo: acima de y0 encolhe até caber dentro da peça de fora (s = superfície dela), com folga"""
    q = m.p; h = np.linspace(.30, .74, 200); yy = np.interp(q[:, 1], s(np.zeros(200), h)[:, 1], h); W = s.f(yy)[..., :2] * s.k; x, z = q[:, 0] / (W[:, 0] - folga), (q[:, 2] + .012) / (W[:, 1] - folga); f = (np.abs(x) ** 2.35 + np.abs(z) ** 2.35) ** (1 / 2.35); k = 1 + (1 / np.maximum(f, 1) - 1) * ss(y0, y0 + altura, yy); q[:, 0] *= k; q[:, 2] = -.012 + (q[:, 2] + .012) * k; return m
def couro_ombro(esq, cor='#32231b', forro='#1b100b', linha='#4a2f22', mat='couro', semente=0):
    """jaqueta de couro aberta, gola larga virada que deixa os ombros de fora"""
    prof = perfil([(.372, .131, .100), (.384, .135, .103), (.404, .133, .101), (.450, .121, .092), (.500, .116, .091), (.550, .117, .096), (.590, .116, .092), (.620, .112, .086)]); ys = np.linspace(.372, .612, 90); na = 200; t = np.linspace(0, 1, na); gL = np.interp(ys, [.372, .45, .53, .56, .612], [.052, .044, .030, .034, .074]); gR = np.interp(ys, [.372, .45, .53, .56, .612], [.040, .034, .026, .034, .074]); P = np.zeros((90, na, 3)); ym = lambda y: _tronco_y(esq, y)
    for i, y in enumerate(ys): W, D = prof(y); aL = math.asin((gR[i] / W) ** (2.35 / 2)); aR = math.asin((gL[i] / W) ** (2.35 / 2)); a = aL + (2 * np.pi - aR - aL) * t; d = .0034 * ruido3(np.stack([np.cos(a) * 1.0, np.sin(a) * 1.0, np.full(na, y * 6)], 1), 1.8, semente) * ss(.40, .43, y) + .0012 * np.sin(a * 5 + y * 46 + 2 * np.sin(a * 2)) * np.exp(-((y - .47) / .05) ** 2) + .010 * np.exp(-((y - .553) / .045) ** 2) * np.exp(-((np.abs(np.arctan2(np.sin(a), np.cos(a))) - .55) / .42) ** 2); c = anel(W, D, -.012, a); nn = un(np.stack([np.sin(a) / W, np.cos(a) / D], 1)); P[i] = np.stack([c[:, 0] + nn[:, 0] * d, np.full(na, float(ym(y))), c[:, 1] + nn[:, 1] * d], 1)
    m = M.grade(P, mat=mat, cor=Hx(cor)).fora((0, .5, -.012)); o = [acerta(m, esq, ombro=False)]
    iy = np.arange(0, 90, 3); PF = np.zeros((len(iy), 100, 3))  # forro: de lado, a jaqueta aberta mostra o avesso, não o cenário
    for q_, i in enumerate(iy): W, D = prof(ys[i]); aL = math.asin((gR[i] / W) ** (2.35 / 2)); aR = math.asin((gL[i] / W) ** (2.35 / 2)); c = anel(W - .003, D - .003, -.012, aL + (2 * np.pi - aR - aL) * np.linspace(0, 1, 100)); PF[q_] = np.stack([c[:, 0], np.full(100, float(ym(ys[i]))), c[:, 1]], 1)
    o.append(acerta(M.grade(PF, mat=mat, cor=Hx(forro) * .9).fora((0, .5, -.012)).vira(), esq, ombro=False))
    # barra com costura
    a = np.linspace(0, 1, 170); W, D = prof(.386); aL = math.asin((.040 / W) ** (2.35 / 2)); aR = math.asin((.052 / W) ** (2.35 / 2)); an = aL + (2 * np.pi - aR - aL) * a; G = []
    for yy, of in ((.366, .001), (.369, .0062), (.378, .0085), (.394, .0085), (.403, .0062), (.406, .001)): W, D = prof(np.clip(yy, .372, 1)); c = anel(W + of, D + of, -.012, an); G.append(np.stack([c[:, 0], np.full(170, float(ym(yy))), c[:, 1]], 1))
    o.append(acerta(M.grade(np.array(G), mat=mat, cor=Hx(cor) * 1.05).fora((0, .4, -.012)), esq, ombro=False))
    for yy in (.4005, .3725): W, D = prof(np.clip(yy, .372, 1)); c = anel(W + .0086, D + .0086, -.012, an); o.append(acerta(M.pontos_costura(np.stack([c[:, 0], np.full(170, float(ym(yy))), c[:, 1]], 1), un(np.stack([np.sin(an) / W, 0 * an, np.cos(an) / D], 1)), cor=Hx(linha)), esq, ombro=False))
    # frente: vista + zíper dourado
    for lado, col in ((1, 0), (-1, -1)):
        cam = P[:70, col].copy(); nrm = un(np.stack([lado * np.full(70, .35), 0 * cam[:, 0], np.ones(70)], 1)); o.append(acerta(M.varre(cam, M.elipse(12, 1, 1, 3), nrm, larg=.0085, alt=.0042, mat=mat, cor=Hx(cor) * .95), esq, ombro=False)); o += [acerta(x, esq, ombro=False) for x in ziper(cam[2:] + nrm[2:] * .0038 - np.array([lado * .0050, 0, 0]), nrm[2:], np.array([-lado, 0, 0]), mat='latao', passo=.0046, tam=(.0026, .0014, .0016), puxador='baixo' if lado > 0 else None)]
        W, D = prof(.425); W2, D2 = prof(.470); c0, c1 = anel(W + .004, D + .004, -.012, np.array([lado * .72])), anel(W2 + .004, D2 + .004, -.012, np.array([lado * .86])); cam = spline([[c0[0, 0], float(ym(.425)), c0[0, 1]], [c1[0, 0], float(ym(.470)), c1[0, 1]]], 12); nm_ = un(np.stack([cam[:, 0], 0 * cam[:, 0], cam[:, 2] + .012], 1)); o.append(acerta(M.varre(cam, M.elipse(10, 1, 1, 3), nm_, larg=.0052, alt=.0034, mat=mat, cor=Hx(cor) * 1.25), esq, ombro=False)); o.append(acerta(M.varre(cam, M.elipse(8), nm_, larg=.0012, alt=.0046, mat='latao'), esq, ombro=False))
    # gola larga virada, contornando os ombros. É desenhada com o braço solto ao lado do corpo e depois desfeita para a pose em T
    ux, uy, uz = esq.J[esq.idx['leftUpperArm']]; dy = float(ym(.6)) - .6; sx = ux + .048; base = [(0, .556, .058), (-.0145, .566, .086), (-.0300, .583, .1035), (-.078, .618, .098), (-sx * .86, .638, .068), (-sx - .002, .646, .010), (-sx * .93, .645, -.050), (-.088, .641, -.094), (0, .640, -.106)]; pt = np.array(base + [(-x, y, z) for x, y, z in base[-2:0:-1]]) + [0, dy, 0]; cam = M.fecha(pt, 170); ce = np.array([0, .60 + dy, -.012]); out = un((cam - ce) * [1, 0, 1]); fr = np.exp(-(np.arctan2(cam[:, 0], cam[:, 2]) / .30) ** 2); k = 1 - .50 * fr; at = lambda of, dz: cam + out * (of * k)[:, None] + np.array([0, 1, 0]) * (dz * k)[:, None]
    la = ss(.020, .070, np.abs(cam[:, 0])); G = [at(*x) for x in ((-.034 + .018 * la, -.030 - .010 * la), (-.022 + .010 * la, -.010 - .006 * la), (-.010 + .003 * la, .006 - .001 * la), (.000, .014), (.008, .014), (.0145, .006), (.0175, -.008), (.0195, -.026), (.0210, -.046), (.0214, -.062), (.0194, -.067), (.0135, -.063), (.0100, -.040))]; g = M.grade(np.array(G), True, mat=mat, cor=Hx(cor) * 1.03).fora((0, .60 + dy, -.012)); empurra(g, .0018 * ruido3(g.p * [1, .6, 1], 20, semente + 2)); lg = [g]; no = np.concatenate([out, out[:1]]); fe = lambda q: np.concatenate([q, q[:1]]); lg += ziper(fe(at(.0222, -.0605)) + no * .0012, no, np.array([0, -1., 0]), mat='latao', passo=.0048, tam=(.0026, .0015, .0015)); lg.append(M.pontos_costura(fe(at(.0208, -.044)) + no * .0012, no, cor=Hx(linha)))
    for x in lg: x.extra['por_cima'] = True; x.extra['desenho'] = (x.p.copy(), x.n.copy()); _gola_pesos(x, esq); _desfaz(x, esq); o.append(x)
    # forro da gola: vai da borda de baixo dela até dentro da jaqueta. É refeito a cada quadro: gola levantada mostra couro por baixo, não o cenário
    az = np.arctan2(cam[:, 0], cam[:, 2] + .012); W, D = prof(.585); anl = anel(W - .008, D - .008, -.012, az); ali = np.stack([anl[:, 0], np.full(170, float(ym(.585))), anl[:, 1]], 1); fo = M.grade(np.stack([at(.0100, -.040) * (1 - t) + ali * t for t in np.linspace(0, 1, 8)]), True, mat=mat, cor=Hx(forro) * .8); fo = M.une([fo, fo.copia().vira()], mat); fo.j, fo.w = esq.tronco(fo.p, ombro=False); fo.extra.update(desenho=True, por_dentro=True); o.append(fo)
    lg[0].extra['topo'] = at(.004, .014); lg[0].extra['pano'] = prepara(lg, np.array(G), (3, 6, 7, 8, 9), 5, (.0625, .0590), (.118, .098, -.012, .40, .66), forro=(fo, 12, 8))
    # mangas
    L_ = np.linalg.norm(esq.J[esq.idx['leftHand']] - esq.J[esq.idx['leftUpperArm']]) - .022
    def mg(sd, sg):
        m = _manga('left', 1, esq, mat, cor, L_ - .036, .0600, .0480, .85, semente + 3, ini=.022, barra=0); x0 = ux; a = np.linspace(0, 2 * np.pi, 72, endpoint=False); G = []
        for s, rr in ((L_ - .056, .0450), (L_ - .054, .0500), (L_ - .050, .0516), (L_ - .012, .0490), (L_ - .003, .0472), (L_, .0438), (L_ - .002, .0370), (L_ - .016, .0345), (L_ - .022, .0240), (L_ - .023, .0080)): G.append(np.stack([np.full(72, x0 + s), uy + rr * np.sin(a), uz + rr * .98 * np.cos(a)], 1))
        pu = M.grade(np.array(G), True, mat=mat, cor=Hx(cor) * 1.04).fora((x0 + L_ - .02, uy, uz)); an_ = 1.15; b = np.array([x0 + L_ - .028, uy + .0506 * math.sin(an_), uz + .0496 * math.cos(an_)]); nb = np.array([0, math.sin(an_), math.cos(an_)]); bo = [M.toro(b + nb * .0010, .0080, .0021, nb, 28, 8, 'latao'), M.esfera(b, (.0078, .0078, .0078), 18, 'latao')]; bo[1].p = b + (bo[1].p - b) - nb * ((bo[1].p - b) @ nb)[:, None] * .72; cs = []
        for s in (L_ - .049, L_ - .0070): cs.append(M.pontos_costura(np.stack([np.full(73, x0 + s), uy + (.0518 if s < L_ - .03 else .0486) * np.sin(np.r_[a, 0]), uz + (.0508 if s < L_ - .03 else .0477) * np.cos(np.r_[a, 0])], 1), np.stack([0 * np.r_[a, 0], np.sin(np.r_[a, 0]), np.cos(np.r_[a, 0])], 1), cor=Hx(linha)))
        return [acerta(x if sg > 0 else x.espelha(), esq, 'braco', sd) for x in (M.une([m, pu], mat), M.une(bo, 'latao'), M.une(cs, 'linha'))] + [_cava(sd, sg, esq, mat, Hx(cor) * .92, prof(.560), float(ym(.560)), .0515, ini=.054, vai=(140, 392), meio=-.040)]
    for x in par(mg): o += x
    return o
def _cava(sd, sg, esq, mat, cor, WD, y1, r, ini=.034, n=16, na=60, vai=(150, 378), meio=None):
    """pano da axila: liga a parte de baixo da manga ao lado do corpo, para não abrir buraco quando o braço sobe. meio = altura do meio do pano em relação ao ombro (roupa de ombro de fora: passa baixo, para não aparecer em volta do pescoço)"""
    x0, yb, zb = esq.J[esq.idx['leftUpperArm']]; a = np.radians(np.linspace(*vai, na)); th = np.pi / 2 - np.linspace(-1.45, 1.15, na); S = np.stack([np.full(na, x0 + ini), yb + r * np.sin(a), zb + r * .98 * np.cos(a)], 1); c = anel(WD[0] * .985, WD[1] * .985, -.012, th); Q = np.stack([c[:, 0], y1 + .046 * np.linspace(-1, 1, na) ** 2, c[:, 1]], 1); C_ = np.stack([np.full(na, x0 - .012), S[:, 1] - .006 if meio is None else np.minimum(S[:, 1] - .006, yb + meio), S[:, 2] if meio is None else zb + np.where(a < 1.5 * np.pi, -1, 1) * np.maximum(np.abs(S[:, 2] - zb), .048 * ss(0, .9, np.abs(a - 1.5 * np.pi)))], 1); t = np.linspace(0, 1, n)[:, None, None]; P = (1 - t) ** 2 * S + 2 * t * (1 - t) * C_ + t * t * Q; m = M.grade(P, mat=mat, cor=cor); m = m.vira() if (m.n * (m.p - [x0 * .6, yb + .02, zb])).sum() < 0 else m; f2 = m.copia().vira(); f2.p = f2.p + f2.n * .002; m = M.une([m, f2], mat); u = np.tile(np.repeat(ss(.10, .95, t.ravel()), na), 2); N = len(m.p); W = np.zeros((N, len(esq.todos) + len(esq.extra_n))); i = np.arange(N)[:, None]; m = m if sg > 0 else m.espelha(); j, w = esq.membro('braco', sd, m.p[:, 0] * sg - x0); np.add.at(W, (i, j), w * (1 - u)[:, None]); j, w = esq.tronco(m.p, ombro=False); np.add.at(W, (i, j), w * u[:, None]); m.j, m.w = top4(W); m.extra['por_dentro'] = True; return m
def esconde(pele, gola, esq, cor=(.150, .100, .080), ini=(.075, .065, .022, .016), faixa=.014):
    """o que a gola cobre sempre ganha a cor do forro: se o pano abrir um vão num gesto forte, aparece sombra, não pele"""
    K = _solto_K(esq); M_ = np.einsum('vk,vkab->vab', pele.w, K[pele.j]); q = np.einsum('vab,vb->va', M_[:, :, :3], pele.p) + M_[:, :, 3]; t = gola.extra['topo']; a = np.arctan2(t[:, 0], t[:, 2] + .012); i = np.argsort(a); a, y = a[i], t[i, 1]; h = np.interp(np.arctan2(q[:, 0], q[:, 2] + .012), np.r_[a[-1] - 2 * np.pi, a, a[0] + 2 * np.pi], np.r_[y[-1], y, y[0]]); k = np.interp(np.abs(np.degrees(np.arctan2(q[:, 0], q[:, 2] + .012))), [0, 60, 110, 180], ini); pele.pinta(cor, ss(0, faixa, h - q[:, 1] - k)); return pele
def giro_ombro(esq, sd, f):
    """peso de quem acompanha uma fração f (0 a 1) do giro do braço, em volta do ombro: usa os ossos de apoio, sem murchar no meio do caminho"""
    no = [esq.id[sd + 'Shoulder']] + [esq.id[f'{sd}_ombro_{t:.2f}'] for t in (.2, .4, .6, .8)] + [esq.id[sd + 'UpperArm']]; x = np.clip(f, 0, 1) * 5; k = np.minimum(x.astype(int), 4); u = x - k; j = np.zeros((len(x), 4), int); w = np.zeros((len(x), 4)); no = np.array(no); j[:, 0], j[:, 1] = no[k], no[k + 1]; w[:, 0], w[:, 1] = 1 - u, u; return j, w
GOLA = dict(ini=.015, fim=.075, v0=-.024, v1=.052, graus=74.)
def _gola_pesos(g, esq):
    """gola que veste o ombro: presa no tronco na frente e atrás; em cima do braço, gira junto com a manga que está por baixo dela"""
    p = g.p; W = np.zeros((len(p), len(esq.todos) + len(esq.extra_n))); i = np.arange(len(p))[:, None]; ax = np.abs(p[:, 0]); k = ss(0, .045, ax); j, w = esq.tronco(p, ombro=False); np.add.at(W, (i, j), w * (1 - k)[:, None]); lat = ss(GOLA['ini'], GOLA['fim'], ax); an = np.radians(GOLA['graus'])
    for sd, sg in LADOS: S = esq.J[esq.idx[sd + 'UpperArm']]; v = (p - S) @ np.array([sg * np.cos(an), -np.sin(an), 0.]); j, w = giro_ombro(esq, sd, lat * np.clip((v - GOLA['v0']) / (GOLA['v1'] - GOLA['v0']), 0, 1)); np.add.at(W, (i, j), w * (k * (p[:, 0] * sg > 0))[:, None])
    g.j, g.w = top4(W); return g
def _solto_K(esq, graus=74.):
    """matrizes com os braços soltos ao lado do corpo"""
    import anim as A
    from anim import eixo, qmul, I
    q = np.zeros((1, 22, 4)); q[..., 0] = 1
    for sd, sg in LADOS: q[0, I[sd + 'UpperArm']] = eixo(np.array([0, 0, 1.]), np.radians(-sg * graus))
    G, P = esq.fk(q, esq.pos[:1]); Q, T = esq.ossos(G, P); return esq.matrizes(Q, T)[0].reshape(-1, 3, 4)
def _desfaz(m, esq, K=None):
    """a peça foi desenhada na pose de braço solto: leva de volta para a pose em T, com os mesmos pesos"""
    K = _solto_K(esq) if K is None else K; A_ = np.einsum('vk,vkab->vab', m.w, K[np.minimum(m.j, len(K) - 1)]); R = A_[:, :, :3]; m.p = np.linalg.solve(R, (m.p - A_[:, :, 3])[..., None])[..., 0]; m.renormaliza() if len(m.tri) else None; return m
def corpete(esq, mat='couro', cor='#241510', topo=.592, semente=0):
    """top justo com decote em coração"""
    f = perfil(CORPO['f']); a = np.linspace(-np.pi, np.pi, 140, endpoint=False); v = np.linspace(0, 1, 46); tp = topo - .016 * np.exp(-(a / .16) ** 2) + .010 * np.exp(-((np.abs(a) - .48) / .30) ** 2) - .010 * ss(1.0, 2.0, np.abs(a)); P = []
    for t in v: y = .395 + (tp - .395) * t; W, D = np.array([f(q) for q in y]).T; c = np.stack([anel(W[i] * 1.035, D[i] * 1.035, -.012, a[i:i + 1])[0] for i in range(140)]); b = sum(.0075 * np.exp(-(((c[:, 0] - s * .040) / .036) ** 2 + ((y - .550) / .034) ** 2)) for s in (1, -1)) * (np.cos(a) > 0); P.append(np.stack([c[:, 0], _tronco_y(esq, y), c[:, 1] + b], 1))
    m = M.grade(np.array(P), True, mat=mat, cor=Hx(cor)).fora((0, .5, -.012)); e = np.array(P[-1]); b = M.varre(e, M.elipse(8), np.array([0, 1., 0]), larg=.0022, alt=.0030, fechado=True, mat=mat, cor=Hx(cor) * 1.2); x = np.zeros((20, 3)); yy = np.linspace(.40, topo - .018, 20); x[:, 1] = _tronco_y(esq, yy); x[:, 2] = -.012 + np.array([f(q)[1] for q in yy]) * 1.035 + .0006; c = M.pontos_costura(x, np.array([0, 0, 1.]), cor=Hx(cor) * 1.7); return [acerta(M.une([m, b], mat), esq, ombro=False), acerta(c, esq, ombro=False)]

def argola(cab, esq, mat='ouro', r=.0215, g=.0042, x=.206, alto=0., vira=.62):
    """brincos de argola: um osso por brinco, para balançar"""
    o = []
    for sd, sg in LADOS: yo = cab.r['olho'][1] - .030 - .064 + alto; c = np.array([sg * x, yo - r + .004, .004]); nm = f'brinco_{sd}'; i = esq.junta_solta(nm, 'head', (sg * x, yo + .002, .004)); esq.junta_solta(nm + '_p', nm, (sg * x, yo - 2 * r, .004)); m = M.toro(c, r, g, (vira * sg, 0, 1), 52, 18, mat); m.j, m.w = esq.rigido(nm, len(m.p)); o.append(m)
    return o
def anel_dedo(esq, lado='right', dedo='Ring', mat='ouro'):
    h = esq.J[esq.idx['leftHand']]; k = esq.prop['mao']; a, b = (np.array(MAO[dedo][i]) * k for i in (0, 1)); c = h + a + (b - a) * .55; m = M.toro(c, .0097 * k, .0021, un(b - a), 40, 12, mat); m = M.une([m, M.esfera(c + [0, .0108 * k, 0], (.0040, .0020, .0034), 14, mat)], mat); m = m if lado == 'left' else m.espelha(); m.j, m.w = esq.rigido(f'{lado}{dedo}Proximal', len(m.p)); return m

def oculos(cab, cor='#0c0c0d', mat='armacao', tipo='panto', grossa=1., rebite=True, lente=True, y=None, larg=1., placa=False):
    """óculos: aros grossos, ponte, hastes até a orelha e lente com reflexo leve.
    placa=True: haste larga, que desce atrás da orelha, com a plaquinha dourada por fora (textura placa_tf.png: TF e o símbolo do canal)"""
    ox, oy = cab.r['olho']; y0 = (oy + .0005) if y is None else y; o = []
    if tipo == 'panto': fr = [(0.0359, 0.0291), (0.0492, 0.0447), (0.0715, 0.0539), (0.0994, 0.0596), (0.1301, 0.059), (0.1608, 0.0533), (0.1803, 0.0369), (0.1814, 0.0097), (0.1755, -0.025), (0.1581, -0.0559), (0.1305, -0.0728), (0.099, -0.0754), (0.067, -0.0681), (0.0433, -0.0465), (0.0313, -0.0176), (0.0291, 0.007)]  # medido na imagem do TiCo
    elif tipo == 'redondo': t = np.linspace(0, 2 * np.pi, 12, endpoint=False); fr = [(ox + .0560 * math.cos(a), .0530 * math.sin(a) - .002) for a in t]
    else: fr = [(.0400, .0330), (.0640, .0420), (.1000, .0430), (.1400, .0430), (.1610, .0340), (.1640, .0020), (.1560, -.0330), (.1320, -.0470), (.0960, -.0500), (.0640, -.0450), (.0450, -.0260), (.0390, .0060)]
    q = M.fecha(np.array([[x, a, 0] for x, a in fr]), 110); q[:, 0] = ox + (q[:, 0] - ox) * larg; zf = float(cab.z_frente(np.array([ox]), np.array([y0]))[0]) + .026
    zc = lambda x: zf - 1.05 * np.maximum(np.abs(x) - .02, 0) ** 2 * 1.15; g = .0072 * grossa
    for sg in (1, -1):
        cam = np.stack([sg * q[:, 0], y0 + q[:, 1], zc(q[:, 0])], 1); nz = un(np.stack([sg * 2.4 * np.maximum(q[:, 0] - .02, 0), 0 * q[:, 0], np.ones(len(q))], 1)); gr = g * (1 + .16 * ss(.02, .05, q[:, 1])); m = M.varre(cam, M.elipse(16, 1, 1, 3.4), nz, larg=gr, alt=g * .72, fechado=True, mat=mat, cor=Hx(cor)); c = cam.mean(0); rd = un((cam - c)); d = m.p - np.repeat(np.concatenate([cam, cam[:1]]), 17, 0); o.append(m)
        if lente: r = np.linspace(0, 1, 8)[:, None, None]; o.append(M.grade((c + [0, 0, .001]) * (1 - r) + cam[None] * r, True, mat='lente'))
        if lente and o[-1].n[:, 2].mean() < 0: o[-1].vira()
        # canto e haste
        xo, yo = (.1735 if tipo == 'panto' else .1600) * larg + (ox - ox * larg), y0 + (.0385 if tipo == 'panto' else .0300); zo = float(zc(np.array([xo]))[0]); o.append(M.varre(spline([[sg * (xo - .012), yo + .003, zo + .004], [sg * (xo + .010), yo + .002, zo - .002], [sg * (xo + .024), yo, zo - .018]], 10), M.elipse(14, 1, 1, 3.4), np.array([0, 1., 0]), larg=g * .78, alt=g * 1.35, mat=mat, cor=Hx(cor))); w = float(cab.raio(un(np.array([[1., (yo - 1.) / .2, .05]])))[0])
        if not placa: o.append(M.varre(spline([[sg * (xo + .023), yo, zo - .014], [sg * (w + .006), yo - .001, .070], [sg * (w + .007), yo - .003, .030], [sg * (w + .004), yo - .008, .006]], 22), M.elipse(12, 1, 1, 3), np.array([0, 1., 0]), larg=g * .52, alt=g * 1.10, mat=mat, cor=Hx(cor)))
        else:
            nh = 44; hs = spline([[sg * (xo + .023), yo, zo - .014], [sg * (w + .0215), yo - .001, .086], [sg * (w + .0275), yo + .001, .048], [sg * (w + .0215), yo + .0095, .018], [sg * (w + .0125), yo + .0165, -.006], [sg * (w + .0020), yo + .0100, -.027], [sg * (w - .0010), yo - .0130, -.040]], nh); tt = np.linspace(0, 1, nh); fim_ = np.sqrt(np.maximum(1 - np.clip((tt - .90) / .10, 0, 1) ** 2, .06)); lg = np.interp(tt, [0, .55, 1], [.0042, .0034, .0026]) * fim_; o.append(M.varre(hs, M.elipse(14, 1, 1, 4.), np.array([0, 1., 0]), larg=lg, alt=np.interp(tt, [0, .45, .7, 1], [.0088, .0072, .0052, .0042]) * fim_, mat=mat, cor=Hx(cor)))  # a haste abre para fora, passa por cima do cabelo do lado, sobe para apoiar em cima da orelha e desce por trás dela (antes acabava na frente da orelha, espetada nela)
            # plaquinha: uma fita por fora da haste, que acompanha a curva dela. O desenho (TF e o símbolo) vem da textura e se lê de fora, dos dois lados
            i0, i1 = 2, 15; qh = hs[i0:i1]; tg = un(np.gradient(qh, axis=0)); fo = un(np.array([sg, 0, 0.]) - tg * (tg[:, :1] * sg)); c0 = qh + fo * (lg[i0:i1, None] + .0009); u = np.linspace(0, 1, len(qh)); u = u if sg > 0 else 1 - u; mh = np.linalg.norm(qh[-1] - qh[0]) / (768 / 144) / 2
            P = np.stack([c0 + [0, mh, 0], c0 - [0, mh, 0]], 0); pl = M.grade(P, uv=np.stack([np.stack([u, 0 * u], -1), np.stack([u, 0 * u + 1], -1)], 0), mat='placa'); o.append(pl.vira() if (pl.n * fo.mean(0)).sum() < 0 else pl)
    if placa:  # plaquetas: do aro até a pele, dos dois lados do nariz. É onde os óculos apoiam (sem elas ficavam soltos na frente do rosto)
        for sg in (1, -1):
            zp = float(cab.z_frente(np.array([.0245]), np.array([y0 - .0270]))[0]); pp = spline([[sg * .0325, y0 - .0165, float(zc(.0325)) - .004], [sg * .0285, y0 - .0225, (float(zc(.03)) + zp) / 2 + .0005], [sg * .0245, y0 - .0270, zp + .0010]], 9); o.append(M.varre(pp, M.elipse(12, 1, 1, 2.6), np.array([0, 1., 0]), larg=np.linspace(g * .40, g * .52, 9), alt=np.linspace(g * .70, g * .92, 9), mat=mat, cor=Hx(cor)))
    b = spline([[-.0400, y0 + .0230, float(zc(.040))], [-.020, y0 + .0300, zf + .001], [0, y0 + .0318, zf + .002], [.020, y0 + .0300, zf + .001], [.0400, y0 + .0230, float(zc(.040))]], 22); o.append(M.varre(b, M.elipse(14, 1, 1, 3), np.array([0, 0, 1.]), larg=g * 1.32, alt=g * .74, mat=mat, cor=Hx(cor))); return o
