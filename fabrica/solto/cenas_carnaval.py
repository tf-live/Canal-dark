"""Direcao de cena: 'Por que o Carnaval muda de data todo ano?' (motor anime + anime_ext).
Cada cena e uma funcao f(T) -> spec (anime_ext.CenaB)."""
from cenas_natal import Tempo, norm   # noqa: F401
from cenas_ano import CH, A, O, P, R, S, cam, close, fala, mov   # noqa: F401
from cenas_bichos import (AMARELO, AZUL, CARIMBO, CONT, EMO, LARANJA, MAPA, TXT, VERDE, VERMELHO)  # noqa: F401
import anime_ext  # noqa: F401

ABRE = 3
NOMES_VOZ = {"foliao": "FOLIÃO", "bispo": "BISPO EM NICEIA", "lua": "A LUA", "papa": "PAPA GREGÓRIO XIII", "chefe": "O CHEFE"}
COR_VOZ = {"foliao": "foliao", "bispo": "bispo", "papa": "papa", "chefe": "chefe"}
COR_TAG = {"lua": "#c9a83a"}

INGLESA = {"cor": "#8a5a3a", "cabelo": "#6a3a1e"}
INGLESA2 = {"cor": "#3a6a4a", "cabelo": "#c98a3a"}
BISPO2 = {"cor": "#3a2a6a", "barba": "curta_cheia", "cor_barba": "#d8d0c0"}
BISPO3 = {"cor": "#2a5a3a", "pele": "#b07a52"}


def CAL(x, y, de, esc=1.0, t=None, **kw):
    d = O("calendario", x=x, y=y, escala=esc, de=de, **kw)
    if t is not None:
        d["t"] = t
    return d


def LUA(x, y, r, exp="feliz", oculos=False, falas=None, **kw):
    d = {"tipo": "lua", "x": x, "y": y, "r": r, "exp": exp, "oculos": oculos}
    if falas:
        d["falas"] = falas
    d.update(kw)
    return d


def CONF(t=0.0, n=150):
    return {"tipo": "confete", "t": t, "n": n}


def LINHA(marcos, y=560, x0=260, x1=1660, t0=0.0, ativo=None):
    return {"tipo": "linha_tempo", "marcos": marcos, "y": y, "x0": x0, "x1": x1, "t0": t0, "ativo": ativo}


RUA = {"noite": False}


# ====================================================================== GANCHO
def c_natal(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[CAL(960, 500, (25, "dezembro", "Natal"), 1.2, t=0.05), R("TODO ANO", 960, 820, T.p("todo", padrao=0.6), tam=50)])


def c_criancas(T):
    return S("info", T, camera=cam(1.0, 1.05), objetos=[CAL(960, 500, (12, "outubro", "Dia das Crianças"), 1.2, cor="#2f7fd0")])


def c_quando(T):
    return S("info", T, camera=cam(1.0, 1.08),
             objetos=[CAL(960, 500, ("?", "???", "Carnaval de 2028"), 1.2, cor="#c2185b", destaque=True)],
             sfx=[{"t": T.p("2028", padrao=0.7), "texto": "?", "x": 1420, "y": 330, "tam": 170, "cor": AZUL}])


def c_foliao_confuso(T):
    tm = T.p("março", padrao=0.35)
    return S("rua_carnaval", T, camera=close(960, 1.35, 1.7), atores=[
        P("fol", "foliao", 960, 1.35, olha=1, falas=fala(T, "foliao"),
          acoes=[A(0, "falar", exp="feliz"), A(tm, "duvida", exp="duvida"), A(T.p("pera", padrao=0.6), "pensar", exp="preocupado")])],
        objetos=[CONF(0.0, 60)], emotes=[{"t": tm, "ator": "fol", "tipo": "?"}, {"t": T.p("confundo", padrao=0.8), "ator": "fol", "tipo": "suor"}])


def c_29fev(T):
    t29 = T.p("29", padrao=0.4)
    return S("info", T, camera=cam(1.0, 1.06), flash=[t29],
             objetos=[CAL(960, 480, (29, "fevereiro", "terça de Carnaval"), 1.25, t=0.05, cor="#c2185b"),
                      R("2028", 960, 140, 0.1, tam=60)])


def c_desde_1876(T):
    return S("drama", T, fundo_p={"c1": "#1a0a2a", "c2": "#8a3ab0"}, camera=cam(1.0, 1.06),
             objetos=[R("COISA QUE NÃO ACONTECIA DESDE", 960, 300, 0.05, tam=50, cor="#ffffff"),
                      TXT("1876", 960, 520, T.p("1876", padrao=0.5), 220, AMARELO)])


def c_quem_decide(T):
    tp_, te, tt = T.p("prefeito", padrao=0.3), T.p("escola", padrao=0.5), T.p("televisão", padrao=0.7)
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[TXT("QUEM DECIDE?", 960, 180, 0.05, 90, AMARELO),
                      R("PREFEITO", 420, 460, tp_, tam=58, cor="#ffffff"), CARIMBO("NÃO", tp_ + 0.35, 560, 530, tam=64),
                      R("ESCOLA DE SAMBA", 960, 600, te, tam=58, cor="#ffffff"), CARIMBO("NÃO", te + 0.35, 1150, 670, tam=64),
                      R("TELEVISÃO", 1500, 460, tt, tam=58, cor="#ffffff"), CARIMBO("NÃO", tt + 0.35, 1640, 530, tam=64)])


def c_e_a_lua(T):
    return S("ceu_noite", T, camera=cam(1.0, 1.08), flash=[0.05],
             objetos=[LUA(960, 520, 250, "orgulho", oculos=True, entra_t=0.0), TXT("É A LUA.", 960, 150, 0.15, 90, AMARELO)],
             tremores=[{"t": 0.05, "dur": 0.35, "amp": 10}])


def c_verdade(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[TXT("PODE CHECAR:", 960, 380, 0.0, 80), CARIMBO("É TUDO VERDADE", 0.35, 960, 600, cor=VERDE, tam=120, ang=-0.08)])


def c_conta(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[TXT("A CONTA QUE DEFINE O CARNAVAL", 960, 170, 0.05, 74, AMARELO),
                      CAL(960, 560, (9, "fevereiro", "Carnaval 2027"), 1.1, para=(29, "fevereiro", "Carnaval 2028"),
                          t_vira=T.p("carnaval", padrao=0.6), cor="#c2185b")])


def c_lua_papa(T):
    return S("info", T, camera=cam(1.0, 1.04), atores=[
        P("papa", "papa", 1380, 1.15, olha=-1, acoes=[A(0, "parado"), A(T.p("papa", padrao=0.5), "acenar", exp="sereno")])],
        objetos=[LUA(560, 470, 190, "feliz"), R("A LUA", 560, 760, T.p("lua", padrao=0.2), tam=54),
                 R("UM PAPA", 1380, 200, T.p("papa", padrao=0.5), tam=54)])


def c_qualquer_ano(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[TXT("A DATA DE QUALQUER ANO", 960, 170, 0.05, 74, AMARELO),
                      CAL(960, 560, ("?", "?", "qualquer ano"), 1.1, para=(9, "fevereiro", "2027"), t_vira=T.p("ano", padrao=0.7),
                          cor="#c2185b")])


def c_cedo_tarde(T):
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[CAL(600, 520, (3, "fevereiro", "o mais cedo"), 1.0, t=T.p("cedo", padrao=0.4), cor="#2f7fd0"),
                      CAL(1320, 520, (9, "março", "o mais tarde"), 1.0, t=T.p("tarde", padrao=0.7), cor="#d6322b")])


def c_250(T):
    t2 = T.p("250", padrao=0.6)
    return S("drama", T, fundo_p={"c1": "#0e1a2a", "c2": "#3a6aa0"}, camera=cam(1.0, 1.06), flash=[t2],
             objetos=[TXT("UM DELES SÓ VOLTA DAQUI A", 960, 230, 0.05, 66, "#ffffff"),
                      TXT("MAIS DE 250 ANOS", 960, 480, t2, 150, AMARELO)])


# ====================================================================== A DESPEDIDA DA CARNE
def c_nome(T):
    return S("rua_carnaval", T, fundo_p=RUA, camera=cam(1.0, 1.06),
             objetos=[TXT("CARNAVAL", 960, 225, 0.1, 160, AMARELO), R("DE ONDE VEM ESSE NOME?", 960, 470, 2.3, tam=56, cor="#ffffff"),
                      CONF(0.0, 80)])


def c_carnem_levare(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[R("EM LATIM", 960, 250, 0.05, tam=50, cor="#ffffff"),
                      TXT("carnem levare", 960, 450, T.p("carnem", padrao=0.8), 130, AMARELO, italico=True),
                      R("= TIRAR A CARNE", 960, 640, T.p("tirar", padrao=0.6), tam=60)])


def c_quaresma(T):
    tq = T.p("quarenta", padrao=0.5)
    return S("convento", T, camera=cam(1.0, 1.05), atores=[
        P("bis", "bispo", 640, 1.15, olha=1, segura="livro", acoes=[A(0, "ler", exp="sereno")])],
        objetos=[R("QUARESMA", 1300, 260, T.p("quaresma", padrao=0.3), tam=64),
                 CONT(0, 40, max(0.1, tq - 0.7), 0.7, x=1300, y=500, tam=200), TXT("DIAS", 1300, 660, tq, 80),
                 R("PENITÊNCIA E JEJUM", 1300, 800, T.p("penitência", padrao=0.8), tam=46, cor="#ffffff")])


def c_sem_carne(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[TXT("SEM CARNE NENHUMA", 960, 400, 0.1, 110, "#ffffff"),
                      R("ATÉ A PÁSCOA", 960, 600, T.p("páscoa", padrao=0.7), tam=60)])


def c_ultima_festa(T):
    return S("rua_carnaval", T, fundo_p=RUA, camera=cam(1.0, 1.05), atores=[
        P("fol", "foliao", 720, 1.1, olha=1, acoes=[A(0, "comemorar", exp="feliz")]),
        P("fla", "folia", 1200, 1.1, olha=-1, acoes=[A(0, "comemorar", exp="feliz")])],
        objetos=[CONF(0.0, 170), R("A ÚLTIMA FESTA ANTES DO REGIME", 960, 160, 0.3, tam=54)])


def c_despedida(T):
    return S("rua_carnaval", T, fundo_p=RUA, camera=cam(1.15, 1.2, 960, 600), atores=[
        P("fol", "foliao", 960, 1.25, olha=1, acoes=[A(0, "acenar", exp="triste")])],
        objetos=[CONF(0.0, 90), R("A DESPEDIDA DA CARNE", 960, 160, 0.1, tam=58)],
        emotes=[{"t": 0.4, "ator": "fol", "tipo": "suor"}])


def c_pizza(T):
    return S("rua_carnaval", T, fundo_p=RUA, camera=close(960, 1.35, 1.7), atores=[
        P("fol", "foliao", 960, 1.35, olha=1, segura="pizza", falas=fala(T, "foliao"), acoes=[A(0, "falar", exp="duvida")])],
        objetos=[CONF(0.0, 50)], emotes=[{"t": T.p("dieta", padrao=0.8), "ator": "fol", "tipo": "?"}])


def c_exatamente(T):
    return S("rua_carnaval", T, fundo_p=RUA, camera=cam(1.15, 1.2, 960, 600), atores=[
        P("fol", "foliao", 960, 1.25, olha=1, segura="pizza", acoes=[A(0, "comemorar", exp="feliz")])],
        objetos=[CARIMBO("EXATAMENTE!", 0.15, 520, 330, cor=VERDE, tam=100)])


def c_mundo(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[TXT("O MUNDO INTEIRO", 960, 400, 0.05, 120, AMARELO), TXT("TEM A SUA VERSÃO", 960, 560, 0.4, 90, "#ffffff")])


def c_mardi_gras(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[R("EM FRANCÊS", 960, 250, 0.05, tam=50, cor="#ffffff"),
                      TXT("Mardi Gras", 960, 450, T.p("mardi", padrao=0.4), 140, AMARELO, italico=True),
                      R("= TERÇA-FEIRA GORDA", 960, 640, T.p("terça", padrao=0.7), tam=60)])


def c_panqueca(T):
    return S("londres", T, camera=cam(1.0, 1.05, 960, 560), atores=[
        P("ing", "sueca", 900, 1.15, olha=1, segura="frigideira", visual=INGLESA, acoes=[A(0, "parado", exp="feliz")])],
        objetos=[R("NA INGLATERRA", 960, 140, 0.05, tam=52, cor="#ffffff"),
                 TXT("DIA DA PANQUECA", 960, 250, T.p("panqueca", padrao=0.5), 96, AMARELO)])


def c_ovos(T):
    return S("londres", T, camera=cam(1.2, 1.25, 960, 600), atores=[
        P("ing", "sueca", 900, 1.15, olha=1, segura="frigideira", visual=INGLESA, acoes=[A(0, "parado", exp="feliz")])],
        objetos=[R("GASTAR OS OVOS E A GORDURA DA CASA", 960, 160, 0.2, tam=48)])


def c_corrida(T):
    return S("londres", T, camera=cam(1.0, 1.04, 960, 560), velocidade=[{"t": 0.0, "ate": T.dur, "alfa": 0.25}], atores=[
        P("i1", "sueca", -200, 1.05, olha=1, segura="frigideira", visual=INGLESA, acoes=[A(0, "correr", para=1500, ate=T.dur)]),
        P("i2", "sueca", -500, 1.05, olha=1, segura="frigideira", visual=INGLESA2, chao=990,
          acoes=[A(0, "correr", para=1150, ate=T.dur)])],
        objetos=[R("CORRIDA DE PANQUECA", 960, 160, 0.1, tam=60)])


def c_1445(T):
    ts, tc = T.p("sino", padrao=0.5), T.p("correndo", padrao=0.75)
    return S("londres", T, tom="quente", camera=cam(1.05, 1.1, 960, 560), atores=[
        P("ing", "sueca", 760, 1.15, olha=1, segura="frigideira", visual=INGLESA,
          acoes=[A(0, "parado", exp="sereno"), A(ts + 0.2, "surpreso"), A(tc, "correr", para=2300, ate=tc + 1.6)])],
        objetos=[R("SEGUNDO A TRADIÇÃO", 960, 140, 0.05, tam=48, cor="#ffffff"), R("1445", 960, 235, T.p("1445", padrao=0.25), tam=64)],
        emotes=[{"t": ts + 0.2, "ator": "ing", "tipo": "!"}])


def c_entrudo(T):
    return S("rua_carnaval", T, fundo_p=RUA, camera=cam(1.0, 1.05),
             objetos=[R("AQUI NO BRASIL, O NOME ANTIGO ERA", 960, 230, 0.1, tam=50, cor="#ffffff"),
                      TXT("ENTRUDO", 960, 430, T.p("entrudo", padrao=0.5), 170, AMARELO)])


def c_introitus(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[R("DO LATIM", 960, 250, 0.05, tam=50, cor="#ffffff"),
                      TXT("introitus", 960, 450, 0.2, 140, AMARELO, italico=True),
                      R("= A ENTRADA... DA QUARESMA", 960, 640, T.p("entrada", padrao=0.5), tam=56)])


def c_guerra_agua(T):
    return S("rua_carnaval", T, fundo_p=RUA, camera=cam(1.0, 1.05), atores=[
        P("fol", "foliao", 660, 1.1, olha=1, acoes=[A(0, "rir", exp="rindo")]),
        P("fla", "folia", 1260, 1.1, olha=-1, acoes=[A(0, "surpreso", exp="surpreso"), A(1.0, "rir", exp="rindo")])],
        objetos=[R("ÁGUA", 520, 180, T.p("água", padrao=0.2), tam=56, cor=AZUL, cor_txt="#ffffff"),
                 R("FARINHA", 960, 180, T.p("farinha", padrao=0.4), tam=56, cor="#ffffff"),
                 R("LIMÕES-DE-CHEIRO", 1400, 180, T.p("limões", padrao=0.6), tam=56, cor=VERDE, cor_txt="#ffffff")],
        sfx=[{"t": T.p("água", padrao=0.2) + 0.2, "texto": "SPLASH!", "x": 960, "y": 420, "tam": 110, "cor": AZUL}],
        emotes=[{"t": 0.3, "ator": "fla", "tipo": "suor"}])


def c_limoes(T):
    bolas = [{"tipo": "emote", "emote": "brilho", "x": x, "y": y, "t": 0.2 + 0.1 * k, "escala": 1.0}
             for k, (x, y) in enumerate(((560, 640), (760, 700), (1160, 700), (1360, 640)))]
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[TXT("LIMÕES-DE-CHEIRO", 960, 300, 0.05, 110, VERDE),
                      R("BOLINHAS DE CERA CHEIAS DE ÁGUA PERFUMADA", 960, 480, T.p("cera", padrao=0.4), tam=50, cor="#ffffff")] + bolas)


def c_proibir(T):
    return S("info", T, camera=cam(1.0, 1.06),
             objetos=[TXT("TÃO BAGUNÇADO QUE...", 960, 260, 0.05, 80, "#ffffff"),
                      R("A CÂMARA DO RIO", 960, 420, T.p("câmara", padrao=0.4), tam=60),
                      CARIMBO("PROIBIU!", T.p("proibir", padrao=0.8), 960, 640, tam=140)])


def c_foliao_apoio(T):
    return S("rua_carnaval", T, fundo_p=RUA, camera=close(960, 1.35, 1.7), atores=[
        P("fol", "foliao", 960, 1.35, olha=1, falas=fala(T, "foliao"), acoes=[A(0, "comemorar", exp="feliz")])],
        objetos=[CONF(0.0, 120)])


def c_matematica(T):
    return S("info", T, camera=cam(1.0, 1.06),
             objetos=[TXT("VOLTANDO À DATA:", 960, 300, 0.05, 76, "#ffffff"),
                      TXT("A MATEMÁTICA", 960, 470, T.p("matemática", padrao=0.6), 140, AMARELO),
                      TXT("+", 480, 700, T.p("matemática", padrao=0.6) + 0.1, 110, AZUL), TXT("=", 960, 720, T.p("matemática", padrao=0.6) + 0.25, 110, VERDE),
                      TXT("?", 1440, 700, T.p("matemática", padrao=0.6) + 0.4, 120, VERMELHO)])


# ====================================================================== A CONTA DO CARNAVAL
def c_40_domingos(T):
    t40, t6 = T.p("quarenta", padrao=0.2), T.p("seis", padrao=0.5)
    t46 = min(T.dur - 0.6, t6 + 1.0)
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[TXT("40 DIAS", 960, 260, t40, 110, AMARELO),
                      R("(OS DOMINGOS NÃO CONTAM)", 960, 380, T.p("domingos", padrao=0.35), tam=46, cor="#ffffff"),
                      TXT("+ 6 DOMINGOS", 960, 520, t6, 96, AZUL), TXT("= 46 DIAS", 960, 680, t46, 120, VERDE)])


def c_cinzas(T):
    tc = T.p("quarta", padrao=0.2)
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[LINHA([("CINZAS", "quarta-feira", tc), ("46 DIAS", "", T.p("46", padrao=0.5)),
                             ("PÁSCOA", "domingo", T.p("páscoa", padrao=0.8))], t0=0.0)])


def c_47(T):
    t47 = T.p("47", padrao=0.5)
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[LINHA([("CARNAVAL", "terça-feira", 0.1), ("CINZAS", "quarta-feira", 0.3), ("PÁSCOA", "domingo", 0.5)], y=480, t0=0.0, ativo=0),
                      TXT("47 DIAS ANTES DA PÁSCOA", 960, 760, t47, 86, AMARELO),
                      CARIMBO("SEMPRE", T.p("sempre", padrao=0.85), 960, 200, cor=VERDE, tam=86)])


def c_rebocado(T):
    ta = T.p("anda", padrao=0.7)
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[TXT("O CARNAVAL VEM REBOCADO PELA PÁSCOA", 960, 160, T.p("rebocado", padrao=0.4), 62, AMARELO),
                      CAL(600, 560, (9, "fevereiro", "Carnaval"), 1.0, para=(29, "fevereiro", "Carnaval"), t_vira=ta + 0.1, cor="#c2185b"),
                      CAL(1320, 560, (28, "março", "Páscoa"), 1.0, para=(16, "abril", "Páscoa"), t_vira=ta, cor="#7a4ab0"),
                      R("2027", 960, 470, 0.1, tam=46, cor="#ffffff"), R("2028", 960, 560, ta, tam=46)])


def c_pergunta(T):
    return S("info", T, camera=cam(1.0, 1.08),
             objetos=[R("A PERGUNTA CERTA É OUTRA:", 960, 230, 0.05, tam=56, cor="#ffffff"),
                      TXT("POR QUE A PÁSCOA", 960, 440, T.p("por", padrao=0.4), 120, "#ffffff"),
                      TXT("MUDA DE DATA?", 960, 600, T.p("muda", padrao=0.6), 120, AMARELO)],
             sfx=[{"t": T.p("data", padrao=0.85), "texto": "?", "x": 1720, "y": 240, "tam": 170, "cor": AZUL}])


# ====================================================================== QUEM MANDA E A LUA
def c_segue_lua(T):
    return S("ceu_noite", T, camera=cam(1.0, 1.06), objetos=[LUA(960, 480, 230, "feliz"),
                                                            R("A PÁSCOA SEGUE A LUA", 960, 860, 0.2, tam=60)])


def c_evangelhos(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[R("SEGUNDO OS EVANGELHOS", 960, 300, 0.05, tam=56, cor="#ffffff"),
                      TXT("NA ÉPOCA DA", 960, 470, T.p("época", padrao=0.5), 80, "#ffffff"),
                      TXT("PÁSCOA JUDAICA", 960, 600, T.p("judaica", padrao=0.8), 110, AMARELO)])


def c_pessach(T):
    return S("ceu_noite", T, camera=cam(1.0, 1.05),
             objetos=[LUA(560, 470, 200, "feliz"), TXT("PESSACH", 1300, 330, 0.05, 110, AMARELO),
                      R("CALENDÁRIO LUNAR", 1300, 470, T.p("lunar", padrao=0.4), tam=52, cor="#ffffff"),
                      R("LUA CHEIA DA PRIMAVERA", 1300, 580, T.p("cheia", padrao=0.7), tam=48),
                      R("(NO HEMISFÉRIO NORTE)", 1300, 670, T.p("hemisfério", padrao=0.85), tam=40, cor="#ffffff")])


def c_discutiram(T):
    return S("convento", T, camera=cam(1.0, 1.05), atores=[
        P("b1", "bispo", 640, 1.1, olha=1, acoes=[A(0, "apontar", exp="bravo"), A(1.6, "bravo", exp="bravo")]),
        P("b2", "bispo", 1280, 1.1, olha=-1, visual=BISPO2, acoes=[A(0, "cruzar", exp="bravo"), A(1.2, "apontar", exp="bravo")])],
        objetos=[R("QUAL É O DIA CERTO?", 960, 160, T.p("dia", padrao=0.5), tam=58)],
        emotes=[{"t": 0.4, "ator": "b1", "tipo": "raiva"}, {"t": 1.2, "ator": "b2", "tipo": "raiva"}])


def c_niceia(T):
    return S("senado", T, camera=cam(1.0, 1.05), atores=[
        P("b1", "bispo", 520, 1.0, olha=1, acoes=[A(0, "parado", exp="sereno")]),
        P("b2", "bispo", 960, 1.05, olha=1, visual=BISPO2, acoes=[A(0, "decretar", exp="determinado")]),
        P("b3", "bispo", 1400, 1.0, olha=-1, visual=BISPO3, acoes=[A(0, "parado", exp="sereno")])],
        objetos=[R("325", 960, 140, 0.05, tam=66), R("CONCÍLIO DE NICEIA", 960, 240, T.p("concílio", padrao=0.4), tam=56, cor="#ffffff")])


def c_mesmo_domingo(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[TXT("TODO MUNDO NO", 960, 330, 0.05, 90, "#ffffff"), TXT("MESMO DOMINGO", 960, 480, T.p("domingo", padrao=0.4), 130, AMARELO),
                      R("SEM DEPENDER DO CALENDÁRIO JUDAICO", 960, 680, T.p("depender", padrao=0.7), tam=50, cor="#ffffff")])


def c_bispo_fala(T):
    return S("senado", T, camera=cam(1.2, 1.25, 960, 590), atores=[
        P("b2", "bispo", 960, 1.3, olha=1, visual=BISPO2, falas=fala(T, "bispo"),
          acoes=[A(0, "decretar", exp="determinado"), A(T.p("todo", padrao=0.6), "comemorar", exp="feliz")]),
        P("b1", "bispo", 500, 1.05, olha=1, acoes=[A(0, "parado"), A(T.p("todo", padrao=0.6), "comemorar", exp="feliz")]),
        P("b3", "bispo", 1420, 1.05, olha=-1, visual=BISPO3, acoes=[A(0, "parado"), A(T.p("todo", padrao=0.6), "comemorar", exp="feliz")])])


def c_regra(T):
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[TXT("A REGRA", 960, 180, 0.05, 90, AMARELO),
                      LINHA([("21 DE MARÇO", "equinócio", T.p("21", padrao=0.8)), ("LUA CHEIA", "a primeira depois", T.p("lua", padrao=0.6)),
                             ("PÁSCOA", "o domingo seguinte", T.p("domingo", padrao=0.4))], y=560, t0=0.1)])


def c_lua_fala1(T):
    return S("ceu_noite", T, camera=cam(1.1, 1.18, 960, 520),
             objetos=[LUA(960, 500, 260, "orgulho", oculos=True, falas=fala(T, "lua")), CONF(0.4, 80)])


def c_historiadores(T):
    return S("gabinete", T, fundo_p={"europa": True}, camera=cam(1.0, 1.05), atores=[
        P("h1", "tecnico", 640, 1.1, olha=1, segura="livro", acoes=[A(0, "ler", exp="duvida")]),
        P("h2", "cientista_a", 1280, 1.1, olha=-1, segura="caderno", acoes=[A(0, "pensar", exp="duvida")])],
        objetos=[R("OS HISTORIADORES AINDA DISCUTEM", 960, 160, 0.1, tam=54)],
        emotes=[{"t": 0.5, "ator": "h1", "tipo": "?"}, {"t": 0.9, "ator": "h2", "tipo": "?"}])


def c_vale_hoje(T):
    return S("info", T, camera=cam(1.0, 1.05), objetos=[TXT("MAS É ELA QUE", 960, 360, 0.05, 90, "#ffffff"),
                                                       CARIMBO("VALE ATÉ HOJE", T.p("vale", padrao=0.5), 960, 560, cor=VERDE, tam=120)])


# ====================================================================== A LUA DE TABELA
def c_detalhe(T):
    return S("info", T, camera=cam(1.0, 1.08),
             objetos=[TXT("UM DETALHE", 960, 380, 2.25, 130, AMARELO), TXT("QUE QUASE NINGUÉM SABE", 960, 540, 2.5, 80, "#ffffff")])


def c_lua_ceu(T):
    return S("ceu_noite", T, camera=cam(1.0, 1.05),
             objetos=[LUA(960, 480, 220, "neutra"), R("A LUA DO CÉU", 960, 160, 0.1, tam=56, cor="#ffffff"),
                      CARIMBO("A IGREJA NÃO USA", T.p("céu", padrao=0.6), 960, 820, tam=90)])


def c_lua_tabela(T):
    tt = T.p("tabela", padrao=0.2)
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[LUA(560, 480, 180, "feliz", oculos=True), R("LUA DE TABELA", 560, 760, tt, tam=60),
                      TXT("CALCULADA COM", 1320, 380, T.p("calculada", padrao=0.5), 70, "#ffffff"),
                      TXT("SÉCULOS DE", 1320, 490, T.p("séculos", padrao=0.6), 70, AMARELO),
                      TXT("ANTECEDÊNCIA", 1320, 600, T.p("antecedência", padrao=0.7), 70, "#ffffff")])


def c_equinocio(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[R("O EQUINÓCIO TAMBÉM TEM", 960, 160, 0.05, tam=52, cor="#ffffff"),
                      CAL(960, 560, (21, "março", "equinócio"), 1.15, cor="#2f9a5a"),
                      CARIMBO("DATA FIXA", T.p("fixa", padrao=0.7), 1500, 640, cor=VERDE, tam=92)])


def c_de_verdade(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[CAL(600, 560, (21, "março", "pela tabela"), 1.0, cor="#2f9a5a"),
                      CAL(1320, 560, ("?", "março", "o de verdade"), 1.0, t=T.p("verdade", padrao=0.4), cor="#d6322b"),
                      R("MESMO QUANDO O DE VERDADE CAI EM OUTRO DIA", 960, 160, T.p("mesmo", padrao=0.2), tam=46)])


def c_mesma(T):
    return S("info", T, camera=cam(1.0, 1.05), objetos=[TXT("QUASE SEMPRE", 960, 400, 0.05, 120, "#ffffff"),
                                                       TXT("DÁ NA MESMA", 960, 560, 0.4, 120, VERDE)])


def c_2019(T):
    return S("drama", T, fundo_p={"c1": "#2a0a0a", "c2": "#c2302a"}, camera=cam(1.0, 1.08),
             objetos=[TXT("2019", 960, 380, 0.05, 220, AMARELO), CARIMBO("NÃO DEU", T.p("deu", padrao=0.6), 960, 640, tam=130)],
             tremores=[{"t": T.p("deu", padrao=0.6), "dur": 0.35, "amp": 10}])


def c_24_marco(T):
    return S("ceu_noite", T, camera=cam(1.0, 1.04),
             objetos=[LUA(520, 470, 190, "feliz"), R("A LUA CHEIA DO CÉU", 520, 760, 0.1, tam=48, cor="#ffffff"),
                      CAL(1320, 540, (24, "março", "pela Lua do céu"), 1.05, t=T.p("24", padrao=0.6), cor="#2f7fd0"),
                      R("A PÁSCOA DEVERIA SER EM", 1320, 160, T.p("deveria", padrao=0.5), tam=46)])


def c_21_abril(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[CAL(960, 540, (21, "abril", "pela tabela"), 1.15, cor="#7a4ab0"),
                      CARIMBO("FOI ESTE", T.p("abril", padrao=0.6), 1420, 300, tam=100)])


def c_5_marco(T):
    tm = T.p("mês", padrao=0.8)
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[R("CARNAVAL DE 2019", 960, 140, 0.05, tam=54),
                      CAL(600, 520, (5, "março", "o que foi"), 1.0, t=T.p("março", padrao=0.25), cor="#c2185b"),
                      CAL(1320, 520, (5, "fevereiro", "pela Lua do céu"), 1.0, t=T.p("fevereiro", padrao=0.55), cor="#2f7fd0"),
                      TXT("UM MÊS INTEIRO DE DIFERENÇA", 960, 860, tm, 70, AMARELO)])


def c_lua_fala2(T):
    return S("ceu_noite", T, camera=cam(1.1, 1.18, 960, 520), tremores=[{"t": 0.1, "dur": 0.3, "amp": 8}],
             objetos=[LUA(960, 500, 260, "brava", falas=fala(T, "lua"))])


# ====================================================================== O PAPA E A TABELA
def c_dono(T):
    return S("vaticano", T, camera=cam(1.0, 1.05), atores=[
        P("papa", "papa", 1700, 1.3, olha=-1, acoes=[A(0, "andar", para=1150, ate=2.4), A(2.4, "parado", exp="sereno")])],
        objetos=[R("ESSA TABELA TEM DONO", 700, 220, 0.1, tam=52, cor="#ffffff"),
                 R("PAPA GREGÓRIO XIII", 700, 330, T.p("gregório", padrao=0.6), tam=60)])


def c_lembra(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[R("LEMBRA DELE?", 960, 300, 0.05, tam=60),
                      TXT("O ANO QUE TEVE", 960, 470, T.p("ano", padrao=0.4), 90, "#ffffff"),
                      TXT("445 DIAS", 960, 620, T.p("445", padrao=0.7), 140, AMARELO)])


def c_1582(T):
    return S("vaticano", T, camera=cam(1.0, 1.04), atores=[
        P("papa", "papa", 1450, 1.2, olha=-1, acoes=[A(0, "pensar", exp="preocupado")])],
        objetos=[R("1582", 640, 140, 0.05, tam=66), R("O CALENDÁRIO ESTAVA ATRASADO", 640, 240, T.p("atrasado", padrao=0.3), tam=46,
                                                       cor="#ffffff"),
                 CAL(640, 620, (11, "março", "o equinócio de verdade"), 0.95, t=T.p("11", padrao=0.7), cor="#2f9a5a"),
                 R("E A PÁSCOA ESCORREGANDO...", 640, 330, T.p("escorregando", padrao=0.9), tam=46, cor=VERMELHO, cor_txt="#ffffff")])


def c_escorregando(T):
    return S("info", T, camera=cam(1.0, 1.06), tremores=[{"t": 0.2, "dur": 1.2, "amp": 9}],
             objetos=[TXT("E A PÁSCOA", 960, 380, 0.05, 100, "#ffffff"), TXT("ESCORREGANDO...", 960, 540, 0.3, 120, VERMELHO, ang=-0.06)])


def c_papa_fala(T):
    return S("vaticano", T, camera=close(960, 1.35, 1.75), atores=[
        P("papa", "papa", 960, 1.35, olha=1, segura="decreto", falas=fala(T, "papa"), acoes=[A(0, "decretar", exp="determinado")])])


def c_dez_dias(T):
    tv = T.p("cortou", padrao=0.2) + 0.3
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[CAL(700, 540, (4, "outubro", "quinta-feira"), 1.15, para=(15, "outubro", "sexta-feira"), t_vira=tv),
                      R("1582", 700, 150, 0.05, tam=56), R("REFAZER AS TABELAS DA LUA", 1380, 560, T.p("tabelas", padrao=0.7), tam=48)],
             sfx=[{"t": tv + 0.25, "texto": "-10 DIAS", "x": 1360, "y": 330, "tam": 110}])


def c_conta_1582(T):
    return S("rua_carnaval", T, fundo_p=RUA, camera=cam(1.05, 1.1, 960, 580), atores=[
        P("fol", "foliao", 960, 1.2, olha=1, acoes=[A(0, "surpreso", exp="surpreso")])],
        objetos=[CONF(0.0, 80), R("O SEU CARNAVAL AINDA SEGUE", 960, 150, 0.1, tam=52, cor="#ffffff"),
                 R("UMA CONTA DE 1582", 960, 250, T.p("1582", padrao=0.7), tam=60)],
        emotes=[{"t": T.p("1582", padrao=0.7) + 0.2, "ator": "fol", "tipo": "!"}])


def c_nao_aceitou(T):
    return S("russia", T, camera=cam(1.0, 1.05), objetos=[R("QUEM NÃO ACEITOU A REFORMA", 960, 160, 0.1, tam=54),
                                                         R("FICOU COM A CONTA ANTIGA", 960, 260, T.p("antiga", padrao=0.6), tam=50, cor="#ffffff")])


def c_ortodoxas(T):
    return S("russia", T, camera=cam(1.05, 1.1), objetos=[R("IGREJAS ORTODOXAS", 960, 160, 0.1, tam=58),
                                                         R("GRÉCIA", 640, 280, T.p("grécia", padrao=0.4), tam=54, cor=AZUL, cor_txt="#ffffff"),
                                                         R("RÚSSIA", 1280, 280, T.p("rússia", padrao=0.5), tam=54, cor=VERMELHO, cor_txt="#ffffff"),
                                                         R("PÁSCOA EM OUTRO DIA", 960, 400, T.p("outro", padrao=0.8), tam=48, cor="#ffffff")])


def c_2027_pascoas(T):
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[R("PÁSCOA EM 2027", 960, 140, 0.05, tam=56),
                      CAL(600, 540, (28, "março", "a nossa"), 1.0, t=T.p("28", padrao=0.3), cor="#7a4ab0"),
                      CAL(1320, 540, (2, "maio", "a ortodoxa"), 1.0, t=T.p("maio", 2, padrao=0.8), cor="#2f7fd0")])


# ====================================================================== E FERIADO OU NAO E?
def c_corrente(T):
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[TXT("TUDO PRESO NA MESMA CORRENTE", 960, 200, 0.05, 70, AMARELO),
                      LINHA([("CARNAVAL", "", 0.3), ("SEXTA SANTA", "", T.p("sexta", padrao=0.35)), ("PÁSCOA", "", T.p("sexta", padrao=0.35) + 0.4),
                             ("CORPUS CHRISTI", "60 dias depois", T.p("corpus", padrao=0.6))], y=560, x0=270, x1=1650, t0=0.1)])


def c_cedo_todos(T):
    return S("drama", T, fundo_p={"c1": "#0a1a2a", "c2": "#2a7ab0"}, camera=cam(1.0, 1.06),
             objetos=[TXT("SE UM CAI CEDO,", 960, 420, 0.05, 110, "#ffffff"), TXT("TODOS CAEM CEDO", 960, 580, T.p("todos", padrao=0.5), 110, AMARELO)])


def c_surpresa(T):
    return S("info", T, camera=cam(1.0, 1.06),
             objetos=[TXT("SURPRESA!", 960, 260, 0.05, 110, AMARELO), R("PELA LEI FEDERAL", 960, 420, T.p("lei", padrao=0.3), tam=56, cor="#ffffff"),
                      CARIMBO("NÃO É FERIADO NACIONAL", T.p("nacional", padrao=0.7), 960, 640, tam=96)])


def c_estados(T):
    pins = [("Rio de Janeiro", VERMELHO, 175, -10), ("São Paulo", AZUL, -140, 20)]
    return S("info", T, camera=cam(1.0, 1.0, 960, 560, movs=[mov(0.3, 1.4, zoom=2.0, cx=1090, cy=725)]),
             objetos=[MAPA(pins, t0=T.p("rio", padrao=0.5)),
                      R("QUEM DECIDE SÃO OS ESTADOS E AS CIDADES", 960, 120, 0.1, tam=46),
                      R("RJ: FERIADO ESTADUAL", 960, 210, T.p("estadual", padrao=0.65), tam=50, cor=VERMELHO, cor_txt="#ffffff"),
                      R("SP: SÓ PONTO FACULTATIVO", 960, 300, T.p("facultativo", padrao=0.9), tam=50, cor=AZUL, cor_txt="#ffffff")])


def c_chefe_fala(T):
    return S("escritorio", T, camera=close(960, 1.35, 1.75), atores=[
        P("che", "chefe", 960, 1.35, olha=1, falas=fala(T, "chefe"), acoes=[A(0, "malicia", exp="sarcastico")])])


def c_foliao_patrao(T):
    return S("escritorio", T, camera=close(960, 1.35, 1.75), atores=[
        P("fol", "foliao", 960, 1.35, olha=-1, falas=fala(T, "foliao"), acoes=[A(0, "rezar", exp="preocupado")])],
        emotes=[{"t": 0.1, "ator": "fol", "tipo": "suor"}])


# ====================================================================== O MAIS CEDO E O MAIS TARDE
def c_grande_final(T):
    return S("drama", T, fundo_p={"c1": "#1a0a2a", "c2": "#d14a8a"}, camera=cam(1.0, 1.08), flash=[0.05],
             objetos=[TXT("O GRANDE FINAL", 960, 210, 0.05, 120, AMARELO)])


def c_pascoa_limites(T):
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[R("A PÁSCOA SÓ PODE CAIR ENTRE", 960, 140, 0.05, tam=50, cor="#ffffff"),
                      CAL(600, 540, (22, "março", "Páscoa mais cedo"), 1.0, t=T.p("22", padrao=0.4), cor="#7a4ab0"),
                      CAL(1320, 540, (25, "abril", "Páscoa mais tarde"), 1.0, t=T.p("25", padrao=0.75), cor="#7a4ab0")])


def c_carnaval_limites(T):
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[R("ENTÃO O CARNAVAL SÓ PODE CAIR ENTRE", 960, 140, 0.05, tam=50),
                      CAL(600, 540, (3, "fevereiro", "o mais cedo"), 1.0, t=T.p("3", padrao=0.5), cor="#2f7fd0"),
                      CAL(1320, 540, (9, "março", "o mais tarde"), 1.0, t=T.p("9", padrao=0.8), cor="#d6322b")])


def c_9_marco(T):
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[CAL(600, 540, (9, "março", "o mais tarde"), 1.0, cor="#d6322b"),
                      R("ÚLTIMA VEZ: 1943", 1320, 420, T.p("1943", padrao=0.5), tam=60, cor="#ffffff"),
                      R("VOLTA EM 2038", 1320, 600, T.p("2038", padrao=0.85), tam=60)])


def c_3_fev(T):
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[CAL(600, 540, (3, "fevereiro", "o mais cedo"), 1.0, cor="#2f7fd0"),
                      R("ÚLTIMA VEZ: 1818", 1320, 420, T.p("1818", padrao=0.4), tam=60, cor="#ffffff"),
                      R("O BRASIL NEM ERA INDEPENDENTE", 1320, 560, T.p("independente", padrao=0.7), tam=42)])


def c_2285(T):
    t2 = T.p("2285", padrao=0.6)
    return S("drama", T, fundo_p={"c1": "#0e1a2a", "c2": "#3a6aa0"}, camera=cam(1.0, 1.08), flash=[t2],
             tremores=[{"t": t2, "dur": 0.4, "amp": 12}],
             objetos=[TXT("E O PRÓXIMO...", 960, 300, 0.05, 90, "#ffffff"), TXT("SÓ EM 2285", 960, 520, t2, 160, AMARELO)])


def c_foliao_neto(T):
    return S("rua_carnaval", T, fundo_p=RUA, camera=close(960, 1.35, 1.7), atores=[
        P("fol", "foliao", 960, 1.35, olha=1, falas=fala(T, "foliao"), acoes=[A(0, "chocado", exp="chocado"), A(1.6, "triste", exp="triste")])],
        emotes=[{"t": 0.05, "ator": "fol", "tipo": "!"}], tremores=[{"t": 0.05, "dur": 0.3, "amp": 8}])


def c_2028b(T):
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[CAL(600, 540, (29, "fevereiro", "Carnaval de 2028"), 1.0, cor="#c2185b"),
                      R("DEPOIS DELE, SÓ EM 2180", 1320, 520, T.p("2180", padrao=0.6), tam=56)])


def c_aniversario(T):
    return S("rua_carnaval", T, fundo_p=RUA, camera=cam(1.05, 1.1, 960, 580), atores=[
        P("fla", "folia", 960, 1.2, olha=1, acoes=[A(0, "comemorar", exp="feliz")])],
        objetos=[CONF(0.0, 170), R("ANIVERSÁRIO EM 29 DE FEVEREIRO", 960, 150, 0.1, tam=52),
                 R("COM CARNAVAL NO MESMO DIA!", 960, 250, T.p("carnaval", padrao=0.6), tam=52, cor="#ffffff")])


def c_formula(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[R("O CARNAVAL DE QUALQUER ANO", 960, 170, 0.05, tam=56, cor="#ffffff"),
                      TXT("CARNAVAL =", 960, 360, T.p("data", padrao=0.4), 100, "#ffffff"),
                      TXT("PÁSCOA MENOS 47 DIAS", 960, 530, T.p("volta", padrao=0.7), 110, AMARELO)])


def c_2027(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[R("EM 2027", 960, 140, 0.05, tam=56),
                      CAL(960, 560, (28, "março", "Páscoa"), 1.15, para=(9, "fevereiro", "terça de Carnaval"), t_vira=T.p("terça", padrao=0.5),
                          cor="#c2185b")])


# ====================================================================== O CONVIDADO ESPECIAL DE 2027
def c_convidado(T):
    return S("rua_carnaval", T, fundo_p=RUA, camera=cam(1.0, 1.05), atores=[
        P("fol", "foliao", 760, 1.1, olha=1, acoes=[A(0, "apontar_ceu", exp="surpreso")]),
        P("fla", "folia", 1160, 1.1, olha=-1, acoes=[A(0, "surpreso", exp="surpreso")])],
        objetos=[R("UM CONVIDADO ESPECIAL", 960, 150, T.p("convidado", padrao=0.5), tam=58)])


def c_6_fev(T):
    return S("info", T, camera=cam(1.0, 1.05), objetos=[CAL(960, 540, (6, "fevereiro", "sábado de Carnaval"), 1.2, cor="#c2185b")])


def c_eclipse(T):
    tp_ = T.p("passar", padrao=0.2)
    return S("ceu_noite", T, camera=cam(1.0, 1.06),
             objetos=[{"tipo": "eclipse", "x": 960, "y": 470, "r": 200, "k_t": (tp_, tp_ + 2.4)},
                      R("ECLIPSE SOLAR ANULAR", 960, 860, T.p("eclipse", padrao=0.8), tam=62)])


def c_brasil_inteiro(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[MAPA([], esc=1.3), R("PELO MENOS EM PARTE", 960, 140, 0.1, tam=52, cor="#ffffff"),
                      R("NO BRASIL INTEIRO", 960, 235, T.p("inteiro", padrao=0.6), tam=58)])


def c_rio_84(T):
    return S("info", T, camera=cam(1.0, 1.0, 960, 560, movs=[mov(0.2, 1.2, zoom=1.8, cx=1121, cy=700)]),
             objetos=[MAPA([("Rio de Janeiro", VERMELHO, 175, -10)], t0=0.1),
                      {"tipo": "eclipse", "x": 1650, "y": 330, "r": 110, "k": 0.8, "tela": True},
                      R("NO RIO: CERCA DE 84% DO SOL", 820, 140, T.p("84", padrao=0.4), tam=52),
                      R("NO COMEÇO DA TARDE", 820, 235, T.p("tarde", padrao=0.7), tam=46, cor="#ffffff")])


def c_chui(T):
    return S("info", T, camera=cam(1.0, 1.0, 960, 560, movs=[mov(0.2, 1.4, zoom=2.0, cx=934, cy=880)]),
             objetos=[MAPA([("Chuí", VERMELHO, 90, -6)], t0=0.1),
                      {"tipo": "eclipse", "x": 1650, "y": 330, "r": 110, "k": 1.0, "tela": True, "t": T.p("anel", padrao=0.6)},
                      R("PERTO DO CHUÍ", 760, 140, T.p("chuí", padrao=0.4), tam=54),
                      R("ANEL DE FOGO COMPLETO", 760, 235, T.p("anel", padrao=0.6), tam=54, cor=LARANJA, cor_txt="#ffffff")])


def c_lua_fala3(T):
    return S("ceu_noite", T, camera=cam(1.1, 1.18, 960, 520),
             objetos=[LUA(960, 500, 260, "orgulho", oculos=True, falas=fala(T, "lua")), CONF(0.3, 120)])


def c_ano_novo_chines(T):
    return S("ceu_noite", T, camera=cam(1.0, 1.05),
             objetos=[LUA(1420, 380, 170, "feliz"), R("NO MESMO DIA", 700, 260, 0.1, tam=52, cor="#ffffff"),
                      TXT("ANO-NOVO CHINÊS", 700, 420, T.p("chinês", padrao=0.4), 96, AMARELO),
                      R("TAMBÉM SEGUE A LUA", 700, 560, T.p("segue", padrao=0.7), tam=52)])


def c_atencao(T):
    return S("drama", T, fundo_p={"c1": "#1a1406", "c2": "#e0b02a"}, camera=cam(1.0, 1.05), flash=[0.05],
             objetos=[TXT("ATENÇÃO!", 960, 330, 0.05, 150, "#ffffff"),
                      R("ECLIPSE SÓ COM ÓCULOS PRÓPRIOS", 960, 560, T.p("óculos", padrao=0.5), tam=60, cor="#1a1022", cor_txt="#ffd23a")])


def c_oculos_escuros(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[CARIMBO("ÓCULOS ESCUROS NÃO PROTEGEM", 0.2, 960, 400, tam=72, ang=-0.08),
                      R("NUNCA OLHE DIRETO PRO SOL", 960, 640, T.p("direto", padrao=0.6), tam=60, cor=VERMELHO, cor_txt="#ffffff")])


def c_prefere(T):
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[TXT("VOCÊ PREFERE?", 960, 150, 0.05, 90, AMARELO),
                      CAL(600, 520, ("?", "fevereiro", "cedo"), 0.95, t=T.p("cedo", padrao=0.2), cor="#2f7fd0"),
                      CAL(1320, 520, ("?", "março", "tarde"), 0.95, t=T.p("tarde", padrao=0.35), cor="#d6322b"),
                      R("FERIADO OU PONTO FACULTATIVO?", 960, 840, T.p("feriado", padrao=0.6), tam=48, cor="#ffffff"),
                      R("CONTA NOS COMENTÁRIOS!", 960, 260, T.p("conta", padrao=0.9), tam=52)])


def c_assiste(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[R("SE AINDA NÃO VIU, ASSISTE:", 960, 260, 0.05, tam=52, cor="#ffffff"),
                      TXT("O ANO QUE TEVE", 960, 430, 0.3, 96, "#ffffff"), TXT("445 DIAS", 960, 580, 0.5, 150, AMARELO),
                      R("É LÁ QUE COMEÇA A CONFUSÃO DO CALENDÁRIO", 960, 760, T.p("confusão", padrao=0.6), tam=44)])


def c_inscreve(T):
    return S("rua_carnaval", T, fundo_p=RUA, camera=cam(1.0, 1.05), escurece=(T.dur - 1.0, T.dur, 1.0), atores=[
        P("fol", "foliao", 720, 1.1, olha=1, acoes=[A(0, "comemorar", exp="feliz")]),
        P("fla", "folia", 1200, 1.1, olha=-1, acoes=[A(0, "acenar", exp="feliz")])],
        objetos=[CONF(0.0, 180), TXT("SE INSCREVE NO INFINITO_X", 960, 200, 0.05, 86, AMARELO)])


# ====================================================================== mapa bloco -> cenas
PLANOS = [
    ([0], [(c_natal, {}, None), (c_criancas, {}, "crianças"), (c_quando, {}, "agora")]),
    ([1], [(c_foliao_confuso, {}, None)]),
    ([2], [(c_29fev, {}, None), (c_desde_1876, {}, "coisa"), (c_quem_decide, {}, "quem"), (c_e_a_lua, {}, "lua")]),
    ([3], [(c_verdade, {}, None)]),
    ([4], [(c_conta, {}, None), (c_lua_papa, {}, "lua"), (c_qualquer_ano, {}, "aprender"), (c_cedo_tarde, {}, "final"), (c_250, {}, "deles")]),
    ([5], [(c_nome, {}, None), (c_carnem_levare, {}, "latim")]),
    ([6], [(c_quaresma, {}, None), (c_sem_carne, {}, "antigamente")]),
    ([7], [(c_ultima_festa, {}, None), (c_despedida, {}, "despedida")]),
    ([8], [(c_pizza, {}, None)]),
    ([9], [(c_exatamente, {}, None), (c_mundo, {}, "mundo"), (c_mardi_gras, {}, "francês"), (c_panqueca, {}, "inglaterra"), (c_ovos, {}, "jeito")]),
    ([10], [(c_corrida, {}, None), (c_1445, {}, "segundo")]),
    ([11], [(c_entrudo, {}, None), (c_introitus, {}, "latim"), (c_guerra_agua, {}, "guerra"), (c_limoes, {}, "bolinhas"), (c_proibir, {}, "tão")]),
    ([12], [(c_foliao_apoio, {}, None)]),
    ([13], [(c_matematica, {}, None)]),
    ([14], [(c_40_domingos, {}, None), (c_cinzas, {}, "quarta")]),
    ([15], [(c_47, {}, None)]),
    ([16], [(c_rebocado, {}, None)]),
    ([17], [(c_pergunta, {}, None)]),
    ([18], [(c_segue_lua, {}, None), (c_evangelhos, {}, "segundo"), (c_pessach, {}, "pessach")]),
    ([19], [(c_discutiram, {}, None), (c_niceia, {}, "325"), (c_mesmo_domingo, {}, "todo")]),
    ([20], [(c_bispo_fala, {}, None)]),
    ([21], [(c_regra, {}, None)]),
    ([22], [(c_lua_fala1, {}, None)]),
    ([23], [(c_historiadores, {}, None), (c_vale_hoje, {}, "mas")]),
    ([24], [(c_detalhe, {}, None), (c_lua_ceu, {}, "igreja"), (c_lua_tabela, {}, "tabela"), (c_equinocio, {}, "equinócio"),
            (c_de_verdade, {}, "mesmo")]),
    ([25], [(c_mesma, {}, None), (c_2019, {}, "2019"), (c_24_marco, {}, "apareceu"), (c_21_abril, {}, "pela")]),
    ([26], [(c_5_marco, {}, None)]),
    ([27], [(c_lua_fala2, {}, None)]),
    ([28], [(c_dono, {}, None), (c_lembra, {}, "lembra"), (c_1582, {}, "1582")]),
    ([29], [(c_papa_fala, {}, None)]),
    ([30], [(c_dez_dias, {}, None), (c_conta_1582, {}, "seja")]),
    ([31], [(c_nao_aceitou, {}, None), (c_ortodoxas, {}, "igrejas"), (c_2027_pascoas, {}, "2027")]),
    ([32], [(c_corrente, {}, None), (c_cedo_todos, {}, "todos")]),
    ([33], [(c_surpresa, {}, None), (c_estados, {}, "quem")]),
    ([34], [(c_chefe_fala, {}, None)]),
    ([35], [(c_foliao_patrao, {}, None)]),
    ([36], [(c_grande_final, {}, None), (c_pascoa_limites, {}, "como"), (c_carnaval_limites, {}, "terça")]),
    ([37], [(c_9_marco, {}, None)]),
    ([38], [(c_3_fev, {}, None), (c_2285, {}, "próximo")]),
    ([39], [(c_foliao_neto, {}, None)]),
    ([40], [(c_2028b, {}, None), (c_aniversario, {}, "quem")]),
    ([41], [(c_formula, {}, None), (c_2027, {}, "2027")]),
    ([42], [(c_convidado, {}, None), (c_6_fev, {}, "sábado"), (c_eclipse, {}, "passar")]),
    ([43], [(c_brasil_inteiro, {}, None), (c_rio_84, {}, "rio"), (c_chui, {}, "faixa")]),
    ([44], [(c_lua_fala3, {}, None)]),
    ([45], [(c_ano_novo_chines, {}, None), (c_atencao, {}, "atenção"), (c_oculos_escuros, {}, "escuros")]),
    ([46], [(c_prefere, {}, None)]),
    ([47], [(c_assiste, {}, None), (c_inscreve, {}, "inscreve")]),
]

CAPITULOS = {"despedida": "A despedida da carne", "conta": "A conta do Carnaval", "lua": "Quem manda é a Lua",
             "tabela": "A Lua de tabela", "papa": "O papa e a tabela", "feriado": "É feriado ou não é?",
             "extremos": "O mais cedo e o mais tarde", "eclipse": "O convidado especial de 2027"}
