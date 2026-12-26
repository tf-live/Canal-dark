"""Direcao de cena do documentario de Natal: qual cena (natal.CenaN) aparece em cada bloco do roteiro.
Cada cena e uma funcao f(T) -> spec, com tempos relativos ao inicio do plano. T da a duracao, o tempo de cada
palavra falada (T.p) e os intervalos de fala de cada personagem (T.fala)."""
import unicodedata

CH = 905


# ---------------------------------------------------------------- ajudantes
def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if c.isalnum() and not unicodedata.combining(c))


class Tempo:
    def __init__(self, dur, palavras, blocos, vozes):
        self.dur = dur
        self.palavras = palavras          # [(texto, ini, fim, bloco_rel, voz)]
        self.blocos = blocos              # [(ini, fim)] relativos ao plano
        self.vozes = vozes                # voz de cada bloco do plano

    def p(self, chave, n=1, padrao=None, bloco=None):
        k = norm(chave)
        achou = 0
        for w, a, b, bl, _ in self.palavras:
            if bloco is not None and bl != bloco:
                continue
            if norm(w).startswith(k):
                achou += 1
                if achou == n:
                    return a
        if padrao is None:
            print(f"  aviso: palavra '{chave}' nao encontrada no plano")
            return self.dur * 0.5
        return padrao * self.dur if padrao <= 1.5 else padrao

    def fim_p(self, chave, n=1):
        k = norm(chave)
        achou = 0
        for w, a, b, bl, _ in self.palavras:
            if norm(w).startswith(k):
                achou += 1
                if achou == n:
                    return b
        return self.dur * 0.5

    def fala(self, papel):
        out = []
        for w, a, b, bl, voz in self.palavras:
            if voz != papel:
                continue
            if out and a - out[-1][1] < 0.35:
                out[-1][1] = b
            else:
                out.append([a, b])
        return [tuple(x) for x in out]

    def b(self, k):
        return self.blocos[k]

    def f(self, frac):
        return frac * self.dur


def F(id_, tipo, x, **kw):
    a = {"id": id_, "tipo": "figura", "tipo_p": tipo, "x": x, "chao": CH, "escala": 1.5}
    a.update(kw)
    return a


def B(tipo, id_, x, **kw):
    a = {"id": id_, "tipo": tipo, "x": x, "chao": CH, "escala": 1.3}
    a.update(kw)
    return a


def A(t, acao, **kw):
    d = {"t": t, "acao": acao}
    d.update(kw)
    return d


def O(tipo, **kw):
    d = {"tipo": tipo}
    d.update(kw)
    return d


def cam(z0=1.0, z1=None, cx=960, cy=540, movs=None, tremor=0):
    c = {"zoom": z0, "zoom_fim": z1 if z1 is not None else z0 * 1.05, "cx": cx, "cy": cy}
    if movs:
        c["movs"] = movs
    if tremor:
        c["tremor"] = tremor
    return c


def M(t, dur=1.2, **kw):
    d = {"t": t, "dur": dur}
    d.update(kw)
    return d


def cabeca_y(E=1.5, chao=CH):
    return chao - 268 * E


def close(x, E=1.5, Z=1.9, dx=0, chao=CH, z1=None):
    return cam(Z, z1 if z1 else Z * 1.04, x + dx, cabeca_y(E, chao) + 170 / Z)


def R(texto, x, y, t=0.0, ate=None, **kw):
    d = {"tipo": "rotulo", "texto": texto, "x": x, "y": y, "t": t, "frente": True}
    if ate is not None:
        d["ate"] = ate
    d.update(kw)
    return d


def S(fundo, T, atores=(), objetos=(), camera=None, **kw):
    d = {"fundo": fundo, "atores": list(atores), "objetos": list(objetos), "camera": camera or cam(), "duracao": T.dur}
    d.update(kw)
    return d


# ====================================================================== ABERTURA
def c_abertura_belem(T):
    return S("belem_ext", T, camera=cam(1.0, 1.12, 960, 520), estrela=True, estrela_xy=(980, 200), escurece=None,
             objetos=[O("particulas", x=960, chao=700, larg=1800, alt=700, n=30, cor="#fff6d0", tam=2.2, sobe=-4)])


def c_palco_presepio(T):
    reis = [F(f"rei{k}", f"mago{k}", 1180 + k * 150, escala=1.25, olha=-1, visual={"coroa": True},
              acoes=[A(0, "parado"), A(T.f(0.55) + k * 0.15, "acenar", ate=T.f(0.55) + 1.6 + k * 0.15)]) for k in (1, 2, 3)]
    return S("palco", T, camera=cam(1.0, 1.06, 960, 560), atores=[
        F("maria", "maria", 640, escala=1.25, olha=1, acoes=[A(0, "rezar")]),
        F("jose", "jose", 470, escala=1.3, olha=1, segura="cajado"),
        F("pastor", "pastor1", 330, escala=1.2, olha=1, segura="cajado", visual={"barba": None}),
        B("ovelha", "ov", 250, escala=0.9, olha=1),
        B("boi", "boi", 820, escala=0.65, olha=-1, chao=880),
        F("anjo", "anjo", 960, escala=0.9, chao=560, olha=1, visual={"aura": False}),
    ] + reis, objetos=[O("manjedoura", x=960, chao=CH, escala=1.0, bebe=True)])


def c_mesa_biblia(T):
    return S("escritorio", T, camera=cam(1.0, 1.1, 960, 560), objetos=[
        O("tampo", y=640, frente=True),
        O("livro", x=960, y=760, escala=1.05, titulos=("MATEUS", "LUCAS"), frente=True),
        O("lamparina", x=1560, chao=700, escala=1.6, frente=True),
        O("brilho", x=1560, chao=660, raio=320, cor="#ffcf7a", alfa=0.35, frente=True),
    ])


def c_lucas_escreve(T):
    lucas = F("lucas", "escriba", 760, escala=1.55, olha=1, visual={"turbante": False, "barba": "#6a5040", "cabelo": "#6a5040",
                                                                    "roupa": "#dcd2bc", "manto": "#3a6a8a"},
              acoes=[A(0, "sentar"), A(T.f(0.35), "sentar", segura="pergaminho")])
    return S("escritorio", T, camera=cam(1.0, 1.1, 900, 560), atores=[lucas], objetos=[
        O("mesa", x=1000, chao=CH, escala=1.2, frente=True),
        R("Lucas: médico e historiador", 960, 160, t=T.f(0.15), tam=52, fonte="Cardo"),
    ])


def c_lucas_maria(T):
    lucas = F("lucas", "escriba", 640, escala=1.5, olha=1, visual={"turbante": False, "barba": "#6a5040", "cabelo": "#6a5040",
                                                                   "roupa": "#dcd2bc", "manto": "#3a6a8a"},
              acoes=[A(0, "sentar", segura="tabuinha")])
    maria = F("maria_idosa", "maria", 1240, escala=1.45, olha=-1, visual={"cabelo": "#b8b2a8", "veu": "#4a6aa0", "manto": "#4a6aa0"},
              acoes=[A(0, "parado"), A(T.f(0.2), "falar", ate=T.f(0.6)), A(T.f(0.75), "pensar")])
    return S("casa_nazare", T, camera=cam(1.05, 1.12, 960, 560), tom="quente", atores=[lucas, maria], objetos=[
        O("coracao", x=1240, y=520, escala=0.8, t=T.p("coracao", padrao=0.7), frente=True),
    ])


def c_duas_cameras(T, com_cameras=False):
    jose = F("jose", "jose", 480, escala=1.35, olha=1, chao=930, acoes=[A(0, "parado"), A(T.f(0.3), "pensar")])
    maria = F("maria", "maria", 1440, escala=1.3, olha=-1, chao=930, acoes=[A(0, "parado"), A(T.f(0.5), "rezar")])
    objs = []
    if com_cameras:
        objs = [O("camera_antiga", x=300, y=560, escala=0.9, olha=1, t=0.2, frente=True),
                O("camera_antiga", x=1620, y=560, escala=0.9, olha=-1, t=0.5, frente=True),
                O("manjedoura", x=960, chao=930, escala=1.1, bebe=True, t=T.f(0.35))]
        jose["x"], maria["x"] = 700, 1220
    return S("duas_cameras", T, camera=cam(1.0, 1.04), atores=[jose, maria], objetos=objs)


def c_cafe(T):
    return S("aconchego", T, camera=cam(1.0, 1.1, 960, 560))


# ====================================================================== O MUNDO
def c_mapa_imperio(T):
    return S("mapa", T, mapa="imperio", destacar=["Roma", "Judeia"], camera=cam(1.0, 1.06, 900, 560),
             rotas=[{"pts": ["Roma", (19.0, 37.6), (28.0, 34.2), "Judeia"], "t0": T.p("roma", padrao=0.3), "t1": T.p("roma", padrao=0.3) + 2.2,
                     "cor": "#a8222a"}])


def c_augusto(T):
    aug = F("augusto", "augusto", 960, escala=1.55, olha=1, acoes=[A(0, "parado"), A(T.f(0.25), "acenar", ate=T.f(0.25) + 2.0)])
    sold = [F(f"sold{k}", "soldado", x, escala=1.4, olha=f, segura="lanca") for k, (x, f) in enumerate(((600, 1), (1320, -1)))]
    return S("roma", T, camera=cam(1.0, 1.1, 960, 560), atores=[aug] + sold)


def c_priene(T, palavras=True):
    t1 = T.p("salvador", padrao=0.55)
    t2 = T.p("boa", padrao=0.4)
    objs = [R("Inscrição de Priene · 9 a.C.", 960, 112, t=0.3, tam=40, fonte="Cardo")]
    if palavras:
        objs += [O("palavra", texto="ΕΥΑΓΓΕΛΙΑ", sub="boa notícia", x=960, y=560, tam=96, t=t2, frente=True),
                 O("palavra", texto="ΣΩΤΗΡ", sub="salvador", x=960, y=800, tam=96, t=t1, frente=True)]
    return S("pedra", T, camera=cam(1.0, 1.08, 960, 560), objetos=objs,
             linhas_gregas=["Η ΓΕΝΕΘΛΙΟΣ ΗΜΕΡΑ ΤΟΥ ΘΕΟΥ", "ΚΑΙΣΑΡ ΣΕΒΑΣΤΟΣ", "ΣΩΤΗΡΑ · ΕΥΑΓΓΕΛΙΑ"])


def c_herodes_trono(T, nervoso=False):
    her = F("herodes", "herodes", 960, escala=1.5, olha=1, chao=CH - 40,
            acoes=[A(0, "sentar", olhos="apertados", boca="reta"), A(T.f(0.55), "sentar", olhos="arregalados", boca="reta")])
    sold = [F(f"sold{k}", "soldado", x, escala=1.4, olha=f, segura="lanca") for k, (x, f) in enumerate(((560, 1), (1360, -1)))]
    return S("palacio", T, camera=cam(1.0, 1.12, 960, 520), atores=[her] + sold, tom="quente")


def c_porco(T):
    porco = B("porco", "porco", 1180, escala=1.6, olha=-1)
    aug = F("augusto", "augusto", 560, escala=1.45, olha=1, acoes=[A(0, "parado"), A(T.p("piada", padrao=0.25), "comemorar", ate=T.p("piada", padrao=0.25) + 2.2)])
    return S("palacio", T, trono=False, camera=cam(1.0, 1.08, 900, 560), atores=[aug, porco], objetos=[
        R("“Melhor ser porco de Herodes\ndo que filho dele”", 1180, 300, t=T.p("melhor", padrao=0.45), tam=50),
        R("Macróbio, Saturnais 2.4.11", 1180, 410, t=T.p("melhor", padrao=0.45) + 0.5, tam=36, fonte="Cardo", negrito=False),
    ])


def c_estrada_soldados(T):
    sold = [F(f"sold{k}", "soldado", 300 + k * 170, escala=1.25, olha=1, segura="lanca",
              acoes=[A(0, "andar", x1=860 + k * 160, ate=T.dur)]) for k in range(3)]
    aldeao = F("aldeao", "aldeao", 1500, escala=1.3, olha=-1, acoes=[A(0, "parado"), A(T.f(0.3), "tremer")])
    return S("estrada", T, luz="dia", camera=cam(1.0, 1.05), atores=sold + [aldeao])


def c_sinagoga(T):
    esc = F("escriba", "escriba", 640, escala=1.45, olha=1, segura="rolo", acoes=[A(0, "falar", ate=T.f(0.8))])
    ouv = [F("ouv1", "aldeao", 1180, escala=1.35, olha=-1), F("ouv2", "aldea", 1340, escala=1.3, olha=-1, acoes=[A(0, "rezar")]),
           F("ouv3", "menino", 1490, escala=1.3, olha=-1)]
    return S("templo", T, camera=cam(1.0, 1.08, 960, 560), atores=[esc] + ouv, objetos=[
        R("“Um rei da família de Davi”", 960, 220, t=T.p("rei", padrao=0.4), tam=50)])


# ====================================================================== ZACARIAS
def zac(T, x=760, **kw):
    a = F("zacarias", "zacarias", x, escala=1.5, olha=1, falas=T.fala("zacarias"))
    a.update(kw)
    return a


def anjo_t(T, x=1260, chao=CH - 40, **kw):
    a = F("anjo", "anjo", x, escala=1.5, olha=-1, chao=chao, falas=T.fala("anjo"))
    a.update(kw)
    return a


def c_templo_entra(T):
    return S("templo", T, camera=cam(1.0, 1.08, 960, 540), atores=[
        zac(T, 300, acoes=[A(0, "andar", x1=760, ate=min(4.0, T.f(0.5)))])])


def c_zacarias_isabel_casa(T):
    return S("casa_nazare", T, tom="quente", camera=cam(1.0, 1.08, 960, 560), atores=[
        F("zacarias", "zacarias", 820, escala=1.5, olha=1, acoes=[A(0, "parado", boca="triste")]),
        F("isabel", "isabel", 1100, escala=1.45, olha=-1, acoes=[A(0, "parado", boca="triste"), A(T.f(0.5), "chorar", ate=T.f(0.85))]),
    ])


def c_zacarias_incenso(T):
    return S("templo", T, camera=cam(1.15, 1.25, 960, 600), atores=[zac(T, 740, acoes=[A(0, "rezar")])], objetos=[
        O("particulas", x=960, chao=700, larg=500, alt=500, n=30, cor="#fff3c0", tam=2.5, sobe=14)])


def c_anjo_aparece(T):
    t_anjo = T.p("anjo", padrao=0.7)
    return S("templo", T, camera=cam(1.0, 1.0, 960, 560, movs=[M(t_anjo, 1.5, zoom=1.12, cx=1020)]), atores=[
        zac(T, 700, acoes=[A(0, "rezar"), A(t_anjo + 0.2, "susto")]),
        anjo_t(T, 1220, entra_t=t_anjo, acoes=[A(0, "parado")])], objetos=[
        O("brilho", x=1220, chao=560, raio=420, alfa=0.55, t=t_anjo),
        O("raios", x=1220, chao=480, escala=1.4, alfa=0.25, t=t_anjo)])


def c_anjo_fala_zac(T, close_em=None):
    camx = cam(1.05, 1.12, 980, 560) if close_em is None else close(close_em[0], 1.5, 1.7, close_em[1])
    return S("templo", T, camera=camx, atores=[
        zac(T, 720, acoes=[A(0, "rezar" if close_em is None else "parado")]),
        anjo_t(T, 1230, acoes=[A(0, "falar", ate=T.dur)])], objetos=[O("brilho", x=1230, chao=560, raio=380, alfa=0.45)])


def c_zac_duvida(T):
    return S("templo", T, camera=cam(1.4, 1.46, 1010, cabeca_y() + 120), atores=[
        zac(T, 760, acoes=[A(0, "ombros")]), anjo_t(T, 1260)], objetos=[O("brilho", x=1260, chao=560, raio=380, alfa=0.4)])


def c_gabriel_mudo(T):
    t_mudo = T.p("mudo", padrao=0.75)
    return S("templo", T, camera=cam(1.05, 1.1, 980, 560, movs=[M(t_mudo, 0.8, zoom=1.45, cx=900, cy=610)]), atores=[
        zac(T, 760, acoes=[A(0, "parado"), A(t_mudo + 0.3, "susto", boca="reta")]),
        anjo_t(T, 1240, acoes=[A(0, "falar", ate=t_mudo + 0.5)])], objetos=[O("brilho", x=1240, chao=560, raio=420, alfa=0.5)])


def c_zac_mimica(T):
    povo = [F(f"p{k}", tp, 1100 + k * 160, escala=1.3, olha=-1, acoes=[A(0, "parado"), A(T.f(0.45) + k * 0.3, "ombros")])
            for k, tp in enumerate(("aldeao", "aldea", "pastor3", "aldeao"))]
    z = F("zacarias", "zacarias", 640, escala=1.45, olha=1, chao=CH - 60,
          acoes=[A(0, "parado"), A(T.f(0.3), "acenar", ate=T.f(0.45)), A(T.f(0.45), "apontar", ate=T.f(0.6)),
                 A(T.f(0.6), "pular", ate=T.f(0.7)), A(T.f(0.7), "acenar", ate=T.f(0.9))])
    return S("patio_templo", T, multidao=True, camera=cam(1.0, 1.06, 960, 560), atores=[z] + povo, objetos=[
        O("balao", texto="?!", x=1260, y=320, tam=70, ponta=(1200, 420), t=T.f(0.5))])


def c_isabel_gravida(T):
    return S("casa_nazare", T, tom="quente", camera=cam(1.0, 1.1, 1000, 560), atores=[
        F("isabel", "isabel", 960, escala=1.5, olha=1, visual={"barrigudo": True}, acoes=[A(0, "parado"), A(T.f(0.4), "rezar", ate=T.f(0.85))]),
        F("zacarias", "zacarias", 1250, escala=1.45, olha=-1, acoes=[A(0, "parado", boca="reta")])])


# ====================================================================== ANUNCIACAO
def c_nazare_vila(T, maria=False, poco=False, luz="dia"):
    at = []
    if maria:
        at = [F("maria", "maria", 520, escala=1.25, olha=1, segura="jarro", acoes=[A(0, "andar", x1=860, ate=min(T.dur, 6))])]
    else:
        at = [F("v1", "aldeao", 420, escala=1.0, olha=1, acoes=[A(0, "andar", x1=800, ate=T.dur)]),
              F("v2", "aldea", 1500, escala=1.0, olha=-1, segura="jarro", acoes=[A(0, "andar", x1=1180, ate=T.dur)])]
    return S("nazare_ext", T, luz=luz, poco=poco, camera=cam(1.0, 1.1, 960, 520), atores=at)


def c_maria_jose_noivos(T):
    return S("nazare_ext", T, poco=True, poco_x=1500, camera=cam(1.05, 1.12, 900, 560), atores=[
        F("maria", "maria", 760, escala=1.45, olha=1, acoes=[A(0, "parado"), A(T.f(0.5), "acenar", ate=T.f(0.65))]),
        F("jose", "jose", 1100, escala=1.55, olha=-1, acoes=[A(0, "parado"), A(T.f(0.35), "acenar", ate=T.f(0.55))])], objetos=[
        O("coracao", x=930, y=430, escala=0.6, t=T.f(0.55), ate=T.f(0.85), frente=True)])


def c_noivado(T):
    return S("nazare_ext", T, uma_casa=False, camera=cam(1.0, 1.05, 960, 540), atores=[
        F("maria", "maria", 520, escala=1.3, olha=1), F("mae", "aldea", 380, escala=1.3, olha=1),
        F("jose", "jose", 1420, escala=1.4, olha=-1), F("pai", "aldeao", 1580, escala=1.35, olha=-1, visual={"barba": "#c8c2b8"})], objetos=[
        R("noivado = compromisso", 960, 300, t=T.f(0.15), tam=56), R("mas ainda em casas separadas", 960, 400, t=T.p("ainda", padrao=0.65), tam=46,
                                                                    negrito=False, italico=True)])


def c_poco(T):
    return S("nazare_ext", T, poco=True, poco_x=1060, luz="tarde", camera=cam(1.0, 1.12, 1000, 560), atores=[
        F("maria", "maria", 820, escala=1.4, olha=1, acoes=[A(0, "parado", segura="jarro")])], objetos=[
        R("tradição: perto do poço", 1250, 260, t=T.p("poco", padrao=0.35), tam=46),
        R("hoje, duas igrejas lembram o lugar", 1250, 360, t=T.p("igrejas", padrao=0.6), tam=44, negrito=False, italico=True)])


def maria_casa(T, x=640, **kw):
    a = F("maria", "maria", x, escala=1.5, olha=1, falas=T.fala("maria"))
    a.update(kw)
    return a


def c_anunciacao(T, close_em=None, maria_acao="parado", anjo_entra=False, luz_maria=False, rosto=None):
    camx = cam(1.0, 1.08, 960, 560) if close_em is None else close(*close_em)
    ac_m = A(0, maria_acao, **(rosto or {}))
    at = [maria_casa(T, 700, acoes=[ac_m])]
    if close_em is None:
        at.append(anjo_t(T, 1230, entra_t=(0.3 if anjo_entra else None), acoes=[A(0, "falar" if T.fala("anjo") else "parado", ate=T.dur)]))
        objs = [O("brilho", x=1230, chao=560, raio=420, alfa=0.5)]
    else:                                  # close so na Maria: a luz do anjo vem do lado
        objs = [O("brilho", x=1350, chao=560, raio=520, alfa=0.55)]
    if anjo_entra:
        objs.append(O("raios", x=1230, chao=480, escala=1.4, alfa=0.3, t=0.3))
    if luz_maria:
        objs += [O("raios", x=700, chao=300, escala=1.6, alfa=0.25, t=T.f(0.15)),
                 O("particulas", x=700, chao=900, larg=500, alt=700, n=36, cor="#fff3c0", tam=2.6, sobe=10, t=T.f(0.1))]
    return S("casa_nazare", T, camera=camx, atores=at, objetos=objs)


def c_comparacao(T, esq, dir_, rot_e, rot_d):
    e = F("e", esq[0], 560, escala=1.5, olha=1, acoes=[A(0, esq[1])], visual=esq[2] if len(esq) > 2 else {})
    d = F("d", dir_[0], 1360, escala=1.5, olha=-1, acoes=[A(0, dir_[1])], visual=dir_[2] if len(dir_) > 2 else {})
    t2 = T.f(0.45)
    return S("pergaminho", T, atores=[e, d], camera=cam(1.0, 1.04), objetos=[
        R(rot_e, 560, 230, t=0.4, tam=54), R(rot_d, 1360, 230, t=t2, tam=54)])


def c_maria_sim(T):
    return S("casa_nazare", T, camera=close(760, 1.5, 1.55, 60), atores=[
        maria_casa(T, 760, acoes=[A(0, "rezar")])], objetos=[O("brilho", x=1360, chao=560, raio=520, alfa=0.5),
                                                              O("raios", x=760, chao=260, escala=1.5, alfa=0.22)])


def c_maria_sozinha(T):
    return S("casa_nazare", T, camera=cam(1.15, 1.3, 1100, 560), atores=[
        maria_casa(T, 1100, olha=1, acoes=[A(0, "pensar"), A(T.f(0.6), "rezar")])], objetos=[
        O("particulas", x=1250, chao=900, larg=500, alt=600, n=30, tam=2.2, sobe=-6)])


# ====================================================================== JOSE
def jose_of(T, x=900, **kw):
    a = F("jose", "jose", x, escala=1.55, olha=1)
    a.update(kw)
    return a


def c_jose_oficina(T, rotulos=False):
    j = jose_of(T, 900, acoes=[A(0, "bater", segura="martelo")])
    objs = [O("mesa", x=1080, chao=CH, escala=1.2, rolo=False, lamparina=False, tinteiro=False, frente=True)]
    if rotulos:
        objs += [R("tékton = artesão", 960, 230, t=T.p("tekton", padrao=0.2), tam=60, fonte="Cardo"),
                 R("Séforis, a 6 km de Nazaré", 960, 330, t=T.p("seforis", padrao=0.65), tam=44, negrito=False, italico=True)]
    return S("oficina", T, camera=cam(1.0, 1.08, 960, 560), atores=[j], objetos=objs)


def c_jose_noticia(T):
    return S("oficina", T, tom="sombrio", camera=close(900, 1.55, 1.7, 80), atores=[
        jose_of(T, 900, acoes=[A(0, "parado"), A(T.f(0.3), "susto", ate=T.f(0.5)), A(T.f(0.5), "pensar")])])


def c_jose_noite(T):
    return S("casa_nazare", T, tom="interior_noite", luz_xy=(1180, 650), noite=True, camera=cam(1.1, 1.2, 900, 600), nicho_x=1650, atores=[
        jose_of(T, 860, acoes=[A(0, "pensar")])], objetos=[O("lamparina", x=1180, chao=700, escala=1.2),
                                                            O("brilho", x=1180, chao=680, raio=300, cor="#ffcf7a", alfa=0.35)])


def c_jose_dorme(T, anjo=False, entra=None, sonho=False):
    at = [jose_of(T, 760, acoes=[A(0, "sentar", olhos="fechados", boca="reta")])]
    objs = [O("zzz", x=800, y=480)]
    if anjo:
        te = T.p("anjo", padrao=0.6) if entra == "palavra" else (entra or 0.0)
        at.append(anjo_t(T, 1260, chao=CH - 60, entra_t=te, acoes=[A(0, "falar" if T.fala("anjo") else "parado", ate=T.dur)]))
        objs += [O("brilho", x=1260, chao=540, raio=460, alfa=0.5, t=te), O("raios", x=1260, chao=470, escala=1.3, alfa=0.25, t=te)]
    camx = cam(1.32, 1.38, 1010, 610) if sonho else cam(1.05, 1.12, 960, 580)
    return S("casa_nazare", T, tom="sonho" if sonho else "interior_noite", luz_xy=(960, 620), noite=True, camera=camx, atores=at, objetos=objs)


def c_yeshua(T):
    return S("pergaminho", T, camera=cam(1.0, 1.05), objetos=[
        O("texto", linhas=["Jesus"], x=960, y=280, tam=110, fonte="Cardo", negrito=True, t=0.2),
        O("texto", linhas=["em hebraico, Yeshua: “Deus salva”"], x=960, y=400, tam=62, italico=True, t=T.p("yeshua", padrao=0.15)),
        O("texto", linhas=["Emanuel"], x=960, y=640, tam=110, fonte="Cardo", negrito=True, t=T.p("emanuel", padrao=0.7)),
        O("texto", linhas=["“Deus conosco”"], x=960, y=760, tam=62, italico=True, t=T.p("emanuel", padrao=0.7) + 0.4)])


def c_jose_recebe(T):
    return S("casa_nazare", T, tom="quente", camera=cam(1.05, 1.12, 960, 560), atores=[
        F("jose", "jose", 1150, escala=1.55, olha=-1, acoes=[A(0, "parado"), A(T.f(0.15), "acenar", ate=T.f(0.35))]),
        maria_casa(T, 760, acoes=[A(0, "parado")])], objetos=[
        O("balao", texto="...", x=1240, y=330, tam=70, ponta=(1190, 420), t=T.p("palavra", padrao=0.65), frente=True)])


# ====================================================================== VISITA
def c_estrada_maria(T, luz="dia"):
    return S("estrada", T, luz=luz, deslize=40, camera=cam(1.0, 1.05), atores=[
        F("maria", "maria", 760, escala=1.35, olha=1, acoes=[A(0, "andar", x1=1160, ate=T.dur)]),
        F("tia", "aldea", 540, escala=1.3, olha=1, acoes=[A(0, "andar", x1=940, ate=T.dur)]),
        F("tio", "aldeao", 320, escala=1.35, olha=1, segura="cajado", acoes=[A(0, "andar", x1=720, ate=T.dur)])], objetos=[
        R("Ein Karem (tradição)", 960, 220, t=T.p("ein", padrao=0.6), tam=50)])


def c_isabel_pula(T):
    t_pulo = T.p("pulo", padrao=0.4)
    return S("nazare_ext", T, uma_casa=True, camera=cam(1.0, 1.1, 1000, 560), atores=[
        F("maria", "maria", 700, escala=1.45, olha=1, acoes=[A(0, "acenar", ate=T.f(0.3))]),
        F("isabel", "isabel", 1180, escala=1.45, olha=-1, visual={"barrigudo": True},
          acoes=[A(0, "parado"), A(t_pulo, "pular", ate=t_pulo + 0.8), A(t_pulo + 0.8, "susto", ate=t_pulo + 2.0), A(t_pulo + 2.0, "comemorar")])])


def c_isabel_fala(T):
    return S("nazare_ext", T, uma_casa=True, camera=cam(1.25, 1.35, 960, 600), atores=[
        F("maria", "maria", 780, escala=1.45, olha=1, acoes=[A(0, "parado")]),
        F("isabel", "isabel", 1140, escala=1.45, olha=-1, visual={"barrigudo": True}, falas=T.fala("isabel"), acoes=[A(0, "falar", ate=T.dur)])])


def c_magnificat(T, cantando=False):
    return S("estrada", T, luz="tarde", camera=cam(1.1, 1.3, 960, 600), atores=[
        F("maria", "maria", 960, escala=1.55, olha=1, falas=T.fala("maria"), acoes=[A(0, "cantar" if cantando else "parado")])], objetos=[
        O("particulas", x=960, chao=900, larg=1200, alt=800, n=40, cor="#ffe6a0", tam=2.8, sobe=14),
        O("brilho", x=960, chao=560, raio=500, cor="#ffd8a0", alfa=0.25)])


def c_joao_nome(T, isabel_fala=False):
    parentes = [F(f"par{k}", tp, x, escala=1.3, olha=-1 if x > 960 else 1, acoes=[A(0, "parado"), A(T.f(0.3) + k * 0.2, "apontar", ate=T.f(0.7))])
                for k, (tp, x) in enumerate((("aldeao", 1350), ("aldea", 1500), ("pastor3", 1640)))]
    isa = F("isabel", "isabel", 900, escala=1.45, olha=1, segura="bebe", falas=T.fala("isabel"),
            acoes=[A(0, "parado")] + ([A(0.1, "falar", ate=T.dur, segura="bebe")] if isabel_fala else []))
    z = F("zacarias", "zacarias", 650, escala=1.45, olha=1, acoes=[A(0, "parado", boca="reta")])
    return S("casa_nazare", T, tom="quente", camera=cam(1.0, 1.06, 1000, 560), atores=[z, isa] + parentes)


def c_tabuinha(T):
    t_boca = T.p("boca", padrao=0.75)
    return S("casa_nazare", T, tom="quente", camera=cam(1.15, 1.15, 860, 580, movs=[M(t_boca, 1.0, zoom=1.7, cx=780, cy=600)]), atores=[
        F("zacarias", "zacarias", 760, escala=1.5, olha=1, acoes=[A(0, "parado", segura="tabuinha"), A(t_boca, "susto", ate=t_boca + 1.2),
                                                                    A(t_boca + 1.2, "comemorar")])], objetos=[
        R("o nome dele é João", 900, 380, t=T.p("joao", padrao=0.5), tam=56, fonte="Cardo")])


def c_zac_louva(T):
    return S("casa_nazare", T, tom="quente", camera=close(800, 1.5, 1.6, 80), atores=[
        F("zacarias", "zacarias", 800, escala=1.5, olha=1, falas=T.fala("zacarias"), acoes=[A(0, "cantar")])], objetos=[
        O("raios", x=800, chao=280, escala=1.4, alfa=0.2)])


def c_zac_tagarela(T):
    return S("casa_nazare", T, tom="quente", camera=cam(1.0, 1.06, 960, 560), atores=[
        F("zacarias", "zacarias", 700, escala=1.45, olha=1, acoes=[A(0, "falar", ate=T.dur)]),
        F("isabel", "isabel", 980, escala=1.4, olha=-1, segura="bebe", acoes=[A(0, "parado"), A(T.f(0.5), "ombros", segura="bebe")]),
        F("par1", "aldeao", 1300, escala=1.35, olha=-1, acoes=[A(0, "parado"), A(T.f(0.4), "nariz", ate=T.f(0.8))]),
        F("par2", "aldea", 1480, escala=1.3, olha=-1, acoes=[A(0, "parado", olhos="fechados")])], objetos=[
        O("balao", texto="blá-blá-blá...", x=620, y=300, tam=50, ponta=(680, 420), t=T.f(0.2), frente=True)])


# ====================================================================== VIAGEM
def c_augusto_decreto(T):
    return S("roma", T, camera=cam(1.1, 1.2, 960, 600), atores=[
        F("augusto", "augusto", 860, escala=1.55, olha=1, acoes=[A(0, "parado", segura="pergaminho")]),
        F("escriba", "escriba", 1160, escala=1.45, olha=-1, acoes=[A(0, "parado", segura="rolo")])], objetos=[
        R("recenseamento", 960, 240, t=T.p("recenseamento", padrao=0.5), tam=60, fonte="Cardo")])


def c_arauto(T):
    return S("nazare_ext", T, camera=cam(1.0, 1.08, 960, 560), atores=[
        F("arauto", "soldado", 760, escala=1.5, olha=1, falas=T.fala("arauto"), acoes=[A(0, "falar", segura="rolo", ate=T.dur)]),
        F("v1", "aldeao", 1150, escala=1.3, olha=-1), F("v2", "aldea", 1300, escala=1.3, olha=-1),
        F("v3", "menino", 1440, escala=1.3, olha=-1), F("jose", "jose", 1600, escala=1.4, olha=-1, acoes=[A(0, "parado"), A(T.f(0.6), "pensar")])])


def c_linha_censo(T, interrog=False):
    marcas = [{"ano": -4, "rotulo": "Morte de\nHerodes", "t": T.p("herodes", padrao=0.5), "cor": "#6a2a8a"},
              {"ano": 6, "rotulo": "Censo de\nQuirino", "t": T.p("quirino", padrao=0.3), "alto": False}]
    if interrog:
        marcas = [dict(m, t=0) for m in marcas] + [{"de": -7, "ate": -4, "rotulo": "censo anterior? o debate continua", "t": T.f(0.4), "tam": 50}]
    return S("linha_tempo", T, marcas=marcas, camera=cam(1.0, 1.05))


def c_mapa_viagem(T):
    t0 = T.p("nazare", padrao=0.15)
    return S("mapa", T, mapa="israel", destacar=["Nazaré", "Belém"], cidades=["Nazaré", "Jerusalém", "Belém", "Jericó"],
             camera=cam(1.0, 1.06, 960, 540),
             rotas=[{"pts": ["Nazaré", "vale1", "vale2", "Jericó", "Jerusalém", "Belém"], "t0": t0, "t1": t0 + 5.0, "rotulo": "150 km",
                     "rotulo_xy": (1300, 640)}])


def c_viagem_estrada(T, luz="tarde"):
    return S("estrada", T, luz=luz, deslize=50, camera=cam(1.0, 1.06), atores=[
        F("jose", "jose", 900, escala=1.45, olha=1, segura="cajado", acoes=[A(0, "andar", x1=1100, ate=T.dur)]),
        F("maria", "maria", 650, escala=1.35, olha=1, visual={"barrigudo": True}, acoes=[A(0, "andar", x1=850, ate=T.dur)]),
        F("v1", "aldeao", 300, escala=1.3, olha=1, acoes=[A(0, "andar", x1=500, ate=T.dur)]),
        F("v2", "aldea", 1350, escala=1.25, olha=1, segura="jarro", acoes=[A(0, "andar", x1=1550, ate=T.dur)])])


def c_burrinho(T):
    return S("estrada", T, luz="tarde", camera=cam(1.2, 1.3, 1000, 640), atores=[
        F("jose", "jose", 640, escala=1.45, olha=1, segura="cajado"),
        F("maria", "maria", 820, escala=1.35, olha=1, visual={"barrigudo": True}),
        B("burro", "burro", 1180, escala=1.0, olha=-1, expressao="surpreso")], objetos=[
        R("Protoevangelho de Tiago\n(século II)", 1250, 420, t=T.p("livro", padrao=0.55), tam=46),
        R("na Bíblia? não", 1250, 560, t=T.p("biblia", padrao=0.35), tam=44, negrito=False, italico=True)])


def c_boi(T):
    return S("casa_belem", T, arco_x=560, camera=cam(1.2, 1.3, 1000, 680), atores=[
        B("burro", "burro", 1250, escala=1.0, olha=-1), B("boi", "boi", 760, escala=1.0, olha=1)], objetos=[
        O("manjedoura", x=1000, chao=CH, escala=1.0),
        R("Isaías 1:3", 1000, 330, t=T.p("isaias", padrao=0.4), tam=50, fonte="Cardo"),
        R("“o boi conhece o seu dono, e o jumento, a manjedoura”", 1000, 430, t=T.p("conhece", padrao=0.6), tam=38, negrito=False, italico=True)])


def c_davi(T):
    return S("nazare_ext", T, luz="dia", camera=cam(1.0, 1.08, 960, 560), atores=[
        F("davi", "menino", 820, escala=1.45, olha=1, segura="cajado", acoes=[A(0, "parado"), A(T.f(0.5), "acenar", ate=T.f(0.7))]),
        B("ovelha", "o1", 1100, escala=1.1, olha=-1, pastando=True), B("ovelha", "o2", 1300, escala=1.0, olha=1),
        B("ovelha", "o3", 560, escala=0.95, olha=1, pastando=True)], objetos=[
        R("Davi, o pastorzinho", 960, 240, t=T.p("davi", padrao=0.3), tam=54)])


def c_miqueias(T):
    return S("pergaminho", T, camera=cam(1.0, 1.05), objetos=[
        O("texto", linhas=["“E você, Belém, pequena", "entre as cidades de Judá,", "de você sairá aquele", "que vai governar Israel.”"],
          x=960, y=330, tam=76, italico=True, passo=0.7, t=T.p("voce", padrao=0.3)),
        O("texto", linhas=["Miqueias 5:2"], x=960, y=800, tam=56, fonte="Cardo", negrito=True, t=T.f(0.6))])


def c_casa_do_pao(T):
    return S("pergaminho", T, camera=cam(1.0, 1.08), objetos=[
        O("paes", x=960, chao=760, escala=1.1),
        O("texto", linhas=["Beit Lechem"], x=960, y=260, tam=100, fonte="Cardo", negrito=True, t=0.2),
        O("texto", linhas=["“casa do pão”"], x=960, y=380, tam=72, italico=True, t=T.p("casa", padrao=0.5))])


# ====================================================================== NASCIMENTO
def c_belem_chegada(T):
    return S("belem_ext", T, luz="tarde", camera=cam(1.0, 1.08, 960, 540), atores=[
        F("jose", "jose", 500, escala=1.1, olha=1, segura="cajado", acoes=[A(0, "andar", x1=760, ate=T.dur)]),
        F("maria", "maria", 360, escala=1.0, olha=1, visual={"barrigudo": True}, acoes=[A(0, "andar", x1=620, ate=T.dur)])])


def c_palco_estalagem(T, triste=False):
    t_sem = T.p("vaga", padrao=0.8)
    dono = F("dono", "aldeao", 1250, escala=1.35, olha=-1, visual={"barba": "#2a2018", "roupa": "#6a5a7a"},
             acoes=[A(0, "parado"), A(t_sem - 0.3, "protesto", ate=t_sem + 1.5)] if not triste else [A(0, "chorar")])
    objs = [O("placa", texto="NÃO TEM\nVAGA", x=1480, chao=CH, escala=1.0, t=(t_sem - 0.4 if not triste else 0),
              cai=(T.f(0.45) if triste else None), cai_lado=1)]
    if triste:
        objs.append(R("não está na Bíblia", 960, 250, t=0.3, tam=58, cor="#a8222a"))
    return S("palco", T, camera=cam(1.0, 1.06, 960, 560), atores=[
        F("jose", "jose", 700, escala=1.35, olha=1, segura="cajado", acoes=[A(0, "parado"), A(T.f(0.2), "bater", ate=T.f(0.45))]),
        F("maria", "maria", 520, escala=1.25, olha=1, visual={"barrigudo": True}), dono], objetos=objs)


def c_chegada_parentes(T):
    return S("casa_belem", T, tom="quente", camera=cam(1.0, 1.06, 960, 560), atores=[
        F("jose", "jose", 1180, escala=1.5, olha=-1, segura="cajado"),
        F("maria", "maria", 1380, escala=1.4, olha=-1, visual={"barrigudo": True}),
        F("par1", "aldeao", 780, escala=1.45, olha=1, acoes=[A(0, "acenar", ate=T.f(0.5))]),
        F("par2", "aldea", 600, escala=1.4, olha=1, acoes=[A(0, "parado"), A(T.f(0.3), "acenar", ate=T.f(0.6))])])


def c_kataluma(T, pandocheion=False):
    objs = [O("texto", linhas=["κατάλυμα"], x=560 if pandocheion else 960, y=330, tam=120, fonte="Cardo", t=0.2),
            O("texto", linhas=["katáluma"], x=560 if pandocheion else 960, y=440, tam=60, italico=True, t=0.5),
            O("texto", linhas=["cômodo de hóspedes"], x=560 if pandocheion else 960, y=560, tam=64, negrito=True, t=T.p("sala", padrao=0.45)),
            O("texto", linhas=["(Lucas 22:11 · a sala da Última Ceia)"], x=560 if pandocheion else 960, y=650, tam=44, italico=True,
              t=T.p("ceia", padrao=0.75))]
    if pandocheion:
        objs = objs[:3] + [O("texto", linhas=["πανδοχεῖον"], x=1360, y=330, tam=120, fonte="Cardo", t=T.p("pandocheion", padrao=0.3)),
                           O("texto", linhas=["pandocheion"], x=1360, y=440, tam=60, italico=True, t=T.p("pandocheion", padrao=0.3) + 0.3),
                           O("texto", linhas=["hospedaria"], x=1360, y=560, tam=64, negrito=True, t=T.p("pandocheion", padrao=0.3) + 0.6),
                           O("texto", linhas=["(Lucas 10:34 · o bom samaritano)"], x=1360, y=650, tam=44, italico=True,
                             t=T.p("samaritano", padrao=0.5))]
    return S("pergaminho", T, camera=cam(1.0, 1.05), objetos=objs)


def c_casa_cheia(T):
    return S("casa_belem", T, tom="quente", camera=cam(1.05, 1.0, 700, 560, movs=[M(T.p("cheio", padrao=0.6), 1.5, zoom=1.35, cx=430, cy=560)]),
             atores=[F("jose", "jose", 900, escala=1.5, olha=-1, acoes=[A(0, "parado"), A(T.p("cheio", padrao=0.6), "ombros")]),
                     F("maria", "maria", 1100, escala=1.4, olha=-1, visual={"barrigudo": True}),
                     F("par1", "aldeao", 640, escala=1.45, olha=1, acoes=[A(0, "parado"), A(T.p("cheio", padrao=0.6), "apontar", olha=-1, ate=T.dur)])],
             objetos=[R("cômodo de hóspedes: cheio", 330, 250, t=T.p("cheio", padrao=0.6) + 0.5, tam=46)])


def c_casa_corte(T):
    tl = lambda w, p: T.p(w, padrao=p)
    at = [F("f1", "aldeao", 1080, escala=0.75, chao=760, olha=1, acoes=[A(0, "sentar")]),
          F("f2", "aldea", 1250, escala=0.72, chao=760, olha=-1, acoes=[A(0, "sentar")]),
          F("f3", "menino", 1400, escala=0.75, chao=760, olha=-1),
          B("boi", "boi", 420, escala=0.6, chao=840, olha=1), B("burro", "burro", 560, escala=0.55, chao=840, olha=1),
          B("ovelha", "ov", 330, escala=0.55, chao=840, olha=1)]
    for k, tp in enumerate(("aldeao", "aldea", "pastor3", "aldea", "aldeao")):
        at.append(F(f"h{k}", tp, 1060 + k * 125, escala=0.5, chao=548, olha=1 if k % 2 else -1))
    objs = [R("cômodo de hóspedes (cheio)", 1330, 345, t=0.3, tam=38),
             R("família", 1270, 640, t=tl("casas", 0.15), tam=40),
             R("animais", 450, 640, t=tl("animais", 0.3), tam=40),
             R("manjedouras", 730, 650, t=tl("manjedouras", 0.5), tam=40, seta=(730, 770)),
             R("tradição do séc. II: uma gruta", 960, 150, t=tl("gruta", 0.8), tam=40, negrito=False, italico=True)]
    return S("casa_corte", T, camera=cam(1.0, 1.04), atores=at, objetos=objs)


def c_belem_interior(T, bebe_manjedoura=False, maria_ajoelha=False, jose_lamp=True, close_bebe=False, zoom_lento=False):
    at = [F("maria", "maria", 760, escala=1.5, olha=1, acoes=[A(0, "rezar", boca="feliz") if maria_ajoelha else A(0, "parado")]),
          F("jose", "jose", 1250, escala=1.55, olha=-1, segura="lampada" if jose_lamp else None),
          B("burro", "burro", 1620, escala=1.05, olha=-1), B("boi", "boi", 380, escala=1.0, olha=1)]
    objs = [O("manjedoura", x=1000, chao=CH, escala=1.1, bebe=bebe_manjedoura)]
    camx = cam(1.0, 1.08, 960, 560)
    if close_bebe:
        camx = cam(1.6, 1.75, 1000, 760)
    elif zoom_lento:
        camx = cam(1.0, 1.25, 1000, 640)
    return S("casa_belem", T, tom="quente", camera=camx, atores=at, objetos=objs)


def c_maria_colo(T):
    return S("casa_belem", T, tom="quente", camera=cam(1.3, 1.45, 900, 600), atores=[
        F("maria", "maria", 820, escala=1.5, olha=1, segura="bebe"),
        F("jose", "jose", 1140, escala=1.55, olha=-1,
          acoes=[A(0, "parado"), A(T.f(0.45), "nariz", ate=T.f(0.65)), A(T.f(0.65), "ombros", ate=T.f(0.85)), A(T.f(0.85), "parado")])])


def c_ceu_verbo(T):
    return S("ceu_estrelado", T, horizonte="casa", estrela=True, estrela_xy=(970, 330), camera=cam(1.6, 1.0, 970, 780))


# ====================================================================== PASTORES
def pastores(T, p1_acoes=None, p2_acoes=None, p3=True, x1=760, x2=1000, fogo=True, anjo=False, t_anjo=0.0, z=None, luz_anjo=1.0):
    at = [F("pastor1", "pastor1", x1, escala=1.45, olha=1, segura="cajado", falas=T.fala("pastor1"), acoes=p1_acoes or [A(0, "parado")]),
          F("pastor2", "pastor2", x2, escala=1.45, olha=-1, falas=T.fala("pastor2"), acoes=p2_acoes or [A(0, "sentar")])]
    if p3:
        at.append(F("pastor3", "pastor3", 470, escala=1.35, olha=1, acoes=[A(0, "sentar")]))
    at += [B("ovelha", "o1", 1350, escala=1.0, olha=-1, pastando=True), B("ovelha", "o2", 1520, escala=0.95, olha=1),
           B("ovelha", "o3", 1680, escala=0.9, olha=-1, pastando=True), B("ovelha", "o4", 260, escala=0.85, olha=1)]
    objs = [O("fogueira", x=880, chao=CH, escala=1.0)] if fogo else []
    objs.append(O("brilho", x=880, chao=820, raio=380, cor="#ffb860", alfa=0.35))
    if anjo:
        at.append(F("anjo", "anjo", 1300, escala=1.45, olha=-1, chao=640, entra_t=t_anjo, falas=T.fala("anjo"),
                    acoes=[A(0, "falar" if T.fala("anjo") else "parado", ate=T.dur)]))
        objs += [O("brilho", x=1300, chao=330, raio=700 * luz_anjo, cor="#fff3c4", alfa=0.6, t=t_anjo),
                 O("raios", x=1300, chao=260, escala=2.0, alfa=0.3, t=t_anjo)]
    return S("campos_noite", T, tom="noite", camera=z or cam(1.0, 1.06, 960, 560), atores=at, objetos=objs)


def c_pastores_largo(T):
    return pastores(T, p1_acoes=[A(0, "aquecer")], p2_acoes=[A(0, "sentar")], z=cam(1.0, 1.1, 960, 520))


def c_pastores_simples(T):
    return pastores(T, p1_acoes=[A(0, "parado"), A(T.f(0.5), "ombros")], p2_acoes=[A(0, "sentar", olhos="fechados")],
                    z=cam(1.2, 1.3, 860, 600))


def c_cordeiro(T):
    return S("campos_noite", T, tom="noite", camera=cam(1.3, 1.45, 900, 620), atores=[
        F("pastor1", "pastor1", 900, escala=1.5, olha=1, segura="cordeiro"),
        B("ovelha", "o1", 1250, escala=1.0, olha=-1)], objetos=[
        O("fogueira", x=640, chao=CH, escala=0.9), O("brilho", x=640, chao=820, raio=380, cor="#ffb860", alfa=0.35),
        R("“o Cordeiro de Deus”", 1200, 360, t=T.p("cordeiro", padrao=0.75), tam=50, italico=True),
        R("João 1:29", 1200, 460, t=T.p("cordeiro", padrao=0.75) + 0.4, tam=40, fonte="Cardo")])


def c_pastores_olham(T):
    return pastores(T, p1_acoes=[A(0, "parado"), A(T.f(0.55), "procurar")], p2_acoes=[A(0, "sentar")], z=cam(1.0, 1.06, 960, 560))


def c_acorda(T):
    return pastores(T, x1=820, x2=1040, p3=False, z=cam(1.5, 1.6, 930, 620),
                    p1_acoes=[A(0, "furtivo"), A(T.f(0.3), "apontar", ate=T.dur)],
                    p2_acoes=[A(0, "sentar", olhos="fechados")])


def c_que_luz(T):
    return pastores(T, x1=820, x2=1040, p3=False, z=cam(1.6, 1.7, 1000, 640),
                    p1_acoes=[A(0, "apontar")], p2_acoes=[A(0, "sentar", olhos="apertados")])


def c_anjo_pastores(T, entra=True, ajoelham=False):
    t_a = 0.4 if entra else 0.0
    p1 = [A(0, "parado"), A(t_a + 0.3, "tremer")] if not ajoelham else [A(0, "rezar")]
    p2 = [A(0, "sentar"), A(t_a + 0.4, "susto")] if not ajoelham else [A(0, "rezar")]
    return pastores(T, p1_acoes=p1, p2_acoes=p2, anjo=True, t_anjo=t_a, fogo=True, z=cam(1.0, 1.08, 1000, 520, tremor=2 if entra else 0))


def c_priene_volta(T):
    return c_priene(T)


def c_anjo_sinal(T):
    s = c_anjo_pastores(T, entra=False, ajoelham=True)
    s["objetos"].append(O("manjedoura", x=1300, chao=860, escala=0.8, bebe=True, t=T.p("manjedoura", padrao=0.7), frente=True))
    return s


def c_pastores_sorriem(T):
    return pastores(T, p1_acoes=[A(0, "parado"), A(T.f(0.6), "comemorar")], p2_acoes=[A(0, "parado"), A(T.f(0.65), "acenar")],
                    z=cam(1.25, 1.35, 920, 600))


def c_coro(T, cantam=False):
    s = pastores(T, p1_acoes=[A(0, "rezar")], p2_acoes=[A(0, "rezar")], anjo=True, t_anjo=0, z=cam(1.0, 1.0, 960, 520, movs=[M(0.5, 3.0, zoom=0.92, cy=500)]))
    s["objetos"].append(O("anjinhos", n=30, x0=80, x1=1840, y0=40, y1=430, t=0.2, cantam=cantam))
    return s


def c_escuro(T):
    return pastores(T, p1_acoes=[A(0, "parado", olhos="arregalados")], p2_acoes=[A(0, "parado", olhos="arregalados")], fogo=True,
                    z=cam(1.15, 1.2, 940, 600))


def c_dialogo_pastores(T, falante):
    z = cam(1.7, 1.75, 860 if falante == "pastor1" else 1040, 640)
    return pastores(T, x1=820, x2=1060, p3=False, z=z,
                    p1_acoes=[A(0, "falar" if falante == "pastor1" else "parado", ate=T.dur)],
                    p2_acoes=[A(0, "parado" if falante == "pastor1" else "falar", ate=T.dur)])


def c_ovelhas_se_viram(T):
    s = c_dialogo_pastores(T, "pastor1")
    s["camera"] = cam(1.2, 1.25, 1150, 620)
    s["atores"].append(B("ovelha", "o5", 1300, escala=1.05, olha=-1, chao=CH))
    s["objetos"].append(O("balao", texto="?", x=1340, y=520, tam=70, ponta=(1310, 600), t=T.f(0.55), frente=True))
    return s


def c_pastores_correm(T):
    return S("belem_ext", T, luz="noite", estrela=False, camera=cam(1.0, 1.06), atores=[
        F("pastor1", "pastor1", 200, escala=1.2, olha=1, segura="cajado", acoes=[A(0, "andar", x1=1100, ate=T.f(0.6))]),
        F("pastor2", "pastor2", 60, escala=1.2, olha=1, acoes=[A(0.4, "andar", x1=920, ate=T.f(0.65))]),
        F("pastor3", "pastor3", -80, escala=1.15, olha=1, acoes=[A(0.8, "andar", x1=760, ate=T.f(0.7))])])


def c_pastores_adoram(T):
    s = c_belem_interior(T, bebe_manjedoura=True, maria_ajoelha=False, jose_lamp=True)
    s["atores"] = [a for a in s["atores"] if a["id"] not in ("burro",)] + [
        F("pastor1", "pastor1", 1450, escala=1.45, olha=-1, acoes=[A(0, "rezar")]),
        F("pastor2", "pastor2", 1640, escala=1.45, olha=-1, acoes=[A(0, "rezar")])]
    return s


def c_pastores_contam(T):
    return S("belem_ext", T, luz="madrugada", camera=cam(1.0, 1.06), atores=[
        F("pastor1", "pastor1", 760, escala=1.3, olha=1, acoes=[A(0, "acenar", ate=T.f(0.5)), A(T.f(0.5), "apontar")]),
        F("v1", "aldeao", 1080, escala=1.25, olha=-1, acoes=[A(0, "parado"), A(T.f(0.4), "susto")]),
        F("v2", "aldea", 1230, escala=1.2, olha=-1, acoes=[A(0, "parado"), A(T.f(0.6), "comemorar")]),
        F("pastor2", "pastor2", 560, escala=1.3, olha=1, acoes=[A(0, "acenar")])])


def c_maria_guarda(T):
    return S("casa_belem", T, tom="quente", camera=cam(1.6, 1.75, 860, 600), atores=[
        F("maria", "maria", 860, escala=1.5, olha=1, segura="bebe", acoes=[A(0, "parado", olhos="fechados")])], objetos=[
        O("coracao", x=860, y=520, escala=0.7, t=T.p("coracao", padrao=0.7), frente=True)])


# ====================================================================== TEMPLO
def c_nome_jesus(T):
    return S("casa_belem", T, tom="quente", camera=cam(1.2, 1.3, 900, 600), atores=[
        F("maria", "maria", 820, escala=1.5, olha=1, segura="bebe"), F("jose", "jose", 1140, escala=1.55, olha=-1)], objetos=[
        R("Jesus", 980, 300, t=T.p("jesus", padrao=0.7), tam=80, fonte="Cardo")])


def c_familia_templo(T):
    return S("patio_templo", T, multidao=True, camera=cam(1.0, 1.08), atores=[
        F("jose", "jose", 500, escala=1.4, olha=1, acoes=[A(0, "andar", x1=880, ate=T.dur)]),
        F("maria", "maria", 340, escala=1.3, olha=1, segura="bebe", acoes=[A(0, "andar", x1=720, ate=T.dur, segura="bebe")])])


def c_pombinhos(T):
    return S("templo", T, camera=cam(1.2, 1.3, 900, 620), atores=[
        F("jose", "jose", 900, escala=1.55, olha=1, segura="pombas"), F("maria", "maria", 680, escala=1.45, olha=1, segura="bebe")], objetos=[
        R("oferta dos pobres", 1300, 300, t=T.p("pobres", padrao=0.85), tam=54), R("Levítico 12:8", 1300, 400, t=T.p("rolinhas", padrao=0.3), tam=40,
                                                                                 fonte="Cardo")])


def c_simeao(T, segura=False, fala_maria=False, sombrio=False):
    sim = F("simeao", "simeao", 1000, escala=1.5, olha=-1 if fala_maria else 1, falas=T.fala("simeao"),
            acoes=[A(0, ("falar" if fala_maria else "rezar") if not segura else "parado", segura=("bebe" if segura else None))])
    at = [sim]
    if segura or fala_maria:
        at += [F("maria", "maria", 700, escala=1.45, olha=1), F("jose", "jose", 520, escala=1.5, olha=1)]
    objs = [O("raios", x=1000, chao=200, escala=1.6, alfa=0.22)] if segura and not sombrio else []
    camx = cam(1.0, 1.08, 900, 560) if not segura else cam(1.45, 1.55, 960, 600)
    if fala_maria:
        camx = cam(1.3, 1.4, 820, 600)
    return S("templo", T, tom="sombrio" if sombrio else None, camera=camx, atores=at, objetos=objs)


def c_ana(T):
    return S("patio_templo", T, multidao=True, camera=cam(1.0, 1.08), atores=[
        F("ana", "ana", 760, escala=1.45, olha=1, acoes=[A(0, "falar", ate=T.dur)]),
        F("v1", "aldeao", 1100, escala=1.35, olha=-1), F("v2", "aldea", 1260, escala=1.3, olha=-1, acoes=[A(0, "parado"), A(T.f(0.5), "comemorar")]),
        F("maria", "maria", 520, escala=1.35, olha=1, segura="bebe")], objetos=[
        R("Ana, a profetisa", 960, 250, t=T.p("ana", padrao=0.6), tam=50)])


# ====================================================================== MAGOS
def magos_camelos(T, luz="noite", estrela=True, andando=True, x0=600, rot=None, zig=False, deslize=30):
    at = []
    for k in range(3):
        x = x0 - k * 330
        at.append(B("camelo", f"cam{k}", x, escala=1.05, olha=1, chao=CH + 20,
                    acoes=[A(0, "andar", x1=x + 420, ate=T.dur)] if andando else []))
        at.append(F(f"mago{k + 1}", f"mago{k + 1}", x, escala=1.1, olha=1, chao=CH - 200,
                    acoes=[A(0, "sentar", x1=x + 420, ate=T.dur)] if andando else [A(0, "sentar")]))
    return S("deserto", T, luz=luz, estrela=estrela, zigurate=zig, deslize=deslize, camera=cam(1.0, 1.06, 900, 540), atores=at,
             objetos=rot or [])


def c_magos_reis(T):
    t_reis = T.p("reis", padrao=0.4)
    t_tres = T.p("tres", padrao=0.65)
    at = [F(f"mago{k}", f"mago{k}", 560 + (k - 1) * 400, escala=1.5, olha=1 if k < 3 else -1, visual={"coroa": True},
            acoes=[A(0, "parado")]) for k in (1, 2, 3)]
    return S("deserto", T, luz="tarde", camera=cam(1.0, 1.06), atores=at, objetos=[
        R("reis?", 760, 250, t=t_reis, tam=64, risco=t_reis + 0.8), R("três?", 1160, 250, t=t_tres, tam=64, risco=t_tres + 0.8)])


def c_magos_nomes(T):
    t_nomes = T.p("gaspar", padrao=0.5)
    at = [F(f"mago{k}", f"mago{k}", 560 + (k - 1) * 400, escala=1.5, olha=1 if k < 3 else -1, acoes=[A(0, "parado")]) for k in (1, 2, 3)]
    objs = [O("presentes", x=960, chao=CH + 30, escala=0.9, frente=True)]
    for k, nome in enumerate(("Gaspar", "Melchior", "Baltasar")):
        objs.append(R(nome, 560 + k * 400, 300, t=t_nomes + k * 0.5, tam=52, fonte="Cardo"))
    objs.append(R("nomes: só uns 500 anos depois", 960, 150, t=T.p("quinhentos", padrao=0.8), tam=46, negrito=False, italico=True))
    return S("deserto", T, luz="tarde", camera=cam(1.0, 1.05), atores=at, objetos=objs)


def c_magos_estudam(T):
    return S("deserto", T, luz="noite", zigurate=True, palmeiras=False, camera=cam(1.0, 1.1, 960, 500), atores=[
        F("mago1", "mago1", 700, escala=1.45, olha=1, segura="rolo", acoes=[A(0, "parado"), A(T.f(0.4), "apontar", ate=T.f(0.8))]),
        F("mago2", "mago2", 960, escala=1.45, olha=1, acoes=[A(0, "procurar")]),
        F("mago3", "mago3", 1240, escala=1.4, olha=-1, segura="tabuinha")], objetos=[
        R("Pérsia ou Babilônia", 960, 160, t=T.p("persia", padrao=0.35), tam=50)])


def c_camelo(T):
    return S("deserto", T, luz="tarde", camera=cam(1.2, 1.3, 1000, 640), atores=[
        B("camelo", "cam", 1000, escala=1.2, olha=-1)], objetos=[
        R("Isaías 60:6 · Salmo 72:10", 1000, 420, t=T.p("isaias", padrao=0.6), tam=46, fonte="Cardo"),
        R("camelos em Mateus? não", 1000, 520, t=T.p("mateus", padrao=0.25), tam=44, negrito=False, italico=True)])


def c_conjuncao(T):
    return S("ceu_estrelado", T, horizonte="morros", camera=cam(1.0, 1.08, 960, 500),
             planetas={"jupiter": ((640, 360), (930, 330)), "saturno": ((1300, 300), (1000, 330)), "t0": T.f(0.2), "t1": T.f(0.85)},
             objetos=[R("7 a.C.", 960, 200, t=T.p("sete", padrao=0.7), tam=60, fonte="Cardo"),
                      R("Kepler, 1606", 420, 200, t=T.p("kepler", padrao=0.2), tam=44, fonte="Cardo", negrito=False)])


def c_cometa(T):
    return S("ceu_estrelado", T, horizonte="morros", cometa=True, cometa_xy=(1250, 300), camera=cam(1.0, 1.06, 960, 500),
             planetas={"jupiter": ((930, 330), (930, 330)), "saturno": ((1000, 330), (1000, 330)), "t0": 0, "t1": 1, "nomes": False},
             objetos=[R("planeta dos reis", 930, 450, t=T.p("reis", padrao=0.2), ate=T.p("cometa", padrao=0.5) - 0.3, tam=44),
                      R("cometa ou estrela nova · China, c. 5 a.C.", 1100, 160, t=T.p("cometa", padrao=0.5), tam=44)])


def c_estrela_jaco(T):
    return magos_camelos(T, luz="noite", estrela=True, andando=False, x0=1100, deslize=0,
                         rot=[R("“Uma estrela sairá de Jacó”", 1450, 330, t=T.p("estrela", padrao=0.5), tam=50, italico=True),
                              R("Números 24:17", 1450, 420, t=T.p("estrela", padrao=0.5) + 0.4, tam=40, fonte="Cardo")])


def c_mapa_magos(T):
    t0 = T.p("babilonia", padrao=0.1)
    return S("mapa", T, mapa="regiao", destacar=["Babilônia", "Jerusalém"], cidades=["Babilônia", "Jerusalém", "Damasco"],
             camera=cam(1.0, 1.06), rotas=[{"pts": ["Babilônia", "Mari", "Palmira", "Damasco", "Jerusalém"], "t0": t0, "t1": t0 + 5.0,
                                            "rotulo": "+ de 1.000 km", "rotulo_xy": (1250, 640)}])


def c_magos_palacio(T, fala=False, herodes_cara=None):
    mag = [F(f"mago{k}", f"mago{k}", 380 + (k - 1) * 170, escala=1.45, olha=1, falas=(T.fala("mago") if k == 1 else None),
             acoes=[A(0, "falar" if (fala and k == 1) else "parado", ate=T.dur)]) for k in (1, 2, 3)]
    her_acoes = [A(0, "sentar", olhos="apertados", boca="reta")]
    if herodes_cara == "susto":
        her_acoes = [A(0, "sentar"), A(T.f(0.45), "sentar", olhos="arregalados", boca="o")]
    her = F("herodes", "herodes", 1220, escala=1.5, olha=-1, chao=CH - 40, acoes=her_acoes)
    return S("palacio", T, trono_x=1220, tom="quente", camera=cam(1.0, 1.06, 900, 540), atores=mag + [her])


def c_herodes_close(T, nervoso=True):
    t1 = T.f(0.4)
    return S("palacio", T, trono_x=960, tom="quente", camera=close(960, 1.5, 1.9, 0, chao=CH - 40),
             atores=[F("herodes", "herodes", 960, escala=1.5, olha=-1, chao=CH - 40,
                       acoes=[A(0, "sentar", olhos="apertados", boca="reta"), A(t1, "sentar", olhos="arregalados", boca="o")])],
             objetos=[O("balao", texto="!!", x=1150, y=330, tam=60, ponta=(1060, 400), t=t1, frente=True)] if nervoso else [])


def c_corte_treme(T):
    s = c_herodes_trono(T)
    s["camera"] = cam(1.0, 1.04, 960, 520, tremor=3)
    s["atores"][0]["acoes"] = [A(0, "sentar"), A(T.f(0.2), "protesto")]
    s["atores"] += [F("c1", "escriba", 520, escala=1.35, olha=1, acoes=[A(0, "tremer")]),
                    F("c2", "aldeao", 1420, escala=1.3, olha=-1, visual={"roupa": "#7a2a4a"}, acoes=[A(0, "tremer")])]
    return s


def c_escribas(T, fala=False):
    her = F("herodes", "herodes", 1300, escala=1.5, olha=-1, chao=CH - 40, acoes=[A(0, "sentar")])
    esc = [F("esc1", "escriba", 660, escala=1.45, olha=1, segura="rolo", falas=T.fala("arauto"),
             acoes=[A(0, "falar" if fala else "parado", segura="rolo", ate=T.dur)]),
           F("esc2", "escriba", 480, escala=1.4, olha=1, visual={"manto": "#6a4a2a", "turbante": "#d8c8a0"}),
           F("sac", "zacarias", 860, escala=1.45, olha=1, visual={"barba": "#8a8a8a"})]
    return S("palacio", T, trono_x=1300, tom="quente", camera=cam(1.0, 1.06, 960, 540), atores=esc + [her])


def c_herodes_segredo(T, fala=False):
    her = F("herodes", "herodes", 1060, escala=1.5, olha=-1, falas=T.fala("herodes"),
            acoes=[A(0, "furtivo" if not fala else "falar", ate=T.dur)])
    mag = [F(f"mago{k}", f"mago{k}", 520 + (k - 1) * 150, escala=1.45, olha=1) for k in (1, 2, 3)]
    return S("palacio", T, trono=False, tom="quente", camera=cam(1.3, 1.4, 900, 600), atores=mag + [her])


def c_spoiler(T):
    return S("palacio", T, trono_x=960, tom="sombrio", camera=cam(1.9, 2.1, 960, 560),
             atores=[F("herodes", "herodes", 960, escala=1.5, olha=1, chao=CH - 40, acoes=[A(0, "sentar", olhos="apertados", boca="dentes")])],
             objetos=[R("SPOILER", 1260, 430, t=0.1, tam=70, cor="#a8222a", fonte="Anton", negrito=False, ang=-6)])


def c_estrela_guia(T):
    s = magos_camelos(T, luz="noite", estrela=True, andando=True, x0=700)
    s["estrela_xy"] = (1300, 200)
    return s


def c_magos_casa(T, ajoelham=False, rotulo_meses=True):
    mag = [F(f"mago{k}", f"mago{k}", 1150 + (k - 1) * 170, escala=1.45, olha=-1, acoes=[A(0, "rezar" if ajoelham else "parado")])
           for k in (1, 2, 3)]
    objs = []
    if rotulo_meses:
        objs.append(R("uma casa · meses depois", 960, 230, t=T.p("casa", padrao=0.25), tam=50))
    if ajoelham:
        objs.append(O("presentes", x=1000, chao=CH + 20, escala=0.75, t=T.p("tesouros", padrao=0.6), frente=True))
    return S("casa_belem", T, tom="quente", lamp_xy=(1650, 455), camera=cam(1.0, 1.06, 960, 560), atores=[
        F("maria", "maria", 640, escala=1.5, olha=1, acoes=[A(0, "parado")]),
        F("jesus", "menino", 820, escala=1.0, olha=1, visual={"roupa": "#f2ead6"}),
        F("jose", "jose", 450, escala=1.55, olha=1)] + mag, objetos=objs)


def c_presentes(T):
    return S("pergaminho", T, camera=cam(1.0, 1.06), objetos=[
        O("presentes", x=960, chao=820, escala=1.5,
          rotulos=[T.p("ouro", padrao=0.3), T.p("incenso", padrao=0.5), T.p("mirra", padrao=0.7)])])


def c_magos_partem(T):
    s = magos_camelos(T, luz="madrugada", estrela=False, andando=True, x0=900)
    for a in s["atores"]:
        a["olha"] = -1
        for ac in a.get("acoes", []):
            if "x1" in ac:
                ac["x1"] = a["x"] - 420
    s["objetos"].append(R("por outro caminho", 960, 250, t=T.p("caminho", padrao=0.7), tam=52))
    return s


# ====================================================================== FUGA
def c_fuga_noite(T):
    return S("estrada", T, luz="noite", deslize=40, camera=cam(1.0, 1.06), tom="noite", atores=[
        F("jose", "jose", 900, escala=1.45, olha=1, segura="cajado", acoes=[A(0, "andar", x1=1150, ate=T.dur)]),
        B("burro", "burro", 640, escala=1.0, olha=1, acoes=[A(0, "andar", x1=890, ate=T.dur)]),
        F("maria", "maria", 640, escala=1.3, olha=1, chao=CH - 95, segura="bebe", acoes=[A(0, "sentar", segura="bebe", x1=890, ate=T.dur)])])


def c_egito(T):
    return S("egito", T, camera=cam(1.0, 1.08), atores=[
        F("jose", "jose", 1000, escala=1.45, olha=-1, acoes=[A(0, "sentar")]),
        F("maria", "maria", 800, escala=1.4, olha=1, segura="bebe", acoes=[A(0, "sentar")]),
        B("burro", "burro", 1300, escala=1.0, olha=-1)], objetos=[
        R("“Do Egito chamei o meu filho”", 960, 260, t=T.p("egito", padrao=0.3), tam=50, italico=True),
        R("Oseias 11:1", 960, 360, t=T.p("egito", padrao=0.3) + 0.4, tam=40, fonte="Cardo")])


def c_refugiado(T):
    s = c_fuga_noite(T)
    s["fundo"] = "deserto"
    s["luz"] = "noite"
    s["palmeiras"] = False
    s["estrela"] = False
    s["camera"] = cam(1.3, 1.0, 960, 700)
    return s


def c_herodes_furia(T):
    s = c_herodes_trono(T)
    s["tom"] = "sombrio"
    s["atores"][0]["acoes"] = [A(0, "sentar"), A(T.f(0.15), "protesto", olhos="apertados", boca="dentes")]
    s["camera"] = cam(1.1, 1.2, 960, 540, tremor=2)
    return s


def c_belem_luto(T):
    return S("belem_ext", T, luz="noite", tom="sombrio", camera=cam(1.0, 1.1, 960, 520))


def c_raquel(T):
    return S("casa_nazare", T, tom="interior_noite", luz_xy=(1250, 690), noite=True, camera=cam(1.2, 1.3, 900, 600), atores=[
        F("mae", "aldea", 900, escala=1.5, olha=1, acoes=[A(0, "chorar")])], objetos=[
        O("lamparina", x=1250, chao=720, escala=1.2), O("brilho", x=1250, chao=700, raio=280, cor="#ffcf7a", alfa=0.3)])


def c_linha_herodes(T):
    return S("linha_tempo", T, camera=cam(1.0, 1.05), marcas=[
        {"ano": -4, "rotulo": "Morte de\nHerodes", "t": T.p("morreu", padrao=0.15), "cor": "#6a2a8a"},
        {"de": -7, "ate": -4, "rotulo": "Jesus nasce entre 7 e 4 a.C.", "t": T.f(0.6), "tam": 50}])


def c_volta_nazare(T):
    return S("nazare_ext", T, luz="dia", camera=cam(1.0, 1.08), atores=[
        F("jose", "jose", 560, escala=1.3, olha=1, segura="cajado", acoes=[A(0, "andar", x1=960, ate=T.dur)]),
        F("maria", "maria", 260, escala=1.2, olha=1, acoes=[A(0, "andar", x1=660, ate=T.dur)]),
        F("jesus", "menino", 410, escala=0.9, olha=1, acoes=[A(0, "andar", x1=810, ate=T.dur)])])


# ====================================================================== FINAL
def c_dionisio(T):
    return S("linha_tempo", T, camera=cam(1.0, 1.04), objetos=[
        R("Dionísio, o Exíguo · ano 525", 960, 200, t=T.p("dionisio", padrao=0.4), tam=50, fonte="Cardo")], marcas=[
        {"ano": 1, "rotulo": "ano 1", "t": T.p("monge", padrao=0.2), "cor": "#3a6a8a"},
        {"de": -7, "ate": -4, "rotulo": "Jesus nasce entre 7 e 4 a.C.", "t": T.p("errou", padrao=0.6), "tam": 50}])


def c_calendario(T, vira=False):
    objs = [R("festa pagã\ndo sol?", 430, 420, t=T.p("sol", padrao=0.5), tam=56),
            R("calculada a partir\nda Páscoa?", 1490, 420, t=T.p("calcularam", padrao=0.8), tam=56),
            R("calendário romano, século IV", 400, 170, t=T.p("calendario", padrao=0.25), tam=40, negrito=False, italico=True)] if not vira else []
    return S("calendario", T, camera=cam(1.0, 1.06), objetos=objs, vira_t=(max(0.2, T.dur - 1.0) if vira else 1e9))


def c_palacio_para_casa(T):
    return c_belem_interior(T, bebe_manjedoura=True, maria_ajoelha=True, zoom_lento=True)


def c_tres_quadros(T):
    objs = [R("pastores", 420, 730, t=T.p("pastores", padrao=0.15), tam=54),
            R("estrangeiros", 960, 730, t=T.p("estrangeiros", padrao=0.45), tam=54),
            R("refugiado", 1500, 730, t=T.p("refugiado", padrao=0.75), tam=54)]
    at = [F("p1", "pastor1", 420, escala=1.2, chao=640, olha=1, segura="cajado", entra_t=T.p("pastores", padrao=0.15)),
          F("m1", "mago2", 960, escala=1.2, chao=640, olha=1, entra_t=T.p("estrangeiros", padrao=0.45)),
          F("j1", "jose", 1540, escala=1.2, chao=640, olha=1, segura="cajado", entra_t=T.p("refugiado", padrao=0.75)),
          B("burro", "bu", 1380, escala=0.75, chao=640, olha=1, entra_t=T.p("refugiado", padrao=0.75))]
    return S("pergaminho", T, camera=cam(1.0, 1.04), atores=at, objetos=objs)


def c_tableau(T, close_bebe=False, luz=False):
    at = [F("maria", "maria", 820, escala=1.5, olha=1, acoes=[A(0, "rezar", boca="feliz")]),
          F("jose", "jose", 1200, escala=1.55, olha=-1, segura="lampada"),
          F("pastor1", "pastor1", 1400, escala=1.4, olha=-1, acoes=[A(0, "rezar")]),
          F("pastor2", "pastor2", 1560, escala=1.4, olha=-1, segura="cordeiro"),
          F("mago1", "mago1", 560, escala=1.45, olha=1, segura="ouro"), F("mago2", "mago2", 400, escala=1.45, olha=1, segura="incenso"),
          F("mago3", "mago3", 250, escala=1.4, olha=1, segura="mirra"),
          B("burro", "burro", 1690, escala=0.9, olha=-1)]
    objs = [O("manjedoura", x=1010, chao=CH, escala=1.1, bebe=True)]
    if luz:
        objs += [O("raios", x=1010, chao=200, escala=2.2, alfa=0.25, t=T.f(0.1)),
                 O("particulas", x=1010, chao=900, larg=1400, alt=800, n=50, cor="#fff3c0", tam=2.8, sobe=10)]
    camx = cam(1.0, 1.0, 960, 560, movs=[M(0.3, max(2.0, T.dur - 1), cx=1000, zoom=1.12)]) if not close_bebe else cam(1.55, 1.75, 1010, 760)
    return S("casa_belem", T, tom="quente", camera=camx, atores=at, objetos=objs)


def c_maria_olha(T):
    return S("casa_belem", T, tom="quente", camera=cam(1.5, 1.65, 900, 640), atores=[
        F("maria", "maria", 820, escala=1.5, olha=1, acoes=[A(0, "rezar", boca="feliz")])], objetos=[
        O("manjedoura", x=1010, chao=CH, escala=1.1, bebe=True), O("coracao", x=830, y=470, escala=0.65, t=T.p("coracao", padrao=0.8), frente=True)])


def c_final_estrela(T, cta=False):
    objs = [O("particulas", x=960, chao=900, larg=1900, alt=900, n=50, cor="#fff6d0", tam=2.4, sobe=-5)]
    if cta:
        objs.append(R("De onde você está assistindo?", 960, 470, t=T.p("comentarios", padrao=0.6), tam=60, fonte="Cardo"))
    return S("belem_ext", T, luz="noite", estrela=True, estrela_xy=(980, 230), camera=cam(1.1, 1.0, 960, 520), objetos=objs)


# ====================================================================== mapa bloco -> cena
# cada entrada: (blocos, [(funcao, kwargs, palavra_de_corte)]); a primeira cena comeca no inicio do primeiro bloco
PLANOS = [
    ((0,), [(c_abertura_belem, {}, None)]),
    ((1,), [(c_palco_presepio, {}, None)]),
    ((2,), [(c_mesa_biblia, {}, None)]),
    ((3,), [(c_lucas_escreve, {}, None)]),
    ((4,), [(c_lucas_maria, {}, None)]),
    ((5,), [(c_duas_cameras, {}, None)]),
    ((6,), [(c_duas_cameras, {"com_cameras": True}, None)]),
    ((7,), [(c_cafe, {}, None)]),
    ((8,), [(c_mapa_imperio, {}, None)]),
    ((9,), [(c_augusto, {}, None), (c_priene, {"palavras": True}, "inscricao")]),
    ((10,), [(c_priene, {}, None)]),
    ((11,), [(c_herodes_trono, {}, None)]),
    ((12,), [(c_porco, {}, None)]),
    ((13,), [(c_estrada_soldados, {}, None)]),
    ((14,), [(c_sinagoga, {}, None)]),
    ((15,), [(c_templo_entra, {}, None)]),
    ((16,), [(c_zacarias_isabel_casa, {}, None)]),
    ((17,), [(c_zacarias_incenso, {}, None)]),
    ((18,), [(c_anjo_aparece, {}, None)]),
    ((19,), [(c_anjo_fala_zac, {}, None)]),
    ((20,), [(c_zac_duvida, {}, None)]),
    ((21,), [(c_gabriel_mudo, {}, None)]),
    ((22,), [(c_zac_mimica, {}, None)]),
    ((23,), [(c_isabel_gravida, {}, None)]),
    ((24,), [(c_nazare_vila, {}, None)]),
    ((25,), [(c_nazare_vila, {"poco": True, "luz": "tarde"}, None)]),
    ((26,), [(c_maria_jose_noivos, {}, None)]),
    ((27,), [(c_noivado, {}, None)]),
    ((28,), [(c_poco, {}, None)]),
    ((29,), [(c_anunciacao, {"anjo_entra": True, "maria_acao": "parado", "rosto": {"olhos": "arregalados", "boca": "o"}}, None)]),
    ((30,), [(c_anunciacao, {"close_em": (700, 1.5, 1.75, 90), "maria_acao": "pensar"}, None)]),
    ((31,), [(c_anunciacao, {}, None)]),
    ((32,), [(c_anunciacao, {"close_em": (700, 1.5, 1.75, 90), "maria_acao": "falar"}, None)]),
    ((33,), [(c_anunciacao, {"luz_maria": True}, None)]),
    ((34,), [(c_comparacao, {"esq": ("zacarias", "ombros"), "dir_": ("maria", "pensar"), "rot_e": "Zacarias:\n“como vou ter certeza?”",
                             "rot_d": "Maria:\n“como isso vai acontecer?”"}, None)]),
    ((35,), [(c_maria_sim, {}, None)]),
    ((36,), [(c_maria_sozinha, {}, None)]),
    ((37,), [(c_jose_oficina, {}, None)]),
    ((38,), [(c_jose_oficina, {"rotulos": True}, None)]),
    ((39,), [(c_jose_noticia, {}, None)]),
    ((40,), [(c_jose_noite, {}, None)]),
    ((41,), [(c_jose_dorme, {"anjo": True, "entra": "palavra"}, None)]),
    ((42,), [(c_jose_dorme, {"anjo": True, "sonho": True}, None)]),
    ((43,), [(c_yeshua, {}, None)]),
    ((44,), [(c_jose_recebe, {}, None)]),
    ((45,), [(c_estrada_maria, {}, None)]),
    ((46,), [(c_isabel_pula, {}, None)]),
    ((47,), [(c_isabel_fala, {}, None)]),
    ((48,), [(c_magnificat, {}, None)]),
    ((49,), [(c_magnificat, {"cantando": True}, None)]),
    ((50,), [(c_comparacao, {"esq": ("augusto", "parado"), "dir_": ("maria", "cantar"), "rot_e": "Roma:\no imperador é “salvador”",
                             "rot_d": "Maria:\nDeus é o Salvador"}, None)]),
    ((51,), [(c_joao_nome, {}, None)]),
    ((52,), [(c_joao_nome, {"isabel_fala": True}, None)]),
    ((53,), [(c_tabuinha, {}, None)]),
    ((54,), [(c_zac_louva, {}, None)]),
    ((55,), [(c_zac_tagarela, {}, None)]),
    ((56,), [(c_augusto_decreto, {}, None)]),
    ((57,), [(c_arauto, {}, None)]),
    ((58,), [(c_linha_censo, {}, None)]),
    ((59,), [(c_linha_censo, {"interrog": True}, None)]),
    ((60,), [(c_mapa_viagem, {}, None)]),
    ((61,), [(c_viagem_estrada, {"luz": "dia"}, None), (c_viagem_estrada, {"luz": "noite"}, "noite")]),
    ((62,), [(c_burrinho, {}, None)]),
    ((63,), [(c_boi, {}, None)]),
    ((64,), [(c_davi, {}, None)]),
    ((65,), [(c_miqueias, {}, None)]),
    ((66,), [(c_casa_do_pao, {}, None)]),
    ((67,), [(c_belem_chegada, {}, None)]),
    ((68,), [(c_palco_estalagem, {}, None)]),
    ((69,), [(c_palco_estalagem, {"triste": True}, None)]),
    ((70,), [(c_chegada_parentes, {}, None)]),
    ((71,), [(c_kataluma, {}, None)]),
    ((72,), [(c_kataluma, {"pandocheion": True}, None)]),
    ((73,), [(c_casa_cheia, {}, None)]),
    ((74,), [(c_casa_corte, {}, None)]),
    ((75,), [(c_belem_interior, {}, None)]),
    ((76,), [(c_belem_interior, {"bebe_manjedoura": True, "maria_ajoelha": True, "zoom_lento": True}, None)]),
    ((77,), [(c_belem_interior, {"bebe_manjedoura": True, "maria_ajoelha": True}, None)]),
    ((78,), [(c_maria_colo, {}, None)]),
    ((79,), [(c_belem_interior, {"bebe_manjedoura": True, "maria_ajoelha": True, "close_bebe": True}, None)]),
    ((80,), [(c_ceu_verbo, {}, None)]),
    ((81,), [(c_pastores_largo, {}, None)]),
    ((82,), [(c_pastores_simples, {}, None)]),
    ((83,), [(c_cordeiro, {}, None)]),
    ((84,), [(c_pastores_olham, {}, None)]),
    ((85,), [(c_acorda, {}, None)]),
    ((86,), [(c_que_luz, {}, None)]),
    ((87,), [(c_anjo_pastores, {"entra": True}, None)]),
    ((88,), [(c_anjo_pastores, {"entra": False, "ajoelham": True}, None)]),
    ((89,), [(c_priene, {}, None)]),
    ((90,), [(c_anjo_sinal, {}, None)]),
    ((91,), [(c_pastores_sorriem, {}, None)]),
    ((92,), [(c_coro, {}, None)]),
    ((93,), [(c_coro, {"cantam": True}, None)]),
    ((94,), [(c_escuro, {}, None)]),
    ((95,), [(c_dialogo_pastores, {"falante": "pastor2"}, None)]),
    ((96,), [(c_dialogo_pastores, {"falante": "pastor1"}, None)]),
    ((97,), [(c_dialogo_pastores, {"falante": "pastor2"}, None)]),
    ((98,), [(c_ovelhas_se_viram, {}, None)]),
    ((99,), [(c_pastores_correm, {}, None), (c_pastores_adoram, {}, "encontraram")]),
    ((100,), [(c_pastores_contam, {}, None)]),
    ((101,), [(c_maria_guarda, {}, None)]),
    ((102,), [(c_nome_jesus, {}, None)]),
    ((103,), [(c_familia_templo, {}, None)]),
    ((104,), [(c_pombinhos, {}, None)]),
    ((105,), [(c_simeao, {}, None)]),
    ((106,), [(c_simeao, {"segura": True}, None)]),
    ((107,), [(c_simeao, {"segura": True}, None)]),
    ((108,), [(c_simeao, {"fala_maria": True}, None)]),
    ((109,), [(c_simeao, {"fala_maria": True, "sombrio": True}, None)]),
    ((110,), [(c_ana, {}, None)]),
    ((111,), [(magos_camelos, {}, None)]),
    ((112,), [(c_magos_reis, {}, None)]),
    ((113,), [(c_magos_nomes, {}, None)]),
    ((114,), [(c_magos_estudam, {}, None)]),
    ((115,), [(c_camelo, {}, None)]),
    ((116,), [(c_conjuncao, {}, None)]),
    ((117,), [(c_cometa, {}, None)]),
    ((118,), [(c_estrela_jaco, {}, None)]),
    ((119,), [(c_mapa_magos, {}, None)]),
    ((120,), [(c_magos_palacio, {}, None)]),
    ((121,), [(c_magos_palacio, {"fala": True}, None)]),
    ((122,), [(c_herodes_close, {}, None)]),
    ((123,), [(c_corte_treme, {}, None)]),
    ((124,), [(c_escribas, {}, None)]),
    ((125,), [(c_escribas, {"fala": True}, None)]),
    ((126,), [(c_herodes_segredo, {}, None)]),
    ((127,), [(c_herodes_segredo, {"fala": True}, None)]),
    ((128,), [(c_spoiler, {}, None)]),
    ((129,), [(c_estrela_guia, {}, None)]),
    ((130,), [(c_magos_casa, {}, None)]),
    ((131,), [(c_magos_casa, {"ajoelham": True, "rotulo_meses": False}, None)]),
    ((132,), [(c_presentes, {}, None)]),
    ((133,), [(c_magos_partem, {}, None)]),
    ((134,), [(c_jose_dorme, {}, None)]),
    ((135,), [(c_jose_dorme, {"anjo": True, "sonho": True}, None)]),
    ((136,), [(c_fuga_noite, {}, None)]),
    ((137,), [(c_egito, {}, None)]),
    ((138,), [(c_refugiado, {}, None)]),
    ((139,), [(c_herodes_furia, {}, None)]),
    ((140,), [(c_belem_luto, {}, None)]),
    ((141,), [(c_raquel, {}, None)]),
    ((142,), [(c_linha_herodes, {}, None)]),
    ((143,), [(c_volta_nazare, {}, None)]),
    ((144,), [(c_dionisio, {}, None)]),
    ((145,), [(c_calendario, {}, None)]),
    ((146,), [(c_calendario, {"vira": True}, None), (c_belem_interior, {"bebe_manjedoura": True, "maria_ajoelha": True, "close_bebe": True}, "natal")]),
    ((147,), [(c_palacio_para_casa, {}, None)]),
    ((148,), [(c_tres_quadros, {}, None)]),
    ((149,), [(c_tableau, {}, None)]),
    ((150,), [(c_tableau, {"luz": True}, None)]),
    ((151,), [(c_tableau, {"close_bebe": True, "luz": True}, None)]),
    ((152,), [(c_maria_olha, {}, None)]),
    ((153,), [(c_final_estrela, {}, None)]),
    ((154,), [(c_final_estrela, {"cta": True}, None)]),
    ((155,), [(c_final_estrela, {}, None)]),
]

# titulos dos capitulos (aparecem no comeco da secao e viram os capitulos da descricao)
CAPITULOS = {
    "mundo": "O mundo em que Jesus nasceu", "zacarias": "O sacerdote que ficou mudo", "anunciacao": "O anúncio a Maria",
    "jose": "O sonho de José", "visita": "Duas mães", "viagem": "A caminho de Belém", "nascimento": "A noite em Belém",
    "pastores": "Os pastores", "templo": "No Templo", "magos": "Os magos do Oriente", "fuga": "A fuga para o Egito",
    "final": "A data e o sentido",
}
