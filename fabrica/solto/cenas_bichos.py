"""Direcao de cena: '5 bichos que a ciencia demorou seculos pra achar no Brasil' (motor anime + anime_ext).
Cada cena e uma funcao f(T) -> spec (anime_ext.CenaB). T: duracao, tempo de cada palavra (T.p) e falas (T.fala)."""
from cenas_natal import Tempo, norm   # noqa: F401  (Tempo e usado pelo render)
from cenas_ano import CH, A, O, P, R, S, cam, close, fala, mov   # noqa: F401
import anime_ext  # noqa: F401  (registra fundos, tipos e objetos novos)

ABRE = 2          # a abertura do canal entra depois deste bloco
NOMES_VOZ = {"biologo": "BIÓLOGO", "caicara": "MORADOR CAIÇARA", "biologa": "BIÓLOGA", "torcedor": "TORCEDOR",
             "ornitologo": "ORNITÓLOGO", "marcgrave": "GEORG MARCGRAVE", "cientista_a": "CIENTISTA DA EQUIPE 1",
             "cientista_b": "CIENTISTA DA EQUIPE 2", "candango": "CANDANGO"}
COR_VOZ = {k: k for k in NOMES_VOZ}
COR_TAG = {}

AMARELO, VERMELHO, VERDE, AZUL, LARANJA = "#ffd23a", "#ff4d6d", "#2bb673", "#46c3ff", "#ff7b3a"
CINZA_ROLINHA = {"corpo": "#9a8a7a", "cabeca": "#a89888", "asa": "#8a7a6a", "cauda": "#6a5a4a", "mancha": "#3a4a6a"}
CINZA_RATO = {"corpo": "#77706a", "barriga": "#8a837c", "orelha": "#857c76", "ponta": "#9a948e", "nariz": "#a89a96"}
PREGO = {"corpo": "#5e4230", "perna": "#523827", "cauda": "#46301f", "braco": "#4e3524", "mao": "#2e2018", "juba": "#5e4230",
         "cabeca": "#6e4e38", "topete": "#2a1c14", "orelha": "#8a6450", "rosto": "#b48a6e"}


# ------------------------------------------------------------------ ajudantes
def B(bicho, x, y, esc=2.4, **kw):
    d = {"tipo": "bicho", "bicho": bicho, "x": x, "y": y, "escala": esc}
    d.update(kw)
    return d


def GALHO(x, y, larg=400, **kw):
    d = {"tipo": "galho", "x": x, "y": y, "larg": larg}
    d.update(kw)
    return d


def CARIMBO(texto, t, x=960, y=560, cor="#e2262b", tam=110, ang=-0.16):
    return {"tipo": "carimbo", "texto": texto, "x": x, "y": y, "t": t, "cor": cor, "tam": tam, "ang": ang, "tela": True}


def MAPA(pinos=(), t0=0.2, x=960, y=560, esc=1.4):
    return {"tipo": "mapa", "x": x, "y": y, "escala": esc, "pinos": list(pinos), "t0": t0}


def TXT(texto, x, y, t, tam=90, cor="#ffffff", **kw):
    return O("texto", texto=texto, x=x, y=y, t=t, tam=tam, cor=cor, **kw)


def CONT(v0, v1, t0, dur=0.9, x=960, y=450, tam=300, cor=AMARELO):
    d = O("contador", x=x, y=y, t0=t0, dur=dur, v0=v0, v1=v1, sufixo="", tam=tam, cor=cor, frente=True)
    d["t"] = max(0.0, t0 - 0.05)      # so aparece quando comeca a contar
    return d


def EMO(tipo, x, y, t, esc=1.0):
    return {"tipo": "emote", "emote": tipo, "x": x, "y": y, "t": t, "escala": esc}


def LIVRO(x=960, y=560, esc=1.1, **kw):
    d = {"tipo": "livro1648", "x": x, "y": y, "escala": esc}
    d.update(kw)
    return d


def PEDESTAL(x, y, esc=1.3, etiqueta=None):
    return {"tipo": "pedestal", "x": x, "y": y, "escala": esc, "etiqueta": etiqueta}


def REDOMA(x, y, esc=1.6):
    return {"tipo": "redoma", "x": x, "y": y, "escala": esc, "frente": True}


# pinos com o nome deslocado para nao encavalar (mapa na escala 1.4, centro 960x560)
PIN = {"Barbalha": ("Barbalha", VERMELHO, -125, -34), "Ceará": ("Ceará", VERMELHO, -110, -6),
       "Superagui": ("Superagui", VERMELHO, 118, 30), "São Paulo": ("São Paulo", AZUL, 100, -42),
       "Caatinga": ("Caatinga", VERMELHO, -132, 8), "Botumirim": ("Botumirim", VERMELHO, 140, 2),
       "Nordeste": ("Nordeste", VERMELHO, 128, -30), "Brasília": ("Brasília", VERMELHO, -120, -8)}
XY = {"Barbalha": (1193, 424), "Ceará": (1191, 386), "Superagui": (1030, 764), "São Paulo": (1058, 731), "Caatinga": (1153, 503),
      "Botumirim": (1125, 605), "Nordeste": (1261, 430), "Brasília": (1035, 585)}


def zoom_pino(nome, z=2.0, t=0.3, dur=1.4):
    x, y = XY[nome]
    return cam(1.0, 1.0, 960, 560, movs=[mov(t, dur, zoom=z, cx=x, cy=y)])


LINEUP = [("soldadinho", 2.3, {}), ("mico", 1.75, {}), ("tatu", 1.55, {}), ("rolinha", 2.3, {}), ("galego", 1.75, {"acao": "fruta"})]
XS = (250, 610, 960, 1320, 1680)


def lineup(tempos, y=660, numeros=True, t_num=None):
    objs = []
    for k, ((b, e, kw), x, t) in enumerate(zip(LINEUP, XS, tempos)):
        objs.append(B(b, x, y, e, olha=1 if k < 2 else -1, entra="pop", t=t, **kw))
        if numeros:
            objs.append(R(str(5 - k), x, y + 150, t if t_num is None else t_num, tam=48))
    return objs


# ====================================================================== GANCHO
def c_desenhar(T):
    return S("gabinete", T, camera=cam(1.12, 1.2, 1010, 600), atores=[
        P("marc", "marcgrave", 700, 1.3, olha=1, segura="caderno", acoes=[A(0, "ler", exp="sereno")])],
        objetos=[GALHO(1470, 566, 340), B("galego", 1470, 558, 1.5, olha=-1, acao="fruta")],
        emotes=[{"t": T.f(0.4), "ator": "marc", "tipo": "brilho"}])


def c_livro_publica(T):
    return S("gabinete", T, fundo_p={"europa": True}, camera=cam(1.0, 1.1, 960, 560),
             objetos=[LIVRO(960, 560, 1.12, desenho_t=(0.1, 1.3))])


def c_358(T):
    return S("drama", T, fundo_p={"c1": "#0d2416", "c2": "#d99a32"}, flash=[0.0], tremores=[{"t": 0.0, "dur": 0.4, "amp": 14}],
             foco=[{"t": 0.0, "ate": T.dur, "cx": 960, "cy": 480, "alfa": 0.35}], camera=cam(1.0, 1.08),
             objetos=[CONT(0, 358, 0.0, 0.8, y=430, tam=330), TXT("ANOS", 960, 660, 0.5, 120),
                      R("PRA CONFIRMAR QUE ELE EXISTE", 960, 820, T.p("confirmar", padrao=0.6), tam=50)])


def c_aqui_brasil(T):
    return S("info", T, camera=cam(0.95, 1.08, 960, 560),
             objetos=[MAPA([], esc=1.3), TXT("AQUI NO BRASIL", 960, 140, T.p("brasil", padrao=0.3), 90, AMARELO)])


def c_debaixo_nariz(T):
    te = T.p("escondido", padrao=0.35)
    return S("mata", T, camera=cam(1.0, 1.06, 960, 560), atores=[
        P("bio", "biologo", 560, 1.2, olha=-1, segura="lupa", acoes=[A(0, "pensar", exp="duvida")])],
        objetos=[GALHO(1400, 560, 400), B("mico", 1330, 552, 1.5, olha=-1, entra="pop", t=0.25),
                 B("galego", 1480, 552, 1.5, olha=-1, entra="pop", t=0.55, acao="fruta"),
                 B("soldadinho", 1060, 958, 1.7, olha=-1, entra="pop", t=te),
                 B("rolinha", 860, 958, 1.7, olha=1, entra="pop", t=te + 0.35),
                 B("tatu", 1700, 962, 1.5, olha=-1, x0=2150, x1=1640, t_ini=te + 0.1, t_fim=te + 1.8, acao="andar")],
        emotes=[{"t": T.p("nariz", padrao=0.8), "ator": "bio", "tipo": "?"}])


def c_verdade(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[TXT("PODE CHECAR:", 960, 380, 0.0, 80), CARIMBO("É TUDO VERDADE", 0.35, 960, 600, cor=VERDE, tam=120, ang=-0.08)])


def c_cinco(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=lineup([0.25 + 0.3 * k for k in range(5)]) + [TXT("5 BICHOS DE VERDADE", 960, 200, 0.05, 96, AMARELO)])


def c_endereco(T):
    pins = [PIN[n] for n in ("Barbalha", "Superagui", "Caatinga", "Botumirim", "Nordeste")]
    return S("info", T, camera=cam(1.05, 1.15, 1080, 580), objetos=[MAPA(pins, t0=0.2), R("ENDEREÇO NO MAPA", 960, 120, 0.1, tam=50)])


def c_sem_lenda(T):
    tm = T.p("monstro", padrao=0.45)
    return S("drama", T, fundo_p={"c1": "#1a1030", "c2": "#5a2a8a"}, camera=cam(1.0, 1.06),
             objetos=[TXT("NADA DE LENDA", 960, 400, 0.05, 120), TXT("NEM MONSTRO", 960, 560, tm, 120),
                      CARIMBO("SÓ BICHO REAL", tm + 0.45, 1320, 800, cor=VERDE, tam=84)])


def c_ranking(T):
    ta = T.p("absurdo", padrao=0.6)
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=lineup([0.0] * 5, numeros=True) + [R("MENOS ABSURDO", 330, 230, 0.15, cor=AZUL, cor_txt="#ffffff"),
                                                        R("MAIS ABSURDO", 1590, 230, ta, cor=VERMELHO, cor_txt="#ffffff")])


def c_fica_final(T):
    return S("gabinete", T, fundo_p={"europa": True}, camera=cam(1.05, 1.15, 960, 560),
             objetos=[LIVRO(960, 560, 1.1), R("ESSE FICA PRO FINAL", 960, 150, T.p("final", padrao=0.6), tam=54)])


# ====================================================================== Nº 5 SOLDADINHO-DO-ARARIPE
def c_n5(T):
    return S("chapada", T, camera=cam(1.2, 1.3, 1430, 700), objetos=[B("soldadinho", 1620, 814, 2.6, olha=-1)])


def c_ceara(T):
    return S("info", T, camera=zoom_pino("Barbalha", 2.0, 0.4),
             objetos=[MAPA([PIN["Barbalha"]], t0=0.3), R("SUL DO CEARÁ", 960, 130, 0.2, tam=56),
                      R("CHAPADA DO ARARIPE", 960, 225, T.p("chapada", padrao=0.5), tam=50, cor="#ffffff")])


def c_nascente(T):
    return S("chapada", T, camera=cam(1.25, 1.38, 960, 790),
             objetos=[{"tipo": "brilho", "x": 960, "y": 880, "raio": 300, "alfa": 0.22},
                      R("NASCENTES NO MEIO DA MATA", 960, 150, T.p("nascentes", padrao=0.6), tam=48)])


def c_biologos_chegam(T):
    return S("chapada", T, camera=cam(1.0, 1.05, 960, 540), atores=[
        P("b1", "biologo", 150, 0.92, olha=1, chao=770, segura="binoculo", acoes=[A(0, "andar", para=780, ate=2.8), A(2.8, "parado")]),
        P("b2", "biologo2", -120, 0.92, olha=1, chao=772, segura="caderno",
          acoes=[A(0, "parado"), A(0.25, "andar", para=540, ate=3.1), A(3.1, "parado")])],
        objetos=[R("DEZEMBRO DE 1996", 960, 130, T.p("dezembro", padrao=0.1), tam=54),
                 R("ARAJARA, BARBALHA (CE)", 960, 220, T.p("arajara", padrao=0.5), tam=42, cor="#ffffff")])


def c_viram(T):
    tv = 0.25
    return S("chapada", T, camera=cam(1.06, 1.12, 1120, 640), atores=[
        P("b1", "biologo", 780, 0.92, olha=1, chao=770, segura="binoculo", acoes=[A(0, "parado"), A(tv + 0.3, "surpreso")]),
        P("b2", "biologo2", 540, 0.92, olha=1, chao=772, segura="caderno", acoes=[A(0, "parado"), A(tv + 0.5, "chocado")])],
        objetos=[B("soldadinho", 1620, 814, 1.9, olha=-1, entra="pop", t=tv)],
        emotes=[{"t": tv + 0.3, "ator": "b1", "tipo": "!"}, {"t": tv + 0.5, "ator": "b2", "tipo": "!"}])


def c_nenhum_livro(T):
    return S("chapada", T, fundo_p={"nascente": False}, camera=close(900, 1.3, 1.7), atores=[
        P("b2", "biologo2", 900, 1.3, olha=1, segura="livro", acoes=[A(0, "ler", exp="duvida")])],
        emotes=[{"t": 0.5, "ator": "b2", "tipo": "?"}])


def c_detalhes_soldadinho(T):
    return S("chapada", T, fundo_p={"nascente": False}, camera=cam(1.0, 1.05),
             objetos=[GALHO(760, 700, 620), B("soldadinho", 760, 690, 4.4, olha=1),
                      R("BRANCO", 1420, 330, T.p("branco", padrao=0.05), tam=52),
                      R("ASA PRETA", 1420, 470, T.p("asa", padrao=0.3), tam=52),
                      R("TOPETE VERMELHO", 1420, 610, T.p("topete", padrao=0.5), tam=52, cor=VERMELHO, cor_txt="#ffffff")])


def c_bio_fala(T):
    return S("chapada", T, fundo_p={"nascente": False}, camera=close(960, 1.3, 1.9), atores=[
        P("b1", "biologo", 960, 1.3, olha=1, segura="livro", falas=fala(T, "biologo"), acoes=[A(0, "falar", exp="chocado")])],
        tremores=[{"t": 0.1, "dur": 0.3, "amp": 8}], emotes=[{"t": 0.1, "ator": "b1", "tipo": "!"}])


def c_especie_nova(T):
    return S("museu", T, camera=cam(1.05, 1.12, 960, 600),
             objetos=[PEDESTAL(960, 760, 1.3, "1998"), B("soldadinho", 960, 760, 2.3, olha=1),
                      CARIMBO("ESPÉCIE NOVA", T.p("descrito", padrao=0.3), 1380, 380, cor=VERDE, tam=96)])


def c_so_ceara(T):
    return S("info", T, camera=zoom_pino("Ceará", 2.1, 0.2, 1.2),
             objetos=[MAPA([PIN["Ceará"]], t0=0.15), R("SÓ EXISTE NO CEARÁ", 960, 150, T.p("existe", padrao=0.5), tam=54)])


def c_colado(T):
    ts = T.p("some", 2, padrao=0.6)
    return S("chapada", T, camera=cam(1.25, 1.33, 1380, 760),
             objetos=[B("soldadinho", 1620, 814, 2.0, olha=-1, acao="pular", ate=ts + 0.2),
                      R("ONDE A ÁGUA LIMPA SOME...", 960, 150, T.p("onde", padrao=0.3), tam=46)],
             escurece=(ts, ts + 0.8, 0.35))


def c_refugio(T):
    return S("chapada", T, fundo_p={"nascente": False}, camera=cam(1.0, 1.05),
             objetos=[{"tipo": "placa_fixa", "x": 640, "y": 720, "escala": 1.0, "w": 780, "h": 240, "alt": 200, "tam": 44,
                       "texto": "REFÚGIO DE VIDA SILVESTRE\nSOLDADINHO-DO-ARARIPE"},
                      GALHO(1450, 640, 420), B("soldadinho", 1450, 630, 2.6, olha=-1),
                      EMO("coracao", 1560, 470, T.p("nome", padrao=0.6), 1.2),
                      R("2019", 640, 330, 0.1, tam=64)])


def c_seculo20(T):
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[TXT("SÉCULO 20", 960, 200, 0.05, 80, AMARELO), CONT(1901, 1996, 0.2, 2.2, y=440, tam=240, cor="#ffffff"),
                      R("ESCONDIDO AO LADO DE UMA FONTE", 960, 680, T.p("escondido", padrao=0.5), tam=46),
                      B("soldadinho", 1650, 960, 1.8, olha=-1, entra="pop", t=T.p("fonte", padrao=0.7))])


def c_poucas_horas(T):
    return S("info", T, camera=zoom_pino("Superagui", 2.1, 0.3, 1.3),
             objetos=[MAPA([PIN["São Paulo"], ("Superagui", VERMELHO, 118, 30)], t0=0.15),
                      R("A POUCAS HORAS DE SÃO PAULO", 960, 150, T.p("poucas", padrao=0.6), tam=50)])


# ====================================================================== Nº 4 MICO-LEAO-DE-CARA-PRETA
def c_n4(T):
    return S("ilha", T, camera=cam(1.15, 1.25, 1360, 600), objetos=[GALHO(1480, 600, 380), B("mico", 1480, 592, 2.4, olha=-1)])


def c_superagui(T):
    return S("info", T, camera=zoom_pino("Superagui", 2.0, 0.3, 1.4),
             objetos=[MAPA([PIN["São Paulo"], PIN["Superagui"]], t0=0.15),
                      R("LITORAL NORTE DO PARANÁ", 960, 130, T.p("litoral", padrao=0.25), tam=50),
                      R("250 KM DE SÃO PAULO", 960, 225, T.p("250", padrao=0.5), tam=52, cor="#ffffff")])


def c_vila(T):
    return S("ilha", T, camera=cam(1.0, 1.06, 960, 560), atores=[
        P("cai", "caicara", 250, 1.05, olha=1, acoes=[A(0, "andar", para=760, ate=2.6), A(2.6, "acenar", exp="feliz")])],
        objetos=[GALHO(1480, 600, 380), B("mico", 1480, 592, 1.4, olha=-1),
                 R("PRAIA E MATA ATLÂNTICA", 960, 130, 0.15, tam=46),
                 R("VILA DE PESCADORES CAIÇARAS", 960, 220, T.p("vila", padrao=0.6), tam=46, cor="#ffffff")])


def c_caicara_fala(T):
    tv = T.p("vocês", padrao=0.55)
    return S("ilha", T, camera=cam(1.25, 1.3, 1040, 600), atores=[
        P("cai", "caicara", 760, 1.35, olha=1, falas=fala(T, "caicara"),
          acoes=[A(0, "falar", exp="sarcastico"), A(tv, "apontar", exp="sarcastico")])],
        objetos=[GALHO(1480, 600, 380), B("mico", 1480, 592, 1.7, olha=-1, entra="pop", t=0.3)])


def c_pesquisadoras(T):
    return S("ilha", T, camera=cam(1.0, 1.05, 960, 560), atores=[
        P("p1", "pesquisadora", 520, 1.05, olha=1, segura="binoculo", acoes=[A(0, "parado", exp="surpreso")]),
        P("p2", "pesquisadora2", 820, 1.05, olha=1, segura="caderno", acoes=[A(0, "ler", exp="feliz")])],
        objetos=[GALHO(1480, 600, 380), B("mico", 1480, 592, 1.6, olha=-1),
                 R("1990", 960, 140, T.p("1990", padrao=0.25), tam=64),
                 CARIMBO("ESPÉCIE NOVA", T.p("descreveram", padrao=0.6), 900, 330, cor=VERDE, tam=84)])


def c_caissara(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[TXT("Leontopithecus caissara", 960, 430, T.p("leontopithecus", padrao=0.5), 92, "#ffffff", italico=True),
                      R("HOMENAGEM AOS CAIÇARAS", 960, 600, T.p("caiçaras", padrao=0.35), tam=50),
                      B("mico", 960, 800, 1.7, olha=1, entra="pop", t=0.1)])


def c_1990(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[TXT("1990", 960, 300, 0.05, 220, AMARELO),
                      R("COMPUTADOR", 450, 620, T.p("computador", padrao=0.3), tam=50, cor=AZUL, cor_txt="#ffffff"),
                      R("VIDEOGAME", 960, 700, T.p("videogame", padrao=0.45), tam=50, cor=LARANJA, cor_txt="#ffffff"),
                      R("CELULAR", 1470, 620, T.p("celular", padrao=0.6), tam=50, cor=VERDE, cor_txt="#ffffff")])


def c_bate_volta(T):
    return S("info", T, camera=zoom_pino("Superagui", 2.0, 0.2, 1.2),
             objetos=[MAPA([PIN["São Paulo"], PIN["Superagui"]], t0=0.1),
                      R("UM MACACO NOVO", 960, 130, 0.25, tam=50),
                      R("A UM BATE-VOLTA DE SÃO PAULO", 960, 225, T.p("bate", padrao=0.5), tam=50, cor="#ffffff")])


def c_mico_detalhes(T):
    return S("mata", T, camera=cam(1.0, 1.04),
             objetos=[GALHO(700, 790, 520), B("mico", 700, 780, 3.2, olha=1),
                      R("CORPO DOURADO", 1400, 360, T.p("corpo", padrao=0.1), tam=50),
                      R("CARA E JUBA PRETAS", 1400, 490, T.p("cara", padrao=0.3), tam=50),
                      R("TAMANHO DE UM ESQUILO", 1400, 620, T.p("tamanho", padrao=0.55), tam=50, cor="#ffffff")])


def c_400(T):
    tc = T.p("400", padrao=0.6)
    return S("drama", T, fundo_p={"c1": "#2a1a06", "c2": "#e0a43a"}, camera=cam(1.0, 1.06), flash=[tc],
             objetos=[R("RARÍSSIMO", 960, 160, 0.05, tam=56, cor=VERMELHO, cor_txt="#ffffff"),
                      CONT(0, 400, max(0.1, tc - 0.8), 0.8, y=450, tam=300), TXT("NO MUNDO INTEIRO", 960, 680, tc, 90),
                      TXT("(estimativa)", 960, 790, tc + 0.2, 46, "#ffe9b0")])


def c_dois_novos(T):
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[GALHO(620, 700, 420), B("soldadinho", 620, 690, 2.8, olha=1), GALHO(1300, 700, 420),
                      B("mico", 1300, 692, 2.1, olha=-1),
                      CARIMBO("NOVOS PRA CIÊNCIA", T.p("novos", padrao=0.5), 960, 300, cor=VERDE, tam=96, ang=-0.06)])


def c_dados_mortos(T):
    return S("drama", T, fundo_p={"c1": "#120a0a", "c2": "#6a1a1a"}, camera=cam(1.0, 1.06),
             objetos=[TXT("AGORA VEM A PARTE BOA", 960, 330, 0.05, 90, AMARELO),
                      CARIMBO("EXTINTOS?", T.p("mortos", padrao=0.6), 960, 640, tam=140, ang=-0.1)])


# ====================================================================== Nº 3 TATU-BOLA
def c_n3(T):
    return S("caatinga", T, camera=cam(1.12, 1.18, 980, 720),
             objetos=[B("tatu", 960, 900, 2.4, olha=1, x0=560, x1=1260, t_ini=0.0, t_fim=T.dur, acao="andar")])


def c_bola(T):
    tb = T.p("bola", padrao=0.6)
    return S("caatinga", T, camera=cam(1.15, 1.25, 960, 760),
             objetos=[B("tatu", 960, 900, 3.0, olha=1, bola_t=(tb - 0.25, tb + 0.55)),
                      R("UM DOS 2 ÚNICOS DO MUNDO", 960, 160, T.p("dois", padrao=0.25), tam=50)])


def c_armadura(T):
    return S("caatinga", T, camera=cam(1.3, 1.4, 960, 800),
             objetos=[B("tatu", 960, 900, 3.4, olha=1, bola=1.0), R("ARMADURA REDONDA", 960, 160, T.p("armadura", padrao=0.3), tam=52)],
             sfx=[{"t": T.p("abrir", padrao=0.75), "texto": "BLINDADO!", "x": 1440, "y": 320, "tam": 100}])


def c_pegar(T):
    tp_ = T.p("pegar", padrao=0.55)
    return S("caatinga", T, camera=cam(1.15, 1.2, 960, 720),
             objetos=[B("tatu", 960, 900, 3.0, olha=1, bola=1.0, x0=960, x1=980, y0=900, y1=-260, t_ini=tp_, t_fim=tp_ + 1.3),
                      R("CONTRA GENTE, NÃO FUNCIONA", 960, 160, T.p("gente", padrao=0.3), tam=50, cor=VERMELHO, cor_txt="#ffffff")],
             sfx=[{"t": tp_ + 0.1, "texto": "OPA!", "x": 1300, "y": 420, "tam": 110}])


def c_extinto_tatu(T):
    return S("caatinga", T, camera=cam(1.0, 1.06), escurece=(0.0, 1.5, 0.3),
             objetos=[R("CAÇA", 560, 300, T.p("caça", padrao=0.2), tam=56, cor=VERMELHO, cor_txt="#ffffff"),
                      R("DESTRUIÇÃO DA CAATINGA", 1300, 300, T.p("destruição", padrao=0.35), tam=50, cor=VERMELHO, cor_txt="#ffffff"),
                      B("tatu", 960, 900, 2.0, olha=1, ate=T.p("sumiu", padrao=0.6)),
                      CARIMBO("EXTINTO", T.p("extinto", padrao=0.85), 960, 620, tam=130)])


def c_reapareceu(T):
    tr = T.p("reapareceu", padrao=0.55)
    return S("caatinga", T, camera=cam(1.1, 1.18, 1000, 700), flash=[tr],
             objetos=[R("1988", 960, 160, T.p("1988", padrao=0.3), tam=70), B("tatu", 1080, 900, 2.6, olha=-1, entra="pop", t=tr)])


def c_biologa(T):
    return S("caatinga", T, camera=cam(1.22, 1.27, 960, 610), atores=[
        P("bia", "biologa", 780, 1.35, olha=1, falas=fala(T, "biologa"), acoes=[A(0, "comemorar", exp="feliz")])],
        objetos=[B("tatu", 1380, 940, 1.8, olha=-1, x0=1650, x1=1380, t_ini=0.0, t_fim=1.2, acao="andar")],
        emotes=[{"t": 0.1, "ator": "bia", "tipo": "!"}])


def c_mascote(T):
    tm = T.p("mascote", padrao=0.5)
    return S("estadio", T, camera=cam(1.0, 1.08, 960, 600),
             objetos=[B("tatu", 960, 840, 2.8, olha=1), {"tipo": "confete", "t": tm, "n": 160},
                      R("2012", 960, 140, T.p("2012", padrao=0.2), tam=64),
                      R("MASCOTE DA COPA DE 2014", 960, 240, tm, tam=52, cor="#ffffff")])


def c_torcedor(T):
    return S("estadio", T, camera=cam(1.22, 1.27, 980, 600), atores=[
        P("tor", "torcedor", 800, 1.35, olha=1, falas=fala(T, "torcedor"), acoes=[A(0, "comemorar", exp="feliz")],
          visual={"estilo": "romano", "chapeu": "bone", "cor_chapeu": "#1f8a3a"})],
        objetos=[B("tatu", 1280, 940, 1.7, olha=-1), {"tipo": "confete", "t": 0.0, "n": 120}])


def c_famoso(T):
    return S("estadio", T, camera=cam(1.0, 1.06), objetos=[B("tatu", 960, 840, 2.4, olha=1), {"tipo": "confete", "t": 0.0, "n": 140},
                                                            R("FAMOSO NO MUNDO INTEIRO", 960, 200, 0.2, tam=52)])


def c_ameacado(T):
    return S("caatinga", T, camera=cam(1.1, 1.16, 960, 720),
             objetos=[B("tatu", 960, 900, 2.4, olha=1), R("O BICHO DE VERDADE", 960, 160, 0.1, tam=48, cor="#ffffff"),
                      R("AMEAÇADO DE EXTINÇÃO", 960, 250, T.p("ameaçado", padrao=0.5), tam=54, cor=VERMELHO, cor_txt="#ffffff")])


def c_fantasia(T):
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[R("A FANTASIA: FAMOSA", 520, 380, 0.1, tam=54, cor=VERDE, cor_txt="#ffffff"),
                      R("O DONO: AMEAÇADO", 1400, 380, T.p("dono", padrao=0.6), tam=54, cor=VERMELHO, cor_txt="#ffffff"),
                      B("tatu", 1400, 820, 2.2, olha=-1)])


def c_75(T):
    t7 = T.p("75", padrao=0.7)
    return S("drama", T, fundo_p={"c1": "#0e1a2a", "c2": "#3a6aa0"}, camera=cam(1.0, 1.06), flash=[t7],
             objetos=[TXT("O PRÓXIMO SUMIU POR...", 960, 220, 0.1, 70, "#ffffff"), CONT(0, 75, max(0.1, t7 - 0.8), 0.8, y=500, tam=320),
                      TXT("ANOS", 960, 730, t7, 110)])


# ====================================================================== Nº 2 ROLINHA-DO-PLANALTO
def c_n2(T):
    return S("cerrado", T, camera=cam(1.12, 1.2, 1150, 720), objetos=[B("rolinha", 1300, 900, 2.7, olha=-1)])


def c_rolinha_detalhes(T):
    return S("cerrado", T, camera=cam(1.0, 1.04),
             objetos=[B("rolinha", 720, 920, 4.4, olha=1),
                      R("POMBINHA DO CERRADO", 1420, 300, 0.1, tam=48, cor="#ffffff"),
                      R("COR DE CANELA", 1420, 420, T.p("canela", padrao=0.35), tam=52),
                      R("MANCHAS AZUIS NAS ASAS", 1420, 540, T.p("manchas", padrao=0.6), tam=50, cor=AZUL, cor_txt="#ffffff")])


def c_olhos_azuis(T):
    return S("cerrado", T, camera=cam(2.4, 2.6, 905, 690),
             objetos=[B("rolinha", 720, 920, 4.4, olha=1), {"tipo": "brilho", "x": 905, "y": 690, "raio": 120, "alfa": 0.3, "cor": "#bfe6ff"},
                      R("OLHOS AZUIS", 960, 180, T.p("azuis", 2, padrao=0.45), tam=60, cor=AZUL, cor_txt="#ffffff")])


def c_1941(T):
    return S("cerrado", T, camera=cam(1.0, 1.05),
             objetos=[B("rolinha", 900, 900, 2.4, olha=1, x0=900, x1=2200, t_ini=0.8, t_fim=T.dur + 0.6, acao="andar"),
                      R("ÚLTIMO REGISTRO: 1941", 960, 200, T.p("1941", padrao=0.4), tam=60)])


def c_nada(T):
    return S("cerrado", T, camera=cam(1.0, 1.04), objetos=[TXT("NADA.", 960, 420, 0.15, 120)], escurece=(0.0, 0.6, 0.25))


def c_museu_rolinha(T):
    return S("museu", T, camera=cam(1.05, 1.12, 960, 620),
             objetos=[PEDESTAL(960, 760, 1.3, "1941"), B("rolinha", 960, 760, 2.4, olha=1, cores=CINZA_ROLINHA, sem_piscar=True),
                      REDOMA(960, 760, 1.6), R("EMPALHADA", 1450, 330, T.p("empalhada", padrao=0.6), tam=54)])


def c_poss_extinta(T):
    return S("museu", T, camera=cam(1.25, 1.3, 960, 640),
             objetos=[PEDESTAL(960, 760, 1.3, "1941"), B("rolinha", 960, 760, 2.4, olha=1, cores=CINZA_ROLINHA, sem_piscar=True),
                      REDOMA(960, 760, 1.6), CARIMBO("POSSIVELMENTE EXTINTA", T.p("possivelmente", padrao=0.5), 960, 420, tam=84)])


def c_botumirim(T):
    return S("info", T, camera=zoom_pino("Botumirim", 2.0, 0.3, 1.4),
             objetos=[MAPA([PIN["Botumirim"]], t0=0.2), R("JUNHO DE 2015", 960, 130, T.p("junho", padrao=0.1), tam=56),
                      R("NORTE DE MINAS GERAIS", 960, 225, T.p("norte", padrao=0.6), tam=50, cor="#ffffff")])


def c_atalho(T):
    return S("cerrado", T, camera=cam(1.0, 1.05, 960, 560), atores=[
        P("orn", "ornitologo", 2000, 1.05, olha=-1, segura="binoculo", acoes=[A(0, "andar", para=1000, ate=T.dur - 0.2)])],
        objetos=[{"tipo": "placa_fixa", "x": 520, "y": 740, "escala": 0.8, "w": 420, "h": 150, "alt": 220, "tam": 54, "texto": "ATALHO",
                  "cor": "#7a5236"},
                 R("PRA ECONOMIZAR TEMPO", 960, 150, T.p("economizar", padrao=0.6), tam=48)])


def c_canto(T):
    tc = T.p("canto", padrao=0.3)
    tg = T.p("gravou", padrao=0.8)
    return S("cerrado", T, camera=cam(1.1, 1.16, 900, 620), atores=[
        P("orn", "ornitologo", 1000, 1.1, olha=-1, segura="gravador", acoes=[A(0, "parado"), A(tc + 0.2, "surpreso"), A(tg, "apontar")])],
        objetos=[{"tipo": "notas", "x": 380, "y": 640, "t": tc}],
        emotes=[{"t": tc + 0.25, "ator": "orn", "tipo": "?"}])


def c_orni_fala(T):
    return S("cerrado", T, camera=close(980, 1.35, 1.8), atores=[
        P("orn", "ornitologo", 980, 1.35, olha=-1, segura="gravador", falas=fala(T, "ornitologo"), acoes=[A(0, "duvida", exp="duvida")])],
        objetos=[{"tipo": "notas", "x": 640, "y": 560, "t": 0.0}])


def c_dia_seguinte(T):
    return S("cerrado", T, camera=cam(1.0, 1.05), atores=[
        P("orn", "ornitologo", 1320, 1.1, olha=-1, segura="gravador", acoes=[A(0, "apontar", exp="determinado")])],
        objetos=[R("NO DIA SEGUINTE", 960, 140, 0.1, tam=54), {"tipo": "notas", "x": 1120, "y": 600, "t": T.p("tocou", padrao=0.5)}])


def c_apareceu(T):
    return S("cerrado", T, camera=cam(1.05, 1.1, 960, 600), flash=[0.15], atores=[
        P("orn", "ornitologo", 1320, 1.1, olha=-1, segura="gravador", acoes=[A(0, "apontar"), A(0.5, "chocado")])],
        objetos=[B("rolinha", 700, 920, 2.0, olha=1, x0=-200, x1=700, t_ini=0.1, t_fim=1.5, acao="andar")],
        emotes=[{"t": 0.5, "ator": "orn", "tipo": "!"}])


def c_desde_1941(T):
    return S("cerrado", T, camera=cam(1.5, 1.6, 860, 760),
             objetos=[B("rolinha", 860, 900, 3.0, olha=1), R("NINGUÉM VIA DESDE 1941", 960, 160, T.p("1941", padrao=0.5), tam=56)])


def c_segredo(T):
    return S("gabinete", T, camera=cam(1.05, 1.1, 960, 580), atores=[
        P("orn", "ornitologo", 760, 1.2, olha=1, acoes=[A(0, "pensar", exp="determinado")])],
        objetos=[{"tipo": "mesa", "x": 1300, "y": 780, "escala": 1.0},
                 CARIMBO("SEGREDO", T.p("segredo", padrao=0.25), 1350, 380, cor=VERMELHO, tam=110),
                 R("POR QUASE UM ANO", 900, 150, T.p("ano", padrao=0.4), tam=50)])


def c_doze(T):
    td = T.p("doze", padrao=0.6)
    objs = []
    for k in range(12):
        x = 260 + (k % 6) * 280 + (70 if k >= 6 else 0)
        y = 820 if k < 6 else 990
        objs.append(B("rolinha", x, y, 1.5, olha=1 if k % 2 else -1, entra="pop", t=max(0.05, td - 0.9) + 0.08 * k))
    objs.append(R("SÓ 12 AVES", 960, 180, td, tam=64))
    return S("cerrado", T, camera=cam(1.0, 1.04), objetos=objs)


def c_reserva(T):
    objs = [B("rolinha", x, y, 1.6, olha=f) for x, y, f in ((620, 900, 1), (900, 960, -1), (1180, 910, 1), (1460, 970, -1))]
    objs += [{"tipo": "placa_fixa", "x": 400, "y": 700, "escala": 0.9, "w": 560, "h": 200, "alt": 210, "tam": 40,
              "texto": "RESERVA E\nPARQUE ESTADUAL"},
             R("HOJE", 960, 150, 0.1, tam=56)]
    return S("cerrado", T, camera=cam(1.0, 1.05), objetos=objs)


def c_moral(T):
    return S("cerrado", T, camera=cam(1.08, 1.12, 960, 580), atores=[
        P("orn", "ornitologo", 860, 1.15, olha=1, segura="gravador", acoes=[A(0, "comemorar", exp="feliz")])],
        objetos=[B("rolinha", 1320, 930, 1.8, olha=-1), R("MORAL DA HISTÓRIA:", 960, 140, 0.1, tam=50, cor="#ffffff"),
                 R("VIVA O ATALHO!", 960, 235, T.p("atalho", padrao=0.4), tam=60)])


def c_tres_seculos(T):
    return S("drama", T, fundo_p={"c1": "#1a0e06", "c2": "#c27a2a"}, camera=cam(1.0, 1.06),
             objetos=[TXT("Nº 1", 960, 360, 0.05, 200, AMARELO),
                      R("ESPEROU MAIS DE 3 SÉCULOS", 960, 640, T.p("três", padrao=0.6), tam=56, cor="#ffffff")])


# ====================================================================== Nº 1 MACACO-PREGO-GALEGO
def c_n1(T):
    return S("gabinete", T, fundo_p={"europa": True}, tom="quente", camera=cam(1.05, 1.15, 960, 560),
             objetos=[LIVRO(960, 560, 1.1), R("1648", 960, 140, T.p("1648", padrao=0.6), tam=70)])


def c_livrao(T):
    return S("gabinete", T, fundo_p={"europa": True}, tom="quente", camera=cam(1.0, 1.06, 960, 560),
             objetos=[LIVRO(960, 610, 0.92, desenho_t=(0.4, 2.0)), R("UM LIVRÃO NA EUROPA", 960, 110, 0.2, tam=50),
                      R("SOBRE A NATUREZA DO BRASIL", 960, 195, T.p("natureza", padrao=0.5), tam=50, cor="#ffffff")])


def c_marcgrave(T):
    return S("gabinete", T, camera=cam(1.0, 1.06, 960, 560), atores=[
        P("marc", "marcgrave", 1900, 1.2, olha=-1, segura="caderno", acoes=[A(0, "andar", para=1080, ate=2.2), A(2.2, "parado", exp="sereno")])],
        objetos=[R("NATURALISTA ALEMÃO", 700, 220, 0.2, tam=48, cor="#ffffff"),
                 R("GEORG MARCGRAVE", 700, 320, T.p("georg", padrao=0.5), tam=60)])


def c_nordeste_holandes(T):
    return S("canavial", T, camera=cam(1.0, 1.05, 960, 540), atores=[
        P("marc", "marcgrave", 300, 1.1, olha=1, segura="caderno", acoes=[A(0, "andar", para=1100, ate=T.dur - 0.3)])],
        objetos=[R("NORDESTE", 960, 130, 0.15, tam=56), R("NA ÉPOCA DO BRASIL HOLANDÊS", 960, 220, T.p("holandeses", padrao=0.6), tam=46,
                                                        cor="#ffffff")])


def c_marc_fala(T):
    ta = T.p("anotado", padrao=0.6)
    return S("mata", T, camera=cam(1.15, 1.2, 1000, 600), atores=[
        P("marc", "marcgrave", 700, 1.3, olha=1, segura="caderno", falas=fala(T, "marcgrave"),
          acoes=[A(0, "falar", exp="surpreso"), A(ta, "ler", exp="feliz")])],
        objetos=[GALHO(1380, 600, 380), B("galego", 1380, 592, 1.8, olha=-1, acao="fruta"),
                 R("CAITAIA", 1380, 250, T.p("caitaia", padrao=0.85), tam=60)])


def c_schreber(T):
    return S("gabinete", T, fundo_p={"europa": True}, camera=cam(1.05, 1.1, 960, 580), atores=[
        P("sch", "schreber", 760, 1.2, olha=1, segura="pena", acoes=[A(0, "falar", exp="sereno")])],
        objetos=[{"tipo": "mesa", "x": 1300, "y": 780, "escala": 1.0}, R("1774", 960, 130, T.p("1774", padrao=0.1), tam=64),
                 R("O NATURALISTA SCHREBER", 960, 230, T.p("schreber", padrao=0.5), tam=48, cor="#ffffff")])


def c_simia(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[TXT("Simia flavia", 960, 430, 0.05, 120, "#ffffff", italico=True),
                      R("= MACACO AMARELO", 960, 620, T.p("amarelo", padrao=0.6), tam=56)])


def c_sem_exemplar(T):
    return S("museu", T, camera=cam(1.05, 1.12, 960, 620),
             objetos=[PEDESTAL(960, 760, 1.3, "?"), REDOMA(960, 760, 1.6), EMO("?", 960, 520, 0.4, 1.4),
                      R("NENHUM EXEMPLAR GUARDADO", 960, 150, T.p("exemplar", padrao=0.6), tam=50)])


def c_na_natureza(T):
    return S("mata", T, camera=cam(1.0, 1.06),
             objetos=[GALHO(960, 620, 440), B("galego", 960, 612, 2.3, olha=1, acao="fruta"),
                      R("NA NATUREZA, ELE CONTINUOU", 960, 170, T.p("natureza", padrao=0.4), tam=54, cor=VERDE, cor_txt="#ffffff")])


def c_sumiu_ciencia(T):
    return S("gabinete", T, fundo_p={"europa": True}, camera=cam(1.05, 1.12, 960, 560),
             objetos=[LIVRO(960, 560, 1.1), CARIMBO("SUMIU DA CIÊNCIA", 0.25, 960, 600, tam=100)])


def c_impossivel(T):
    return S("gabinete", T, fundo_p={"europa": True}, camera=cam(1.05, 1.1, 960, 580), atores=[
        P("e1", "biologo2", 600, 1.15, olha=1, segura="lupa", acoes=[A(0, "pensar", exp="duvida")]),
        P("e2", "pesquisadora2", 1350, 1.15, olha=-1, segura="livro", acoes=[A(0, "ler", exp="preocupado")])],
        objetos=[CARIMBO("IMPOSSÍVEL SABER", T.p("impossível", padrao=0.6), 960, 300, tam=100)],
        emotes=[{"t": 0.4, "ator": "e1", "tipo": "?"}, {"t": 0.8, "ator": "e2", "tipo": "suor"}])


def c_anos2000(T):
    t2 = T.p("2000", padrao=0.6)
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[TXT("TRÊS SÉCULOS E MEIO DEPOIS", 960, 220, 0.05, 72, AMARELO),
                      CONT(1648, 2000, 0.3, max(0.8, t2 - 0.4), y=480, tam=260, cor="#ffffff"),
                      R("ANOS 2000", 960, 720, t2, tam=60)])


def c_triagem(T):
    return S("triagem", T, camera=cam(1.0, 1.05, 960, 560), atores=[
        P("tec", "tecnico", 560, 1.15, olha=1, segura="caderno", acoes=[A(0, "ler", exp="sereno")])],
        objetos=[B("galego", 1220, 900, 1.5, olha=-1, cores=PREGO), B("galego", 1440, 900, 1.5, olha=-1, acao="fruta"),
                 {"tipo": "jaula", "x": 1330, "y": 920, "w": 560, "h": 380, "frente": True},
                 R("MACACOS RESGATADOS DO TRÁFICO", 960, 140, T.p("resgatados", padrao=0.4), tam=48)])


def c_pelagem(T):
    return S("triagem", T, camera=cam(1.9, 2.0, 1440, 760), atores=[
        P("tec", "tecnico", 560, 1.15, olha=1, segura="caderno", acoes=[A(0, "surpreso")])],
        objetos=[B("galego", 1220, 900, 1.5, olha=-1, cores=PREGO), B("galego", 1440, 900, 1.5, olha=-1, acao="fruta"),
                 {"tipo": "jaula", "x": 1330, "y": 920, "w": 560, "h": 380, "frente": True},
                 {"tipo": "brilho", "x": 1440, "y": 800, "raio": 160, "alfa": 0.3},
                 R("PELAGEM DOURADA", 960, 160, T.p("dourada", padrao=0.5), tam=60)])


def c_mesma_regiao(T):
    return S("info", T, camera=zoom_pino("Nordeste", 2.0, 0.2, 1.3),
             objetos=[MAPA([PIN["Nordeste"]], t0=0.1), R("SEMPRE DA MESMA REGIÃO", 960, 150, T.p("mesma", padrao=0.5), tam=52)])


def c_2006(T):
    tc = T.p("confusão", padrao=0.45)
    return S("drama", T, fundo_p={"c1": "#2a0a2a", "c2": "#d14a8a"}, camera=cam(1.0, 1.08), tremores=[{"t": tc, "dur": 0.4, "amp": 12}],
             objetos=[TXT("2006", 960, 360, 0.05, 200, AMARELO), R("CONFUSÃO DIGNA DE NOVELA", 960, 640, tc, tam=60, cor="#ffffff")])


def c_equipe1(T):
    return S("escritorio", T, camera=cam(1.0, 1.05, 960, 560), atores=[
        P("ca", "cientista_a", 820, 1.15, olha=1, acoes=[A(0, "apontar", exp="feliz")]),
        P("p2", "pesquisadora2", 520, 1.1, olha=1, segura="caderno", acoes=[A(0, "ler", exp="feliz")])],
        objetos=[PEDESTAL(1400, 760, 1.2), B("galego", 1400, 760, 1.6, olha=-1),
                 R("EQUIPE 1", 400, 180, 0.15, tam=56, cor=AZUL, cor_txt="#ffffff"),
                 R("NOME NOVO E TUDO", 1400, 300, T.p("nome", padrao=0.6), tam=50)])


def c_cient_a(T):
    return S("escritorio", T, camera=cam(1.25, 1.3, 980, 600), atores=[
        P("ca", "cientista_a", 820, 1.35, olha=1, falas=fala(T, "cientista_a"), acoes=[A(0, "comemorar", exp="feliz")])],
        objetos=[PEDESTAL(1400, 760, 1.2), B("galego", 1400, 760, 1.6, olha=-1)],
        emotes=[{"t": 0.1, "ator": "ca", "tipo": "brilho"}])


def c_equipe2(T):
    return S("gabinete", T, camera=cam(1.0, 1.05, 960, 560), atores=[
        P("cb", "cientista_b", 560, 1.15, olha=1, segura="lupa", acoes=[A(0, "pensar", exp="duvida")])],
        objetos=[LIVRO(1250, 520, 0.72), R("EQUIPE 2", 400, 180, 0.15, tam=56, cor=LARANJA, cor_txt="#ffffff"),
                 R("O VELHO LIVRO DE 1648", 1250, 790, T.p("livro", padrao=0.5), tam=46)])


def c_bateu(T):
    return S("gabinete", T, camera=cam(1.0, 1.06), flash=[0.15],
             objetos=[LIVRO(700, 540, 0.8), PEDESTAL(1500, 760, 1.2), B("galego", 1500, 760, 2.0, olha=-1),
                      CARIMBO("BATEU!", 0.15, 1100, 300, cor=VERDE, tam=130)])


def c_cient_b(T):
    return S("gabinete", T, camera=close(960, 1.35, 1.8), atores=[
        P("cb", "cientista_b", 960, 1.35, olha=1, segura="livro", falas=fala(T, "cientista_b"), acoes=[A(0, "apontar", exp="sarcastico")])],
        emotes=[{"t": 0.15, "ator": "cb", "tipo": "!"}])


def c_nome_antigo(T):
    td = T.p("descartado", padrao=0.6)
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=[TXT("VALE O NOME MAIS ANTIGO", 960, 200, T.p("vale", padrao=0.2), 70, AMARELO),
                      R("1774: Simia flavia", 560, 470, T.p("antigo", padrao=0.3), tam=54, cor=VERDE, cor_txt="#ffffff"),
                      R("2006: NOME NOVO", 1360, 470, T.p("novo", padrao=0.45), tam=54, cor=VERMELHO, cor_txt="#ffffff"),
                      CARIMBO("DESCARTADO", td, 1360, 520, tam=86),
                      R("FICOU O DE 1774", 560, 640, T.p("1774", padrao=0.8), tam=48)])


def c_sapajus(T):
    return S("mata", T, camera=cam(1.0, 1.06),
             objetos=[GALHO(960, 770, 460), B("galego", 960, 762, 2.4, olha=1, acao="fruta"),
                      TXT("Sapajus flavius", 960, 190, T.p("sapajus", padrao=0.3), 100, "#ffffff", italico=True),
                      R("MACACO-PREGO-GALEGO", 960, 320, T.p("macaco", padrao=0.7), tam=56)])


def c_358b(T):
    t3 = T.p("358", padrao=0.3)
    return S("drama", T, fundo_p={"c1": "#0d2416", "c2": "#d99a32"}, camera=cam(1.0, 1.06), flash=[t3],
             objetos=[CONT(0, 358, max(0.05, t3 - 0.6), 0.6, y=430, tam=330), TXT("ANOS", 960, 660, t3, 120),
                      R("ENTRE O LIVRO E A CONFIRMAÇÃO", 960, 820, T.p("livro", padrao=0.6), tam=50)])


def c_canavial(T):
    return S("canavial", T, camera=cam(1.05, 1.12, 960, 520),
             objetos=[GALHO(960, 470, 320), B("galego", 960, 462, 1.6, olha=1, acao="fruta"),
                      R("PEDAÇOS DE MATA ATLÂNTICA", 960, 130, T.p("pedaços", padrao=0.35), tam=50),
                      R("CERCADOS POR CANAVIAIS", 960, 800, T.p("canaviais", padrao=0.65), tam=50, cor="#ffffff")])


def c_perigo(T):
    return S("mata", T, camera=cam(1.05, 1.1, 960, 600),
             objetos=[GALHO(960, 730, 440), B("galego", 960, 722, 2.4, olha=1),
                      CARIMBO("CRITICAMENTE EM PERIGO", T.p("criticamente", padrao=0.3), 960, 250, tam=88)])


def c_sumir_novo(T):
    ts = T.p("sumir", padrao=0.7)
    return S("mata", T, camera=cam(1.1, 1.16, 960, 620), escurece=(ts, T.dur, 0.45),
             objetos=[GALHO(960, 730, 440), B("galego", 960, 722, 2.4, olha=1, ate=ts + 0.3)])


# ====================================================================== FINAL: O RATO-CANDANGO
def c_obra(T):
    return S("obra", T, camera=cam(1.0, 1.06, 960, 560), atores=[
        P("cd1", "candango", 1280, 1.05, olha=-1, acoes=[A(0, "apontar", exp="determinado")]),
        P("cd2", "tecnico", 760, 1.05, olha=1, segura="caderno", acoes=[A(0, "ler", exp="sereno")])],
        objetos=[R("1960", 960, 130, T.p("1960", padrao=0.5), tam=70),
                 R("BRASÍLIA EM CONSTRUÇÃO", 960, 230, T.p("brasília", padrao=0.65), tam=50, cor="#ffffff")])


def c_escavacao(T):
    return S("obra", T, camera=cam(1.05, 1.1, 960, 600), atores=[
        P("cd1", "candango", 820, 1.15, olha=1, acoes=[A(0, "apontar", exp="surpreso")])],
        objetos=[R("ONDE HOJE FICA O ZOOLÓGICO DE BRASÍLIA", 960, 140, T.p("zoológico", padrao=0.5), tam=42)])


def c_ratinhos(T):
    return S("obra", T, camera=cam(1.3, 1.36, 1030, 760),
             objetos=[B("rato", 800, 900, 2.6, olha=1, entra="pop", t=0.1), B("rato", 1040, 915, 2.6, olha=-1, entra="pop", t=0.35),
                      B("rato", 1270, 900, 2.6, olha=1, entra="pop", t=0.6),
                      R("RATINHOS ESCUROS", 960, 130, T.p("escuros", padrao=0.4), tam=52),
                      R("RABO CURTO E GROSSO", 960, 225, T.p("rabo", padrao=0.7), tam=52, cor="#ffffff")])


def c_nove(T):
    tn = T.p("nove", padrao=0.5)
    objs = [B("rato", 560 + (k % 3) * 400, 440 + (k // 3) * 190, 2.2, olha=1 if k % 2 else -1, entra="pop", t=max(0.05, tn - 0.5) + 0.07 * k)
            for k in range(9)]
    objs.append(R("COLETARAM 9", 960, 140, tn, tam=60))
    return S("triagem", T, camera=cam(1.0, 1.04), objetos=objs)


def c_juscelinomys(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[R("1965", 960, 180, T.p("1965", padrao=0.15), tam=64),
                      TXT("Juscelinomys candango", 960, 450, T.p("juscelinomys", padrao=0.6), 96, "#ffffff", italico=True),
                      R("DUPLA HOMENAGEM", 960, 620, T.p("dupla", padrao=0.4), tam=50),
                      {"tipo": "brilho", "x": 960, "y": 790, "raio": 230, "alfa": 0.35}, B("rato", 960, 820, 2.4, olha=1)])


def c_presidente(T):
    return S("info", T, camera=cam(1.0, 1.05),
             objetos=[TXT("JUSCELINO", 960, 380, 0.05, 130, AMARELO),
                      R("O PRESIDENTE QUE CONSTRUIU BRASÍLIA", 960, 560, 0.25, tam=50, cor="#ffffff")])


def c_candangos(T):
    return S("obra", T, camera=cam(1.0, 1.05, 960, 560), atores=[
        P("cd1", "candango", 620, 1.05, olha=1, acoes=[A(0, "comemorar", exp="feliz")]),
        P("cd2", "candango", 1000, 1.05, olha=1, acoes=[A(0, "acenar", exp="feliz")],
          visual={"cor": "#c96a3a", "pele": "#d8a074", "barba": None, "cor_chapeu": "#e8e0c8"}),
        P("cd3", "tecnico", 1380, 1.05, olha=-1, acoes=[A(0, "comemorar", exp="feliz")])],
        objetos=[TXT("CANDANGO", 960, 170, 0.05, 110, AMARELO),
                 R("OS TRABALHADORES QUE ERGUERAM A CIDADE", 960, 300, T.p("trabalhadores", padrao=0.4), tam=44, cor="#ffffff")])


def c_candango_fala(T):
    return S("obra", T, camera=cam(1.25, 1.3, 980, 610), atores=[
        P("cd1", "candango", 800, 1.35, olha=1, falas=fala(T, "candango"), acoes=[A(0, "rir", exp="rindo")])],
        objetos=[B("rato", 1250, 955, 1.8, olha=-1, entra="pop", t=0.2)])


def c_procuraram(T):
    return S("cerrado", T, tom="noite", camera=cam(1.0, 1.05), atores=[
        P("bio", "biologo", 250, 1.05, olha=1, segura="lupa", acoes=[A(0, "andar", para=1300, ate=T.dur - 0.4), A(T.dur - 0.4, "duvida")])],
        objetos=[R("NINGUÉM NUNCA MAIS VIU", 960, 140, 0.15, tam=54)],
        emotes=[{"t": T.p("nada", padrao=0.7), "ator": "bio", "tipo": "?"}])


def c_extinto_rato(T):
    return S("museu", T, camera=cam(1.08, 1.14, 960, 620),
             objetos=[PEDESTAL(960, 760, 1.3, "1960"), B("rato", 960, 760, 2.4, olha=1, cores=CINZA_RATO), REDOMA(960, 760, 1.6),
                      CARIMBO("EXTINTO", T.p("extinto", padrao=0.5), 960, 420, tam=130)])


def c_capital(T):
    tn = T.p("ratinho", padrao=0.5)
    return S("obra", T, camera=cam(1.0, 1.05),
             objetos=[R("A CAPITAL FICOU DE PÉ", 960, 160, 0.15, tam=56, cor=VERDE, cor_txt="#ffffff"),
                      B("rato", 960, 830, 2.6, olha=1, ate=T.p("não", padrao=0.85)),
                      R("O RATINHO, NÃO", 960, 260, tn, tam=56, cor=VERMELHO, cor_txt="#ffffff")])


def c_segunda_chance(T):
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=lineup([0.1 + 0.15 * k for k in range(5)], numeros=False) +
             [TXT("UMA SEGUNDA CHANCE", 960, 230, T.p("segunda", padrao=0.5), 96, AMARELO)])


def c_sem_chance(T):
    return S("info", T, camera=cam(1.0, 1.08), escurece=(T.dur - 1.3, T.dur, 0.55),
             objetos=[B("rato", 960, 700, 2.8, olha=1, cores=CINZA_RATO, ate=T.dur - 0.7),
                      R("NÃO TEVE A DELE", 960, 260, T.p("teve", padrao=0.5), tam=56, cor=VERMELHO, cor_txt="#ffffff")])


def c_qual(T):
    ts = [T.p(w, padrao=0.15 + 0.15 * k) for k, w in enumerate(("passarinho", "mico", "tatu", "rolinha", "macaco"))]
    return S("info", T, camera=cam(1.0, 1.04),
             objetos=lineup(ts, numeros=True) + [TXT("QUAL FOI O MAIS ABSURDO?", 960, 200, 0.05, 86, AMARELO),
                                                 R("CONTA NOS COMENTÁRIOS!", 960, 310, T.p("conta", padrao=0.9), tam=56)])


def c_viu(T):
    return S("mata", T, camera=cam(1.05, 1.1, 960, 580), atores=[
        P("b2", "biologo2", 700, 1.15, olha=1, segura="binoculo", acoes=[A(0, "pensar", exp="duvida")])],
        objetos=[GALHO(1400, 600, 400), EMO("?", 1400, 480, 0.3, 1.6),
                 R("JÁ VIU ALGUM? CONTA ONDE!", 960, 150, T.p("conta", padrao=0.4), tam=52)])


def c_inscreve(T):
    return S("info", T, camera=cam(1.0, 1.05), escurece=(T.dur - 1.0, T.dur, 1.0),
             objetos=lineup([0.0] * 5, numeros=False) + [TXT("SE INSCREVE NO INFINITO_X", 960, 210, 0.05, 86, AMARELO),
                                                         R("HISTÓRIAS QUE PARECEM MENTIRA, MAS NÃO SÃO", 960, 320,
                                                           T.p("histórias", padrao=0.4), tam=44, cor="#ffffff")])


# ====================================================================== mapa bloco -> cenas
PLANOS = [
    ([0], [(c_desenhar, {}, None), (c_livro_publica, {}, "publicar"), (c_358, {}, "358")]),
    ([1], [(c_aqui_brasil, {}, None), (c_debaixo_nariz, {}, "único")]),
    ([2], [(c_verdade, {}, None)]),
    ([3], [(c_cinco, {}, None), (c_endereco, {}, "endereço"), (c_sem_lenda, {}, "nada"), (c_ranking, {}, "gente"),
           (c_fica_final, {}, "macaco")]),
    ([4], [(c_n5, {}, None)]),
    ([5], [(c_ceara, {}, None), (c_nascente, {}, "água")]),
    ([6], [(c_biologos_chegam, {}, None), (c_viram, {}, "viram"), (c_nenhum_livro, {}, "aparecia")]),
    ([7], [(c_detalhes_soldadinho, {}, None), (c_bio_fala, {}, "isso")]),
    ([8], [(c_especie_nova, {}, None), (c_so_ceara, {}, "única")]),
    ([9], [(c_colado, {}, None), (c_refugio, {}, "2019")]),
    ([10], [(c_seculo20, {}, None), (c_poucas_horas, {}, "próximo")]),
    ([11], [(c_n4, {}, None)]),
    ([12], [(c_superagui, {}, None), (c_vila, {}, "praia")]),
    ([13], [(c_caicara_fala, {}, None)]),
    ([14], [(c_pesquisadoras, {}, None), (c_caissara, {}, "nome")]),
    ([15], [(c_1990, {}, None), (c_bate_volta, {}, "descobrir")]),
    ([16], [(c_mico_detalhes, {}, None), (c_400, {}, "raríssimo")]),
    ([17], [(c_dois_novos, {}, None), (c_dados_mortos, {}, "agora")]),
    ([18], [(c_n3, {}, None)]),
    ([19], [(c_bola, {}, None), (c_armadura, {}, "carapaça")]),
    ([20], [(c_pegar, {}, None)]),
    ([21], [(c_extinto_tatu, {}, None)]),
    ([22], [(c_reapareceu, {}, None)]),
    ([23], [(c_biologa, {}, None)]),
    ([24], [(c_mascote, {}, None)]),
    ([25], [(c_torcedor, {}, None)]),
    ([26], [(c_famoso, {}, None), (c_ameacado, {}, "bicho"), (c_fantasia, {}, "fantasia")]),
    ([27], [(c_75, {}, None)]),
    ([28], [(c_n2, {}, None)]),
    ([29], [(c_rolinha_detalhes, {}, None), (c_olhos_azuis, {}, "olhos")]),
    ([30], [(c_1941, {}, None), (c_nada, {}, "nada"), (c_museu_rolinha, {}, "passou")]),
    ([31], [(c_poss_extinta, {}, None)]),
    ([32], [(c_botumirim, {}, None), (c_atalho, {}, "pegou")]),
    ([33], [(c_canto, {}, None)]),
    ([34], [(c_orni_fala, {}, None)]),
    ([35], [(c_dia_seguinte, {}, None), (c_apareceu, {}, "apareceu"), (c_desde_1941, {}, "ninguém")]),
    ([36], [(c_segredo, {}, None), (c_doze, {}, "começo"), (c_reserva, {}, "hoje")]),
    ([37], [(c_moral, {}, None), (c_tres_seculos, {}, "número")]),
    ([38], [(c_n1, {}, None)]),
    ([39], [(c_livrao, {}, None), (c_marcgrave, {}, "naturalista"), (c_nordeste_holandes, {}, "nordeste")]),
    ([40], [(c_marc_fala, {}, None)]),
    ([41], [(c_schreber, {}, None), (c_simia, {}, "simia"), (c_sem_exemplar, {}, "ninguém")]),
    ([42], [(c_na_natureza, {}, None), (c_sumiu_ciencia, {}, "ciência"), (c_impossivel, {}, "especialistas")]),
    ([43], [(c_anos2000, {}, None), (c_triagem, {}, "técnicos"), (c_pelagem, {}, "estranha"), (c_mesma_regiao, {}, "vinham")]),
    ([44], [(c_2006, {}, None), (c_equipe1, {}, "equipe")]),
    ([45], [(c_cient_a, {}, None)]),
    ([46], [(c_equipe2, {}, None), (c_bateu, {}, "bateu")]),
    ([47], [(c_cient_b, {}, None)]),
    ([48], [(c_nome_antigo, {}, None), (c_sapajus, {}, "hoje")]),
    ([49], [(c_358b, {}, None), (c_canavial, {}, "estava")]),
    ([50], [(c_perigo, {}, None), (c_sumir_novo, {}, "reencontrado")]),
    ([51], [(c_obra, {}, None)]),
    ([52], [(c_escavacao, {}, None), (c_ratinhos, {}, "apareceram"), (c_nove, {}, "coletaram")]),
    ([53], [(c_juscelinomys, {}, None), (c_presidente, {}, "presidente"), (c_candangos, {}, "trabalhadores")]),
    ([54], [(c_candango_fala, {}, None)]),
    ([55], [(c_procuraram, {}, None), (c_extinto_rato, {}, "hoje"), (c_capital, {}, "capital")]),
    ([56], [(c_segunda_chance, {}, None), (c_sem_chance, {}, "rato")]),
    ([57], [(c_qual, {}, None)]),
    ([58], [(c_viu, {}, None)]),
    ([59], [(c_inscreve, {}, None)]),
]

CAPITULOS = {"soldadinho": ("NÚMERO 5", "Soldadinho-do-araripe"), "mico": ("NÚMERO 4", "Mico-leão-de-cara-preta"),
             "tatu": ("NÚMERO 3", "Tatu-bola"), "rolinha": ("NÚMERO 2", "Rolinha-do-planalto"),
             "galego": ("NÚMERO 1", "O macaco de 1648"), "final": ("E TEM MAIS UM", "O rato que não voltou")}
