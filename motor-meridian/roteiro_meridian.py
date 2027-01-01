"""Roteiro do vídeo "Projeto Meridian" (Irmãos Russo). Gera roteiros/projeto-meridian.json no formato da fábrica.
Uso: python3 roteiro_meridian.py [saida.json] [ver]   -> roda as provas (fôlego, tamanho, linguajar de IA) e, com `ver`, mostra a voz de cada fala.
Fatos: /home/claude/work/meridian/fatos.md (toda linha com fonte). Fechado em 31/12/2026.
EM UMA FRASE: o Pentágono quer saber como será a guerra daqui a vinte anos, MAS entrega a pergunta a um grupo puxado por dois homens
que vendem ao próprio Pentágono, POR ISSO o estudo vai parar na Justiça antes de ficar pronto, e o relatório de 28/01 nasce com uma dúvida colada.
SÓ NOSSO: (1) o calendário dos oito dias, com o que NÃO se sabe dito em voz alta; (2) Eisenhower dos dois lados (Solarium, 1953, e o aviso de 1961);
(3) os três pontos em que a história encosta no Brasil (ONU, Starlink, terras raras de Goiás).
TOM: manda a seriedade; tempera uma ironia leve com a burocracia e com as promessas. Nenhuma opinião do canal."""
import json, re, sys, os

ELENCO = {"narrador": "CstacWqMhJQlnfLPxRG4", "tico": "tS45q0QcrDHqHoaWdCDR", "polly": "33B4UnXyTNbgLmdEDh5P",
          "nara": "tafm7ExcoJRarAhYvRDv", "nino": "zJ72ys7tsUtDi2rbhNPg", "teo": "7i7dgyCkKt4c16dLtwT3"}
NOMES = {"narrador": "Will", "tico": "TiCo", "polly": "Polly", "nara": "Dra. Nara", "nino": "Vô Nino", "teo": "Téo"}
TITULO = "Projeto Meridian: por que o Pentágono chamou Elon Musk para pensar a guerra do futuro"

# ---------------------------------------------------------------- números e nomes na voz
U = "zero um dois três quatro cinco seis sete oito nove dez onze doze treze catorze quinze dezesseis dezessete dezoito dezenove".split()
D = "_ _ vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()
C = "_ cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos".split()
def ate999(n):
    if n == 100: return "cem"
    p = []
    if n >= 100: p.append(C[n // 100]); n %= 100
    if n >= 20:
        p.append(D[n // 10]); n %= 10
        if n: p.append(U[n])
    elif n or not p: p.append(U[n])
    return " e ".join(p)
def ext(n):
    n = int(n)
    if n < 1000: return ate999(n)
    m, r = divmod(n, 1000); a = "mil" if m == 1 else ate999(m) + " mil"
    if not r: return a
    return a + (" e " if r < 100 or r % 100 == 0 else " ") + ate999(r)
# nome na tela -> como se fala (aplicado antes dos números)
FALA = [("Quantico", "Quântico"), ("Pete Hegseth", "Pít Régsef"), ("Hegseth", "Régsef"), ("Palmer Luckey", "Pálmer Lâqui"), ("Luckey", "Lâqui"),
        ("Newt Gingrich", "Niút Guíngritch"), ("Gingrich", "Guíngritch"), ("Emil Michael", "Emíl Máicol"), ("MITRE", "Máiter"),
        ("Meridian", "Merídian"), ("SpaceX", "Spêice Éx"), ("DOGE", "Dóji"), ("Uber", "Úber"), ("Oculus", "Óculus"), ("Anduril", "Andúril"),
        ("Fury", "Fiúri"), ("Grok", "Gróque"), ("Palantir", "Pálantir"), ("Oracle", "Óracol"), ("Baltimore", "Báltimor"),
        ("Dwight Eisenhower", "Duáit Áizen-ráuer"), ("Eisenhower", "Áizen-ráuer"), ("Solarium", "Solárium"), ("Artemis 2", "Ártemis dois"),
        ("Amy Berman Jackson", "Êimi Bérman Jackson"), ("Sputnik", "Spútinik"), ("Dia D", "Dia Dê")]
def voz_de(t):
    for a, b in FALA: t = t.replace(a, b)
    t = re.sub(r"(\d+)%", lambda m: ext(m.group(1)) + " por cento", t)
    t = re.sub(r"(\d+),(\d+)", lambda m: ext(m.group(1)) + " vírgula " + ext(m.group(2)), t)
    t = re.sub(r"(\d{1,3})\.(\d{3})", lambda m: ext(m.group(1) + m.group(2)), t)
    return re.sub(r"\d+", lambda m: ext(m.group(0)), t)

N, PO, TE, NI, NA, TI = "narrador", "polly", "teo", "nino", "nara", "tico"
MAIS = .1   # respiro a mais entre as falas: com as pausas escritas o vão médio era 0,43 s; o do vídeo de Cuba era 0,52 s
# (voz, fala na tela, fala para a voz ou None (= automática), pausa depois, secao ou None)
B = [
 # ================================================================ GANCHO
 (N, "Quantico, Virgínia. 30 de setembro de 2026.", None, .5, "gancho"),
 (N, "Uns 600 militares americanos escutam o chefe do Pentágono.", None, .4, None),
 (N, "No minuto 30 do discurso, ele pede que três homens da plateia fiquem de pé.", None, .5, None),
 (N, "O primeiro é Elon Musk, dono da SpaceX.", None, .3, None),
 (N, "O segundo é um inventor de trinta e poucos anos, que fabrica caça sem piloto.", None, .3, None),
 (N, "O terceiro é um ex-presidente da Câmara, que um dia prometeu uma base na Lua.", None, .6, None),
 (N, "A missão dos três: dizer, em 120 dias, como vai ser a guerra do futuro.", None, .4, None),
 (N, "Nas palavras do secretário: de debaixo da terra até além da Lua.", None, .7, None),
 (N, "Só tem um detalhe.", None, .3, None),
 (N, "Dois desses três fundaram empresas que hoje vendem pro próprio Pentágono.", None, 1.0, None),
 # ================================================================ PROMESSA
 (N, "O nome disso é Projeto Meridian. E sim: aconteceu de verdade.", None, .4, "promessa"),
 (N, "Em dezembro, a notícia voltou a circular nas redes. Só que sem a data.", None, .3, None),
 (N, "E a história é bem maior do que cabe num post.", None, .5, None),
 (N, "Então bora por partes. O que é esse projeto? Quem são os três?", None, .3, None),
 (N, "O que eles podem fazer, e o que não podem?", None, .3, None),
 (N, "Por que o estudo foi parar na Justiça, antes de ficar pronto?", None, .3, None),
 (N, "E o que o Brasil tem a ver com isso?", None, .5, None),
 (N, "Aviso logo: aqui não tem torcida. Tem data, tem número e tem fonte.", None, .4, None),
 (N, "Tudo aqui vale até 31 de dezembro de 2026. A história tá andando.", "Tudo aqui vale até trinta e um de dezembro, de dois mil e vinte e seis. A história tá andando.", 0.5, None),
 (N, "E guarda uma coisa pro final.", None, .3, None),
 (N, "O presidente americano que fez o estudo secreto mais famoso desse tipo...", None, .2, None),
 (N, "...foi o mesmo que, oito anos depois, avisou do perigo.", None, .6, None),
 (PO, "Pera. O Elon Musk vai comandar soldado?", None, .3, None),
 (N, "Não vai. E essa é a primeira coisa pra entender.", None, .8, None),
 # ================================================================ QUANTICO
 (N, "Volta pra Quantico. É uma base dos fuzileiros navais, perto de Washington.", None, .4, "quantico"),
 (N, "Quem fala é Pete Hegseth, o secretário de Defesa de Donald Trump.", None, .3, None),
 (N, "O governo agora também usa outro nome pro cargo: secretário da Guerra.", None, .5, None),
 (N, "A plateia não é de generais. São sargentos e capitães.", None, .3, None),
 (N, "De manhã, o secretário tinha feito exercício físico com a tropa. Na camiseta: “Isto é guerra”.", None, .4, None),
 (N, "Um ano antes, no mesmo lugar, ele tinha falado pra cúpula das Forças Armadas.", None, .4, None),
 (N, "O discurso dura 52 minutos, e traz seis anúncios.", None, .4, None),
 (N, "O primeiro é um comando militar novo, só pra drones e robôs.", None, .3, None),
 (N, "O nome: Comando de Guerra Autônoma. A gente volta nele.", None, .5, None),
 (N, "Tem também uma base nova, energia própria nos quartéis, e um escritório de assuntos religiosos.", None, .3, None),
 (N, "E um corte: 20% a menos de generais e almirantes.", None, .5, None),
 (N, "Mas o anúncio que rodou o mundo foi o segundo.", None, .4, None),
 (N, "Hegseth diz que ele olha mais longe. Décadas à frente.", None, .4, None),
 (N, "Pra ele, o Pentágono não pode prever sozinho a guerra do futuro.", None, .3, None),
 (N, "O motivo, segundo o secretário: lá dentro, as mesmas pessoas perguntam e respondem.", None, .4, None),
 (N, "Por isso, ele chama gente de fora.", None, .4, None),
 (N, "O estudo, diz Hegseth, é “futurista de propósito”.", None, .4, None),
 (N, "O prazo é de 120 dias. Vence em 28 de janeiro de 2027.", "O prazo é de cento e vinte dias. Vence em vinte e oito de janeiro, de dois mil e vinte e sete.", 0.4, None),
 (N, "No fim, sai um relatório público, e um anexo secreto.", None, .4, None),
 (N, "E a primeira reunião acontece ali mesmo, logo depois do discurso.", None, .3, None),
 (N, "Numa sala protegida contra escuta, a menos de 200 metros do palco.", None, .4, None),
 (N, "No dia seguinte, já tem a segunda. Com dois senadores na mesa.", None, .8, None),
 # ================================================================ O ESTUDO: o que é e o que não é
 (N, "Agora, o que o Projeto Meridian não é.", None, .4, "estudo"),
 (N, "Não é um comando. Nenhum dos três manda em tropa.", None, .3, None),
 (N, "Não é um programa de armas. É um estudo.", None, .4, None),
 (N, "O próprio Hegseth avisou: não é pra escrever estratégia, nem política nova.", None, .4, None),
 (N, "É pra apontar duas coisas.", None, .3, None),
 (N, "Em que terrenos os Estados Unidos precisam mandar. E que capacidades precisam dominar.", None, .5, None),
 (N, "O horizonte, segundo o Pentágono, é de dez a vinte anos.", None, .5, None),
 (N, "E quem chefia o estudo não é nenhum dos três.", None, .3, None),
 (N, "É Emil Michael, o diretor de tecnologia do Pentágono.", None, .3, None),
 (N, "Ele veio do Vale do Silício. Foi executivo do Uber.", None, .3, None),
 (N, "Em 2025, o Senado aprovou o nome dele. Foi por 54 votos a 43.", None, .5, None),
 (N, "Quem escreve o relatório também não são os três.", None, .3, None),
 (N, "É a MITRE, uma entidade sem fins lucrativos, que faz pesquisa pro governo.", None, .4, None),
 (N, "O texto público pode ter até 30 páginas.", None, .3, None),
 (N, "E, segundo o Pentágono, a MITRE responde pela análise e pelas recomendações.", None, .5, None),
 (TE, "Então os três fazem o quê?", None, .3, None),
 (N, "São os codiretores. Puxam um grupo de 21 pessoas.", "São os codiretores. Puxam um grupo de vinte e uma pessoas.", .3, None),
 (N, "Segundo a MITRE, as ideias do grupo orientam o relatório.", None, .4, None),
 (N, "E as Forças Armadas foram avisadas: preparem-se pra ligar as próprias pesquisas ao Meridian.", None, .4, None),
 (N, "Até o público pôde mandar ideia. A MITRE abriu uma chamada, até 12 de novembro.", None, .4, None),
 (N, "Guarda esse número, 21. Ele volta.", None, .8, None),
 # ================================================================ MUSK
 (N, "Agora, os três. Começando pelo mais famoso.", None, .4, "musk"),
 (N, "Elon Musk já passou pelo governo Trump.", None, .3, None),
 (N, "Em 2025, ele comandou o DOGE, o departamento criado pra cortar gasto público.", None, .4, None),
 (N, "Entrou como funcionário especial. Esse tipo de cargo tem limite: 130 dias.", None, .4, None),
 (N, "Saiu no fim de maio. E em junho brigou com Trump, em público.", None, .3, None),
 (N, "O motivo foi o pacote de orçamento do presidente.", None, .4, None),
 (N, "Depois, os dois fizeram as pazes.", None, .4, None),
 (N, "O Meridian é o primeiro papel oficial de Musk, desde a briga.", None, .5, None),
 (N, "Nesse meio tempo, a empresa dele mudou de tamanho.", None, .3, None),
 (N, "Em fevereiro de 2026, a SpaceX comprou a empresa de inteligência artificial do próprio Musk.", None, .3, None),
 (N, "Em junho, estreou na bolsa.", None, .4, None),
 (N, "E só em 2026, fechou mais de 8 bilhões de dólares em contratos de defesa.", None, .3, None),
 (N, "A conta é da rádio pública americana, feita com anúncios oficiais.", None, .4, None),
 (N, "Tem satélite pra rastrear avião e míssil. Tem rede de comunicação militar. Tem lançamento de foguete.", None, .3, None),
 (N, "A SpaceX tem até uma divisão só pra governo.", None, .4, None),
 (N, "Boa parte vai pro Domo de Ouro, o escudo antimíssil de Trump.", None, .3, None),
 (N, "O custo estimado do escudo: 185 bilhões de dólares.", None, .5, None),
 (N, "E os críticos lembram do DOGE.", None, .3, None),
 (N, "Na época, diziam que Musk ganhou influência sobre órgãos que fiscalizam as empresas dele.", None, .6, None),
 # ================================================================ LUCKEY
 (N, "O segundo nome é Palmer Luckey.", None, .3, "luckey"),
 (N, "Com vinte e poucos anos, ele vendeu pro Facebook a Oculus, de óculos de realidade virtual.", None, .3, None),
 (N, "O negócio foi de uns 2 bilhões de dólares.", None, .4, None),
 (N, "Em 2017, ele saiu do Facebook, demitido. No mesmo ano, fundou a Anduril.", None, .4, None),
 (N, "A Anduril fabrica drone, míssil, e um caça sem piloto chamado Fury.", None, .3, None),
 (N, "O Fury é um caça-robô, feito pra voar ao lado de um piloto humano.", None, .3, None),
 (N, "A empresa faz também um submarino-robô, que a Austrália encomendou.", None, .3, None),
 (N, "E o programa de computador que comanda tudo isso junto.", None, .4, None),
 (N, "A fábrica principal fica em Ohio. A promessa é de 4 mil empregos.", None, .4, None),
 (N, "Em maio de 2026, investidores avaliaram a empresa em 61 bilhões de dólares.", None, .4, None),
 (N, "Luckey foge do figurino de executivo: camisa havaiana, bermuda e chinelo.", None, .4, None),
 (N, "E seis dias depois de Quantico, Trump foi a um evento da Anduril.", None, .3, None),
 (N, "Perto de Baltimore, a empresa lançou um estaleiro pra peças de submarino nuclear.", None, .3, None),
 (N, "O governo prometeu comprar o que sair dali. São 2 bilhões e 900 milhões de dólares.", None, .7, None),
 # ================================================================ GINGRICH
 (N, "O terceiro nome é o que menos combina com os outros dois.", None, .3, "gingrich"),
 (N, "Newt Gingrich não tem fábrica. Tem décadas de política.", None, .3, None),
 (N, "Foi presidente da Câmara dos Deputados, nos anos 90.", None, .4, None),
 (NI, "Desse eu lembro. Em 2012, prometeu uma base na Lua.", None, .3, None),
 (N, "Prometeu. Era candidato a presidente, e deu até prazo: 2020.", None, .4, None),
 (N, "Perdeu a disputa dentro do próprio partido. E a base não saiu.", None, .5, None),
 (N, "Tem outro capítulo na biografia dele.", None, .3, None),
 (N, "Em 1995, com Gingrich no comando da Câmara, o Congresso fechou um escritório.", None, .3, None),
 (N, "Era o que avaliava tecnologia pros parlamentares. Tinha quase 200 especialistas.", None, .4, None),
 (N, "Agora, 31 anos depois, ele ajuda a avaliar tecnologia pro Pentágono.", None, .3, None),
 (N, "Quem fez a ligação foi a imprensa americana de defesa.", None, .5, None),
 (N, "E o que Gingrich diz do projeto?", None, .3, None),
 (N, "Que conhecer a arma do futuro é só o começo.", None, .3, None),
 (N, "O que importa é como usar, por que usar, e como definir o sucesso.", None, .5, None),
 (N, "Um registro. A ação na Justiça, que vem aí, não aponta interesse financeiro dele.", None, .8, None),
 # ================================================================ AS ARMAS: o que o grupo estuda
 (N, "E o que esse grupo vai estudar?", None, .3, "armas"),
 (N, "O Pentágono cita cinco tecnologias.", None, .3, None),
 (N, "Inteligência artificial. Sistemas autônomos. Robótica. Energia dirigida. E biotecnologia.", None, .5, None),
 (N, "E os terrenos vão do subsolo ao espaço em volta da Lua.", None, .4, None),
 (N, "Parece ficção. Então vamos ver três dessas coisas no mundo de hoje.", None, .5, None),
 (N, "A primeira: a máquina que age sozinha.", None, .4, None),
 (N, "O campo de prova é a guerra da Ucrânia.", None, .3, None),
 (N, "O governo ucraniano fez uma conta, em março de 2026.", None, .3, None),
 (N, "De cada 100 baixas russas que ele registrou, 96 foram por drone.", None, .4, None),
 (N, "É número de um dos lados da guerra. Mas dá a medida.", None, .4, None),
 (N, "A Ucrânia diz que hoje fabrica 10 milhões de drones por ano.", None, .4, None),
 (N, "No Congresso americano, a lição da Ucrânia virou argumento pro comando novo.", None, .5, None),
 (N, "E aqui entra uma regra que pouca gente conhece.", None, .3, None),
 (N, "Desde 2012, o Pentágono tem uma norma pra arma autônoma.", None, .3, None),
 (N, "Pela norma, arma autônoma é a que escolhe o alvo e ataca, sem nova ordem de uma pessoa.", None, .4, None),
 (N, "A norma não proíbe esse tipo de arma.", None, .3, None),
 (N, "Ela exige “níveis apropriados de julgamento humano”.", None, .4, None),
 (N, "A crítica de entidades de direitos humanos: ninguém definiu o que é “apropriado”.", None, .4, None),
 (PO, "E quem decide o que é apropriado?", None, .3, None),
 (N, "Hoje, uma revisão de alto escalão, dentro do próprio Pentágono.", None, .4, None),
 (N, "Em 2019, um porta-voz disse à imprensa: nenhuma arma tinha precisado passar por ela.", None, 0.3, None),
 (N, "O registro é de uma entidade de direitos humanos.", None, 0.7, None),
 (N, "A segunda tecnologia é a energia dirigida. Em português claro: laser.", None, .4, None),
 (NA, "A conta é simples. Um disparo de laser custa de 1 a 10 dólares.", None, .3, None),
 (NA, "É quase só o combustível do gerador.", None, .4, None),
 (N, "O cálculo é do serviço de pesquisa do Congresso americano.", None, .3, None),
 (N, "Num teste divulgado em fevereiro de 2026, um navio americano derrubou quatro drones com laser.", None, .4, None),
 (N, "Semanas depois, segundo a imprensa, a mesma arma foi usada contra drones do Irã.", None, .4, None),
 (N, "Só que laser tem ponto fraco. Chuva, fumaça e neblina espalham o feixe.", None, .3, None),
 (N, "E o equipamento custa caro. A Marinha estima perto de 100 milhões de dólares por sistema.", None, .6, None),
 (N, "A terceira é a mais distante. O espaço entre a Terra e a Lua.", None, .3, None),
 (N, "O nome técnico é espaço cislunar.", None, .4, None),
 (N, "A Força Espacial americana criou um escritório só pra essa região.", None, .3, None),
 (N, "E estuda mandar cinco satélites militares pra lá.", None, .4, None),
 (N, "A China tem meta: pousar astronautas na Lua antes de 2030.", None, .3, None),
 (N, "Os americanos deram a volta na Lua em abril, com a missão Artemis 2.", None, .3, None),
 (N, "E existe um tratado de 1967, que proíbe base militar na Lua.", None, .4, None),
 (N, "É nesse terreno que o estudo vai pisar.", None, .6, None),
 (N, "E costurando tudo, a inteligência artificial.", None, .3, None),
 (N, "O Pentágono já usa o Grok, o robô de conversa da empresa de Musk.", None, .4, None),
 (N, "No grupo do Meridian, tem até a chefe de uma fábrica de robô humanoide.", None, .4, None),
 (N, "E o diretor Emil Michael já disse o que quer ver.", None, .3, None),
 (N, "Mais cinco empresas como a Anduril, a Palantir e a SpaceX.", None, .5, None),
 (N, "Esse é o argumento de quem defende o projeto.", None, .3, None),
 (N, "A tecnologia de ponta, hoje, tá nas empresas. Não nos quartéis.", None, .4, None),
 (N, "A SpaceX, por exemplo, é vista como a espinha dorsal dos lançamentos militares americanos.", None, .4, None),
 (N, "Nem sempre foi assim.", None, .3, None),
 (N, "Em 1958, depois do susto do Sputnik, o governo criou a própria agência de pesquisa militar.", None, .3, None),
 (N, "Dela saiu a rede que virou a internet.", None, .8, None),
 # ================================================================ VIRADA
 (N, "Até aqui, parece só um grupo de gente experiente pensando no futuro.", None, .4, "virada"),
 (N, "Mas olha de novo quem tá na sala.", None, .4, None),
 (N, "Parte de quem vai dizer do que o Pentágono precisa...", None, .2, None),
 (N, "...vende pro Pentágono.", None, .8, None),
 (N, "E foi isso que levou o estudo pra Justiça.", None, .7, None),
 # ================================================================ O CONFLITO DE INTERESSES
 (N, "Lembra do número 21?", None, .3, "conflito"),
 (N, "Dos 21 participantes, 19 vêm do setor privado.", None, .4, None),
 (N, "A conta é de três entidades que fiscalizam o governo americano.", None, .3, None),
 (N, "Do governo, só dois: Emil Michael, e a cientista-chefe da Força Aérea.", None, .4, None),
 (N, "Na lista tem uma executiva da Oracle, um fundador da Palantir, e um fabricante de barco-robô.", None, .4, None),
 (N, "As entidades somaram os contratos de cada empresa com o Pentágono.", None, .3, None),
 (N, "A Anduril, segundo elas, tem perto de 25 bilhões de dólares.", None, .3, None),
 (N, "A SpaceX, perto de 8 bilhões.", None, .4, None),
 (N, "O argumento delas: esse grupo tem interesse direto no que vai recomendar.", None, .4, None),
 (N, "E os críticos lembram: nenhum dos três codiretores serviu nas Forças Armadas.", None, .5, None),
 (TE, "E isso pode?", None, .3, None),
 (N, "Depende de uma coisa que o Pentágono não respondeu.", None, .4, None),
 (N, "Nos Estados Unidos, funcionário público não pode participar de decisão que mexe no próprio bolso.", None, .3, None),
 (N, "É crime.", None, .3, None),
 (N, "Só que essa lei vale pra funcionário. Pra empresa contratada, não.", None, .4, None),
 (N, "E o Pentágono não disse em qual caso entram Musk e Luckey.", None, .3, None),
 (N, "Quem perguntou foi a rádio pública americana.", None, .4, None),
 (N, "A mesma reportagem ouviu um ex-chefe de ética da Casa Branca.", None, .3, None),
 (N, "Pra ele, proposta de Musk não pode ser lida como serviço público neutro.", None, .3, None),
 (N, "Ele lembra do governo Bush. Quem entrava no Pentágono vendia as ações de empresas de defesa.", None, .4, None),
 (N, "Um ex-funcionário do Pentágono chamou de “enorme conflito de interesses”.", None, .3, None),
 (N, "E deu um exemplo. O estudo pode puxar pra drone e pra satélite, que eles fabricam.", None, .3, None),
 (N, "E não pra tanque, que eles não fabricam.", None, .6, None),
 (N, "Agora, o outro lado.", None, .4, None),
 (N, "Outro ex-funcionário, ouvido pela mesma rádio, vê menos risco.", None, .3, None),
 (N, "Pra ele, dar conselho é uma coisa.", None, .2, None),
 (N, "Escrever a encomenda de uma arma, e depois concorrer a ela, é outra.", None, .4, None),
 (N, "O Pentágono promete proteções contra conflito de interesses, aplicadas pela MITRE.", None, .3, None),
 (N, "A MITRE afirma que o estudo não escolhe fornecedor, nem escreve pedido de compra.", None, .4, None),
 (N, "E Hegseth mantém o argumento do começo.", None, .3, None),
 (N, "Deixar a pergunta só com quem tá dentro também tem viés.", None, .7, None),
 # ================================================================ NA JUSTIÇA
 (N, "As entidades não se convenceram.", None, .3, "justica"),
 (N, "Antes de processar, dizem que ofereceram especialistas próprios pro grupo. Sem resposta.", None, .3, None),
 (N, "Em 2 de novembro, foram à Justiça federal, em Washington.", None, .4, None),
 (N, "A base é uma lei de 1972, sobre comitês que aconselham o governo.", None, .3, None),
 (N, "Ela diz que comitê com gente de fora precisa de estatuto.", None, .3, None),
 (N, "Precisa avisar das reuniões. Precisa abrir a porta. Precisa guardar e mostrar os papéis.", None, .3, None),
 (N, "E precisa ter composição equilibrada.", None, .4, None),
 (N, "Segundo a ação, o Meridian não fez nada disso.", None, .3, None),
 (N, "No grupo tem também um general da reserva, e pesquisadores.", None, .3, None),
 (N, "Pras entidades, eles não equilibram a mesa.", None, .4, None),
 (N, "As entidades lembram outra coisa. O Pentágono já tem um conselho oficial de tecnologia.", None, .3, None),
 (N, "Ele foi criado em fevereiro, com estatuto.", None, .4, None),
 (N, "O pedido ao tribunal: anular o projeto, e proibir o uso das recomendações.", None, .4, None),
 (N, "Um registro importante. A ação não acusa ninguém de direcionar contrato.", None, .3, None),
 (N, "A briga é sobre regra e transparência.", None, .5, None),
 (N, "Em 23 de novembro, veio a primeira decisão.", None, .3, None),
 (N, "A juíza Amy Berman Jackson mandou guardar tudo.", None, .3, None),
 (N, "Ata, rascunho, e-mail, mensagem de texto. Nada pode ser apagado.", None, .4, None),
 (N, "Na ordem, ela descreve as atividades do grupo como “inteiramente opacas”.", None, .4, None),
 (N, "O governo pediu o arquivamento do caso.", None, .3, None),
 (N, "Até o fechamento deste vídeo, a juíza não decidiu se o grupo é legal.", None, .5, None),
 (NI, "Isso já aconteceu uma vez.", None, .3, None),
 (N, "Aconteceu. Com uma comissão de inteligência artificial, criada pelo Congresso em 2018.", None, .3, None),
 (N, "Quem presidia era um ex-chefe do Google.", None, .3, None),
 (N, "Uma entidade processou: a comissão trabalhava quase toda em segredo.", None, .3, None),
 (N, "Em 2020, um juiz mandou abrir as reuniões.", None, .3, None),
 (N, "Detalhe: esse juiz tinha sido indicado por Trump.", None, .5, None),
 (N, "E tem um nó no calendário.", None, .3, None),
 (N, "O relatório do Meridian pode ficar pronto antes de a juíza decidir.", None, .3, None),
 (N, "Quem notou foi a imprensa militar americana.", None, .8, None),
 # ================================================================ OS OITO DIAS
 (N, "E aí, na última semana de dezembro, apareceu um papel novo.", None, .4, "oito"),
 (N, "No dia 29, uma entidade que vigia o setor de inteligência artificial publicou um achado.", None, .3, None),
 (N, "Ela revisou acordos do Pentágono. E achou um, com a SpaceX.", None, .4, None),
 (N, "Assinado em 22 de setembro, pelo escritório de inteligência artificial do Pentágono.", None, .3, None),
 (N, "Sem concorrência. E sem anúncio.", None, .3, None),
 (N, "O Pentágono segura dados de contrato por 90 dias. Por isso, o papel só apareceu agora.", None, .4, None),
 (N, "O valor inicial é de 20 milhões de dólares.", None, .3, None),
 (N, "Mas tem um teto, se todas as opções forem usadas.", None, .3, None),
 (N, "Vai até 2031, e chega a 2,84 bilhões de dólares.", None, .4, None),
 (N, "Segundo a entidade, é o maior acordo conhecido desse escritório. Cinco vezes o segundo.", None, .5, None),
 (N, "Agora olha o calendário.", None, .3, None),
 (N, "Dia 22 de setembro: o acordo.", None, .3, None),
 (N, "Dia 30: Musk de pé, em Quantico.", None, .3, None),
 (N, "Oito dias.", None, .8, None),
 (N, "Aqui precisa cuidado.", None, .3, None),
 (N, "Nenhum registro público liga uma coisa à outra.", None, .3, None),
 (N, "O site que apurou a história procurou. Não achou sinal de participação de Musk na decisão.", None, .4, None),
 (N, "Um funcionário do Pentágono respondeu que o escritório consultou vários fornecedores antes.", None, .3, None),
 (N, "E que o programa pode ser encerrado depois dos primeiros 20 milhões.", None, .3, None),
 (N, "A SpaceX não respondeu.", None, .5, None),
 (N, "O que ainda não se sabe: o que a empresa vai entregar.", None, .3, None),
 (N, "A descrição do registro cabe numa linha: “compras experimentais”.", None, .4, None),
 (N, "Uma professora de direito de contratos públicos comentou o caso.", None, .3, None),
 (N, "Pra ela, é muito dinheiro pra uma lei pensada pra experimento.", None, .4, None),
 (N, "Tem mais uma peça solta. Entre setembro e outubro, a SpaceX abriu 23 vagas, na área de inteligência artificial.", None, .3, None),
 (N, "Os anúncios falavam em centros de dados ultrassecretos.", None, .3, None),
 (N, "De novo: nenhum registro liga as vagas ao acordo.", None, .5, None),
 (N, "E dois dias depois da SpaceX, o Google levou um acordo parecido.", None, .3, None),
 (N, "Também sem concorrência. De até 500 milhões de dólares.", None, .4, None),
 (N, "Em novembro, o fiscal interno do Pentágono abriu uma auditoria.", None, .3, None),
 (N, "É sobre como o departamento fecha contratos e acordos. Ela não cita a SpaceX.", None, .5, None),
 (N, "E um mesmo nome aparece nas duas pontas: Emil Michael.", None, 0.3, None),
 (N, "Ele chefia o estudo. E, desde 2025, o escritório que assinou o acordo responde a ele.", None, 0.3, None),
 (N, "De novo: nenhum registro público mostra participação dele na decisão.", None, 0.8, None),
 # ================================================================ O COMANDO QUE AINDA NÃO EXISTE
 (N, "E o Meridian não é o único anúncio de Quantico que travou.", None, .3, "comando"),
 (N, "Lembra do primeiro? O comando só pra drones e robôs?", None, .3, None),
 (N, "O prazo de Hegseth pra ele funcionar: outubro de 2027.", None, .3, None),
 (N, "Seria o décimo segundo grande comando militar americano.", None, .3, None),
 (N, "E tem muito dinheiro na mesa.", None, 0.3, None),
 (N, "No orçamento de 2027, o governo pediu 54,6 bilhões de dólares, pro grupo de guerra autônoma.", None, 0.3, None),
 (N, "Um ano antes, eram perto de 226 milhões.", None, 0.5, None),
 (N, "Só que comando desse tipo depende de lei. E a lei travou.", None, .4, None),
 (N, "A lei de defesa do ano foi derrotada quatro vezes em dezembro.", None, .3, None),
 (N, "Na última, no Senado, faltaram quatro votos.", None, .3, None),
 (N, "O nó principal nem era o comando.", None, .3, None),
 (N, "A maioria dos democratas queria um limite. Era pro dinheiro das operações contra o Irã.", None, .4, None),
 (N, "O texto ficou pro Congresso novo, com posse marcada pra 3 de janeiro.", None, .3, None),
 (N, "Essa lei anual saiu por 65 anos seguidos. Agora, a sequência tá em risco.", None, .5, None),
 (N, "E o Pentágono tinha um calendário próprio.", None, 0.3, None),
 (N, "Um memorando interno marcava o passo seguinte.", None, 0.3, None),
 (N, "Mandar a Trump, até 7 de janeiro, o nome do primeiro comandante.", None, 0.3, None),
 (N, "Quem mostrou o papel foi a imprensa de defesa americana.", None, 0.5, None),
 (N, "E tem crítica ao próprio comando.", None, .3, None),
 (N, "O deputado que presidia a comissão de defesa foi direto: “prematuro demais”.", None, .3, None),
 (N, "Analistas dizem que ele pode atrasar os drones, em vez de acelerar.", None, .3, None),
 (N, "E criar generais... bem na hora em que Hegseth corta 20% deles.", None, .8, None),
 # ================================================================ O MUNDO
 (N, "E o resto do mundo? A China prestou atenção.", None, .3, "mundo"),
 (N, "Em outubro, um instituto de Pequim publicou uma análise do Meridian.", None, .3, None),
 (N, "A recomendação: a China devia aprender com o modelo americano.", None, .3, None),
 (N, "Mas evitar, palavras do instituto, os “conflitos de interesse” dele.", None, .5, None),
 (N, "Na ONU, a conversa é outra: pôr regra na arma autônoma.", None, .3, None),
 (N, "O secretário-geral tinha pedido um tratado. O prazo era 2026.", None, .3, None),
 (N, "Em novembro, 128 países se reuniram em Genebra. Não saiu tratado.", None, .3, None),
 (N, "As regras ficaram pra 2028.", None, .3, None),
 (N, "A Cruz Vermelha diz que regular essas armas ficou ainda mais urgente.", None, .7, None),
 # ================================================================ E O BRASIL NISSO
 (PO, "Tá. E o Brasil nisso?", None, .3, "brasil"),
 (N, "O Brasil aparece em três pontos dessa história.", None, .4, None),
 (N, "O primeiro é a própria ONU.", None, .3, None),
 (N, "O Brasil tá no grupo que quer regra obrigatória pra arma autônoma.", None, .3, None),
 (N, "Em novembro, se juntou a outros seis países pra acelerar a negociação.", None, .3, None),
 (N, "E defendeu que o uso dessas armas fique sob controle humano.", None, .3, None),
 (N, "Os Estados Unidos resistem a um acordo obrigatório.", None, .5, None),
 (N, "O segundo ponto tá no céu do Brasil.", None, .3, None),
 (N, "A Starlink, a internet por satélite da SpaceX, passou de 1 milhão de assinantes aqui.", None, .3, None),
 (N, "O número é da Anatel, de outubro de 2026.", None, .3, None),
 (N, "O Brasil é o segundo maior mercado da empresa no mundo.", None, .3, None),
 (N, "Só perde pros Estados Unidos.", None, .4, None),
 (N, "Ou seja. O codiretor do estudo de guerra do Pentágono...", None, .2, None),
 (N, "...comanda a empresa que conecta um milhão de endereços no Brasil.", None, .4, None),
 (N, "É um fato. O peso dele, cada um avalia.", None, .6, None),
 (N, "O terceiro ponto tá debaixo do chão de Goiás.", None, .3, None),
 (N, "No discurso de Quantico, Hegseth pediu cadeias de suprimento em solo americano.", None, .3, None),
 (N, "Na lista dele estavam as terras raras.", None, .3, None),
 (N, "São minerais usados em ímãs. E o ímã vai em motor, em robô e em equipamento militar.", None, .4, None),
 (N, "Só uma mina do Brasil produz isso em escala comercial. Fica em Minaçu, Goiás.", None, .3, None),
 (N, "Em setembro de 2026, ela passou pro controle de uma empresa americana.", None, .3, None),
 (N, "O negócio: cerca de 2,8 bilhões de dólares.", None, .3, None),
 (N, "Antes disso, uma agência do governo americano já tinha financiado a ampliação da mina.", None, .3, None),
 (N, "Foram 565 milhões de dólares.", None, .4, None),
 (N, "E a produção da primeira fase já tem comprador, por 15 anos.", None, 0.3, None),
 (N, "É uma empresa criada só pra isso.", None, 0.3, None),
 (N, "Nela, o Pentágono prometeu investir 750 milhões de dólares.", None, 0.4, None),
 (N, "O Brasil tem a segunda maior reserva conhecida de terras raras. Só a China tem mais.", None, .3, None),
 (N, "E o Congresso brasileiro aprovou, em 2026, uma lei pros minerais críticos.", None, .4, None),
 (N, "É por isso que essa história, que parece distante, encosta no Brasil.", None, .9, None),
 # ================================================================ GRANDE FINAL: EISENHOWER
 (N, "Agora, a promessa do começo.", None, .4, "final"),
 (N, "Volta pra 1953. O presidente americano é um general: Dwight Eisenhower.", None, .3, None),
 (NI, "O comandante do Dia D, na Segunda Guerra.", None, .3, None),
 (N, "Ele precisa decidir como enfrentar a União Soviética.", None, .3, None),
 (N, "E monta um estudo em segredo máximo.", None, .3, None),
 (N, "São três equipes, num porão de uma escola militar, em Washington.", None, .3, None),
 (N, "Tem gente do governo e gente de fora, das universidades.", None, .3, None),
 (N, "Cada equipe defende um caminho diferente. O trabalho dura seis semanas.", None, .3, None),
 (N, "O nome era Projeto Solarium.", None, .3, None),
 (N, "A diretriz que saiu dali guiou o país, durante a Guerra Fria.", None, .5, None),
 (N, "Então chamar gente de fora, em segredo, pra pensar a guerra do futuro...", None, .2, None),
 (N, "...não começou em 2026.", None, .6, None),
 (N, "Só que a história tem uma segunda parte.", None, .3, None),
 (N, "Janeiro de 1961. Eisenhower se despede da presidência, na televisão.", None, .3, None),
 (N, "E deixa um aviso.", None, .3, None),
 (N, "O país tinha criado uma indústria de armas permanente, e enorme.", None, .3, None),
 (N, "E o governo precisava se guardar da influência indevida dela.", None, .3, None),
 (N, "Ele deu nome a isso: “complexo industrial-militar”.", None, .5, None),
 (N, "No mesmo discurso, tem um trecho menos lembrado.", None, .3, None),
 (N, "Ele avisa de outro risco. A política pública virar refém de uma elite científica e tecnológica.", None, .6, None),
 (N, "O mesmo homem fez as duas coisas.", None, .3, None),
 (N, "Ouviu os especialistas. E avisou do poder deles.", None, .7, None),
 (N, "Sessenta e cinco anos depois do aviso, a pergunta continua de pé.", None, .3, None),
 (N, "Como ouvir quem mais entende do assunto...", None, .2, None),
 (N, "...sem deixar a resposta nas mãos de quem pode lucrar com ela?", None, .7, None),
 (N, "O Pentágono responde: a MITRE assina a análise, e o relatório vai ser público.", None, .3, None),
 (N, "Os críticos respondem: reunião fechada, e 19 em 21, não é equilíbrio.", None, .4, None),
 (N, "Quem desempata não é este canal.", None, .3, None),
 (N, "É uma juíza, um Congresso novo, e um relatório de até 30 páginas.", None, .9, None),
 # ================================================================ FECHO
 (N, "Então anota as datas.", None, .3, "fecho"),
 (N, "3 de janeiro: posse do Congresso que vai decidir o comando dos robôs.", None, .3, None),
 (N, "28 de janeiro: vence o prazo do relatório.", None, .3, None),
 (N, "E a qualquer momento: a decisão da juíza.", None, .4, None),
 (N, "Este vídeo foi fechado em 31 de dezembro de 2026. Se a história mudar, a gente volta.", "Este vídeo foi fechado em trinta e um de dezembro, de dois mil e vinte e seis. Se a história mudar, a gente volta.", 0.5, None),
 (TI, "E você? Deixava quem fabrica a arma ajudar a escolher a arma?", None, .3, None),
 (PO, "Ou acha que só quem fabrica sabe o que dá pra fazer?", None, .4, None),
 (NI, "Pode checar: é tudo verdade. As fontes tão na descrição.", None, .5, None),
 (N, "Conta nos comentários. E se inscreve, que a gente segue contando o que tem por trás da notícia.", None, .4, None),
]

def roteiro():
    cenas, n = [], 0
    for voz, fala, fv, pausa, sec in B:
        if sec: n += 1
        c = {"voz": voz, "fala": fala, "fala_voz": (fv or voz_de(fala)).replace("“", "").replace("”", ""), "pausa": round(pausa + MAIS, 2), "cena": n}
        if sec: c["secao"] = sec
        cenas.append(c)
    return {"titulo": TITULO, "vozes_por_bloco": True, "elenco": ELENCO, "elenco_nomes": NOMES, "cenas": cenas}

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

IA = r"\b(fascinante|mergulh\w+|jornada|em um mundo|prepare-se|descubra|revel\w+|vale (lembrar|ressaltar|destacar)|é importante (notar|ressaltar|destacar)|além disso|portanto|nesse sentido|no entanto|contudo|entretanto|incrível|impressionante|surpreendente|chocante|desvend\w+|explor\w+|neste vídeo|ao longo d|testemunh\w+|crucial|fundamental|verdadeiramente|simplesmente|não é apenas|não apenas|mais do que|em suma|em resumo|afinal de contas|sem dúvida|de fato|tapeçaria|intrincad\w+|multifacetad\w+|cenário|panorama|legado|eco|ecoa\w*|ressoa\w*)\b"

if __name__ == "__main__":
    r = roteiro()
    sai = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != "ver" else "/home/claude/work/meridian/projeto-meridian.json"
    json.dump(r, open(sai, "w"), ensure_ascii=False, indent=1)
    voz = " ".join(c["fala_voz"] for c in r["cenas"]); tela = " ".join(c["fala"] for c in r["cenas"])
    p = len(limpa(voz)); pausas = sum(c["pausa"] for c in r["cenas"])
    print(f"blocos {len(r['cenas'])} | palavras na voz {p} | letras (crédito ElevenLabs) {sum(len(c['fala_voz']) for c in r['cenas'])}")
    for ppm in (143, 150, 162): s = p / ppm * 60; print(f"  a {ppm} ppm: {int(s)//60}min{int(s)%60:02d} de fala (as pausas escritas somam {pausas:.0f}s, parte já está no ritmo)")
    print(f"  no ritmo medido do vídeo de Cuba (2.083 palavras em 957 s, com vinheta e pausas): {p / 2083 * 957 / 60:.1f} min")
    from collections import Counter
    print("  falas por voz:", dict(Counter(c["voz"] for c in r["cenas"])))
    sec = [(c["secao"], i) for i, c in enumerate(r["cenas"]) if c.get("secao")]; pal = [len(limpa(c["fala_voz"])) for c in r["cenas"]]
    print("  palavras por seção:", ", ".join(f"{s} {sum(pal[i:(sec[k+1][1] if k+1 < len(sec) else len(pal))])}" for k, (s, i) in enumerate(sec)))
    ruim = []
    for c in r["cenas"]:
        for tr in re.split(r"[,.;:!?…]+", c["fala_voz"]):
            if len(tr.split()) > 12: ruim.append((len(tr.split()), tr.strip()))
    print(f"FÔLEGO: {len(ruim)} trecho(s) com mais de 12 palavras sem pausa"); [print("   ", n, t) for n, t in ruim]
    ia = [(m.group(0), c["fala"][:60]) for c in r["cenas"] for m in re.finditer(IA, c["fala"], flags=re.I)]
    print(f"LINGUAJAR DE IA: {len(ia)} achado(s)"); [print("   ", a) for a in ia]
    dig = [c["fala_voz"] for c in r["cenas"] if re.search(r"\d", c["fala_voz"])]
    print(f"NÚMERO SOLTO NA VOZ: {len(dig)}", dig[:5])
    bases = [f for f in sorted(os.listdir("/home/claude/work/meridian/bases")) if f.endswith(".txt")] if os.path.isdir("/home/claude/work/meridian/bases") else []
    for nome in bases:
        b_ = open(f"/home/claude/work/meridian/bases/{nome}").read(); ig = iguais(tela, b_); ig2 = iguais(voz, b_)
        print(f"CÓPIA x {nome}: {len(ig)} trecho(s) de 7+ palavras iguais na tela, {len(ig2)} na voz", (ig + ig2)[:6])
    if not bases: print("CÓPIA: sem base de vídeo na pasta (prova não feita)")
    if "ver" in sys.argv:
        for i, c in enumerate(r["cenas"]):
            if c["fala_voz"] != c["fala"].replace("“", "").replace("”", ""): print(f"{i:3d} {c['voz'][:4]} | {c['fala_voz']}")
