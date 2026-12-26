#!/usr/bin/env python3
"""Motor de animacao com bonecos palito (traço preto sobre papel), desenhado com cairo.

Uma cena (um bloco do roteiro) e um dicionario:
{
  "fundo": "sala" | "papel" | "rua" | "presepio",
  "camera": {"zoom": 1.0, "zoom_fim": 1.06, "cx": 960, "cy": 600},
  "atores": [
    {"id": "menina", "tipo": "pessoa", "x": 520, "chao": 930, "escala": 0.8, "olha": 1,
     "acessorio": "laco", "cor": "#e63946", "segura": "bastao",
     "acoes": [{"t": 0, "ate": 2, "acao": "andar", "x1": 700},
               {"t": 2.2, "ate": 6, "acao": "bater", "alvo": "tio"},
               {"t": 6, "acao": "pular"}]},
    {"id": "tio", "tipo": "tio", "x": 1150, "chao": 930, "escala": 1.0, "olha": -1,
     "acoes": [{"t": 0, "acao": "parado"}]}
  ],
  "objetos": [{"tipo": "presente", "t": 8, "x": 1380, "chao": 930, "cor": "#2a9d8f", "sai_de": "tio"}],
  "baloes":  [{"t": 6, "ate": 7.6, "de": "menina", "texto": "CAGA TIÓ!"}]
}
Tempos em segundos a partir do inicio do bloco. Coordenadas num palco virtual de 1920x1080.
"""
import math
import random

import cairocffi as cairo
import numpy as np

TINTA = (0.09, 0.09, 0.10)
PAPEL = (0.972, 0.957, 0.925)
DECOR = (0.62, 0.60, 0.56)          # traço mais claro para o cenario (nao rouba a cena)
FONTE_BALAO = "Comic Relief"
FONTE_FORTE = "Anton"
DIM = dict(r=34, pescoco=8, tronco=116, braco=60, antebraco=56, coxa=70, canela=68)
LINHA = 9.0


def cor(hexa, alfa=1.0):
    hexa = hexa.lstrip("#")
    return tuple(int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (alfa,)


def lerp(a, b, u):
    return a + (b - a) * u


def suave(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def sai(u):  # ease-out com leve passada (pop)
    u = max(0.0, min(1.0, u))
    return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2 if u < 1 else 1.0


def ponto(o, ang, comp, f):
    """ang em graus: 0 = para baixo, 90 = para a frente (lado para onde olha), 180 = para cima"""
    a = math.radians(ang)
    return (o[0] + math.sin(a) * comp * f, o[1] + math.cos(a) * comp)


# ---------------------------------------------------------------- poses e acoes
POSE_ZERO = dict(torso=0.0, cabeca=0.0, ombro_e=-14.0, cotovelo_e=-6.0, ombro_d=14.0, cotovelo_d=8.0,
                 quadril_e=-7.0, joelho_e=0.0, quadril_d=7.0, joelho_d=0.0, y=0.0, dx=0.0)
NUMEROS = list(POSE_ZERO)


def pose_parado(t, a):
    s = math.sin(2 * math.pi * t / 3.0)
    return dict(POSE_ZERO, torso=1.5 * s, cabeca=2 * s, ombro_e=-14 + 2 * s, ombro_d=14 - 2 * s)


def pose_andar(t, a):
    ph = 2 * math.pi * t / a.get("periodo", 0.62)
    sw = math.sin(ph)
    return dict(POSE_ZERO, torso=5, cabeca=-2,
                quadril_e=26 * sw, joelho_e=-48 * max(0.0, math.cos(ph)),
                quadril_d=-26 * sw, joelho_d=-48 * max(0.0, -math.cos(ph)),
                ombro_e=-24 * sw - 4, cotovelo_e=-10 + 8 * sw, ombro_d=24 * sw + 4, cotovelo_d=14 + 8 * sw)


def tempos_golpe(a):
    per = a.get("periodo", 0.62)
    t, fim, res = a["t"], a.get("ate", a["t"] + 3 * per), []
    while t + 0.6 * per <= fim:
        res.append(t + 0.6 * per)
        t += per
    return res


def pose_bater(t, a):
    per = a.get("periodo", 0.62)
    u = (t % per) / per
    if u < 0.48:
        k = suave(u / 0.48)
        braco, tronco = lerp(60, 172, k), lerp(4, -8, k)
    elif u < 0.6:
        k = (u - 0.48) / 0.12
        braco, tronco = lerp(172, 52, k * k), lerp(-8, 14, k)
    else:
        k = suave((u - 0.6) / 0.4)
        braco, tronco = lerp(52, 60, k), lerp(14, 4, k)
    return dict(POSE_ZERO, torso=tronco, cabeca=-tronco * 0.4, ombro_d=braco, cotovelo_d=12,
                ombro_e=braco - 14, cotovelo_e=22, quadril_e=-16, quadril_d=16)


def pose_pular(t, a):
    per = a.get("periodo", 0.58)
    u = (t % per) / per
    h = 64 * math.sin(math.pi * u / 0.72) if u < 0.72 else 0.0
    agacha = 0.0 if u < 0.72 else math.sin(math.pi * (u - 0.72) / 0.28)
    w = math.sin(2 * math.pi * t / per)
    return dict(POSE_ZERO, y=-h, torso=2, cabeca=-6, ombro_e=-158 + 10 * w, cotovelo_e=-12,
                ombro_d=158 - 10 * w, cotovelo_d=12, quadril_e=-12 + 30 * agacha, joelho_e=-50 * agacha,
                quadril_d=12 + 30 * agacha, joelho_d=-50 * agacha)


def pose_susto(t, a):
    k = suave(t / 0.18)
    treme = 2.5 * math.sin(t * 70) if t > 0.2 else 0.0
    return dict(POSE_ZERO, dx=-44 * k + treme, torso=-10 * k, cabeca=-8 * k, ombro_e=-150 * k - 14 * (1 - k),
                cotovelo_e=-20, ombro_d=150 * k + 14 * (1 - k), cotovelo_d=20, quadril_e=-14, quadril_d=14)


def pose_apontar(t, a):
    s = math.sin(2 * math.pi * t / 2.6)
    return dict(POSE_ZERO, torso=3, cabeca=-4, ombro_d=100 + 3 * s, cotovelo_d=-4, ombro_e=-30, cotovelo_e=-80,
                quadril_e=-9, quadril_d=9)


def pose_falar(t, a):
    s = math.sin(2 * math.pi * t / 0.9)
    return dict(POSE_ZERO, torso=2 + s, cabeca=3 * s, ombro_d=42 + 20 * s, cotovelo_d=62 + 18 * s,
                ombro_e=-16, cotovelo_e=-10)


def pose_pensar(t, a):
    s = math.sin(2 * math.pi * t / 3.0)
    return dict(POSE_ZERO, torso=-2, cabeca=-10 + 2 * s, ombro_d=24, cotovelo_d=150, ombro_e=-6, cotovelo_e=60)


def pose_agachar(t, a):
    s = math.sin(2 * math.pi * t / 1.6)
    return dict(POSE_ZERO, torso=18 + 2 * s, cabeca=-14, quadril_e=88, joelho_e=-128, quadril_d=96, joelho_d=-132,
                ombro_d=62, cotovelo_d=26, ombro_e=54, cotovelo_e=30)


def pose_comemorar(t, a):
    s = math.sin(2 * math.pi * t / 0.5)
    return dict(POSE_ZERO, torso=4 * s, cabeca=-5, ombro_e=-150 - 15 * s, cotovelo_e=-30, ombro_d=150 - 15 * s,
                cotovelo_d=30, quadril_e=-10 + 6 * s, quadril_d=10 + 6 * s)


def pose_cantar(t, a):
    s = math.sin(2 * math.pi * t / 1.2)
    return dict(POSE_ZERO, torso=2 * s, cabeca=-8 + 4 * s, ombro_e=-60 - 10 * s, cotovelo_e=-50,
                ombro_d=60 + 10 * s, cotovelo_d=50)


ACOES = dict(parado=pose_parado, andar=pose_andar, bater=pose_bater, pular=pose_pular, susto=pose_susto,
             apontar=pose_apontar, falar=pose_falar, pensar=pose_pensar, agachar=pose_agachar,
             comemorar=pose_comemorar, cantar=pose_cantar, piscar=pose_parado)
ROSTO = dict(parado=("abertos", "feliz"), andar=("abertos", "feliz"), bater=("apertados", "dentes"),
             pular=("fechados", "aberta"), susto=("arregalados", "o"), apontar=("abertos", "feliz"),
             falar=("abertos", "fala"), pensar=("cima", "reta"), agachar=("apertados", "reta"),
             comemorar=("fechados", "aberta"), cantar=("fechados", "aberta"))


def estado_ator(ator, t):
    """pose (com blend entre acoes), posicao x, direcao e rosto no instante t"""
    acoes = sorted(ator.get("acoes") or [{"t": 0, "acao": "parado"}], key=lambda a: a["t"])
    x, f = ator["x"], ator.get("olha", 1)
    atual, ant = None, None
    for a in acoes:
        if a["t"] <= t:
            if atual is not None:
                ant = atual
                x = fim_x(atual, x)
            atual = a
        else:
            break
    if atual is None:
        atual = {"t": 0, "acao": "parado"}
    f = atual.get("olha", f if ant is None else ant.get("olha", f))
    tl = t - atual["t"]
    fim = atual.get("ate")
    nome = atual["acao"]
    if fim is not None and t > fim:     # acao acabou: fica parado ali
        x = fim_x(atual, x)
        tl, nome = t - fim, "parado"
        atual = dict(atual, acao="parado")
    elif "x1" in atual:
        dur = max(0.01, (fim if fim else atual["t"] + 1) - atual["t"])
        x = lerp(x, atual["x1"], min(1.0, tl / dur))
    pose = ACOES[nome](tl, atual)
    if ant is not None and tl < 0.2:    # transicao suave da acao anterior
        dur_ant = atual["t"] - ant["t"]
        pa = ACOES[ant["acao"]](dur_ant, ant)
        k = suave(tl / 0.2)
        pose = {c: lerp(pa[c], pose[c], k) for c in NUMEROS}
    olhos, boca = ROSTO.get(nome, ("abertos", "feliz"))
    olhos = atual.get("olhos", olhos)
    boca = atual.get("boca", boca)
    if boca == "fala":
        boca = "aberta" if int(tl / 0.13) % 2 == 0 else "feliz"
    return pose, x, f, olhos, boca, nome


def fim_x(acao, x):
    return acao.get("x1", x)


# ---------------------------------------------------------------- desenho basico
class Pena:
    """caneta com 'tremidinha' de desenho a mao (muda ~10 vezes por segundo)"""

    def __init__(self, ctx, quadro, s):
        self.c, self.q, self.s = ctx, quadro, s

    def j(self, p, chave, amp=1.3):
        r = random.Random(hash((self.q // 3, chave)) & 0xffffffff)
        return (p[0] + r.uniform(-amp, amp), p[1] + r.uniform(-amp, amp))

    def linha(self, pts, larg=LINHA, rgb=TINTA, chave=0):
        c = self.c
        c.set_source_rgba(*rgb[:3], rgb[3] if len(rgb) > 3 else 1)
        c.set_line_width(larg)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        p0 = self.j(pts[0], (chave, 0))
        c.move_to(*p0)
        for i, p in enumerate(pts[1:], 1):
            c.line_to(*self.j(p, (chave, i)))
        c.stroke()

    def curva(self, p0, p1, p2, larg=LINHA, rgb=TINTA, chave=0):
        c = self.c
        c.set_source_rgba(*rgb[:3], rgb[3] if len(rgb) > 3 else 1)
        c.set_line_width(larg)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        a, b, d = self.j(p0, (chave, 0)), self.j(p1, (chave, 1)), self.j(p2, (chave, 2))
        c.move_to(*a)
        c.curve_to(a[0] + (b[0] - a[0]) * 2 / 3, a[1] + (b[1] - a[1]) * 2 / 3,
                   d[0] + (b[0] - d[0]) * 2 / 3, d[1] + (b[1] - d[1]) * 2 / 3, *d)
        c.stroke()


def forma(ctx, desenhar, preenche=None, traco=TINTA, larg=LINHA):
    desenhar()
    if preenche:
        ctx.set_source_rgba(*preenche)
        if traco:
            ctx.fill_preserve()
        else:
            ctx.fill()
    if traco:
        ctx.set_source_rgba(*traco[:3], 1)
        ctx.set_line_width(larg)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()


def retang(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def texto(ctx, s, x, y, tam, fonte=FONTE_BALAO, rgb=TINTA, negrito=True, contorno=None, larg_cont=0, centro=True):
    ctx.select_font_face(fonte, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if negrito else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(tam)
    ext = ctx.text_extents(s)
    px = x - (ext[2] / 2 + ext[0]) if centro else x
    py = y - (ext[3] / 2 + ext[1]) if centro else y
    ctx.move_to(px, py)
    ctx.text_path(s)
    if contorno:
        ctx.set_source_rgba(*contorno[:3], 1)
        ctx.set_line_width(larg_cont)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
    ctx.set_source_rgba(*rgb[:3], 1)
    ctx.fill()
    return ext


# ---------------------------------------------------------------- boneco
def desenhar_pessoa(pena, ator, t, quadro):
    ctx = pena.c
    pose, x, f, olhos, boca, acao = estado_ator(ator, t)
    s = ator.get("escala", 1.0)
    chao = ator.get("chao", 930)
    lw = LINHA * max(0.75, s)
    quadril = (0.0, 0.0)
    pescoco = ponto(quadril, 180 - pose["torso"], DIM["tronco"] * s, f)
    ombro = ponto(quadril, 180 - pose["torso"], (DIM["tronco"] - 8) * s, f)
    cab = ponto(pescoco, 180 - pose["torso"] - pose["cabeca"], (DIM["pescoco"] + DIM["r"]) * s, f)
    braco = {}
    for lado in ("e", "d"):
        cot = ponto(ombro, pose[f"ombro_{lado}"], DIM["braco"] * s, f)
        mao = ponto(cot, pose[f"ombro_{lado}"] + pose[f"cotovelo_{lado}"], DIM["antebraco"] * s, f)
        braco[lado] = (cot, mao, pose[f"ombro_{lado}"] + pose[f"cotovelo_{lado}"])
    perna = {}
    for lado in ("e", "d"):
        joe = ponto(quadril, pose[f"quadril_{lado}"], DIM["coxa"] * s, f)
        pe = ponto(joe, pose[f"quadril_{lado}"] + pose[f"joelho_{lado}"], DIM["canela"] * s, f)
        perna[lado] = (joe, pe)
    # pe mais baixo encosta no chao; depois aplica pulo (y) e deslocamento (dx)
    base_y = max(perna["e"][1][1], perna["d"][1][1])
    ox, oy = x + pose["dx"] * f * s, chao - base_y + pose["y"] * s

    def m(p):
        return (p[0] + ox, p[1] + oy)
    # o que a pessoa segura pode mudar ao longo da cena: vale o ultimo "segura" das acoes ja iniciadas
    segura = ator.get("segura")
    for ac in sorted(ator.get("acoes", []), key=lambda a_: a_["t"]):
        if ac["t"] <= t and "segura" in ac:
            segura = ac["segura"]
    ator = dict(ator, segura=segura)
    cid = hash(ator["id"]) & 0xffff
    cor_ac = cor(ator.get("cor", "#e63946"))
    # perna e braco de tras
    pena.linha([m(quadril), m(perna["e"][0]), m(perna["e"][1])], lw, chave=(cid, 1))
    pena.linha([m(ombro), m(braco["e"][0]), m(braco["e"][1])], lw, chave=(cid, 2))
    import palito_kit as KIT
    roupa = [x for x in ([ator.get("acessorio")] + list(ator.get("acessorios", []))) if x in ("tunica", "camisa")]
    if roupa:
        KIT.acessorio(pena, dict(ator, acessorio=None, acessorios=roupa), None, 0, f, s, lw, t, m(pescoco), m(quadril), cid)
    # tronco
    pena.linha([m(quadril), m(pescoco)], lw, chave=(cid, 3))
    acessorio = ator.get("acessorio")
    if acessorio == "cachecol":
        pc = m(ponto(quadril, 180 - pose["torso"], (DIM["tronco"] - 4) * s, f))
        pena.linha([(pc[0] - 16 * s, pc[1]), (pc[0] + 16 * s, pc[1])], 14 * s, cor_ac, chave=(cid, 30))
        pena.linha([(pc[0] - 6 * f * s, pc[1]), (pc[0] - 22 * f * s, pc[1] + 34 * s)], 12 * s, cor_ac, chave=(cid, 31))
    if acessorio == "vestido":
        q = m(quadril)
        pc = m(ponto(quadril, 180 - pose["torso"], 40 * s, f))
        ctx.move_to(pc[0] - 10 * s, pc[1])
        ctx.line_to(pc[0] + 10 * s, pc[1])
        ctx.line_to(q[0] + 34 * s, q[1] + 26 * s)
        ctx.line_to(q[0] - 34 * s, q[1] + 26 * s)
        ctx.close_path()
        forma(ctx, lambda: None, cor_ac, TINTA, lw * 0.7)
    # cabeca
    c = m(cab)
    r = DIM["r"] * s
    forma(ctx, lambda: ctx.arc(*pena.j(c, (cid, 4), 0.8), r, 0, 2 * math.pi), PAPEL + (1,), TINTA, lw)
    desenhar_rosto(pena, c, r, f, olhos, boca, cid)
    if acessorio in ("gorro", "barretina"):
        desenhar_gorro(pena, c, r, f, cor_ac, cid, pose["cabeca"] + pose["torso"])
    elif acessorio == "laco":
        b = (c[0] - f * 0.55 * r, c[1] - 0.85 * r)
        for lado in (-1, 1):
            ctx.move_to(*b)
            ctx.line_to(b[0] + lado * 22 * s, b[1] - 13 * s)
            ctx.line_to(b[0] + lado * 22 * s, b[1] + 13 * s)
            ctx.close_path()
            forma(ctx, lambda: None, cor_ac, TINTA, lw * 0.55)
    elif acessorio == "cabelo":
        for k in range(4):
            a0 = math.radians(200 + k * 30)
            p = (c[0] + math.cos(a0) * r, c[1] + math.sin(a0) * r)
            pena.linha([p, (p[0] + math.cos(a0) * 12 * s, p[1] + math.sin(a0) * 12 * s)], lw * 0.8, chave=(cid, 40 + k))
    cab_ac = [x for x in ([ator.get("acessorio")] + list(ator.get("acessorios", []))) if x not in (None, "tunica", "camisa")]
    if cab_ac:
        KIT.acessorio(pena, dict(ator, acessorio=None, acessorios=cab_ac), c, r, f, s, lw, t, m(pescoco), m(quadril), cid)
    # perna e braco da frente
    pena.linha([m(quadril), m(perna["d"][0]), m(perna["d"][1])], lw, chave=(cid, 5))
    pena.linha([m(ombro), m(braco["d"][0]), m(braco["d"][1])], lw, chave=(cid, 6))
    # objeto na mao
    mao, ang = m(braco["d"][1]), braco["d"][2]
    if ator.get("segura") == "bastao":
        ini = ponto(mao, ang, -18 * s, f)
        fim = ponto(mao, ang, 150 * s, f)
        pena.linha([ini, fim], 12 * s, cor("#8b5a2b"), chave=(cid, 7))
    KIT.item_na_mao(pena, ator, mao, ang, f, s, t, cid)
    return dict(cabeca=c, r=r, mao=mao, f=f, ang=ang, acao=acao, s=s,
                ponta=ponto(mao, ang, 150 * s, f) if ator.get("segura") == "bastao" else mao)


def desenhar_rosto(pena, c, r, f, olhos, boca, cid):
    ctx = pena.c
    e1 = (c[0] + f * 0.12 * r, c[1] - 0.12 * r)
    e2 = (c[0] + f * 0.52 * r, c[1] - 0.12 * r)
    if olhos == "cima":
        e1, e2 = (e1[0], e1[1] - 0.12 * r), (e2[0], e2[1] - 0.12 * r)
    for k, e in enumerate((e1, e2)):
        if olhos in ("abertos", "cima"):
            ctx.arc(e[0], e[1], 0.12 * r, 0, 2 * math.pi)
            ctx.set_source_rgba(*TINTA, 1)
            ctx.fill()
        elif olhos == "fechados":
            pena.curva((e[0] - 0.13 * r, e[1] + 0.05 * r), (e[0], e[1] - 0.16 * r), (e[0] + 0.13 * r, e[1] + 0.05 * r),
                       0.09 * r, chave=(cid, 50 + k))
        elif olhos == "apertados":
            d = 1 if k == 0 else -1
            pena.linha([(e[0] - d * 0.14 * r, e[1] - 0.12 * r), (e[0] + d * 0.08 * r, e[1]),
                        (e[0] - d * 0.14 * r, e[1] + 0.12 * r)], 0.08 * r, chave=(cid, 52 + k))
        elif olhos == "arregalados":
            forma(ctx, lambda: ctx.arc(e[0], e[1], 0.2 * r, 0, 2 * math.pi), PAPEL + (1,), TINTA, 0.07 * r)
            ctx.arc(e[0] + f * 0.04 * r, e[1], 0.08 * r, 0, 2 * math.pi)
            ctx.set_source_rgba(*TINTA, 1)
            ctx.fill()
        elif olhos == "piscando" and k == 1:
            pena.linha([(e[0] - 0.13 * r, e[1]), (e[0] + 0.13 * r, e[1])], 0.08 * r, chave=(cid, 54))
        elif olhos == "piscando":
            ctx.arc(e[0], e[1], 0.12 * r, 0, 2 * math.pi)
            ctx.set_source_rgba(*TINTA, 1)
            ctx.fill()
    b = (c[0] + f * 0.34 * r, c[1] + 0.36 * r)
    w = 0.26 * r
    if boca == "feliz":
        pena.curva((b[0] - w, b[1] - 0.05 * r), (b[0], b[1] + 0.22 * r), (b[0] + w, b[1] - 0.05 * r), 0.08 * r, chave=(cid, 60))
    elif boca == "triste":
        pena.curva((b[0] - w, b[1] + 0.12 * r), (b[0], b[1] - 0.12 * r), (b[0] + w, b[1] + 0.12 * r), 0.08 * r, chave=(cid, 61))
    elif boca == "o":
        forma(ctx, lambda: ctx.arc(b[0], b[1] + 0.04 * r, 0.12 * r, 0, 2 * math.pi), TINTA + (1,), None)
    elif boca == "reta":
        pena.linha([(b[0] - w * 0.8, b[1] + 0.05 * r), (b[0] + w * 0.8, b[1] + 0.05 * r)], 0.08 * r, chave=(cid, 62))
    elif boca in ("aberta", "dentes"):
        def meia():
            ctx.move_to(b[0] - w, b[1] - 0.04 * r)
            ctx.curve_to(b[0] - w, b[1] + 0.36 * r, b[0] + w, b[1] + 0.36 * r, b[0] + w, b[1] - 0.04 * r)
            ctx.close_path()
        forma(ctx, meia, (PAPEL + (1,)) if boca == "dentes" else (0.55, 0.12, 0.12, 1), TINTA, 0.07 * r)


def desenhar_gorro(pena, c, r, f, cor_ac, cid, inclina):
    ctx = pena.c
    b1 = (c[0] - 0.95 * r, c[1] - 0.45 * r)
    b2 = (c[0] + 0.95 * r, c[1] - 0.45 * r)
    ponta = (c[0] - f * 1.4 * r, c[1] - 0.2 * r + 0.15 * r * math.sin(math.radians(inclina)))

    def g():
        ctx.move_to(*b1)
        ctx.curve_to(b1[0], c[1] - 1.5 * r, b2[0], c[1] - 1.6 * r, *b2)
        ctx.curve_to(c[0] - f * 0.2 * r, c[1] - 1.1 * r, ponta[0], ponta[1] - 0.4 * r, *ponta)
        ctx.close_path()
    forma(ctx, g, cor_ac, TINTA, 0.2 * r)


# ---------------------------------------------------------------- adereços
def desenhar_tio(pena, ator, t, golpes, quadro):
    """tronco catalao: rosto pintado na ponta, barretina vermelha, duas perninhas e cobertor"""
    ctx = pena.c
    s = ator.get("escala", 1.0)
    f = ator.get("olha", -1)
    x, chao = ator["x"], ator.get("chao", 930)
    ult = max([g for g in golpes if g <= t], default=-9)
    dt = t - ult
    aperta = dt < 0.32
    sq = 1 - 0.13 * (1 - dt / 0.32) if aperta else 1.0
    tre = 7 * math.sin(dt * 55) * (1 - dt / 0.32) if aperta else 0.0
    acao = estado_ator(ator, t)[5] if ator.get("acoes") else "parado"
    resp = 1 + 0.012 * math.sin(2 * math.pi * t / 2.2)

    def entre(chave):
        return any(a <= t <= b for a, b in ator.get(chave, []))
    eng = ator.get("engorda")
    if eng:
        s *= lerp(eng[2], eng[3], suave((t - eng[0]) / max(0.1, eng[1] - eng[0])))
    vazio = t >= ator.get("vazio_t", 1e9)
    if vazio:
        sq *= 0.9
    raiz = t >= ator.get("raiz_t", 1e9) or ator.get("raiz", False)
    tem_cobertor = (not ator.get("sem_cobertor")) and t >= ator.get("cobertor_t", -1e9) and not raiz
    levantado = entre("levanta")
    dormindo, nervoso = entre("dormindo"), entre("nervoso")
    vinho = t >= ator.get("vinho_t", 1e9)
    ctx.save()
    ctx.translate(x + tre, chao)
    ctx.scale(s * f * -1, s * sq * resp)     # desenhado olhando para a esquerda (f=-1)
    comp, alt = 300, 128
    y0 = -alt - 34
    madeira, escura, clara = cor("#9a6334"), cor("#6e4421"), cor("#e3b27a")
    # perninhas da frente
    for px in (-112, -62):
        pena.linha([(px, y0 + alt - 10), (px + 4, 0)], 12, escura[:3], chave=("tio", px))
    # corpo (cilindro deitado)
    forma(ctx, lambda: retang(ctx, -comp / 2, y0, comp, alt, alt / 2), madeira, TINTA, 9)
    for k, yy in enumerate((0.3, 0.55, 0.78)):
        pena.curva((-60 + 30 * k, y0 + alt * yy), (40 + 20 * k, y0 + alt * yy - 10), (120, y0 + alt * yy + 4),
                   5, escura[:3], chave=("cas", k))
    # cobertor por cima da parte de tras
    def cobertor():
        ctx.move_to(-40, y0 - 14)
        ctx.curve_to(40, y0 - 30, 150, y0 - 22, comp / 2 + 24, y0 + 6)
        ctx.line_to(comp / 2 + 30, y0 + alt + 18)
        for k in range(5):
            xx = comp / 2 + 30 - (k + 1) * 44
            ctx.line_to(xx + 22, y0 + alt + (30 if k % 2 == 0 else 10))
            ctx.line_to(xx, y0 + alt + 18)
        ctx.line_to(-46, y0 + alt * 0.62)
        ctx.close_path()
    if tem_cobertor:
        dtc = t - ator.get("cobertor_t", -1e9)
        ctx.save()
        if dtc < 0.3:
            ctx.translate(comp / 2, y0)
            ctx.scale(sai(dtc / 0.3), 1)
            ctx.translate(-comp / 2, -y0)
        if levantado:
            ctx.translate(comp / 2 + 30, y0 - 10)
            ctx.rotate(-0.55)
            ctx.translate(-(comp / 2 + 30), -(y0 - 10))
        forma(ctx, cobertor, cor("#c1121f"), TINTA, 8)
        for k in range(3):
            pena.linha([(-10 + k * 70, y0 - 8 - k * 4), (10 + k * 70, y0 + alt + 6)], 7, cor("#fdf0d5")[:3], chave=("cob", k))
        ctx.restore()
    # ponta com o rosto (elipse clara com aneis)
    ex, ey = -comp / 2 + 8, y0 + alt / 2
    forma(ctx, lambda: (ctx.save(), ctx.translate(ex, ey), ctx.scale(0.62, 1), ctx.arc(0, 0, alt / 2 + 4, 0, 2 * math.pi),
                        ctx.restore()), clara, TINTA, 9)
    for rr in (0.55, 0.3):
        ctx.save()
        ctx.translate(ex + 6, ey + 4)
        ctx.scale(0.62, 1)
        ctx.arc(0, 0, alt / 2 * rr, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(*escura[:3], 0.35)
        ctx.set_line_width(4)
        ctx.stroke()
    if raiz:
        ctx.restore()
        return dict(topo=(x - f * 40 * s, chao - (alt + 40) * s), traseira=(x - f * 150 * s, chao - 60 * s),
                    rosto=(x + f * (comp / 2 - 8) * s, chao - (alt / 2 + 34) * s))
    # rosto
    olho_y = ey - 16
    if vinho:
        for ox in (ex - 30, ex + 22):
            ctx.arc(ox, ey + 10, 11, 0, 2 * math.pi)
            ctx.set_source_rgba(0.95, 0.35, 0.40, 0.75)
            ctx.fill()
    for k, ox in enumerate((ex - 20, ex + 14)):
        if dormindo and not aperta:
            pena.curva((ox - 9, olho_y), (ox, olho_y + 7), (ox + 9, olho_y), 5, chave=("od", k))
            continue
        if nervoso and not aperta:
            ctx.arc(ox + 5, olho_y, 7, 0, 2 * math.pi)
            ctx.set_source_rgba(*TINTA, 1)
            ctx.fill()
            continue
        if aperta:
            d = 1 if k == 0 else -1
            pena.linha([(ox - d * 9, olho_y - 9), (ox + d * 6, olho_y), (ox - d * 9, olho_y + 9)], 5, chave=("ot", k))
        elif acao == "piscar" and k == 1:
            pena.linha([(ox - 9, olho_y), (ox + 9, olho_y)], 5, chave=("ot", 9))
        else:
            ctx.arc(ox, olho_y, 7, 0, 2 * math.pi)
            ctx.set_source_rgba(*TINTA, 1)
            ctx.fill()
    forma(ctx, lambda: ctx.arc(ex - 2, ey + 4, 7, 0, 2 * math.pi), cor("#e76f51"), TINTA, 3)
    if aperta:
        forma(ctx, lambda: ctx.arc(ex - 2, ey + 30, 11, 0, 2 * math.pi), (0.55, 0.12, 0.12, 1), TINTA, 4)
    elif vazio or nervoso:
        pena.linha([(ex - 22, ey + 30), (ex + 18, ey + 28)], 5, chave=("bt", 1))
    else:
        pena.curva((ex - 30, ey + 22), (ex - 2, ey + 46), (ex + 26, ey + 22), 5, chave=("bt", 0))
    # barretina (gorro catalao) caida para tras
    def barretina():
        ctx.move_to(ex - 34, y0 + 12)
        ctx.curve_to(ex - 30, y0 - 50, ex + 60, y0 - 64, ex + 120, y0 - 26)
        ctx.curve_to(ex + 132, y0 - 16, ex + 120, y0 - 2, ex + 104, y0 - 8)
        ctx.curve_to(ex + 60, y0 - 26, ex + 30, y0 - 6, ex + 34, y0 + 14)
        ctx.close_path()
    forma(ctx, barretina, cor("#d62828"), TINTA, 7)
    pena.linha([(ex - 36, y0 + 12), (ex + 36, y0 + 16)], 12, cor("#1d3557")[:3], chave=("bar", 0))
    ctx.restore()
    rosto_abs = (x + f * (comp / 2 - 8) * s, chao - (alt / 2 + 34) * s)
    if nervoso:
        import palito_kit as KIT
        KIT.objeto(ctx, pena, {"tipo": "gota"}, rosto_abs[0] - f * 40 * s, rosto_abs[1] - 70 * s, 0.9 * s, t, t)
    if dormindo:
        import palito_kit as KIT
        KIT.objeto(ctx, pena, {"tipo": "zzz"}, rosto_abs[0] + 10 * s, rosto_abs[1] - 90 * s, 1.2 * s, t, t)
    if vinho and t - ator.get("vinho_t", 0) < 2.2:
        texto(ctx, "hic!", rosto_abs[0] - f * 70 * s, rosto_abs[1] - 120 * s, 56 * s, FONTE_BALAO, cor("#c1121f"))
    if t >= ator.get("fogo_t", 1e9):
        import palito_kit as KIT
        KIT.chamas(ctx, x - f * 40 * s, chao + 4, 1.1 * s, t, 5, 60)
    return dict(topo=(x - f * 40 * s, chao - (alt + 40) * s), traseira=(x - f * 150 * s, chao - 60 * s),
                rosto=(x + f * (comp / 2 - 8) * s, chao - (alt / 2 + 34) * s))


def desenhar_presente(ctx, pena, x, y, s, cor_caixa, cor_laco="#ffd166", chave=0):
    w, h = 96 * s, 78 * s
    forma(ctx, lambda: ctx.rectangle(x - w / 2, y - h, w, h), cor(cor_caixa), TINTA, 7 * s)
    pena.linha([(x, y - h), (x, y)], 12 * s, cor(cor_laco)[:3], chave=(chave, 1))
    forma(ctx, lambda: ctx.rectangle(x - w / 2 - 6 * s, y - h - 16 * s, w + 12 * s, 18 * s), cor(cor_caixa), TINTA, 7 * s)
    for lado in (-1, 1):
        ctx.move_to(x, y - h - 16 * s)
        ctx.curve_to(x + lado * 30 * s, y - h - 50 * s, x + lado * 48 * s, y - h - 20 * s, x, y - h - 16 * s)
        forma(ctx, lambda: None, cor(cor_laco), TINTA, 5 * s)


def desenhar_doce(ctx, pena, x, y, s, chave=0):
    forma(ctx, lambda: retang(ctx, x - 50 * s, y - 34 * s, 100 * s, 34 * s, 8 * s), cor("#f4d58d"), TINTA, 6 * s)
    for k in range(3):
        pena.linha([(x - 30 * s + k * 30 * s, y - 30 * s), (x - 24 * s + k * 30 * s, y - 6 * s)], 4 * s,
                   cor("#bc6c25")[:3], chave=(chave, k))


def brilho(ctx, x, y, tam, rgb=(1.0, 0.82, 0.25)):
    ctx.move_to(x, y - tam)
    for k in range(4):
        a = math.pi / 2 * k
        ctx.curve_to(x, y, x, y, x + tam * math.sin(a + math.pi / 2), y - tam * math.cos(a + math.pi / 2))
    ctx.close_path()
    forma(ctx, lambda: None, rgb + (1,), TINTA, 3)


def desenhar_impacto(ctx, pena, x, y, dt, s=1.0, palavra="TOC!"):
    if dt < 0 or dt > 0.35:
        return
    k = dt / 0.35
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.3
        r0, r1 = (34 + 40 * k) * s, (70 + 70 * k) * s
        pena.linha([(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a) * r1, y + math.sin(a) * r1)],
                   7 * s * (1 - k) + 2, chave=("imp", i))
    esc = sai(min(1.0, dt / 0.12))
    texto(ctx, palavra, x + 70 * s, y - 70 * s, 62 * s * esc, FONTE_FORTE, cor("#ffd166"), contorno=TINTA,
          larg_cont=10 * s)


def desenhar_balao(ctx, pena, ancora, f, txt, dt, s=1.0):
    esc = sai(min(1.0, dt / 0.2))
    if esc <= 0.01:
        return
    tam = 54 * s
    ctx.select_font_face(FONTE_BALAO, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(tam)
    ext = ctx.text_extents(txt)
    w, h = ext[2] + 60 * s, ext[3] + 50 * s
    cx, cy = ancora[0] + f * (w / 2 + 30 * s), ancora[1] - 150 * s
    ctx.save()
    ctx.translate(ancora[0], ancora[1] - 60 * s)
    ctx.scale(esc, esc)
    ctx.translate(-ancora[0], -(ancora[1] - 60 * s))

    def b():
        retang(ctx, cx - w / 2, cy - h / 2, w, h, 26 * s)
    forma(ctx, b, (1, 1, 1, 1), TINTA, 6 * s)
    ctx.move_to(cx - f * w * 0.28, cy + h / 2 - 3 * s)
    ctx.line_to(ancora[0] + f * 10 * s, ancora[1] - 54 * s)
    ctx.line_to(cx - f * w * 0.12, cy + h / 2 - 3 * s)
    forma(ctx, lambda: None, (1, 1, 1, 1), TINTA, 6 * s)
    ctx.rectangle(cx - f * w * 0.3 - 2 * s, cy + h / 2 - 8 * s, f * w * 0.2 + 4 * s, 8 * s)
    ctx.set_source_rgba(1, 1, 1, 1)
    ctx.fill()
    texto(ctx, txt, cx, cy, tam, FONTE_BALAO, TINTA)
    ctx.restore()


# ---------------------------------------------------------------- cenarios
def cenario(pena, nome, t):
    import palito_kit as KIT
    if KIT.cenario(pena, nome, t):
        return
    ctx = pena.c
    chao = 930
    if nome in ("sala", "rua", "presepio"):
        pena.linha([(-200, chao + 6), (2120, chao + 6)], 6, DECOR, chave=("chao", 0))
    if nome == "sala":
        # varal de luzinhas no alto e um quadro na parede
        for k in range(16):
            px = 330 + k * 90
            py = 330 + 34 * math.sin(k / 15 * math.pi * 2) ** 2
            if k:
                pena.linha([(px - 90, 330 + 34 * math.sin((k - 1) / 15 * math.pi * 2) ** 2), (px, py)], 3, DECOR, chave=("fio", k))
            forma(ctx, lambda: ctx.arc(px, py + 12, 11, 0, 2 * math.pi),
                  cor(("#ffd166", "#e63946", "#2a9d8f")[k % 3], 0.55 + 0.45 * (math.sin(t * 3 + k * 1.7) > 0)), DECOR, 3)
        forma(ctx, lambda: ctx.rectangle(420, 470, 150, 120), (0.93, 0.90, 0.85, 1), DECOR, 6)
        pena.linha([(440, 570), (480, 520), (510, 550), (550, 500)], 4, DECOR, chave=("qd", 0))
        forma(ctx, lambda: ctx.arc(530, 500, 12, 0, 2 * math.pi), (1.0, 0.82, 0.35, 1), DECOR, 3)
        # janela (centro)
        forma(ctx, lambda: ctx.rectangle(850, 330, 250, 200), (0.80, 0.88, 0.95, 1), DECOR, 6)
        pena.linha([(975, 330), (975, 530)], 5, DECOR, chave=("jan", 0))
        pena.linha([(850, 430), (1100, 430)], 5, DECOR, chave=("jan", 1))
        # arvore de natal (direita)
        ax = 1590
        for k, (yy, ww) in enumerate(((480, 105), (600, 150), (730, 195))):
            ctx.move_to(ax, yy - 120)
            ctx.line_to(ax + ww, yy + 40)
            ctx.line_to(ax - ww, yy + 40)
            ctx.close_path()
            forma(ctx, lambda: None, (0.36, 0.62, 0.42, 1), DECOR, 6)
        forma(ctx, lambda: ctx.rectangle(ax - 24, 770, 48, chao - 770), (0.55, 0.38, 0.22, 1), DECOR, 6)
        for k, (bx, by, bc) in enumerate(((ax - 36, 470, "#e63946"), (ax + 40, 560, "#ffd166"), (ax - 55, 640, "#457b9d"),
                                          (ax + 66, 690, "#e63946"), (ax - 4, 735, "#ffd166"))):
            forma(ctx, lambda: ctx.arc(bx, by, 12, 0, 2 * math.pi), cor(bc), DECOR, 4)
        brilho(ctx, ax, 350, 28)
    elif nome == "rua":
        for k, (bx, bw, bh) in enumerate(((60, 360, 520), (470, 300, 600), (1430, 320, 560), (1790, 300, 500))):
            forma(ctx, lambda: ctx.rectangle(bx, chao - bh, bw, bh), (0.94, 0.91, 0.86, 1), DECOR, 6)
            for jx in range(2):
                for jy in range(2):
                    forma(ctx, lambda: ctx.rectangle(bx + 50 + jx * (bw - 160), chao - bh + 70 + jy * 170, 60, 90),
                          (0.80, 0.88, 0.95, 1), DECOR, 5)
        for k in range(14):  # varal de luzinhas
            px = 380 + k * 90
            py = 230 + 40 * math.sin(k / 13 * math.pi)
            forma(ctx, lambda: ctx.arc(px, py, 10, 0, 2 * math.pi),
                  cor(("#ffd166", "#e63946", "#2a9d8f")[k % 3], 0.6 + 0.4 * (math.sin(t * 4 + k) > 0)), DECOR, 3)
    elif nome == "presepio":
        px = 1260
        forma(ctx, lambda: (ctx.move_to(px - 300, 520), ctx.line_to(px, 330), ctx.line_to(px + 300, 520),
                            ctx.close_path()), (0.80, 0.62, 0.40, 1), DECOR, 7)
        for xx in (px - 250, px + 250):
            pena.linha([(xx, 520), (xx, chao)], 9, DECOR, chave=("pos", xx))
        forma(ctx, lambda: (ctx.move_to(px - 70, chao - 60), ctx.line_to(px + 70, chao - 60), ctx.line_to(px + 50, chao),
                            ctx.line_to(px - 50, chao), ctx.close_path()), (0.85, 0.72, 0.45, 1), DECOR, 6)
        brilho(ctx, px, 240, 46)
        for k in range(8):
            a = 2 * math.pi * k / 8
            pena.linha([(px + math.cos(a) * 60, 240 + math.sin(a) * 60), (px + math.cos(a) * 90, 240 + math.sin(a) * 90)],
                       4, (1.0, 0.82, 0.25), chave=("raio", k))
        # moita do cantinho (onde o caganer se esconde)
        for k, (bx, by, br) in enumerate(((420, chao - 50, 70), (500, chao - 70, 80), (580, chao - 45, 62))):
            forma(ctx, lambda: ctx.arc(bx, by, br, math.pi, 2 * math.pi), (0.44, 0.66, 0.46, 1), DECOR, 6)


# ---------------------------------------------------------------- cena inteira
_PAPEIS = {}


def papel(W, H):
    if (W, H) not in _PAPEIS:
        rng = np.random.default_rng(7)
        base_ = np.empty((H, W, 3), np.float32)
        base_[:] = (PAPEL[2] * 255, PAPEL[1] * 255, PAPEL[0] * 255)
        grao = rng.normal(0, 3.2, (H // 2, W // 2)).astype(np.float32)
        grao = np.repeat(np.repeat(grao, 2, 0), 2, 1)[:H, :W]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = ((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2
        vin = 1 - 0.10 * np.clip(d, 0, 1.5)
        img = np.clip(base_ * vin[..., None] + grao[..., None], 0, 255).astype(np.uint8)
        bgra = np.dstack([img, np.full((H, W), 255, np.uint8)])
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        dst = np.ndarray((H, W, 4), np.uint8, surf.get_data(), strides=(surf.get_stride(), 4, 1))
        dst[:] = bgra
        surf.mark_dirty()
        _PAPEIS[(W, H)] = surf
    return _PAPEIS[(W, H)]


def sombra(ctx, x, chao, larg):
    ctx.save()
    ctx.translate(x, chao + 4)
    ctx.scale(larg, larg * 0.16)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(0.25, 0.22, 0.18, 0.13)
    ctx.fill()


class Cena:
    def __init__(self, spec, W, H, vertical=False):
        self.spec, self.W, self.H, self.vertical = spec, W, H, vertical
        self.atores = {a["id"]: a for a in spec.get("atores", [])}
        self.golpes = {}
        for a in spec.get("atores", []):
            for ac in a.get("acoes", []):
                if ac["acao"] == "bater" and ac.get("alvo"):
                    self.golpes.setdefault(ac["alvo"], []).extend(tempos_golpe(ac))
        self.surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)

    @staticmethod
    def presente(a, t):
        """ator so aparece entre entra_t e sai_t (com um 'pop' de 0,3 s na entrada e na saida)"""
        e, sd = a.get("entra_t", -1e9), a.get("sai_t", 1e9)
        if t < e or t > sd + 0.3:
            return None
        k = min(1.0, (t - e) / 0.3) if t - e < 0.3 else 1.0
        if t > sd:
            k = max(0.0, 1 - (t - sd) / 0.3)
        if k < 1.0:
            a = dict(a, escala=a.get("escala", 1.0) * max(0.05, sai(k) if t <= sd else k))
        return a

    def eventos_som(self):
        """momentos de golpe (para o som de 'toc') e de presentes saindo (para o 'pop')"""
        ev = [(g, "toc") for gs in self.golpes.values() for g in gs]
        ev += [(o["t"], "pop") for o in self.spec.get("objetos", [])]
        ev += [(b["t"], "pop") for b in self.spec.get("baloes", [])]
        ev += [(a["entra_t"], "pop") for a in self.spec.get("atores", []) if a.get("entra_t", -1) > 0.05]
        return sorted(ev)

    def quadro(self, t, n_quadro=0):
        ctx = cairo.Context(self.surf)
        ctx.set_source_surface(papel(self.W, self.H), 0, 0)
        ctx.paint()
        cam = self.spec.get("camera", {})
        dur = self.spec.get("duracao", 6.0)
        z0 = cam.get("zoom", 1.35)
        # deriva lenta do zoom ao longo da cena (zoom_fim) x movimentos de camera encadeados
        deriva = lerp(1.0, cam.get("zoom_fim", z0 * 1.05) / z0, suave(t / max(0.1, dur)))
        zb = z0
        cx, cy = cam.get("cx", 960), cam.get("cy", 700)
        for mv in sorted(cam.get("movs", []), key=lambda m_: m_["t"]):   # [{"t": 2.0, "dur": 1.2, "cx": 1300, "zoom": 1.8}, ...]
            k = suave((t - mv["t"]) / mv.get("dur", 1.0))
            if k <= 0:
                continue
            zb = lerp(zb, mv.get("zoom", zb), k)
            cx = lerp(cx, mv.get("cx", cx), k)
            cy = lerp(cy, mv.get("cy", cy), k)
        z = zb * deriva
        if self.vertical:
            z *= cam.get("zoom_vertical", 1.55)
            cx = cam.get("cx_vertical", cx)
            esc = self.W / 1920 * z
            centro_y = self.H * 0.47
        else:
            esc = self.W / 1920 * z
            centro_y = self.H / 2 + (cy - 540) * 0
        ctx.translate(self.W / 2, centro_y if self.vertical else self.H / 2)
        ctx.scale(esc, esc)
        ctx.translate(-cx, -cy)
        pena = Pena(ctx, n_quadro, esc)
        cenario(pena, self.spec.get("fundo", "papel"), t)
        info = {}
        for a in self.spec.get("atores", []):
            a = self.presente(a, t)
            if a is None or a.get("sem_sombra") or a.get("corte_y") is not None:
                continue
            larg = (190 if a.get("tipo") == "tio" else 60) * a.get("escala", 1.0)
            xa = estado_ator(a, t)[1] if a.get("tipo", "pessoa") != "tio" else a["x"]
            sombra(ctx, xa, a.get("chao", 930), larg)
        # objetos atras dos atores
        for a in self.spec.get("atores", []):
            a = self.presente(a, t)
            if a is not None and a.get("tipo") == "tio":
                info[a["id"]] = desenhar_tio(pena, a, t, self.golpes.get(a["id"], []), n_quadro)
        for i, o in enumerate(self.spec.get("objetos", [])):
            self.objeto(ctx, pena, o, t, info, i)
        for a in self.spec.get("atores", []):
            a = self.presente(a, t)
            if a is None:
                continue
            if a.get("corte_y") is not None:
                ctx.save()
                ctx.rectangle(-5000, -5000, 10000, a["corte_y"] + 5000)
                ctx.clip()
            if a.get("tipo", "pessoa") == "pessoa":
                info[a["id"]] = desenhar_pessoa(pena, a, t, n_quadro)
            elif a.get("tipo") == "caganer":
                b = dict(a, acessorio=a.get("acessorio", "barretina"), acoes=[{"t": 0, "acao": "agachar"}])
                info[a["id"]] = desenhar_pessoa(pena, b, t, n_quadro)
                s = a.get("escala", 1.0)
                px = a["x"] - a.get("olha", 1) * 40 * s
                py = a.get("chao", 930)
                for k, rr in enumerate((26, 19, 11)):
                    forma(ctx, lambda: ctx.arc(px, py - 8 * s - k * 15 * s, rr * s, math.pi, 2 * math.pi),
                          cor("#7f5539"), TINTA, 4 * s)
            if a.get("corte_y") is not None:
                ctx.restore()
        # golpes: impacto no alvo
        for alvo, gs in self.golpes.items():
            if alvo in info:
                for g in gs:
                    p = info[alvo].get("topo", info[alvo].get("cabeca"))
                    desenhar_impacto(ctx, pena, p[0], p[1], t - g)
        for b in self.spec.get("baloes", []):
            if b["t"] <= t <= b.get("ate", b["t"] + 1.6) and b.get("de") in info:
                i = info[b["de"]]
                ancora = i.get("cabeca", i.get("topo"))
                desenhar_balao(ctx, pena, ancora, b.get("lado", i.get("f", 1)), b["texto"], t - b["t"], b.get("escala", 1.0))
        for n in self.spec.get("notas", []):   # notas musicais subindo
            if n["t"] <= t <= n.get("ate", n["t"] + 3) and n.get("de") in info:
                c = info[n["de"]].get("cabeca")
                for k in range(3):
                    u = ((t - n["t"]) * 0.6 + k / 3) % 1
                    texto(ctx, "♪", c[0] + 50 + 40 * math.sin(u * 6 + k), c[1] - 60 - u * 160, 58, "DejaVu Sans",
                          TINTA)
        if self.spec.get("noite"):
            ctx.identity_matrix()
            ctx.rectangle(0, 0, self.W, self.H)
            ctx.set_source_rgba(0.06, 0.08, 0.24, 0.30)
            ctx.fill()
        self.surf.flush()
        buf = self.surf.get_data()
        img = np.ndarray((self.H, self.W, 4), np.uint8, buf, strides=(self.surf.get_stride(), 4, 1))
        return img[:, :, :3].copy()

    def objeto(self, ctx, pena, o, t, info, i):
        if t < o["t"]:
            return
        if o.get("ate") is not None and t > o["ate"] + 0.25:
            return
        dt = t - o["t"]
        s = o.get("escala", 1.0)
        x, y = o["x"], o.get("chao", 930)
        if "x1" in o or "chao1" in o:      # desliza ate o destino
            k = suave(dt / o.get("dur", 1.0))
            x, y = lerp(x, o.get("x1", x), k), lerp(y, o.get("chao1", y), k)
        if o.get("ate") is not None and t > o["ate"]:
            s *= max(0.0, 1 - (t - o["ate"]) / 0.25)
            if s <= 0.02:
                return
        if o.get("sai_de") in info:          # sai de baixo do cobertor num arco e quica no chao
            x0, y0 = info[o["sai_de"]]["traseira"]
            k = min(1.0, dt / 0.55)
            xx = lerp(x0, x, k)
            yy = lerp(y0, y, k) - 220 * math.sin(math.pi * k)
            if k >= 1:
                yy = y - 26 * abs(math.sin(min(1.0, (dt - 0.55) / 0.35) * math.pi)) * (1 - min(1.0, (dt - 0.55) / 0.35))
            x, y = xx, yy
            s *= lerp(0.4, 1.0, min(1.0, dt / 0.3))
        else:
            s *= sai(min(1.0, dt / 0.25))
        import palito_kit as KIT
        if KIT.objeto(ctx, pena, o, x, y, s, t, dt):
            pass
        elif o["tipo"] == "presente":
            desenhar_presente(ctx, pena, x, y, s, o.get("cor", "#2a9d8f"), o.get("laco", "#ffd166"), chave=i)
        elif o["tipo"] == "doce":
            desenhar_doce(ctx, pena, x, y, s, chave=i)
        elif o["tipo"] == "brilho":
            brilho(ctx, x, y, 22 * s * (0.7 + 0.3 * math.sin(t * 9 + i)))
        elif o["tipo"] == "texto":
            texto(ctx, o["texto"], x, y, o.get("tam", 80) * s, o.get("fonte", FONTE_FORTE), cor(o.get("cor", "#1b1b1b")),
                  contorno=cor(o["contorno"]) if o.get("contorno") else None, larg_cont=o.get("larg", 0))
        if o["tipo"] in ("presente", "doce") and dt < 1.2:
            for k in range(3):
                a = t * 3 + k * 2.1
                brilho(ctx, x + math.cos(a) * 80 * s, y - 60 * s + math.sin(a) * 50 * s, 14 * (1 - dt / 1.2) + 2)


import palito_kit  # noqa: E402,F401  (registra as poses novas)
