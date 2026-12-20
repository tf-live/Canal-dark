#!/usr/bin/env python3
"""Roteiros do video 2 (Caga Tio): longo + 2 Shorts com narracao propria. So o texto falado vai pra fabrica."""
import json
import re
import sys

PRONUNCIA = {"Caganer": "Caganér", "Caganers": "Caganérs", "Llúcia": "Lhúcia", "1786": "mil setecentos e oitenta e seis",
             "2005": "dois mil e cinco", "8 de dezembro": "oito de dezembro", "6 de janeiro": "seis de janeiro",
             "Yule log": "iúl lóg"}


def voz(txt):
    for a, b in PRONUNCIA.items():
        txt = re.sub(rf"\b{re.escape(a)}\b", b, txt)
    return txt


# (secao, fala na tela, marcacao de emocao opcional para a voz)
LONGO = [
    ("inicio", "Imagina passar o mês de dezembro inteiro dando comida pra um pedaço de pau. E cobrindo ele com um cobertorzinho, pra ele não passar frio.", ""),
    (None, "Aí, na véspera de Natal, você pega um bastão... e desce a lenha nele. Cantando. Até ele fazer cocô. De presente.", ""),
    (None, "Parece pesadelo de Natal, mas é tradição. E das mais queridas. E calma, que o cocô não para no tronco: no presépio, escondido num cantinho, tem um sujeito fazendo exatamente isso.", ""),
    (None, "Bem-vindo ao Natal mais escatológico do planeta. E fica até o final, porque essa história tem até briga com a prefeitura.", ""),
    ("onde", "A gente tá na Catalunha, no nordeste da Espanha, a região de Barcelona.", ""),
    (None, "Lá, quem chega primeiro com doce não é o Papai Noel. É ele: o Tió de Nadal, o tronco de Natal. Mas todo mundo chama pelo apelido: Caga Tió.", ""),
    (None, "E sim. O nome é literal.", "[sarcastic]"),
    ("tio", "O Tió é um tronco de verdade, com duas perninhas na frente, uma carinha sorridente pintada na ponta e, na cabeça, uma barretina, o gorrinho vermelho típico dos catalães.", ""),
    (None, "A carinha e a barretina, aliás, são coisa recente. O Tió raiz era só um tronco bruto.", ""),
    (None, "E ele não chega de qualquer jeito. Em muita casa, ele aparece do nada. Em alguns lugares, as famílias vão buscar o Tió no bosque, como quem adota um bichinho.", ""),
    ("comida", "A temporada começa no dia 8 de dezembro, dia da Imaculada Conceição. A partir daí, toda noite, a criançada alimenta o Tió.", ""),
    (None, "Casca de laranja, pão duro, castanha, fruta seca, um copinho de água. Antigamente, tinha até quem desse vinho.", ""),
    (None, "E toda noite ele ganha o cobertor, pra não passar frio. De manhã, a comida sumiu. Mistério. Ou pai com fome.", ""),
    (None, "Quanto mais a criança cuida, mais o Tió engorda. E quanto mais ele engorda... você já entendeu onde isso vai parar.", ""),
    ("ritual", "Aí chega a véspera de Natal. Antigamente, antes da pancadaria, as crianças iam pra outro cômodo rezar pelos presentes. Hoje, elas costumam ir pra cozinha... esquentar o bastão no fogo.", ""),
    (None, "Enquanto isso, na sala, algum adulto muito suspeito fica sozinho com o tronco. Coincidência, claro.", "[sarcastic]"),
    (None, "Aí as crianças voltam, cada uma com o seu bastão, e começam a bater no Tió, cantando a música mais sincera do Natal.", ""),
    (None, "Caga tió, tió de Nadal! Não faz arenque, que é salgado demais! Faz torrone, que é muito mais gostoso!", "[excited]"),
    (None, "Aí alguém levanta o cobertor e... surpresa: doce, torrone, chocolate, lembrancinha. O Tió fez cocô de presente.", ""),
    (None, "E repete. Bate, canta, levanta o cobertor. Bate, canta, levanta o cobertor.", ""),
    (None, "Até que, no fim, sai um arenque salgado e fedido. É o sinal de que acabou. O Tió tá vazio.", ""),
    (None, "E se a criança aprontou o ano inteiro? Aí dizem que o Tió faz cocô de carvão.", ""),
    (None, "Ah, e o presentão mesmo vem depois, no dia 6 de janeiro, com os Reis Magos. O Tió é só o aperitivo.", ""),
    ("origem", "Mas, afinal, de onde alguém tirou a ideia de bater num tronco até ele fazer cocô?", ""),
    (None, "A explicação mais aceita vem de muito antes do Natal: dos rituais pagãos do solstício de inverno, a época das noites mais longas do ano.", ""),
    (None, "Naquela época, um tronco grande ia pra lareira e queimava devagar, dando luz e calor no pior do inverno. Ou seja: o primeiro presente do tronco era não deixar ninguém congelar.", ""),
    (None, "E as cinzas eram espalhadas pelo campo, pra proteger a casa e garantir boa colheita. O tronco devolvia pra terra o que a terra deu.", ""),
    (None, "Com o tempo, o tronco que dava calor virou o tronco que dava doce. E, tradicionalmente, depois que o arenque anunciava o fim, o Tió ainda ia parar no fogo.", ""),
    (None, "Tradições parecidas existem em Aragão, no sul da França e até na Inglaterra, com o famoso Yule log. Só que nenhuma delas resolveu que o tronco faz cocô. Isso é coisa de catalão.", ""),
    ("caganer", "E aqui entra o segundo protagonista: o Caganer.", ""),
    (None, "Na Catalunha, o presépio não é só a manjedoura. É uma cidade inteira em miniatura, com pastor, ovelha, rio, ponte e os Reis Magos chegando.", ""),
    (None, "E, escondido num cantinho, longe da manjedoura, um boneco agachado, de calça arriada, fazendo cocô. Esse é o Caganer. E achar ele no presépio é brincadeira de criança por lá.", ""),
    (None, "Ele entrou no presépio lá pelo fim do século dezessete, começo do dezoito. E antes disso já aparecia em azulejos que mostravam as profissões.", ""),
    (None, "Por que ele tá ali? Ninguém sabe ao certo. A teoria preferida é que ele aduba a terra do presépio, e isso garante fertilidade e um bom ano.", ""),
    (None, "Tem também quem diga que ele serve pra lembrar que até os poderosos são gente como a gente. Rei, pastor ou Caganer: todo mundo vai ao banheiro.", ""),
    (None, "E tem superstição: dizem que colocar o Caganer dá sorte, e que montar o presépio sem ele dá azar.", ""),
    (None, "Hoje tem Caganer de tudo que é tipo: jogador de futebol, político, rei... e até Papai Noel. Virar Caganer é quase um prêmio de fama.", ""),
    ("2005", "E não mexe com o Caganer. Em 2005, a prefeitura de Barcelona montou o presépio oficial da cidade... sem ele.", ""),
    (None, "A justificativa? Uma lei de civilidade tinha proibido fazer xixi e cocô na rua. O Caganer estaria dando mau exemplo.", ""),
    (None, "Resultado: revolta. Teve até campanha: Salvem o Caganer!", "[laughs]"),
    (None, "No ano seguinte, ele voltou pro presépio oficial. E tem gente que entra escondida de madrugada na praça só pra mudar o Caganer de lugar.", ""),
    ("feira", "Se você quiser levar um pra casa, o lugar é a Fira de Santa Llúcia, em frente à catedral de Barcelona. É a feira de Natal mais antiga da cidade, que acontece pelo menos desde 1786.", ""),
    (None, "São centenas de barracas vendendo musgo, árvore, figurinha de presépio... e pilhas de Tiós e de Caganers. Tudo muito normal.", "[sarcastic]"),
    ("final", "Então, recapitulando: na Catalunha, o Natal tem um tronco que você alimenta, cobre, espanca e que faz cocô de doce. E um presépio com um cara fazendo cocô no cantinho.", ""),
    (None, "E o mais impressionante? Pra eles, isso é a coisa mais normal do mundo. Estranho mesmo é um velhinho invadindo a sua casa pela chaminé.", ""),
    (None, "E aí: você teria coragem de levar um Tió pra casa? Comenta aqui. E se inscreve, porque a próxima tradição é ainda mais esquisita.", ""),
]

SHORT1 = [
    ("inicio", "Na Catalunha, na Espanha, as crianças passam dezembro inteiro dando comida pra um tronco.", ""),
    (None, "Casca de laranja, pão duro, um copinho de água. E toda noite, um cobertorzinho, pra ele não passar frio.", ""),
    (None, "Aí, na véspera de Natal, elas pegam um bastão e descem a lenha nele, cantando: Caga tió!", "[excited]"),
    (None, "Quando levantam o cobertor... tem doce, torrone, presente. O tronco fez cocô de presente.", ""),
    (None, "Até que sai um arenque fedido: é o sinal de que acabou. O nome dele? Caga Tió. E sim, é literal. Vídeo completo no canal.", ""),
]

SHORT2 = [
    ("inicio", "Repara nesse presépio. Pastor, ovelha, os Reis Magos chegando... e ali no cantinho, um sujeito agachado, de calça arriada, fazendo cocô.", ""),
    (None, "Ele se chama Caganer, e na Catalunha ele é uma das figuras mais populares do presépio, desde o fim do século dezessete.", ""),
    (None, "Dizem que ele aduba a terra, que dá sorte, e que presépio sem Caganer dá azar.", ""),
    (None, "Em 2005, a prefeitura de Barcelona montou o presépio oficial sem ele. Teve revolta, campanha Salvem o Caganer... e no ano seguinte, ele voltou.", ""),
    (None, "Hoje tem Caganer de jogador, de político e até de Papai Noel. Agora me diz: você colocaria um no seu presépio?", ""),
]


def montar(titulo, blocos):
    cenas = []
    for secao, fala, tag in blocos:
        c = {"fala": fala, "fala_voz": (tag + " " if tag else "") + voz(fala)}
        if secao:
            c["secao"] = secao
        cenas.append(c)
    return {"titulo": titulo, "estilo": "palito", "cenas": cenas}


if __name__ == "__main__":
    pasta = sys.argv[1] if len(sys.argv) > 1 else "."
    for nome, tit, blocos in (("caga-tio", "O tronco que faz cocô de presente (Caga Tió)", LONGO),
                              ("caga-tio-short-1", "Short: o tronco que faz cocô de presente", SHORT1),
                              ("caga-tio-short-2", "Short: o cara fazendo cocô no presépio", SHORT2)):
        r = montar(tit, blocos)
        json.dump(r, open(f"{pasta}/{nome}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        txt = " ".join(c["fala"] for c in r["cenas"])
        voz_chars = sum(len(c["fala_voz"]) for c in r["cenas"])
        print(f"{nome}: {len(r['cenas'])} blocos, {len(txt.split())} palavras, {voz_chars} caracteres de voz")
