"""Graficos do video EUA x Cuba (dezembro de 2026): o dossie em cima da mesa.
Tudo aqui e desenho nosso: a mesa de madeira, as fichas, as citacoes com o nome de quem disse, a gaveta de cheques,
o telefone de ouro, a balanca que nao pende, o calendario de 2026, a ilha que apaga, o placar e a mesa de sinuca."""
import gk as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})
import json as _js
# ---------------------------------------------------------------- cores e letras da casa neste video
PAP, TIN, AMB, VRM = '#f1e7d0', '#1d1a16', '#f2b233', '#c4342b'
EUA, CUB, CIN = '#4a7fd4', '#22a08c', '#8d8778'      # azul = lado de Washington; verde-azulado = lado de Havana; cinza = imprensa e terceiros
FT, FC, FM, FV = 'Anton', 'Bitter', 'Courier 10 Pitch', 'IM FELL English'   # titulo, ficha, maquina de escrever, papel antigo
N_, B_ = C.FONT_WEIGHT_NORMAL, C.FONT_WEIGHT_BOLD
def _f(c, fam, tam, peso=B_, it=False): c.select_font_face(fam, C.FONT_SLANT_ITALIC if it else C.FONT_SLANT_NORMAL, peso); c.set_font_size(tam)
def larg(t, tam, fam=FT, peso=B_):
    s, c = _tela(8, 8); _f(c, fam, tam, peso); return c.text_extents(t)[4]
def tx(c, t, x, y, tam, co, fam=FT, peso=B_, ali=0, contorno=None, w=0, it=False, a=1.):
    """texto com a linha de base das maiusculas centrada em y. ali: -1 esquerda, 0 centro, 1 direita"""
    _f(c, fam, tam, peso, it); xb, yb, tw, th, xa, _ = c.text_extents(t); hh = c.text_extents('H')[3]; x0 = x - (0 if ali < 0 else xa / 2 if ali == 0 else xa); c.move_to(x0, y + hh / 2); c.text_path(t)
    if contorno: c.set_source_rgba(*cor(contorno, a)); c.set_line_width(w); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*cor(co, a)); c.fill(); return xa
def cabe(t, tam, larg_max, fam=FT, peso=B_): w = larg(t, tam, fam, peso); return tam if w <= larg_max else tam * larg_max / w
def quebra_txt(t, tam, larg_max, fam=FC, peso=B_):
    """parte o texto em linhas que cabem na largura"""
    o, l = [], ''
    for w in t.split():
        if l and larg(l + ' ' + w, tam, fam, peso) > larg_max: o.append(l); l = w
        else: l = (l + ' ' + w).strip()
    return o + [l] if l else o
def som(sp, dy=10, s=13, f=.45): return sombra2(sp, dy=dy, s=s, f=f)
# ---------------------------------------------------------------- a mesa (fundo padrao do video)
@functools.lru_cache(6)
def mesa_im(tom='nogueira', luz=(.34, .30), forca=1.):
    """tampo de madeira escura visto de cima, com a luz de um abajur. Desenho nosso (ruido esticado), nao e foto"""
    r = np.random.default_rng(11); base = dict(nogueira=((30, 21, 15), (74, 50, 33)), noite=((10, 13, 20), (30, 38, 54)), feltro=((12, 30, 26), (30, 66, 56)), cinza=((20, 20, 22), (58, 56, 54)))[tom]
    g = np.zeros((H, W), np.float32)
    for (ky, kx, a) in ((270, 6, 1.), (540, 24, .7), (1080, 96, .5), (60, 2, .35)):
        n = r.normal(0, 1, (max(2, H // (1080 // ky) if ky <= 1080 else ky), kx)).astype(np.float32) if False else r.normal(0, 1, (ky, kx)).astype(np.float32); g += a * cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
    g = cv2.GaussianBlur(g, (0, 0), 1.2); g = (g - g.min()) / (g.max() - g.min())
    if tom in ('feltro', 'noite', 'cinza'): g = cv2.GaussianBlur(r.normal(.5, .18, (H, W)).astype(np.float32), (0, 0), 1.1) * .6 + .2
    a, b = np.array(base[0], np.float32), np.array(base[1], np.float32); im = a + (b - a) * g[..., None]
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((x - luz[0] * W) / W, (y - luz[1] * H) / H * 1.25); v = np.clip(1.28 - 1.05 * d ** 1.15, .34, 1.3) * forca
    im = im * v[..., None] + np.array([26, 17, 6], np.float32) * np.clip(1 - d * 1.9, 0, 1)[..., None] ** 2 * (tom == 'nogueira')
    return np.clip(im + r.normal(0, 1.6, (H, W, 1)), 0, 255).astype(np.uint8)
class Mesa:
    def __init__(s, tom='nogueira', luz=(.34, .30), forca=1.): s.im = mesa_im(tom, luz, forca)
    def __call__(s, t): return s.im.copy()
class Papel:
    """folha de papel antigo cobrindo a tela (para os anos de 1898 a 1903)"""
    def __init__(s, sem=1, cor_=(232, 216, 182)): s.im = pergaminho(sem, cor_)
    def __call__(s, t): return s.im.copy()
# ---------------------------------------------------------------- pecas de papel (sprites)
def _papel(c, x, y, w, h, r=10, co=PAP, borda='#b9ab8c', lb=2.):
    redondo(c, x, y, w, h, r); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgba(*cor(borda)); c.set_line_width(lb); c.stroke()
@functools.lru_cache(300)
def ficha(titulo, linhas=(), co=AMB, w=520, tam=70, tl=38, pauta=True, num=None, letra=TIN):
    """ficha de arquivo: faixa colorida com o titulo e linhas de texto embaixo"""
    hl = int(tl * 1.36); ht = int(tam * 1.42); h = ht + (len(linhas) * hl + 34 if linhas else 0) + 10; m = 44; s, c = _tela(w + 2 * m, h + 2 * m); _papel(c, m, m, w, h, 9)
    c.save(); redondo(c, m, m, w, h, 9); c.clip(); c.rectangle(m, m, w, ht); c.set_source_rgba(*cor(co)); c.fill()
    if pauta and linhas:
        c.set_source_rgba(*cor('#c9bb9a', .7)); c.set_line_width(1.6)
        for i in range(len(linhas) + 1): yy = m + ht + 22 + i * hl + hl * .46; c.move_to(m + 18, yy); c.line_to(m + w - 18, yy)
        c.stroke()
    c.restore(); x0 = m + w / 2
    if num is not None: c.arc(m + 46, m + ht / 2, ht * .34, 0, TAU); c.set_source_rgba(*cor(TIN)); c.fill(); tx(c, str(num), m + 46, m + ht / 2, ht * .44, co); x0 = m + 46 + (w - 46) / 2 + 8
    tx(c, titulo, x0, m + ht / 2 + 1, cabe(titulo, tam, w - (120 if num is not None else 44)), letra)
    for i, l in enumerate(linhas): tx(c, l, m + w / 2, m + ht + 22 + i * hl + hl * .0 + tl * .52, cabe(l, tl, w - 44, FC), TIN, FC)
    return som(_img(s))
@functools.lru_cache(200)
def _claro(co, k=.45):
    """cor da linha de baixo do letreiro: a do lado, clareada, para ler no celular"""
    r, g, b = (int(co[i:i + 2], 16) for i in (1, 3, 5)); return '#%02x%02x%02x' % tuple(int(v + (255 - v) * k) for v in (r, g, b))
def letreiro(t, sub='', tam=64, co=AMB, claro=False, ts=.52, wmax=1700):
    """nome de gente, lugar ou data: tira escura (ou de papel) com um filete colorido. Sem logotipo de ninguem"""
    tam = cabe(t, tam, wmax); w = int(max(larg(t, tam), larg(sub, tam * ts, FC) if sub else 0)) + int(tam * 1.05) + 14; h = int(tam * (1.5 + (ts * 1.35 if sub else 0))); m = 36; s, c = _tela(w + 2 * m, h + 2 * m)
    redondo(c, m, m, w, h, 8); c.set_source_rgba(*cor(PAP if claro else '#0e0d0c', 1. if claro else .88)); c.fill(); c.rectangle(m, m, 12, h); c.set_source_rgba(*cor(co)); c.fill()
    tx(c, t, m + 12 + tam * .42, m + tam * .76, tam, TIN if claro else '#ffffff', ali=-1)
    if sub: tx(c, sub, m + 12 + tam * .44, m + tam * 1.5 + tam * ts * .42, tam * ts, '#5b5446' if claro else _claro(co), FC, ali=-1)
    return som(_img(s), 8, 10, .42)
@functools.lru_cache(120)
def cita_sp(linhas, quem, quando='', co=CIN, w=1180, tam=58, aspas=True):
    """citacao em cartao de papel, com o nome de quem disse e a data embaixo"""
    # a data ao lado do nome so se couber com letra legivel (38); senao desce para uma linha so dela (exame de 01/01/2027: atribuicao de 13 px nao se le no celular)
    xq = 128 if aspas else 60; tq = 38; lado = (not quando) or larg(quando, tq, FM) <= w - 48 - xq - larg(quem, cabe(quem, 44, w - 200)) - 36; desce = 0 if lado else 52
    hl = int(tam * 1.34); h = 62 + len(linhas) * hl + 118 + desce; m = 46; s, c = _tela(w + 2 * m, h + 2 * m); _papel(c, m, m, w, h, 12); c.rectangle(m, m + 18, 14, h - 36); c.set_source_rgba(*cor(co)); c.fill()
    if aspas: tx(c, '“', m + 74, m + 92, 190, co, FV, N_)
    for i, l in enumerate(linhas): tx(c, l, m + (128 if aspas else 60), m + 62 + i * hl + tam * .42, cabe(l, tam, w - (176 if aspas else 110), FC), TIN, FC, ali=-1)
    yb = m + h - 78 - desce; c.rectangle(m + (128 if aspas else 60), yb - 26, w - (176 if aspas else 110), 3); c.set_source_rgba(*cor('#b9ab8c')); c.fill()
    xa = tx(c, quem, m + (128 if aspas else 60), yb + 18, cabe(quem, 44, w - 200), TIN, ali=-1)
    if quando and lado: tx(c, quando, m + w - 48, yb + 18, tq, '#6a6252', FM, ali=1)
    elif quando: tx(c, quando, m + xq, yb + 18 + 54, cabe(quando, tq, w - xq - 60, FM), '#6a6252', FM, ali=-1)
    return som(_img(s), 12, 16, .5)
@functools.lru_cache(200)
def selo_tinta(t, tam=96, co=VRM, sub=''):
    """carimbo de tinta: moldura dupla, letra condensada e falhas de tinta"""
    w = int(max(larg(t, tam), larg(sub, tam * .42, FM) if sub else 0) + tam * .9); h = int(tam * (1.46 + (.55 if sub else 0))); m = 30; s, c = _tela(w + 2 * m, h + 2 * m)
    redondo(c, m, m, w, h, 14); c.set_source_rgba(*cor(PAP, .93)); c.fill(); redondo(c, m + 6, m + 6, w - 12, h - 12, 10); c.set_source_rgba(*cor(co)); c.set_line_width(tam * .075); c.stroke(); redondo(c, m + 6 + tam * .13, m + 6 + tam * .13, w - 12 - tam * .26, h - 12 - tam * .26, 6); c.set_line_width(tam * .025); c.stroke()
    tx(c, t, m + w / 2, m + tam * .74, tam, co)
    if sub: tx(c, sub, m + w / 2, m + tam * 1.5, tam * .42, co, FM)
    im = _img(s).astype(np.float32); r = np.random.default_rng(len(t) + int(tam)); n = cv2.resize(r.uniform(0, 1, (h // 5 + 8, w // 5 + 8)).astype(np.float32), (w + 2 * m, h + 2 * m), interpolation=cv2.INTER_CUBIC); falha = np.clip((n - .87) / .07, 0, 1)[..., None]
    tinta = (np.abs(im[..., :3] - np.array(cor(PAP)[:3], np.float32) * 255 * im[..., 3:4] / 255 * .93 / .93).sum(-1, keepdims=True) > 60).astype(np.float32)
    pap = np.array(cor(PAP)[:3], np.float32) * 255 * (im[..., 3:4] / 255); im[..., :3] = im[..., :3] * (1 - falha * tinta * .6) + pap * falha * tinta * .6
    return som(np.clip(im, 0, 255).astype(np.uint8), 7, 8, .34)
@functools.lru_cache(400)
def tit(t, tam=150, co='#ffffff', borda='#0e0d0c', fam=FT, w=None):
    """texto grande solto, com contorno escuro"""
    w = w or tam * .12; L_ = t.split('\n'); lw = int(max(larg(x, tam, fam) for x in L_) + w * 2 + 70); lh = int(tam * 1.16 * len(L_) + w * 2 + 56); s, c = _tela(lw, lh)
    for i, x in enumerate(L_): tx(c, x, lw / 2, lh / 2 + (i - (len(L_) - 1) / 2) * tam * 1.14, tam, co, fam, contorno=borda, w=w * 2)
    return som(_img(s), 8, 8, .38)
# ---------------------------------------------------------------- como as pecas entram
class Pousa:
    """papel que pousa na mesa: vem de (dx, dy), gira um tico e assenta; fica ate t1. vivo = balanco bem pequeno"""
    def __init__(s, sp, x, y, t0, t1=99., giro=0., de=(0, -70), esc=1., d=.34, vivo=1.2): s.p = (sp, x, y, t0, t1, giro, de, esc, d, vivo)
    def __call__(s, im, t):
        sp, x, y, t0, t1, gi, de, esc, d, vivo = s.p
        if not t0 <= t <= t1: return im
        u = min(1., (t - t0) / d); e = 1 - (1 - u) ** 3; sai = min(1., (t1 - t) / .18); k = math.sin((t - t0) * 1.3 + x * .01)
        return cola(np.ascontiguousarray(im), sp, x + de[0] * (1 - e), y + de[1] * (1 - e) + vivo * k, esc * (1.06 - .06 * e), gi + (1 - e) * (4 if gi >= 0 else -4) + .12 * vivo * k, min(1., u * 3) * sai)
def FI(titulo, x, y, t0, linhas=(), co=AMB, t1=99., giro=0., w=520, tam=70, tl=38, de=(0, -70), num=None, esc=1., letra=TIN): return Pousa(ficha(titulo, tuple(linhas), co, w, tam, tl, True, num, letra), x, y, t0, t1, giro, de, esc)
def LT(t, x, y, t0, t1=99., sub='', tam=64, co=AMB, claro=False, de=(-60, 0), giro=0., ts=.52): return Pousa(letreiro(t, sub, tam, co, claro, ts), x, y, t0, t1, giro, de, 1., .28, .6)
def CT(texto, quem, x, y, t0, t1=99., quando='', co=CIN, w=1180, tam=58, giro=-.6, aspas=True, de=(0, 60)):
    L_ = tuple(texto.split('\n')) if '\n' in texto else tuple(quebra_txt(texto, tam, w - (176 if aspas else 110))); return Pousa(cita_sp(L_, quem, quando, co, w, tam, aspas), x, y, t0, t1, giro, de, 1., .4, .8)
class Bate:
    """carimbo: desce de grande para o tamanho e fica"""
    def __init__(s, sp, x, y, t0, t1=99., giro=-6.): s.p = (sp, x, y, t0, t1, giro)
    def __call__(s, im, t):
        sp, x, y, t0, t1, gi = s.p
        if not t0 <= t <= t1: return im
        u = min(1., (t - t0) / .16); e = 1.9 - .9 * (1 - (1 - u) ** 3); return cola(np.ascontiguousarray(im), sp, x, y, max(.02, e + .03 * math.exp(-(t - t0) * 9) * math.sin((t - t0) * 40)), gi, min(1., u * 2.5) * min(1., (t1 - t) / .15))
def CB(t, x, y, t0, tam=96, giro=-6., co=VRM, t1=99., sub=''): return Bate(selo_tinta(t, tam, co, sub), x, y, t0, t1, giro)
def TI(t, x, y, t0, tam=150, co='#ffffff', t1=99., giro=0., fam=FT): return Pop(tit(t, tam, co, '#0e0d0c', fam), x, y, t0, t1, giro, 1., 2.)
class Num:
    """numero que conta (letra condensada), com legenda embaixo. v(t) -> valor; fmt(valor) -> texto"""
    def __init__(s, v, x, y, t0, t1=99., tam=220, co=AMB, sub='', fmt=None, subtam=.24, subco='#ffffff'): s.v, s.p, s.co, s.sub, s.fmt, s.st, s.sc = v, (x, y, t0, t1, tam), co, sub, fmt or (lambda n: f'{int(round(n)):,}'.replace(',', '.')), subtam, subco
    def __call__(s, im, t):
        x, y, t0, t1, tam = s.p
        if not t0 <= t <= t1: return im
        im = np.ascontiguousarray(im); e = max(.02, pop(t, t0, t1, .16)); im = cola(im, tit(s.fmt(s.v(t)), tam, s.co), x, y, e)
        return cola(im, tit(s.sub, max(26, int(tam * s.st)), s.sc, '#0e0d0c', FC), x, y + tam * .78, e) if s.sub else im
ate = conta_ate
class Ano:
    """selo do ano no canto de cima, a esquerda: fica o trecho inteiro"""
    def __init__(s, ano, t0=.1, t1=99., x=150, y=96, sub=''): s.sp = _ano(str(ano), sub); s.p = (x, y, t0, t1)
    def __call__(s, im, t):
        x, y, t0, t1 = s.p
        if not t0 <= t <= t1: return im
        u = min(1., (t - t0) / .25); e = 1 - (1 - u) ** 3; return cola(np.ascontiguousarray(im), s.sp, x - 26 + s.sp.shape[1] / 2 - 60 * (1 - e), y, 1., 0, e * min(1., (t1 - t) / .2))
@functools.lru_cache(60)
def _ano(a, sub=''):
    tam = 86; w = int(larg(a, tam) + 64 + (larg(sub, 34, FC) + 30 if sub else 0)); h = 118; m = 30; s, c = _tela(w + 2 * m, h + 2 * m); redondo(c, m, m, w, h, 10); c.set_source_rgba(*cor('#0e0d0c', .9)); c.fill_preserve(); c.set_source_rgba(*cor(AMB)); c.set_line_width(4); c.stroke()
    xa = tx(c, a, m + 30, m + h / 2 + 2, tam, AMB, ali=-1)
    if sub: tx(c, sub, m + 30 + xa + 22, m + h / 2 + 2, 34, '#ffffff', FC, ali=-1)
    return som(_img(s), 7, 9, .4)
# ---------------------------------------------------------------- dois lados, lado a lado (a tela repete quem disse)
def dois_lados(esq, dir_, t0=0., y0=250, h=520, w=800, vao=60, titulo_esq='EUA DIZEM', titulo_dir='CUBA DIZ', tam=50, t1=99., cores=None):
    """dois quadros iguais, do mesmo tamanho: esq e dir_ = [(quando, 'linha'), ...]. O azul e Washington, o verde e Havana"""
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            for i, (tit_, co, ls) in enumerate(((titulo_esq, (cores or (EUA, CUB))[0], esq), (titulo_dir, (cores or (EUA, CUB))[1], dir_))):
                x = 960 - vao / 2 - w + i * (w + vao); _papel(c, x, y0, w, h, 12); c.save(); redondo(c, x, y0, w, h, 12); c.clip(); c.rectangle(x, y0, w, 104); c.set_source_rgba(*cor(co)); c.fill(); c.restore(); tx(c, tit_, x + w / 2, y0 + 54, cabe(tit_, 70, w - 60), '#ffffff')
                yy = y0 + 104 + 62
                for (ti, l) in ls:
                    a = sv(ti, ti + .25, t); gr = l.startswith('!'); l = l.lstrip('!'); tm = cabe(l, tam * (1.9 if gr else 1.), w - 70, FT if gr else FC)
                    if a > 0: tx(c, l, x + w / 2, yy + (tam * .45 if gr else 0) + (1 - a) * 14, tm, co if gr else TIN, FT if gr else FC, a=a)
                    yy += tam * (2.3 if gr else 1.42)
        _grupo(c, k, d, 30)
    return f
def _grupo(c, u, f, dy=40):
    c.save(); c.translate(0, (1 - u) * dy); c.push_group(); f(); c.pop_group_to_source(); c.paint_with_alpha(u); c.restore()
def seta(c, x0, y0, x1, y1, co, w=10, u=1., borda='#0e0d0c'):
    if u <= 0 or abs(x1 - x0) + abs(y1 - y0) < 4: return
    x1, y1 = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; a = math.atan2(y1 - y0, x1 - x0); r = w * 2.7; c.set_line_cap(C.LINE_CAP_ROUND)
    for co_, k in ((borda, w + 8), (co, w)): c.set_source_rgba(*cor(co_)); c.set_line_width(k); c.move_to(x0, y0); c.line_to(x1 - r * .5 * math.cos(a), y1 - r * .5 * math.sin(a)); c.stroke()
    c.move_to(x1, y1); c.line_to(x1 - r * math.cos(a - .5), y1 - r * math.sin(a - .5)); c.line_to(x1 - r * math.cos(a + .5), y1 - r * math.sin(a + .5)); c.close_path(); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgba(*cor(borda)); c.set_line_width(4); c.stroke()
# ---------------------------------------------------------------- a gaveta (vista de cima) e o que mora nela
MAD0, MAD1, MAD2, LAT = '#4a3120', '#7a5536', '#a67c52', '#c9a24a'
@functools.lru_cache(4)
def _gaveta_sp(w=1300, h=640):
    """caixa da gaveta aberta, vista de cima: laterais, fundo de madeira clara, frente grossa e puxador de latao"""
    m = 60; s, c = _tela(w + 2 * m, h + 2 * m + 50); redondo(c, m, m, w, h, 10); c.set_source_rgba(*cor(MAD0)); c.fill()
    g = C.LinearGradient(0, m, 0, m + h); g.add_color_stop_rgba(0, *cor('#8a6340')); g.add_color_stop_rgba(1, *cor(MAD2)); c.rectangle(m + 26, m + 22, w - 52, h - 22 - 84); c.set_source(g); c.fill()
    r = np.random.default_rng(5); c.set_line_width(1.4)
    for i in range(46): yy = m + 30 + r.uniform(0, h - 130); x0 = m + 30 + r.uniform(0, w - 400); c.set_source_rgba(*cor('#5d4028', r.uniform(.10, .26))); c.move_to(x0, yy); c.curve_to(x0 + 120, yy + r.uniform(-5, 5), x0 + 240, yy + r.uniform(-5, 5), x0 + r.uniform(260, 360), yy); c.stroke()
    g = C.LinearGradient(0, m + 22, 0, m + 70); g.add_color_stop_rgba(0, 0, 0, 0, .42); g.add_color_stop_rgba(1, 0, 0, 0, 0); c.rectangle(m + 26, m + 22, w - 52, 48); c.set_source(g); c.fill()   # sombra do fundo da mesa
    g = C.LinearGradient(0, m + h - 84, 0, m + h); g.add_color_stop_rgba(0, *cor('#6b482d')); g.add_color_stop_rgba(1, *cor('#3f2a1b')); redondo(c, m, m + h - 84, w, 84, 10); c.set_source(g); c.fill(); c.rectangle(m, m + h - 84, w, 5); c.set_source_rgba(*cor('#8f6844', .9)); c.fill()
    redondo(c, m + w / 2 - 110, m + h - 14, 220, 40, 20); g = C.LinearGradient(0, m + h - 14, 0, m + h + 26); g.add_color_stop_rgba(0, *cor('#f3d98a')); g.add_color_stop_rgba(1, *cor('#9a7424')); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*cor('#4a3508')); c.set_line_width(3); c.stroke()
    return som(_img(s), 16, 18, .55)
@functools.lru_cache(2)
def _tampo_sp(h=170):
    """beirada do tampo da mesa, por cima da gaveta"""
    im = mesa_im('nogueira', (.5, -.3), 1.25)[:h].copy(); sp = np.dstack([im, np.full((h, W), 255, np.uint8)]); o = np.zeros((h + 70, W, 4), np.uint8); o[:h] = sp; o[h - 6:h, :, :3] = (o[h - 6:h, :, :3] * .55).astype(np.uint8)
    for i in range(70): o[h + i, :, 3] = int(150 * (1 - i / 70) ** 2)
    return o
@functools.lru_cache(120)
def cheque(ano, w=430, h=196, carimbo='', valor='US$ 4.085', co_c=VRM, linha='ALUGUEL DA BASE DE GUANTÁNAMO', rodape='por ano'):
    """cheque desenhado por nos (em portugues, para ninguem tomar por documento de verdade)"""
    m = 26; s, c = _tela(w + 2 * m, h + 2 * m); _papel(c, m, m, w, h, 6, '#dcebdd', '#8fae98', 2.); c.save(); redondo(c, m, m, w, h, 6); c.clip(); c.set_source_rgba(*cor('#b9d4bf', .55)); c.set_line_width(1.2)
    for i in range(-h, w, 13): c.move_to(m + i, m + h); c.line_to(m + i + h, m)
    c.stroke(); c.rectangle(m, m, w, 44); c.set_source_rgba(*cor('#2f5d46')); c.fill(); c.restore()
    tx(c, 'CHEQUE', m + 16, m + 23, 30, '#ffffff', ali=-1); ano and tx(c, str(ano), m + w - 16, m + 23, 30, '#ffe9a8', FM, ali=1)
    linha and tx(c, linha, m + 16, m + 72, cabe(linha, 23, w - 32, FC), '#20382c', FC, ali=-1)
    redondo(c, m + 16, m + 96, 236, 62, 6); c.set_source_rgba(1, 1, 1, .78); c.fill_preserve(); c.set_source_rgba(*cor('#2f5d46')); c.set_line_width(2); c.stroke(); valor and tx(c, valor, m + 16 + 118, m + 128, cabe(valor, 46, 216), '#20382c')
    c.set_source_rgba(*cor('#20382c')); c.set_line_width(2.2); c.move_to(m + 274, m + 150); c.curve_to(m + 300, m + 112, m + 318, m + 168, m + 340, m + 132); c.curve_to(m + 356, m + 108, m + 372, m + 160, m + 408, m + 128); c.stroke(); c.set_line_width(1.2); c.move_to(m + 270, m + 158); c.line_to(m + w - 16, m + 158); c.stroke(); rodape and tx(c, rodape, m + 16 + 118, m + 176, 18, '#3f6a55', FC)
    sp = _img(s)
    if carimbo:
        q = selo_tinta(carimbo, 40, co_c); sp = cola(np.ascontiguousarray(sp), q[..., :4], sp.shape[1] / 2 + 60, sp.shape[0] / 2 + 14, 1., -12) if False else _sobre_rot(sp, q, sp.shape[1] / 2 + 50, sp.shape[0] / 2 + 16, -11)
    return som(sp, 6, 7, .4)
def _sobre_rot(d, sp, cx, cy, ang):
    """cola um sprite premultiplicado girado em cima de outro (os dois RGBA)"""
    h, w = sp.shape[:2]; M_ = cv2.getRotationMatrix2D((w / 2, h / 2), -ang, 1.); M_[0, 2] += cx - w / 2; M_[1, 2] += cy - h / 2; q = cv2.warpAffine(sp, M_, (d.shape[1], d.shape[0]), flags=cv2.INTER_LINEAR).astype(np.uint16); f = d.astype(np.uint16); a = q[..., 3:4] * (f[..., 3:4] > 0); q = q * (f[..., 3:4] > 0); return np.minimum(q + (f * (255 - a) + 127) // 255, 255).astype(np.uint8)
@functools.lru_cache(8)
def decreto_sp(w=560, h=330, titulo='EMBARGO TOTAL', sub='fevereiro de 1962'):
    """folha de decreto desenhada por nos, com lugar para a assinatura"""
    m = 30; s, c = _tela(w + 2 * m, h + 2 * m); _papel(c, m, m, w, h, 4, '#f4efe2', '#b9ab8c'); tx(c, titulo, m + w / 2, m + 58, cabe(titulo, 66, w - 60), TIN); tx(c, sub, m + w / 2, m + 112, 28, '#5b5446', FM)
    c.set_source_rgba(*cor('#8d8778', .8)); c.set_line_width(5)
    for i in range(4): c.move_to(m + 50, m + 158 + i * 28); c.line_to(m + w - (50 if i < 3 else 240), m + 158 + i * 28)
    c.stroke(); c.set_line_width(2); c.set_source_rgba(*cor(TIN)); c.move_to(m + w - 300, m + h - 46); c.line_to(m + w - 50, m + h - 46); c.stroke(); return som(_img(s), 8, 9, .42)
class Gaveta:
    """gaveta que abre para baixo do tampo. abre(t) de 0 a 1; itens = [(sprite, x, y, giro, quando)] com x, y contados do meio do fundo da gaveta;
    quando = hora em que a peca cai dentro (antes de 0 = ja estava la). risco = (x0, y0, x1, y1, ta, tb): assinatura que se escreve"""
    def __init__(s, abre, itens=(), cx=960, topo=118, risco=None): s.ab, s.it, s.cx, s.tp, s.ri = abre, itens, cx, topo, risco; s.g = _gaveta_sp(); s.tm = _tampo_sp()
    def __call__(s, im, t):
        a = min(1., max(0., s.ab(t))); im = np.ascontiguousarray(im); gh = 640; y0 = s.tp - gh + a * (gh - 26) + 4   # topo da caixa
        if a > .005:
            im = cola(im, s.g, s.cx, y0 + gh / 2 + 16 + 25, 1.); cy = y0 + (gh - 84) / 2 + 14
            for sp, x, y, gi, tq in s.it:
                if t < tq: continue
                u = min(1., (t - tq) / .22) if tq > 0 else 1.; e = 1 - (1 - u) ** 3; yy = cy + y
                if yy - sp.shape[0] / 2 > s.tp + 150 - 400: im = cola(im, sp, s.cx + x, yy, 1.28 - .28 * e, gi + (1 - e) * 5, min(1., u * 2.2))
            if s.ri and t > s.ri[4]:
                x0, y0_, x1, y1, ta, tb = s.ri; u = min(1., (t - ta) / (tb - ta)); n = max(2, int(60 * u)); k = np.linspace(0, u, n); X = s.cx + x0 + (x1 - x0) * k; Y = cy + y0_ + (y1 - y0_) * k + 15 * np.sin(k * 26) * np.sin(k * 3.1416) + 7 * np.sin(k * 61); cv2.polylines(im, [np.round(np.stack([X, Y], 1) * 8).astype(np.int32)], False, (22, 28, 74), 4, cv2.LINE_AA, 3)
        return cola(im, s.tm, 960, s.tm.shape[0] / 2 - (170 - s.tp) - 0, 1.)
# ---------------------------------------------------------------- o telefone de ouro (desenho nosso: nao existe foto livre dele)
def telefone(t0=0., x=960, y=520, e=1., t1=99.):
    def f(c, t):
        u = pop(t, t0, t1, .22) if t >= t0 else 0
        if u <= .02: return
        c.save(); c.translate(x, y + 4 * math.sin(t * 1.4)); c.scale(e * u, e * u); ou = C.LinearGradient(0, -230, 0, 230); [ou.add_color_stop_rgba(k, *cor(h)) for k, h in ((0, '#fff0a8'), (.35, '#f2c230'), (.7, '#c98f12'), (1, '#8a5d06'))]; bd = '#4a3204'
        def pinta(): c.set_source(ou); c.fill_preserve(); c.set_source_rgba(*cor(bd)); c.set_line_width(9); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
        c.move_to(-250, 210); c.curve_to(-262, 60, -180, -60, -110, -70); c.line_to(110, -70); c.curve_to(180, -60, 262, 60, 250, 210); c.close_path(); pinta()   # corpo
        for sg in (-1, 1): redondo(c, sg * 150 - 26, -128, 52, 70, 14); pinta()   # gancho
        c.move_to(-300, -150); c.curve_to(-300, -250, 300, -250, 300, -150); c.curve_to(300, -96, 214, -96, 204, -140); c.curve_to(150, -190, -150, -190, -204, -140); c.curve_to(-214, -96, -300, -96, -300, -150); c.close_path(); pinta()   # fone
        c.arc(0, 82, 112, 0, TAU); c.set_source_rgba(*cor('#fff3c0')); c.fill_preserve(); c.set_source_rgba(*cor(bd)); c.set_line_width(8); c.stroke()   # disco
        for k in range(10): a = math.radians(-60 - k * 30); c.arc(math.cos(a) * 78, 82 + math.sin(a) * 78, 15, 0, TAU); c.set_source_rgba(*cor('#7a5208')); c.fill()
        c.arc(0, 82, 34, 0, TAU); c.set_source(ou); c.fill_preserve(); c.set_source_rgba(*cor(bd)); c.set_line_width(5); c.stroke()
        c.move_to(-196, 40); c.curve_to(-170, -20, -140, -44, -100, -50); c.set_source_rgba(1, 1, 1, .55); c.set_line_width(12); c.set_line_cap(C.LINE_CAP_ROUND); c.stroke()   # brilho
        for i, (bx, by, f_) in enumerate(((-270, -230, .7), (290, -40, 1.), (-180, 150, .8))):   # brilhos devagar, sem piscar
            k = .5 + .5 * math.sin(t * 1.5 + i * 2.1); r_ = 34 * f_ * (.55 + .45 * k); c.set_source_rgba(1, 1, .86, .35 + .55 * k); c.move_to(bx, by - r_); c.curve_to(bx + 3, by - 3, bx + 3, by - 3, bx + r_, by); c.curve_to(bx + 3, by + 3, bx + 3, by + 3, bx, by + r_); c.curve_to(bx - 3, by + 3, bx - 3, by + 3, bx - r_, by); c.curve_to(bx - 3, by - 3, bx - 3, by - 3, bx, by - r_); c.fill()
        c.restore()
    return f
# ---------------------------------------------------------------- a balanca que nao pende
def balanca(ang, t0=0., esq='LIBERTAR', dir_='TOMAR', cx=960, cy=250, L=430, t1=99., co_e=CUB, co_d=EUA, pesos=(None, None)):
    """balanca de dois pratos; ang(t) em graus (positivo = prato da direita desce)"""
    def f(c, t):
        k = sv(t0, t0 + .45, t) * (1 - sv(t1 - .3, t1, t))
        if k <= 0: return
        a = math.radians(ang(t))
        def d():
            mt = C.LinearGradient(0, cy - 40, 0, cy + 520); mt.add_color_stop_rgba(0, *cor('#f0d27a')); mt.add_color_stop_rgba(1, *cor('#9a7424')); bd = '#3a2a08'
            def metal(w=7): c.set_source(mt); c.fill_preserve(); c.set_source_rgba(*cor(bd)); c.set_line_width(w); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
            redondo(c, cx - 16, cy - 10, 32, 520, 10); metal(); redondo(c, cx - 190, cy + 500, 380, 44, 18); metal(); c.arc(cx, cy - 6, 30, 0, TAU); metal()
            c.save(); c.translate(cx, cy); c.rotate(a); redondo(c, -L, -11, 2 * L, 22, 11); metal(); c.restore()
            for sg, nome, co in ((-1, esq, co_e), (1, dir_, co_d)):
                px, py = cx + sg * (L - 20) * math.cos(a), cy + sg * (L - 20) * math.sin(a); yb = py + 300
                c.set_source_rgba(*cor(bd)); c.set_line_width(4)
                for dx in (-150, 150): c.move_to(px, py); c.line_to(px + dx, yb); c.stroke()
                c.move_to(px - 176, yb); c.curve_to(px - 150, yb + 74, px + 150, yb + 74, px + 176, yb); c.close_path(); metal(6)
                w_ = larg(nome, 62) + 70; redondo(c, px - w_ / 2, yb - 92, w_, 92, 8); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgba(*cor(bd)); c.set_line_width(5); c.stroke(); tx(c, nome, px, yb - 46, 62, '#ffffff')
        _grupo(c, k, d, 30)
    return f
# ---------------------------------------------------------------- o calendario de 2026 que anda
MESES = ('JAN', 'FEV', 'MAR', 'ABR', 'MAI', 'JUN', 'JUL', 'AGO', 'SET', 'OUT', 'NOV', 'DEZ')
def cal2026(mes, t0=0., y=92, x0=250, x1=1850, t1=99., ano='2026'):
    """tira dos doze meses no alto da tela; mes(t) = indice (0 = janeiro), pode ser quebrado enquanto anda"""
    def f(c, t):
        k = sv(t0, t0 + .3, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        m = mes(t) if callable(mes) else mes
        def d():
            w = (x1 - x0) / 12; h = 76; redondo(c, x0 - 190, y - h / 2 - 8, x1 - x0 + 198, h + 16, 12); c.set_source_rgba(*cor('#0e0d0c', .84)); c.fill(); tx(c, ano, x0 - 100, y + 2, 66, AMB)
            for i, nm in enumerate(MESES):
                x = x0 + i * w; q = max(0., 1 - abs(i - m)); pas = i < m - .5
                redondo(c, x + 5, y - h / 2, w - 10, h, 8); c.set_source_rgba(*cor(AMB, q) if q > 0 else cor('#ffffff', .0)); c.fill_preserve() if q > 0 else c.new_path()
                redondo(c, x + 5, y - h / 2, w - 10, h, 8); c.set_source_rgba(*cor('#ffffff', .16 if not pas else .34)); c.set_line_width(2); c.stroke()
                tx(c, nm, x + w / 2, y + 1, 40, TIN if q > .5 else ('#ffffff' if pas else '#9c978c'))
        _grupo(c, k, d, -20)
    return f
def Cal(m0, m1=None, ta=0., d=.55, t0=0., t1=99.): return Anim(cal2026((lambda t: m0 + (m1 - m0) * sv(ta, ta + d, t)) if m1 is not None else m0, t0, t1))
# ---------------------------------------------------------------- barras
def barras(itens, x0=420, y0=300, w=1100, hb=92, vao=58, maxv=100., t0=0., t1=99., tam=44, trilho=True, d=.8):
    """barras deitadas: itens = [(quando, 'rotulo', valor, cor, 'texto do valor')]. Crescem em d segundos"""
    def f(c, t):
        k = sv(t0, t0 + .3, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def de():
            for i, (ti, rot, v, co, vt) in enumerate(itens):
                y = y0 + i * (hb + vao); a = sv(ti, ti + .25, t)
                if a <= 0: continue
                u = 1 - (1 - lp(ti, ti + d, t)) ** 3
                tx(c, rot, x0, y - 28, tam, '#ffffff', FC, ali=-1, contorno='#0e0d0c', w=7, a=a)
                if trilho: redondo(c, x0, y, w, hb, 10); c.set_source_rgba(1, 1, 1, .10 * a); c.fill()
                ww = max(20., w * v / maxv * u); redondo(c, x0, y, ww, hb, 10); c.set_source_rgba(*cor(co, a)); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c', a)); c.set_line_width(4); c.stroke()
                tw = larg(vt, hb * .78); dentro = ww > tw + 60; tx(c, vt, x0 + ww - 26 if dentro else x0 + ww + 24, y + hb / 2 + 1, hb * .78, TIN if dentro else co, ali=1 if dentro else -1, contorno=None if dentro else '#0e0d0c', w=8, a=min(1., u * 1.6) * a)
        _grupo(c, k, de, 20)
    return f
# ---------------------------------------------------------------- o placar
def placar(linhas, titulo='O PLACAR', sub='', t0=0., x=960, y0=230, w=1280, t1=99.):
    """quadro de placar: linhas = [(quando, 'o que', 'valor', cor)]"""
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            h = 150 + len(linhas) * 178; redondo(c, x - w / 2, y0, w, h, 16); c.set_source_rgba(*cor('#0e0d0c', .93)); c.fill_preserve(); c.set_source_rgba(*cor(AMB)); c.set_line_width(5); c.stroke()
            tx(c, titulo, x - w / 2 + 50, y0 + 70, 70, AMB, ali=-1)
            if sub: tx(c, sub, x + w / 2 - 50, y0 + 72, 34, '#cfc8b8', FM, ali=1)
            c.rectangle(x - w / 2 + 40, y0 + 122, w - 80, 3); c.set_source_rgba(*cor('#ffffff', .25)); c.fill()
            for i, (ti, oq, val, co) in enumerate(linhas):
                a = sv(ti, ti + .25, t); yy = y0 + 150 + i * 178 + 78
                if a <= 0: continue
                tx(c, oq, x - w / 2 + 50, yy, cabe(oq, 52, w - 470, FC), '#ffffff', FC, ali=-1, a=a); bw = 330; redondo(c, x + w / 2 - 50 - bw, yy - 66, bw, 132, 10); c.set_source_rgba(*cor('#1c1a17', a)); c.fill_preserve(); c.set_source_rgba(*cor(co, a)); c.set_line_width(4); c.stroke()
                e = min(1., (t - ti) / .22); tx(c, val, x + w / 2 - 50 - bw / 2, yy + 2, cabe(val, 104, bw - 40) * (1.25 - .25 * e), co, a=a)
        _grupo(c, k, d, 30)
    return f
# ---------------------------------------------------------------- a mesa de sinuca
def sinuca(t0=0., ta=1.2, tb=2.4, t1=99., rot=('CONDENAR', 'CALAR'), obs=('PESA NA NEGOCIAÇÃO', 'TAMBÉM TEM PREÇO'), quem='ITAMARATY'):
    """mesa de sinuca vista de cima: a bola branca tem duas cacapas na mira e uma bola no caminho de cada uma"""
    X0, Y0, X1, Y1 = 330, 200, 1590, 800
    def f(c, t):
        k = sv(t0, t0 + .45, t) * (1 - sv(t1 - .3, t1, t))
        if k <= 0: return
        def d():
            redondo(c, X0 - 46, Y0 - 46, X1 - X0 + 92, Y1 - Y0 + 92, 40); g = C.LinearGradient(0, Y0 - 46, 0, Y1 + 46); g.add_color_stop_rgba(0, *cor('#7a5536')); g.add_color_stop_rgba(1, *cor('#4a3120')); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c')); c.set_line_width(6); c.stroke()
            redondo(c, X0, Y0, X1 - X0, Y1 - Y0, 14); g = C.RadialGradient(960, 480, 80, 960, 480, 760); g.add_color_stop_rgba(0, *cor('#2b8a63')); g.add_color_stop_rgba(1, *cor('#17573f')); c.set_source(g); c.fill()
            cac = [(X0 + 6, Y0 + 6), (960, Y0 - 6), (X1 - 6, Y0 + 6), (X0 + 6, Y1 - 6), (960, Y1 + 6), (X1 - 6, Y1 - 6)]
            for x, y in cac: c.arc(x, y, 38, 0, TAU); c.set_source_rgba(*cor('#0a0908')); c.fill()
            bx, by = 560, 500; alvo = [cac[2], cac[5]]; ob = [(1090, 352), (1090, 648)]; cores = (EUA, AMB)
            for i, ((ax, ay), (ox, oy), tq) in enumerate(zip(alvo, ob, (ta, tb))):
                u = sv(tq, tq + .6, t)
                if u > 0:
                    dx, dy = ox - bx, oy - by; n = math.hypot(dx, dy); ex, ey = bx + dx * (1 - 34 / n), by + dy * (1 - 34 / n); c.set_source_rgba(1, 1, 1, .85); c.set_line_width(5); c.set_dash([16, 12]); c.move_to(bx, by); c.line_to(bx + (ex - bx) * u, by + (ey - by) * u); c.stroke(); c.set_dash([])
                    c.set_source_rgba(1, 1, 1, .22); c.set_line_width(4); c.set_dash([8, 14]); c.move_to(ox, oy); c.line_to(ox + (ax - ox) * u, oy + (ay - oy) * u); c.stroke(); c.set_dash([])
                e = pop(t, tq + .45, 99., .2) if t >= tq + .45 else 0
                if e > 0: c.arc(ox + 5, oy + 7, 32 * e, 0, TAU); c.set_source_rgba(0, 0, 0, .35); c.fill(); c.arc(ox, oy, 32 * e, 0, TAU); c.set_source_rgba(*cor(cores[i])); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c')); c.set_line_width(4); c.stroke(); c.arc(ox - 10, oy - 11, 8 * e, 0, TAU); c.set_source_rgba(1, 1, 1, .7); c.fill()
            c.arc(bx + 5, by + 7, 32, 0, TAU); c.set_source_rgba(0, 0, 0, .35); c.fill(); c.arc(bx, by, 32, 0, TAU); c.set_source_rgba(*cor('#f7f3e8')); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c')); c.set_line_width(4); c.stroke()
        _grupo(c, k, d, 30)
    return f
# ---------------------------------------------------------------- geografia: a ilha desenhada, paises que acendem, rotas
CID = dict(havana=(-82.38, 23.13), mariel=(-82.75, 22.99), pinar=(-83.70, 22.42), matanzas=(-81.58, 23.04), cienfuegos=(-80.44, 22.15), santaclara=(-79.96, 22.41), camaguey=(-77.92, 21.38),
           holguin=(-76.26, 20.89), santiago=(-75.82, 20.02), guantanamo=(-75.13, 19.92), moa=(-74.94, 20.65), porcos=(-81.17, 22.13), tunas=(-76.95, 20.96), bayamo=(-76.64, 20.38), spiritus=(-79.44, 21.93), ciego=(-78.76, 21.84),
           miami=(-80.19, 25.76), keywest=(-81.78, 24.56), caracas=(-66.90, 10.48), maracaibo=(-71.64, 10.65), brasilia=(-47.88, -15.79), washington=(-77.04, 38.90), novayork=(-74.0, 40.71), cidademexico=(-99.13, 19.43),
           moscou=(37.62, 55.75), pequim=(116.40, 39.90), bogota=(-74.07, 4.71), buenosaires=(-58.38, -34.60), ottawa=(-75.70, 45.42), pacaraima=(-61.14, 4.48), saopaulo=(-46.63, -23.55), panama=(-79.52, 8.98))
@functools.lru_cache(None)
def _cuba_aneis():
    fs = _js.load(open(NEP + 'ne_10m_coastline.geojson'))['features']; o = []
    for f in fs:
        g = f['geometry']; L_ = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
        for l in L_:
            p_ = np.array(l, float)[:, :2]
            if p_[:, 0].min() > -85.5 and p_[:, 0].max() < -73.9 and p_[:, 1].min() > 19.6 and p_[:, 1].max() < 23.6 and len(p_) > 20: o.append(p_)
    return sorted(o, key=len, reverse=True)
def pcuba(lon, lat, cx=960, cy=500, larg_=1560):
    """lon/lat -> tela, com a ilha inteira cabendo em larg_ pixels"""
    k = larg_ / 10.9; return cx + (np.asarray(lon, float) + 79.54) * k, cy - (np.asarray(lat, float) - 21.52) * k / .930
LUZES = (('havana', 1., .86), ('santiago', .7, .70), ('camaguey', .55, .52), ('holguin', .55, .60), ('santaclara', .5, .40), ('cienfuegos', .45, .34), ('matanzas', .45, .26), ('pinar', .4, .12), ('bayamo', .35, .46), ('tunas', .35, .56), ('spiritus', .35, .20), ('ciego', .35, .30), ('moa', .25, .64), ('guantanamo', .3, .08), ('mariel', .25, .16))
def ilha(t0=0., apaga=None, marcas=(), cx=960, cy=500, larg_=1560, t1=99., luzes=False, chao='#25303f', borda='#8fb0dc', titulo=None):
    """Cuba desenhada pela linha de costa. luzes: pontos das cidades; apaga(t) de 0 a 1 vai apagando uma por uma (Havana por ultimo).
    marcas = [(quando, 'cidade' ou (lon, lat), 'NOME', dx, dy, cor)]"""
    def f(c, t):
        k = sv(t0, t0 + .5, t) * (1 - sv(t1 - .3, t1, t))
        if k <= 0: return
        def d():
            for i, r in enumerate(_cuba_aneis()):
                x, y = pcuba(r[:, 0], r[:, 1], cx, cy, larg_); st = max(1, len(r) // 900); c.move_to(x[0], y[0]); [c.line_to(a, b) for a, b in zip(x[1::st], y[1::st])]; c.close_path()
            c.set_source_rgba(*cor(chao)); c.fill_preserve(); c.set_source_rgba(*cor(borda)); c.set_line_width(3.); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
            if luzes:
                a_ = apaga(t) if apaga else 0.
                for nome, f_, ordem in LUZES:
                    x, y = pcuba(*CID[nome], cx, cy, larg_); on = 1 - sv(ordem, ordem + .10, a_)
                    if on <= .01: c.arc(x, y, 4, 0, TAU); c.set_source_rgba(*cor('#4b5568')); c.fill(); continue
                    R_ = 64 * f_ * (.96 + .04 * math.sin(t * 2.2 + ordem * 9)); g = C.RadialGradient(x, y, 1, x, y, R_); g.add_color_stop_rgba(0, 1, .93, .62, .95 * on); g.add_color_stop_rgba(.25, 1, .80, .36, .55 * on); g.add_color_stop_rgba(1, 1, .7, .2, 0); c.set_source(g); c.arc(x, y, R_, 0, TAU); c.fill()
            for (tq, onde, nome, dx, dy, co) in marcas:
                if t < tq: continue
                x, y = pcuba(*(CID[onde] if isinstance(onde, str) else onde), cx, cy, larg_); e = pop(t, tq, 99., .2); u = sv(tq, tq + .3, t)
                c.set_source_rgba(*cor('#0e0d0c')); c.set_line_width(8); c.move_to(x, y); c.line_to(x + dx * u, y + dy * u); c.stroke(); c.set_source_rgba(*cor(co)); c.set_line_width(4); c.move_to(x, y); c.line_to(x + dx * u, y + dy * u); c.stroke()
                c.arc(x, y, 15 * e, 0, TAU); c.set_source_rgba(*cor('#0e0d0c')); c.fill(); c.arc(x, y, 11 * e, 0, TAU); c.set_source_rgba(*cor(co)); c.fill(); c.arc(x, y, 4.5 * e, 0, TAU); c.set_source_rgba(1, 1, 1, 1); c.fill()
                if u > .5 and nome:
                    tm = 46; w_ = larg(nome, tm) + 44; xx = x + dx + (w_ / 2 - 30) * (1 if dx >= 0 else -1); yy = y + dy; a = sv(tq + .15, tq + .4, t); redondo(c, xx - w_ / 2, yy - 38, w_, 76, 8); c.set_source_rgba(*cor('#0e0d0c', .9 * a)); c.fill_preserve(); c.set_source_rgba(*cor(co, a)); c.set_line_width(3.5); c.stroke(); tx(c, nome, xx, yy + 1, tm, '#ffffff', a=a)
            if titulo: tx(c, titulo, cx, 150, 60, '#ffffff', contorno='#0e0d0c', w=10)
        _grupo(c, k, d, 24)
    return f
def _crimeia(r): lo, la = r[:, 0], r[:, 1]; return lo.min() > 32. and lo.max() < 37. and la.min() > 44. and la.max() < 46.6
@functools.lru_cache(None)
def pais(a3):
    """aneis (lon, lat) de um pais, pela sigla de tres letras. A Crimeia fica com a Ucrania: e a fronteira reconhecida pela ONU e pelo Brasil
    (o arquivo do Natural Earth traz a peninsula como um anel solto da Russia)"""
    if a3 == 'RUS': return [r for r in _pais_bruto('RUS') if not _crimeia(r)]
    if a3 == 'UKR': return _pais_bruto('UKR') + [r for r in _pais_bruto('RUS') if _crimeia(r)]
    return _pais_bruto(a3)
@functools.lru_cache(None)
def _pais_bruto(a3):
    o = []
    for f in _js.load(open(NEP + 'ne_50m_admin_0_countries.geojson'))['features']:
        if f['properties'].get('ADM0_A3') != a3: continue
        g = f['geometry']; P_ = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']; o += [np.array(p_[0], float)[:, :2] for p_ in P_]
    return [r for r in o if len(r) > 8]
class AcendePais:
    """pinta um pais (ou varios) por cima do mapa, preso a ele"""
    def __init__(s, mapa, siglas, t0, t1=99., co=(242, 178, 51), f=.46, borda=3): s.m, s.n, s.p = mapa, siglas if isinstance(siglas, (list, tuple)) else [siglas], (t0, t1, co, f, borda)
    def __call__(s, im, t):
        t0, t1, co, f, bo = s.p
        if not t0 <= t <= t1: return im
        a = min(1, (t - t0) / .4, (t1 - t) / .3); o = im.copy(); P_ = []
        for n in s.n:
            for r in pais(n):
                lo = r[:, 0]
                if lo.max() - lo.min() > 180: lo = np.where(lo < 0, lo + 360, lo)   # a ponta da Russia que passa da linha de data
                x, y = s.m.ll(lo, r[:, 1]); P_.append(np.round(np.stack([x, y], 1) * 8).astype(np.int32))
        cv2.fillPoly(o, P_, co, cv2.LINE_AA, 3); im = cv2.addWeighted(o, f * a, im, 1 - f * a, 0); o = im.copy(); cv2.polylines(o, P_, True, tuple(int(min(255, c + 40)) for c in co), bo, cv2.LINE_AA, 3); return cv2.addWeighted(o, a, im, 1 - a, 0)
def hexrgb(h): return tuple(int(v * 255) for v in cor(h)[:3])
class Apaga:
    """apaga a luz de uma cidade no mapa da noite: mancha da cor do mar em volta do ponto. Vai ANTES do AcendePais, que redesenha a costa por cima.
    (pais apagado em mapa da noite: a tinta do poligono nao cobre a luz que vaza para o mar na beira da cidade)"""
    def __init__(s, mapa, onde, rx=1.0, ry=.16, dn=.10): lo, la = CID[onde] if isinstance(onde, str) else onde; s.m, s.p = mapa, (lo, la, rx, ry, dn)
    def __call__(s, im, t):
        lo, la, rx, ry, dn = s.p; x, y = s.m.ll(lo, la + dn); x2, _ = s.m.ll(lo + rx, la + dn); _, y2 = s.m.ll(lo, la + dn + ry); ax, ay = max(2., abs(x2 - x)), max(2., abs(y2 - y)); h, w = im.shape[:2]
        xs, ys = int(min(w - 6, max(5, x))), int(min(h - 6, max(5, y - ay * 4.5))); co = im[ys - 4:ys + 5, xs - 4:xs + 5].reshape(-1, 3).astype(np.float32).mean(0)
        m = np.zeros((h, w), np.float32); cv2.ellipse(m, (int(x), int(y)), (int(ax), int(ay)), 0, 0, 360, 1., -1, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), max(2., ay * .35))[..., None]
        return (im * (1 - m) + co * m).astype(np.uint8)
class Rota:
    """linha curva entre dois lugares do mapa, com tracos andando. Cresce de t0 a t0+d. corta = hora em que a rota e cortada (fica cinza, com um X no meio)"""
    def __init__(s, mapa, a, b, t0, d=1.1, co=AMB, corta=None, curva=.16, t1=99., w=7, rot=''): s.p = (mapa, a, b, t0, d, hexrgb(co), corta, curva, t1, w); s.rot = et(rot, PAP, TIN, 40, TIN) if rot else None
    def _pts(s, t, n=60):
        m_, a, b, *_ , cu, _, _ = s.p[0], s.p[1], s.p[2], s.p[3], s.p[4], s.p[5], s.p[6], s.p[7], s.p[8], s.p[9]; xa, ya = m_.ll(*a); xb, yb = m_.ll(*b); mx, my = (xa + xb) / 2, (ya + yb) / 2; nx, ny = -(yb - ya), xb - xa; cxp, cyp = mx + nx * s.p[7], my + ny * s.p[7]; k = np.linspace(0, 1, n); return (1 - k) ** 2 * xa + 2 * (1 - k) * k * cxp + k ** 2 * xb, (1 - k) ** 2 * ya + 2 * (1 - k) * k * cyp + k ** 2 * yb
    def __call__(s, im, t):
        m_, a, b, t0, d, co, corta, cu, t1, w = s.p
        if not t0 <= t <= t1: return im
        X, Y = s._pts(t); u = sv(0, 1, (t - t0) / d); n = max(2, int(len(X) * u)); im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy(); cz = corta is not None and t >= corta; k = sv(corta, corta + .4, t) if cz else 0.
        cc = tuple(int(c_ * (1 - k) + g * k) for c_, g in zip(co, (120, 118, 112))); pt = np.round(np.stack([X[:n], Y[:n]], 1) * 8).astype(np.int32)
        cv2.polylines(im, [pt], False, (14, 13, 12), w + 8, cv2.LINE_AA, 3); fase = (t * 1.1) % 1 if not cz else 0.
        for i in range(0, n - 1, 4):
            j0 = i + int(fase * 4) if not cz else i; j1 = min(n - 1, j0 + 2)
            if j1 > j0 and (not cz or abs(i - len(X) // 2) > 5 * k): cv2.polylines(im, [pt[j0:j1 + 1]], False, cc, w, cv2.LINE_AA, 3)
        if cz:
            xm, ym = X[len(X) // 2], Y[len(X) // 2]; r = 30 * min(1., (t - corta) / .15)
            for sg in (-1, 1): cv2.line(im, (int((xm - r) * 8), int((ym - sg * r) * 8)), (int((xm + r) * 8), int((ym + sg * r) * 8)), (14, 13, 12), 20, cv2.LINE_AA, 3)
            for sg in (-1, 1): cv2.line(im, (int((xm - r) * 8), int((ym - sg * r) * 8)), (int((xm + r) * 8), int((ym + sg * r) * 8)), hexrgb(VRM), 11, cv2.LINE_AA, 3)
        if s.rot is not None and u > .6: xm, ym = X[len(X) // 2], Y[len(X) // 2]; im = cola(im, s.rot, xm, ym - 62, pop(t, t0 + d * .6, t1, .2))
        return im
# ---------------------------------------------------------------- relogio da madrugada
@functools.lru_cache(8)
def relogio_sp(hora='01:57', em='HAVANA', data='28 DE DEZEMBRO DE 2026', sub='03:57 em Brasília'):
    w, h, m = 760, 400, 40; s, c = _tela(w + 2 * m, h + 2 * m); redondo(c, m, m, w, h, 18); c.set_source_rgba(*cor('#0b0b0d', .93)); c.fill_preserve(); c.set_source_rgba(*cor('#3b3f4a')); c.set_line_width(4); c.stroke()
    tx(c, em, m + 40, m + 50, 46, '#ffffff', ali=-1); tx(c, data, m + w - 40, m + 52, 30, '#cfc8b8', FM, ali=1); c.rectangle(m + 40, m + 86, w - 80, 3); c.set_source_rgba(1, 1, 1, .18); c.fill()
    tx(c, hora, m + w / 2, m + 212, 236, AMB); tx(c, sub, m + w / 2, m + h - 44, 36, '#9aa3b5', FC); return som(_img(s), 12, 16, .5)
# ---------------------------------------------------------------- icones (tinta escura em disco de papel)
def _ic_ancora(c):
    c.arc(0, -.60, .13, 0, TAU); c.stroke(); c.move_to(0, -.47); c.line_to(0, .62); c.move_to(-.30, -.26); c.line_to(.30, -.26); c.stroke(); c.arc(0, .06, .56, math.radians(18), math.radians(162)); c.stroke()
    for sg in (-1, 1): x, y = sg * .53, .23; c.move_to(x - sg * .02, y - .22); c.line_to(x + sg * .16, y + .04); c.line_to(x - sg * .17, y + .06); c.close_path(); c.fill()
def _ic_picareta(c):
    c.move_to(-.46, .62); c.line_to(.18, -.30); c.stroke(); c.move_to(-.50, -.34); c.curve_to(-.10, -.74, .50, -.66, .66, -.02); c.curve_to(.36, -.40, -.08, -.52, -.50, -.34); c.close_path(); c.fill()
def _ic_gota(c): c.move_to(0, -.70); c.curve_to(.10, -.36, .50, -.06, .50, .26); c.curve_to(.50, .58, .26, .72, 0, .72); c.curve_to(-.26, .72, -.50, .58, -.50, .26); c.curve_to(-.50, -.06, -.10, -.36, 0, -.70); c.fill()
def _ic_palmeira(c):
    c.move_to(-.10, .70); c.curve_to(-.02, .30, .0, .0, .10, -.20); c.stroke()
    for a, l in ((200, .62), (165, .56), (130, .50), (20, .60), (-15, .56), (50, .46)): r = math.radians(a); x1, y1 = .10 + math.cos(r) * l, -.20 - math.sin(r) * l * .55 + .20 * (l); c.move_to(.10, -.20); c.curve_to(.10 + math.cos(r) * l * .4, -.20 - .34, x1 - math.cos(r) * .1, y1 - .30, x1, y1); c.stroke()
    c.move_to(-.44, .70); c.line_to(.40, .70); c.stroke()
def _ic_raio(c): c.move_to(.14, -.72); c.line_to(-.36, .08); c.line_to(-.02, .08); c.line_to(-.16, .72); c.line_to(.38, -.14); c.line_to(.04, -.14); c.close_path(); c.fill()
def _ic_bateria(c):
    redondo(c, -.34, -.50, .68, 1.16, .10); c.stroke(); redondo(c, -.14, -.68, .28, .16, .04); c.fill()
    for i in range(3): redondo(c, -.22, .34 - i * .30, .44, .20, .04); c.fill()
def _ic_aviao(c):
    c.move_to(0, -.74); c.curve_to(.10, -.60, .10, -.40, .10, -.20); c.line_to(.70, .22); c.line_to(.70, .36); c.line_to(.10, .16); c.line_to(.08, .50); c.line_to(.28, .64); c.line_to(.28, .74); c.line_to(0, .66); c.line_to(-.28, .74); c.line_to(-.28, .64); c.line_to(-.08, .50); c.line_to(-.10, .16); c.line_to(-.70, .36); c.line_to(-.70, .22); c.line_to(-.10, -.20); c.curve_to(-.10, -.40, -.10, -.60, 0, -.74); c.fill()
def _ic_escudo(c):
    c.move_to(0, -.70); c.line_to(.54, -.48); c.curve_to(.56, .10, .34, .50, 0, .74); c.curve_to(-.34, .50, -.56, .10, -.54, -.48); c.close_path(); c.stroke(); c.move_to(-.26, -.06); c.line_to(0, .22); c.line_to(.26, -.06); c.stroke(); c.move_to(-.26, -.30); c.line_to(0, -.02); c.line_to(.26, -.30); c.stroke()
def _ic_predio(c):
    c.rectangle(-.44, -.66, .88, 1.36); c.stroke()
    for i in range(4):
        for j in range(3): c.rectangle(-.30 + j * .24, -.52 + i * .26, .13, .14); c.fill()
    c.rectangle(-.10, .48, .20, .22); c.fill()
def _ic_caca(c):
    """caca visto de cima, generico"""
    c.move_to(0, -.78); c.curve_to(.07, -.58, .10, -.36, .12, -.20); c.line_to(.66, .30); c.line_to(.66, .42); c.line_to(.16, .34); c.line_to(.14, .50); c.line_to(.36, .68); c.line_to(.36, .76); c.line_to(.06, .70); c.line_to(0, .78); c.line_to(-.06, .70); c.line_to(-.36, .76); c.line_to(-.36, .68); c.line_to(-.14, .50); c.line_to(-.16, .34); c.line_to(-.66, .42); c.line_to(-.66, .30); c.line_to(-.12, -.20); c.curve_to(-.10, -.36, -.07, -.58, 0, -.78); c.fill()
def _ic_navio(c):
    c.move_to(-.70, .10); c.line_to(.70, .10); c.line_to(.52, .46); c.line_to(-.56, .46); c.close_path(); c.fill(); c.rectangle(-.30, -.20, .52, .26); c.fill(); c.rectangle(-.06, -.52, .16, .30); c.fill(); c.move_to(-.74, .66); c.curve_to(-.5, .54, -.3, .78, -.06, .66); c.curve_to(.18, .54, .40, .78, .72, .64); c.stroke()
def _ic_soldado(c): c.arc(0, -.42, .20, 0, TAU); c.fill(); c.move_to(-.36, -.44); c.curve_to(-.30, -.78, .30, -.78, .36, -.44); c.close_path(); c.fill(); redondo(c, -.32, -.16, .64, .86, .14); c.fill()
def _ic_telefone(c):
    c.move_to(-.62, -.10); c.curve_to(-.62, -.60, .62, -.60, .62, -.10); c.curve_to(.62, .06, .36, .06, .34, -.12); c.curve_to(.20, -.30, -.20, -.30, -.34, -.12); c.curve_to(-.36, .06, -.62, .06, -.62, -.10); c.close_path(); c.fill(); c.move_to(-.44, .64); c.curve_to(-.44, .20, -.22, .02, 0, .02); c.curve_to(.22, .02, .44, .20, .44, .64); c.close_path(); c.fill()
def _ic_papel(c): redondo(c, -.42, -.62, .84, 1.24, .06); c.stroke(); [(c.move_to(-.24, -.34 + i * .24), c.line_to(.24, -.34 + i * .24)) for i in range(4)]; c.stroke()
ICS = dict(ancora=_ic_ancora, picareta=_ic_picareta, gota=_ic_gota, palmeira=_ic_palmeira, raio=_ic_raio, bateria=_ic_bateria, aviao=_ic_aviao, escudo=_ic_escudo, predio=_ic_predio, caca=_ic_caca, navio=_ic_navio, soldado=_ic_soldado, telefone=_ic_telefone, papel=_ic_papel)
@functools.lru_cache(120)
def icone(nome, tam=150, co=TIN, fundo=PAP, borda=None, giro=0.):
    """icone em disco de papel (fundo=None: so o desenho)"""
    m = 26; s, c = _tela(tam + 2 * m, tam + 2 * m); c.translate(m + tam / 2, m + tam / 2)
    if fundo: c.arc(0, 0, tam / 2, 0, TAU); c.set_source_rgba(*cor(fundo)); c.fill_preserve(); c.set_source_rgba(*cor(borda or co)); c.set_line_width(tam * .04); c.stroke()
    c.rotate(math.radians(giro)); k = tam * (.33 if fundo else .5); c.scale(k, k); c.set_source_rgba(*cor(co)); c.set_line_width(.11); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); ICS[nome](c); return som(_img(s), 7, 8, .4)
def IC(nome, x, y, t0, tam=150, co=TIN, fundo=PAP, t1=99., giro=0., borda=None): return Pop(icone(nome, tam, co, fundo, borda, giro), x, y, t0, t1, 0., 1., 2.)
def _ic_cadeado(c): redondo(c, -.42, -.10, .84, .78, .10); c.fill(); c.arc(0, -.12, .28, math.pi, TAU); c.stroke(); c.move_to(-.28, -.12); c.line_to(-.28, -.02); c.move_to(.28, -.12); c.line_to(.28, -.02); c.stroke()
def _ic_calendario(c): redondo(c, -.50, -.46, 1.0, 1.02, .08); c.stroke(); c.rectangle(-.50, -.46, 1.0, .26); c.fill(); [(c.rectangle(-.34 + j * .26, -.06 + i * .24, .14, .12), c.fill()) for i in range(2) for j in range(3)]
def _ic_numero(c): tx(c, '123', 0, .02, .62, TIN)
def _ic_martelo(c): c.save(); c.rotate(-.7); redondo(c, -.46, -.56, .92, .34, .06); c.fill(); c.rectangle(-.07, -.24, .14, .92); c.fill(); c.restore()
def _ic_cifrao(c): tx(c, '$', 0, .02, 1.25, TIN)
ICS.update(cadeado=_ic_cadeado, calendario=_ic_calendario, martelo=_ic_martelo, cifrao=_ic_cifrao)
# ---------------------------------------------------------------- foto impressa em cima da mesa
class Print:
    """foto de verdade como copia de papel pousada na mesa: borda branca, sombra, um giro pequeno e um zoom que nao para.
    foco = (cx, cy) em fracao da foto; cabe em (w, h); recorte = (x0, y0, x1, y1) em fracao, para tirar moldura ou legenda da foto"""
    def __init__(s, arq, dur, x=960, y=470, w=1500, h=780, giro=-1.2, zoom=(1., 1.05), fundo=None, tom_=None, t0=0., borda=16, recorte=None, de=(0, 40), pb=False):
        im = cv2.imread(arq if '/' in arq else acha_midia(arq)); assert im is not None, arq; im = im[..., ::-1]
        if recorte: hh, ww = im.shape[:2]; im = im[int(recorte[1] * hh):int(recorte[3] * hh), int(recorte[0] * ww):int(recorte[2] * ww)]
        k = min(w / im.shape[1], h / im.shape[0]); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        if pb: g_ = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY); im = cv2.merge([cv2.convertScaleAbs(g_, alpha=a_) for a_ in (1.04, .99, .90)])
        if tom_: im = cv2.merge([cv2.convertScaleAbs(im[..., i], alpha=float(tom_[i])) for i in range(3)])
        hh, ww = im.shape[:2]; m = 46; sp = np.zeros((hh + 2 * (m + borda), ww + 2 * (m + borda), 4), np.uint8); sp[m:m + hh + 2 * borda, m:m + ww + 2 * borda] = (246, 242, 232, 255); sp[m + borda:m + borda + hh, m + borda:m + borda + ww, :3] = im
        s.sp = som(sp, 14, 18, .55); s.p = (dur, x, y, giro, zoom, t0, de); s.f = fundo or Mesa(); s.wh = (ww, hh)
    def __call__(s, t):
        dur, x, y, gi, z, t0, de = s.p; o = s.f(t)
        if t < t0: return o
        u = min(1., (t - t0) / .4); e = 1 - (1 - u) ** 3; v = min(1., max(0., t / dur)); zz = z[0] + (z[1] - z[0]) * v
        return cola(np.ascontiguousarray(o), s.sp, x + de[0] * (1 - e), y + de[1] * (1 - e), zz * (1.04 - .04 * e), gi + (1 - e) * 2.5, min(1., u * 2.5))
    def xy(s, fx, fy, t):
        """onde cai na tela um ponto da foto (fracao), para pregar etiqueta"""
        dur, x, y, gi, z, t0, de = s.p; v = min(1., max(0., t / dur)); zz = z[0] + (z[1] - z[0]) * v; a = math.radians(gi); dx, dy = (fx - .5) * s.wh[0] * zz, (fy - .5) * s.wh[1] * zz; return x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a)
class Solta:
    """mais uma foto impressa caindo por cima do que ja esta na mesa (sobreposicao)"""
    def __init__(s, arq, x, y, t0, w=620, h=460, giro=3., t1=99., recorte=None, pb=False, tom_=None):
        p_ = Print(arq, 1., x, y, w, h, giro, (1., 1.), fundo=Solido((0, 0, 0)), recorte=recorte, pb=pb, tom_=tom_); s.sp = p_.sp; s.p = (x, y, t0, t1, giro)
    def __call__(s, im, t):
        x, y, t0, t1, gi = s.p
        if not t0 <= t <= t1: return im
        u = min(1., (t - t0) / .32); e = 1 - (1 - u) ** 3; return cola(np.ascontiguousarray(im), s.sp, x, y - 50 * (1 - e), 1.07 - .07 * e, gi + (1 - e) * 4, min(1., u * 2.5) * min(1., (t1 - t) / .2))
# ---------------------------------------------------------------- alfinete e distancia no mapa, com a letra do video
@functools.lru_cache(200)
def _placa(t, tam=46, co=AMB, sub=''):
    w = int(max(larg(t, tam), larg(sub, tam * .56, FC) if sub else 0)) + 44; h = int(tam * (1.62 + (.78 if sub else 0))); m = 22; s, c = _tela(w + 2 * m, h + 2 * m); redondo(c, m, m, w, h, 8); c.set_source_rgba(*cor('#0e0d0c', .92)); c.fill_preserve(); c.set_source_rgba(*cor(co)); c.set_line_width(3.5); c.stroke(); tx(c, t, m + w / 2, m + tam * .82, tam, '#ffffff')
    if sub: tx(c, sub, m + w / 2, m + tam * 1.72, tam * .56, co, FC)
    return som(_img(s), 6, 7, .4)
class Pin:
    """alfinete preso ao mapa (mapa.ll) ou a qualquer coisa com .xy: bolinha, risco e placa com o nome"""
    def __init__(s, mapa, onde, tx_, dx=120, dy=-90, t0=.3, t1=99., co=AMB, tam=46, sub='', raio=12): lo, la = CID[onde] if isinstance(onde, str) else onde; s.on = (lambda t: mapa.ll(lo, la)) if hasattr(mapa, 'll') else (lambda t: mapa.xy(lo, la, t)); s.sp = _placa(tx_, tam, co, sub) if tx_ else None; s.p = (dx, dy, t0, t1, hexrgb(co), raio)
    def __call__(s, im, t):
        dx, dy, t0, t1, co, ra = s.p
        if not t0 <= t <= t1: return im
        x, y = s.on(t); u = suav((t - t0) / .3); im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy(); q = lambda a, b: (int(a * 16), int(b * 16)); X, Y = x + dx * u, y + dy * u
        if s.sp is not None:
            for w, k in ((9, (14, 13, 12)), (4, co)): cv2.line(im, q(x, y), q(X, Y), k, w, cv2.LINE_AA, 4)
        e = max(.05, pop(t, t0, t1, .25))
        for r, k in ((ra + 4, (14, 13, 12)), (ra, co), (ra * .42, (255, 255, 255))): cv2.circle(im, q(x, y), int(r * e * 16), k, -1, cv2.LINE_AA, 4)
        return cola(im, s.sp, X + (s.sp.shape[1] / 2 - 40) * (1 if dx >= 0 else -1), Y, pop(t, t0 + .12, t1, .18)) if s.sp is not None else im
class Dist:
    """linha tracejada entre dois lugares do mapa, com a distancia escrita no meio"""
    def __init__(s, mapa, a, b, tx_, t0, d=.9, t1=99., co='#ffffff', dy=-58, tam=54): s.p = (mapa, CID[a] if isinstance(a, str) else a, CID[b] if isinstance(b, str) else b, t0, d, t1, hexrgb(co), dy); s.sp = _placa(tx_, tam, AMB) if tx_ else None
    def __call__(s, im, t):
        m_, a, b, t0, d, t1, co, dy = s.p
        if not t0 <= t <= t1: return im
        u = sv(0, 1, (t - t0) / d); xa, ya = m_.ll(*a); xb, yb = m_.ll(*b); L_ = max(1., math.hypot(xb - xa, yb - ya)); n = int(L_ * u / 34); im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy()
        for w, c_ in ((13, (14, 13, 12)), (6, co)):
            for i in range(n + 1): q0, q1 = i * 34 / L_, min((i * 34 + 20) / L_, u); q1 > q0 and cv2.line(im, (int((xa + (xb - xa) * q0) * 8), int((ya + (yb - ya) * q0) * 8)), (int((xa + (xb - xa) * q1) * 8), int((ya + (yb - ya) * q1) * 8)), c_, w, cv2.LINE_AA, 3)
        return cola(im, s.sp, (xa + xb) / 2, (ya + yb) / 2 + dy, pop(t, t0 + d * .6, t1, .2)) if s.sp is not None and t >= t0 + d * .6 else im
# ---------------------------------------------------------------- papeis desenhados (nenhum finge ser documento de verdade)
@functools.lru_cache(8)
def jornal_sp(data='14 DE DEZEMBRO DE 2026', w=760, h=560, sem=3):
    """jornal dobrado, sem nome e sem logotipo: so a mancha de texto"""
    m = 36; s, c = _tela(w + 2 * m, h + 2 * m); _papel(c, m, m, w, h, 3, '#ece6d6', '#a9a08a', 2.); r = np.random.default_rng(sem); cz = '#3a3a3a'
    c.rectangle(m + 30, m + 26, w - 60, 4); c.set_source_rgba(*cor(cz)); c.fill(); redondo(c, m + 150, m + 44, w - 300, 54, 4); c.set_source_rgba(*cor('#2b2b2b')); c.fill(); c.rectangle(m + 30, m + 112, w - 60, 3); c.set_source_rgba(*cor(cz)); c.fill(); tx(c, data, m + w / 2, m + 134, 20, '#4a4a4a', FM)
    c.rectangle(m + 30, m + 152, w - 60, 2); c.fill()
    for i, ww in enumerate((w - 60, w - 200)): redondo(c, m + 30, m + 172 + i * 46, ww, 30, 3); c.set_source_rgba(*cor('#1f1f1f')); c.fill()
    c.rectangle(m + 30, m + 276, 300, 220); c.set_source_rgba(*cor('#b9b3a3')); c.fill(); c.set_source_rgba(*cor('#6b6b6b', .8)); c.set_line_width(5)
    for col, (x0, x1, y0) in enumerate(((m + 350, m + 530, m + 280), (m + 550, m + w - 30, m + 280))):
        for i in range(14): yy = y0 + i * 16; c.move_to(x0, yy); c.line_to(x1 - (r.uniform(20, 80) if i % 5 == 4 else 0), yy)
    c.stroke(); c.set_source_rgba(0, 0, 0, .10); c.rectangle(m, m + h / 2 - 2, w, 4); c.fill(); return som(_img(s), 12, 14, .5)
@functools.lru_cache(8)
def telegrama_sp(titulo='TELEGRAMA', sub='HAVANA, OUTUBRO DE 1962', w=640, h=420, sem=1):
    m = 34; s, c = _tela(w + 2 * m, h + 2 * m); _papel(c, m, m, w, h, 3, '#efe3c2', '#b3a37a', 2.); r = np.random.default_rng(sem); tx(c, titulo, m + 34, m + 46, 40, '#3b2f1c', FM, ali=-1); tx(c, sub, m + w - 34, m + 48, 22, '#5c4a2c', FM, ali=1); c.rectangle(m + 30, m + 78, w - 60, 3); c.set_source_rgba(*cor('#3b2f1c')); c.fill()
    c.set_source_rgba(*cor('#3b2f1c', .75)); c.set_line_width(6); c.set_dash([r.uniform(30, 60), 12])
    for i in range(9): c.set_dash([float(r.uniform(26, 70)), 12., float(r.uniform(40, 90)), 12.]); yy = m + 116 + i * 31; c.move_to(m + 34, yy); c.line_to(m + w - 34 - (r.uniform(60, 240) if i in (3, 8) else 0), yy); c.stroke()
    c.set_dash([]); return som(_img(s), 10, 12, .45)
def copia(t0, ta, tb, t1=99., esq='CONSTITUIÇÃO DE CUBA', dir_='TEXTO ESCRITO EM WASHINGTON', n=7):
    """duas folhas: as linhas da direita vao sendo copiadas na da esquerda, entre ta e tb"""
    def f(c, t):
        k = sv(t0, t0 + .4, t) * (1 - sv(t1 - .3, t1, t))
        if k <= 0: return
        def d():
            u = lp(ta, tb, t)
            for i, (x, tit_, co) in enumerate(((250, esq, CUB), (1050, dir_, EUA))):
                w, h, y = 620, 600, 190; c.save(); c.translate(x + w / 2, y + h / 2); c.rotate(math.radians(-1.5 if i == 0 else 1.2)); c.translate(-w / 2, -h / 2); c.set_source_rgba(0, 0, 0, .28); redondo(c, 8, 14, w, h, 4); c.fill(); _papel(c, 0, 0, w, h, 4, '#f4ecd8', '#a8997a'); c.rectangle(0, 0, w, 14); c.set_source_rgba(*cor(co)); c.fill()
                tx(c, tit_, w / 2, 70, cabe(tit_, 44, w - 60, FV), '#2a2118', FV); c.rectangle(60, 110, w - 120, 2); c.set_source_rgba(*cor('#2a2118', .6)); c.fill()
                for j in range(n):
                    yy = 160 + j * 56; cheio = 1. if i == 1 else min(1., max(0., u * n - j))
                    if cheio <= 0: continue
                    novo = i == 0 and u * n - j < 1.6; c.set_source_rgba(*cor(AMB if novo else '#2a2118', .9 if novo else .72)); c.set_line_width(9); c.set_line_cap(C.LINE_CAP_ROUND); c.move_to(60, yy); c.line_to(60 + (w - 120 - (90 if j % 3 == 2 else 0)) * cheio, yy); c.stroke()
                c.restore()
            if 0 < u: seta(c, 1030, 500, 900, 500, AMB, 14, min(1., u * 4))
        _grupo(c, k, d, 30)
    return f
def moedas(t0, x=960, y=560, n=5, t1=99.):
    """pilha de moedas de ouro caindo uma em cima da outra"""
    def f(c, t):
        if t < t0 or t > t1: return
        for i in range(n):
            ti = t0 + i * .16
            if t < ti: break
            u = min(1., (t - ti) / .2); e = 1 - (1 - u) ** 2; yy = y - i * 26 - (1 - e) * 220; c.save(); c.translate(x + (i % 2) * 8 - 4, yy); c.scale(1, .34)
            for dy_, co in ((16 / .34 * .34, '#8a5d06'), (0, '#f2c230')): c.arc(0, dy_ * 2.2, 96, 0, TAU); c.set_source_rgba(*cor(co, min(1., u * 2))); c.fill_preserve(); c.set_source_rgba(*cor('#4a3204', min(1., u * 2))); c.set_line_width(7); c.stroke()
            c.arc(0, 0, 70, 0, TAU); c.set_source_rgba(*cor('#fff0a8', .55 * min(1., u * 2))); c.set_line_width(6); c.stroke(); c.restore()
    return f
def rosca(frac, t0=0., x=960, y=500, R=250, co=CUB, t1=99., esp=92, rot=''):
    """rosca: frac(t) da volta pintada; o resto fica cinza"""
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            fr = frac(t) if callable(frac) else frac; c.set_line_width(esp); c.arc(x, y, R, 0, TAU); c.set_source_rgba(1, 1, 1, .16); c.stroke(); c.arc(x, y, R, -math.pi / 2, -math.pi / 2 + TAU * max(.002, fr)); c.set_source_rgba(*cor(co)); c.stroke()
            c.set_line_width(4); c.set_source_rgba(*cor('#0e0d0c')); c.arc(x, y, R + esp / 2, 0, TAU); c.stroke(); c.arc(x, y, R - esp / 2, 0, TAU); c.stroke()
            if rot: tx(c, rot, x, y + 2, cabe(rot, 150, 2 * R - esp - 40), '#ffffff', contorno='#0e0d0c', w=12)
        _grupo(c, k, d, 24)
    return f
def dias(d0, d1, cheio, t0=0., y=640, x0=200, x1=1720, mes='OUTUBRO DE 1962', t1=99.):
    """fila de dias do mes: cheio(t) = quantos dias ja passaram (pode ser quebrado)"""
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            n = d1 - d0 + 1; w = (x1 - x0) / n; q = cheio(t); redondo(c, x0 - 30, y - 150, x1 - x0 + 60, 250, 14); c.set_source_rgba(*cor('#0e0d0c', .86)); c.fill(); tx(c, mes, x0, y - 104, 50, AMB, ali=-1)
            for i in range(n):
                x = x0 + i * w; a = min(1., max(0., q - i)); redondo(c, x + 6, y - 50, w - 12, 100, 8); c.set_source_rgba(*cor(AMB, a)) if a > 0 else c.set_source_rgba(1, 1, 1, .08); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .3); c.set_line_width(2); c.stroke(); tx(c, str(d0 + i), x + w / 2, y + 1, 50, TIN if a > .5 else '#b9b3a3')
        _grupo(c, k, d, 24)
    return f
def ficha_pais(nome, co, linhas, t0=0., x=1010, y=190, w=820, t1=99., tam=44):
    """ficha de um pais: nome na faixa e linhas 'rotulo: texto' que entram na hora. linhas = [(quando, 'ROTULO', 'texto', cor do texto ou None)]"""
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            hs = []
            for (_, rot, txt, *_r) in linhas: hs.append(len(quebra_txt(txt, tam, w - 80)) * tam * 1.3 + 74)
            h = 118 + sum(hs) + 22; _papel(c, x, y, w, h, 12); c.save(); redondo(c, x, y, w, h, 12); c.clip(); c.rectangle(x, y, w, 104); c.set_source_rgba(*cor(co)); c.fill(); c.restore(); tx(c, nome, x + 40, y + 54, cabe(nome, 72, w - 80), '#ffffff', ali=-1); yy = y + 118
            for (ti, rot, txt, *r_), hh in zip(linhas, hs):
                a = sv(ti, ti + .25, t)
                if a > 0:
                    tx(c, rot, x + 40, yy + 26 + (1 - a) * 12, 30, '#6a6252', FM, ali=-1, a=a)
                    for j, l in enumerate(quebra_txt(txt, tam, w - 80)): tx(c, l, x + 40, yy + 70 + j * tam * 1.3 + (1 - a) * 12, tam, (r_[0] if r_ and r_[0] else TIN), FC, ali=-1, a=a)
                yy += hh
        _grupo(c, k, d, 30)
    return f
def seta_sobe(t0, x=560, y0=800, y1=260, w=120, co=CUB, t1=99.):
    """seta larga que sobe (sem eixo, sem numero inventado)"""
    def f(c, t):
        if t < t0 or t > t1: return
        u = 1 - (1 - lp(t0, t0 + .9, t)) ** 3; yt = y0 + (y1 - y0) * u; a = min(1., (t - t0) / .15) * min(1., (t1 - t) / .2)
        c.move_to(x - w / 2, y0); c.line_to(x - w / 2, yt + w * .9); c.line_to(x - w * 1.1, yt + w * .9); c.line_to(x, yt); c.line_to(x + w * 1.1, yt + w * .9); c.line_to(x + w / 2, yt + w * .9); c.line_to(x + w / 2, y0); c.close_path(); c.set_source_rgba(*cor(co, a)); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c', a)); c.set_line_width(7); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
    return f
def elo(t0, xa, xb, y, t1=99., co=AMB):
    """corrente desenhada entre duas fichas"""
    def f(c, t):
        if t < t0 or t > t1: return
        u = lp(t0, t0 + .5, t); n = max(1, int((xb - xa) / 62)); c.set_line_width(13); c.set_line_cap(C.LINE_CAP_ROUND)
        for i in range(n):
            if i / n > u: break
            x = xa + (i + .5) * (xb - xa) / n; c.save(); c.translate(x, y); c.scale(1, .55 if i % 2 else 1); c.arc(0, 0, 34, 0, TAU); c.restore(); c.set_source_rgba(*cor('#0e0d0c')); c.set_line_width(19); c.stroke_preserve(); c.set_source_rgba(*cor(co)); c.set_line_width(10); c.stroke()
    return f
