"""Extensao do motor anime para os videos de janeiro/2027 (bichos e Carnaval):
personagens novos, bichos (soldadinho, rolinha, micos, tatu-bola, rato), objetos (livro de 1648, mapa do Brasil,
notas de canto, carimbo, jaula, galho, lua com rosto, confete), cenarios novos e a CenaB (CenaA + isso tudo)."""
import math
import random

import cairocffi as cairo

import anime as A
import anime_fundos as AF
from anime import rgb, set_cor, forma, elipse, gradiente_v, brilho_radial, suave, ease_back, lerp, sombra_de, luz_de, TINTA

W, H = 1920, 1080

# ------------------------------------------------------------------ personagens novos
A.TIPOS.update({
    "marcgrave": dict(pele="#f0cdb0", cabelo="#7a5532", estilo="romano", olhos="#4a6a8a", roupa="casaca", cor="#2b2b33",
                      colete="#e8e0cc", barba="bigode", cor_barba="#7a5532", chapeu="aba", cor_tag="#7a7a8a"),
    "schreber": dict(pele="#f2d0b4", cabelo="#efefef", estilo="rabo", olhos="#3a5a7a", roupa="casaca", cor="#4a3a5e",
                     colete="#e8dcc0", cor_tag="#8a7aa8"),
    "biologo": dict(pele="#c98f62", cabelo="#2a1d16", estilo="romano", olhos="#3a2418", roupa="moderno", cor="#7d8f58",
                    calca="#5a4a3a", chapeu="bone", cor_chapeu="#5f7a3a", barba="bigode", cor_barba="#2a1d16", cor_tag="#8aa060"),
    "biologo2": dict(pele="#e6b48c", cabelo="#5a3a22", estilo="recuado", olhos="#3a5a2a", roupa="moderno", cor="#c9a46c",
                     calca="#4a5a6a", cor_tag="#c9a46c"),
    "pesquisadora": dict(pele="#efc4a0", cabelo="#4a2f1e", estilo="rabo", olhos="#4a3020", roupa="moderno", cor="#e8dfc8",
                         calca="#3f5a7a", mulher=True, chapeu="safari", cor_tag="#e8a8c0"),
    "pesquisadora2": dict(pele="#d9a07a", cabelo="#1f1612", estilo="tranca", olhos="#3a2318", roupa="moderno", cor="#9ab0c8",
                          calca="#4a3a30", mulher=True, cor_tag="#9ab0c8"),
    "biologa": dict(pele="#e9b48c", cabelo="#6a3a22", estilo="rabo", olhos="#2f6a4a", roupa="moderno", cor="#c8b07a",
                    calca="#5a4a3a", mulher=True, chapeu="safari", cor_chapeu="#b89a62", cor_tag="#e0a060"),
    "caicara": dict(pele="#b77a4e", cabelo="#1f1612", estilo="romano", olhos="#3a2318", roupa="moderno", cor="#3d7fb8",
                    calca="#d9c9a8", chapeu="palha", barba="bigode", cor_barba="#1f1612", cor_tag="#3d7fb8"),
    "torcedor": dict(pele="#d9a275", cabelo="#2a1d16", estilo="espetado", olhos="#4a2f1f", roupa="moderno", cor="#ffd23a",
                     calca="#1f5aa8", jovem=True, cor_tag="#ffd23a"),
    "ornitologo": dict(pele="#e2b28a", cabelo="#3a2a1f", estilo="romano", olhos="#3a4a2a", roupa="moderno", cor="#6a7f8f",
                       calca="#4a4034", chapeu="safari", cor_chapeu="#a89060", barba="curta_cheia", cor_barba="#3a2a1f", cor_tag="#7a9aaa"),
    "cientista_a": dict(pele="#f0c6a0", cabelo="#3a2a22", estilo="longo", olhos="#4a3020", roupa="moderno", cor="#f6f6f2",
                        calca="#3a4a6a", mulher=True, cor_tag="#e090b0"),
    "cientista_b": dict(pele="#e2b28a", cabelo="#d9d9d9", estilo="calvo", olhos="#3a3a44", roupa="moderno", cor="#f6f6f2",
                        calca="#4a4a52", barba="curta_cheia", cor_barba="#e0e0e0", idoso=True, cor_tag="#a0a0b0"),
    "candango": dict(pele="#a8693f", cabelo="#2a1d16", estilo="romano", olhos="#3a2318", roupa="moderno", cor="#5a7090",
                     calca="#6a5a44", chapeu="bone", cor_chapeu="#c9b27a", barba="bigode", cor_barba="#2a1d16", cor_tag="#8aa0c0"),
    "tecnico": dict(pele="#c98f62", cabelo="#2a1d16", estilo="romano", olhos="#3a2418", roupa="moderno", cor="#2f8f6f",
                    calca="#2a3a4a", cor_tag="#2f8f6f"),
    # Carnaval
    "foliao": dict(pele="#d9a275", cabelo="#2a1d16", estilo="espetado", olhos="#4a2f1f", roupa="moderno", cor="#ff4d8d",
                   calca="#2a5ab8", jovem=True, cor_tag="#ff4d8d"),
    "folia": dict(pele="#b98058", cabelo="#1f1612", estilo="longo", olhos="#3a2318", roupa="moderna_vestido", cor="#ffd23a",
                  mulher=True, cor_tag="#ffd23a"),
    "chefe": dict(pele="#efc49d", cabelo="#4a3a2a", estilo="recuado", olhos="#3a3a44", roupa="moderno", cor="#2b3346",
                  calca="#2b3346", barba="bigode", cor_barba="#4a3a2a", cor_tag="#5a6a8a"),
    "bispo": dict(pele="#d9a87e", cabelo="#ededed", estilo="calvo", barba="longa", cor_barba="#f0f0f0", olhos="#3a3022",
                  roupa="manto", cor="#7a1f2a", manto="#efe2c0", idoso=True, cor_tag="#a03a4a"),
})


# ------------------------------------------------------------------ utilidades
def _olho(ctx, x, y, r, iris="#1a1416", lw=2.0, fecha=0.0, pupila=None):
    if fecha > 0.85:
        ctx.set_source_rgba(*TINTA, 1)
        ctx.set_line_width(lw)
        ctx.move_to(x - r, y)
        ctx.curve_to(x - r * 0.3, y + r * 0.5, x + r * 0.3, y + r * 0.5, x + r, y)
        ctx.stroke()
        return
    ry = max(0.05, r * (1 - fecha))
    forma(ctx, lambda: elipse(ctx, x, y, r, ry), iris, lw=lw)
    if pupila:
        set_cor(ctx, pupila)
        elipse(ctx, x + r * 0.08, y + ry * 0.05, r * 0.48, ry * 0.52)
        ctx.fill()
    set_cor(ctx, "#ffffff")
    elipse(ctx, x - r * 0.32, y - ry * 0.38, r * 0.34, ry * 0.34)
    ctx.fill()
    set_cor(ctx, "#ffffff", 0.85)
    elipse(ctx, x + r * 0.30, y + ry * 0.34, r * 0.15, ry * 0.15)
    ctx.fill()


def _piscada(t, sem):
    try:
        return A.piscada(t, sem)
    except Exception:
        return 0.0


def _poly(ctx, pts, fechar=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if fechar:
        ctx.close_path()


def _desat(c, k=0.6, escurece=0.0):
    r, g, b, a = rgb(c)
    m = (r + g + b) / 3
    r, g, b = r + (m - r) * k, g + (m - g) * k, b + (m - b) * k
    return (r * (1 - escurece), g * (1 - escurece), b * (1 - escurece), a)


# ------------------------------------------------------------------ BICHOS (desenhados virados pra direita, (0,0) = chao)
def b_soldadinho(ctx, t, acao, lw, sem=1, cores=None):
    c = {"corpo": "#f7f5ef", "asa": "#1c1a20", "crista": "#e8262b", "bico": "#2a2420", "perna": "#3a3036"}
    c.update(cores or {})
    bob = math.sin(t * 3.1 + sem) * 1.6
    pulo = 0.0
    if acao == "pular":
        ph = (t * 1.6 + sem * 0.3) % 1.0
        pulo = -abs(math.sin(ph * math.pi)) * 26 if ph < 0.45 else 0.0
    voo = acao == "voar"
    inc = math.sin(t * 0.9 + sem) * 0.08 + (0.25 if math.sin(t * 0.43 + sem * 2) > 0.85 else 0.0)
    ctx.save()
    ctx.translate(0, pulo + bob * 0.3)
    if not voo:
        ctx.set_source_rgba(*TINTA, 1)
        ctx.set_line_width(lw * 1.1)
        for dx in (-4, 7):
            ctx.move_to(dx, -18)
            ctx.line_to(dx + 1, 0)
            ctx.move_to(dx + 1, 0)
            ctx.line_to(dx + 7, 1)
        ctx.stroke()
    # cauda
    forma(ctx, lambda: _poly(ctx, [(-18, -36), (-50, -28), (-48, -20), (-16, -26)]), c["asa"], lw=lw)
    # corpo
    forma(ctx, lambda: elipse(ctx, 0, -36 + bob * 0.2, 27, 21, -0.15), c["corpo"],
          sombra=lambda: elipse(ctx, -2, -24, 27, 12), lw=lw)
    # asa (bate no voo)
    ang = math.sin(t * 22) * 0.9 if voo else 0.05 * math.sin(t * 2 + sem)
    ctx.save()
    ctx.translate(-4, -42)
    ctx.rotate(-ang)
    forma(ctx, lambda: (ctx.move_to(10, -4), ctx.curve_to(-6, -14, -30, -8, -36, 8), ctx.curve_to(-20, 12, 0, 10, 10, -4)),
          c["asa"], brilho=lambda: elipse(ctx, -10, -6, 12, 3), cor_brilho="#3a3844", lw=lw)
    ctx.restore()
    # cabeca
    ctx.save()
    ctx.translate(18, -60 + bob * 0.3)
    ctx.rotate(inc)
    forma(ctx, lambda: ctx.arc(0, 0, 15, 0, 2 * math.pi), c["corpo"], sombra=lambda: elipse(ctx, -4, 8, 14, 6), lw=lw)
    # crista vermelha da testa pela nuca descendo pras costas
    forma(ctx, lambda: (ctx.move_to(12, -9), ctx.curve_to(6, -24, -14, -22, -20, -8), ctx.curve_to(-26, 6, -34, 16, -36, 24),
                        ctx.curve_to(-26, 14, -16, 2, -6, -4), ctx.curve_to(0, -8, 6, -8, 12, -9)), c["crista"],
          brilho=lambda: elipse(ctx, -2, -16, 8, 3), cor_brilho="#ff7a6a", lw=lw)
    forma(ctx, lambda: _poly(ctx, [(13, -3), (25, 1), (13, 5)]), c["bico"], lw=lw * 0.8)
    _olho(ctx, 6, -1, 4.6, "#141016", lw * 0.6, _piscada(t, sem + 3))
    ctx.restore()
    ctx.restore()


def b_rolinha(ctx, t, acao, lw, sem=2, cores=None, sem_piscar=False):
    c = {"corpo": "#c9774a", "cabeca": "#d58a5a", "asa": "#b0603a", "mancha": "#1f3f8f", "cauda": "#8a4a2e",
         "iris": "#8fd0ff", "bico": "#3a2a26", "perna": "#e07a8a"}
    c.update(cores or {})
    anda = acao == "andar"
    ciclo = (t * 2.4) % 1.0
    bob = -6 * math.sin(ciclo * 2 * math.pi) if anda else 2.2 * math.sin(t * 1.3 + sem)
    ctx.set_source_rgba(*TINTA, 1)
    ctx.set_line_width(lw * 1.1)
    for k, dx in enumerate((-5, 8)):
        pas = 6 * math.sin((ciclo + k * 0.5) * 2 * math.pi) if anda else 0
        set_cor(ctx, c["perna"])
        ctx.move_to(dx, -16)
        ctx.line_to(dx + pas, 0)
        ctx.stroke()
    forma(ctx, lambda: _poly(ctx, [(-24, -36), (-62, -30), (-60, -22), (-22, -24)]), c["cauda"], lw=lw)
    forma(ctx, lambda: elipse(ctx, 0, -32, 34, 22, -0.08), c["corpo"],
          sombra=lambda: elipse(ctx, -2, -18, 34, 11), brilho=lambda: elipse(ctx, 8, -46, 14, 4), cor_brilho=luz_de(c["corpo"], 0.3), lw=lw)
    forma(ctx, lambda: (ctx.move_to(14, -40), ctx.curve_to(-4, -50, -32, -44, -40, -26), ctx.curve_to(-20, -20, 4, -22, 14, -40)),
          c["asa"], lw=lw)
    for mx, my in ((-6, -38), (-16, -33), (-24, -29), (-12, -27)):
        forma(ctx, lambda mx=mx, my=my: elipse(ctx, mx, my, 3.4, 2.4), c["mancha"], lw=lw * 0.5)
    hx = 28 + (5 * math.sin(ciclo * 2 * math.pi) if anda else 0)
    ctx.save()
    ctx.translate(hx, -56 + bob * 0.25)
    forma(ctx, lambda: ctx.arc(0, 0, 15, 0, 2 * math.pi), c["cabeca"], sombra=lambda: elipse(ctx, -5, 8, 13, 6), lw=lw)
    forma(ctx, lambda: _poly(ctx, [(13, -1), (24, 2), (13, 5)]), c["bico"], lw=lw * 0.8)
    fecha = 0.0 if sem_piscar else _piscada(t, sem + 5)
    _olho(ctx, 5, -2, 6.0, c["iris"], lw * 0.6, fecha, pupila="#141016")
    ctx.restore()


def _primata(ctx, t, lw, sem, c, juba=False, sentado=True, olhar=0.0, segura=None):
    """macaco sentado (mico-leao ou macaco-prego). (0,0) = onde ele senta."""
    sway = math.sin(t * 1.1 + sem) * 0.18
    resp = 1 + 0.02 * math.sin(t * 2.2 + sem)
    # cauda atras
    def cauda():
        ctx.move_to(-20, -18)
        ctx.curve_to(-60, -10, -70 + sway * 40, 40, -40 + sway * 60, 90)
        ctx.curve_to(-30 + sway * 60, 104, -18 + sway * 50, 100, -26 + sway * 50, 84)
        ctx.curve_to(-48 + sway * 40, 40, -42, 0, -16, -8)
        ctx.close_path()
    forma(ctx, cauda, c["cauda"], lw=lw)
    # pernas dobradas
    for dx in (-14, 16):
        forma(ctx, lambda dx=dx: elipse(ctx, dx, -10, 16, 11), c["perna"], sombra=lambda dx=dx: elipse(ctx, dx, -4, 16, 6), lw=lw)
    # corpo
    ctx.save()
    ctx.scale(1, resp)
    forma(ctx, lambda: (ctx.move_to(-26, -6), ctx.curve_to(-34, -50, -20, -86, 0, -88), ctx.curve_to(22, -86, 34, -50, 26, -6),
                        ctx.close_path()), c["corpo"], sombra=lambda: ctx.rectangle(-40, -40, 80, 40),
          brilho=lambda: elipse(ctx, 6, -70, 12, 6), cor_brilho=luz_de(c["corpo"], 0.3), lw=lw)
    ctx.restore()
    # bracos
    for k, dx in enumerate((-18, 18)):
        ang = 0.25 * math.sin(t * 1.5 + sem + k)
        ctx.save()
        ctx.translate(dx, -70)
        ctx.rotate((0.2 if dx > 0 else -0.2) + ang * 0.3)
        forma(ctx, lambda: (ctx.move_to(-7, 0), ctx.curve_to(-9, 24, -6, 46, 0, 58), ctx.curve_to(6, 46, 9, 24, 7, 0), ctx.close_path()),
              c["braco"], lw=lw)
        forma(ctx, lambda: elipse(ctx, 0, 60, 7, 6), c["mao"], lw=lw * 0.8)
        ctx.restore()
    if segura == "fruta":
        forma(ctx, lambda: ctx.arc(22, -16, 9, 0, 2 * math.pi), "#ff8a2a", brilho=lambda: elipse(ctx, 19, -19, 3, 2), cor_brilho="#ffd08a", lw=lw)
    # cabeca
    ctx.save()
    ctx.translate(6, -108)
    ctx.rotate(0.10 * math.sin(t * 0.7 + sem) + olhar)
    if juba:
        def juba_p():
            n = 22
            for i in range(n + 1):
                a = i / n * 2 * math.pi
                r = 46 if i % 2 == 0 else 36
                r += 3 * math.sin(t * 2 + i)
                x, y = math.cos(a) * r, math.sin(a) * r * 0.95
                (ctx.move_to if i == 0 else ctx.line_to)(x, y)
            ctx.close_path()
        forma(ctx, juba_p, c["juba"], lw=lw)
    forma(ctx, lambda: ctx.arc(0, 0, 30, 0, 2 * math.pi), c["cabeca"], sombra=lambda: elipse(ctx, -8, 14, 26, 12), lw=lw)
    if c.get("topete"):
        forma(ctx, lambda: (ctx.move_to(-24, -12), ctx.curve_to(-20, -34, 20, -36, 26, -12), ctx.curve_to(10, -20, -10, -20, -24, -12)),
              c["topete"], lw=lw)
    # orelhas
    for ox in (-28, 26):
        forma(ctx, lambda ox=ox: elipse(ctx, ox, -2, 7, 9), c["orelha"], lw=lw * 0.8)
    # rosto
    forma(ctx, lambda: elipse(ctx, 6, 6, 21, 20), c["rosto"], lw=lw * 0.9)
    forma(ctx, lambda: elipse(ctx, 10, 18, 11, 7), luz_de(c["rosto"], 0.18), lw=lw * 0.6)
    fecha = _piscada(t, sem + 7)
    _olho(ctx, -2, 2, 7.5, "#2a1810", lw * 0.6, fecha, pupila="#0e0a0c")
    _olho(ctx, 17, 2, 7.0, "#2a1810", lw * 0.6, fecha, pupila="#0e0a0c")
    ctx.set_source_rgba(*TINTA, 1)
    ctx.set_line_width(lw * 0.6)
    ctx.move_to(5, 24)
    ctx.curve_to(8, 27, 13, 27, 16, 24)
    ctx.stroke()
    ctx.restore()


def b_mico(ctx, t, acao, lw, sem=3, cores=None):
    c = {"corpo": "#f0a42c", "perna": "#e6952a", "cauda": "#1f1612", "braco": "#1f1612", "mao": "#2a1e18", "juba": "#1f1612",
         "cabeca": "#3a2a20", "orelha": "#3a2a20", "rosto": "#5a4234"}
    c.update(cores or {})
    _primata(ctx, t, lw, sem, c, juba=True)


def b_macaco_galego(ctx, t, acao, lw, sem=4, cores=None):
    c = {"corpo": "#efc56e", "perna": "#e8b95e", "cauda": "#e2b25a", "braco": "#e8bc62", "mao": "#c9946a", "juba": "#efc56e",
         "cabeca": "#f2cf82", "topete": "#f8e4ae", "orelha": "#d9a07c", "rosto": "#dba27e"}
    c.update(cores or {})
    _primata(ctx, t, lw, sem, c, juba=False, segura="fruta" if acao == "fruta" else None)


def b_tatu(ctx, t, acao, lw, sem=5, k=0.0, cores=None):
    """tatu-bola: k=0 andando, k=1 fechado em bola."""
    c = {"casco": "#b48a58", "faixa": "#8a6438", "pele": "#d8b48a", "escudo": "#a07a4a"}
    c.update(cores or {})
    k = max(0.0, min(1.0, k))
    anda = acao == "andar" and k < 0.05
    ciclo = (t * 3.0) % 1.0
    r = 40.0
    cy = lerp(-36, -r, k)
    rx = lerp(62, r, k)
    ry_top = lerp(38, r, k)
    base = lerp(-12, -r + r, k)            # base reta do casco -> fundo do circulo
    # patas e cabeca encolhendo
    s_ext = max(0.0, 1 - k * 1.6)
    if s_ext > 0:
        for i, dx in enumerate((-36, -14, 18, 40)):
            pas = 5 * math.sin((ciclo + i * 0.25) * 2 * math.pi) if anda else 0
            forma(ctx, lambda dx=dx, pas=pas: elipse(ctx, dx * (0.6 + 0.4 * s_ext) + pas, -8 * s_ext, 8 * s_ext, 9 * s_ext), c["pele"], lw=lw * 0.8)
        # cauda curta com escudo
        forma(ctx, lambda: (ctx.move_to(-rx + 6, -22), ctx.curve_to(-rx - 14 * s_ext, -24, -rx - 22 * s_ext, -14, -rx - 18 * s_ext, -10),
                            ctx.curve_to(-rx - 8 * s_ext, -12, -rx + 2, -14, -rx + 6, -16), ctx.close_path()), c["escudo"], lw=lw * 0.8)
        # cabeca
        ctx.save()
        hb = math.sin(t * 2 + sem) * 1.5
        ctx.translate(rx - 6 + 20 * s_ext, -22 + hb)
        ctx.scale(max(0.2, s_ext), max(0.2, s_ext))
        forma(ctx, lambda: (ctx.move_to(-10, -12), ctx.curve_to(10, -20, 30, -8, 34, 4), ctx.curve_to(24, 8, 4, 10, -10, 6), ctx.close_path()),
              c["pele"], lw=lw)
        forma(ctx, lambda: (ctx.move_to(-8, -12), ctx.curve_to(6, -20, 22, -14, 26, -6), ctx.curve_to(12, -10, 0, -8, -8, -6), ctx.close_path()),
              c["escudo"], lw=lw * 0.8)
        forma(ctx, lambda: elipse(ctx, -6, -18, 6, 9, -0.4), c["pele"], lw=lw * 0.8)
        _olho(ctx, 10, -4, 3.6, "#1a1214", lw * 0.5, _piscada(t, sem + 9))
        ctx.restore()
    # casco (morfa de cupula para bola)
    ctx.save()
    if acao == "rolar":
        ctx.translate(0, cy)
        ctx.rotate(t * 5.0)
        ctx.translate(0, -cy)

    def casco():
        ctx.save()
        ctx.translate(0, cy)
        ctx.scale(rx, ry_top)
        ctx.arc(0, 0, 1, math.pi, 2 * math.pi)
        ctx.restore()
        ry_bot = lerp(cy - base if cy - base > 0 else 0.0, r, k) if k > 0 else 0.0
        if k > 0:
            ctx.save()
            ctx.translate(0, cy)
            ctx.scale(rx, max(0.01, -cy * 0 + ry_bot if ry_bot > 0 else 0.01))
            ctx.arc(0, 0, 1, 0, math.pi)
            ctx.restore()
        else:
            ctx.line_to(-rx, base)
            ctx.line_to(rx, base)
            ctx.close_path()
    forma(ctx, casco, c["casco"], sombra=lambda: ctx.rectangle(-rx, cy + 4, 2 * rx, 2 * r),
          brilho=lambda: elipse(ctx, -rx * 0.3, cy - ry_top * 0.7, rx * 0.35, 5), cor_brilho=luz_de(c["casco"], 0.35), lw=lw)
    # faixas moveis (3) e padrao de placas
    ctx.save()
    casco()
    ctx.clip()
    set_cor(ctx, c["faixa"])
    ctx.set_line_width(lw * 1.2)
    for dx in (-12, 0, 12):
        ctx.move_to(dx * rx / 40, cy - ry_top - 5)
        ctx.line_to(dx * rx / 40 * 0.8, cy + r)
    ctx.stroke()
    ctx.set_source_rgba(0.42, 0.30, 0.16, 0.5)
    ctx.set_line_width(lw * 0.5)
    rnd = random.Random(sem)
    for i in range(26):
        x = rnd.uniform(-rx, rx)
        y = rnd.uniform(cy - ry_top, cy + r)
        ctx.new_sub_path()
        ctx.arc(x, y, 4.5, 0, 2 * math.pi)
    ctx.stroke()
    ctx.restore()
    if k > 0.6:   # escudos da cabeca e da cauda fechando a bola
        a = (k - 0.6) / 0.4
        forma(ctx, lambda: (ctx.move_to(r * 0.55, cy + r * 0.15), ctx.curve_to(r * 0.95, cy + r * 0.35, r * 0.9, cy + r * 0.8, r * 0.45, cy + r * 0.85),
                            ctx.curve_to(r * 0.25, cy + r * 0.6, r * 0.35, cy + r * 0.3, r * 0.55, cy + r * 0.15)), c["escudo"], lw=lw * 0.9)
        set_cor(ctx, "#000000", 0.0 * a)
    ctx.restore()


def b_rato(ctx, t, acao, lw, sem=6, cores=None):
    c = {"corpo": "#4a3426", "ponta": "#e08a3a", "barriga": "#7a5a44", "orelha": "#6a4436", "nariz": "#d98a8a"}
    c.update(cores or {})
    anda = acao == "andar"
    ciclo = (t * 4) % 1.0
    tw = math.sin(t * 9 + sem) * 1.2
    forma(ctx, lambda: (ctx.move_to(-22, -14), ctx.curve_to(-40, -16, -52, -8, -58, -4), ctx.curve_to(-50, -2, -38, -6, -22, -8),
                        ctx.close_path()), c["corpo"], lw=lw * 0.9)
    forma(ctx, lambda: elipse(ctx, -56, -4, 4, 3), c["ponta"], lw=lw * 0.5)
    for i, dx in enumerate((-14, 12)):
        pas = 4 * math.sin((ciclo + i * 0.5) * 2 * math.pi) if anda else 0
        forma(ctx, lambda dx=dx, pas=pas: elipse(ctx, dx + pas, -3, 6, 4), c["barriga"], lw=lw * 0.7)
    forma(ctx, lambda: elipse(ctx, 0, -17, 28, 16), c["corpo"], sombra=lambda: elipse(ctx, 0, -6, 28, 7), lw=lw)
    rnd = random.Random(sem)
    ctx.set_line_width(lw * 0.6)
    set_cor(ctx, c["ponta"], 0.85)
    for i in range(18):
        x = rnd.uniform(-22, 18)
        y = rnd.uniform(-30, -16)
        ctx.move_to(x, y)
        ctx.line_to(x - 3, y - 3)
    ctx.stroke()
    ctx.save()
    ctx.translate(22, -20)
    forma(ctx, lambda: (ctx.move_to(-10, -10), ctx.curve_to(4, -14, 16, -6, 20, 2), ctx.curve_to(10, 8, -4, 8, -10, 6), ctx.close_path()),
          c["corpo"], lw=lw)
    forma(ctx, lambda: elipse(ctx, -2, -12, 6, 7), c["orelha"], lw=lw * 0.7)
    forma(ctx, lambda: ctx.arc(20, 2, 2.6, 0, 2 * math.pi), c["nariz"], lw=lw * 0.5)
    _olho(ctx, 6, -2, 3.2, "#0e0a0c", lw * 0.5, _piscada(t, sem + 11))
    ctx.set_source_rgba(*TINTA, 0.7)
    ctx.set_line_width(lw * 0.3)
    for dy in (-2, 2, 5):
        ctx.move_to(19, 2)
        ctx.line_to(32, dy + tw)
    ctx.stroke()
    ctx.restore()


BICHOS = {"soldadinho": b_soldadinho, "rolinha": b_rolinha, "mico": b_mico, "galego": b_macaco_galego, "tatu": b_tatu,
          "rato": b_rato}


def desenhar_bicho(ctx, o, t):
    esp = o["bicho"]
    x, y, s = o.get("x", 960), o.get("y", 900), o.get("escala", 1.0)
    f = o.get("olha", 1)
    t0 = o.get("t", 0.0) or 0.0
    # deslocamento (andar de x0 ate x1 entre t_ini e t_fim)
    if "x1" in o:
        ti, tf = o.get("t_ini", t0), o.get("t_fim", t0 + 2.0)
        u = suave((t - ti) / max(0.05, tf - ti))
        x = lerp(o.get("x0", x), o["x1"], u)
        y = lerp(o.get("y0", y), o.get("y1", y), u)
    if o.get("acao") == "voar" and "x1" not in o:
        y -= (t - t0) * 120
        x += (t - t0) * 160 * f
    entra = o.get("entra")
    kin = 1.0
    if entra == "pop":
        kin = ease_back(min(1.0, max(0.0, (t - t0) / 0.35)), 1.8)
    if kin <= 0:
        return
    lw = o.get("lw", 3.0) / max(0.2, s)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(f * s * kin, s * kin)
    acao = o.get("acao", "parado")
    if esp == "tatu":
        kb = o.get("bola", 0.0)
        if "bola_t" in o:
            a, b = o["bola_t"]
            kb = suave((t - a) / max(0.05, b - a))
        b_tatu(ctx, t, acao, lw, o.get("sem", 5), kb, o.get("cores"))
    elif esp == "rolinha":
        b_rolinha(ctx, t, acao, lw, o.get("sem", 2), o.get("cores"), o.get("sem_piscar", False))
    else:
        BICHOS[esp](ctx, t, acao, lw, o.get("sem", 1), o.get("cores"))
    ctx.restore()


# ------------------------------------------------------------------ objetos
def galho(ctx, x, y, larg, t, cor="#6a4a30"):
    forma(ctx, lambda: (ctx.move_to(x - larg / 2, y - 10), ctx.curve_to(x - larg / 6, y - 22, x + larg / 6, y - 4, x + larg / 2, y - 14),
                        ctx.line_to(x + larg / 2, y + 6), ctx.curve_to(x + larg / 6, y + 16, x - larg / 6, y - 2, x - larg / 2, y + 10),
                        ctx.close_path()), cor, sombra=lambda: ctx.rectangle(x - larg, y + 2, 2 * larg, 30), lw=3)
    for k in range(5):
        fx = x - larg / 2 + (k + 0.5) * larg / 5
        fy = y - 20 - 8 * math.sin(k * 2.1)
        a = math.sin(t * 1.3 + k) * 0.1
        ctx.save()
        ctx.translate(fx, fy)
        ctx.rotate(-0.6 + k * 0.3 + a)
        forma(ctx, lambda: elipse(ctx, 0, -14, 9, 18), "#4f9a4a", sombra=lambda: elipse(ctx, 4, -10, 6, 14), lw=2.4)
        ctx.restore()


def livro1648(ctx, x, y, s, t, desenho_k=1.0):
    """livro aberto antigo: pagina da esquerda com texto e titulo CAITAIA, direita com gravura do macaco"""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    forma(ctx, lambda: (ctx.move_to(-420, -250), ctx.line_to(420, -250), ctx.line_to(440, 260), ctx.line_to(-440, 260), ctx.close_path()),
          "#5a3a22", lw=4)
    for sx in (-1, 1):
        forma(ctx, lambda sx=sx: (ctx.move_to(0, -236), ctx.curve_to(sx * 140, -256, sx * 300, -246, sx * 404, -236),
                                  ctx.line_to(sx * 420, 246), ctx.curve_to(sx * 300, 236, sx * 140, 246, 0, 230), ctx.close_path()),
              "#ecdcb4", sombra=lambda sx=sx: ctx.rectangle(-30 if sx > 0 else 0, -260, 30, 520), lw=3)
    # texto
    ctx.set_source_rgba(0.35, 0.25, 0.15, 0.55)
    ctx.set_line_width(5)
    rnd = random.Random(16)
    for i in range(14):
        yy = -150 + i * 26
        x0 = -370
        x1 = -60 - rnd.uniform(0, 80)
        ctx.move_to(x0, yy)
        ctx.line_to(x1, yy)
    ctx.stroke()
    AF.texto_c(ctx, "CAITAIA", -215, -195, 54, "#4a2e1a", contorno="#ecdcb4", peso=800, lw_k=0.05)
    AF.texto_c(ctx, "1648", -215, 200, 40, "#6a4a2a", contorno="#ecdcb4", peso=700, lw_k=0.05)
    # gravura (linhas sepia) do macaco sentado
    if desenho_k > 0:
        ctx.save()
        ctx.rectangle(20, -236, 390, 470)
        ctx.clip()
        ctx.translate(215, 60)
        ctx.scale(1.35, 1.35)
        ctx.push_group()
        c = {"corpo": "#ecdcb4", "perna": "#ecdcb4", "cauda": "#ecdcb4", "braco": "#ecdcb4", "mao": "#ecdcb4", "juba": "#ecdcb4",
             "cabeca": "#ecdcb4", "topete": "#ecdcb4", "orelha": "#ecdcb4", "rosto": "#e2cfa0"}
        _primata(ctx, 0.0, 2.6, 4, c)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(min(1.0, desenho_k))
        ctx.set_source_rgba(0.42, 0.28, 0.14, 0.35 * desenho_k)
        ctx.set_line_width(1.2)
        for i in range(30):
            xx = -40 + i * 3
            ctx.move_to(xx, -60)
            ctx.line_to(xx - 10, -10)
        ctx.stroke()
        ctx.restore()
    ctx.restore()


# contorno simplificado do Brasil (lon, lat)
BRASIL = [(-60.1, 5.2), (-59.6, 4.0), (-58.1, 1.6), (-56.5, 1.9), (-54.0, 2.1), (-51.6, 4.2), (-50.9, 2.5), (-50.0, 1.7),
          (-49.6, -0.1), (-48.4, -1.4), (-46.5, -1.0), (-44.5, -2.5), (-41.8, -2.9), (-38.5, -3.7), (-36.2, -5.0), (-35.2, -5.6),
          (-34.8, -7.2), (-35.1, -9.1), (-36.9, -10.8), (-38.5, -13.0), (-39.0, -15.5), (-39.3, -17.9), (-40.3, -20.3),
          (-41.0, -22.0), (-42.5, -23.0), (-44.6, -23.4), (-46.4, -24.1), (-48.0, -25.3), (-48.6, -26.5), (-48.8, -28.6),
          (-49.8, -29.4), (-51.0, -31.0), (-52.1, -32.2), (-53.4, -33.7), (-53.6, -32.6), (-55.6, -30.9), (-57.6, -30.2),
          (-56.0, -28.3), (-53.8, -27.1), (-54.6, -25.6), (-54.3, -24.0), (-55.4, -23.9), (-55.8, -22.3), (-57.9, -22.1),
          (-57.8, -20.0), (-58.2, -17.5), (-60.2, -16.3), (-60.4, -13.8), (-62.1, -13.1), (-64.0, -12.5), (-65.4, -10.4),
          (-66.6, -9.9), (-68.6, -11.0), (-69.6, -10.9), (-70.6, -9.6), (-72.4, -10.0), (-73.9, -7.4), (-72.9, -5.2),
          (-70.1, -4.2), (-69.4, -1.2), (-69.8, 1.1), (-67.3, 2.0), (-66.0, 0.9), (-64.1, 1.6), (-63.4, 2.2), (-64.0, 4.0),
          (-62.8, 4.0), (-61.4, 4.4), (-60.1, 5.2)]
LUGARES = {"Ceará": (-39.4, -5.3), "Nordeste": (-35.6, -7.6), "São Paulo": (-46.63, -23.55), "Superagui": (-48.2, -25.3), "Barbalha": (-39.3, -7.3), "Botumirim": (-43.0, -16.9),
           "Brasília": (-47.9, -15.8), "Caatinga": (-41.5, -11.5), "Paraíba": (-36.0, -7.2), "Rio de Janeiro": (-43.2, -22.9),
           "Chuí": (-53.4, -33.6), "Recife": (-34.9, -8.05)}


def _proj(lon, lat, cx, cy, esc):
    return cx + (lon + 52.0) * esc * math.cos(math.radians(14)), cy - (lat + 14.5) * esc


def mapa_brasil(ctx, x, y, s, t, pinos=(), t0=0.0, destaque=None):
    esc = 13.5 * s
    pts = [_proj(lo, la, x, y, esc) for lo, la in BRASIL]
    forma(ctx, lambda: _poly(ctx, pts), "#4fb06a", sombra=lambda: _poly(ctx, [(p[0] + 8, p[1] + 10) for p in pts]), lw=4)
    for i, pin in enumerate(pinos):
        nome = pin if isinstance(pin, str) else pin[0]
        cor = "#ff4d6d" if isinstance(pin, str) else pin[1]
        dxl, dyl = (pin[2], pin[3]) if not isinstance(pin, str) and len(pin) > 3 else (None, None)
        lo, la = LUGARES[nome]
        px, py = _proj(lo, la, x, y, esc)
        k = ease_back(min(1, max(0, (t - t0 - i * 0.35) / 0.35)), 1.8)
        if k <= 0:
            continue
        ctx.save()
        ctx.translate(px, py)
        ctx.scale(k, k)
        forma(ctx, lambda: (ctx.move_to(0, 0), ctx.curve_to(-14, -18, -16, -34, 0, -40), ctx.curve_to(16, -34, 14, -18, 0, 0)), cor, lw=3)
        forma(ctx, lambda: ctx.arc(0, -28, 6, 0, 2 * math.pi), "#ffffff", lw=2)
        ctx.restore()
        lx = px + (dxl if dxl is not None else (90 if px < x + 150 * s else -90))
        ly = py + (dyl if dyl is not None else -26)
        AF.texto_c(ctx, nome, lx, ly, 34, "#ffffff", alfa=min(1, k))


def notas(ctx, x, y, t, t0=0.0, cor="#ffd23a"):
    for i in range(5):
        dt = (t - t0 - i * 0.35)
        if dt < 0:
            continue
        ph = dt % 1.8
        a = 1 - ph / 1.8
        nx = x + 30 * math.sin(dt * 2.2 + i) + i * 18
        ny = y - ph * 120
        ctx.save()
        ctx.translate(nx, ny)
        ctx.rotate(0.2 * math.sin(dt * 3))
        set_cor(ctx, cor, a)
        elipse(ctx, 0, 0, 11, 8, -0.4)
        ctx.fill()
        ctx.set_line_width(4)
        ctx.move_to(10, -2)
        ctx.line_to(10, -40)
        ctx.line_to(24, -32)
        ctx.stroke()
        ctx.restore()


def carimbo(ctx, x, y, t, t0, texto, cor="#e2262b", ang=-0.18, tam=110):
    dt = t - t0
    if dt < 0:
        return
    k = ease_back(min(1, dt / 0.22), 2.2)
    sc = lerp(2.2, 1.0, k)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(sc, sc)
    larg = len(texto) * tam * 0.62 + 60
    set_cor(ctx, cor, 0.92)
    ctx.set_line_width(10)
    ctx.rectangle(-larg / 2, -tam * 0.75, larg, tam * 1.5)
    ctx.stroke()
    AF.texto_c(ctx, texto, 0, 0, tam, cor, contorno="#ffffff", peso=900, lw_k=0.04)
    ctx.restore()


def jaula(ctx, x, y, w, h, t):
    forma(ctx, lambda: ctx.rectangle(x - w / 2, y - h, w, 14), "#6a6a72", lw=3)
    forma(ctx, lambda: ctx.rectangle(x - w / 2, y - 6, w, 14), "#6a6a72", lw=3)
    ctx.set_source_rgba(0.35, 0.36, 0.40, 1)
    ctx.set_line_width(7)
    n = int(w / 34)
    for i in range(n + 1):
        xx = x - w / 2 + i * w / n
        ctx.move_to(xx, y - h + 10)
        ctx.line_to(xx, y)
    ctx.stroke()


def lua_rosto(ctx, x, y, r, t, exp="feliz", oculos=False, fase=1.0, falas=None):
    """a Lua como personagem: disco com crateras, olhos de anime, bochecha e boca que fala"""
    ctx.save()
    ctx.translate(x, y + 6 * math.sin(t * 1.4))
    brilho_radial(ctx, 0, 0, r * 2.0, "#fff4c8", 0.35)
    forma(ctx, lambda: ctx.arc(0, 0, r, 0, 2 * math.pi), "#fbf1d0", sombra=lambda: elipse(ctx, r * 0.35, r * 0.3, r * 0.9, r * 0.9),
          cor_sombra="#e6d6a8", lw=5)
    rnd = random.Random(9)
    for i in range(7):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(0.35, 0.8) * r
        cx, cy = math.cos(a) * d, math.sin(a) * d
        if abs(cx) < r * 0.45 and -r * 0.35 < cy < r * 0.45:
            continue
        forma(ctx, lambda cx=cx, cy=cy: elipse(ctx, cx, cy, r * 0.09, r * 0.07), "#ead9a6", lw=2)
    fecha = _piscada(t, 21)
    if exp == "brava":
        for sx in (-1, 1):
            ctx.set_source_rgba(*TINTA, 1)
            ctx.set_line_width(r * 0.04)
            ctx.move_to(sx * r * 0.42, -r * 0.30)
            ctx.line_to(sx * r * 0.14, -r * 0.20)
            ctx.stroke()
    if oculos:
        for sx in (-1, 1):
            forma(ctx, lambda sx=sx: elipse(ctx, sx * r * 0.28, -r * 0.06, r * 0.22, r * 0.15), "#1a1626",
                  brilho=lambda sx=sx: elipse(ctx, sx * r * 0.28 - r * 0.08, -r * 0.12, r * 0.07, r * 0.03), cor_brilho="#7a7aa0", lw=4)
        ctx.set_source_rgba(*TINTA, 1)
        ctx.set_line_width(r * 0.03)
        ctx.move_to(-r * 0.06, -r * 0.08)
        ctx.line_to(r * 0.06, -r * 0.08)
        ctx.stroke()
    else:
        for sx in (-1, 1):
            _olho(ctx, sx * r * 0.28, -r * 0.06, r * 0.12, "#2a3a7a", 3, fecha, pupila="#0e1030")
    for sx in (-1, 1):
        set_cor(ctx, "#ff9a9a", 0.45)
        elipse(ctx, sx * r * 0.46, r * 0.16, r * 0.11, r * 0.06)
        ctx.fill()
    abre = A.boca_falando(t, falas, 4) if falas else 0.0
    if exp in ("feliz", "orgulho") or abre > 0.05:
        forma(ctx, lambda: (ctx.move_to(-r * 0.16, r * 0.20), ctx.curve_to(-r * 0.10, r * (0.30 + 0.25 * abre), r * 0.10, r * (0.30 + 0.25 * abre),
                                                                         r * 0.16, r * 0.20), ctx.close_path()), "#b8404a", lw=3)
    else:
        ctx.set_source_rgba(*TINTA, 1)
        ctx.set_line_width(4)
        ctx.move_to(-r * 0.12, r * 0.26)
        ctx.curve_to(-r * 0.04, r * 0.20, r * 0.04, r * 0.20, r * 0.12, r * 0.26)
        ctx.stroke()
    ctx.restore()


def confete(ctx, t, n=140, sem=8, alfa=1.0, y0=-60):
    rnd = random.Random(sem)
    cores = ["#ff4d6d", "#ffd23a", "#3ec1d3", "#4cd964", "#8e7dff", "#ff7b3a", "#ffffff"]
    for i in range(n):
        x0 = rnd.uniform(-100, W + 100)
        vel = rnd.uniform(90, 200)
        fase = rnd.uniform(0, 12)
        y = (y0 + (t + fase) * vel) % (H + 120) - 60
        x = x0 + 30 * math.sin((t + fase) * 1.7 + i)
        a = (t + fase) * rnd.uniform(2, 6)
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(a)
        set_cor(ctx, cores[i % len(cores)], alfa)
        ctx.rectangle(-6, -3 * abs(math.cos(a * 1.3)) - 0.5, 12, 6 * abs(math.cos(a * 1.3)) + 1)
        ctx.fill()
        ctx.restore()


def serpentinas(ctx, t, sem=4):
    rnd = random.Random(sem)
    cores = ["#ff4d6d", "#ffd23a", "#3ec1d3", "#4cd964", "#8e7dff"]
    for i in range(9):
        x0 = rnd.uniform(-100, W + 100)
        ctx.set_source_rgba(*rgb(cores[i % 5])[:3], 0.9)
        ctx.set_line_width(7)
        ctx.move_to(x0, -20)
        for k in range(12):
            ctx.line_to(x0 + 40 * math.sin(k * 0.9 + t * 0.6 + i), -20 + k * 34)
        ctx.stroke()


def eclipse_sol(ctx, x, y, r, t, k):
    """Sol com a Lua passando na frente: k=0 Sol inteiro, k=1 anel de fogo"""
    brilho_radial(ctx, x, y, r * 3.0, "#ffcf60", 0.45)
    forma(ctx, lambda: ctx.arc(x, y, r, 0, 2 * math.pi), "#ffd23a", brilho=lambda: elipse(ctx, x - r * 0.3, y - r * 0.3, r * 0.4, r * 0.25),
          cor_brilho="#fff1a8", lw=4)
    lx = x + lerp(r * 2.4, 0, suave(k))
    forma(ctx, lambda: ctx.arc(lx, y, r * 0.93, 0, 2 * math.pi), "#1c1a2a", lw=3)


# ------------------------------------------------------------------ cenarios novos
def _arvore_tropical(ctx, x, y, s, t, cor="#3f8a46", tronco="#6a4a30", sem=0):
    forma(ctx, lambda: (ctx.move_to(x - 10 * s, y), ctx.curve_to(x - 14 * s, y - 120 * s, x - 2 * s, y - 220 * s, x + 4 * s, y - 260 * s),
                        ctx.line_to(x + 14 * s, y - 256 * s), ctx.curve_to(x + 10 * s, y - 200 * s, x + 12 * s, y - 100 * s, x + 14 * s, y),
                        ctx.close_path()), tronco, lw=3)
    rnd = random.Random(sem)
    for k in range(5):
        cx = x + rnd.uniform(-90, 90) * s
        cy = y - 260 * s + rnd.uniform(-40, 50) * s
        rr = rnd.uniform(60, 95) * s
        forma(ctx, lambda cx=cx, cy=cy, rr=rr: ctx.arc(cx + 3 * math.sin(t + k), cy, rr, 0, 2 * math.pi), cor,
              sombra=lambda cx=cx, cy=cy, rr=rr: elipse(ctx, cx + rr * 0.3, cy + rr * 0.35, rr * 0.9, rr * 0.6), lw=3)


def _mandacaru(ctx, x, y, s):
    cor = "#6f9a5a"
    forma(ctx, lambda: ctx.rectangle(x - 20 * s, y - 300 * s, 40 * s, 300 * s), cor, sombra=lambda: ctx.rectangle(x + 4 * s, y - 300 * s, 20 * s, 300 * s), lw=3)
    for sx, hy in ((-1, 180), (1, 230)):
        forma(ctx, lambda sx=sx, hy=hy: (ctx.rectangle(x + sx * 20 * s - (60 * s if sx < 0 else 0), y - hy * s, 60 * s, 30 * s)), cor, lw=3)
        forma(ctx, lambda sx=sx, hy=hy: ctx.rectangle(x + sx * 80 * s - 15 * s, y - (hy + 110) * s, 30 * s, 140 * s), cor, lw=3)


def _arvore_torta(ctx, x, y, s, t, sem=0):
    forma(ctx, lambda: (ctx.move_to(x - 8 * s, y), ctx.curve_to(x - 40 * s, y - 80 * s, x + 30 * s, y - 120 * s, x - 10 * s, y - 190 * s),
                        ctx.line_to(x + 6 * s, y - 192 * s), ctx.curve_to(x + 46 * s, y - 120 * s, x - 22 * s, y - 80 * s, x + 10 * s, y),
                        ctx.close_path()), "#5a3e2a", lw=3)
    rnd = random.Random(sem)
    for k in range(4):
        cx = x + rnd.uniform(-70, 60) * s
        cy = y - 200 * s + rnd.uniform(-30, 30) * s
        forma(ctx, lambda cx=cx, cy=cy: elipse(ctx, cx, cy, 70 * s, 34 * s), "#7a9a46", sombra=lambda cx=cx, cy=cy: elipse(ctx, cx + 10 * s, cy + 12 * s, 60 * s, 20 * s), lw=3)


def _estante(ctx, x, y, w, h, t, sem=0):
    forma(ctx, lambda: ctx.rectangle(x, y, w, h), "#6a4428", sombra=lambda: ctx.rectangle(x + w * 0.8, y, w * 0.2, h), lw=3)
    rnd = random.Random(sem)
    for r_ in range(4):
        yy = y + 20 + r_ * (h - 30) / 4
        forma(ctx, lambda yy=yy: ctx.rectangle(x + 10, yy + (h - 30) / 4 - 12, w - 20, 10), "#4a2e1a", lw=2)
        xx = x + 18
        while xx < x + w - 40:
            bw = rnd.uniform(14, 26)
            bh = rnd.uniform(40, (h - 30) / 4 - 16)
            forma(ctx, lambda xx=xx, bw=bw, bh=bh, yy=yy: ctx.rectangle(xx, yy + (h - 30) / 4 - 12 - bh, bw, bh),
                  rnd.choice(["#8a2a2a", "#2a4a6a", "#5a6a2a", "#7a5a2a", "#4a2a5a"]), lw=2)
            xx += bw + 3


def fundo_ext(ctx, nome, t, spec):
    p = spec.get("fundo_p", {})
    if nome == "chapada":
        AF.ceu(ctx, "#6fb8ff", "#e2f2ff", sol=(1500, 170), t=t, sem=12)
        forma(ctx, lambda: (ctx.move_to(-500, 420), ctx.line_to(200, 360), ctx.line_to(1300, 350), ctx.line_to(2400, 380), ctx.line_to(2400, 700),
                            ctx.line_to(-500, 700), ctx.close_path()), "#c9894a", sombra=lambda: ctx.rectangle(-500, 380, 3000, 60), lw=3)
        forma(ctx, lambda: (ctx.move_to(-500, 520), ctx.curve_to(400, 470, 1100, 500, 2400, 480), ctx.line_to(2400, 1200), ctx.line_to(-500, 1200)),
              "#3f8a46", lw=3)
        for k in range(9):
            _arvore_tropical(ctx, -100 + k * 260, 640 + (k % 2) * 30, 0.8, t, "#3a7f40" if k % 2 else "#4a9a4a", sem=k)
        if p.get("nascente", True):
            forma(ctx, lambda: elipse(ctx, 960, 900, 700, 120), "#7fc8e8", brilho=lambda: elipse(ctx, 900, 870, 400, 20), cor_brilho="#d8f4ff", lw=4)
            ctx.set_source_rgba(1, 1, 1, 0.6)
            ctx.set_line_width(3)
            for k in range(4):
                rr = (t * 60 + k * 90) % 360
                elipse(ctx, 960, 900, 80 + rr, 12 + rr * 0.15)
                ctx.stroke()
            for k, (rx, ry, rr) in enumerate(((330, 860, 110), (1620, 880, 130), (520, 990, 90), (1420, 1000, 100))):
                forma(ctx, lambda rx=rx, ry=ry, rr=rr: elipse(ctx, rx, ry, rr, rr * 0.55), "#8a8a7a",
                      sombra=lambda rx=rx, ry=ry, rr=rr: elipse(ctx, rx + 20, ry + 20, rr, rr * 0.45), lw=3)
    elif nome == "ilha":
        AF.ceu(ctx, "#7fc4ff", "#eaf6ff", sol=(300, 160), t=t, sem=14)
        forma(ctx, lambda: ctx.rectangle(-500, 520, 3000, 300), "#3aa0c8", brilho=lambda: ctx.rectangle(-500, 520, 3000, 18), cor_brilho="#9ad8f0", lw=0)
        ctx.set_source_rgba(1, 1, 1, 0.5)
        ctx.set_line_width(3)
        for k in range(10):
            xx = (k * 230 + t * 30) % 2600 - 300
            ctx.move_to(xx, 600 + (k % 3) * 40)
            ctx.line_to(xx + 80, 600 + (k % 3) * 40)
        ctx.stroke()
        forma(ctx, lambda: (ctx.move_to(-500, 760), ctx.curve_to(400, 700, 1200, 730, 2400, 700), ctx.line_to(2400, 1200), ctx.line_to(-500, 1200)),
              "#ecd7a0", sombra=lambda: ctx.rectangle(-500, 980, 3000, 300), lw=3)
        for k in range(4):
            _arvore_tropical(ctx, 1350 + k * 170, 720, 0.9, t, "#3a8a44", sem=20 + k)
        forma(ctx, lambda: (ctx.move_to(260, 800), ctx.curve_to(330, 840, 560, 840, 640, 800), ctx.line_to(600, 830), ctx.line_to(300, 830), ctx.close_path()),
              "#a85a3a", lw=3)
    elif nome == "mata":
        gradiente_v(ctx, -400, -400, W + 400, H + 400, [(0, "#2a5a3a"), (1, "#14301e")])
        for camada, (cor, n, s_) in enumerate((("#2f6a40", 7, 0.9), ("#3a7f48", 6, 1.1), ("#4a9a52", 5, 1.3))):
            for k in range(n):
                _arvore_tropical(ctx, -150 + k * (2200 / n) + camada * 70, 760 + camada * 90, s_, t, cor, "#4a3424", sem=camada * 10 + k)
        for k in range(5):
            ctx.set_source_rgba(1, 0.96, 0.7, 0.07)
            ctx.move_to(300 + k * 320, -100)
            ctx.line_to(200 + k * 320, 1100)
            ctx.line_to(320 + k * 320, 1100)
            ctx.line_to(380 + k * 320, -100)
            ctx.close_path()
            ctx.fill()
        forma(ctx, lambda: ctx.rectangle(-500, 960, 3000, 400), "#3a5a2a", lw=0)
    elif nome == "caatinga":
        AF.ceu(ctx, "#9fd0f5", "#fbe9c4", sol=(1550, 150), t=t, nuvens=False)
        forma(ctx, lambda: (ctx.move_to(-500, 640), ctx.curve_to(500, 600, 1300, 650, 2400, 610), ctx.line_to(2400, 1200), ctx.line_to(-500, 1200)),
              "#d9b98a", sombra=lambda: ctx.rectangle(-500, 900, 3000, 400), lw=3)
        ctx.set_source_rgba(0.55, 0.42, 0.28, 0.6)
        ctx.set_line_width(3)
        rnd = random.Random(5)
        for k in range(40):
            x, y = rnd.uniform(-200, W + 200), rnd.uniform(760, 1080)
            ctx.move_to(x, y)
            ctx.line_to(x + rnd.uniform(-40, 40), y + rnd.uniform(-10, 10))
        ctx.stroke()
        for x_ in (160, 1760):
            _mandacaru(ctx, x_, 760, 1.0)
        for k in range(8):
            x = 300 + k * 190
            ctx.set_source_rgba(0.40, 0.33, 0.28, 0.9)
            ctx.set_line_width(5)
            for a in (-0.8, -0.3, 0.2, 0.7):
                ctx.move_to(x, 690)
                ctx.line_to(x + math.sin(a) * 60, 690 - math.cos(a) * 70)
            ctx.stroke()
    elif nome == "cerrado":
        AF.ceu(ctx, "#f2b46a", "#ffe6b8", sol=(1500, 300), t=t, sem=16)
        forma(ctx, lambda: (ctx.move_to(-500, 560), ctx.line_to(200, 430), ctx.line_to(520, 520), ctx.line_to(900, 400), ctx.line_to(1350, 520),
                            ctx.line_to(1750, 440), ctx.line_to(2400, 560), ctx.line_to(2400, 800), ctx.line_to(-500, 800), ctx.close_path()),
              "#9a7a6a", sombra=lambda: ctx.rectangle(-500, 520, 3000, 80), lw=3)
        forma(ctx, lambda: (ctx.move_to(-500, 680), ctx.curve_to(500, 650, 1300, 690, 2400, 660), ctx.line_to(2400, 1200), ctx.line_to(-500, 1200)),
              "#d6b45a", lw=3)
        rnd = random.Random(7)
        ctx.set_source_rgba(0.72, 0.55, 0.22, 0.8)
        ctx.set_line_width(3)
        for k in range(220):
            x, y = rnd.uniform(-300, W + 300), rnd.uniform(700, 1080)
            ctx.move_to(x, y)
            ctx.line_to(x + 6 * math.sin(t * 2 + k), y - 34)
        ctx.stroke()
        for k, x in enumerate((200, 760, 1300, 1800)):
            _arvore_torta(ctx, x, 740 + (k % 2) * 20, 1.0, t, sem=k)
    elif nome == "museu":
        gradiente_v(ctx, -400, -400, W + 400, 900, [(0, "#4a3426"), (1, "#7a5a3e")])
        brilho_radial(ctx, 960, 200, 700, "#ffd890", 0.25)
        for k in range(4):
            _estante(ctx, 60 + k * 470, 140, 400, 620, t, sem=k)
        forma(ctx, lambda: ctx.rectangle(-500, 760, 3000, 600), "#5a3a26", sombra=lambda: ctx.rectangle(-500, 760, 3000, 30), lw=3)
    elif nome == "gabinete":
        gradiente_v(ctx, -400, -400, W + 400, 900, [(0, "#3a2a22"), (1, "#5a4030")])
        europa = p.get("europa", False)
        AF.janela(ctx, 1260, 150, 420, 420, ceu_cor=("#7fb8e8", "#d8ecf8") if not europa else ("#9aa8b8", "#d8dde4"), lua=False, t=t)
        if not europa:
            ctx.save()
            ctx.rectangle(1270, 160, 400, 400)
            ctx.clip()
            forma(ctx, lambda: (ctx.move_to(1200, 560), ctx.curve_to(1350, 470, 1550, 500, 1750, 470), ctx.line_to(1750, 600), ctx.line_to(1200, 600)),
                  "#5aa05a", lw=2)
            for k, (xx, hh) in enumerate(((1340, 230), (1500, 280), (1620, 200))):
                ctx.set_source_rgba(0.42, 0.30, 0.20, 1)
                ctx.set_line_width(12)
                ctx.move_to(xx, 560)
                ctx.curve_to(xx + 10, 560 - hh * 0.5, xx - 5, 560 - hh * 0.8, xx + 8, 560 - hh)
                ctx.stroke()
                for a in (-2.4, -1.7, -1.0, -0.3, 0.4):
                    ang = a + 0.06 * math.sin(t * 1.5 + k)
                    tx, ty = xx + 8, 560 - hh
                    forma(ctx, lambda tx=tx, ty=ty, ang=ang: (ctx.move_to(tx, ty),
                                                              ctx.curve_to(tx + math.cos(ang) * 50, ty + math.sin(ang) * 50 - 25,
                                                                           tx + math.cos(ang) * 95, ty + math.sin(ang) * 95 - 5,
                                                                           tx + math.cos(ang) * 110, ty + math.sin(ang) * 110 + 20),
                                                              ctx.curve_to(tx + math.cos(ang) * 80, ty + math.sin(ang) * 80 + 6,
                                                                           tx + math.cos(ang) * 40, ty + math.sin(ang) * 40 + 4, tx, ty)),
                          "#3f8a46", lw=2)
            ctx.restore()
        _estante(ctx, 120, 150, 420, 620, t, sem=3)
        forma(ctx, lambda: ctx.rectangle(-500, 780, 3000, 600), "#4a3022", sombra=lambda: ctx.rectangle(-500, 780, 3000, 30), lw=3)
    elif nome == "canavial":
        AF.ceu(ctx, "#8ccaff", "#eef8ff", sol=(1650, 160), t=t, sem=18)
        for k in range(6):
            _arvore_tropical(ctx, 600 + k * 150, 600, 0.9, t, "#2f7a3a", sem=40 + k)
        for fila in range(6):
            y0 = 640 + fila * 80
            ctx.set_source_rgba(0.45 + fila * 0.04, 0.70, 0.30, 1)
            ctx.set_line_width(6)
            for i in range(60):
                x = -300 + i * 45 + (fila % 2) * 20
                ctx.move_to(x, y0 + 60)
                ctx.line_to(x + 8 * math.sin(t * 1.5 + i), y0 - 40)
            ctx.stroke()
    elif nome == "triagem":
        gradiente_v(ctx, -400, -400, W + 400, 900, [(0, "#d9e6e8"), (1, "#b9ccd0")])
        ctx.set_source_rgba(0.6, 0.7, 0.72, 0.6)
        ctx.set_line_width(2)
        for xx in range(-400, W + 400, 90):
            ctx.move_to(xx, -400)
            ctx.line_to(xx, 900)
        for yy in range(-400, 900, 90):
            ctx.move_to(-400, yy)
            ctx.line_to(W + 400, yy)
        ctx.stroke()
        forma(ctx, lambda: ctx.rectangle(-500, 860, 3000, 600), "#8a9a9c", lw=3)
    elif nome == "obra":
        AF.ceu(ctx, "#7fbfff", "#eaf5ff", sol=(300, 170), t=t, sem=22)
        forma(ctx, lambda: (ctx.move_to(-500, 680), ctx.curve_to(400, 650, 1300, 690, 2400, 660), ctx.line_to(2400, 1200), ctx.line_to(-500, 1200)),
              "#c0583a", sombra=lambda: ctx.rectangle(-500, 900, 3000, 400), lw=3)
        for k, x in enumerate((900, 1150, 1400)):
            forma(ctx, lambda x=x: ctx.rectangle(x, 380, 40, 310), "#cfcfc8", sombra=lambda x=x: ctx.rectangle(x + 26, 380, 14, 310), lw=3)
        forma(ctx, lambda: ctx.rectangle(860, 360, 620, 36), "#dcdcd4", lw=3)
        ctx.set_source_rgba(*TINTA, 1)
        ctx.set_line_width(5)
        ctx.move_to(1700, 690)
        ctx.line_to(1700, 200)
        ctx.line_to(1350, 200)
        ctx.move_to(1700, 240)
        ctx.line_to(1500, 200)
        ctx.stroke()
        ctx.set_line_width(3)
        ctx.move_to(1420, 200)
        ctx.line_to(1420, 300 + 20 * math.sin(t))
        ctx.stroke()
        for k, x in enumerate((150, 420)):
            _arvore_torta(ctx, x, 700, 0.8, t, sem=30 + k)
        rnd = random.Random(3)
        for k in range(12):
            ctx.set_source_rgba(0.85, 0.55, 0.4, 0.18)
            xx = (rnd.uniform(0, W) + t * 40) % (W + 200) - 100
            ctx.arc(xx, 720 + rnd.uniform(-20, 40), rnd.uniform(30, 70), 0, 2 * math.pi)
            ctx.fill()
    elif nome == "estadio":
        gradiente_v(ctx, -400, -400, W + 400, H + 400, [(0, "#0f1a3a"), (1, "#24305a")])
        for x in (180, 1740):
            ctx.set_source_rgba(1, 1, 0.9, 0.12)
            ctx.move_to(x, 90)
            ctx.line_to(x - 400, 900)
            ctx.line_to(x + 400, 900)
            ctx.close_path()
            ctx.fill()
            forma(ctx, lambda x=x: ctx.rectangle(x - 60, 60, 120, 50), "#f4f4e8", lw=3)
        rnd = random.Random(4)
        cores = ["#ffd23a", "#2fbf5a", "#ffffff", "#2a5ab8", "#ff4d6d"]
        for fila in range(9):
            y = 200 + fila * 50
            for i in range(80):
                x = -100 + i * 27 + (fila % 2) * 12
                pula = 6 * max(0, math.sin(t * 6 + i * 0.7 + fila))
                set_cor(ctx, cores[rnd.randrange(5)])
                ctx.arc(x, y - pula, 9, 0, 2 * math.pi)
                ctx.fill()
        forma(ctx, lambda: ctx.rectangle(-500, 680, 3000, 600), "#2f9a46", lw=0)
        ctx.set_source_rgba(1, 1, 1, 0.7)
        ctx.set_line_width(5)
        ctx.move_to(-500, 760)
        ctx.line_to(2500, 760)
        ctx.stroke()
    elif nome == "escritorio":
        gradiente_v(ctx, -400, -400, W + 400, 900, [(0, "#cfd8e2"), (1, "#aab8c6")])
        for k in range(3):
            AF.janela(ctx, 260 + k * 520, 140, 380, 380, ceu_cor=("#7fb8e8", "#d8ecf8"), lua=False, t=t, moldura="#5a6470")
        forma(ctx, lambda: ctx.rectangle(-500, 800, 3000, 600), "#7a8696", lw=3)
    elif nome == "rua_carnaval":
        AF.ceu(ctx, p.get("c1", "#6fb8ff"), p.get("c2", "#eaf6ff"), sol=(1600, 140), t=t, sem=30, nuvens=not p.get("noite"))
        cores = ["#ffcf4a", "#5ac8e8", "#ff8a6a", "#9ad86a", "#c99aff", "#ffb04a"]
        for k in range(8):
            x = -120 + k * 270
            h = 420 + (k % 3) * 60
            forma(ctx, lambda x=x, h=h: ctx.rectangle(x, 760 - h, 250, h), cores[k % 6],
                  sombra=lambda x=x, h=h: ctx.rectangle(x + 200, 760 - h, 50, h), lw=3)
            for j in range(2):
                for i in range(2):
                    forma(ctx, lambda x=x, h=h, i=i, j=j: ctx.rectangle(x + 40 + i * 110, 760 - h + 60 + j * 150, 60, 90), "#2a5a8a",
                          lw=2.4)
        serpentinas(ctx, t)
        forma(ctx, lambda: ctx.rectangle(-500, 760, 3000, 600), "#a89a8a", sombra=lambda: ctx.rectangle(-500, 760, 3000, 30), lw=3)
        if p.get("noite"):
            ctx.set_source_rgba(0.05, 0.04, 0.2, 0.45)
            ctx.paint()
    elif nome == "ceu_noite":
        gradiente_v(ctx, -400, -400, W + 400, H + 400, [(0, "#070820"), (1, "#1c1a48")])
        AF.estrelas(ctx, t)
        forma(ctx, lambda: (ctx.move_to(-500, 880), ctx.curve_to(400, 840, 1300, 880, 2400, 850), ctx.line_to(2400, 1300), ctx.line_to(-500, 1300)),
              "#14122a", lw=0)
    else:
        return False
    return True


_fundo_orig = AF.fundo


def _fundo(ctx, nome, t, spec):
    if not fundo_ext(ctx, nome, t, spec):
        _fundo_orig(ctx, nome, t, spec)


AF.fundo = _fundo


class CenaB(AF.CenaA):
    def objeto(self, ctx, o, t):
        tp = o["tipo"]
        x, y, s = o.get("x", 960), o.get("y", 540), o.get("escala", 1.0)
        if tp == "bicho":
            desenhar_bicho(ctx, o, t)
        elif tp == "galho":
            galho(ctx, x, y, o.get("larg", 400), t)
        elif tp == "livro1648":
            dk = 1.0
            if "desenho_t" in o:
                a, b = o["desenho_t"]
                dk = suave((t - a) / max(0.05, b - a))
            livro1648(ctx, x, y, s, t, dk)
        elif tp == "mapa":
            mapa_brasil(ctx, x, y, s, t, o.get("pinos", ()), o.get("t0", o.get("t", 0.0)) or 0.0)
        elif tp == "notas":
            notas(ctx, x, y, t, o.get("t", 0.0) or 0.0, o.get("cor", "#ffd23a"))
        elif tp == "carimbo":
            carimbo(ctx, x, y, t, o.get("t", 0.0) or 0.0, o["texto"], o.get("cor", "#e2262b"), o.get("ang", -0.18), o.get("tam", 110))
        elif tp == "jaula":
            jaula(ctx, x, y, o.get("w", 420), o.get("h", 300), t)
        elif tp == "lua":
            lua_rosto(ctx, x, y, o.get("r", 200) * s, t, o.get("exp", "feliz"), o.get("oculos", False), falas=o.get("falas"))
        elif tp == "confete":
            confete(ctx, t, o.get("n", 140), o.get("sem", 8), o.get("alfa", 1.0))
        elif tp == "eclipse":
            k = o.get("k", 1.0)
            if "k_t" in o:
                a, b = o["k_t"]
                k = suave((t - a) / max(0.05, b - a))
            eclipse_sol(ctx, x, y, o.get("r", 160) * s, t, k)
        elif tp == "pedestal":
            forma(ctx, lambda: ctx.rectangle(x - 90 * s, y, 180 * s, 26 * s), "#6a4428", lw=3)
            forma(ctx, lambda: ctx.rectangle(x - 60 * s, y + 26 * s, 120 * s, 120 * s), "#7a5236", sombra=lambda: ctx.rectangle(x + 30 * s, y + 26 * s, 30 * s, 120 * s), lw=3)
            if o.get("etiqueta"):
                forma(ctx, lambda: ctx.rectangle(x - 50 * s, y + 50 * s, 100 * s, 44 * s), "#efe2bf", lw=2)
                AF.texto_c(ctx, o["etiqueta"], x, y + 72 * s, 30 * s, "#3a2a1a", contorno="#efe2bf", lw_k=0.03)
        elif tp == "placa_fixa":
            w, h = o.get("w", 520) * s, o.get("h", 190) * s
            alt = o.get("alt", 170) * s
            for xx in (x - w * 0.36, x + w * 0.36):
                forma(ctx, lambda xx=xx: ctx.rectangle(xx - 11 * s, y - h * 0.4, 22 * s, h * 0.4 + alt), "#6a4428", lw=3)
            forma(ctx, lambda: ctx.rectangle(x - w / 2, y - h, w, h), o.get("cor", "#2f6b3a"),
                  sombra=lambda: ctx.rectangle(x - w / 2, y - 16 * s, w, 16 * s), lw=4)
            ctx.set_source_rgba(1, 1, 1, 0.85)
            ctx.set_line_width(3 * s)
            ctx.rectangle(x - w / 2 + 12 * s, y - h + 12 * s, w - 24 * s, h - 24 * s)
            ctx.stroke()
            linhas = o["texto"].split("\n")
            tam = o.get("tam", 40) * s
            y0 = y - h / 2 - (len(linhas) - 1) * tam * 0.6
            for i, ln in enumerate(linhas):
                AF.texto_c(ctx, ln, x, y0 + i * tam * 1.2, tam, "#ffffff", contorno=None, peso=800)
        elif tp == "redoma":
            ctx.set_source_rgba(0.8, 0.92, 1.0, 0.18)
            ctx.arc(x, y - 120 * s, 130 * s, math.pi, 2 * math.pi)
            ctx.line_to(x + 130 * s, y)
            ctx.line_to(x - 130 * s, y)
            ctx.close_path()
            ctx.fill_preserve()
            ctx.set_source_rgba(1, 1, 1, 0.5)
            ctx.set_line_width(3)
            ctx.stroke()
        else:
            super().objeto(ctx, o, t)


if __name__ == "__main__":
    import cv2
    import numpy as np
    nomes = ["chapada", "ilha", "mata", "caatinga", "cerrado", "museu", "gabinete", "canavial", "triagem", "obra", "estadio",
             "escritorio", "rua_carnaval", "ceu_noite"]
    tiles = []
    for n in nomes:
        img = CenaB({"fundo": n, "duracao": 5}).quadro(1.3)
        tiles.append(cv2.resize(img, (480, 270)))
    while len(tiles) % 4:
        tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite("/home/claude/work/bichos/folha_fundos.jpg", np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]))
    print("ok")
