"""Pecas dos Shorts do El Nino, em pe: alfinete e linha presos no globo, boias, cardume que some, quadro de pistas, barometro, conta de anos, lista de faltas."""
import base_v as _bv
globals().update({k: v for k, v in vars(_bv).items() if not k.startswith('__')})   # traz tambem os nomes com _ na frente
RN = lambda s=1: np.random.default_rng(s)
def ease(u): u = min(1., max(0., u)); return 1 - (1 - u) ** 3
class PinoG:
    """alfinete num ponto do globo, com onda e plaquinha. dx, dy = lugar da plaquinha em relacao ao ponto"""
    def __init__(s, g, lon, lat, nome, t0, t1=99., dx=0, dy=-150, co=AM, letra='#1b2350', tam=60): s.g, s.q, s.p = g, (lon, lat), (t0, t1, dx, dy); s.sp = et(nome, co, letra, tam) if nome else None
    def __call__(s, im, t):
        t0, t1, dx, dy = s.p
        if not t0 <= t <= t1: return im
        x, y, v = s.g.ll(*s.q, t)
        if not v: return im
        k = pop(t, t0, t1, .3); u = t - t0
        def f(c, _t):
            for j in (0., .5): r = (u * .8 + j) % 1.; c.arc(x, y, 14 + 74 * r, 0, 6.2832); c.set_source_rgba(1, 1, 1, .75 * (1 - r) * min(1, k)); c.set_line_width(5); c.stroke()
            if s.sp is not None: c.move_to(x, y); c.line_to(x + dx * k, y + dy * k); c.set_source_rgba(*cor(AZ)); c.set_line_width(13); c.stroke_preserve(); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(6); c.stroke()
            c.arc(x, y, 20 * k, 0, 6.2832); c.set_source_rgba(1, 1, 1, 1); c.fill(); c.arc(x, y, 13.5 * k, 0, 6.2832); c.set_source_rgba(*cor(VM)); c.fill()
        im = Anim(f)(im, t); return im if s.sp is None else cola(np.ascontiguousarray(im), s.sp, x + dx * k, y + dy * k, k, 0)
class NoMapa:
    """deixa o alfinete do globo funcionar num mapa plano"""
    def __init__(s, m_): s.m = m_
    def ll(s, lon, lat, t): x, y = s.m.ll(lon, lat); return float(x), float(y), True
class LinhaG:
    """linha que cresce sobre o globo de um ponto a outro (na mesma volta da Terra), com seta"""
    def __init__(s, g, a, b, t0, t1, fim=99., co='#ffffff', larg=13, curva=6.): s.g, s.a, s.b, s.t, s.co, s.l, s.cv = g, a, b, (t0, t1, fim), co, larg, curva
    def pt(s, u): lo = s.a[0] + (s.b[0] - s.a[0]) * u; la = s.a[1] + (s.b[1] - s.a[1]) * u + s.cv * math.sin(u * math.pi); return lo, la
    def __call__(s, im, t):
        t0, t1, fim = s.t
        if t < t0 or t > fim: return im
        u = sv(t0, t1, t); q = [s.g.ll(*s.pt(u * k / 40.), t) for k in range(41)]; q = [p_ for p_ in q if p_[2]]; al = 1 - sv(fim - .25, fim, t)
        if len(q) < 2: return im
        def f(c, _t):
            c.push_group(); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND)
            x, y, _ = q[-1]; x0, y0, _ = q[-4] if len(q) > 4 else q[0]; an = math.atan2(y - y0, x - x0); r = 46
            for w, co in ((s.l + 14, AZ), (s.l, s.co)):
                c.move_to(*q[0][:2]); [c.line_to(*p_[:2]) for p_ in q[1:]]; c.set_source_rgba(*cor(co)); c.set_line_width(w); c.stroke()
                for g_ in (-2.55, 2.55): c.move_to(x, y); c.line_to(x + r * math.cos(an + g_), y + r * math.sin(an + g_)); c.set_line_width(w); c.stroke()
            c.pop_group_to_source(); c.paint_with_alpha(al)
        return Anim(f)(im, t)
class RodaG:
    """circulo do tamanho de um pedaco do mar, preso no globo (raio em graus)"""
    def __init__(s, g, lon, lat, raio, t0, t1=99., co='#ffffff'): s.g, s.q, s.p, s.co = g, (lon, lat, raio), (t0, t1), co
    def __call__(s, im, t):
        t0, t1 = s.p; lo, la, r = s.q
        if not t0 <= t <= t1: return im
        x, y, v = s.g.ll(lo, la, t); R = s.g.cam(t)[2] * math.radians(r) * pop(t, t0, t1, .25)
        if not v: return im
        def f(c, _t):
            for w, co in ((16, AZ), (8, s.co)): c.arc(x, y, max(16, R), 0, 6.2832); c.set_source_rgba(*cor(co)); c.set_line_width(w); c.stroke()
        return Anim(f)(im, t)
class BoiasG:
    """as boias do Pacifico acendem uma por uma no globo (posicoes da rede da NOAA)"""
    def __init__(s, g, t0, d=1.4, t1=99., r=9.): s.g, s.p = g, (t0, d, t1, r); s.b = sorted(((lo - 360 if lo > 90 else lo), la) for lo, la in BOIAS)[::-1]
    def __call__(s, im, t):
        t0, d, t1, r = s.p
        if not t0 <= t <= t1: return im
        def f(c, _t):
            n = len(s.b)
            for i, (lo, la) in enumerate(s.b):
                ti = t0 + d * i / n
                if t < ti: continue
                x, y, v = s.g.ll(lo, la, t)
                if not v: continue
                k = pop(t, ti, 99., .5); u = (t - ti) / .5
                if u < 1: c.arc(x, y, r * (1 + 3.2 * u), 0, 6.2832); c.set_source_rgba(1, .86, .30, .8 * (1 - u)); c.set_line_width(4); c.stroke()
                c.arc(x, y, r * 1.5 * k, 0, 6.2832); c.set_source_rgba(*cor(AZ)); c.fill(); c.arc(x, y, r * 1.08 * k, 0, 6.2832); c.set_source_rgba(1, 1, 1, 1); c.fill(); c.arc(x, y, r * .62 * k, 0, 6.2832); c.set_source_rgba(*cor('#1f9bff')); c.fill()
        return Anim(f)(im, t)
class Cardume:
    """foto de cardume de verdade; em `some` os peixes disparam para o lado e fica so a agua"""
    def __init__(s, arq, dur, some, de=(.5, .5, 1.05), para=(.5, .5, 1.12)):
        f = Foto(arq, dur, de, para); im = f.im; p_ = cv2.resize(im, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA); p_ = cv2.GaussianBlur(cv2.medianBlur(p_, 31), (0, 0), 14); ag = cv2.resize(p_, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC); s.f = f; s.a = Foto(arq, dur, de, para); s.a.im = ag; s.s = some; f.im = np.clip(ag.astype(np.int16) + (im.astype(np.int16) - ag.astype(np.int16)) * 1.55, 0, 255).astype(np.uint8); x = np.arange(W, dtype=np.float32); s.m = (np.clip((W - x) / 420, 0, 1) ** 1.3)[None, :, None]
        # cena mais viva: agua um pouco mais funda e peixe mais claro
        s.lut = np.clip(((np.arange(256) / 255.) ** 1.12) * 255, 0, 255).astype(np.uint8)
    def __call__(s, t):
        ag = s.a(t); u = (t - s.s) / .62
        if u < 0: return cv2.LUT(s.f(t), s.lut)
        if u >= 1: return cv2.LUT(ag, s.lut)
        q = s.f(t).astype(np.int16) - ag.astype(np.int16); dx = -W * 1.5 * u ** 1.9; bl = int(3 + 260 * u); q = cv2.blur(q, (bl, 1)) if bl > 3 else q; q = (q * (1 - min(1., u * 6) * (1 - s.m))).astype(np.int16); q = cv2.warpAffine(q, np.float32([[1, 0, dx], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0)); return cv2.LUT(np.clip(ag.astype(np.int16) + q * min(1., (1 - u) * 2.2), 0, 255).astype(np.uint8), s.lut)
# ---------------------------------------------------------------- quadro de pistas
def _cortica(w, h):
    r = RN(5); b = np.zeros((h, w, 3), np.float32) + np.array([171, 119, 73], np.float32)
    for e, k in ((2, 16), (6, 17), (26, 12), (160, 15)): n = r.normal(0, 1, (h // e + 2, w // e + 2)).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), .8); n /= n.std(); b += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)[..., None] * k * np.array([1, .84, .62], np.float32)
    g = np.zeros((h, w), np.float32); g[r.integers(0, h, 5200), r.integers(0, w, 5200)] = 1; g = cv2.GaussianBlur(g, (0, 0), 2.4); g /= g.max(); b *= (1 - .55 * np.clip(g * 1.6, 0, 1))[..., None]; return np.clip(b, 0, 255).astype(np.uint8)
def impressa(arq, w, h, foco=(.5, .5), z=1., borda=26, pe=26, pb=False, esc=1.):
    """foto revelada, com borda branca"""
    im = cv2.imread(acha_midia(arq))[..., ::-1]; k = max(w / im.shape[1], h / im.shape[0]) * z; vw, vh = w / k, h / k; x0 = min(max(foco[0] * im.shape[1] - vw / 2, 0), im.shape[1] - vw); y0 = min(max(foco[1] * im.shape[0] - vh / 2, 0), im.shape[0] - vh); q = cv2.resize(im[int(y0):int(y0 + vh), int(x0):int(x0 + vw)], (w, h), interpolation=cv2.INTER_AREA)
    if pb: q = np.repeat(cv2.cvtColor(q, cv2.COLOR_RGB2GRAY)[..., None], 3, 2); q = np.clip(q * np.array([1.0, .965, .90]), 0, 255).astype(np.uint8)
    o = np.zeros((h + borda + pe, w + 2 * borda, 4), np.uint8); o[...] = (248, 246, 240, 255); o[borda:borda + h, borda:borda + w, :3] = q; return cv2.copyMakeBorder(o, 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
def gira(sp, ang, esc=1.):
    h, w = sp.shape[:2]; r = math.radians(ang); bw, bh = int(abs(w * math.cos(r)) + abs(h * math.sin(r))) + 4, int(abs(w * math.sin(r)) + abs(h * math.cos(r))) + 4; M_ = cv2.getRotationMatrix2D((w / 2, h / 2), -ang, 1.); M_[0, 2] += bw / 2 - w / 2; M_[1, 2] += bh / 2 - h / 2; return cv2.warpAffine(sp, M_, (bw, bh), flags=cv2.INTER_CUBIC)
def _poe(b, sp, x, y):
    """cola no quadro com sombra comprida de papel"""
    h, w = sp.shape[:2]; pad = 40; al = cv2.copyMakeBorder(sp[..., 3], pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0); so = cv2.GaussianBlur(al, (0, 0), 11); so = cv2.warpAffine(so, np.float32([[1, 0, 9], [0, 1, 15]]), (so.shape[1], so.shape[0])); X, Y = int(x - so.shape[1] / 2), int(y - so.shape[0] / 2); y0, y1, x0, x1 = max(0, Y), min(b.shape[0], Y + so.shape[0]), max(0, X), min(b.shape[1], X + so.shape[1]); f = b[y0:y1, x0:x1].astype(np.float32); f *= 1 - so[y0 - Y:y1 - Y, x0 - X:x1 - X, None].astype(np.float32) / 255 * .55
    q = cv2.copyMakeBorder(sp, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))[y0 - Y:y1 - Y, x0 - X:x1 - X].astype(np.float32); f = f * (1 - q[..., 3:] / 255) + q[..., :3]; b[y0:y1, x0:x1] = np.clip(f, 0, 255).astype(np.uint8)
def papel(t, tam=70, co='#f7f2e4', letra='#1b2350', mx=34):
    s, c = _tela(10, 10); w = int(_larg(c, t, tam)) + 2 * mx; h = int(tam * 1.5); return desenha(w + 20, h + 20, lambda c: (c.rectangle(10, 10, w, h), c.set_source_rgba(*cor(co)), c.fill(), _esq(c, t, 10 + mx, 10 + h / 2, tam, letra)), False)
class Quadro:
    """quadro de cortica com as pistas; a camera anda por cima e o barbante liga os pontos em `liga`"""
    BW, BH = 1560, 2760
    def __init__(s, cam, liga, dl=.85):
        s.cam, s.l, s.dl = cam, liga, dl; b = _cortica(s.BW, s.BH); pb = _poe
        pb(b, gira(impressa('m_paita_a', 470, 380, (.55, .62), 1.25, 18, 18, True), -9), 300, 2310); mp = cv2.imread('/home/claude/work/jan3d/mapas2/mundo.jpg')[..., ::-1]; h_, w_ = mp.shape[:2]; px = lambda lo, la: (int((lo + 180) / 360 * w_), int((76 - la) / 134 * h_)); (xa, ya), (xb, yb) = px(60, 38), px(100, 2); q = cv2.resize(mp[ya:yb, xa:xb], (430, 387), interpolation=cv2.INTER_AREA); o = np.zeros((387 + 36, 430 + 36, 4), np.uint8); o[...] = (248, 246, 240, 255); o[18:-18, 18:-18, :3] = q; s.india = (xa, ya, xb, yb)
        pb(b, gira(cv2.copyMakeBorder(o, 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)), 7), 1265, 330)
        pb(b, gira(impressa('m_nuvem', 860, 600, (.42, .42), 1.12, 24, 24), -3), 690, 640); pb(b, gira(impressa('m_mar', 860, 600, (.5, .56), 1.0, 24, 24), 2.6), 800, 2010); pb(b, gira(impressa('m_bjerknes', 430, 560, (.5, .38), 1.12, 24, 86, True), -2), 770, 1325)
        pb(b, gira(papel('O AR', 92, '#fff3b0'), -5), 520, 912); pb(b, gira(papel('O MAR', 92, '#fff3b0'), 4), 1060, 2300); pb(b, gira(papel('Jacob Bjerknes', 50, '#f8f6f0', mx=6), -2), 782, 1625)
        for x, y, a, z in ((1330, 1180, 8, 250), (245, 1480, -7, 270)): pb(b, gira(desenha(z + 20, z + 20, lambda c: (c.rectangle(10, 10, z, z), c.set_source_rgba(*cor('#ffe15a')), c.fill(), _esq(c, '?', 10 + z / 2 - z * .22, 10 + z / 2, z * .78, '#d2342b')), False), a), x, y)
        s.b = b; s.P = [(1175, 1735), (1003, 1330), (1088, 905)]                                    # tachinhas por onde o barbante passa: mar, ele, ar
        s.T = [(690, 330), (770, 1010), (800, 1690), (300, 2130), (1265, 150), (1330, 1075), (245, 1365)] + s.P
    def __call__(s, t):
        k, cx, cy, a = [rampa(t, *[(q[0], q[i]) for q in s.cam]) for i in (1, 2, 3, 4)]; k, cx, cy, a = map(float, (k, cx, cy, a)); M_ = cv2.getRotationMatrix2D((cx, cy), a, k); M_[0, 2] += W / 2 - cx; M_[1, 2] += H / 2 - cy; im = cv2.warpAffine(s.b, M_, (W, H), flags=cv2.INTER_LINEAR if k > .7 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT); f = lambda p_: M_ @ np.array([p_[0], p_[1], 1.]); u = (t - s.l) / s.dl
        def g(c, _t):
            c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND)
            if u > 0:
                v = ease(u) * 2; pts = [f(s.P[0])]
                for i in range(2):
                    x = min(1., max(0., v - i)); A_, B_ = f(s.P[i]), f(s.P[i + 1])
                    if x > 0: pts.append(A_ + (B_ - A_) * x)
                sg = 10 * math.exp(-max(0, u - 1) * 5) * math.sin(u * 30) if u > 1 else 0
                for dx, dy, w, co in ((7, 13, 11, (0, 0, 0, .35)), (0, 0, 13, cor('#8f1016')), (-1, -2, 8, cor('#ee2b34'))):
                    c.move_to(pts[0][0] + dx, pts[0][1] + dy)
                    for i in range(1, len(pts)): m_ = (pts[i - 1] + pts[i]) / 2; c.curve_to(m_[0] + dx + sg, m_[1] + dy, m_[0] + dx + sg, m_[1] + dy, pts[i][0] + dx, pts[i][1] + dy)
                    c.set_source_rgba(*co); c.set_line_width(w * k * 1.15); c.stroke()
            for i, p_ in enumerate(s.T):
                x, y = f(p_); r = 17 * k * 1.15; c.arc(x + 6 * k, y + 10 * k, r, 0, 6.2832); c.set_source_rgba(0, 0, 0, .35); c.fill(); c.arc(x, y, r, 0, 6.2832); c.set_source_rgba(*cor('#d2202c' if i >= len(s.T) - 3 else '#2f7fd0')); c.fill(); c.arc(x - r * .3, y - r * .35, r * .32, 0, 6.2832); c.set_source_rgba(1, 1, 1, .75); c.fill()
        im = Anim(g)(im, t); return im
class ContaAno:
    """anos correndo num visor: v(t) -> ano"""
    def __init__(s, v, x, y, t0, t1=99., tam=190, co='#ffd02e', w=640): s.v, s.p, s.tam, s.co = v, (x, y, t0, t1), tam, co; s.cx = desenha(w + 40, int(tam * 1.45) + 40, lambda c: painel(c, 20, 20, w, int(tam * 1.45), 40, AZ, .92, BR, 7))
    def __call__(s, im, t):
        x, y, t0, t1 = s.p
        if not t0 <= t <= t1: return im
        k = pop(t, t0, t1, .2); im = cola(np.ascontiguousarray(im), s.cx, x, y, k)
        if k < .6: return im
        return digitos(im, str(int(round(s.v(t)))), x, y, s.tam, s.co, True)
def barometro(ang, t0=0., t1=99., x=540, y=780, R=300):
    """barometro antigo de latao; ang(t) = ponteiro em graus (0 = em cima, positivo = tempo seco)"""
    def f(c, t):
        k = pop(t, t0, t1, .2)
        if k <= 0: return
        c.save(); c.translate(x, y); c.scale(k, k); g = C.LinearGradient(-R, -R, R, R); [g.add_color_stop_rgba(a, *cor(q)) for a, q in ((0, '#ffe9a6'), (.35, '#c8902c'), (.6, '#7a4d10'), (1, '#e6b552'))]
        c.arc(10, 26, R * 1.16, 0, 6.2832); c.set_source_rgba(0, 0, 0, .38); c.fill(); c.arc(0, 0, R * 1.16, 0, 6.2832); c.set_source(g); c.fill(); c.arc(0, 0, R * 1.02, 0, 6.2832); c.set_source_rgba(*cor('#5a3608')); c.fill(); g2 = C.RadialGradient(-R * .3, -R * .4, 10, 0, 0, R); g2.add_color_stop_rgba(0, 1, 1, .98, 1); g2.add_color_stop_rgba(1, .90, .86, .74, 1); c.arc(0, 0, R * .98, 0, 6.2832); c.set_source(g2); c.fill()
        for i in range(-60, 61, 3):
            a = math.radians(i * 2.1); r0, r1 = R * .90, R * (.80 if i % 15 == 0 else .85); c.move_to(r0 * math.sin(a), -r0 * math.cos(a)); c.line_to(r1 * math.sin(a), -r1 * math.cos(a)); c.set_source_rgba(*cor('#2a2018')); c.set_line_width(7 if i % 15 == 0 else 3.4); c.stroke()
        for a, n in ((-78, 'CHUVA'), (0, 'VARIÁVEL'), (78, 'SECO')): r = math.radians(a); c.save(); c.translate(R * .64 * math.sin(r), -R * .64 * math.cos(r)); c.rotate(r * .9); texto(c, n, 0, 0, 40, '#7a1c14' if a else '#2a2018'); c.restore()
        a = math.radians(ang(t)); c.save(); c.rotate(a); c.move_to(-9, R * .22); c.line_to(-5, -R * .80); c.line_to(0, -R * .88); c.line_to(5, -R * .80); c.line_to(9, R * .22); c.close_path(); c.set_source_rgba(*cor('#11182f')); c.fill(); c.restore(); c.arc(0, 0, 21, 0, 6.2832); c.set_source_rgba(*cor('#c8902c')); c.fill_preserve(); c.set_source_rgba(*cor('#5a3608')); c.set_line_width(5); c.stroke()
        c.arc(-R * .18, -R * .22, R * .70, 3.5, 4.6); c.set_source_rgba(1, 1, 1, .30); c.set_line_width(R * .10); c.set_line_cap(C.LINE_CAP_ROUND); c.stroke(); c.restore()
    return Anim(f)
class Seco:
    """a cor vai embora e fica cor de terra, de a ate b"""
    def __init__(s, a, b, k=.75, cor_=(1.10, .92, .66)): s.p = (a, b, k, cor_)
    def __call__(s, im, t):
        a, b, k, co = s.p; u = sv(a, b, t) * k
        if u <= 0: return im
        g = cv2.cvtColor(np.ascontiguousarray(im), cv2.COLOR_RGB2GRAY); q = cv2.merge([cv2.convertScaleAbs(g, alpha=x) for x in co]); return cv2.addWeighted(im, 1 - u, q, u, 0)

class Folheia:
    """folhinha que troca de pagina: paginas = [(hora, mes, dia, pe)]"""
    def __init__(s, x, y, paginas, esc=1., t1=99., giro=-3): s.p, s.x, s.y, s.e, s.t1, s.g = paginas, x, y, esc, t1, giro
    def __call__(s, im, t):
        k = [i for i, q in enumerate(s.p) if q[0] <= t]
        if not k or t > s.t1: return im
        k = k[-1]; a, m_, d, pe = s.p[k]; u = t - a; e = (pop(t, a, 99., .26) if k == 0 else 1 + .10 * math.exp(-u * 13)) * min(1., max(0., (s.t1 - t) / .14)); sp = G.folha(m_, str(d), pe, MESC.get(m_, '#e5403c')); return cola(np.ascontiguousarray(im), sp, s.x, s.y, e * s.e, s.g + (3.5 if k % 2 else 0) + 5 * math.exp(-u * 12))
def natal_pe():
    """a pintura de Honthorst com o pe esticado no escuro, para caber em pe com o menino no meio"""
    arq = '/home/claude/work/nino/midia/_natal_pe2.jpg'
    if not os.path.exists(arq):
        im = cv2.imread(acha_midia('m_natal2')).astype(np.float32); h, w = im.shape[:2]; n = int(h * .36); v = 230; r = cv2.resize(cv2.GaussianBlur(cv2.resize(im[h - v:], (w // 16, v // 16), interpolation=cv2.INTER_AREA), (0, 0), 7), (w, n), interpolation=cv2.INTER_CUBIC).mean(0, keepdims=True); r = cv2.GaussianBlur(r, (0, 0), 90); g = np.linspace(1, 0, n)[:, None, None] ** 1.6
        o = np.vstack([im, np.clip(r * g, 0, 255)]); m_ = np.clip((np.arange(h + n) - (h - v)) / v, 0, 1)[:, None, None] ** 1.2; ch = np.vstack([np.repeat(r, h, 0), np.clip(r * g, 0, 255)]); o = o * (1 - m_) + ch * m_; o += np.random.default_rng(1).normal(0, 1.6, o.shape[:2])[..., None]; cv2.imwrite(arq, np.clip(o, 0, 255).astype(np.uint8), [1, 94])
    return arq

class ChuvaG:
    """chuva so em cima do globo, nunca no espaco"""
    def __init__(s, g, *a, **k): s.g, s.c = g, Chuva(*a, **k)
    def __call__(s, im, t):
        lo, la, R, cx, cy = s.g.cam(t); o = s.c(im, t)
        if o is im: return im
        if R > 1250: return o
        m_ = np.zeros((H // 4, W // 4), np.uint8); cv2.circle(m_, (int(cx * 2), int(cy * 2)), int(R * .97 * 2), 255, -1, cv2.LINE_AA, 3); m_ = cv2.resize(cv2.GaussianBlur(m_, (0, 0), 5), (W, H), interpolation=cv2.INTER_LINEAR); m_ = cv2.merge([m_] * 3); return cv2.add(cv2.multiply(o, m_, scale=1 / 255.), cv2.multiply(im, 255 - m_, scale=1 / 255.))
# ---------------------------------------------------------------- Short 2
def _bonecos(cols, n, x0, y0, dx, dy): return [(x0 + (i % cols) * dx, y0 + (i // cols) * dy) for i in range(n)]
def _boneco(c, x, y, e, co, borda=AZ, a=1.):
    c.save(); c.translate(x, y); c.scale(e, e)
    if borda: c.set_source_rgba(*cor(borda, a)); c.arc(0, -72, 37, 0, 6.2832); c.fill(); redondo(c, -47, -42, 94, 133, 38); c.fill()
    g = C.LinearGradient(-40, -100, 40, 90); r_, g_, b_ = co; [g.add_color_stop_rgba(q, min(1, r_ * k), min(1, g_ * k), min(1, b_ * k), a) for q, k in ((0, 1.0), (.55, .97), (1, .80))]; c.set_source(g); c.arc(0, -72, 30, 0, 6.2832); c.fill(); redondo(c, -40, -34, 80, 118, 34); c.fill(); c.restore()
class Turma:
    """20 pessoas; a de numero `um` fica vermelha em tum e, se `some`, vira so o contorno vazio"""
    def __init__(s, tum=99., um=12, some=99., t0=-9., cols=5, x0=164, y0=520, dx=188, dy=199, esc=.95): s.p = (tum, um, some, t0, esc); s.b = _bonecos(cols, 20, x0, y0, dx, dy)
    def __call__(s, im, t):
        tum, um, some, t0, esc = s.p; BR_, VM_ = cor(BR)[:3], cor(VM)[:3]
        def f(c, t):
            for i, (x, y) in enumerate(s.b):
                ti = t0 + i * .03; k = pop(t, ti, 99., .3) if t >= ti else 0
                if k <= 0: continue
                bob = 3 * math.sin(t * 2.2 + i * 1.7)
                if i != um: v = .72 + .28 * (1 - sv(tum, tum + .3, t)); _boneco(c, x, y + bob, k * esc, tuple(q * v for q in BR_)); continue
                v = sv(tum, tum + .22, t); z = sv(some, some + .5, t); e = k * esc * (1 + .30 * math.sin(min(1., max(0., (t - tum) / .45)) * math.pi) + .10 * v)
                if z < 1: _boneco(c, x, y + bob * (1 - v), e, tuple(BR_[q] + (VM_[q] - BR_[q]) * v for q in range(3)), a=1 - z)
                if z > 0:
                    c.save(); c.translate(x, y); c.scale(e, e); c.arc(0, -72, 32, 0, 6.2832); c.new_sub_path(); redondo(c, -42, -36, 84, 122, 34); c.set_source_rgba(1, .93, .86, z); c.set_line_width(9); c.set_dash([15, 10]); c.stroke(); c.restore()
        return Anim(f)(im, t)
class Quinhentos:
    """500 bonequinhos que aparecem em onda: cada um vale mil pessoas"""
    def __init__(s, t0, t1, x0=62, y0=492, cols=25, lin=20, dx=39.8, dy=37.):
        w, h = int(cols * dx) + 10, int(lin * dy) + 10; s.x, s.y = x0 - 10, y0 - 26; s.t = (t0, t1); r = RN(3); VMc = cor('#ff4d3a')[:3]
        def f(c):
            for i in range(cols * lin): _boneco(c, 25 + (i % cols) * dx, 27 + (i // cols) * dy, .182, tuple(q * r.uniform(.88, 1.0) for q in VMc), borda=None)
        s.sp = desenha(w + 10, h + 10, f, False); n = cols * lin; o = np.zeros((lin, cols), np.float32); cx, cy = (cols - 1) / 2, (lin - 1) / 2; Y, X = np.mgrid[0:lin, 0:cols]; d = np.hypot((X - cx), (Y - cy) * 1.2) + r.uniform(0, 2.6, (lin, cols)); s.o = d / d.max(); hh, ww = s.sp.shape[:2]; ix = np.clip(((np.arange(ww) - 5) / dx).astype(int), 0, cols - 1); iy = np.clip(((np.arange(hh) - 4) / dy).astype(int), 0, lin - 1); s.k = s.o[iy][:, ix].astype(np.float32)
    def __call__(s, im, t):
        t0, t1 = s.t
        if t < t0: return im
        u = (t - t0) / (t1 - t0) * 1.08; a = np.clip((u - s.k) / .05, 0, 1)[..., None]; im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy(); h, w = s.sp.shape[:2]; f = im[s.y:s.y + h, s.x:s.x + w]; q = s.sp[:f.shape[0], :f.shape[1]].astype(np.float32) * a[:f.shape[0], :f.shape[1]]; f[...] = np.clip(f * (1 - q[..., 3:] / 255) + q[..., :3], 0, 255).astype(np.uint8); return im
class ContaMil:
    """contador grande: v(t) -> texto; plaquinha embaixo"""
    def __init__(s, v, x, y, t0, t1=99., tam=190, co='#ffffff'): s.v, s.p, s.tam, s.co = v, (x, y, t0, t1), tam, co
    def __call__(s, im, t):
        x, y, t0, t1 = s.p
        if not t0 <= t <= t1: return im
        return cola(np.ascontiguousarray(im), G.titulo(s.v(t), s.tam, s.co, '#1a0c0a'), x, y, pop(t, t0, t1, .2))
class Retirantes:
    """gente a pe pelo mapa: saem do interior e vao chegando na capital"""
    def __init__(s, mapa, alvo, t0, dur, n=120, sem=4):
        r = RN(sem); s.m, s.al, s.t0, s.d = mapa, alvo, t0, dur; s.g = []
        for i in range(n): a = r.uniform(2.45, 5.35) if i % 5 else r.uniform(1.75, 2.45); d = r.uniform(1.2, 4.1); lo, la = alvo[0] + d * math.cos(a) * .92 - .4, alvo[1] + d * math.sin(a) * .95; s.g.append((lo, min(la, -3.3), r.uniform(0, .55), r.uniform(-.32, .32), r.uniform(0, 6.28)))
    def __call__(s, im, t):
        def f(c, t):
            xa, ya = s.m.ll(*s.al)
            for lo, la, at, cv_, fa in s.g:
                u = (t - s.t0 - at * s.d) / (s.d * .95)
                if u <= 0: continue
                x0, y0 = s.m.ll(lo, la); q = lambda v: (x0 + (xa - x0) * v + cv_ * (ya - y0) * math.sin(v * math.pi) * .6, y0 + (ya - y0) * v - cv_ * (xa - x0) * math.sin(v * math.pi) * .6); u = min(u, 1.); c.set_line_cap(C.LINE_CAP_ROUND); k = 14
                c.move_to(*q(0)); [c.line_to(*q(u * j / k)) for j in range(1, k + 1)]; c.set_source_rgba(1, .86, .55, .34); c.set_line_width(4); c.set_dash([4, 11]); c.stroke(); c.set_dash([])
                if u < .985: x, y = q(u); _boneco(c, x, y + 4 * abs(math.sin(t * 9 + fa)), .20, (1., .93, .80), borda='#1a0c0a')
        return Anim(f)(im, t)
def sino(c, r):
    c.set_source_rgba(*cor('#d99a1e')); c.arc(0, r * .74, r * .17, 0, 6.2832); c.fill(); c.move_to(-r * .82, r * .60); c.curve_to(-r * .52, r * .30, -r * .60, -r * .10, -r * .52, -r * .36); c.curve_to(-r * .42, -r * .86, r * .42, -r * .86, r * .52, -r * .36); c.curve_to(r * .60, -r * .10, r * .52, r * .30, r * .82, r * .60); c.close_path(); g = C.LinearGradient(-r, 0, r, 0); [g.add_color_stop_rgba(a, *cor(q)) for a, q in ((0, '#ffe08a'), (.45, '#ffc02e'), (1, '#d98a12'))]; c.set_source(g); c.fill_preserve(); c.set_source_rgba(*cor(AZ)); c.set_line_width(r * .07); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke(); c.arc(0, -r * .80, r * .12, 0, 6.2832); c.set_source_rgba(*cor('#ffc02e')); c.fill_preserve(); c.set_source_rgba(*cor(AZ)); c.stroke()
def saco(c, r):
    c.move_to(-r * .40, -r * .52); c.curve_to(-r * 1.05, -r * .1, -r * .98, r * .92, -r * .60, r * .86); c.line_to(r * .60, r * .86); c.curve_to(r * .98, r * .92, r * 1.05, -r * .1, r * .40, -r * .52); c.close_path(); g = C.LinearGradient(-r, 0, r, 0); [g.add_color_stop_rgba(a, *cor(q)) for a, q in ((0, '#ead2a0'), (.5, '#d8b679'), (1, '#a98448'))]; c.set_source(g); c.fill_preserve(); c.set_source_rgba(*cor(AZ)); c.set_line_width(r * .07); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
    c.move_to(-r * .52, -r * .92); c.curve_to(-r * .2, -r * .72, r * .2, -r * .72, r * .52, -r * .92); c.line_to(r * .36, -r * .50); c.line_to(-r * .36, -r * .50); c.close_path(); c.set_source_rgba(*cor('#ead2a0')); c.fill_preserve(); c.set_source_rgba(*cor(AZ)); c.stroke(); redondo(c, -r * .46, -r * .60, r * .92, r * .17, r * .08); c.set_source_rgba(*cor('#8f1016')); c.fill()
    for x, y in ((-.18, .10), (.18, .10), (0, -.12), (0, .34), (-.30, .36), (.30, .36)): c.save(); c.translate(x * r, y * r + r * .06); c.scale(1, 1.35); c.arc(0, 0, r * .105, 0, 6.2832); c.restore(); c.set_source_rgba(*cor('#ffc72e')); c.fill_preserve(); c.set_source_rgba(*cor('#8a5a12')); c.set_line_width(r * .03); c.stroke()
def seringa(c, r):
    c.save(); c.rotate(-.70); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_width(r * .07); redondo(c, -r * .24, -r * .52, r * .48, r * 1.02, r * .10); c.set_source_rgba(*cor('#f5fbff')); c.fill_preserve(); c.set_source_rgba(*cor(AZ)); c.stroke(); c.rectangle(-r * .17, -r * .10, r * .34, r * .53); c.set_source_rgba(*cor('#35c4ff')); c.fill()
    for i in range(4): c.move_to(-r * .17, -r * .32 + i * r * .19); c.line_to(-r * .02, -r * .32 + i * r * .19); c.set_source_rgba(*cor(AZ)); c.set_line_width(r * .045); c.stroke()
    c.set_line_width(r * .07); c.move_to(0, -r * .52); c.line_to(0, -r * .86); c.stroke(); c.move_to(-r * .26, -r * .88); c.line_to(r * .26, -r * .88); c.set_line_width(r * .13); c.set_line_cap(C.LINE_CAP_ROUND); c.stroke(); c.move_to(-r * .36, -r * .52); c.line_to(r * .36, -r * .52); c.stroke(); c.move_to(0, r * .52); c.line_to(0, r * 1.06); c.set_source_rgba(*cor('#c3cde0')); c.set_line_width(r * .07); c.stroke(); c.restore()
class Falta:
    """cartao com o que faltou: entra em t0 e leva o X em tx"""
    def __init__(s, icone, nome, y, t0, tx, w=920, h=236): s.p = (y, t0, tx, w, h); s.ic = icone; s.n = nome; s.sp = desenha(w + 60, h + 60, lambda c: (painel(c, 30, 30, w, h, 40, '#fbf7ec', 1., AZ, 8), c.save(), c.translate(30 + h * .56, 30 + h * .52), icone(c, h * .37), c.restore(), s._tx(c, nome, 30 + h * 1.10, 30 + h / 2, w - h * 2.16)))
    def _tx(s, c, n, x, y, larg):
        ls = n.split('\n'); t = 78
        while max(_larg(c, l, t) for l in ls) > larg: t -= 2
        [_esq(c, l, x, y + (i - (len(ls) - 1) / 2) * t * 1.08, t, '#1b2350') for i, l in enumerate(ls)]
    def __call__(s, im, t):
        y, t0, tx, w, h = s.p
        if t < t0: return im
        u = ease((t - t0) / .28); x = 540 + (1 - u) * 1100; q = max(0., t - tx); sh = 16 * math.exp(-q * 9) * math.sin(q * 60) if q > 0 else 0; im = cola(np.ascontiguousarray(im), s.sp, x + sh, y, 1.)
        if t < tx: return im
        def f(c, _t):
            e = 1 + 1.3 * max(0., 1 - q / .12) ** 2; c.save(); c.translate(x + sh + w / 2 - h * .50, y); c.scale(e, e); r = h * .26
            for lw, co in ((46, AZ), (30, VM)): c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(lw); c.set_source_rgba(*cor(co, min(1, q / .06))); c.move_to(-r, -r); c.line_to(r, r); c.move_to(r, -r); c.line_to(-r, r); c.stroke()
            c.restore()
        return Anim(f)(im, t)
class Mao:
    """a mao com o celular (foto real) e a mensagem escrita na tela dele. tela(c, t) desenha num retangulo de 700 x 1290"""
    QD = np.float32([[1563, 752], [2167, 926], [1858, 2040], [1184, 1835]]); TW, TH = 700, 1290
    def __init__(s, tela_, dur, ang=15.9, k0=.665, k1=.70, cx=540, cy=862):
        im = cv2.imread(acha_midia('m_maocel'))[..., ::-1]; s.t, s.d = tela_, dur; c = s.QD.mean(0); M_ = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), ang, 1.); M_[0, 2] += 1500 - c[0]; M_[1, 2] += 1700 - c[1]; g = cv2.convertScaleAbs(im, alpha=.92); s.im = cv2.warpAffine(g, M_, (3000, 3400), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); s.q = (np.hstack([s.QD, np.ones((4, 1), np.float32)]) @ M_.T).astype(np.float32); s.k = (k0, k1, cx, cy)
        # parede cinza vira um azul fundo de noite, sem mexer na pele nem no aparelho
        g_ = cv2.GaussianBlur(s.im, (0, 0), 1.8).astype(np.int16); solto = (g_[..., 0] - g_[..., 2] < 20) & (g_.max(-1) > 34); h_ = cv2.cvtColor(g_.astype(np.uint8), cv2.COLOR_RGB2HSV); firme = (h_[..., 1] < 40) & (h_[..., 2] > 84) & (np.abs(g_[..., 0] - g_[..., 2]) < 26); a_, b_, c_, d_ = s.q; lado = b_ - a_
        def area(e, d, cima, baixo): m_ = np.zeros(solto.shape, np.uint8); cv2.fillConvexPoly(m_, np.round(np.stack([a_ + (a_ - d_) * cima - lado * e, b_ + (b_ - c_) * cima + lado * d, c_ + (c_ - b_) * baixo + lado * d, d_ + (d_ - a_) * baixo - lado * e])).astype(np.int32), 1); return m_ > 0
        perto, quadro_ = area(.34, .22, .15, .13), area(.018, .018, .012, .012); corpo = area(.045, .045, .125, .118); par = np.where(perto, firme | (solto & (g_.max(-1) < 88) & ~corpo), solto).astype(np.uint8); pele = ((g_[..., 0] - g_[..., 2] > 24) & (g_.max(-1) > 66)); zona = area(-1.0, .24, .02, .02); fora = quadro_.astype(np.uint8); luz_ = zona & (g_[..., 2] - g_[..., 0] > 5) & (g_.max(-1) > 118); n1, l1, s1, _c = cv2.connectedComponentsWithStats((zona & pele).astype(np.uint8))
        for i in range(1, n1):                                                   # cada dedo: a pele e o pedaco dela aceso pela tela viram uma forma so
            if s1[i, 4] < 900: continue
            pt = [np.argwhere(l1 == i)[:, ::-1]]; x0, y0, y1 = s1[i, 0], s1[i, 1], s1[i, 1] + s1[i, 3]; lz = np.zeros_like(luz_); lz[y0 + 6:y1 - 6, max(0, x0 - 60):x0 + 14] = luz_[y0 + 6:y1 - 6, max(0, x0 - 60):x0 + 14]; ln = np.flatnonzero(lz.sum(1) > 9)          # so as linhas em que a pele acesa tem largura de dedo
            if len(ln) > 12: lz[:ln[0]] = False; lz[ln[-1]:] = False; pt.append(np.argwhere(lz)[:, ::-1])
            if len(pt) > 1: cv2.fillConvexPoly(fora, cv2.convexHull(np.vstack(pt).astype(np.int32)), 1)
        par[fora > 0] = 0
        n_, l_, st_, ce_ = cv2.connectedComponentsWithStats(cv2.morphologyEx(par, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))); par = np.isin(l_, [i for i in range(1, n_) if st_[i, 4] > 60000 or (st_[i, 4] > 900 and not perto[int(ce_[i][1]), int(ce_[i][0])])]).astype(np.uint8); par = cv2.morphologyEx(par, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); par[fora > 0] = 0; a = cv2.GaussianBlur(cv2.dilate(par, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 2.0)[..., None]; cz = cv2.GaussianBlur(np.minimum(s.im, 190), (0, 0), 14).mean(-1, keepdims=True); s.im = np.clip(s.im * (1 - a) + (40 + cz * .72) * np.array([.26, .38, .82]) * a, 0, 255).astype(np.uint8)
        # o dedo de cima ficava solto do aparelho depois do recorte: encosta na borda, por tras do celular
        dedos = sorted((int(s1[i, 1]), i) for i in range(1, n1) if s1[i, 4] >= 900); i = dedos[0][1]; largo = (area(-1.0, .42, .02, .02) & pele).astype(np.uint8); nL, lL, sL, _c = cv2.connectedComponentsWithStats(largo); j = int(np.bincount(lL[l1 == i]).argmax()); x, y, w, h = [int(v) for v in sL[j, :4]]      # a zona da mascara cortava a ponta do dedo: aqui ela e mais larga
        A, B_, C_, D = y - 30, y + h + 30, x - 70, x + w + 60; rec = s.im[A:B_, C_:D].copy(); mk = cv2.dilate((lL[A:B_, C_:D] == j).astype(np.uint8), np.ones((5, 5), np.uint8)); som = cv2.dilate(mk, np.ones((25, 25), np.uint8)); az = rec[(som == 0) & (np.arange(rec.shape[1])[None] > (x + w * .5 - C_))]; fundo = cv2.inpaint(rec, som, 5, cv2.INPAINT_TELEA); liso = cv2.GaussianBlur(np.where(som[..., None] > 0, np.median(az, 0), rec).astype(np.float32), (0, 0), 16); sf_ = cv2.GaussianBlur(som.astype(np.float32), (0, 0), 3)[..., None]; fundo = rec * (1 - sf_) + liso * sf_
        Mv_ = np.float32([[1, 0, -s.PUXA], [0, 1, 0]]); tam = (rec.shape[1], rec.shape[0]); m2 = cv2.GaussianBlur(cv2.warpAffine(mk, Mv_, tam).astype(np.float32), (0, 0), 1.2)[..., None]; f2 = cv2.warpAffine(rec, Mv_, tam, borderMode=cv2.BORDER_REPLICATE); novo = fundo * (1 - m2) + f2 * m2; tel = cv2.GaussianBlur(area(.04, .030, .10, .09)[A:B_, C_:D].astype(np.float32), (0, 0), 1.0)[..., None]; s.im[A:B_, C_:D] = np.clip(novo * (1 - tel) + rec * tel, 0, 255).astype(np.uint8)
    PUXA = 18
    def __call__(s, t):
        k0, k1, cx, cy = s.k; u = min(1., t / s.d); k = k0 + (k1 - k0) * u; a = .5 * math.sin(t * .9); M_ = cv2.getRotationMatrix2D((1500., 1700.), a, k); M_[0, 2] += cx - 1500; M_[1, 2] += cy - 1700 + 5 * math.sin(t * 1.3); im = cv2.warpAffine(s.im, M_, (W, H), flags=cv2.INTER_LINEAR if k > .7 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        sf, c = _tela(s.TW, s.TH); s.t(c, t); tx = _img(sf)[..., :3]; q = (np.hstack([s.q, np.ones((4, 1), np.float32)]) @ M_.T).astype(np.float32); P_ = cv2.getPerspectiveTransform(np.float32([[0, 0], [s.TW, 0], [s.TW, s.TH], [0, s.TH]]), q); x0, y0 = np.floor(q.min(0)).astype(int) - 2; x1, y1 = np.ceil(q.max(0)).astype(int) + 2; T0 = np.float32([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]]); o = cv2.warpPerspective(tx, T0 @ P_, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if k < .6 else cv2.INTER_LINEAR); m_ = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillConvexPoly(m_, np.round((q - [x0, y0]) * 16).astype(np.int32), 255, cv2.LINE_AA, 4); m_ = cv2.merge([m_] * 3); f = im[y0:y1, x0:x1]; im[y0:y1, x0:x1] = cv2.add(cv2.multiply(o, m_, scale=1 / 255.), cv2.multiply(f, 255 - m_, scale=1 / 255.)); return im
def sms(t_av, t_msg, t_cep, t_sms, t_num, t_fim, cep='01001-000'):
    """a tela do celular. Primeiro so o aviso da Defesa Civil na tela bloqueada; em t_msg entra a mensagem nova, vazia; o CEP e escrito, depois o numero, e ela sai"""
    def aviso(c, t):
        g = C.LinearGradient(0, 0, 0, 1290); g.add_color_stop_rgba(0, .06, .10, .28, 1); g.add_color_stop_rgba(.6, .13, .27, .62, 1); g.add_color_stop_rgba(1, .30, .52, .84, 1); c.set_source(g); c.paint(); u = ease((t - t_av) / .32)
        if t < t_av: return
        k = 1 + .03 * math.sin((t - t_av) * 30) * math.exp(-(t - t_av) * 3); c.push_group(); c.save(); c.translate(350, 560 - 90 * (1 - u)); c.scale(k, k); redondo(c, -322, -300, 644, 600, 56); c.set_source_rgba(*cor(AM)); c.fill_preserve(); c.set_source_rgba(*cor('#1b2350')); c.set_line_width(10); c.stroke(); c.save(); c.translate(0, -140); c.rotate(.24 * math.sin((t - t_av) * 22) * math.exp(-(t - t_av) * 1.6)); sino(c, 128); c.restore(); texto(c, 'DEFESA CIVIL', 0, 74, 78, '#1b2350'); texto(c, 'aviso para', 0, 160, 66, '#1b2350', C.FONT_WEIGHT_NORMAL); texto(c, 'a sua região', 0, 234, 66, '#1b2350', C.FONT_WEIGHT_NORMAL); c.restore(); c.pop_group_to_source(); c.paint_with_alpha(u)
    def msg(c, t):
        c.rectangle(0, 0, 700, 1290); c.set_source_rgba(*cor('#eef1f8')); c.fill(); c.rectangle(0, 0, 700, 170); c.set_source_rgba(*cor('#1b2a63')); c.fill(); k = 1 + .10 * math.sin(min(1, max(0, (t - t_sms) / .35)) * math.pi); c.save(); c.translate(350, 90); c.scale(k, k); texto(c, 'Mensagem SMS', 0, 0, 74, AM if t >= t_sms else BR); c.restore()
        c.rectangle(0, 170, 700, 210); c.set_source_rgba(1, 1, 1, 1); c.fill(); c.set_source_rgba(*cor('#c9cfe2')); c.rectangle(0, 378, 700, 5); c.fill(); _esq(c, 'Para:', 36, 274, 66, '#6a7190'); nm = ''.join(d for d, h in zip('40199', t_num) if t >= h)
        if nm: _esq(c, nm, 232, 274, 142, '#1b2350')
        xc = 240 + (_larg(c, nm, 142) if nm else 0)
        if t >= t_sms and len(nm) < 5 and (t * 2.4) % 1 < .6: c.rectangle(xc, 216, 7, 116); c.set_source_rgba(*cor(VM)); c.fill()
        tx = cep[:max(0, int((t - t_cep) / .075) + 1)] if t >= t_cep else ''; ev = sv(t_fim, t_fim + .25, t)
        if ev > 0: yb = 560 + 120 * (1 - ev); c.push_group(); redondo(c, 150, yb, 510, 170, 62); c.set_source_rgba(*cor(VD)); c.fill(); texto(c, cep, 405, yb + 86, 88, BR); _dir(c, 'enviado', 650, yb + 226, 56, '#4b5576'); c.pop_group_to_source(); c.paint_with_alpha(ev)
        redondo(c, 30, 1040, 640, 190, 95); c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); c.set_source_rgba(*cor('#1b2a63' if tx and ev < .5 else '#aeb7d2')); c.set_line_width(9); c.stroke()
        if tx and ev < .5: _esq(c, tx, 80, 1136, 108, '#1b2350')
        elif ev < .5: _esq(c, 'seu CEP', 86, 1136, 84, '#9aa1bd')
    def f(c, t):
        u = ease((t - t_msg) / .30)
        if u < 1: aviso(c, t)
        if t >= t_msg: c.save(); c.translate(0, 1290 * (1 - u)); msg(c, t); c.restore()
    return f
class Numerao:
    """o numero enorme no alto, um algarismo por vez, junto com a voz. Cada algarismo ocupa a largura dele: sem buraco no meio"""
    def __init__(s, n, ts, x, y, tam=250):
        s.ts, s.y = ts, y; s.sp = [G.titulo(d, tam, '#ffd02e') for d in n]; _s, c = _tela(10, 10); c.select_font_face(Cm.FAM, C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD); c.set_font_size(tam); w = [c.text_extents(d)[2] + tam * .115 for d in n]; tot = sum(w); s.xs = [x - tot / 2 + sum(w[:i]) + w[i] / 2 for i in range(len(n))]
    def __call__(s, im, t):
        for sp, x, a in zip(s.sp, s.xs, s.ts):
            if t >= a: im = cola(np.ascontiguousarray(im), sp, x, s.y, pop(t, a, 99., .35))
        return im
class Placas:
    """plaquinha que troca de texto sem sobrepor: lista = [(hora, imagem)]"""
    def __init__(s, lista, x, y, t1=99.): s.l, s.x, s.y, s.t1 = lista, x, y, t1
    def __call__(s, im, t):
        k = [i for i, q in enumerate(s.l) if q[0] <= t]
        if not k or t > s.t1: return im
        a, sp = s.l[k[-1]]; return cola(np.ascontiguousarray(im), sp, s.x, s.y, 1 + .09 * math.exp(-(t - a) * 15))
