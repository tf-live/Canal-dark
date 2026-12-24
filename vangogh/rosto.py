"""Rosto do molde: pele pintada, olhos grandes com íris e brilhos, pálpebra, cílios, sobrancelha, boca que fala e barba curta.
Tudo é redesenhado a cada quadro a partir de um estado (piscar, olhar, sobrancelha, boca)."""
import numpy as np, cv2, math
import malha as M, cabeca as Cb
from malha import Malha, ss, suav, un, cor as Hx
from cabeca import UVX, UVY, px, CY
N = 2048; PM = N / (2 * UVX)  # pixels por metro na textura do rosto
H8 = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)

PADRAO = dict(pele='#efc9ad', blush='#d9785c', blush_f=.42, blush_p=(.124, .852, .046, .029), labio='#e79a86', labio_f=.35, linha='#8f3f2c', boca=dict(y=.8240, w=.0440, dip=.0125, grossa=.0019), sexo='m',
              olho=dict(x=.0990, y=.9269, w=.0410, u=.0372, l=.0372, desv=.0093, dy=0., iris=(.0308, .0354), cima='#170d08', meio='#4a2c1e', baixo='#d0a383', cilio=.0092, cor_cilio='#0d0908', prof=.0065),
              sobr=dict(p=((.0550, 1.0170), (.0760, 1.0265), (.1010, 1.0300), (.1330, 1.0170), (.1540, .9965)), esp=(.0046, .0090, .0094, .0070, .0014), cor='#3b2820'), cilios=0, vinco=0., barba=None, pinta=None, sardas=0, rugas=0.)

class Rosto:
    def __init__(s, cab, **k):
        s.c = cab; s.k = {**PADRAO, **k}
        for a in ('olho', 'sobr', 'boca'): s.k[a] = {**PADRAO[a], **k.get(a, {})}
        g = np.linspace(-.20, .20, 161); h = np.linspace(.74, 1.17, 173); X, Y = np.meshgrid(g, h); s.zg = cab.z_frente(X, Y); s.gx, s.gy = g, h
        s.base = s._base(); s.tela = s.base.copy(); s._iris = s._sprite_iris(); s.rects = []; o = s.k['olho']; m = .022
        for sg in (1, -1): x0, y0 = px(sg * o['x'] - o['w'] - m, o['y'] + o['u'] + m, N); x1, y1 = px(sg * o['x'] + o['w'] + m, o['y'] - o['l'] - m, N); s.rects.append([int(x0), int(y0), int(x1 - x0), int(y1 - y0)])
        b = s.k['boca']; x0, y0 = px(-b['w'] * 1.5, b['y'] + .030, N); x1, y1 = px(b['w'] * 1.5, b['y'] - .066, N); s.rects.append([int(x0), int(y0), int(x1 - x0), int(y1 - y0)])
    def z(s, x, y):
        """z da pele por consulta rápida"""
        fx = np.clip((np.asarray(x) - s.gx[0]) / (s.gx[1] - s.gx[0]), 0, len(s.gx) - 1.001); fy = np.clip((np.asarray(y) - s.gy[0]) / (s.gy[1] - s.gy[0]), 0, len(s.gy) - 1.001); i, j = fx.astype(int), fy.astype(int); u, v = fx - i, fy - j; g = s.zg; return (g[j, i] * (1 - u) + g[j, i + 1] * u) * (1 - v) + (g[j + 1, i] * (1 - u) + g[j + 1, i + 1] * u) * v
    def ponto(s, x, y, fora=0.):
        """ponto sobre a pele, afastado pela normal"""
        x, y = np.asarray(x, float), np.asarray(y, float); e = .003; z = s.z(x, y); zx = (s.z(x + e, y) - s.z(x - e, y)) / (2 * e); zy = (s.z(x, y + e) - s.z(x, y - e)) / (2 * e); n = un(np.stack([-zx, -zy, np.ones_like(z)], -1)); return np.stack([x, y, z], -1) + n * np.asarray(fora)[..., None], n
    # ------------------------------------------------------------ pele parada
    def _base(s):
        k = s.k; im = np.empty((N, N, 3), np.float32); im[:] = H8(k['pele']); yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); X = xx / N * 2 * UVX - UVX; Y = UVY - yy / N * 2 * UVX; ax = np.abs(X); o = k['olho']
        def t(c, a): nonlocal im; a = np.asarray(a, np.float32)[..., None]; im = im * (1 - a) + (H8(c) if isinstance(c, str) else np.asarray(c, np.float32)) * a
        esc = H8(k['pele']); q = esc * np.array([.93, .80, .74], np.float32); q2 = esc * np.array([.98, .90, .86], np.float32)
        bx, by, rx, ry = k['blush_p']; t(k['blush'], k['blush_f'] * np.exp(-(((ax - bx) / rx) ** 2 + ((Y - by) / ry) ** 2) ** .95))
        nx, ny, nr, nh = s.c.nariz; t(k['blush'], .20 * np.exp(-((X / (nr * 1.2)) ** 2 + ((Y - ny) / (nr * 1.0)) ** 2))); t(q, .30 * np.exp(-((X / (nr * .95)) ** 2 + ((Y - ny + nr * .95) / (nr * .42)) ** 2)))  # embaixo do nariz
        d = ((ax - o['x']) / (o['w'] * 1.32)) ** 2 + ((Y - o['y'] - .004) / (o['u'] * 1.42)) ** 2; t(q, .34 * np.exp(-d ** 2.2))  # em volta do olho
        t(q, .22 * ss(.775, .748, Y)); t(q2, .25 * ss(1.10, 1.20, Y)); r = np.random.RandomState(4).rand(96, 96).astype(np.float32) - .5; r = cv2.GaussianBlur(cv2.resize(r, (N, N), interpolation=cv2.INTER_CUBIC), (0, 0), 5); im *= (1 + r * .030 * ss(.19, .13, ax))[..., None]
        if k['vinco']:  # dobrinha da pálpebra
            for sg in (1, -1):
                a = np.radians(np.linspace(12, 172, 60)); e = .0050 + .0035 * np.sin(a); x = sg * (o['x'] + (o['w'] + e * .9) * np.cos(a)); y = o['y'] + (o['u'] + o['cilio'] + e) * np.sin(a) ** .9; m = np.zeros((N, N), np.float32); p = np.stack(px(x, y, N), 1); cv2.polylines(m, [np.round(p * 16).astype(np.int32)], False, 1., 8, cv2.LINE_AA, 4); m = np.maximum(cv2.GaussianBlur(m, (0, 0), 2.4), 0); sm = np.zeros((N, N), np.float32); cv2.polylines(sm, [np.round((p + [0, 7]) * 16).astype(np.int32)], False, 1., 26, cv2.LINE_AA, 4); sm = cv2.GaussianBlur(sm, (0, 0), 9); t(esc * np.array([.88, .66, .58], np.float32), np.clip(sm, 0, 1) * .45 * k['vinco']); t(esc * np.array([.66, .40, .32], np.float32), np.clip(m, 0, 1) * .55 * k['vinco'])
        if k['rugas']: s._rugas(im, k['rugas'], esc)
        if k['sardas']:
            r = np.random.RandomState(9)
            for _ in range(int(k['sardas'])): sg = r.choice([-1, 1]); x = sg * abs(r.normal(.095, .030)); y = r.normal(.868, .014); u, v = px(x, y, N); cv2.circle(im, (int(u * 16), int(v * 16)), int(r.uniform(3.2, 6.5) * 16), [float(c) for c in esc * np.array([.80, .60, .47])], -1, cv2.LINE_AA, 4)
        if k['barba']: s._barba(im, X, Y, **k['barba'])
        return np.dstack([np.clip(im, 0, 255).astype(np.uint8), np.full((N, N), 255, np.uint8)])
    def _rugas(s, im, f, esc):
        o = s.k['olho']; c = [float(v) for v in esc * np.array([.74, .54, .46])]; m = np.zeros((N, N), np.float32); L_ = []
        for sg in (1, -1):
            for a, l in ((-6, .020), (8, .023), (22, .017)): t = np.linspace(0, 1, 12); an = math.radians(a); x = sg * (o['x'] + o['w'] + .012 + l * t * math.cos(an)); y = o['y'] + .002 + l * t * math.sin(an) + .003 * np.sin(np.pi * t); L_.append((x, y, 5))
            t = np.linspace(0, 1, 20); L_.append((sg * (.036 + .026 * t), s.c.nariz[1] - .010 - .044 * t - .006 * np.sin(np.pi * t), 6)); t = np.linspace(-1, 1, 24); L_.append((sg * o['x'] + o['w'] * .72 * t, o['y'] - o['l'] - .0125 + .008 * t ** 2, 5))
        for y0 in (1.066, 1.084): t = np.linspace(-1, 1, 40); L_.append((.082 * t, y0 + .005 * np.cos(t * 3) - .010 * t ** 2, 5))
        for x, y, w in L_: p = np.stack(px(x, y, N), 1); cv2.polylines(m, [np.round(p * 16).astype(np.int32)], False, 1., w, cv2.LINE_AA, 4)
        m = np.clip(cv2.GaussianBlur(m, (0, 0), 2.2) * f, 0, 1)[..., None]; im[:] = im * (1 - m * .62) + np.array(c, np.float32) * m * .62
    @staticmethod
    def regiao_barba(x, y, tipo='curta'):
        """onde nasce a barba curta (0..1): contorno do maxilar, cavanhaque, bigode e mosca"""
        ax = np.abs(x); g = lambda a, b, v: ss(a, b, v); lim_ = np.interp(ax, [0, .040, .052, .062, .078, .095, .131, .165, .180, .196, .212], [.7760, .7830, .7920, .8240, .8180, .8010, .8120, .8330, .8560, .9050, .9300]); q = g(lim_ + .007, lim_ - .009, y) * g(.228, .212, ax)
        yb = np.interp(ax, [0, .010, .035, .062, .080], [.8425, .8440, .8450, .8385, .8290]); h = np.interp(ax, [0, .006, .012, .050, .068, .082], [0, .003, .0078, .0088, .0092, .003]); b = g(1.15, .75, np.abs(y - yb) / np.maximum(h, 1e-4)) * (ax < .083); an = g(1.1, .8, np.abs(ax - .0665) / .0098) * (y < .840) * (y > .790); w = np.interp(y, [.782, .790, .800, .807], [.004, .010, .017, .020]); mo = g(1.15, .75, ax / w) * g(.8105, .8060, y) * g(.7800, .7840, y); return np.clip(np.maximum.reduce([q, b, an, mo]), 0, 1), b, mo
    def _barba(s, im, X, Y, cor='#30261f', cor2='#87715f', densa=1., comp=1., fio=6500, tinta=.24, cinza=0.):
        q, b, mo = s.regiao_barba(X, Y); q = cv2.GaussianBlur(q.astype(np.float32), (0, 0), 5); im[:] = im * (1 - q[..., None] * tinta) + (H8(cor) * .45 + H8(s.k['pele']) * .42) * q[..., None] * tinta; r = np.random.RandomState(12); n = 0; c1, c2 = H8(cor), H8(cor2); P = []
        while n < fio:
            x = r.uniform(-.228, .228, 20000); y = r.uniform(.742, .930, 20000); p, bb, mm = s.regiao_barba(x, y); k = r.rand(20000) < p ** 1.2; x, y, bb = x[k], y[k], bb[k]; P.append(np.stack([x, y, bb], 1)); n += len(x)
        P = np.concatenate(P)[:fio]; o = np.argsort(-P[:, 1]); P = P[o]
        for x, y, bb in P:
            sg = 1 if x > 0 else -1; a = math.radians(r.normal(-90 + sg * (50 if bb > .5 else 26 * min(abs(x) / .12, 1)), 12)); l = r.uniform(.0050, .0088) * comp * (.85 if bb > .5 else 1.); u, v = px(x, y, N); t = r.rand(); c = c1 * (1 - t) + c2 * t; c = np.full(3, 150.) + r.normal(0, 18) if r.rand() < cinza else c; c = [float(z) for z in np.clip(c, 0, 255)]; m1 = (u + l * .55 * PM * math.cos(a), v - l * .55 * PM * math.sin(a)); e = (u + l * PM * math.cos(a + sg * .22), v - l * PM * math.sin(a + sg * .22)); f = lambda p_: (int(p_[0] * 16), int(p_[1] * 16)); cv2.line(im, f((u, v)), f(m1), c, 3, cv2.LINE_AA, 4); cv2.line(im, f(m1), f(e), c, 2, cv2.LINE_AA, 4)
    def cerdas(s, n=3400, cor='#30261f', cor2='#87715f', comp=1., cinza=0., seed=5):
        """pelinhos em 3D na barba, para o contorno do queixo ficar felpudo"""
        r = np.random.RandomState(seed); P = []; k = 0
        while k < n: x = r.uniform(-.196, .196, 8000); y = r.uniform(.7455, .905, 8000); p, bb, mm = s.regiao_barba(x, y); z = s.c.z_frente(x, y); ok = (r.rand(8000) < p ** 1.4 * np.where(bb > .5, .55, 1.)) & (z > .012); P.append(np.stack([x[ok], y[ok], z[ok], bb[ok]], 1)); k += ok.sum()
        P = np.concatenate(P)[:n]
        # queixo por baixo: a frente não enxerga, então nasce por direção
        a = r.uniform(-1.25, 1.25, n // 3); e = r.uniform(-1.52, -.98, n // 3); d = np.stack([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)], 1); q = s.c.ponto(d); q = q[q[:, 2] > -.02]; P = np.concatenate([P[:, :3], q]); bb = np.r_[P[:, 0] * 0][:len(P)]; e = 2e-3; f = lambda p: np.linalg.norm(p - s.c.C, axis=1) - s.c.raio(un(p - s.c.C)); nn = un(np.stack([f(P + np.eye(3)[i] * e) - f(P - np.eye(3)[i] * e) for i in range(3)], 1)); m = len(P); sg = np.sign(P[:, 0]); mb = s.regiao_barba(P[:, 0], P[:, 1])[1] > .5; dirc = nn * np.where(mb, .50, .55)[:, None] + np.stack([sg * np.where(mb, .60, .22), -np.where(mb, .60, .88), 0 * sg], 1) + r.normal(0, .15, (m, 3)); dirc = un(dirc - nn * np.minimum((dirc * nn).sum(1) - .28, 0)[:, None]); l = r.uniform(.0040, .0076, m) * comp * np.where(mb, .90, 1.); w = r.uniform(.00055, .00085, m); a1 = un(np.cross(dirc, r.normal(0, 1, (m, 3)))); a2 = np.cross(dirc, a1); ang = np.array([0, 2.094, 4.189]); b = P[:, None] - nn[:, None] * .001 + (a1[:, None] * np.cos(ang)[None, :, None] + a2[:, None] * np.sin(ang)[None, :, None]) * w[:, None, None]; tip = P + dirc * l[:, None] - np.array([0, 1, 0]) * (l * .18)[:, None]; V = np.concatenate([b, tip[:, None]], 1).reshape(-1, 3); i = np.arange(m)[:, None] * 4; T = np.concatenate([np.concatenate([i + a_, i + (a_ + 1) % 3, i + 3], 1) for a_ in range(3)]); t = r.rand(m)[:, None]; c = Hx(cor) * (1 - t) + Hx(cor2) * t; c = np.where(r.rand(m)[:, None] < cinza, .62, c); C = np.repeat(c[:, None], 4, 1); C[:, 3] = C[:, 3] * 1.15 + .02; mm = Malha(V, T, None, None, 'barba'); mm.cor = np.clip(C.reshape(-1, 3), 0, 1); rad = np.concatenate([(b - P[:, None]), dirc[:, None] * .001], 1).reshape(-1, 3); fc = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); ru = (fc * rad[T[:, 0]]).sum(1) < 0; mm.tri[ru] = mm.tri[ru][:, ::-1]; mm.n = un(np.repeat(nn[:, None], 4, 1).reshape(-1, 3) * .6 + un(rad) * .5); return mm
    # ------------------------------------------------------------ olho
    def _sprite_iris(s, n=512):
        """íris pronta (RGBA), com degradê, raios e pupila"""
        o = s.k['olho']; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); u = (xx + .5) / n * 2.2 - 1.1; v = (yy + .5) / n * 2.2 - 1.1; r = np.hypot(u, v); a = np.arctan2(v, u); c0, c1, c2 = H8(o['cima']), H8(o['meio']), H8(o['baixo']); t = ss(-.75, .95, v)[..., None]; im = np.where(t < .5, c0 + (c1 - c0) * t * 2, c1 + (c2 - c1) * (t * 2 - 1)); rs = np.random.RandomState(3); f = np.zeros_like(a); [f.__iadd__(np.sin(a * k + rs.uniform(0, 6.28)) * rs.uniform(.3, 1)) for k in (17, 23, 31, 41, 53)]; f = f / 3; anel = ss(.42, .66, r) * ss(1.0, .84, r); im = im * (1 + (.30 * f * anel * ss(-.4, .5, v))[..., None]); lu = np.exp(-(((u) / .62) ** 2 + ((v - .66) / .30) ** 2))[..., None]; im = im + (np.minimum(c2 * 1.35, 255) - im) * lu * .50; im = im * (1 - .82 * ss(.80, 1.0, r))[..., None]; p = np.hypot(u / o.get('pup', .56), (v + .10) / o.get('pupa', .70)); im = im * (1 - ss(1.10, .92, p))[..., None] + np.array([6, 4, 4.]) * ss(1.10, .92, p)[..., None]; al = ss(1.012, .985, r) * 255; return np.dstack([np.clip(im, 0, 255), al]).astype(np.float32)
    def olho_geo(s, sg):
        """calota do globo, um pouco atrás da pele, para o olho ter fundura"""
        o = s.k['olho']; n = 26; u = np.linspace(-1.32, 1.32, n); U, V = np.meshgrid(u, u); x = sg * o['x'] + U * o['w']; y = o['y'] - V * max(o['u'], o['l']); P, nn = s.ponto(x, y); d = o['prof'] - .0042 * np.maximum(1 - (U ** 2 + V ** 2), -.6); P = P - nn * d[..., None]; m = M.grade(P, uv=np.stack([U / 2.64 + .5, V / 2.64 + .5], -1), mat='olho_e' if sg > 0 else 'olho_d'); return m.vira() if m.n[:, 2].mean() < 0 else m
    def olho_tex(s, sg, st, n=384):
        """pinta um olho: branco com sombra da pálpebra, íris na posição do olhar e brilhos fixos"""
        o = s.k['olho']; h = max(o['u'], o['l']); esc = n / (2.64 * o['w']); esv = n / (2.64 * h); yy, xx = s._yx(n); U = (xx + .5) / n * 2.64 - 1.32; V = (yy + .5) / n * 2.64 - 1.32; f = st['fecha_e' if sg > 0 else 'fecha_d']; topo = -np.sqrt(np.maximum(1 - (U / 1.02) ** 2, 0)) * (1 - f * 1.2); som = np.clip((V - topo) / .62, 0, 1); som = .66 + .34 * som ** .8; lat = 1 - .10 * np.clip(np.abs(U) - .55, 0, 1); im = np.array([244, 241, 240], np.float32) * (som * lat)[..., None]; gx, gy = st['olhar']; ex = np.clip(gx, -1, 1) * o['w'] * .40; ey = np.clip(gy, -1, 1) * h * .34; cx = n / 2 + (-sg * o['desv'] + ex) * esc; cy = n / 2 - (o['dy'] + ey) * esv; k = 1 + st.get('pupila', 0.); sx, sy = o['iris'][0] * k * esc * 2.2 / 512, o['iris'][1] * k * esv * 2.2 / 512; A = np.array([[sx, 0, cx - 256 * sx], [0, sy, cy - 256 * sy]], np.float32); w = cv2.warpAffine(s._iris, A, (n, n), flags=cv2.INTER_AREA if sx < .6 else cv2.INTER_LINEAR); a = w[..., 3:] / 255; w = cv2.warpAffine(s._iris * np.array([1, 1, 1, 0], np.float32) * (s._iris[..., 3:] / 255), A, (n, n), flags=cv2.INTER_LINEAR)[..., :3]; im = im * (1 - a) + w * (.70 + .30 * som)[..., None]; r0 = o['iris'][0]; r1 = o['iris'][1]
        for dx, dy, rr, al in o.get('brilhos', ((-.47, .45, .235, 1.), (.46, .38, .105, .95), (-.60, -.60, .085, .85), (.62, -.58, .10, .80))):  # brilho: reflexo da luz, então fica no mesmo lado nos dois olhos e quase não anda com o olhar
            X = cx + (dx * r0 - ex * .35) * esc; Y = cy - (dy * r1 - ey * .35) * esv; m = np.zeros((n, n), np.float32); cv2.ellipse(m, (int(X * 16), int(Y * 16)), (int(rr * r0 * esc * 16), int(rr * r0 * 1.12 * esv * 16)), 0, 0, 360, 1., -1, cv2.LINE_AA, 4); im = im * (1 - m[..., None] * al) + 255 * m[..., None] * al
        return np.dstack([np.clip(im, 0, 255).astype(np.uint8), np.full((n, n), 255, np.uint8)])
    _g = {}
    def _yx(s, n):
        if n not in s._g: s._g[n] = np.mgrid[0:n, 0:n].astype(np.float32)
        return s._g[n]
    def _curvas(s, sg, st, n=49):
        """abertura do olho: ângulo -> pontos da pálpebra de cima e de baixo"""
        o = s.k['olho']; f = float(np.clip(st['fecha_e' if sg > 0 else 'fecha_d'], 0, 1)); fz = float(st.get('feliz', 0.)); ab = float(st.get('arregala', 0.)); t = np.linspace(-1, 1, n); m = 2.18; u = o['u'] * (1 + .10 * ab) * (1 - np.abs(t) ** m) ** (1 / m); l = -o['l'] * (1 + .04 * ab) * (1 - np.abs(t) ** 2.3) ** (1 / 2.3); c = -.34 * o['l'] * (1 - t ** 2); c = c * (1 - fz) + fz * (.42 * o['u'] * (1 - t ** 2) - .10 * o['u']); l = l + fz * .30 * o['l'] * (1 - t ** 2) * (1 - f); u2 = u * (1 - f) + c * f; l2 = l * (1 - f ** 1.6) + c * f ** 1.6; return t, u2, np.minimum(l2, u2)
    def pinta(s, st):
        """atualiza pálpebras e boca na textura. devolve os retângulos mudados"""
        o = s.k['olho']; T = s.tela
        for i, sg in enumerate((1, -1)):
            x0, y0, w, h = s.rects[i]; R = s.base[y0:y0 + h, x0:x0 + w].copy(); t, u, l = s._curvas(sg, st); X = sg * o['x'] + sg * t * o['w']; pu = np.stack(px(X, o['y'] + u, N), 1) - [x0, y0]; pl = np.stack(px(X, o['y'] + l, N), 1) - [x0, y0]; f = st['fecha_e' if sg > 0 else 'fecha_d']
            if f > .03:  # pálpebra que desceu
                m = np.zeros((h, w), np.uint8); t0, u0, l0 = s._curvas(sg, dict(st, fecha_e=0, fecha_d=0, feliz=0)); p0 = np.stack(px(X, o['y'] + u0 + .002, N), 1) - [x0, y0]; q0 = np.stack(px(X, o['y'] + l0 - .001, N), 1) - [x0, y0]; cv2.fillPoly(m, [np.round(np.concatenate([p0, q0[::-1]]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); g = cv2.GaussianBlur(m, (0, 0), 9).astype(np.float32)[..., None] / 255 * min(f * 1.6, 1.); yy_ = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]; c = H8(s.k['pele']) * (np.array([1., .945, .915]) * (1 - yy_ * .5) + np.array([.97, .88, .84]) * yy_ * .5); R[..., :3] = (R[..., :3] * (1 - g * .85) + c * g * .85).astype(np.uint8)
            m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(np.concatenate([pu, pl[::-1]]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); li = np.zeros((h, w), np.uint8); cv2.polylines(li, [np.round(pl * 16).astype(np.int32)], False, 255, 7, cv2.LINE_AA, 4); a = cv2.GaussianBlur(li, (0, 0), 1.1).astype(np.float32)[..., None] / 255 * (.75 if s.k['sexo'] == 'f' else .62); R[..., :3] = (R[..., :3] * (1 - a) + H8(s.k['pele']) * np.array([.55, .36, .30]) * a).astype(np.uint8); R[..., 3] = 255 - m; T[y0:y0 + h, x0:x0 + w] = R
        s._boca(st['boca']); return s.rects
    # ------------------------------------------------------------ boca
    def _boca(s, b):
        """b: abre (0..1), largo (-1..1), bico (0..1), sorriso (-1..1), dentes (0..1), lingua (0..1), lado (-1..1)"""
        k = s.k['boca']; x0, y0, w, h = s.rects[2]; R = s.base[y0:y0 + h, x0:x0 + w, :3].astype(np.float32); ab, la, bi, so, de, li, ld = (float(b.get(n, 0.)) for n in ('abre', 'largo', 'bico', 'sorriso', 'dentes', 'lingua', 'lado')); W = k['w'] * (1 + .22 * la) * (1 - .50 * bi) * (1 + .10 * max(so, 0)); t = np.linspace(-1, 1, 61); dip = k['dip'] * (.40 + .60 * so) * (1 - .8 * bi); base = k['y'] - dip * (1 - np.abs(t) ** 2.0) + .0030 * ld * t + .0022 * max(so, 0) * np.abs(t) ** 6; hu = ab * .0085 * (1 + .9 * bi); hd = ab * .0260 * (1 - .15 * bi); e = 2.6 - .6 * bi; fo = np.maximum(1 - np.abs(t) ** e, 0) ** (1 / (1.5 + .5 * bi)); up = base + hu * fo; dn = base - hd * fo; X = W * t; P = lambda x, y: np.stack(px(x, y, N), 1) - [x0, y0]; poly = lambda a, c: np.round(np.concatenate([a, c[::-1]]) * 16).astype(np.int32)
        def mk(p, bl=0.):
            m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [p], 255, cv2.LINE_AA, 4); m = cv2.GaussianBlur(m, (0, 0), bl) if bl else m; return m.astype(np.float32)[..., None] / 255
        def cobre(c, m): R[:] = R * (1 - m) + (H8(c) if isinstance(c, str) else c) * m
        lb = s.k['labio_f']
        if lb:  # lábios: embaixo mais cheio, em cima só um filete
            g = (1 - np.abs(t) ** 2.2); ei = .0105 * (1 + .5 * bi) * g ** .8 * (1.0 if s.k['sexo'] == 'f' else .55); es = .0048 * (1 + .9 * bi) * g ** .7 * (1 - .28 * np.exp(-(t / .12) ** 2)) * (1. if s.k['sexo'] == 'f' else .35); cobre(s.k['labio'], mk(poly(P(X * 1.0, dn + .0008), P(X * .97, dn - ei)), 2.6) * lb); cobre(H8(s.k['labio']) * .90, mk(poly(P(X * .98, up + es), P(X, up - .0008)), 1.6) * lb * .9); z = mk(poly(P(X * .45, dn - ei * .28), P(X * .45, dn - ei * .60)), 3.2); cobre(np.minimum(H8(s.k['labio']) * 1.22, 255), z * lb * .65)
        cobre(H8(s.k['pele']) * np.array([.84, .70, .63]), mk(poly(P(X * .60, dn - .0145 - .0035 * (1 - t ** 2)), P(X * .60, dn - .0175 - .0060 * (1 - t ** 2))), 6.) * .45)
        if ab > .02:
            m = mk(poly(P(X, up), P(X, dn))); yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]; top, bot = px(0, up[30], N)[1] - y0, px(0, dn[30], N)[1] - y0; g = np.clip((np.arange(h, dtype=np.float32) - top) / max(bot - top, 1), 0, 1)[:, None, None]; c = H8('#3a0d10') * (1 - g) + H8('#7a2424') * g; R[:] = R * (1 - m) + c * m
            if li > .02: q = np.zeros((h, w), np.uint8); u, v = px(0, dn[30] - .0040 + .0125 * li * min(ab * 1.4, 1), N); cv2.ellipse(q, (int((u - x0) * 16), int((v - y0 + .0120 * PM) * 16)), (int(W * .62 * PM * 16), int(.0150 * PM * 16)), 0, 0, 360, 255, -1, cv2.LINE_AA, 4); q = cv2.GaussianBlur(q, (0, 0), 1.2).astype(np.float32)[..., None] / 255 * m; cobre('#cf6a62', q)
            if de > .02: hd_ = min(.0072, (hu + hd) * .42) * de; m2 = mk(poly(P(X * .93, up + .002), P(X * .93, up - hd_ * (1 - .25 * t ** 2))), .8) * m; cobre('#f6f1ec', m2)
            for a in (P(X, up), P(X, dn)): q = np.zeros((h, w), np.uint8); cv2.polylines(q, [np.round(a * 16).astype(np.int32)], False, 255, max(3, int(k['grossa'] * PM * .85)), cv2.LINE_AA, 4); cobre(H8(s.k['linha']) * .80, q.astype(np.float32)[..., None] / 255 * .85)
        else:
            g = np.clip(1.25 - np.abs(t) ** 3 * .55, .3, 1.25); th = k['grossa'] * g / 2; cobre(s.k['linha'], mk(poly(P(X, base + th * 1.1), P(X, base - th * .9)), .8) * .95)
        for sg in (1, -1): u, v = px(sg * W * 1.03, base[0] + .0012, N); q = np.zeros((h, w), np.uint8); cv2.ellipse(q, (int((u - x0) * 16), int((v - y0) * 16)), (int(.0030 * PM * 16), int(.0042 * PM * 16)), sg * 25, 0, 360, 255, -1, cv2.LINE_AA, 4); cobre(H8(s.k['pele']) * np.array([.80, .60, .52]), cv2.GaussianBlur(q, (0, 0), 6.).astype(np.float32)[..., None] / 255 * (.45 + .25 * max(so, 0)))
        s.tela[y0:y0 + h, x0:x0 + w, :3] = np.clip(R, 0, 255).astype(np.uint8)
    # ------------------------------------------------------------ peças que se mexem: faixa de cílio, cílios e sobrancelha
    def _faixa(s, sg, st, n=44, m=6):
        """contorno grosso da pálpebra de cima"""
        o = s.k['olho']; a = np.radians(np.linspace(-24, 181, n)); f = float(np.clip(st['fecha_e' if sg > 0 else 'fecha_d'], 0, 1)); t, u, l = s._curvas(sg, st, 97); c = np.cos(a); si = np.sin(a); tt = np.sign(c) * np.abs(c) ** (2 / 2.18); yb = np.where(si >= 0, np.interp(tt, t, u), np.interp(tt, t, l) * np.clip(-si / .41, 0, 1) + np.interp(tt, t, u) * (1 - np.clip(-si / .41, 0, 1))); xb = tt * o['w']
        e = o['cilio'] * np.interp(np.degrees(a), [-24, 0, 25, 60, 95, 135, 170, 181], [.05, .62, 1.0, 1.05, 1.0, .80, .42, .10]) * (1 - .22 * f); nx, ny = np.cos(a) / o['w'], np.sin(a) / o['u'] * (1 - f) + f * .35 / o['u']; ln = np.hypot(nx, ny); nx, ny = nx / ln, ny / ln; v = np.linspace(-.14, 1, m); X = xb[:, None] + nx[:, None] * e[:, None] * v; Y = yb[:, None] + ny[:, None] * e[:, None] * v; al = .0014 + .0030 * np.sqrt(np.maximum(1 - (v * 2 - .86) ** 2 / 1.3, 0)) * np.minimum(e / o['cilio'], 1)[:, None]; P, nn = s.ponto(sg * (o['x'] + X), o['y'] + Y, al); return P, (xb, yb, nx, ny, a)
    def _cilios(s, sg, st, q):
        """cílios soltos: grandes no canto de fora, miúdos embaixo"""
        o = s.k['olho']; xb, yb, nx, ny, a = q; L_ = s.k['cilios']; g = np.degrees(a); r = []
        for ang, comp, vira, lg in ((-9, .0120, -.42, .0050), (6, .0165, -.02, .0056), (22, .0170, .26, .0054), (38, .0120, .46, .0044)):
            i = int(np.argmin(np.abs(g - ang))); e = o['cilio'] * .35; b = np.array([xb[i] + nx[i] * e, yb[i] + ny[i] * e]); d = np.array([nx[i], ny[i]]); d = np.array([d[0] * math.cos(vira) - d[1] * math.sin(vira), d[0] * math.sin(vira) + d[1] * math.cos(vira)]); lt = np.array([-d[1], d[0]]); c = comp * L_; k = np.linspace(0, 1, 6); eixo = b + d * (k * c)[:, None] + np.array([0, 1]) * (k ** 2 * c * .55)[:, None]; w = (lg * (1 - k) ** 1.15 + .0002)[:, None]; pts = np.stack([eixo - lt * w, eixo, eixo + lt * w], 1); P, nn = s.ponto(sg * (o['x'] + pts[..., 0]), o['y'] + pts[..., 1], .0022 + .0052 * k[:, None] + np.array([0, .0012, 0])[None]); r.append(P)
        return np.array(r)
    def _sobr(s, sg, st, n=30, m=7):
        k = s.k['sobr']; p = M.spline(k['p'], n); t = np.linspace(0, 1, n); e = np.interp(t, np.linspace(0, 1, len(k['esp'])), k['esp']); e = M.gf(e, 1.2, mode='nearest'); sb, fr, tr = st.get('sobe', 0.) + (st.get('sobe_e', 0.) if sg > 0 else st.get('sobe_d', 0.)), st.get('franze', 0.), st.get('triste', 0.); i = 1 - t; y = p[:, 1] + .0150 * sb * (1 - .25 * np.abs(t - .45) * 2) - .0135 * fr * i ** 1.4 + .0150 * tr * i ** 1.6 - .0070 * tr * t ** 1.5 + .0030 * fr * t; x = p[:, 0] - .0085 * fr * i ** 1.2; q = np.stack([x, y], 1); tg = un(np.gradient(q, axis=0)); nr = np.stack([-tg[:, 1], tg[:, 0]], 1); v = np.linspace(-1, 1, m); X = q[:, None, 0] + nr[:, None, 0] * e[:, None] * v; Y = q[:, None, 1] + nr[:, None, 1] * e[:, None] * v; P, nn = s.ponto(sg * X, Y, .0006 + .0036 * np.sqrt(np.maximum(1 - v ** 2 * .97, 0)) * np.minimum(e / .006, 1)[:, None]); return P
    def moveis(s, st):
        """malhas que mudam a cada quadro (sempre com os mesmos triângulos)"""
        r = []; o = s.k['olho']; cs = Hx(s.k['sobr']['cor'])
        for sg in (1, -1):
            P, q = s._faixa(sg, st); m = M.grade(P, mat='cilio', cor=Hx(o['cor_cilio'])); r.append(m.vira() if m.n[:, 2].mean() < 0 else m)
            if s.k['cilios']:
                for c in s._cilios(sg, st, q): m = M.grade(c, mat='cilio', cor=Hx(o['cor_cilio'])); r.append(m.vira() if m.n[:, 2].mean() < 0 else m)
            P = s._sobr(sg, st); n, k = P.shape[:2]; U, V = np.meshgrid(np.linspace(0, 1.6, k), np.linspace(0, 1.2, n)); m = M.grade(P, uv=np.stack([U + 4 * (901 + (sg > 0)), V], -1), mat='sobrancelha', cor=cs); r.append(m.vira() if m.n[:, 2].mean() < 0 else m)
        return r

NEUTRO = dict(fecha_e=0., fecha_d=0., feliz=0., arregala=0., olhar=(0., 0.), pupila=0., sobe=0., sobe_e=0., sobe_d=0., franze=0., triste=0., boca=dict(abre=0., largo=0., bico=0., sorriso=1., dentes=0., lingua=0., lado=0.))
