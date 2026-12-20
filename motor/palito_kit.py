"""Kit extra do motor de bonecos palito: poses, acessorios, icones e cenarios novos."""
import math

import cairocffi as cairo

import palito as P
from palito import TINTA, PAPEL, DECOR, cor, lerp, suave, sai, ponto, forma, retang, texto, brilho

# ---------------------------------------------------------------- poses novas
Z = P.POSE_ZERO


def pose_alimentar(t, a):
    s = math.sin(2 * math.pi * t / 1.4)
    return dict(Z, torso=12, cabeca=10, ombro_d=80 + 6 * s, cotovelo_d=-8, ombro_e=-8, cotovelo_e=-18,
                quadril_e=-12, joelho_e=-8, quadril_d=20, joelho_d=-24)


def pose_furtivo(t, a):
    ph = 2 * math.pi * t / 0.95
    sw = math.sin(ph)
    return dict(Z, torso=16, cabeca=-6, quadril_e=22 * sw + 10, joelho_e=-40 - 20 * max(0, math.cos(ph)),
                quadril_d=-22 * sw + 10, joelho_d=-40 - 20 * max(0, -math.cos(ph)),
                ombro_d=70, cotovelo_d=95, ombro_e=55, cotovelo_e=100, y=4 * abs(sw))


def pose_rezar(t, a):
    s = math.sin(2 * math.pi * t / 2.4)
    return dict(Z, torso=2, cabeca=10 + s, quadril_e=2, joelho_e=-92, quadril_d=6, joelho_d=-92,
                ombro_d=38, cotovelo_d=112, ombro_e=30, cotovelo_e=122)


def pose_aquecer(t, a):
    s = math.sin(2 * math.pi * t / 0.18) * 1.5
    return dict(Z, torso=8, cabeca=4, ombro_d=88 + s, cotovelo_d=6, ombro_e=80 - s, cotovelo_e=10, quadril_e=-8,
                quadril_d=10)


def pose_nariz(t, a):
    s = math.sin(2 * math.pi * t / 0.3)
    return dict(Z, torso=-6, cabeca=-10, ombro_d=36, cotovelo_d=146, ombro_e=-60 + 30 * s, cotovelo_e=-40,
                quadril_e=-10, quadril_d=10)


def pose_chorar(t, a):
    s = math.sin(2 * math.pi * t / 0.35)
    return dict(Z, torso=4 + 2 * s, cabeca=14, ombro_d=34, cotovelo_d=150, ombro_e=26, cotovelo_e=150)


def pose_tremer(t, a):
    s = math.sin(t * 70)
    return dict(Z, dx=2.2 * s, torso=4, cabeca=6, ombro_d=48, cotovelo_d=100, ombro_e=52, cotovelo_e=96,
                quadril_e=-5, quadril_d=5)


def pose_ombros(t, a):
    k = suave(t / 0.25)
    s = math.sin(2 * math.pi * t / 2.0)
    return dict(Z, cabeca=8 * k + 2 * s, ombro_d=35, cotovelo_d=85 * k, ombro_e=-35, cotovelo_e=-85 * k)


def pose_protesto(t, a):
    s = abs(math.sin(2 * math.pi * t / 0.7))
    return dict(Z, y=-16 * s, ombro_d=168, cotovelo_d=-4, ombro_e=155, cotovelo_e=8, cabeca=-6,
                quadril_e=-8, quadril_d=8)


def pose_acenar(t, a):
    s = math.sin(2 * math.pi * t / 0.55)
    return dict(Z, ombro_d=150, cotovelo_d=22 + 26 * s, ombro_e=-14, cotovelo_e=-8, cabeca=-4)


def pose_carregar(t, a):
    base_ = P.pose_andar(t, a) if a.get("x1") is not None else dict(Z)
    return dict(base_, ombro_d=72, cotovelo_d=40, ombro_e=62, cotovelo_e=48, torso=-2)


def pose_espalhar(t, a):
    s = (math.sin(2 * math.pi * t / 0.9) + 1) / 2
    return dict(P.pose_andar(t * 0.6, a), torso=10, ombro_d=40 + 90 * s, cotovelo_d=10, ombro_e=60, cotovelo_e=40)


def pose_levantar(t, a):
    k = suave(t / 0.45)
    return dict(Z, torso=lerp(24, 4, k), cabeca=-6, ombro_d=lerp(70, 150, k), cotovelo_d=10,
                ombro_e=lerp(60, 140, k), cotovelo_e=16, quadril_e=-12, quadril_d=14)


def pose_comer(t, a):
    s = (math.sin(2 * math.pi * t / 0.5) + 1) / 2
    return dict(Z, torso=-2, cabeca=-4, ombro_d=30, cotovelo_d=110 + 30 * s, ombro_e=-12, cotovelo_e=-10)


def pose_assobiar(t, a):
    s = math.sin(2 * math.pi * t / 1.6)
    return dict(Z, torso=-3, cabeca=-12 + 3 * s, ombro_d=-26, cotovelo_d=-50, ombro_e=-34, cotovelo_e=-36)


def pose_procurar(t, a):
    base_ = P.pose_andar(t * 0.5, a) if a.get("x1") is not None else dict(Z)
    return dict(base_, torso=24, cabeca=-14, ombro_d=82, cotovelo_d=8, ombro_e=-10, cotovelo_e=-40)


def pose_sentar(t, a):
    s = math.sin(2 * math.pi * t / 3)
    return dict(Z, torso=2, cabeca=2 * s, quadril_e=86, joelho_e=-86, quadril_d=92, joelho_d=-90, ombro_d=40,
                cotovelo_d=40, ombro_e=30, cotovelo_e=45)


NOVAS = dict(alimentar=pose_alimentar, furtivo=pose_furtivo, rezar=pose_rezar, aquecer=pose_aquecer,
             nariz=pose_nariz, chorar=pose_chorar, tremer=pose_tremer, ombros=pose_ombros, protesto=pose_protesto,
             acenar=pose_acenar, carregar=pose_carregar, espalhar=pose_espalhar, levantar=pose_levantar,
             comer=pose_comer, assobiar=pose_assobiar, procurar=pose_procurar, sentar=pose_sentar)
ROSTOS = dict(alimentar=("abertos", "feliz"), furtivo=("abertos", "reta"), rezar=("fechados", "reta"),
              aquecer=("fechados", "feliz"), nariz=("apertados", "triste"), chorar=("fechados", "triste"),
              tremer=("arregalados", "reta"), ombros=("abertos", "reta"), protesto=("apertados", "aberta"),
              acenar=("abertos", "dentes"), carregar=("abertos", "feliz"), espalhar=("abertos", "feliz"),
              levantar=("abertos", "aberta"), comer=("fechados", "fala"), assobiar=("fechados", "o"),
              procurar=("arregalados", "reta"), sentar=("abertos", "feliz"))
P.ACOES.update(NOVAS)
P.ROSTO.update(ROSTOS)


# ---------------------------------------------------------------- acessorios
def acessorio(pena, ator, c, r, f, s, lw, t, pescoco, quadril_m, cid):
    """desenha acessorios extras na cabeca/corpo; quadril_m e pescoco ja no espaco da cena"""
    ctx = pena.c
    a = ator.get("acessorio")
    lista = ator.get("acessorios", [])
    itens = ([a] if a else []) + list(lista)
    cor_ac = cor(ator.get("cor", "#e63946"))
    for ac in itens:
        if ac == "bigode":
            b = (c[0] + f * 0.36 * r, c[1] + 0.2 * r)
            for lado in (-1, 1):
                pena.curva((b[0], b[1]), (b[0] + lado * 0.25 * r, b[1] - 0.05 * r), (b[0] + lado * 0.42 * r, b[1] + 0.12 * r),
                           0.11 * r, chave=(cid, 70 + lado))
        elif ac == "barba":
            def bb():
                ctx.move_to(c[0] - 0.85 * r, c[1] + 0.05 * r)
                ctx.curve_to(c[0] - 0.9 * r, c[1] + 1.5 * r, c[0] + 0.9 * r, c[1] + 1.5 * r, c[0] + 0.85 * r, c[1] + 0.05 * r)
                ctx.curve_to(c[0] + 0.4 * r, c[1] + 0.5 * r, c[0] - 0.4 * r, c[1] + 0.5 * r, c[0] - 0.85 * r, c[1] + 0.05 * r)
                ctx.close_path()
            forma(ctx, bb, (1, 1, 1, 1), TINTA, 0.12 * r)
        elif ac == "coroa":
            y0 = c[1] - 0.8 * r

            def cr():
                ctx.move_to(c[0] - 0.75 * r, y0)
                for k, (dx, dy) in enumerate(((-0.75, -0.75), (-0.38, -0.35), (0, -0.85), (0.38, -0.35), (0.75, -0.75), (0.75, 0))):
                    ctx.line_to(c[0] + dx * r, y0 + dy * r)
                ctx.close_path()
            forma(ctx, cr, cor("#ffd166"), TINTA, 0.12 * r)
        elif ac == "capuz":
            ctx.arc(c[0], c[1], r * 1.18, math.pi * 0.95, math.pi * 2.05)
            forma(ctx, lambda: None, cor(ator.get("cor", "#8d6e63")), TINTA, 0.12 * r)
        elif ac == "oculos":
            for k, dx in enumerate((0.12, 0.52)):
                ctx.arc(c[0] + f * dx * r, c[1] - 0.12 * r, 0.2 * r, 0, 2 * math.pi)
                ctx.set_source_rgba(*TINTA, 1)
                ctx.set_line_width(0.07 * r)
                ctx.stroke()
        elif ac == "gravata":
            p0 = pescoco
            pena.linha([(p0[0], p0[1] + 4 * s), (p0[0] + f * 3 * s, p0[1] + 46 * s)], 9 * s, cor(ator.get("cor2", "#e63946"))[:3],
                       chave=(cid, 80))
        elif ac in ("tunica", "camisa"):
            p0, q = pescoco, quadril_m
            larg_baixo = 46 * s if ac == "tunica" else 24 * s
            fundo_y = q[1] + (60 * s if ac == "tunica" else 0)

            def tn():
                ctx.move_to(p0[0] - 14 * s, p0[1] + 6 * s)
                ctx.line_to(p0[0] + 14 * s, p0[1] + 6 * s)
                ctx.line_to(q[0] + larg_baixo, fundo_y)
                ctx.line_to(q[0] - larg_baixo, fundo_y)
                ctx.close_path()
            forma(ctx, tn, cor(ator.get("cor2", ator.get("cor", "#2a9d8f"))), TINTA, lw * 0.6)


def item_na_mao(pena, ator, mao, ang, f, s, t, cid):
    ctx = pena.c
    item = ator.get("segura")
    if not item or item == "bastao":
        return
    if item == "pao":
        forma(ctx, lambda: (ctx.save(), ctx.translate(mao[0] + f * 14 * s, mao[1]), ctx.scale(1, 0.62),
                            ctx.arc(0, 0, 24 * s, 0, 2 * math.pi), ctx.restore()), cor("#d4a373"), TINTA, 5 * s)
    elif item == "lupa":
        cabo = ponto(mao, ang, 34 * s, f)
        pena.linha([mao, cabo], 9 * s, cor("#6d4c41")[:3], chave=(cid, 90))
        cc = ponto(mao, ang, 62 * s, f)
        forma(ctx, lambda: ctx.arc(cc[0], cc[1], 28 * s, 0, 2 * math.pi), (0.8, 0.92, 1, 0.7), TINTA, 7 * s)
    elif item == "lanterna":
        pena.linha([mao, ponto(mao, ang, 30 * s, f)], 12 * s, cor("#495057")[:3], chave=(cid, 91))
        p1 = ponto(mao, ang, 30 * s, f)
        ctx.move_to(*p1)
        ctx.line_to(*ponto(p1, ang - 18, 220 * s, f))
        ctx.line_to(*ponto(p1, ang + 18, 220 * s, f))
        ctx.close_path()
        ctx.set_source_rgba(1, 0.95, 0.6, 0.35)
        ctx.fill()
    elif item == "cajado":
        topo = ponto(mao, 180, 120 * s, f)
        baixo = ponto(mao, 0, 110 * s, f)
        pena.linha([baixo, topo], 9 * s, cor("#8d6e63")[:3], chave=(cid, 92))
        pena.curva(topo, (topo[0] + f * 30 * s, topo[1] - 34 * s), (topo[0] + f * 46 * s, topo[1] + 6 * s), 9 * s,
                   cor("#8d6e63")[:3], chave=(cid, 93))
    elif item == "placa":
        haste_topo = ponto(mao, 180, 70 * s, f)
        pena.linha([ponto(mao, 0, 30 * s, f), haste_topo], 8 * s, cor("#8d6e63")[:3], chave=(cid, 94))
        w, h = 230 * s, 90 * s
        x0, y0 = haste_topo[0] - w / 2, haste_topo[1] - h
        forma(ctx, lambda: retang(ctx, x0, y0, w, h, 8 * s), (1, 1, 1, 1), TINTA, 6 * s)
        texto(ctx, ator.get("placa_texto", "!"), x0 + w / 2, y0 + h / 2, 30 * s, P.FONTE_FORTE, cor("#c1121f"))
    elif item == "presente":
        p = ponto(mao, 90, 26 * s, f)
        P.desenhar_presente(ctx, pena, p[0], p[1] + 34 * s, 0.8 * s, ator.get("cor_presente", "#2a9d8f"), chave=cid)
    elif item == "balde":
        def bd():
            ctx.move_to(mao[0] - 26 * s, mao[1] + 6 * s)
            ctx.line_to(mao[0] + 26 * s, mao[1] + 6 * s)
            ctx.line_to(mao[0] + 20 * s, mao[1] + 56 * s)
            ctx.line_to(mao[0] - 20 * s, mao[1] + 56 * s)
            ctx.close_path()
        forma(ctx, bd, cor("#adb5bd"), TINTA, 6 * s)
    elif item == "papel":
        forma(ctx, lambda: retang(ctx, mao[0] - 16 * s, mao[1] - 22 * s, 32 * s, 40 * s, 6 * s), (1, 1, 1, 1), TINTA, 5 * s)
        forma(ctx, lambda: ctx.arc(mao[0], mao[1] - 2 * s, 6 * s, 0, 2 * math.pi), (0.85, 0.85, 0.85, 1), TINTA, 3 * s)
    elif item == "megafone":
        p1 = ponto(mao, ang, 60 * s, f)
        ctx.move_to(*mao)
        ctx.line_to(*ponto(p1, ang + 90, 26 * s, f))
        ctx.line_to(*ponto(p1, ang - 90, 26 * s, f))
        ctx.close_path()
        forma(ctx, lambda: None, cor("#f4a261"), TINTA, 5 * s)


# ---------------------------------------------------------------- icones (objetos)
def coco(ctx, x, y, s, olhos=True):
    for k, (rx, dy) in enumerate(((44, 0), (32, -30), (20, -54))):
        forma(ctx, lambda: (ctx.save(), ctx.translate(x, y - 18 * s + dy * s), ctx.scale(1, 0.62),
                            ctx.arc(0, 0, rx * s, 0, 2 * math.pi), ctx.restore()), cor("#8d5524"), TINTA, 5 * s)
    forma(ctx, lambda: (ctx.move_to(x - 6 * s, y - 84 * s), ctx.curve_to(x, y - 104 * s, x + 14 * s, y - 92 * s, x + 4 * s, y - 80 * s)),
          None, TINTA, 5 * s)
    if olhos:
        for dx in (-12, 12):
            forma(ctx, lambda: ctx.arc(x + dx * s, y - 34 * s, 7 * s, 0, 2 * math.pi), (1, 1, 1, 1), TINTA, 3 * s)
            ctx.arc(x + dx * s + 1.5 * s, y - 34 * s, 3 * s, 0, 2 * math.pi)
            ctx.set_source_rgba(*TINTA, 1)
            ctx.fill()
        ctx.arc(x, y - 22 * s, 9 * s, 0.15 * math.pi, 0.85 * math.pi)
        ctx.set_source_rgba(*TINTA, 1)
        ctx.set_line_width(3.5 * s)
        ctx.stroke()


def peixe(ctx, pena, x, y, s, t, fedor=True):
    def corpo():
        ctx.move_to(x - 70 * s, y - 30 * s)
        ctx.curve_to(x - 30 * s, y - 70 * s, x + 40 * s, y - 60 * s, x + 60 * s, y - 30 * s)
        ctx.curve_to(x + 40 * s, y, x - 30 * s, y + 6 * s, x - 70 * s, y - 30 * s)
        ctx.close_path()
    forma(ctx, corpo, cor("#9fb3c8"), TINTA, 6 * s)
    ctx.move_to(x + 56 * s, y - 30 * s)
    ctx.line_to(x + 92 * s, y - 56 * s)
    ctx.line_to(x + 92 * s, y - 4 * s)
    ctx.close_path()
    forma(ctx, lambda: None, cor("#9fb3c8"), TINTA, 6 * s)
    ctx.arc(x - 44 * s, y - 38 * s, 5 * s, 0, 2 * math.pi)
    ctx.set_source_rgba(*TINTA, 1)
    ctx.fill()
    if fedor:
        for k in range(3):
            fase = t * 2 + k
            xx = x - 30 * s + k * 34 * s
            pts = [(xx + 10 * s * math.sin(fase * 3 + j), y - 80 * s - j * 18 * s) for j in range(5)]
            pena.linha(pts, 5 * s, cor("#6a994e")[:3], chave=("fedor", k))


def calendario(ctx, x, y, s, linha1, linha2):
    w, h = 230 * s, 250 * s
    forma(ctx, lambda: retang(ctx, x - w / 2, y - h, w, h, 14 * s), (1, 1, 1, 1), TINTA, 7 * s)
    forma(ctx, lambda: retang(ctx, x - w / 2, y - h, w, 70 * s, 14 * s), cor("#e63946"), TINTA, 7 * s)
    texto(ctx, linha2, x, y - h + 36 * s, 40 * s, P.FONTE_FORTE, (1, 1, 1))
    texto(ctx, linha1, x, y - h / 2 + 30 * s, 120 * s, P.FONTE_FORTE, TINTA)
    for dx in (-60, 60):
        forma(ctx, lambda: retang(ctx, x + dx * s - 8 * s, y - h - 22 * s, 16 * s, 40 * s, 8 * s), cor("#adb5bd"), TINTA, 4 * s)


def placa_proibido(ctx, pena, x, y, s, txt):
    pena.linha([(x, y), (x, y - 260 * s)], 10 * s, cor("#6c757d")[:3], chave=("pl", 0))
    cx, cy = x, y - 340 * s
    forma(ctx, lambda: ctx.arc(cx, cy, 90 * s, 0, 2 * math.pi), (1, 1, 1, 1), cor("#c1121f"), 16 * s)
    # bonequinho agachado
    pena.linha([(cx - 20 * s, cy - 10 * s), (cx + 6 * s, cy + 14 * s), (cx + 30 * s, cy + 40 * s)], 8 * s, chave=("pl", 1))
    pena.linha([(cx + 6 * s, cy + 14 * s), (cx - 24 * s, cy + 40 * s)], 8 * s, chave=("pl", 2))
    ctx.arc(cx - 26 * s, cy - 30 * s, 14 * s, 0, 2 * math.pi)
    ctx.set_source_rgba(*TINTA, 1)
    ctx.fill()
    pena.linha([(cx - 64 * s, cy - 64 * s), (cx + 64 * s, cy + 64 * s)], 16 * s, cor("#c1121f")[:3], chave=("pl", 3))
    if txt:
        w = 320 * s
        forma(ctx, lambda: retang(ctx, cx - w / 2, cy + 110 * s, w, 70 * s, 8 * s), (1, 1, 1, 1), TINTA, 5 * s)
        texto(ctx, txt, cx, cy + 145 * s, 28 * s, P.FONTE_FORTE, cor("#c1121f"))


def rotulo(ctx, pena, x, y, s, txt, alvo=None, cor_txt="#1b1b1b"):
    if alvo:
        pena.linha([(x, y), alvo], 6 * s, chave=("rot", txt))
        ang = math.atan2(alvo[1] - y, alvo[0] - x)
        for d in (-0.5, 0.5):
            ctx.move_to(*alvo)
            ctx.line_to(alvo[0] - 22 * s * math.cos(ang + d), alvo[1] - 22 * s * math.sin(ang + d))
            ctx.set_source_rgba(*TINTA, 1)
            ctx.set_line_width(6 * s)
            ctx.stroke()
    ctx.select_font_face(P.FONTE_BALAO, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(44 * s)
    ext = ctx.text_extents(txt)
    w, h = ext[2] + 40 * s, 70 * s
    forma(ctx, lambda: retang(ctx, x - w / 2, y - h / 2, w, h, 16 * s), (1, 1, 1, 1), TINTA, 5 * s)
    texto(ctx, txt, x, y, 44 * s, P.FONTE_BALAO, cor(cor_txt))


def check(ctx, pena, x, y, s, ok=True):
    forma(ctx, lambda: ctx.arc(x, y, 60 * s, 0, 2 * math.pi), cor("#2a9d8f" if ok else "#e63946"), TINTA, 6 * s)
    if ok:
        pena.linha([(x - 28 * s, y + 2 * s), (x - 6 * s, y + 24 * s), (x + 30 * s, y - 22 * s)], 14 * s, (1, 1, 1), chave=("ck", x))
    else:
        pena.linha([(x - 24 * s, y - 24 * s), (x + 24 * s, y + 24 * s)], 14 * s, (1, 1, 1), chave=("xk", x))
        pena.linha([(x + 24 * s, y - 24 * s), (x - 24 * s, y + 24 * s)], 14 * s, (1, 1, 1), chave=("xk2", x))


def trevo(ctx, x, y, s):
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        forma(ctx, lambda: ctx.arc(x + math.cos(a) * 24 * s, y + math.sin(a) * 24 * s, 24 * s, 0, 2 * math.pi), cor("#52b788"), TINTA, 5 * s)
    forma(ctx, lambda: (ctx.move_to(x, y), ctx.curve_to(x + 10 * s, y + 40 * s, x + 20 * s, y + 60 * s, x + 30 * s, y + 80 * s)), None, TINTA, 6 * s)


def nuvem(ctx, pena, x, y, s, t, chuva=True):
    for dx, dy, rr in ((-50, 0, 44), (0, -24, 56), (54, 0, 44), (0, 14, 46)):
        forma(ctx, lambda: ctx.arc(x + dx * s, y + dy * s, rr * s, 0, 2 * math.pi), cor("#8d99ae"), None)
    forma(ctx, lambda: (ctx.move_to(x - 94 * s, y + 20 * s), ctx.line_to(x + 98 * s, y + 20 * s)), None, None)
    if chuva:
        for k in range(6):
            yy = y + 50 * s + ((t * 380 + k * 47) % 130) * s
            xx = x - 70 * s + k * 28 * s
            pena.linha([(xx, yy), (xx - 6 * s, yy + 22 * s)], 5 * s, cor("#4895ef")[:3], chave=("chuva", k))


def gato(ctx, pena, x, y, s, t):
    ph = math.sin(t * 9)
    forma(ctx, lambda: (ctx.save(), ctx.translate(x, y - 60 * s), ctx.scale(1, 0.55), ctx.arc(0, 0, 70 * s, 0, 2 * math.pi),
                        ctx.restore()), TINTA + (1,), None)
    forma(ctx, lambda: ctx.arc(x - 70 * s, y - 90 * s, 32 * s, 0, 2 * math.pi), TINTA + (1,), None)
    for dx in (-90, -56):
        ctx.move_to(x + dx * s, y - 112 * s)
        ctx.line_to(x + dx * s + 8 * s, y - 140 * s)
        ctx.line_to(x + dx * s + 18 * s, y - 112 * s)
        ctx.close_path()
        ctx.set_source_rgba(*TINTA, 1)
        ctx.fill()
    for k, dx in enumerate((-46, -20, 24, 50)):
        pena.linha([(x + dx * s, y - 40 * s), (x + dx * s + (10 if k % 2 else -10) * ph * s, y)], 9 * s, chave=("gp", k))
    pena.curva((x + 66 * s, y - 64 * s), (x + 110 * s, y - 90 * s), (x + 100 * s, y - 140 * s), 9 * s, chave=("gr", 0))
    for dx in (-80, -60):
        forma(ctx, lambda: ctx.arc(x + dx * s, y - 94 * s, 5 * s, 0, 2 * math.pi), cor("#ffd166"), None)


def broto(ctx, x, y, s, k):
    k = max(0.0, min(1.0, k))
    h = 90 * s * k
    forma(ctx, lambda: (ctx.move_to(x, y), ctx.line_to(x, y - h)), None, cor("#2d6a4f"), 7 * s)
    if k > 0.4:
        for lado in (-1, 1):
            kk = (k - 0.4) / 0.6
            ctx.save()
            ctx.translate(x, y - h * 0.7)
            ctx.rotate(lado * 0.7)
            ctx.scale(kk, kk)
            ctx.move_to(0, 0)
            ctx.curve_to(lado * 20 * s, -30 * s, lado * 50 * s, -20 * s, lado * 56 * s, 0)
            ctx.curve_to(lado * 40 * s, 14 * s, lado * 14 * s, 10 * s, 0, 0)
            ctx.restore()
            forma(ctx, lambda: None, cor("#74c69d"), TINTA, 4 * s)


def chamas(ctx, x, y, s, t, n=3, larg=50):
    for k in range(n):
        fl = 1 + 0.18 * math.sin(2 * math.pi * t * 3 + k * 1.7)
        cx = x + (k - (n - 1) / 2) * larg * s
        ctx.move_to(cx - 28 * s, y)
        ctx.curve_to(cx - 34 * s, y - 60 * s * fl, cx, y - 120 * s * fl, cx, y - 132 * s * fl)
        ctx.curve_to(cx + 8 * s, y - 90 * s * fl, cx + 36 * s, y - 50 * s * fl, cx + 28 * s, y)
        ctx.close_path()
        forma(ctx, lambda: None, (1.0, 0.62 - 0.1 * (k % 3), 0.15, 1), TINTA, 3 * s)


def tronco_simples(ctx, pena, x, y, s, rotulo_txt=None, chama=False, t=0):
    comp, alt = 260 * s, 100 * s
    forma(ctx, lambda: retang(ctx, x - comp / 2, y - alt, comp, alt, alt / 2), cor("#9a6334"), TINTA, 7 * s)
    forma(ctx, lambda: (ctx.save(), ctx.translate(x - comp / 2 + 8 * s, y - alt / 2), ctx.scale(0.6, 1),
                        ctx.arc(0, 0, alt / 2, 0, 2 * math.pi), ctx.restore()), cor("#e3b27a"), TINTA, 7 * s)
    if chama:
        chamas(ctx, x, y - alt * 0.6, s * 0.9, t, n=4, larg=55)
    if rotulo_txt:
        rotulo(ctx, pena, x, y + 70 * s, s * 0.8, rotulo_txt)


def mapa_iberia(ctx, pena, x, y, s, t, destaque_k=1.0):
    """peninsula iberica estilizada (aproximada) com a Catalunha marcada e o pino de Barcelona"""
    pts = [(-430, -250), (-300, -300), (-120, -280), (60, -300), (230, -250), (330, -200), (300, -120), (250, -40),
           (180, 60), (120, 150), (40, 230), (-80, 270), (-200, 260), (-300, 230), (-380, 170), (-420, 60), (-440, -80)]
    ctx.move_to(x + pts[0][0] * s, y + pts[0][1] * s)
    for px, py in pts[1:]:
        ctx.line_to(x + px * s, y + py * s)
    ctx.close_path()
    forma(ctx, lambda: None, cor("#f1e3c6"), TINTA, 7 * s)
    # Portugal (faixa da esquerda)
    pena.linha([(x - 330 * s, y - 290 * s), (x - 300 * s, y - 120 * s), (x - 310 * s, y + 40 * s), (x - 280 * s, y + 160 * s),
                (x - 300 * s, y + 235 * s)], 5 * s, DECOR, chave=("pt", 0))
    texto(ctx, "PORTUGAL", x - 380 * s, y, 26 * s, P.FONTE_FORTE, DECOR)
    texto(ctx, "ESPANHA", x - 60 * s, y + 20 * s, 48 * s, P.FONTE_FORTE, DECOR)
    # Catalunha: cantinho de cima a direita, com as listras da bandeira
    cat = [(150, -268), (230, -250), (330, -200), (300, -120), (250, -40), (190, -60), (160, -160)]
    k = suave(destaque_k)
    ctx.save()
    ctx.move_to(x + cat[0][0] * s, y + cat[0][1] * s)
    for px, py in cat[1:]:
        ctx.line_to(x + px * s, y + py * s)
    ctx.close_path()
    ctx.set_source_rgba(1.0, 0.82, 0.25, 0.95 * k)
    ctx.fill_preserve()
    ctx.clip()
    for j in range(4):
        yy = y + (-260 + j * 62) * s
        ctx.rectangle(x + 140 * s, yy + 14 * s, 200 * s, 22 * s)
        ctx.set_source_rgba(0.85, 0.12, 0.15, 0.9 * k)
        ctx.fill()
    ctx.restore()
    ctx.move_to(x + cat[0][0] * s, y + cat[0][1] * s)
    for px, py in cat[1:]:
        ctx.line_to(x + px * s, y + py * s)
    ctx.close_path()
    ctx.set_source_rgba(*TINTA, 1)
    ctx.set_line_width(6 * s)
    ctx.stroke()
    # pino de Barcelona
    bx, by = x + 262 * s, y - 112 * s
    pul = 1 + 0.08 * math.sin(t * 6)
    forma(ctx, lambda: (ctx.move_to(bx, by), ctx.curve_to(bx - 40 * s * pul, by - 50 * s, bx - 30 * s, by - 96 * s, bx, by - 96 * s),
                        ctx.curve_to(bx + 30 * s, by - 96 * s, bx + 40 * s * pul, by - 50 * s, bx, by)), cor("#e63946"), TINTA, 5 * s)
    forma(ctx, lambda: ctx.arc(bx, by - 66 * s, 12 * s, 0, 2 * math.pi), (1, 1, 1, 1), None)
    rotulo(ctx, pena, bx + 150 * s, by - 150 * s, s * 0.8, "BARCELONA")


def azulejos(ctx, pena, x, y, s, t, n_vis=12):
    """grade de azulejos azul e branco, cada um com uma profissao; um deles e o caganer"""
    oficios = ["padeiro", "ferreiro", "pescador", "pastor", "lavrador", "caganer", "musico", "sapateiro", "vendedor",
               "carpinteiro", "pintor", "costureira"]
    lado = 150 * s
    for k in range(min(n_vis, 12)):
        lin, col = divmod(k, 4)
        x0 = x + (col - 2) * (lado + 12 * s)
        y0 = y + (lin - 1.5) * (lado + 12 * s)
        forma(ctx, lambda: ctx.rectangle(x0, y0, lado, lado), (0.97, 0.98, 1.0, 1), cor("#1d4e89"), 6 * s)
        ctx.rectangle(x0 + 10 * s, y0 + 10 * s, lado - 20 * s, lado - 20 * s)
        ctx.set_source_rgba(0.11, 0.31, 0.54, 1)
        ctx.set_line_width(3 * s)
        ctx.stroke()
        cx, cy = x0 + lado / 2, y0 + lado * 0.72
        azul = cor("#1d4e89")[:3]
        if oficios[k] == "caganer":
            pena.linha([(cx - 14 * s, cy - 30 * s), (cx, cy - 6 * s)], 6 * s, azul, chave=("az", k, 1))
            pena.linha([(cx, cy - 6 * s), (cx + 18 * s, cy - 14 * s), (cx + 22 * s, cy + 10 * s)], 6 * s, azul, chave=("az", k, 2))
            ctx.arc(cx - 18 * s, cy - 44 * s, 12 * s, 0, 2 * math.pi)
            ctx.set_source_rgba(*azul, 1)
            ctx.fill()
            for j, rr in enumerate((10, 7, 4)):
                ctx.arc(cx - 16 * s, cy + 8 * s - j * 7 * s, rr * s, math.pi, 2 * math.pi)
                ctx.fill()
        else:
            pena.linha([(cx, cy - 40 * s), (cx, cy - 8 * s)], 6 * s, azul, chave=("az", k, 1))
            pena.linha([(cx - 14 * s, cy + 18 * s), (cx, cy - 8 * s), (cx + 14 * s, cy + 18 * s)], 6 * s, azul, chave=("az", k, 2))
            pena.linha([(cx - 22 * s, cy - 30 * s), (cx, cy - 36 * s), (cx + 26 * s, cy - 44 * s + 6 * s * math.sin(t * 4 + k))],
                       6 * s, azul, chave=("az", k, 3))
            ctx.arc(cx, cy - 54 * s, 12 * s, 0, 2 * math.pi)
            ctx.set_source_rgba(*azul, 1)
            ctx.fill()


def botao_inscrever(ctx, x, y, s, t):
    pul = 1 + 0.04 * math.sin(t * 5)
    w, h = 380 * s * pul, 96 * s * pul
    forma(ctx, lambda: retang(ctx, x - w / 2, y - h / 2, w, h, 20 * s), cor("#d62828"), TINTA, 7 * s)
    texto(ctx, "INSCREVA-SE", x, y, 50 * s * pul, P.FONTE_FORTE, (1, 1, 1))


def holofote(ctx, x, y_chao, s):
    ctx.move_to(x - 40 * s, -200)
    ctx.line_to(x + 40 * s, -200)
    ctx.line_to(x + 260 * s, y_chao)
    ctx.line_to(x - 260 * s, y_chao)
    ctx.close_path()
    ctx.set_source_rgba(1, 0.97, 0.75, 0.55)
    ctx.fill()
    ctx.save()
    ctx.translate(x, y_chao)
    ctx.scale(260 * s, 40 * s)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(1, 0.95, 0.65, 0.7)
    ctx.fill()


def objeto(ctx, pena, o, x, y, s, t, dt):
    """desenha os tipos novos; devolve False se o tipo nao for daqui"""
    tp = o["tipo"]
    if tp == "laranja":
        forma(ctx, lambda: ctx.arc(x, y - 34 * s, 34 * s, math.pi * 0.1, math.pi * 0.9), cor("#f77f00"), TINTA, 6 * s)
        forma(ctx, lambda: ctx.arc(x, y - 34 * s, 24 * s, math.pi * 0.1, math.pi * 0.9), cor("#fcbf49"), None)
    elif tp == "pao":
        forma(ctx, lambda: (ctx.save(), ctx.translate(x, y - 30 * s), ctx.scale(1.6, 0.8), ctx.arc(0, 0, 34 * s, 0, 2 * math.pi),
                            ctx.restore()), cor("#d4a373"), TINTA, 6 * s)
        for k in range(3):
            pena.linha([(x - 30 * s + k * 28 * s, y - 50 * s), (x - 18 * s + k * 28 * s, y - 30 * s)], 4 * s, cor("#9c6644")[:3],
                       chave=("pao", k))
    elif tp == "castanha":
        for k, dx in enumerate((-26, 0, 26)):
            forma(ctx, lambda: (ctx.save(), ctx.translate(x + dx * s, y - 22 * s), ctx.scale(0.9, 1.1), ctx.arc(0, 0, 20 * s, 0, 2 * math.pi),
                                ctx.restore()), cor("#7f4f24"), TINTA, 5 * s)
    elif tp == "copo":
        def cp():
            ctx.move_to(x - 30 * s, y - 100 * s)
            ctx.line_to(x + 30 * s, y - 100 * s)
            ctx.line_to(x + 24 * s, y)
            ctx.line_to(x - 24 * s, y)
            ctx.close_path()
        forma(ctx, cp, (0.85, 0.93, 1.0, 0.9), TINTA, 6 * s)
        ctx.rectangle(x - 26 * s, y - 60 * s, 52 * s, 56 * s)
        ctx.set_source_rgba(0.38, 0.64, 0.95, 0.6)
        ctx.fill()
    elif tp == "vinho":
        forma(ctx, lambda: retang(ctx, x - 26 * s, y - 130 * s, 52 * s, 130 * s, 14 * s), cor("#6a040f"), TINTA, 6 * s)
        forma(ctx, lambda: ctx.rectangle(x - 10 * s, y - 180 * s, 20 * s, 54 * s), cor("#6a040f"), TINTA, 6 * s)
        forma(ctx, lambda: ctx.rectangle(x - 22 * s, y - 100 * s, 44 * s, 44 * s), (1, 0.97, 0.9, 1), TINTA, 4 * s)
    elif tp == "chocolate":
        forma(ctx, lambda: retang(ctx, x - 60 * s, y - 40 * s, 120 * s, 40 * s, 6 * s), cor("#6f4518"), TINTA, 6 * s)
        forma(ctx, lambda: retang(ctx, x - 20 * s, y - 44 * s, 80 * s, 48 * s, 6 * s), cor("#e63946"), TINTA, 5 * s)
    elif tp == "carvao":
        for k, (dx, rr) in enumerate(((-24, 24), (14, 28), (0, 20))):
            forma(ctx, lambda: ctx.arc(x + dx * s, y - rr * s - (14 * s if k == 2 else 0), rr * s, 0, 2 * math.pi), (0.12, 0.12, 0.13, 1),
                  TINTA, 4 * s)
    elif tp == "arenque":
        peixe(ctx, pena, x, y, s, t)
    elif tp == "coco":
        coco(ctx, x, y, s)
    elif tp == "calendario":
        calendario(ctx, x, y, s, o.get("linha1", "8"), o.get("linha2", "DEZ"))
    elif tp == "proibido":
        placa_proibido(ctx, pena, x, y, s, o.get("texto"))
    elif tp == "rotulo":
        rotulo(ctx, pena, x, y, s, o.get("texto", ""), tuple(o["alvo"]) if o.get("alvo") else None)
    elif tp == "check":
        check(ctx, pena, x, y, s, o.get("ok", True))
    elif tp == "trevo":
        trevo(ctx, x, y, s)
    elif tp == "nuvem":
        nuvem(ctx, pena, x, y, s, t, o.get("chuva", True))
    elif tp == "gato":
        gx = x + o.get("vx", 0) * dt
        gato(ctx, pena, gx, y, s, t)
    elif tp == "broto":
        broto(ctx, x, y, s, dt / o.get("cresce", 1.2))
    elif tp == "chamas":
        chamas(ctx, x, y, s, t, o.get("n", 3), o.get("larg", 50))
    elif tp == "fogueira":
        for k, ang in enumerate((-0.5, 0.5)):
            ctx.save()
            ctx.translate(x, y - 14 * s)
            ctx.rotate(ang)
            forma(ctx, lambda: retang(ctx, -90 * s, -14 * s, 180 * s, 28 * s, 14 * s), cor("#8d5524"), TINTA, 5 * s)
            ctx.restore()
        chamas(ctx, x, y - 20 * s, s, t, 3, 40)
    elif tp == "tronco":
        tronco_simples(ctx, pena, x, y, s, o.get("texto"), o.get("fogo", False), t)
    elif tp == "mapa":
        mapa_iberia(ctx, pena, x, y, s, t, (dt - o.get("destaca_em", 0.6)) / 0.5)
    elif tp == "azulejos":
        azulejos(ctx, pena, x, y, s, t, int(1 + dt / 0.12))
    elif tp == "botao":
        botao_inscrever(ctx, x, y, s, t)
    elif tp == "holofote":
        holofote(ctx, x, y, s)
    elif tp == "zzz":
        for k in range(3):
            u = ((dt * 0.5) + k / 3) % 1
            texto(ctx, "z", x + 30 * s * u + k * 6 * s, y - 120 * s * u, (30 + 20 * k) * s, P.FONTE_BALAO, TINTA)
    elif tp in ("interrogacao", "exclamacao"):
        ch = "?" if tp == "interrogacao" else "!"
        bob = 8 * s * math.sin(t * 5 + x)
        texto(ctx, ch, x, y + bob, o.get("tam", 110) * s, P.FONTE_FORTE, cor(o.get("cor", "#1b1b1b")), contorno=(1, 1, 1), larg_cont=8 * s)
    elif tp == "gota":
        yy = y + (dt * 60 % 40) * s
        forma(ctx, lambda: (ctx.move_to(x, yy - 30 * s), ctx.curve_to(x + 20 * s, yy - 4 * s, x + 14 * s, yy + 10 * s, x, yy + 10 * s),
                            ctx.curve_to(x - 14 * s, yy + 10 * s, x - 20 * s, yy - 4 * s, x, yy - 30 * s)), cor("#4cc9f0"), TINTA, 4 * s)
    elif tp == "puf":
        k = min(1.0, dt / 0.5)
        for j in range(7):
            a = 2 * math.pi * j / 7
            rr = (40 + 60 * k) * s
            ctx.arc(x + math.cos(a) * rr, y - 80 * s + math.sin(a) * rr * 0.6, (36 - 20 * k) * s, 0, 2 * math.pi)
            ctx.set_source_rgba(0.85, 0.85, 0.85, 0.9 * (1 - k))
            ctx.fill()
    elif tp == "cinzas":
        for j in range(26):
            u = ((dt * 0.8) + j / 26) % 1
            px = x + (j * 37 % 300 - 150) * s + 80 * s * u
            py = y - 140 * s + 140 * s * u * u
            ctx.arc(px, py, 5 * s, 0, 2 * math.pi)
            ctx.set_source_rgba(0.45, 0.45, 0.45, 0.8 * (1 - u))
            ctx.fill()
    elif tp == "trofeu":
        forma(ctx, lambda: (ctx.move_to(x - 60 * s, y - 200 * s), ctx.line_to(x + 60 * s, y - 200 * s), ctx.curve_to(x + 60 * s, y - 110 * s, x + 20 * s, y - 90 * s, x, y - 90 * s),
                            ctx.curve_to(x - 20 * s, y - 90 * s, x - 60 * s, y - 110 * s, x - 60 * s, y - 200 * s)), cor("#ffd166"), TINTA, 6 * s)
        forma(ctx, lambda: ctx.rectangle(x - 12 * s, y - 92 * s, 24 * s, 52 * s), cor("#ffd166"), TINTA, 5 * s)
        forma(ctx, lambda: ctx.rectangle(x - 50 * s, y - 40 * s, 100 * s, 40 * s), cor("#bc6c25"), TINTA, 5 * s)
    elif tp == "papel_hig":
        forma(ctx, lambda: retang(ctx, x - 30 * s, y - 70 * s, 60 * s, 70 * s, 10 * s), (1, 1, 1, 1), TINTA, 5 * s)
        forma(ctx, lambda: ctx.arc(x, y - 35 * s, 10 * s, 0, 2 * math.pi), (0.85, 0.85, 0.85, 1), TINTA, 3 * s)
    elif tp == "barraca":
        cores = o.get("cores", ["#e63946", "#ffffff"])
        w = o.get("larg", 420) * s
        forma(ctx, lambda: ctx.rectangle(x - w / 2, y - 130 * s, w, 130 * s), cor("#d4a373"), TINTA, 6 * s)
        for k in range(8):
            xx = x - w / 2 + k * w / 8
            ctx.move_to(xx, y - 330 * s)
            ctx.line_to(xx + w / 8, y - 330 * s)
            ctx.line_to(xx + w / 8, y - 270 * s)
            ctx.curve_to(xx + w / 16 + w / 32, y - 250 * s, xx + w / 32, y - 250 * s, xx, y - 270 * s)
            ctx.close_path()
            forma(ctx, lambda: None, cor(cores[k % 2]), TINTA, 4 * s)
        for xx in (x - w / 2 + 8 * s, x + w / 2 - 8 * s):
            pena.linha([(xx, y - 270 * s), (xx, y - 130 * s)], 7 * s, cor("#8d6e63")[:3], chave=("bar", xx))
    elif tp == "ovelha":
        bal = 4 * s * math.sin(t * 3 + x)
        for k, (dx, dy) in enumerate(((-30, 0), (0, -14), (30, 0), (0, 10), (-15, -10), (18, -12))):
            forma(ctx, lambda: ctx.arc(x + dx * s, y - 60 * s + dy * s + bal, 30 * s, 0, 2 * math.pi), (1, 1, 1, 1), TINTA, 5 * s)
        for dx in (-26, -8, 12, 28):
            pena.linha([(x + dx * s, y - 34 * s), (x + dx * s, y)], 7 * s, chave=("ov", dx, x))
        f = o.get("olha", 1)
        forma(ctx, lambda: (ctx.save(), ctx.translate(x + f * 58 * s, y - 70 * s + bal), ctx.scale(1, 0.8),
                            ctx.arc(0, 0, 22 * s, 0, 2 * math.pi), ctx.restore()), TINTA + (1,), None)
    elif tp == "coracao":
        bat = 1 + 0.1 * math.sin(t * 8)
        ss = s * bat
        forma(ctx, lambda: (ctx.move_to(x, y), ctx.curve_to(x - 70 * ss, y - 50 * ss, x - 40 * ss, y - 110 * ss, x, y - 76 * ss),
                            ctx.curve_to(x + 40 * ss, y - 110 * ss, x + 70 * ss, y - 50 * ss, x, y)), cor("#e63946"), TINTA, 5 * s)
    elif tp == "presepio_mini":
        forma(ctx, lambda: (ctx.move_to(x - 170 * s, y - 230 * s), ctx.line_to(x, y - 330 * s), ctx.line_to(x + 170 * s, y - 230 * s),
                            ctx.close_path()), (0.80, 0.62, 0.40, 1), TINTA, 6 * s)
        for xx in (x - 140 * s, x + 140 * s):
            pena.linha([(xx, y - 230 * s), (xx, y)], 8 * s, cor("#8d6e63")[:3], chave=("pm", xx))
        forma(ctx, lambda: (ctx.move_to(x - 60 * s, y - 50 * s), ctx.line_to(x + 60 * s, y - 50 * s), ctx.line_to(x + 44 * s, y),
                            ctx.line_to(x - 44 * s, y), ctx.close_path()), (0.85, 0.72, 0.45, 1), TINTA, 5 * s)
        brilho(ctx, x, y - 400 * s, 34 * s)
    elif tp == "vaga":
        ctx.save()
        ctx.set_dash([18 * s, 14 * s])
        ctx.arc(x, y - 70 * s, 70 * s, 0, 2 * math.pi)
        ctx.set_source_rgba(*TINTA, 1)
        ctx.set_line_width(6 * s)
        ctx.stroke()
        ctx.restore()
        texto(ctx, "?", x, y - 70 * s, 90 * s, P.FONTE_FORTE, TINTA)
    elif tp == "fruta_seca":
        for k, (dx, dy) in enumerate(((-22, 0), (0, -6), (22, 0), (-10, -26), (12, -26))):
            forma(ctx, lambda: (ctx.save(), ctx.translate(x + dx * s, y - 18 * s + dy * s), ctx.scale(1.0, 0.85),
                                ctx.arc(0, 0, 16 * s, 0, 2 * math.pi), ctx.restore()), cor("#6d2e46"), TINTA, 4 * s)
            pena.curva((x + dx * s - 8 * s, y - 20 * s + dy * s), (x + dx * s, y - 14 * s + dy * s), (x + dx * s + 8 * s, y - 20 * s + dy * s),
                       2.5 * s, cor("#3d1a29")[:3], chave=("fs", k))
    elif tp == "torrone":
        forma(ctx, lambda: retang(ctx, x - 70 * s, y - 46 * s, 140 * s, 46 * s, 8 * s), cor("#f1e3c6"), TINTA, 6 * s)
        for k, (dx, dy) in enumerate(((-44, -24), (-14, -14), (16, -30), (44, -18), (-30, -36), (30, -10))):
            forma(ctx, lambda: ctx.arc(x + dx * s, y + dy * s, 6 * s, 0, 2 * math.pi), cor("#b07d48"), None)
        forma(ctx, lambda: ctx.rectangle(x - 74 * s, y - 50 * s, 26 * s, 54 * s), cor("#e63946", 0.9), TINTA, 4 * s)
    elif tp == "musgo":
        for k, (dx, rr) in enumerate(((-40, 30), (-5, 40), (35, 32), (60, 22))):
            forma(ctx, lambda: ctx.arc(x + dx * s, y - 4 * s, rr * s, math.pi, 2 * math.pi), cor("#52734d"), TINTA, 4 * s)
    elif tp == "arvore_mini":
        for j, ww in enumerate((40, 58, 76)):
            yy = y - 190 * s + j * 50 * s
            forma(ctx, lambda: (ctx.move_to(x, yy - 30 * s), ctx.line_to(x + ww * s, yy + 40 * s), ctx.line_to(x - ww * s, yy + 40 * s),
                                ctx.close_path()), (0.36, 0.55, 0.42, 1), TINTA, 4 * s)
        forma(ctx, lambda: ctx.rectangle(x - 10 * s, y - 40 * s, 20 * s, 40 * s), cor("#7f5539"), TINTA, 4 * s)
    elif tp == "texto_grande":
        texto(ctx, o["texto"], x, y, o.get("tam", 110) * s, P.FONTE_FORTE, cor(o.get("cor", "#ffd166")), contorno=TINTA,
              larg_cont=14 * s)
    else:
        return False
    return True


# ---------------------------------------------------------------- cenarios novos
def cenario(pena, nome, t):
    ctx = pena.c
    chao = 930
    if nome in ("cozinha", "bosque", "rustico", "campo", "antigo", "cidade_presepio", "praca", "feira", "palco", "telhado",
                "quarto"):
        pena.linha([(-300, chao + 6), (2220, chao + 6)], 6, DECOR, chave=("chao", 0))
    if nome == "quarto":
        forma(ctx, lambda: ctx.rectangle(1300, 450, 230, chao - 450), (0.86, 0.72, 0.55, 1), DECOR, 7)
        forma(ctx, lambda: ctx.arc(1500, 700, 12, 0, 2 * math.pi), cor("#ffd166"), DECOR, 4)
        forma(ctx, lambda: ctx.rectangle(560, 380, 220, 170), (0.80, 0.88, 0.95, 1), DECOR, 6)
    elif nome == "cozinha":
        forma(ctx, lambda: ctx.rectangle(1150, 640, 420, chao - 640), (0.55, 0.55, 0.58, 1), DECOR, 7)
        forma(ctx, lambda: ctx.rectangle(1210, 720, 300, 150), (0.22, 0.2, 0.2, 1), DECOR, 6)
        chamas(ctx, 1360, 860, 0.8, t, 4, 55)
        for k, (px, cc) in enumerate(((420, "#e63946"), (560, "#457b9d"), (700, "#ffd166"))):
            forma(ctx, lambda: (ctx.move_to(px - 50, 430), ctx.line_to(px + 50, 430), ctx.line_to(px + 40, 500), ctx.line_to(px - 40, 500),
                                ctx.close_path()), cor(cc, 0.8), DECOR, 5)
        pena.linha([(300, 510), (820, 510)], 6, DECOR, chave=("prat", 0))
    elif nome == "bosque":
        for k, (px, hh) in enumerate(((180, 520), (420, 600), (1450, 560), (1700, 620), (1950, 520), (-60, 560))):
            for j, ww in enumerate((90, 130, 170)):
                yy = chao - hh + j * hh * 0.28
                ctx.move_to(px, yy - 60)
                ctx.line_to(px + ww, yy + hh * 0.3)
                ctx.line_to(px - ww, yy + hh * 0.3)
                ctx.close_path()
                forma(ctx, lambda: None, (0.36, 0.55, 0.42, 1), DECOR, 5)
            forma(ctx, lambda: ctx.rectangle(px - 18, chao - hh * 0.16, 36, hh * 0.16), (0.5, 0.36, 0.22, 1), DECOR, 5)
        for k in range(40):
            yy = ((t * 40 + k * 97) % 1100) - 100
            xx = (k * 173) % 2000
            ctx.arc(xx + 10 * math.sin(t + k), yy, 5, 0, 2 * math.pi)
            ctx.set_source_rgba(1, 1, 1, 0.9)
            ctx.fill()
    elif nome == "rustico":
        forma(ctx, lambda: ctx.rectangle(-300, 200, 2500, 730), (0.80, 0.74, 0.66, 1), None)
        for k in range(10):
            for j in range(4):
                ctx.rectangle(-300 + k * 260 + (j % 2) * 130, 220 + j * 110, 240, 95)
                ctx.set_source_rgba(0.72, 0.65, 0.57, 1)
                ctx.fill()
        forma(ctx, lambda: ctx.rectangle(620, 520, 680, chao - 520), (0.35, 0.3, 0.27, 1), DECOR, 8)
        forma(ctx, lambda: ctx.rectangle(580, 480, 760, 50), (0.55, 0.45, 0.35, 1), DECOR, 7)
        forma(ctx, lambda: retang(ctx, 780, 820, 360, 90, 45), cor("#9a6334"), TINTA, 7)
        chamas(ctx, 960, 840, 1.2, t, 5, 62)
        forma(ctx, lambda: ctx.rectangle(1500, 330, 200, 180), (0.25, 0.30, 0.45, 1), DECOR, 6)
        for k in range(12):
            yy = 340 + ((t * 50 + k * 31) % 160)
            ctx.arc(1510 + (k * 37) % 180, yy, 4, 0, 2 * math.pi)
            ctx.set_source_rgba(1, 1, 1, 0.9)
            ctx.fill()
    elif nome == "campo":
        forma(ctx, lambda: (ctx.move_to(-300, 720), ctx.curve_to(300, 600, 900, 680, 1300, 620), ctx.curve_to(1700, 570, 2000, 640, 2300, 610),
                            ctx.line_to(2300, chao + 6), ctx.line_to(-300, chao + 6), ctx.close_path()), (0.78, 0.86, 0.62, 1), DECOR, 6)
        for k in range(9):
            pena.linha([(-200 + k * 280, chao), (300 + k * 120, 700)], 4, DECOR, chave=("sulco", k))
        forma(ctx, lambda: ctx.arc(1650, 300, 80, 0, 2 * math.pi), cor("#ffd166"), DECOR, 5)
    elif nome == "antigo":
        forma(ctx, lambda: ctx.rectangle(-300, -200, 2500, 1150), (0.27, 0.31, 0.50, 1), None)
        for k in range(60):
            xx, yy = (k * 211) % 2200 - 150, (k * 97) % 600 - 50
            ctx.arc(xx, yy, 2 + (k % 3), 0, 2 * math.pi)
            ctx.set_source_rgba(1, 1, 0.9, 0.5 + 0.5 * math.sin(t * 2 + k))
            ctx.fill()
        forma(ctx, lambda: ctx.arc(1500, 220, 90, 0, 2 * math.pi), (0.98, 0.95, 0.82, 1), None)
        forma(ctx, lambda: (ctx.move_to(-300, 760), ctx.curve_to(300, 640, 800, 700, 1200, 660), ctx.curve_to(1600, 620, 2000, 700, 2300, 680),
                            ctx.line_to(2300, chao + 6), ctx.line_to(-300, chao + 6), ctx.close_path()), (0.47, 0.50, 0.60, 1), None)
    elif nome == "cidade_presepio":
        forma(ctx, lambda: (ctx.move_to(-300, 650), ctx.curve_to(200, 520, 600, 560, 900, 600), ctx.curve_to(1300, 520, 1800, 560, 2300, 600),
                            ctx.line_to(2300, chao + 6), ctx.line_to(-300, chao + 6), ctx.close_path()), (0.76, 0.84, 0.60, 1), DECOR, 6)
        for k, (hx, hy) in enumerate(((150, 600), (300, 560), (1500, 560), (1700, 600), (1880, 570))):
            forma(ctx, lambda: ctx.rectangle(hx - 50, hy - 70, 100, 70), (0.96, 0.92, 0.84, 1), DECOR, 5)
            forma(ctx, lambda: (ctx.move_to(hx - 62, hy - 70), ctx.line_to(hx, hy - 120), ctx.line_to(hx + 62, hy - 70), ctx.close_path()),
                  (0.75, 0.40, 0.30, 1), DECOR, 5)
        forma(ctx, lambda: (ctx.move_to(-300, 840), ctx.curve_to(400, 800, 700, 880, 1100, 840), ctx.curve_to(1500, 800, 1900, 860, 2300, 830),
                            ctx.line_to(2300, 880), ctx.curve_to(1900, 910, 1500, 850, 1100, 890), ctx.curve_to(700, 930, 400, 850, -300, 890),
                            ctx.close_path()), (0.55, 0.75, 0.92, 1), DECOR, 5)
        forma(ctx, lambda: (ctx.move_to(960, 875), ctx.curve_to(1010, 790, 1150, 790, 1200, 870)), None, DECOR, 12)
        px = 1200
        forma(ctx, lambda: (ctx.move_to(px - 190, 640), ctx.line_to(px, 520), ctx.line_to(px + 190, 640), ctx.close_path()), (0.80, 0.62, 0.40, 1), DECOR, 6)
        for xx in (px - 160, px + 160):
            pena.linha([(xx, 640), (xx, 800)], 8, DECOR, chave=("pos", xx))
        brilho(ctx, px, 420, 40)
        for k, (bx, by, br) in enumerate(((340, chao - 40, 70), (420, chao - 60, 80), (500, chao - 36, 60))):
            forma(ctx, lambda: ctx.arc(bx, by, br, math.pi, 2 * math.pi), (0.44, 0.66, 0.46, 1), DECOR, 6)
    elif nome == "praca":
        forma(ctx, lambda: ctx.rectangle(560, 260, 800, chao - 260), (0.93, 0.88, 0.78, 1), DECOR, 7)
        forma(ctx, lambda: (ctx.move_to(530, 260), ctx.line_to(960, 120), ctx.line_to(1390, 260), ctx.close_path()), (0.90, 0.84, 0.72, 1), DECOR, 7)
        for k in range(6):
            xx = 620 + k * 136
            pena.linha([(xx, 300), (xx, chao)], 14, DECOR, chave=("col", k))
        forma(ctx, lambda: ctx.arc(960, 200, 34, 0, 2 * math.pi), (1, 1, 1, 1), DECOR, 5)
        for k, xx in enumerate((700, 1220)):
            pena.linha([(xx, 120), (xx, 260)], 6, DECOR, chave=("mast", k))
            wv = 8 * math.sin(t * 4 + k)
            forma(ctx, lambda: (ctx.move_to(xx, 120), ctx.line_to(xx + 90, 130 + wv), ctx.line_to(xx + 90, 180 + wv), ctx.line_to(xx, 170), ctx.close_path()),
                  cor("#ffd166"), DECOR, 4)
            for j in range(4):
                ctx.move_to(xx, 128 + j * 12)
                ctx.line_to(xx + 90, 138 + j * 12 + wv)
                ctx.set_source_rgba(0.85, 0.12, 0.15, 1)
                ctx.set_line_width(5)
                ctx.stroke()
        texto(ctx, "AJUNTAMENT", 960, 290, 40, P.FONTE_FORTE, DECOR)
    elif nome == "feira":
        forma(ctx, lambda: ctx.rectangle(700, 180, 520, 560), (0.86, 0.82, 0.74, 1), DECOR, 6)
        for k, (xx, hh) in enumerate(((700, 260), (1220, 260), (960, 360))):
            forma(ctx, lambda: (ctx.move_to(xx - 70, 180 + 60), ctx.line_to(xx, 180 - hh + 160), ctx.line_to(xx + 70, 240), ctx.close_path()),
                  (0.86, 0.82, 0.74, 1), DECOR, 6)
        forma(ctx, lambda: ctx.arc(960, 400, 80, 0, 2 * math.pi), (0.75, 0.82, 0.92, 1), DECOR, 6)
        forma(ctx, lambda: (ctx.move_to(890, 740), ctx.line_to(890, 600), ctx.curve_to(890, 540, 1030, 540, 1030, 600), ctx.line_to(1030, 740)),
              (0.6, 0.5, 0.4, 1), DECOR, 6)
    elif nome == "palco":
        forma(ctx, lambda: ctx.rectangle(-300, -200, 2500, 1150), (0.40, 0.22, 0.28, 1), None)
        forma(ctx, lambda: ctx.rectangle(-300, 850, 2500, chao + 6 - 850), (0.66, 0.50, 0.36, 1), DECOR, 5)
        for lado in (-1, 1):
            xx = 960 + lado * 900
            forma(ctx, lambda: (ctx.move_to(xx, -200), ctx.line_to(xx - lado * 260, -200), ctx.curve_to(xx - lado * 180, 400, xx - lado * 120, 700, xx - lado * 60, chao),
                                ctx.line_to(xx + lado * 300, chao), ctx.line_to(xx + lado * 300, -200), ctx.close_path()), (0.62, 0.08, 0.12, 1), None)
    elif nome == "telhado":
        forma(ctx, lambda: ctx.rectangle(-300, -200, 2500, 1150), (0.27, 0.31, 0.50, 1), None)
        forma(ctx, lambda: ctx.arc(1600, 200, 70, 0, 2 * math.pi), (0.98, 0.95, 0.82, 1), None)
        forma(ctx, lambda: ctx.rectangle(560, 520, 800, chao - 520), (0.92, 0.86, 0.76, 1), TINTA, 7)
        forma(ctx, lambda: (ctx.move_to(500, 520), ctx.line_to(960, 260), ctx.line_to(1420, 520), ctx.close_path()), cor("#9d0208"), TINTA, 7)
        forma(ctx, lambda: ctx.rectangle(1150, 280, 110, 200), cor("#bc6c25"), TINTA, 7)
        for k, xx in enumerate((700, 1100)):
            forma(ctx, lambda: ctx.rectangle(xx, 640, 140, 120), (1.0, 0.85, 0.45, 1), TINTA, 6)
    else:
        return False
    return True
