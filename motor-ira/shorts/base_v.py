"""Base dos Shorts do El Nino (a mesma dos Shorts da Itaipu): tela em pe (1080x1920), legenda grande na area livre, tempos da fala e gravacao. Tela limpa: sem selo nem credito."""
import os, sys, json, math, time, functools, re, difflib, subprocess
import numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/..', AQ + '/../../m3d', AQ + '/../..', AQ + '/../../espaco']
import fb as B
B.W, B.H = 1080, 1920; B.RES[:] = [1080, 1920]      # tudo que vem depois ja nasce em pe
from gn import *
import gn as _GN
from fg import _esq, _dir, _larg, _tela, _img, _sobre
from camadas import pop
from fb import _norm
import globo as Gl
from globo import Globo
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
B._cobre = lambda im, w=1080, h=1920: max(w / im.shape[1], h / im.shape[0])
SH = SD + '/shorts'; CX, YL = 520, 1335               # centro da legenda: longe dos botoes da direita e do rodape
YT = 400                                              # altura dos titulos
# ---------------------------------------------------------------- tempos
class Linha:
    def __init__(s, nome): d = json.load(open(f'{SH}/{nome}/linha.json')); s.nome, s.dur, s.bl = nome, int(round(d['dur'] * FPS)) / FPS, d['blocos']
    def p(s, k, palavra, n=1, fim=False):
        al = _norm(palavra); q = 0
        for w, a, z in s.bl[k]['palavras']:
            if (_norm(w) == al) if len(al) <= 2 else _norm(w).startswith(al):
                q += 1
                if q == n: return z if fim else a
        raise KeyError((k, palavra, n, [w for w, *_ in s.bl[k]['palavras']]))
    def t0(s, k): return s.bl[k]['palavras'][0][1]
    def _som(s):
        if not hasattr(s, '_e'):
            import soundfile as sf
            x, sr = sf.read(f'{SH}/{s.nome}/voz.wav', dtype='float32'); h = sr // 200; k = len(x) // h; s._e = 20 * np.log10(np.sqrt((x[:k * h].reshape(k, h) ** 2).mean(1)) + 1e-9); s._h = h / sr; s._lim = float(np.percentile(s._e, 95)) - 34
        return s._e
    def corte(s, t, antes=.14):
        """hora de cortar para a palavra que comeca em t: `antes` segundos antes dela, mas nunca em cima do resto da fala anterior.
        O fim da fala anterior e medido no som (voz.wav), nao na tabela de palavras, que as vezes estica ou encolhe a ultima palavra"""
        e = s._som(); i = min(len(e) - 1, int(t / s._h)); j = i
        while j > 0 and e[j] >= s._lim and (i - j) * s._h < .08: j -= 1          # t caiu ja dentro do som: recua ate o silencio
        k = j
        while k > 0 and e[k] < s._lim and (j - k) * s._h < .9: k -= 1            # k = ultimo pedaco com som antes do silencio
        fim, ini = (k + 1) * s._h, (j + 1) * s._h
        return t - .03 if ini - fim < .03 else max(t - antes, min(fim + .03, (fim + ini) / 2))
    def t1(s, k): return s.bl[k]['palavras'][-1][2]
class QS(Q):
    """plano do Short; t(k, palavra) = hora dentro do plano"""
    def __init__(s, L, a, z): s.L, s.a, s.z, s.dur = L, a, z, z - a
    def t(s, k, w, n=1, fim=False): return s.L.p(k, w, n, fim) - s.a
    def filme(s, k):
        """o mesmo pedaco na hora do filme grande (para a boca dos personagens)"""
        b = s.L.bl[k]; d = b['filme'] - b['t0']; return Q(s.a + d, s.z + d)
# ---------------------------------------------------------------- legenda
F_LEG = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
@functools.lru_cache(None)
def fonte(tam, peso=800): f = ImageFont.truetype(F_LEG, tam); f.set_variation_by_axes([peso]); return f
LIGA = set('a o as os um uma de do da dos das e em no na nos nas ao pelo pela por pra pro para com sem que se nem mais so seu sua era ele ela quando esse essa cada mas'.split())
def _pedacos(T, maxi=27, maxp=6):
    n = len(T); best = [0.] + [1e9] * n; ant = [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(max(0, j - maxp), j):
            L_ = len(' '.join(T[i:j]))
            if L_ > maxi and j - i > 1: continue
            c = 5. + ((L_ - 18) / 8.) ** 2; c += 9. if j - i == 1 and L_ < 9 and i > 0 and not re.search(r'[.,!?;:…]["”]?$', T[i - 1]) else 0; f = T[j - 1]; c += 9. * sum(bool(re.search(r'[.!?…]["”]?$', T[k])) for k in range(i, j - 1)) + 3. * sum(bool(re.search(r'[,;:]$', T[k])) for k in range(i, j - 1))
            if j < n:
                c += -4. if re.search(r'[.!?…]["”]?$', f) else -3. if re.search(r'[,;:]$', f) else 2.
                if _norm(f) in LIGA: c += 7.
                if _norm(f) == 'el': c += 60.                    # El Nino nunca se separa
                if re.match(r'^[0-9]', f) and re.match(r'^[a-z]', T[j]): c += 6.
            if best[i] + c < best[j]: best[j] = best[i] + c; ant[j] = i
    o = []; j = n
    while j: o.append((ant[j], j)); j = ant[j]
    return o[::-1]
def _casa(fala, pal):
    """palavras escritas (com numero em algarismo) x palavras faladas -> [(palavra escrita, ini, fim)]"""
    D_ = [w for w in fala.split()]; sp, mp = [], []
    for i, w in enumerate(D_):
        for q in re.split(r"[\-'’]+", w):
            if _norm(q): sp.append(_norm(q)); mp.append(i)
    fs = [_norm(w) for w, *_ in pal]; t = [None] * len(D_); e = [None] * len(D_)
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, sp, fs, autojunk=False).get_opcodes():
        n = a1 - a0
        for k in range(n):
            if op == 'equal': q0 = q1 = b0 + k
            elif b1 > b0: q0 = b0 + (b1 - b0) * k // n; q1 = max(q0, b0 + (b1 - b0) * (k + 1) // n - 1)
            else: continue
            i = mp[a0 + k]; t[i] = pal[q0][1] if t[i] is None else min(t[i], pal[q0][1]); e[i] = pal[q1][2] if e[i] is None else max(e[i], pal[q1][2])
    o = []
    for i, w in enumerate(D_):
        if not _norm(w) and o: o[-1][0] += ' ' + w; continue
        a = t[i] if t[i] is not None else (o[-1][2] if o else pal[0][1]); o.append([w, a, e[i] if e[i] is not None else a + .1])
    return o
class Legenda:
    def __init__(s, L, y=YL, tam=74, larg=850):
        s.y, s.tam, s.larg = y, tam, larg; s.it = []
        for b in L.bl:
            W_ = _casa(b['fala'], b['palavras'])
            for i, j in _pedacos([w[0] for w in W_]): q = W_[i:j]; s.it.append([q[0][1] - .06, q[-1][2] + .30, tuple(w[0] for w in q), [w[1] for w in q], id(b)])
        for a, b in zip(s.it, s.it[1:]): a[1] = b[0] - (.001 if a[4] == b[4] else .065) if b[0] - a[1] < .22 else a[1]      # de uma fala para outra, some junto com o corte
        s.fora = []          # intervalos em que a legenda some (quando o texto ja esta grande na tela)
    def parte(s, L, k, palavra, n=1, antes=.02):
        """a legenda quebra antes desta palavra do bloco k, e o pedaco novo so acende junto com a voz: a tela nao conta a virada antes da fala"""
        b = id(L.bl[k]); al = _norm(palavra); q = 0
        for i, it in enumerate(s.it):
            if it[4] != b: continue
            for j, w in enumerate(it[2]):
                if (_norm(w) == al) if len(al) <= 2 else _norm(w).startswith(al):
                    q += 1
                    if q < n: continue
                    t = it[3][j] - antes
                    if j == 0:
                        it[0] = t
                        if i and (s.it[i - 1][1] > t - .001 or s.it[i - 1][4] == b and t - s.it[i - 1][1] < .15): s.it[i - 1][1] = t - .001      # sem buraco nem sobra entre os dois pedacos
                    else: s.it.insert(i + 1, [t, it[1], it[2][j:], it[3][j:], b]); it[1] = t - .001; it[2] = it[2][:j]; it[3] = it[3][:j]
                    return
        raise KeyError((k, palavra, n))
    @functools.lru_cache(600)
    def _sp(s, ws, at):
        f = fonte(s.tam); es = f.getlength(' ') * .92; lw = [f.getlength(w) for w in ws]; n = len(ws); cor_ = range(1, n); best = (sum(lw) + es * (n - 1), None)
        if best[0] > s.larg: best = min(((max(sum(lw[:k]) + es * (k - 1), sum(lw[k:]) + es * (n - k - 1)) - (60 if re.search(r'[.,!?;:…]$', ws[k - 1]) else 0), k) for k in cor_), default=best)
        li = [range(n)] if best[1] is None else [range(best[1]), range(best[1], n)]; lg = [sum(lw[i] for i in l) + es * (len(l) - 1) for l in li]; k_ = min(1., s.larg / max(lg)); lh = int(s.tam * 1.20); bw, bh = int(max(lg)) + 90, lh * len(li) + 80; im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); so = Image.new('L', (bw, bh), 0); d, ds = ImageDraw.Draw(im), ImageDraw.Draw(so)
        for m_, l in enumerate(li):
            x = bw / 2 - lg[m_] / 2; y = 40 + lh * m_ + lh / 2
            for i in l: ds.text((x, y + 7), ws[i], font=f, fill=255, anchor='lm', stroke_width=11, stroke_fill=255); x += lw[i] + es
        for m_, l in enumerate(li):
            x = bw / 2 - lg[m_] / 2; y = 40 + lh * m_ + lh / 2
            for i in l: d.text((x, y), ws[i], font=f, fill=(20, 16, 44, 255), anchor='lm', stroke_width=10, stroke_fill=(20, 16, 44, 255)); x += lw[i] + es
            x = bw / 2 - lg[m_] / 2
            for i in l: d.text((x, y), ws[i], font=f, fill=(255, 214, 46, 255) if i == at else (255, 255, 255, 255), anchor='lm'); x += lw[i] + es
        a = np.array(im).astype(np.float32); sh = cv2.GaussianBlur(np.array(so).astype(np.float32), (0, 0), 7) * .45; al = a[..., 3:4] / 255; a[..., :3] *= al; k = 1 - al; a[..., 3:4] += sh[..., None] * k; a = np.clip(a, 0, 255).astype(np.uint8)
        if k_ < 1: a = cv2.resize(a, None, fx=k_, fy=k_, interpolation=cv2.INTER_AREA)
        return a
    def __call__(s, im, t):
        for a, z, ws, ts, _b in s.it:
            if a <= t < z:
                if any(f0 <= t < f1 for f0, f1 in s.fora): return im
                at = max([i for i, x in enumerate(ts) if t >= x - .03] or [0]); u = min(1., (t - a) / .11); e = .84 + .16 * (1 - (1 - u) ** 3); return cola(np.ascontiguousarray(im), s._sp(ws, at), CX, s.y, e, 0, min(1., .35 + u))
        return im
# ---------------------------------------------------------------- textos
def T_(t, t0, t1=99., tam=130, y=YT, co='#ffd02e', x=540, giro=0.): return grande(t, x, y, t0, t1, tam, co, giro=giro)
def EV_(t, t0, t1=99., y=YT, tam=62, co=AM, letra='#1b2350', borda='#1b2350', giro=-1.5, x=540): return ET(t, x, y, t0, t1, co, letra, tam, borda, giro)
class Pancada:
    """tranco curto da tela (zoom e tremor) na hora de uma batida"""
    def __init__(s, *ts, f=1.): s.ts, s.f = ts, f
    def __call__(s, im, t):
        for a in s.ts:
            d = t - a
            if 0 <= d < .42: k = math.exp(-d * 9) * s.f; z = 1 + .055 * k; dx, dy = 13 * k * math.sin(d * 78), 17 * k * math.cos(d * 66); return cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z) + dx], [0, z, H / 2 * (1 - z) + dy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return im
class Vert:
    """escurece um pouco o alto e o pe da tela, para o texto ler bem"""
    def __init__(s, topo=.34, pe=.30): y = np.arange(H) / H; k = 1 - topo * np.clip((.24 - y) / .24, 0, 1) ** 1.2 - pe * np.clip((y - .60) / .30, 0, 1) ** 1.3; s.k = np.repeat((k * 255).astype(np.uint8)[:, None, None], 3, 2); s.k = np.broadcast_to(s.k, (H, W, 3)).copy()
    def __call__(s, im, t): return cv2.multiply(im, s.k, scale=1 / 255.)
# ---------------------------------------------------------------- planos e gravacao
class Short:
    def __init__(s, nome): s.L = Linha(nome); s.nome = nome; s.pl = []; s.leg = Legenda(s.L)
    def plano(s, a, z, fps=60):
        def d(f): s.pl.append((f.__name__, qd(a) / FPS, qd(z) / FPS, f, fps)); return f
        return d
    def confere(s):
        s.pl.sort(key=lambda x: x[1])
        for it in s.leg.it:                                   # a linha que ja foi dita nao passa para o plano seguinte
            for n_, a_, z_, *_r in s.pl:
                if it[3][-1] + .05 < z_ < it[1]: it[1] = z_; break
        assert s.pl[0][1] == 0 and abs(s.pl[-1][2] - s.L.dur) < .02, (s.pl[0][1], s.pl[-1][2], s.L.dur)
        for a, b in zip(s.pl, s.pl[1:]): assert abs(a[2] - b[1]) < .5 / FPS, (a[0], a[2], b[0], b[1])
    def _pal(s, it): return [q for b in s.L.bl if id(b) == it[4] for q in b['palavras'] if it[0] - .01 <= q[1] <= it[1]]
    def monta(s, i): n, a, z, f, fps = s.pl[i]; q = QS(s.L, a, z); r = f(q); return (*(r if isinstance(r, tuple) else (r, None)), q)
    def quadro(s, src, ov, a, t, leg=True): im = src(t); im = ov(im, t) if ov else im; return s.leg(im, a + t) if leg else im
    def folha(s, nomes, saida, n=4, w=270, leg=True):
        B.RES[:] = [540, 960]; o = []; nomes = nomes or [x[0] for x in s.pl]
        for x in nomes:
            i = [k for k, q in enumerate(s.pl) if q[0] == x][0]; tt = time.time(); src, ov, q = s.monta(i); fs = []
            for t in np.linspace(.05, q.dur - .05, n): im = cv2.resize(s.quadro(src, ov, q.a, float(t), leg), (w, w * 16 // 9), interpolation=cv2.INTER_AREA); k = f'{x} {q.a + t:.1f}'; cv2.putText(im, k, (5, 13), 0, .40, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(im, k, (5, 13), 0, .40, (255, 255, 0), 1, cv2.LINE_AA); fs.append(im)
            o.append(np.hstack(fs)); print(x, round(time.time() - tt, 1), 's', flush=True)
        col = max(1, len(o) // 3 if len(o) > 5 else 1); lin = [np.hstack(o[k:k + col] + [np.zeros_like(o[0])] * (col - len(o[k:k + col]))) for k in range(0, len(o), col)]; cv2.imwrite(saida, np.vstack(lin)[..., ::-1], [1, 88])
    def foto(s, nome, ts, pasta):
        i = [k for k, q in enumerate(s.pl) if q[0] == nome][0]; src, ov, q = s.monta(i)
        for t in ts: cv2.imwrite(f'{pasta}/{s.nome}_{nome}_{t}.jpg', s.quadro(src, ov, q.a, float(t))[..., ::-1], [1, 93])
    def filma(s, i, crf=17):
        n, a, z, f, fps = s.pl[i]; d = f'{SH}/{s.nome}/planos'; os.makedirs(d, exist_ok=True); arq = f'{d}/{i:02d}_{n}.mp4'; tmp = arq.replace('.mp4', '.tmp.mp4'); src, ov, q = s.monta(i); N = qd(z) - qd(a)
        for x in e3(src): x.fps = fps
        p_ = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-g', '120', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', tmp], stdin=subprocess.PIPE); t0_ = time.time()
        for k in range(N): p_.stdin.write(np.ascontiguousarray(s.quadro(src, ov, a, k / FPS)).tobytes())
        p_.stdin.close(); assert p_.wait() == 0; os.replace(tmp, arq); print(f'{s.nome}/{n}: {N} quadros, {(time.time() - t0_) / max(N, 1):.3f} s/quadro, {time.strftime("%H:%M:%S")}', flush=True)
    def render(s, nomes=None):
        s.confere()
        for i, x in enumerate(s.pl):
            arq = f'{SH}/{s.nome}/planos/{i:02d}_{x[0]}.mp4'; tr = arq.replace('.mp4', '.fazendo')
            if nomes and x[0] not in nomes or (not nomes and os.path.exists(arq)): continue
            os.makedirs(os.path.dirname(arq), exist_ok=True)
            try: f_ = os.open(tr, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(f_, str(os.getpid()).encode()); os.close(f_)
            except FileExistsError:
                dono = open(tr).read().strip()
                if not dono.isdigit() or os.path.exists(f'/proc/{dono}') and dono != str(os.getpid()): continue
                open(tr, 'w').write(str(os.getpid()))
            s.filma(i); os.path.exists(tr) and os.remove(tr)
            if int(open('/proc/self/statm').read().split()[1]) * 4096 / 1e6 > 1700 and not nomes: os.execv(sys.executable, [sys.executable] + sys.argv)
MODS = ('base_v', 'fb', 'fg', 'gr', 'gj', 'gk', 'gn', '__main__')
def e3(s, v=None):
    v = v if v is not None else []
    if isinstance(s, E3): v.append(s)
    elif hasattr(s, '__dict__') and type(s).__module__ in MODS:
        for x in vars(s).values():
            if isinstance(x, E3) or type(x).__module__ in MODS and hasattr(x, '__dict__'): e3(x, v)
            elif isinstance(x, (list, tuple)): [e3(y, v) for w in x for y in (w if isinstance(w, (list, tuple)) else (w,)) if isinstance(y, E3) or type(y).__module__ in MODS and hasattr(y, '__dict__')]
    return v
def toonV(nome, ini=0.): return Video(f'{SH}/toon/{nome}.mp4', ini, 9., larg=1080)
class FotoF:
    """foto antiga ou pequena na tela em pe: a faixa do meio mostra a foto nitida e o resto e ela mesma borrada, sem emenda. de/para = (cx, cy, zoom)"""
    def __init__(s, arq, dur, de=(.5, .5, 1.), para=(.5, .5, 1.12), y0=330, y1=1560, pena=150, brilho=1., fundo=.62):
        im = cv2.imread(arq); assert im is not None, arq; s.a, s.b, s.dur, s.y0, s.y1 = de, para, dur, y0, y1; hb = y1 - y0; k = max(W / im.shape[1], hb / im.shape[0]); f = min(1., k * max(de[2], para[2]) * 1.3); im = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA) if f < 1 else im; s.im = cv2.convertScaleAbs(im, alpha=brilho)[..., ::-1].copy(); s.k = max(W / s.im.shape[1], hb / s.im.shape[0]); y = np.arange(H); m_ = np.clip((y - y0) / pena, 0, 1) * np.clip((y1 - y) / pena, 0, 1); m_ = m_ * m_ * (3 - 2 * m_); s.m = np.repeat(np.repeat((m_ * 255).astype(np.uint8)[:, None, None], W, 1), 3, 2); s.i = 255 - s.m; s.f = fundo
    def __call__(s, t):
        u = min(1., max(0., t / s.dur)); u = u * u * (3 - 2 * u) * .5 + u * .5; cx, cy, z = [a + (b - a) * u for a, b in zip(s.a, s.b)]; k = s.k * z; h, w = s.im.shape[:2]; hb = s.y1 - s.y0; cx = min(max(cx, W / 2 / k / w), 1 - W / 2 / k / w); cy = min(max(cy, hb / 2 / k / h), 1 - hb / 2 / k / h); yc = (s.y0 + s.y1) / 2
        M_ = np.float32([[k, 0, W / 2 - cx * w * k], [0, k, yc - cy * h * k]]); o = cv2.warpAffine(s.im, M_, (W, H), flags=cv2.INTER_CUBIC if k > 1.2 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); b = cv2.resize(cv2.GaussianBlur(cv2.resize(o, (135, 240), interpolation=cv2.INTER_AREA), (0, 0), 7), (W, H), interpolation=cv2.INTER_LINEAR); b = cv2.convertScaleAbs(b, alpha=s.f); return cv2.add(cv2.multiply(o, s.m, scale=1 / 255.), cv2.multiply(b, s.i, scale=1 / 255.))
def roda(S):
    q = sys.argv[1]
    if q == 'tempos': S.confere(); [print(f'{a:6.2f} {z:6.2f} {z - a:5.2f} {n}') for n, a, z, *_ in S.pl]
    if q == 'folha': S.confere(); S.folha(sys.argv[3].split(',') if len(sys.argv) > 3 else None, sys.argv[2], int(sys.argv[4]) if len(sys.argv) > 4 else 3)
    if q == 'foto': S.confere(); S.foto(sys.argv[2], [float(x) for x in sys.argv[3].split(',')], sys.argv[4])
    if q == 'render': S.render(sys.argv[2].split(',') if len(sys.argv) > 2 else None)
