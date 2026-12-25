"""Mapas desenhados por nos a partir de contornos livres (GSHHS e limites estaduais do pacote basemap-data)."""
import os, math, functools
import numpy as np, cv2, cairocffi as C
B = '/tmp/bm/x/mpl_toolkits/basemap_data/'
@functools.lru_cache(None)
def linhas(nome, res='i', caixa=(-120, -60, 20, 40), area=0.):
    """[(tipo, Nx2 lon lat)] que tocam a caixa lon0, lat0, lon1, lat1"""
    o = []; dat = open(f'{B}{nome}_{res}.dat', 'rb').read()
    for l in open(f'{B}{nome}meta_{res}.dat'):
        q = l.split()
        if len(q) < 7: continue
        ti, ar, n, s, no, off, nb = int(q[0]), float(q[1]), int(q[2]), float(q[3]), float(q[4]), int(q[5]), int(q[6])
        if s > caixa[3] or no < caixa[1] or (ti >= 0 and ar < area): continue
        p = np.frombuffer(dat, '<f4', nb // 4, off).reshape(-1, 2).astype(float).copy(); lo = p[:, 0]; lo[lo > 180] -= 360 if lo.min() > 180 or nome != 'gshhs' else 0
        for d in ((0, -360) if lo.max() > 180 else (0,)):
            if lo.max() + d >= caixa[0] and lo.min() + d <= caixa[2]: o.append((ti, np.c_[lo + d, p[:, 1]]))
    return o
class Mapa:
    """projecao simples: lon0..lon1 na largura, centrada em lat"""
    def __init__(s, lon0, lon1, lat, w=1920, h=1080, res='i', area=0.):
        s.w, s.h, s.lon0, s.lat = w, h, lon0, lat; s.k = w / (lon1 - lon0); s.kl = s.k / math.cos(math.radians(lat)); s.cx = (lon0, lat + h / 2 / s.kl, lon1, lat - h / 2 / s.kl); s.res, s.area = res, area; s.caixa = (lon0 - 3, s.cx[3] - 3, lon1 + 3, s.cx[1] + 3)
    def xy(s, lon, lat): return (np.asarray(lon, float) - s.lon0) * s.k, s.h / 2 - (np.asarray(lat, float) - s.lat) * s.kl
    def _cam(s, c, P): x, y = s.xy(P[:, 0], P[:, 1]); c.move_to(x[0], y[0]); [c.line_to(a, b) for a, b in zip(x[1:], y[1:])]
    def terra(s, esc=1):
        """mascara da terra firme 0..255"""
        sf = C.ImageSurface(C.FORMAT_A8, s.w * esc, s.h * esc); c = C.Context(sf); c.scale(esc, esc)
        for ti, P in linhas('gshhs', s.res, s.caixa, s.area):
            s._cam(c, P); c.close_path(); c.set_operator(C.OPERATOR_OVER if ti in (1, 3) else C.OPERATOR_CLEAR); c.set_source_rgba(1, 1, 1, 1); c.fill()
        sf.flush(); return np.frombuffer(sf.get_data(), np.uint8).reshape(s.h * esc, -1)[:, :s.w * esc].copy()
    def traco(s, nome, larg=2., esc=1):
        sf = C.ImageSurface(C.FORMAT_A8, s.w * esc, s.h * esc); c = C.Context(sf); c.scale(esc, esc); c.set_line_width(larg); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgba(1, 1, 1, 1)
        for ti, P in linhas(nome, s.res, s.caixa, s.area): s._cam(c, P); c.stroke()
        sf.flush(); return np.frombuffer(sf.get_data(), np.uint8).reshape(s.h * esc, -1)[:, :s.w * esc].copy()
    def regiao(s, sementes, esc=2):
        """mascaras (uma por semente lon, lat) separadas pelas divisas de estado, pais e costa"""
        t = s.terra(esc); d = np.maximum(s.traco('states', 3.4 / esc, esc), s.traco('countries', 3.4 / esc, esc)); K = np.concatenate([P for ti, P in linhas('gshhs', s.res, s.caixa, 50.) if ti == 1]); d = d.copy()
        for _, P in linhas('states', s.res, s.caixa): # emenda a ponta da divisa ate a costa
            for e in (P[0], P[-1]):
                q = K - e; k = int(np.argmin((q ** 2).sum(1))); f = K[k]
                if (q[k] ** 2).sum() < .45 ** 2: g = f + (f - e) / max(1e-6, float(np.hypot(*(f - e)))) * .06; (xa, xb), (ya, yb) = s.xy([e[0], g[0]], [e[1], g[1]]); cv2.line(d, (int(xa * esc), int(ya * esc)), (int(xb * esc), int(yb * esc)), 255, 4); fx, fy = s.xy(f[0], f[1]); cv2.circle(d, (int(fx * esc), int(fy * esc)), 7, 255, -1)
        livre = ((t > 127) & (d < 90)).astype(np.uint8); o = []
        for lo, la in sementes:
            x, y = s.xy(lo, la); m = livre.copy(); ms = np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8); cv2.floodFill(m, ms, (int(x * esc), int(y * esc)), 2, 0, 0, 4); q = cv2.dilate((m == 2).astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))); q = np.minimum(q, t); o.append(cv2.resize(q, (s.w, s.h), interpolation=cv2.INTER_AREA))
        return o
NE = dict(MA=(-45.3, -5.0), PI=(-42.5, -7.5), CE=(-39.5, -5.2), RN=(-36.6, -5.8), PB=(-36.8, -7.1), PE=(-37.8, -8.3), AL=(-36.6, -9.6), SE=(-37.4, -10.6), BA=(-41.5, -12.5))
