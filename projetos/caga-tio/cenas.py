"""Cenas animadas (bonecos palito) do video 2: Caga Tio + Caganer.
Junta a direcao de animacao a cada bloco dos roteiros de narracao e grava os *_render.json.
Tempos: numero (segundos desde o inicio da cena) ou "@palavra[#n][+atraso]" (hora em que a palavra e falada)."""
import copy
import json
import sys

# ------------------------------------------------------------------ elenco
MENINA = dict(acessorio="laco", cor="#e63946", escala=0.92)
MENINO = dict(acessorio="gorro", cor="#2a9d8f", escala=0.84)
PAI = dict(acessorios=["bigode"], cor="#264653", escala=1.08)
MAE = dict(acessorio="cabelo", cor="#9b5de5", escala=1.0)
NOEL = dict(acessorio="gorro", acessorios=["barba"], cor="#d62828", escala=1.1)
CATALAO = dict(acessorio="barretina", cor="#e63946", escala=1.05)
PREFEITO = dict(acessorios=["gravata", "bigode"], cor="#343a40", escala=1.08)
ESTUDIOSO = dict(acessorios=["oculos", "bigode"], cor="#6c757d", escala=1.0)
ANTIGO = dict(acessorios=["tunica"], cor="#8d6e63", cor2="#a1887f")
PASTOR = dict(acessorios=["tunica"], cor="#8d6e63", cor2="#bc8a5f", segura="cajado")


def rei(cor, cor2):
    return dict(acessorios=["coroa", "tunica"], cor=cor, cor2=cor2)


def P(id, x, base=None, acoes=(), **kw):
    """pessoa"""
    d = {"id": id, "tipo": "pessoa", "x": x, "chao": 930, "olha": 1}
    d.update(copy.deepcopy(base or {}))
    d.update(kw)
    d["acoes"] = list(acoes)
    return d


def TIO(x=1150, id="tio", acoes=(), **kw):
    d = {"id": id, "tipo": "tio", "x": x, "chao": 930, "escala": 1.05, "olha": -1}
    d.update(kw)
    d["acoes"] = list(acoes)
    return d


def CAG(id, x, **kw):
    d = {"id": id, "tipo": "caganer", "x": x, "chao": 930, "escala": 0.9, "olha": 1}
    d.update(kw)
    return d


def A(t, acao, ate=None, **kw):
    d = {"t": t, "acao": acao}
    if ate is not None:
        d["ate"] = ate
    d.update(kw)
    return d


def O(tipo, t, x, chao=930, **kw):
    d = {"tipo": tipo, "t": t, "x": x, "chao": chao}
    d.update(kw)
    return d


def B(t, de, texto, ate=None):
    d = {"t": t, "de": de, "texto": texto}
    if ate is not None:
        d["ate"] = ate
    return d


def CAM(zoom=1.35, zoom_fim=None, cx=960, cy=700, movs=(), **kw):
    d = {"zoom": zoom, "zoom_fim": zoom_fim if zoom_fim is not None else round(zoom * 1.05, 3), "cx": cx, "cy": cy}
    if movs:
        d["movs"] = list(movs)
    d.update(kw)
    return d


def MOV(t, dur=1.0, **kw):
    d = {"t": t, "dur": dur}
    d.update(kw)
    return d


def CENA(fundo, atores=(), objetos=(), baloes=(), notas=(), camera=None, **kw):
    d = {"fundo": fundo, "atores": list(atores), "objetos": list(objetos), "baloes": list(baloes),
         "notas": list(notas), "camera": camera or CAM()}
    d.update(kw)
    return d


def CONT(acoes=None, objetos=(), baloes=(), notas=(), novos=(), estado=None, movs=(), fim=None):
    d = {"continua": True, "acoes": acoes or {}, "objetos": list(objetos), "baloes": list(baloes), "notas": list(notas),
         "novos_atores": list(novos), "estado": estado or {}, "movs": list(movs)}
    if fim:
        d["fim_objetos"] = fim
    return d


def FASES(*fases):
    """fases = (inicio, cena); a primeira comeca em 0"""
    out = []
    for ini, c in fases:
        c = dict(c)
        c["t"] = ini
        out.append(c)
    return {"fases": out}


def ROT(t, x, chao, texto, alvo=None, **kw):
    return O("rotulo", t, x, chao, texto=texto, alvo=alvo, **kw)


# ------------------------------------------------------------------ video longo
L = {}

# 0 - Imagina passar o mes de dezembro inteiro dando comida pra um pedaco de pau...
L[0] = {"anim": CENA(
    "sala",
    atores=[
        TIO(1150, cobertor_t="@cobrindo+0.35", dormindo=[["@frio.", "@frio.+3.4"]]),
        P("menina", 380, MENINA, segura="pao", acoes=[
            A(0.15, "andar", "@dezembro+0.4", x1=770),
            A("@comida", "alimentar", "@pau.+0.5"),
            A("@cobrindo", "espalhar", "@cobertorzinho,+0.4"),
            A("@frio.", "piscar", "@frio.+1.2"),
        ]),
    ],
    objetos=[
        O("calendario", "@dezembro", 420, 680, escala=1.1, linha1="DEZ", linha2="MÊS TODO", ate="@pau."),
        ROT("@pau.", 1150, 640, "PEDAÇO DE PAU", alvo=[1120, 790], escala=1.5, ate="@cobrindo"),
        O("zzz", "@frio.", 990, 760, escala=1.4, ate="@frio.+3.4"),
    ],
    camera=CAM(1.35, 1.45, cx=980))}

# 1 - Ai, na vespera de Natal, voce pega um bastao... e desce a lenha nele. Cantando. Ate ele fazer coco. De presente.
L[1] = {"anim": CONT(
    acoes={"menina": [
        A("@pega", "levantar", "@lenha", segura="bastao"),
        A("@lenha", "bater", "@coco.+0.2", alvo="tio"),
        A("@presente.", "comemorar", "@presente.+2.0"),
    ]},
    estado={"tio": {"nervoso": [["@lenha+0.3", "@presente."]]}},
    objetos=[
        O("calendario", "@vespera", 420, 680, escala=1.1, linha1="24", linha2="DEZ", ate="@bastao+0.6"),
        O("coco", "@coco.", 1430, 930, escala=1.6, sai_de="tio", ate="@presente."),
        O("presente", "@presente.", 1430, 930, escala=1.25, cor="#e63946", laco="#ffd166"),
    ],
    notas=[{"t": "@Cantando.", "ate": "@presente.", "de": "menina"}],
    movs=[MOV("@lenha", 0.9, cx=1060, zoom=1.55), MOV("@coco.", 0.8, cx=1150, zoom=1.45)]),
    "destaque": {"texto": "COCÔ DE PRESENTE?!", "cor": "#e63946", "palavra": "presente."}}

# 2 - Parece pesadelo de Natal, mas e tradicao. E das mais queridas. E calma... no presepio, escondido num cantinho...
L[2] = {"anim": FASES(
    (0, CENA("sala",
             atores=[
                 TIO(1180, escala=1.1),
                 P("menino", 640, MENINO, acoes=[A("@pesadelo", "susto", "@tradicao.")]),
                 P("pai", 380, PAI, entra_t="@tradicao.", acoes=[A("@tradicao.", "comemorar", "@calma")]),
                 P("mae", 1450, MAE, olha=-1, entra_t="@tradicao.+0.15", acoes=[A("@tradicao.", "comemorar", "@calma")]),
             ],
             objetos=[
                 O("exclamacao", "@pesadelo", 640, 560, escala=1.2, ate="@tradicao."),
                 O("coracao", "@queridas.", 1180, 690, escala=1.6),
             ],
             camera=CAM(1.3, 1.36, cx=980))),
    ("@presepio,", CENA("cidade_presepio",
                        atores=[CAG("cag", 600, chao=925, escala=0.62)],
                        objetos=[O("exclamacao", "@sujeito", 600, 700, escala=0.9)],
                        camera=CAM(1.7, 1.75, cx=1200, cy=700,
                                   movs=[MOV("@escondido", 1.3, cx=560, cy=790, zoom=2.3)]))))}

# 3 - Bem-vindo ao Natal mais escatologico do planeta. E fica ate o final... briga com a prefeitura.
L[3] = {"anim": CENA(
    "palco",
    atores=[
        P("apres", 760, dict(acessorios=["gravata"], cor="#7b2cbf"), acoes=[
            A(0, "acenar", "@planeta."), A("@fica", "apontar", "@final,+0.6"), A("@briga", "ombros", "@prefeitura.+1.5")]),
        CAG("cag", 1110, escala=0.85, entra_t="@briga"),
        P("pref", 1420, PREFEITO, olha=-1, entra_t="@prefeitura.", segura="placa", placa_texto="PROIBIDO!",
          acoes=[A("@prefeitura.", "protesto")]),
    ],
    objetos=[O("holofote", 0, 760), O("holofote", "@briga", 1260)],
    camera=CAM(1.3, 1.36, cx=1000)),
    "destaque": {"texto": "O NATAL MAIS ESCATOLÓGICO", "cor": "#7b2cbf", "palavra": "escatologico"}}

# 4 - A gente ta na Catalunha, no nordeste da Espanha, a regiao de Barcelona.
L[4] = {"anim": CENA(
    "papel",
    atores=[P("menina", 330, MENINA, segura="lupa", acoes=[A(0.1, "procurar", "@Barcelona."), A("@Barcelona.", "apontar")])],
    objetos=[O("mapa", 0, 980, 600, escala=1.25, destaca_em=1.0)],
    camera=CAM(1.05, 1.1, cx=960, cy=600, movs=[MOV("@Barcelona.", 1.0, cx=1250, cy=440, zoom=1.6)]))}

# 5 - La, quem chega primeiro com doce nao e o Papai Noel. E ele: o Tio de Nadal... Caga Tio.
L[5] = {"anim": CENA(
    "sala",
    atores=[
        P("noel", 1800, NOEL, olha=-1, segura="presente", acoes=[
            A("@chega", "carregar", "@doce+0.9", x1=1290),
            A("@Noel.", "ombros", "@ele:+0.3"),
            A("@ele:+0.3", "andar", "@Nadal,+1.6", x1=1900, olha=1, segura=None),
        ]),
        TIO(760, olha=1, entra_t="@ele:", escala=1.1),
    ],
    objetos=[
        O("check", "@nao", 1290, 440, escala=1.5, ok=False, ate="@ele:"),
        O("puf", "@ele:", 760, 930, escala=1.4),
        ROT("@Nadal,", 760, 640, "TIÓ DE NADAL", alvo=[760, 780], escala=1.5, ate="@apelido:"),
    ],
    camera=CAM(1.35, 1.42, cx=1040)),
    "destaque": {"texto": "CAGA TIÓ", "cor": "#e63946", "palavra": "Caga"}}

# 6 - E sim. O nome e literal.
L[6] = {"anim": CONT(
    novos=[P("menina", 1240, MENINA, olha=-1, entra_t="@sim.", acoes=[A("@literal.+0.25", "nariz")])],
    acoes={"tio": [A("@literal.", "piscar", "@literal.+1.2")]},
    objetos=[O("coco", "@literal.", 560, 930, escala=1.7, sai_de="tio")])}

# 7 - O Tio e um tronco de verdade, com duas perninhas na frente, uma carinha sorridente pintada na ponta e, na cabeca, uma barretina...
L[7] = {"anim": CENA(
    "papel",
    atores=[
        TIO(1120, escala=1.5, sem_cobertor=True),
        P("catalao", 1520, CATALAO, olha=-1, entra_t="@tipico", acoes=[A("@tipico", "acenar", "@catalaes.+1.5")]),
    ],
    objetos=[
        ROT("@tronco", 1250, 580, "TRONCO DE VERDADE", alvo=[1210, 790], escala=1.15, ate="@perninhas"),
        ROT("@perninhas", 600, 800, "2 PERNINHAS", alvo=[880, 900], escala=1.15, id="r_pernas"),
        ROT("@carinha", 600, 600, "CARINHA PINTADA", alvo=[860, 770], escala=1.15, id="r_cara"),
        ROT("@barretina,", 960, 450, "BARRETINA", alvo=[930, 650], escala=1.15, id="r_barretina"),
    ],
    camera=CAM(1.35, 1.42, cx=1000, cy=720))}

L[8] = {"anim": CONT(
    fim={"r_pernas": "@alias,", "r_cara": "@raiz", "r_barretina": "@raiz"},
    estado={"tio": {"raiz_t": "@raiz"}},
    acoes={"catalao": [A("@bruto.", "ombros")]},
    objetos=[
        O("brilho", "@recente.", 860, 760, escala=1.6, ate="@raiz"),
        O("brilho", "@recente.+0.15", 960, 620, escala=1.3, ate="@raiz"),
        O("puf", "@raiz", 1120, 930, escala=1.6),
        ROT("@raiz", 1120, 600, "TIÓ RAIZ", alvo=[1120, 760], escala=1.5),
    ])}

# 9 - E ele nao chega de qualquer jeito. Em muita casa, ele aparece do nada. Em alguns lugares, as familias vao buscar o Tio no bosque...
L[9] = {"anim": FASES(
    (0, CENA("quarto",
             atores=[
                 P("menino", 760, MENINO, acoes=[A(0, "assobiar", "@nada."), A("@nada.+0.15", "susto", "@nada.+2.0")]),
                 TIO(1120, entra_t="@nada.", escala=1.0),
             ],
             objetos=[O("puf", "@nada.", 1120, 930, escala=1.5), O("exclamacao", "@nada.+0.2", 760, 560, escala=1.1)],
             camera=CAM(1.35, 1.4, cx=960))),
    ("@alguns", CENA("bosque",
                     atores=[
                         P("pai", 360, PAI, acoes=[A(0, "andar", "@Tio+0.3", x1=640), A("@Tio+0.3", "procurar", segura="lupa")]),
                         P("menina", 160, MENINA, acoes=[A(0, "andar", "@Tio+0.3", x1=860), A("@bosque,", "apontar", "@bichinho."),
                                                          A("@bichinho.", "comemorar")]),
                         TIO(1230, escala=1.0, olha=-1),
                     ],
                     objetos=[O("coracao", "@bichinho.", 1230, 700, escala=1.6)],
                     camera=CAM(1.3, 1.38, cx=860))))}

# 10 - A temporada comeca no dia 8 de dezembro, dia da Imaculada Conceicao. A partir dai, toda noite, a criancada alimenta o Tio.
L[10] = {"anim": FASES(
    (0, CENA("papel",
             objetos=[
                 O("calendario", 0.15, 960, 880, escala=1.9, linha1="8", linha2="DEZ"),
                 O("brilho", "@Imaculada", 760, 520, escala=1.6), O("brilho", "@Imaculada+0.2", 1170, 470, escala=1.3),
                 O("brilho", "@Conceicao.", 1220, 760, escala=1.1),
             ],
             camera=CAM(1.3, 1.4, cx=960, cy=640))),
    ("@toda", CENA("sala", noite=True,
                   atores=[
                       TIO(1250, sem_cobertor=True),
                       P("menina", 700, MENINA, segura="pao", acoes=[A("@alimenta", "alimentar")]),
                       P("menino", 480, MENINO, acoes=[A("@alimenta+0.2", "alimentar")]),
                   ],
                   camera=CAM(1.35, 1.42, cx=960))))}

# 11 - Casca de laranja, pao duro, castanha, fruta seca, um copinho de agua. Antigamente, tinha ate quem desse vinho.
L[11] = {"anim": CONT(
    objetos=[
        O("laranja", "@laranja,", 790, 930, escala=1.3, id="f1"),
        O("pao", "@pao", 852, 930, escala=1.0, id="f2"),
        O("castanha", "@castanha,", 908, 930, escala=0.85, id="f3"),
        O("fruta_seca", "@fruta", 958, 930, escala=1.0, id="f4"),
        O("copo", "@copinho", 1006, 930, escala=0.95, id="f5"),
        O("vinho", "@vinho.", 1050, 930, escala=0.95, id="f6"),
    ],
    estado={"tio": {"vinho_t": "@vinho.+0.5"}},
    acoes={"menina": [A("@Antigamente,", "parado", "@vinho."), A("@vinho.", "susto", "@vinho.+1.0")],
           "menino": [A("@Antigamente,", "parado"), A("@vinho.+0.6", "comemorar", "@vinho.+1.8")]},
    movs=[MOV("@laranja,", 1.0, cx=960, zoom=1.6), MOV("@vinho.", 0.8, cx=1020, zoom=1.65)])}

# 12 - E toda noite ele ganha o cobertor, pra nao passar frio. De manha, a comida sumiu. Misterio. Ou pai com fome.
L[12] = {"anim": FASES(
    (0, CENA("sala", noite=True,
             atores=[
                 TIO(1250, cobertor_t="@cobertor,", dormindo=[["@frio.", 30]]),
                 P("menina", 700, MENINA, acoes=[A(0, "parado"), A("@ganha", "espalhar", "@cobertor,+0.8"), A("@frio.", "piscar")]),
                 P("menino", 480, MENINO),
             ],
             objetos=[O(tp, -2, x, ch, escala=e) for tp, x, ch, e in
                      (("laranja", 790, 930, 1.3), ("pao", 852, 930, 1.0), ("castanha", 908, 930, 0.85),
                       ("fruta_seca", 958, 930, 1.0), ("copo", 1006, 930, 0.95), ("vinho", 1050, 930, 0.95))] +
                     [O("zzz", "@frio.", 1090, 760, escala=1.4)],
             camera=CAM(1.5, 1.55, cx=1020))),
    ("@De", CENA("sala",
                 atores=[
                     TIO(1250),
                     P("menina", 760, MENINA, segura="lupa", acoes=[A(0, "procurar"), A("@pai+0.4", "apontar", olha=-1, segura=None)]),
                     P("pai", 300, PAI, entra_t="@pai", segura="pao", acoes=[A("@pai", "comer", x1=420, ate="@fome.+1.5")]),
                 ],
                 objetos=[O("puf", "@sumiu.", x, 930, escala=0.9) for x in (810, 920, 1030)] +
                         [O("interrogacao", "@Misterio.", 740, 520, escala=1.1, ate="@pai+0.4")],
                 camera=CAM(1.4, 1.45, cx=900))))}

# 13 - Quanto mais a crianca cuida, mais o Tio engorda. E quanto mais ele engorda... voce ja entendeu onde isso vai parar.
L[13] = {"anim": CENA(
    "sala",
    atores=[
        TIO(1180, engorda=["@cuida,", "@entendeu", 1.0, 1.42], nervoso=[["@parar.", 30]]),
        P("menina", 700, MENINA, segura="pao", acoes=[
            A(0.1, "alimentar", "@entendeu"),
            A("@entendeu", "levantar", "@parar.", segura="bastao"),
            A("@parar.", "piscar"),
        ]),
    ],
    objetos=[O("laranja", "@cuida,", 880, 930, escala=1.4), O("pao", "@engorda.", 940, 930, escala=1.3),
             O("castanha", "@engorda#2", 820, 930, escala=1.0)],
    camera=CAM(1.35, 1.48, cx=1000))}

# 14 - Ai chega a vespera de Natal. Antigamente... rezar pelos presentes. Hoje, elas costumam ir pra cozinha... esquentar o bastao no fogo.
L[14] = {"anim": FASES(
    (0, CENA("sala",
             atores=[TIO(1180, escala=1.4)],
             objetos=[O("calendario", "@vespera", 620, 700, escala=1.3, linha1="24", linha2="DEZ")],
             camera=CAM(1.3, 1.36, cx=960))),
    ("@Antigamente,", CENA("quarto",
                           atores=[
                               P("menina", 640, MENINA, acoes=[A("@outro", "rezar")]),
                               P("menino", 860, MENINO, acoes=[A("@outro+0.2", "rezar")]),
                           ],
                           baloes=[B("@rezar", "menina", "PRESENTES, POR FAVOR!", "@Hoje,")],
                           camera=CAM(1.45, 1.5, cx=820))),
    ("@Hoje,", CENA("cozinha",
                    atores=[
                        P("menina", 1000, MENINA, segura="bastao", acoes=[A(0, "aquecer")]),
                        P("menino", 820, MENINO, segura="bastao", acoes=[A(0.2, "aquecer")]),
                    ],
                    objetos=[O("brilho", "@fogo.", 1330, 760, escala=1.3)],
                    camera=CAM(1.4, 1.48, cx=1080))))}

# 15 - Enquanto isso, na sala, algum adulto muito suspeito fica sozinho com o tronco. Coincidencia, claro.
L[15] = {"anim": CENA(
    "sala",
    atores=[
        TIO(1100, escala=1.4),
        P("pai", 1820, PAI, olha=-1, segura="presente", acoes=[
            A("@sala,", "furtivo", "@sozinho", x1=1420),
            A("@sozinho", "agachar", "@Coincidencia,", segura=None),
            A("@Coincidencia,", "assobiar", "@claro."),
            A("@claro.", "piscar"),
        ]),
    ],
    objetos=[
        ROT("@suspeito", 1420, 520, "MUITO SUSPEITO", alvo=[1460, 640], escala=1.5, ate="@Coincidencia,"),
        O("presente", "@sozinho+0.3", 1330, 930, escala=1.0, cor="#e9c46a", laco="#e63946"),
    ],
    camera=CAM(1.35, 1.42, cx=1180))}

# 16 - Ai as criancas voltam, cada uma com o seu bastao, e comecam a bater no Tio, cantando a musica mais sincera do Natal.
L[16] = {"anim": CENA(
    "sala",
    atores=[
        TIO(1150, escala=1.4, nervoso=[["@bater", "@bater+11.5"]]),
        P("pai", 1560, PAI, olha=-1, acoes=[A(0, "assobiar")]),
        P("menina", 200, MENINA, segura="bastao", acoes=[
            A("@voltam,", "andar", "@bastao,+0.6", x1=720),
            A("@bater", "bater", "@cantando,", alvo="tio"),
            A("@cantando,", "cantar"),
        ]),
        P("menino", 60, MENINO, segura="bastao", acoes=[
            A("@voltam,+0.3", "andar", "@bastao,+0.9", x1=540),
            A("@bater+0.3", "bater", alvo="tio"),
        ]),
    ],
    notas=[{"t": "@cantando,", "ate": "@Natal.+2.0", "de": "menina"}],
    camera=CAM(1.35, 1.4, cx=1000))}

# 17 - Caga tio, tio de Nadal! Nao faz arenque, que e salgado demais! Faz torrone, que e muito mais gostoso!
L[17] = {"anim": CONT(
    acoes={"menino": [A("@Nao", "cantar"), A("@Faz#2", "bater", alvo="tio")],
           "menina": [A("@Caga", "bater", "@Nao", alvo="tio"), A("@Nao", "cantar")]},
    baloes=[B("@Caga", "menina", "CAGA TIÓ!", "@Nao"),
            B("@Nao", "menino", "NADA DE ARENQUE!", "@Faz#2"),
            B("@Faz#2", "menina", "FAZ TORRONE!", "@gostoso!+1.0")],
    objetos=[
        O("arenque", "@arenque,", 1300, 600, escala=1.6, ate="@Faz#2"),
        O("check", "@salgado", 1440, 560, escala=1.2, ok=False, ate="@Faz#2"),
        O("torrone", "@torrone,", 1300, 600, escala=1.6, ate="@gostoso!+1.2"),
        O("check", "@gostoso!", 1440, 560, escala=1.2, ok=True, ate="@gostoso!+1.2"),
    ])}

# 18 - Ai alguem levanta o cobertor e... surpresa: doce, torrone, chocolate, lembrancinha. O Tio fez coco de presente.
L[18] = {"anim": CONT(
    estado={"tio": {"levanta": [["@levanta", "@presente.+0.8"]], "nervoso": []}},
    acoes={"menina": [A("@surpresa:", "comemorar")], "menino": [A("@surpresa:+0.15", "pular", "@presente."),
                                                              A("@presente.", "comemorar")],
           "pai": [A("@alguem", "apontar", "@surpresa:"), A("@surpresa:", "piscar")]},
    objetos=[
        O("doce", "@doce,", 1430, 930, escala=1.4, sai_de="tio"),
        O("torrone", "@torrone,", 1540, 930, escala=1.2, sai_de="tio"),
        O("chocolate", "@chocolate,", 1350, 930, escala=1.3, sai_de="tio"),
        O("presente", "@lembrancinha.", 1640, 930, escala=1.0, cor="#2a9d8f", sai_de="tio"),
    ],
    movs=[MOV("@levanta", 1.0, cx=1100, zoom=1.42)])}

# 19 - E repete. Bate, canta, levanta o cobertor. Bate, canta, levanta o cobertor.
L[19] = {"anim": CENA(
    "sala",
    atores=[
        TIO(1180, escala=1.3, levanta=[["@levanta", "@cobertor.+0.5"], ["@levanta#2", "@cobertor.#2+0.6"]]),
        P("menina", 790, MENINA, segura="bastao", acoes=[
            A("@Bate,", "bater", "@canta,", alvo="tio"), A("@canta,", "cantar", "@levanta"), A("@levanta", "comemorar", "@Bate,#2"),
            A("@Bate,#2", "bater", "@canta,#2", alvo="tio"), A("@canta,#2", "cantar", "@levanta#2"), A("@levanta#2", "comemorar"),
        ]),
    ],
    objetos=[O("doce", "@cobertor.", 1450, 930, escala=1.3, sai_de="tio"),
             O("presente", "@cobertor.#2", 1560, 930, escala=1.0, cor="#e9c46a", laco="#e63946", sai_de="tio")],
    notas=[{"t": "@canta,", "ate": "@levanta", "de": "menina"}, {"t": "@canta,#2", "ate": "@levanta#2", "de": "menina"}],
    camera=CAM(1.55, 1.6, cx=1110, cy=720))}

# 20 - Ate que, no fim, sai um arenque salgado e fedido. E o sinal de que acabou. O Tio ta vazio.
L[20] = {"anim": CONT(
    estado={"tio": {"levanta": [["@sai", "@arenque+1.0"]], "vazio_t": "@vazio."}},
    acoes={"menina": [A("@fedido.", "nariz", "@acabou.+0.4"), A("@acabou.+0.4", "ombros")]},
    objetos=[
        O("arenque", "@arenque", 1470, 930, escala=1.5, sai_de="tio"),
        ROT("@vazio.", 1180, 620, "VAZIO", alvo=[1180, 780], escala=1.5),
    ],
    movs=[MOV("@arenque", 0.9, cx=1250, zoom=1.7), MOV("@acabou.", 1.0, cx=1100, zoom=1.55)])}

# 21 - E se a crianca aprontou o ano inteiro? Ai dizem que o Tio faz coco de carvao.
L[21] = {"anim": CENA(
    "sala",
    atores=[
        TIO(1250, escala=1.2),
        P("menino", 260, MENINO, segura="balde", acoes=[
            A(0.1, "furtivo", "@inteiro?", x1=700),
            A("@inteiro?", "assobiar", "@carvao."),
            A("@carvao.+0.25", "chorar"),
        ]),
    ],
    objetos=[
        O("gota", "@aprontou", 640, 930, escala=1.4, ate="@carvao."),
        O("gota", "@aprontou+0.3", 560, 930, escala=1.1, ate="@carvao."),
        O("carvao", "@carvao.", 1530, 930, escala=1.6, sai_de="tio"),
    ],
    camera=CAM(1.35, 1.42, cx=1000))}

# 22 - Ah, e o presentao mesmo vem depois, no dia 6 de janeiro, com os Reis Magos. O Tio e so o aperitivo.
L[22] = {"anim": CENA(
    "rua",
    atores=[
        P("rei1", 1900, rei("#6a4c93", "#9d7fc7"), olha=-1, segura="presente",
          acoes=[A("@Reis", "carregar", "@Magos.+0.9", x1=1060)]),
        P("rei2", 2050, rei("#2a9d8f", "#74c69d"), olha=-1, segura="presente",
          acoes=[A("@Reis+0.25", "carregar", "@Magos.+1.1", x1=1260)]),
        P("rei3", 2200, rei("#bc6c25", "#dda15e"), olha=-1, segura="presente",
          acoes=[A("@Reis+0.5", "carregar", "@Magos.+1.3", x1=1460)]),
        TIO(500, escala=0.75, olha=1),
    ],
    objetos=[
        O("presente", "@presentao", 760, 930, escala=2.4, cor="#e63946", laco="#ffd166", ate="@Tio"),
        O("calendario", "@6", 1250, 760, escala=1.2, linha1="6", linha2="JAN", ate="@Reis+0.3"),
        ROT("@aperitivo.", 500, 700, "APERITIVO", alvo=[500, 830], escala=1.5),
    ],
    camera=CAM(1.3, 1.36, cx=1000))}

# 23 - Mas, afinal, de onde alguem tirou a ideia de bater num tronco ate ele fazer coco?
L[23] = {"anim": CENA(
    "papel",
    atores=[
        P("estud", 720, ESTUDIOSO, acoes=[A(0, "pensar")]),
        TIO(1260, escala=1.2, nervoso=[["@bater", 30]]),
    ],
    objetos=[
        O("interrogacao", "@onde", 820, 540, escala=1.0),
        O("interrogacao", "@ideia", 900, 470, escala=1.3),
        O("interrogacao", "@coco?", 1000, 530, escala=1.7),
    ],
    camera=CAM(1.4, 1.48, cx=980))}

# 24 - A explicacao mais aceita vem de muito antes do Natal: dos rituais pagaos do solsticio de inverno...
L[24] = {"anim": CENA(
    "antigo",
    atores=[
        P("a1", 640, ANTIGO, acoes=[A(0, "aquecer")]),
        P("a2", 1290, dict(ANTIGO, cor="#6d4c41", acessorio="capuz"), olha=-1, acoes=[A(0.3, "cantar")]),
        P("a3", 450, dict(ANTIGO, cor="#5c4033", cor2="#8d6e63", acessorio="capuz"), acoes=[A("@rituais", "comemorar", "@noites")]),
    ],
    objetos=[O("fogueira", 0, 960, 930, escala=1.6)],
    camera=CAM(1.35, 1.42, cx=960, cy=580, movs=[MOV("@noites", 1.6, cx=1080, cy=560)])),
    "destaque": {"texto": "SOLSTÍCIO DE INVERNO", "cor": "#4361ee", "palavra": "solsticio"}}

# 25 - Naquela epoca, um tronco grande ia pra lareira e queimava devagar, dando luz e calor... nao deixar ninguem congelar.
L[25] = {"anim": CENA(
    "rustico",
    atores=[
        P("a1", 420, ANTIGO, acoes=[A("@calor", "aquecer")]),
        P("a2", 1510, dict(ANTIGO, cor="#6d4c41", acessorio="capuz"), olha=-1, acoes=[A(0, "tremer"), A("@calor+0.4", "aquecer")]),
    ],
    objetos=[
        O("tronco", "@tronco", 300, 930, escala=1.5, x1=960, chao1=905, dur=1.3, ate="@queimava"),
        O("tronco", "@queimava", 960, 905, escala=1.5, fogo=True),
        ROT("@presente", 960, 470, "PRESENTE Nº 1", alvo=[960, 600], escala=1.6),
    ],
    camera=CAM(1.3, 1.38, cx=960))}

# 26 - E as cinzas eram espalhadas pelo campo, pra proteger a casa e garantir boa colheita. O tronco devolvia pra terra o que a terra deu.
L[26] = {"anim": CENA(
    "campo",
    atores=[P("lavrador", 320, dict(ANTIGO, acessorio="capuz"), segura="balde", acoes=[
        A("@espalhadas", "espalhar", "@colheita.", x1=980), A("@deu.", "comemorar")])],
    objetos=[O("cinzas", "@espalhadas+0.2", 560, 930, escala=1.2), O("cinzas", "@campo,", 780, 930, escala=1.2),
             O("cinzas", "@proteger", 960, 930, escala=1.2)] +
            [O("broto", "@colheita.", x, 940, escala=1.5, cresce=0.9) for x in (480, 640, 800, 1180, 1340)] +
            [O("broto", "@terra#2", x, 940, escala=1.8, cresce=0.9) for x in (1500, 400)],
    camera=CAM(1.3, 1.38, cx=900))}

# 27 - Com o tempo, o tronco que dava calor virou o tronco que dava doce. E, tradicionalmente... o Tio ainda ia parar no fogo.
L[27] = {"anim": FASES(
    (0, CENA("papel",
             atores=[TIO(960, escala=1.4, entra_t="@virou")],
             objetos=[
                 O("tronco", -1, 960, 930, escala=2.0, fogo=True, ate="@virou"),
                 ROT("@calor", 960, 560, "CALOR", alvo=[960, 760], escala=1.6, ate="@virou"),
                 O("puf", "@virou", 960, 930, escala=1.8),
                 O("doce", "@doce.", 1300, 930, escala=1.4, sai_de="tio"),
                 ROT("@doce.", 1300, 650, "DOCE", alvo=[1300, 860], escala=1.6),
             ],
             camera=CAM(1.4, 1.46, cx=1060))),
    ("@tradicionalmente,", CENA("rustico",
                                atores=[
                                    TIO(960, escala=0.9, chao=905, nervoso=[["@fim,", 30]], fogo_t="@fogo."),
                                    P("menina", 420, MENINA, acoes=[A("@fogo.+0.3", "acenar")]),
                                ],
                                objetos=[O("arenque", "@arenque", 420, 600, escala=1.5, ate="@fogo.")],
                                camera=CAM(1.35, 1.45, cx=860))))}

# 28 - Tradicoes parecidas existem em Aragao, no sul da Franca e ate na Inglaterra, com o famoso Yule log... Isso e coisa de catalao.
L[28] = {"anim": CENA(
    "papel",
    atores=[
        TIO(960, id="tio0", escala=1.15, sai_t="@Aragao,+-0.2"),
        TIO(960, escala=1.25, entra_t="@Isso+0.1"),
        P("catalao", 1430, CATALAO, olha=-1, entra_t="@coisa", acoes=[A("@coisa", "comemorar")]),
    ],
    objetos=[
        O("tronco", "@Aragao,", 500, 800, escala=1.1, texto="ARAGÃO", ate="@Isso"),
        O("tronco", "@Franca", 960, 800, escala=1.1, texto="SUL DA FRANÇA", ate="@Isso"),
        O("tronco", "@Inglaterra,", 1420, 800, escala=1.1, texto="INGLATERRA", ate="@Yule"),
        O("tronco", "@Yule", 1420, 800, escala=1.1, texto="YULE LOG", fogo=True, ate="@Isso"),
        O("check", "@coco.", 500, 580, escala=1.3, ok=False, ate="@Isso"),
        O("check", "@coco.+0.15", 960, 580, escala=1.3, ok=False, ate="@Isso"),
        O("check", "@coco.+0.3", 1420, 580, escala=1.3, ok=False, ate="@Isso"),
        O("coco", "@catalao.", 680, 930, escala=1.5, sai_de="tio"),
    ],
    camera=CAM(1.3, 1.36, cx=960))}

# 29 - E aqui entra o segundo protagonista: o Caganer.
L[29] = {"anim": CENA(
    "palco",
    atores=[CAG("cag", 960, escala=1.4, entra_t="@Caganer.")],
    objetos=[O("holofote", 0.1, 960), O("interrogacao", 0.3, 960, 680, escala=1.4, ate="@Caganer."),
             O("puf", "@Caganer.", 960, 930, escala=1.6)],
    camera=CAM(1.3, 1.4, cx=960)),
    "destaque": {"texto": "O CAGANER", "cor": "#bc6c25", "palavra": "Caganer."}}

# 30 - Na Catalunha, o presepio nao e so a manjedoura. E uma cidade inteira em miniatura, com pastor, ovelha, rio, ponte e os Reis Magos chegando.
L[30] = {"anim": CENA(
    "cidade_presepio",
    atores=[
        CAG("cag", 600, chao=925, escala=0.6),
        P("jose", 1140, dict(ANTIGO, cor="#6d4c41"), chao=795, escala=0.5),
        P("maria", 1265, dict(acessorios=["tunica"], acessorio="capuz", cor="#457b9d", cor2="#a8dadc"), chao=795, escala=0.48,
          olha=-1),
        P("pastor", 660, PASTOR, chao=800, escala=0.62, entra_t="@pastor,"),
        P("rei1", 1950, rei("#6a4c93", "#9d7fc7"), olha=-1, chao=800, escala=0.55,
          acoes=[A("@Reis", "andar", "@chegando.+1.5", x1=1460)]),
        P("rei2", 2050, rei("#2a9d8f", "#74c69d"), olha=-1, chao=800, escala=0.55,
          acoes=[A("@Reis", "andar", "@chegando.+1.6", x1=1560)]),
        P("rei3", 2150, rei("#bc6c25", "#dda15e"), olha=-1, chao=800, escala=0.55,
          acoes=[A("@Reis", "andar", "@chegando.+1.7", x1=1660)]),
    ],
    objetos=[
        O("brilho", 0.2, 1202, 700, escala=1.2),
        O("ovelha", "@ovelha,", 800, 800, escala=0.6, olha=-1),
        ROT("@rio,", 700, 975, "RIO", alvo=[720, 880], escala=1.0, ate="@Reis+1.0"),
        ROT("@ponte", 1090, 720, "PONTE", alvo=[1080, 820], escala=1.0, ate="@Reis+1.0"),
    ],
    camera=CAM(2.1, 2.15, cx=1200, cy=665, movs=[MOV("@cidade", 1.6, cx=1000, cy=650, zoom=1.05)]))}

# 31 - E, escondido num cantinho, longe da manjedoura, um boneco agachado... Esse e o Caganer. E achar ele no presepio e brincadeira de crianca por la.
L[31] = {"anim": CONT(
    movs=[MOV("@escondido", 1.4, cx=640, cy=790, zoom=2.1)],
    objetos=[ROT("@Caganer.", 490, 700, "CAGANER", alvo=[580, 830], escala=0.8)],
    novos=[P("menina", 840, MENINA, chao=925, escala=0.55, olha=-1, segura="lupa", entra_t="@achar",
             acoes=[A("@achar", "procurar")])],
    baloes=[B("@brincadeira", "menina", "ACHEI!", "@la.+1.0")])}

# 32 - Ele entrou no presepio la pelo fim do seculo dezessete, comeco do dezoito. E antes disso ja aparecia em azulejos...
L[32] = {"anim": CENA(
    "papel",
    atores=[
        CAG("cag", 640, escala=1.1, sai_t="@azulejos"),
        P("estud", 300, ESTUDIOSO, entra_t="@azulejos", segura="lupa", acoes=[A("@azulejos", "procurar")]),
    ],
    objetos=[
        O("presepio_mini", 0, 1000, 930, escala=1.0, ate="@azulejos"),
        O("texto_grande", "@seculo", 1330, 470, texto="SÉC. XVII", tam=110, ate="@azulejos"),
        O("texto_grande", "@dezoito.", 1330, 610, texto="E XVIII", tam=90, cor="#ffffff", ate="@azulejos"),
        O("azulejos", "@azulejos+0.1", 1090, 640, escala=1.15),
    ],
    camera=CAM(1.3, 1.38, cx=900, cy=680))}

# 33 - Por que ele ta ali? Ninguem sabe ao certo. A teoria preferida e que ele aduba a terra do presepio...
L[33] = {"anim": CENA(
    "campo",
    atores=[
        CAG("cag", 760, escala=1.2),
        P("estud", 1360, ESTUDIOSO, olha=-1, acoes=[A(0, "pensar"), A("@Ninguem", "ombros", "@teoria"), A("@teoria", "apontar")]),
    ],
    objetos=[O("interrogacao", "@Por", 1360, 470, escala=1.2, ate="@teoria")] +
            [O("broto", "@aduba+0.2", x, 940, escala=1.6, cresce=0.8) for x in (560, 640, 960, 1040)] +
            [O("trevo", "@fertilidade", 1090, 600, escala=2.0), O("check", "@bom", 540, 560, escala=1.8, ok=True)],
    camera=CAM(1.35, 1.42, cx=980))}

# 34 - Tem tambem quem diga que ele serve pra lembrar que ate os poderosos sao gente como a gente. Rei, pastor ou Caganer: todo mundo vai ao banheiro.
L[34] = {"anim": CENA(
    "papel",
    atores=[
        P("rei", 520, rei("#6a4c93", "#9d7fc7"), entra_t="@poderosos", acoes=[A("@poderosos", "parado"), A("@gente#2", "ombros", "@Rei,"),
                                                                           A("@banheiro.+0.3", "piscar")]),
        P("pastor", 960, PASTOR, entra_t="@pastor"),
        CAG("cag", 1400, escala=1.0),
    ],
    objetos=[O("brilho", "@Rei,", 520, 520, escala=1.4), O("brilho", "@Caganer:", 1400, 560, escala=1.4),
             O("interrogacao", "@diga", 1400, 520, escala=1.1, ate="@poderosos")] +
            [O("papel_hig", f"@banheiro.+{0.15 * k:.2f}", x, 930, escala=1.6) for k, x in enumerate((660, 1100, 1560))],
    camera=CAM(1.3, 1.36, cx=1000))}

# 35 - E tem supersticao: dizem que colocar o Caganer da sorte, e que montar o presepio sem ele da azar.
L[35] = {"anim": CENA(
    "papel",
    atores=[CAG("cag", 760, escala=0.6, entra_t="@colocar")],
    objetos=[
        O("presepio_mini", 0, 560, 930, escala=1.0),
        O("check", "@sorte,", 520, 440, escala=1.5, ok=True),
        O("trevo", "@sorte,+0.2", 820, 560, escala=1.6),
        O("presepio_mini", "@montar", 1360, 930, escala=1.0),
        O("check", "@sem+0.2", 1360, 440, escala=1.5, ok=False),
        O("nuvem", "@sem+0.4", 1560, 420, escala=1.5),
        O("gato", "@azar.", 1600, 930, escala=1.4),
    ],
    camera=CAM(1.2, 1.25, cx=960, cy=640))}

# 36 - Hoje tem Caganer de tudo que e tipo: jogador de futebol, politico, rei... e ate Papai Noel. Virar Caganer e quase um premio de fama.
L[36] = {"anim": CENA(
    "palco",
    atores=[
        CAG("c1", 470, escala=1.0, entra_t="@futebol,", acessorio="", acessorios=["camisa"], cor="#1d3557", cor2="#e63946"),
        CAG("c2", 820, escala=1.0, entra_t="@politico,", acessorio="cabelo", acessorios=["gravata"], cor="#343a40"),
        CAG("c3", 1170, escala=1.0, entra_t="@rei...", acessorio="", acessorios=["coroa"], cor="#6a4c93"),
        CAG("c4", 1520, escala=1.0, entra_t="@Noel.", acessorio="gorro", acessorios=["barba"], cor="#d62828"),
    ],
    objetos=[O("holofote", 0.3, 470, escala=0.7), O("holofote", 0.6, 820, escala=0.7),
             O("holofote", 0.9, 1170, escala=0.7), O("holofote", 1.2, 1520, escala=0.7),
             O("interrogacao", 0.35, 990, 560, escala=1.3, ate="@futebol,"),
             O("trofeu", "@premio", 980, 560, escala=1.6), O("brilho", "@premio+0.1", 860, 420, escala=1.3),
             O("brilho", "@fama.", 1100, 400, escala=1.2)],
    camera=CAM(1.3, 1.36, cx=980))}

# 37 - E nao mexe com o Caganer. Em 2005, a prefeitura de Barcelona montou o presepio oficial da cidade... sem ele.
L[37] = {"anim": CENA(
    "praca",
    atores=[
        CAG("cag", 1180, escala=0.75, sai_t="@sem"),
        P("pref", 300, PREFEITO, entra_t="@prefeitura", acoes=[A("@prefeitura", "andar", "@Barcelona+0.6", x1=560),
                                                              A("@sem", "apontar")]),
    ],
    objetos=[
        O("exclamacao", "@mexe", 1180, 560, escala=1.2, ate="@2005,"),
        O("presepio_mini", "@montou", 960, 930, escala=1.0),
        O("puf", "@sem", 1180, 930, escala=1.3),
        O("vaga", "@sem+0.2", 1180, 930, escala=0.9),
    ],
    camera=CAM(1.3, 1.36, cx=940)),
    "ano": "2005",
    "destaque": {"texto": "SEM O CAGANER", "cor": "#e63946", "palavra": "sem"}}

# 38 - A justificativa? Uma lei de civilidade tinha proibido fazer xixi e coco na rua. O Caganer estaria dando mau exemplo.
L[38] = {"anim": CONT(
    acoes={"pref": [A("@justificativa?", "falar", "@lei"), A("@proibido", "apontar", olha=1), A("@exemplo.", "falar")]},
    objetos=[O("proibido", "@proibido", 1480, 930, escala=1.15, texto="XIXI E COCÔ NA RUA")],
    baloes=[B("@mau", "pref", "MAU EXEMPLO!", "@exemplo.+1.6")],
    movs=[MOV("@proibido", 1.0, cx=1100)])}

# 39 - Resultado: revolta. Teve ate campanha: Salvem o Caganer!
L[39] = {"anim": CENA(
    "praca",
    atores=[P(f"m{k}", x, dict(cor=c, acessorio=a), olha=o, segura="placa", placa_texto=txt,
              entra_t=0.15 + 0.12 * k, acoes=[A("@revolta.", "protesto")])
            for k, (x, c, a, o, txt) in enumerate(((480, "#e63946", "barretina", 1, "SALVEM!"), (720, "#2a9d8f", "gorro", 1, "CAGANER SIM!"),
                                                   (1200, "#e9c46a", "laco", -1, "CAGANER SIM!"), (1440, "#457b9d", "cachecol", -1, "SALVEM!")))] +
           [P("lider", 960, dict(cor="#264653", acessorios=["bigode"]), segura="megafone", entra_t="@campanha:",
              acoes=[A("@campanha:", "falar")])],
    baloes=[B("@Salvem", "lider", "SALVEM O CAGANER!", "@Caganer!+1.8")],
    camera=CAM(1.3, 1.36, cx=960))}

# 40 - No ano seguinte, ele voltou pro presepio oficial. E tem gente que entra escondida de madrugada na praca so pra mudar o Caganer de lugar.
L[40] = {"anim": FASES(
    (0, CENA("praca",
             atores=[
                 CAG("cag", 1180, escala=0.75, entra_t="@voltou"),
                 P("m1", 520, dict(cor="#e63946", acessorio="barretina"), acoes=[A("@oficial.", "comemorar")]),
                 P("m2", 1460, dict(cor="#e9c46a", acessorio="laco"), olha=-1, acoes=[A("@oficial.+0.1", "comemorar")]),
             ],
             objetos=[O("presepio_mini", -1, 960, 930, escala=1.0), O("puf", "@voltou", 1180, 930, escala=1.2),
                      O("check", "@oficial.", 1180, 640, escala=1.6, ok=True),
                      O("texto_grande", "@seguinte,", 960, 470, texto="2006", tam=110, ate="@madrugada")],
             camera=CAM(1.3, 1.36, cx=980))),
    ("@madrugada", CENA("praca", noite=True,
                        atores=[
                            CAG("cag", 1180, escala=0.75, sai_t="@mudar+0.2"),
                            CAG("cag2", 1440, escala=0.75, entra_t="@lugar."),
                            P("arteiro", 260, dict(cor="#343a40", acessorio="capuz"), segura="lanterna", acoes=[
                                A(0, "furtivo", "@mudar", x1=980), A("@lugar.+0.3", "piscar")]),
                        ],
                        objetos=[O("presepio_mini", -1, 960, 930, escala=1.0), O("puf", "@mudar+0.2", 1180, 930, escala=1.2),
                                 O("puf", "@lugar.", 1440, 930, escala=1.2)],
                        camera=CAM(1.3, 1.36, cx=980))))}

# 41 - Se voce quiser levar um pra casa, o lugar e a Fira de Santa Llucia, em frente a catedral de Barcelona... desde 1786.
L[41] = {"anim": CENA(
    "feira",
    atores=[P("compradora", 330, MAE, acoes=[A("@levar", "andar", "@casa,+1.0", x1=640), A("@catedral", "apontar", "@Barcelona.+0.5"),
                                            A("@1786.", "comemorar", "@1786.+1.6")])],
    objetos=[
        O("barraca", 0.15, 360, 930, escala=1.0),
        O("barraca", 0.3, 1560, 930, escala=1.0, cores=["#2a9d8f", "#ffffff"]),
        ROT("@catedral", 960, 420, "CATEDRAL", alvo=[960, 520], escala=1.3, ate="@feira"),
    ],
    camera=CAM(1.25, 1.32, cx=960, cy=660)),
    "destaque": {"texto": "DESDE 1786", "cor": "#bc6c25", "palavra": "1786."}}

# 42 - Sao centenas de barracas vendendo musgo, arvore, figurinha de presepio... e pilhas de Tios e de Caganers. Tudo muito normal.
L[42] = {"anim": CONT(
    movs=[MOV("@centenas", 1.2, zoom=1.05, cx=960, cy=620), MOV("@pilhas", 1.2, zoom=1.7, cx=1460, cy=720)],
    objetos=[
        O("barraca", "@centenas", -40, 930, escala=0.9, cores=["#e9c46a", "#ffffff"]),
        O("barraca", "@centenas+0.2", 1960, 930, escala=0.9, cores=["#e63946", "#ffffff"]),
        O("musgo", "@musgo,", 280, 800, escala=1.4),
        O("arvore_mini", "@arvore,", 430, 800, escala=0.9),
        O("ovelha", "@figurinha", 330, 735, escala=0.45),
    ],
    novos=[TIO(x, id=f"tp{k}", escala=0.3, chao=c, olha=-1, entra_t=f"@Tios+{0.12 * k:.2f}")
           for k, (x, c) in enumerate(((1450, 800), (1560, 800), (1505, 762)))] +
          [CAG(f"cp{k}", x, escala=0.32, chao=800, entra_t=f"@Caganers.+{0.12 * k:.2f}") for k, x in enumerate((1650, 1710))],
    acoes={"compradora": [A("@e", "andar", "@pilhas+1.2", x1=1180), A("@normal.", "piscar", olha=1)]})}

# 43 - Entao, recapitulando: na Catalunha, o Natal tem um tronco que voce alimenta, cobre, espanca e que faz coco de doce...
L[43] = {"anim": CENA(
    "sala",
    atores=[
        TIO(1060, cobertor_t="@cobre,"),
        P("menina", 620, MENINA, segura="pao", acoes=[
            A("@alimenta,", "alimentar", "@cobre,"), A("@cobre,", "espalhar", "@espanca"),
            A("@espanca", "bater", "@doce.+0.6", alvo="tio", segura="bastao"), A("@doce.+0.6", "comemorar", "@presepio"),
            A("@presepio", "apontar", olha=1)]),
    ],
    objetos=[
        O("doce", "@doce.", 1330, 930, escala=1.4, sai_de="tio"),
        O("presepio_mini", "@presepio", 1600, 930, escala=0.7),
    ],
    novos_atores=[],
    camera=CAM(1.35, 1.42, cx=960, movs=[MOV("@presepio", 1.2, cx=1580, cy=760, zoom=1.9)])),
    }
L[43]["anim"]["atores"].append(CAG("cag", 1760, escala=0.42, entra_t="@cara", chao=930))
del L[43]["anim"]["novos_atores"]

# 44 - E o mais impressionante? Pra eles, isso e a coisa mais normal do mundo. Estranho mesmo e um velhinho invadindo a sua casa pela chamine.
L[44] = {"anim": FASES(
    (0, CENA("sala",
             atores=[
                 TIO(1150),
                 P("pai", 520, CATALAO, acoes=[A("@normal", "ombros")]),
                 P("menina", 760, MENINA, acoes=[A("@normal+0.15", "ombros")]),
             ],
             objetos=[O("check", "@normal", 640, 520, escala=1.8, ok=True)],
             camera=CAM(1.35, 1.4, cx=960))),
    ("@Estranho", CENA("telhado",
                       atores=[P("noel", 1205, NOEL, chao=430, corte_y=282, escala=0.85,
                                 acoes=[A(0, "susto", "@chamine.+0.2"), A("@chamine.+0.2", "acenar")])],
                       objetos=[O("exclamacao", "@invadindo", 1340, 160, escala=1.0)],
                       camera=CAM(1.55, 1.62, cx=1100, cy=430))))}

# 45 - E ai: voce teria coragem de levar um Tio pra casa? Comenta aqui. E se inscreve, porque a proxima tradicao e ainda mais esquisita.
L[45] = {"anim": CENA(
    "sala",
    atores=[
        TIO(1200, escala=1.15, acoes=[A("@coragem", "piscar", "@coragem+1.0")]),
        P("menina", 700, MENINA, acoes=[A(0, "acenar", "@Comenta"), A("@Comenta", "apontar", "@inscreve,"),
                                         A("@inscreve,", "comemorar", "@esquisita."), A("@esquisita.", "acenar")]),
    ],
    objetos=[O("botao", "@inscreve,", 1010, 450, escala=1.7), O("interrogacao", "@esquisita.", 1420, 580, escala=1.2)],
    baloes=[B("@Comenta", "menina", "COMENTA AÍ!", "@inscreve,")],
    camera=CAM(1.35, 1.42, cx=960))}


# ------------------------------------------------------------------ Shorts (vertical): enquadramento proprio
def VCAM(zoom=1.8, cx=960, cy=744, movs=(), zoom_fim=None):
    """camera pensada para o vertical (1080x1920): zoom total = zoom x 1,55; com 1,8 a tela mostra ~675 px do mundo
    na largura e o chao (930) fica perto de y=1200, logo acima da legenda"""
    return CAM(zoom, zoom_fim if zoom_fim is not None else round(zoom * 1.04, 3), cx=cx, cy=cy, movs=movs, zoom_vertical=1.55)


S1 = {}
# 0 - Na Catalunha, na Espanha, as criancas passam dezembro inteiro dando comida pra um tronco.
S1[0] = {"anim": FASES(
    (0, CENA("papel", objetos=[O("mapa", 0, 900, 620, escala=0.72, destaca_em=0.3)],
             camera=VCAM(1.75, cx=940, cy=640, movs=[MOV("@Espanha,", 1.0, cx=1050, cy=560, zoom=2.1)]))),
    ("@criancas", CENA("sala",
                       atores=[TIO(1130, sem_cobertor=True),
                               P("menina", 730, MENINA, segura="pao", acoes=[A("@dezembro", "alimentar")])],
                       objetos=[O("calendario", "@dezembro", 1130, 640, escala=0.8, linha1="DEZ", linha2="MÊS TODO",
                                  ate="@tronco.+0.6")],
                       camera=VCAM(1.8, cx=990)))),
    "destaque": {"texto": "CATALUNHA", "cor": "#e63946", "palavra": "Catalunha,"}}
# 1 - Casca de laranja, pao duro, um copinho de agua. E toda noite, um cobertorzinho, pra ele nao passar frio.
S1[1] = {"anim": CONT(
    objetos=[O("laranja", "@laranja,", 830, 930, escala=1.3), O("pao", "@pao", 890, 930, escala=1.0),
             O("copo", "@copinho", 950, 930, escala=1.0), O("zzz", "@frio.", 980, 770, escala=1.3)],
    estado={"tio": {"cobertor_t": "@cobertorzinho,", "dormindo": [["@frio.", "@frio.+2.0"]]}},
    acoes={"menina": [A("@toda", "espalhar", "@frio."), A("@frio.", "piscar", "@frio.+1.0")]})}
# 2 - Ai, na vespera de Natal, elas pegam um bastao e descem a lenha nele, cantando: Caga tio!
S1[2] = {"anim": CENA(
    "sala",
    atores=[TIO(1150, nervoso=[["@lenha", 99]]),
            P("menino", 720, MENINO, segura="bastao", acoes=[A("@pegam", "levantar", "@cantando:"), A("@cantando:", "cantar")]),
            P("menina", 830, MENINA, segura="bastao", acoes=[A("@pegam+0.2", "levantar", "@lenha"), A("@lenha", "bater", alvo="tio")])],
    objetos=[O("calendario", "@vespera", 1150, 640, escala=0.8, linha1="24", linha2="DEZ", ate="@lenha")],
    baloes=[B("@Caga", "menina", "CAGA TIÓ!", "@tio!+1.2")],
    notas=[{"t": "@cantando:", "ate": "@tio!+1.5", "de": "menino"}],
    camera=VCAM(1.8, cx=980))}
# 3 - Quando levantam o cobertor... tem doce, torrone, presente. O tronco fez coco de presente.
S1[3] = {"anim": CONT(
    estado={"tio": {"levanta": [["@levantam", "@presente.#2+0.6"]], "nervoso": []}},
    acoes={"menina": [A("@levantam", "parado"), A("@doce,", "comemorar")], "menino": [A("@levantam", "pular", "@presente.#2"),
                                                                                    A("@presente.#2", "comemorar")]},
    objetos=[O("doce", "@doce,", 1250, 930, escala=1.1, sai_de="tio"),
             O("torrone", "@torrone,", 1330, 930, escala=0.9, sai_de="tio"),
             O("presente", "@presente.", 1290, 930, escala=0.85, cor="#e63946", sai_de="tio")],
    movs=[MOV("@levantam", 0.9, cx=1110)])}
# 4 - Ate que sai um arenque fedido: e o sinal de que acabou. O nome dele? Caga Tio. E sim, e literal. Video completo no canal.
S1[4] = {"anim": CENA(
    "sala",
    atores=[TIO(1130, levanta=[["@sai", "@arenque+0.9"]], vazio_t="@acabou.", acoes=[A("@literal.", "piscar", "@literal.+1.0")]),
            P("menina", 770, MENINA, acoes=[A("@fedido:", "nariz", "@nome"), A("@nome", "ombros", "@literal."), A("@literal.+0.3", "nariz")])],
    objetos=[O("arenque", "@arenque", 1270, 930, escala=1.2, sai_de="tio", ate="@nome"),
             O("coco", "@literal.", 1270, 930, escala=1.3, sai_de="tio")],
    camera=VCAM(1.8, cx=1010)),
    "destaque": {"texto": "CAGA TIÓ", "cor": "#e63946", "palavra": "Caga"}}

S2 = {}
# 0 - Repara nesse presepio. Pastor, ovelha, os Reis Magos chegando... e ali no cantinho, um sujeito agachado, de calca arriada, fazendo coco.
S2[0] = {"anim": CENA(
    "cidade_presepio",
    atores=[
        CAG("cag", 600, chao=925, escala=0.6),
        P("pastor", 1010, PASTOR, chao=800, escala=0.62, entra_t="@Pastor,"),
        P("rei1", 1560, rei("#6a4c93", "#9d7fc7"), olha=-1, chao=800, escala=0.55, entra_t="@Reis",
          acoes=[A("@Reis", "andar", "@chegando...+0.8", x1=1300)]),
        P("rei2", 1660, rei("#2a9d8f", "#74c69d"), olha=-1, chao=800, escala=0.55, entra_t="@Reis+0.15",
          acoes=[A("@Reis", "andar", "@chegando...+0.9", x1=1400)]),
    ],
    objetos=[O("ovelha", "@ovelha,", 1100, 800, escala=0.6, olha=-1), O("brilho", 0.3, 1200, 760, escala=1.2)],
    camera=VCAM(1.6, cx=1180, cy=700, movs=[MOV("@Reis", 0.9, cx=1260), MOV("@cantinho,", 1.4, cx=620, cy=800, zoom=2.4)]))}
# 1 - Ele se chama Caganer, e na Catalunha ele e uma das figuras mais populares do presepio, desde o fim do seculo dezessete.
S2[1] = {"anim": CENA(
    "palco",
    atores=[CAG("cag", 960, escala=1.25)],
    objetos=[O("holofote", -1, 960), O("texto_grande", "@seculo", 960, 520, texto="SÉC. XVII", tam=100)],
    camera=VCAM(1.8, cx=960)),
    "destaque": {"texto": "CAGANER", "cor": "#bc6c25", "palavra": "Caganer,"}}
# 2 - Dizem que ele aduba a terra, que da sorte, e que presepio sem Caganer da azar.
S2[2] = {"anim": CENA(
    "campo",
    atores=[CAG("cag", 960, escala=1.1)],
    objetos=[O("broto", "@aduba", x, 940, escala=1.4, cresce=0.8) for x in (790, 860, 1100, 1170)] +
            [O("trevo", "@sorte,", 800, 600, escala=1.7), O("check", "@sorte,+0.15", 1120, 580, escala=1.3, ok=True),
             O("nuvem", "@sem", 960, 470, escala=1.6), O("gato", "@azar.", 1210, 930, escala=1.0)],
    camera=VCAM(1.8, cx=980))}
# 3 - Em 2005, a prefeitura de Barcelona montou o presepio oficial sem ele. Teve revolta, campanha Salvem o Caganer... e no ano seguinte, ele voltou.
S2[3] = {"anim": FASES(
    (0, CENA("praca",
             atores=[P("pref", 700, PREFEITO, acoes=[A("@sem", "apontar")])],
             objetos=[O("presepio_mini", "@montou", 1010, 930, escala=0.9), O("vaga", "@sem", 1210, 930, escala=0.8),
                      O("texto_grande", "@2005,", 990, 560, texto="2005", tam=110, ate="@sem")],
             camera=VCAM(1.8, cx=970))),
    ("@revolta,", CENA("praca",
                       atores=[P(f"m{k}", x, dict(cor=c, acessorio=a), olha=o, segura="placa", placa_texto="SALVEM!",
                                 entra_t=f"@revolta,+{0.12 * k:.2f}", acoes=[A("@revolta,", "protesto"), A("@voltou.", "comemorar")])
                               for k, (x, c, a, o) in enumerate(((720, "#e63946", "barretina", 1), (1220, "#2a9d8f", "gorro", -1)))] +
                              [CAG("cag", 970, escala=0.75, entra_t="@voltou.")],
                       objetos=[O("presepio_mini", -1, 970, 930, escala=0.9),
                                O("texto_grande", "@seguinte,", 970, 585, texto="2006", tam=100)],
                       baloes=[dict(B("@Salvem", "m0", "SALVEM O CAGANER!", "@seguinte,"), escala=0.82)],
                       camera=VCAM(1.8, cx=970))))}
# 4 - Hoje tem Caganer de jogador, de politico e ate de Papai Noel. Agora me diz: voce colocaria um no seu presepio?
S2[4] = {"anim": CENA(
    "palco",
    atores=[
        CAG("c1", 760, escala=0.8, entra_t="@jogador,", acessorio="", acessorios=["camisa"], cor="#1d3557", cor2="#e63946"),
        CAG("c2", 960, escala=0.8, entra_t="@politico", acessorio="cabelo", acessorios=["gravata"], cor="#343a40"),
        CAG("c3", 1160, escala=0.8, entra_t="@Noel.", acessorio="gorro", acessorios=["barba"], cor="#d62828"),
    ],
    objetos=[O("holofote", 0.2, 760, escala=0.5), O("holofote", 0.4, 960, escala=0.5),
             O("holofote", 0.6, 1160, escala=0.5), O("interrogacao", 0.25, 960, 640, escala=1.3, ate="@jogador,"),
             O("interrogacao", "@presepio?", 960, 560, escala=1.4)],
    camera=VCAM(1.8, cx=960))}


def juntar(narr, direcao, saida, extra=None):
    r = json.load(open(narr, encoding="utf-8"))
    falta = [i for i in range(len(r["cenas"])) if i not in direcao]
    if falta:
        sys.exit(f"faltam cenas para os blocos {falta} em {narr}")
    for i, c in enumerate(r["cenas"]):
        c.update(copy.deepcopy(direcao[i]))
    if extra:
        r.update(extra)
    json.dump(r, open(saida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("gravado:", saida)


if __name__ == "__main__":
    juntar("caga-tio.json", L, "caga-tio_render.json")
    juntar("caga-tio-short-1.json", S1, "caga-tio-short-1_render.json",
           {"fim_card": {"texto": "VÍDEO COMPLETO NO CANAL", "cor": "#ff3b3b", "duracao": 2.2}})
    juntar("caga-tio-short-2.json", S2, "caga-tio-short-2_render.json")
