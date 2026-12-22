"""Motor 'livro ilustrado' do documentario de Natal: personagens com roupas, rosto expressivo e boca que mexe
quando a voz deles fala; cenarios pintados (Nazare, Belem, campos, templo...), luz e brilho.
Reaproveita do palito.py o sistema de poses/acoes e a camera; o desenho e todo novo."""
import math
import random

import cairocffi as cairo
import numpy as np

import palito as P

W, H = 1920, 1080
CHAO = 930
TINTA_N = (0.17, 0.12, 0.10)


def rgb(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def mix(c1, c2, k):
    return tuple(a + (b - a) * k for a, b in zip(c1, c2))


def escurece(c, k=0.25):
    return (c[0] * (1 - k), c[1] * (1 - k), c[2] * (1 - k), c[3] if len(c) > 3 else 1)


def clareia(c, k=0.25):
    return (c[0] + (1 - c[0]) * k, c[1] + (1 - c[1]) * k, c[2] + (1 - c[2]) * k, c[3] if len(c) > 3 else 1)


def preencher(ctx, caminho, cor, contorno=None, lw=3.0):
    caminho()
    if cor is None:                      # so o contorno
        ctx.set_source_rgba(*contorno)
        ctx.set_line_width(lw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
        return
    ctx.set_source_rgba(*cor)
    if contorno:
        ctx.fill_preserve()
        ctx.set_source_rgba(*contorno)
        ctx.set_line_width(lw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    else:
        ctx.fill()


def gradiente_v(ctx, x0, y0, x1, y1, paradas):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for pos, c in paradas:
        g.add_color_stop_rgba(pos, *c)
    return g


def brilho_radial(ctx, x, y, r, cor, alfa=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, cor[0], cor[1], cor[2], alfa)
    g.add_color_stop_rgba(0.35, cor[0], cor[1], cor[2], alfa * 0.45)
    g.add_color_stop_rgba(1, cor[0], cor[1], cor[2], 0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def curva_suave(ctx, pts, fechar=True):
    """caminho suave (Catmull-Rom -> Bezier) passando pelos pontos"""
    n = len(pts)
    if n < 3:
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        return
    ctx.move_to(*pts[0])
    rng = range(n) if fechar else range(n - 1)
    for i in rng:
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        if not fechar:
            p0 = pts[max(i - 1, 0)]
            p3 = pts[min(i + 2, n - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        ctx.curve_to(*c1, *c2, *p2)
    if fechar:
        ctx.close_path()


# ====================================================================== personagens
PELES = {"clara": "#eac09a", "media": "#cf9a6f", "morena": "#b07a52", "escura": "#8a5a3a"}
DN = dict(r=40, pescoco=6, tronco=100, braco=54, antebraco=48, coxa=62, canela=60)

TIPOS = {
    "maria": dict(pele="media", roupa="#efe6d2", manto="#3f6fb5", veu="#3f6fb5", cabelo="#3a2416", cor_tag="#5b8fd6"),
    "jose": dict(pele="media", roupa="#8b6b4b", faixa="#5a4434", manto="#6c573f", cabelo="#3b2a1c", barba="#4f3826",
                 lenco="#cdb88f", cor_tag="#c08a52"),
    "anjo": dict(pele="clara", roupa="#fbf7ee", faixa="#e6c463", cabelo="#e2bf63", asas=True, aura=True, cor_tag="#e6c463"),
    "zacarias": dict(pele="media", roupa="#ece4d0", manto="#7a5a9a", faixa="#4f6fa8", turbante="#f3ecd9", barba="#dcd6ca",
                     cabelo="#dcd6ca", idoso=True, cor_tag="#9b7ac0"),
    "isabel": dict(pele="media", roupa="#a7727d", manto="#7d5560", veu="#e6d6b8", cabelo="#a7a39c", idoso=True,
                   cor_tag="#c98a96"),
    "simeao": dict(pele="media", roupa="#ddd3bd", manto="#8a7a62", lenco="#efe7d4", barba="#f0eee8", cabelo="#f0eee8",
                   idoso=True, cor_tag="#b9a98e"),
    "ana": dict(pele="media", roupa="#7f6d5c", manto="#5e5043", veu="#cfc3ad", cabelo="#bdb8b0", idoso=True,
                cor_tag="#a89580"),
    "pastor1": dict(pele="morena", roupa="#a5835b", listras="#6f5234", lenco="#dccaa2", faixa="#5b4330", barba="#4a3424",
                    cabelo="#3a2a1c", jovem=True, cor_tag="#c9a36b"),
    "pastor2": dict(pele="morena", roupa="#7f8c6a", listras="#55603f", lenco="#c9b78f", faixa="#4a3a2a", barba="#5a4030",
                    cabelo="#3b2c20", barrigudo=True, cor_tag="#9fb07e"),
    "pastor3": dict(pele="media", roupa="#8a6f8a", listras="#5e4a5e", lenco="#d6c7a6", faixa="#4a3a2a", barba="#d8d2c8",
                    cabelo="#d8d2c8", idoso=True, cor_tag="#a88aa8"),
    "herodes": dict(pele="media", roupa="#5a2a86", manto="#b88a1b", faixa="#e0b84a", coroa=True, barba="#2a2420",
                    cabelo="#2a2420", cor_tag="#8a5ab8"),
    "mago1": dict(pele="media", roupa="#2f6f6a", manto="#b8862a", turbante="#e8d9b0", joia="#d43a3a", barba="#d8d2c8",
                  cabelo="#d8d2c8", idoso=True, cor_tag="#4fa39c"),
    "mago2": dict(pele="escura", roupa="#8a2f3a", manto="#d6a93a", turbante="#2f3f7a", joia="#3ad46a", barba="#3a2c22",
                  cabelo="#1e1814", cor_tag="#c0505e"),
    "mago3": dict(pele="clara", roupa="#3b4f8f", manto="#7a3f8f", turbante="#f0c040", joia="#40a0f0", jovem=True,
                  cabelo="#5a3a20", cor_tag="#6a7fd0"),
    "soldado": dict(pele="media", roupa="#a8322a", faixa="#6a4a2a", capacete=True, cor_tag="#c0504a"),
    "augusto": dict(pele="clara", roupa="#f2efe6", manto="#7a2a6a", louros=True, cabelo="#6a5040", cor_tag="#a05090"),
    "escriba": dict(pele="media", roupa="#d8cbaa", manto="#4f5f7f", turbante="#efe6d0", barba="#6a5a4a", cabelo="#6a5a4a",
                    cor_tag="#7f8fb0"),
    "aldea": dict(pele="media", roupa="#b8876a", veu="#d9c7a1", cabelo="#2a1a10", cor_tag="#c09070"),
    "aldeao": dict(pele="morena", roupa="#7a6a50", lenco="#cbb894", barba="#2a2018", cabelo="#2a2018", cor_tag="#9a8a6a"),
    "menino": dict(pele="media", roupa="#c9b48a", cabelo="#2a1a10", crianca=True, cor_tag="#c9b48a"),
}


def boca_falando(t, falas, semente):
    """abre/fecha a boca enquanto a voz do personagem esta falando (ritmo de silabas ~7 por segundo)"""
    for a, b in falas or ():
        if a <= t <= b:
            r = random.Random(int(t * 7.3) * 31 + semente)
            return 0.25 + 0.75 * r.random()
    return 0.0


def piscando(t, semente):
    per = 3.2 + (semente % 17) / 10
    u = (t + (semente % 7) * 0.37) % per
    return u < 0.12


def desenhar_figura(ctx, ator, t, quadro, luz=None):
    """desenha um personagem 'livro ilustrado'; devolve pontos uteis (cabeca, maos)"""
    tipo = dict(TIPOS.get(ator.get("tipo_p", "aldeao"), TIPOS["aldeao"]))
    tipo.update(ator.get("visual", {}))
    pose, x, f, olhos, boca, acao = P.estado_ator(ator, t)
    _seg = ator.get("segura")
    for ac in sorted(ator.get("acoes", []), key=lambda a_: a_["t"]):
        if ac["t"] <= t and "segura" in ac:
            _seg = ac["segura"]
    if _seg in ("bebe", "cordeiro", "bebe_maior") and acao in ("parado", "falar", "andar", "pensar", "cantar", "chorar", "sentar"):
        nina = 4 * math.sin(t * 1.6)
        pose = dict(pose, ombro_e=22 + nina, cotovelo_e=104, ombro_d=34 + nina, cotovelo_d=92)
    s = ator.get("escala", 1.0) * (0.72 if tipo.get("crianca") else 1.0)
    chao = ator.get("chao", CHAO)
    flutua = ator.get("flutua", tipo.get("asas", False))
    sem = hash(ator["id"]) & 0xffff
    D = {k: v * s for k, v in DN.items()}
    quadril = (0.0, 0.0)
    pesc = P.ponto(quadril, 180 - pose["torso"], D["tronco"], f)
    ombro = P.ponto(quadril, 180 - pose["torso"], D["tronco"] - 10 * s, f)
    cab = P.ponto(pesc, 180 - pose["torso"] - pose["cabeca"], D["pescoco"] + D["r"], f)
    bra = {}
    for lado in ("e", "d"):
        cot = P.ponto(ombro, pose[f"ombro_{lado}"], D["braco"], f)
        mao = P.ponto(cot, pose[f"ombro_{lado}"] + pose[f"cotovelo_{lado}"], D["antebraco"], f)
        bra[lado] = (cot, mao)
    per = {}
    for lado in ("e", "d"):
        joe = P.ponto(quadril, pose[f"quadril_{lado}"], D["coxa"], f)
        pe = P.ponto(joe, pose[f"quadril_{lado}"] + pose[f"joelho_{lado}"], D["canela"], f)
        per[lado] = (joe, pe)
    base_y = max(per["e"][1][1], per["d"][1][1])
    oy = chao - base_y + pose["y"] * s
    if flutua:
        oy += -38 * s + 9 * s * math.sin(t * 2.1 + sem)
    ox = x + pose["dx"] * f * s

    def m(p):
        return (p[0] + ox, p[1] + oy)

    pele = rgb(PELES.get(tipo.get("pele"), PELES["media"]))
    roupa = rgb(tipo.get("roupa", "#9a7a5a"))
    manto = rgb(tipo["manto"]) if tipo.get("manto") else None
    lw = 3.2 * max(0.6, s)
    contorno = escurece(roupa, 0.55)
    gordo = 1.18 if tipo.get("barrigudo") else 1.0

    # ---------------- aura e asas (anjo)
    if tipo.get("aura"):
        c = m(pesc)
        pul = 1 + 0.05 * math.sin(t * 3)
        brilho_radial(ctx, c[0], c[1] + 10 * s, 330 * s * pul, rgb("#fff3c4"), 0.55)
    if tipo.get("asas"):
        c = m(P.ponto(quadril, 180 - pose["torso"], D["tronco"] - 24 * s, f))
        bat = math.sin(t * 2.4 + sem) * 6
        for k, (lado, esc) in enumerate(((-1, 1.0), (1, 0.82))):
            ctx.save()
            ctx.translate(*c)
            ctx.rotate(math.radians(-f * (28 + bat) * lado * 0.6))
            ctx.scale(-f * esc, 1)
            def asa():
                ctx.move_to(0, 0)
                ctx.curve_to(60 * s, -150 * s, 190 * s, -170 * s, 250 * s, -120 * s)
                ctx.curve_to(210 * s, -90 * s, 220 * s, -60 * s, 170 * s, -40 * s)
                ctx.curve_to(190 * s, -10 * s, 150 * s, 20 * s, 110 * s, 30 * s)
                ctx.curve_to(100 * s, 60 * s, 50 * s, 70 * s, 0, 30 * s)
                ctx.close_path()
            preencher(ctx, asa, (1, 0.99, 0.95, 0.96 if k == 0 else 0.88), rgb("#d9b65a"), 3 * s)
            ctx.set_source_rgba(*rgb("#e7cf8a", 0.8))
            ctx.set_line_width(2.2 * s)
            for j in range(4):
                ctx.move_to(40 * s + j * 40 * s, -20 * s - j * 18 * s)
                ctx.curve_to(80 * s + j * 40 * s, -60 * s - j * 20 * s, 120 * s + j * 30 * s, -80 * s - j * 10 * s,
                             160 * s + j * 22 * s, -90 * s - j * 5 * s)
                ctx.stroke()
            ctx.restore()

    # ---------------- manto atras do corpo
    if manto and not tipo.get("veu"):
        a = m(P.ponto(ombro, 180, 4 * s, f))
        pb = m(per["e"][1])
        pd = m(per["d"][1])
        hem_y = max(pb[1], pd[1]) - 8 * s
        def capa():
            ctx.move_to(a[0] - 34 * s * gordo, a[1])
            ctx.curve_to(a[0] - 60 * s, a[1] + 120 * s, a[0] - 70 * s, hem_y - 60 * s, a[0] - 64 * s * f, hem_y)
            ctx.line_to(a[0] + 50 * s * f, hem_y + 4 * s)
            ctx.curve_to(a[0] + 64 * s, hem_y - 80 * s, a[0] + 56 * s, a[1] + 100 * s, a[0] + 34 * s * gordo, a[1])
            ctx.close_path()
        preencher(ctx, capa, escurece(manto, 0.12), escurece(manto, 0.5), lw)

    # ---------------- braco de tras
    def braco(lado, frente):
        cot, mao = bra[lado]
        cor_m = escurece(roupa, 0.08 if frente else 0.22)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        o = m(ombro)
        ctx.move_to(*o)
        ctx.line_to(*m(cot))
        ctx.line_to(*m(mao))
        ctx.set_source_rgba(*contorno)
        ctx.set_line_width(24 * s + 2 * lw)
        ctx.stroke_preserve()
        ctx.set_source_rgba(*cor_m)
        ctx.set_line_width(24 * s)
        ctx.stroke()
        h = m(mao)
        preencher(ctx, lambda: ctx.arc(h[0], h[1], 10.5 * s, 0, 2 * math.pi), pele, escurece(pele, 0.45), lw * 0.8)
        return h

    mao_tras = braco("e", False)

    # ---------------- pes
    for lado in ("e", "d"):
        p = m(per[lado][1])
        preencher(ctx, lambda: (ctx.save(), ctx.translate(p[0] + 8 * s * f, p[1] - 5 * s), ctx.scale(1.7, 0.75),
                                ctx.arc(0, 0, 9 * s, 0, 2 * math.pi), ctx.restore()), rgb("#5a3e2b"), None)

    # ---------------- corpo (tunica longa)
    sh = m(ombro)
    qd = m(quadril)
    pe_t, pe_f = m(per["e"][1]), m(per["d"][1])
    jo_t, jo_f = m(per["e"][0]), m(per["d"][0])
    largura = (30 * s) * gordo
    ang_t = math.radians(pose["torso"]) * f
    ux, uy = math.cos(ang_t), math.sin(ang_t)          # eixo dos ombros
    ombro_a = (sh[0] - ux * largura * 0.9, sh[1] - uy * largura * 0.9)
    ombro_b = (sh[0] + ux * largura * 0.9, sh[1] + uy * largura * 0.9)
    cint_a = (qd[0] - ux * largura * 1.05, qd[1] - uy * largura)
    cint_b = (qd[0] + ux * largura * 1.05, qd[1] + uy * largura)
    xs = sorted([pe_t[0], pe_f[0], jo_t[0], jo_f[0]])
    hem_y = max(pe_t[1], pe_f[1]) - 12 * s
    ajoelhado = abs(jo_t[1] - pe_t[1]) < 20 * s or abs(jo_f[1] - pe_f[1]) < 20 * s
    if ajoelhado:
        hem_a = (min(xs) - 18 * s, hem_y)
        hem_b = (max(xs) + 18 * s, hem_y)
    else:
        abre = max(0, (xs[-1] - xs[0]) - 20 * s)
        hem_a = (min(cint_a[0], (pe_t[0] + pe_f[0]) / 2 - 38 * s * gordo - abre * 0.5), hem_y)
        hem_b = (max(cint_b[0], (pe_t[0] + pe_f[0]) / 2 + 38 * s * gordo + abre * 0.5), hem_y)
    onda = 4 * s * math.sin(t * 2.0 + sem)

    def tunica():
        ctx.move_to(*ombro_a)
        ctx.curve_to(ombro_a[0] - 6 * s, ombro_a[1] + 30 * s, cint_a[0] - 8 * s * gordo, cint_a[1] - 30 * s, *cint_a)
        ctx.curve_to(cint_a[0] - 8 * s, cint_a[1] + 40 * s, hem_a[0] + 4 * s, hem_a[1] - 40 * s, hem_a[0] + onda, hem_a[1])
        ctx.curve_to(hem_a[0] + 30 * s, hem_a[1] + 6 * s, hem_b[0] - 30 * s, hem_b[1] + 6 * s, hem_b[0] + onda, hem_b[1])
        ctx.curve_to(hem_b[0] - 4 * s, hem_b[1] - 40 * s, cint_b[0] + 8 * s, cint_b[1] + 40 * s, *cint_b)
        ctx.curve_to(cint_b[0] + 8 * s * gordo, cint_b[1] - 30 * s, ombro_b[0] + 6 * s, ombro_b[1] + 30 * s, *ombro_b)
        ctx.close_path()

    preencher(ctx, tunica, roupa, contorno, lw)
    # sombra lateral e dobras
    ctx.save()
    tunica()
    ctx.clip()
    g = gradiente_v(ctx, hem_a[0], 0, hem_b[0], 0, [(0, (0, 0, 0, 0.0)), (0.62, (0, 0, 0, 0.0)), (1, (0, 0, 0, 0.18))])
    ctx.set_source(g)
    ctx.paint()
    if tipo.get("listras"):
        cl = rgb(tipo["listras"], 0.85)
        for k in (-0.55, 0.55):
            ctx.move_to(sh[0] + k * largura, sh[1])
            ctx.line_to(sh[0] + k * largura * 1.4, hem_y + 10 * s)
            ctx.set_source_rgba(*cl)
            ctx.set_line_width(9 * s)
            ctx.stroke()
    ctx.set_source_rgba(*escurece(roupa, 0.3)[:3], 0.45)
    ctx.set_line_width(2.2 * s)
    for k in (-0.35, 0.3):
        ctx.move_to(qd[0] + k * largura, qd[1] + 18 * s)
        ctx.curve_to(qd[0] + k * largura * 1.2, qd[1] + 70 * s, qd[0] + k * largura * 1.4, hem_y - 40 * s,
                     qd[0] + k * largura * 1.6, hem_y - 6 * s)
        ctx.stroke()
    ctx.restore()
    # faixa na cintura
    if tipo.get("faixa"):
        cf = rgb(tipo["faixa"])
        ctx.move_to(cint_a[0] + 3 * s, cint_a[1] - 4 * s)
        ctx.line_to(cint_b[0] - 3 * s, cint_b[1] - 4 * s)
        ctx.set_source_rgba(*cf)
        ctx.set_line_width(11 * s)
        ctx.set_line_cap(cairo.LINE_CAP_BUTT)
        ctx.stroke()
    # manto (frente): tira caindo do ombro
    if manto and not tipo.get("veu"):
        ctx.move_to(ombro_a[0] + 4 * s, ombro_a[1] - 2 * s)
        ctx.curve_to(ombro_a[0] + 18 * s, ombro_a[1] + 60 * s, cint_a[0] + 6 * s, cint_a[1] + 30 * s, cint_a[0] + 10 * s,
                     hem_y - 30 * s)
        ctx.set_source_rgba(*manto)
        ctx.set_line_width(16 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()

    # ---------------- cabeca
    c = m(cab)
    r = D["r"]
    cabelo = rgb(tipo.get("cabelo", "#3a2a1a"))
    # pescoco
    pn = m(pesc)
    ctx.move_to(*pn)
    ctx.line_to(c[0], c[1] + r * 0.6)
    ctx.set_source_rgba(*escurece(pele, 0.12))
    ctx.set_line_width(16 * s)
    ctx.stroke()
    # veu/manto sobre a cabeca (Maria, Isabel...) - parte de tras
    veu = tipo.get("veu")
    if veu:
        cv = rgb(veu if isinstance(veu, str) else tipo.get("manto", "#3f6fb5"))
        def veu_tras():
            ctx.move_to(c[0] - f * 4 * s, c[1] - r * 1.18)
            ctx.curve_to(c[0] - f * 1.25 * r, c[1] - r * 1.1, c[0] - f * 1.55 * r, c[1] + r * 0.4, c[0] - f * 1.25 * r, c[1] + r * 1.4)
            ctx.curve_to(c[0] - f * 1.6 * r, c[1] + r * 2.6, c[0] - f * 1.3 * r, hem_y - r * 1.2 - c[1] + c[1], c[0] - f * 1.05 * r,
                         min(hem_y - 20 * s, c[1] + r * 4.6))
            ctx.line_to(c[0] + f * 0.6 * r, min(hem_y - 30 * s, c[1] + r * 4.2))
            ctx.curve_to(c[0] + f * 0.95 * r, c[1] + r * 2.2, c[0] + f * 1.2 * r, c[1] + r * 0.9, c[0] + f * 1.05 * r, c[1] - r * 0.2)
            ctx.curve_to(c[0] + f * 0.95 * r, c[1] - r * 1.0, c[0] + f * 0.4 * r, c[1] - r * 1.2, c[0] - f * 4 * s, c[1] - r * 1.18)
            ctx.close_path()
        preencher(ctx, veu_tras, escurece(cv, 0.08), escurece(cv, 0.5), lw)
    elif not tipo.get("lenco") and not tipo.get("turbante") and not tipo.get("capacete"):
        # cabelo de tras
        preencher(ctx, lambda: ctx.arc(c[0] - f * r * 0.12, c[1] - r * 0.05, r * 1.04, 0, 2 * math.pi), cabelo, None)
    # rosto
    preencher(ctx, lambda: ctx.arc(c[0], c[1], r, 0, 2 * math.pi), pele, escurece(pele, 0.45), lw)
    ctx.save()
    ctx.arc(c[0], c[1], r, 0, 2 * math.pi)
    ctx.clip()
    g = cairo.RadialGradient(c[0] + f * r * 0.35, c[1] - r * 0.35, r * 0.2, c[0], c[1], r * 1.2)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.16)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.14)
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()
    # orelha
    if not veu:
        preencher(ctx, lambda: (ctx.save(), ctx.translate(c[0] - f * r * 0.58, c[1] + r * 0.1), ctx.scale(0.75, 1.0),
                                ctx.arc(0, 0, r * 0.17, 0, 2 * math.pi), ctx.restore()), pele, escurece(pele, 0.4), lw * 0.6)
        ctx.arc(c[0] - f * r * 0.58, c[1] + r * 0.1, r * 0.08, -0.6 * math.pi, 0.6 * math.pi)
        ctx.set_source_rgba(*escurece(pele, 0.35))
        ctx.set_line_width(1.6 * s)
        ctx.stroke()
    # cabelo da frente / franja
    if not veu and not tipo.get("lenco") and not tipo.get("turbante") and not tipo.get("capacete"):
        def franja():
            ctx.arc(c[0], c[1], r * 1.02, math.pi * 1.05, math.pi * 1.95)
            ctx.curve_to(c[0] + r * 0.7, c[1] - r * 0.45, c[0] + r * 0.1 * f, c[1] - r * 0.75, c[0] - r * 0.95, c[1] - r * 0.25)
            ctx.close_path()
        preencher(ctx, franja, cabelo, None)
    # barba
    if tipo.get("barba"):
        cb = rgb(tipo["barba"])
        def barba():
            ctx.move_to(c[0] - f * r * 0.66, c[1] + r * 0.22)
            ctx.curve_to(c[0] - f * r * 0.72, c[1] + r * 0.95, c[0] + f * r * 0.05, c[1] + r * 1.42, c[0] + f * r * 0.5, c[1] + r * 1.0)
            ctx.curve_to(c[0] + f * r * 0.78, c[1] + r * 0.78, c[0] + f * r * 0.86, c[1] + r * 0.55, c[0] + f * r * 0.8, c[1] + r * 0.42)
            ctx.curve_to(c[0] + f * r * 0.62, c[1] + r * 0.74, c[0] + f * r * 0.22, c[1] + r * 0.76, c[0] + f * r * 0.12, c[1] + r * 0.56)
            ctx.curve_to(c[0] - f * r * 0.1, c[1] + r * 0.5, c[0] - f * r * 0.4, c[1] + r * 0.42, c[0] - f * r * 0.66, c[1] + r * 0.22)
            ctx.close_path()
        preencher(ctx, barba, cb, escurece(cb, 0.35), lw * 0.7)
        # bigode
        ctx.move_to(c[0] + f * r * 0.18, c[1] + r * 0.44)
        ctx.curve_to(c[0] + f * r * 0.35, c[1] + r * 0.36, c[0] + f * r * 0.55, c[1] + r * 0.36, c[0] + f * r * 0.72, c[1] + r * 0.44)
        ctx.set_source_rgba(*cb)
        ctx.set_line_width(5.5 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    # olhos
    ex = c[0] + f * r * 0.36
    ey = c[1] - r * 0.08
    fechado = piscando(t, sem) or olhos in ("fechados", "apertados")
    surpreso = acao in ("susto",) or olhos == "arregalados"
    for k, dx in enumerate((-0.38 * r, 0.12 * r)):
        px = ex + f * dx
        if fechado:
            ctx.move_to(px - 6 * s, ey)
            ctx.curve_to(px - 3 * s, ey + 4 * s, px + 3 * s, ey + 4 * s, px + 6 * s, ey)
            ctx.set_source_rgba(*TINTA_N, 1)
            ctx.set_line_width(2.6 * s)
            ctx.stroke()
        else:
            rr = 6.2 * s * (1.25 if surpreso else 1.0)
            preencher(ctx, lambda: (ctx.save(), ctx.translate(px, ey), ctx.scale(0.82, 1.0), ctx.arc(0, 0, rr, 0, 2 * math.pi),
                                    ctx.restore()), TINTA_N + (1,), None)
            preencher(ctx, lambda: ctx.arc(px + f * 1.8 * s, ey - 2.2 * s, 1.9 * s, 0, 2 * math.pi), (1, 1, 1, 0.95), None)
    # sobrancelhas
    triste = boca == "triste" or acao == "chorar"          # rezar e sereno, nao triste
    for dx in (-0.38 * r, 0.12 * r):
        px = ex + f * dx
        lev = -11 * s if surpreso else (-8 * s)
        inc = 3 * s if triste else (-3 * s if (acao in ("protesto", "bater") or boca == "dentes") else 0.8 * s)
        ctx.move_to(px - 6 * s, ey + lev + (inc if dx < 0 else -inc) * f * 0)
        ctx.line_to(px + 6 * s, ey + lev - inc)
        ctx.set_source_rgba(*escurece(cabelo, 0.2)[:3], 0.9)
        ctx.set_line_width(2.8 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    # nariz
    nx = c[0] + f * r * 0.62
    ctx.move_to(nx - f * 2 * s, c[1] + r * 0.02)
    ctx.curve_to(nx + f * 6 * s, c[1] + r * 0.18, nx + f * 3 * s, c[1] + r * 0.3, nx - f * 3 * s, c[1] + r * 0.28)
    ctx.set_source_rgba(*escurece(pele, 0.4))
    ctx.set_line_width(2.4 * s)
    ctx.stroke()
    # bochecha
    preencher(ctx, lambda: (ctx.save(), ctx.translate(c[0] + f * r * 0.22, c[1] + r * 0.32), ctx.scale(1.3, 0.8),
                            ctx.arc(0, 0, 6 * s, 0, 2 * math.pi), ctx.restore()), (0.92, 0.45, 0.42, 0.28), None)
    # boca
    abre = boca_falando(t, ator.get("falas"), sem)
    mx, my = c[0] + f * r * 0.42, c[1] + r * 0.5
    if tipo.get("barba"):
        my -= r * 0.02
    if abre > 0:
        hh = (3 + 8 * abre) * s
        preencher(ctx, lambda: (ctx.save(), ctx.translate(mx, my), ctx.scale(1.0, hh / (7 * s)),
                                ctx.arc(0, 0, 7 * s, 0, 2 * math.pi), ctx.restore()), (0.35, 0.12, 0.12, 1), None)
    elif surpreso or boca == "aberta":
        preencher(ctx, lambda: ctx.arc(mx, my + 2 * s, 5.5 * s, 0, 2 * math.pi), (0.35, 0.12, 0.12, 1), None)
    else:
        sorri = -1 if triste else 1
        ctx.move_to(mx - 8 * s, my)
        ctx.curve_to(mx - 3 * s, my + 5 * s * sorri, mx + 3 * s, my + 5 * s * sorri, mx + 8 * s, my - 1 * s)
        ctx.set_source_rgba(0.45, 0.18, 0.15, 1)
        ctx.set_line_width(2.6 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    # cobertura da cabeca (frente)
    if veu:
        cv = rgb(veu if isinstance(veu, str) else tipo.get("manto", "#3f6fb5"))
        def veu_frente():
            ctx.move_to(c[0] - f * r * 1.05, c[1] + r * 0.5)
            ctx.curve_to(c[0] - f * r * 1.15, c[1] - r * 0.6, c[0] - f * r * 0.5, c[1] - r * 1.3, c[0] + f * r * 0.2, c[1] - r * 1.22)
            ctx.curve_to(c[0] + f * r * 0.85, c[1] - r * 1.12, c[0] + f * r * 1.12, c[1] - r * 0.6, c[0] + f * r * 1.02, c[1] - r * 0.1)
            ctx.curve_to(c[0] + f * r * 0.85, c[1] - r * 0.62, c[0] + f * r * 0.3, c[1] - r * 0.86, c[0] - f * r * 0.15, c[1] - r * 0.78)
            ctx.curve_to(c[0] - f * r * 0.62, c[1] - r * 0.6, c[0] - f * r * 0.72, c[1], c[0] - f * r * 0.62, c[1] + r * 0.5)
            ctx.close_path()
        preencher(ctx, veu_frente, cv, escurece(cv, 0.5), lw)
        # cabelo aparecendo
        preencher(ctx, lambda: (ctx.move_to(c[0] - f * r * 0.15, c[1] - r * 0.78),
                                ctx.curve_to(c[0] + f * r * 0.3, c[1] - r * 0.86, c[0] + f * r * 0.7, c[1] - r * 0.7, c[0] + f * r * 0.85, c[1] - r * 0.5),
                                ctx.curve_to(c[0] + f * r * 0.4, c[1] - r * 0.62, c[0], c[1] - r * 0.6, c[0] - f * r * 0.15, c[1] - r * 0.78)),
                  cabelo, None)
    elif tipo.get("lenco"):
        cl = rgb(tipo["lenco"])
        def lenco():
            ctx.move_to(c[0] - f * r * 1.15, c[1] + r * 1.1)
            ctx.curve_to(c[0] - f * r * 1.25, c[1] - r * 0.6, c[0] - f * r * 0.5, c[1] - r * 1.35, c[0] + f * r * 0.35, c[1] - r * 1.2)
            ctx.curve_to(c[0] + f * r * 0.95, c[1] - r * 1.05, c[0] + f * r * 1.1, c[1] - r * 0.55, c[0] + f * r * 0.95, c[1] - r * 0.35)
            ctx.line_to(c[0] - f * r * 0.55, c[1] - r * 0.42)
            ctx.curve_to(c[0] - f * r * 0.75, c[1] + r * 0.1, c[0] - f * r * 0.7, c[1] + r * 0.6, c[0] - f * r * 0.85, c[1] + r * 1.1)
            ctx.close_path()
        preencher(ctx, lenco, cl, escurece(cl, 0.5), lw)
        ctx.move_to(c[0] - f * r * 0.95, c[1] - r * 0.5)
        ctx.curve_to(c[0] - f * r * 0.2, c[1] - r * 0.62, c[0] + f * r * 0.5, c[1] - r * 0.55, c[0] + f * r * 1.0, c[1] - r * 0.42)
        ctx.set_source_rgba(*rgb("#5a4330"))
        ctx.set_line_width(6 * s)
        ctx.stroke()
    elif tipo.get("turbante"):
        ct = rgb(tipo["turbante"])
        preencher(ctx, lambda: (ctx.save(), ctx.translate(c[0] - f * r * 0.05, c[1] - r * 0.62), ctx.scale(1.18, 0.78),
                                ctx.arc(0, 0, r * 0.92, 0, 2 * math.pi), ctx.restore()), ct, escurece(ct, 0.45), lw)
        for k in range(3):
            ctx.move_to(c[0] - r * 0.9, c[1] - r * (0.35 + 0.25 * k))
            ctx.curve_to(c[0] - r * 0.3, c[1] - r * (0.15 + 0.25 * k), c[0] + r * 0.3, c[1] - r * (0.55 + 0.25 * k),
                         c[0] + r * 0.95, c[1] - r * (0.4 + 0.25 * k))
            ctx.set_source_rgba(*escurece(ct, 0.25)[:3], 0.7)
            ctx.set_line_width(2.4 * s)
            ctx.stroke()
        if tipo.get("joia"):
            jx, jy = c[0] + f * r * 0.35, c[1] - r * 0.78
            preencher(ctx, lambda: ctx.arc(jx, jy, 6.5 * s, 0, 2 * math.pi), rgb(tipo["joia"]), rgb("#f4d36a"), 2.5 * s)
    elif tipo.get("capacete"):
        cc = rgb("#b8a46a")
        preencher(ctx, lambda: (ctx.arc(c[0], c[1] - r * 0.1, r * 1.05, math.pi, 2 * math.pi), ctx.close_path()), cc, escurece(cc, 0.45), lw)
        preencher(ctx, lambda: (ctx.save(), ctx.translate(c[0], c[1] - r * 1.25), ctx.scale(1.4, 0.5), ctx.arc(0, 0, r * 0.5, 0, 2 * math.pi),
                                ctx.restore()), rgb("#c0392b"), escurece(rgb("#c0392b"), 0.45), lw * 0.8)
    if tipo.get("coroa") or tipo.get("louros"):
        if tipo.get("coroa"):
            cc = rgb("#e7b93a")
            def coroa():
                y0 = c[1] - r * 0.78
                ctx.move_to(c[0] - r * 0.82, y0)
                for k in range(5):
                    xa = c[0] - r * 0.82 + k * r * 0.41
                    ctx.line_to(xa + r * 0.2, y0 - r * 0.55)
                    ctx.line_to(xa + r * 0.41, y0)
                ctx.line_to(c[0] + r * 0.82, y0 + r * 0.22)
                ctx.line_to(c[0] - r * 0.82, y0 + r * 0.22)
                ctx.close_path()
            preencher(ctx, coroa, cc, escurece(cc, 0.45), lw)
        else:
            for k in range(7):
                a0 = math.pi * (1.1 + k * 0.12)
                px, py = c[0] + math.cos(a0) * r * 0.98, c[1] + math.sin(a0) * r * 0.98
                preencher(ctx, lambda: (ctx.save(), ctx.translate(px, py), ctx.rotate(a0 + 0.6), ctx.scale(1.6, 0.7),
                                        ctx.arc(0, 0, 5 * s, 0, 2 * math.pi), ctx.restore()), rgb("#5f8a3a"), None)
    # ---------------- objeto na mao e braco da frente
    segura = ator.get("segura")
    for ac in sorted(ator.get("acoes", []), key=lambda a_: a_["t"]):
        if ac["t"] <= t and "segura" in ac:
            segura = ac["segura"]
    colo = segura in ("bebe", "cordeiro", "bebe_maior")
    mao_frente = braco("d", True) if not colo else None
    if segura:
        desenhar_item(ctx, segura, mao_frente or m(bra["d"][1]), f, s, t, m(bra["e"][1]), c, ator)
    if colo:
        braco("d", True)
    return {"cabeca": c, "r": r, "mao": mao_frente, "f": f, "topo": (c[0], c[1] - r * 1.3)}


def desenhar_bebe(ctx, x, y, s, t, f=1, aura=True, olhos_abertos=False):
    """menino Jesus enrolado em panos"""
    if aura:
        brilho_radial(ctx, x, y - 6 * s, 120 * s, rgb("#fff1b8"), 0.55)
    pano = rgb("#f6efdc")
    preencher(ctx, lambda: (ctx.save(), ctx.translate(x, y), ctx.scale(1.0, 0.62), ctx.arc(0, 0, 46 * s, 0, 2 * math.pi), ctx.restore()),
              pano, rgb("#b8a98a"), 2.6 * s)
    ctx.set_source_rgba(*rgb("#d8ccb0"))
    ctx.set_line_width(2.4 * s)
    for k in (-14, 0, 14):
        ctx.move_to(x + k * s - 8 * s, y - 24 * s)
        ctx.curve_to(x + k * s, y - 6 * s, x + k * s + 2 * s, y + 10 * s, x + k * s + 10 * s, y + 24 * s)
        ctx.stroke()
    hx = x - f * 34 * s
    pele = rgb(PELES["media"])
    preencher(ctx, lambda: ctx.arc(hx, y - 4 * s, 19 * s, 0, 2 * math.pi), pele, escurece(pele, 0.4), 2.4 * s)
    for dx in (-6, 5):
        if olhos_abertos:
            preencher(ctx, lambda: ctx.arc(hx + dx * s, y - 7 * s, 2.4 * s, 0, 2 * math.pi), TINTA_N + (1,), None)
        else:
            ctx.move_to(hx + dx * s - 3.5 * s, y - 7 * s)
            ctx.curve_to(hx + dx * s - 1 * s, y - 4.5 * s, hx + dx * s + 1 * s, y - 4.5 * s, hx + dx * s + 3.5 * s, y - 7 * s)
            ctx.set_source_rgba(*TINTA_N, 1)
            ctx.set_line_width(1.8 * s)
            ctx.stroke()
    preencher(ctx, lambda: ctx.arc(hx, y + 4 * s, 2.4 * s, 0, 2 * math.pi), (0.85, 0.45, 0.42, 0.9), None)


def desenhar_item(ctx, nome, mao, f, s, t, mao2, cabeca, ator):
    x, y = mao
    if nome == "cajado":
        ctx.move_to(x, y + 120 * s)
        ctx.line_to(x, y - 150 * s)
        ctx.curve_to(x, y - 190 * s, x + f * 40 * s, y - 190 * s, x + f * 40 * s, y - 160 * s)
        ctx.set_source_rgba(*rgb("#6b4a2a"))
        ctx.set_line_width(8 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    elif nome == "lampada":
        brilho_radial(ctx, x + f * 10 * s, y - 20 * s, 140 * s, rgb("#ffd27a"), 0.55)
        preencher(ctx, lambda: (ctx.save(), ctx.translate(x + f * 8 * s, y - 2 * s), ctx.scale(1.6, 0.7), ctx.arc(0, 0, 12 * s, 0, 2 * math.pi),
                                ctx.restore()), rgb("#b5713a"), rgb("#6e4320"), 2 * s)
        fl = 1 + 0.15 * math.sin(t * 17)
        preencher(ctx, lambda: (ctx.move_to(x + f * 24 * s, y - 6 * s), ctx.curve_to(x + f * 18 * s, y - 20 * s * fl, x + f * 26 * s, y - 30 * s * fl,
                                                                                  x + f * 30 * s, y - 34 * s * fl),
                                ctx.curve_to(x + f * 34 * s, y - 22 * s, x + f * 32 * s, y - 10 * s, x + f * 24 * s, y - 6 * s)),
                  rgb("#ffcf4a"), None)
    elif nome == "bebe":
        bx = (x + mao2[0]) / 2 - f * 4 * s
        by = (y + mao2[1]) / 2 - 12 * s
        desenhar_bebe(ctx, bx, by, s * 0.82, t, f=f, aura=ator.get("aura_bebe", True))
    elif nome in ("ouro", "incenso", "mirra"):
        desenhar_presente_mago(ctx, nome, x + f * 6 * s, y - 4 * s, s)
    elif nome == "tabuinha":
        preencher(ctx, lambda: (ctx.save(), ctx.translate(x + f * 16 * s, y - 20 * s), ctx.rotate(-0.1 * f), ctx.rectangle(-26 * s, -34 * s, 52 * s, 68 * s),
                                ctx.restore()), rgb("#c9a26a"), rgb("#7a5a32"), 2.4 * s)
    elif nome == "pergaminho":
        preencher(ctx, lambda: (ctx.save(), ctx.translate(x + f * 14 * s, y - 10 * s), ctx.rectangle(-30 * s, -22 * s, 60 * s, 44 * s), ctx.restore()),
                  rgb("#efe0b8"), rgb("#9a7a4a"), 2.4 * s)
    elif nome in ("martelo", "jarro", "pombas", "cordeiro", "rolo", "bebe_maior"):
        import natal_cenarios as NC
        NC.item_extra(ctx, nome, mao, f, s, t, mao2, ator)
    elif nome == "lanca":
        ctx.move_to(x, y + 140 * s)
        ctx.line_to(x, y - 170 * s)
        ctx.set_source_rgba(*rgb("#6b4a2a"))
        ctx.set_line_width(6 * s)
        ctx.stroke()
        preencher(ctx, lambda: (ctx.move_to(x, y - 210 * s), ctx.line_to(x + 10 * s, y - 168 * s), ctx.line_to(x - 10 * s, y - 168 * s), ctx.close_path()),
                  rgb("#b9c2c9"), rgb("#5a6268"), 2 * s)


def desenhar_presente_mago(ctx, nome, x, y, s):
    if nome == "ouro":
        brilho_radial(ctx, x, y - 14 * s, 60 * s, rgb("#ffe08a"), 0.5)
        preencher(ctx, lambda: ctx.rectangle(x - 22 * s, y - 30 * s, 44 * s, 30 * s), rgb("#d8a72a"), rgb("#7a5a12"), 2.4 * s)
        preencher(ctx, lambda: (ctx.arc(x, y - 30 * s, 22 * s, math.pi, 2 * math.pi), ctx.close_path()), rgb("#f0c64a"), rgb("#7a5a12"), 2.4 * s)
    elif nome == "incenso":
        preencher(ctx, lambda: (ctx.move_to(x - 16 * s, y), ctx.line_to(x + 16 * s, y), ctx.line_to(x + 20 * s, y - 34 * s),
                                ctx.line_to(x - 20 * s, y - 34 * s), ctx.close_path()), rgb("#b9a27a"), rgb("#6a5a3a"), 2.4 * s)
        for k in range(3):
            ctx.move_to(x - 6 * s + k * 6 * s, y - 38 * s)
            ctx.curve_to(x - 14 * s + k * 6 * s, y - 60 * s, x + 4 * s + k * 6 * s, y - 70 * s, x - 4 * s + k * 6 * s, y - 92 * s)
            ctx.set_source_rgba(0.9, 0.9, 0.95, 0.5)
            ctx.set_line_width(3 * s)
            ctx.stroke()
    else:
        preencher(ctx, lambda: (ctx.move_to(x - 12 * s, y), ctx.curve_to(x - 26 * s, y - 20 * s, x - 14 * s, y - 40 * s, x - 6 * s, y - 44 * s),
                                ctx.line_to(x + 6 * s, y - 44 * s), ctx.curve_to(x + 14 * s, y - 40 * s, x + 26 * s, y - 20 * s, x + 12 * s, y),
                                ctx.close_path()), rgb("#7a3a5a"), rgb("#3a1a2a"), 2.4 * s)
        preencher(ctx, lambda: ctx.rectangle(x - 8 * s, y - 54 * s, 16 * s, 10 * s), rgb("#d8a72a"), rgb("#7a5a12"), 2 * s)


# ====================================================================== animais
def desenhar_ovelha(ctx, x, chao, s, t, f=1, sem=0, pastando=False, cor_la="#f4efe4"):
    bal = 2 * s * math.sin(t * 2.5 + sem)
    la = rgb(cor_la)
    cont = rgb("#b9ad98")
    for dx in (-26, -10, 12, 28):
        ctx.move_to(x + dx * s, chao - 30 * s)
        ctx.line_to(x + dx * s, chao)
        ctx.set_source_rgba(*rgb("#3a2e28"))
        ctx.set_line_width(7 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    def corpo():
        pts = []
        for k in range(14):
            a = 2 * math.pi * k / 14
            rr = 1 + 0.12 * (1 if k % 2 else -1)
            pts.append((x + math.cos(a) * 52 * s * rr, chao - 62 * s + bal + math.sin(a) * 34 * s * rr))
        curva_suave(ctx, pts)
    preencher(ctx, corpo, la, cont, 3 * s)
    hy = chao - (40 if pastando else 78) * s + bal
    hx = x + f * 54 * s
    preencher(ctx, lambda: (ctx.save(), ctx.translate(hx, hy), ctx.rotate(0.5 * f if pastando else -0.1 * f), ctx.scale(1.25, 0.95),
                            ctx.arc(0, 0, 17 * s, 0, 2 * math.pi), ctx.restore()), rgb("#3a2e28"), None)
    preencher(ctx, lambda: (ctx.save(), ctx.translate(hx - f * 8 * s, hy - 12 * s), ctx.scale(1.0, 0.8), ctx.arc(0, 0, 13 * s, 0, 2 * math.pi),
                            ctx.restore()), la, cont, 2 * s)
    if not piscando(t, sem):
        preencher(ctx, lambda: ctx.arc(hx + f * 7 * s, hy - 3 * s, 2.6 * s, 0, 2 * math.pi), (1, 1, 1, 1), None)
    orelha = math.sin(t * 1.3 + sem) * 0.3
    preencher(ctx, lambda: (ctx.save(), ctx.translate(hx - f * 12 * s, hy - 2 * s), ctx.rotate(f * (1.9 + orelha)), ctx.scale(1.8, 0.6),
                            ctx.arc(0, 0, 7 * s, 0, 2 * math.pi), ctx.restore()), rgb("#3a2e28"), None)


def desenhar_burro(ctx, x, chao, s, t, f=1, sem=0, andando=False, expressao="normal", carga=False):
    """o burrinho (que nem esta na Biblia, mas esta no presepio)"""
    cor_c = rgb("#8f8378")
    cont = rgb("#4a4038")
    ph = t * 2 * math.pi / 0.7 if andando else 0
    for k, dx in enumerate((-48, -30, 36, 54)):
        sw = 14 * math.sin(ph + k * math.pi) if andando else 0
        ctx.move_to(x + dx * s * f, chao - 70 * s)
        ctx.line_to(x + dx * s * f + sw * s, chao - 4 * s)
        ctx.set_source_rgba(*escurece(cor_c, 0.15 if k % 2 else 0.3))
        ctx.set_line_width(13 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
        preencher(ctx, lambda: ctx.arc(x + dx * s * f + sw * s, chao - 4 * s, 7 * s, 0, 2 * math.pi), rgb("#3a302a"), None)
    bob = 3 * s * abs(math.sin(ph)) if andando else 1.5 * s * math.sin(t * 2)
    preencher(ctx, lambda: (ctx.save(), ctx.translate(x, chao - 100 * s - bob), ctx.scale(1.0, 0.62), ctx.arc(0, 0, 78 * s, 0, 2 * math.pi),
                            ctx.restore()), cor_c, cont, 3 * s)
    preencher(ctx, lambda: (ctx.save(), ctx.translate(x, chao - 84 * s - bob), ctx.scale(1.0, 0.4), ctx.arc(0, 0, 56 * s, 0, 2 * math.pi),
                            ctx.restore()), clareia(cor_c, 0.35), None)
    if carga:
        preencher(ctx, lambda: (ctx.save(), ctx.translate(x - f * 10 * s, chao - 150 * s - bob), ctx.scale(1.0, 0.5),
                                ctx.arc(0, 0, 44 * s, 0, 2 * math.pi), ctx.restore()), rgb("#a8323a"), rgb("#5a1a1e"), 2.5 * s)
    # pescoco e cabeca
    nx, ny = x + f * 60 * s, chao - 128 * s - bob
    ctx.move_to(x + f * 40 * s, chao - 110 * s - bob)
    ctx.line_to(nx + f * 20 * s, ny - 40 * s)
    ctx.set_source_rgba(*cor_c)
    ctx.set_line_width(42 * s)
    ctx.stroke()
    hx, hy = nx + f * 44 * s, ny - 40 * s
    preencher(ctx, lambda: (ctx.save(), ctx.translate(hx, hy), ctx.rotate(0.35 * f), ctx.scale(1.45, 0.92), ctx.arc(0, 0, 30 * s, 0, 2 * math.pi),
                            ctx.restore()), cor_c, cont, 3 * s)
    preencher(ctx, lambda: (ctx.save(), ctx.translate(hx + f * 30 * s, hy + 12 * s), ctx.scale(1.1, 0.85), ctx.arc(0, 0, 18 * s, 0, 2 * math.pi),
                            ctx.restore()), clareia(cor_c, 0.45), cont, 2 * s)
    for k, dx in enumerate((-14, 4)):
        tw = math.sin(t * 1.7 + sem + k) * 0.18 + (0.4 if expressao == "surpreso" else 0)
        preencher(ctx, lambda: (ctx.save(), ctx.translate(hx + f * dx * s, hy - 26 * s), ctx.rotate(f * (-0.35 + tw) - 0.1 * k),
                                ctx.scale(0.42, 1.6), ctx.arc(0, -16 * s, 16 * s, 0, 2 * math.pi), ctx.restore()), cor_c, cont, 2.5 * s)
    ex, ey = hx + f * 8 * s, hy - 8 * s
    if piscando(t, sem) or expressao == "satisfeito":
        ctx.move_to(ex - 5 * s, ey)
        ctx.curve_to(ex - 2 * s, ey + 4 * s, ex + 2 * s, ey + 4 * s, ex + 5 * s, ey)
        ctx.set_source_rgba(*TINTA_N, 1)
        ctx.set_line_width(2.6 * s)
        ctx.stroke()
    else:
        rr = 6.5 * s * (1.3 if expressao == "surpreso" else 1)
        preencher(ctx, lambda: ctx.arc(ex, ey, rr, 0, 2 * math.pi), TINTA_N + (1,), None)
        preencher(ctx, lambda: ctx.arc(ex + 1.8 * s * f, ey - 2.2 * s, 2 * s, 0, 2 * math.pi), (1, 1, 1, 0.95), None)
    preencher(ctx, lambda: ctx.arc(hx + f * 36 * s, hy + 8 * s, 3 * s, 0, 2 * math.pi), escurece(cont, 0.2), None)
    # crina e rabo
    ctx.move_to(x + f * 38 * s, chao - 128 * s - bob)
    ctx.line_to(hx - f * 10 * s, hy - 24 * s)
    ctx.set_source_rgba(*rgb("#4a3f37"))
    ctx.set_line_width(9 * s)
    ctx.stroke()
    rabo = math.sin(t * 2.3 + sem) * 10 * s
    ctx.move_to(x - f * 76 * s, chao - 108 * s - bob)
    ctx.curve_to(x - f * 96 * s, chao - 90 * s, x - f * 92 * s + rabo, chao - 60 * s, x - f * 90 * s + rabo, chao - 44 * s)
    ctx.set_source_rgba(*cor_c)
    ctx.set_line_width(5 * s)
    ctx.stroke()


def desenhar_boi(ctx, x, chao, s, t, f=1, sem=0):
    cor_c = rgb("#9a6a44")
    cont = rgb("#4a3020")
    for k, dx in enumerate((-56, -36, 40, 60)):
        ctx.move_to(x + dx * s * f, chao - 70 * s)
        ctx.line_to(x + dx * s * f, chao - 4 * s)
        ctx.set_source_rgba(*escurece(cor_c, 0.2 if k % 2 else 0.35))
        ctx.set_line_width(16 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    preencher(ctx, lambda: (ctx.save(), ctx.translate(x, chao - 104 * s), ctx.scale(1.0, 0.6), ctx.arc(0, 0, 92 * s, 0, 2 * math.pi), ctx.restore()),
              cor_c, cont, 3 * s)
    preencher(ctx, lambda: (ctx.save(), ctx.translate(x - f * 20 * s, chao - 120 * s), ctx.scale(1.2, 0.7), ctx.arc(0, 0, 24 * s, 0, 2 * math.pi),
                            ctx.restore()), rgb("#f1e6d6"), None)
    hx, hy = x + f * 98 * s, chao - 112 * s + 2 * s * math.sin(t * 1.6 + sem)
    preencher(ctx, lambda: (ctx.save(), ctx.translate(hx, hy), ctx.scale(1.0, 1.15), ctx.arc(0, 0, 34 * s, 0, 2 * math.pi), ctx.restore()),
              cor_c, cont, 3 * s)
    preencher(ctx, lambda: (ctx.save(), ctx.translate(hx + f * 10 * s, hy + 22 * s), ctx.scale(1.25, 0.8), ctx.arc(0, 0, 20 * s, 0, 2 * math.pi),
                            ctx.restore()), rgb("#e9c9b0"), cont, 2 * s)
    for lado in (-1, 1):
        ctx.move_to(hx + lado * 20 * s, hy - 28 * s)
        ctx.curve_to(hx + lado * 40 * s, hy - 40 * s, hx + lado * 46 * s, hy - 56 * s, hx + lado * 40 * s, hy - 66 * s)
        ctx.set_source_rgba(*rgb("#efe4cf"))
        ctx.set_line_width(8 * s)
        ctx.stroke()
    for dx in (-12, 12):
        if piscando(t, sem + 3):
            ctx.move_to(hx + dx * s - 5 * s, hy - 6 * s)
            ctx.line_to(hx + dx * s + 5 * s, hy - 6 * s)
            ctx.set_source_rgba(*TINTA_N, 1)
            ctx.set_line_width(2.6 * s)
            ctx.stroke()
        else:
            preencher(ctx, lambda: ctx.arc(hx + dx * s, hy - 6 * s, 5.5 * s, 0, 2 * math.pi), TINTA_N + (1,), None)


def desenhar_camelo(ctx, x, chao, s, t, f=1, sem=0, andando=False, carga="#b8323a"):
    cor_c = rgb("#c9a06a")
    cont = rgb("#6a4a28")
    ph = t * 2 * math.pi / 0.9 if andando else 0
    for k, dx in enumerate((-60, -40, 44, 64)):
        sw = 16 * math.sin(ph + k * math.pi) if andando else 0
        ctx.move_to(x + dx * s * f, chao - 120 * s)
        ctx.line_to(x + dx * s * f + sw * s, chao - 4 * s)
        ctx.set_source_rgba(*escurece(cor_c, 0.15 if k % 2 else 0.3))
        ctx.set_line_width(13 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    bob = 4 * s * abs(math.sin(ph))
    preencher(ctx, lambda: (ctx.save(), ctx.translate(x, chao - 150 * s - bob), ctx.scale(1.0, 0.5), ctx.arc(0, 0, 90 * s, 0, 2 * math.pi), ctx.restore()),
              cor_c, cont, 3 * s)
    preencher(ctx, lambda: (ctx.save(), ctx.translate(x - f * 6 * s, chao - 190 * s - bob), ctx.scale(1.0, 0.75), ctx.arc(0, 0, 44 * s, 0, 2 * math.pi),
                            ctx.restore()), cor_c, cont, 3 * s)
    if carga:
        preencher(ctx, lambda: (ctx.save(), ctx.translate(x - f * 6 * s, chao - 196 * s - bob), ctx.scale(1.2, 0.55),
                                ctx.arc(0, 0, 40 * s, 0, 2 * math.pi), ctx.restore()), rgb(carga), escurece(rgb(carga), 0.5), 2.5 * s)
    ctx.move_to(x + f * 70 * s, chao - 160 * s - bob)
    ctx.curve_to(x + f * 110 * s, chao - 170 * s, x + f * 110 * s, chao - 230 * s, x + f * 120 * s, chao - 250 * s - bob)
    ctx.set_source_rgba(*cor_c)
    ctx.set_line_width(28 * s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    hx, hy = x + f * 138 * s, chao - 256 * s - bob
    preencher(ctx, lambda: (ctx.save(), ctx.translate(hx, hy), ctx.scale(1.5, 0.85), ctx.arc(0, 0, 22 * s, 0, 2 * math.pi), ctx.restore()),
              cor_c, cont, 3 * s)
    preencher(ctx, lambda: ctx.arc(hx + f * 4 * s, hy - 6 * s, 4.5 * s, 0, 2 * math.pi), TINTA_N + (1,), None)
    ctx.move_to(hx - f * 14 * s, hy - 16 * s)
    ctx.line_to(hx - f * 18 * s, hy - 28 * s)
    ctx.set_source_rgba(*cont)
    ctx.set_line_width(5 * s)
    ctx.stroke()


def desenhar_pombas(ctx, x, y, s, t):
    for k, dx in enumerate((-18, 18)):
        bx, by = x + dx * s, y + 2 * s * math.sin(t * 3 + k)
        preencher(ctx, lambda: (ctx.save(), ctx.translate(bx, by), ctx.scale(1.4, 0.9), ctx.arc(0, 0, 14 * s, 0, 2 * math.pi), ctx.restore()),
                  rgb("#ece8e2"), rgb("#9a948c"), 2 * s)
        preencher(ctx, lambda: ctx.arc(bx + (12 if k else -12) * s, by - 10 * s, 8 * s, 0, 2 * math.pi), rgb("#ece8e2"), rgb("#9a948c"), 2 * s)
        preencher(ctx, lambda: ctx.arc(bx + (14 if k else -14) * s, by - 12 * s, 1.6 * s, 0, 2 * math.pi), TINTA_N + (1,), None)


# ====================================================================== objetos e efeitos
def desenhar_estrela(ctx, x, y, s, t, forte=1.0):
    brilho_radial(ctx, x, y, 260 * s * forte, rgb("#fff4c8"), 0.55 * forte)
    rot = t * 0.15
    for k in range(8):
        a = rot + k * math.pi / 4
        comp = (190 if k % 2 == 0 else 110) * s * forte * (1 + 0.08 * math.sin(t * 3 + k))
        ctx.move_to(x, y)
        ctx.line_to(x + math.cos(a - 0.05) * comp * 0.15, y + math.sin(a - 0.05) * comp * 0.15)
        ctx.line_to(x + math.cos(a) * comp, y + math.sin(a) * comp)
        ctx.line_to(x + math.cos(a + 0.05) * comp * 0.15, y + math.sin(a + 0.05) * comp * 0.15)
        ctx.close_path()
        ctx.set_source_rgba(1, 0.97, 0.85, 0.85)
        ctx.fill()
    preencher(ctx, lambda: ctx.arc(x, y, 14 * s * forte, 0, 2 * math.pi), (1, 1, 0.97, 1), None)


def desenhar_manjedoura(ctx, x, chao, s, t, bebe=False):
    pedra = rgb("#b8a88e")
    cont = rgb("#6a5c48")
    preencher(ctx, lambda: (ctx.move_to(x - 95 * s, chao - 90 * s), ctx.line_to(x + 95 * s, chao - 90 * s), ctx.line_to(x + 80 * s, chao),
                            ctx.line_to(x - 80 * s, chao), ctx.close_path()), pedra, cont, 3 * s)
    ctx.set_source_rgba(*escurece(pedra, 0.2)[:3], 0.6)
    ctx.set_line_width(2 * s)
    for k in (-40, 10, 55):
        ctx.move_to(x + k * s, chao - 80 * s)
        ctx.line_to(x + k * s - 6 * s, chao - 10 * s)
        ctx.stroke()
    feno = rgb("#e2c36a")
    for k in range(26):
        r = random.Random(k)
        a, b = x - 90 * s + r.random() * 180 * s, chao - 92 * s
        ctx.move_to(a, b + 6 * s)
        ctx.line_to(a + r.uniform(-24, 24) * s, b - r.uniform(4, 26) * s)
        ctx.set_source_rgba(*feno)
        ctx.set_line_width(3 * s)
        ctx.stroke()
    if bebe:
        desenhar_bebe(ctx, x + 4 * s, chao - 108 * s, s * 1.0, t, f=1, aura=True)


def desenhar_fogueira(ctx, x, chao, s, t):
    brilho_radial(ctx, x, chao - 40 * s, 420 * s, rgb("#ff9a3a"), 0.38 + 0.05 * math.sin(t * 9))
    for k in range(3):
        a = -0.6 + k * 0.6
        ctx.move_to(x - math.cos(a) * 60 * s, chao)
        ctx.line_to(x + math.cos(a) * 60 * s, chao - 18 * s)
        ctx.set_source_rgba(*rgb("#5a3a22"))
        ctx.set_line_width(14 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    for k, (cor_f, esc) in enumerate((("#ff7a2a", 1.0), ("#ffb23a", 0.72), ("#fff0a0", 0.42))):
        fl = 1 + 0.12 * math.sin(t * 13 + k)
        hh = 120 * s * esc * fl
        ww = 52 * s * esc
        preencher(ctx, lambda: (ctx.move_to(x - ww, chao - 10 * s), ctx.curve_to(x - ww, chao - hh * 0.5, x - ww * 0.2, chao - hh * 0.7, x, chao - hh),
                                ctx.curve_to(x + ww * 0.3, chao - hh * 0.65, x + ww, chao - hh * 0.5, x + ww, chao - 10 * s), ctx.close_path()),
                  rgb(cor_f, 0.95), None)


def desenhar_lamparina(ctx, x, y, s, t):
    brilho_radial(ctx, x + 18 * s, y - 24 * s, 230 * s, rgb("#ffcf7a"), 0.42 + 0.04 * math.sin(t * 11))
    preencher(ctx, lambda: (ctx.save(), ctx.translate(x, y), ctx.scale(1.6, 0.68), ctx.arc(0, 0, 18 * s, 0, 2 * math.pi), ctx.restore()),
              rgb("#b06a34"), rgb("#5e3818"), 2.4 * s)
    fl = 1 + 0.14 * math.sin(t * 15)
    preencher(ctx, lambda: (ctx.move_to(x + 22 * s, y - 8 * s), ctx.curve_to(x + 14 * s, y - 26 * s * fl, x + 26 * s, y - 36 * s * fl,
                                                                          x + 30 * s, y - 44 * s * fl),
                            ctx.curve_to(x + 36 * s, y - 28 * s, x + 32 * s, y - 14 * s, x + 22 * s, y - 8 * s)), rgb("#ffcf4a"), None)


def raios_de_luz(ctx, x, y, s, t, alfa=0.35, n=11, larg=1.0, cor=(1, 0.95, 0.75)):
    for k in range(n):
        a = math.pi / 2 + (k - (n - 1) / 2) * 0.16 * larg + 0.03 * math.sin(t * 0.7 + k)
        comp = 1500 * s
        g = cairo.LinearGradient(x, y, x + math.cos(a) * comp, y + math.sin(a) * comp)
        g.add_color_stop_rgba(0, cor[0], cor[1], cor[2], alfa * (0.6 + 0.4 * math.sin(t * 1.3 + k * 1.7)))
        g.add_color_stop_rgba(1, cor[0], cor[1], cor[2], 0)
        ctx.set_source(g)
        ctx.move_to(x, y)
        ctx.line_to(x + math.cos(a - 0.03) * comp, y + math.sin(a - 0.03) * comp)
        ctx.line_to(x + math.cos(a + 0.03) * comp, y + math.sin(a + 0.03) * comp)
        ctx.close_path()
        ctx.fill()


def particulas(ctx, x0, y0, x1, y1, t, n=40, cor=(1, 0.95, 0.8), tam=3.0, sem=1, sobe=12.0):
    r = random.Random(sem)
    for k in range(n):
        px = x0 + r.random() * (x1 - x0)
        py = y0 + ((r.random() * (y1 - y0) - t * sobe * (0.5 + r.random())) % (y1 - y0))
        a = 0.25 + 0.6 * abs(math.sin(t * (0.6 + r.random()) + k))
        ctx.set_source_rgba(cor[0], cor[1], cor[2], a)
        ctx.arc(px + 6 * math.sin(t * 0.8 + k), py, tam * (0.5 + r.random()), 0, 2 * math.pi)
        ctx.fill()


def estrelas_ceu(ctx, x0, y0, x1, y1, t, n=220, sem=7):
    r = random.Random(sem)
    for k in range(n):
        px, py = x0 + r.random() * (x1 - x0), y0 + r.random() * (y1 - y0)
        tw = 0.45 + 0.55 * abs(math.sin(t * (0.5 + r.random() * 1.5) + k))
        rr = 0.8 + r.random() * 2.2
        ctx.set_source_rgba(1, 0.98, 0.9, tw)
        ctx.arc(px, py, rr, 0, 2 * math.pi)
        ctx.fill()


# ====================================================================== cenarios
def ceu(ctx, luz, t, y_hor=700):
    paletas = {
        "dia": [(0, rgb("#7fb2df")), (0.65, rgb("#cfe2ee")), (1, rgb("#f3e6c8"))],
        "tarde": [(0, rgb("#3f5a9a")), (0.5, rgb("#d98a6a")), (1, rgb("#f6c27a"))],
        "noite": [(0, rgb("#070e26")), (0.6, rgb("#16264f")), (1, rgb("#2c3f6e"))],
        "madrugada": [(0, rgb("#0b1430")), (0.7, rgb("#2b3566")), (1, rgb("#6a5a7a"))],
    }
    ctx.set_source(gradiente_v(ctx, 0, -300, 0, y_hor, paletas.get(luz, paletas["dia"])))
    ctx.rectangle(-600, -400, 3200, y_hor + 420)
    ctx.fill()
    if luz in ("noite", "madrugada"):
        estrelas_ceu(ctx, -500, -300, 2500, y_hor - 80, t)
        brilho_radial(ctx, 1580, 170, 160, rgb("#f4f0dc"), 0.35)
        preencher(ctx, lambda: ctx.arc(1580, 170, 46, 0, 2 * math.pi), rgb("#f6f1dc"), None)
        preencher(ctx, lambda: ctx.arc(1598, 160, 42, 0, 2 * math.pi), mix(paletas["noite"][1][1], rgb("#16264f"), 0.5), None)
    elif luz == "dia":
        brilho_radial(ctx, 1500, 120, 260, rgb("#fff6d8"), 0.55)
        preencher(ctx, lambda: ctx.arc(1500, 120, 52, 0, 2 * math.pi), rgb("#fff4cf"), None)
        for k, (cx, cy) in enumerate(((300, 160), (900, 110), (1250, 210))):
            for dx, dy, rr in ((-50, 10, 40), (0, -8, 52), (55, 6, 42), (100, 14, 30)):
                preencher(ctx, lambda: ctx.arc(cx + dx + (t * 4) % 3000, cy + dy, rr, 0, 2 * math.pi), (1, 1, 1, 0.75), None)
    elif luz == "tarde":
        brilho_radial(ctx, 1300, y_hor - 60, 420, rgb("#ffd08a"), 0.6)
        preencher(ctx, lambda: ctx.arc(1300, y_hor - 60, 70, 0, 2 * math.pi), rgb("#ffe0a0"), None)


def colinas(ctx, camadas, y_base, sem=3):
    """camadas: [(altura, cor, amplitude)] do fundo para a frente"""
    for k, (alt, cor_c, amp) in enumerate(camadas):
        r = random.Random(sem * 31 + k)
        pts = [(-600, y_base + 400)]
        for i in range(0, 15):
            x = -600 + i * 250
            pts.append((x, y_base - alt + r.uniform(-amp, amp)))
        pts.append((3000, y_base + 400))
        ctx.move_to(*pts[0])
        for i in range(1, len(pts) - 1):
            xm = (pts[i][0] + pts[i + 1][0]) / 2
            ym = (pts[i][1] + pts[i + 1][1]) / 2
            ctx.curve_to(pts[i][0], pts[i][1], pts[i][0], pts[i][1], xm, ym)
        ctx.line_to(*pts[-1])
        ctx.close_path()
        ctx.set_source_rgba(*cor_c)
        ctx.fill()


def casinha(ctx, x, y, w, h, cor_p, janela=False, luz_janela=False, porta=True, escada=False, t=0):
    cont = escurece(cor_p, 0.45)
    preencher(ctx, lambda: ctx.rectangle(x, y - h, w, h), cor_p, cont, 2.5)
    preencher(ctx, lambda: ctx.rectangle(x - 6, y - h - 10, w + 12, 12), escurece(cor_p, 0.12), cont, 2.5)
    ctx.set_source_rgba(*escurece(cor_p, 0.12)[:3], 0.5)
    ctx.set_line_width(1.5)
    r = random.Random(int(x * 7 + y))
    for k in range(int(h // 26)):
        yy = y - 13 - k * 26
        ctx.move_to(x + 4, yy)
        ctx.line_to(x + w - 4, yy)
        ctx.stroke()
        for j in range(int(w // 48)):
            xx = x + (j + (0.5 if k % 2 else 0)) * 48 + r.uniform(-4, 4)
            if x < xx < x + w:
                ctx.move_to(xx, yy)
                ctx.line_to(xx, yy - 26)
                ctx.stroke()
    if porta:
        pw = min(46, w * 0.32)
        preencher(ctx, lambda: (ctx.move_to(x + w * 0.2, y), ctx.line_to(x + w * 0.2, y - 70), ctx.arc(x + w * 0.2 + pw / 2, y - 70, pw / 2, math.pi, 0),
                                ctx.line_to(x + w * 0.2 + pw, y), ctx.close_path()), rgb("#5a3d28"), escurece(rgb("#5a3d28"), 0.4), 2)
    if janela:
        jx, jy = x + w * 0.66, y - h * 0.62
        cj = rgb("#ffd27a") if luz_janela else rgb("#3a2a20")
        if luz_janela:
            brilho_radial(ctx, jx + 11, jy + 14, 70, rgb("#ffcf7a"), 0.35 + 0.05 * math.sin(t * 3 + x))
        preencher(ctx, lambda: (ctx.move_to(jx, jy + 30), ctx.line_to(jx, jy + 8), ctx.arc(jx + 11, jy + 8, 11, math.pi, 0), ctx.line_to(jx + 22, jy + 30),
                                ctx.close_path()), cj, cont, 2)
    if escada:
        for k in range(5):
            preencher(ctx, lambda: ctx.rectangle(x + w - 10 + k * 12, y - h + k * (h / 5), 14, h - k * (h / 5)), escurece(cor_p, 0.06), cont, 1.5)


def oliveira(ctx, x, chao, s, cor_folha="#7f9466"):
    ctx.move_to(x, chao)
    ctx.curve_to(x - 10 * s, chao - 60 * s, x + 14 * s, chao - 90 * s, x - 4 * s, chao - 140 * s)
    ctx.set_source_rgba(*rgb("#6a5440"))
    ctx.set_line_width(16 * s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    cf = rgb(cor_folha)
    for dx, dy, rr, k in ((-60, -170, 62, 0.0), (40, -190, 70, 0.08), (-10, -230, 66, 0.12), (80, -150, 50, 0.04), (-90, -130, 44, 0.1)):
        preencher(ctx, lambda: ctx.arc(x + dx * s, chao + dy * s, rr * s, 0, 2 * math.pi), escurece(cf, k), None)
    for k in range(18):
        r = random.Random(int(x) + k)
        preencher(ctx, lambda: ctx.arc(x + r.uniform(-110, 110) * s, chao - r.uniform(110, 270) * s, 6 * s, 0, 2 * math.pi), clareia(cf, 0.25), None)


def palmeira(ctx, x, chao, s, t, cor_f="#5f8a4a"):
    ctx.move_to(x, chao)
    ctx.curve_to(x + 10 * s, chao - 120 * s, x + 30 * s, chao - 220 * s, x + 20 * s, chao - 300 * s)
    ctx.set_source_rgba(*rgb("#7a5a3a"))
    ctx.set_line_width(18 * s)
    ctx.stroke()
    top = (x + 20 * s, chao - 300 * s)
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.5 + 0.04 * math.sin(t * 1.5 + k)
        ex, ey = top[0] + math.cos(a) * 150 * s, top[1] + math.sin(a) * 110 * s + 60 * s
        ctx.move_to(*top)
        ctx.curve_to(top[0] + math.cos(a) * 80 * s, top[1] + math.sin(a) * 90 * s - 20 * s, ex, ey - 30 * s, ex, ey)
        ctx.set_source_rgba(*rgb(cor_f))
        ctx.set_line_width(14 * s)
        ctx.stroke()


def parede_pedra(ctx, x0, y0, x1, y1, cor_p, sem=5):
    ctx.set_source(gradiente_v(ctx, 0, y0, 0, y1, [(0, escurece(cor_p, 0.12)), (1, cor_p)]))
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.fill()
    r = random.Random(sem)
    alt = 52
    for k in range(int((y1 - y0) // alt) + 1):
        yy = y0 + k * alt
        xx = x0 - r.uniform(0, 60)
        while xx < x1:
            ww = r.uniform(70, 130)
            tom = r.uniform(-0.06, 0.06)
            c = (cor_p[0] + tom, cor_p[1] + tom, cor_p[2] + tom, 1)
            preencher(ctx, lambda: (ctx.new_path(), ctx.rectangle(xx + 3, yy + 3, ww - 6, alt - 6)), c, escurece(cor_p, 0.25), 1.5)
            xx += ww


def cenario(ctx, nome, t, spec):
    if nome == "casa_nazare":
        parede_pedra(ctx, -400, -300, 2400, 900, rgb("#d6bf98"), sem=11)
        # janela em arco com luz entrando
        jx, jy, jw, jh = 1250, 300, 190, 260
        noite_ = spec.get("noite", False)
        janela_ = lambda: (ctx.move_to(jx, jy + jh), ctx.line_to(jx, jy + jw / 2), ctx.arc(jx + jw / 2, jy + jw / 2, jw / 2, math.pi, 0),
                           ctx.line_to(jx + jw, jy + jh), ctx.close_path())
        preencher(ctx, janela_, rgb("#14224a") if noite_ else rgb("#cfe6f2"), rgb("#7a6448"), 6)
        if noite_:
            ctx.save()
            janela_()
            ctx.clip()
            estrelas_ceu(ctx, jx, jy, jx + jw, jy + jh, t, n=24, sem=9)
            ctx.restore()
        preencher(ctx, lambda: (ctx.move_to(jx, jy + jh), ctx.line_to(jx + jw, jy + jh), ctx.line_to(jx + jw + 30, jy + jh + 26),
                                ctx.line_to(jx - 30, jy + jh + 26), ctx.close_path()), rgb("#b89b72"), rgb("#7a6448"), 4)
        preencher(ctx, lambda: (ctx.move_to(jx + 20, jy + jh), ctx.line_to(jx + 20, jy + jh - 70), ctx.curve_to(jx + 60, jy + jh - 120, jx + 120, jy + jh - 110,
                                                                                                         jx + 170, jy + jh - 80),
                                ctx.line_to(jx + 170, jy + jh), ctx.close_path()), rgb("#1e3030") if noite_ else rgb("#9fbf8a"), None)
        if not noite_:
            ctx.move_to(jx + 10, jy + 40)
            ctx.line_to(jx + jw - 10, jy + 40)
            ctx.line_to(jx + jw - 380, 980)
            ctx.line_to(jx - 520, 980)
            ctx.close_path()
            ctx.set_source(gradiente_v(ctx, 0, jy, 0, 980, [(0, (1, 0.96, 0.8, 0.30)), (1, (1, 0.96, 0.8, 0.02))]))
            ctx.fill()
        if not noite_:
            particulas(ctx, jx - 420, jy + 60, jx + 120, 920, t, n=36, cor=(1, 0.97, 0.85), tam=2.2, sem=4, sobe=-8)
        # porta de madeira
        preencher(ctx, lambda: (ctx.move_to(220, 905), ctx.line_to(220, 470), ctx.arc(330, 470, 110, math.pi, 0), ctx.line_to(440, 905), ctx.close_path()),
                  rgb("#7a5536"), rgb("#4a321e"), 5)
        for k in range(4):
            ctx.move_to(250 + k * 55, 905)
            ctx.line_to(250 + k * 55, 440)
            ctx.set_source_rgba(*rgb("#5e402a"))
            ctx.set_line_width(3)
            ctx.stroke()
        # nicho com lamparina
        nx_ = spec.get("nicho_x", 1650)
        preencher(ctx, lambda: (ctx.move_to(nx_ - 50, 560), ctx.line_to(nx_ - 50, 480), ctx.arc(nx_, 480, 50, math.pi, 0), ctx.line_to(nx_ + 50, 560),
                                ctx.close_path()), rgb("#a88a64"), rgb("#6a5236"), 4)
        desenhar_lamparina(ctx, nx_ - 10, 548, 1.0, t)
        # piso, tapete e jarros
        ctx.set_source(gradiente_v(ctx, 0, 900, 0, 1200, [(0, rgb("#a98a62")), (1, rgb("#8a6c48"))]))
        ctx.rectangle(-400, 900, 2800, 400)
        ctx.fill()
        preencher(ctx, lambda: (ctx.save(), ctx.translate(980, 990), ctx.scale(1.0, 0.18), ctx.arc(0, 0, 420, 0, 2 * math.pi), ctx.restore()),
                  rgb("#a2453a"), rgb("#6a2a22"), 3)
        for k, (jxx, hh, cc) in enumerate(((1610, 150, "#b5703c"), (1700, 110, "#c2834c"), (1545, 90, "#9a5a30"))):
            preencher(ctx, lambda: (ctx.move_to(jxx - 22, 900 - hh), ctx.curve_to(jxx - 70, 900 - hh * 0.7, jxx - 60, 900, jxx - 30, 905),
                                    ctx.line_to(jxx + 30, 905), ctx.curve_to(jxx + 60, 900, jxx + 70, 900 - hh * 0.7, jxx + 22, 900 - hh), ctx.close_path()),
                      rgb(cc), escurece(rgb(cc), 0.45), 3)
        return
    if nome == "campos_noite":
        ceu(ctx, "noite", t, 720)
        # Belem ao longe, no alto do morro
        colinas(ctx, [(330, rgb("#1d2b4a"), 40)], 900, sem=2)
        for k in range(9):
            r = random.Random(k)
            bx = 1180 + k * 58 + r.uniform(-10, 10)
            by = 590 + r.uniform(-20, 20) - (abs(k - 4) * -8)
            preencher(ctx, lambda: ctx.rectangle(bx, by - 40, 48, 40), rgb("#2c3a5c"), None)
            if k % 2 == 0:
                brilho_radial(ctx, bx + 24, by - 20, 26, rgb("#ffcf7a"), 0.5)
                preencher(ctx, lambda: ctx.rectangle(bx + 18, by - 28, 10, 12), rgb("#ffd88a"), None)
        colinas(ctx, [(200, rgb("#22364a"), 50), (110, rgb("#2b4250"), 40)], 940, sem=5)
        ctx.set_source(gradiente_v(ctx, 0, 880, 0, 1200, [(0, rgb("#2e4a48")), (1, rgb("#1f3432"))]))
        ctx.rectangle(-500, 900, 3000, 400)
        ctx.fill()
        for k in range(70):
            r = random.Random(100 + k)
            gx = -300 + r.random() * 2600
            ctx.move_to(gx, 1000 + r.random() * 60)
            ctx.line_to(gx + r.uniform(-8, 8), 960 + r.random() * 40)
            ctx.set_source_rgba(*rgb("#3f5e58"))
            ctx.set_line_width(3)
            ctx.stroke()
        for k, (rx, rw) in enumerate(((240, 120), (1690, 160))):
            preencher(ctx, lambda: (ctx.save(), ctx.translate(rx, 935), ctx.scale(1.0, 0.45), ctx.arc(0, 0, rw / 2, math.pi, 2 * math.pi), ctx.restore()),
                      rgb("#3a4652"), None)
        return
    if nome == "casa_belem":
        parede_pedra(ctx, -400, -300, 2400, 900, rgb("#8f7558"), sem=21)
        # plataforma da familia (nivel de cima) a esquerda, com o comodo de hospedes cheio ao fundo
        preencher(ctx, lambda: ctx.rectangle(-400, 700, 980, 210), rgb("#7a6046"), rgb("#4a3a28"), 4)
        for k in range(5):
            preencher(ctx, lambda: (ctx.save(), ctx.translate(-120 + k * 140, 698), ctx.scale(1.0, 0.35),
                                    ctx.arc(0, 0, 60, math.pi, 2 * math.pi), ctx.restore()), rgb("#5a4632"), None)
        # arco para o comodo de hospedes (cheio)
        ax_ = spec.get("arco_x", 330)
        arco = lambda: (ctx.move_to(ax_ - 140, 700), ctx.line_to(ax_ - 140, 430), ctx.arc(ax_, 430, 140, math.pi, 0), ctx.line_to(ax_ + 140, 700),
                        ctx.close_path())
        preencher(ctx, arco, rgb("#e8a85a"), rgb("#2a2018"), 5)
        ctx.save()
        arco()
        ctx.clip()
        ctx.set_source(gradiente_v(ctx, 0, 300, 0, 700, [(0, rgb("#a8642a")), (1, rgb("#f0b468"))]))
        ctx.paint()
        for k in range(5):
            hx = ax_ - 105 + k * 52
            hy = 600 - (k % 2) * 16 + math.sin(t * 0.8 + k) * 2
            preencher(ctx, lambda: (ctx.save(), ctx.translate(hx, hy + 70), ctx.scale(1.0, 0.9), ctx.arc(0, 0, 34, math.pi, 2 * math.pi),
                                    ctx.restore()), rgb("#3a2618"), None)
            preencher(ctx, lambda: ctx.arc(hx, hy, 19, 0, 2 * math.pi), rgb("#3a2618"), None)
        ctx.restore()
        preencher(ctx, arco, None, rgb("#2a2018"), 5)
        # janela com ceu de noite
        preencher(ctx, lambda: (ctx.move_to(1450, 520), ctx.line_to(1450, 380), ctx.arc(1520, 380, 70, math.pi, 0), ctx.line_to(1590, 520), ctx.close_path()),
                  rgb("#13214a"), rgb("#4a3a28"), 5)
        ctx.save()
        ctx.rectangle(1450, 300, 140, 220)
        ctx.clip()
        estrelas_ceu(ctx, 1450, 300, 1590, 520, t, n=20, sem=3)
        ctx.restore()
        lx_, ly_ = spec.get("lamp_xy", (1780, 560))
        desenhar_lamparina(ctx, lx_, ly_, 1.1, t)
        preencher(ctx, lambda: ctx.rectangle(lx_ - 60, ly_ + 10, 140, 16), rgb("#6a5238"), rgb("#4a3a28"), 2)
        ctx.set_source(gradiente_v(ctx, 0, 905, 0, 1200, [(0, rgb("#6e5a40")), (1, rgb("#54442f"))]))
        ctx.rectangle(-400, 905, 2800, 400)
        ctx.fill()
        for k in range(90):
            r = random.Random(300 + k)
            gx = 500 + r.random() * 1500
            gy = 915 + r.random() * 80
            ctx.move_to(gx, gy)
            ctx.line_to(gx + r.uniform(-20, 20), gy - r.uniform(2, 10))
            ctx.set_source_rgba(*rgb("#cfae5a", 0.85))
            ctx.set_line_width(2.5)
            ctx.stroke()
        return
    if nome == "templo":
        ctx.set_source(gradiente_v(ctx, 0, -300, 0, 1000, [(0, rgb("#1e140c")), (1, rgb("#4a3420"))]))
        ctx.rectangle(-500, -400, 3000, 1500)
        ctx.fill()
        # cortina do santo dos santos
        for k, cc in enumerate(("#3a3f8a", "#7a2a4a", "#a8323a", "#3a3f8a", "#7a2a4a")):
            preencher(ctx, lambda: (ctx.move_to(700 + k * 104, 120), ctx.curve_to(720 + k * 104, 400, 690 + k * 104, 700, 705 + k * 104, 905),
                                    ctx.line_to(809 + k * 104, 905), ctx.curve_to(795 + k * 104, 700, 825 + k * 104, 400, 804 + k * 104, 120), ctx.close_path()),
                      rgb(cc), escurece(rgb(cc), 0.4), 2)
        for x in (420, 1500):
            for dx in (0, 150):
                preencher(ctx, lambda: ctx.rectangle(x + dx, 40, 80, 870), rgb("#cdb27a"), rgb("#7a6236"), 3)
                preencher(ctx, lambda: ctx.rectangle(x + dx - 14, 20, 108, 30), rgb("#e0c58a"), rgb("#7a6236"), 3)
                for k in range(4):
                    ctx.move_to(x + dx + 16 + k * 16, 60)
                    ctx.line_to(x + dx + 16 + k * 16, 900)
                    ctx.set_source_rgba(*rgb("#a88e5a", 0.6))
                    ctx.set_line_width(2)
                    ctx.stroke()
        # altar do incenso
        preencher(ctx, lambda: ctx.rectangle(890, 700, 140, 205), rgb("#d8a72a"), rgb("#7a5a12"), 4)
        preencher(ctx, lambda: ctx.rectangle(875, 690, 170, 22), rgb("#f0c64a"), rgb("#7a5a12"), 3)
        brilho_radial(ctx, 960, 680, 260, rgb("#ffcf7a"), 0.35 + 0.04 * math.sin(t * 7))
        for k in range(6):
            ph = t * 0.6 + k * 0.9
            yy = 680 - ((t * 40 + k * 60) % 380)
            ctx.set_source_rgba(0.92, 0.9, 0.95, 0.10 + 0.05 * math.sin(ph))
            ctx.arc(960 + 40 * math.sin(ph) + (680 - yy) * 0.05 * math.sin(k), yy, 30 + (680 - yy) * 0.12, 0, 2 * math.pi)
            ctx.fill()
        # candelabro de sete bracos
        bx, by = 1300, 760
        ctx.set_source_rgba(*rgb("#e0b84a"))
        ctx.set_line_width(7)
        for k in range(-3, 4):
            ctx.move_to(bx, by)
            ctx.curve_to(bx + k * 22, by, bx + k * 26, by - 40, bx + k * 26, by - 80)
            ctx.stroke()
            brilho_radial(ctx, bx + k * 26, by - 96, 34, rgb("#ffd27a"), 0.6)
            preencher(ctx, lambda: (ctx.move_to(bx + k * 26, by - 84), ctx.curve_to(bx + k * 26 - 6, by - 96, bx + k * 26, by - 104, bx + k * 26 + 2, by - 108),
                                    ctx.curve_to(bx + k * 26 + 6, by - 98, bx + k * 26 + 4, by - 90, bx + k * 26, by - 84)), rgb("#ffcf4a"), None)
        ctx.move_to(bx, by)
        ctx.line_to(bx, 905)
        ctx.stroke()
        ctx.set_source(gradiente_v(ctx, 0, 905, 0, 1200, [(0, rgb("#7a6446")), (1, rgb("#4a3a28"))]))
        ctx.rectangle(-400, 905, 2800, 400)
        ctx.fill()
        return
    import natal_cenarios as NC
    if nome in NC.CENARIOS:
        NC.CENARIOS[nome](ctx, t, spec)
        return
    # cenario desconhecido: papel liso
    ctx.set_source_rgba(*rgb("#efe6d2"))
    ctx.rectangle(-500, -400, 3000, 1600)
    ctx.fill()


# ====================================================================== cena
class CenaN:
    """spec: fundo, atores (tipo 'figura' | 'ovelha' | 'burro' | 'boi' | 'camelo'), objetos, camera, luz/escuro"""

    def __init__(self, spec, W=1920, H=1080):
        self.spec, self.W, self.H = spec, W, H

    def camera(self, t):
        cam = self.spec.get("camera", {})
        dur = self.spec.get("duracao", 8.0)
        z0 = cam.get("zoom", 1.0)
        deriva = P.lerp(1.0, cam.get("zoom_fim", z0 * 1.04) / z0, P.suave(min(1.0, t / max(0.1, dur))))
        zb, cx, cy = z0, cam.get("cx", 960), cam.get("cy", 540)
        for mv in sorted(cam.get("movs", []), key=lambda m_: m_["t"]):
            k = P.suave((t - mv["t"]) / mv.get("dur", 1.0))
            if k <= 0:
                continue
            zb = P.lerp(zb, mv.get("zoom", zb), k)
            cx = P.lerp(cx, mv.get("cx", cx), k)
            cy = P.lerp(cy, mv.get("cy", cy), k)
        tremor = cam.get("tremor", 0)
        if tremor:
            cx += tremor * math.sin(t * 7.1)
            cy += tremor * math.cos(t * 6.3)
        return zb * deriva, cx, cy

    @staticmethod
    def visivel(o, t):
        e, sd = o.get("t", -1e9), o.get("ate", 1e9)
        e = -1e9 if e is None else e
        sd = 1e9 if sd is None else sd
        if t < e or t > sd + 0.4:
            return 0.0
        if t < e + 0.4:
            return P.suave((t - e) / 0.4)
        if t > sd:
            return 1 - P.suave((t - sd) / 0.4)
        return 1.0

    def objeto(self, ctx, o, t, k):
        tp, x, y, s = o["tipo"], o.get("x", 960), o.get("chao", CHAO), o.get("escala", 1.0)
        dt = t - o.get("t", 0)
        if k < 1:
            ctx.push_group()
        if tp == "estrela":
            desenhar_estrela(ctx, x, y, s, t, o.get("forte", 1.0))
        elif tp == "manjedoura":
            desenhar_manjedoura(ctx, x, y, s, t, bebe=o.get("bebe", False))
        elif tp == "bebe":
            desenhar_bebe(ctx, x, y, s, t, f=o.get("olha", 1), aura=o.get("aura", True), olhos_abertos=o.get("olhos_abertos", False))
        elif tp == "fogueira":
            desenhar_fogueira(ctx, x, y, s, t)
        elif tp == "lamparina":
            desenhar_lamparina(ctx, x, y, s, t)
        elif tp == "raios":
            raios_de_luz(ctx, x, y, s, t, o.get("alfa", 0.35), o.get("n", 11), o.get("larg", 1.0))
        elif tp == "brilho":
            brilho_radial(ctx, x, y, o.get("raio", 300) * s, rgb(o.get("cor", "#fff1c0")), o.get("alfa", 0.6))
        elif tp == "particulas":
            particulas(ctx, x - o.get("larg", 600) / 2, y - o.get("alt", 500), x + o.get("larg", 600) / 2, y, t, o.get("n", 40),
                       tuple(rgb(o.get("cor", "#fff3c0"))[:3]), o.get("tam", 3.0), o.get("sem", 1), o.get("sobe", 12))
        elif tp == "pombas":
            desenhar_pombas(ctx, x, y, s, t)
        elif tp in ("ouro", "incenso", "mirra"):
            desenhar_presente_mago(ctx, tp, x, y, s)
        else:
            import natal_cenarios as NC
            NC.OBJETOS[tp](ctx, o, t, 1.0)
        if k < 1:
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(k)

    def quadro(self, t, n_quadro=0):
        sup = cairo.ImageSurface(cairo.FORMAT_RGB24, self.W, self.H)
        ctx = cairo.Context(sup)
        z, cx, cy = self.camera(t)
        esc = self.W / 1920 * z
        ctx.translate(self.W / 2, self.H / 2)
        ctx.scale(esc, esc)
        ctx.translate(-cx, -cy)
        cenario(ctx, self.spec.get("fundo", "papel"), t, self.spec)
        objs = self.spec.get("objetos", [])
        for o in objs:
            if not o.get("frente"):
                k = self.visivel(o, t)
                if k > 0:
                    self.objeto(ctx, o, t, k)
        atores = []
        for a in self.spec.get("atores", []):
            k = self.visivel({"t": a.get("entra_t", -1e9), "ate": a.get("sai_t", 1e9)}, t)
            if k > 0:
                atores.append((a, k))
        for a, k in sorted(atores, key=lambda ak: ak[0].get("chao", CHAO)):
            tp = a.get("tipo", "figura")
            if not a.get("flutua") and tp != "figura" or (tp == "figura" and not TIPOS.get(a.get("tipo_p", ""), {}).get("asas")):
                xs = P.estado_ator(a, t)[1] if tp == "figura" else a.get("x", 960)
                ss = a.get("escala", 1.0) * (1.6 if tp in ("burro", "boi", "camelo") else 1.0)
                preencher(ctx, lambda: (ctx.save(), ctx.translate(xs, a.get("chao", CHAO) + 4), ctx.scale(1.0, 0.16),
                                        ctx.arc(0, 0, 60 * ss, 0, 2 * math.pi), ctx.restore()), (0, 0, 0, 0.18 * k), None)
            if k < 1:
                ctx.push_group()
            if tp == "figura":
                desenhar_figura(ctx, a, t, n_quadro)
            elif tp == "ovelha":
                desenhar_ovelha(ctx, a.get("x", 960), a.get("chao", CHAO), a.get("escala", 1.0), t, a.get("olha", 1), hash(a["id"]) & 0xff,
                                pastando=a.get("pastando", False))
            elif tp == "burro":
                pose_x = P.estado_ator(dict(a, acoes=a.get("acoes", [])), t)[1] if a.get("acoes") else a.get("x", 960)
                anda = any(ac["acao"] == "andar" and ac["t"] <= t <= ac.get("ate", 1e9) for ac in a.get("acoes", []))
                desenhar_burro(ctx, pose_x, a.get("chao", CHAO), a.get("escala", 1.0), t, a.get("olha", 1), hash(a["id"]) & 0xff,
                               andando=anda, expressao=a.get("expressao", "normal"), carga=a.get("carga", False))
            elif tp == "boi":
                desenhar_boi(ctx, a.get("x", 960), a.get("chao", CHAO), a.get("escala", 1.0), t, a.get("olha", 1), hash(a["id"]) & 0xff)
            elif tp == "porco":
                import natal_cenarios as NC
                NC.desenhar_porco(ctx, a.get("x", 960), a.get("chao", CHAO), a.get("escala", 1.0), t, a.get("olha", 1), hash(a["id"]) & 0xff)
            elif tp == "camelo":
                pose_x = P.estado_ator(dict(a, acoes=a.get("acoes", [])), t)[1] if a.get("acoes") else a.get("x", 960)
                anda = any(ac["acao"] == "andar" and ac["t"] <= t <= ac.get("ate", 1e9) for ac in a.get("acoes", []))
                desenhar_camelo(ctx, pose_x, a.get("chao", CHAO), a.get("escala", 1.0), t, a.get("olha", 1), hash(a["id"]) & 0xff,
                                andando=anda, carga=a.get("carga", "#b8323a"))
            if k < 1:
                ctx.pop_group_to_source()
                ctx.paint_with_alpha(k)
        for o in objs:
            if o.get("frente"):
                k = self.visivel(o, t)
                if k > 0:
                    self.objeto(ctx, o, t, k)
        import natal_cenarios as NC
        if self.spec.get("fundo") in NC.FRENTE:
            NC.FRENTE[self.spec["fundo"]](ctx, t, self.spec)
        # luz da cena (noite/interior) e vinheta em coordenadas de tela
        ctx.identity_matrix()
        luz = self.spec.get("tom")
        if luz == "noite":
            ctx.set_source_rgba(0.04, 0.07, 0.2, 0.22)
            ctx.paint()
        elif luz == "quente":
            ctx.set_source_rgba(1.0, 0.75, 0.4, 0.07)
            ctx.paint()
        elif luz == "sonho":
            ctx.set_source_rgba(0.35, 0.45, 0.95, 0.16)
            ctx.paint()
            g = cairo.RadialGradient(self.W / 2, self.H / 2, self.H * 0.2, self.W / 2, self.H / 2, self.H * 0.9)
            g.add_color_stop_rgba(0, 1, 1, 1, 0.10)
            g.add_color_stop_rgba(1, 0.7, 0.8, 1.0, 0.0)
            ctx.set_source(g)
            ctx.paint()
        elif luz == "sombrio":
            ctx.set_source_rgba(0.05, 0.05, 0.12, 0.38)
            ctx.paint()
        elif luz == "interior_noite":
            lx, ly = self.spec.get("luz_xy", (960, 600))
            z, cx, cy = self.camera(t)
            sx = self.W / 2 + (lx - cx) * self.W / 1920 * z
            sy = self.H / 2 + (ly - cy) * self.W / 1920 * z
            g = cairo.RadialGradient(sx, sy, self.H * 0.12, sx, sy, self.H * 0.95)
            g.add_color_stop_rgba(0, 0.05, 0.04, 0.10, 0.0)
            g.add_color_stop_rgba(0.5, 0.05, 0.05, 0.14, 0.45)
            g.add_color_stop_rgba(1, 0.03, 0.03, 0.10, 0.72)
            ctx.set_source(g)
            ctx.paint()
            g2 = cairo.RadialGradient(sx, sy, 10, sx, sy, self.H * 0.55)
            g2.add_color_stop_rgba(0, 1.0, 0.72, 0.35, 0.18 + 0.02 * math.sin(t * 6))
            g2.add_color_stop_rgba(1, 1.0, 0.72, 0.35, 0.0)
            ctx.set_source(g2)
            ctx.paint()
        elif luz == "aurora":
            ctx.set_source_rgba(1.0, 0.6, 0.55, 0.08)
            ctx.paint()
        fade = self.spec.get("escurece")          # escurecer tudo (ex.: fim da cena)
        if fade:
            u = P.suave((t - fade[0]) / max(0.05, fade[1] - fade[0]))
            if u > 0:
                ctx.set_source_rgba(0, 0, 0, u * fade[2] if len(fade) > 2 else u)
                ctx.paint()
        g = cairo.RadialGradient(self.W / 2, self.H / 2, self.H * 0.42, self.W / 2, self.H / 2, self.H * 0.95)
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(1, 0, 0, 0, self.spec.get("vinheta", 0.38))
        ctx.set_source(g)
        ctx.paint()
        sup.flush()
        img = np.ndarray((self.H, self.W, 4), np.uint8, buffer=sup.get_data())[:, :, :3].copy()
        return img
