"""Direcao de cena do video 'O ano que teve 445 dias' (motor anime).
Cada cena e uma funcao f(T) -> spec (anime_fundos.CenaA). T: duracao, tempo de cada palavra (T.p) e
intervalos de fala de cada personagem (T.fala)."""
from cenas_natal import Tempo, norm   # noqa: F401  (Tempo e usado pelo render)

CH = 960


# ------------------------------------------------------------------ ajudantes
def P(id_, tipo, x, escala=1.0, olha=1, acoes=None, chao=CH, **kw):
    d = {"id": id_, "tipo_p": tipo, "x": x, "chao": chao, "escala": escala, "olha": olha,
         "acoes": acoes or [{"t": 0, "acao": "parado"}]}
    d.update(kw)
    return d


def A(t, acao, **kw):
    d = {"t": t, "acao": acao}
    d.update(kw)
    return d


def cam(z0=1.0, z1=None, cx=960, cy=540, movs=None):
    c = {"zoom": z0, "zoom_fim": z1 if z1 is not None else z0 * 1.04, "cx": cx, "cy": cy}
    if movs:
        c["movs"] = movs
    return c


def mov(t, dur=0.6, **kw):
    d = {"t": t, "dur": dur}
    d.update(kw)
    return d


import anime as _AN


def cab_y(escala, chao=CH):
    return _AN.cabeca_y(chao, 64 * escala)


def close(x, escala=1.0, z=2.2, chao=CH, dy=0.0, z1=None):
    k = 0.80 if _AN.CHIBI else 0.86 if _AN.MEIO else 0.92 if _AN.SHONEN else 1.0   # cabeca maior: menos zoom no close
    folga = 25 if _AN.CHIBI else 16 if _AN.MEIO else 10 if _AN.SHONEN else 0
    return cam(z * k, (z1 or z * 1.05) * k, x, cab_y(escala, chao) + 150 / z + dy - folga * escala)


def O(tipo, **kw):
    d = {"tipo": tipo}
    if tipo == "texto":
        d["tela"] = True
    d.update(kw)
    return d


def R(texto, x, y, t, **kw):
    d = {"tipo": "rotulo", "texto": texto, "x": x, "y": y, "t": t, "tela": True}
    d.update(kw)
    return d


def S(fundo, T, atores=(), objetos=(), camera=None, **kw):
    d = {"fundo": fundo, "atores": list(atores), "objetos": list(objetos), "camera": camera or cam(), "duracao": T.dur}
    d.update(kw)
    return d


def fala(T, papel):
    return T.fala(papel)


# ------------------------------------------------------------------ GANCHO
def c_anuncio(T):
    return S("forum", T, camera=cam(1.15, 1.25, 960, 560), atores=[
        P("arauto", "pontifice", 1180, 1.25, olha=-1, segura="decreto", acoes=[A(0, "ler"), A(T.f(0.45), "decretar")]),
        P("povo", "povo", 700, 1.2, olha=1, acoes=[A(0, "parado"), A(T.f(0.5), "surpreso")]),
    ], emotes=[{"t": T.f(0.55), "ator": "povo", "tipo": "!"}])


def c_445_impacto(T):
    return S("drama", T, objetos=[O("contador", x=960, y=470, t0=0.0, dur=0.7, v0=0, v1=445, sufixo="", tam=330, frente=True),
                                  O("texto", texto="DIAS", x=960, y=700, t=0.45, tam=120, cor="#ffffff", frente=True)],
             camera=cam(1.0, 1.08), flash=[0.0], foco=[{"t": 0.0, "ate": T.dur, "cx": 960, "cy": 520, "alfa": 0.35}],
             fundo_p={"c1": "#2a0f3a", "c2": "#ff5a3a"}, tremores=[{"t": 0.0, "dur": 0.4, "amp": 16}])


def c_15_meses(T):
    return S("info", T, objetos=[O("barra_ano", x=960, y=520, t0=0.0, extras_t=[0.25, 0.45, 0.65], frente=True),
                                 R("15 MESES", 960, 330, 0.8, tam=70)], camera=cam(1.0, 1.04))


def c_salario(T):
    return S("forum", T, atores=[P("povo", "povo", 960, 1.6, olha=1, acoes=[A(0, "duvida", exp="preocupado")])],
             camera=close(960, 1.6, 1.7), emotes=[{"t": 0.3, "ator": "povo", "tipo": "suor", "dx": -150, "dy": -20}],
             objetos=[R("SALÁRIO: O MESMO", 1490, 250, 0.5, tam=50, cor="#ff4d6d", cor_txt="#ffffff")])


def c_povo_chocado(T):
    return S("drama", T, atores=[P("povo", "povo", 960, 1.8, olha=1, acoes=[A(0, "chocado")], falas=fala(T, "povo"))],
             camera=close(960, 1.8, 1.6), fundo_p={"c1": "#0d2a5a", "c2": "#46c3ff"},
             foco=[{"t": 0.0, "ate": T.dur, "cx": 960, "cy": 450, "alfa": 0.45}], flash=[0.0], tremores=[{"t": 0, "dur": 0.5, "amp": 12}],
             emotes=[{"t": 0.05, "ator": "povo", "tipo": "!", "dx": 150, "dy": -20}])


def c_roma_verdade(T):
    return S("forum", T, camera=cam(1.0, 1.1, 960, 520), entrada="chicote",
             objetos=[R("ROMA ANTIGA", 960, 112, 0.4, tam=60, cor="#ffd23a")])


def c_dez_dias_somem(T):
    return S("info", T, objetos=[O("calendario", x=960, y=520, escala=1.25, de=(4, "outubro", "quinta-feira"),
                                   para=(15, "outubro", "sexta-feira"), t_vira=T.f(0.35))],
             flash=[T.f(0.35) + 0.2], sfx=[{"t": T.f(0.35) + 0.22, "texto": "SUMIU!", "x": 1450, "y": 300, "tam": 110}])


def c_30_fev(T):
    return S("info", T, objetos=[O("calendario", x=960, y=520, escala=1.25, de=(30, "fevereiro", "?!"), destaque=True)],
             sfx=[{"t": 0.3, "texto": "?!", "x": 1380, "y": 330, "tam": 170, "cor": "#46c3ff"}], fundo_p={"c1": "#1a1240", "c2": "#3a1d6c"})


def c_reveillon_1jan(T):
    return S("reveillon", T, objetos=[O("calendario", x=960, y=430, escala=1.0, de=(1, "janeiro", "Ano-Novo"))],
             camera=cam(1.0, 1.06, 960, 520))


def c_guerra_espanha(T):
    return S("drama", T, fundo_p={"c1": "#1a0606", "c2": "#c9302a"}, flash=[0.05],
             objetos=[O("texto", texto="UMA GUERRA", x=960, y=430, t=0.05, tam=150, cor="#ffd23a"),
                      O("texto", texto="NA ESPANHA?!", x=960, y=600, t=0.35, tam=130, cor="#ffffff")],
             tremores=[{"t": 0.05, "dur": 0.5, "amp": 14}])


def c_hoje(T):
    return S("info", T, objetos=[O("calendario", x=640, y=520, escala=1.0, de=(31, "dezembro", "hoje"),
                                   para=(1, "janeiro", "amanhã"), t_vira=T.f(0.45)),
                                 O("texto", texto="A HISTÓRIA MALUCA", x=1300, y=430, t=0.3, tam=72, cor="#ffd23a"),
                                 O("texto", texto="DO CALENDÁRIO", x=1300, y=540, t=0.55, tam=72, cor="#ffffff")],
             camera=cam(1.0, 1.06))


# ------------------------------------------------------------------ ROMA
def c_roma_chega(T):
    return S("forum", T, entrada="chicote", camera=cam(1.0, 1.12, 960, 520, movs=[mov(0, 3.5, zoom=1.05, cx=960, cy=560)]), atores=[
        P("povo", "povo", 300, 0.95, olha=1, acoes=[A(0, "andar", para=760, ate=3.2), A(3.2, "parado")]),
        P("cidada", "brasileira", 1500, 0.9, olha=-1, visual={"roupa": "tunica", "cor": "#d98a6a", "cinto": "#7a3a2a"}, acoes=[A(0, "parado")]),
    ], objetos=[R("ROMA, UNS 2.000 ANOS ATRÁS", 960, 105, 0.5, tam=46)])


def c_criativo(T):
    return S("forum", T, atores=[P("povo", "povo", 960, 1.6, olha=1, acoes=[A(0, "pensar")])], camera=close(960, 1.6, 1.7),
             emotes=[{"t": 0.2, "ator": "povo", "tipo": "suor", "dx": -150, "dy": -20}],
             objetos=[R("“CRIATIVO”...", 1490, 240, 0.3, tam=56)])


def c_355(T):
    return S("info", T, objetos=[O("contador", x=700, y=470, t0=0.0, dur=0.9, v0=0, v1=355, tam=230, frente=True),
                                 R("ANO ROMANO", 700, 650, 0.3, tam=44),
                                 O("contador", x=1300, y=470, t0=T.p("dez", padrao=0.4), dur=0.9, v0=0, v1=365, tam=230,
                                   cor="#46c3ff", frente=True, t=T.p("dez", padrao=0.4) - 0.1),
                                 R("ANO DO SOL", 1300, 650, T.p("dez", padrao=0.4), tam=44, cor="#46c3ff")])


def c_compensar(T):
    return S("espaco", T, fundo_p={"vel": 0.5}, objetos=[R("FALTAVAM UNS 10 DIAS", 960, 160, 0.3, tam=54, cor="#ff4d6d", cor_txt="#ffffff")],
             camera=cam(1.0, 1.08))


def c_mercedonio(T):
    tm = T.p("mercedo", padrao=0.6)
    return S("info", T, objetos=[O("barra_ano", x=960, y=520, t0=0.0, extras_t=[max(0.3, tm - 0.3)], frente=True),
                                 R("MERCEDÔNIO", 760, 360, tm, tam=56, cor="#e9604a", cor_txt="#ffffff")])


def c_pontifice_entra(T):
    return S("senado", T, camera=cam(1.1, 1.18, 1060, 560), atores=[
        P("pont", "pontifice", 1600, 1.45, olha=-1, acoes=[A(0, "andar", para=1080, ate=2.4), A(2.4, "malicia")]),
    ], objetos=[R("QUEM DECIDIA?", 700, 250, T.p("decidia", padrao=0.3), tam=56)])


def c_politico(T):
    return S("drama", T, fundo_p={"c1": "#1a0a2a", "c2": "#7a3ac9"},
             atores=[P("pont", "pontifice", 960, 1.8, olha=1, acoes=[A(0, "malicia")])], camera=close(960, 1.8, 1.6),
             emotes=[{"t": 0.2, "ator": "pont", "tipo": "brilho", "dx": 120, "dy": -80}],
             objetos=[R("SACERDOTE", 1560, 180, 0.3, tam=42, cor="#ffffff"),
                      R("PONTÍFICE MÁXIMO", 1560, 270, T.p("pontif", padrao=0.4), tam=42, cor="#46c3ff"),
                      R("TAMBÉM ERA POLÍTICO", 1560, 360, T.p("politico", padrao=0.75), tam=42)])


def c_aliado(T):
    return S("senado", T, camera=cam(1.15, 1.2, 960, 600), atores=[
        P("pont", "pontifice", 700, 1.5, olha=1, acoes=[A(0, "parado"), A(T.p("bota", padrao=0.5), "acenar", exp="feliz")]),
        P("aliado", "cicero", 1220, 1.5, olha=-1, visual={"borda": "#2a7a3a"}, acoes=[A(0, "parado", exp="feliz"),
                                                                                    A(T.p("bota", padrao=0.5), "comemorar")]),
    ], objetos=[R("ALIADO", 1268, 118, 0.2, tam=44, cor="#4cd964"),
                R("+1 MÊS", 960, 330, T.p("bota", padrao=0.5), tam=70, cor="#4cd964", cor_txt="#0a2a10")])


def c_inimigo(T):
    tc = T.p("corta", padrao=0.4)
    return S("senado", T, camera=cam(1.15, 1.2, 960, 600), atores=[
        P("pont", "pontifice", 700, 1.5, olha=1, acoes=[A(0, "bravo", exp="malicioso")]),
        P("inimigo", "cicero", 1220, 1.5, olha=-1, visual={"cabelo": "#8a2a2a", "borda": "#3a3a8a"},
          acoes=[A(0, "parado", exp="bravo"), A(tc + 0.4, "chocado"), A(T.p("embora", padrao=0.75), "correr", para=2300,
                                                                       ate=T.p("embora", padrao=0.75) + 1.2, olha=1)]),
    ], objetos=[R("INIMIGO", 1268, 118, 0.2, tam=44, cor="#ff4d6d", cor_txt="#ffffff"),
                R("−1 MÊS", 960, 330, tc, tam=70, cor="#ff4d6d", cor_txt="#ffffff")],
             sfx=[{"t": T.p("embora", padrao=0.75), "texto": "TCHAU!", "x": 1500, "y": 380, "tam": 120}])


def c_pont_fala(T):
    return S("drama", T, fundo_p={"c1": "#14061f", "c2": "#5a2a9a"},
             atores=[P("pont", "pontifice", 960, 1.9, olha=-1, acoes=[A(0, "malicia")], falas=fala(T, "pontifice"))],
             camera=close(960, 1.9, 1.55), emotes=[{"t": T.f(0.7), "ator": "pont", "tipo": "brilho", "dx": 120, "dy": -60}])


def c_que_dia(T):
    return S("campo", T, atores=[P("povo", "povo", 900, 1.3, olha=1, acoes=[A(0, "pensar", exp="confuso")])],
             camera=cam(1.15, 1.22, 920, 600), emotes=[{"t": 0.3, "ator": "povo", "tipo": "?", "dx": 90}],
             objetos=[R("QUE DIA É HOJE?", 1390, 270, 0.5, tam=54)])


def c_cesar_entra(T):
    return S("drama", T, fundo_p={"c1": "#1a0a2a", "c2": "#ffb703"}, entrada="chicote",
             atores=[P("cesar", "cesar", 960, 1.5, olha=1, acoes=[A(0, "decretar", exp="determinado")])],
             camera=cam(1.15, 1.22, 960, cab_y(1.5) + 180), flash=[0.0],
             foco=[{"t": 0, "ate": T.dur, "cx": 960, "cy": 450, "alfa": 0.3}],
             objetos=[O("texto", texto="JÚLIO CÉSAR", x=450, y=480, t=T.p("julio", padrao=0.3), tam=100, cor="#ffd23a", frente=True)])


def c_cesar_dono(T):
    return S("forum", T, atores=[P("cesar", "cesar", 820, 1.3, olha=1, segura="pergaminho", acoes=[A(0, "apontar", exp="determinado")])],
             camera=cam(1.1, 1.16, 900, 580), objetos=[R("DONO DO CALENDÁRIO", 1500, 470, T.p("dono", padrao=0.5), tam=50)])


def c_guerra_galia(T):
    return S("campo", T, atores=[P("cesar", "cesar", 300, 1.2, olha=1, acoes=[A(0, "correr", para=1650, ate=T.dur)])],
             velocidade=[{"t": 0, "ate": T.dur, "alfa": 0.35}], camera=cam(1.05, 1.1, 960, 600),
             sfx=[{"t": T.p("galia", padrao=0.3), "texto": "GÁLIA!", "x": 960, "y": 260, "tam": 130},
                  {"t": T.p("civil", padrao=0.7), "texto": "GUERRA CIVIL!", "x": 960, "y": 420, "tam": 110, "cor": "#ff4d6d"}])


def c_sem_meses(T):
    return S("info", T, objetos=[O("barra_ano", x=960, y=520, t0=0.0, extras_t=[], frente=True),
                                 R("NINGUÉM COLOCAVA OS MESES EXTRAS", 960, 330, 0.4, tam=46, cor="#ff4d6d", cor_txt="#ffffff")])


def c_cesar_volta(T):
    return S("forum", T, atores=[P("cesar", "cesar", 1500, 1.2, olha=-1, acoes=[A(0, "andar", para=1100, ate=2.2), A(2.2, "surpreso")])],
             camera=cam(1.05, 1.12, 1100, 560), emotes=[{"t": 2.3, "ator": "cesar", "tipo": "!", "dx": 90}],
             objetos=[R("3 MESES FORA DAS ESTAÇÕES", 960, 100, T.p("tres", padrao=0.5), tam=50, cor="#ff4d6d", cor_txt="#ffffff")])


def c_festa_errada(T):
    return S("campo", T, fundo_p={"faixa": "FESTA DA COLHEITA"}, camera=cam(1.0, 1.08, 960, 600), atores=[
        P("povo", "povo", 700, 1.1, olha=1, acoes=[A(0, "comemorar"), A(T.f(0.55), "pensar", exp="confuso")]),
        P("cidada", "brasileira", 1220, 1.05, olha=-1, visual={"roupa": "tunica", "cor": "#d98a6a", "cinto": "#7a3a2a"},
          acoes=[A(0, "comemorar"), A(T.f(0.6), "duvida", exp="preocupado")]),
    ], emotes=[{"t": T.f(0.6), "ator": "povo", "tipo": "suor", "dx": -60}],
             sfx=[{"t": T.p("bagun", padrao=0.85), "texto": "BAGUNÇA!", "x": 960, "y": 150, "tam": 120}])


# ------------------------------------------------------------------ 445 DIAS
def c_alexandria(T):
    return S("alexandria", T, camera=cam(1.0, 1.1, 960, 560), atores=[
        P("sosig", "sosigenes", 1250, 1.2, olha=-1, segura="astrolabio", acoes=[A(0, "parado", exp="pensativo")]),
        P("cesar", "cesar", 300, 1.2, olha=1, acoes=[A(0, "andar", para=700, ate=2.2), A(2.2, "parado")]),
    ], objetos=[O("texto", texto="SOSÍGENES", x=1250, y=170, t=T.p("sosig", padrao=0.6), tam=80, cor="#46c3ff", frente=True),
                R("ASTRÔNOMO DE ALEXANDRIA", 1250, 260, T.p("sosig", padrao=0.6) + 0.2, tam=36)])


def c_sosig_fala(T):
    return S("alexandria", T, atores=[P("sosig", "sosigenes", 960, 1.8, olha=-1, acoes=[A(0, "falar"), A(T.p("tres", padrao=0.6), "decretar")],
                                        falas=fala(T, "sosigenes"))],
             camera=close(960, 1.8, 1.6),
             sfx=[{"t": T.p("tres", padrao=0.6), "texto": "3!", "x": 1450, "y": 300, "tam": 220}],
             foco=[{"t": T.p("tres", padrao=0.6), "ate": T.dur, "cx": 960, "cy": 460, "alfa": 0.3}])


def c_tres_meses(T):
    t23, t33, t34 = T.p("23", padrao=0.4), T.p("33", padrao=0.65), T.p("34", padrao=0.75)
    return S("info", T, objetos=[O("barra_ano", x=960, y=560, t0=0.0, extras_t=[t23, t33, t34], frente=True),
                                 R("46 a.C.", 960, 300, 0.4, tam=64)],
             sfx=[{"t": t23, "texto": "+23", "x": 520, "y": 400, "tam": 90, "cor": "#e9604a"},
                  {"t": t33, "texto": "+33", "x": 1350, "y": 380, "tam": 90, "cor": "#e9604a"},
                  {"t": t34, "texto": "+34", "x": 1560, "y": 420, "tam": 90, "cor": "#e9604a"}])


def c_total_445(T):
    return S("drama", T, fundo_p={"c1": "#2a0f3a", "c2": "#ffb703"},
             objetos=[O("contador", x=960, y=450, t0=0.1, dur=1.1, v0=355, v1=445, tam=320, frente=True),
                      O("texto", texto="O ANO MAIS LONGO DA HISTÓRIA", x=960, y=700, t=T.p("longo", padrao=0.4), tam=64, cor="#ffffff")],
             flash=[1.2], tremores=[{"t": 1.2, "dur": 0.4, "amp": 14}], foco=[{"t": 1.2, "ate": T.dur, "cx": 960, "cy": 450, "alfa": 0.3}])


def c_ultimo_ano(T):
    return S("senado", T, atores=[P("cesar", "cesar", 960, 1.5, olha=1, acoes=[A(0, "decretar", exp="determinado")])],
             camera=cam(1.16, 1.22, 960, cab_y(1.5) + 150),
             objetos=[R("“O ÚLTIMO ANO DA CONFUSÃO”", 400, 520, 0.3, tam=46)])


def c_povo_promete(T):
    return S("forum", T, atores=[P("povo", "povo", 960, 1.8, olha=-1, acoes=[A(0, "duvida", exp="duvida")], falas=fala(T, "povo"))],
             camera=close(960, 1.8, 1.6), emotes=[{"t": 0.2, "ator": "povo", "tipo": "suor", "dx": 150, "dy": -20}])


def c_cesar_decreta(T):
    return S("forum", T, camera=cam(1.0, 1.08, 960, 560), atores=[
        P("cesar", "cesar", 960, 1.35, olha=1, segura="decreto", acoes=[A(0, "decretar", exp="determinado")], falas=fala(T, "cesar")),
        P("povo", "povo", 420, 1.0, olha=1, acoes=[A(0, "parado"), A(T.p("365", padrao=0.4), "comemorar")]),
        P("cidada", "brasileira", 1500, 0.95, olha=-1, visual={"roupa": "tunica", "cor": "#d98a6a", "cinto": "#7a3a2a"},
          acoes=[A(0, "parado"), A(T.p("365", padrao=0.4), "comemorar")]),
    ], objetos=[R("365 DIAS", 540, 110, T.p("365", padrao=0.4), tam=60),
                R("+1 DIA A CADA 4 ANOS", 1390, 110, T.p("quatro", padrao=0.7), tam=46, cor="#4cd964", cor_txt="#0a2a10")],
             flash=[T.p("365", padrao=0.4)])


def c_bissexto(T):
    tb = T.p("bis", n=2, padrao=0.8)
    return S("info", T, objetos=[
        O("texto", texto="ANO BISSEXTO", x=960, y=180, t=0.2, tam=90, cor="#ffd23a", frente=True),
        O("calendario", x=720, y=560, escala=0.95, de=(24, "fevereiro", "6º dia antes de março"), t=T.p("repetiam", padrao=0.55) + 0.3),
        O("calendario", x=1200, y=560, escala=0.95, de=(24, "fevereiro", "de novo!"), t=tb, destaque=True),
        O("texto", texto="BIS SEXTO = O SEXTO, 2 VEZES", x=960, y=880, t=tb + 0.2, tam=58, cor="#ffffff", frente=True)],
             sfx=[{"t": 0.5, "texto": "?", "x": 960, "y": 560, "tam": 300, "ang": 0.08, "ate": T.p("repetiam", padrao=0.55)}])


def c_ceu_constelacao(T):
    return S("alexandria", T, camera=cam(1.0, 1.08, 960, 520), atores=[
        P("povo", "povo", 700, 1.3, olha=1, acoes=[A(0, "apontar_ceu", exp="feliz")]),
        P("cicero", "cicero", 1500, 1.3, olha=-1, acoes=[A(0, "andar", para=1250, ate=2.0), A(2.0, "cruzar", exp="sarcastico")]),
    ], objetos=[R("CÍCERO", 1250, 230, T.p("cicero", padrao=0.8), tam=50)])


def c_cicero_fala(T):
    return S("drama", T, fundo_p={"c1": "#0a1a2a", "c2": "#3a7ac9"},
             atores=[P("cicero", "cicero", 960, 1.9, olha=-1, acoes=[A(0, "cruzar", exp="sarcastico")], falas=fala(T, "cicero"))],
             camera=close(960, 1.9, 1.55), emotes=[{"t": 1.0, "ator": "cicero", "tipo": "brilho", "dx": 120, "dy": -15}])


def c_1jan_45(T):
    return S("info", T, objetos=[O("calendario", x=960, y=500, escala=1.2, de=(1, "janeiro", "45 a.C."))],
             sfx=[{"t": 0.2, "texto": "COMEÇOU!", "x": 1420, "y": 320, "tam": 100, "cor": "#4cd964"}])


def c_assassinado(T):
    return S("drama", T, fundo_p={"c1": "#050205", "c2": "#7a0a12"},
             atores=[P("cesar", "cesar", 960, 1.5, olha=1, acoes=[A(0, "triste", exp="triste")])],
             camera=cam(1.1, 1.18, 960, cab_y(1.5) + 170), flash=[T.p("assass", padrao=0.6)],
             objetos=[R("IDOS DE MARÇO, 44 a.C.", 1520, 300, T.p("assass", padrao=0.6), tam=48, cor="#ff4d6d", cor_txt="#ffffff")],
             escurece=(T.dur - 0.6, T.dur, 0.5))


def c_julho(T):
    return S("info", T, objetos=[O("calendario", x=960, y=520, escala=1.2, de=("V", "quintílis", "5º mês"),
                                   para=("VII", "julho", "Julius"), t_vira=T.p("julius", padrao=0.4))],
             sfx=[{"t": T.p("julius", padrao=0.4) + 0.2, "texto": "JÚLIO CÉSAR", "x": 960, "y": 170, "tam": 90, "cor": "#ffd23a", "ang": 0}])


def c_agosto(T):
    return S("forum", T, atores=[P("aug", "augusto", 700, 1.3, olha=1, acoes=[A(0, "decretar", exp="feliz")])],
             camera=cam(1.05, 1.1, 900, 560), emotes=[{"t": 0.3, "ator": "aug", "tipo": "brilho", "dx": 100, "dy": -90}],
             objetos=[O("calendario", x=1350, y=480, escala=0.9, de=("VI", "sextílis", "6º mês"), para=("VIII", "agosto", "Augusto"),
                        t_vira=T.p("sextilis", padrao=0.6) + 0.5),
                      R("IMPERADOR AUGUSTO", 330, 110, 0.3, tam=46)])


def c_mito(T):
    tl = T.p("lenda", padrao=0.75)
    return S("forum", T, atores=[P("aug", "augusto", 900, 1.4, olha=1, acoes=[A(0, "malicia", exp="malicioso")])],
             camera=cam(1.1, 1.15, 960, 560),
             objetos=[O("calendario", x=1400, y=520, escala=0.8, de=(29, "fevereiro", "o dia 'roubado'"), ate=tl)],
             sfx=[{"t": tl, "texto": "MITO!", "x": 1430, "y": 470, "tam": 200, "cor": "#ff4d6d", "ang": -0.2, "ate": T.dur}],
             flash=[tl], tremores=[{"t": tl, "dur": 0.4, "amp": 14}])


# ------------------------------------------------------------------ JANEIRO
def c_jan_marco(T):
    return S("info", T, objetos=[O("calendario", x=960, y=520, escala=1.2, de=(1, "janeiro", "começo do ano?"),
                                   para=(1, "março", "começo do ano!"), t_vira=T.p("romano", padrao=0.6))],
             atores=[], sfx=[{"t": T.p("nem", padrao=0.4), "texto": "?", "x": 1420, "y": 330, "tam": 160, "cor": "#46c3ff"}])


def c_setembro(T):
    xs = [360, 760, 1160, 1560]
    pal = [("setembro", "SETEMBRO", "7"), ("outubro", "OUTUBRO", "8"), ("novembro", "NOVEMBRO", "9"), ("dezembro", "DEZEMBRO", "10")]
    objs = [O("texto", texto="O ANO COMEÇAVA EM MARÇO", x=960, y=170, t=0.1, tam=60, cor="#ffd23a", frente=True)]
    for x, (p, nome, num) in zip(xs, pal):
        tp = T.p(p, padrao=0.3)
        objs.append(O("calendario", x=x, y=560, escala=0.75, de=(num, nome, f"{num}º mês"), t=tp, destaque=True))
    return S("info", T, objetos=objs)


def c_rebeliao(T):
    return S("drama", T, fundo_p={"c1": "#1a0606", "c2": "#c9302a"}, flash=[T.p("guerra", padrao=0.25)],
             objetos=[O("texto", texto="153 a.C.", x=960, y=380, t=T.p("153", padrao=0.5), tam=150, cor="#ffd23a", frente=True),
                      R("REBELIÃO ONDE HOJE É A ESPANHA", 960, 600, T.p("rebel", padrao=0.7), tam=50)],
             sfx=[{"t": T.p("guerra", padrao=0.25), "texto": "GUERRA!", "x": 960, "y": 200, "tam": 120, "cor": "#ffffff"}],
             tremores=[{"t": T.p("guerra", padrao=0.25), "dur": 0.4, "amp": 12}])


def c_consul(T):
    tj = T.p("anteciparam", padrao=0.75)
    return S("senado", T, camera=cam(1.0, 1.05, 960, 560), atores=[
        P("consul", "cicero", 400, 1.15, olha=1, visual={"borda": "#b8862a", "cabelo": "#3a2a20"},
          acoes=[A(0, "correr", para=1000, ate=1.8), A(1.8, "parado", exp="preocupado")]),
    ], objetos=[R("NOVO CÔNSUL", 700, 230, 0.3, tam=46),
                O("calendario", x=1450, y=470, escala=0.8, de=(15, "março", "posse"), para=(1, "janeiro", "posse!"), t_vira=tj)],
             velocidade=[{"t": 0, "ate": 1.6, "alfa": 0.3}], flash=[tj + 0.2])


def c_burocracia(T):
    return S("reveillon", T, camera=cam(1.0, 1.06, 960, 560), atores=[
        P("br1", "brasileiro", 700, 1.15, olha=1, acoes=[A(0, "comemorar")]),
        P("br2", "brasileira", 1200, 1.1, olha=-1, acoes=[A(0, "comemorar")]),
    ], objetos=[R("BUROCRACIA DE GUERRA", 960, 240, T.p("burocr", padrao=0.5), tam=56, cor="#ffd23a")])


def c_jano(T):
    return S("jano", T, camera=cam(1.3, 1.36, 960, 470),
             objetos=[O("texto", texto="JANO", x=960, y=150, t=T.p("jano", padrao=0.2), tam=110, cor="#ffd23a", frente=True),
                      R("ANO QUE PASSOU", 330, 420, T.p("passou", padrao=0.6), tam=44),
                      R("ANO QUE VEM", 1600, 420, T.p("vem", padrao=0.85), tam=44, cor="#4cd964", cor_txt="#0a2a10")])


# ------------------------------------------------------------------ 1582
def c_onze_minutos(T):
    return S("espaco", T, fundo_p={"vel": 0.6}, camera=cam(1.0, 1.06),
             objetos=[R("365 DIAS E UM QUARTO?", 960, 150, 0.4, tam=54),
                      R("−11 MINUTOS", 960, 780, T.p("onze", padrao=0.7), tam=70, cor="#ff4d6d", cor_txt="#ffffff")])


def c_128(T):
    return S("info", T, objetos=[O("texto", texto="11 MIN/ANO", x=560, y=480, t=0.1, tam=110, cor="#ffffff", frente=True),
                                 O("texto", texto="→", x=960, y=480, t=T.p("128", padrao=0.5), tam=140, cor="#ffd23a", frente=True),
                                 O("texto", texto="1 DIA", x=1380, y=480, t=T.p("dia", padrao=0.8), tam=150, cor="#ff4d6d", frente=True),
                                 R("A CADA 128 ANOS", 960, 700, T.p("128", padrao=0.5), tam=50)])


def c_equinocio(T):
    t11 = T.p("11", padrao=0.6)
    return S("info", T, objetos=[R("1582: 10 DIAS ATRASADO", 960, 170, 0.2, tam=54),
                                 O("calendario", x=760, y=560, escala=1.0, de=(21, "março", "equinócio"),
                                   para=(11, "março", "equinócio!?"), t_vira=t11),
                                 R("PÁSCOA BAGUNÇADA", 1350, 560, T.p("pascoa", padrao=0.85), tam=50, cor="#ff4d6d", cor_txt="#ffffff")])


def c_papa_entra(T):
    ta = T.p("assinou", padrao=0.6)
    return S("vaticano", T, camera=cam(1.0, 1.08, 960, 560), atores=[
        P("papa", "papa", 960, 1.25, olha=1, segura="decreto", acoes=[A(0, "parado"), A(ta, "decretar", exp="determinado")]),
        P("astr1", "astronomo", 520, 1.05, olha=1, segura="pergaminho", acoes=[A(0, "ler")]),
        P("astr2", "astronomo", 1420, 1.05, olha=-1, visual={"cabelo": "#8a8a8a"}, segura="astrolabio", acoes=[A(0, "parado", exp="pensativo")]),
    ], objetos=[O("texto", texto="PAPA GREGÓRIO XIII", x=960, y=150, t=T.p("papa", padrao=0.2), tam=80, cor="#ffd23a", frente=True)],
             flash=[ta])


def c_papa_fala(T):
    return S("vaticano", T, atores=[P("papa", "papa", 960, 1.8, olha=-1, segura="decreto", acoes=[A(0, "decretar", exp="determinado")],
                                      falas=fala(T, "papa"))],
             camera=close(960, 1.8, 1.55), foco=[{"t": T.p("quinze", padrao=0.7), "ate": T.dur, "cx": 960, "cy": 460, "alfa": 0.3}],
             flash=[T.p("quinze", padrao=0.7)])


def c_paises(T):
    nomes = [("italia", "ITÁLIA", 420, 380), ("espanha", "ESPANHA", 1500, 360), ("portugal", "PORTUGAL", 520, 640),
             ("polonia", "POLÔNIA", 1400, 660)]
    objs = [R(n, x, y, T.p(p, padrao=0.2 + 0.1 * i), tam=60, cor=["#4cd964", "#ffd23a", "#ff4d6d", "#46c3ff"][i])
            for i, (p, n, x, y) in enumerate(nomes)]
    return S("info", T, objetos=objs + [O("texto", texto="1582", x=960, y=520, t=0.1, tam=150, cor="#ffffff", frente=True)])


def c_dorme(T):
    return S("quarto", T, tom="noite", camera=cam(1.1, 1.16, 900, 640), objetos=[
        O("cama", x=820, y=960, escala=1.5),
        O("cabeca_dormindo", x=520, y=690, escala=1.5, ator={"tipo_p": "dorminhoca"}, ang=-1.2),
        O("coberta", x=820, y=960, escala=1.5, cor="#6a8fc9", frente=False),
        O("calendario", x=1480, y=740, escala=0.7, de=(4, "outubro", "quinta-feira")),
        O("emote", emote="zzz", x=640, y=520, escala=1.4, t=0.0, frente=True),
    ])


def c_acorda(T):
    tv = 0.5
    return S("quarto", T, fundo_p={"dia": True}, camera=cam(1.1, 1.14, 900, 640), objetos=[
        O("cama", x=820, y=960, escala=1.5),
        O("cabeca_dormindo", x=520, y=690, escala=1.5, ator={"tipo_p": "dorminhoca"}, ang=-1.2, acorda=0.8, exp_acordada="surpreso"),
        O("coberta", x=820, y=960, escala=1.5, cor="#6a8fc9"),
        O("calendario", x=1480, y=740, escala=0.7, de=(4, "outubro", "quinta-feira"), para=(15, "outubro", "sexta-feira"), t_vira=tv),
    ], flash=[tv + 0.2], sfx=[{"t": tv + 0.25, "texto": "15?!", "x": 1480, "y": 430, "tam": 110}])


def c_dorminhoca_fala(T):
    return S("quarto", T, fundo_p={"dia": True}, camera=cam(1.6, 1.68, 600, 700), objetos=[
        O("cama", x=820, y=960, escala=1.5),
        O("cabeca_dormindo", x=540, y=660, escala=1.5, ator={"tipo_p": "dorminhoca", "falas": fala(T, "dorminhoca")}, ang=-0.5,
          acorda=-1, exp_acordada="confuso"),
        O("coberta", x=820, y=960, escala=1.5, cor="#6a8fc9"),
    ], foco=[{"t": 0, "ate": T.dur, "cx": 960, "cy": 520, "alfa": 0.25}],
             sfx=[{"t": 0.2, "texto": "?", "x": 1300, "y": 300, "tam": 160, "cor": "#46c3ff"}])


def c_semana(T):
    return S("info", T, objetos=[
        O("calendario", x=620, y=520, escala=0.9, de=(4, "outubro", "quinta-feira")),
        O("texto", texto="→", x=960, y=520, t=0.3, tam=140, cor="#ffd23a", frente=True),
        O("calendario", x=1300, y=520, escala=0.9, de=(15, "outubro", "sexta-feira"), t=0.5),
        R("A SEMANA SEGUIU NORMAL", 960, 180, 0.4, tam=50, cor="#4cd964", cor_txt="#0a2a10")])


def c_brasil(T):
    return S("info", T, fundo_p={"c1": "#06301a", "c2": "#0a5a3a"}, objetos=[
        R("PORTUGAL", 960, 330, T.p("portugal", padrao=0.2), tam=70, cor="#ff4d6d", cor_txt="#ffffff"),
        R("BRASIL (COLÔNIA)", 960, 560, T.p("brasil", padrao=0.6), tam=80, cor="#ffd23a", cor_txt="#06301a"),
        O("texto", texto="CALENDÁRIO NOVO", x=960, y=780, t=T.p("novo", padrao=0.85), tam=70, cor="#ffffff", frente=True)])


def c_teresa(T):
    t4, t15 = T.p("4", padrao=0.55), T.p("15", padrao=0.7)
    return S("convento", T, tom="vela", luz_xy=(760, 760), camera=cam(1.05, 1.15, 900, 600), atores=[
        P("teresa", "teresa", 1060, 1.2, olha=-1, acoes=[A(0, "rezar")]),
    ], objetos=[O("vela", x=760, y=800, escala=1.2), O("mesa", x=760, y=820, escala=0.8, papeis=False),
                O("calendario", x=1500, y=520, escala=0.6, de=(4, "outubro", "1582"), para=(15, "outubro", "1582"), t_vira=t15, t=t4 - 0.3),
                R("SANTA TERESA D'ÁVILA", 1000, 200, 0.4, tam=46, cor="#e9d5a4", cor_txt="#3a2a1a")])


def c_regra400(T):
    tempos = [T.p("1700", padrao=0.55), T.p("1800", padrao=0.62), T.p("1900", padrao=0.7), T.p("2000", padrao=0.85)]
    return S("info", T, objetos=[O("texto", texto="REGRA NOVA:", x=960, y=150, t=0.2, tam=56, cor="#ffffff", frente=True),
                                 O("texto", texto="SÉCULO: SÓ SE DIVIDIR POR 400", x=960, y=250, t=T.p("dois", padrao=0.25), tam=60,
                                   cor="#ffd23a", frente=True),
                                 O("bissexto", x=960, y=580, tempos=tempos, frente=True)])


# ------------------------------------------------------------------ QUEM NAO QUIS
def c_obedeceu(T):
    tc = T.p("claro", padrao=0.7)
    return S("vaticano", T, atores=[P("papa", "papa", 960, 1.4, olha=1, segura="decreto", acoes=[A(0, "decretar", exp="feliz"),
                                                                                           A(tc, "surpreso")])],
             camera=cam(1.15, 1.2, 960, 560), flash=[tc], sfx=[{"t": tc, "texto": "NÃO!", "x": 1400, "y": 330, "tam": 200, "cor": "#ff4d6d"}],
             emotes=[{"t": tc + 0.1, "ator": "papa", "tipo": "suor", "dx": -70}])


def c_inglaterra(T):
    return S("londres", T, camera=cam(1.05, 1.12, 960, 580), atores=[
        P("ing", "ingles", 960, 1.35, olha=1, acoes=[A(0, "cruzar", exp="sarcastico"), A(T.p("papa", padrao=0.8), "bravo", exp="bravo")]),
    ], objetos=[R("INGLATERRA", 960, 200, 0.3, tam=60)],
             sfx=[{"t": T.p("nao", padrao=0.9), "texto": "LÁ NÃO!", "x": 1450, "y": 330, "tam": 120, "cor": "#ff4d6d"}])


def c_170(T):
    return S("info", T, objetos=[O("contador", x=960, y=420, t0=0.1, dur=1.0, v0=0, v1=170, tam=260, frente=True),
                                 O("texto", texto="ANOS", x=960, y=620, t=0.6, tam=90, cor="#ffffff", frente=True)])


def c_25_marco(T):
    return S("londres", T, camera=cam(1.0, 1.05), objetos=[O("calendario", x=960, y=480, escala=1.05, de=(25, "março", "Ano-Novo inglês"))],
             sfx=[{"t": T.p("25", padrao=0.6), "texto": "ANO-NOVO?!", "x": 1450, "y": 300, "tam": 100}])


def c_cedeu(T):
    return S("londres", T, atores=[P("ing", "ingles", 960, 1.4, olha=1, acoes=[A(0, "triste", exp="triste")])],
             camera=cam(1.1, 1.15, 960, 560), emotes=[{"t": 0.4, "ator": "ing", "tipo": "suor", "dx": -70}],
             objetos=[R("BAGUNÇA EM DOBRO", 960, 200, T.p("dobro", padrao=0.4), tam=56)])


def c_282(T):
    return S("info", T, objetos=[O("contador", x=960, y=430, t0=max(0.2, T.p("282", padrao=0.8) - 1.3), dur=1.2, v0=365, v1=282,
                                   tam=280, cor="#ff4d6d", frente=True),
                                 O("texto", texto="DIAS EM 1751", x=960, y=640, t=0.5, tam=80, cor="#ffffff", frente=True),
                                 R("O ANO INGLÊS MAIS CURTO", 960, 160, 1.0, tam=50)])


def c_14_set(T):
    tv = T.p("14", padrao=0.8)
    return S("info", T, objetos=[O("calendario", x=960, y=520, escala=1.2, de=(2, "setembro", "1752"), para=(14, "setembro", "1752"),
                                   t_vira=tv)],
             flash=[tv + 0.2], sfx=[{"t": tv + 0.25, "texto": "−11 DIAS", "x": 1450, "y": 320, "tam": 110, "cor": "#ff4d6d"}])


def c_protesto(T):
    return S("londres", T, atores=[
        P("ing1", "ingles", 600, 1.2, olha=1, segura="placa", acoes=[A(0, "placa", exp="bravo")]),
        P("ing2", "ingles", 980, 1.2, olha=1, visual={"cor": "#2a4a7a", "cabelo": "#3a2a1a"}, acoes=[A(0, "bravo")]),
        P("ing3", "ingles", 1360, 1.2, olha=-1, visual={"cor": "#4a6a2a", "cabelo": "#a0703a", "chapeu": None, "estilo": "espetado"},
          segura="placa", placa_texto="CADÊ\nNOSSOS\nDIAS?", acoes=[A(0, "placa", exp="bravo")]),
    ], camera=cam(1.05, 1.1, 980, 600))


def c_ingles_grita(T):
    return S("drama", T, fundo_p={"c1": "#2a0606", "c2": "#ff5a3a"},
             atores=[P("ing", "ingles", 960, 1.8, olha=1, acoes=[A(0, "bravo", exp="bravo")], falas=fala(T, "ingles"))],
             camera=close(960, 1.8, 1.55), foco=[{"t": 0, "ate": T.dur, "cx": 960, "cy": 450, "alfa": 0.4}],
             tremores=[{"t": 0.0, "dur": 0.8, "amp": 10}], emotes=[{"t": 0.1, "ator": "ing", "tipo": "raiva", "dx": 100, "dy": -80}])


def c_lenda_quadro(T):
    return S("info", T, fundo_p={"c1": "#2a2018", "c2": "#4a3a2a"}, camera=cam(1.0, 1.06),
             objetos=[O("quadro", x=960, y=520, escala=1.1),
                      R("LENDA?", 1500, 230, T.p("lenda", padrao=0.4), tam=70, cor="#ffd23a"),
                      R("QUADRO SATÍRICO DA ÉPOCA", 960, 120, T.p("quadro", padrao=0.7), tam=44)])


def c_suecia_ideia(T):
    tp, te, tc = T.p("pulou", padrao=0.4), T.p("esqueceu", padrao=0.55), T.p("dela", padrao=0.8)
    return S("suecia", T, camera=cam(1.05, 1.1, 960, 580), atores=[
        P("sueco", "sueco", 760, 1.25, olha=1, acoes=[A(0, "decretar", exp="determinado"), A(te, "chocado")]),
    ], emotes=[{"t": 0.4, "ator": "sueco", "tipo": "brilho", "dx": 100, "dy": -80}, {"t": te + 0.2, "ator": "sueco", "tipo": "suor", "dx": -70}],
             objetos=[R("“GENIAL”", 760, 200, T.p("genial", padrao=0.15), tam=56),
                      R("1700: PULOU!", 1380, 330, tp, tam=44, cor="#4cd964", cor_txt="#0a2a10"),
                      R("1704: ESQUECEU", 1380, 450, te, tam=44, cor="#ff4d6d", cor_txt="#ffffff"),
                      R("1708: ESQUECEU", 1380, 570, te + 0.5, tam=44, cor="#ff4d6d", cor_txt="#ffffff"),
                      R("CALENDÁRIO SÓ DA SUÉCIA", 1400, 710, tc, tam=46)])


def c_30_fev_suecia(T):
    t30 = T.p("30", padrao=0.6)
    return S("info", T, fundo_p={"c1": "#0a1a3a", "c2": "#1a3a6a"}, objetos=[
        R("1712", 960, 160, 0.3, tam=64),
        O("calendario", x=960, y=540, escala=1.2, de=(29, "fevereiro", "1712"), para=(30, "fevereiro", "1712"), t_vira=t30, destaque=True)],
             flash=[t30 + 0.2], sfx=[{"t": t30 + 0.25, "texto": "30 DE FEVEREIRO!", "x": 1530, "y": 330, "tam": 72}])


def c_casamento(T):
    return S("suecia", T, camera=cam(1.1, 1.15, 960, 580), atores=[
        P("sueco", "sueco", 760, 1.25, olha=1, acoes=[A(0, "parado", exp="feliz")]),
        P("sueca", "sueca", 1160, 1.2, olha=-1, acoes=[A(0, "parado", exp="feliz")]),
    ], emotes=[{"t": 0.2, "ator": "sueca", "tipo": "coracao", "dx": -60, "dy": -150}],
             objetos=[R("CASARAM NO DIA 30 DE FEVEREIRO", 960, 200, 0.3, tam=44)])


def c_sueca_fala(T):
    return S("suecia", T, camera=cam(1.35, 1.42, 1000, cab_y(1.3) + 150), atores=[
        P("sueca", "sueca", 1160, 1.3, olha=-1, acoes=[A(0, "parado", exp="preocupado")], falas=fala(T, "sueca")),
        P("sueco", "sueco", 760, 1.3, olha=1, acoes=[A(0, "pensar", exp="confuso")]),
    ], emotes=[{"t": 1.0, "ator": "sueco", "tipo": "?", "dx": 110, "dy": -30}])


def c_russia(T):
    t31 = T.p("31", padrao=0.6)
    tv = T.p("14", padrao=0.8)
    return S("russia", T, camera=cam(1.0, 1.06, 960, 580), atores=[
        P("russo", "russo", 640, 1.25, olha=1, acoes=[A(0, "andar", para=760, ate=1.5), A(1.5, "parado"), A(tv + 0.3, "chocado")]),
    ], objetos=[R("RÚSSIA, 1918", 640, 200, 0.3, tam=56),
                O("calendario", x=1380, y=480, escala=0.85, de=(31, "janeiro", "1918"), para=(14, "fevereiro", "1918"), t_vira=tv,
                  t=t31 - 0.3)], flash=[tv + 0.2])


def c_outubro_novembro(T):
    tn = T.p("nosso", padrao=0.6)
    return S("info", T, fundo_p={"c1": "#2a0606", "c2": "#5a1010"}, objetos=[
        R("REVOLUÇÃO DE OUTUBRO", 960, 180, 0.2, tam=60, cor="#ff4d6d", cor_txt="#ffffff"),
        O("calendario", x=960, y=560, escala=1.1, de=(25, "outubro", "1917 (antigo)"), para=(7, "novembro", "1917 (nosso)"), t_vira=tn)],
             flash=[tn + 0.2])


# ------------------------------------------------------------------ FINAL
def c_26s(T):
    return S("espaco", T, fundo_p={"vel": 0.4}, camera=cam(1.0, 1.07),
             objetos=[R("QUASE PERFEITO", 960, 150, 0.4, tam=56),
                      R("+26 SEGUNDOS POR ANO", 960, 780, T.p("26", padrao=0.6), tam=60, cor="#ffd23a")])


def c_4900(T):
    marcos = [("46 a.C.", "445 dias", 0.1), ("1582", "−10 dias", 0.3), ("1752", "−11 dias", 0.5), ("1918", "−13 dias", 0.7),
              ("4900", "+1 dia?", T.p("4900", padrao=0.2))]
    return S("info", T, objetos=[O("linha_tempo", marcos=marcos, y=480, t0=0.0, ativo=4, frente=True),
                                 R("PROBLEMA PRAS PRÓXIMAS GERAÇÕES", 960, 800, T.p("relaxa", padrao=0.55), tam=46, cor="#4cd964",
                                   cor_txt="#0a2a10")])


def c_meia_noite(T):
    tg, tp, ti = T.p("guerra", padrao=0.5), T.p("papa", padrao=0.7), T.p("inglaterra", padrao=0.8)
    return S("reveillon", T, camera=cam(1.0, 1.06, 960, 560), atores=[
        P("br1", "brasileiro", 760, 1.15, olha=1, acoes=[A(0, "comemorar")]),
        P("br2", "brasileira", 1160, 1.1, olha=-1, acoes=[A(0, "acenar", exp="feliz")]),
    ], objetos=[R("GUERRA NA ESPANHA", 960, 120, tg, tam=42, cor="#ff4d6d", cor_txt="#ffffff"),
                R("CONSERTADA POR UM PAPA", 960, 210, tp, tam=42, cor="#ffd23a"),
                R("170 ANOS PRA INGLATERRA ACEITAR", 960, 300, ti, tam=42, cor="#46c3ff")])


def c_proximo(T):
    return S("info", T, fundo_p={"c1": "#1a0a3a", "c2": "#3a1a6a"},
             objetos=[O("texto", texto="ANO-NOVO 2 VEZES?", x=960, y=420, t=0.2, tam=110, cor="#ffd23a", frente=True),
                      R("NO PRÓXIMO VÍDEO", 960, 640, T.p("proximo", padrao=0.6), tam=60, cor="#ff4d6d", cor_txt="#ffffff")])


def c_inscreva(T):
    return S("reveillon", T, camera=cam(1.0, 1.04, 960, 560), atores=[
        P("povo", "povo", 520, 1.1, olha=1, acoes=[A(0, "acenar", exp="feliz")]),
        P("br1", "brasileiro", 1400, 1.1, olha=-1, acoes=[A(0, "acenar", exp="feliz")]),
    ], objetos=[R("INSCREVA-SE", 960, 245, 0.3, tam=80, cor="#ff2a2a", cor_txt="#ffffff", ang=0.0),
                R("QUAL CURIOSIDADE TE SURPREENDEU?", 960, 395, T.p("qual", padrao=0.6), tam=46)])


def c_feliz(T):
    elenco = [("cesar", "cesar"), ("povo", "povo"), ("sosig", "sosigenes"), ("papa", "papa"), ("sueca", "sueca"), ("ing", "ingles"),
              ("russo", "russo"), ("br1", "brasileiro"), ("br2", "brasileira")]
    atores = []
    for k, (i, tp) in enumerate(elenco):
        x = 160 + k * 200
        atores.append(P(i, tp, x, 0.85, olha=1 if k < 4 else -1, chao=1010,
                        acoes=[A(0, "acenar" if k % 2 == 0 else "comemorar", exp="feliz")]))
    return S("reveillon", T, atores=atores, camera=cam(1.0, 1.04, 960, 540),
             objetos=[O("texto", texto="FELIZ ANO-NOVO!", x=960, y=230, t=0.15, tam=140, cor="#ffd23a", frente=True),
                      O("texto", texto="(e que o seu tenha só 365 dias)", x=960, y=380, t=T.p("365", padrao=0.6), tam=48, cor="#ffffff",
                        frente=True)],
             escurece=(T.dur - 1.6, T.dur, 1.0))


# ====================================================================== mapa bloco -> cenas
# (ids dos blocos, [(funcao, kwargs, palavra onde CORTA para esta cena)])
PLANOS = [
    ([0], [(c_anuncio, {}, None), (c_445_impacto, {}, "445"), (c_15_meses, {}, "quinze"), (c_salario, {}, "ninguem")]),
    ([1], [(c_povo_chocado, {}, None)]),
    ([2], [(c_roma_verdade, {}, None), (c_dez_dias_somem, {}, "sumiram"), (c_30_fev, {}, "30"), (c_reveillon_1jan, {}, "ano-novo"),
           (c_guerra_espanha, {}, "guerra")]),
    ([3], [(c_hoje, {}, None)]),
    ([4], [(c_roma_chega, {}, None), (c_criativo, {}, "criativo")]),
    ([5], [(c_355, {}, None), (c_compensar, {}, "compensar"), (c_mercedonio, {}, "enfiavam")]),
    ([6], [(c_pontifice_entra, {}, None), (c_politico, {}, "sacerdote")]),
    ([7], [(c_aliado, {}, None), (c_inimigo, {}, "inimigo")]),
    ([8], [(c_pont_fala, {}, None)]),
    ([9], [(c_que_dia, {}, None)]),
    ([10], [(c_cesar_entra, {}, None), (c_cesar_dono, {}, "ele")]),
    ([11], [(c_guerra_galia, {}, None), (c_sem_meses, {}, "sem")]),
    ([12], [(c_cesar_volta, {}, None), (c_festa_errada, {}, "festa")]),
    ([13], [(c_alexandria, {}, None)]),
    ([14], [(c_sosig_fala, {}, None)]),
    ([15], [(c_tres_meses, {}, None)]),
    ([16], [(c_total_445, {}, None), (c_ultimo_ano, {}, "cesar")]),
    ([17], [(c_povo_promete, {}, None)]),
    ([18], [(c_cesar_decreta, {}, None)]),
    ([19], [(c_bissexto, {}, None)]),
    ([20], [(c_ceu_constelacao, {}, None)]),
    ([21], [(c_cicero_fala, {}, None)]),
    ([22], [(c_1jan_45, {}, None), (c_assassinado, {}, "cesar")]),
    ([23], [(c_julho, {}, None), (c_agosto, {}, "anos")]),
    ([24], [(c_mito, {}, None)]),
    ([25], [(c_jan_marco, {}, None)]),
    ([26], [(c_setembro, {}, None)]),
    ([27], [(c_rebeliao, {}, None)]),
    ([28], [(c_consul, {}, None)]),
    ([29], [(c_burocracia, {}, None)]),
    ([30], [(c_jano, {}, None)]),
    ([31], [(c_onze_minutos, {}, None)]),
    ([32], [(c_128, {}, None)]),
    ([33], [(c_equinocio, {}, None)]),
    ([34], [(c_papa_entra, {}, None)]),
    ([35], [(c_papa_fala, {}, None)]),
    ([36], [(c_paises, {}, None), (c_dorme, {}, "foram"), (c_acorda, {}, "acordaram")]),
    ([37], [(c_dorminhoca_fala, {}, None)]),
    ([38], [(c_semana, {}, None), (c_brasil, {}, "portugal")]),
    ([39], [(c_teresa, {}, None)]),
    ([40], [(c_regra400, {}, None)]),
    ([41], [(c_obedeceu, {}, None)]),
    ([42], [(c_inglaterra, {}, None)]),
    ([43], [(c_170, {}, None), (c_25_marco, {}, "detalhe")]),
    ([44], [(c_cedeu, {}, None), (c_282, {}, "primeiro")]),
    ([45], [(c_14_set, {}, None)]),
    ([46], [(c_protesto, {}, None)]),
    ([47], [(c_ingles_grita, {}, None)]),
    ([48], [(c_lenda_quadro, {}, None)]),
    ([49], [(c_suecia_ideia, {}, None)]),
    ([50], [(c_30_fev_suecia, {}, None), (c_casamento, {}, "gente")]),
    ([51], [(c_sueca_fala, {}, None)]),
    ([52], [(c_russia, {}, None)]),
    ([53], [(c_outubro_novembro, {}, None)]),
    ([54], [(c_26s, {}, None)]),
    ([55], [(c_4900, {}, None)]),
    ([56], [(c_meia_noite, {}, None)]),
    ([57], [(c_proximo, {}, None)]),
    ([58], [(c_inscreva, {}, None)]),
    ([59], [(c_feliz, {}, None)]),
]

CAPITULOS = {"roma": "O calendário bagunçado de Roma", "445": "O ano de 445 dias", "janeiro": "Por que o ano começa em janeiro?",
             "1582": "Os dez dias que sumiram", "rebeldes": "Os países que não quiseram", "final": "O calendário perfeito não existe"}
