"""Graficos dos videos de janeiro: mapa do Brasil por satelite, folhinha, etiquetas de ficha, desenho a tinta, cartao de numero, grade de fotos."""
import gr as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})   # traz tambem os nomes com _ na frente
import json as _js
Contador, Carimbo, Vira = G.Contador, G.Carimbo, G.Vira
NEP = '/home/claude/work/refaz/ne/'
# ---------------------------------------------------------------- mapa por satelite com divisas (Natural Earth, dominio publico)
@functools.lru_cache(None)
def _geo(n): return _js.load(open(NEP + n + '.geojson'))['features']
def _linhas(n, cx, filtro=None):
    o = []
    for f in _geo(n):
        if filtro and not filtro(f['properties']): continue
        g = f['geometry']
        if g is None: continue
        L_ = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates'] if g['type'] in ('MultiLineString', 'Polygon') else [r for p_ in g['coordinates'] for r in p_]
        for l in L_:
            p_ = np.array(l, float)[:, :2]
            if p_[:, 0].max() < cx[0] or p_[:, 0].min() > cx[2] or p_[:, 1].max() < cx[1] or p_[:, 1].min() > cx[3]: continue
            o.append(p_)
    return o
@functools.lru_cache(None)
def estado(nome):
    f = [f for f in _geo('estados') if f['properties']['name'] == nome][0]['geometry']; return [np.array(r[0] if f['type'] == 'MultiPolygon' else r, float)[:, :2] for r in f['coordinates']]
class Base:
    """imagem de satelite com caixa (lon0, lat0, lon1, lat1) e as divisas por cima"""
    def __init__(s, arq, cx, esc=1., clara=1.12, gama=.72, estados=3, paises=6, costa=3): s.k = (arq, cx, esc, clara, gama, estados, paises, costa); s.cx = cx; s._im = None
    def im(s):
        if s._im is None:
            arq, cx, esc, cl, ga, es, pa, co = s.k; im = cv2.imread(MID + '/' + arq)[..., ::-1]; im = cv2.resize(im, None, fx=esc, fy=esc, interpolation=cv2.INTER_CUBIC) if esc != 1 else im; s.h, s.w = im.shape[:2]; lut = np.clip((np.arange(256) / 255) ** ga * 255 * cl, 0, 255).astype(np.uint8); im = np.ascontiguousarray(cv2.LUT(im, lut)); o = im.copy()
            for n, w, c, f in (('ne_10m_coastline', co, (150, 205, 230), None), ('ne_10m_admin_1_states_provinces_lines', es, (255, 236, 190), lambda p_: p_.get('ADM0_A3') == 'BRA' or p_.get('adm0_a3') == 'BRA'), ('ne_10m_admin_0_boundary_lines_land', pa, (255, 214, 120), None)):
                if w: [cv2.polylines(o, [np.round(np.stack(s.px(l[:, 0], l[:, 1]), 1) * 8).astype(np.int32)], False, c, w, cv2.LINE_AA, 3) for l in _linhas(n, cx, f)]
            s._im = cv2.addWeighted(o, .70, im, .30, 0)
        return s._im
    def px(s, lon, lat): c = s.cx; return (np.asarray(lon, float) - c[0]) / (c[2] - c[0]) * s.w, (c[3] - np.asarray(lat, float)) / (c[3] - c[1]) * s.h
BRA = Base('br2.jpg', (-96, -40, -8, 10), 1.25); PRSP = Base('prsp2.jpg', (-54., -28., -41., -21.), 1.2, estados=4)
NEB = Base('ne2.jpg', (-47., -13., -29., -.5), 1.15, estados=4); MGB = Base('mg2.jpg', (-51., -22., -36., -12.), 1.15, estados=4); EUR = Base('eu.jpg', (-15, 25, 50, 62), 1.2, estados=0); MUN = Base('mundo.jpg', (-180, -58, 180, 76), 1., estados=0, paises=2, costa=2); RSB = Base('rs.jpg', (-58.5, -34.5, -48.5, -27.), 1.2, estados=4)
class Mapa(MapaSat):
    """camera por lon/lat: chaves (t, lon, lat, largura em graus)"""
    def __init__(s, base, *k, escuro=0.): b = base.im(); s.b = base; g = base.w / (base.cx[2] - base.cx[0]); super().__init__(b, *[(t, *base.px(lo, la), wd * g) for t, lo, la, wd in k], escuro=escuro)
    def ll(s, lon, lat): return s.xy(s.b.px(lon, lat))
class Acende:
    """pinta um estado (ou varios) por cima do mapa"""
    def __init__(s, mapa, nomes, t0, t1=99., co=(255, 199, 46), f=.38): s.m, s.n, s.p = mapa, nomes if isinstance(nomes, (list, tuple)) else [nomes], (t0, t1, co, f)
    def __call__(s, im, t):
        t0, t1, co, f = s.p
        if not t0 <= t <= t1: return im
        a = min(1, (t - t0) / .4, (t1 - t) / .3); o = im.copy(); P_ = [np.round(np.stack(s.m.ll(r[:, 0], r[:, 1]), 1) * 8).astype(np.int32) for n in s.n for r in estado(n) if len(r) > 25]; cv2.fillPoly(o, P_, co, cv2.LINE_AA, 3); im = cv2.addWeighted(o, f * a, im, 1 - f * a, 0); o = im.copy(); cv2.polylines(o, P_, True, tuple(int(min(255, c + 40)) for c in co), 5, cv2.LINE_AA, 3); return cv2.addWeighted(o, a, im, 1 - a, 0)
class Ponto:
    """alfinete no mapa, com nome"""
    def __init__(s, mapa, lon, lat, tx, dx=120, dy=-90, t0=.3, t1=99., co=AM, tam=46): s.a = Aponta(lambda t: mapa.ll(lon, lat), tx, dx, dy, t0, t1, co, tam)
    def __call__(s, im, t): return s.a(im, t)
class Reta:
    """linha tracejada entre dois lugares, com a distancia no meio"""
    def __init__(s, mapa, a, b, tx, t0, d=.9, t1=99., co=(255, 255, 255), dy=-46): s.p = (mapa, a, b, tx, t0, d, t1, co, dy)
    def __call__(s, im, t):
        m_, a, b, tx, t0, d, t1, co, dy = s.p
        if not t0 <= t <= t1: return im
        u = sv(0, 1, (t - t0) / d); xa, ya = m_.ll(*a); xb, yb = m_.ll(*b); L_ = math.hypot(xb - xa, yb - ya); n = int(L_ * u / 34); im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy()
        for w, c in ((13, (15, 23, 56)), (6, co)):
            for i in range(n + 1): q0, q1 = i * 34 / L_, min((i * 34 + 20) / L_, u); q1 > q0 and cv2.line(im, (int((xa + (xb - xa) * q0) * 8), int((ya + (yb - ya) * q0) * 8)), (int((xa + (xb - xa) * q1) * 8), int((ya + (yb - ya) * q1) * 8)), c, w, cv2.LINE_AA, 3)
        return Pop(et(tx, '#ffffff', '#1b2350', 46), (xa + xb) / 2, (ya + yb) / 2 + dy, t0 + d * .6, t1)(im, t) if tx else im
# ---------------------------------------------------------------- fotos
class Lado:
    """foto inteira num quadro a direita (ou esquerda) por cima dela mesma borrada"""
    def __init__(s, arq, dur, x=960, w=900, h=900, borra=26, escuro=.45, zoom=(1., 1.06), borda=(255, 255, 255), foco=(.5, .5), y=520, giro=0.):
        im = cv2.imread(acha_midia(arq))[..., ::-1]; q = cv2.resize(im, (W // 4, int(im.shape[0] * W / 4 / im.shape[1]) + 1), interpolation=cv2.INTER_AREA); q = q if q.shape[0] >= H // 4 else cv2.resize(im, (int(im.shape[1] * H / 4 / im.shape[0]) + 1, H // 4 + 1), interpolation=cv2.INTER_AREA); oy, ox = (q.shape[0] - H // 4) // 2, (q.shape[1] - W // 4) // 2; q = q[oy:oy + H // 4, ox:ox + W // 4]; q = cv2.GaussianBlur(q, (0, 0), borra / 4); s.bg = cv2.convertScaleAbs(cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC), alpha=1 - escuro); k = min(w / im.shape[1], h / im.shape[0]); s.im = cv2.resize(im, None, fx=k * 1.12, fy=k * 1.12, interpolation=cv2.INTER_AREA); s.w, s.h = int(im.shape[1] * k), int(im.shape[0] * k); s.p = (dur, x, y, zoom, foco, borda); m_ = 9; f_ = np.zeros((s.h + 80, s.w + 80, 4), np.uint8); f_[40 - m_:40 + s.h + m_, 40 - m_:40 + s.w + m_] = (*borda, 255); s.mold = Cm.sombra(f_, dy=10, s=14, f=.45)
    def __call__(s, t):
        dur, x, y, z, fo, bo = s.p; o = s.bg.copy(); u = min(1, t / dur); zz = z[0] + (z[1] - z[0]) * u; e = 1 - (1 - min(1, t / .45)) ** 3; o = cola(np.ascontiguousarray(o), s.mold, x + (1 - e) * 60, y, 1., 0, e); k = zz / 1.12; hh, ww = s.im.shape[:2]; M_ = np.float32([[k, 0, s.w / 2 - fo[0] * ww * k], [0, k, s.h / 2 - fo[1] * hh * k]]); M_[0, 2] = np.clip(M_[0, 2], s.w - ww * k, 0); M_[1, 2] = np.clip(M_[1, 2], s.h - hh * k, 0); q = cv2.warpAffine(s.im, M_, (s.w, s.h), flags=cv2.INTER_LINEAR); x0, y0 = int(x + (1 - e) * 60 - s.w / 2), int(y - s.h / 2); q = np.dstack([q, np.full(q.shape[:2], 255, np.uint8)]); return cola(o, q, x0 + s.w / 2, y0 + s.h / 2, 1., 0, e)
def tom(f, cor=(1., 1., 1.), sat=1., esc=1.):
    """tinge uma fonte: cor multiplica, sat tira a cor, esc escurece"""
    c = np.array(cor) * esc
    def g_(t):
        im = f(t)
        if sat != 1: y = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY); im = cv2.addWeighted(im, sat, cv2.merge([y] * 3), 1 - sat, 0)
        return cv2.merge([cv2.convertScaleAbs(im[..., i], alpha=float(c[i])) for i in range(3)]) if not np.allclose(c, 1) else im
    return g_
def antiga(f): return tom(f, (1.06, .98, .82), .12)
class Numero:
    """cartao do bicho: numero gigante que entra batendo, nome ao lado"""
    def __init__(s, n, nome, t_n, t_nome, t1=99., sub='', y=560): s.n, s.no = G.titulo(n, 430, '#ffd02e'), G.titulo(nome, 118, '#ffffff', linhas=nome.split('\n') if '\n' in nome else None) if '\n' not in nome else None; s.L = nome.split('\n'); s.LI = [G.titulo(l, 122, '#ffffff') for l in s.L]; s.p = (t_n, t_nome, t1, y); s.su = _linha(sub, 48, '#ffd02e') if sub else None
    def __call__(s, im, t):
        a, b, t1, y = s.p
        if t < a: return im
        im = np.ascontiguousarray(cv2.convertScaleAbs(im, alpha=1 - .42 * min(1, (t - a) / .25) * min(1, max(0, (t1 - t) / .3)))) if t < t1 else im
        if t > t1: return im
        u = min(1, (t - a) / .22); e = 2.6 - 1.6 * (1 - (1 - u) ** 3); im = cola(im, s.n, 360, y, e, -4 * (1 - u), u * min(1, (t1 - t) / .2)); hh = 138
        for i, l in enumerate(s.LI): v = min(1, max(0, (t - b - .07 * i) / .30)); v = 1 - (1 - v) ** 3; v > 0 and (im := cola(im, l, 640 + l.shape[1] / 2 + (1 - v) * 160, y + (i - (len(s.LI) - 1) / 2) * hh, 1., 0, v * min(1, (t1 - t) / .2)))
        if s.su is not None: v = min(1, max(0, (t - b - .35) / .3)); v > 0 and (im := cola(im, s.su, 668 + s.su.shape[1] / 2, y + len(s.LI) / 2 * hh + 22, 1., 0, v * min(1, (t1 - t) / .2)))
        return im
class Fila:
    """fotos em cartoes que entram uma por vez: [(arquivo, foco, numero, tempo)]"""
    def __init__(s, itens, w=340, h=470, y=520, vao=26, misterio=(), x0=None):
        s.it = []; n = len(itens); x0 = x0 if x0 is not None else (W - n * w - (n - 1) * vao) / 2
        for i, (a, fo, num, t) in enumerate(itens):
            im = cv2.imread(acha_midia(a))[..., ::-1]; k = max(w / im.shape[1], h / im.shape[0]) * fo[2]; q = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); cx = int(np.clip(fo[0] * q.shape[1] - w / 2, 0, q.shape[1] - w)); cy = int(np.clip(fo[1] * q.shape[0] - h / 2, 0, q.shape[0] - h)); q = q[cy:cy + h, cx:cx + w].copy()
            if i in misterio: q = cv2.convertScaleAbs(cv2.GaussianBlur(q, (0, 0), 26), alpha=.42)
            sp = np.zeros((h + 60, w + 60, 4), np.uint8); sp[22:h + 38, 22:w + 38] = (255, 255, 255, 255); sp[30:h + 30, 30:w + 30, :3] = q; s.it.append((Cm.sombra(sp, dy=10, s=12, f=.4), x0 + i * (w + vao) + w / 2, y, num, t, i in misterio))
        s.h = h
    def __call__(s, im, t):
        im = np.ascontiguousarray(im)
        for i, (sp, x, y, num, t0, mi) in enumerate(s.it):
            if t < t0: continue
            u = min(1, (t - t0) / .34); e = 1 - (1 - u) ** 3; im = cola(im, sp, x, y + (1 - e) * 420 + 4 * math.sin(t * 1.6 + i), 1., (i % 2 * 2 - 1) * 1.6 * (2 - e), e); num and (im := cola(im, _tit(num, 104, '#ffd02e'), x - 118, y - s.h / 2 + 34 + (1 - e) * 420, pop(t, t0 + .12, 99, .22))); mi and (im := cola(im, _tit('?', 250, '#ffffff'), x, y + (1 - e) * 420, 1 + .04 * math.sin(t * 3)))
        return im
# ---------------------------------------------------------------- pergaminho e desenho a tinta
@functools.lru_cache(3)
def pergaminho(sem=1, cor_=(236, 219, 184)):
    r = np.random.default_rng(sem); n = np.zeros((H, W), np.float32)
    for e, a in ((6, 1.), (14, .7), (40, .5), (120, .25)): n += a * cv2.resize(r.normal(0, 1, (max(2, H * e // 1080), max(2, W * e // 1080))).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    n = n / 2.4; y, x = np.mgrid[0:H, 0:W].astype(np.float32); v = np.clip(1.10 - .42 * (((x - W / 2) / (W / 2)) ** 2 * .7 + ((y - H / 2) / (H / 2)) ** 2 * .6) ** 1.5, 0, 1.1); f = (1 + .035 * n + .012 * r.normal(0, 1, (H, W)).astype(np.float32)) * v; return np.clip(np.array(cor_, np.float32) * f[..., None], 0, 255).astype(np.uint8)
class Tinta:
    """gravura que se desenha sozinha em cima do papel: os tracos aparecem seguindo a pena"""
    def __init__(s, arq, x, y, h, t0, d=2.6, cor_=(58, 38, 24), rec=(0, 0, 1, 1), fundo_claro=True, ang=0., k=1.):
        im = cv2.imread(acha_midia(arq))[..., ::-1]; hh, ww = im.shape[:2]; im = im[int(rec[1] * hh):int(rec[3] * hh), int(rec[0] * ww):int(rec[2] * ww)]; e = h / im.shape[0]; im = cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC); g_ = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32); b = cv2.GaussianBlur(g_, (0, 0), h / 26); a = np.clip((b - g_ - 4) / 46, 0, 1) ** .8; low = np.clip((np.percentile(g_, 92) - b) / 150, 0, 1) * .34; s.a = np.clip((a * k + low - .05) / .95, 0, .96).astype(np.float32); hh, ww = s.a.shape; r = np.random.default_rng(4); n = cv2.resize(r.normal(0, 1, (9, 9)).astype(np.float32), (ww, hh), interpolation=cv2.INTER_CUBIC); yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); s.ord = np.clip(.62 * xx / ww + .30 * yy / hh + .05 * n + .04, 0, 1); s.p = (x, y, t0, d, cor_)
    def __call__(s, im, t):
        x, y, t0, d, c = s.p
        if t <= t0: return im
        u = min(1, (t - t0) / d) * 1.12; a = s.a * np.clip((u - s.ord) / .06, 0, 1); hh, ww = a.shape; x0, y0 = int(x - ww / 2), int(y - hh / 2); im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy(); A0, B0, A1, B1 = max(0, x0), max(0, y0), min(W, x0 + ww), min(H, y0 + hh); q = im[B0:B1, A0:A1].astype(np.float32); a = a[B0 - y0:B1 - y0, A0 - x0:A1 - x0, None]; im[B0:B1, A0:A1] = np.clip(q * (1 - a) + np.array(c, np.float32) * a, 0, 255).astype(np.uint8); return im
class Escreve:
    """texto manuscrito/serif que aparece letra por letra"""
    def __init__(s, tx, x, y, tam, t0, d=.8, co='#3a2618', fam='IM FELL English', it=True, neg=False, esq=False):
        sf, c = _tela(10, 10); f = lambda c: (c.select_font_face(fam, C.FONT_SLANT_ITALIC if it else C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD if neg else C.FONT_WEIGHT_NORMAL), c.set_font_size(tam)); f(c); xb, yb, w, h, xa, _ = c.text_extents(tx); sf, c = _tela(int(xa) + 40, int(tam * 1.6)); f(c); c.move_to(20, tam * 1.12); c.set_source_rgba(*cor(co)); c.show_text(tx); s.sp = _img(sf); s.p = (x if not esq else x + s.sp.shape[1] / 2, y, t0, d)
    def __call__(s, im, t):
        x, y, t0, d = s.p
        if t <= t0: return im
        u = min(1, (t - t0) / d); w = s.sp.shape[1]; sp = s.sp.copy(); k = int(w * u); r = np.clip((k + 24 - np.arange(w)) / 24., 0, 1) if u < 1 else np.ones(w); sp = (sp * r[None, :, None]).astype(np.uint8); return cola(np.ascontiguousarray(im), sp, x, y, 1.)
# ---------------------------------------------------------------- folhinha
MESC = dict(JANEIRO='#2f7fd0', FEVEREIRO='#c2185b', MARÇO='#e5403c', ABRIL='#7b4fc0', MAIO='#2f9e6a', JUNHO='#d9702f', OUTUBRO='#2f7fd0', DEZEMBRO='#1f8a5b')
def dia(mes, d, pe='', x=960, y=480, t0=0., t1=99., esc=1.25, giro=0., faixa=None): return Pop(G.folha(mes, str(d), pe, faixa or MESC.get(mes, '#e5403c')), x, y, t0, t1, giro, esc)
