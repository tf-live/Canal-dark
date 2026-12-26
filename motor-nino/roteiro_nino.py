"""Roteiro do vídeo do El Niño (Irmãos Russo). Gera roteiros/el-nino-1877.json no formato da fábrica.
Uso: python3 roteiro_nino.py [saida.json]   -> também roda as provas (fôlego, tamanho, cópia, linguajar de IA)."""
import json, re, sys, os

ELENCO = {"narrador": "CstacWqMhJQlnfLPxRG4", "tico": "tS45q0QcrDHqHoaWdCDR", "polly": "33B4UnXyTNbgLmdEDh5P",
          "nara": "tafm7ExcoJRarAhYvRDv", "nino": "zJ72ys7tsUtDi2rbhNPg", "teo": "7i7dgyCkKt4c16dLtwT3"}
NOMES = {"narrador": "Will", "tico": "TiCo", "polly": "Polly", "nara": "Dra. Nara", "nino": "Vô Nino", "teo": "Téo"}

# (voz, fala na tela, fala para a voz ou None, pausa depois, secao ou None)
B = [
 # ---------------------------------------------------------------- GANCHO
 ("narrador", "Fortaleza, 10 de dezembro de 1878. Num único dia, o cemitério da cidade recebeu 1.004 corpos.",
  "Fortaleza, dez de dezembro de mil oitocentos e setenta e oito. Num único dia, o cemitério da cidade recebeu mil e quatro corpos.", .5, "gancho"),
 ("narrador", "Dezenas de coveiros cavando sem parar. E ainda sobraram 230 pra enterrar no dia seguinte.",
  "Dezenas de coveiros cavando sem parar. E ainda sobraram duzentos e trinta pra enterrar no dia seguinte.", .5, None),
 ("narrador", "Esse dia ganhou nome: o Dia dos Mil Mortos.", None, .8, None),
 ("narrador", "O culpado só foi descoberto noventa anos depois. Bem longe dali. No meio do Oceano Pacífico.", None, .5, None),
 ("narrador", "Ele tem nome de criança. E neste Natal ele voltou, com uma força que a gente nunca tinha medido.", None, 1.0, None),
 # ---------------------------------------------------------------- PROMESSA
 ("narrador", "É, eu tô falando do El Niño.", None, .4, "promessa"),
 ("narrador", "Só que hoje não vai ter mapa vermelho piscando, nem trilha de fim do mundo. Disso o YouTube já tá cheio.", None, .5, None),
 ("narrador", "Eu vou te contar uma história de detetive. Tem vítima, tem pista que ninguém quis ouvir, e tem um culpado que ficou solto por quase um século.", None, .5, None),
 ("narrador", "E no final eu respondo a pergunta que interessa. Em 1877, a seca do El Niño levou um em cada vinte brasileiros. O que esse de agora vai fazer com a gente?",
  "E no final eu respondo a pergunta que interessa. Em mil oitocentos e setenta e sete, a seca do El Niño levou um em cada vinte brasileiros. O que esse de agora vai fazer com a gente?", .4, None),
 ("tico", "Calma. Um em cada vinte?!", None, .3, None),
 ("nino", "Senta aí, que essa história é braba.", None, .7, None),
 # ---------------------------------------------------------------- 1877
 ("narrador", "19 de março de 1877. Dia de São José.", "Dezenove de março de mil oitocentos e setenta e sete. Dia de São José.", .5, "seca"),
 ("narrador", "No sertão, essa data vale mais que previsão do tempo. Choveu até São José? Vai ter roça, vai ter comida.", None, .4, None),
 ("narrador", "Em 77, não choveu.", "Em setenta e sete, não choveu.", .6, None),
 ("narrador", "Nem em 78. Nem em 79.", "Nem em setenta e oito. Nem em setenta e nove.", .7, None),
 ("narrador", "Primeiro morreu a plantação. Depois, o gado. Aí o povo pegou a estrada, a pé, na direção do mar.", None, .5, None),
 ("narrador", "Fortaleza tinha uns 30 mil moradores. Em pouco tempo, mais de 100 mil retirantes estavam acampados em volta da cidade.",
  "Fortaleza tinha uns trinta mil moradores. Em pouco tempo, mais de cem mil retirantes estavam acampados em volta da cidade.", .4, None),
 ("narrador", "Pensa na sua cidade recebendo, de uma vez, três vezes mais gente do que ela tem. Todo mundo com fome.", None, .6, None),
 ("narrador", "E no meio de tanta gente amontoada, chegou a varíola.", None, .5, None),
 ("narrador", "Agora o detalhe que dói: a vacina já existia. Fazia décadas.", None, .7, None),
 ("narrador", "Só em 1878, a varíola matou quase 25 mil pessoas em Fortaleza. Foi no fim desse ano que aconteceu o Dia dos Mil Mortos.",
  "Só em mil oitocentos e setenta e oito, a varíola matou quase vinte e cinco mil pessoas em Fortaleza. Foi no fim desse ano que aconteceu o Dia dos Mil Mortos.", .6, None),
 ("narrador", "Um fotógrafo da cidade retratou os retirantes, e um jornal do Rio, O Besouro, estampou essas fotos em desenho. A fome do sertão chegou impressa na capital do Império.", None, .6, None),
 ("polly", "E o governo? Ficou só olhando?", None, .3, None),
 ("narrador", "Mandou comida. E aí a história fica com muita cara de Brasil.", None, .4, None),
 ("narrador", "Os jornais denunciaram: carne podre, farinha misturada com cal, saca chegando mais leve do que saiu.", None, .5, None),
 ("narrador", "Um senador pediu uma CPI pra investigar o dinheiro da seca. Isso em 1880.", "Um senador pediu uma cê pê í, pra investigar o dinheiro da seca. Isso em mil oitocentos e oitenta.", .3, None),
 ("teo", "E deu em quê?", None, .25, None),
 ("narrador", "Não foi aprovada.", None, .3, None),
 ("teo", "Clássico.", None, .6, None),
 ("narrador", "No Senado, o chefe do governo disse que a solução estava em outras mãos: nas da Providência Divina. E outro senador completou: governo não faz chover.", None, .5, None),
 ("narrador", "Não faz mesmo. Mas faz açude e faz armazém. E não tinha feito.", None, .7, None),
 ("narrador", "Uma parte dos sobreviventes foi embarcada de graça em navios. Uns pros cafezais do Sudeste, outros pros seringais da Amazônia.", None, .6, None),
 ("narrador", "A conta final: perto de 500 mil mortos. Cinco por cento de toda a população do Brasil.",
  "A conta final: perto de quinhentos mil mortos. Cinco por cento de toda a população do Brasil.", .5, None),
 ("narrador", "Na proporção de hoje, seriam mais de 10 milhões de pessoas.", "Na proporção de hoje, seriam mais de dez milhões de pessoas.", .8, None),
 ("nino", "E todo mundo achou que era azar nosso. Castigo do sertão.", None, .4, None),
 ("narrador", "Não era.", None, .9, None),
 # ---------------------------------------------------------------- MUNDO
 ("narrador", "Nos mesmos anos, a chuva também falhou na Índia. Na China. Em pedaços da África.", None, .5, "mundo"),
 ("narrador", "Somando tudo, as estimativas chegam a 50 milhões de mortos. É uma das maiores tragédias da história, e quase ninguém aprende isso na escola.",
  "Somando tudo, as estimativas chegam a cinquenta milhões de mortos. É uma das maiores tragédias da história, e quase ninguém aprende isso na escola.", .5, None),
 ("narrador", "Cada país chorou a sua seca sozinho, sem desconfiar que todas tinham o mesmo dono.", None, .5, None),
 ("polly", "Tá. E quem juntou as peças?", None, .5, None),
 # ---------------------------------------------------------------- CAÇADA
 ("narrador", "Um matemático inglês chamado Gilbert Walker. Em 1904, mandaram ele pra Índia com uma missão: descobrir quando a chuva ia falhar de novo.",
  "Um matemático inglês chamado Gilbert Walker. Em mil novecentos e quatro, mandaram ele pra Índia com uma missão: descobrir quando a chuva ia falhar de novo.", .5, "cacada"),
 ("narrador", "Sem computador. Era uma sala cheia de gente fazendo conta à mão, com dados de tempo do planeta inteiro.", None, .5, None),
 ("narrador", "Depois de anos de conta, apareceu uma coisa esquisita.", None, .4, None),
 ("narrador", "Quando a pressão do ar subia de um lado do Pacífico, ela caía do outro. Depois invertia. Igual gangorra.", None, .5, None),
 ("narrador", "Ele chamou de Oscilação Sul. Só faltava um detalhe: explicar o que empurrava a gangorra.", None, .4, None),
 ("narrador", "Walker morreu em 1958 sem essa resposta.", "Walker morreu em mil novecentos e cinquenta e oito sem essa resposta.", .8, None),
 ("narrador", "Só que a outra metade da resposta já tinha dono fazia gerações: os pescadores de Paita, no norte do Peru.",
  "Só que a outra metade da resposta já tinha dono fazia gerações: os pescadores de Páita, no norte do Peru.", .4, None),
 ("narrador", "De vez em quando, logo depois do Natal, a água do mar esquentava e o peixe sumia.", None, .4, None),
 ("narrador", "Eles chamavam aquela corrente quente de El Niño. O Menino. O Menino Jesus.", None, .7, None),
 ("narrador", "Em 1892, um capitão peruano botou isso no papel. E ninguém ligou uma coisa na outra.",
  "Em mil oitocentos e noventa e dois, um capitão peruano botou isso no papel. E ninguém ligou uma coisa na outra.", .4, None),
 ("nara", "Era a mesma coisa, vista de dois lados! O ar e o mar!", None, .4, None),
 ("narrador", "Quem enxergou isso foi um norueguês, Jacob Bjerknes, em 1969.",
  "Quem enxergou isso foi um norueguês, Iácob Biérknes, em mil novecentos e sessenta e nove.", .5, None),
 ("narrador", "A gangorra do Walker, o menino dos pescadores: eram duas metades do mesmo bicho.", None, .5, None),
 ("narrador", "Noventa e dois anos depois daquele dia de São José, o culpado finalmente tinha nome completo.", None, .6, None),
 ("narrador", "E os cientistas voltaram à cena do crime. Em 1877, lá estava ele: um dos El Niños mais fortes de que se tem notícia.",
  "E os cientistas voltaram à cena do crime. Em mil oitocentos e setenta e sete, lá estava ele: um dos El Niños mais fortes de que se tem notícia.", .9, None),
 # ---------------------------------------------------------------- MOTOR
 ("nara", "Funciona assim, ó. Sabe quando você assopra a sopa, e ela se amontoa na outra borda do prato?", None, .4, "motor"),
 ("nara", "O vento faz isso com o Pacífico. Empurra a água quente lá pro lado da Ásia.", None, .4, None),
 ("nara", "De tempos em tempos, esse vento cansa. E a água quente escorre de volta, pro lado da América.", None, .5, None),
 ("narrador", "Só que essa sopa tem o tamanho de um oceano. Quando ela muda de lado, a chuva do planeta inteiro muda de endereço.", None, .5, None),
 ("narrador", "Aqui no Brasil, o resultado é um país rachado ao meio: chuva demais no Sul, chuva de menos no Norte e no Nordeste.", None, .9, None),
 # ---------------------------------------------------------------- AGORA
 ("narrador", "Agora vem comigo pra 2026.", "Agora vem comigo pra dois mil e vinte e seis.", .4, "agora"),
 ("narrador", "Segundo a Organização Meteorológica Mundial, este é o El Niño mais forte desde 1950, quando começaram as medições modernas.",
  "Segundo a Organização Meteorológica Mundial, este é o El Niño mais forte desde mil novecentos e cinquenta, quando começaram as medições modernas.", .4, None),
 ("narrador", "O pico é esperado pra janeiro. No Pacífico, a água deve passar de três graus e meio acima do normal.", None, .4, None),
 ("narrador", "Parece pouco? Num prato desse tamanho, é calor que não acaba mais.", None, .6, None),
 ("narrador", "E o ano já tá com a cara dele. Entre 2 e 7 de novembro, sete tornados passaram pelo Sul do Brasil.",
  "E o ano já tá com a cara dele. Entre dois e sete de novembro, sete tornados passaram pelo Sul do Brasil.", .5, None),
 ("narrador", "No dia 20, foi a vez de Tupanciretã, no Rio Grande do Sul. Cinco pessoas morreram, e boa parte da cidade foi atingida.",
  "No dia vinte, foi a vez de Tupanciretã, no Rio Grande do Sul. Cinco pessoas morreram, e boa parte da cidade foi atingida.", .7, None),
 ("narrador", "Dois dias antes do Natal, o Rio de Janeiro bateu, pela primeira vez, o topo da sua escala de calor. Ela existe desde 2024.",
  "Dois dias antes do Natal, o Rio de Janeiro bateu, pela primeira vez, o topo da sua escala de calor. Ela existe desde dois mil e vinte e quatro.", .5, None),
 ("narrador", "E a cheia do Rio Paraná, com a Itaipu abrindo as comportas? Chuva demais no Sul é a marca registrada dele. Tem um vídeo só disso aqui no canal.", None, .6, None),
 ("narrador", "Só um cuidado: o El Niño não fabrica tornado nem onda de calor. Ele vicia o dado: com ele no jogo, o tempo ruim sai mais vezes.", None, .5, None),
 ("tico", "Tá. É agora que a gente entra em pânico?", None, .4, None),
 ("narrador", "Não. E é aqui que eu discordo dos canais do fim do mundo.", None, .8, None),
 # ---------------------------------------------------------------- VIRADA
 ("narrador", "Presta atenção: em 1877, quem matou não foi o oceano.", "Presta atenção: em mil oitocentos e setenta e sete, quem matou não foi o oceano.", .5, "virada"),
 ("narrador", "Foi a surpresa. Ninguém sabia que vinha. Ninguém guardou comida. Quase ninguém estava vacinado.", None, .7, None),
 ("narrador", "E a ciência demorou pra aprender. Em 1982 veio um El Niño gigante, e os cientistas só notaram quando ele já tinha meses de estrada.",
  "E a ciência demorou pra aprender. Em mil novecentos e oitenta e dois veio um El Niño gigante, e os cientistas só notaram quando ele já tinha meses de estrada.", .4, None),
 ("narrador", "Chegavam medidas de água quente demais, e o pessoal achou que era erro do aparelho.", None, .5, None),
 ("narrador", "Foi a vergonha que faltava. Depois dessa, espalharam quase 70 boias pelo Pacífico, presas no fundo do mar, medindo a água dia e noite.",
  "Foi a vergonha que faltava. Depois dessa, espalharam quase setenta boias pelo Pacífico, presas no fundo do mar, medindo a água dia e noite.", .5, None),
 ("narrador", "Por isso, desta vez, o aviso chegou com meses de antecedência.", None, .6, None),
 ("narrador", "A varíola perdeu pra vacina. Sumiu do planeta em 1980.", "A varíola perdeu pra vacina. Sumiu do planeta em mil novecentos e oitenta.", .5, None),
 ("narrador", "E o sertão de hoje tem açude, cisterna e estrada. Seca ainda machuca muito. Mas não leva mais meio milhão de pessoas.", None, .6, None),
 ("narrador", "O risco de 2027 é outro: temporal no Sul, calor de rachar, rio baixo no Norte.",
  "O risco de dois mil e vinte e sete é outro: temporal no Sul, calor de rachar, rio baixo no Norte.", .5, None),
 ("polly", "E o que eu faço com isso?", None, .4, None),
 ("narrador", "Uma coisa bem prática. Manda um SMS com o seu CEP pro número 40199. É de graça. Aí a Defesa Civil te avisa quando tiver risco na sua região.",
  "Uma coisa bem prática. Manda um ésse eme ésse com o seu cep pro número quatro, zero, um, nove, nove. É de graça. Aí a Defesa Civil te avisa quando tiver risco na sua região.", .5, None),
 ("narrador", "Em 1877, ninguém recebeu aviso nenhum. Hoje ele toca no seu bolso.",
  "Em mil oitocentos e setenta e sete, ninguém recebeu aviso nenhum. Hoje ele toca no seu bolso.", 1.0, None),
 # ---------------------------------------------------------------- FECHO
 ("narrador", "Lá em Paita, os pescadores deram o nome de Menino porque ele chegava no Natal.",
  "Lá em Páita, os pescadores deram o nome de Menino porque ele chegava no Natal.", .5, "fecho"),
 ("narrador", "Este vídeo foi feito na semana do Natal, em dezembro de 2026. E o Menino veio de novo.",
  "Este vídeo foi feito na semana do Natal, em dezembro de dois mil e vinte e seis. E o Menino veio de novo.", .5, None),
 ("narrador", "A diferença é que agora a gente sabe o nome dele, sabe onde ele mora e mede a temperatura dele todo santo dia.", None, .6, None),
 ("narrador", "Previsão não segura chuva. Mas dá tempo de se preparar. E foi despreparo que fez o Dia dos Mil Mortos.", None, .9, None),
 ("nino", "Pode checar: é tudo verdade.", None, .6, None),
 ("narrador", "Me conta nos comentários: você já tinha ouvido falar do Dia dos Mil Mortos? E se inscreve, que de cinco em cinco dias tem história nova por aqui.", None, .4, None),
]

def roteiro():
    cenas, n = [], 0
    for voz, fala, fv, pausa, sec in B:
        if sec: n += 1
        c = {"voz": voz, "fala": fala, "fala_voz": fv or fala, "pausa": pausa, "cena": n}
        if sec: c["secao"] = sec
        cenas.append(c)
    return {"titulo": "O El Niño que matou 500 mil brasileiros (e o que muda em 2027)", "vozes_por_bloco": True,
            "elenco": ELENCO, "elenco_nomes": NOMES, "cenas": cenas}

limpa = lambda t: re.findall(r"[0-9a-zà-ÿ]+", re.sub(r"\[[^\]]*\]", " ", t.lower()))
def iguais(nosso, base, n=7):
    a, b, onde, achou, i = limpa(nosso), limpa(base), {}, [], 0
    for j in range(len(b) - n + 1): onde.setdefault(tuple(b[j:j+n]), []).append(j)
    while i <= len(a) - n:
        maior = 0
        for j in onde.get(tuple(a[i:i+n]), []):
            k = n
            while i+k < len(a) and j+k < len(b) and a[i+k] == b[j+k]: k += 1
            maior = max(maior, k)
        if maior: achou.append(" ".join(a[i:i+maior]))
        i += maior or 1
    return achou

IA = r"\b(fascinante|mergulh\w+|jornada|em um mundo|prepare-se|descubra|revel\w+|vale (lembrar|ressaltar|destacar)|é importante (notar|ressaltar|destacar)|além disso|portanto|nesse sentido|no entanto|contudo|entretanto|incrível|impressionante|surpreendente|chocante|desvend\w+|explor\w+|neste vídeo|ao longo d|testemunh\w+|crucial|fundamental|verdadeiramente|simplesmente|não é apenas|não apenas|mais do que|em suma|em resumo|afinal de contas|sem dúvida|de fato|tapeçaria|intrincad\w+|multifacetad\w+|cenário|panorama|legado|eco\w*|ressoa\w*)\b"

if __name__ == "__main__":
    r = roteiro()
    sai = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/nino/el-nino-1877.json"
    json.dump(r, open(sai, "w"), ensure_ascii=False, indent=1)
    voz = " ".join(c["fala_voz"] for c in r["cenas"]); tela = " ".join(c["fala"] for c in r["cenas"])
    p = len(limpa(voz)); pausas = sum(c["pausa"] for c in r["cenas"])
    print(f"blocos {len(r['cenas'])} | palavras na voz {p} | letras (crédito ElevenLabs) {sum(len(c['fala_voz']) for c in r['cenas'])}")
    for ppm in (143, 150, 162): s = p / ppm * 60; print(f"  a {ppm} ppm: {int(s)//60}min{int(s)%60:02d} de fala (as pausas escritas somam {pausas:.0f}s, parte já está no ritmo)")
    from collections import Counter
    print("  falas por voz:", dict(Counter(c["voz"] for c in r["cenas"])))
    # fôlego
    ruim = []
    for c in r["cenas"]:
        for tr in re.split(r"[,.;:!?…]+", c["fala_voz"]):
            if len(tr.split()) > 12: ruim.append((len(tr.split()), tr.strip()))
    print(f"FÔLEGO: {len(ruim)} trecho(s) com mais de 12 palavras sem pausa"); [print("   ", n, t) for n, t in ruim]
    # linguajar de IA
    ia = [(m.group(0), c["fala"][:60]) for c in r["cenas"] for m in re.finditer(IA, c["fala"], flags=re.I)]
    print(f"LINGUAJAR DE IA: {len(ia)} achado(s)"); [print("   ", a) for a in ia]
    # cópia
    for nome in ("curioso", "nostalgia"):
        f = f"/home/claude/work/nino/bases/{nome}.txt"
        if os.path.exists(f):
            ig = iguais(tela, open(f).read()); print(f"CÓPIA x {nome}: {len(ig)} trecho(s) de 7+ palavras iguais", ig[:5])
