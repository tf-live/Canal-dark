"""Motor 'anime' do canal Infinito_X: personagens originais com traco de anime (olhos grandes com brilho,
cabelo em mechas, sombra de celula, contorno escuro), poses com transicao suave e movimento secundario
(respiracao, piscada, cabelo balancando), efeitos de anime (linhas de foco, velocidade, impacto, emotes)
e cenarios pintados. Desenho 100% vetorial com cairo, 1920x1080."""
import math
import random

import cairocffi as cairo
import numpy as np

W, H = 1920, 1080
CHAO = 960
import os as _os
ESTILO = _os.environ.get("ESTILO_ANIME", "meio")   # "shonen" (anime de acao, meio baixinho), "chibi" (cabecao) ou "classico"
CHIBI = ESTILO == "chibi"
SHONEN = ESTILO in ("shonen", "meio")
MEIO = ESTILO == "meio"                              # meio-termo: rosto de anime de acao, corpo baixinho
PROP = ({"perna": 0.60, "tronco": 0.68, "cabeca": 1.62, "braco": 0.70, "coxa": 0.42, "pe": 1.2} if CHIBI else
        {"perna": 0.74, "tronco": 0.80, "cabeca": 1.36, "braco": 0.84, "coxa": 0.42, "pe": 1.12} if MEIO else
        {"perna": 0.90, "tronco": 0.92, "cabeca": 1.14, "braco": 0.94, "coxa": 0.40, "pe": 1.08} if SHONEN else
        {"perna": 1.0, "tronco": 1.0, "cabeca": 1.0, "braco": 1.0, "coxa": 0.36, "pe": 1.0})
EMOTE_K = 1.5 if CHIBI else 1.28 if MEIO else 1.12 if SHONEN else 1.0   # emotes mais longe do centro da cabeca quando ela e maior


def cabeca_y(chao, u):
    """altura do centro da cabeca (mesma conta do desenhar_personagem, sem pulo)"""
    y_om = chao - 2.55 * PROP["perna"] * u - 1.75 * PROP["tronco"] * u
    uh = u * 1.28 * PROP["cabeca"]
    return y_om - (0.15 * u + 0.62 * uh if CHIBI else 0.18 * u + 0.66 * uh)
TINTA = (0.10, 0.07, 0.11)          # contorno


# ------------------------------------------------------------------ cores e utilidades
def rgb(h, a=1.0):
    if isinstance(h, tuple):
        return h if len(h) == 4 else (h[0], h[1], h[2], a)
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def mix(c1, c2, k):
    a, b = rgb(c1), rgb(c2)
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(4))


def sombra_de(c, k=0.28):
    """sombra de celula: mais escura e puxada pro roxo (fica mais 'anime' que so escurecer)"""
    r, g, b, a = rgb(c)
    return (r * (1 - k * 1.05), g * (1 - k * 1.1), b * (1 - k * 0.8) + 0.02 * k, a)


def luz_de(c, k=0.35):
    r, g, b, a = rgb(c)
    return (r + (1 - r) * k, g + (1 - g) * k, b + (1 - b) * k, a)


def lerp(a, b, k):
    return a + (b - a) * k


def suave(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ease_back(x, s=1.4):
    """chega com um leve passo alem e volta (overshoot) - deixa o gesto vivo"""
    x = max(0.0, min(1.0, x))
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def set_cor(ctx, c, alfa=None):
    r, g, b, a = rgb(c)
    ctx.set_source_rgba(r, g, b, a if alfa is None else alfa)


def forma(ctx, caminho, cor, sombra=None, cor_sombra=None, lw=3.0, contorno=True, brilho=None, cor_brilho=None):
    """preenche um caminho, aplica sombra/brilho de celula recortados dentro dele e contorna"""
    caminho()
    path = ctx.copy_path()
    ctx.new_path()
    ctx.append_path(path)
    set_cor(ctx, cor)
    ctx.fill()
    if sombra or brilho:
        ctx.save()
        ctx.append_path(path)
        ctx.clip()
        if sombra:
            ctx.new_path()
            sombra()
            set_cor(ctx, cor_sombra or sombra_de(cor))
            ctx.fill()
        if brilho:
            ctx.new_path()
            brilho()
            set_cor(ctx, cor_brilho or luz_de(cor))
            ctx.fill()
        ctx.restore()
    if contorno and lw > 0:
        ctx.new_path()
        ctx.append_path(path)
        ctx.set_source_rgba(*TINTA, 1)
        ctx.set_line_width(lw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    ctx.new_path()


def membro(ctx, pts, larg, cor, lw):
    """braco/perna: linha grossa com contorno (traco de desenho animado)"""
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*TINTA, 1)
    ctx.set_line_width(larg + lw * 2)
    ctx.stroke_preserve()
    set_cor(ctx, cor)
    ctx.set_line_width(larg)
    ctx.stroke()


def membro_afinado(ctx, pts, larguras, cor, lw):
    """membro com espessura diferente em cada parte (coxa/canela, braco/antebraco), juntas redondas"""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    pares = list(zip(pts, pts[1:]))
    ctx.set_source_rgba(*TINTA, 1)
    for (a, b), w in zip(pares, larguras):
        ctx.new_path()
        ctx.move_to(*a)
        ctx.line_to(*b)
        ctx.set_line_width(w + lw * 2)
        ctx.stroke()
    set_cor(ctx, cor)
    for (a, b), w in zip(pares, larguras):
        ctx.new_path()
        ctx.move_to(*a)
        ctx.line_to(*b)
        ctx.set_line_width(w)
        ctx.stroke()


def elipse(ctx, x, y, rx, ry, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


def gradiente_v(ctx, x0, y0, x1, y1, paradas):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for k, c in paradas:
        g.add_color_stop_rgba(k, *rgb(c))
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.set_source(g)
    ctx.fill()


def brilho_radial(ctx, x, y, r, cor, alfa=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    c = rgb(cor)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], alfa)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def boca_falando(t, falas, semente):
    for a, b in falas or ():
        if a <= t <= b:
            r = random.Random(int(t * 8.1) * 31 + semente)
            r2 = random.Random(int(t * 8.1 + 1) * 31 + semente)
            fr = (t * 8.1) % 1.0
            v = lerp(r.random(), r2.random(), suave(fr))
            return 0.2 + 0.8 * v
    return 0.0


def falando_agora(t, falas):
    return any(a <= t <= b for a, b in falas or ())


def piscada(t, semente):
    """0 = aberto, 1 = fechado (piscada com fechamento rapido e abertura suave)"""
    per = 3.0 + (semente % 19) / 9
    u = (t + (semente % 11) * 0.29) % per
    if u < 0.06:
        return u / 0.06
    if u < 0.16:
        return 1 - (u - 0.06) / 0.10
    return 0.0


# ------------------------------------------------------------------ catalogo de personagens
PELES = {"clara": "#f6d4b8", "media": "#eabf98", "morena": "#cf9a70", "escura": "#9a6847", "idosa": "#e8c2a2"}

TIPOS = {
    "cesar": dict(pele="#efc6a0", cabelo="#2b211b", estilo="romano", olhos="#6a4423", roupa="toga", cor="#f3eee2",
                  borda="#6d2a80", louros=True, alto=True, cor_tag="#8f4fb0"),
    "povo": dict(pele="#e8b48a", cabelo="#7b4a24", estilo="espetado", olhos="#3c7a34", roupa="tunica", cor="#c9a46c",
                 cinto="#6a4a28", jovem=True, cor_tag="#c9a46c"),
    "pontifice": dict(pele="#e2b28a", cabelo="#3a2d25", estilo="capuz", olhos="#3a2a22", roupa="toga", cor="#ece3cf",
                      borda="#8a1f2e", cor_tag="#c0505e"),
    "sosigenes": dict(pele="#c99a70", cabelo="#ededed", estilo="calvo", barba="longa", cor_barba="#f3f3f3", olhos="#2f5a7a",
                      roupa="manto", cor="#2f6f8a", manto="#e7dcc2", idoso=True, cor_tag="#4f97b8"),
    "cicero": dict(pele="#efc49d", cabelo="#6a5644", estilo="recuado", olhos="#4a3626", roupa="toga", cor="#f3eee2",
                   borda="#8a2a2a", cor_tag="#b06a4a"),
    "augusto": dict(pele="#f2cdaa", cabelo="#b88a52", estilo="romano", olhos="#3f6a8a", roupa="toga", cor="#f6f1e6",
                    borda="#7a2a6a", louros=True, jovem=True, cor_tag="#c08a52"),
    "papa": dict(pele="#f0c9a9", cabelo="#efefef", estilo="calvo", barba="curta_cheia", cor_barba="#f4f4f4", olhos="#3a3a44",
                 roupa="papal", cor="#fbfaf5", manto="#b51c1f", solideu=True, idoso=True, cor_tag="#d0353a"),
    "astronomo": dict(pele="#e9bf9a", cabelo="#3a3029", estilo="romano", olhos="#3a2a20", roupa="manto", cor="#262329",
                      manto="#3b3640", cor_tag="#7a7a8a"),
    "dorminhoca": dict(pele="#f4d2b4", cabelo="#8a4a2a", estilo="longo", olhos="#6a3a2a", roupa="camisola", cor="#f7f3ea",
                       touca="#f2ece0", mulher=True, cor_tag="#e08a8a"),
    "teresa": dict(pele="#efcbb0", cabelo="#3a2a22", estilo="veu", olhos="#3a2a22", roupa="habito", cor="#5b3f2c",
                   mulher=True, idoso=True, cor_tag="#9a7a5a"),
    "ingles": dict(pele="#f1c6a6", cabelo="#6a4a2a", estilo="rabo", olhos="#3a5a8a", roupa="casaca", cor="#7b2a2a",
                   colete="#e0cfa2", chapeu="tricornio", cor_tag="#c0503a"),
    "sueca": dict(pele="#f7ddc9", cabelo="#ecd27c", estilo="tranca", olhos="#3f74b0", roupa="vestido", cor="#2f5596",
                  avental="#f6f1e4", touca="#ffffff", mulher=True, cor_tag="#5f8fe0"),
    "sueco": dict(pele="#f3d3bd", cabelo="#c9a14a", estilo="romano", olhos="#3f6a9a", roupa="casaca", cor="#2b3b4f",
                  colete="#cdb68a", cor_tag="#6f8fb0"),
    "russo": dict(pele="#efcdb2", cabelo="#5a3f2e", estilo="romano", olhos="#4a5a3a", roupa="sobretudo", cor="#3b4049",
                  chapeu="ushanka", barba="bigode", cor_barba="#5a3f2e", cor_tag="#8a95a8"),
    "brasileiro": dict(pele="#d9a275", cabelo="#2a1d16", estilo="espetado", olhos="#4a2f1f", roupa="moderno", cor="#fbfbfb",
                       jovem=True, cor_tag="#f0c040"),
    "brasileira": dict(pele="#b98058", cabelo="#1f1612", estilo="longo", olhos="#3a2318", roupa="moderna_vestido", cor="#fbfbfb",
                       mulher=True, cor_tag="#f0a0c0"),
}


# ------------------------------------------------------------------ poses
POSES = {
    #             inc  cab  ombro_t cot_t ombro_f cot_f  mao_t     mao_f
    "parado":   (0,   0,   8,   14,   10,   16,   "aberta", "aberta"),
    "falar":    (2,   0,   10,  16,   38,   78,   "aberta", "aberta"),
    "apontar":  (4,   -2,  8,   14,   86,   6,    "aberta", "aponta"),
    "apontar_ceu": (-5, -12, 8,  14,   150,  8,    "aberta", "aponta"),
    "decretar": (-3,  -6,  10,  18,   128,  24,   "aberta", "aberta"),
    "surpreso": (-7,  -4,  40,  60,   44,   64,   "aberta", "aberta"),
    "chocado":  (-10, -8,  150, 25,   118,  62,   "aberta", "aberta"),
    "pensar":   (0,   6,   18,  70,   58,   150,  "aberta", "punho"),
    "comemorar":(-4,  -8,  168, 10,   172,  12,   "punho",  "punho"),
    "duvida":   (0,   8,   34,  100,  36,   104,  "aberta", "aberta"),
    "bravo":    (6,   2,   14,  40,   120,  70,   "punho",  "punho"),
    "malicia":  (6,   4,   46,  110,  50,   112,  "punho",  "punho"),
    "rezar":    (3,   10,  44,  128,  46,   126,  "junta",  "junta"),
    "ler":      (2,   10,  40,  80,   44,   78,   "segura", "segura"),
    "rir":      (-6,  -10, 30,  120,  12,   20,   "aberta", "aberta"),
    "cruzar":   (0,   0,   0,   0,    0,    0,    "cruzado","cruzado"),
    "placa":    (2,   -4,  162, 8,    168,  6,    "segura", "segura"),
    "acenar":   (0,   0,   10,  16,   150,  40,   "aberta", "aberta"),
    "triste":   (6,   12,  4,   8,    4,    8,    "aberta", "aberta"),
    "andar":    (5,   0,   8,   14,   10,   16,   "aberta", "aberta"),
    "correr":   (14,  -2,  30,  90,   30,   90,   "punho",  "punho"),
}

EXPRESSAO_PADRAO = {"surpreso": "surpreso", "chocado": "chocado", "pensar": "pensativo", "comemorar": "feliz",
                    "duvida": "duvida", "bravo": "bravo", "malicia": "malicioso", "rezar": "sereno", "rir": "rindo",
                    "triste": "triste", "placa": "bravo"}


# no chibi a cabeca e grande e o braco curto: bracos levantados vao mais pra frente/pros lados, pra mao nao cobrir o rosto
POSES_CHIBI = {
    "decretar":    (-3,  -6,  10,  18,   98,   20,   "aberta", "aberta"),
    "acenar":      (0,   0,   10,  16,   118,  26,   "aberta", "aberta"),
    "apontar_ceu": (-5, -10,  8,   14,   124,  8,    "aberta", "aponta"),
    "comemorar":   (-4,  -8,  -122, -8,  122,  8,    "punho",  "punho"),
    "placa":       (2,   -4,  10,  18,   124,  8,    "segura", "segura"),
    "bravo":       (6,   2,   14,  40,   100,  40,   "punho",  "punho"),
}


POSES_SHONEN = {                          # bracos levantados sem passar na frente do rosto
    "comemorar":   (-4,  -8,  -150, -10, 150,  14,   "punho",  "punho"),
    "decretar":    (-3,  -6,  10,  18,   112,  34,   "aberta", "aberta"),
}


def _pose(acao):
    if CHIBI and acao in POSES_CHIBI:
        return POSES_CHIBI[acao]
    if SHONEN and acao in POSES_SHONEN:
        return POSES_SHONEN[acao]
    if MEIO and acao in POSES_CHIBI:
        return POSES_CHIBI[acao]
    return POSES.get(acao, POSES["parado"])


def estado(ator, t):
    """pose atual (com transicao suave entre acoes), posicao x e expressao"""
    acoes = sorted(ator.get("acoes") or [{"t": 0, "acao": "parado"}], key=lambda a: a["t"])
    x = ator.get("x", 960)
    atual, anterior = acoes[0], None
    for a in acoes:
        if a["t"] <= t:
            anterior, atual = (atual if a is not acoes[0] else None), a
    # posicao: andar/correr levam de x atual ate a['x'] entre t e ate
    for a in acoes:
        if a["acao"] in ("andar", "correr") and "para" in a:
            ini, fim = a["t"], a.get("ate", a["t"] + 2.0)
            if t >= fim:
                x = a["para"]
            elif t > ini:
                x = lerp(x, a["para"], suave((t - ini) / max(0.01, fim - ini)))
            else:
                break
        elif a["acao"] == "pular_para" and t >= a["t"]:
            x = a["para"]
    acao = atual["acao"]
    if acao in ("andar", "correr") and t > atual.get("ate", 1e9):
        acao = atual.get("depois", "parado")
    if "ate" in atual and t > atual["ate"] and acao not in ("andar", "correr"):
        acao = atual.get("depois", "parado")
    p_alvo = _pose(acao)
    k = 1.0
    p_ant = p_alvo
    if anterior is not None:
        k = ease_back((t - atual["t"]) / 0.32, 1.2)
        acao_ant = anterior["acao"]
        if "ate" in anterior and atual["t"] > anterior["ate"]:
            acao_ant = anterior.get("depois", "parado")
        p_ant = _pose(acao_ant)
    if "ate" in atual and t > atual["ate"]:
        kk = ease_back((t - atual["ate"]) / 0.32, 1.2)
        p_ant, p_alvo, k = _pose(atual["acao"]), _pose(atual.get("depois", "parado")), kk
    pose = [lerp(p_ant[i], p_alvo[i], k) for i in range(6)] + [p_alvo[6] if k > 0.5 else p_ant[6],
                                                               p_alvo[7] if k > 0.5 else p_ant[7]]
    exp = atual.get("exp") or ator.get("exp") or EXPRESSAO_PADRAO.get(acao, "normal")
    if "ate" in atual and t > atual["ate"]:
        exp = atual.get("exp_depois") or ator.get("exp") or "normal"
    return pose, x, exp, acao, atual


# ------------------------------------------------------------------ cabeca
def desenhar_cabeca(ctx, tipo, u, t, exp, abre, semente, olhar=0.0, lw=3.0):
    """cabeca virada pra direita (x+ = frente). (0,0) = centro do cranio."""
    pele = tipo["pele"]
    cab = tipo.get("cabelo", "#2a2018")
    estilo = tipo.get("estilo", "romano")
    mulher = tipo.get("mulher")
    idoso = tipo.get("idoso")
    sway = math.sin(t * 2.1 + semente) * 0.04
    kb = 0.74 if CHIBI else 0.86 if MEIO else 1.0            # o que desce abaixo do queixo (cabelo longo, veu, capuz) fica mais curto no chibi

    # --- cabelo de tras (atras da cabeca)
    if estilo in ("longo", "tranca"):
        def tras():
            ctx.move_to(-0.30 * u, -0.55 * u)
            ctx.curve_to(-0.95 * u, -0.45 * u, -0.95 * u, 0.6 * u * kb, (-0.62 + sway) * u, 1.35 * u * kb)
            ctx.curve_to(-0.35 * u, 1.45 * u * kb, 0.0, 1.2 * u * kb, 0.12 * u, 0.85 * u * kb)
            ctx.curve_to(0.3 * u, 0.4 * u, 0.4 * u, -0.5 * u, -0.30 * u, -0.55 * u)
        forma(ctx, tras, cab, sombra=lambda: elipse(ctx, -0.35 * u, 0.6 * u, 0.4 * u, 0.9 * u), lw=lw)
    if estilo == "veu":
        def veu_tras():
            ctx.move_to(-0.15 * u, -0.70 * u)
            ctx.curve_to(-0.95 * u, -0.6 * u, -1.05 * u, 0.8 * u * kb, -0.70 * u, 1.55 * u * kb)
            ctx.line_to(0.25 * u, 1.55 * u * kb)
            ctx.curve_to(0.45 * u, 0.8 * u * kb, 0.62 * u, -0.6 * u, -0.15 * u, -0.70 * u)
        forma(ctx, veu_tras, "#1f1b1d", sombra=lambda: elipse(ctx, -0.5 * u, 0.6 * u, 0.4 * u, 1.0 * u),
              cor_sombra="#121012", lw=lw)
    if estilo == "capuz":
        def capuz_tras():
            ctx.move_to(-0.05 * u, -0.78 * u)
            ctx.curve_to(-0.95 * u, -0.72 * u, -1.0 * u, 0.6 * u * kb, -0.80 * u, 1.25 * u * kb)
            ctx.line_to(0.35 * u, 1.25 * u * kb)
            ctx.curve_to(0.5 * u, 0.6 * u * kb, 0.75 * u, -0.7 * u, -0.05 * u, -0.78 * u)
        forma(ctx, capuz_tras, tipo.get("cor", "#ece3cf"), sombra=lambda: elipse(ctx, -0.55 * u, 0.4 * u, 0.4 * u, 1.0 * u), lw=lw)

    if estilo in ESTILOS_CABELO or estilo in ("tranca",):
        desenhar_estilo_cabelo(ctx, "longo" if estilo == "tranca" else estilo, cab, u, sway, lw, pele, "tras")
    # --- pescoco
    fim_pesc = 0.70 if CHIBI else 0.88
    def pescoco():
        ctx.move_to(-0.20 * u, 0.30 * u)
        ctx.line_to(-0.22 * u, fim_pesc * u)
        ctx.line_to(0.19 * u, fim_pesc * u)
        ctx.line_to(0.17 * u, 0.40 * u)
        ctx.close_path()
    forma(ctx, pescoco, pele, sombra=lambda: (ctx.rectangle(-0.3 * u, 0.30 * u, 0.6 * u, 0.30 * u)), lw=lw)

    # --- rosto (cranio + mandibula num caminho so)
    queixo_x = 0.28 * u if not mulher else 0.26 * u
    queixo_y = 0.66 * u if not idoso else 0.64 * u
    def rosto():
        if CHIBI:                                      # rosto redondo de chibi: bochecha cheia, queixo curto
            ctx.move_to(-0.30 * u, 0.40 * u)
            ctx.curve_to(-0.72 * u, 0.18 * u, -0.72 * u, -0.64 * u, -0.02 * u, -0.66 * u)
            ctx.curve_to(0.42 * u, -0.66 * u, 0.63 * u, -0.36 * u, 0.62 * u, -0.02 * u)
            ctx.curve_to(0.62 * u, 0.28 * u, 0.50 * u, 0.50 * u, 0.25 * u, 0.57 * u)
            ctx.curve_to(0.10 * u, 0.62 * u, -0.08 * u, 0.58 * u, -0.30 * u, 0.40 * u)
            ctx.close_path()
            return
        if SHONEN:                                     # rosto de anime de acao: maca alta e queixo fino
            ctx.move_to(-0.30 * u, 0.40 * u)
            ctx.curve_to(-0.70 * u, 0.18 * u, -0.70 * u, -0.62 * u, -0.02 * u, -0.64 * u)
            ctx.curve_to(0.38 * u, -0.64 * u, 0.58 * u, -0.38 * u, 0.58 * u, -0.04 * u)
            ctx.curve_to(0.58 * u, 0.16 * u, 0.52 * u, 0.30 * u, 0.44 * u, 0.44 * u)
            ctx.line_to(0.30 * u, 0.70 * u)
            ctx.curve_to(0.18 * u, 0.74 * u, -0.06 * u, 0.62 * u, -0.30 * u, 0.40 * u)
            ctx.close_path()
            return
        ctx.move_to(-0.30 * u, 0.42 * u)
        ctx.curve_to(-0.70 * u, 0.20 * u, -0.70 * u, -0.62 * u, -0.02 * u, -0.64 * u)
        ctx.curve_to(0.38 * u, -0.64 * u, 0.58 * u, -0.38 * u, 0.57 * u, -0.06 * u)
        ctx.curve_to(0.57 * u, 0.20 * u, 0.48 * u, 0.40 * u, queixo_x, queixo_y)
        ctx.curve_to(0.16 * u, 0.70 * u, -0.06 * u, 0.62 * u, -0.30 * u, 0.42 * u)
        ctx.close_path()
    def rosto_sombra():
        ctx.move_to(-0.75 * u, -0.7 * u)
        ctx.curve_to(-0.36 * u, -0.30 * u, -0.40 * u, 0.25 * u, -0.10 * u, 0.70 * u)
        ctx.line_to(-0.8 * u, 0.8 * u)
        ctx.close_path()
    forma(ctx, rosto, pele, sombra=rosto_sombra, cor_sombra=sombra_de(pele, 0.16), lw=lw)
    # orelha
    if estilo not in ("veu", "capuz", "longo", "tranca"):
        forma(ctx, lambda: elipse(ctx, -0.20 * u, 0.10 * u, 0.10 * u, 0.15 * u, -0.2), pele,
              sombra=lambda: elipse(ctx, -0.18 * u, 0.12 * u, 0.05 * u, 0.09 * u), lw=lw * 0.8)
    # bochecha corada
    corada = exp in ("feliz", "rindo", "envergonhado", "sereno") or mulher or CHIBI
    if corada:
        set_cor(ctx, "#ff7a7a", (0.22 if exp != "envergonhado" else 0.45) if not CHIBI else (0.30 if exp != "envergonhado" else 0.5))
        elipse(ctx, 0.20 * u, 0.33 * u, 0.13 * u, 0.06 * u)
        ctx.fill()
        if CHIBI:
            elipse(ctx, 0.53 * u, 0.32 * u, 0.06 * u, 0.045 * u)
            ctx.fill()
        if exp == "envergonhado":
            ctx.set_source_rgba(0.85, 0.25, 0.3, 0.6)
            ctx.set_line_width(lw * 0.6)
            for k in range(3):
                ctx.move_to((0.14 + k * 0.06) * u, 0.33 * u)
                ctx.line_to((0.18 + k * 0.06) * u, 0.27 * u)
            ctx.stroke()

    # --- olhos
    fecha = piscada(t, semente)
    if exp in ("rindo", "sereno", "dormindo"):
        fecha = 1.0
    if exp == "malicioso" or exp == "sarcastico":
        fecha = max(fecha, 0.45)
    olhos = (((0.09 * u, 0.12 * u, 0.37 * u, 0.46 * u), (0.43 * u, 0.11 * u, 0.20 * u, 0.42 * u)) if CHIBI else
             ((0.09 * u, 0.09 * u, 0.35 * u, 0.30 * u), (0.42 * u, 0.08 * u, 0.17 * u, 0.27 * u)) if SHONEN else
             ((0.08 * u, 0.08 * u, 0.33 * u, 0.38 * u), (0.40 * u, 0.07 * u, 0.17 * u, 0.34 * u)))
    for k, (ex, ey, ew, eh) in enumerate(olhos):
        if mulher:
            eh *= 1.08
        if idoso:
            eh *= 0.86
        desenhar_olho(ctx, ex, ey, ew, eh, tipo.get("olhos", "#4a3020"), exp, fecha, olhar, lw, k == 1, mulher, t)
    # --- nariz
    ctx.new_path()
    if CHIBI:
        ctx.move_to(0.45 * u, 0.29 * u)
        ctx.line_to(0.43 * u, 0.32 * u)
    elif SHONEN:
        ctx.move_to(0.46 * u, 0.12 * u)
        ctx.line_to(0.52 * u, 0.27 * u)
        ctx.line_to(0.45 * u, 0.30 * u)
    else:
        ctx.move_to(0.40 * u, 0.20 * u)
        ctx.line_to(0.43 * u, 0.28 * u)
        ctx.line_to(0.39 * u, 0.29 * u)
    ctx.set_source_rgba(*sombra_de(pele, 0.45)[:3], 0.9)
    ctx.set_line_width(lw * 0.7)
    ctx.stroke()
    # --- boca
    if CHIBI:
        desenhar_boca(ctx, 0.33 * u, 0.44 * u, u * 0.92, exp, abre, lw, tipo)
    else:
        desenhar_boca(ctx, 0.31 * u, 0.45 * u, u, exp, abre, lw, tipo)
    # --- barba
    barba = tipo.get("barba")
    cb = tipo.get("cor_barba", cab)
    if barba == "longa":
        def b_longa():
            ctx.move_to(-0.22 * u, 0.30 * u)
            ctx.curve_to(-0.15 * u, 0.75 * u, -0.05 * u, 1.10 * u, (0.18 + sway) * u, 1.40 * u)
            ctx.curve_to(0.30 * u, 1.05 * u, 0.55 * u, 0.70 * u, 0.56 * u, 0.20 * u)
            ctx.curve_to(0.50 * u, 0.42 * u, 0.40 * u, 0.50 * u, 0.30 * u, 0.50 * u)
            ctx.curve_to(0.20 * u, 0.40 * u, 0.0, 0.42 * u, -0.22 * u, 0.30 * u)
        forma(ctx, b_longa, cb, sombra=lambda: elipse(ctx, -0.05 * u, 0.9 * u, 0.25 * u, 0.6 * u), lw=lw)
        desenhar_boca(ctx, 0.36 * u, 0.44 * u, u, exp, abre, lw, tipo, sobre_barba=True)
    elif barba == "curta_cheia":
        def b_curta():
            ctx.move_to(-0.24 * u, 0.26 * u)
            ctx.curve_to(-0.10 * u, 0.80 * u, 0.30 * u, 0.86 * u, 0.42 * u, 0.62 * u)
            ctx.curve_to(0.55 * u, 0.40 * u, 0.57 * u, 0.20 * u, 0.56 * u, 0.12 * u)
            ctx.curve_to(0.50 * u, 0.40 * u, 0.42 * u, 0.40 * u, 0.30 * u, 0.42 * u)
            ctx.curve_to(0.18 * u, 0.36 * u, 0.0, 0.36 * u, -0.24 * u, 0.26 * u)
        forma(ctx, b_curta, cb, sombra=lambda: elipse(ctx, 0.0, 0.6 * u, 0.25 * u, 0.25 * u), lw=lw)
        desenhar_boca(ctx, 0.36 * u, 0.47 * u, u, exp, abre, lw, tipo, sobre_barba=True)
    elif barba == "bigode":
        def big():
            ctx.move_to(0.24 * u, 0.36 * u)
            ctx.curve_to(0.30 * u, 0.30 * u, 0.50 * u, 0.30 * u, 0.55 * u, 0.38 * u)
            ctx.curve_to(0.46 * u, 0.40 * u, 0.36 * u, 0.42 * u, 0.24 * u, 0.36 * u)
        forma(ctx, big, cb, lw=lw * 0.7)

    # --- cabelo da frente / chapeus
    desenhar_cabelo_frente(ctx, tipo, estilo, cab, u, sway, lw)
    # --- sobrancelhas
    cor_sob = sombra_de(cab, 0.25) if estilo not in ("veu", "capuz") else "#3a2a22"
    if idoso and cab in ("#ededed", "#efefef"):
        cor_sob = "#cfcfcf"
    ang = {"bravo": -0.42, "determinado": -0.25, "triste": 0.38, "preocupado": 0.42, "surpreso": 0.0, "chocado": 0.0,
           "duvida": 0.2, "malicioso": -0.22, "sarcastico": 0.12, "pensativo": 0.15, "confuso": 0.25}.get(exp, 0.05)
    sobe = {"surpreso": -0.10, "chocado": -0.14, "duvida": -0.06, "triste": -0.02, "preocupado": -0.04}.get(exp, 0.0)
    sob = (((-0.07, 0.24, -0.19), (0.35, 0.52, -0.20)) if CHIBI else ((-0.06, 0.24, -0.11), (0.34, 0.50, -0.12)) if SHONEN else
           ((-0.06, 0.22, -0.16), (0.33, 0.49, -0.17)))
    if SHONEN and exp in ("parado", "falar", None, "neutro", "feliz", "sereno"):
        ang = min(ang, -0.12)
    for k, (bx0, bx1, by) in enumerate(sob):
        a_k = ang if not (exp == "duvida" and k == 1) else -ang * 1.8
        y0 = (by + sobe) * u + (a_k * 0.12 * u if k == 0 else -a_k * 0.10 * u) * (-1)
        y1 = (by + sobe) * u - (a_k * 0.12 * u if k == 0 else -a_k * 0.10 * u) * (-1)
        if k == 0:
            y0, y1 = (by + sobe) * u - a_k * 0.10 * u, (by + sobe) * u + a_k * 0.10 * u
        else:
            y0, y1 = (by + sobe) * u + a_k * 0.08 * u, (by + sobe) * u - a_k * 0.06 * u
        ctx.new_path()
        ctx.move_to(bx0 * u, y0)
        ctx.curve_to((bx0 + bx1) / 2 * u, min(y0, y1) - 0.04 * u, (bx0 + bx1) / 2 * u, min(y0, y1) - 0.04 * u, bx1 * u, y1)
        set_cor(ctx, cor_sob)
        ctx.set_line_width(lw * ((2.1 if SHONEN else 1.5) if not mulher else 1.1))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()



def desenhar_olho(ctx, ex, ey, ew, eh, cor_iris, exp, fecha, olhar, lw, longe, mulher, t):
    if fecha >= 0.95:
        ctx.new_path()
        if exp in ("rindo", "feliz_fechado"):
            ctx.move_to(ex - ew * 0.45, ey + eh * 0.08)
            ctx.curve_to(ex - ew * 0.2, ey - eh * 0.35, ex + ew * 0.2, ey - eh * 0.35, ex + ew * 0.45, ey + eh * 0.08)
        elif exp == "sereno" or exp == "dormindo":
            ctx.move_to(ex - ew * 0.45, ey + eh * 0.05)
            ctx.curve_to(ex - ew * 0.2, ey + eh * 0.28, ex + ew * 0.2, ey + eh * 0.28, ex + ew * 0.45, ey + eh * 0.02)
        else:
            ctx.move_to(ex - ew * 0.45, ey + eh * 0.10)
            ctx.line_to(ex + ew * 0.45, ey + eh * 0.06)
        ctx.set_source_rgba(*TINTA, 1)
        ctx.set_line_width(lw * 1.3)
        ctx.stroke()
        if mulher and exp == "sereno":
            ctx.move_to(ex + ew * 0.40, ey + eh * 0.04)
            ctx.line_to(ex + ew * 0.58, ey - eh * 0.06)
            ctx.stroke()
        return
    topo = ey - eh * 0.5 + eh * fecha
    if exp in ("surpreso", "chocado"):
        topo -= eh * 0.06
    def esclera():
        ctx.move_to(ex - ew * 0.5, ey + eh * 0.05)
        ctx.curve_to(ex - ew * 0.45, topo - eh * 0.05, ex + ew * 0.40, topo - eh * 0.10, ex + ew * 0.52, topo + eh * 0.12)
        ctx.curve_to(ex + ew * 0.55, ey + eh * 0.25, ex + ew * 0.3, ey + eh * 0.5, ex, ey + eh * 0.5)
        ctx.curve_to(ex - ew * 0.3, ey + eh * 0.5, ex - ew * 0.5, ey + eh * 0.3, ex - ew * 0.5, ey + eh * 0.05)
        ctx.close_path()
    esclera()
    path = ctx.copy_path()
    ctx.new_path()
    ctx.append_path(path)
    ctx.set_source_rgba(1, 1, 1, 1)
    ctx.fill()
    ctx.save()
    ctx.append_path(path)
    ctx.clip()
    # iris
    ir_w, ir_h = (ew * 0.40, eh * 0.50) if CHIBI else (ew * 0.30, eh * 0.58) if SHONEN else (ew * 0.36, eh * 0.46)
    if exp == "chocado":
        ir_w, ir_h = ew * 0.12, eh * 0.16
    elif exp == "surpreso":
        ir_w, ir_h = ew * 0.28, eh * 0.38
    ix = ex + ew * (0.06 + olhar * 0.18)
    iy = ey + eh * 0.06
    g = cairo.LinearGradient(0, iy - ir_h, 0, iy + ir_h)
    c = rgb(cor_iris)
    g.add_color_stop_rgba(0, c[0] * 0.45, c[1] * 0.45, c[2] * 0.5, 1)
    g.add_color_stop_rgba(0.55, c[0], c[1], c[2], 1)
    g.add_color_stop_rgba(1, min(1, c[0] * 1.45 + 0.1), min(1, c[1] * 1.45 + 0.1), min(1, c[2] * 1.45 + 0.1), 1)
    elipse(ctx, ix, iy, ir_w, ir_h)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*TINTA, 0.9)
    ctx.set_line_width(lw * 0.5)
    ctx.stroke()
    if exp != "chocado":
        elipse(ctx, ix + ir_w * 0.05, iy - ir_h * 0.05, ir_w * 0.45, ir_h * 0.5)
        ctx.set_source_rgba(0.04, 0.03, 0.06, 0.95)
        ctx.fill()
        # brilhos
        ctx.set_source_rgba(1, 1, 1, 0.95)
        elipse(ctx, ix - ir_w * 0.35, iy - ir_h * 0.42, ir_w * 0.34, ir_h * 0.26)
        ctx.fill()
        elipse(ctx, ix + ir_w * 0.38, iy + ir_h * 0.38, ir_w * 0.16, ir_h * 0.12)
        ctx.fill()
        if CHIBI:                                  # brilho extra e reflexo colorido embaixo (olho de anime)
            elipse(ctx, ix + ir_w * 0.30, iy - ir_h * 0.55, ir_w * 0.10, ir_h * 0.08)
            ctx.fill()
            cl = rgb(cor_iris)
            ctx.set_source_rgba(min(1, cl[0] * 1.8 + 0.25), min(1, cl[1] * 1.8 + 0.25), min(1, cl[2] * 1.8 + 0.25), 0.55)
            elipse(ctx, ix - ir_w * 0.05, iy + ir_h * 0.62, ir_w * 0.55, ir_h * 0.18)
            ctx.fill()
    # sombra da palpebra sobre o olho
    ctx.set_source_rgba(0.55, 0.5, 0.65, 0.35)
    ctx.rectangle(ex - ew, topo - eh, ew * 2, eh * 0.28)
    ctx.fill()
    ctx.restore()
    # palpebra superior (traco grosso) e cilios
    ctx.new_path()
    ctx.move_to(ex - ew * 0.52, ey + eh * 0.08)
    ctx.curve_to(ex - ew * 0.45, topo - eh * 0.05, ex + ew * 0.40, topo - eh * 0.10, ex + ew * 0.56, topo + eh * 0.10)
    ctx.set_source_rgba(*TINTA, 1)
    ctx.set_line_width(lw * ((2.6 if not longe else 2.0) if SHONEN else (2.0 if not longe else 1.6)))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    if SHONEN and not longe:                       # vinco da palpebra
        ctx.move_to(ex - ew * 0.30, topo - eh * 0.28)
        ctx.curve_to(ex - ew * 0.05, topo - eh * 0.42, ex + ew * 0.30, topo - eh * 0.40, ex + ew * 0.48, topo - eh * 0.18)
        ctx.set_line_width(lw * 0.6)
        ctx.stroke()
    if mulher:
        ctx.move_to(ex + ew * 0.50, topo + eh * 0.08)
        ctx.line_to(ex + ew * 0.70, topo - eh * 0.04)
        ctx.set_line_width(lw * 1.2)
        ctx.stroke()
    # palpebra inferior
    ctx.move_to(ex - ew * 0.15, ey + eh * 0.50)
    ctx.line_to(ex + ew * 0.30, ey + eh * 0.47)
    ctx.set_line_width(lw * 0.6)
    ctx.stroke()


def desenhar_boca(ctx, mx, my, u, exp, abre, lw, tipo, sobre_barba=False):
    ctx.new_path()
    escuro = (0.33, 0.08, 0.12, 1)
    if abre > 0.05 or exp in ("chocado", "rindo", "bravo_grito"):
        a = max(abre, 0.75 if exp in ("chocado", "rindo") else 0.0)
        hh = (0.05 + 0.13 * a) * u
        ww = (0.09 + 0.05 * a) * u
        if exp == "chocado":
            hh, ww = 0.20 * u, 0.12 * u
        def b():
            ctx.move_to(mx - ww, my - hh * 0.25)
            ctx.curve_to(mx - ww * 0.6, my - hh * 0.55, mx + ww * 0.6, my - hh * 0.55, mx + ww, my - hh * 0.3)
            ctx.curve_to(mx + ww * 0.9, my + hh * 0.9, mx - ww * 0.9, my + hh * 0.95, mx - ww, my - hh * 0.25)
            ctx.close_path()
        forma(ctx, b, escuro, sombra=lambda: elipse(ctx, mx, my + hh * 0.75, ww * 0.6, hh * 0.38),
              cor_sombra="#e0626e", lw=lw * 0.8)
        if a > 0.5 and exp in ("rindo", "bravo", "feliz"):
            ctx.set_source_rgba(1, 1, 1, 0.95)
            ctx.rectangle(mx - ww * 0.7, my - hh * 0.38, ww * 1.4, hh * 0.18)
            ctx.fill()
        return
    ctx.set_source_rgba(*TINTA, 1)
    ctx.set_line_width(lw * 0.9)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if exp in ("feliz", "sereno", "determinado"):
        ctx.move_to(mx - 0.09 * u, my - 0.01 * u)
        ctx.curve_to(mx - 0.03 * u, my + 0.06 * u, mx + 0.06 * u, my + 0.05 * u, mx + 0.10 * u, my - 0.03 * u)
    elif exp in ("malicioso", "sarcastico"):
        ctx.move_to(mx - 0.09 * u, my + 0.02 * u)
        ctx.curve_to(mx - 0.02 * u, my + 0.04 * u, mx + 0.07 * u, my + 0.01 * u, mx + 0.11 * u, my - 0.05 * u)
    elif exp in ("triste", "preocupado", "bravo"):
        ctx.move_to(mx - 0.08 * u, my + 0.03 * u)
        ctx.curve_to(mx - 0.03 * u, my - 0.03 * u, mx + 0.04 * u, my - 0.03 * u, mx + 0.09 * u, my + 0.03 * u)
    elif exp in ("surpreso", "confuso", "duvida"):
        elipse(ctx, mx + 0.01 * u, my + 0.01 * u, 0.035 * u, 0.045 * u)
        ctx.stroke()
        return
    else:
        ctx.move_to(mx - 0.07 * u, my)
        ctx.line_to(mx + 0.08 * u, my - 0.01 * u)
    ctx.stroke()


def mecha(ctx, x0, y0, x1, y1, w, curva):
    """mecha de cabelo afinando ate a ponta, curvada"""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    mx, my = (x0 + x1) / 2 + nx * curva, (y0 + y1) / 2 + ny * curva
    ctx.move_to(x0 + nx * w / 2, y0 + ny * w / 2)
    ctx.curve_to(mx + nx * w * 0.40, my + ny * w * 0.40, mx + nx * w * 0.12, my + ny * w * 0.12, x1, y1)
    ctx.curve_to(mx - nx * w * 0.12, my - ny * w * 0.12, mx - nx * w * 0.40, my - ny * w * 0.40, x0 - nx * w / 2, y0 - ny * w / 2)
    ctx.close_path()


# estilos: (calota cx, cy, rx, ry), mechas de tras, franja (sobre a testa)
ESTILOS_CABELO = {
    "espetado": ((-0.04, -0.20, 0.62, 0.50),
                 [(-0.40, -0.50, -1.02, -0.78, 0.38, 0.10), (-0.15, -0.62, -0.55, -1.22, 0.38, 0.12),
                  (0.10, -0.62, 0.06, -1.28, 0.36, -0.10), (0.32, -0.55, 0.66, -1.06, 0.32, -0.12),
                  (-0.52, -0.22, -1.08, -0.28, 0.34, 0.08), (-0.50, 0.04, -0.98, 0.26, 0.30, -0.05)],
                 [(-0.30, -0.52, -0.34, -0.10, 0.34, 0.05), (-0.10, -0.58, -0.06, -0.16, 0.34, 0.05),
                  (0.10, -0.58, 0.18, -0.10, 0.34, -0.06), (0.30, -0.52, 0.42, -0.16, 0.30, -0.06),
                  (0.44, -0.44, 0.62, -0.12, 0.24, -0.05)]),
    "romano": ((-0.04, -0.22, 0.60, 0.46),
               [(-0.45, -0.35, -0.72, -0.08, 0.26, 0.04), (-0.40, 0.00, -0.62, 0.20, 0.22, -0.03),
                (-0.20, -0.58, -0.40, -0.80, 0.26, 0.06), (0.15, -0.62, 0.22, -0.82, 0.24, -0.04)],
               [(-0.30, -0.52, -0.22, -0.20, 0.30, 0.04), (-0.12, -0.58, -0.02, -0.23, 0.30, -0.04),
                (0.06, -0.58, 0.20, -0.22, 0.30, -0.05), (0.24, -0.55, 0.40, -0.21, 0.27, -0.05),
                (0.40, -0.48, 0.57, -0.20, 0.22, -0.04)]),
    "longo": ((-0.03, -0.16, 0.64, 0.54),
              [(-0.45, -0.30, -0.78, 0.10, 0.30, 0.05)],
              [(-0.10, -0.62, -0.14, -0.12, 0.34, 0.06), (0.08, -0.62, 0.28, -0.12, 0.34, -0.07),
               (0.28, -0.56, 0.54, -0.06, 0.28, -0.07), (-0.30, -0.42, -0.38, 0.80 if not CHIBI else 0.58, 0.24, 0.07)]),
    "rabo": ((-0.04, -0.20, 0.60, 0.48),
             [(-0.50, -0.20, -0.95, 0.35, 0.30, 0.10), (-0.52, -0.05, -1.00, 0.55, 0.26, 0.12)],
             [(-0.24, -0.52, -0.16, -0.20, 0.30, 0.03), (-0.04, -0.58, 0.10, -0.24, 0.30, -0.04),
              (0.16, -0.56, 0.32, -0.22, 0.28, -0.05), (0.34, -0.50, 0.52, -0.20, 0.22, -0.04)]),
    "recuado": ((-0.30, -0.15, 0.36, 0.42),
                [(-0.45, -0.35, -0.72, -0.05, 0.26, 0.04), (-0.40, 0.05, -0.62, 0.22, 0.22, -0.03)],
                []),
}


def _volume(mechas, k, kw):
    return [(x0, y0, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, w * kw, c * k) for (x0, y0, x1, y1, w, c) in mechas]


def desenhar_estilo_cabelo(ctx, estilo, cab, u, sway, lw, pele, parte="frente"):
    calota, tras, franja = ESTILOS_CABELO[estilo]
    if SHONEN and estilo in ("espetado", "romano", "rabo"):
        tras = _volume(tras, 1.22 if estilo != "rabo" else 1.08, 1.12)
        franja = _volume(franja, 1.12, 1.08)
    s = sway
    cx, cy, rx, ry = calota
    if parte == "tras":
        for (x0, y0, x1, y1, w, c) in tras:
            forma(ctx, lambda: mecha(ctx, x0 * u, y0 * u, (x1 + s) * u, y1 * u, w * u, c * u), cab,
                  sombra=lambda: ctx.rectangle(-2 * u, (y0 + y1) / 2 * u, 4 * u, 2 * u), lw=lw)
        forma(ctx, lambda: elipse(ctx, cx * u, cy * u, rx * u, ry * u), cab,
              sombra=lambda: ctx.rectangle(-2 * u, (cy + ry * 0.35) * u, 4 * u, 2 * u), lw=lw)
        return
    # frente: topo da calota (acima da linha do cabelo) + franja
    linha = -0.30
    ctx.save()
    ctx.rectangle(-3 * u, -3 * u, 6 * u, (3 + linha) * u)
    ctx.clip()
    forma(ctx, lambda: elipse(ctx, cx * u, cy * u, rx * u, ry * u), cab,
          brilho=lambda: _anel_brilho(ctx, u, cx, cy, rx, ry), lw=lw)
    ctx.restore()
    if franja:
        ctx.save()
        ctx.new_path()
        for (x0, y0, x1, y1, w, c) in franja:
            mecha(ctx, x0 * u, (y0 + 0.06) * u, (x1 + s * 0.5) * u, (y1 + 0.07) * u, w * u * 1.1, c * u)
        ctx.set_source_rgba(*sombra_de(pele, 0.20)[:3], 0.8)
        ctx.fill()
        ctx.restore()
    for (x0, y0, x1, y1, w, c) in franja:
        forma(ctx, lambda: mecha(ctx, x0 * u, y0 * u, (x1 + s * 0.5) * u, y1 * u, w * u, c * u), cab,
              sombra=lambda: ctx.rectangle(-2 * u, (y1 - 0.10) * u, 4 * u, 1 * u),
              brilho=lambda: ctx.rectangle(-2 * u, (y0 + 0.08) * u, 4 * u, 0.05 * u), lw=lw * 0.9)


def _anel_brilho(ctx, u, cx, cy, rx, ry):
    """o 'anel de brilho' classico do cabelo de anime"""
    y = (cy - ry * 0.45) * u
    ctx.move_to((cx - rx * 0.85) * u, y + 0.05 * u)
    ctx.curve_to((cx - rx * 0.4) * u, y - 0.07 * u, (cx + rx * 0.4) * u, y - 0.07 * u, (cx + rx * 0.85) * u, y + 0.05 * u)
    ctx.line_to((cx + rx * 0.80) * u, y + 0.11 * u)
    ctx.curve_to((cx + rx * 0.4) * u, y + 0.01 * u, (cx - rx * 0.4) * u, y + 0.01 * u, (cx - rx * 0.80) * u, y + 0.11 * u)
    ctx.close_path()


def _mechas(ctx, pontos):
    ctx.move_to(*pontos[0])
    for i in range(1, len(pontos) - 1, 2):
        ctx.curve_to(pontos[i][0], pontos[i][1], pontos[i][0], pontos[i][1], pontos[i + 1][0], pontos[i + 1][1])
    ctx.close_path()


def desenhar_cabelo_frente(ctx, tipo, estilo, cab, u, sway, lw):
    s = sway * u
    if estilo in ESTILOS_CABELO and estilo not in ("longo",):
        desenhar_estilo_cabelo(ctx, estilo, cab, u, sway, lw, tipo["pele"], "frente")
    elif estilo == "calvo":
        pts = [(-0.58 * u, 0.20 * u), (-0.78 * u, -0.05 * u), (-0.62 * u, -0.30 * u), (-0.60 * u, -0.10 * u),
               (-0.42 * u, -0.05 * u), (-0.30 * u, 0.15 * u), (-0.40 * u, 0.25 * u), (-0.50 * u, 0.30 * u), (-0.58 * u, 0.20 * u)]
        forma(ctx, lambda: _mechas(ctx, pts), cab, lw=lw)
        # brilho na careca
        ctx.set_source_rgba(1, 1, 1, 0.35)
        elipse(ctx, 0.05 * u, -0.48 * u, 0.20 * u, 0.06 * u, -0.2)
        ctx.fill()
        if tipo.get("solideu"):
            def sol():
                ctx.move_to(-0.38 * u, -0.48 * u)
                ctx.curve_to(-0.30 * u, -0.78 * u, 0.25 * u, -0.80 * u, 0.32 * u, -0.52 * u)
                ctx.curve_to(0.1 * u, -0.58 * u, -0.2 * u, -0.56 * u, -0.38 * u, -0.48 * u)
            forma(ctx, sol, "#fbfbf6", sombra=lambda: ctx.rectangle(-0.5 * u, -0.6 * u, 0.3 * u, 0.3 * u), lw=lw)
    elif estilo in ("longo", "tranca"):
        desenhar_estilo_cabelo(ctx, "longo", cab, u, sway, lw, tipo["pele"], "frente")
        if estilo == "tranca":
            for k in range(4):
                kt = 0.74 if CHIBI else 1.0
                forma(ctx, lambda k=k: elipse(ctx, (-0.62 + sway * 0.5) * u, (0.55 + k * 0.22) * u * kt, 0.13 * u, 0.12 * u * kt), cab,
                      sombra=lambda k=k: elipse(ctx, -0.66 * u, (0.6 + k * 0.22) * u * kt, 0.1 * u, 0.06 * u), lw=lw * 0.8)
    elif estilo == "veu":
        def touca():
            ctx.move_to(-0.30 * u, 0.62 * u)
            ctx.curve_to(-0.62 * u, 0.2 * u, -0.62 * u, -0.70 * u, 0.0, -0.72 * u)
            ctx.curve_to(0.55 * u, -0.70 * u, 0.68 * u, -0.25 * u, 0.62 * u, -0.10 * u)
            ctx.curve_to(0.45 * u, -0.45 * u, 0.0, -0.48 * u, -0.10 * u, -0.40 * u)
            ctx.curve_to(-0.35 * u, -0.20 * u, -0.30 * u, 0.30 * u, -0.10 * u, 0.62 * u)
            ctx.close_path()
        forma(ctx, touca, "#f6f2ea", sombra=lambda: ctx.rectangle(-0.7 * u, -0.8 * u, 0.4 * u, 1.6 * u), lw=lw)
        def veu_frente():
            ctx.move_to(-0.20 * u, -0.80 * u)
            ctx.curve_to(0.40 * u, -0.86 * u, 0.80 * u, -0.50 * u, 0.70 * u, -0.30 * u)
            ctx.curve_to(0.40 * u, -0.58 * u, -0.20 * u, -0.60 * u, -0.60 * u, -0.30 * u)
            ctx.curve_to(-0.60 * u, -0.60 * u, -0.45 * u, -0.78 * u, -0.20 * u, -0.80 * u)
        forma(ctx, veu_frente, "#1f1b1d", lw=lw)
    elif estilo == "capuz":
        def capuz():
            ctx.move_to(-0.62 * u, 0.55 * u)
            ctx.curve_to(-0.75 * u, -0.30 * u, -0.45 * u, -0.86 * u, 0.10 * u, -0.86 * u)
            ctx.curve_to(0.55 * u, -0.84 * u, 0.80 * u, -0.45 * u, 0.70 * u, -0.25 * u)
            ctx.curve_to(0.50 * u, -0.55 * u, 0.10 * u, -0.62 * u, -0.20 * u, -0.45 * u)
            ctx.curve_to(-0.40 * u, -0.25 * u, -0.40 * u, 0.20 * u, -0.30 * u, 0.55 * u)
            ctx.close_path()
        cor = tipo.get("cor", "#ece3cf")
        forma(ctx, capuz, cor, sombra=lambda: ctx.rectangle(-0.8 * u, -1 * u, 0.5 * u, 2 * u),
              brilho=lambda: elipse(ctx, 0.2 * u, -0.78 * u, 0.3 * u, 0.06 * u), lw=lw)
        set_cor(ctx, tipo.get("borda", "#8a1f2e"))
        ctx.set_line_width(lw * 1.6)
        ctx.move_to(0.70 * u, -0.25 * u)
        ctx.curve_to(0.50 * u, -0.55 * u, 0.10 * u, -0.62 * u, -0.20 * u, -0.45 * u)
        ctx.stroke()
    # acessorios
    if tipo.get("louros"):
        for k in range(7):
            a = math.pi * (1.10 + k * 0.12)
            px, py = 0.62 * u * math.cos(a) + 0.05 * u, 0.60 * u * math.sin(a) - 0.10 * u
            forma(ctx, lambda px=px, py=py, a=a: elipse(ctx, px, py, 0.13 * u, 0.055 * u, a + 0.9), "#5c9a3c",
                  sombra=lambda px=px, py=py: elipse(ctx, px, py + 0.03 * u, 0.12 * u, 0.03 * u), lw=lw * 0.6)
        set_cor(ctx, "#e8c04a")
        elipse(ctx, 0.50 * u, -0.40 * u, 0.04 * u, 0.04 * u)
        ctx.fill()
    if tipo.get("touca"):
        def touca2():
            ctx.move_to(-0.65 * u, -0.10 * u)
            ctx.curve_to(-0.75 * u, -0.85 * u, 0.40 * u, -1.05 * u, 0.66 * u, -0.40 * u)
            ctx.curve_to(0.30 * u, -0.62 * u, -0.30 * u, -0.55 * u, -0.65 * u, -0.10 * u)
        forma(ctx, touca2, tipo["touca"], sombra=lambda: ctx.rectangle(-0.8 * u, -0.5 * u, 1.6 * u, 0.3 * u), lw=lw)
    ch = tipo.get("chapeu")
    if ch == "tricornio":
        def tri():
            ctx.move_to(-0.85 * u, -0.40 * u)
            ctx.curve_to(-0.60 * u, -0.55 * u, -0.50 * u, -1.05 * u, 0.05 * u, -1.00 * u)
            ctx.curve_to(0.50 * u, -1.00 * u, 0.55 * u, -0.60 * u, 0.85 * u, -0.48 * u)
            ctx.curve_to(0.40 * u, -0.40 * u, -0.40 * u, -0.30 * u, -0.85 * u, -0.40 * u)
        forma(ctx, tri, "#26211f", brilho=lambda: elipse(ctx, 0.0, -0.95 * u, 0.3 * u, 0.06 * u), cor_brilho="#4a403a", lw=lw)
        set_cor(ctx, "#c9a24a")
        ctx.set_line_width(lw)
        ctx.move_to(-0.80 * u, -0.42 * u)
        ctx.curve_to(-0.40 * u, -0.34 * u, 0.40 * u, -0.42 * u, 0.80 * u, -0.50 * u)
        ctx.stroke()
    elif ch == "ushanka":
        def ush():
            ctx.move_to(-0.70 * u, 0.20 * u)
            ctx.curve_to(-0.85 * u, -0.40 * u, -0.60 * u, -1.0 * u, 0.05 * u, -1.0 * u)
            ctx.curve_to(0.60 * u, -1.0 * u, 0.80 * u, -0.55 * u, 0.68 * u, -0.30 * u)
            ctx.line_to(-0.40 * u, -0.32 * u)
            ctx.line_to(-0.40 * u, 0.25 * u)
            ctx.close_path()
        forma(ctx, ush, "#5a4632", sombra=lambda: ctx.rectangle(-1 * u, -0.6 * u, 2 * u, 0.4 * u),
              brilho=lambda: elipse(ctx, 0.0, -0.92 * u, 0.3 * u, 0.06 * u), lw=lw)
        forma(ctx, lambda: (ctx.rectangle(-0.62 * u, -0.48 * u, 1.32 * u, 0.20 * u)), "#7a6248", lw=lw)


def _faixa_brilho(ctx, u, y):
    ctx.move_to(-0.6 * u, (y + 0.02) * u)
    ctx.curve_to(-0.2 * u, (y - 0.06) * u, 0.2 * u, (y - 0.06) * u, 0.55 * u, (y + 0.02) * u)
    ctx.line_to(0.55 * u, (y + 0.09) * u)
    ctx.curve_to(0.2 * u, (y + 0.02) * u, -0.2 * u, (y + 0.02) * u, -0.6 * u, (y + 0.10) * u)
    ctx.close_path()


# ------------------------------------------------------------------ corpo
def _seg(p, ang_graus, comp, f):
    a = math.radians(ang_graus)
    return (p[0] + f * math.sin(a) * comp, p[1] + math.cos(a) * comp)


def desenhar_personagem(ctx, ator, t):
    tipo = dict(TIPOS[ator["tipo_p"]])
    tipo.update(ator.get("visual", {}))
    E = ator.get("escala", 1.0)
    u = 64 * E
    lw = max(1.6, 3.0 * E)
    pose, x, exp, acao, ac = estado(ator, t)
    inc, cab_inc, om_t, co_t, om_f, co_f, mao_t, mao_f = pose
    f = ator.get("olha", 1)
    if ac.get("olha"):
        f = ac["olha"]
    chao = ator.get("chao", CHAO)
    sem = (hash(ator.get("id", "x")) & 0xffff)
    falas = ator.get("falas")
    abre = boca_falando(t, falas, sem)
    fala = abre > 0
    # gestos ao falar: braco da frente sobe e desce
    if fala and acao in ("parado", "falar"):
        om_f += 18 * math.sin(t * 3.1 + sem) + 10
        co_f += 20 * math.sin(t * 2.3 + sem * 0.5)
        cab_inc += 2.5 * math.sin(t * 4.0)
    if acao == "acenar":
        co_f += 28 * math.sin(t * 8.0 + sem)
    resp = math.sin(t * 1.7 + sem) * 0.012
    pulo = 0.0
    if acao == "comemorar":
        pulo = abs(math.sin(t * 6.0)) * 0.35 * u
    if acao == "chocado":
        dtc = t - ac["t"]
        pulo = max(0.0, math.sin(min(1, dtc / 0.35) * math.pi)) * 0.35 * u
    tremor = 0.0
    if acao in ("chocado", "bravo") or ac.get("tremer"):
        tremor = math.sin(t * 55) * 0.025 * u
    passo = 0.0
    andando = acao in ("andar", "correr") and ac["t"] <= t <= ac.get("ate", 1e9)
    if andando:
        passo = math.sin((t - ac["t"]) * (9.0 if acao == "andar" else 15.0))
        pulo += abs(passo) * 0.10 * u
    y_q = chao - 2.55 * PROP["perna"] * u - pulo
    y_om = y_q - 1.75 * PROP["tronco"] * u
    uh = u * 1.28 * PROP["cabeca"]                 # unidade da cabeca (cabecao no chibi)
    y_cab = y_om - (0.15 * u + 0.62 * uh if CHIBI else 0.18 * u + 0.66 * uh)
    roupa = tipo.get("roupa", "tunica")
    cor = tipo.get("cor", "#c9a46c")
    pele = tipo["pele"]
    longa = roupa in ("toga", "manto", "papal", "habito", "vestido", "camisola", "moderna_vestido")
    # sombra no chao
    ctx.save()
    ctx.translate(x, chao + 2)
    ctx.scale(1, 0.14)
    ctx.arc(0, 0, (1.05 if CHIBI else 0.95) * u, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.22)
    ctx.fill()
    ctx.save()
    ctx.translate(x + tremor, 0)
    # --- pernas
    ang_p = 26 * passo if andando else 0
    cor_perna = {"tunica": pele, "casaca": "#efe9dc", "sobretudo": "#2f3036", "moderno": cor}.get(roupa, pele)
    cor_pe = {"casaca": "#1e1a18", "sobretudo": "#1e1a18", "moderno": "#f4f4f4"}.get(roupa, "#7a4f2c")
    for lado, sinal in (("tras", -1), ("frente", 1)):
        a = ang_p * sinal
        quad = (sinal * -0.12 * u * f * 0, y_q)
        joel = _seg((0.12 * u * sinal * 0.4, y_q), a, 1.30 * PROP["perna"] * u, f)
        pe = _seg(joel, a - (12 if andando and sinal * passo > 0 else 0), 1.25 * PROP["perna"] * u, f)
        if not longa:
            pts_p = [(0.12 * u * sinal * 0.4, y_q), joel, (pe[0], chao - 0.12 * u)]
            cor_p = cor_perna if lado == "frente" else sombra_de(cor_perna, 0.12)
            if SHONEN:
                membro_afinado(ctx, pts_p, [0.44 * u, 0.32 * u], cor_p, lw)
            else:
                membro(ctx, pts_p, PROP["coxa"] * u, cor_p, lw)
        pe_y = min(chao - 0.08 * u * PROP["pe"], pe[1])
        forma(ctx, lambda pe=pe, pe_y=pe_y: elipse(ctx, pe[0] + f * 0.12 * u, pe_y, 0.24 * u * PROP["pe"], 0.10 * u * PROP["pe"]),
              cor_pe if lado == "frente" else sombra_de(cor_pe, 0.15), lw=lw * 0.8)
    # --- corpo (inclinado a partir do quadril)
    ctx.save()
    ctx.translate(0, y_q)
    ctx.rotate(math.radians(inc) * f)
    ctx.scale(1, 1 + resp)
    ctx.translate(0, -y_q)
    lo = 0.46 if CHIBI else 0.56 if SHONEN else 0.50
    ombro_t = (-f * lo * u, y_om + 0.12 * u)
    ombro_f = (f * lo * u, y_om + 0.12 * u)
    cor_manga = {"toga": pele, "tunica": pele, "casaca": cor, "sobretudo": cor, "papal": cor, "habito": cor,
                 "manto": cor, "vestido": "#f6f1e4", "camisola": cor, "moderno": cor, "moderna_vestido": pele}.get(roupa, cor)
    # braco de tras
    desenhar_braco(ctx, ombro_t, om_t, co_t, mao_t, f, u, lw, cor_manga, pele, tras=True, tipo=tipo, ator=ator, t=t)
    # tronco / roupa
    desenhar_roupa(ctx, roupa, tipo, f, u, lw, y_q, y_om, chao, pulo, t, sem, passo if andando else 0.0)
    # cabeca
    ctx.save()
    ctx.translate(f * 0.04 * u, y_cab + 0.04 * u)
    ctx.rotate(math.radians(cab_inc + 2 * math.sin(t * 0.9 + sem)) * f)
    ctx.scale(f, 1)
    desenhar_cabeca(ctx, tipo, uh, t, exp, abre, sem, olhar=ac.get("olhar", 0.0), lw=lw)
    ctx.restore()
    # braco da frente
    desenhar_braco(ctx, ombro_f, om_f, co_f, mao_f, f, u, lw, cor_manga, pele, tras=False, tipo=tipo, ator=ator, t=t)
    ctx.restore()
    ctx.restore()
    return x, y_cab


def desenhar_braco(ctx, ombro, ang_om, ang_co, mao, f, u, lw, cor_manga, pele, tras, tipo, ator, t):
    if mao == "cruzado":
        if tras:
            return
        y = ombro[1] + (0.62 if CHIBI else 0.85) * u
        def bracos():
            ctx.move_to(-0.55 * u, y - 0.12 * u)
            ctx.curve_to(-0.2 * u, y - 0.28 * u, 0.3 * u, y - 0.28 * u, 0.62 * u, y - 0.05 * u)
            ctx.curve_to(0.55 * u, y + 0.22 * u, -0.30 * u, y + 0.25 * u, -0.62 * u, y + 0.12 * u)
            ctx.close_path()
        forma(ctx, bracos, cor_manga, sombra=lambda: ctx.rectangle(-1 * u, y + 0.05 * u, 2 * u, 0.3 * u), lw=lw)
        for xx in (-0.45 * u, 0.50 * u):
            forma(ctx, lambda xx=xx: elipse(ctx, xx, y, 0.13 * u, 0.12 * u), pele, lw=lw * 0.8)
        return
    if mao == "junta":
        cot = _seg(ombro, ang_om, 1.05 * PROP["braco"] * u, f)
        maos = (f * (0.52 if CHIBI else 0.62) * u, ombro[1] + (0.40 if CHIBI else 0.55) * u)
        membro(ctx, [ombro, cot, maos], 0.26 * u, cor_manga if not tras else sombra_de(cor_manga, 0.15), lw)
        if not tras:
            def junta():
                ctx.move_to(maos[0] - 0.08 * u, maos[1] + 0.12 * u)
                ctx.curve_to(maos[0] - 0.10 * u, maos[1] - 0.20 * u, maos[0] + f * 0.10 * u, maos[1] - 0.38 * u,
                             maos[0] + f * 0.12 * u, maos[1] - 0.10 * u)
                ctx.curve_to(maos[0] + f * 0.12 * u, maos[1] + 0.08 * u, maos[0] + 0.05 * u, maos[1] + 0.16 * u,
                             maos[0] - 0.08 * u, maos[1] + 0.12 * u)
            forma(ctx, junta, pele, lw=lw * 0.8)
        return
    cot = _seg(ombro, ang_om, 0.86 * PROP["braco"] * u, f)
    pun = _seg(cot, ang_om + ang_co, 0.80 * PROP["braco"] * u, f)
    if SHONEN:
        membro_afinado(ctx, [ombro, cot, pun], [0.36 * u, 0.27 * u], cor_manga if not tras else sombra_de(cor_manga, 0.15), lw)
    else:
        membro(ctx, [ombro, cot, pun], 0.31 * u, cor_manga if not tras else sombra_de(cor_manga, 0.15), lw)
    # punho da manga / mao
    item = ator.get("segura") if not tras else ator.get("segura_tras")
    if item == "placa" and not tras:
        desenhar_placa_mao(ctx, pun, u, lw, t, ator.get("placa_texto", "DEVOLVAM\nNOSSOS\n11 DIAS!"))
    elif item and not tras:
        desenhar_item(ctx, item, pun, f, u, lw, t, ang_om + ang_co)
    desenhar_mao(ctx, pun, ang_om + ang_co, mao, f, u, pele if not tras else sombra_de(pele, 0.1), lw)


def desenhar_mao(ctx, p, ang, mao, f, u, pele, lw):
    a = math.radians(ang)
    dx, dy = f * math.sin(a), math.cos(a)
    cx, cy = p[0] + dx * 0.10 * u, p[1] + dy * 0.10 * u
    u = u * 1.25
    if mao == "punho":
        forma(ctx, lambda: elipse(ctx, cx, cy, 0.15 * u, 0.14 * u), pele, lw=lw * 0.8)
        return
    if mao == "aponta":
        forma(ctx, lambda: elipse(ctx, cx, cy, 0.14 * u, 0.13 * u), pele, lw=lw * 0.8)
        membro(ctx, [(cx, cy), (cx + dx * 0.30 * u, cy + dy * 0.30 * u)], 0.07 * u, pele, lw * 0.7)
        return
    def m():
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(-a * f)
        ctx.scale(f, 1)
        ctx.move_to(-0.13 * u, -0.06 * u)
        ctx.curve_to(-0.16 * u, 0.12 * u, -0.05 * u, 0.24 * u, 0.06 * u, 0.20 * u)
        ctx.curve_to(0.16 * u, 0.15 * u, 0.15 * u, -0.02 * u, 0.10 * u, -0.10 * u)
        ctx.line_to(0.20 * u, -0.12 * u)
        ctx.curve_to(0.22 * u, -0.18 * u, 0.12 * u, -0.20 * u, 0.04 * u, -0.12 * u)
        ctx.curve_to(-0.02 * u, -0.14 * u, -0.10 * u, -0.12 * u, -0.13 * u, -0.06 * u)
        ctx.restore()
    forma(ctx, m, pele, lw=lw * 0.8)


def desenhar_item(ctx, item, p, f, u, lw, t, ang):
    if item == "pergaminho":
        forma(ctx, lambda: (ctx.rectangle(p[0] - 0.10 * u, p[1] - 0.55 * u, 0.20 * u, 0.62 * u)), "#efe2bf",
              sombra=lambda: ctx.rectangle(p[0] + 0.02 * u, p[1] - 0.55 * u, 0.1 * u, 0.62 * u), lw=lw * 0.8)
        for yy in (p[1] - 0.58 * u, p[1] + 0.07 * u):
            forma(ctx, lambda yy=yy: elipse(ctx, p[0], yy, 0.16 * u, 0.06 * u), "#c9a86a", lw=lw * 0.7)
    elif item == "decreto":
        def doc():
            ctx.rectangle(p[0] + f * 0.05 * u - 0.30 * u, p[1] - 0.90 * u, 0.60 * u, 0.80 * u)
        forma(ctx, doc, "#f4ead0", sombra=lambda: ctx.rectangle(p[0] - 0.3 * u, p[1] - 0.25 * u, 0.6 * u, 0.15 * u), lw=lw * 0.8)
        ctx.set_source_rgba(*TINTA, 0.6)
        ctx.set_line_width(lw * 0.5)
        for k in range(5):
            yy = p[1] - 0.78 * u + k * 0.11 * u
            ctx.move_to(p[0] + f * 0.05 * u - 0.22 * u, yy)
            ctx.line_to(p[0] + f * 0.05 * u + 0.20 * u, yy)
        ctx.stroke()
        forma(ctx, lambda: elipse(ctx, p[0] + f * 0.05 * u + 0.12 * u, p[1] - 0.20 * u, 0.08 * u, 0.08 * u), "#b52626", lw=lw * 0.6)
    elif item == "astrolabio":
        cx, cy = p[0] + f * 0.25 * u, p[1] - 0.10 * u
        forma(ctx, lambda: (ctx.arc(cx, cy, 0.36 * u, 0, 2 * math.pi)), "#d6a43a",
              sombra=lambda: ctx.arc(cx + 0.1 * u, cy + 0.1 * u, 0.3 * u, 0, 2 * math.pi), lw=lw)
        ctx.set_source_rgba(*TINTA, 0.8)
        ctx.set_line_width(lw * 0.6)
        ctx.arc(cx, cy, 0.24 * u, 0, 2 * math.pi)
        ctx.stroke()
        rr = t * 0.6
        ctx.move_to(cx - math.cos(rr) * 0.34 * u, cy - math.sin(rr) * 0.34 * u)
        ctx.line_to(cx + math.cos(rr) * 0.34 * u, cy + math.sin(rr) * 0.34 * u)
        ctx.stroke()
    elif item == "placa":
        # placa de protesto acima da cabeca (segurada pelas duas maos)
        pass


def desenhar_placa_mao(ctx, p, u, lw, t, texto):
    """placa de protesto presa na mao (cabo descendo da placa ate a mao)"""
    bal = math.sin(t * 5.5) * 0.07
    ctx.save()
    ctx.translate(p[0], p[1] + 0.25 * u)
    ctx.rotate(bal)
    ex = 1.0 * u if CHIBI else 0.0               # cabo mais comprido no chibi: a placa fica acima do cabecao
    membro(ctx, [(0, 0), (0, -1.9 * u - ex)], 0.10 * u, "#8a5a32", lw * 0.8)
    ctx.translate(0, -ex)
    def placa():
        ctx.rectangle(-1.15 * u, -3.3 * u, 2.3 * u, 1.5 * u)
    forma(ctx, placa, "#f4ead0", sombra=lambda: ctx.rectangle(-1.15 * u, -1.95 * u, 2.3 * u, 0.15 * u), lw=lw)
    ctx.select_font_face("Montserrat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    linhas = texto.split("\n")
    tam = 0.36 * u
    ctx.set_font_size(tam)
    for i, l in enumerate(linhas):
        e = ctx.text_extents(l)
        ctx.move_to(-e[2] / 2 - e[0], -3.3 * u + 0.30 * u + (i + 0.75) * tam * 1.12)
        ctx.set_source_rgba(0.70, 0.15, 0.12, 1)
        ctx.show_text(l)
    ctx.restore()


def desenhar_roupa(ctx, roupa, tipo, f, u, lw, y_q, y_om, chao, pulo, t, sem, passo):
    cor = tipo.get("cor", "#c9a46c")
    sway = math.sin(t * 2.0 + sem) * 0.03 * u + passo * 0.10 * u
    larg_om, larg_q = (0.64 * u, 0.42 * u) if SHONEN else (0.56 * u, 0.44 * u)
    if tipo.get("mulher"):
        larg_om, larg_q = (0.50 * u, 0.40 * u) if SHONEN else (0.46 * u, 0.40 * u)
    if tipo.get("idoso"):
        y_om += 0.05 * u
    barra = chao - 0.12 * u
    def tronco():
        ctx.move_to(-larg_om, y_om + 0.10 * u)
        ctx.curve_to(-larg_om, y_om - 0.05 * u, larg_om, y_om - 0.05 * u, larg_om, y_om + 0.10 * u)
        ctx.line_to(larg_q, y_q + 0.10 * u)
        ctx.line_to(-larg_q, y_q + 0.10 * u)
        ctx.close_path()
    def saia(abre=0.16):
        ctx.move_to(-larg_q, y_q - 0.05 * u)
        ctx.line_to(larg_q, y_q - 0.05 * u)
        ctx.curve_to(larg_q + abre * u, (y_q + barra) / 2, larg_q + (abre + 0.06) * u + sway, barra - 0.2 * u,
                     larg_q + (abre + 0.10) * u + sway, barra)
        ctx.line_to(-larg_q - (abre + 0.08) * u + sway, barra)
        ctx.curve_to(-larg_q - abre * u + sway, barra - 0.2 * u, -larg_q - abre * u, (y_q + barra) / 2, -larg_q, y_q - 0.05 * u)
        ctx.close_path()
    sombra_lado = lambda: ctx.rectangle(-2 * u if f > 0 else -0.05 * u, y_om - u, 2 * u, 5 * u)
    def sombra_tras():
        bx = -f * 0.22 * u
        ctx.move_to(bx - f * 2 * u, y_om - u)
        ctx.line_to(bx, y_om - u)
        ctx.curve_to(bx - f * 0.10 * u, y_om + 0.8 * u, bx + f * 0.02 * u, y_q, bx - f * 0.12 * u, chao + u)
        ctx.line_to(bx - f * 2 * u, chao + u)
        ctx.close_path()
    if roupa in ("toga", "manto", "papal", "habito", "camisola", "vestido", "moderna_vestido"):
        cor_saia = {"vestido": cor, "manto": cor}.get(roupa, cor)
        forma(ctx, lambda: saia(0.16 if roupa != "vestido" else 0.30), cor_saia, sombra=sombra_tras, lw=lw)
        # pregas
        ctx.set_source_rgba(*sombra_de(cor_saia, 0.35)[:3], 0.8)
        ctx.set_line_width(lw * 0.7)
        for k in (-0.18, 0.05, 0.25):
            ctx.move_to(k * u, y_q + 0.4 * u)
            ctx.curve_to((k + 0.03) * u, y_q + 1.2 * u, (k - 0.02) * u + sway, barra - 0.6 * u, (k + 0.02) * u + sway, barra - 0.1 * u)
        ctx.stroke()
        forma(ctx, tronco, cor if roupa != "vestido" else cor, sombra=sombra_tras, lw=lw)
        if roupa == "vestido":
            def avental():
                ctx.move_to(-0.30 * u, y_q - 0.02 * u)
                ctx.line_to(0.30 * u, y_q - 0.02 * u)
                ctx.line_to(0.34 * u + sway, barra - 0.25 * u)
                ctx.line_to(-0.34 * u + sway, barra - 0.25 * u)
                ctx.close_path()
            forma(ctx, avental, tipo.get("avental", "#f6f1e4"), sombra=sombra_tras, lw=lw)
            forma(ctx, lambda: ctx.rectangle(-0.42 * u, y_om + 0.15 * u, 0.84 * u, 0.25 * u), "#f6f1e4", lw=lw * 0.8)
        if roupa == "toga":
            def faixa():
                ctx.move_to(-f * larg_om, y_om + 0.05 * u)
                ctx.line_to(-f * (larg_om - 0.30 * u), y_om - 0.02 * u)
                ctx.curve_to(f * 0.10 * u, y_om + 0.9 * u, f * 0.35 * u, y_q - 0.2 * u, f * (larg_q + 0.12 * u), y_q + 0.55 * u)
                ctx.line_to(f * (larg_q - 0.12 * u), y_q + 0.75 * u)
                ctx.curve_to(f * 0.05 * u, y_q + 0.1 * u, -f * 0.25 * u, y_om + 1.1 * u, -f * larg_om, y_om + 0.45 * u)
                ctx.close_path()
            forma(ctx, faixa, luz_de(cor, 0.25), sombra=lambda: ctx.rectangle(-2 * u, y_q - 0.4 * u, 4 * u, 1.4 * u), lw=lw)
            borda = tipo.get("borda")
            if borda:
                set_cor(ctx, borda)
                ctx.set_line_width(lw * 2.4)
                ctx.move_to(-f * (larg_om - 0.30 * u), y_om + 0.02 * u)
                ctx.curve_to(f * 0.10 * u, y_om + 0.9 * u, f * 0.35 * u, y_q - 0.2 * u, f * (larg_q + 0.10 * u), y_q + 0.55 * u)
                ctx.stroke()
        if roupa == "papal":
            def mozeta():
                ctx.move_to(-0.62 * u, y_om + 0.25 * u)
                ctx.curve_to(-0.62 * u, y_om - 0.10 * u, 0.62 * u, y_om - 0.10 * u, 0.62 * u, y_om + 0.25 * u)
                ctx.curve_to(0.60 * u, y_om + 0.70 * u, -0.60 * u, y_om + 0.72 * u, -0.62 * u, y_om + 0.25 * u)
            forma(ctx, mozeta, tipo.get("manto", "#b51c1f"), sombra=sombra_tras, lw=lw)
            set_cor(ctx, "#e6b84a")
            ctx.set_line_width(lw * 1.2)
            cx = f * 0.12 * u
            ctx.move_to(cx, y_om + 0.55 * u)
            ctx.line_to(cx, y_om + 0.95 * u)
            ctx.move_to(cx - 0.10 * u, y_om + 0.68 * u)
            ctx.line_to(cx + 0.10 * u, y_om + 0.68 * u)
            ctx.stroke()
        if roupa == "manto":
            def manto():
                ctx.move_to(-0.62 * u, y_om + 0.15 * u)
                ctx.curve_to(-0.62 * u, y_om - 0.10 * u, 0.62 * u, y_om - 0.10 * u, 0.62 * u, y_om + 0.15 * u)
                ctx.line_to(0.55 * u + sway, y_q + 0.9 * u)
                ctx.curve_to(0.2 * u, y_q + 1.0 * u, -0.2 * u, y_q + 1.0 * u, -0.55 * u + sway, y_q + 0.9 * u)
                ctx.close_path()
            forma(ctx, manto, tipo.get("manto", "#e7dcc2"), sombra=sombra_tras, lw=lw)
        if roupa == "habito":
            forma(ctx, lambda: (elipse(ctx, 0.0, y_om + 0.12 * u, 0.50 * u, 0.22 * u)), "#f6f2ea", lw=lw)
    elif roupa in ("tunica",):
        forma(ctx, lambda: saia(0.10), cor, sombra=sombra_tras, lw=lw) if False else None
        def tunica():
            ctx.move_to(-larg_om, y_om + 0.10 * u)
            ctx.curve_to(-larg_om, y_om - 0.05 * u, larg_om, y_om - 0.05 * u, larg_om, y_om + 0.10 * u)
            ctx.line_to(larg_q + 0.12 * u, y_q + 1.05 * u + sway * 0.3)
            ctx.line_to(-larg_q - 0.12 * u, y_q + 1.05 * u - sway * 0.3)
            ctx.close_path()
        forma(ctx, tunica, cor, sombra=sombra_tras, lw=lw)
        forma(ctx, lambda: ctx.rectangle(-larg_q - 0.02 * u, y_q - 0.15 * u, 2 * larg_q + 0.04 * u, 0.16 * u),
              tipo.get("cinto", "#6a4a28"), lw=lw * 0.8)
    elif roupa == "casaca":
        def casaca():
            ctx.move_to(-larg_om, y_om + 0.10 * u)
            ctx.curve_to(-larg_om, y_om - 0.05 * u, larg_om, y_om - 0.05 * u, larg_om, y_om + 0.10 * u)
            ctx.line_to(larg_q + 0.20 * u + sway * 0.4, y_q + 1.10 * u)
            ctx.line_to(-larg_q - 0.20 * u + sway * 0.4, y_q + 1.10 * u)
            ctx.close_path()
        forma(ctx, casaca, cor, sombra=sombra_tras, lw=lw)
        def colete():
            ctx.move_to(-0.20 * u, y_om + 0.05 * u)
            ctx.line_to(0.22 * u, y_om + 0.05 * u)
            ctx.line_to(0.26 * u, y_q + 0.30 * u)
            ctx.line_to(-0.24 * u, y_q + 0.30 * u)
            ctx.close_path()
        forma(ctx, colete, tipo.get("colete", "#e0cfa2"), sombra=lambda: ctx.rectangle(-0.3 * u, y_q, 0.6 * u, 0.4 * u), lw=lw * 0.8)
        set_cor(ctx, "#e8c04a")
        for k in range(4):
            elipse(ctx, 0.02 * u, y_om + 0.30 * u + k * 0.30 * u, 0.04 * u, 0.04 * u)
            ctx.fill()
        forma(ctx, lambda: (elipse(ctx, 0.0, y_om + 0.06 * u, 0.18 * u, 0.12 * u)), "#ffffff", lw=lw * 0.7)
    elif roupa == "sobretudo":
        def sob():
            ctx.move_to(-larg_om - 0.04 * u, y_om + 0.10 * u)
            ctx.curve_to(-larg_om, y_om - 0.08 * u, larg_om, y_om - 0.08 * u, larg_om + 0.04 * u, y_om + 0.10 * u)
            ctx.line_to(larg_q + 0.22 * u + sway * 0.3, y_q + 1.30 * u)
            ctx.line_to(-larg_q - 0.22 * u + sway * 0.3, y_q + 1.30 * u)
            ctx.close_path()
        forma(ctx, sob, cor, sombra=sombra_tras, lw=lw)
        set_cor(ctx, "#1f1f22")
        for k in range(4):
            elipse(ctx, f * 0.10 * u, y_om + 0.35 * u + k * 0.32 * u, 0.045 * u, 0.045 * u)
            ctx.fill()
        forma(ctx, lambda: ctx.rectangle(-0.46 * u, y_om - 0.02 * u, 0.92 * u, 0.22 * u), "#6a5a48", lw=lw * 0.8)
    elif roupa in ("moderno",):
        forma(ctx, tronco, cor, sombra=sombra_tras, lw=lw)
        forma(ctx, lambda: ctx.rectangle(-larg_q - 0.03 * u, y_q - 0.05 * u, 2 * larg_q + 0.06 * u, 0.9 * u), "#f2f2f2",
              sombra=sombra_tras, lw=lw)
    else:
        forma(ctx, tronco, cor, sombra=sombra_tras, lw=lw)


# ------------------------------------------------------------------ efeitos de anime
def linhas_foco(ctx, cx, cy, t, r_in=360, n=90, cor=(0.08, 0.06, 0.1), alfa=0.55, sem=3):
    """linhas de concentracao vindas das bordas da tela ate perto do centro"""
    rnd = random.Random(sem + int(t * 12))
    R = 1500
    ctx.set_source_rgba(cor[0], cor[1], cor[2], alfa)
    for k in range(n):
        a = (k / n) * 2 * math.pi + rnd.uniform(-0.03, 0.03)
        r0 = r_in * rnd.uniform(0.85, 1.35)
        larg = rnd.uniform(0.004, 0.016)
        ctx.move_to(cx + math.cos(a) * r0, cy + math.sin(a) * r0)
        ctx.line_to(cx + math.cos(a - larg) * R, cy + math.sin(a - larg) * R)
        ctx.line_to(cx + math.cos(a + larg) * R, cy + math.sin(a + larg) * R)
        ctx.close_path()
    ctx.fill()


def linhas_velocidade(ctx, t, direcao=1, n=60, alfa=0.5, cor=(1, 1, 1), sem=5):
    rnd = random.Random(sem + int(t * 20))
    ctx.set_source_rgba(cor[0], cor[1], cor[2], alfa)
    for k in range(n):
        y = rnd.uniform(0, H)
        L = rnd.uniform(200, 700)
        x0 = rnd.uniform(-300, W)
        ctx.rectangle(x0, y, L, rnd.uniform(1.5, 5))
    ctx.fill()


def fundo_drama(ctx, t, c1="#2a0f3a", c2="#ff5a3a", cx=960, cy=540, sem=1):
    g = cairo.RadialGradient(cx, cy, 50, cx, cy, 1300)
    g.add_color_stop_rgba(0, *rgb(c2))
    g.add_color_stop_rgba(1, *rgb(c1))
    ctx.set_source(g)
    ctx.paint()
    rnd = random.Random(sem)
    ctx.set_source_rgba(1, 1, 1, 0.10)
    for k in range(48):
        a = k / 48 * 2 * math.pi + t * 0.15
        w = 0.025 + 0.02 * rnd.random()
        ctx.move_to(cx, cy)
        ctx.line_to(cx + math.cos(a - w) * 2200, cy + math.sin(a - w) * 2200)
        ctx.line_to(cx + math.cos(a + w) * 2200, cy + math.sin(a + w) * 2200)
        ctx.close_path()
    ctx.fill()


def emote(ctx, tipo, x, y, s, t, t0=0.0):
    """! ? gota de suor, veia de raiva, brilhos, linhas de choque, zzz, coracao, nota musical"""
    k = suave((t - t0) / 0.18)
    esc = s * (0.6 + 0.4 * ease_back(min(1, (t - t0) / 0.25)))
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(esc, esc)
    if tipo == "!":
        forma(ctx, lambda: (ctx.move_to(-12, -70), ctx.line_to(12, -70), ctx.line_to(6, -10), ctx.line_to(-6, -10), ctx.close_path()),
              "#ffe14a", lw=4)
        forma(ctx, lambda: ctx.arc(0, 8, 9, 0, 2 * math.pi), "#ffe14a", lw=4)
    elif tipo == "?":
        ctx.set_line_width(14)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        def q():
            ctx.arc(0, -45, 24, math.pi * 1.1, math.pi * 2.25)
            ctx.line_to(0, -5)
        q()
        ctx.set_source_rgba(*TINTA, 1)
        ctx.set_line_width(22)
        ctx.stroke()
        q()
        ctx.set_source_rgba(0.55, 0.85, 1, 1)
        ctx.set_line_width(13)
        ctx.stroke()
        forma(ctx, lambda: ctx.arc(0, 22, 9, 0, 2 * math.pi), "#8fd8ff", lw=4)
    elif tipo == "suor":
        def gota():
            ctx.move_to(0, -40)
            ctx.curve_to(18, -10, 22, 12, 0, 18)
            ctx.curve_to(-22, 12, -18, -10, 0, -40)
        forma(ctx, gota, "#9fd8ff", brilho=lambda: elipse(ctx, -6, 0, 5, 9), cor_brilho="#ffffff", lw=4)
    elif tipo == "raiva":
        ctx.set_source_rgba(0.9, 0.15, 0.2, 1)
        ctx.set_line_width(9)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for a in range(4):
            ang = a * math.pi / 2 + math.pi / 4
            ctx.move_to(math.cos(ang) * 8, math.sin(ang) * 8)
            ctx.curve_to(math.cos(ang) * 30, math.sin(ang) * 30, math.cos(ang + 0.5) * 24, math.sin(ang + 0.5) * 24,
                         math.cos(ang + 0.2) * 34, math.sin(ang + 0.2) * 34)
        ctx.stroke()
    elif tipo == "brilho":
        for k2, (dx, dy, r) in enumerate(((0, 0, 26), (40, -30, 14), (-34, -40, 10))):
            pul = 1 + 0.25 * math.sin(t * 8 + k2)
            ctx.save()
            ctx.translate(dx, dy)
            ctx.scale(pul, pul)
            forma(ctx, lambda r=r: (ctx.move_to(0, -r), ctx.curve_to(r * 0.15, -r * 0.15, r * 0.15, -r * 0.15, r, 0),
                                     ctx.curve_to(r * 0.15, r * 0.15, r * 0.15, r * 0.15, 0, r),
                                     ctx.curve_to(-r * 0.15, r * 0.15, -r * 0.15, r * 0.15, -r, 0),
                                     ctx.curve_to(-r * 0.15, -r * 0.15, -r * 0.15, -r * 0.15, 0, -r)), "#fff6b0", lw=3)
            ctx.restore()
    elif tipo == "choque":
        ctx.set_source_rgba(0.35, 0.45, 0.85, 0.75)
        ctx.set_line_width(5)
        for k2 in range(6):
            xx = -60 + k2 * 24
            ctx.move_to(xx, -30)
            ctx.line_to(xx, 40 + (k2 % 2) * 20)
        ctx.stroke()
    elif tipo == "zzz":
        for k2 in range(3):
            fase = (t * 0.8 + k2 * 0.33) % 1.0
            ctx.save()
            ctx.translate(k2 * 26 + fase * 20, -fase * 90)
            ctx.scale(0.6 + k2 * 0.25, 0.6 + k2 * 0.25)
            ctx.set_source_rgba(1, 1, 1, 1 - fase)
            ctx.set_line_width(6)
            ctx.move_to(-14, -14)
            ctx.line_to(14, -14)
            ctx.line_to(-14, 14)
            ctx.line_to(14, 14)
            ctx.stroke()
            ctx.restore()
    elif tipo == "coracao":
        def cor_():
            ctx.move_to(0, 22)
            ctx.curve_to(-40, -6, -22, -40, 0, -20)
            ctx.curve_to(22, -40, 40, -6, 0, 22)
        forma(ctx, cor_, "#ff5a7a", lw=4)
    ctx.restore()


def sfx(ctx, texto, x, y, tam, t, t0, cor="#ffd23a", ang=-0.12, contorno="#1a0f20"):
    """onomatopeia de anime: entra crescendo com um tranco e treme um pouco"""
    k = (t - t0)
    if k < 0:
        return
    esc = ease_back(min(1.0, k / 0.22), 2.2)
    if esc <= 0.001:
        return
    trem = math.sin(t * 40) * 3 if k < 0.5 else 0
    ctx.save()
    ctx.translate(x + trem, y)
    ctx.rotate(ang)
    ctx.scale(esc, esc)
    ctx.select_font_face("Montserrat", cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(tam)
    ext = ctx.text_extents(texto)
    ctx.move_to(-ext[2] / 2 - ext[0], ext[3] / 2)
    ctx.text_path(texto)
    ctx.set_source_rgba(*rgb(contorno))
    ctx.set_line_width(tam * 0.16)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke_preserve()
    set_cor(ctx, cor)
    ctx.fill()
    ctx.restore()


def folha_personagens(caminho):
    """folha de teste com todo o elenco (curadoria interna)"""
    sup = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(sup)
    gradiente_v(ctx, 0, 0, W, H, [(0, "#bfe3ff"), (1, "#f4f9ff")])
    nomes = list(TIPOS)
    por_linha = 8
    for i, n in enumerate(nomes):
        lin, col = divmod(i, por_linha)
        a = {"id": n, "tipo_p": n, "x": 130 + col * 236, "chao": 500 + lin * 520, "escala": 0.82,
             "olha": 1 if col % 2 == 0 else -1, "acoes": [{"t": 0, "acao": ["parado", "falar", "apontar", "surpreso",
                                                                              "pensar", "malicia", "rezar", "decretar"][i % 8]}]}
        if n == "teresa":
            a["acoes"] = [{"t": 0, "acao": "rezar"}]
        desenhar_personagem(ctx, a, 1.37)
        ctx.select_font_face("Montserrat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(22)
        ctx.set_source_rgba(0.1, 0.1, 0.2, 1)
        ctx.move_to(a["x"] - 50, a["chao"] + 40)
        ctx.show_text(n)
    sup.write_to_png(caminho)


if __name__ == "__main__":
    folha_personagens("/home/claude/work/ano/folha_personagens.png")
    print("ok")
