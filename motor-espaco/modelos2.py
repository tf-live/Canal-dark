"""Pecas extras do filme: gramado, predio, anel de aco, latinha, foguete antigo, segundo estagio, letreiros, aba roida, Lua."""
import math, numpy as np, cv2, os
import espaco as E, modelos as Mo
from modelos import une, move, revol, disco, poli, caixa, viga, tubo, chapa, ACO, TEL, ESC, PRETO, BRANCO, CONC, GRADE, TORRE, TORREC, VERM, AMAR, SINO, SINOI, FOLHA
import cairocffi as C
M = E.material; FAM = 'Montserrat'
def _ctx(w, h, cor=None):
    s = C.ImageSurface(C.FORMAT_ARGB32, w, h); c = C.Context(s)
    if cor: c.set_source_rgba(*[int(cor[i:i + 2], 16) / 255 for i in (1, 3, 5)], 1); c.paint()
    return s, c
def _arr(s):
    s.flush(); a = np.frombuffer(s.get_data(), np.uint8).reshape(s.get_height(), s.get_stride() // 4, 4)[:, :s.get_width()].copy(); al = a[..., 3:4].astype(np.float32); rgb = np.where(al > 0, a[..., :3] * 255. / np.maximum(al, 1), 0).clip(0, 255).astype(np.uint8); return np.dstack([rgb[..., ::-1], a[..., 3]])
def quadro_tex(w, h, tex, larg_m, emi=0., rug=.8, nome=None):
    """placa em pe no plano xy (base em y=0, centrada em x), virada para +z, com textura"""
    mt = M(nome or f'tex{tex}_{emi}', (.52, .52, .52) if nome == 'campo' else (1, 1, 1), rug, 0., emi, tipo=5, par=(tex, larg_m)); return poli([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0)], mt, (0, 0, 1), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# ------------------------------------------------------------------ campo de futebol: 68 x 105 m, em pe tem 105 m de altura
def tex_campo():
    k = 12; w, h = 74 * k, 111 * k; s, c = _ctx(w, h, '#3f8a34')
    for i in range(14): c.set_source_rgba(*((.33, .60, .24, 1) if i % 2 else (.24, .50, .19, 1))); c.rectangle(0, 3 * k + i * 7.5 * k, w, 7.5 * k); c.fill()
    c.set_source_rgba(.20, .43, .17, 1); [(c.rectangle(*r), c.fill()) for r in ((0, 0, w, 3 * k), (0, h - 3 * k, w, 3 * k))]
    c.set_source_rgba(1, 1, 1, .96); c.set_line_width(.34 * k); X = lambda x: (x + 3) * k; Y = lambda y: (y + 3) * k
    def ret(x0, y0, x1, y1): c.rectangle(X(x0), Y(y0), (x1 - x0) * k, (y1 - y0) * k); c.stroke()
    ret(0, 0, 68, 105); c.move_to(X(0), Y(52.5)); c.line_to(X(68), Y(52.5)); c.stroke(); c.arc(X(34), Y(52.5), 9.15 * k, 0, 6.2832); c.stroke(); c.arc(X(34), Y(52.5), .5 * k, 0, 6.2832); c.fill()
    for a, b, sg in ((0, 16.5, 1), (105, 88.5, -1)):
        ret(13.84, min(a, b), 54.16, max(a, b)); g = a + 5.5 * sg; ret(24.84, min(a, g), 43.16, max(a, g)); c.arc(X(34), Y(a + 11 * sg), .45 * k, 0, 6.2832); c.fill(); an = math.acos(5.5 / 9.15); m0 = math.pi / 2 if sg > 0 else -math.pi / 2; c.arc(X(34), Y(a + 11 * sg), 9.15 * k, m0 - an, m0 + an); c.stroke()
    a = _arr(s); r = np.random.default_rng(1).normal(0, 6, a.shape[:2])[..., None]; a[..., :3] = np.clip(a[..., :3] + r, 0, 255); return a
def gramado():
    t = E.textura(tex_campo()); f = quadro_tex(74, 111, t, 74., rug=.95, nome='campo'); b = caixa((0, 55.5, -.75), (74, 111, 1.4), M('terra_c', (.17, .10, .06), .95)); gs = [f, b]
    for y, sg in ((3, -1), (108, 1)): # traves
        for x in (-3.66, 3.66): gs.append(tubo((x, y, 0), (x, y, 2.44), .10, BRANCO, 8))
        gs.append(tubo((-3.66, y, 2.44), (3.66, y, 2.44), .10, BRANCO, 8))
    return une(gs)
def predio(andares=17, pd=3.065):
    """predio residencial de 17 andares, do tamanho da nave"""
    r = np.random.default_rng(4); par = M('pred_par', (.34, .30, .25), .85, tipo=6); cla = M('pred_cla', (.46, .44, .41), .8, tipo=6); vid = M('pred_vid', (.05, .08, .11), .12, .3); vil = M('pred_vil', (.60, .44, .24), .5, 0., .35); gs = [caixa((0, andares * pd / 2, 0), (15, andares * pd, 12), par), caixa((0, andares * pd + .4, 0), (15.6, .8, 12.6), cla), caixa((1.5, andares * pd + 2., 0), (5, 3.2, 5), cla)]
    for i in range(andares):
        y = i * pd; gs.append(caixa((0, y + .12, 0), (15.35, .24, 12.35), cla))
        for x in (-5.4, -1.8, 1.8, 5.4):
            for z, sg in ((6., 1), (-6., -1)): gs.append(caixa((x, y + 1.75, z + sg * .02), (2.1, 1.5, .12), vil if r.random() < .16 else vid))
            if i and abs(x) > 3: gs += [caixa((x, y + .55, 6.75), (3.0, .9, .08), cla), caixa((x, y + .10, 6.45), (3.0, .16, .95), cla), caixa((x - 1.5, y + .55, 6.4), (.08, .9, .8), cla), caixa((x + 1.5, y + .55, 6.4), (.08, .9, .8), cla)]
        for z in (-3, 0, 3):
            for sg in (-1, 1): gs.append(caixa((sg * 7.52, y + 1.75, z), (.12, 1.4, 1.5), vil if r.random() < .12 else vid))
    return une(gs)
# ------------------------------------------------------------------ parede de aco: anel fino com espessura de verdade
def anel(esp=.004, r=4.5, h=3.2, a0=0., a1=360., n=360):
    ac = M('aco_anel', (.74, .77, .81), .34, .80); x = r - esp; f = revol([(r, 0), (r, .9), (r, 1.83), (r, h)], n, ac, a0, a1); d = revol([(x, 0), (x, 1.83), (x, h)], n, ac, a0, a1, vira=True, ao=.8); b = revol([(x, h), (r, h)], n, M('corte', (.80, .79, .77), .45, 1.), a0, a1); b[1][:] = (0, 1, 0); return une([f, d, b])
def lata(tex=None, corte=False):
    """latinha de refrigerante (6,6 cm de diametro, 12,2 cm): marca inventada"""
    if tex is None:
        k = 1600; s, c = _ctx(k, 900, '#1b57d6'); g = C.LinearGradient(0, 0, 0, 900); g.add_color_stop_rgba(0, .10, .30, .85, 1); g.add_color_stop_rgba(1, .04, .13, .52, 1); c.set_source(g); c.paint()
        for j in range(2): # onda e letras em dois lados
            ox = j * 800; c.move_to(ox, 560); c.curve_to(ox + 260, 420, ox + 520, 760, ox + 800, 560); c.line_to(ox + 800, 700); c.curve_to(ox + 520, 900, ox + 260, 560, ox, 700); c.close_path(); c.set_source_rgba(.16, .78, 1., 1); c.fill()
            c.select_font_face(FAM, 0, C.FONT_WEIGHT_BOLD); c.set_font_size(190); x, y, w, h, *_ = c.text_extents('REFRI'); c.move_to(ox + 400 - w / 2 - x, 400); c.text_path('REFRI'); c.set_source_rgba(1, 1, 1, 1); c.fill()
            r = np.random.default_rng(j); [(c.arc(ox + r.uniform(20, 780), r.uniform(80, 860), r.uniform(5, 16), 0, 6.2832), c.set_source_rgba(1, 1, 1, .5), c.fill()) for _ in range(26)]
        a = _arr(s); tex = E.textura(a)
    al = M('aluminio', (.74, .74, .75), .26, 1.); mt = M('lata_tex', (1, 1, 1), .28, .35, 0., tipo=5, par=(tex, .21)); r, h = .033, .122
    co = revol([(r, .010), (r, .106)], 96, mt); co[2][:, 0] = np.tile(np.linspace(1, 0, 97), 2); co[2][:, 1] = np.repeat([1., 0.], 97)
    gs = [co, revol([(.024, 0), (.026, .0015), (.031, .006), (r, .010)], 96, al), revol([(r, .106), (.0315, .1105), (.0275, .1165), (.0270, .1185), (.0282, .1195), (.0282, .1205), (.0272, .1212), (.0262, .1205), (.0258, .1165)], 96, al), disco(.0, .0258, .1165, 64, al, 1)]
    if not corte: # tampa com anelzinho
        t = np.linspace(0, 2 * np.pi, 25); P = np.c_[.0062 * np.cos(t) + .007, np.full(25, .1180), .0082 * np.sin(t)]; gs += [tubo(P[i], P[i + 1], .0011, al, 6) for i in range(24)]
    return une(gs)
def tubo_fino(r, esp, h, mat, n=360):
    x = r - esp; f = revol([(r, 0), (r, h)], n, mat); d = revol([(x, 0), (x, h)], n, mat, vira=True, ao=.8); b = revol([(x, h), (r, h)], n, M('corte2', (.80, .80, .82), .4, 1.)); b[1][:] = (0, 1, 0); return une([f, d, b])
# ------------------------------------------------------------------ foguete generico de antigamente (dois estagios e bico)
BRV = lambda: M('velho_br', (.36, .36, .35), .5, 0.)
def velho_1():
    b = BRV(); gs = [revol([(1.9, 0), (1.9, 7), (1.9, 14), (1.9, 21), (1.9, 25)], 56, b), revol([(1.915, 4), (1.915, 7.5)], 56, PRETO), revol([(1.915, 18), (1.915, 20)], 56, PRETO), disco(0, 1.9, .4, 40, ESC, -1), disco(0, 1.9, 25, 40, ESC, 1), revol([(1.6, 25), (1.55, 25.9)], 40, GRADE)] + [move(Mo.sino(.62, 1.5, .14), E.T(x, -1., z)) for x, z in ((.85, .85), (-.85, .85), (.85, -.85), (-.85, -.85))]
    for a in (45, 135, 225, 315): gs.append(move(chapa([(0, 0), (0, 4.4), (.4, 4.3), (1.7, .6), (1.7, 0)], .14, b, b), E.R('y', a) @ E.T(1.85, 0, 0)))
    return une(gs)
def velho_2():
    b = BRV(); r = 1.45; return une([revol([(1.9, 0), (1.9, .6), (r, 2.4), (r, 5.5), (r, 9), (r, 12)], 56, b), revol([(r + .012, 9.6), (r + .012, 10.8)], 56, VERM), revol([(r, 12), (r * .98, 13.2), (r * .80, 15.4), (r * .45, 17.4), (.02, 18.6)], 48, b), disco(0, 1.9, .05, 40, ESC, -1), move(Mo.sino(.75, 1.9, .16), E.T(0, -1.4, 0))])
def estagio_f():
    """segundo estagio generico: cilindro branco com um bocal grande"""
    b = BRV(); return une([revol([(1.83, 0), (1.83, 4), (1.83, 8), (1.83, 11.4)], 64, b), disco(0, 1.83, .1, 40, ESC, -1), revol([(1.83, 11.4), (1.5, 12.0), (.4, 12.4), (.01, 12.4)], 48, ESC), move(Mo.sino(1.5, 3.3, .2), E.T(0, -3.0, 0)), revol([(1.845, 8.3), (1.845, 9.1)], 64, PRETO)])
# ------------------------------------------------------------------ letreiro curvo colado no aco (lado das costas = -x) ou nas telhas
def tex_letra(linhas, w=1024, h=512, cor=(.05, .05, .06), fam=FAM):
    s, c = _ctx(w, h); n = len(linhas); y = 0
    for t, tam, yc in linhas: c.select_font_face(fam, 0, C.FONT_WEIGHT_BOLD); c.set_font_size(tam); x, yb, tw, th, *_ = c.text_extents(t); c.move_to(w / 2 - tw / 2 - x, yc - th / 2 - yb); c.text_path(t); c.set_source_rgba(*cor, 1); c.fill()
    return _arr(s)
def decalque(tex, larg, alt, y0, ang=180., r=4.5, nome='dec', folga=.012):
    """retangulo curvo de `larg` m por `alt` m, base em y0, centro no angulo ang"""
    mt = M(nome, (1, 1, 1), .55, .1, 0., tipo=5, par=(tex, larg)); d = math.degrees(larg / 2 / r); n = 32; g = revol([(r + folga, y0), (r + folga, y0 + alt)], n, mt, ang - d, ang + d); g[2][:, 0] = np.tile(np.linspace(1, 0, n + 1), 2); g[2][:, 1] = np.repeat([1., 0.], n + 1); return g
# ------------------------------------------------------------------ aba da frente comida pelo calor (voo 4)
def aba_roida(nivel=.5, sem=3):
    n = 90; r = np.random.default_rng(sem); cont = np.array([(0, 0), (.9, 6.9), (1.7, 6.6), (3.35, 2.9), (3.3, .5), (2.9, 0)], float); from matplotlib.path import Path; P = Path(cont); xs = np.linspace(0, 3.4, n + 1); ys = np.linspace(0, 7, 2 * n + 1); q = r.random((40, 24)).astype(np.float32); f = cv2.resize(q, (n, 2 * n), interpolation=cv2.INTER_CUBIC) * .55 + cv2.resize(r.random((90, 50)).astype(np.float32), (n, 2 * n), interpolation=cv2.INTER_CUBIC) * .3; X, Y = np.meshgrid((xs[:-1] + xs[1:]) / 2, (ys[:-1] + ys[1:]) / 2); d = np.hypot((X - .35) / 1.1, (Y - 1.9) / 2.3); viv = P.contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape) & (d + f * .75 > nivel * 1.55); gs = []; e = .16; pts, nor, at, tr, mt = [], [], [], [], []; b = 0
    for j, i in zip(*np.nonzero(viv)):
        x0, x1, y0, y1 = xs[i], xs[i + 1], ys[j], ys[j + 1]; bor = float(np.clip(1.4 - (d[j, i] + f[j, i] * .75 - nivel * 1.55) * 3.2, 0, 1.5))
        for z, nz, m_ in ((e, 1, TEL), (-e, -1, TEL)): pts += [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]; nor += [(0, 0, nz)] * 4; at += [(x0, y0, 1, bor), (x1, y0, 1, bor), (x1, y1, 1, bor), (x0, y1, 1, bor)]; tr += [(b, b + 1, b + 2), (b, b + 2, b + 3)]; mt += [m_] * 2; b += 4
        for dj, di, a, c_ in ((0, 1, (x1, y0), (x1, y1)), (0, -1, (x0, y1), (x0, y0)), (1, 0, (x1, y1), (x0, y1)), (-1, 0, (x0, y0), (x1, y0))):
            jj, ii = j + dj, i + di
            if 0 <= jj < viv.shape[0] and 0 <= ii < viv.shape[1] and viv[jj, ii]: continue
            pts += [(*a, e), (*a, -e), (*c_, -e), (*c_, e)]; nor += [(di, dj, 0)] * 4; at += [(0, 0, 1, bor)] * 4; tr += [(b, b + 1, b + 2), (b, b + 2, b + 3)]; mt += [M('borda_q', (.10, .07, .05), .7, .2)] * 2; b += 4
    return np.array(pts, float), np.array(nor, float), np.array(at, float), np.array(tr, np.int32), np.array(mt, np.int32)
# ------------------------------------------------------------------ Lua
def _lua_tex():
    r = np.random.default_rng(9); w, h = 2048, 1024; y, x = np.mgrid[0:h, 0:w]; lo = x / w * 2 * np.pi; la = np.pi / 2 - y / h * np.pi; P = np.stack([np.cos(la) * np.cos(lo), np.sin(la), np.cos(la) * np.sin(lo)], -1).astype(np.float32); s = np.zeros((h, w), np.float32)
    def ru(g, a, z):
        q = r.random((g, 2 * g)).astype(np.float32); return a * cv2.resize(np.hstack([q, q[:, :2]]), (w + 40, h), interpolation=cv2.INTER_CUBIC)[:, :w]
    base = ru(6, .5, 0) + ru(12, .3, 0) + ru(30, .2, 0); mar = E.suave(.50, .62, base); alb = .62 - .26 * mar + (ru(80, .10, 0) - .05) + (ru(200, .10, 0) - .05); alt = ru(60, .02, 0)
    for _ in range(420):
        c = r.normal(0, 1, 3); c /= np.linalg.norm(c); R_ = .012 * r.pareto(1.7) + .010; R_ = min(R_, .14); d = np.arccos(np.clip(P @ c.astype(np.float32), -1, 1)) / R_; k = np.exp(-((d - 1) / .16) ** 2); f = d < 1; alt += (k * .5 - f * .6 * (1 - d ** 2)) * R_ * .5; alb += k * .05 + np.exp(-(d / 2.4) ** 2) * (.05 if R_ > .02 else .02) * r.uniform(-.4, 1)
    gx = cv2.Sobel(alt, cv2.CV_32F, 1, 0, ksize=3); sh = np.clip(1 + gx * 9, .6, 1.4); c = np.clip(alb * sh, .05, 1) ** (1 / 2.2) * 235; return np.dstack([c, c * .985, c * .96, np.full_like(c, 255)]).astype(np.uint8)
def lua(n=220):
    a = '/home/claude/work/starship/cache/lua.png'
    if not os.path.exists(a): cv2.imwrite(a, _lua_tex()[..., [2, 1, 0, 3]])
    t = E.textura(cv2.imread(a, cv2.IMREAD_UNCHANGED)[..., [2, 1, 0, 3]]); mt = M('lua', (1, 1, 1), .95, 0., 0., tipo=5, par=(t, 6.28)); g = revol([(math.sin(a), -math.cos(a)) for a in np.linspace(.0005, math.pi - .0005, n // 2)], n, mt); k = n // 2; g[2][:, 0] = np.tile(np.linspace(0, 1, n + 1), k); g[2][:, 1] = np.repeat(np.linspace(1, 0, k), n + 1); return g
