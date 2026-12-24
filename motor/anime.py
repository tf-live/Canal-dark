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
PROP = ({"perna": 0.60, "tronco": 0.68, "cabeca": 1.62, "braco": 0.70, "coxa": 0.42, "pe": 1.2, "mao": 0.92} if CHIBI else
        {"perna": 0.74, "tronco": 0.80, "cabeca": 1.36, "braco": 0.84, "coxa": 0.42, "pe": 1.12, "mao": 1.0} if MEIO else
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


_TINTA_PERS = None       # enquanto desenha personagem: a linha puxa um pouco a cor da peca (traco mais limpo, menos "preto chapado")


def _cor_linha(cor):
    if not _TINTA_PERS:
        return (TINTA[0], TINTA[1], TINTA[2], 1.0)
    c = mix((TINTA[0], TINTA[1], TINTA[2], 1.0), sombra_de(cor, 0.62), _TINTA_PERS)
    return (c[0], c[1], c[2], 1.0)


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
        ctx.set_source_rgba(*_cor_linha(cor))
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
    "comemorar":   (-4,  -8,  -150, -10, 135,  30,   "punho",  "punho"),
    "decretar":    (-3,  -6,  10,  18,   112,  34,   "aberta", "aberta"),
    "acenar":      (0,   0,   10,  16,   88,   50,   "aberta", "aberta"),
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
def desenhar_cabeca(ctx, tipo, u, t, exp, abre, semente, olhar=0.0, lw=3.0, sway_extra=0.0, com_pescoco=True):
    """cabeca virada pra direita (x+ = frente). (0,0) = centro do cranio."""
    pele = tipo["pele"]
    cab = tipo.get("cabelo", "#2a2018")
    estilo = tipo.get("estilo", "romano")
    mulher = tipo.get("mulher")
    idoso = tipo.get("idoso")
    sway = math.sin(t * 1.9 + semente) * 0.022 + 0.012 * ruido(t, 0.9, semente + 61) + sway_extra
    sway = max(-0.16, min(0.16, sway))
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
        def capuz_tras():                              # capuz caindo macio nos ombros (sem "bloco" atras da cabeca)
            ctx.move_to(-0.05 * u, -0.78 * u)
            ctx.curve_to(-0.92 * u, -0.74 * u, -1.04 * u, 0.30 * u, -0.88 * u, 0.86 * u * kb)
            ctx.curve_to(-0.74 * u, 1.10 * u * kb, -0.30 * u, 1.16 * u * kb, 0.12 * u, 1.04 * u * kb)
            ctx.curve_to(0.44 * u, 0.80 * u * kb, 0.72 * u, -0.55 * u, -0.05 * u, -0.78 * u)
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
    if com_pescoco:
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
            ctx.curve_to(0.58 * u, 0.16 * u, 0.52 * u, 0.30 * u, 0.45 * u, 0.42 * u)
            ctx.curve_to(0.38 * u, 0.54 * u, 0.33 * u, 0.64 * u, 0.27 * u, 0.67 * u)
            ctx.curve_to(0.16 * u, 0.71 * u, -0.06 * u, 0.60 * u, -0.30 * u, 0.40 * u)
            ctx.close_path()
            return
        ctx.move_to(-0.30 * u, 0.42 * u)
        ctx.curve_to(-0.70 * u, 0.20 * u, -0.70 * u, -0.62 * u, -0.02 * u, -0.64 * u)
        ctx.curve_to(0.38 * u, -0.64 * u, 0.58 * u, -0.38 * u, 0.57 * u, -0.06 * u)
        ctx.curve_to(0.57 * u, 0.20 * u, 0.48 * u, 0.40 * u, queixo_x, queixo_y)
        ctx.curve_to(0.16 * u, 0.70 * u, -0.06 * u, 0.62 * u, -0.30 * u, 0.42 * u)
        ctx.close_path()
    def rosto_sombra():
        ctx.move_to(-0.80 * u, -0.7 * u)
        ctx.curve_to(-0.50 * u, -0.34 * u, -0.50 * u, 0.18 * u, -0.22 * u, 0.66 * u)
        ctx.line_to(-0.8 * u, 0.8 * u)
        ctx.close_path()
    forma(ctx, rosto, pele, sombra=rosto_sombra, cor_sombra=sombra_de(pele, 0.12), lw=lw)
    # orelha
    if estilo not in ("veu", "capuz", "longo", "tranca"):
        forma(ctx, lambda: elipse(ctx, -0.23 * u, 0.12 * u, 0.085 * u, 0.125 * u, -0.2), pele,
              sombra=lambda: elipse(ctx, -0.21 * u, 0.14 * u, 0.04 * u, 0.07 * u), lw=lw * 0.75)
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
    elif ch in ("palha", "safari"):
        cp = tipo.get("cor_chapeu", "#e3c27a" if ch == "palha" else "#c7ae7c")
        forma(ctx, lambda: elipse(ctx, 0.06 * u, -0.50 * u, 1.16 * u if ch == "palha" else 1.02 * u, 0.17 * u), cp,
              sombra=lambda: elipse(ctx, 0.06 * u, -0.43 * u, 1.2 * u, 0.12 * u), lw=lw)
        def copa():
            ctx.move_to(-0.60 * u, -0.54 * u)
            ctx.curve_to(-0.66 * u, -1.08 * u, 0.70 * u, -1.10 * u, 0.70 * u, -0.54 * u)
            ctx.close_path()
        forma(ctx, copa, cp, sombra=lambda: ctx.rectangle(0.25 * u, -1.3 * u, u, 1.0 * u),
              brilho=lambda: elipse(ctx, -0.15 * u, -0.92 * u, 0.25 * u, 0.06 * u), cor_brilho=luz_de(cp, 0.3), lw=lw)
        forma(ctx, lambda: ctx.rectangle(-0.62 * u, -0.70 * u, 1.34 * u, 0.12 * u), tipo.get("cor_fita", "#8a4a2a"), lw=lw * 0.7)
        if ch == "palha":
            ctx.set_source_rgba(0.55, 0.38, 0.16, 0.55)
            ctx.set_line_width(lw * 0.35)
            for k in range(6):
                xx = -0.45 * u + k * 0.2 * u
                ctx.move_to(xx, -0.58 * u)
                ctx.line_to(xx + 0.05 * u, -0.98 * u + abs(k - 2.5) * 0.04 * u)
            ctx.stroke()
    elif ch == "bone":
        cb = tipo.get("cor_chapeu", "#2f6fb0")
        def copa_b():
            ctx.move_to(-0.74 * u, -0.36 * u)
            ctx.curve_to(-0.80 * u, -1.04 * u, 0.60 * u, -1.12 * u, 0.72 * u, -0.42 * u)
            ctx.close_path()
        forma(ctx, copa_b, cb, sombra=lambda: ctx.rectangle(0.2 * u, -1.3 * u, u, 1.0 * u),
              brilho=lambda: elipse(ctx, -0.2 * u, -0.90 * u, 0.25 * u, 0.06 * u), cor_brilho=luz_de(cb, 0.3), lw=lw)
        def aba_b():
            ctx.move_to(0.36 * u, -0.48 * u)
            ctx.curve_to(0.80 * u, -0.56 * u, 1.12 * u, -0.48 * u, 1.14 * u, -0.37 * u)
            ctx.curve_to(0.95 * u, -0.30 * u, 0.60 * u, -0.33 * u, 0.36 * u, -0.38 * u)
            ctx.close_path()
        forma(ctx, aba_b, sombra_de(cb, 0.12), lw=lw)
        forma(ctx, lambda: elipse(ctx, -0.06 * u, -0.99 * u, 0.08 * u, 0.04 * u), sombra_de(cb, 0.25), lw=lw * 0.6)
    elif ch == "aba":
        cc = tipo.get("cor_chapeu", "#2a2226")
        forma(ctx, lambda: elipse(ctx, 0.02 * u, -0.56 * u, 1.24 * u, 0.19 * u), cc,
              brilho=lambda: elipse(ctx, -0.3 * u, -0.62 * u, 0.5 * u, 0.05 * u), cor_brilho="#4a4046", lw=lw)
        def copa_a():
            ctx.move_to(-0.56 * u, -0.62 * u)
            ctx.line_to(-0.46 * u, -1.30 * u)
            ctx.curve_to(-0.1 * u, -1.36 * u, 0.2 * u, -1.36 * u, 0.50 * u, -1.30 * u)
            ctx.line_to(0.62 * u, -0.62 * u)
            ctx.close_path()
        forma(ctx, copa_a, cc, sombra=lambda: ctx.rectangle(0.2 * u, -1.5 * u, u, 1.0 * u),
              brilho=lambda: ctx.rectangle(-0.35 * u, -1.25 * u, 0.12 * u, 0.5 * u), cor_brilho="#4a4046", lw=lw)
        forma(ctx, lambda: ctx.rectangle(-0.57 * u, -0.80 * u, 1.20 * u, 0.13 * u), tipo.get("cor_fita", "#8a6a3a"), lw=lw * 0.7)


def _faixa_brilho(ctx, u, y):
    ctx.move_to(-0.6 * u, (y + 0.02) * u)
    ctx.curve_to(-0.2 * u, (y - 0.06) * u, 0.2 * u, (y - 0.06) * u, 0.55 * u, (y + 0.02) * u)
    ctx.line_to(0.55 * u, (y + 0.09) * u)
    ctx.curve_to(0.2 * u, (y + 0.02) * u, -0.2 * u, (y + 0.02) * u, -0.6 * u, (y + 0.10) * u)
    ctx.close_path()


# ------------------------------------------------------------------ corpo: esqueleto articulado
# quadril -> cintura -> peito -> pescoco -> cabeca; ombro -> cotovelo -> punho -> mao (com dedos);
# quadril -> joelho -> tornozelo -> pe (cinematica inversa: o pe fica plantado e o joelho dobra sozinho).
# As poses mudam com mola, cada junta no seu tempo (o tronco puxa, o cotovelo e a mao vem atras), e por cima
# entram as camadas vivas: respiracao, troca do peso de uma perna pra outra, gestos no ritmo da fala (batida
# nas palavras fortes), boca pelo volume real da voz, cabelo e roupa balancando atrasados.
import zlib

LONGAS = ("toga", "manto", "papal", "habito", "vestido", "camisola", "moderna_vestido")
_LUZ = (0.38, -0.92)          # luz de cima e um pouco da frente (o x vira com o lado que o boneco olha)


def _seg(p, ang_graus, comp, f):
    a = math.radians(ang_graus)
    return (p[0] + f * math.sin(a) * comp, p[1] + math.cos(a) * comp)


def _hash01(i, s):
    x = (int(i) * 374761393 + int(s) * 668265263 + 1442695041) & 0xffffffff
    x = ((x ^ (x >> 13)) * 1274126177) & 0xffffffff
    x ^= x >> 16
    return (x & 0xffffff) / 16777216.0


def ruido(t, freq, s):
    """ruido suave em [-1, 1]: o movimento nunca repete igual (seno puro fica mecanico)"""
    x = t * freq
    i = math.floor(x)
    fr = x - i
    k = fr * fr * fr * (fr * (fr * 6 - 15) + 10)
    a, b = _hash01(i, s), _hash01(i + 1, s)
    return (a + (b - a) * k) * 2.0 - 1.0


def suave5(x):
    x = max(0.0, min(1.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)


def mola(s, zeta=0.65, wn=7.0):
    """resposta de mola amortecida: sai devagar, acelera, passa um pouquinho do ponto e assenta"""
    if s <= 0:
        return 0.0
    if s >= 2.4:
        return 1.0
    wd = wn * math.sqrt(max(1e-6, 1 - zeta * zeta))
    e = math.exp(-zeta * wn * s)
    return 1.0 - e * (math.cos(wd * s) + zeta * wn / wd * math.sin(wd * s))


def _curva(s, zeta, antecipa=0.0):
    """com antecipacao: antes de um gesto grande o membro recua um pouco (como gente de verdade)"""
    if antecipa > 0:
        pre = antecipa * math.sin(math.pi * s / 0.30) if 0 < s < 0.30 else 0.0
        return mola((s - 0.12) / 0.88, zeta) - pre
    return mola(s, zeta)


#            atraso  duracao  amortecimento
_JUNTAS = ((0.00, 0.62, 0.85),    # 0 inclinacao do tronco
           (0.02, 0.55, 0.75),    # 1 cabeca
           (0.05, 0.62, 0.70),    # 2 ombro de tras
           (0.11, 0.62, 0.62),    # 3 cotovelo de tras
           (0.03, 0.60, 0.70),    # 4 ombro da frente
           (0.09, 0.60, 0.60),    # 5 cotovelo da frente
           (0.15, 0.55, 0.50),    # 6 punho de tras
           (0.13, 0.55, 0.50),    # 7 punho da frente
           (0.00, 0.50, 0.75),    # 8 ombros (encolher / cair), em u
           (0.00, 0.45, 0.80))    # 9 agachar, em u

# punho (dobra da mao) de tras / da frente, ombros, agachar: o que a tabela de poses antiga nao tinha
_EXTRA = {
    "parado": (-8, -8, 0.0, 0.0), "falar": (-8, -24, 0.0, 0.0), "apontar": (-8, 0, 0.0, 0.0),
    "apontar_ceu": (-8, 0, 0.02, 0.0), "decretar": (-8, -32, 0.02, 0.0), "surpreso": (-28, -28, 0.05, 0.0),
    "chocado": (-30, -30, 0.07, 0.0), "pensar": (-10, 24, 0.0, 0.0), "comemorar": (0, 0, 0.04, 0.0),
    "duvida": (-38, -38, 0.07, 0.0), "bravo": (8, 8, 0.03, 0.02), "malicia": (18, 18, 0.01, 0.0),
    "rezar": (0, 0, 0.0, 0.0), "ler": (8, 8, 0.0, 0.0), "rir": (-10, -16, 0.02, 0.0), "cruzar": (0, 0, 0.0, 0.0),
    "placa": (0, 0, 0.03, 0.0), "acenar": (-8, -10, 0.02, 0.0), "triste": (-4, -4, -0.05, 0.02),
    "andar": (-8, -8, 0.0, 0.0), "correr": (0, 0, 0.0, 0.03),
}
_MAO_EXTRA = {"acenar": (None, "aceno")}

# quanto o peso troca de perna quando o boneco esta parado (0 = nada) e como ele gesticula falando
CALMAS = {"parado": 1.0, "falar": 1.0, "pensar": 0.8, "duvida": 0.8, "ler": 0.8, "cruzar": 1.0, "malicia": 0.7,
          "decretar": 0.5, "apontar": 0.6, "apontar_ceu": 0.5, "triste": 0.6, "rezar": 0.5, "acenar": 0.4,
          "surpreso": 0.3, "bravo": 0.3, "placa": 0.4, "rir": 0.3}
GESTO = {"parado": "livre", "falar": "fala", "decretar": "braco", "apontar": "braco", "apontar_ceu": "braco",
         "duvida": "ombros", "malicia": "maos", "bravo": "punho", "acenar": "nada", "comemorar": "nada",
         "correr": "nada", "andar": "nada"}


def _alvo(acao):
    p = _pose(acao)
    ex = _EXTRA.get(acao, (-6, -6, 0.0, 0.0))
    mt, mf = p[6], p[7]
    if acao in _MAO_EXTRA:
        a, b = _MAO_EXTRA[acao]
        mt, mf = a or mt, b or mf
    return [p[0], p[1], p[2], p[3], p[4], p[5], ex[0], ex[1], ex[2], ex[3]], mt, mf


def _linha(ator):
    """linha do tempo das acoes (inclui a volta para 'depois' quando a acao tem 'ate')"""
    segs = ator.get("_segs")
    if segs is None:
        acoes = sorted(ator.get("acoes") or [{"t": 0, "acao": "parado"}], key=lambda a: a["t"])
        segs = []
        for i, a in enumerate(acoes):
            prox = acoes[i + 1]["t"] if i + 1 < len(acoes) else 1e9
            segs.append((a["t"], a["acao"], a, False))
            if "ate" in a and a["ate"] < prox:
                segs.append((a["ate"], a.get("depois", "parado"), a, True))
        ator["_segs"] = segs
    return segs


def _misturar(de, para, dt):
    out = []
    for j, (atr, dur, z) in enumerate(_JUNTAS):
        dlt = para[j] - de[j]
        if dlt == 0:
            out.append(para[j])
            continue
        ant = 0.07 if (j in (0, 2, 4) and abs(dlt) > 45) else 0.0
        out.append(de[j] + dlt * _curva((dt - atr) / dur, z, ant))
    return out


def _k_mao(dt):
    return mola((dt - 0.13) / 0.55, 0.5)


def _pose_mista(ator, t):
    """pose de cada junta no instante t; se a acao muda no meio de uma transicao, parte de onde o corpo esta"""
    segs = _linha(ator)
    v, mt, mf = _alvo(segs[0][1])
    de = para = v
    maos_de = maos_para = (mt, mf)
    tc = -10.0
    atual, anterior = segs[0], None
    for sg in segs[1:]:
        if sg[0] > t:
            break
        dt = sg[0] - tc
        de = _misturar(de, para, dt)
        maos_de = maos_para if _k_mao(dt) >= 0.5 else maos_de
        para, mt, mf = _alvo(sg[1])
        maos_para = (mt, mf)
        tc = sg[0]
        anterior, atual = atual, sg
    dt = t - tc
    return _misturar(de, para, dt), (maos_para if _k_mao(dt) >= 0.5 else maos_de), atual, anterior, dt


def _caminhada(ator, t, u):
    """posicao x; durante andar/correr devolve tambem a distancia percorrida (a passada vem da distancia,
    entao o pe plantado nao escorrega no chao)"""
    acoes = sorted(ator.get("acoes") or [], key=lambda a: a["t"])
    x = ator.get("x", 960)
    for a in acoes:
        if a["acao"] in ("andar", "correr") and "para" in a:
            ini, fim = a["t"], a.get("ate", a["t"] + 2.0)
            x0, x1 = x, a["para"]
            if t >= fim:
                x = x1
                continue
            if t > ini:
                x = lerp(x0, x1, suave((t - ini) / max(0.01, fim - ini)))
                D = abs(x1 - x0)
                corre = a["acao"] == "correr"
                v_pico = 1.5 * D / max(0.01, fim - ini)
                S = (min(max(v_pico / 3.6, 1.0 * u), 3.2 * u) if corre else min(max(v_pico / 2.5, 0.6 * u), 1.45 * u))
                return x, {"d": abs(x - x0), "D": D, "S": S, "dir": 1 if x1 >= x0 else -1, "corre": corre}
            break
        elif a["acao"] == "pular_para" and t >= a["t"]:
            x = a["para"]
    return x, None


def _marcha(cam, u):
    """ciclo de passada: apoio (pe plantado), impulso (calcanhar sobe), balanco (pe passa por baixo e desce)"""
    d, D, S, corre = cam["d"], cam["D"], cam["S"], cam["corre"]
    phi = d / (2 * S)
    g = suave(min(1.0, d / (0.6 * S), (D - d) / (0.6 * S)))
    est = 0.38 if corre else 0.60
    h = (0.30 if corre else 0.10 if cam.get("longa") else 0.15) * u
    pes = []
    for off in (0.5, 0.0):                         # pe de tras, pe da frente
        c = phi + off
        fr = c - math.floor(c)
        if fr < est:
            rel = est * S - fr * 2 * S
            lift = 0.0
            rot = -8 * (1 - suave(fr / (0.25 * est))) + 24 * suave((fr - 0.55 * est) / (0.45 * est))
        else:
            q = (fr - est) / (1 - est)
            rel = est * S + 2 * S * suave(q) - fr * 2 * S
            lift = h * math.sin(math.pi * q)
            rot = lerp(24, -8, suave(q))
        pes.append((rel, lift, rot))
    if corre:
        bob = 0.10 * u * math.cos(4 * math.pi * (phi - est / 2))
    else:
        bob = 0.045 * u * math.cos(4 * math.pi * phi)
    sA = math.cos(2 * math.pi * (phi - math.floor(phi)))
    return pes, bob * g, g, sA


def _peso(t, s):
    """o peso do corpo passa de uma perna pra outra de tempos em tempos (e fica um tempo em cada)"""
    per = 4.4
    y = t / per + _hash01(3, s)
    i = math.floor(y)
    fr = y - i

    def val(k):
        return (0.45 + 0.55 * _hash01(k, s + 7)) * (1 if k % 2 else -1)
    return val(i - 1) + (val(i) - val(i - 1)) * suave5(fr / 0.32)


# ------------------------------------------------------------------ fala: boca pela voz e gestos no ritmo
_ENV = None
_ENV_FPS = 100.0


def carregar_envelope(caminho):
    global _ENV
    try:
        _ENV = np.load(caminho).astype(np.float32)
    except Exception:
        _ENV = None


def _boca(ator, t, sem):
    falas = ator.get("falas")
    if not falas:
        return 0.0
    if not any(a - 0.05 <= t <= b + 0.08 for a, b in falas):
        return 0.0
    if _ENV is not None and "_t0" in ator:
        i = (t + ator["_t0"]) * _ENV_FPS
        i0 = int(i)
        if 0 <= i0 < len(_ENV) - 1:
            fr = i - i0
            v = float(_ENV[i0] * (1 - fr) + _ENV[i0 + 1] * fr)
            return v if v > 0.10 else 0.0
        return 0.0
    return boca_falando(t, falas, sem)


def _energia_fala(t, falas):
    e = 0.0
    for a, b in falas or ():
        if a - 0.4 <= t <= b + 1.0:
            e = max(e, min(suave((t - a + 0.22) / 0.38), 1.0 - suave((t - b - 0.12) / 0.6)))
    return e


def _duas_maos(ator, t):
    """frases longas: a outra mao entra no gesto de vez em quando"""
    v = 0.0
    for a, b in ator.get("falas") or ():
        if b - a > 2.2 and a + 0.6 <= t <= b + 0.5:
            v = max(v, 0.5 + 0.5 * ruido(t, 0.25, int(a * 10) + 5))
    return max(0.0, min(1.0, (v - 0.35) / 0.4))


def _batidas(ator, t):
    """batida do gesto: a mao desce rapido na palavra forte e volta devagar"""
    bt = ator.get("_bt")
    if bt is None:
        bt = []
        pal = ator.get("_pal")
        if pal:
            ult = -9.0
            for w, a, b in pal:
                n = sum(ch.isalpha() for ch in w)
                if n >= 4 and a - ult >= 0.36:
                    bt.append((a, 1.0 if n >= 7 else 0.72))
                    ult = a
        else:
            for a, b in ator.get("falas") or ():
                k = a + 0.12
                while k < b - 0.15:
                    bt.append((k, 0.8))
                    k += 0.58
        ator["_bt"] = bt
    v = 0.0
    for tb, amp in bt:
        tau = t - tb + 0.10
        if 0.0 < tau < 0.9:
            x = tau / 0.12
            v = max(v, amp * x * math.exp(1.0 - x))
    return v


_PULO = (0.14, 0.198, 0.30, 0.188, 0.16)          # agacha, impulso, voo, aterrissagem, levanta (s)


def _pulo(dt):
    """altura do quadril no pulo (em u, positivo = pra baixo) com velocidade continua entre as fases"""
    T = sum(_PULO)
    s = dt % T
    a, b, v, c, e = _PULO
    v0 = 4 * 0.28 / v                              # velocidade de saida (apice 0,28u acima do ponto de saida)
    if s < a:
        y = 0.17 * suave(s / a)
    elif s < a + b:
        q = s - a
        y = 0.17 - 0.5 * (v0 / b) * q * q              # acelera ate v0
    elif s < a + b + v:
        q = s - a - b
        y = -0.20 - v0 * q + 0.5 * (2 * v0 / v) * q * q  # parabola
    elif s < a + b + v + c:
        q = s - a - b - v
        y = -0.20 + v0 * q - 0.5 * (v0 / c) * q * q      # freia ate parar embaixo
    else:
        y = 0.15 * (1 - suave((s - a - b - v - c) / e))
    return y, s / T


def _dinamica(acao, dt, t, sem):
    """movimento proprio de cada acao (pulo de comemoracao, susto, risada, aceno...) somado a pose"""
    d = {}
    if acao == "comemorar":
        dy, c = _pulo(dt)
        no_ar = max(0.0, -dy - 0.05)
        d["dy"] = dy
        d["pe_lift"] = no_ar * 0.65
        d["pe_rot"] = 18 * suave((0.10 - dy) / 0.25)
        d["lean"] = 7 * max(0.0, dy) / 0.17 - 4 * max(0.0, -dy) / 0.48
        d["cab"] = -6 * max(0.0, -dy) / 0.48
        pump = math.sin(2 * math.pi * c - 0.9)
        d["om_t"], d["om_f"] = -8 * pump, 8 * pump
    elif acao == "chocado":
        hop = math.sin(math.pi * dt / 0.40) if dt < 0.40 else 0.0
        d["dy"] = -0.26 * hop
        d["pe_lift"] = 0.14 * hop
        d["pe_rot"] = 10 * hop
        d["lean"] = -7 * hop
        if dt > 0.35:
            d["tremor"] = 0.010 * math.sin(t * 46) * min(1.0, (dt - 0.35) / 0.3)
        d["sh"] = 0.03
    elif acao == "surpreso":
        hop = math.sin(math.pi * dt / 0.30) if dt < 0.30 else 0.0
        d["dy"] = -0.07 * hop
        d["pe_lift"] = 0.03 * hop
        d["lean"] = -4 * hop
        d["cab"] = -3 * hop
    elif acao == "bravo":
        pisa = math.sin(math.pi * dt / 0.24) if dt < 0.24 else 0.0
        d["dy"] = 0.07 * pisa
        d["co_f"] = 5 * math.sin(t * 15 + sem)
        d["co_t"] = 4 * math.sin(t * 15 + sem + 1.3)
        d["tremor"] = 0.006 * math.sin(t * 40)
    elif acao == "rir":
        b = abs(math.sin(t * 8.6))
        d["dy"] = 0.022 * b
        d["sh"] = 0.03 * b
        d["cab"] = -4 + 3 * math.sin(t * 8.6)
        d["lean"] = -3 + 1.5 * b
    elif acao == "triste":
        d["cab"] = 2 * ruido(t, 0.25, sem + 33)
    elif acao == "pensar":
        d["cab"] = 3 * ruido(t, 0.3, sem + 31)
        d["co_f"] = 4 * ruido(t, 0.5, sem + 32)
    elif acao == "duvida":
        d["sh"] = 0.02 * ruido(t, 0.6, sem + 34)
    elif acao == "acenar":
        w = 2 * math.pi * 1.7 * dt
        amp = min(1.0, dt / 0.35)
        d["co_f"] = 14 * math.sin(w) * amp
        d["pu_f"] = 20 * math.sin(w - 1.1) * amp
        d["om_f"] = 3 * math.sin(w + 0.5) * amp
    elif acao == "malicia":
        w = t * 7.2
        d["co_t"] = 7 * math.sin(w)
        d["co_f"] = 7 * math.sin(w + math.pi)
        d["sh"] = 0.015 * math.sin(w)
    elif acao == "placa":
        d["dy"] = 0.015 * math.sin(t * 5.5)
        d["om_t"] = d["om_f"] = 2.5 * math.sin(t * 5.5 + 0.5)
    elif acao == "ler":
        d["cab"] = 2.0 * ruido(t, 0.6, sem + 41)
    elif acao in ("decretar", "apontar", "apontar_ceu"):
        d["om_f"] = 1.5 * ruido(t, 0.5, sem + 42)
    return d


def _aplicar_gesto(modo, G, bat, t, sem, b, mt, mf, mao_acao, ator):
    """gesto de fala por cima da pose. b = [om_t, co_t, pu_t, om_f, co_f, pu_f, ombros, cabeca, tronco]"""
    if modo == "nada":
        return b, mf
    om_t, co_t, pu_t, om_f, co_f, pu_f, sh, cab, inc = b
    segura = ator.get("segura")
    if modo == "livre" and mao_acao == "aberta":
        om_f = lerp(om_f, 30 + 8 * ruido(t, 0.35, sem + 21), G)
        co_f = lerp(co_f, 74 + 12 * ruido(t, 0.45, sem + 22), G)
        pu_f = lerp(pu_f, -26, G)
        om_f += 7 * bat
        co_f -= 22 * bat
        pu_f += 16 * bat
        if G > 0.5 and not segura and mf == "aberta":
            mf = "palma"
        G2 = G * _duas_maos(ator, t)
        if G2 > 0 and mt == "aberta":
            om_t = lerp(om_t, 20 + 6 * ruido(t, 0.3, sem + 23), G2)
            co_t = lerp(co_t, 56 + 10 * ruido(t, 0.4, sem + 24), G2)
            co_t -= 10 * bat * G2
    elif modo == "fala":
        om_f += 5 * ruido(t, 0.35, sem + 25) * G + 7 * bat
        co_f += 10 * ruido(t, 0.45, sem + 26) * G - 22 * bat
        pu_f += 16 * bat
        co_t -= 6 * bat
        if mf == "aberta" and not segura:
            mf = "palma"
    elif modo == "braco":
        om_f += 4 * bat
        co_f -= 6 * bat
        pu_f += 6 * bat
    elif modo == "ombros":
        sh += 0.035 * bat
        co_t -= 6 * bat
        co_f -= 6 * bat
    elif modo == "maos":
        co_t -= 6 * bat
        co_f -= 6 * bat
    elif modo == "punho":
        co_f -= 14 * bat
    cab += 3.6 * bat
    inc += 1.2 * bat
    return [om_t, co_t, pu_t, om_f, co_f, pu_f, sh, cab, inc], mf


def _olhar_vivo(t, s):
    """olhos param num ponto e pulam rapido pro proximo (como olho de gente), de leve"""
    y = t / 1.35 + _hash01(9, s)
    i = math.floor(y)
    fr = (y - i) * 1.35
    a = (_hash01(i - 1, s + 19) * 2 - 1) * 0.10
    b = (_hash01(i, s + 19) * 2 - 1) * 0.10
    return a + (b - a) * suave(fr / 0.07)


def _grav(om):
    """braco solto (pendurado) fica a prumo mesmo com o tronco inclinado"""
    return max(0.0, min(1.0, (30 - om) / 12)) * max(0.0, min(1.0, (om + 45) / 25))


def estado_rig(ator, t):
    """tudo o que o boneco faz no instante t: pose misturada + camadas vivas + caminhada + pes no chao"""
    E = ator.get("escala", 1.0)
    u = 64 * E
    sem = ator.get("_sem")
    if sem is None:
        sem = zlib.crc32(str(ator.get("id", "x")).encode()) & 0xffff
        ator["_sem"] = sem
    vec, (mt, mf), sg, ant, dts = _pose_mista(ator, t)
    inc, cab, om_t, co_t, om_f, co_f, pu_t, pu_f, sh, ag = vec
    t_ac, acao, ac, depois = sg
    g_om_t, g_om_f = _grav(om_t), _grav(om_f)        # braco solto da pose (antes das camadas) acompanha a gravidade
    dta = t - t_ac                                     # tempo desde que a acao comecou (ritmo do movimento proprio)
    f = ac.get("olha") or ator.get("olha", 1)
    if depois:
        exp = ac.get("exp_depois") or ator.get("exp") or "normal"
    else:
        exp = ac.get("exp") or ator.get("exp") or EXPRESSAO_PADRAO.get(acao, "normal")
    x, cam = _caminhada(ator, t, u)
    if cam is not None and not cam["corre"] and ator.get("visual", {}).get("roupa", TIPOS[ator["tipo_p"]].get("roupa")) in LONGAS:
        cam = dict(cam, S=min(cam["S"], 0.95 * u), longa=True)
    if cam is None and acao in ("andar", "correr"):
        acao_corpo = "parado"
    else:
        acao_corpo = acao
    chao = ator.get("chao", CHAO)
    pdx = pdy = prot = tilt = 0.0
    # respiracao (peito sobe, ombros sobem, cabeca levanta de leve)
    br = math.sin(2 * math.pi * t / (4.6 if acao == "triste" else 3.7) + sem * 0.37)
    resp = 0.011 * br
    sh += 0.012 * br
    cab += -0.6 * br
    # nunca congelado: cabeca e tronco com micro-movimento
    cab += 1.5 * ruido(t, 0.32, sem + 11) + 0.6 * ruido(t, 1.15, sem + 12)
    inc += 0.7 * ruido(t, 0.22, sem + 13)
    om_t += 1.8 * ruido(t, 0.45, sem + 14)
    om_f += 1.8 * ruido(t, 0.40, sem + 15)
    co_t += 2.5 * ruido(t, 0.50, sem + 16)
    co_f += 2.5 * ruido(t, 0.55, sem + 17)
    # quanto da acao nova ja entrou (pra camadas que dependem da acao nao darem pulo na troca)
    acao_ant = None
    kmod = 1.0
    if ant is not None:
        acao_ant = ant[1] if not (ant[1] in ("andar", "correr") and cam is None) else "parado"
        kmod = max(0.0, min(1.0, mola((dts - 0.03) / 0.60, 0.7)))
    # troca de peso entre as pernas (quadril vai pro lado da perna de apoio, ombros inclinam ao contrario)
    calma = CALMAS.get(acao_corpo, 0.0)
    if acao_ant is not None:
        calma = CALMAS.get(acao_ant, 0.0) + (calma - CALMAS.get(acao_ant, 0.0)) * kmod
    pes_rel, sA, g_m, bob = None, 0.0, 0.0, 0.0
    if cam is not None:
        pes_rel, bob, g_m, sA = _marcha(cam, u)
    w = _peso(t, sem) * calma * (1.0 - g_m)
    pdx += 0.055 * u * w
    prot += -2.4 * w
    tilt += 1.8 * w
    cab += -0.8 * w
    pdy += 0.012 * u * abs(w)
    # movimento proprio da acao (e o da acao anterior sumindo aos poucos, sem corte seco)
    k_in = suave(dta / 0.18)
    dn = {kk: vv * k_in for kk, vv in _dinamica(acao_corpo, dta, t, sem).items()}
    if ant is not None and dts < 0.4:
        k = (1.0 - suave(dts / 0.35)) * suave((t - ant[0]) / 0.18)
        for kk, vv in _dinamica(acao_ant, t - ant[0], t, sem).items():
            dn[kk] = dn.get(kk, 0.0) + vv * k
    pdy += dn.get("dy", 0.0) * u + ag * u
    inc += dn.get("lean", 0.0)
    cab += dn.get("cab", 0.0)
    om_t += dn.get("om_t", 0.0)
    om_f += dn.get("om_f", 0.0)
    co_t += dn.get("co_t", 0.0)
    co_f += dn.get("co_f", 0.0)
    pu_t += dn.get("pu_t", 0.0)
    pu_f += dn.get("pu_f", 0.0)
    sh += dn.get("sh", 0.0)
    tremor = dn.get("tremor", 0.0) * u
    if ac.get("tremer"):
        tremor += 0.012 * u * math.sin(t * 46)
    lift_pe = dn.get("pe_lift", 0.0) * u
    rot_pe = dn.get("pe_rot", 0.0)
    # fala: boca no volume da voz; gesto com batida nas palavras fortes e cabeca acompanhando
    falas = ator.get("falas") or ()
    abre = _boca(ator, t, sem)
    G = _energia_fala(t, falas)
    if G > 0:
        bat = _batidas(ator, t) * G
        base = [om_t, co_t, pu_t, om_f, co_f, pu_f, sh, cab, inc]
        mao_atual = _alvo(acao_corpo)[2]
        novo, mf_n = _aplicar_gesto(GESTO.get(acao_corpo, "cabeca"), G, bat, t, sem, base, mt, mf, mao_atual, ator)
        if kmod < 1.0 and ant is not None:
            velho, mf_v = _aplicar_gesto(GESTO.get(acao_ant, "cabeca"), G, bat, t, sem, base, mt, mf, _alvo(acao_ant)[2], ator)
            novo = [v + (n - v) * kmod for v, n in zip(velho, novo)]
            if kmod < 0.5:
                mf_n = mf_v
        om_t, co_t, pu_t, om_f, co_f, pu_f, sh, cab, inc = novo
        mf = mf_n
    # caminhada / corrida: bracos balancam ao contrario das pernas, corpo sobe e desce
    if cam is not None:
        pdy += bob
        lean_m = (6 if cam["corre"] else 4) * g_m
        inc += lean_m
        cab -= 0.5 * lean_m
        amp = 40 if cam["corre"] else 24
        om_f += -amp * g_m * sA
        om_t += amp * g_m * sA
        if cam["corre"]:
            co_f = lerp(co_f, 100, g_m)
            co_t = lerp(co_t, 100, g_m)
        else:
            co_f += 10 * g_m * max(0.0, -sA)
            co_t += 10 * g_m * max(0.0, sA)
    om_t -= inc * g_om_t * (1.0 - g_m)
    om_f -= inc * g_om_f * (1.0 - g_m)
    # pes no chao (tornozelo); o pe livre levanta o calcanhar e fica um pouco a frente
    s_pe = PROP["pe"]
    base_y = chao - 0.075 * u * s_pe
    st_x = (x - f * 0.09 * u, x + f * 0.13 * u)
    pes = []
    livre = 0 if w * f > 0 else 1
    for k in (0, 1):
        ax, ay, r = st_x[k], base_y, 0.0
        if k == livre:
            ax += f * 0.03 * u * abs(w)
            r = 12 * abs(w)
        if pes_rel is not None:
            rel, lift, rg = pes_rel[k]
            gx = x + cam["dir"] * rel + (-1 if k == 0 else 1) * f * 0.03 * u
            ax = lerp(ax, gx, g_m)
            ay = base_y - lift * g_m
            r = lerp(r, rg, g_m)
        ay -= lift_pe
        r += rot_pe
        if r > 0:                                     # calcanhar sobe girando na ponta do pe
            ay -= 0.20 * u * s_pe * math.sin(math.radians(r))
        pes.append((ax, ay, r))
    return {"u": u, "f": f, "x": x, "pdx": pdx, "pdy": pdy, "prot": prot, "lean": inc, "tilt": tilt, "resp": resp,
            "sh": sh, "cab": cab, "braco_t": (om_t, co_t, pu_t, mt), "braco_f": (om_f, co_f, pu_f, mf), "pes": pes,
            "exp": exp, "abre": abre, "olhar": ac.get("olhar", 0.0) + _olhar_vivo(t, sem), "acao": acao, "tremor": tremor, "sA": sA,
            "g": g_m, "sem": sem}


# ------------------------------------------------------------------ desenho dos membros
def _caminho_suave(ctx, pts, inicio=True):
    """curva suave passando pelos pontos (Catmull-Rom)"""
    if inicio:
        ctx.move_to(*pts[0])
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else pts[i + 1]
        ctx.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                     p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])


_S6 = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)


def _capsula(ctx, a, b, w0, w1, bojo=0.0, pos=0.35):
    """membro organico: grosso na raiz, musculo (bojo) e afinando ate a junta, pontas redondas"""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    r0, r1 = w0 / 2, w1 / 2
    ctx.new_sub_path()
    if L < 1e-3:
        ctx.arc(ax, ay, max(r0, r1), 0, 2 * math.pi)
        ctx.close_path()
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    rm = (r0 + r1) / 2
    rs = [r0 + (r1 - r0) * s + bojo * rm * math.exp(-((s - pos) / 0.27) ** 2) for s in _S6]
    esq = [(ax + ux * L * s + nx * r, ay + uy * L * s + ny * r) for s, r in zip(_S6, rs)]
    dirt = [(ax + ux * L * s - nx * r, ay + uy * L * s - ny * r) for s, r in zip(_S6, rs)][::-1]
    ang = math.atan2(uy, ux)
    _caminho_suave(ctx, esq)
    ctx.arc_negative(bx, by, rs[-1], ang + math.pi / 2, ang - math.pi / 2)
    _caminho_suave(ctx, dirt, inicio=False)
    ctx.arc_negative(ax, ay, rs[0], ang - math.pi / 2, ang - 1.5 * math.pi)
    ctx.close_path()


def _membros(ctx, segs, cor, lw, f=1, sombra=0.20):
    """varios segmentos como uma peca so: contorno por fora (sem risco nas juntas) e sombra de celula"""
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*_cor_linha(cor))
    ctx.set_line_width(lw * 2)
    for sg in segs:
        ctx.new_path()
        _capsula(ctx, *sg)
        ctx.stroke()
    cs = sombra_de(cor, sombra) if sombra else None
    lx, ly = _LUZ[0] * f, _LUZ[1]
    for (a, b, w0, w1, bojo, pos) in segs:
        ctx.new_path()
        _capsula(ctx, a, b, w0, w1, bojo, pos)
        set_cor(ctx, cor)
        if not cs:
            ctx.fill()
            continue
        ctx.fill_preserve()
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        if L < 1.0:
            ctx.new_path()
            continue
        ctx.save()
        ctx.clip()
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        if nx * lx + ny * ly > 0:
            nx, ny = -nx, -ny                         # n aponta pro lado da sombra
        r = max(w0, w1) / 2
        o = r * 0.28
        p0 = (a[0] - ux * r * 2 + nx * o, a[1] - uy * r * 2 + ny * o)
        p1 = (b[0] + ux * r * 2 + nx * o, b[1] + uy * r * 2 + ny * o)
        ctx.new_path()
        ctx.move_to(*p0)
        ctx.line_to(*p1)
        ctx.line_to(p1[0] + nx * r * 4, p1[1] + ny * r * 4)
        ctx.line_to(p0[0] + nx * r * 4, p0[1] + ny * r * 4)
        ctx.close_path()
        set_cor(ctx, cs)
        ctx.fill()
        q0 = (a[0] - ux * r * 2 - nx * r * 0.62, a[1] - uy * r * 2 - ny * r * 0.62)
        q1 = (b[0] + ux * r * 2 - nx * r * 0.62, b[1] + uy * r * 2 - ny * r * 0.62)
        ctx.new_path()
        ctx.move_to(*q0)
        ctx.line_to(*q1)
        ctx.line_to(q1[0] - nx * r * 4, q1[1] - ny * r * 4)
        ctx.line_to(q0[0] - nx * r * 4, q0[1] - ny * r * 4)
        ctx.close_path()
        cl = luz_de(cor, 0.30)
        ctx.set_source_rgba(cl[0], cl[1], cl[2], 0.75)
        ctx.fill()
        ctx.restore()
        ctx.new_path()


def _uniao(ctx, desenhos, cor, lw, sombra=None):
    """varias formas com um contorno so por fora (palma + dedos)"""
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*_cor_linha(cor))
    ctx.set_line_width(lw * 2)
    for d in desenhos:
        ctx.new_path()
        d()
        ctx.stroke()
    for d in desenhos:
        ctx.new_path()
        d()
        set_cor(ctx, cor)
        if sombra:
            ctx.fill_preserve()
            ctx.save()
            ctx.clip()
            ctx.new_path()
            sombra()
            set_cor(ctx, sombra_de(cor, 0.18))
            ctx.fill()
            ctx.restore()
        else:
            ctx.fill()
        ctx.new_path()


def _dedo(x0, y0, ang, L, w0, w1):
    a = math.radians(ang)
    return ((x0, y0), (x0 + L * math.cos(a), y0 + L * math.sin(a)), w0, w1, 0.0, 0.5)


def desenhar_mao2(ctx, pun, ang, mao, f, u, pele, lw):
    """mao de anime com dedos. Espaco local: x do punho para a ponta dos dedos, y para o lado do polegar."""
    m = 0.74 * u * PROP.get("mao", 1.0)
    det = u > 46
    a = math.radians(ang)
    ctx.save()
    ctx.transform(cairo.Matrix(f * math.sin(a), math.cos(a), f * math.cos(a), -math.sin(a), pun[0], pun[1]))
    ctx.scale(m, m)
    lwl = lw / m
    som_costas = lambda: ctx.rectangle(-0.3, -0.45, 1.6, 0.29)

    def riscos(linhas, alfa=0.8):
        if not det:
            return
        ctx.new_path()
        for (x0, y0, x1, y1) in linhas:
            ctx.move_to(x0, y0)
            ctx.line_to(x1, y1)
        ctx.set_source_rgba(*TINTA, alfa)
        ctx.set_line_width(lwl * 0.5)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()

    def polegar_dobrado():
        ctx.move_to(0.10, 0.12)
        ctx.curve_to(0.20, 0.23, 0.36, 0.23, 0.46, 0.15)
        ctx.curve_to(0.51, 0.10, 0.47, 0.04, 0.40, 0.06)
        ctx.curve_to(0.30, 0.10, 0.20, 0.08, 0.14, 0.04)
        ctx.close_path()

    if mao in ("punho", "segura"):
        def punho():
            ctx.move_to(0.00, -0.17)
            ctx.curve_to(0.10, -0.25, 0.40, -0.26, 0.52, -0.18)
            ctx.curve_to(0.63, -0.12, 0.63, 0.12, 0.54, 0.18)
            ctx.curve_to(0.42, 0.25, 0.12, 0.25, 0.02, 0.18)
            ctx.curve_to(-0.05, 0.12, -0.05, -0.12, 0.00, -0.17)
            ctx.close_path()
        forma(ctx, punho, pele, sombra=som_costas, lw=lwl)
        riscos([(0.45, -0.12, 0.57, -0.10), (0.47, -0.02, 0.59, -0.01), (0.46, 0.08, 0.57, 0.09)])
        forma(ctx, polegar_dobrado, pele, lw=lwl * 0.9)
    elif mao == "aponta":
        _membros(ctx, [_dedo(0.40, 0.07, -2, 0.58, 0.14, 0.11)], pele, lwl, sombra=0.12)

        def punho_p():
            ctx.move_to(0.00, -0.16)
            ctx.curve_to(0.10, -0.23, 0.36, -0.24, 0.46, -0.16)
            ctx.curve_to(0.55, -0.10, 0.55, 0.12, 0.47, 0.16)
            ctx.curve_to(0.36, 0.22, 0.12, 0.23, 0.02, 0.17)
            ctx.curve_to(-0.05, 0.11, -0.05, -0.11, 0.00, -0.16)
            ctx.close_path()
        forma(ctx, punho_p, pele, sombra=som_costas, lw=lwl)
        riscos([(0.40, -0.10, 0.50, -0.08), (0.41, -0.01, 0.51, 0.00)])

        def polegar_p():
            ctx.move_to(0.08, 0.13)
            ctx.curve_to(0.18, 0.25, 0.34, 0.26, 0.44, 0.20)
            ctx.curve_to(0.49, 0.16, 0.46, 0.10, 0.39, 0.11)
            ctx.curve_to(0.29, 0.13, 0.19, 0.10, 0.13, 0.05)
            ctx.close_path()
        forma(ctx, polegar_p, pele, lw=lwl * 0.9)
    elif mao in ("palma", "aceno"):
        if mao == "aceno":
            dedos = [(0.50, -0.16, -24, 0.37), (0.54, -0.06, -8, 0.45), (0.54, 0.05, 8, 0.43), (0.50, 0.15, 22, 0.34)]
            pol = _dedo(0.14, 0.18, 62, 0.33, 0.16, 0.12)
        else:
            dedos = [(0.50, -0.15, -10, 0.40), (0.54, -0.05, -3, 0.46), (0.54, 0.05, 4, 0.44), (0.50, 0.14, 11, 0.36)]
            pol = _dedo(0.16, 0.17, 42, 0.32, 0.16, 0.12)

        def palma():
            ctx.move_to(-0.04, -0.17)
            ctx.curve_to(0.10, -0.22, 0.34, -0.23, 0.52, -0.20)
            ctx.curve_to(0.60, -0.10, 0.60, 0.10, 0.52, 0.19)
            ctx.curve_to(0.36, 0.23, 0.14, 0.22, 0.02, 0.19)
            ctx.curve_to(-0.05, 0.14, -0.05, -0.12, -0.04, -0.17)
            ctx.close_path()
        formas = [palma] + [(lambda sg=_dedo(x0, y0, an, L, 0.13, 0.10): _capsula(ctx, *sg)) for (x0, y0, an, L) in dedos]
        _uniao(ctx, formas, pele, lwl, sombra=som_costas)
        riscos([(0.20, -0.02, 0.38, 0.06)], 0.45)
        _membros(ctx, [pol], pele, lwl, sombra=0.10)
    else:                                              # aberta: dedos juntos, levemente curvados (mao relaxada)
        def aberta():
            ctx.move_to(-0.04, -0.17)
            ctx.curve_to(0.10, -0.22, 0.32, -0.24, 0.50, -0.21)
            ctx.curve_to(0.66, -0.19, 0.84, -0.17, 0.94, -0.10)
            ctx.curve_to(1.01, -0.05, 1.00, 0.05, 0.93, 0.08)
            ctx.curve_to(0.82, 0.12, 0.70, 0.13, 0.58, 0.14)
            ctx.curve_to(0.44, 0.16, 0.24, 0.21, 0.10, 0.20)
            ctx.curve_to(0.02, 0.19, -0.04, 0.16, -0.04, 0.10)
            ctx.close_path()
        forma(ctx, aberta, pele, sombra=som_costas, lw=lwl)
        riscos([(0.64, -0.08, 0.92, -0.04), (0.62, 0.02, 0.90, 0.04)])

        def polegar():
            ctx.move_to(0.10, 0.12)
            ctx.curve_to(0.18, 0.28, 0.32, 0.40, 0.46, 0.38)
            ctx.curve_to(0.56, 0.37, 0.58, 0.28, 0.50, 0.25)
            ctx.curve_to(0.40, 0.22, 0.32, 0.18, 0.28, 0.10)
            ctx.close_path()
        forma(ctx, polegar, pele, lw=lwl * 0.9)
    ctx.restore()


def _braco_especial(ctx, ombro, ang_om, mao, f, u, lw, cor_braco, pele, tras, manga=None):
    """bracos cruzados e maos juntas (rezando)"""
    if mao == "cruzado":
        if tras:
            return
        k = 1.0 if SHONEN else 0.9
        y = ombro[1] + (0.62 if CHIBI else 0.78) * u
        w_b, w_a = 0.38 * u * k, 0.27 * u * k
        ox = abs(ombro[0])
        cot_f = (f * (ox + 0.06 * u), y + 0.06 * u)
        cot_t = (-f * (ox + 0.02 * u), y + 0.10 * u)
        c_t = sombra_de(cor_braco, 0.14)
        # braco de tras: do ombro (escondido) ate o cotovelo, antebraco passando por baixo
        _membros(ctx, [((-f * 0.40 * u, ombro[1] + 0.04 * u), cot_t, w_b, w_a * 1.04, 0.08, 0.36),
                       (cot_t, (f * 0.30 * u, y - 0.02 * u), w_a * 1.06, w_a * 0.92, 0.10, 0.3)], c_t, lw, f)
        if manga and manga[0] == "curta":
            _manga_curta(ctx, (-f * 0.40 * u, ombro[1] + 0.04 * u), cot_t, w_b, sombra_de(manga[1], 0.14), lw, f)
        desenhar_mao2(ctx, (f * 0.30 * u, y - 0.02 * u), 90 + 10, "punho", f, u * 0.92, sombra_de(pele, 0.1), lw)
        # braco da frente por cima, mao enfiada embaixo do outro braco
        _membros(ctx, [(ombro, cot_f, w_b, w_a * 1.04, 0.08, 0.36),
                       (cot_f, (-f * 0.28 * u, y + 0.06 * u), w_a * 1.06, w_a * 0.94, 0.10, 0.3)], cor_braco, lw, f)
        if manga and manga[0] == "curta":
            _manga_curta(ctx, ombro, cot_f, w_b, manga[1], lw, f)
        return
    k = 1.0 if SHONEN else 0.9
    cot = _seg(ombro, ang_om, 0.95 * PROP["braco"] * u, f)
    maos = (f * (0.52 if CHIBI else 0.62) * u, ombro[1] + (0.40 if CHIBI else 0.55) * u)
    c = cor_braco if not tras else sombra_de(cor_braco, 0.14)
    _membros(ctx, [(ombro, cot, 0.36 * u * k, 0.26 * u * k, 0.08, 0.36), (cot, maos, 0.27 * u * k, 0.20 * u * k, 0.10, 0.25)],
             c, lw, f)
    if manga and manga[0] == "curta":
        _manga_curta(ctx, ombro, cot, 0.36 * u * k, manga[1] if not tras else sombra_de(manga[1], 0.14), lw, f)
    if not tras:
        def junta():
            ctx.move_to(maos[0] - 0.08 * u, maos[1] + 0.12 * u)
            ctx.curve_to(maos[0] - 0.10 * u, maos[1] - 0.20 * u, maos[0] + f * 0.10 * u, maos[1] - 0.42 * u,
                         maos[0] + f * 0.13 * u, maos[1] - 0.10 * u)
            ctx.curve_to(maos[0] + f * 0.13 * u, maos[1] + 0.08 * u, maos[0] + 0.05 * u, maos[1] + 0.16 * u,
                         maos[0] - 0.08 * u, maos[1] + 0.12 * u)
        forma(ctx, junta, pele, sombra=lambda: ctx.rectangle(maos[0] - u, maos[1], 2 * u, u), lw=lw * 0.8)
        ctx.new_path()
        ctx.move_to(maos[0] + f * 0.02 * u, maos[1] + 0.10 * u)
        ctx.curve_to(maos[0] + f * 0.03 * u, maos[1] - 0.10 * u, maos[0] + f * 0.07 * u, maos[1] - 0.24 * u,
                     maos[0] + f * 0.10 * u, maos[1] - 0.30 * u)
        ctx.set_source_rgba(*TINTA, 0.7)
        ctx.set_line_width(lw * 0.5)
        ctx.stroke()


def _pescoco(ctx, pele, f, hx, hy, uh, u, lw, y_base):
    """pescoco fino, saindo de dentro da gola: desenhado antes da roupa e da cabeca"""
    def X(xl):
        return hx + f * xl * uh

    def Y(yl):
        return hy + yl * uh
    yb = (y_base - hy) / uh

    def p():
        ctx.move_to(X(-0.15), Y(0.34))
        ctx.curve_to(X(-0.14), Y(0.56), X(-0.15), Y(yb - 0.2), X(-0.17), Y(yb))
        ctx.line_to(X(0.13), Y(yb))
        ctx.curve_to(X(0.11), Y(yb - 0.2), X(0.10), Y(0.62), X(0.11), Y(0.50))
        ctx.close_path()

    def sombra():                                   # sombra do queixo no pescoco
        ctx.move_to(X(-0.6), Y(0.27))
        ctx.line_to(X(0.6), Y(0.80))
        ctx.line_to(X(0.6), Y(0.98))
        ctx.line_to(X(-0.6), Y(0.45))
        ctx.close_path()
    forma(ctx, p, pele, sombra=sombra, cor_sombra=sombra_de(pele, 0.24), lw=lw * 0.9)


def _manga_curta(ctx, ombro, cot, w_om, cor, lw, f, comp=0.50):
    """manga curta com boca mais larga (sino) e prega, por cima do braco"""
    dx, dy = cot[0] - ombro[0], cot[1] - ombro[1]
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    r0, r1 = w_om * 0.58, w_om * 0.70
    hx_, hy_ = ombro[0] + ux * L * comp, ombro[1] + uy * L * comp
    mx, my = ombro[0] + ux * L * comp * 0.5, ombro[1] + uy * L * comp * 0.5
    a = math.atan2(uy, ux)

    def p():
        ctx.move_to(hx_ + nx * r1, hy_ + ny * r1)
        ctx.curve_to(mx + nx * r1, my + ny * r1, ombro[0] + nx * r0 + ux * 0.1 * L, ombro[1] + ny * r0 + uy * 0.1 * L,
                     ombro[0] + nx * r0, ombro[1] + ny * r0)
        ctx.arc(ombro[0], ombro[1], r0, a + math.pi / 2, a + 1.5 * math.pi)
        ctx.curve_to(ombro[0] - nx * r0 + ux * 0.1 * L, ombro[1] - ny * r0 + uy * 0.1 * L, mx - nx * r1, my - ny * r1,
                     hx_ - nx * r1, hy_ - ny * r1)
        ctx.curve_to(hx_ - nx * r1 * 0.3 + ux * 0.05 * L, hy_ - ny * r1 * 0.3 + uy * 0.05 * L,
                     hx_ + nx * r1 * 0.3 + ux * 0.05 * L, hy_ + ny * r1 * 0.3 + uy * 0.05 * L, hx_ + nx * r1, hy_ + ny * r1)
        ctx.close_path()
    lx, ly = _LUZ[0] * f, _LUZ[1]
    sx, sy = (nx, ny) if nx * lx + ny * ly < 0 else (-nx, -ny)

    def sombra():
        ctx.move_to(ombro[0] + sx * r0 * 0.25 - ux * L, ombro[1] + sy * r0 * 0.25 - uy * L)
        ctx.line_to(hx_ + sx * r1 * 0.25 + ux * L, hy_ + sy * r1 * 0.25 + uy * L)
        ctx.line_to(hx_ + sx * r1 * 4 + ux * L, hy_ + sy * r1 * 4 + uy * L)
        ctx.line_to(ombro[0] + sx * r0 * 4 - ux * L, ombro[1] + sy * r0 * 4 - uy * L)
        ctx.close_path()
    forma(ctx, p, cor, sombra=sombra, lw=lw)
    c = sombra_de(cor, 0.42)
    ctx.new_path()
    ctx.move_to(ombro[0] + ux * L * comp * 0.45 + nx * r0 * 0.1, ombro[1] + uy * L * comp * 0.45 + ny * r0 * 0.1)
    ctx.line_to(hx_ + ux * 0.02 * L - nx * r1 * 0.15, hy_ + uy * 0.02 * L - ny * r1 * 0.15)
    ctx.set_source_rgba(c[0], c[1], c[2], 0.7)
    ctx.set_line_width(lw * 0.55)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()


def desenhar_braco2(ctx, ombro, ang_om, ang_co, ang_pu, mao, f, u, lw, cor_braco, pele, tras, tipo, ator, t, manga=None):
    """ombro -> cotovelo -> punho -> mao. manga: ('curta', cor) sobre o braco nu ou ('punho', cor) no fim da manga"""
    if mao in ("cruzado", "junta"):
        _braco_especial(ctx, ombro, ang_om, mao, f, u, lw, cor_braco, pele, tras, manga)
        return
    L1 = 0.86 * PROP["braco"] * u
    L2 = 0.80 * PROP["braco"] * u
    cot = _seg(ombro, ang_om, L1, f)
    pun = _seg(cot, ang_om + ang_co, L2, f)
    k = 1.0 if SHONEN else 0.9
    w_om, w_co, w_pu = 0.40 * u * k, 0.28 * u * k, 0.21 * u * k
    c = cor_braco if not tras else sombra_de(cor_braco, 0.14)
    _membros(ctx, [(ombro, cot, w_om, w_co * 1.04, 0.10, 0.36), (cot, pun, w_co * 1.08, w_pu, 0.14, 0.24)], c, lw, f)
    if manga and manga[0] == "curta":
        cm = manga[1] if not tras else sombra_de(manga[1], 0.14)
        _manga_curta(ctx, ombro, cot, w_om, cm, lw, f)
    elif manga and manga[0] == "punho":
        cp = manga[1] if not tras else sombra_de(manga[1], 0.14)
        a0 = (cot[0] + (pun[0] - cot[0]) * 0.80, cot[1] + (pun[1] - cot[1]) * 0.80)
        _membros(ctx, [(a0, pun, w_pu * 1.55, w_pu * 1.65, 0.0, 0.5)], cp, lw, f, sombra=0.12)
    item = ator.get("segura") if not tras else ator.get("segura_tras")
    if item == "placa" and not tras:
        desenhar_placa_mao(ctx, pun, u, lw, t, ator.get("placa_texto", "DEVOLVAM\nNOSSOS\n11 DIAS!"))
    elif item and not tras:
        desenhar_item(ctx, item, pun, f, u, lw, t, ang_om + ang_co)
    desenhar_mao2(ctx, pun, ang_om + ang_co + ang_pu, mao, f, u, pele if not tras else sombra_de(pele, 0.1), lw)


def _comp_perna(u):
    dist = 2.55 * PROP["perna"] * u - 0.06 * u - 0.075 * u * PROP["pe"]
    ls = dist / 0.990
    return 0.51 * ls, 0.49 * ls


def _ik(a, b, L1, L2, f):
    """joelho pela cinematica inversa (dobra pra frente); se o pe nao alcanca o chao, a perna estica"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d0 = math.hypot(dx, dy) or 1e-6
    d = max(abs(L1 - L2) + 1e-3, min(L1 + L2 - 1e-3, d0))
    base = math.atan2(dy, dx)
    c = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
    al = math.acos(max(-1.0, min(1.0, c)))
    th = base - al if f > 0 else base + al
    joelho = (a[0] + L1 * math.cos(th), a[1] + L1 * math.sin(th))
    tor = b if d0 <= L1 + L2 else (a[0] + dx / d0 * d, a[1] + dy / d0 * d)
    return joelho, tor


def _pe(ctx, tor, rot, f, u, cor, lw):
    s = PROP["pe"] * u

    def p():
        ctx.save()
        ctx.translate(*tor)
        ctx.scale(f, 1)
        ctx.rotate(math.radians(rot))
        ctx.move_to(-0.12 * s, -0.07 * s)
        ctx.curve_to(-0.17 * s, -0.01 * s, -0.16 * s, 0.07 * s, -0.10 * s, 0.075 * s)
        ctx.line_to(0.27 * s, 0.075 * s)
        ctx.curve_to(0.36 * s, 0.075 * s, 0.38 * s, 0.00 * s, 0.31 * s, -0.03 * s)
        ctx.curve_to(0.22 * s, -0.07 * s, 0.13 * s, -0.09 * s, 0.07 * s, -0.11 * s)
        ctx.curve_to(0.02 * s, -0.13 * s, -0.08 * s, -0.12 * s, -0.12 * s, -0.07 * s)
        ctx.close_path()
        ctx.restore()
    forma(ctx, p, cor, sombra=lambda: ctx.rectangle(tor[0] - 0.6 * s, tor[1] + 0.035 * s, 1.2 * s, 0.3 * s), lw=lw * 0.8)


def _perna(ctx, quad, tor, rot, f, u, lw, cor_perna, cor_pe, visivel, tras, L1, L2):
    joelho, tor = _ik(quad, tor, L1, L2, f)
    if visivel:
        c = cor_perna if not tras else sombra_de(cor_perna, 0.12)
        k = 1.0 if SHONEN else 0.92
        _membros(ctx, [(quad, joelho, 0.50 * u * k, 0.33 * u * k, 0.06, 0.30),
                       (joelho, tor, 0.35 * u * k, 0.22 * u * k, 0.20, 0.28)], c, lw, f, sombra=0.16)
    _pe(ctx, tor, rot, f, u, cor_pe if not tras else sombra_de(cor_pe, 0.15), lw)


def desenhar_personagem(ctx, ator, t):
    global _TINTA_PERS
    _TINTA_PERS = 0.30
    try:
        return _desenhar_personagem(ctx, ator, t)
    finally:
        _TINTA_PERS = None


def _desenhar_personagem(ctx, ator, t):
    tipo = dict(TIPOS[ator["tipo_p"]])
    tipo.update(ator.get("visual", {}))
    st = estado_rig(ator, t)
    stl = estado_rig(ator, t - 0.12)                   # um instante antes: cabelo e roupa vem atrasados
    u = st["u"]
    E = u / 64
    lw = max(1.4, 2.6 * E)
    f = st["f"]
    sem = st["sem"]
    chao = ator.get("chao", CHAO)
    roupa = tipo.get("roupa", "tunica")
    cor = tipo.get("cor", "#c9a46c")
    pele = tipo["pele"]
    longa = roupa in LONGAS
    X = st["x"] + st["tremor"]
    yq0 = chao - 2.55 * PROP["perna"] * u             # quadril em repouso
    yom0 = yq0 - 1.75 * PROP["tronco"] * u
    uh = u * 1.28 * PROP["cabeca"]
    ycab0 = yom0 - (0.15 * u + 0.62 * uh if CHIBI else 0.18 * u + 0.66 * uh)
    yw0 = yq0 - 0.20 * u                              # cintura: o tronco dobra aqui
    px, py = X + st["pdx"], yq0 + st["pdy"]
    ang_p = math.radians(st["lean"]) * f + math.radians(st["tilt"])
    pr = math.radians(st["prot"])
    cpr, spr = math.cos(pr), math.sin(pr)
    # movimento secundario
    dxw = (stl["x"] + stl["pdx"]) - (st["x"] + st["pdx"])
    sway_cab = max(-0.14, min(0.14, f * dxw / uh * 0.30 + 0.0035 * (stl["cab"] - st["cab"])))
    sway_roupa = max(-0.45 * u, min(0.45 * u, 0.55 * dxw + f * 0.06 * u * st["sA"] * st["g"] + 0.025 * u * ruido(t, 0.5, sem + 51)))
    # sombra no chao (encolhe quando pula)
    alt = max(0.0, -st["pdy"]) / u
    ks = 1.0 / (1.0 + 0.8 * alt)
    ctx.save()
    ctx.translate(st["x"] + st["pdx"] * 0.6, chao + 2)
    ctx.scale(1, 0.14)
    ctx.arc(0, 0, (1.05 if CHIBI else 0.95) * u * ks, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.22 * ks)
    ctx.fill()
    # pernas (a de tras primeiro)
    cor_perna = {"tunica": pele, "casaca": "#efe9dc", "sobretudo": "#2f3036", "moderno": cor}.get(roupa, pele)
    cor_pe = {"casaca": "#1e1a18", "sobretudo": "#1e1a18", "moderno": "#f4f4f4"}.get(roupa, "#7a4f2c")
    L1, L2 = _comp_perna(u)
    for k, tras in ((0, True), (1, False)):
        lx = (-1 if tras else 1) * f * 0.08 * u
        dyl = 0.06 * u
        quad = (px + cpr * lx - spr * dyl, py + spr * lx + cpr * dyl)
        ax, ay, rot = st["pes"][k]
        _perna(ctx, quad, (ax, ay), rot, f, u, lw, cor_perna, cor_pe, not longa, tras, L1, L2)
    # bracos, roupa e cabeca
    lo = 0.46 if CHIBI else (0.52 if tipo.get("mulher") else 0.64) if SHONEN else 0.48
    y_omb = yom0 + 0.15 * u - st["sh"] * u + (0.05 * u if tipo.get("idoso") else 0.0)
    ombro_t, ombro_f = (-f * 0.40 * u, y_omb + 0.04 * u), (f * lo * u, y_omb)   # o ombro de tras fica atras do tronco
    cor_manga = {"toga": pele, "tunica": pele, "casaca": cor, "sobretudo": cor, "papal": cor, "habito": cor,
                 "manto": cor, "vestido": "#f6f1e4", "camisola": cor, "moderno": cor, "moderna_vestido": pele}.get(roupa, cor)
    manga = {"toga": ("curta", cor), "tunica": ("curta", cor), "casaca": ("punho", "#f3efe6"),
             "sobretudo": ("punho", "#6a5a48"), "vestido": ("punho", "#ffffff")}.get(roupa)
    if manga is None and roupa in ("papal", "habito", "manto", "camisola", "moderno"):
        manga = ("punho", luz_de(cor_manga, 0.22))

    def peito():
        ctx.translate(px, yw0 + st["pdy"])
        ctx.rotate(ang_p)
        ctx.scale(1, 1 + st["resp"])
        ctx.translate(0, -yw0)

    def quadril():
        ctx.translate(px, py)
        ctx.rotate(pr)
        ctx.translate(0, -yq0)
    om_t, co_t, pu_t, mt = st["braco_t"]
    om_f, co_f, pu_f, mf = st["braco_f"]
    ctx.save()
    peito()
    desenhar_braco2(ctx, ombro_t, om_t, co_t, pu_t, mt, f, u, lw, cor_manga, pele, True, tipo, ator, t, manga)
    ctx.restore()
    ctx.save()
    quadril()
    desenhar_roupa(ctx, roupa, tipo, f, u, lw, yq0, yom0, chao, 0.0, t, sem, 0.0, parte="baixo", sway_px=sway_roupa,
                   barra_y=chao - 0.12 * u - max(0.0, st["pdy"]))
    ctx.restore()
    ctx.save()
    peito()
    hx, hy = f * 0.04 * u, ycab0 + 0.04 * u
    _pescoco(ctx, pele, f, hx, hy, uh, u, lw, yom0 + 0.32 * u)
    desenhar_roupa(ctx, roupa, tipo, f, u, lw, yq0, yom0, chao, 0.0, t, sem, 0.0, parte="cima", sway_px=sway_roupa)
    ctx.save()
    pvx, pvy = hx, hy + 0.62 * uh                     # a cabeca gira no pescoco, nao no meio do rosto
    ctx.translate(pvx, pvy)
    ctx.rotate(math.radians(st["cab"]) * f)
    ctx.translate(hx - pvx, hy - pvy)
    ctx.scale(f, 1)
    desenhar_cabeca(ctx, tipo, uh, t, st["exp"], st["abre"], sem, olhar=st["olhar"], lw=lw, sway_extra=sway_cab, com_pescoco=False)
    ctx.restore()
    desenhar_braco2(ctx, ombro_f, om_f, co_f, pu_f, mf, f, u, lw, cor_manga, pele, False, tipo, ator, t, manga)
    ctx.restore()
    # onde a cabeca esta no mundo (emotes)
    lx, ly = f * 0.04 * u, (ycab0 + 0.04 * u - yw0) * (1 + st["resp"])
    return (px + math.cos(ang_p) * lx - math.sin(ang_p) * ly,
            yw0 + st["pdy"] + math.sin(ang_p) * lx + math.cos(ang_p) * ly)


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
    elif item == "caderno":
        x0, y0 = p[0] + f * 0.05 * u, p[1] - 0.55 * u
        forma(ctx, lambda: ctx.rectangle(x0 - 0.40 * u, y0, 0.80 * u, 0.56 * u), "#6a4a2e", lw=lw * 0.8)
        forma(ctx, lambda: ctx.rectangle(x0 - 0.35 * u, y0 + 0.04 * u, 0.70 * u, 0.48 * u), "#f2e6c8", lw=lw * 0.6)
        ctx.set_source_rgba(0.45, 0.30, 0.18, 0.8)
        ctx.set_line_width(lw * 0.45)
        ctx.arc(x0 + f * 0.05 * u, y0 + 0.22 * u, 0.09 * u, 0, 2 * math.pi)
        ctx.move_to(x0 + f * 0.05 * u, y0 + 0.31 * u)
        ctx.curve_to(x0 + f * 0.12 * u, y0 + 0.38 * u, x0 + f * 0.02 * u, y0 + 0.44 * u, x0 - f * 0.12 * u, y0 + 0.42 * u)
        ctx.move_to(x0 + f * 0.13 * u, y0 + 0.36 * u)
        ctx.curve_to(x0 + f * 0.28 * u, y0 + 0.30 * u, x0 + f * 0.24 * u, y0 + 0.12 * u, x0 + f * 0.30 * u, y0 + 0.08 * u)
        ctx.stroke()
    elif item == "frigideira":
        # cabo na mao, panela para fora, panqueca pulando
        cx, cy = p[0] + f * 0.62 * u, p[1] - 0.10 * u
        ctx.set_source_rgba(*TINTA, 1)
        ctx.set_line_width(0.13 * u)
        ctx.move_to(p[0] - f * 0.05 * u, p[1])
        ctx.line_to(cx - f * 0.30 * u, cy)
        ctx.stroke()
        set_cor(ctx, "#5a3a22")
        ctx.set_line_width(0.08 * u)
        ctx.move_to(p[0] - f * 0.05 * u, p[1])
        ctx.line_to(cx - f * 0.30 * u, cy)
        ctx.stroke()
        forma(ctx, lambda: elipse(ctx, cx, cy, 0.34 * u, 0.10 * u), "#3a3a42", lw=lw * 0.8)
        pulo = abs(math.sin(t * 3.2)) * 0.55 * u
        forma(ctx, lambda: elipse(ctx, cx, cy - 0.06 * u - pulo, 0.24 * u, 0.06 * u), "#e8b65a",
              brilho=lambda: elipse(ctx, cx - 0.06 * u, cy - 0.08 * u - pulo, 0.08 * u, 0.02 * u), cor_brilho="#f6dc9a", lw=lw * 0.6)
    elif item == "pizza":
        x0, y0 = p[0] + f * 0.04 * u, p[1] - 0.06 * u
        pts = [(x0 - 0.22 * u, y0 - 0.02 * u), (x0 + 0.22 * u, y0 - 0.02 * u), (x0 + f * 0.02 * u, y0 - 0.62 * u)]
        forma(ctx, lambda: (ctx.move_to(*pts[0]), ctx.line_to(*pts[1]), ctx.line_to(*pts[2]), ctx.close_path()), "#f2c45a", lw=lw * 0.7)
        forma(ctx, lambda: (ctx.move_to(x0 - 0.24 * u, y0 + 0.02 * u), ctx.line_to(x0 + 0.24 * u, y0 + 0.02 * u),
                            ctx.line_to(x0 + 0.22 * u, y0 - 0.06 * u), ctx.line_to(x0 - 0.22 * u, y0 - 0.06 * u), ctx.close_path()),
              "#c98a3a", lw=lw * 0.7)
        for dx, dy in ((-0.06, -0.18), (0.07, -0.28), (-0.01, -0.42)):
            forma(ctx, lambda dx=dx, dy=dy: ctx.arc(x0 + dx * u, y0 + dy * u, 0.05 * u, 0, 2 * math.pi), "#c8322a", lw=lw * 0.5)
    elif item == "binoculo":
        for dx in (-0.13, 0.13):
            forma(ctx, lambda dx=dx: ctx.rectangle(p[0] + dx * u - 0.10 * u, p[1] - 0.40 * u, 0.20 * u, 0.34 * u), "#2c2c34",
                  brilho=lambda dx=dx: ctx.rectangle(p[0] + dx * u - 0.07 * u, p[1] - 0.38 * u, 0.04 * u, 0.28 * u), cor_brilho="#5a5a66",
                  lw=lw * 0.7)
            forma(ctx, lambda dx=dx: elipse(ctx, p[0] + dx * u, p[1] - 0.42 * u, 0.11 * u, 0.04 * u), "#7aa6c9", lw=lw * 0.5)
    elif item == "lupa":
        cx, cy = p[0] + f * 0.18 * u, p[1] - 0.42 * u
        ctx.set_source_rgba(*TINTA, 1)
        ctx.set_line_width(0.10 * u)
        ctx.move_to(p[0], p[1])
        ctx.line_to(cx - f * 0.12 * u, cy + 0.16 * u)
        ctx.stroke()
        forma(ctx, lambda: ctx.arc(cx, cy, 0.24 * u, 0, 2 * math.pi), "#bfe3ff", lw=lw)
        set_cor(ctx, "#ffffff", 0.7)
        elipse(ctx, cx - 0.08 * u, cy - 0.08 * u, 0.06 * u, 0.04 * u)
        ctx.fill()
    elif item == "gravador":
        forma(ctx, lambda: ctx.rectangle(p[0] - 0.10 * u, p[1] - 0.46 * u, 0.20 * u, 0.40 * u), "#24242a", lw=lw * 0.7)
        forma(ctx, lambda: elipse(ctx, p[0], p[1] - 0.50 * u, 0.12 * u, 0.08 * u), "#6a6a72", lw=lw * 0.6)
        set_cor(ctx, "#ff3b3b", 0.6 + 0.4 * (math.sin(t * 6) > 0))
        ctx.arc(p[0] + 0.04 * u, p[1] - 0.34 * u, 0.025 * u, 0, 2 * math.pi)
        ctx.fill()
    elif item == "livro":
        forma(ctx, lambda: ctx.rectangle(p[0] + f * 0.02 * u - 0.32 * u, p[1] - 0.62 * u, 0.64 * u, 0.50 * u), "#7a4a26",
              sombra=lambda: ctx.rectangle(p[0] - 0.32 * u, p[1] - 0.22 * u, 0.64 * u, 0.1 * u), lw=lw * 0.8)
        forma(ctx, lambda: ctx.rectangle(p[0] + f * 0.02 * u - 0.30 * u, p[1] - 0.18 * u, 0.60 * u, 0.06 * u), "#efe2bf", lw=lw * 0.5)
        set_cor(ctx, "#d9a441")
        ctx.rectangle(p[0] + f * 0.02 * u - 0.12 * u, p[1] - 0.50 * u, 0.24 * u, 0.04 * u)
        ctx.fill()
    elif item == "pena":
        def pena():
            ctx.move_to(p[0], p[1])
            ctx.curve_to(p[0] + f * 0.05 * u, p[1] - 0.40 * u, p[0] + f * 0.30 * u, p[1] - 0.80 * u, p[0] + f * 0.42 * u, p[1] - 0.95 * u)
            ctx.curve_to(p[0] + f * 0.20 * u, p[1] - 0.70 * u, p[0] + f * 0.02 * u, p[1] - 0.40 * u, p[0], p[1])
        forma(ctx, pena, "#f4f1ea", lw=lw * 0.6)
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


def _contorno_tronco(ctx, u, y_om, y_q, so, sw, sq, wn, f, decote=0.14, fundo=0.10):
    """tronco de verdade: ombro caindo do pescoco, deltoide redondo, cintura e decote (o pescoco aparece no decote)"""
    sa = so - 0.08 * u
    yn = y_om - 0.07 * u
    ys = y_om + 0.12 * u
    ya = y_om + 0.58 * u
    yw = y_q - 0.20 * u
    yb = y_q + fundo * u
    cx = f * 0.05 * u
    ctx.move_to(-wn, yn)
    ctx.curve_to(-wn - 0.16 * u, yn + 0.02 * u, -so + 0.10 * u, ys - 0.12 * u, -so, ys)
    ctx.curve_to(-so - 0.05 * u, ys + 0.16 * u, -sa - 0.03 * u, ya - 0.12 * u, -sa, ya)
    ctx.curve_to(-sa + 0.03 * u, ya + 0.30 * u, -sw - 0.02 * u, yw - 0.25 * u, -sw, yw)
    ctx.curve_to(-sw + 0.01 * u, yw + 0.12 * u, -sq, yb - 0.12 * u, -sq, yb)
    ctx.line_to(sq, yb)
    ctx.curve_to(sq, yb - 0.12 * u, sw - 0.01 * u, yw + 0.12 * u, sw, yw)
    ctx.curve_to(sw + 0.02 * u, yw - 0.25 * u, sa - 0.03 * u, ya + 0.30 * u, sa, ya)
    ctx.curve_to(sa + 0.03 * u, ya - 0.12 * u, so + 0.05 * u, ys + 0.16 * u, so, ys)
    ctx.curve_to(so - 0.10 * u, ys - 0.12 * u, wn + 0.16 * u, yn + 0.02 * u, wn, yn)
    if decote > 0:
        yd = y_om + decote * u
        ctx.curve_to(wn - 0.03 * u, yn + (yd - yn) * 0.6, cx + 0.12 * u, yd, cx, yd)
        ctx.curve_to(cx - 0.12 * u, yd, -wn + 0.03 * u, yn + (yd - yn) * 0.6, -wn, yn)
    ctx.close_path()


def desenhar_roupa(ctx, roupa, tipo, f, u, lw, y_q, y_om, chao, pulo, t, sem, passo, parte="tudo", sway_px=None, barra_y=None):
    cor = tipo.get("cor", "#c9a46c")
    sway = sway_px if sway_px is not None else math.sin(t * 2.0 + sem) * 0.03 * u + passo * 0.10 * u
    baixo, cima = parte in ("tudo", "baixo"), parte in ("tudo", "cima")
    mulher = tipo.get("mulher")
    so, sw, sq = (0.64 * u, 0.42 * u, 0.48 * u) if mulher else (0.80 * u, 0.52 * u, 0.54 * u)
    if tipo.get("idoso"):
        y_om += 0.05 * u
    wn = 0.20 * u
    larg_q = sq
    barra = barra_y if barra_y is not None else chao - 0.12 * u
    cx = f * 0.05 * u

    def tronco(decote=0.14, fundo=0.10):
        _contorno_tronco(ctx, u, y_om, y_q, so, sw, sq, wn, f, decote, fundo)

    def brilho_ombro():
        elipse(ctx, f * (so - 0.24 * u), y_om + 0.06 * u, 0.24 * u, 0.06 * u, f * 0.35)

    def sombra_tras():
        bx = -f * 0.24 * u
        ctx.move_to(bx - f * 2 * u, y_om - u)
        ctx.line_to(bx, y_om - u)
        ctx.curve_to(bx - f * 0.08 * u, y_om + 0.8 * u, bx + f * 0.04 * u, y_q, bx - f * 0.10 * u, chao + u)
        ctx.line_to(bx - f * 2 * u, chao + u)
        ctx.close_path()

    def dobras(base, linhas, alfa=0.55, larg=0.55):
        ctx.new_path()
        for (x0, y0, x1, y1, x2, y2) in linhas:
            ctx.move_to(x0, y0)
            ctx.curve_to(x1, y1, x1, y1, x2, y2)
        c = sombra_de(base, 0.42)
        ctx.set_source_rgba(c[0], c[1], c[2], alfa)
        ctx.set_line_width(lw * larg)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()

    def dobras_tronco(base):
        dobras(base, [(f * 0.12 * u, y_om + 0.34 * u, f * 0.22 * u, y_om + 0.56 * u, f * 0.17 * u, y_om + 0.82 * u),
                      (-f * (so - 0.16 * u), y_om + 0.64 * u, -f * (so - 0.24 * u), y_om + 0.84 * u, -f * (sw - 0.10 * u), y_q - 0.36 * u)])

    def saia(abre=0.16):
        ctx.move_to(-larg_q, y_q - 0.05 * u)
        ctx.line_to(larg_q, y_q - 0.05 * u)
        ctx.curve_to(larg_q + abre * u, (y_q + barra) / 2, larg_q + (abre + 0.06) * u + sway, barra - 0.2 * u,
                     larg_q + (abre + 0.10) * u + sway, barra)
        ctx.curve_to(0.3 * u + sway, barra + 0.04 * u, -0.3 * u + sway, barra + 0.04 * u, -larg_q - (abre + 0.08) * u + sway, barra)
        ctx.curve_to(-larg_q - abre * u + sway, barra - 0.2 * u, -larg_q - abre * u, (y_q + barra) / 2, -larg_q, y_q - 0.05 * u)
        ctx.close_path()

    def gola_linha(base, decote, k=1.0):
        """acabamento do decote (costura)"""
        yn = y_om - 0.07 * u
        yd = y_om + decote * u
        ctx.new_path()
        ctx.move_to(wn + 0.02 * u, yn + 0.02 * u)
        ctx.curve_to(wn - 0.02 * u, yn + (yd - yn) * 0.62 + 0.03 * u, cx + 0.13 * u, yd + 0.05 * u, cx, yd + 0.05 * u)
        ctx.curve_to(cx - 0.13 * u, yd + 0.05 * u, -wn + 0.02 * u, yn + (yd - yn) * 0.62 + 0.03 * u, -wn - 0.02 * u, yn + 0.02 * u)
        c = sombra_de(base, 0.38)
        ctx.set_source_rgba(c[0], c[1], c[2], 0.85)
        ctx.set_line_width(lw * 0.6 * k)
        ctx.stroke()

    if roupa in ("toga", "manto", "papal", "habito", "camisola", "vestido", "moderna_vestido"):
        cor_saia = cor
        if baixo:
            forma(ctx, lambda: saia(0.16 if roupa != "vestido" else 0.30), cor_saia, sombra=sombra_tras, lw=lw)
            dobras(cor_saia, [(k * u, y_q + 0.4 * u, (k + 0.03) * u, y_q + 1.2 * u, (k + 0.02) * u + sway, barra - 0.12 * u)
                              for k in (-0.20, 0.04, 0.26)], alfa=0.7, larg=0.6)
            if roupa == "vestido":
                def avental():
                    ctx.move_to(-0.30 * u, y_q - 0.02 * u)
                    ctx.line_to(0.30 * u, y_q - 0.02 * u)
                    ctx.curve_to(0.32 * u, y_q + 0.5 * u, 0.34 * u + sway, barra - 0.5 * u, 0.36 * u + sway, barra - 0.25 * u)
                    ctx.curve_to(0.12 * u + sway, barra - 0.20 * u, -0.12 * u + sway, barra - 0.20 * u, -0.36 * u + sway, barra - 0.25 * u)
                    ctx.curve_to(-0.34 * u + sway, barra - 0.5 * u, -0.32 * u, y_q + 0.5 * u, -0.30 * u, y_q - 0.02 * u)
                    ctx.close_path()
                forma(ctx, avental, tipo.get("avental", "#f6f1e4"), sombra=sombra_tras, lw=lw)
            if roupa == "moderna_vestido":
                pass
        if not cima:
            return
        decote = {"toga": 0.16, "papal": 0.06, "habito": 0.06, "manto": 0.12, "vestido": 0.12, "camisola": 0.12,
                  "moderna_vestido": 0.16}[roupa]
        forma(ctx, lambda: tronco(decote), cor, sombra=sombra_tras, brilho=brilho_ombro, cor_brilho=luz_de(cor, 0.22), lw=lw)
        dobras_tronco(cor)
        if roupa in ("toga", "moderna_vestido", "camisola"):
            gola_linha(cor, decote)
        if roupa == "vestido":
            # corpete com laco e golinha branca de blusa
            dobras(cor, [(cx - 0.10 * u, y_om + 0.30 * u, cx, y_om + 0.42 * u, cx + 0.10 * u, y_om + 0.54 * u),
                         (cx + 0.10 * u, y_om + 0.30 * u, cx, y_om + 0.42 * u, cx - 0.10 * u, y_om + 0.54 * u)], alfa=0.9, larg=0.6)
            for s in (-1, 1):
                def gola(s=s):
                    ctx.move_to(cx + s * 0.03 * u, y_om + 0.02 * u)
                    ctx.curve_to(cx + s * 0.14 * u, y_om - 0.06 * u, cx + s * 0.30 * u, y_om - 0.05 * u, cx + s * 0.30 * u, y_om + 0.06 * u)
                    ctx.curve_to(cx + s * 0.30 * u, y_om + 0.18 * u, cx + s * 0.14 * u, y_om + 0.22 * u, cx + s * 0.03 * u, y_om + 0.12 * u)
                    ctx.close_path()
                forma(ctx, gola, "#ffffff", sombra=lambda: ctx.rectangle(cx - u, y_om + 0.12 * u, 2 * u, u), lw=lw * 0.8)
        if roupa == "toga":
            # panejamento: a faixa sai do ombro de tras, cruza o peito e cai no quadril da frente
            def faixa():
                ctx.move_to(-f * (so + 0.02 * u), y_om + 0.14 * u)
                ctx.curve_to(-f * (so - 0.06 * u), y_om - 0.02 * u, -f * (wn + 0.14 * u), y_om - 0.08 * u, -f * (wn + 0.02 * u), y_om - 0.05 * u)
                ctx.curve_to(f * 0.04 * u, y_om + 0.70 * u, f * 0.34 * u, y_q - 0.30 * u, f * (sq + 0.12 * u), y_q + 0.55 * u)
                ctx.line_to(f * (sq - 0.12 * u), y_q + 0.78 * u)
                ctx.curve_to(f * 0.02 * u, y_q + 0.10 * u, -f * 0.30 * u, y_om + 1.05 * u, -f * (so - 0.04 * u), y_om + 0.52 * u)
                ctx.close_path()
            forma(ctx, faixa, luz_de(cor, 0.25), sombra=lambda: ctx.rectangle(-2 * u, y_q - 0.35 * u, 4 * u, 1.4 * u), lw=lw)
            dobras(luz_de(cor, 0.25), [(-f * 0.30 * u, y_om + 0.30 * u, f * 0.0 * u, y_om + 0.70 * u, f * 0.20 * u, y_q - 0.10 * u),
                                       (-f * 0.42 * u, y_om + 0.52 * u, -f * 0.10 * u, y_om + 0.95 * u, f * 0.12 * u, y_q + 0.20 * u)])
            borda = tipo.get("borda")
            if borda:
                set_cor(ctx, borda)
                ctx.set_line_width(lw * 2.2)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.move_to(-f * (wn + 0.04 * u), y_om - 0.03 * u)
                ctx.curve_to(f * 0.04 * u, y_om + 0.72 * u, f * 0.34 * u, y_q - 0.28 * u, f * (sq + 0.10 * u), y_q + 0.56 * u)
                ctx.stroke()
        if roupa == "papal":
            def mozeta():
                ctx.move_to(-wn - 0.02 * u, y_om - 0.09 * u)
                ctx.curve_to(-wn - 0.22 * u, y_om - 0.06 * u, -so - 0.04 * u, y_om + 0.00 * u, -so - 0.07 * u, y_om + 0.22 * u)
                ctx.curve_to(-so - 0.09 * u, y_om + 0.48 * u, -so + 0.12 * u, y_om + 0.70 * u, cx, y_om + 0.72 * u)
                ctx.curve_to(so - 0.12 * u, y_om + 0.70 * u, so + 0.09 * u, y_om + 0.48 * u, so + 0.07 * u, y_om + 0.22 * u)
                ctx.curve_to(so + 0.04 * u, y_om + 0.00 * u, wn + 0.22 * u, y_om - 0.06 * u, wn + 0.02 * u, y_om - 0.09 * u)
                ctx.curve_to(wn - 0.02 * u, y_om + 0.02 * u, cx + 0.08 * u, y_om + 0.07 * u, cx, y_om + 0.07 * u)
                ctx.curve_to(cx - 0.08 * u, y_om + 0.07 * u, -wn + 0.02 * u, y_om + 0.02 * u, -wn - 0.02 * u, y_om - 0.09 * u)
                ctx.close_path()
            vermelho = tipo.get("manto", "#b51c1f")
            forma(ctx, mozeta, vermelho, sombra=sombra_tras, brilho=lambda: elipse(ctx, f * 0.30 * u, y_om + 0.12 * u, 0.20 * u, 0.06 * u, f * 0.3),
                  lw=lw)
            set_cor(ctx, luz_de(vermelho, 0.25))
            for k in range(4):
                elipse(ctx, cx, y_om + 0.16 * u + k * 0.14 * u, 0.025 * u, 0.025 * u)
                ctx.fill()
            # cruz peitoral no cordao
            ctx.new_path()
            ctx.move_to(-0.14 * u, y_om + 0.02 * u)
            ctx.curve_to(-0.05 * u, y_om + 0.40 * u, f * 0.10 * u, y_om + 0.46 * u, f * 0.12 * u, y_om + 0.52 * u)
            ctx.move_to(0.16 * u, y_om + 0.02 * u)
            ctx.curve_to(0.18 * u, y_om + 0.30 * u, f * 0.14 * u, y_om + 0.46 * u, f * 0.12 * u, y_om + 0.52 * u)
            set_cor(ctx, "#c99a2e")
            ctx.set_line_width(lw * 0.6)
            ctx.stroke()
            set_cor(ctx, "#e6b84a")
            ctx.set_line_width(lw * 1.3)
            x0 = f * 0.12 * u
            ctx.move_to(x0, y_om + 0.52 * u)
            ctx.line_to(x0, y_om + 0.86 * u)
            ctx.move_to(x0 - 0.09 * u, y_om + 0.63 * u)
            ctx.line_to(x0 + 0.09 * u, y_om + 0.63 * u)
            ctx.stroke()
        if roupa == "manto":
            def capa():
                ctx.move_to(-wn - 0.02 * u, y_om - 0.09 * u)
                ctx.curve_to(-wn - 0.24 * u, y_om - 0.06 * u, -so - 0.06 * u, y_om + 0.02 * u, -so - 0.09 * u, y_om + 0.24 * u)
                ctx.curve_to(-so - 0.12 * u, y_om + 0.80 * u, -sq - 0.16 * u + sway, y_q + 0.40 * u, -sq - 0.12 * u + sway, y_q + 0.90 * u)
                ctx.curve_to(-0.30 * u + sway, y_q + 0.98 * u, cx - 0.12 * u + sway, y_q + 0.96 * u, cx - 0.10 * u + sway, y_q + 0.92 * u)
                ctx.curve_to(cx - 0.08 * u, y_q, cx - 0.06 * u, y_om + 0.50 * u, cx, y_om + 0.12 * u)
                ctx.curve_to(cx + 0.06 * u, y_om + 0.50 * u, cx + 0.08 * u, y_q, cx + 0.10 * u + sway, y_q + 0.92 * u)
                ctx.curve_to(cx + 0.12 * u + sway, y_q + 0.96 * u, 0.30 * u + sway, y_q + 0.98 * u, sq + 0.12 * u + sway, y_q + 0.90 * u)
                ctx.curve_to(sq + 0.16 * u + sway, y_q + 0.40 * u, so + 0.12 * u, y_om + 0.80 * u, so + 0.09 * u, y_om + 0.24 * u)
                ctx.curve_to(so + 0.06 * u, y_om + 0.02 * u, wn + 0.24 * u, y_om - 0.06 * u, wn + 0.02 * u, y_om - 0.09 * u)
                ctx.curve_to(wn - 0.02 * u, y_om + 0.02 * u, cx + 0.06 * u, y_om + 0.06 * u, cx, y_om + 0.06 * u)
                ctx.curve_to(cx - 0.06 * u, y_om + 0.06 * u, -wn + 0.02 * u, y_om + 0.02 * u, -wn - 0.02 * u, y_om - 0.09 * u)
                ctx.close_path()
            cm = tipo.get("manto", "#e7dcc2")
            forma(ctx, capa, cm, sombra=sombra_tras, lw=lw)
            dobras(cm, [(-f * 0.40 * u, y_om + 0.40 * u, -f * 0.46 * u, y_q, -f * 0.40 * u + sway, y_q + 0.80 * u),
                        (f * 0.36 * u, y_om + 0.50 * u, f * 0.42 * u, y_q, f * 0.36 * u + sway, y_q + 0.80 * u)])
            forma(ctx, lambda: elipse(ctx, cx, y_om + 0.10 * u, 0.07 * u, 0.07 * u), "#d6a43a", lw=lw * 0.6)
        if roupa == "habito":
            def touca_peito():
                ctx.move_to(-0.42 * u, y_om - 0.04 * u)
                ctx.curve_to(-0.48 * u, y_om + 0.30 * u, -0.22 * u, y_om + 0.48 * u, cx, y_om + 0.48 * u)
                ctx.curve_to(0.22 * u, y_om + 0.48 * u, 0.48 * u, y_om + 0.30 * u, 0.42 * u, y_om - 0.04 * u)
                ctx.curve_to(0.22 * u, y_om - 0.12 * u, -0.22 * u, y_om - 0.12 * u, -0.42 * u, y_om - 0.04 * u)
                ctx.close_path()
            forma(ctx, touca_peito, "#f6f2ea", sombra=lambda: ctx.rectangle(-u, y_om + 0.30 * u, 2 * u, u), lw=lw)
    elif roupa in ("tunica",):
        if baixo:
            def tunica_baixo():
                yc = y_q - 0.34 * u
                ctx.move_to(-sw - 0.01 * u, yc)
                ctx.line_to(sw + 0.01 * u, yc)
                ctx.curve_to(sw + 0.06 * u, y_q + 0.30 * u, sq + 0.12 * u + sway * 0.3, y_q + 0.80 * u, sq + 0.14 * u + sway * 0.5, y_q + 1.05 * u)
                ctx.curve_to(0.25 * u + sway * 0.5, y_q + 1.09 * u, -0.25 * u + sway * 0.5, y_q + 1.09 * u, -sq - 0.14 * u + sway * 0.5, y_q + 1.05 * u)
                ctx.curve_to(-sq - 0.12 * u + sway * 0.3, y_q + 0.80 * u, -sw - 0.06 * u, y_q + 0.30 * u, -sw - 0.01 * u, yc)
                ctx.close_path()
            forma(ctx, tunica_baixo, cor, sombra=sombra_tras, lw=lw)
            dobras(cor, [(-0.16 * u, y_q + 0.10 * u, -0.20 * u, y_q + 0.55 * u, -0.22 * u + sway * 0.4, y_q + 0.98 * u),
                         (f * 0.14 * u, y_q + 0.10 * u, f * 0.20 * u, y_q + 0.55 * u, f * 0.24 * u + sway * 0.4, y_q + 0.98 * u)], alfa=0.6)
        if cima:
            forma(ctx, lambda: tronco(0.15, 0.04), cor, sombra=sombra_tras, brilho=brilho_ombro, cor_brilho=luz_de(cor, 0.22), lw=lw)
            dobras_tronco(cor)
            gola_linha(cor, 0.15)
            dobras(cor, [(cx, y_om + 0.20 * u, cx, y_om + 0.27 * u, cx + f * 0.01 * u, y_om + 0.34 * u)], alfa=0.9, larg=0.6)
            yb0 = y_q - 0.19 * u
            def cinto():
                ctx.move_to(-sw - 0.04 * u, yb0)
                ctx.curve_to(-0.2 * u, yb0 + 0.04 * u, 0.2 * u, yb0 + 0.04 * u, sw + 0.04 * u, yb0)
                ctx.line_to(sw + 0.04 * u, yb0 + 0.14 * u)
                ctx.curve_to(0.2 * u, yb0 + 0.18 * u, -0.2 * u, yb0 + 0.18 * u, -sw - 0.04 * u, yb0 + 0.14 * u)
                ctx.close_path()
            ccinto = tipo.get("cinto", "#6a4a28")
            forma(ctx, cinto, ccinto, sombra=lambda: ctx.rectangle(-u, yb0 + 0.10 * u, 2 * u, u), lw=lw * 0.8)
            forma(ctx, lambda: ctx.rectangle(cx + f * 0.02 * u - 0.07 * u, yb0 + 0.015 * u, 0.14 * u, 0.13 * u), "#d9b25a",
                  sombra=lambda: ctx.rectangle(-u, yb0 + 0.10 * u, 2 * u, u), lw=lw * 0.6)
    elif not cima:
        if roupa == "moderno":
            def calca():
                ctx.move_to(-sw - 0.02 * u, y_q - 0.12 * u)
                ctx.line_to(sw + 0.02 * u, y_q - 0.12 * u)
                ctx.line_to(sq + 0.04 * u, y_q + 0.55 * u)
                ctx.line_to(-sq - 0.04 * u, y_q + 0.55 * u)
                ctx.close_path()
            forma(ctx, calca, tipo.get("calca", cor), sombra=sombra_tras, lw=lw)
        return
    elif roupa == "casaca":
        def abas():
            ctx.move_to(-sw - 0.01 * u, y_q - 0.25 * u)
            ctx.line_to(sw + 0.01 * u, y_q - 0.25 * u)
            ctx.curve_to(sw + 0.10 * u, y_q + 0.40 * u, sq + 0.20 * u + sway * 0.4, y_q + 0.90 * u, sq + 0.22 * u + sway * 0.4, y_q + 1.10 * u)
            ctx.curve_to(0.3 * u + sway * 0.4, y_q + 1.14 * u, -0.3 * u + sway * 0.4, y_q + 1.14 * u, -sq - 0.22 * u + sway * 0.4, y_q + 1.10 * u)
            ctx.curve_to(-sq - 0.20 * u + sway * 0.4, y_q + 0.90 * u, -sw - 0.10 * u, y_q + 0.40 * u, -sw - 0.01 * u, y_q - 0.25 * u)
            ctx.close_path()
        forma(ctx, abas, cor, sombra=sombra_tras, lw=lw)
        dobras(cor, [(cx, y_q + 0.10 * u, cx, y_q + 0.60 * u, cx + sway * 0.4, y_q + 1.08 * u)], alfa=0.9, larg=0.7)
        forma(ctx, lambda: tronco(0.08, 0.10), cor, sombra=sombra_tras, lw=lw)
        def colete():
            ctx.move_to(cx - 0.17 * u, y_om + 0.04 * u)
            ctx.line_to(cx + 0.19 * u, y_om + 0.04 * u)
            ctx.line_to(cx + 0.25 * u, y_q + 0.22 * u)
            ctx.curve_to(cx + 0.10 * u, y_q + 0.30 * u, cx - 0.08 * u, y_q + 0.30 * u, cx - 0.23 * u, y_q + 0.22 * u)
            ctx.close_path()
        forma(ctx, colete, tipo.get("colete", "#e0cfa2"), sombra=lambda: ctx.rectangle(cx - u, y_q, 2 * u, 0.5 * u), lw=lw * 0.8)
        set_cor(ctx, "#e8c04a")
        for k in range(4):
            elipse(ctx, cx + 0.02 * u, y_om + 0.36 * u + k * 0.26 * u, 0.035 * u, 0.035 * u)
            ctx.fill()
        for s in (-1, 1):
            def lapela(s=s):
                ctx.move_to(cx + s * 0.17 * u, y_om + 0.02 * u)
                ctx.line_to(cx + s * 0.34 * u, y_om + 0.10 * u)
                ctx.line_to(cx + s * 0.25 * u, y_om + 0.62 * u)
                ctx.line_to(cx + s * 0.20 * u, y_om + 0.60 * u)
                ctx.close_path()
            forma(ctx, lapela, sombra_de(cor, 0.25), lw=lw * 0.7)
        def gravata():
            elipse(ctx, cx, y_om + 0.07 * u, 0.15 * u, 0.11 * u)
            ctx.new_sub_path()
            elipse(ctx, cx + f * 0.01 * u, y_om + 0.22 * u, 0.10 * u, 0.09 * u)
        forma(ctx, gravata, "#ffffff", sombra=lambda: ctx.rectangle(cx - u, y_om + 0.18 * u, 2 * u, u), lw=lw * 0.7)
    elif roupa == "sobretudo":
        def abas():
            ctx.move_to(-sw - 0.01 * u, y_q - 0.25 * u)
            ctx.line_to(sw + 0.01 * u, y_q - 0.25 * u)
            ctx.curve_to(sw + 0.10 * u, y_q + 0.50 * u, sq + 0.20 * u + sway * 0.3, y_q + 1.10 * u, sq + 0.22 * u + sway * 0.3, y_q + 1.30 * u)
            ctx.curve_to(0.3 * u + sway * 0.3, y_q + 1.34 * u, -0.3 * u + sway * 0.3, y_q + 1.34 * u, -sq - 0.22 * u + sway * 0.3, y_q + 1.30 * u)
            ctx.curve_to(-sq - 0.20 * u + sway * 0.3, y_q + 1.10 * u, -sw - 0.10 * u, y_q + 0.50 * u, -sw - 0.01 * u, y_q - 0.25 * u)
            ctx.close_path()
        forma(ctx, abas, cor, sombra=sombra_tras, lw=lw)
        forma(ctx, lambda: tronco(0.04, 0.10), cor, sombra=sombra_tras, lw=lw)
        dobras_tronco(cor)
        dobras(cor, [(cx + f * 0.06 * u, y_om + 0.10 * u, cx + f * 0.07 * u, y_q, cx + f * 0.08 * u + sway * 0.3, y_q + 1.28 * u)], alfa=0.9, larg=0.7)
        set_cor(ctx, "#1f1f22")
        for k in range(4):
            for s in (-1, 1):
                elipse(ctx, cx + f * 0.06 * u + s * 0.13 * u, y_om + 0.36 * u + k * 0.30 * u, 0.04 * u, 0.04 * u)
                ctx.fill()
        def gola_pele():
            ctx.move_to(-0.50 * u, y_om - 0.04 * u)
            ctx.curve_to(-0.30 * u, y_om - 0.16 * u, 0.30 * u, y_om - 0.16 * u, 0.50 * u, y_om - 0.04 * u)
            n = 6
            for i in range(n):
                x1 = 0.50 * u - (i + 1) * (1.00 * u / n)
                xm = (0.50 * u - i * (1.00 * u / n) + x1) / 2
                ctx.curve_to(xm + 0.05 * u, y_om + 0.26 * u, xm - 0.05 * u, y_om + 0.26 * u, x1, y_om + 0.14 * u)
            ctx.close_path()
        forma(ctx, gola_pele, "#6a5a48", sombra=lambda: ctx.rectangle(-u, y_om + 0.12 * u, 2 * u, u),
              brilho=lambda: elipse(ctx, f * 0.18 * u, y_om - 0.05 * u, 0.20 * u, 0.04 * u), lw=lw * 0.8)
    elif roupa in ("moderno",):
        forma(ctx, lambda: tronco(0.12, 0.10), cor, sombra=sombra_tras, lw=lw)
        dobras_tronco(cor)
        gola_linha(cor, 0.12, 1.8)
    else:
        forma(ctx, lambda: tronco(0.14, 0.10), cor, sombra=sombra_tras, lw=lw)
        dobras_tronco(cor)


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
