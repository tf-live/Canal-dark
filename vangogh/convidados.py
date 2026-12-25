"""Convidados e fantasias, no mesmo molde do elenco: chapéus, batina, capa curta, estola, camisa, colete, colar de flores, tiara de lua.
Personagem de voz conhecida (TiCo, Polly, Téo, Vô Nino) veste a fantasia da cena; voz nova ganha rosto novo."""
import functools, math, numpy as np
import esqueleto as E, cabeca as Cb, rosto as Ro, cabelo as K, roupa as Rp, pecas as Pc, malha as M, personagens as Pe
from malha import ss, un, cor as Hx, ruido3
from roupa import acerta, par, _manga, _tronco_y
from personagens import _monta
PI = math.pi
def _fora0(m): return m
# ---------------------------------------------------------------- chapéus (forma de revolução em volta da cabeça de cada um)
def chapeu(cab, alt=20., folga=.026, copa=.012, topo=.93, aba=.095, cai=.012, vira=.0, tomba=-7., cor='#d9b66a', fita='#7a3b22', mat='trico', palha=True, redondo=3.0, esp=.0045, fita_h=.024, semente=3, sobe=0.):
    """copa = sobra acima do alto da cabeça; topo = largura do topo (1 = igual à base); aba = largura; cai = quanto a aba desce; vira = quanto os lados sobem; tomba = inclina para trás"""
    n = 220; g = np.linspace(-180, 180, n, endpoint=False); B = cab.casca(g, np.full(n, alt), folga); y0 = B[:, 1].mean() + sobe; copa = float(cab.casca(0., 90., folga)[1]) - y0 + copa; C2 = np.array([0., B[:, 2].mean()]); xz = B[:, [0, 2]] - C2; ot = xz / np.linalg.norm(xz, axis=1, keepdims=True); f = np.radians(g); L_, tag = [], []
    def anel(k, h, d=0., t=0): p = xz * k + ot * d; L_.append(np.stack([p[:, 0] + C2[0], np.full(n, y0) + h + (vira * np.sin(f) ** 2 * np.clip(d / max(aba, 1e-6), 0, 1) ** 1.4 if d > 0 else 0), p[:, 1] + C2[1]], 1)); tag.append(t)
    for u in np.linspace(0, 1, 26)[::-1]:          # do alto da copa até a testa
        a = u * PI / 2; r = max(1 - u ** redondo, 0) ** (1 / redondo); k = topo * r if u > 0 else 1; k = (topo + (1 - topo) * (1 - u) ** 1.6) * r; anel(max(k, .004), copa * u, 0., 0)
    for u in np.linspace(.04, 1, 24): anel(1., -cai * u ** 1.5 + .0012, aba * u, 1)
    for d_, h_ in ((1.004, -.0006), (1.0, -esp)): anel(1., -cai + h_, aba * d_, 1)
    for u in np.linspace(.96, 0, 18): anel(1., -cai * u ** 1.5 - esp, aba * u, 2)
    for k, h in ((.985, .010), (.975, .030)): anel(k, h, 0., 2)
    P = np.array(L_); tg = np.array(tag); r = np.random.RandomState(semente); c = np.broadcast_to(Hx(cor), P.shape).copy()
    if palha: li = r.uniform(.84, 1.10, len(P))[:, None]; tr = 1 + .07 * np.sin(f * 90)[None] * np.where(np.arange(len(P)) % 2, 1, -1)[:, None]; c = c * (li * tr)[..., None]; P = P + np.stack([ot[:, 0] * 0, 0 * f, 0 * f], 1)[None]
    c[tg == 2] *= .55; m = M.grade(P, True, mat=mat); cc = np.concatenate([c, c[:, :1]], 1).reshape(-1, 3); m.cor = np.clip(cc, 0, 1); m = m.vira() if ((m.p - np.array([0, y0 + copa * .4, C2[1]])) * m.n)[:(26 * (n + 1))].sum() < 0 else m; o = [m]
    if fita: q = [np.stack([xz[:, 0] * k_ + ot[:, 0] * d + C2[0], np.full(n, y0 + h), xz[:, 1] * k_ + ot[:, 1] * d + C2[1]], 1) for h, d, k_ in ((.001, .001, 1.), (.003, .0045, 1.), (fita_h * .9, .0045, 1 - (1 - topo) * .10), (fita_h, .001, 1 - (1 - topo) * .12))]; b = M.grade(np.array(q), True, mat='tecido', cor=Hx(fita)); o.append(b.vira() if ((b.p - [0, y0, C2[1]]) * b.n).sum() < 0 else b)
    a = math.radians(tomba); R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); pv = np.array([0, y0, C2[1]])
    for x in o: x.p = (x.p - pv) @ R.T + pv; x.n = x.n @ R.T
    return o
def camauro(cab, cor='#a3201f', pelo='#efe9df'):
    """gorro do papa: veludo vermelho com a barra de pelo branco"""
    g = np.linspace(-180, 180, 240, endpoint=False); a0 = np.interp(np.abs(g), [0, 30, 55, 75, 95, 120, 150, 180], [36, 34, 25, 9, -7, -14, -18, -20]); t = np.linspace(0, 1, 44)[:, None]; A_ = a0 + (90 - a0) * t; P = cab.casca(np.broadcast_to(g, A_.shape), A_, .020 + .010 * np.sin(PI * np.minimum(t * 1.15, 1)) + .0016 * np.sin(np.radians(g) * 6) * (1 - t)); m = M.grade(P, True, mat='camurca', cor=Hx(cor)).fora(cab.C); c = cab.casca(g, a0 + 1, .0245); b = M.varre(c, M.elipse(16), un(c - cab.C), larg=.0135, alt=.0115, fechado=True, mat='malha', cor=Hx(pelo)); b.p += b.n * (.0030 * ruido3(b.p, 120, 2))[:, None]; b.renormaliza(); return [m, b]
def tiara_lua(cab, alt=43., cor='#e7e4d8', ouro='#f3c95a', tam=.060, estrelas=True):
    """arco com uma lua crescente em pé e estrelinhas: a fantasia de Lua"""
    g = np.linspace(-84, 84, 60); a = alt - 26 * (np.abs(g) / 84) ** 2; c = cab.casca(g, a, .040); o = [M.varre(c, M.elipse(12), un(c - cab.C), larg=.0060, alt=.0042, mat='aco', cor=Hx(cor))]; p = cab.casca(0., alt, .040); q = p + np.array([.004, tam * 1.02, .010]); R = np.array([[1., 0, 0], [0, 1, 0], [0, 0, 1]])
    f = lambda x: M.tira(M.d_elip(x, q, (tam, tam, .016)), M.d_caps(x, q + [tam * .44, tam * .20, -.2], q + [tam * .44, tam * .20, .2], tam * .80), .004); m = M.iso(f, q - [tam * 1.1, tam * 1.1, .024], q + [tam * 1.1, tam * 1.1, .024], .0022, 'brilho', Hx(ouro), 2); o.append(m)
    if estrelas:
        for gg, h, r in ((-34, .034, .021), (-17, .024, .014), (31, .030, .018), (48, .022, .013)):
            b = cab.casca(gg, float(np.interp(abs(gg), g[g >= 0], a[g >= 0])), .040); k = b + np.array([0, h, .004]); o.append(M.varre(np.array([b, k - [0, r * .5, 0]]), M.elipse(8), np.array([0, 0, 1.]), larg=.0014, alt=.0014, mat='aco', cor=Hx(cor))); th = np.arange(10) * PI / 5 + PI / 2; rr = np.where(np.arange(10) % 2, r * .46, r); pe = np.stack([k[0] + rr * np.cos(th), k[1] + rr * np.sin(th), np.full(10, k[2])], 1); G = np.stack([np.repeat([k + [0, 0, .006]], 10, 0), pe + [0, 0, .001], pe - [0, 0, .001], np.repeat([k - [0, 0, .006]], 10, 0)]); s_ = M.grade(G, True, mat='brilho', cor=Hx(ouro)); o.append(s_.fora(k))
    return o
def folgada(o, esq, d=.013):
    """barra da camisa por fora da calça: abre o pano embaixo, para a calça não furar"""
    m = o[0]; y0 = float(_tronco_y(esq, .352)); y1 = float(_tronco_y(esq, .455)); k = ss(y1, y0 + .012, m.p[:, 1]); q = (m.p - [0, 0, -.012]) * [1, 0, 1]; n = un(q + 1e-9); m.p = m.p + n * (d * k * (1 + 1.0 * np.abs(n[:, 0]) ** 1.5))[:, None]; m.renormaliza(); return o
# ---------------------------------------------------------------- tronco
CAPA = dict(papa=[(.545, .212, .150), (.575, .207, .143), (.610, .194, .130), (.645, .165, .110), (.672, .118, .088), (.694, .074, .072), (.706, .064, .065)], gola=[(.618, .150, .115), (.632, .148, .112), (.655, .124, .098), (.676, .098, .087), (.698, .080, .077), (.716, .066, .066)])
def capinha(esq, tab='papa', cor='#a3201f', forro='#e9e2d6', mat='camurca', borda='#e8dfcf', recorte=.0, semente=3, amassa=1.):
    """capa curta por cima do ombro (mozeta) ou gola larga caída. fica presa no tronco: use com gesto de braço baixo"""
    t = CAPA[tab]; s = Pc.superf(esq, t); a = np.linspace(0, 2 * PI, 200, endpoint=False); ys = np.linspace(t[0][0], t[-1][0], 46); A_, Y_ = np.meshgrid(a, ys); b = ss(.67, t[0][0], Y_); d = amassa * b * (.0055 * np.sin(A_ * 9 + 1.4 * np.sin(A_ * 2 + semente)) + .003 * ruido3(np.stack([np.cos(A_), np.sin(A_), Y_ * 4], -1), 2.2, semente)); y2 = Y_ + recorte * b * np.clip(np.cos(A_), 0, 1) ** 8; m = Pc._fora(M.grade(s(A_, y2, d), True, mat=mat, cor=Hx(cor))); f = m.copia().vira(); f.p = m.p - m.n * .003; f.pinta(Hx(forro) * .6); o = [m, f]
    P = s(a, y2[0], d[0]); o.append(M.varre(P, M.elipse(10), np.array([0, 1., 0]), larg=.0040, alt=.0062, fechado=True, mat=mat, cor=Hx(borda or cor)))
    return [acerta(x, esq) for x in o]
BATINA = [(.050, .200, .178), (.120, .190, .165), (.215, .176, .146), (.290, .166, .134), (.340, .157, .124), (.385, .146, .114), (.440, .134, .107), (.500, .131, .105), (.550, .132, .105), (.600, .130, .100), (.640, .120, .092), (.670, .092, .078), (.692, .070, .069)]
def batina(esq, cor='#e9e5da', mat='tecido', semente=1, faixa=None, hem=.055, manga=1.25, botoes=None):
    """túnica comprida fechada, com manga larga"""
    c = Hx(cor); ys = np.linspace(hem, .690, 130); s = Pc.superf(esq, BATINA); a = np.linspace(0, 2 * PI, 220, endpoint=False); A_, Y_ = np.meshgrid(a, ys); lo = ss(.42, .20, Y_); q = np.stack([np.cos(A_) * 1.1, np.sin(A_) * 1.1, Y_ * 5], -1); d = .0042 * ruido3(q, 1.9, semente) + .0095 * lo * np.sin(A_ * 8 + 1.3 * np.sin(A_ * 3 + semente)) + .0020 * np.sin(A_ * 4 + Y_ * 40); o = [Pc.prende(Pc._fora(M.grade(s(A_, Y_, d), True, mat=mat, cor=c)), esq, True)]; L_ = Pc._comp_braco(esq) - .022; o += par(_manga, esq, mat, cor, L_, .058, .054, 1.3, semente + 2, None, .010, 1.4); ex = []
    if faixa: ex.append(Pc._elastico(s, .418, .462, .006, mat, Hx(faixa), ribs=5, fundo=.0016))
    if botoes:
        for y in np.linspace(.36, .67, 9): ex.append(Pc.botao(s(0., y, .0030), [0, 0, 1], .0050, botoes, furos=False))
    return o + [Pc.prende(x, esq) for x in ex], s
def estola(esq, s, cor='#8e1f2c', ouro='#d9ab4e', baixo=.250, cruz=True, a0=.30, a1=.66):
    """faixa comprida que desce dos ombros, com cruz e barra douradas"""
    o = []
    for sg in (1, -1):
        y = np.linspace(baixo, .688, 60); u = np.linspace(0, 1, 9); e = ss(.60, .688, y); i, j = a0 + .18 * e, a1 + .55 * e; A_ = sg * (i[:, None] + (j - i)[:, None] * u); Y_ = np.broadcast_to(y[:, None], A_.shape); o.append(Pc.placa(s, A_, Y_, .0050, 'camurca', Hx(cor), .12, .0060)); q = y < baixo + .030; o.append(Pc.placa(s, A_[q], Y_[q], .0022, 'tecido', Hx(ouro), .2, .0104))
        if cruz:
            for yc in (baixo + .085, .585): am = sg * (a0 + a1) / 2; o += [Pc.placa(s, np.broadcast_to(am + np.linspace(-w, w, 6), (6, 6)), np.broadcast_to(np.linspace(yc - h, yc + h, 6)[:, None], (6, 6)), .0022, 'tecido', Hx(ouro), .2, .0106) for w, h in ((.030, .024), (.085, .008))]
    return [Pc.prende(x, esq, True) for x in o]
def cruz_peito(esq, s, y=.545, ouro='ouro'):
    p = s(0., y, .013); o = [M.varre(np.array([p + [0, -.022, 0], p + [0, .020, 0]]), M.elipse(10), np.array([0, 0, 1.]), larg=.0046, alt=.0032, mat=ouro), M.varre(np.array([p + [-.014, .005, 0], p + [.014, .005, 0]]), M.elipse(10), np.array([0, 0, 1.]), larg=.0046, alt=.0032, mat=ouro)]
    for sg in (1, -1): c = np.array([s(sg * v, w, .0075) for v, w in zip(np.linspace(.0, .62, 16), np.linspace(y + .022, .680, 16))]); o.append(M.tubo(c, .0018, 8, mat=ouro))
    return [acerta(x, esq) for x in o]
def camisa(esq, cor='#d9cfae', manga=.120, gola=True, mat='tecido', aberta=.16, sexo='m', semente=2, estampa=None, botoes='#e9e2cf', longa=False, folga=1.10, barra=.013):
    L_ = Pc._comp_braco(esq) - .030 if longa else manga; o = Rp.camiseta(esq, mat, cor, sexo=sexo, folga=folga, hem=.352, gola=None if gola else 'careca', manga=L_, semente=semente, estampa=estampa); folgada(o, esq, barra) if manga else None; o += Pc.gola_camisa(esq, cor, mat, aberta) if gola else []; s = Pc.superf(esq, [(y, w * folga, d * folga) for y, w, d in Rp.CORPO[sexo]])
    if not manga: lim = float(_tronco_y(esq, .7295)) - .030; [setattr(x, 'p', np.c_[x.p[:, 0], np.maximum(x.p[:, 1], lim), x.p[:, 2]]) for x in o[-2:]]   # colarinho curto, por baixo do paletó
    if botoes:
        for y in (.40, .45, .50, .55, .60): o.append(acerta(Pc.botao(s(0., y, .0035), [0, 0, 1], .0046, botoes, furos=False), esq))
    return o + (Rp.bracos(esq) if manga and not longa else []), s
COLETE = [(.335, .134, .108), (.385, .132, .106), (.440, .130, .104), (.500, .130, .104), (.550, .131, .104), (.600, .128, .099), (.640, .117, .090), (.668, .094, .079), (.690, .074, .071)]
def colete(esq, cor='#6d6a45', linha='#a59d6c', semente=5):
    """colete de campo com bolsos"""
    c = Hx(cor); ys = np.linspace(.335, .688, 90); o, s, an = Pc.casaco(esq, COLETE, ys, [(.33, .030, .030), (.50, .034, .034), (.62, .050, .050), (.69, .056, .056)], 'tecido', c, semente, .7, saia=False, forro=c * .6); ex = []
    for sg in (1, -1):
        for y0, y1, a0, a1 in ((.355, .430, .42, .98), (.540, .598, .44, .90)): a = np.linspace(a0, a1, 18) * sg; ex.append(Pc.placa(s, np.broadcast_to(a, (14, 18)), np.broadcast_to(np.linspace(y0, y1, 14)[:, None], (14, 18)), .0095, 'tecido', c * .97, .16)); ex.append(Pc.placa(s, np.broadcast_to(a, (6, 18)), np.broadcast_to(np.linspace(y1 - .020, y1 + .004, 6)[:, None], (6, 18)), .0040, 'tecido', c * 1.08, .3, .0090)); ex.append(Pc.botao(s((a0 + a1) / 2 * sg, y1 - .010, .0135), s(1. * sg, y1, 1.) - s(1. * sg, y1, 0.), .0042, '#3a3324', furos=False))
    return o + [Pc.prende(x, esq) for x in ex]
def gravata(esq, s, cor='#a32a2f', baixo=.405):
    y = np.linspace(baixo, .672, 50); w = np.interp(y, [baixo, baixo + .035, .60, .650, .672], [.02, .30, .17, .11, .10]); u = np.linspace(-1, 1, 14); k = Pc.placa(s, w[:, None] * u, np.broadcast_to(y[:, None], (50, 14)), .0050, 'camurca', Hx(cor), .14, .0050); v = np.sin((k.p[:, 1] + k.p[:, 0] * .9) * 2 * PI / .034); k.pinta(np.clip(Hx(cor) * 1.6 + .08, 0, 1), ss(.72, .9, v)); n = M.esfera(s(0., .668, .0080), (.0155, .0135, .0085), 22, 'camurca', Hx(cor)); return [acerta(k, esq), acerta(n, esq)]
def binoculo(esq, s, y=.505, cor='#22242a'):
    p = s(0., y, .034); o = []
    for sg in (1, -1): c = p + [sg * .0245, 0, 0]; o += [M.varre(c + np.array([0, 0, 1.]) * np.linspace(-.030, .030, 9)[:, None], M.elipse(24), np.array([0, 1., 0]), larg=np.array([.0135, .0150, .0150, .0165, .0185, .0215, .0225, .0225, .0215]), alt=np.array([.0135, .0150, .0150, .0165, .0185, .0215, .0225, .0225, .0215]), mat='borracha', cor=Hx(cor)), M.toro(c + [0, 0, .0302], .0205, .0024, (0, 0, 1), 30, 8, 'aco', Hx('#9aa0a8')), M.esfera(c + [0, 0, .0285], (.0195, .0195, .0040), 22, 'tela', Hx('#1b2b48'))]
    o.append(M.varre(np.array([p + [-.022, .004, -.004], p + [.022, .004, -.004]]), M.elipse(14), np.array([0, 1., 0]), larg=.0085, alt=.0085, mat='borracha', cor=Hx(cor)))
    for sg in (1, -1): c = np.array([p + [sg * .030, .010, -.010], s(sg * .40, y + .055, .010), s(sg * .52, y + .115, .010), s(sg * .75, .668, .012), s(sg * 1.25, .692, .010), s(sg * 2.2, .690, .008)]); o.append(M.varre(M.spline(c, 34), M.elipse(8), None, larg=.0062, alt=.0020, mat='couro', cor=Hx('#2b2018')))
    return [acerta(x, esq) for x in o]
def colar_flores(esq, cores=('#ff4f81', '#ffd23e', '#35c7ff', '#7ee04a', '#ff8a2a'), n=26, semente=4, s=None):
    """colar havaiano de Carnaval"""
    s = s or Pc.superf(esq, [(y, w * 1.12, d * 1.14) for y, w, d in Rp.CORPO['m']]); r = np.random.RandomState(semente); o = []
    for i in range(n):
        a = 2 * PI * (i + .5) / n - PI; fr = np.clip(np.cos(a), 0, 1) ** 1.3; y = .690 - .118 * fr; p = s(a * (1 - .22 * fr), y, .013); nn = un(s(a * (1 - .22 * fr), y, 1.) - s(a * (1 - .22 * fr), y, 0.) + [0, .45 * (1 - fr), 0]); c = Hx(cores[i % len(cores)]); e1 = un(np.cross(nn, [.1, 1, .2])); e2 = np.cross(nn, e1); g0 = r.uniform(0, 6)
        for k in range(6): t = g0 + k * PI / 3; d = np.cos(t) * e1 + np.sin(t) * e2; R = np.stack([d, np.cross(nn, d), nn], 1); o.append(M.esfera(p + d * .0110 + nn * .002, (.0110, .0078, .0042), 10, 'tecido', np.clip(c * r.uniform(.9, 1.1), 0, 1), R))
        o.append(M.esfera(p + nn * .0055, (.0052,) * 3, 10, 'tecido', Hx('#fff3c0')))
    return [acerta(M.une(o, 'tecido'), esq, gola=True, ombro=False)]
def lenco(esq, cor='#b8322e'):
    """lenço amarrado no pescoço"""
    return capinha(esq, 'gola', cor, cor, 'tecido', cor, recorte=-.018, semente=6, amassa=1.6)
# ---------------------------------------------------------------- fantasias do elenco (o rosto é o mesmo)
def _tico(pecas, cabelo=None, nome='TiCo', pescoco=(.44, .66, .72)):
    """rosto, óculos e barba do TiCo com outra roupa"""
    B = Pe.tico(); e, c, r = E.Esq(), Cb.Cabeca(), B.rosto; cab = K.topete(c)[0] if cabelo is None else cabelo(c); return _monta(nome, e, c, r, Rp.maos(e) + pecas(e, c) + Rp.oculos(c, cor='#2c3a25', mat='acetato', grossa=1.16, rebite=False, placa=True) + cab, pele='#f0c0a5', orelha=.98, orelha_alta=.012, orelha_fora=.004, cor_pescoco=pescoco)
@functools.lru_cache(None)
def tico_praia():
    """TiCo de caiçara: chapéu de palha e camisa clara"""
    return _tico(lambda e, c: camisa(e, '#cfd9d2', .115, semente=4)[0] + Rp.calca(e, 'jeans', Hx('#4a5a63'), barra=.10, folga=1.0, semente=1, dobra=False, cintura=.374) + Rp.tenis(e, cor='#6b5a45', cadarco='#4a3d30') + chapeu(c), lambda c: K.raspado(c, '#2b1e17')[0])
@functools.lru_cache(None)
def tico_folia():
    """TiCo folião: camiseta amarela e colar de flores"""
    return _tico(lambda e, c: folgada(Rp.camiseta(e, 'malha', '#f0b429', folga=1.08, hem=.350, manga=.105, cor_gola='#1f8a5b'), e) + Rp.bracos(e) + colar_flores(e) + Rp.calca(e, 'jeans', Hx('#34507c'), barra=.10, folga=.99, semente=1, dobra=False, cintura=.374) + Rp.tenis(e, cor='#e8e4da', cadarco='#ff4f81', listra='#ff4f81') + Rp.relogio(e))
def _polly(pecas, extra=None):
    B = Pe.polly(); e = E.Esq(dict(ombro=.90, quadril=.98, braco=.97, mao=.93), dict(neck=(0, .686, -.014), head=(0, .747, -.006))); c = B.cab; cab, sol = K.coque(c); pc = Rp.maos(e, gordo=.95) + pecas(e, c) + Rp.argola(c, e, mat='ouro_claro', r=.0204, g=.0053, x=.190, alto=.0205, vira=.50) + [Rp.anel_dedo(e)] + cab; return _monta('Polly', e, c, B.rosto, pc, sol, escala=.955, pele='#f4c0a2', pescoco=.92, orelha_alta=.022)
@functools.lru_cache(None)
def polly_jaleco(): return _polly(lambda e, c: Rp.camiseta(e, 'malha', '#5a3d6e', sexo='f', folga=1.03, hem=.36, amassa=.7, gola='careca') + Pc.jaleco(e, '#d4d5d2', sexo='f') + Rp.calca(e, 'couro', Hx('#31221a'), folga=.95, barra=.086, dobra=False, amassa=.26, semente=2, cinto=dict(cor='#2e1c13')) + Rp.bota(e, cano=.102))
@functools.lru_cache(None)
def polly_lua():
    """Polly fantasiada de Lua: vestido azul-noite com estrelas, tiara com a lua crescente"""
    def ceu(m):
        r = np.random.RandomState(5); q = m.p; f = np.zeros(len(q)); an = np.arctan2(q[:, 0], q[:, 2] + .012) * .11
        for _ in range(95): a, y, t = r.uniform(-.34, .34), r.uniform(.36, .69), r.uniform(.0022, .0046); f = np.maximum(f, ss(t, t * .5, np.hypot(an - a, q[:, 1] - y)))
        return m.pinta(Hx('#f6e7a8'), f)
    return _polly(lambda e, c: Rp.camiseta(e, 'camurca', '#1d2a5e', sexo='f', folga=1.05, hem=.36, amassa=.6, gola='careca', cor_gola='#f3c95a', manga=.075, estampa=ceu) + Rp.bracos(e) + capinha(e, 'gola', '#c9cfe6', '#8b93b8', 'nylon', '#f3c95a', semente=2, amassa=1.8) + tiara_lua(c) + Rp.calca(e, 'couro', Hx('#1b2247'), folga=.97, barra=.086, dobra=False, amassa=.3, semente=2) + Rp.bota(e, cor='#c9cfe6', sola='#8b93b8', cano=.102))
@functools.lru_cache(None)
def teo_marcgrave():
    """Téo de naturalista do século 17: chapelão, gibão preto e gola branca de linho"""
    B = Pe.teo(); c = B.cab; e = E.Esq(dict(perna=1.06, tronco=1.05, ombro=1.10, braco=1.07, mao=1.08, quadril=1.05));   # esqueleto novo: osso solto de outra roupa nao pode sobrar aqui
    cab = K.raspado(c)[0]; pc = Rp.maos(e, gordo=1.06) + Rp.calca(e, 'tecido', Hx('#2b2723'), folga=1.10, barra=.112, semente=9, dobra=False, cintura=.374) + Rp.bota(e, cor='#2f241c', sola='#1c1510', cano=.124) + batina(e, '#2a2831', mat='camurca', semente=4, hem=.300, botoes='#c79a45', faixa='#3a2a1c')[0] + capinha(e, 'gola', '#ece7db', '#c9c2b2', 'tecido', '#ffffff', semente=2, amassa=.7) + chapeu(c, alt=19, copa=.055, topo=.90, aba=.120, cai=-.006, vira=.030, tomba=-6, cor='#1e1c1f', fita='#8d6a2f', mat='camurca', palha=False, redondo=6.0, fita_h=.034) + cab
    return _monta('Téo', e, c, B.rosto, pc, (), escala=1.0, pele='#c09777', pescoco=1.08)
@functools.lru_cache(None)
def nino_bispo():
    """Vô Nino de bispo do ano 325: túnica crua e estola"""
    B = Pe.nino(); c = B.cab; e = E.Esq(dict(perna=.94, ombro=.97, braco=.97)); cab, sol = K.calvo(c); ro, s = batina(e, '#d8cdb4', semente=3, faixa=None); pc = Rp.maos(e, gordo=1.02) + Rp.tenis(e, cor='#553a2a', sola='#2c221b', cadarco='#3a281d', mat='couro') + ro + estola(e, s, '#6e2134') + cruz_peito(e, s) + cab + K.bigode(c); return _monta('Vô Nino', e, c, B.rosto, pc, sol, escala=.985, pele='#ecc3a7', orelha=1.08)
# ---------------------------------------------------------------- convidados (voz nova, rosto novo)
def _homem(pele, sobr, barba=None, nariz=(0., .876, .0245, .0225), olho=None, boca=None, rugas=0., topo=.96, blush='#c0654c', labio='#b5664f', **k):
    c = Cb.Cabeca(topo=topo, rosto=dict(nariz=nariz)); o = dict(cima='#140b06', meio='#43291a', baixo='#a5744a'); o.update(olho or {}); r = Ro.Rosto(c, pele=pele, blush=blush, blush_f=.34, labio=labio, labio_f=.42, olho=o, rugas=rugas, sobr=sobr, **(dict(barba=barba) if barba else {}), **(dict(boca=boca) if boca else {}), **k); return c, r
SB = lambda cor, g=1., e=0.: dict(p=((.0520, 1.0100 + e), (.0750, 1.0205 + e), (.1010, 1.0240 + e), (.1340, 1.0130 + e), (.1560, .9930 + e)), esp=tuple(x * g for x in (.0058, .0098, .0100, .0076, .0018)), cor=cor)
@functools.lru_cache(None)
def biologo():
    """biólogo de campo: cabelo cacheado curto, cavanhaque, colete e camisa verde"""
    pele = '#b07f5c'; e = E.Esq(dict(ombro=1.0, perna=1.02)); c, r = _homem(pele, SB('#1c110b', .95), barba=dict(cor='#1c120c', cor2='#3e2a1c', tinta=.55, comp=.45, fio=8000, fundo=.55, n=1800, bigode=.5)); cab, _ = K.cachos(c, '#1d120c', '#50331f', n=330, vol=.42, tam=.70, semente=8); pc = Rp.maos(e) + camisa(e, '#8fa58a', .118, semente=2, barra=.0)[0] + colete(e) + Rp.calca(e, 'tecido', Hx('#8a7a58'), folga=1.05, barra=.10, semente=6, dobra=False, cintura=.374) + Rp.bota(e, cor='#5a4030', sola='#2a2019') + cab; return _monta('Biólogo', e, c, r, pc, pele=pele)
@functools.lru_cache(None)
def ornitologo():
    """observador de aves: chapéu de aba mole, barba grisalha e binóculo no peito"""
    pele = '#dba98a'; e = E.Esq(dict(ombro=1.03, tronco=1.02)); c, r = _homem(pele, SB('#5b4b3f', 1.05), barba=dict(cor='#5f5148', cor2='#b5aaa0', comp=1.2, fio=8000, tinta=.35, tipo='cheia'), rugas=.35, nariz=(0., .876, .0260, .0245), olho=dict(cima='#10180f', meio='#33472f', baixo='#8fa77a')); ca, s = camisa(e, '#b9a878', .118, semente=7); pc = Rp.maos(e, gordo=1.03) + ca + binoculo(e, s) + Rp.calca(e, 'tecido', Hx('#5d5a45'), folga=1.05, barra=.10, semente=3, dobra=False, cintura=.374) + Rp.bota(e, cor='#4f3a2a', sola='#241b15') + chapeu(c, alt=21, copa=.006, topo=.95, aba=.070, cai=.034, tomba=-4, cor='#7d7a58', fita='#5b583d', mat='tecido', palha=False, redondo=3.0, fita_h=.020) + K.raspado(c, '#5a4a3f')[0]; return _monta('Ornitólogo', e, c, r, pc, pele=pele, orelha=1.05)
@functools.lru_cache(None)
def torcedor():
    """torcedor: camisa amarela com gola verde, rosto pintado"""
    pele = '#7d5139'; e = E.Esq(dict(ombro=1.06, tronco=1.02, braco=1.02)); c, r = _homem(pele, SB('#140c08', 1.05), nariz=(0., .8740, .0290, .0215), blush='#8c3f2e', labio='#8a4436', olho=dict(cima='#0e0704', meio='#34190d', baixo='#8a552f'))
    def faixa(m): an = np.abs(np.arctan2(m.p[:, 0], m.p[:, 2] + .012)); return m.pinta(Hx('#1f8a4c'), ss(1.36, 1.42, an) * ss(1.80, 1.74, an))
    pc = Rp.maos(e, gordo=1.04) + folgada(Rp.camiseta(e, 'malha', '#f2c21f', folga=1.10, hem=.348, manga=.108, cor_gola='#1f8a4c', estampa=faixa), e) + Rp.bracos(e) + Rp.calca(e, 'jeans', Hx('#2b4a8a'), folga=1.04, barra=.10, semente=5, dobra=False, cintura=.374) + Rp.tenis(e, cor='#e8e4da', cadarco='#2f8f55') + K.cachos(c, '#120a06', '#3a2417', n=520, vol=.24, tam=.50, semente=12)[0]; return _monta('Torcedor', e, c, r, pc, pele=pele, orelha=1.02, mats=dict(pele=dict(pele=.6), rosto=dict(pele=.6)))
@functools.lru_cache(None)
def chefe():
    """o chefe: careca dos lados grisalhos, bigode, paletó e gravata"""
    pele = '#e3b196'; e = E.Esq(dict(ombro=1.06, quadril=1.05)); c, r = _homem(pele, SB('#3a2a20', 1.25, -.002), rugas=.45, nariz=(0., .876, .0285, .0260), topo=.95, boca=dict(y=.8170, w=.0410)); cab, sol = K.calvo(c, '#5b4a3e', '#8b7868', '#40332a', fios=4); ca, s = camisa(e, '#dfe4ea', manga=0., folga=1.02, aberta=.05, botoes=None, semente=9); pc = Rp.maos(e, gordo=1.05) + ca + gravata(e, s) + Pc.jaleco(e, '#39405a', sexo='m', canetas=None, hem=.305, cracha=False, semente=6) + Rp.calca(e, 'tecido', Hx('#2f3548'), folga=1.05, barra=.092, semente=3, dobra=False, cintura=.374) + Rp.tenis(e, cor='#241a14', sola='#15100c', cadarco='#1a130e', mat='couro') + cab + K.bigode(c, '#4a3a2f', '#6d5a4b', larg=.066); return _monta('Chefe', e, c, r, pc, sol, pele=pele, orelha=1.06)
@functools.lru_cache(None)
def candango():
    """o trabalhador que ergueu Brasília: chapéu de palha, lenço e camisa de brim"""
    pele = '#a06a48'; e = E.Esq(dict(ombro=1.05, braco=1.02)); c, r = _homem(pele, SB('#1a100a', 1.05), nariz=(0., .8755, .0270, .0230), rugas=.25, blush='#a5513a', labio='#9a5240'); ca, s = camisa(e, '#7f93a6', .120, mat='jeans', semente=6, botoes='#d8d2c0'); pc = Rp.maos(e, gordo=1.06) + ca + lenco(e) + Rp.calca(e, 'jeans', Hx('#6b5a44'), folga=1.06, barra=.10, semente=8, dobra=False, cintura=.374) + Rp.bota(e, cor='#4a3424', sola='#231912') + chapeu(c, alt=20, aba=.088, cai=.004, vira=.026, cor='#c9a35c', fita='#3b2a1d') + K.raspado(c, '#160e09')[0] + K.bigode(c, '#1d130d', '#35241a', larg=.060, y=.8480); return _monta('Candango', e, c, r, pc, pele=pele, orelha=1.02)
@functools.lru_cache(None)
def papa():
    """Gregório XIII: batina branca, capa curta e gorro vermelhos, barba branca"""
    pele = '#e6bb9f'; e = E.Esq(dict(perna=.96)); c, r = _homem(pele, SB('#a9a49b', 1.1), rugas=.8, nariz=(0., .8765, .0265, .0280), barba=dict(cor='#cfcac0', cor2='#f1eee6', comp=2.1, fio=9000, tinta=.30, tipo='cheia')); ro, s = batina(e, '#ebe7dc', semente=2, faixa='#e2ddd0', botoes='#d9d3c4'); pc = Rp.maos(e) + Rp.tenis(e, cor='#8e1f22', sola='#4a1416', cadarco='#8e1f22', mat='couro') + ro + capinha(e, 'papa', '#a51f22') + par(_manga, e, 'camurca', '#a51f22', .088, .0665, .0700, .8, 5, '#e8dfcf', .006, .4, -.060, .0062) + cruz_peito(e, Pc.superf(e, CAPA['papa']), .585) + camauro(c) + K.raspado(c, '#c9c4ba')[0]; return _monta('Papa Gregório XIII', e, c, r, pc, pele=pele, orelha=1.05)
CONV = dict(tico_praia=tico_praia, tico_folia=tico_folia, polly_jaleco=polly_jaleco, polly_lua=polly_lua, teo_marcgrave=teo_marcgrave, nino_bispo=nino_bispo, biologo=biologo, ornitologo=ornitologo, torcedor=torcedor, chefe=chefe, candango=candango, papa=papa)
Pe.ELENCO.update(CONV)
