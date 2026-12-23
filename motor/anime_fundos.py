"""Cenarios pintados, infograficos e a cena (CenaA) do motor anime."""
import math
import random

import cairocffi as cairo
import numpy as np

import anime as A
from anime import rgb, set_cor, forma, elipse, gradiente_v, brilho_radial, suave, ease_back, lerp, sombra_de, luz_de

W, H = 1920, 1080
FONTE = "Montserrat"


# ------------------------------------------------------------------ pecas de cenario
def nuvem(ctx, x, y, s, cor="#ffffff", alfa=0.95):
    def p():
        for dx, dy, r in ((0, 0, 60), (55, -25, 50), (110, 0, 58), (60, 18, 55), (-50, 12, 42), (160, 15, 40)):
            ctx.new_sub_path()
            ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi)
    p()
    set_cor(ctx, cor, alfa)
    ctx.fill()
    ctx.save()
    p()
    ctx.clip()
    ctx.rectangle(x - 200 * s, y + 18 * s, 500 * s, 80 * s)
    ctx.set_source_rgba(0.75, 0.82, 0.95, 0.55 * alfa)
    ctx.fill()
    ctx.restore()


def ceu(ctx, topo, base, y0=0, y1=H, sol=None, t=0.0, nuvens=True, sem=3):
    gradiente_v(ctx, -400, y0 - 400, W + 400, y1, [(0, topo), (1, base)])
    if sol:
        brilho_radial(ctx, sol[0], sol[1], 380, "#fff3c4", 0.55)
        forma(ctx, lambda: ctx.arc(sol[0], sol[1], 70, 0, 2 * math.pi), "#fff8dc", lw=0)
    if nuvens:
        rnd = random.Random(sem)
        for k in range(6):
            x = (rnd.uniform(-200, W + 200) + t * 8 * (0.5 + k * 0.1)) % (W + 600) - 300
            nuvem(ctx, x, rnd.uniform(80, 360), rnd.uniform(0.6, 1.2))


def estrelas(ctx, t, n=220, sem=7, y1=H):
    rnd = random.Random(sem)
    for k in range(n):
        x, y = rnd.uniform(-300, W + 300), rnd.uniform(-300, y1)
        r = rnd.uniform(0.8, 2.6)
        a = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * rnd.uniform(1, 3) + k))
        ctx.set_source_rgba(1, 1, 0.95, a)
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()


def coluna(ctx, x, y_topo, y_base, larg, cor="#f1ebe0"):
    def fuste():
        ctx.rectangle(x - larg / 2, y_topo + 30, larg, y_base - y_topo - 60)
    forma(ctx, fuste, cor, sombra=lambda: ctx.rectangle(x + larg * 0.12, y_topo, larg, y_base - y_topo), lw=3)
    ctx.set_source_rgba(0.55, 0.5, 0.6, 0.35)
    ctx.set_line_width(2)
    for k in (-0.25, 0.0, 0.25):
        ctx.move_to(x + k * larg, y_topo + 34)
        ctx.line_to(x + k * larg, y_base - 34)
    ctx.stroke()
    forma(ctx, lambda: ctx.rectangle(x - larg * 0.75, y_topo, larg * 1.5, 32), cor,
          sombra=lambda: ctx.rectangle(x - larg, y_topo + 18, larg * 2, 20), lw=3)
    forma(ctx, lambda: ctx.rectangle(x - larg * 0.7, y_base - 32, larg * 1.4, 32), cor,
          sombra=lambda: ctx.rectangle(x - larg, y_base - 14, larg * 2, 20), lw=3)


def chao_pedra(ctx, y, cor="#d9c6a3", linhas=True, y_fim=None):
    y_fim = y_fim or H + 400
    forma(ctx, lambda: ctx.rectangle(-500, y, W + 1000, y_fim - y), cor,
          sombra=lambda: ctx.rectangle(-500, y, W + 1000, 26), lw=3)
    if linhas:
        ctx.set_source_rgba(*sombra_de(cor, 0.25)[:3], 0.6)
        ctx.set_line_width(2)
        for k in range(-14, 15):
            ctx.move_to(W / 2 + k * 60, y)
            ctx.line_to(W / 2 + k * 260, y_fim)
        yy = y + 30
        d = 30
        while yy < y_fim:
            ctx.move_to(-500, yy)
            ctx.line_to(W + 500, yy)
            d *= 1.35
            yy += d
        ctx.stroke()


def templo(ctx, x, y_base, larg=900, alt=520, cor="#f1ebe0", texto="SPQR"):
    # escadaria
    for k in range(4):
        forma(ctx, lambda k=k: ctx.rectangle(x - larg / 2 - 40 + k * 14, y_base - (k + 1) * 22, larg + 80 - k * 28, 22), cor,
              sombra=lambda k=k: ctx.rectangle(x - larg, y_base - (k + 1) * 22 + 14, 2 * larg, 10), lw=2.5)
    yb = y_base - 88
    n = 6
    for k in range(n):
        coluna(ctx, x - larg / 2 + 60 + k * (larg - 120) / (n - 1), yb - alt, yb, 58, cor)
    forma(ctx, lambda: ctx.rectangle(x - larg / 2 - 20, yb - alt - 70, larg + 40, 72), cor,
          sombra=lambda: ctx.rectangle(x - larg, yb - alt - 20, 2 * larg, 24), lw=3)
    def fronta():
        ctx.move_to(x - larg / 2 - 40, yb - alt - 70)
        ctx.line_to(x, yb - alt - 230)
        ctx.line_to(x + larg / 2 + 40, yb - alt - 70)
        ctx.close_path()
    forma(ctx, fronta, cor, sombra=lambda: (ctx.move_to(x, yb - alt - 230), ctx.line_to(x + larg, yb - alt), ctx.line_to(x, yb - alt)),
          lw=3)
    if texto:
        texto_c(ctx, texto, x, yb - alt - 34, 40, "#8a7a5a", contorno=None, peso=700, espaco=14)


def bandeira_romana(ctx, x, y, s, t):
    ctx.set_source_rgba(*A.TINTA, 1)
    ctx.set_line_width(6 * s)
    ctx.move_to(x, y)
    ctx.line_to(x, y + 420 * s)
    ctx.stroke()
    on = math.sin(t * 2.2 + x) * 8 * s
    def b():
        ctx.move_to(x - 60 * s, y + 20 * s)
        ctx.line_to(x + 60 * s, y + 20 * s)
        ctx.line_to(x + 60 * s + on, y + 230 * s)
        ctx.line_to(x + on * 0.5, y + 200 * s)
        ctx.line_to(x - 60 * s + on, y + 230 * s)
        ctx.close_path()
    forma(ctx, b, "#b3261e", sombra=lambda: ctx.rectangle(x + 10 * s, y, 60 * s, 260 * s), lw=3 * s)
    forma(ctx, lambda: ctx.arc(x + on * 0.3, y + 105 * s, 30 * s, 0, 2 * math.pi), "#e9b949", lw=2 * s)


def texto_c(ctx, txt, x, y, tam, cor, contorno="#140c18", peso=800, italico=False, espaco=0, alfa=1.0, ang=0.0, lw_k=0.14):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.select_font_face(FONTE, cairo.FONT_SLANT_ITALIC if italico else cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if peso >= 600 else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(tam)
    if espaco:
        larg = sum(ctx.text_extents(c)[4] for c in txt) + espaco * (len(txt) - 1)
        xx = -larg / 2
        for c in txt:
            ctx.move_to(xx, tam * 0.35)
            ctx.text_path(c)
            xx += ctx.text_extents(c)[4] + espaco
    else:
        e = ctx.text_extents(txt)
        ctx.move_to(-e[2] / 2 - e[0], tam * 0.35)
        ctx.text_path(txt)
    if contorno:
        ctx.set_source_rgba(*rgb(contorno)[:3], alfa)
        ctx.set_line_width(tam * lw_k)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
    c = rgb(cor)
    ctx.set_source_rgba(c[0], c[1], c[2], alfa)
    ctx.fill()
    ctx.restore()
    ctx.new_path()


def janela(ctx, x, y, w, h, ceu_cor=("#0d1b44", "#2a3f7a"), lua=True, t=0.0, moldura="#6a4a32"):
    def jan():
        ctx.move_to(x, y + h)
        ctx.line_to(x, y + w / 2)
        ctx.arc(x + w / 2, y + w / 2, w / 2, math.pi, 2 * math.pi)
        ctx.line_to(x + w, y + h)
        ctx.close_path()
    jan()
    path = ctx.copy_path()
    ctx.save()
    ctx.append_path(path)
    ctx.clip()
    gradiente_v(ctx, x, y, x + w, y + h, [(0, ceu_cor[0]), (1, ceu_cor[1])])
    if lua:
        estrelas(ctx, t, n=25, sem=int(x))
        forma(ctx, lambda: ctx.arc(x + w * 0.65, y + h * 0.3, w * 0.12, 0, 2 * math.pi), "#fff6d6", lw=0)
    ctx.restore()
    ctx.new_path()
    ctx.append_path(path)
    ctx.set_source_rgba(*rgb(moldura)[:3], 1)
    ctx.set_line_width(14)
    ctx.stroke()
    ctx.set_line_width(5)
    ctx.move_to(x + w / 2, y)
    ctx.line_to(x + w / 2, y + h)
    ctx.move_to(x, y + h * 0.55)
    ctx.line_to(x + w, y + h * 0.55)
    ctx.stroke()


def parede(ctx, cor, y1=900, tijolos=True, sem=5, cor_linha=None):
    gradiente_v(ctx, -500, -400, W + 500, y1, [(0, sombra_de(cor, 0.15)), (1, cor)])
    if tijolos:
        rnd = random.Random(sem)
        ctx.set_source_rgba(*rgb(cor_linha or sombra_de(cor, 0.3))[:3], 0.5)
        ctx.set_line_width(2)
        for i, yy in enumerate(range(-400, y1, 46)):
            ctx.move_to(-500, yy)
            ctx.line_to(W + 500, yy)
            off = (i % 2) * 60
            for xx in range(-500 + off, W + 500, 120):
                ctx.move_to(xx, yy)
                ctx.line_to(xx, yy + 46)
        ctx.stroke()


def vela(ctx, x, y, s, t):
    forma(ctx, lambda: ctx.rectangle(x - 9 * s, y - 60 * s, 18 * s, 60 * s), "#f4ead6",
          sombra=lambda: ctx.rectangle(x + 2 * s, y - 60 * s, 8 * s, 60 * s), lw=2.5 * s)
    fl = 1 + 0.12 * math.sin(t * 13) + 0.06 * math.sin(t * 29)
    brilho_radial(ctx, x, y - 78 * s, 160 * s * fl, "#ffb84a", 0.35)
    def chama():
        ctx.move_to(x, y - 100 * s * fl)
        ctx.curve_to(x + 12 * s, y - 80 * s, x + 10 * s, y - 64 * s, x, y - 62 * s)
        ctx.curve_to(x - 10 * s, y - 64 * s, x - 12 * s, y - 80 * s, x, y - 100 * s * fl)
    forma(ctx, chama, "#ffd25a", brilho=lambda: elipse(ctx, x, y - 70 * s, 5 * s, 9 * s), cor_brilho="#fff6d0", lw=2 * s)


def cama(ctx, x, y, s, cor_coberta="#6a8fc9"):
    forma(ctx, lambda: ctx.rectangle(x - 300 * s, y - 120 * s, 600 * s, 120 * s), "#7a5236",
          sombra=lambda: ctx.rectangle(x - 300 * s, y - 40 * s, 600 * s, 40 * s), lw=3 * s)
    forma(ctx, lambda: ctx.rectangle(x - 320 * s, y - 260 * s, 40 * s, 260 * s), "#6a4528", lw=3 * s)
    forma(ctx, lambda: ctx.rectangle(x + 280 * s, y - 200 * s, 40 * s, 200 * s), "#6a4528", lw=3 * s)
    forma(ctx, lambda: elipse(ctx, x - 200 * s, y - 150 * s, 95 * s, 42 * s), "#f6f2ea",
          sombra=lambda: ctx.rectangle(x - 300 * s, y - 140 * s, 200 * s, 40 * s), lw=3 * s)


def coberta(ctx, x, y, s, t, cor="#6a8fc9"):
    resp = math.sin(t * 1.6) * 4 * s
    def cob():
        ctx.move_to(x - 160 * s, y - 120 * s)
        ctx.curve_to(x - 60 * s, y - 175 * s - resp, x + 160 * s, y - 175 * s - resp, x + 290 * s, y - 140 * s)
        ctx.line_to(x + 300 * s, y - 60 * s)
        ctx.line_to(x - 170 * s, y - 60 * s)
        ctx.close_path()
    forma(ctx, cob, cor, sombra=lambda: ctx.rectangle(x - 300 * s, y - 110 * s, 700 * s, 60 * s), lw=3 * s)


def fogos(ctx, t, sem=11, n=5, y_max=600):
    rnd = random.Random(sem)
    for k in range(n):
        per = rnd.uniform(1.8, 3.0)
        fase = (t + rnd.uniform(0, per)) % per
        x0 = rnd.uniform(200, W - 200) + int((t + rnd.uniform(0, per)) / per) * 337 % 500 - 250
        y0 = rnd.uniform(140, y_max)
        cor = rgb(rnd.choice(["#ffd23a", "#ff5a7a", "#5ad1ff", "#9dff6a", "#ffffff", "#ff9a3a"]))
        if fase < 0.4:
            yy = H + 50 - (H + 50 - y0) * suave(fase / 0.4)
            ctx.set_source_rgba(1, 0.9, 0.7, 0.9)
            ctx.arc(x0, yy, 4, 0, 2 * math.pi)
            ctx.fill()
            continue
        u = (fase - 0.4) / (per - 0.4)
        r = 40 + 260 * (1 - (1 - u) ** 3)
        alfa = max(0.0, 1 - u ** 1.6)
        for j in range(26):
            a = j / 26 * 2 * math.pi
            px, py = x0 + math.cos(a) * r, y0 + math.sin(a) * r + u * u * 80
            ctx.set_source_rgba(cor[0], cor[1], cor[2], alfa)
            ctx.arc(px, py, 4.5 * (1 - u * 0.6), 0, 2 * math.pi)
            ctx.fill()
        brilho_radial(ctx, x0, y0, r * 1.2, "#ffffff", 0.10 * alfa)


# ------------------------------------------------------------------ cenarios
def fundo(ctx, nome, t, spec):
    p = spec.get("fundo_p", {})
    if nome == "forum":
        ceu(ctx, "#5fb4ff", "#d6efff", sol=(1600, 160), t=t)
        forma(ctx, lambda: (ctx.move_to(-500, 700), ctx.curve_to(300, 560, 900, 620, 1400, 600),
                            ctx.curve_to(1800, 590, 2200, 650, 2500, 640), ctx.line_to(2500, 900), ctx.line_to(-500, 900)),
              "#9cc7a2", lw=0)
        for k, (bx, bw, bh) in enumerate(((120, 160, 220), (330, 120, 160), (1500, 180, 240), (1720, 140, 180))):
            forma(ctx, lambda bx=bx, bw=bw, bh=bh: ctx.rectangle(bx, 760 - bh, bw, bh), "#e8dcc6",
                  sombra=lambda bx=bx, bw=bw, bh=bh: ctx.rectangle(bx + bw * 0.6, 760 - bh, bw, bh), lw=2.5)
            forma(ctx, lambda bx=bx, bw=bw, bh=bh: (ctx.move_to(bx - 10, 760 - bh), ctx.line_to(bx + bw / 2, 720 - bh),
                                                     ctx.line_to(bx + bw + 10, 760 - bh)), "#c96a4a", lw=2.5)
        chao_pedra(ctx, 760, "#e2cfa8")
        templo(ctx, p.get("templo_x", 960), 790, 900, 400)
        if p.get("bandeiras", True):
            bandeira_romana(ctx, 330, 420, 1.0, t)
            bandeira_romana(ctx, 1590, 420, 1.0, t)
    elif nome == "senado":
        gradiente_v(ctx, -400, -400, W + 400, 900, [(0, "#a8784e"), (1, "#e9c79a")])
        for k in range(5):
            x = 160 + k * 400
            forma(ctx, lambda x=x: ctx.rectangle(x - 120, 120, 240, 300), "#f6dcae", lw=3)
            for j in range(3):
                ctx.set_source_rgba(1, 0.92, 0.7, 0.10)
                ctx.move_to(x - 120 + j * 40, 120)
                ctx.line_to(x - 260 + j * 80, 1000)
                ctx.line_to(x - 120 + j * 80, 1000)
                ctx.line_to(x - 80 + j * 40, 120)
                ctx.close_path()
                ctx.fill()
        for k in range(6):
            coluna(ctx, -40 + k * 400, 60, 860, 70, "#efe2c8")
        for k in range(3):
            forma(ctx, lambda k=k: ctx.rectangle(-300, 700 + k * 70, W + 600, 50), "#8a5a3a",
                  sombra=lambda k=k: ctx.rectangle(-300, 735 + k * 70, W + 600, 15), lw=3)
        chao_pedra(ctx, 900, "#c8a77a", linhas=False)
    elif nome == "alexandria":
        gradiente_v(ctx, -400, -400, W + 400, 800, [(0, "#060a24"), (0.7, "#1d2a6a"), (1, "#3a3f8a")])
        estrelas(ctx, t, n=260, y1=760)
        forma(ctx, lambda: ctx.arc(1560, 180, 64, 0, 2 * math.pi), "#fff4cf", lw=0)
        brilho_radial(ctx, 1560, 180, 260, "#cfe0ff", 0.25)
        # mar e farol ao longe
        gradiente_v(ctx, -400, 700, W + 400, 800, [(0, "#1b2a5a"), (1, "#24356e")])
        forma(ctx, lambda: (ctx.move_to(260, 720), ctx.line_to(290, 520), ctx.line_to(330, 520), ctx.line_to(360, 720)),
              "#3a3f5a", lw=2)
        brilho_radial(ctx, 310, 505, 120 + 10 * math.sin(t * 5), "#ffb03a", 0.6)
        forma(ctx, lambda: ctx.arc(310, 505, 14, 0, 2 * math.pi), "#ffd06a", lw=0)
        chao_pedra(ctx, 790, "#8a7a6a", linhas=True)
        forma(ctx, lambda: ctx.rectangle(-300, 770, W + 600, 30), "#a89a8a", lw=3)
    elif nome == "campo":
        ceu(ctx, "#9fb0c0", "#e2e6ea", t=t, sem=9)
        forma(ctx, lambda: (ctx.move_to(-500, 640), ctx.curve_to(400, 560, 1000, 620, 2400, 590), ctx.line_to(2400, 1200),
                            ctx.line_to(-500, 1200)), "#7a9a5a", sombra=lambda: ctx.rectangle(-500, 640, 3000, 40), lw=3)
        rnd = random.Random(4)
        ctx.set_source_rgba(0.35, 0.5, 0.25, 0.8)
        ctx.set_line_width(4)
        for k in range(160):
            x, y = rnd.uniform(-300, W + 300), rnd.uniform(690, 1080)
            ctx.move_to(x, y)
            ctx.line_to(x + 4 * math.sin(t * 2 + k), y - 40)
        ctx.stroke()
        for xx in (180, 1700):
            ctx.set_source_rgba(*A.TINTA, 1)
            ctx.set_line_width(14)
            ctx.move_to(xx, 700)
            ctx.line_to(xx, 420)
            for a in (-0.7, -0.3, 0.4, 0.8):
                ctx.move_to(xx, 520)
                ctx.line_to(xx + math.sin(a) * 150, 520 - math.cos(a) * 140)
            ctx.stroke()
        if p.get("faixa"):
            faixa_festa(ctx, 960, 380, p["faixa"], t)
    elif nome == "espaco":
        gradiente_v(ctx, -400, -400, W + 400, H + 400, [(0, "#05030f"), (1, "#141038")])
        estrelas(ctx, t, n=300, y1=H + 300)
        sx, sy = p.get("sol", (960, 540))
        brilho_radial(ctx, sx, sy, 380, "#ffb84a", 0.45)
        forma(ctx, lambda: ctx.arc(sx, sy, 110, 0, 2 * math.pi), "#ffd25a",
              brilho=lambda: ctx.arc(sx - 30, sy - 30, 60, 0, 2 * math.pi), cor_brilho="#fff2b0", lw=3)
        ctx.set_source_rgba(1, 1, 1, 0.35)
        ctx.set_line_width(3)
        ctx.set_dash([14, 12])
        elipse(ctx, sx, sy, 620, 260)
        ctx.stroke()
        ctx.set_dash([])
        ang = p.get("ang0", 0.0) + t * p.get("vel", 0.35)
        ex, ey = sx + math.cos(ang) * 620, sy + math.sin(ang) * 260
        forma(ctx, lambda: ctx.arc(ex, ey, 46, 0, 2 * math.pi), "#3f8fe0",
              sombra=lambda: ctx.arc(ex + 22, ey + 10, 44, 0, 2 * math.pi), cor_sombra="#1f4f90", lw=3)
        forma(ctx, lambda: elipse(ctx, ex - 10, ey - 12, 18, 12, 0.4), "#5ab05a", lw=0)
    elif nome == "quarto":
        dia = p.get("dia", False)
        parede(ctx, "#cbb39a" if dia else "#5a4a62", y1=820, tijolos=True, sem=8)
        janela(ctx, 1300, 230, 260, 360, ceu_cor=("#8fd0ff", "#dff2ff") if dia else ("#0d1b44", "#2a3f7a"), lua=not dia, t=t)
        if dia:
            ctx.set_source_rgba(1, 0.95, 0.7, 0.18)
            ctx.move_to(1300, 300)
            ctx.line_to(1560, 300)
            ctx.line_to(1100, 1080)
            ctx.line_to(600, 1080)
            ctx.close_path()
            ctx.fill()
        chao_pedra(ctx, 820, "#8a6a4a" if dia else "#4a3a4a", linhas=False)
    elif nome == "vaticano":
        gradiente_v(ctx, -400, -400, W + 400, 880, [(0, "#3a0d12"), (1, "#7a1c22")])
        for k in range(8):
            x = -200 + k * 300
            g = cairo.LinearGradient(x, 0, x + 300, 0)
            g.add_color_stop_rgba(0, 0.45, 0.05, 0.08, 1)
            g.add_color_stop_rgba(0.5, 0.75, 0.12, 0.15, 1)
            g.add_color_stop_rgba(1, 0.45, 0.05, 0.08, 1)
            ctx.rectangle(x, -400, 300, 1300)
            ctx.set_source(g)
            ctx.fill()
        for k in range(5):
            coluna(ctx, -60 + k * 510, 40, 880, 90, "#e9c25a")
        brilho_radial(ctx, 960, 300, 700, "#ffe6a0", 0.25)
        chao_pedra(ctx, 880, "#efe6d6", linhas=True)
    elif nome == "convento":
        parede(ctx, "#4a4250", y1=840, sem=12, cor_linha="#2e2834")
        janela(ctx, 1240, 210, 180, 280, t=t, moldura="#3a3038")
        set_cor(ctx, "#2a2026")
        ctx.rectangle(600, 220, 16, 150)
        ctx.rectangle(560, 260, 96, 16)
        ctx.fill()
        chao_pedra(ctx, 840, "#3a3440", linhas=False)
    elif nome == "londres":
        ceu(ctx, "#a7b4c4", "#e6e2dc", t=t, sem=21)
        for k, (bx, bw, bh, c) in enumerate(((-120, 380, 560, "#8a4a3a"), (260, 320, 640, "#a35a42"), (580, 360, 520, "#7a4a3a"),
                                              (1320, 360, 600, "#94503c"), (1680, 400, 540, "#7f4636"))):
            forma(ctx, lambda bx=bx, bw=bw, bh=bh: ctx.rectangle(bx, 820 - bh, bw, bh), c,
                  sombra=lambda bx=bx, bw=bw, bh=bh: ctx.rectangle(bx + bw * 0.78, 820 - bh, bw, bh), lw=3)
            for j in range(3):
                for i in range(int(bh / 170)):
                    forma(ctx, lambda bx=bx, bw=bw, bh=bh, i=i, j=j: ctx.rectangle(bx + 40 + j * (bw - 80) / 3, 820 - bh + 50 + i * 160, 60, 90),
                          "#ffe7a8" if (i + j + k) % 3 == 0 else "#3a4a6a", lw=2.5)
        chao_pedra(ctx, 820, "#8a8a86")
    elif nome == "suecia":
        gradiente_v(ctx, -400, -400, W + 400, 860, [(0, "#8a2a24"), (1, "#b84a3a")])
        ctx.set_source_rgba(0.35, 0.08, 0.06, 0.5)
        ctx.set_line_width(3)
        for xx in range(-400, W + 400, 70):
            ctx.move_to(xx, -400)
            ctx.line_to(xx, 860)
        ctx.stroke()
        janela(ctx, 1320, 240, 240, 320, ceu_cor=("#c8d8ea", "#eef4fa"), lua=False, t=t, moldura="#f2f2f2")
        rnd = random.Random(2)
        for k in range(40):
            x = 1320 + rnd.uniform(0, 240)
            y = 240 + ((rnd.uniform(0, 320) + t * 40 * rnd.uniform(0.5, 1)) % 320)
            ctx.set_source_rgba(1, 1, 1, 0.9)
            ctx.arc(x, y, rnd.uniform(2, 4), 0, 2 * math.pi)
            ctx.fill()
        chao_pedra(ctx, 860, "#a8845a", linhas=False)
    elif nome == "russia":
        ceu(ctx, "#8a9ab0", "#e8edf2", t=t, sem=31, nuvens=True)
        for k, (bx, r) in enumerate(((320, 70), (520, 90), (1500, 80))):
            forma(ctx, lambda bx=bx: ctx.rectangle(bx - 60, 460, 120, 380), "#e9e2d6", lw=3)
            def cupula(bx=bx, r=r):
                ctx.move_to(bx - r, 470)
                ctx.curve_to(bx - r * 1.2, 380, bx - 10, 360, bx, 300)
                ctx.curve_to(bx + 10, 360, bx + r * 1.2, 380, bx + r, 470)
                ctx.close_path()
            forma(ctx, cupula, ["#3a7a5a", "#c9a14a", "#3a5a9a"][k], sombra=lambda bx=bx: ctx.rectangle(bx + 10, 300, 200, 200), lw=3)
        chao_pedra(ctx, 840, "#f4f6f8", linhas=False)
        rnd = random.Random(5)
        for k in range(120):
            x = rnd.uniform(-200, W + 200) + math.sin(t + k) * 20
            y = (rnd.uniform(-100, H) + t * 60 * rnd.uniform(0.5, 1.2)) % (H + 100) - 100
            ctx.set_source_rgba(1, 1, 1, 0.85)
            ctx.arc(x, y, rnd.uniform(2, 5), 0, 2 * math.pi)
            ctx.fill()
    elif nome == "reveillon":
        gradiente_v(ctx, -400, -400, W + 400, 760, [(0, "#040822"), (1, "#1a2a6a")])
        estrelas(ctx, t, n=120, y1=600)
        fogos(ctx, t, n=6)
        gradiente_v(ctx, -400, 700, W + 400, 860, [(0, "#16306a"), (1, "#0e2050")])
        rnd = random.Random(8)
        for k in range(30):
            x = rnd.uniform(0, W)
            y = rnd.uniform(710, 850)
            ctx.set_source_rgba(1, 0.85, 0.5, 0.25 + 0.2 * math.sin(t * 3 + k))
            ctx.rectangle(x, y, rnd.uniform(30, 90), 3)
            ctx.fill()
        forma(ctx, lambda: ctx.rectangle(-500, 860, W + 1000, 700), "#e8d2a2",
              sombra=lambda: ctx.rectangle(-500, 860, W + 1000, 30), lw=3)
    elif nome == "drama":
        A.fundo_drama(ctx, t, p.get("c1", "#2a0f3a"), p.get("c2", "#ff5a3a"), p.get("cx", 960), p.get("cy", 540))
    elif nome == "info":
        gradiente_v(ctx, -400, -400, W + 400, H + 400, [(0, p.get("c1", "#14103a")), (1, p.get("c2", "#2b1d5c"))])
        ctx.set_source_rgba(1, 1, 1, 0.05)
        ctx.set_line_width(2)
        for xx in range(-400, W + 400, 80):
            ctx.move_to(xx, -400)
            ctx.line_to(xx, H + 400)
        for yy in range(-400, H + 400, 80):
            ctx.move_to(-400, yy)
            ctx.line_to(W + 400, yy)
        ctx.stroke()
        rnd = random.Random(3)
        for k in range(60):
            x = rnd.uniform(-200, W + 200)
            y = (rnd.uniform(0, H) - t * 20 * rnd.uniform(0.3, 1)) % H
            ctx.set_source_rgba(1, 1, 1, 0.12)
            ctx.arc(x, y, rnd.uniform(1, 3), 0, 2 * math.pi)
            ctx.fill()
    elif nome == "jano":
        gradiente_v(ctx, -400, -400, W + 400, 880, [(0, "#2a2238"), (1, "#5a4a6a")])
        brilho_radial(ctx, 960, 420, 600, "#ffcf80", 0.30)
        for k in range(4):
            coluna(ctx, 160 + k * 533, 60, 880, 70, "#d8cfc0")
        chao_pedra(ctx, 880, "#8a7a8a", linhas=True)
        desenhar_jano(ctx, 960, 800, p.get("jano_s", 1.35), t)
    else:
        gradiente_v(ctx, -400, -400, W + 400, H + 400, [(0, "#2a2a3a"), (1, "#4a4a5a")])


def faixa_festa(ctx, x, y, texto, t):
    on = math.sin(t * 2) * 6
    def fx():
        ctx.move_to(x - 420, y - 50)
        ctx.curve_to(x - 140, y - 30 + on, x + 140, y - 30 - on, x + 420, y - 50)
        ctx.line_to(x + 420, y + 50)
        ctx.curve_to(x + 140, y + 70 - on, x - 140, y + 70 + on, x - 420, y + 50)
        ctx.close_path()
    forma(ctx, fx, "#e9b949", sombra=lambda: ctx.rectangle(x - 500, y + 25, 1000, 60), lw=4)
    texto_c(ctx, texto, x, y + 4, 48, "#7a2a1a", contorno=None, peso=800)


def desenhar_jano(ctx, x, y, s, t):
    """busto de pedra com duas caras (uma pra cada lado)"""
    forma(ctx, lambda: ctx.rectangle(x - 150 * s, y - 120 * s, 300 * s, 120 * s), "#bdb3a6",
          sombra=lambda: ctx.rectangle(x + 40 * s, y - 120 * s, 200 * s, 120 * s), lw=4)
    forma(ctx, lambda: (ctx.move_to(x - 170 * s, y - 120 * s), ctx.curve_to(x - 160 * s, y - 230 * s, x + 160 * s, y - 230 * s,
                                                                         x + 170 * s, y - 120 * s)),
          "#c9bfb2", sombra=lambda: ctx.rectangle(x + 20 * s, y - 260 * s, 200 * s, 160 * s), lw=4)
    pedra = dict(A.TIPOS["cesar"])
    pedra.update(pele="#d6cdc0", cabelo="#bfb4a6", olhos="#9a9088", louros=False, estilo="romano", barba="curta_cheia",
                 cor_barba="#bfb4a6")
    for f in (1, -1):
        ctx.save()
        ctx.translate(x + f * 88 * s, y - 330 * s)
        ctx.scale(f, 1)
        A.desenhar_cabeca(ctx, pedra, 120 * s, t, "sereno" if f > 0 else "normal", 0.0, 7, lw=4)
        ctx.restore()


# ------------------------------------------------------------------ infograficos
def calendario(ctx, x, y, s, t, de, para=None, t_vira=None, cor_topo="#d6322b", destaque=False):
    """folha de calendario. de/para = (numero, mes, linha de baixo). vira de 'de' para 'para' em t_vira."""
    estado = de
    k = 0.0
    if para and t_vira is not None and t >= t_vira:
        k = min(1.0, (t - t_vira) / 0.45)
        estado = para if k >= 0.5 else de
    esc_y = abs(math.cos(k * math.pi)) if 0 < k < 1 else 1.0
    pul = 1.0
    if para and t_vira is not None and t_vira <= t < t_vira + 0.9 and k >= 0.5:
        pul = 1 + 0.12 * math.sin(min(1, (t - t_vira - 0.22) / 0.5) * math.pi)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * pul, s * pul * max(0.04, esc_y))
    forma(ctx, lambda: ctx.rectangle(-170 + 10, -200 + 14, 340, 400), (0, 0, 0, 0.25), lw=0)
    forma(ctx, lambda: ctx.rectangle(-170, -200, 340, 400), "#fbf8f0",
          sombra=lambda: ctx.rectangle(-170, 150, 340, 50), lw=5)
    forma(ctx, lambda: ctx.rectangle(-170, -200, 340, 96), cor_topo, lw=5)
    for xx in (-90, 90):
        forma(ctx, lambda xx=xx: ctx.arc(xx, -200, 16, 0, 2 * math.pi), "#4a4a5a", lw=3)
    num, mes, baixo = estado

    def cabe(txt, tam, larg_max, espaco=0):
        ctx.save()
        ctx.select_font_face(FONTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(tam)
        if espaco:
            w = sum(ctx.text_extents(c)[4] for c in txt) + espaco * (len(txt) - 1)
        else:
            w = ctx.text_extents(txt)[2]
        ctx.restore()
        return tam * min(1.0, larg_max / max(1.0, w))

    texto_c(ctx, mes.upper(), 0, -150, cabe(mes.upper(), 50, 300, 4), "#ffffff", contorno=None, peso=800, espaco=4)
    texto_c(ctx, str(num), 0, 30, 190 if len(str(num)) < 3 else 130, "#1d1726" if not destaque else "#d6322b",
            contorno=None, peso=800)
    if baixo:
        texto_c(ctx, baixo, 0, 150, cabe(baixo, 38, 300), "#6a6070", contorno=None, peso=700)
    ctx.restore()


def contador(ctx, x, y, t, t0, dur, v0, v1, sufixo="", tam=200, cor="#ffd23a"):
    k = suave((t - t0) / max(0.01, dur))
    v = int(round(lerp(v0, v1, k)))
    texto_c(ctx, f"{v}{sufixo}", x, y, tam, cor, contorno="#140c18", peso=800, lw_k=0.12)


def barra_ano(ctx, x, y, t, t0, extras_t, larg=1500):
    """12 meses + os 3 meses extras de 46 a.C.; cada extra 'abre espaco' e entra quando chega a hora"""
    meses = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"]
    ordem = []
    for m in meses:
        ordem.append((m, 30, "#4f7fd0", None))
        if m == "FEV":
            ordem.append(("+23", 23, "#e9604a", 0))
        if m == "NOV":
            ordem.append(("+33", 33, "#e9604a", 1))
            ordem.append(("+34", 34, "#e9604a", 2))
    escala = larg / sum(b[1] for b in ordem)
    ks = []
    for b in ordem:
        if b[3] is None:
            ks.append(1.0)
        else:
            te = extras_t[b[3]] if b[3] < len(extras_t) else 1e9
            ks.append(ease_back(min(1, max(0, (t - te) / 0.35)), 1.6))
    larguras = [b[1] * escala * (k if b[3] is not None else 1.0) for b, k in zip(ordem, ks)]
    total = sum(larguras)
    xx = x - total / 2
    k0 = suave((t - t0) / 0.6)
    for b, k, w in zip(ordem, ks, larguras):
        extra = b[3] is not None
        if w < 2:
            continue
        hh = 120 * (k if extra else k0)
        forma(ctx, lambda xx=xx, w=w, hh=hh: ctx.rectangle(xx + 3, y - hh / 2, max(1, w - 6), hh), b[2],
              sombra=lambda xx=xx, w=w: ctx.rectangle(xx, y + 25, w, 40), lw=3)
        if hh > 60 and w > 40:
            texto_c(ctx, b[0], xx + w / 2, y - 6, 30 if not extra else 34, "#ffffff", contorno=None if not extra else "#5a1a10",
                    peso=800)
        xx += w


def linha_tempo(ctx, t, marcos, y=600, x0=200, x1=1720, t0=0.0, ativo=None):
    k = suave((t - t0) / 0.8)
    ctx.set_source_rgba(1, 1, 1, 0.85)
    ctx.set_line_width(8)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y)
    ctx.line_to(lerp(x0, x1, k), y)
    ctx.stroke()
    for i, (rot, sub, tm) in enumerate(marcos):
        xm = x0 + (x1 - x0) * i / max(1, len(marcos) - 1)
        ke = ease_back(min(1, max(0, (t - tm) / 0.3)), 1.6)
        if ke <= 0:
            continue
        on = ativo is not None and i == ativo
        forma(ctx, lambda xm=xm, ke=ke: ctx.arc(xm, y, 22 * ke * (1.3 if on else 1), 0, 2 * math.pi), "#ffd23a" if on else "#ffffff",
              lw=4)
        texto_c(ctx, rot, xm, y - 70, 50 * ke, "#ffffff", peso=800)
        if sub:
            texto_c(ctx, sub, xm, y + 70, 30 * ke, "#d8d0ff", contorno="#140c18", peso=700, lw_k=0.18)


def rotulo(ctx, texto, x, y, t, t0, tam=44, cor_fundo="#ffd23a", cor_txt="#1a1022", ang=-0.03):
    k = ease_back(min(1, max(0, (t - t0) / 0.28)), 1.8)
    if k <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(k, k)
    ctx.select_font_face(FONTE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(tam)
    linhas = texto.split("\n")
    larg = max(ctx.text_extents(l)[4] for l in linhas) + tam * 0.9
    alt = tam * 1.25 * len(linhas) + tam * 0.4
    forma(ctx, lambda: (ctx.move_to(-larg / 2 + 12, -alt / 2), ctx.line_to(larg / 2, -alt / 2), ctx.line_to(larg / 2 - 12, alt / 2),
                        ctx.line_to(-larg / 2, alt / 2), ctx.close_path()), cor_fundo, lw=4)
    for i, l in enumerate(linhas):
        texto_c(ctx, l, 0, -alt / 2 + tam * 0.2 + tam * 1.25 * (i + 0.5), tam, cor_txt, contorno=None, peso=800)
    ctx.restore()


def placa_protesto(ctx, x, y, s, t, texto="DEVOLVAM\nNOSSOS\n11 DIAS!"):
    bal = math.sin(t * 6) * 0.06
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(bal)
    ctx.scale(s, s)
    ctx.set_source_rgba(*A.TINTA, 1)
    ctx.set_line_width(14)
    ctx.move_to(0, 0)
    ctx.line_to(0, 300)
    ctx.stroke()
    set_cor(ctx, "#8a5a32")
    ctx.set_line_width(8)
    ctx.move_to(0, 0)
    ctx.line_to(0, 300)
    ctx.stroke()
    forma(ctx, lambda: ctx.rectangle(-190, -230, 380, 250), "#f4ead0", sombra=lambda: ctx.rectangle(-190, -10, 380, 30), lw=5)
    for i, l in enumerate(texto.split("\n")):
        texto_c(ctx, l, 0, -185 + i * 72, 58, "#b3261e", contorno=None, peso=800)
    ctx.restore()


def regra_bissexto(ctx, x, y, t, tempos):
    anos = [("1700", False), ("1800", False), ("1900", False), ("2000", True)]
    for i, (ano, ok) in enumerate(anos):
        te = tempos[i] if i < len(tempos) else 1e9
        k = ease_back(min(1, max(0, (t - te) / 0.3)), 1.7)
        if k <= 0:
            continue
        xx = x + (i - 1.5) * 380
        ctx.save()
        ctx.translate(xx, y)
        ctx.scale(k, k)
        forma(ctx, lambda: ctx.rectangle(-160, -120, 320, 240), "#fbf8f0", sombra=lambda: ctx.rectangle(-160, 80, 320, 40), lw=5)
        texto_c(ctx, ano, 0, -20, 96, "#1d1726", contorno=None, peso=800)
        if ok:
            texto_c(ctx, "BISSEXTO", 0, 74, 34, "#2a9a4a", contorno=None, peso=800)
        else:
            texto_c(ctx, "NÃO É", 0, 74, 34, "#c0302a", contorno=None, peso=800)
        ctx.restore()
        if t > te + 0.35:
            kk = suave((t - te - 0.35) / 0.25)
            ctx.set_line_width(18)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            if ok:
                ctx.set_source_rgba(0.16, 0.65, 0.3, 0.95)
                ctx.move_to(xx - 70, y + 10)
                ctx.line_to(xx - 70 + 50 * kk, y + 10 + 50 * kk)
                if kk > 0.5:
                    ctx.line_to(xx - 20 + 120 * (kk - 0.5) * 2, y + 60 - 150 * (kk - 0.5) * 2)
            else:
                ctx.set_source_rgba(0.8, 0.15, 0.15, 0.9)
                ctx.move_to(xx - 110, y - 90)
                ctx.line_to(xx - 110 + 220 * kk, y - 90 + 180 * kk)
            ctx.stroke()


def quadro_satirico(ctx, x, y, s, t):
    """quadro de epoca (desenho original) com a faixa 'Give us our Eleven Days'"""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    forma(ctx, lambda: ctx.rectangle(-420, -280, 840, 560), "#b8862a", sombra=lambda: ctx.rectangle(-420, 240, 840, 40), lw=6)
    forma(ctx, lambda: ctx.rectangle(-370, -230, 740, 460), "#5a4636", lw=4)
    rnd = random.Random(4)
    for k in range(14):
        xx, yy = rnd.uniform(-330, 330), rnd.uniform(-60, 160)
        forma(ctx, lambda xx=xx, yy=yy: elipse(ctx, xx, yy, 30, 30), "#c9a27a", lw=3)
        forma(ctx, lambda xx=xx, yy=yy: elipse(ctx, xx, yy + 70, 42, 50), rnd.choice(["#7a2a2a", "#3a4a6a", "#6a6a3a"]), lw=3)
    forma(ctx, lambda: ctx.rectangle(-290, -190, 580, 90), "#efe2c0", lw=4)
    texto_c(ctx, "Give us our Eleven Days", 0, -145, 38, "#2a1a10", contorno=None, peso=700, italico=True)
    ctx.restore()


# ------------------------------------------------------------------ cena
class CenaA:
    def __init__(self, spec):
        self.spec = spec

    def camera(self, t):
        cam = self.spec.get("camera", {})
        dur = self.spec.get("duracao", 8.0)
        z0 = cam.get("zoom", 1.0)
        deriva = lerp(1.0, cam.get("zoom_fim", z0 * 1.04) / z0, suave(min(1.0, t / max(0.1, dur))))
        zb, cx, cy = z0, cam.get("cx", 960), cam.get("cy", 540)
        for mv in sorted(cam.get("movs", []), key=lambda m: m["t"]):
            d = mv.get("dur", 1.0)
            k = (t - mv["t"]) / d
            if k <= 0:
                continue
            k = ease_back(k, 1.3) if mv.get("snap") else suave(k)
            zb = lerp(zb, mv.get("zoom", zb), k)
            cx = lerp(cx, mv.get("cx", cx), k)
            cy = lerp(cy, mv.get("cy", cy), k)
        amp = cam.get("tremor", 0)
        for tr in self.spec.get("tremores", []):
            if tr["t"] <= t <= tr["t"] + tr.get("dur", 0.4):
                amp += tr.get("amp", 14) * (1 - (t - tr["t"]) / tr.get("dur", 0.4))
        if amp:
            cx += amp * math.sin(t * 61.0)
            cy += amp * math.cos(t * 53.0)
        return zb * deriva, cx, cy

    @staticmethod
    def vis(o, t):
        e = o.get("t", -1e9)
        sd = o.get("ate", 1e9)
        e = -1e9 if e is None else e
        sd = 1e9 if sd is None else sd
        if t < e or t > sd + 0.3:
            return 0.0
        if t > sd:
            return 1 - suave((t - sd) / 0.3)
        return 1.0

    def objeto(self, ctx, o, t):
        tp = o["tipo"]
        x, y, s = o.get("x", 960), o.get("y", 540), o.get("escala", 1.0)
        if tp == "calendario":
            calendario(ctx, x, y, s, t, o["de"], o.get("para"), o.get("t_vira"), o.get("cor", "#d6322b"), o.get("destaque", False))
        elif tp == "contador":
            contador(ctx, x, y, t, o.get("t0", o.get("t", 0)), o.get("dur", 1.5), o["v0"], o["v1"], o.get("sufixo", ""),
                     o.get("tam", 200), o.get("cor", "#ffd23a"))
        elif tp == "barra_ano":
            barra_ano(ctx, x, y, t, o.get("t0", o.get("t", 0)), o.get("extras_t", []), o.get("larg", 1500))
        elif tp == "linha_tempo":
            linha_tempo(ctx, t, o["marcos"], o.get("y", 600), o.get("x0", 200), o.get("x1", 1720), o.get("t0", 0), o.get("ativo"))
        elif tp == "rotulo":
            rotulo(ctx, o["texto"], x, y, t, o.get("t", 0), o.get("tam", 44), o.get("cor", "#ffd23a"), o.get("cor_txt", "#1a1022"),
                   o.get("ang", -0.03))
        elif tp == "texto":
            k = ease_back(min(1, max(0, (t - o.get("t", 0)) / 0.3)), 1.6)
            if k > 0:
                ctx.save()
                ctx.translate(x, y)
                ctx.scale(k, k)
                texto_c(ctx, o["texto"], 0, 0, o.get("tam", 80), o.get("cor", "#ffffff"), o.get("contorno", "#140c18"),
                        italico=o.get("italico", False), ang=o.get("ang", 0.0))
                ctx.restore()
        elif tp == "placa":
            placa_protesto(ctx, x, y, s, t, o.get("texto", "DEVOLVAM\nNOSSOS\n11 DIAS!"))
        elif tp == "bissexto":
            regra_bissexto(ctx, x, y, t, o.get("tempos", []))
        elif tp == "quadro":
            quadro_satirico(ctx, x, y, s, t)
        elif tp == "vela":
            vela(ctx, x, y, s, t)
        elif tp == "cama":
            cama(ctx, x, y, s)
        elif tp == "coberta":
            coberta(ctx, x, y, s, t, o.get("cor", "#6a8fc9"))
        elif tp == "cabeca_dormindo":
            ator = dict(o["ator"])
            ctx.save()
            ctx.translate(x, y)
            ctx.rotate(o.get("ang", -1.35))
            tipo = dict(A.TIPOS[ator["tipo_p"]])
            exp = "dormindo" if t < o.get("acorda", 1e9) else o.get("exp_acordada", "confuso")
            abre = A.boca_falando(t, ator.get("falas"), 3)
            A.desenhar_cabeca(ctx, tipo, 60 * s * 1.28, t, exp, abre, 3, lw=3 * s)
            ctx.restore()
        elif tp == "brilho":
            brilho_radial(ctx, x, y, o.get("raio", 300) * s, o.get("cor", "#fff1c0"), o.get("alfa", 0.5))
        elif tp == "emote":
            A.emote(ctx, o["emote"], x, y, s, t, o.get("t", 0.0) or 0.0)
        elif tp == "jano":
            desenhar_jano(ctx, x, y, s, t)
        elif tp == "astrolabio":
            A.desenhar_item(ctx, "astrolabio", (x, y), 1, 64 * s, 3, t, 0)
        elif tp == "mesa":
            forma(ctx, lambda: ctx.rectangle(x - 220 * s, y - 40 * s, 440 * s, 40 * s), "#7a5236",
                  sombra=lambda: ctx.rectangle(x - 220 * s, y - 14 * s, 440 * s, 14 * s), lw=3)
            for xx in (x - 190 * s, x + 170 * s):
                forma(ctx, lambda xx=xx: ctx.rectangle(xx, y, 22 * s, 180 * s), "#6a4528", lw=3)
            if o.get("papeis", True):
                forma(ctx, lambda: ctx.rectangle(x - 120 * s, y - 52 * s, 170 * s, 14 * s), "#f4ead0", lw=2)
                A.desenhar_item(ctx, "pergaminho", (x + 120 * s, y - 50 * s), 1, 64 * s, 3, t, 90)

    def quadro(self, t):
        sup = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        ctx = cairo.Context(sup)
        z, cx, cy = self.camera(t)
        ctx.translate(W / 2, H / 2)
        ctx.scale(z, z)
        ctx.translate(-cx, -cy)
        fundo(ctx, self.spec.get("fundo", "info"), t, self.spec)
        objs = self.spec.get("objetos", [])
        for o in objs:
            if not o.get("frente") and not o.get("tela") and self.vis(o, t) > 0:
                self._obj(ctx, o, t)
        cabecas = {}
        atores = [a for a in self.spec.get("atores", []) if a.get("entra_t", -1e9) <= t <= a.get("sai_t", 1e9)]
        for a in sorted(atores, key=lambda a: a.get("chao", A.CHAO)):
            k = self.vis({"t": a.get("entra_t"), "ate": a.get("sai_t")}, t)
            if k < 1:
                ctx.push_group()
            xa, ya = A.desenhar_personagem(ctx, a, t)
            cabecas[a["id"]] = (xa, ya, a.get("escala", 1.0), a.get("olha", 1))
            if k < 1:
                ctx.pop_group_to_source()
                ctx.paint_with_alpha(k)
        for o in objs:
            if o.get("frente") and not o.get("tela") and self.vis(o, t) > 0:
                self._obj(ctx, o, t)
        for em in self.spec.get("emotes", []):
            if em["t"] <= t <= em.get("ate", em["t"] + 1.6) and em["ator"] in cabecas:
                xa, ya, e, f = cabecas[em["ator"]]
                kq = A.EMOTE_K
                A.emote(ctx, em["tipo"], xa + f * em.get("dx", 70) * e * kq, ya + em.get("dy", -110) * e * kq,
                        e * em.get("tam", 1.0) * (1.15 if A.CHIBI else 1.0), t, em["t"])
        # efeitos em coordenadas de tela
        ctx.identity_matrix()
        for fo in self.spec.get("foco", []):
            if fo["t"] <= t <= fo.get("ate", 1e9):
                A.linhas_foco(ctx, fo.get("cx", 960), fo.get("cy", 540), t, fo.get("r", 380), fo.get("n", 90),
                              alfa=fo.get("alfa", 0.5), cor=fo.get("cor", (0.08, 0.06, 0.1)))
        for ve in self.spec.get("velocidade", []):
            if ve["t"] <= t <= ve.get("ate", 1e9):
                A.linhas_velocidade(ctx, t, alfa=ve.get("alfa", 0.4))
        tom = self.spec.get("tom")
        if tom == "noite":
            ctx.set_source_rgba(0.04, 0.06, 0.2, 0.25)
            ctx.paint()
        elif tom == "quente":
            ctx.set_source_rgba(1.0, 0.7, 0.35, 0.08)
            ctx.paint()
        elif tom == "vela":
            lx, ly = self.spec.get("luz_xy", (960, 600))
            z, cx, cy = self.camera(t)
            sx = W / 2 + (lx - cx) * z
            sy = H / 2 + (ly - cy) * z
            g = cairo.RadialGradient(sx, sy, H * 0.10, sx, sy, H * 0.95)
            g.add_color_stop_rgba(0, 0.05, 0.04, 0.10, 0.0)
            g.add_color_stop_rgba(0.55, 0.05, 0.04, 0.12, 0.45)
            g.add_color_stop_rgba(1, 0.02, 0.02, 0.08, 0.75)
            ctx.set_source(g)
            ctx.paint()
        for o in objs:
            if o.get("tela") and self.vis(o, t) > 0:
                self._obj(ctx, o, t)
        for sx in self.spec.get("sfx", []):
            if sx["t"] <= t <= sx.get("ate", sx["t"] + 1.4):
                A.sfx(ctx, sx["texto"], sx.get("x", 960), sx.get("y", 300), sx.get("tam", 140), t, sx["t"], sx.get("cor", "#ffd23a"),
                      sx.get("ang", -0.12))
        for fl in self.spec.get("flash", []):
            if fl <= t <= fl + 0.18:
                ctx.set_source_rgba(1, 1, 1, 0.85 * (1 - (t - fl) / 0.18))
                ctx.paint()
        esc = self.spec.get("escurece")
        if esc:
            u = suave((t - esc[0]) / max(0.05, esc[1] - esc[0]))
            if u > 0:
                ctx.set_source_rgba(0, 0, 0, u * (esc[2] if len(esc) > 2 else 1))
                ctx.paint()
        g = cairo.RadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 0.98)
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(1, 0, 0, 0, self.spec.get("vinheta", 0.32))
        ctx.set_source(g)
        ctx.paint()
        sup.flush()
        return np.ndarray((H, W, 4), np.uint8, buffer=sup.get_data())[:, :, :3].copy()

    def _obj(self, ctx, o, t):
        k = self.vis(o, t)
        if k < 1:
            ctx.push_group()
        self.objeto(ctx, o, t)
        if k < 1:
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(k)


if __name__ == "__main__":
    import cv2
    nomes = ["forum", "senado", "alexandria", "campo", "espaco", "quarto", "vaticano", "convento", "londres", "suecia",
             "russia", "reveillon", "drama", "info", "jano"]
    tiles = []
    for n in nomes:
        img = CenaA({"fundo": n, "fundo_p": {"faixa": "FESTA DA COLHEITA"} if n == "campo" else {}, "duracao": 5}).quadro(1.3)
        tiles.append(cv2.resize(img, (480, 270)))
    while len(tiles) % 4:
        tiles.append(np.zeros_like(tiles[0]))
    linhas = [np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]
    cv2.imwrite("/home/claude/work/ano/folha_fundos.jpg", np.vstack(linhas))
    print("ok")
