"""Cenarios e objetos extras do documentario de Natal (livro ilustrado), usados por natal.CenaN.
Coordenadas do mundo: 1920 x 1080, chao em y=905."""
import math
import random

import cairocffi as cairo

import natal as N
from natal import (rgb, mix, escurece, clareia, preencher, gradiente_v, brilho_radial, ceu, colinas, casinha, oliveira,
                   palmeira, parede_pedra, estrelas_ceu, particulas, raios_de_luz, desenhar_estrela, desenhar_lamparina,
                   desenhar_fogueira, curva_suave)

CHAO = 905
PAPEL = "#eadcbc"
TINTA = "#4a3420"


# ====================================================================== texto
def texto(ctx, txt, x, y, tam, cor=TINTA, fonte="Crimson Text", negrito=False, italico=False, alinhar="c", alfa=1.0,
          sombra=False, contorno=None, larg_cont=6.0):
    ctx.select_font_face(fonte, cairo.FONT_SLANT_ITALIC if italico else cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if negrito else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(tam)
    e = ctx.text_extents(txt)
    if alinhar == "c":
        x0 = x - e[2] / 2 - e[0]
    elif alinhar == "d":
        x0 = x - e[2] - e[0]
    else:
        x0 = x - e[0]
    c = rgb(cor) if isinstance(cor, str) else cor
    if sombra:
        ctx.move_to(x0 + tam * 0.04, y + tam * 0.05)
        ctx.set_source_rgba(0, 0, 0, 0.35 * alfa)
        ctx.show_text(txt)
    if contorno:
        ctx.move_to(x0, y)
        ctx.text_path(txt)
        ctx.set_source_rgba(*rgb(contorno)[:3], alfa)
        ctx.set_line_width(larg_cont)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    ctx.move_to(x0, y)
    ctx.set_source_rgba(c[0], c[1], c[2], (c[3] if len(c) > 3 else 1) * alfa)
    ctx.show_text(txt)
    ctx.new_path()                       # sem isso o proximo arco puxa uma linha do fim do texto
    return e[2]


def largura_texto(ctx, txt, tam, fonte="Crimson Text", negrito=False, italico=False):
    ctx.select_font_face(fonte, cairo.FONT_SLANT_ITALIC if italico else cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if negrito else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(tam)
    return ctx.text_extents(txt)[2]


def quebrar(ctx, txt, tam, larg, fonte="Crimson Text", negrito=False, italico=False):
    linhas, atual = [], ""
    for w in txt.split():
        teste = (atual + " " + w).strip()
        if atual and largura_texto(ctx, teste, tam, fonte, negrito, italico) > larg:
            linhas.append(atual)
            atual = w
        else:
            atual = teste
    if atual:
        linhas.append(atual)
    return linhas


def ret_arred(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def suave(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


# ====================================================================== papel (fundo de pergaminho)
def papel(ctx, t, cor=PAPEL, borda=True, sem=3):
    ctx.set_source_rgba(*escurece(rgb(cor), 0.35))
    ctx.rectangle(-600, -400, 3200, 1900)
    ctx.fill()
    ctx.set_source(gradiente_v(ctx, 0, 0, 0, 1080, [(0, clareia(rgb(cor), 0.06)), (1, escurece(rgb(cor), 0.06))]))
    ctx.rectangle(-200, -120, 2320, 1320)
    ctx.fill()
    r = random.Random(sem)
    for k in range(60):                     # manchas do papel envelhecido
        brilho_radial(ctx, r.uniform(-100, 2000), r.uniform(-50, 1130), r.uniform(40, 180), escurece(rgb(cor), 0.25), 0.05)
    g = cairo.RadialGradient(960, 540, 420, 960, 540, 1150)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.35, 0.2, 0.05, 0.35)
    ctx.set_source(g)
    ctx.rectangle(-200, -120, 2320, 1320)
    ctx.fill()
    if borda:
        for k, (m_, lw) in enumerate(((40, 5), (56, 2))):
            ctx.rectangle(m_, m_, 1920 - 2 * m_, 1080 - 2 * m_)
            ctx.set_source_rgba(*rgb("#8a6a3a", 0.75))
            ctx.set_line_width(lw)
            ctx.stroke()
        for cx, cy in ((48, 48), (1872, 48), (48, 1032), (1872, 1032)):
            preencher(ctx, lambda: (ctx.save(), ctx.translate(cx, cy), ctx.rotate(math.pi / 4), ctx.rectangle(-12, -12, 24, 24), ctx.restore()),
                      rgb("#b8862a"), rgb("#6a4a1a"), 2)


# ====================================================================== cenarios novos
def c_belem_ext(ctx, t, spec):
    luz = spec.get("luz", "noite")
    ceu(ctx, luz, t, 700)
    noite = luz in ("noite", "madrugada")
    colinas(ctx, [(300, rgb("#1b2a48" if noite else "#9a8a6a"), 50), (210, rgb("#22334f" if noite else "#a8946e"), 40)], 900, sem=7)
    # a vila no alto do morro
    base_c = rgb("#3a4766") if noite else rgb("#d8c39a")
    casas = [(560, 690, 120, 90), (690, 660, 100, 110), (800, 640, 140, 120), (950, 610, 110, 150), (1070, 630, 130, 120),
             (1210, 650, 110, 100), (1330, 675, 130, 85), (880, 700, 120, 80), (1140, 705, 110, 70), (640, 735, 140, 60)]
    preencher(ctx, lambda: (ctx.move_to(380, 800), ctx.curve_to(600, 640, 1300, 600, 1560, 800), ctx.close_path()),
              rgb("#26375a" if noite else "#b49c72"), None)
    for k, (x, y, w, h) in enumerate(casas):
        casinha(ctx, x, y, w, h, escurece(base_c, (k % 3) * 0.05), janela=True, luz_janela=noite and k % 3 != 1, porta=False, t=t)
    colinas(ctx, [(110, rgb("#24384a" if noite else "#8f7a52"), 30)], 960, sem=9)
    ctx.set_source(gradiente_v(ctx, 0, 880, 0, 1200, [(0, rgb("#2a4044" if noite else "#9c8558")), (1, rgb("#1c2c30" if noite else "#7c6640"))]))
    ctx.rectangle(-500, 900, 3000, 400)
    ctx.fill()
    # caminho subindo para a vila
    ctx.move_to(700, 1200)
    ctx.curve_to(820, 1000, 900, 930, 960, 840)
    ctx.curve_to(1000, 930, 1120, 1000, 1300, 1200)
    ctx.close_path()
    ctx.set_source_rgba(*rgb("#4a5a5a" if noite else "#c8b088", 0.8))
    ctx.fill()
    for x, s in ((260, 1.1), (1660, 1.0), (1480, 0.7)):
        oliveira(ctx, x, 960 if s > 0.8 else 905, s, "#2f4a48" if noite else "#7f9466")
    if spec.get("estrela"):
        ex, ey = spec.get("estrela_xy", (980, 170))
        raios_de_luz(ctx, ex, ey, 1.6, t, alfa=0.16, n=9, larg=0.6)
        desenhar_estrela(ctx, ex, ey, spec.get("estrela_escala", 1.3), t, 1.0)


def poco(ctx, x, chao, t):
    preencher(ctx, lambda: (ctx.save(), ctx.translate(x, chao - 70), ctx.scale(1.0, 0.3), ctx.arc(0, 0, 95, 0, 2 * math.pi), ctx.restore()),
              rgb("#3a3028"), None)
    parede_pedra(ctx, x - 95, chao - 70, x + 95, chao, rgb("#b8a27e"), sem=31)
    preencher(ctx, lambda: (ctx.save(), ctx.translate(x, chao - 70), ctx.scale(1.0, 0.3), ctx.arc(0, 0, 95, math.pi, 2 * math.pi), ctx.restore()),
              rgb("#cdb894"), rgb("#7a6448"), 3)
    for dx in (-80, 80):
        ctx.move_to(x + dx, chao - 70)
        ctx.line_to(x + dx * 0.85, chao - 230)
        ctx.set_source_rgba(*rgb("#6a4a2a"))
        ctx.set_line_width(12)
        ctx.stroke()
    ctx.move_to(x - 90, chao - 225)
    ctx.line_to(x + 90, chao - 225)
    ctx.set_line_width(14)
    ctx.stroke()
    ctx.move_to(x + 10, chao - 225)
    ctx.line_to(x + 10, chao - 120 + 6 * math.sin(t * 1.3))
    ctx.set_source_rgba(*rgb("#cdb07a"))
    ctx.set_line_width(3)
    ctx.stroke()
    preencher(ctx, lambda: ctx.rectangle(x - 2, chao - 122 + 6 * math.sin(t * 1.3), 26, 30), rgb("#8a5a32"), rgb("#4a2a12"), 2)


def c_nazare_ext(ctx, t, spec):
    luz = spec.get("luz", "dia")
    ceu(ctx, luz, t, 700)
    tarde = luz == "tarde"
    colinas(ctx, [(330, rgb("#8fa07a" if not tarde else "#9a7a6a"), 60), (240, rgb("#a3aa78" if not tarde else "#b08a64"), 50)], 900, sem=11)
    cor_p = rgb("#e2cfa6" if not tarde else "#e0b88a")
    casas = [(200, 690, 150, 110), (380, 660, 120, 120), (1400, 650, 140, 130), (1580, 690, 160, 100), (1250, 700, 110, 80),
             (560, 710, 130, 80)]
    if spec.get("uma_casa"):
        casas = [(1300, 700, 240, 190)]
    for k, (x, y, w, h) in enumerate(casas):
        casinha(ctx, x, y, w, h, escurece(cor_p, (k % 3) * 0.06), janela=k % 2 == 0, porta=True, escada=k == 2, t=t)
    colinas(ctx, [(120, rgb("#b5a777" if not tarde else "#b8906a"), 30)], 960, sem=13)
    ctx.set_source(gradiente_v(ctx, 0, 890, 0, 1200, [(0, rgb("#c2ad7c" if not tarde else "#c49a6c")), (1, rgb("#9c8456"))]))
    ctx.rectangle(-500, 900, 3000, 400)
    ctx.fill()
    for x, s in ((90, 1.1), (1790, 1.05), (720, 0.6), (1150, 0.55)):
        oliveira(ctx, x, 905 if s > 0.8 else 760, s)
    for k in range(40):
        r = random.Random(500 + k)
        gx, gy = r.uniform(-200, 2200), r.uniform(915, 1060)
        preencher(ctx, lambda: (ctx.save(), ctx.translate(gx, gy), ctx.scale(1.0, 0.45), ctx.arc(0, 0, r.uniform(6, 16), 0, 2 * math.pi), ctx.restore()),
                  rgb("#9a8a62"), None)
    if spec.get("poco"):
        poco(ctx, spec.get("poco_x", 960), 905, t)


def c_estrada(ctx, t, spec):
    luz = spec.get("luz", "dia")
    ceu(ctx, luz, t, 720)
    noite = luz in ("noite", "madrugada")
    tons = {"dia": ("#b8a07a", "#c9ae82", "#d6bc8e", "#cbb286"), "tarde": ("#9a6a5a", "#b07a5a", "#c08a62", "#b8865e"),
            "noite": ("#1e2a48", "#24324f", "#2a3a56", "#2e3e52"), "madrugada": ("#2a2e52", "#34385a", "#3e4060", "#444662")}[luz]
    deslize = spec.get("deslize", 0) * t          # rolagem lenta do cenario (parece que estao andando)
    ctx.save()
    ctx.translate(-deslize * 0.25, 0)
    colinas(ctx, [(300, rgb(tons[0]), 70), (220, rgb(tons[1]), 60)], 900, sem=spec.get("sem", 17))
    ctx.restore()
    ctx.save()
    ctx.translate(-deslize * 0.6, 0)
    colinas(ctx, [(140, rgb(tons[2]), 40)], 930, sem=spec.get("sem", 17) + 4)
    for k in range(8):
        r = random.Random(60 + k)
        x = -300 + k * 420 + r.uniform(-60, 60)
        if r.random() < 0.5:
            oliveira(ctx, x, 880, 0.55, "#4a5a48" if noite else "#8a9466")
    ctx.restore()
    ctx.set_source(gradiente_v(ctx, 0, 880, 0, 1200, [(0, rgb(tons[3])), (1, escurece(rgb(tons[3]), 0.25))]))
    ctx.rectangle(-500, 880, 3000, 400)
    ctx.fill()
    ctx.save()
    ctx.translate(-deslize, 0)
    ctx.set_source_rgba(*escurece(rgb(tons[3]), 0.12))
    ctx.rectangle(-3000, 890, 9000, 50)
    ctx.fill()
    for k in range(60):
        r = random.Random(900 + k)
        gx = -1500 + k * 120 + r.uniform(-40, 40)
        gy = r.uniform(950, 1060)
        preencher(ctx, lambda: (ctx.save(), ctx.translate(gx, gy), ctx.scale(1.0, 0.5), ctx.arc(0, 0, r.uniform(8, 22), 0, 2 * math.pi), ctx.restore()),
                  escurece(rgb(tons[3]), 0.2), None)
    ctx.restore()


def c_palacio(ctx, t, spec):
    ctx.set_source(gradiente_v(ctx, 0, -300, 0, 905, [(0, rgb("#1a0e14")), (1, rgb("#3a1e26"))]))
    ctx.rectangle(-500, -400, 3000, 1400)
    ctx.fill()
    for k in range(7):                      # cortinas roxas e vermelhas
        x = -200 + k * 330
        cc = "#5a1e4a" if k % 2 else "#7a1f2a"
        preencher(ctx, lambda: (ctx.move_to(x, -100), ctx.curve_to(x + 40, 300, x - 20, 600, x + 10, 905), ctx.line_to(x + 230, 905),
                                ctx.curve_to(x + 250, 600, x + 190, 300, x + 230, -100), ctx.close_path()), rgb(cc), escurece(rgb(cc), 0.45), 3)
    for x in (300, 1560):                   # colunas douradas
        preencher(ctx, lambda: ctx.rectangle(x, 60, 90, 850), rgb("#c99a3a"), rgb("#6a4a12"), 3)
        preencher(ctx, lambda: ctx.rectangle(x - 16, 40, 122, 34), rgb("#e0b84a"), rgb("#6a4a12"), 3)
        for k in range(4):
            ctx.move_to(x + 18 + k * 18, 80)
            ctx.line_to(x + 18 + k * 18, 900)
            ctx.set_source_rgba(*rgb("#9a7228", 0.6))
            ctx.set_line_width(2.2)
            ctx.stroke()
    for x in (150, 1770):                   # tochas
        preencher(ctx, lambda: (ctx.move_to(x - 30, 600), ctx.line_to(x + 30, 600), ctx.line_to(x + 12, 660), ctx.line_to(x - 12, 660), ctx.close_path()),
                  rgb("#b88a2a"), rgb("#5a3a0a"), 2)
        ctx.move_to(x, 660)
        ctx.line_to(x, 905)
        ctx.set_source_rgba(*rgb("#6a4a1a"))
        ctx.set_line_width(10)
        ctx.stroke()
        desenhar_fogueira(ctx, x, 604, 0.55, t + x)
    # piso de marmore
    for i in range(-4, 24):
        for j in range(5):
            cor_m = "#d8ccb6" if (i + j) % 2 else "#a8987e"
            x0, y0 = i * 110 - 300 + j * 40, 905 + j * 50
            preencher(ctx, lambda: (ctx.move_to(x0, y0), ctx.line_to(x0 + 110, y0), ctx.line_to(x0 + 150, y0 + 50), ctx.line_to(x0 + 40, y0 + 50),
                                    ctx.close_path()), escurece(rgb(cor_m), 0.15), None)
    if spec.get("trono", True):
        tx = spec.get("trono_x", 960)
        preencher(ctx, lambda: ctx.rectangle(tx - 230, 860, 460, 46), rgb("#7a1f2a"), rgb("#3a0a10"), 3)
        preencher(ctx, lambda: (ctx.move_to(tx - 110, 862), ctx.line_to(tx - 110, 520), ctx.curve_to(tx - 110, 440, tx + 110, 440, tx + 110, 520),
                                ctx.line_to(tx + 110, 862), ctx.close_path()), rgb("#d4a43a"), rgb("#6a4a12"), 4)
        preencher(ctx, lambda: (ctx.move_to(tx - 80, 840), ctx.line_to(tx - 80, 540), ctx.curve_to(tx - 80, 490, tx + 80, 490, tx + 80, 540),
                                ctx.line_to(tx + 80, 840), ctx.close_path()), rgb("#6a1a3a"), rgb("#3a0a20"), 3)
        preencher(ctx, lambda: ctx.rectangle(tx - 130, 760, 260, 40), rgb("#e0b84a"), rgb("#6a4a12"), 3)
        preencher(ctx, lambda: ctx.arc(tx, 470, 16, 0, 2 * math.pi), rgb("#d43a3a"), rgb("#f4d36a"), 3)


def c_roma(ctx, t, spec):
    ceu(ctx, "dia", t, 760)
    colinas(ctx, [(160, rgb("#a8b48a"), 40)], 900, sem=23)
    # templo romano com frontao
    preencher(ctx, lambda: (ctx.move_to(420, 330), ctx.line_to(960, 140), ctx.line_to(1500, 330), ctx.close_path()), rgb("#efe9dc"), rgb("#9a9078"), 4)
    preencher(ctx, lambda: ctx.rectangle(420, 330, 1080, 50), rgb("#e6dfcf"), rgb("#9a9078"), 4)
    texto(ctx, "S P Q R", 960, 300, 52, "#8a7a5a", "Cardo", negrito=True)
    for k in range(8):
        x = 460 + k * 140
        preencher(ctx, lambda: ctx.rectangle(x, 380, 70, 460), rgb("#f4efe4"), rgb("#9a9078"), 3)
        for j in range(3):
            ctx.move_to(x + 16 + j * 19, 390)
            ctx.line_to(x + 16 + j * 19, 830)
            ctx.set_source_rgba(*rgb("#c8bfa8", 0.8))
            ctx.set_line_width(2)
            ctx.stroke()
    for k in range(4):                      # escadaria
        preencher(ctx, lambda: ctx.rectangle(380 - k * 40, 840 + k * 22, 1160 + k * 80, 24), rgb("#e8e1d0"), rgb("#9a9078"), 2)
    for x in (230, 1690):                   # estandartes vermelhos com a aguia
        ctx.move_to(x, 905)
        ctx.line_to(x, 380)
        ctx.set_source_rgba(*rgb("#6a4a2a"))
        ctx.set_line_width(9)
        ctx.stroke()
        onda = 6 * math.sin(t * 2 + x)
        preencher(ctx, lambda: (ctx.move_to(x - 70, 420), ctx.line_to(x + 70, 420), ctx.line_to(x + 70 + onda, 620), ctx.line_to(x, 590),
                                ctx.line_to(x - 70 + onda, 620), ctx.close_path()), rgb("#a8222a"), rgb("#5a0a10"), 3)
        preencher(ctx, lambda: (ctx.move_to(x, 450), ctx.line_to(x + 38, 480), ctx.line_to(x + 14, 486), ctx.line_to(x, 530), ctx.line_to(x - 14, 486),
                                ctx.line_to(x - 38, 480), ctx.close_path()), rgb("#f0c64a"), None)
        preencher(ctx, lambda: ctx.arc(x, 380, 18, 0, 2 * math.pi), rgb("#f0c64a"), rgb("#8a6a1a"), 2)
    ctx.set_source(gradiente_v(ctx, 0, 905, 0, 1200, [(0, rgb("#d8cfb8")), (1, rgb("#b8ae94"))]))
    ctx.rectangle(-500, 925, 3000, 400)
    ctx.fill()


def zigurate(ctx, x, chao, s, cor):
    for k in range(5):
        w = (420 - k * 70) * s
        h = 60 * s
        preencher(ctx, lambda: ctx.rectangle(x - w / 2, chao - (k + 1) * h, w, h + 1), escurece(cor, k * 0.03), None)


def c_deserto(ctx, t, spec):
    luz = spec.get("luz", "noite")
    ceu(ctx, luz, t, 760)
    noite = luz in ("noite", "madrugada")
    if spec.get("zigurate"):
        zigurate(ctx, 1450, 780, 1.0, rgb("#2a3050" if noite else "#9a7a5a"))
    deslize = spec.get("deslize", 0) * t
    ctx.set_source_rgba(*rgb("#2a2f52" if noite else "#c89a62"))
    ctx.rectangle(-600, 760, 3200, 700)
    ctx.fill()
    for k, (yb, cor, amp) in enumerate(((800, "#2a2f52" if noite else "#c89a62", 60), (860, "#353a5e" if noite else "#d8a86c", 70),
                                         (930, "#40446a" if noite else "#e2b878", 50))):
        ctx.save()
        ctx.translate(-deslize * (0.3 + 0.35 * k), 0)
        r = random.Random(40 + k)
        ctx.move_to(-800, 1300)
        x = -800
        ctx.line_to(x, yb)
        while x < 4000:
            x2 = x + r.uniform(300, 520)
            ctx.curve_to(x + 120, yb - amp * r.uniform(0.6, 1.3), x2 - 120, yb - amp * r.uniform(0.6, 1.3), x2, yb)
            x = x2
        ctx.line_to(4000, 1300)
        ctx.close_path()
        ctx.set_source_rgba(*rgb(cor))
        ctx.fill()
        ctx.restore()
    if spec.get("palmeiras", True):
        for x in (180, 1720):
            palmeira(ctx, x, 905, 0.9, t, "#1e2a3a" if noite else "#4f7a3a")
    if spec.get("estrela"):
        ex, ey = spec.get("estrela_xy", (1080, 190))
        raios_de_luz(ctx, ex, ey, 1.5, t, alfa=0.14, n=9, larg=0.6)
        desenhar_estrela(ctx, ex, ey, spec.get("estrela_escala", 1.2), t, 1.0)


def piramide(ctx, x, chao, w, cor):
    preencher(ctx, lambda: (ctx.move_to(x - w / 2, chao), ctx.line_to(x, chao - w * 0.62), ctx.line_to(x + w / 2, chao), ctx.close_path()), cor, None)
    preencher(ctx, lambda: (ctx.move_to(x, chao - w * 0.62), ctx.line_to(x + w / 2, chao), ctx.line_to(x + w * 0.1, chao), ctx.close_path()),
              escurece(cor, 0.15), None)


def c_egito(ctx, t, spec):
    ceu(ctx, spec.get("luz", "tarde"), t, 720)
    piramide(ctx, 1260, 760, 300, rgb("#c88a5a"))
    piramide(ctx, 1480, 760, 210, rgb("#b87a4e"))
    colinas(ctx, [(60, rgb("#b8845a"), 15)], 790, sem=29)
    # o Nilo
    ctx.set_source(gradiente_v(ctx, 0, 760, 0, 860, [(0, rgb("#e0a070")), (1, rgb("#6a7a9a"))]))
    ctx.rectangle(-500, 770, 3000, 90)
    ctx.fill()
    for k in range(30):
        r = random.Random(70 + k)
        y = r.uniform(780, 850)
        x = (r.uniform(-200, 2100) + t * 20 * (1 + k % 3)) % 2400 - 200
        ctx.move_to(x, y)
        ctx.line_to(x + r.uniform(30, 80), y)
        ctx.set_source_rgba(1, 0.85, 0.6, 0.35)
        ctx.set_line_width(2)
        ctx.stroke()
    ctx.set_source(gradiente_v(ctx, 0, 855, 0, 1200, [(0, rgb("#a8945a")), (1, rgb("#7a6a3a"))]))
    ctx.rectangle(-500, 855, 3000, 400)
    ctx.fill()
    for k in range(26):                     # juncos
        r = random.Random(200 + k)
        x = r.uniform(-100, 2000)
        ctx.move_to(x, 880)
        ctx.curve_to(x, 830, x + 6 * math.sin(t + k), 800, x + 10 * math.sin(t * 1.2 + k), 770 + r.uniform(-20, 20))
        ctx.set_source_rgba(*rgb("#5a6a2a"))
        ctx.set_line_width(4)
        ctx.stroke()
    for x, s in ((150, 1.1), (420, 0.8), (1780, 1.0)):
        palmeira(ctx, x, 905, s, t)


def c_oficina(ctx, t, spec):
    parede_pedra(ctx, -400, -300, 2400, 900, rgb("#c8ae86"), sem=41)
    # prateleira com ferramentas
    preencher(ctx, lambda: ctx.rectangle(1180, 420, 520, 18), rgb("#7a5536"), rgb("#4a321e"), 3)
    for k, (dx, comp) in enumerate(((0, 120), (90, 150), (180, 100), (270, 130), (360, 110))):
        x = 1220 + dx
        ctx.move_to(x, 440)
        ctx.line_to(x, 440 + comp)
        ctx.set_source_rgba(*rgb("#6a4a2a"))
        ctx.set_line_width(10)
        ctx.stroke()
        preencher(ctx, lambda: ctx.rectangle(x - 22, 440 + comp, 44, 26 if k % 2 else 16), rgb("#8a8a90"), rgb("#4a4a50"), 2)
    # serrote pendurado
    preencher(ctx, lambda: (ctx.move_to(1250, 300), ctx.line_to(1500, 300), ctx.line_to(1500, 340), ctx.line_to(1250, 360), ctx.close_path()),
              rgb("#a8a8b0"), rgb("#5a5a60"), 2)
    preencher(ctx, lambda: ctx.rectangle(1500, 290, 60, 60), rgb("#7a5536"), rgb("#4a321e"), 2)
    # janela
    preencher(ctx, lambda: (ctx.move_to(420, 520), ctx.line_to(420, 330), ctx.arc(510, 330, 90, math.pi, 0), ctx.line_to(600, 520), ctx.close_path()),
              rgb("#cfe6f2"), rgb("#7a6448"), 6)
    ctx.move_to(430, 380)
    ctx.line_to(600, 380)
    ctx.line_to(250, 1000)
    ctx.line_to(-200, 1000)
    ctx.close_path()
    ctx.set_source(gradiente_v(ctx, 0, 380, 0, 1000, [(0, (1, 0.96, 0.8, 0.22)), (1, (1, 0.96, 0.8, 0.0))]))
    ctx.fill()
    particulas(ctx, 0, 400, 600, 900, t, n=26, cor=(1, 0.95, 0.8), tam=2.2, sem=8, sobe=-6)
    # tabuas encostadas
    for k in range(4):
        preencher(ctx, lambda: (ctx.move_to(1750 + k * 30, 905), ctx.line_to(1700 + k * 30, 470), ctx.line_to(1730 + k * 30, 470),
                                ctx.line_to(1780 + k * 30, 905), ctx.close_path()), rgb("#b8864e" if k % 2 else "#a8763e"), rgb("#6a4a22"), 2)
    ctx.set_source(gradiente_v(ctx, 0, 900, 0, 1200, [(0, rgb("#a68a62")), (1, rgb("#86704c"))]))
    ctx.rectangle(-400, 900, 2800, 400)
    ctx.fill()
    for k in range(70):                     # serragem
        r = random.Random(700 + k)
        gx, gy = r.uniform(600, 1500), r.uniform(915, 1000)
        ctx.arc(gx, gy, r.uniform(2, 5), 0, 2 * math.pi)
        ctx.set_source_rgba(*rgb("#e0c08a", 0.8))
        ctx.fill()


def c_patio_templo(ctx, t, spec):
    ceu(ctx, spec.get("luz", "dia"), t, 700)
    preencher(ctx, lambda: ctx.rectangle(-400, 180, 2800, 560), rgb("#e4d6b4"), rgb("#9a8a6a"), 3)
    preencher(ctx, lambda: ctx.rectangle(-400, 150, 2800, 50), rgb("#d6c49c"), rgb("#9a8a6a"), 3)
    for k in range(14):
        x = -260 + k * 170
        preencher(ctx, lambda: ctx.rectangle(x, 200, 64, 540), rgb("#f2e8d0"), rgb("#9a8a6a"), 3)
    preencher(ctx, lambda: ctx.rectangle(-400, 200, 2800, 40), rgb("#cdb894"), None)
    for k in range(6):                      # escadaria larga
        preencher(ctx, lambda: ctx.rectangle(-400, 740 + k * 28, 2800, 30), rgb("#e0d2b0") if k % 2 else rgb("#d4c4a0"), rgb("#9a8a6a"), 1.5)
    ctx.set_source(gradiente_v(ctx, 0, 905, 0, 1200, [(0, rgb("#d8c8a4")), (1, rgb("#b8a882"))]))
    ctx.rectangle(-400, 905, 2800, 400)
    ctx.fill()
    if spec.get("multidao"):
        for k in range(26):
            r = random.Random(800 + k)
            hx = r.uniform(-150, 2050)
            hy = r.uniform(700, 780)
            cor = rgb(r.choice(["#8a6a4a", "#6a5a7a", "#9a5a4a", "#5a6a5a", "#a88a5a"]))
            preencher(ctx, lambda: (ctx.save(), ctx.translate(hx, hy + 60), ctx.scale(1.0, 1.4), ctx.arc(0, 0, 26, math.pi, 2 * math.pi), ctx.restore()),
                      cor, None)
            preencher(ctx, lambda: ctx.arc(hx, hy + 4 * math.sin(t * 1.5 + k), 16, 0, 2 * math.pi), rgb("#c09070"), None)


def c_palco(ctx, t, spec):
    ctx.set_source(gradiente_v(ctx, 0, -300, 0, 900, [(0, rgb("#1a1424")), (1, rgb("#2a2238"))]))
    ctx.rectangle(-500, -400, 3000, 1400)
    ctx.fill()
    # cenario pintado de papelao
    preencher(ctx, lambda: ctx.rectangle(260, 150, 1400, 700), rgb("#2a3a6a"), rgb("#1a2440"), 4)
    for k in range(40):
        r = random.Random(k + 3)
        preencher(ctx, lambda: ctx.arc(r.uniform(280, 1640), r.uniform(170, 560), r.uniform(2, 4), 0, 2 * math.pi), (1, 1, 0.85, 0.9), None)
    preencher(ctx, lambda: (ctx.move_to(260, 850), ctx.curve_to(600, 600, 900, 640, 1100, 720), ctx.curve_to(1300, 620, 1500, 640, 1660, 760),
                            ctx.line_to(1660, 850), ctx.close_path()), rgb("#5a6a3a"), rgb("#2a3a1a"), 3)
    # estrela de papelao num palito
    ctx.move_to(1300, 140)
    ctx.line_to(1300, -100)
    ctx.set_source_rgba(*rgb("#8a6a4a"))
    ctx.set_line_width(5)
    ctx.stroke()
    bal = 0.08 * math.sin(t * 1.3)
    ctx.save()
    ctx.translate(1300, 200)
    ctx.rotate(bal)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = 70 if k % 2 == 0 else 30
        pts.append((math.cos(a) * rr, math.sin(a) * rr))
    preencher(ctx, lambda: (ctx.move_to(*pts[0]), [ctx.line_to(*p) for p in pts[1:]], ctx.close_path()), rgb("#f4d040"), rgb("#9a7a10"), 4)
    ctx.restore()
    # chao de madeira do palco
    ctx.set_source(gradiente_v(ctx, 0, 880, 0, 1100, [(0, rgb("#a8743e")), (1, rgb("#7a5228"))]))
    ctx.rectangle(-500, 880, 3000, 300)
    ctx.fill()
    for k in range(9):
        ctx.move_to(-500, 900 + k * 22)
        ctx.line_to(2500, 900 + k * 22)
        ctx.set_source_rgba(0.3, 0.18, 0.08, 0.35)
        ctx.set_line_width(2)
        ctx.stroke()
    # luz de holofote
    brilho_radial(ctx, spec.get("holofote_x", 960), 760, 520, rgb("#fff4d0"), 0.28)


def palco_frente(ctx, t, spec):
    """cortinas e cabecas da plateia (desenhado por cima dos atores)"""
    for lado in (-1, 1):
        x0 = 960 + lado * 960
        for k in range(4):
            xx = x0 - lado * (k * 70)
            ctx.move_to(xx, -200)
            ctx.curve_to(xx - lado * 40, 300, xx + lado * 20, 700, xx - lado * 10, 1100)
            ctx.set_source_rgba(*rgb("#9a1a24" if k % 2 else "#b8222e"))
            ctx.set_line_width(80)
            ctx.stroke()
    preencher(ctx, lambda: (ctx.move_to(-300, -200), ctx.line_to(2220, -200), ctx.line_to(2220, 90), ctx.curve_to(1600, 150, 320, 150, -300, 90),
                            ctx.close_path()), rgb("#a01e28"), rgb("#5a0a12"), 4)
    for k in range(12):                     # plateia (silhuetas)
        hx = -40 + k * 180 + (40 if k % 2 else 0)
        hy = 1065 + 6 * math.sin(t * 1.1 + k)
        preencher(ctx, lambda: (ctx.save(), ctx.translate(hx, hy + 70), ctx.scale(1.0, 0.8), ctx.arc(0, 0, 70, math.pi, 2 * math.pi), ctx.restore()),
                  rgb("#0e0a14"), None)
        preencher(ctx, lambda: ctx.arc(hx, hy, 42, 0, 2 * math.pi), rgb("#0e0a14"), None)


def c_escritorio(ctx, t, spec):
    parede_pedra(ctx, -400, -300, 2400, 900, rgb("#c6b08a"), sem=51)
    # estante com rolos
    preencher(ctx, lambda: ctx.rectangle(1260, 240, 460, 560), rgb("#6a4a2e"), rgb("#3a2614"), 4)
    for j in range(4):
        preencher(ctx, lambda: ctx.rectangle(1275, 260 + j * 135, 430, 110), rgb("#4a321e"), None)
        for k in range(6):
            cx, cy = 1310 + k * 68, 330 + j * 135
            preencher(ctx, lambda: ctx.arc(cx, cy, 26, 0, 2 * math.pi), rgb("#e6d4a8"), rgb("#8a6a3a"), 2)
            preencher(ctx, lambda: ctx.arc(cx, cy, 8, 0, 2 * math.pi), rgb("#b89a62"), None)
    # janela com luz
    preencher(ctx, lambda: (ctx.move_to(380, 560), ctx.line_to(380, 370), ctx.arc(470, 370, 90, math.pi, 0), ctx.line_to(560, 560), ctx.close_path()),
              rgb("#cfe6f2"), rgb("#7a6448"), 6)
    ctx.move_to(390, 420)
    ctx.line_to(560, 420)
    ctx.line_to(1100, 1000)
    ctx.line_to(700, 1000)
    ctx.close_path()
    ctx.set_source(gradiente_v(ctx, 0, 420, 0, 1000, [(0, (1, 0.96, 0.8, 0.22)), (1, (1, 0.96, 0.8, 0.0))]))
    ctx.fill()
    ctx.set_source(gradiente_v(ctx, 0, 900, 0, 1200, [(0, rgb("#a68a62")), (1, rgb("#86704c"))]))
    ctx.rectangle(-400, 900, 2800, 400)
    ctx.fill()


def c_aconchego(ctx, t, spec):
    ctx.set_source(gradiente_v(ctx, 0, -300, 0, 1100, [(0, rgb("#2a1a14")), (1, rgb("#4a2c1c"))]))
    ctx.rectangle(-500, -400, 3000, 1600)
    ctx.fill()
    r = random.Random(5)
    for k in range(46):                     # luzinhas de Natal desfocadas
        x, y = r.uniform(-100, 2000), r.uniform(-50, 700)
        cor = r.choice(["#ffcf6a", "#ff7a5a", "#7affb0", "#6ab8ff", "#ffe08a"])
        pul = 0.5 + 0.5 * math.sin(t * (1 + k % 3) + k)
        brilho_radial(ctx, x, y, r.uniform(30, 70), rgb(cor), 0.25 + 0.25 * pul)
    # mesa
    ctx.set_source(gradiente_v(ctx, 0, 760, 0, 1200, [(0, rgb("#8a5a32")), (1, rgb("#5a3a1e"))]))
    ctx.rectangle(-500, 760, 3000, 500)
    ctx.fill()
    # caneca de cafe
    cx, cy = 760, 760
    preencher(ctx, lambda: (ctx.move_to(cx - 90, cy - 220), ctx.line_to(cx + 90, cy - 220), ctx.line_to(cx + 80, cy), ctx.line_to(cx - 80, cy),
                            ctx.close_path()), rgb("#c8322e"), rgb("#6a1210"), 4)
    ctx.arc(cx + 100, cy - 120, 50, -math.pi / 2, math.pi / 2)
    ctx.set_source_rgba(*rgb("#c8322e"))
    ctx.set_line_width(22)
    ctx.stroke()
    preencher(ctx, lambda: (ctx.save(), ctx.translate(cx, cy - 220), ctx.scale(1.0, 0.22), ctx.arc(0, 0, 90, 0, 2 * math.pi), ctx.restore()),
              rgb("#4a2a14"), rgb("#6a1210"), 3)
    for k in range(3):                      # vapor
        ph = t * 1.2 + k * 2.1
        ctx.move_to(cx - 40 + k * 40, cy - 250)
        ctx.curve_to(cx - 70 + k * 40 + 20 * math.sin(ph), cy - 320, cx - 10 + k * 40 - 20 * math.sin(ph), cy - 380, cx - 40 + k * 40, cy - 450)
        ctx.set_source_rgba(1, 1, 1, 0.22)
        ctx.set_line_width(14)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    # fatia de panetone
    px, py = 1180, 760
    preencher(ctx, lambda: (ctx.move_to(px - 170, py), ctx.line_to(px + 170, py), ctx.line_to(px + 120, py - 250), ctx.curve_to(px + 60, py - 320,
                                                                                                                     px - 60, py - 320, px - 120, py - 250),
                            ctx.close_path()), rgb("#f2c86a"), rgb("#9a6a22"), 4)
    preencher(ctx, lambda: (ctx.move_to(px - 120, py - 250), ctx.curve_to(px - 60, py - 320, px + 60, py - 320, px + 120, py - 250),
                            ctx.curve_to(px + 60, py - 280, px - 60, py - 280, px - 120, py - 250)), rgb("#8a4a1a"), None)
    for k in range(16):
        rr = random.Random(30 + k)
        preencher(ctx, lambda: ctx.arc(px + rr.uniform(-110, 110), py - rr.uniform(20, 230), rr.uniform(7, 11), 0, 2 * math.pi),
                  rgb(rr.choice(["#c8322e", "#3a8a3a", "#6a3a1a", "#e09a2a"])), None)


def c_duas_cameras(ctx, t, spec):
    papel(ctx, t)
    ctx.move_to(960, 120)
    ctx.line_to(960, 980)
    ctx.set_source_rgba(*rgb("#8a6a3a", 0.6))
    ctx.set_line_width(4)
    ctx.set_dash([18, 12])
    ctx.stroke()
    ctx.set_dash([])
    texto(ctx, "MATEUS", 480, 200, 92, "#6a3a1a", "Cardo", negrito=True)
    texto(ctx, "o lado de José", 480, 260, 46, "#8a5a2a", "Crimson Text", italico=True)
    texto(ctx, "LUCAS", 1440, 200, 92, "#6a3a1a", "Cardo", negrito=True)
    texto(ctx, "o lado de Maria", 1440, 260, 46, "#8a5a2a", "Crimson Text", italico=True)


def c_gruta(ctx, t, spec):
    ctx.set_source(gradiente_v(ctx, 0, -300, 0, 1000, [(0, rgb("#140e0a")), (1, rgb("#3a2a1e"))]))
    ctx.rectangle(-500, -400, 3000, 1500)
    ctx.fill()
    r = random.Random(13)
    for k in range(26):
        x, y = r.uniform(-200, 2100), r.uniform(-100, 900)
        w, h = r.uniform(160, 380), r.uniform(120, 300)
        pts = [(x + math.cos(a) * w * r.uniform(0.7, 1.1), y + math.sin(a) * h * r.uniform(0.7, 1.1)) for a in
               [i * 2 * math.pi / 7 for i in range(7)]]
        preencher(ctx, lambda: curva_suave(ctx, pts), mix(rgb("#4a3828"), rgb("#6a5440"), r.random()), None)
    brilho_radial(ctx, 960, 760, 560, rgb("#ffb860"), 0.38 + 0.03 * math.sin(t * 5))
    ctx.set_source(gradiente_v(ctx, 0, 900, 0, 1200, [(0, rgb("#5a4632")), (1, rgb("#3a2c20"))]))
    ctx.rectangle(-500, 900, 3000, 400)
    ctx.fill()
    if spec.get("estrela_prata"):
        cx, cy = 960, 990
        pts = []
        for k in range(28):
            a = -math.pi / 2 + k * math.pi / 14
            rr = 70 if k % 2 == 0 else 34
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.35))
        preencher(ctx, lambda: (ctx.move_to(*pts[0]), [ctx.line_to(*p) for p in pts[1:]], ctx.close_path()), rgb("#e8e8f0"), rgb("#8a8a9a"), 3)


def c_ceu_estrelado(ctx, t, spec):
    ctx.set_source(gradiente_v(ctx, 0, -300, 0, 1000, [(0, rgb("#03061a")), (0.6, rgb("#0e1a3e")), (1, rgb("#1e2e5a"))]))
    ctx.rectangle(-500, -400, 3000, 1600)
    ctx.fill()
    # via lactea
    ctx.save()
    ctx.translate(960, 420)
    ctx.rotate(-0.35)
    for k in range(14):
        brilho_radial(ctx, -900 + k * 140, math.sin(k) * 30, 200, rgb("#c8c8ff"), 0.06)
    ctx.restore()
    estrelas_ceu(ctx, -500, -300, 2500, 940, t, n=520, sem=19)
    pl = spec.get("planetas")
    if pl:
        u = suave((t - pl.get("t0", 0)) / max(0.1, pl.get("t1", 8) - pl.get("t0", 0)))
        for nome, (a, b), cor, rr in (("Júpiter", pl["jupiter"], "#ffe6b0", 15), ("Saturno", pl["saturno"], "#f0d890", 11)):
            x = a[0] + (b[0] - a[0]) * u
            y = a[1] + (b[1] - a[1]) * u
            brilho_radial(ctx, x, y, rr * 7, rgb(cor), 0.5)
            preencher(ctx, lambda: ctx.arc(x, y, rr, 0, 2 * math.pi), rgb(cor), None)
            if nome == "Saturno":
                ctx.save()
                ctx.translate(x, y)
                ctx.scale(1.0, 0.32)
                ctx.arc(0, 0, rr * 2.0, 0, 2 * math.pi)
                ctx.restore()
                ctx.set_source_rgba(*rgb("#f0d890", 0.8))
                ctx.set_line_width(3)
                ctx.stroke()
            if pl.get("nomes", True):
                texto(ctx, nome, x, y + (62 if nome == "Júpiter" else -40), 40, "#e8e0c8", "Crimson Text", italico=True, alfa=0.9)
    if spec.get("cometa"):
        cx, cy = spec.get("cometa_xy", (1300, 260))
        g = cairo.LinearGradient(cx, cy, cx - 520, cy - 180)
        g.add_color_stop_rgba(0, 0.9, 0.95, 1, 0.75)
        g.add_color_stop_rgba(1, 0.9, 0.95, 1, 0.0)
        ctx.move_to(cx, cy - 10)
        ctx.line_to(cx - 520, cy - 230)
        ctx.line_to(cx - 540, cy - 140)
        ctx.line_to(cx, cy + 10)
        ctx.close_path()
        ctx.set_source(g)
        ctx.fill()
        brilho_radial(ctx, cx, cy, 60, rgb("#e8f4ff"), 0.8)
    if spec.get("estrela"):
        ex, ey = spec.get("estrela_xy", (960, 300))
        raios_de_luz(ctx, ex, ey, 1.8, t, alfa=0.14, n=9, larg=0.6)
        desenhar_estrela(ctx, ex, ey, spec.get("estrela_escala", 1.6), t, 1.0)
    hor = spec.get("horizonte", "morros")
    if hor:
        colinas(ctx, [(170, rgb("#0a1022"), 50)], 1000, sem=33)
        if hor == "casa":
            casinha(ctx, 860, 900, 220, 150, rgb("#1a2238"), janela=True, luz_janela=True, porta=False, t=t)
        elif hor == "magos":
            for k, x in enumerate((700, 820, 940)):
                preencher(ctx, lambda: (ctx.move_to(x - 20, 905), ctx.line_to(x - 26, 800), ctx.arc(x, 790, 26, math.pi, 0), ctx.line_to(x + 20, 905),
                                        ctx.close_path()), rgb("#0a1022"), None)
                preencher(ctx, lambda: ctx.arc(x, 760, 18, 0, 2 * math.pi), rgb("#0a1022"), None)


def c_pergaminho(ctx, t, spec):
    papel(ctx, t, sem=spec.get("sem", 3))


def c_pedra(ctx, t, spec):
    ctx.set_source(gradiente_v(ctx, 0, -300, 0, 1200, [(0, rgb("#2a2622")), (1, rgb("#4a423a"))]))
    ctx.rectangle(-500, -400, 3000, 1700)
    ctx.fill()
    x0, y0, x1, y1 = 260, 120, 1660, 960
    preencher(ctx, lambda: ret_arred(ctx, x0, y0, x1 - x0, y1 - y0, 18), rgb("#b8b0a2"), rgb("#5a544a"), 6)
    r = random.Random(7)
    for k in range(70):
        brilho_radial(ctx, r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(30, 120), rgb("#6a6458"), 0.08)
    for k in range(8):                       # rachaduras
        ctx.move_to(r.uniform(x0, x1), y0 if k % 2 else y1)
        for j in range(4):
            ctx.rel_line_to(r.uniform(-40, 40), (60 if k % 2 else -60))
        ctx.set_source_rgba(0.25, 0.22, 0.2, 0.5)
        ctx.set_line_width(2)
        ctx.stroke()
    linhas = spec.get("linhas_gregas", [])
    for i, ln in enumerate(linhas):
        y = 230 + i * 92
        texto(ctx, ln, 960, y + 2, 56, (1, 1, 1, 0.35), "Cardo", negrito=True)
        texto(ctx, ln, 960, y, 56, "#4a443a", "Cardo", negrito=True)


def c_mapa(ctx, t, spec):
    papel(ctx, t, sem=9)
    M = MAPAS[spec.get("mapa", "israel")]
    proj = projetor(M)
    agua = rgb("#9ab8c0")
    cont_agua = rgb("#5a7a88")
    if M.get("mar_poligono"):
        pts = [proj(*p) for p in M["mar_poligono"]]
        preencher(ctx, lambda: (ctx.move_to(*pts[0]), [ctx.line_to(*p) for p in pts[1:]], ctx.close_path()), agua, cont_agua, 3)
        for k in range(1, 4):               # linhas de onda ao longo da costa
            ctx.save()
            ctx.move_to(*pts[0])
            [ctx.line_to(*p) for p in pts[1:]]
            ctx.close_path()
            ctx.clip()
            ctx.move_to(*pts[0])
            [ctx.line_to(*p) for p in pts[1:]]
            ctx.close_path()
            ctx.set_source_rgba(*cont_agua[:3], 0.25 / k)
            ctx.set_line_width(k * 22)
            ctx.stroke()
            ctx.restore()
    for ilha in M.get("ilhas", []):
        pts = [proj(*p) for p in ilha]
        preencher(ctx, lambda: curva_suave(ctx, pts), rgb(PAPEL), cont_agua, 2.5)
    for lago in M.get("lagos", []):
        pts = [proj(*p) for p in lago]
        preencher(ctx, lambda: curva_suave(ctx, pts), agua, cont_agua, 2.5)
    for rio in M.get("rios", []):
        pts = [proj(*p) for p in rio]
        curva_suave(ctx, pts, fechar=False)
        ctx.set_source_rgba(*cont_agua)
        ctx.set_line_width(4)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    for nome, (lon, lat), tam, ital in M.get("rotulos_agua", []):
        x, y = proj(lon, lat)
        texto(ctx, nome, x, y, tam, "#4a6a78", "Crimson Text", italico=ital)
    for nome, (lon, lat), tam in M.get("regioes", []):
        x, y = proj(lon, lat)
        texto(ctx, nome, x, y, tam, (0.42, 0.3, 0.16, 0.55), "Cardo", negrito=True)
    # rotas animadas
    for rota in spec.get("rotas", []):
        pts = [proj(*M["lugares"][p]) if isinstance(p, str) else proj(*p) for p in rota["pts"]]
        u = suave((t - rota.get("t0", 0)) / max(0.1, rota.get("t1", 4) - rota.get("t0", 0)))
        comp = [0.0]
        for a, b in zip(pts, pts[1:]):
            comp.append(comp[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        alvo = comp[-1] * u
        ctx.move_to(*pts[0])
        ponta = pts[0]
        for k in range(1, len(pts)):
            if comp[k] <= alvo:
                ctx.line_to(*pts[k])
                ponta = pts[k]
            else:
                f_ = (alvo - comp[k - 1]) / max(1e-6, comp[k] - comp[k - 1])
                ponta = (pts[k - 1][0] + (pts[k][0] - pts[k - 1][0]) * f_, pts[k - 1][1] + (pts[k][1] - pts[k - 1][1]) * f_)
                ctx.line_to(*ponta)
                break
        ctx.set_source_rgba(*rgb(rota.get("cor", "#b8322a")))
        ctx.set_line_width(rota.get("larg", 9))
        ctx.set_dash([26, 16])
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
        ctx.set_dash([])
        if 0 < u < 1:
            brilho_radial(ctx, ponta[0], ponta[1], 40, rgb(rota.get("cor", "#b8322a")), 0.5)
        if u > 0.98 and rota.get("rotulo"):
            mx, my = rota.get("rotulo_xy", ((pts[0][0] + pts[-1][0]) / 2 + 60, (pts[0][1] + pts[-1][1]) / 2))
            k_ = suave((t - rota.get("t1", 4)) / 0.5)
            ctx.save()
            ctx.translate(mx, my)
            ctx.scale(0.7 + 0.3 * k_, 0.7 + 0.3 * k_)
            w = largura_texto(ctx, rota["rotulo"], 54, "Cardo", True) + 50
            preencher(ctx, lambda: ret_arred(ctx, -w / 2, -48, w, 70, 14), (0.97, 0.93, 0.83, k_), (0.55, 0.2, 0.12, k_), 3)
            texto(ctx, rota["rotulo"], 0, 6, 54, (0.55, 0.16, 0.1, k_), "Cardo", negrito=True)
            ctx.restore()
    for nome in spec.get("cidades", M.get("cidades_padrao", [])):
        lon, lat = M["lugares"][nome]
        x, y = proj(lon, lat)
        destaque = nome in spec.get("destacar", [])
        rr = 13 if destaque else 9
        if destaque:
            brilho_radial(ctx, x, y, 50 + 6 * math.sin(t * 3), rgb("#ffd27a"), 0.6)
        preencher(ctx, lambda: ctx.arc(x, y, rr, 0, 2 * math.pi), rgb("#8a2a1a" if destaque else "#5a3a1a"), rgb("#f4e6c4"), 3)
        dx, dy, al = M.get("ajuste_rotulo", {}).get(nome, (22, 10, "e"))
        texto(ctx, nome, x + dx, y + dy, 50 if destaque else 40, "#3a2410" if destaque else "#5a3a1a", "Crimson Text", negrito=destaque, alinhar=al)
    # rosa dos ventos
    rx, ry = M.get("rosa", (1720, 900))
    for k in range(8):
        a = k * math.pi / 4
        rr = 60 if k % 2 == 0 else 32
        preencher(ctx, lambda: (ctx.move_to(rx, ry), ctx.line_to(rx + math.cos(a - 0.18) * rr * 0.35, ry + math.sin(a - 0.18) * rr * 0.35),
                                ctx.line_to(rx + math.cos(a) * rr, ry + math.sin(a) * rr),
                                ctx.line_to(rx + math.cos(a + 0.18) * rr * 0.35, ry + math.sin(a + 0.18) * rr * 0.35), ctx.close_path()),
                  rgb("#8a5a2a" if k % 2 == 0 else "#b8945a"), rgb("#5a3a1a"), 1.5)
    texto(ctx, "N", rx, ry - 70, 34, "#5a3a1a", "Cardo", negrito=True)


def projetor(M):
    lon0, lon1, lat0, lat1 = M["caixa"]
    latm = math.radians((lat0 + lat1) / 2)
    w_u = (lon1 - lon0) * math.cos(latm)
    h_u = lat1 - lat0
    esc = min(1800 / w_u, 960 / h_u)
    ox = 960 - w_u * esc / 2
    oy = 540 - h_u * esc / 2

    def p(lon, lat):
        return (ox + (lon - lon0) * math.cos(latm) * esc, oy + (lat1 - lat) * esc)
    return p


MAPAS = {
    "israel": dict(
        caixa=(33.6, 36.8, 31.05, 33.25),
        mar_poligono=[(33.0, 31.0), (34.25, 31.25), (34.45, 31.5), (34.55, 31.67), (34.75, 32.05), (34.89, 32.5), (34.95, 32.82),
                      (35.07, 32.93), (35.1, 33.3), (33.0, 33.3)],
        lagos=[[(35.52, 32.88), (35.62, 32.9), (35.65, 32.8), (35.6, 32.72), (35.54, 32.76)],
               [(35.48, 31.78), (35.58, 31.76), (35.6, 31.5), (35.55, 31.15), (35.45, 31.25), (35.42, 31.55)]],
        rios=[[(35.57, 32.71), (35.6, 32.55), (35.55, 32.4), (35.58, 32.2), (35.53, 32.0), (35.56, 31.85), (35.54, 31.77)]],
        rotulos_agua=[("Mar Mediterrâneo", (33.95, 32.62), 44, True), ("Mar da Galileia", (36.2, 32.86), 34, True),
                      ("Rio Jordão", (36.0, 32.3), 34, True), ("Mar Morto", (36.0, 31.42), 34, True)],
        regioes=[("GALILEIA", (34.95, 32.98), 64), ("SAMARIA", (34.92, 32.28), 56), ("JUDEIA", (34.82, 31.42), 64)],
        lugares={"Nazaré": (35.30, 32.70), "Jerusalém": (35.23, 31.78), "Belém": (35.20, 31.70), "Jericó": (35.44, 31.86),
                 "Ein Karem": (35.16, 31.77), "Séforis": (35.28, 32.75), "vale1": (35.50, 32.45), "vale2": (35.52, 32.1)},
        cidades_padrao=["Nazaré", "Jerusalém", "Belém", "Jericó"],
        ajuste_rotulo={"Belém": (22, 40, "e"), "Jerusalém": (-22, -12, "d"), "Séforis": (-22, -10, "d")},
        rosa=(1700, 880)),
    "regiao": dict(
        caixa=(27.5, 49.5, 26.0, 37.4),
        mar_poligono=[(26.0, 31.0), (28.0, 31.0), (29.9, 31.2), (31.0, 31.6), (32.3, 31.3), (34.45, 31.5), (34.98, 32.82), (35.5, 33.9),
                      (35.8, 34.4), (35.8, 35.5), (36.2, 36.6), (34.5, 36.8), (32.5, 36.1), (30.6, 36.8), (28.2, 36.7), (26.0, 37.0)],
        ilhas=[[(32.3, 35.05), (33.5, 35.4), (34.6, 35.7), (34.0, 34.65), (32.5, 34.7)]],
        lagos=[[(32.55, 30.1), (33.2, 29.4), (34.2, 28.0), (35.4, 26.0), (36.6, 26.0), (35.1, 28.2), (34.6, 29.2), (34.9, 29.55),
                (34.4, 28.6), (33.6, 28.3), (32.6, 29.9)],
               [(47.9, 30.05), (49.6, 30.0), (49.6, 26.0), (48.4, 27.6), (48.0, 29.2)],
               [(35.48, 31.78), (35.58, 31.76), (35.6, 31.5), (35.55, 31.15), (35.45, 31.25), (35.42, 31.55)]],
        rios=[[(31.2, 30.05), (31.3, 29.0), (30.8, 28.0), (31.0, 27.0), (32.0, 26.0)],
              [(31.2, 30.05), (30.2, 31.2)], [(31.2, 30.05), (31.8, 31.4)],
              [(38.0, 37.3), (38.3, 36.0), (40.1, 35.0), (41.0, 34.4), (43.0, 33.4), (44.3, 32.6), (46.5, 31.0), (47.9, 30.1)],
              [(40.6, 37.4), (42.6, 36.4), (43.2, 35.3), (44.4, 33.3), (46.0, 32.0), (47.4, 31.0)]],
        rotulos_agua=[("Mar Mediterrâneo", (30.2, 33.2), 44, True), ("Mar Vermelho", (35.2, 26.6), 36, True), ("Nilo", (30.3, 28.3), 34, True),
                      ("Eufrates", (39.7, 35.6), 34, True), ("Tigre", (43.9, 34.8), 34, True)],
        regioes=[("EGITO", (29.6, 27.4), 70), ("JUDEIA", (34.4, 30.6), 52), ("DESERTO DA ARÁBIA", (40.8, 29.2), 56),
                 ("MESOPOTÂMIA", (44.5, 35.9), 56), ("PÉRSIA", (48.3, 33.4), 56)],
        lugares={"Babilônia": (44.42, 32.54), "Jerusalém": (35.23, 31.78), "Belém": (35.20, 31.70), "Egito": (31.25, 30.05),
                 "Damasco": (36.3, 33.5), "Palmira": (38.27, 34.56), "Mari": (40.9, 34.45), "Gaza": (34.45, 31.5),
                 "Alexandria": (29.9, 31.2), "Mênfis": (31.25, 29.85)},
        cidades_padrao=["Babilônia", "Jerusalém", "Damasco", "Mênfis"],
        ajuste_rotulo={"Jerusalém": (-22, -14, "d"), "Belém": (22, 34, "e"), "Damasco": (22, -10, "e")},
        rosa=(1760, 920)),
    "imperio": dict(
        caixa=(-6.5, 42.5, 28.5, 47.5),
        mar_poligono=[(-5.6, 36.0), (-2.0, 35.2), (3.0, 36.8), (9.8, 37.3), (11.1, 36.8), (10.2, 34.5), (13.0, 32.9), (15.5, 31.6), (19.0, 30.3),
                      (20.1, 32.2), (22.5, 32.8), (25.0, 31.8), (29.9, 31.2), (32.3, 31.3), (34.45, 31.5), (35.0, 32.9), (35.5, 33.9),
                      (35.9, 35.4), (36.1, 36.6), (34.5, 36.8), (32.5, 36.1), (30.6, 36.8), (28.2, 36.7), (27.2, 37.9), (26.3, 39.4),
                      (26.6, 40.4), (24.0, 40.8), (23.0, 40.6), (22.9, 39.4), (24.0, 38.2), (23.1, 36.4), (21.7, 36.8), (21.1, 37.9),
                      (20.2, 39.6), (19.4, 41.0), (18.5, 42.4), (16.4, 43.5), (13.7, 45.6), (12.3, 45.4), (12.6, 44.0), (13.9, 42.6),
                      (16.0, 41.4), (18.5, 40.1), (17.2, 40.4), (16.5, 39.0), (15.6, 38.0), (16.2, 38.9), (15.7, 40.0), (14.3, 40.8),
                      (12.4, 41.7), (10.5, 42.9), (8.9, 44.4), (7.3, 43.7), (5.4, 43.3), (3.2, 43.3), (3.2, 42.0), (0.3, 40.5),
                      (-0.4, 39.4), (0.2, 38.7), (-0.5, 37.6), (-2.4, 36.8), (-4.4, 36.7)],
        ilhas=[[(12.4, 38.1), (15.6, 38.3), (15.1, 36.7)], [(8.4, 41.2), (9.8, 41.0), (9.6, 39.1), (8.4, 38.9)],
               [(8.6, 43.0), (9.5, 43.0), (9.2, 41.4), (8.7, 41.6)], [(23.5, 35.55), (26.3, 35.3), (26.0, 35.0), (23.6, 35.2)],
               [(32.3, 35.05), (33.5, 35.4), (34.6, 35.7), (34.0, 34.65), (32.5, 34.7)]],
        rotulos_agua=[("Mar Mediterrâneo", (18.0, 34.3), 52, True)],
        regioes=[("IMPÉRIO ROMANO", (17.0, 45.3), 76)],
        lugares={"Roma": (12.5, 41.9), "Judeia": (35.2, 31.7), "Egito": (30.5, 29.0), "Atenas": (23.7, 37.98)},
        cidades_padrao=["Roma", "Judeia"],
        ajuste_rotulo={"Judeia": (22, 44, "e")},
        rosa=(1760, 200)),
}


def c_linha_tempo(ctx, t, spec):
    papel(ctx, t, sem=5)
    anos = spec.get("anos", (-10, 10))
    x0, x1, y = 200, 1720, 560

    def X(a):
        # nao existe ano zero: 1 a.C. e seguido de 1 d.C.
        aa = a + (1 if a < 0 else 0) if spec.get("sem_zero", True) else a
        return x0 + (aa - anos[0] - (1 if anos[0] < 0 else 0)) / (anos[1] - anos[0] - 1) * (x1 - x0)
    ctx.move_to(x0 - 40, y)
    ctx.line_to(x1 + 40, y)
    ctx.set_source_rgba(*rgb("#5a3a1a"))
    ctx.set_line_width(7)
    ctx.stroke()
    for a in range(anos[0], anos[1] + 1):
        if a == 0:
            continue
        xx = X(a)
        grande = a % 5 == 0
        ctx.move_to(xx, y - (24 if grande else 12))
        ctx.line_to(xx, y + (24 if grande else 12))
        ctx.set_line_width(4 if grande else 2.5)
        ctx.stroke()
        if grande:
            texto(ctx, f"{abs(a)} {'a.C.' if a < 0 else 'd.C.'}", xx, y + 70, 40, "#5a3a1a", "Crimson Text")
    xm = (X(-1) + X(1)) / 2                 # virada de a.C. para d.C.
    ctx.move_to(xm, y - 60)
    ctx.line_to(xm, y + 60)
    ctx.set_source_rgba(*rgb("#8a5a2a", 0.7))
    ctx.set_line_width(3)
    ctx.set_dash([10, 8])
    ctx.stroke()
    ctx.set_dash([])
    texto(ctx, "a.C.", xm - 20, y - 70, 40, "#8a5a2a", "Cardo", negrito=True, alinhar="d")
    texto(ctx, "d.C.", xm + 20, y - 70, 40, "#8a5a2a", "Cardo", negrito=True, alinhar="e")
    for m in spec.get("marcas", []):
        k = suave((t - m.get("t", 0)) / 0.5)
        if k <= 0:
            continue
        if "de" in m:
            xa, xb = X(m["de"]), X(m["ate"])
            preencher(ctx, lambda: ret_arred(ctx, xa, y - 40, xb - xa, 80, 14), rgb(m.get("cor", "#e0b040"), 0.45 * k), None)
            texto(ctx, m["rotulo"], (xa + xb) / 2, y + m.get("dy", 150), m.get("tam", 56), (0.45, 0.25, 0.05, k), "Cardo", negrito=True)
            continue
        xx = X(m["ano"])
        alto = m.get("alto", True)
        yy = y - 190 if alto else y + 200
        ctx.move_to(xx, y)
        ctx.line_to(xx, yy + (30 if alto else -30))
        ctx.set_source_rgba(*rgb(m.get("cor", "#a8322a"))[:3], k)
        ctx.set_line_width(4)
        ctx.stroke()
        preencher(ctx, lambda: ctx.arc(xx, y, 14, 0, 2 * math.pi), rgb(m.get("cor", "#a8322a"), k), (1, 1, 1, k), 3)
        linhas = m["rotulo"].split("\n")
        for i, ln in enumerate(linhas):
            texto(ctx, ln, xx, yy + i * 58 - (len(linhas) - 1) * 58 * (1 if alto else 0), m.get("tam", 54),
                  (0.3, 0.16, 0.06, k), "Cardo", negrito=i == 0)


def c_calendario(ctx, t, spec):
    ctx.set_source(gradiente_v(ctx, 0, -300, 0, 1200, [(0, rgb("#3a2418")), (1, rgb("#5a3a26"))]))
    ctx.rectangle(-500, -400, 3000, 1700)
    ctx.fill()
    for k in range(30):
        r = random.Random(k)
        brilho_radial(ctx, r.uniform(-100, 2000), r.uniform(-50, 1100), r.uniform(30, 70), rgb(r.choice(["#ffcf6a", "#ff8a5a", "#ffe08a"])), 0.18)
    vira = suave((t - spec.get("vira_t", 1e9)) / 0.8)
    ctx.save()
    ctx.translate(960, 150)
    ctx.scale(1.0, max(0.02, 1 - vira))
    preencher(ctx, lambda: ret_arred(ctx, -330, 0, 660, 780, 26), rgb("#f6efe0"), rgb("#8a7a5a"), 5)
    preencher(ctx, lambda: (ctx.new_path(), ret_arred(ctx, -330, 0, 660, 200, 26), ctx.rectangle(-330, 120, 660, 80)), rgb("#b8282e"), None)
    texto(ctx, "DEZEMBRO", 0, 135, 92, "#ffffff", "Cardo", negrito=True)
    texto(ctx, "25", 0, 620, 400, "#3a2a1a", "Cardo", negrito=True)
    for x in (-200, 200):
        preencher(ctx, lambda: ctx.arc(x, 0, 22, 0, 2 * math.pi), rgb("#6a6a70"), rgb("#2a2a30"), 3)
    ctx.restore()


def c_aconchego_noite(ctx, t, spec):
    c_aconchego(ctx, t, spec)


def casa_corte(ctx, t, spec):
    """corte de uma casa simples da Judeia: plataforma da familia, canto dos animais com manjedouras e o comodo de hospedes"""
    papel(ctx, t, sem=12)
    pedra = rgb("#c8b088")
    cont = rgb("#5a4028")
    # chao e paredes
    preencher(ctx, lambda: ctx.rectangle(240, 300, 1440, 620), rgb("#efe2c2"), cont, 5)
    preencher(ctx, lambda: (ctx.move_to(200, 310), ctx.line_to(960, 150), ctx.line_to(1720, 310), ctx.close_path()), rgb("#b89a6a"), cont, 5)
    # comodo de hospedes (em cima, a direita)
    preencher(ctx, lambda: ctx.rectangle(980, 300, 700, 250), rgb("#e8d6b0"), cont, 4)
    # plataforma da familia (mais alta) a direita
    preencher(ctx, lambda: ctx.rectangle(860, 760, 820, 160), pedra, cont, 4)
    # canto dos animais (mais baixo) a esquerda
    preencher(ctx, lambda: ctx.rectangle(240, 840, 620, 80), escurece(pedra, 0.12), cont, 4)
    # manjedouras cavadas na borda da plataforma
    for x in (770, 690):
        preencher(ctx, lambda: (ctx.move_to(x - 50, 760), ctx.line_to(x + 50, 760), ctx.line_to(x + 36, 840), ctx.line_to(x - 36, 840), ctx.close_path()),
                  rgb("#a88a5a"), cont, 3)
        for k in range(6):
            ctx.move_to(x - 40 + k * 16, 764)
            ctx.line_to(x - 46 + k * 16 + 10, 740)
            ctx.set_source_rgba(*rgb("#cfae5a"))
            ctx.set_line_width(3)
            ctx.stroke()
    # escada para o terraco
    for k in range(6):
        preencher(ctx, lambda: ctx.rectangle(260 + k * 0, 760 - k * 70, 110 - k * 0, 14), rgb("#8a6a3a"), cont, 2)
    ctx.move_to(260, 840)
    ctx.line_to(260, 360)
    ctx.move_to(370, 840)
    ctx.line_to(370, 360)
    ctx.set_source_rgba(*cont)
    ctx.set_line_width(6)
    ctx.stroke()


def gente_silhueta(ctx, x, y, s, cor, sem=0, t=0):
    preencher(ctx, lambda: (ctx.save(), ctx.translate(x, y + 60 * s), ctx.scale(1.0, 1.1), ctx.arc(0, 0, 36 * s, math.pi, 2 * math.pi), ctx.restore()),
              cor, None)
    preencher(ctx, lambda: ctx.arc(x, y + 2 * math.sin(t * 1.3 + sem) * s, 21 * s, 0, 2 * math.pi), cor, None)


CENARIOS = {
    "belem_ext": c_belem_ext, "nazare_ext": c_nazare_ext, "estrada": c_estrada, "palacio": c_palacio, "roma": c_roma,
    "deserto": c_deserto, "egito": c_egito, "oficina": c_oficina, "patio_templo": c_patio_templo, "palco": c_palco,
    "escritorio": c_escritorio, "aconchego": c_aconchego, "duas_cameras": c_duas_cameras, "gruta": c_gruta,
    "ceu_estrelado": c_ceu_estrelado, "pergaminho": c_pergaminho, "pedra": c_pedra, "mapa": c_mapa, "linha_tempo": c_linha_tempo,
    "calendario": c_calendario, "casa_corte": casa_corte,
}
FRENTE = {"palco": palco_frente}


# ====================================================================== objetos extras
def desenhar_porco(ctx, x, chao, s, t, f=1, sem=0):
    rosa = rgb("#f2a6a8")
    cont = rgb("#a85a62")
    bal = 2 * s * math.sin(t * 2.2 + sem)
    for dx in (-30, -12, 14, 32):
        ctx.move_to(x + dx * s, chao - 30 * s)
        ctx.line_to(x + dx * s, chao)
        ctx.set_source_rgba(*escurece(rosa, 0.15))
        ctx.set_line_width(12 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    preencher(ctx, lambda: (ctx.save(), ctx.translate(x, chao - 62 * s + bal), ctx.scale(1.0, 0.68), ctx.arc(0, 0, 62 * s, 0, 2 * math.pi), ctx.restore()),
              rosa, cont, 3 * s)
    ctx.move_to(x - f * 60 * s, chao - 70 * s + bal)
    ctx.curve_to(x - f * 90 * s, chao - 90 * s, x - f * 70 * s, chao - 110 * s, x - f * 84 * s, chao - 100 * s + 6 * s * math.sin(t * 4))
    ctx.set_source_rgba(*cont)
    ctx.set_line_width(4 * s)
    ctx.stroke()
    hx, hy = x + f * 58 * s, chao - 78 * s + bal
    preencher(ctx, lambda: ctx.arc(hx, hy, 36 * s, 0, 2 * math.pi), rosa, cont, 3 * s)
    for dx in (-18, 14):
        preencher(ctx, lambda: (ctx.move_to(hx + dx * s, hy - 26 * s), ctx.line_to(hx + (dx - 10) * s, hy - 56 * s), ctx.line_to(hx + (dx + 14) * s, hy - 32 * s),
                                ctx.close_path()), escurece(rosa, 0.08), cont, 2.5 * s)
    preencher(ctx, lambda: (ctx.save(), ctx.translate(hx + f * 26 * s, hy + 8 * s), ctx.scale(0.7, 1.0), ctx.arc(0, 0, 16 * s, 0, 2 * math.pi),
                            ctx.restore()), clareia(rosa, 0.1), cont, 2.5 * s)
    for dy in (-5, 5):
        preencher(ctx, lambda: ctx.arc(hx + f * 28 * s, hy + (8 + dy) * s, 3 * s, 0, 2 * math.pi), cont, None)
    for dx in (-10, 8):
        if not N.piscando(t, sem):
            preencher(ctx, lambda: ctx.arc(hx + dx * s, hy - 8 * s, 4.5 * s, 0, 2 * math.pi), (0.15, 0.1, 0.1, 1), None)
    ctx.arc(hx + f * 4 * s, hy + 14 * s, 9 * s, 0.2, math.pi - 0.2)
    ctx.set_source_rgba(*cont)
    ctx.set_line_width(2.5 * s)
    ctx.stroke()


def rotulo(ctx, o, t, k):
    """etiqueta de texto (com seta opcional) dentro da cena"""
    x, y = o.get("x", 960), o.get("y", 300)
    tam = o.get("tam", 50)
    fonte = o.get("fonte", "Crimson Text")
    neg = o.get("negrito", True)
    pop = 0.75 + 0.25 * N.P.suave(min(1.0, (t - o.get("t", 0)) / 0.35)) if o.get("t") is not None else 1.0
    linhas = o["texto"].split("\n")
    w = max(largura_texto(ctx, ln, tam, fonte, neg) for ln in linhas) + tam * 0.9
    h = tam * 1.25 * len(linhas) + tam * 0.35
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(o.get("ang", 0)))
    ctx.scale(pop, pop)
    if o.get("seta"):
        sx, sy = o["seta"][0] - x, o["seta"][1] - y
        ctx.move_to(0, 0)
        ctx.line_to(sx, sy)
        ctx.set_source_rgba(*rgb(o.get("cor_borda", "#6a3a1a"))[:3], k)
        ctx.set_line_width(4)
        ctx.stroke()
        preencher(ctx, lambda: ctx.arc(sx, sy, 8, 0, 2 * math.pi), rgb(o.get("cor_borda", "#6a3a1a"), k), None)
    if o.get("caixa", True):
        preencher(ctx, lambda: ret_arred(ctx, -w / 2, -h / 2, w, h, tam * 0.3), rgb(o.get("fundo", "#f8f0dc"), 0.95 * k),
                  rgb(o.get("cor_borda", "#6a3a1a"), k), 3.5)
    for i, ln in enumerate(linhas):
        texto(ctx, ln, 0, -h / 2 + tam * 0.18 + tam * 1.05 + i * tam * 1.25, tam, rgb(o.get("cor", "#3a2410"), k), fonte, negrito=neg,
              italico=o.get("italico", False), contorno=o.get("contorno"), larg_cont=o.get("larg_cont", 6))
    if o.get("risco") and t >= o["risco"]:           # risco vermelho por cima (mito desfeito)
        u = N.P.suave(min(1.0, (t - o["risco"]) / 0.35))
        ctx.move_to(-w / 2 - 10, h / 2 - 6)
        ctx.line_to(-w / 2 - 10 + (w + 20) * u, -h / 2 + 6 + (1 - u) * (h - 12))
        ctx.set_source_rgba(0.8, 0.1, 0.1, 0.9 * k)
        ctx.set_line_width(10)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    ctx.restore()


def balao(ctx, o, t, k):
    x, y = o.get("x", 960), o.get("y", 300)
    tam = o.get("tam", 54)
    txt = o["texto"]
    w = largura_texto(ctx, txt, tam, "Comic Relief", True) + tam
    h = tam * 1.6
    px, py = o.get("ponta", (x - 40, y + h))
    preencher(ctx, lambda: (ret_arred(ctx, x - w / 2, y - h / 2, w, h, h / 2), ctx.move_to(x - 20, y + h / 2 - 4), ctx.line_to(px, py),
                            ctx.line_to(x + 20, y + h / 2 - 4)), (1, 1, 1, k), (0.1, 0.1, 0.1, k), 3.5)
    texto(ctx, txt, x, y + tam * 0.35, tam, (0.1, 0.1, 0.1, k), "Comic Relief", negrito=True)


def placa(ctx, o, t, k):
    x, chao = o.get("x", 960), o.get("chao", CHAO)
    s = o.get("escala", 1.0)
    cai = o.get("cai")
    ang = 0.0
    if cai is not None and t > cai:
        ang = min(1.4, (t - cai) * 3.5) * o.get("cai_lado", 1)
    ctx.save()
    ctx.translate(x, chao)
    ctx.rotate(ang)
    ctx.move_to(0, 0)
    ctx.line_to(0, -230 * s)
    ctx.set_source_rgba(*rgb("#7a5536", k))
    ctx.set_line_width(12 * s)
    ctx.stroke()
    linhas = o["texto"].split("\n")
    tam = 46 * s
    w = max(largura_texto(ctx, ln, tam, "Comic Relief", True) for ln in linhas) + 40 * s
    h = len(linhas) * tam * 1.15 + 30 * s
    preencher(ctx, lambda: ctx.rectangle(-w / 2, -230 * s - h, w, h), rgb("#e8d0a0", k), rgb("#5a3a1a", k), 4 * s)
    for i, ln in enumerate(linhas):
        texto(ctx, ln, 0, -230 * s - h + 18 * s + tam * (i + 0.95), tam, rgb("#b8222a", k), "Comic Relief", negrito=True)
    ctx.restore()


def camera_antiga(ctx, o, t, k):
    x, y, s, f = o.get("x", 960), o.get("y", 500), o.get("escala", 1.0), o.get("olha", 1)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * f, s)
    for dx in (-60, 60):                     # tripe
        ctx.move_to(0, 60)
        ctx.line_to(dx, 330)
        ctx.set_source_rgba(*rgb("#4a3a2a", k))
        ctx.set_line_width(10)
        ctx.stroke()
    preencher(ctx, lambda: ret_arred(ctx, -90, -40, 170, 110, 14), rgb("#3a3a40", k), rgb("#111114", k), 4)
    for dx in (-50, 30):                     # rolos de filme girando
        preencher(ctx, lambda: ctx.arc(dx, -90, 46, 0, 2 * math.pi), rgb("#2a2a30", k), rgb("#111114", k), 4)
        for j in range(3):
            a = t * 3 + j * 2.094
            preencher(ctx, lambda: ctx.arc(dx + math.cos(a) * 24, -90 + math.sin(a) * 24, 8, 0, 2 * math.pi), rgb("#8a8a90", k), None)
    preencher(ctx, lambda: (ctx.move_to(80, -20), ctx.line_to(150, -40), ctx.line_to(150, 50), ctx.line_to(80, 30), ctx.close_path()),
              rgb("#2a2a30", k), rgb("#111114", k), 3)
    ctx.restore()


def jarro(ctx, o, t, k, x=None, y=None, s=None):
    x = o.get("x", 960) if x is None else x
    y = o.get("chao", CHAO) if y is None else y
    s = o.get("escala", 1.0) if s is None else s
    cc = rgb(o.get("cor", "#b5703c"))
    hh = 110 * s
    preencher(ctx, lambda: (ctx.move_to(x - 16 * s, y - hh), ctx.curve_to(x - 56 * s, y - hh * 0.7, x - 48 * s, y, x - 22 * s, y + 3 * s),
                            ctx.line_to(x + 22 * s, y + 3 * s), ctx.curve_to(x + 48 * s, y, x + 56 * s, y - hh * 0.7, x + 16 * s, y - hh),
                            ctx.close_path()), cc, escurece(cc, 0.45), 3 * s)


def presentes(ctx, o, t, k):
    x, chao, s = o.get("x", 960), o.get("chao", CHAO), o.get("escala", 1.0)
    rot = o.get("rotulos", False)
    for i, (nome, dx) in enumerate((("ouro", -270), ("incenso", 0), ("mirra", 270))):
        N.desenhar_presente_mago(ctx, nome, x + dx * s, chao - 40 * s, s * 2.2)
        if rot:
            kk = suave((t - rot[i]) / 0.4) if isinstance(rot, (list, tuple)) else 1.0
            if kk > 0:
                legenda = {"ouro": "Ouro\nrei", "incenso": "Incenso\nDeus", "mirra": "Mirra\nsofrimento"}[nome]
                rotulo(ctx, {"x": x + dx * s, "y": chao - 230 * s, "texto": legenda, "tam": 40 * s, "t": None}, t, kk * k)


def paes(ctx, o, t, k):
    x, chao, s = o.get("x", 960), o.get("chao", CHAO), o.get("escala", 1.0)
    for i, (dx, dy) in enumerate(((-150, 0), (0, -20), (150, 0), (-75, -70), (75, -70))):
        cx, cy = x + dx * s, chao + dy * s - 40 * s
        preencher(ctx, lambda: (ctx.save(), ctx.translate(cx, cy), ctx.scale(1.0, 0.55), ctx.arc(0, 0, 80 * s, 0, 2 * math.pi), ctx.restore()),
                  rgb("#d89a4a"), rgb("#8a5a1a"), 3 * s)
        for j in (-30, 0, 30):
            ctx.move_to(cx + (j - 12) * s, cy - 28 * s)
            ctx.line_to(cx + (j + 12) * s, cy - 6 * s)
            ctx.set_source_rgba(*rgb("#f4d090"))
            ctx.set_line_width(5 * s)
            ctx.stroke()


def zzz(ctx, o, t, k):
    x, y = o.get("x", 960), o.get("y", 400)
    for i in range(3):
        ph = (t * 0.6 + i / 3) % 1.0
        texto(ctx, "z", x + ph * 60 + i * 10, y - ph * 120, 40 + ph * 30, (0.95, 0.95, 1.0, (1 - ph) * k), "Comic Relief", negrito=True)


def anjinhos(ctx, o, t, k):
    """multidao do exercito do ceu: muitos anjos pequenos brilhando"""
    r = random.Random(o.get("sem", 3))
    n = o.get("n", 26)
    for i in range(n):
        x = r.uniform(o.get("x0", 100), o.get("x1", 1820))
        y = r.uniform(o.get("y0", 60), o.get("y1", 520))
        s = r.uniform(0.28, 0.42)
        kk = suave((t - o.get("t", 0) - i * 0.06) / 0.5) * k
        if kk <= 0:
            continue
        ctx.push_group()
        N.desenhar_figura(ctx, {"id": f"anjinho{i}", "tipo_p": "anjo", "x": x, "chao": y + 330 * s, "escala": s, "olha": 1 if x < 960 else -1,
                                "acoes": [{"t": 0, "acao": "cantar" if o.get("cantam") else "parado"}]}, t + i, 0)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(kk)


def coracao(ctx, o, t, k):
    x, y, s = o.get("x", 960), o.get("y", 500), o.get("escala", 1.0) * (1 + 0.05 * math.sin(t * 3))
    brilho_radial(ctx, x, y, 160 * s, rgb("#ffb8a0"), 0.5 * k)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.move_to(0, 40)
    ctx.curve_to(-90, -20, -50, -90, 0, -46)
    ctx.curve_to(50, -90, 90, -20, 0, 40)
    ctx.close_path()
    ctx.set_source_rgba(0.9, 0.3, 0.35, 0.85 * k)
    ctx.fill()
    ctx.restore()


def texto_cena(ctx, o, t, k):
    """texto livre (citacoes no pergaminho): aparece linha a linha"""
    x, y = o.get("x", 960), o.get("y", 400)
    tam = o.get("tam", 64)
    fonte = o.get("fonte", "Crimson Text")
    linhas = o["linhas"] if "linhas" in o else quebrar(ctx, o["texto"], tam, o.get("larg", 1400), fonte, o.get("negrito", False), o.get("italico", False))
    passo = o.get("passo", 0.0)
    for i, ln in enumerate(linhas):
        kk = suave((t - o.get("t", 0) - i * passo) / 0.5) * k if passo else k
        if kk <= 0:
            continue
        texto(ctx, ln, x, y + i * tam * o.get("entre", 1.3), tam, rgb(o.get("cor", "#3a2410"), kk), fonte, negrito=o.get("negrito", False),
              italico=o.get("italico", False), alinhar=o.get("alinhar", "c"))


def destaque_palavra(ctx, o, t, k):
    """palavra que acende (ex.: SALVADOR na pedra de Priene)"""
    x, y, tam = o.get("x", 960), o.get("y", 500), o.get("tam", 80)
    pul = 0.5 + 0.5 * math.sin(t * 3)
    brilho_radial(ctx, x, y - tam * 0.35, tam * 2.6, rgb(o.get("brilho", "#ffd27a")), (0.45 + 0.15 * pul) * k)
    texto(ctx, o["texto"], x, y, tam, rgb(o.get("cor", "#fff2c8"), k), o.get("fonte", "Cardo"), negrito=True, contorno=o.get("contorno", "#5a3a10"),
          larg_cont=o.get("larg_cont", 8))
    if o.get("sub"):
        texto(ctx, o["sub"], x, y + tam * 0.95, tam * 0.6, rgb(o.get("cor_sub", "#3a2208"), k), "Crimson Text", negrito=True, italico=True,
              contorno="#f6ecd4", larg_cont=7)


def camelo_ou(ctx, o, t, k):
    pass


def mesa(ctx, o, t, k):
    x, chao, s = o.get("x", 960), o.get("chao", CHAO), o.get("escala", 1.0)
    preencher(ctx, lambda: ctx.rectangle(x - 260 * s, chao - 250 * s, 520 * s, 30 * s), rgb("#8a5a32"), rgb("#4a2a12"), 3 * s)
    for dx in (-230, 210):
        preencher(ctx, lambda: ctx.rectangle(x + dx * s, chao - 222 * s, 22 * s, 222 * s), rgb("#7a4a26"), rgb("#4a2a12"), 3 * s)
    if o.get("rolo", True):
        preencher(ctx, lambda: ctx.rectangle(x - 150 * s, chao - 268 * s, 300 * s, 22 * s), rgb("#efe0b8"), rgb("#9a7a4a"), 2 * s)
        for dx in (-150, 150):
            preencher(ctx, lambda: ctx.arc(x + dx * s, chao - 257 * s, 16 * s, 0, 2 * math.pi), rgb("#d8c090"), rgb("#8a6a3a"), 2 * s)
    if o.get("lamparina", True):
        desenhar_lamparina(ctx, x + 200 * s, chao - 262 * s, 0.9 * s, t)
    if o.get("tinteiro", True):
        preencher(ctx, lambda: ctx.rectangle(x - 230 * s, chao - 290 * s, 40 * s, 40 * s), rgb("#2a2a30"), rgb("#111111"), 2 * s)
        ctx.move_to(x - 205 * s, chao - 290 * s)
        ctx.line_to(x - 180 * s, chao - 360 * s)
        ctx.set_source_rgba(*rgb("#f4f0e8"))
        ctx.set_line_width(5 * s)
        ctx.stroke()


def livro_aberto(ctx, o, t, k):
    x, y, s = o.get("x", 960), o.get("y", 640), o.get("escala", 1.0)
    preencher(ctx, lambda: (ctx.move_to(x, y - 230 * s), ctx.curve_to(x - 200 * s, y - 260 * s, x - 400 * s, y - 240 * s, x - 520 * s, y - 210 * s),
                            ctx.line_to(x - 520 * s, y + 150 * s), ctx.curve_to(x - 400 * s, y + 120 * s, x - 200 * s, y + 110 * s, x, y + 150 * s),
                            ctx.close_path()), rgb("#f6ecd2"), rgb("#8a6a3a"), 4 * s)
    preencher(ctx, lambda: (ctx.move_to(x, y - 230 * s), ctx.curve_to(x + 200 * s, y - 260 * s, x + 400 * s, y - 240 * s, x + 520 * s, y - 210 * s),
                            ctx.line_to(x + 520 * s, y + 150 * s), ctx.curve_to(x + 400 * s, y + 120 * s, x + 200 * s, y + 110 * s, x, y + 150 * s),
                            ctx.close_path()), rgb("#f2e6c8"), rgb("#8a6a3a"), 4 * s)
    for lado in (-1, 1):
        for i in range(9):
            yy = y - 170 * s + i * 34 * s
            ctx.move_to(x + lado * 70 * s, yy)
            ctx.line_to(x + lado * 450 * s, yy)
            ctx.set_source_rgba(0.45, 0.35, 0.2, 0.35)
            ctx.set_line_width(5 * s)
            ctx.stroke()
    if o.get("titulos"):
        texto(ctx, o["titulos"][0], x - 260 * s, y - 180 * s, 52 * s, "#6a2a1a", "Cardo", negrito=True)
        texto(ctx, o["titulos"][1], x + 260 * s, y - 180 * s, 52 * s, "#6a2a1a", "Cardo", negrito=True)


def tampo(ctx, o, t, k):
    y = o.get("y", 640)
    ctx.set_source(gradiente_v(ctx, 0, y, 0, 1300, [(0, rgb("#9a6a3a")), (1, rgb("#5a3a1e"))]))
    ctx.rectangle(-600, y, 3200, 1300 - y)
    ctx.fill()
    r = random.Random(4)
    for k_ in range(18):
        yy = y + 20 + k_ * 28 + r.uniform(-6, 6)
        ctx.move_to(-600, yy)
        ctx.curve_to(300, yy + r.uniform(-10, 10), 1500, yy + r.uniform(-10, 10), 2600, yy)
        ctx.set_source_rgba(0.3, 0.18, 0.08, 0.25)
        ctx.set_line_width(2)
        ctx.stroke()
    ctx.rectangle(-600, y - 6, 3200, 12)
    ctx.set_source_rgba(*rgb("#b8844a"))
    ctx.fill()


OBJETOS = {"tampo": tampo, "rotulo": rotulo, "balao": balao, "placa": placa, "camera_antiga": camera_antiga, "jarro": jarro, "presentes": presentes,
           "paes": paes, "zzz": zzz, "anjinhos": anjinhos, "coracao": coracao, "texto": texto_cena, "palavra": destaque_palavra,
           "mesa": mesa, "livro": livro_aberto}


# ====================================================================== itens que os personagens seguram
def item_extra(ctx, nome, mao, f, s, t, mao2, ator):
    x, y = mao
    if nome == "martelo":
        ctx.move_to(x, y + 10 * s)
        ctx.line_to(x + f * 8 * s, y - 70 * s)
        ctx.set_source_rgba(*rgb("#7a5536"))
        ctx.set_line_width(8 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
        preencher(ctx, lambda: (ctx.save(), ctx.translate(x + f * 8 * s, y - 74 * s), ctx.rotate(0.08 * f), ctx.rectangle(-24 * s, -12 * s, 48 * s, 24 * s),
                                ctx.restore()), rgb("#7a7a82"), rgb("#3a3a40"), 2.5 * s)
    elif nome == "jarro":
        jarro(ctx, {"cor": "#b5703c"}, t, 1.0, x + f * 6 * s, y + 40 * s, 0.75 * s)
    elif nome == "pombas":
        N.desenhar_pombas(ctx, x + f * 10 * s, y - 16 * s, s * 0.9, t)
    elif nome == "cordeiro":
        bx = (x + mao2[0]) / 2
        by = (y + mao2[1]) / 2 + 30 * s
        N.desenhar_ovelha(ctx, bx, by, s * 0.55, t, f, 7)
    elif nome == "bebe_maior":
        bx = (x + mao2[0]) / 2 - f * 4 * s
        by = (y + mao2[1]) / 2 - 12 * s
        N.desenhar_bebe(ctx, bx, by, s * 1.0, t, f=f, aura=True, olhos_abertos=True)
    elif nome == "rolo":
        preencher(ctx, lambda: (ctx.save(), ctx.translate(x + f * 30 * s, y - 20 * s), ctx.rectangle(-46 * s, -30 * s, 92 * s, 60 * s), ctx.restore()),
                  rgb("#efe0b8"), rgb("#9a7a4a"), 2.4 * s)
        for dx in (-46, 46):
            preencher(ctx, lambda: ctx.arc(x + f * 30 * s + dx * s, y - 20 * s, 9 * s, 0, 2 * math.pi), rgb("#c8a870"), rgb("#7a5a2a"), 2 * s)
        for k in range(4):
            ctx.move_to(x + f * 30 * s - 32 * s, y - 36 * s + k * 11 * s)
            ctx.line_to(x + f * 30 * s + 32 * s, y - 36 * s + k * 11 * s)
            ctx.set_source_rgba(0.4, 0.3, 0.2, 0.5)
            ctx.set_line_width(2 * s)
            ctx.stroke()
