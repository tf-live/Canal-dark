"""Gera roteiros/bode-de-natal.json (video longo 16:9) a partir das falas e do plano visual.
Confere que a fala da voz (com tags e pronuncia ajustada) tem as mesmas palavras da legenda."""
import json
import re
import sys

PRONUNCIA = {"Gävle": "Iévle", "Jörgen": "Iórguen", "Joulupukki": "Iôulupúki", "Johannes": "Iorrânes",
             "Tanngrisnir": "Tângrisnir", "Tanngnjóstr": "Tângnióstur", "1º": "primeiro"}


def para_voz(fala, tag=None):
    toks = []
    for t in fala.split():
        m = re.match(r"^([\wÀ-ÿ\u00ba]+)(.*)$", t)
        if m and m.group(1) in PRONUNCIA:
            t = PRONUNCIA[m.group(1)] + m.group(2)
        toks.append(t)
    v = " ".join(toks)
    return f"[{tag}] {v}" if tag else v


# cada bloco: fala, tag de emocao (opcional) e o plano visual
# fotos: lista de {"f": id_da_foto, "p": palavra_que_dispara (None = inicio do bloco)}
B = []


def bloco(fala, tag=None, fotos=None, ano=None, destaque=None, extras=None, card=None, secao=None):
    B.append({"fala": fala, "fala_voz": para_voz(fala, tag), "fotos": fotos or [], "ano": ano,
              "destaque": destaque, "extras": extras or [], "card": card, "secao": secao})


def D(texto, palavra=None, cor="#ff4d4d"):
    return {"texto": texto, "palavra": palavra, "cor": cor}


def E(emoji, palavra, lado="d", y=380, tam=210, atraso=0.0):
    return {"emoji": emoji, "palavra": palavra, "x": 1640 if lado == "d" else 280, "y": y, "tam": tam, "atraso": atraso}


# ---------------------------------------------------------------- 1. gancho
bloco("Imagina uma cidade que, todo Natal, constrói um bode de palha de 13 metros de altura... sabendo que tem uma chance enorme de alguém tacar fogo nele.",
      "sarcastic", fotos=[{"f": "BODE_NOITE"}], destaque=D("13 METROS", "13"), extras=[E("Fire", "fogo")], secao="gancho")
bloco("Isso não é imaginação. É Gävle, na Suécia. E acontece há 60 anos.",
      fotos=[{"f": "MAPA"}, {"f": "GAVLE", "p": "acontece"}], destaque=D("GÄVLE, SUÉCIA", "Gävle,", "#3ea6ff"))
bloco("Das 60 edições até o ano passado, 30 terminaram em chamas.",
      fotos=[{"f": "BODE_QUEIMADO"}], destaque=D("30 QUEIMADOS", "30"), extras=[E("Fire", "chamas", "e")])
bloco("E as formas de destruir esse bode são tão absurdas que parecem roteiro de filme: teve Papai Noel com flecha de fogo, plano de sequestro de helicóptero... e até ataque de passarinho.",
      "excited", fotos=[{"f": "BODE_DIA"}, {"f": "GENGIBRE", "p": "Papai"}, {"f": "HELICOPTERO", "p": "helicóptero..."}, {"f": "GRALHA", "p": "passarinho."}],
      extras=[E("Bow and arrow", "flecha", "e", 330), E("Helicopter", "helicóptero...", "d", 330), E("Bird", "passarinho.", "e", 600)])
bloco("Fica até o final, porque o jeito que ele caiu no ano passado ninguém esperava. E o bode deste ano... bom, a gente chega lá.",
      fotos=[{"f": "BODE_NOITE2"}], destaque=D("E ESSE ANO?", "deste", "#ffc53d"), extras=[E("Eyes", "chega", "d")])

# ---------------------------------------------------------------- 2. o que e um bode de Natal
bloco("Primeiro: por que um bode?", fotos=[{"f": "JULBOCK"}], destaque=D("POR QUE UM BODE?", "Primeiro:", "#ffc53d"), secao="origem")
bloco("Nos países nórdicos, o bode de palha com fita vermelha é um enfeite de Natal clássico. Tipo a nossa guirlanda de porta... só que com chifre.",
      fotos=[{"f": "JULBOCK"}, {"f": "JULBOCK2", "p": "Tipo"}], extras=[E("Wreath", "guirlanda", "d") if False else E("Christmas tree", "guirlanda", "d")])
bloco("Ninguém sabe ao certo de onde veio. Uma das teorias liga o bode ao deus Thor, que andava numa carruagem puxada por dois bodes: Tanngrisnir e Tanngnjóstr. Boa sorte pra pronunciar.",
      fotos=[{"f": "THOR"}], extras=[E("Goat", "bodes:", "d", 330, 190), E("Goat", "bodes:", "d", 560, 190, 0.2), E("Face with spiral eyes", "Boa", "e")])
bloco("E antes do Papai Noel virar moda por lá, quem entregava os presentes era... o bode.",
      fotos=[{"f": "NYSTROM"}], extras=[E("Wrapped gift", "presentes", "d")])
bloco("Tanto que na Finlândia, até hoje, o Papai Noel se chama Joulupukki. Que quer dizer, literalmente, bode de Natal.",
      fotos=[{"f": "JOULUPUKKI"}], destaque=D("JOULUPUKKI = BODE DE NATAL", "literalmente,", "#3ea6ff"))
bloco("E tinha até uma pegadinha clássica: esconder um bode de palha na casa do vizinho, sem ele ver. E o vizinho tinha que devolver do mesmo jeito. O amigo secreto mais tenso da história.",
      "mischievously", fotos=[{"f": "JULBOCK3"}], extras=[E("House", "vizinho,", "e"), E("Shushing face", "ver.", "d"), E("Grinning squinting face", "amigo", "d", 620)])

# ---------------------------------------------------------------- 3. 1966
bloco("Agora, Gävle. Em 1966, um publicitário chamado Stig Gavlén teve uma ideia pra chamar atenção pro comércio da cidade: construir um bode de Natal gigante.",
      fotos=[{"f": "GAVLE2"}, {"f": "BODE_ANTIGO", "p": "construir"}], ano="1966", secao="1966")
bloco("Quem desenhou o projeto foi o irmão dele, Jörgen... que era o chefe dos bombeiros da cidade. Guarda essa informação.",
      "mischievously", fotos=[{"f": "BODE_ANTIGO"}], destaque=D("CHEFE DOS BOMBEIROS", "chefe"), extras=[E("Fire engine", "bombeiros", "d")])
bloco("No dia 1º de dezembro de 1966, o bode ficou pronto: 13 metros de altura, 7 de comprimento e 3 toneladas.",
      fotos=[{"f": "BODE_DIA2"}], destaque=D("13 M • 7 M • 3 TONELADAS", "13", "#ffc53d"))
bloco("Sucesso total. Durou até a noite de Ano-Novo... quando alguém tacou fogo nele.",
      fotos=[{"f": "BODE_DIA2"}, {"f": "CHAMAS", "p": "quando"}], extras=[E("Fireworks", "Ano-Novo...", "e"), E("Fire", "fogo", "d")])
bloco("O incendiário foi condenado. E o bode... tinha seguro. Pelo jeito, alguém já desconfiava.",
      fotos=[{"f": "BODE_QUEIMADO2"}], destaque=D("TINHA SEGURO", "seguro.", "#2ee59d"), extras=[E("Thinking face", "desconfiava.", "d")])

# ---------------------------------------------------------------- 4. corrida armamentista
bloco("E aí começou uma guerra. De um lado, a cidade tentando proteger o bode. Do outro, gente tentando queimar.",
      fotos=[{"f": "BODE_CERCA"}], destaque=D("A GUERRA COMEÇOU", "guerra."), extras=[E("Shield", "proteger", "e"), E("Fire", "queimar.", "d")], secao="guerra")
bloco("Primeiro veio uma cerca. Depois, tela de galinheiro por dentro da palha. Depois, guardas e até soldados.",
      fotos=[{"f": "BODE_CERCA"}, {"f": "BODE_DIA3", "p": "guardas"}], extras=[E("Chicken", "galinheiro", "d"), E("Military helmet", "soldados.", "e")])
bloco("Em 1985, um bode de palha de Gävle entrou pro Guinness como o maior do mundo. Em 1996, vieram as câmeras, 24 horas por dia, com transmissão pela internet.",
      fotos=[{"f": "BODE_DIA3"}, {"f": "BODE_NOITE3", "p": "câmeras,"}], ano="1985", extras=[E("Trophy", "Guinness", "d"), E("Video camera", "câmeras,", "e")])
bloco("Em 2006, pulverizaram nele um produto antichamas usado em avião. Em 2011, tentaram outra estratégia: molhar o bode inteiro pra ele congelar.",
      fotos=[{"f": "BODE_NEVE"}], ano="2006", extras=[E("Airplane", "avião.", "d"), E("Ice", "congelar.", "e")])
bloco("E aqui eu preciso te contar o que aconteceu em 2012.", fotos=[{"f": "BODE_NOITE"}], destaque=D("2012...", "2012.", "#ffc53d"))

# ---------------------------------------------------------------- 5. 2012
bloco("Em 2012, o bode já tinha até perfil no Twitter. Naquela noite, os bombeiros reforçaram a camada de gelo.",
      fotos=[{"f": "BODE_NEVE2"}], ano="2012", extras=[E("Mobile phone", "perfil", "d"), E("Ice", "gelo.", "e")], secao="2012")
bloco("Às 23h46, o perfil oficial do bode postou: me sentindo bem.",
      fotos=[{"f": "BODE_NEVE2"}], card={"texto": "me sentindo bem 😌", "hora": "23:46", "palavra": "postou:"})
bloco("Dez minutos depois, ele estava pegando fogo.", "deadpan", fotos=[{"f": "CHAMAS2"}], destaque=D("23:56", "Dez"), extras=[E("Fire", "fogo.", "d")])
bloco("Queimou inteiro antes do socorro chegar. O último post mais azarado da internet.",
      fotos=[{"f": "BODE_QUEIMADO"}], extras=[E("Skull", "inteiro", "d"), E("Loudly crying face", "azarado", "e")])

# ---------------------------------------------------------------- 6. hall da fama
bloco("E isso nem é o mais absurdo. Bora pro hall da fama.", fotos=[{"f": "BODE_NOITE2"}], destaque=D("HALL DA FAMA", "hall", "#ffc53d"), extras=[E("Trophy", "hall", "d")], secao="hall")
bloco("Em 1976, um estudante acertou as patas traseiras do bode com um Volvo. Um Volvo. Na Suécia. Patriotismo até na hora do crime.",
      "sarcastic", fotos=[{"f": "VOLVO"}], ano="1976", extras=[E("Automobile", "Volvo.", "d"), E("Face with tears of joy", "Patriotismo", "e")])
bloco("Em 2001, um turista americano de 51 anos tacou fogo no bode. A desculpa? Ele achou que era tradição. E que era permitido.",
      fotos=[{"f": "CLEVELAND"}, {"f": "BODE_QUEIMADO2", "p": "tacou"}], ano="2001", extras=[E("Person shrugging", "achou", "d")])
bloco("Pegou 18 dias de cadeia, foi condenado a pagar 100 mil coroas... e voltou pros Estados Unidos sem pagar.",
      fotos=[{"f": "BODE_QUEIMADO2"}], destaque=D("18 DIAS DE CADEIA", "18"), extras=[E("Money with wings", "pagar.", "d"), E("Airplane", "voltou", "e")])
bloco("Em 2005, vândalos fantasiados de Papai Noel e de boneco de gengibre acertaram o bode com uma flecha de fogo. Sim, flecha. Sim, de fogo.",
      fotos=[{"f": "GENGIBRE"}, {"f": "CHAMAS3", "p": "flecha"}], ano="2005", extras=[E("Santa claus", "Papai", "e", 380), E("Bow and arrow", "flecha", "d"), E("Fire", "fogo.", "d", 620, 190)])
bloco("Em 2009, derrubaram as câmeras do bode com um ataque hacker... pouco antes de queimar ele. Profissionais.",
      fotos=[{"f": "BODE_NOITE3"}], ano="2009", extras=[E("Laptop", "hacker...", "d"), E("Ninja", "Profissionais.", "e")])
bloco("Em 2010, a imprensa sueca revelou um plano de sequestro: ofereceram 50 mil coroas pra um segurança sair do posto, pra levar o bode de helicóptero até Estocolmo. Não deu certo. O bode sobreviveu.",
      fotos=[{"f": "HELICOPTERO"}, {"f": "ESTOCOLMO", "p": "Estocolmo."}, {"f": "BODE_DIA", "p": "sobreviveu."}], ano="2010",
      extras=[E("Money bag", "50", "e"), E("Helicopter", "helicóptero", "d"), E("Flexed biceps", "sobreviveu.", "d", 620)])
bloco("Em 2015, um rapaz de 26 anos foi pego fugindo com o rosto chamuscado, cheirando a gasolina e com um isqueiro na mão. Ele confessou e chamou o que fez de, abre aspas, uma ideia extremamente ruim. Pelo menos foi sincero.",
      fotos=[{"f": "CHAMAS"}, {"f": "BODE_QUEIMADO", "p": "confessou"}], ano="2015",
      destaque=D("\u201cUMA IDEIA EXTREMAMENTE RUIM\u201d", "ideia", "#ffc53d"), extras=[E("Fuel pump", "gasolina", "d"), E("Woozy face", "sincero.", "e")])
bloco("Em 2016, no aniversário de 50 anos, o bode queimou poucas horas depois da inauguração. Colocaram no lugar um bode menor, feito por estudantes. Ele foi atropelado.",
      fotos=[{"f": "BODE_2016"}, {"f": "JULBOCK2", "p": "Colocaram"}], ano="2016",
      extras=[E("Birthday cake", "aniversário", "e"), E("Fire", "queimou", "d"), E("Automobile", "atropelado.", "d", 620)])
bloco("E em 2019, alguém levou um bode de Natal em miniatura... e tacou fogo nele. Ensaio? Homenagem? Até hoje ninguém sabe.",
      fotos=[{"f": "JULBOCK3"}], ano="2019", extras=[E("Pinching hand", "miniatura...", "d"), E("Face with raised eyebrow", "Ensaio?", "e")])

# ---------------------------------------------------------------- 7. crime e apostas
bloco("Detalhe: queimar o bode é crime. A pena costuma ser de três meses de prisão. Em 2021, o último que conseguiu queimar o bode pegou seis meses de cadeia e teve que pagar 109 mil coroas.",
      fotos=[{"f": "TRIBUNAL"}, {"f": "BODE_QUEIMADO2", "p": "2021,"}], destaque=D("É CRIME", "crime."), extras=[E("Balance scale", "crime.", "d")], secao="crime")
bloco("E mesmo assim, desde 1988 tem casa de apostas aceitando palpite sobre o destino do bode. Queima ou sobrevive? Virou bolão de Natal.",
      fotos=[{"f": "BODE_NOITE"}], ano="1988", destaque=D("BOLÃO DE NATAL", "bolão", "#2ee59d"), extras=[E("Game die", "apostas", "d"), E("Money bag", "bolão", "e")])

# ---------------------------------------------------------------- 8. novos inimigos
bloco("Nos últimos anos, a segurança ficou pesada: cerca dupla, guardas 24 horas e câmera ao vivo. E desde 2021, ninguém mais conseguiu queimar o bode.",
      fotos=[{"f": "BODE_CERCA2"}], extras=[E("Shield", "segurança", "e"), E("Video camera", "câmera", "d")], secao="inimigos")
bloco("Só que aí apareceram inimigos que nenhum segurança esperava.", fotos=[{"f": "BODE_DIA3"}], destaque=D("NOVOS INIMIGOS", "inimigos"))
bloco("Em 2023, foram as gralhas. A palha daquele ano veio cheia de sementes, e os pássaros foram desmontando o bode aos poucos. Bicada por bicada.",
      fotos=[{"f": "GRALHA"}, {"f": "PALHA", "p": "palha"}, {"f": "GRALHA2", "p": "pássaros"}], ano="2023", extras=[E("Bird", "gralhas.", "d"), E("Sheaf of rice", "sementes,", "e")])
bloco("Em 2024, ele sobreviveu inteiro. Mas viralizou um vídeo falso, feito com inteligência artificial, mostrando o bode pegando fogo. O bode lá, de pé... e a internet já tinha queimado ele.",
      fotos=[{"f": "BODE_NOITE2"}], ano="2024", destaque=D("FAKE!", "falso,", "#b36bff"), extras=[E("Robot", "inteligência", "d"), E("Mobile phone", "viralizou", "e")])
bloco("E em 2025... o bode sobreviveu aos incendiários, aos pássaros e às fake news... e foi derrubado pelo vento. A tempestade Johannes passou por Gävle dois dias depois do Natal e deitou o bode no chão.",
      fotos=[{"f": "TEMPESTADE"}], ano="2025", destaque=D("DERRUBADO PELO VENTO", "vento.", "#3ea6ff"), extras=[E("Tornado", "vento.", "d"), E("Face with spiral eyes", "chão.", "e")])

# ---------------------------------------------------------------- 9. 2026 e o final
bloco("E agora, em 2026, o bode completa 60 anos. Ganhou estrutura nova de madeira e palha de trigo, mais grossa, que é pra ver se os passarinhos desistem.",
      fotos=[{"f": "BODE_RECENTE"}, {"f": "PALHA", "p": "palha"}], ano="2026", destaque=D("60 ANOS", "60", "#ffc53d"), extras=[E("Party popper", "60", "e"), E("Bird", "passarinhos", "d")], secao="2026")
bloco("Foi inaugurado no dia 29 de novembro. E até a gravação deste vídeo, ele continuava de pé. Dá até pra assistir ao vivo, 24 horas, pela câmera oficial da cidade.",
      fotos=[{"f": "BODE_RECENTE2"}], destaque=D("● AO VIVO", "vivo,", "#ff3b3b"), extras=[E("Video camera", "câmera", "d")])
bloco("E sabe o que acontece com o bode quando ele sobrevive? Em janeiro, desmontam tudo... e a palha vira calor e energia pra cidade.",
      fotos=[{"f": "INVERNO"}, {"f": "ENERGIA", "p": "calor"}], extras=[E("High voltage", "energia", "d")])
bloco("Ou seja: de um jeito ou de outro, esse bode sempre termina esquentando Gävle.", "sarcastic", fotos=[{"f": "BODE_NOITE"}], extras=[E("Smirking face", "esquentando", "d")])
bloco("Agora me conta aí nos comentários: esse ano ele chega inteiro em janeiro? E se inscreve no canal, porque tradição bizarra é o que não falta... e a próxima é ainda mais estranha.",
      "cheerful", fotos=[{"f": "BODE_NOITE2"}], destaque=D("ELE CHEGA EM JANEIRO?", "janeiro?", "#ffc53d"), extras=[E("Speech balloon", "comentários:", "e"), E("Bell", "inscreve", "d")], secao="final")


def checar():
    erros = 0
    for i, b in enumerate(B):
        a = b["fala"].split()
        v = re.sub(r"\[[^\]]*\]", " ", b["fala_voz"]).split()
        if len(a) != len(v):
            print(f"bloco {i}: {len(a)} x {len(v)} palavras")
            erros += 1
        palavras = {re.sub(r"[^\wÀ-ÿ]", "", w).lower() for w in a}
        alvos = [x.get("p") for x in b["fotos"] if x.get("p")] + [e["palavra"] for e in b["extras"]]
        if b["destaque"] and b["destaque"].get("palavra"):
            alvos.append(b["destaque"]["palavra"])
        if b["card"]:
            alvos.append(b["card"]["palavra"])
        for p in alvos:
            if re.sub(r"[^\wÀ-ÿ]", "", p).lower() not in palavras:
                print(f"bloco {i}: gatilho '{p}' nao esta na fala")
                erros += 1
    return erros


if __name__ == "__main__":
    n = checar()
    total = sum(len(b["fala"].split()) for b in B)
    chars = sum(len(b["fala_voz"]) for b in B)
    print(f"{len(B)} blocos, {total} palavras (~{total / 150:.1f} min), {chars} caracteres de voz, {n} problema(s)")
    json.dump({"titulo": "O bode de Natal", "formato": "horizontal", "cenas": B},
              open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
