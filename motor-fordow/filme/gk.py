"""Fontes de imagem que os dois filmes usam: foto com varias paradas, binoculo, lanterna, mosaico, onda de som, tela final."""
import gj as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})   # traz tambem os nomes com _ na frente
def toon(n):
    def f(q):
        if not os.path.exists(f'{SD}/toon/{n}.mp4'): raise FileNotFoundError(n)
        return Video(f'{SD}/toon/{n}.mp4', 0., q.dur)
    return f
class FotoK:
    """foto com varias paradas: chaves (t, cx, cy, zoom)"""
    def __init__(s, arq, *k, brilho=1.):
        im = cv2.imread(arq if '/' in arq else acha_midia(arq)); assert im is not None, arq; zm = max(q[3] for q in k) * _cobre(im); f = min(1., zm * 1.25); im = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA) if f < .8 else im; s.im = im[..., ::-1].copy(); s.im = cv2.convertScaleAbs(s.im, alpha=brilho) if brilho != 1 else s.im; s.k0 = _cobre(s.im); s.k = k
    def cam(s, t):
        q = [k for k in s.k if k[0] <= t] or [s.k[0]]; a = q[-1]; b = next((k for k in s.k if k[0] > t), a); u = sv(a[0], b[0], t) if b is not a else 0; cx, cy = a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u; z = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u); k = s.k0 * z; h, w = s.im.shape[:2]; cx = min(max(cx, W / 2 / k / w), 1 - W / 2 / k / w); cy = min(max(cy, H / 2 / k / h), 1 - H / 2 / k / h); return k, cx * w, cy * h
    def xy(s, fx, fy, t): k, cx, cy = s.cam(t); h, w = s.im.shape[:2]; return W / 2 + (fx * w - cx) * k, H / 2 + (fy * h - cy) * k
    def __call__(s, t): k, cx, cy = s.cam(t); return cv2.warpAffine(s.im, np.float32([[k, 0, W / 2 - cx * k], [0, k, H / 2 - cy * k]]), (W, H), flags=cv2.INTER_AREA if k < .7 else cv2.INTER_LINEAR if k < 1.3 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def ponta(f, fx, fy, tx, dx, dy, t0, t1=99., co=NE_, tam=46): return Aponta(lambda t: f.xy(fx, fy, t), tx, dx, dy, t0, t1, co, tam)
class Borra:
    """fonte parada fora de foco e escura, para fundo de texto"""
    def __init__(s, f, sg=9., esc=.55, tinge=None): s.f, s.sg, s.e, s.ti = f, sg, esc, tinge
    def __call__(s, t): q = cv2.resize(s.f(t), (W // 4, H // 4), interpolation=cv2.INTER_AREA); q = cv2.GaussianBlur(q, (0, 0), s.sg / 2); q = cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC); e = s.e(t) if callable(s.e) else s.e; return cv2.merge([cv2.convertScaleAbs(q[..., i], alpha=e * (s.ti[i] if s.ti else 1)) for i in range(3)])
class Binoculo:
    """a fonte vista pelo binoculo; olho(t) = desvio (dx, dy) em pixels"""
    def __init__(s, f, r=400, olho=None):
        s.f, s.o = f, olho or (lambda t: (6 * math.sin(t * 1.9), 5 * math.sin(t * 2.6 + 1))); m_ = np.zeros((H + 160, W + 160), np.float32)
        for sg in (-1, 1): cv2.circle(m_, (int((W / 2 + 80 + sg * r * .62) * 8), int((H / 2 + 80 - 40) * 8)), int(r * 8), 1., -1, cv2.LINE_AA, 3)
        s.m = cv2.GaussianBlur(m_, (0, 0), 7); v = cv2.GaussianBlur(m_, (0, 0), 46); s.m = (np.clip(s.m * (.42 + .58 * np.clip((v - .45) / .5, 0, 1)), 0, 1) * 255).astype(np.uint8)
    def __call__(s, t): dx, dy = s.o(t); x, y = int(80 + np.clip(dx, -78, 78)), int(80 + np.clip(dy, -78, 78)); a = s.m[y:y + H, x:x + W]; return cv2.multiply(s.f(t), cv2.merge([a, a, a]), scale=1 / 255.)
class Lanterna:
    """so o facho da lanterna mostra a imagem. pos(t) -> (x, y)"""
    def __init__(s, f, pos, r=330, base=.10): s.f, s.p, s.r, s.b = f, pos, r, base; y, x = np.mgrid[0:2 * H // 4, 0:2 * W // 4].astype(np.float32); d = np.hypot(x - W // 4, y - H // 4) * 4 / r; s.m = np.clip((1.12 - d) / .45, 0, 1) ** 1.4
    def __call__(s, t): x, y = s.p(t); q = cv2.warpAffine(s.m, np.float32([[4, 0, x - W], [0, 4, y - H]]), (W, H), flags=cv2.INTER_LINEAR); a = np.clip((s.b + (1 - s.b) * q) * 255, 0, 255).astype(np.uint8); im = s.f(t); return cv2.merge([cv2.multiply(im[..., 0], a, scale=1 / 255.), cv2.multiply(im[..., 1], a, scale=.97 / 255.), cv2.multiply(im[..., 2], a, scale=.84 / 255.)])
class Mosaico:
    """foto censurada: quadradoes que tremem"""
    def __init__(s, f, n=26, x0=.30, x1=.78, y0=.12, y1=.86): s.f, s.p = f, (n, x0, x1, y0, y1)
    def __call__(s, t): n, a, b, c_, d = s.p; im = s.f(t).copy(); x0, x1, y0, y1 = int(a * W), int(b * W), int(c_ * H), int(d * H); q = im[y0:y1, x0:x1]; e = (x1 - x0) // n; j = int(t * 5) % 3 * 7; q = np.roll(q, j, 1); q = cv2.resize(q, (n, max(1, (y1 - y0) // e)), interpolation=cv2.INTER_AREA); im[y0:y1, x0:x1] = cv2.resize(q, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST); return im
class Seca:
    """a cor vai embora (e a imagem escurece) entre a e b; volta=True faz o contrario"""
    def __init__(s, f, a, b, volta=False, fim=.80, tinge=(1.05, .97, .84)): s.f, s.p = f, (a, b, volta, fim, tinge)
    def __call__(s, t):
        a, b, v, fi, ti = s.p; u = sv(a, b, t); u = 1 - u if v else u; im = s.f(t)
        if u <= 0: return im
        y = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY); g_ = cv2.merge([cv2.convertScaleAbs(y, alpha=fi * k) for k in ti]); return cv2.addWeighted(im, 1 - u, g_, u, 0)
class Passa:
    """varias fontes seguidas; cada uma comeca na sua hora. fus = segundos de fusao"""
    def __init__(s, *ps, fus=0.): s.ps, s.fu = ps, fus
    def __call__(s, t):
        k = max([i for i, (a, _) in enumerate(s.ps) if t >= a - 1e-6] or [0]); im = s.ps[k][1](max(0., t - s.ps[k][0]))
        if s.fu and k and t - s.ps[k][0] < s.fu: u = (t - s.ps[k][0]) / s.fu; im = cv2.addWeighted(im, u, s.ps[k - 1][1](t - s.ps[k - 1][0]), 1 - u, 0)
        return im
class Tapete:
    """n retratinhos redondos enchem a tela, um por um"""
    def __init__(s, arq, foco, n=400, cols=32, t0=0., d=2.4, r_=None):
        s.n, s.c, s.p = n, cols, (t0, d); s.l = math.ceil(n / cols); e = min((W - 120) / cols, 800 / s.l); s.e = e; im = cv2.imread(acha_midia(arq))[..., ::-1]; h, w = im.shape[:2]; z = foco[2] * min(h, w); x, y = int(foco[0] * w - z / 2), int(foco[1] * h - z / 2); q = im[max(0, y):int(y + z), max(0, x):int(x + z)]; D_ = int(e * .88); q = cv2.LUT(cv2.resize(q, (D_, D_), interpolation=cv2.INTER_AREA), np.clip((np.arange(256) / 255) ** .62 * 268, 0, 255).astype(np.uint8)); m_ = np.zeros((D_ * 4, D_ * 4), np.uint8); cv2.circle(m_, (D_ * 2, D_ * 2), D_ * 2 - 3, 255, -1, cv2.LINE_AA); m_ = cv2.resize(m_, (D_, D_), interpolation=cv2.INTER_AREA); s.sp = np.dstack([cv2.multiply(q, cv2.merge([m_] * 3), scale=1 / 255.), m_]); s.ord = np.random.default_rng(3).permutation(n)
    def __call__(s, im, t):
        t0, d = s.p; k = int(np.clip((t - t0) / d, 0, 1) * s.n); im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy(); x0 = (W - s.c * s.e) / 2 + s.e / 2; y0 = 100 + s.e / 2; D_ = s.sp.shape[0]
        for i in s.ord[:k]: x, y = int(x0 + (i % s.c) * s.e - D_ / 2), int(y0 + (i // s.c) * s.e - D_ / 2); q = im[y:y + D_, x:x + D_]; a = 255 - s.sp[..., 3]; im[y:y + D_, x:x + D_] = cv2.add(cv2.multiply(q, cv2.merge([a] * 3), scale=1 / 255.), s.sp[..., :3])
        return im
def onda(x, y, w, h, t0, t1=99., co='#35c4ff', n=54):
    """onda de som tocando, com o botao de play"""
    r = np.random.default_rng(6); a = np.abs(np.sin(np.arange(n) * .42)) * r.uniform(.35, 1, n) * (.35 + .65 * np.abs(np.sin(np.arange(n) * .11 + .6)))
    def f(c, t):
        u = pop(t, t0, t1, .3); redondo(c, x - w / 2 - 130, y - h / 2 - 34, w + 190, h + 68, 40); c.set_source_rgba(*cor(AZ, .88 * min(1, u))); c.fill(); k = (t - t0) / 2.6
        c.arc(x - w / 2 - 58, y, 44, 0, TAU); c.set_source_rgba(*cor(AM, min(1, u))); c.fill(); c.move_to(x - w / 2 - 74, y - 24); c.line_to(x - w / 2 - 32, y); c.line_to(x - w / 2 - 74, y + 24); c.close_path(); c.set_source_rgba(*cor(AZ, min(1, u))); c.fill(); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(w / n * .52)
        for i in range(n): v = a[i] * (1 + .25 * math.sin(t * 13 + i)) * h / 2 * u; X = x - w / 2 + 26 + i * (w / n); c.move_to(X, y - v - 2); c.line_to(X, y + v + 2); c.set_source_rgba(*cor(co if i / n < k else '#8fa6d8', min(1, u))); c.stroke()
    return Anim(f, t0, t1)
@functools.lru_cache(None)
def placa_verde(linhas, w=900, tam=74):
    s, c = _tela(w + 80, len(linhas) * int(tam * 1.4) + 150); h = len(linhas) * int(tam * 1.4) + 70; redondo(c, 40, 30, w, h, 26); c.set_source_rgba(*cor('#0f6b3c')); c.fill(); redondo(c, 52, 42, w - 24, h - 24, 18); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(5); c.stroke(); [texto(c, l, 40 + w / 2, 30 + 35 + tam * (.70 + 1.4 * i), G._cabe(c, l, tam, w - 90), '#ffffff') for i, l in enumerate(linhas)]; return sombra2(_img(s), dy=12, s=14, f=.45)
def recorta(arq, saida, rect, it=6, lado=1100, claro=None):
    """tira o fundo de uma foto (uma vez so) e guarda com transparencia"""
    if os.path.exists(saida): return saida
    im = cv2.imread(acha_midia(arq)); k = lado / max(im.shape[:2]); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); h, w = im.shape[:2]; m_ = np.zeros((h, w), np.uint8); a, b = np.zeros((1, 65)), np.zeros((1, 65)); r = tuple(int(v * s_) for v, s_ in zip(rect, (w, h, w, h))); cv2.grabCut(im, m_, (r[0], r[1], r[2] - r[0], r[3] - r[1]), a, b, it, cv2.GC_INIT_WITH_RECT); q = np.where((m_ == 1) | (m_ == 3), 255, 0).astype(np.uint8); n_, lb, st, _ = cv2.connectedComponentsWithStats(q); q = np.where(lb == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8); q = cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); q = cv2.GaussianBlur(cv2.erode(q, np.ones((3, 3), np.uint8)), (0, 0), 1.2); ys, xs = np.where(q > 20); cv2.imwrite(saida, np.dstack([im, q])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]); return saida
@functools.lru_cache(None)
def sprite(arq, h, sombra_=True): q = cv2.imread(arq, cv2.IMREAD_UNCHANGED); k = h / q.shape[0]; q = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); a = q[..., 3:].astype(np.float32) / 255; q = np.dstack([(q[..., :3][..., ::-1] * a).astype(np.uint8), q[..., 3]]); q = cv2.copyMakeBorder(q, 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); return sombra2(q, dy=10, s=14, f=.4) if sombra_ else q
class Boneca:
    """recorte que se mexe: f(t) -> (x, y, escala, angulo, alfa)"""
    def __init__(s, sp, f, t0=0., t1=99.): s.sp, s.f, s.t = sp, f, (t0, t1)
    def __call__(s, im, t):
        if not s.t[0] <= t <= s.t[1]: return im
        x, y, e, a, al = s.f(t); return cola(np.ascontiguousarray(im), s.sp, x, y, e, a, al) if al > .01 and e > .01 else im
class Clarao:
    def __init__(s, t0, d=.35, f=.85): s.p = (t0, d, f)
    def __call__(s, im, t):
        t0, d, f = s.p; u = (t - t0) / d
        return im if not 0 <= u < 1 else cv2.addWeighted(im, 1 - f * (1 - u) ** 2, np.full_like(im, 255), f * (1 - u) ** 2, 0)
class Fim:
    """tela final: logo, inscreva-se e lugar para o proximo video"""
    def __init__(s, f): import abertura_infinito as AB; im, m_ = AB._logo_rgba(); k = 400 / im.shape[0]; im, m_ = [cv2.resize(x, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) for x in (im, m_)]; a = m_.astype(np.float32) / 255; s.lg = np.dstack([(im[..., ::-1] * a[..., None]).astype(np.uint8), m_]); s.f = f
    def __call__(s, t): return cola(np.ascontiguousarray(s.f(t)), s.lg, 560, 380 + 5 * math.sin(t * 1.8), pop(t, .05, 99, .4))
from fb import _cobre
