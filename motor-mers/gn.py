"""Graficos do video do El Nino: Pacifico no meio do mapa, gangorra da pressao, prato de sopa, corte do oceano, termometro, gente, celular, boias."""
import gk as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})
QUE, MOR, FRI, FUN = '#ff5a36', '#ffb03b', '#2f86e6', '#123a86'
# ---------------------------------------------------------------- mapa com o Pacifico no meio (longitude de 0 a 360)
class BasePac:
    """imagem de satelite com caixa (lon0, lat0, lon1, lat1), longitudes de 0 a 360, e a costa por cima"""
    def __init__(s, arq, cx, esc=1., clara=1.12, gama=.72, costa=2, paises=0): s.k = (arq, esc, clara, gama, costa, paises); s.cx = cx; s._im = None
    def im(s):
        if s._im is None:
            arq, esc, cl, ga, co, pa = s.k; im = cv2.imread(arq if '/' in arq else MID + '/' + arq)[..., ::-1]; im = cv2.resize(im, None, fx=esc, fy=esc, interpolation=cv2.INTER_CUBIC) if esc != 1 else im; s.h, s.w = im.shape[:2]
            lut = np.clip((np.arange(256) / 255) ** ga * 255 * cl, 0, 255).astype(np.uint8); im = np.ascontiguousarray(cv2.LUT(im, lut)); o = im.copy(); cx = s.cx
            for n, w, c in (('ne_10m_coastline', co, (150, 205, 230)), ('ne_10m_admin_0_boundary_lines_land', pa, (255, 214, 120))):
                if not w: continue
                for l in _linhas(n, (-180, cx[1], 180, cx[3])):
                    lo = np.where(l[:, 0] < 0, l[:, 0] + 360, l[:, 0])
                    if lo.max() < cx[0] or lo.min() > cx[2]: continue
                    k = np.flatnonzero(np.abs(np.diff(lo)) > 180) + 1
                    for a, b in zip(np.r_[0, k], np.r_[k, len(lo)]):
                        if b - a > 1: cv2.polylines(o, [np.round(np.stack(s.px(lo[a:b], l[a:b, 1]), 1) * 8).astype(np.int32)], False, c, w, cv2.LINE_AA, 3)
            s._im = cv2.addWeighted(o, .70, im, .30, 0)
        return s._im
    def px(s, lon, lat): c = s.cx; return (np.asarray(lon, float) % 360 - c[0]) / (c[2] - c[0]) * s.w, (c[3] - np.asarray(lat, float)) / (c[3] - c[1]) * s.h
def seta(c, x0, y0, x1, y1, co, w=10, u=1., borda=AZ):
    if u <= 0 or abs(x1 - x0) + abs(y1 - y0) < 4: return
    x1, y1 = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; a = math.atan2(y1 - y0, x1 - x0); r = w * 2.7; c.set_line_cap(C.LINE_CAP_ROUND)
    for co_, k in ((borda, w + 8), (co, w)): c.set_source_rgba(*cor(co_)); c.set_line_width(k); c.move_to(x0, y0); c.line_to(x1 - r * .5 * math.cos(a), y1 - r * .5 * math.sin(a)); c.stroke()
    c.move_to(x1, y1); c.line_to(x1 - r * math.cos(a - .5), y1 - r * math.sin(a - .5)); c.line_to(x1 - r * math.cos(a + .5), y1 - r * math.sin(a + .5)); c.close_path(); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgba(*cor(borda)); c.set_line_width(4); c.stroke()
def _grupo(c, u, f, dy=40):
    c.save(); c.translate(0, (1 - u) * dy); c.push_group(); f(); c.pop_group_to_source(); c.paint_with_alpha(u); c.restore()
# ---------------------------------------------------------------- gangorra da pressao
def gangorra(ang, t0=0., cx=960, cy=520, L=520, esq='AUSTRÁLIA', dir_='TAITI', t1=99.):
    """ang(t) em graus (positivo = lado direito sobe). Lado alto = pressao alta"""
    def f(c, t):
        u = sv(t0, t0 + .5, t) * (1 - sv(t1 - .3, t1, t))
        if u <= 0: return
        a = math.radians(ang(t))
        def d():
            c.save(); c.translate(cx, cy)
            c.move_to(-78, 170); c.line_to(78, 170); c.line_to(0, 8); c.close_path(); c.set_source_rgba(*cor('#2a3566')); c.fill_preserve(); c.set_source_rgba(*cor(BR)); c.set_line_width(6); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
            c.save(); c.rotate(-a); redondo(c, -L, -17, 2 * L, 34, 17); c.set_source_rgba(*cor(AM)); c.fill_preserve(); c.set_source_rgba(*cor(AZ)); c.set_line_width(6); c.stroke(); c.restore()
            for sg, nome in ((-1, esq), (1, dir_)):
                x = sg * (L - 80) * math.cos(a); y = -sg * (L - 80) * math.sin(a); alto, baixo = y < -10, y > 10
                c.arc(x, y - 92, 70, 0, 6.2832); c.set_source_rgba(*cor(VM if alto else FRI if baixo else '#8892b8')); c.fill_preserve(); c.set_source_rgba(*cor(BR)); c.set_line_width(6); c.stroke()
                texto(c, 'ALTA' if alto else 'BAIXA' if baixo else '=', x, y - 92, 34 if (alto or baixo) else 60, BR)
                texto(c, nome, x, y + 62, 44, BR, contorno=AZ, w=9)
            c.restore()
        _grupo(c, u, d)
    return f
# ---------------------------------------------------------------- prato de sopa
def prato(sopro, t0=0., cx=960, cy=560, R=440, t1=99.):
    """prato visto de lado; sopro(t) de 0 a 1 = quanto a sopa se amontoa na borda da direita"""
    def f(c, t):
        u = sv(t0, t0 + .5, t) * (1 - sv(t1 - .3, t1, t))
        if u <= 0: return
        s = sopro(t)
        def d():
            c.save(); c.translate(cx, cy)
            def forma(): c.move_to(-R, 0); c.curve_to(-R * .74, 215, R * .74, 215, R, 0)
            redondo(c, -150, 150, 300, 30, 12); c.set_source_rgba(*cor('#d7dcef')); c.fill()
            c.save(); forma(); c.close_path(); c.clip(); yl, yr = 30 + 62 * s, 30 - 26 * s; n = 36; c.move_to(-R, 300)
            for i in range(n + 1):
                k = i / n; c.line_to(-R + 2 * R * k, yl + (yr - yl) * k ** 1.7 + (3 + 5 * s) * math.sin(k * 15 - t * 6))
            c.line_to(R, 300); c.close_path(); c.set_source_rgba(*cor('#f08a2a')); c.fill(); c.restore()
            forma(); c.set_source_rgba(*cor(BR)); c.set_line_width(14); c.set_line_cap(C.LINE_CAP_ROUND); c.stroke()
            for sg in (-1, 1): c.move_to(sg * R, 0); c.line_to(sg * (R + 70), -12); c.stroke()
            if s > .03:
                for j in range(3):
                    ph = (t * 1.5 + j * .37) % 1; y = -92 - j * 40; x = -R - 210 + 60 * j + ph * 330; c.set_source_rgba(*cor(BR, .9 * min(1., s * 2) * math.sin(ph * 3.1416))); c.set_line_width(10); c.move_to(x, y); c.curve_to(x + 60, y - 16, x + 110, y + 16, x + 170, y); c.stroke()
            c.restore()
        _grupo(c, u, d)
    return f
# ---------------------------------------------------------------- corte do Pacifico
def nuvem(c, x, y, e=1., chuva=1., t=0.):
    c.set_source_rgba(*cor('#eef3ff'))
    for dx, dy, r in ((-58, 8, 40), (-14, -18, 54), (40, -4, 46), (84, 14, 32)): c.arc(x + dx * e, y + dy * e, r * e, 0, 6.2832); c.fill()
    redondo(c, x - 92 * e, y + 4 * e, 206 * e, 44 * e, 22 * e); c.fill()
    if chuva > .05:
        c.set_line_width(6 * e); c.set_line_cap(C.LINE_CAP_ROUND)
        for j in range(7):
            ph = (t * 1.9 + j * .29) % 1; xx = x + (-78 + j * 28) * e; yy = y + (58 + ph * 90) * e; c.set_source_rgba(*cor(NE_, chuva * (1 - ph) * .95)); c.move_to(xx, yy); c.line_to(xx - 8 * e, yy + 26 * e); c.stroke()
def corte(est, vento, t0=0., x0=250, x1=1670, y0=500, y1=850, t1=99., rot=True):
    """corte do Pacifico. est(t): 0 = agua quente amontoada do lado da Asia, 1 = escorreu para a America; vento(t) de 0 a 1"""
    def f(c, t):
        u = sv(t0, t0 + .5, t) * (1 - sv(t1 - .3, t1, t))
        if u <= 0: return
        e, v, w = est(t), vento(t), x1 - x0
        def d():
            for xa, nome in ((x0 - 150, 'ÁSIA'), (x1, 'AMÉRICA')):
                redondo(c, xa, y0 - 46, 150, y1 - y0 + 46, 14); c.set_source_rgba(*cor('#6b4a2e')); c.fill_preserve(); c.set_source_rgba(*cor(AZ)); c.set_line_width(5); c.stroke(); redondo(c, xa, y0 - 46, 150, 30, 12); c.set_source_rgba(*cor('#3f9a4f')); c.fill()
                if rot: texto(c, nome, xa + 75, y0 - 86, 40, BR, contorno=AZ, w=9)
            c.rectangle(x0, y0, w, y1 - y0); c.set_source_rgba(*cor(FUN)); c.fill()
            hl, hr = 215 - 125 * e, 38 + 132 * e; n = 40; c.move_to(x0, y0); c.line_to(x1, y0)
            for i in range(n + 1):
                k = 1 - i / n; q = k * k * (3 - 2 * k); c.line_to(x0 + w * k, y0 + hl + (hr - hl) * q + 5 * math.sin(k * 10 + t * 1.4))
            c.close_path(); g = C.LinearGradient(0, y0, 0, y0 + 230); g.add_color_stop_rgba(0, *cor(QUE)); g.add_color_stop_rgba(1, *cor(MOR)); c.set_source(g); c.fill()
            c.rectangle(x0, y0, w, y1 - y0); c.set_source_rgba(*cor(AZ)); c.set_line_width(5); c.stroke()
            c.set_source_rgba(*cor(BR, .9)); c.set_line_width(5); c.move_to(x0, y0)
            for i in range(61): c.line_to(x0 + w * i / 60, y0 + 4 * math.sin(i * .9 + t * 2.2))
            c.stroke()
            if rot: texto(c, 'ÁGUA QUENTE', x0 + w * (.22 + .5 * e), y0 + 62, 40, BR, contorno='#7a1f10', w=8); texto(c, 'ÁGUA FRIA', x0 + w * (.72 - .44 * e), y1 - 56, 38, '#bfd9ff')
            for j in range(3):
                xa = x1 - 140 - j * 430; L_ = 300 * v; seta(c, xa, y0 - 112, xa - L_, y0 - 112, BR, 12, 1.) if L_ > 70 else None
            nuvem(c, x0 + w * (.13 + .50 * e), y0 - 345, 1.15, 1., t)
        _grupo(c, u, d)
    return f
# ---------------------------------------------------------------- termometro
def termometro(niv, t0=0., x=700, ya=250, yb=800, t1=99., marca=None):
    """niv(t) de 0 a 1 enche o tubo; marca = (nivel, texto) risco de referencia"""
    def f(c, t):
        u = sv(t0, t0 + .45, t) * (1 - sv(t1 - .3, t1, t))
        if u <= 0: return
        k = niv(t)
        def d():
            redondo(c, x - 44, ya - 44, 88, yb - ya + 60, 44); c.set_source_rgba(*cor(BR)); c.fill_preserve(); c.set_source_rgba(*cor(AZ)); c.set_line_width(7); c.stroke()
            c.arc(x, yb + 40, 92, 0, 6.2832); c.set_source_rgba(*cor(BR)); c.fill_preserve(); c.set_source_rgba(*cor(AZ)); c.stroke()
            c.arc(x, yb + 40, 70, 0, 6.2832); c.set_source_rgba(*cor(VM)); c.fill()
            yt = yb - (yb - ya) * k; redondo(c, x - 24, yt, 48, yb - yt + 40, 22); c.set_source_rgba(*cor(VM)); c.fill()
            c.set_source_rgba(*cor(AZ)); c.set_line_width(5)
            for i in range(1, 9): yy = yb - (yb - ya) * i / 8; c.move_to(x + 48, yy); c.line_to(x + (86 if i % 2 == 0 else 68), yy); c.stroke()
            if marca: yy = yb - (yb - ya) * marca[0]; c.set_source_rgba(*cor(NE_)); c.set_line_width(7); c.set_dash([16, 10]); c.move_to(x - 150, yy); c.line_to(x + 150, yy); c.stroke(); c.set_dash([]); texto(c, marca[1], x - 150 - 110, yy, 38, BR, contorno=AZ, w=8)
        _grupo(c, u, d)
    return f
# ---------------------------------------------------------------- gente (um em cada vinte)
def gente(t0, tum, um=13, cols=10, n=20, x0=312, y0=330, dx=144, dy=262, co=BR, t1=99.):
    """n bonequinhos entram em fila; o de numero `um` fica vermelho em tum"""
    def f(c, t):
        s_ = 1 - sv(t1 - .3, t1, t)
        if t < t0 or s_ <= 0: return
        c.push_group()
        for i in range(n):
            ti = t0 + i * .045; u = pop(t, ti, 99., .3) if t >= ti else 0
            if u <= 0: continue
            x, y = x0 + (i % cols) * dx, y0 + (i // cols) * dy; v = sv(tum, tum + .25, t) if i == um else 0.; e = u * (1 + .22 * math.sin(min(1., (t - tum) / .5) * 3.1416) * (i == um and t >= tum))
            r_, g_, b_, _ = cor(co); R_, G_, B_, _ = cor(VM); c.save(); c.translate(x, y); c.scale(e, e)
            for esc_, k_ in ((1.16, None), (1., 1)):
                c.save(); c.scale(esc_, esc_) if k_ is None else None; c.set_source_rgba(*(cor(AZ) if k_ is None else (r_ + (R_ - r_) * v, g_ + (G_ - g_) * v, b_ + (B_ - b_) * v, 1.)))
                c.arc(0, -72, 30, 0, 6.2832); c.fill(); redondo(c, -40, -34, 80, 118, 34); c.fill(); c.restore()
            c.restore()
        c.pop_group_to_source(); c.paint_with_alpha(s_)
    return f
# ---------------------------------------------------------------- celular com o SMS
def celular(t_num, t_cep, t_env, t_al, x=960, y=500, t0=0., cep='01001-000', t1=99.):
    """celular: o numero 40199 e o CEP sao digitados, a mensagem sai, e chega o aviso"""
    def f(c, t):
        u = sv(t0, t0 + .45, t) * (1 - sv(t1 - .3, t1, t))
        if u <= 0: return
        def d():
            w, h = 470, 840; xa, ya = x - w / 2, y - h / 2
            redondo(c, xa, ya, w, h, 58); c.set_source_rgba(*cor('#10131f')); c.fill_preserve(); c.set_source_rgba(*cor(BR)); c.set_line_width(7); c.stroke()
            redondo(c, xa + 20, ya + 20, w - 40, h - 40, 42); c.set_source_rgba(*cor('#eef1f8')); c.fill(); redondo(c, x - 60, ya + 34, 120, 22, 11); c.set_source_rgba(*cor('#10131f')); c.fill()
            texto(c, 'Nova mensagem', x, ya + 104, 34, '#30364f'); c.set_source_rgba(*cor('#c9cfe2')); c.set_line_width(3); c.move_to(xa + 44, ya + 140); c.line_to(xa + w - 44, ya + 140); c.stroke()
            _esq(c, 'Para:', xa + 50, ya + 186, 32, '#6a7190'); nm = '40199'[:max(0, int((t - t_num) / .13) + 1)] if t >= t_num else ''
            if nm: _esq(c, nm, xa + 150, ya + 186, 44, AZ)
            c.move_to(xa + 44, ya + 228); c.line_to(xa + w - 44, ya + 228); c.set_source_rgba(*cor('#c9cfe2')); c.stroke()
            tx = cep[:max(0, int((t - t_cep) / .11) + 1)] if t >= t_cep else ''; ev = sv(t_env, t_env + .3, t)
            redondo(c, xa + 44, ya + h - 132, w - 88, 72, 36); c.set_source_rgba(*cor(BR)); c.fill_preserve(); c.set_source_rgba(*cor('#c9cfe2')); c.set_line_width(3); c.stroke()
            if tx and ev < .5: _esq(c, tx, xa + 76, ya + h - 96, 42, AZ)
            if not tx: _esq(c, 'seu CEP', xa + 76, ya + h - 96, 30, '#9aa1bd')
            if ev > 0:
                by = ya + 290 + 60 * (1 - ev); bw = 286; c.push_group(); redondo(c, xa + w - 50 - bw, by, bw, 84, 34); c.set_source_rgba(*cor(VD)); c.fill(); texto(c, tx, xa + w - 50 - bw / 2, by + 42, 44, BR); _dir(c, 'enviado', xa + w - 54, by + 112, 26, '#6a7190'); c.pop_group_to_source(); c.paint_with_alpha(ev)
            a = pop(t, t_al, 99., .3) if t >= t_al else 0
            if a > 0:
                c.save(); c.translate(x, ya + 560); c.scale(a, a); redondo(c, -196, -96, 392, 192, 30); c.set_source_rgba(*cor(AM)); c.fill_preserve(); c.set_source_rgba(*cor(AZ)); c.set_line_width(6); c.stroke()
                texto(c, 'DEFESA CIVIL', 0, -44, 40, AZ); texto(c, 'aviso para a', 0, 12, 34, AZ, C.FONT_WEIGHT_NORMAL); texto(c, 'sua região', 0, 54, 34, AZ, C.FONT_WEIGHT_NORMAL); c.restore()
        _grupo(c, u, d)
    return f
# ---------------------------------------------------------------- boias no mapa
LONB = (137, 147, 156, 165, 180, 190, 205, 220, 235, 250, 265); LATB = (8, 5, 2, 0, -2, -5, -8)
BOIAS = [(lo, la) for lo in LONB for la in LATB if not (lo == 137 and la <= 0) and not (lo == 147 and la <= -5) and not (lo == 265 and la == 8)]
class Boias:
    """as boias da linha do Equador acendem uma por uma em cima do mapa (mapa.ll)"""
    def __init__(s, mapa, t0, d=2.4, t1=99., r=9): s.m, s.p = mapa, (t0, d, t1, r)
    def __call__(s, im, t):
        t0, d, t1, r = s.p
        if not t0 <= t <= t1: return im
        im = np.ascontiguousarray(im); o = im.copy(); n = len(BOIAS)
        for i, (lo, la) in enumerate(BOIAS):
            ti = t0 + d * i / n
            if t < ti: continue
            x, y = s.m.ll(lo, la); k = pop(t, ti, 99., .25); e = s.m.e if hasattr(s.m, 'e') else 1.; rr = max(4., r * k * min(1.6, max(.7, e)))
            cv2.circle(o, (int(x * 8), int(y * 8)), int(rr * 1.9 * 8), (15, 23, 56), -1, cv2.LINE_AA, 3); cv2.circle(o, (int(x * 8), int(y * 8)), int(rr * 8), (255, 199, 46), -1, cv2.LINE_AA, 3)
        return o
class Tinge:
    """camada colorida (RGBA no tamanho do mapa base) presa ao mapa, que aparece entre t0 e t1"""
    def __init__(s, mapa, rgba, t0=0., t1=99., f=1., ent=.6): s.m = mapa; s.t = (t0, t1, f, ent); s.c = np.ascontiguousarray(rgba[..., :3]); s.a = np.ascontiguousarray(rgba[..., 3])
    def __call__(s, im, t):
        t0, t1, f, ent = s.t
        if not t0 <= t <= t1: return im
        k = min(1., (t - t0) / ent, (t1 - t) / .4) * f; M_ = s.m.M; c = cv2.warpAffine(s.c, M_, (W, H), flags=cv2.INTER_LINEAR); a = cv2.warpAffine(s.a, M_, (W, H), flags=cv2.INTER_LINEAR); a = cv2.convertScaleAbs(a, alpha=k); na = 255 - a
        return cv2.add(cv2.multiply(np.ascontiguousarray(im), cv2.merge([na, na, na]), scale=1 / 255.), cv2.multiply(c, cv2.merge([a, a, a]), scale=1 / 255.))
# ---------------------------------------------------------------- dado viciado e marcas no caderno
def sol(c, x, y, r):
    c.set_source_rgba(*cor(AM)); c.arc(x, y, r * .5, 0, 6.2832); c.fill(); c.set_line_width(r * .14); c.set_line_cap(C.LINE_CAP_ROUND)
    for k in range(8): a = k * .7854; c.move_to(x + math.cos(a) * r * .68, y + math.sin(a) * r * .68); c.line_to(x + math.cos(a) * r * .95, y + math.sin(a) * r * .95); c.stroke()
def raio(c, x, y, r):
    nuvem(c, x - 6, y - 22, r / 120, 0.); c.move_to(x + 8, y + 2); c.line_to(x - 18, y + 42); c.line_to(x + 2, y + 42); c.line_to(x - 12, y + 80); c.line_to(x + 30, y + 26); c.line_to(x + 8, y + 26); c.line_to(x + 22, y + 2); c.close_path(); c.set_source_rgba(*cor(AM)); c.fill_preserve(); c.set_source_rgba(*cor(AZ)); c.set_line_width(4); c.stroke()
def faces(t0, tb, antes=(0, 0, 0, 0, 1, 0), depois=(0, 1, 0, 0, 1, 1), x0=235, y=520, lado=210, vao=38):
    """seis faces de um dado: sol ou tempestade; em tb algumas viram (ilustracao, sem numero)"""
    def f(c, t):
        for i in range(6):
            ti = t0 + i * .07
            if t < ti: continue
            u = max(.02, pop(t, ti, 99., .3)); x = x0 + i * (lado + vao) + lado / 2; vira = antes[i] != depois[i]; k = sv(tb + i * .12, tb + i * .12 + .4, t) if vira else 0.; face = depois[i] if k > .5 else antes[i]; sx = abs(1 - 2 * k) if vira else 1.
            c.save(); c.translate(x, y); c.scale(u * max(.04, sx), u); redondo(c, -lado / 2, -lado / 2, lado, lado, 34); c.set_source_rgba(*cor('#ffffff' if not face else '#2a3566')); c.fill_preserve(); c.set_source_rgba(*cor(AZ if not face else '#ffffff')); c.set_line_width(7); c.stroke()
            (raio if face else sol)(c, 0, -16 if face else 0, 78); c.restore()
    return f
def elipses(a, xs=(560, 1360), y=526, rx=118, ry=330):
    def f(c, t):
        u = sv(a, a + .6, t)
        if u <= 0: return
        c.set_source_rgba(*cor(VM)); c.set_line_width(10); c.set_line_cap(C.LINE_CAP_ROUND)
        for x in xs: c.save(); c.translate(x, y); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, -1.5708, -1.5708 + 6.2832 * u); c.restore(); c.stroke()
    return f

def maquina(t0, tf, x=960, y=590):
    """maquina fotografica antiga de tripe (desenho nosso); em tf o flash acende"""
    def f(c, t):
        if t < t0: return
        u = max(.02, pop(t, t0, 99., .3)); c.save(); c.translate(x, y); c.scale(u, u); CR = '#f3e7cf'
        def traco(): c.set_source_rgba(*cor(AZ)); c.set_line_width(9); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
        for dx in (-150, 0, 150):   # tripe
            c.move_to(0, 60); c.line_to(dx, 330); c.set_source_rgba(*cor(AZ)); c.set_line_width(26); c.set_line_cap(C.LINE_CAP_ROUND); c.stroke(); c.move_to(0, 60); c.line_to(dx, 330); c.set_source_rgba(*cor('#8a5a2b')); c.set_line_width(12); c.stroke()
        redondo(c, -70, -150, 260, 230, 18); c.set_source_rgba(*cor('#8a5a2b')); c.fill_preserve(); traco()   # caixa de madeira
        c.move_to(-70, -120); c.line_to(-190, -90); c.line_to(-190, 20); c.line_to(-70, 50); c.close_path(); c.set_source_rgba(*cor('#2a2230')); c.fill_preserve(); traco()   # fole
        for k in range(1, 4): xx = -70 - k * 30; c.move_to(xx, -120 + k * 7.5); c.line_to(xx, 50 - k * 7.5); c.set_source_rgba(*cor('#5b4f66')); c.set_line_width(4); c.stroke()
        redondo(c, -236, -112, 50, 154, 10); c.set_source_rgba(*cor('#b98a4d')); c.fill_preserve(); traco()   # frente
        c.arc(-250, -35, 46, 0, 6.2832); c.set_source_rgba(*cor('#c9c3bb')); c.fill_preserve(); traco(); c.arc(-262, -35, 26, 0, 6.2832); c.set_source_rgba(*cor('#27344f')); c.fill_preserve(); c.set_source_rgba(*cor(AZ)); c.set_line_width(6); c.stroke(); c.arc(-270, -45, 8, 0, 6.2832); c.set_source_rgba(1, 1, 1, .8); c.fill()   # lente
        c.move_to(190, -150); c.curve_to(330, -210, 420, -60, 390, 120); c.line_to(190, 80); c.close_path(); c.set_source_rgba(*cor('#1d1826')); c.fill_preserve(); traco()   # pano preto
        c.restore()
        v = max(0., 1 - abs(t - tf) / .16) if t >= tf - .05 else 0.   # clarao curto e unico, de leve
        if v > 0: g_ = C.RadialGradient(x - 262, y - 35, 10, x - 262, y - 35, 520); g_.add_color_stop_rgba(0, 1, 1, .92, .85 * v); g_.add_color_stop_rgba(1, 1, 1, .9, 0); c.set_source(g_); c.rectangle(0, 0, 1920, 1080); c.fill()
    return f

# ================================================================ MERS: a fechadura e o andar do predio
VIR, CHA, OSS = '#ff5a36', '#ffd02e', '#8aa0c8'
ANDARES = ('NARIZ', 'GARGANTA', 'TRAQUEIA', 'BRÔNQUIOS', 'FIM DO PULMÃO')
QTD = {'gente': (0, 0, 1, 3, 14), 'camelo': (16, 11, 3, 1, 0)}

def _virus(c, x, y, r=30, giro=0., u=1.):
    """bolinha com espinhos: desenho nosso, nao e foto de microscopio"""
    if u <= 0: return
    c.save(); c.translate(x, y); c.rotate(giro); c.scale(u, u); n = 14
    c.set_source_rgba(*cor(VIR)); c.set_line_width(7); c.set_line_cap(C.LINE_CAP_ROUND)
    for i in range(n):
        a = i / n * 6.2832; c.move_to(math.cos(a) * r * .84, math.sin(a) * r * .84); c.line_to(math.cos(a) * (r + 12), math.sin(a) * (r + 12))
    c.stroke()
    for i in range(n):
        a = i / n * 6.2832; c.arc(math.cos(a) * (r + 12), math.sin(a) * (r + 12), 6., 0, 6.2832); c.fill()
    c.arc(0, 0, r, 0, 6.2832); c.set_source_rgba(*cor('#ff8358')); c.fill_preserve(); c.set_source_rgba(*cor('#5c0f00')); c.set_line_width(5); c.stroke()
    c.restore()

def _buraco(c, x, y, e=1., co=CHA, viva=True):
    """buraco de fechadura: o DPP4"""
    c.save(); c.translate(x, y); c.scale(e, e)
    c.arc(0, -7, 8.5, 0, 6.2832); c.close_path(); c.move_to(-7, -2); c.line_to(-10, 15); c.line_to(10, 15); c.line_to(7, -2); c.close_path()
    c.set_source_rgba(*cor(co if viva else '#4a5578')); c.fill()
    c.restore()

def predio(qual, u, t0=0., cx=960, t1=99., titulo=None, largura=620):
    """corte do caminho do ar como predio de 5 andares; u(t) de 0 a 1 desce o virus.
    Em cima fica o nariz, embaixo o fim do pulmao. Os buracos de fechadura sao o DPP4."""
    qt = QTD[qual]; alvo = max(range(5), key=lambda i: qt[i])
    def f(c, t):
        k = sv(t0, t0 + .45, t) * (1 - sv(t1 - .3, t1, t))
        if k <= 0: return
        x0, x1 = cx - largura / 2, cx + largura / 2; ya, hh = 168, 134
        def d():
            uu = u(t) if callable(u) else u
            texto(c, titulo or ('NA GENTE' if qual == 'gente' else 'NO CAMELO'), cx, 112, 58, BR, contorno=AZ, w=10)
            redondo(c, x0 - 8, ya - 8, largura + 16, 5 * hh + 16, 16); c.set_source_rgba(*cor('#0d1430', .92)); c.fill_preserve(); c.set_source_rgba(*cor(OSS)); c.set_line_width(5); c.stroke()
            for i, nome in enumerate(ANDARES):
                y = ya + i * hh; n = qt[i]; aqui = i == alvo and uu > (alvo + .55) / 5
                if aqui:
                    redondo(c, x0, y + 3, largura, hh - 6, 10); c.set_source_rgba(*cor(VIR, .20)); c.fill()
                c.set_source_rgba(*cor(OSS, .55)); c.set_line_width(2.5); c.move_to(x0, y); c.line_to(x1, y); c.stroke()
                texto(c, nome, cx, y + 27, 30, BR if n else '#93a2c4')
                if n:
                    cols = min(n, 8); linhas = (n + cols - 1) // cols; e = .88 if n > 8 else 1.05
                    for j in range(n):
                        r_ = j // cols; lx = cx + ((j % cols) - (min(n - r_ * cols, cols) - 1) / 2) * 54 * e
                        _buraco(c, lx, y + 76 + (r_ - (linhas - 1) / 2) * 42, e, CHA, True)
                else:
                    texto(c, 'sem fechadura', cx, y + 80, 33, '#6b7aa0')
            xv = x1 + 108; ya0 = 96; yv = ya0 + uu * (ya + alvo * hh + 72 - ya0)
            c.set_source_rgba(*cor(VIR, .40)); c.set_line_width(5); c.set_dash([9, 13])
            c.move_to(xv, ya0); c.line_to(xv, yv - 44); c.stroke(); c.set_dash([])
            if uu > .02 and uu < .985: seta(c, xv, yv + 44, xv, min(yv + 104, ya + 5 * hh), VIR, 7, 1.)
            _virus(c, xv, yv, 38, t * 1.1, min(1., uu * 6))
            if uu > .985:
                texto(c, 'ENTROU', xv, yv + 86, 34, VIR)
        _grupo(c, k, d, 26)
    return f

def fechaduras(t0=0., cy=520, t1=99., u=None):
    """as duas fechaduras lado a lado: a da Covid (ACE2) e a do MERS (DPP4)"""
    def f(c, t):
        k = sv(t0, t0 + .4, t) * (1 - sv(t1 - .3, t1, t))
        if k <= 0: return
        def d():
            for sg, nome, sub, co in ((-1, 'ACE2', 'a porta da Covid', '#35c4ff'), (1, 'DPP4', 'a porta do MERS', CHA)):
                x = 960 + sg * 420
                c.arc(x, cy, 118, 0, 6.2832); c.set_source_rgba(*cor('#121b3c')); c.fill_preserve(); c.set_source_rgba(*cor(co)); c.set_line_width(8); c.stroke()
                _buraco(c, x, cy - 4, 3.4, co, True)
                texto(c, nome, x, cy + 190, 76, BR, contorno=AZ, w=10)
                texto(c, sub, x, cy + 250, 38, '#aab8da')
        _grupo(c, k, d, 30)
    return f

def contatos(t0, tfim, n=367, doentes=3, cols=26, x0=198, y0=215, dx=61, dy=42, t1=99., rotulo='PESSOAS ACOMPANHADAS POR 14 DIAS', mostra=None, co_d=None):
    """os 367 contatos entram um a um; os tres doentes em vermelho e o resto cinza ate o fim"""
    def f(c, t):
        k = sv(t0, t0 + .4, t) * (1 - sv(t1 - .3, t1, t))
        if k <= 0: return
        def d():
            pr = suav(lp(t0, tfim, t)); q = min(n, int(pr * n + .5))
            for i in range(q):
                cx_, cy_ = x0 + (i % cols) * dx, y0 + (i // cols) * dy
                c.set_source_rgba(*cor((co_d or VIR) if i < doentes else '#5c6a96'))
                c.arc(cx_, cy_, 7.5, 0, 6.2832); c.fill()
                redondo(c, cx_ - 9, cy_ + 9.5, 18, 20, 6); c.fill()
            texto(c, mostra if mostra else f'{q}', 960, 128, 104, BR, contorno=AZ, w=12)
            texto(c, rotulo, 960, 183, 40, CHA)
        _grupo(c, k, d, 24)
    return f

def genoma(t0, tcasa, t1=99., pc='99,87%'):
    """duas fitas de codigo lado a lado: a do caso de Urumqi e a do camelo do Cazaquistao"""
    rng = np.random.RandomState(7); base = rng.randint(0, 4, 56)
    def f(c, t):
        k = sv(t0, t0 + .4, t) * (1 - sv(t1 - .3, t1, t))
        if k <= 0: return
        def d():
            u = suav(lp(t0, tcasa, t)); co4 = ('#35c4ff', '#ffd02e', '#5ee08a', '#ff8358')
            for li, (nome, sub) in enumerate((('URUMQI', 'o vírus da paciente'), ('CAZAQUISTÃO', 'um vírus de camelo, dez/2025'))):
                y = 330 + li * 230
                texto(c, nome, 250, y - 76, 44, BR, contorno=AZ, w=8)
                texto(c, sub, 250, y - 30, 30, '#9fb0d6')
                for i in range(56):
                    if i / 56 > u + .02: continue
                    x = 520 + i * 24
                    redondo(c, x, y - 26, 19, 52, 5); c.set_source_rgba(*cor(co4[base[i]])); c.fill()
            if u > .98:
                texto(c, pc, 960, 700, 128, BR, contorno=AZ, w=14)
                texto(c, 'IGUAIS', 960, 775, 48, CHA)
        _grupo(c, k, d, 26)
    return f

def linha(t0, marcos, t1=99., y=520):
    """linha do tempo: marcos = ((quando_aparece, 'ANO', 'o que foi'), ...)"""
    def f(c, t):
        k = sv(t0, t0 + .4, t) * (1 - sv(t1 - .3, t1, t))
        if k <= 0: return
        def d():
            n = len(marcos); x0, x1 = 300, 1620
            vis = [i for i, m in enumerate(marcos) if t >= m[0]]
            ate = x0 if not vis else x0 + (x1 - x0) * (vis[-1] / max(1, n - 1)) * min(1., (t - marcos[vis[-1]][0]) / .35 + (vis[-1] > 0))
            c.set_source_rgba(*cor(OSS)); c.set_line_width(7); c.set_line_cap(C.LINE_CAP_ROUND)
            c.move_to(x0, y); c.line_to(max(x0 + 1, min(x1, ate)), y); c.stroke()
            for i, (ti, ano, oq) in enumerate(marcos):
                if t < ti: continue
                x = x0 + (x1 - x0) * i / max(1, n - 1); e = min(1., (t - ti) / .3)
                c.arc(x, y, 20 * e, 0, 6.2832); c.set_source_rgba(*cor(CHA)); c.fill_preserve(); c.set_source_rgba(*cor(AZ)); c.set_line_width(5); c.stroke()
                texto(c, ano, x, y - 72, 62 * e, BR, contorno=AZ, w=10)
                for j, ln in enumerate(oq.split('|')): texto(c, ln, x, y + 62 + j * 42, 34, '#c3d0ec')
        _grupo(c, k, d, 26)
    return f
