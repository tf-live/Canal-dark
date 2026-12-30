"""Roteiro do vídeo EUA x Cuba (Irmãos Russo). Gera roteiros/eua-cuba.json no formato da fábrica.
Uso: python3 roteiro_cuba.py [saida.json]   -> também roda as provas (fôlego, tamanho, cópia, linguajar de IA)."""
import json, re, sys, os

ELENCO = {"narrador": "CstacWqMhJQlnfLPxRG4", "tico": "tS45q0QcrDHqHoaWdCDR", "polly": "33B4UnXyTNbgLmdEDh5P",
          "nara": "tafm7ExcoJRarAhYvRDv", "nino": "zJ72ys7tsUtDi2rbhNPg", "teo": "7i7dgyCkKt4c16dLtwT3"}
NOMES = {"narrador": "Will", "tico": "TiCo", "polly": "Polly", "nara": "Dra. Nara", "nino": "Vô Nino", "teo": "Téo"}
TITULO = "EUA x Cuba: como a briga começou, o dinheiro em jogo e o Brasil nisso"

# (voz, fala na tela, fala para a voz ou None, pausa depois, secao ou None)
B = [
 # ---------------------------------------------------------------- GANCHO
 ("narrador", "Havana, 28 de dezembro de 2026. Faltam três minutos pras duas da manhã.",
  "Havana, vinte e oito de dezembro de dois mil e vinte e seis. Faltam três minutos pras duas da manhã.", .5, "gancho"),
 ("narrador", "Quatro caças americanos soltam bombas no porto da capital de Cuba.", None, .6, None),
 ("narrador", "O governo americano diz que destruiu uma fábrica de drones. E que quer ver o povo cubano livre.", None, .4, None),
 ("narrador", "O governo cubano diz que é tudo falso.", None, .7, None),
 ("narrador", "Só que, duas semanas antes das bombas, um jornal americano tinha publicado outra história.", None, .4, None),
 ("narrador", "Meses de reunião secreta entre os dois países. E na mesa, segundo o jornal, estavam porto, mina, petróleo e turismo.", None, 1.0, None),
 # ---------------------------------------------------------------- PROMESSA
 ("narrador", "Então bora por partes. Como essa briga começou? Tem dinheiro por trás?", None, .3, "promessa"),
 ("narrador", "Quem pode entrar do lado de Cuba? E o que sobra pro Brasil?", None, .5, None),
 ("narrador", "Aviso logo: aqui não tem torcida. Tem data, tem número e tem fonte.", None, .4, None),
 ("narrador", "E tudo aqui vale até 30 de dezembro de 2026. A história tá andando.",
  "E tudo aqui vale até trinta de dezembro, de dois mil e vinte e seis. A história tá andando.", .5, None),
 ("polly", "Tá, mas essa briga é de agora?", None, .3, None),
 ("nino", "De agora? Ela é mais velha que eu.", None, .8, None),
 # ---------------------------------------------------------------- 1898
 ("narrador", "Volta pro mesmo porto de Havana. Só que em 1898.", "Volta pro mesmo porto de Havana. Só que em mil oitocentos e noventa e oito.", .5, "porto"),
 ("narrador", "Cuba era colônia da Espanha e lutava pela independência.", None, .3, None),
 ("narrador", "Em fevereiro, um navio de guerra americano, o Maine, explode ali no porto.",
  "Em fevereiro, um navio de guerra americano, o Mêin, explode ali no porto.", .5, None),
 ("narrador", "Foi o estopim. Os Estados Unidos entram na guerra, e a Espanha perde.", None, .4, None),
 ("narrador", "Cuba se livra dos espanhóis... e fica ocupada por tropas americanas.", None, .6, None),
 ("narrador", "Pra tropa ir embora, veio uma condição.", None, .3, None),
 ("narrador", "Cuba tinha que copiar na própria Constituição um texto escrito em Washington.", None, .3, None),
 ("narrador", "Era a Emenda Platt: os americanos ganhavam o direito de intervir na ilha, e de montar bases navais.", None, .4, None),
 ("narrador", "Os cubanos recusaram. Depois aceitaram, em 1901. Era isso, ou a tropa ficava.",
  "Os cubanos recusaram. Depois aceitaram, em mil novecentos e um. Era isso, ou a tropa ficava.", .6, None),
 ("narrador", "Dois anos depois nasce a base de Guantánamo. Aluguel combinado: 2 mil dólares por ano, em moedas de ouro.",
  "Dois anos depois nasce a base de Guantánamo. Aluguel combinado: dois mil dólares por ano, em moedas de ouro.", .4, None),
 ("tico", "E hoje, quanto tá?", None, .3, None),
 ("narrador", "4.085 dólares. Por ano. Dá menos de 2 mil reais por mês, por uma base militar.",
  "Quatro mil e oitenta e cinco dólares. Por ano. Dá menos de dois mil reais por mês, por uma base militar.", .5, None),
 ("narrador", "O cheque sai todo ano. Só que Cuba não desconta.", None, .4, None),
 ("narrador", "O próprio Fidel Castro contou: só o de 1959 foi descontado, e por confusão. O resto ficou guardado.",
  "O próprio Fidel Castro contou: só o de mil novecentos e cinquenta e nove foi descontado, e por confusão. O resto ficou guardado.", .5, None),
 ("teo", "Peraí. Bombardearam um país onde eles pagam aluguel?", None, .3, None),
 ("narrador", "Pagam. Guarda essa gaveta de cheques, que ela volta no final.", None, .9, None),
 # ---------------------------------------------------------------- DONO
 ("narrador", "Agora pula pros anos 50. Quem era o dono de Cuba?", "Agora pula pros anos cinquenta. Quem era o dono de Cuba?", .4, "dono"),
 ("narrador", "Quem responde é um senador americano em campanha, em 1960. O nome dele: John Kennedy.",
  "Quem responde é um senador americano em campanha, em mil novecentos e sessenta. O nome dele: John Kennedy.", .4, None),
 ("narrador", "Num discurso, ele fez a conta. Empresas americanas tinham 40% das terras de cana.",
  "Num discurso, ele fez a conta. Empresas americanas tinham quarenta por cento das terras de cana.", .3, None),
 ("narrador", "90% das minas. 80% dos serviços, como luz e telefone. E quase todo o petróleo.",
  "Noventa por cento das minas. Oitenta por cento dos serviços, como luz e telefone. E quase todo o petróleo.", .5, None),
 ("narrador", "E contou que a companhia telefônica, americana, deu um presente pro ditador Batista.", None, .3, None),
 ("narrador", "Um telefone de ouro. Agradecimento por um aumento na tarifa.", None, .4, None),
 ("polly", "Telefone de ouro?!", None, .3, None),
 ("narrador", "De ouro. E em 1959 a revolução de Fidel Castro derruba Batista.",
  "De ouro. E em mil novecentos e cinquenta e nove, a revolução de Fidel Castro derruba Batista.", .4, None),
 ("narrador", "Logo depois, o novo governo toma as empresas americanas. Usina, refinaria, banco, hotel.", None, .5, None),
 ("narrador", "O governo americano registrou o prejuízo numa lista oficial: 5.913 pedidos de indenização aceitos.",
  "O governo americano registrou o prejuízo numa lista oficial: cinco mil, novecentos e treze pedidos de indenização aceitos.", .3, None),
 ("narrador", "Valor da época: 1 bilhão e 900 milhões de dólares.", "Valor da época: um bilhão e novecentos milhões de dólares.", .4, None),
 ("narrador", "Nunca foi pago. Anota esse número também.", None, .6, None),
 ("narrador", "A resposta americana foi o embargo: proibido comprar de Cuba, proibido vender pra Cuba.", None, .4, None),
 ("narrador", "Quem assinou o embargo total, em fevereiro de 1962, foi aquele mesmo Kennedy. Já presidente.",
  "Quem assinou o embargo total, em fevereiro de mil novecentos e sessenta e dois, foi aquele mesmo Kennedy. Já presidente.", .4, None),
 ("narrador", "E tem um detalhe, contado anos depois pelo assessor de imprensa dele.", None, .3, None),
 ("narrador", "Na véspera, Kennedy pediu um favor: mil charutos cubanos. Pra manhã seguinte.", None, .4, None),
 ("narrador", "O assessor rodou as lojas de Washington, e voltou com 1.200. Aí Kennedy abriu a gaveta e assinou.",
  "O assessor rodou as lojas de Washington, e voltou com mil e duzentos. Aí Kennedy abriu a gaveta e assinou.", .5, None),
 ("teo", "Garantiu o dele e fechou a porta.", None, .3, None),
 ("narrador", "Pois é.", None, .9, None),
 # ---------------------------------------------------------------- MISSEIS
 ("narrador", "No ano anterior, exilados treinados pela CIA tinham tentado invadir a ilha pela Baía dos Porcos.",
  "No ano anterior, exilados treinados pela Sía tinham tentado invadir a ilha, pela Baía dos Porcos.", .3, "misseis"),
 ("narrador", "Em dois dias estavam derrotados. E Fidel se aproximou de vez da União Soviética.", None, .5, None),
 ("narrador", "Em outubro de 1962, um avião espião americano fotografa mísseis soviéticos em Cuba.",
  "Em outubro de mil novecentos e sessenta e dois, um avião espião americano fotografa mísseis soviéticos em Cuba.", .4, None),
 ("narrador", "Foram quase duas semanas com o mundo esperando uma guerra nuclear.", None, .6, None),
 ("narrador", "Terminou em acordo. Os soviéticos tiram os mísseis, e os Estados Unidos prometem não atacar a ilha.", None, .6, None),
 ("nino", "E é aí que o Brasil entra na história.", None, .4, None),
 ("narrador", "O presidente era João Goulart, o Jango.", None, .3, None),
 ("narrador", "Com a ilha ainda cercada por navios, ele manda um general brasileiro a Havana, pra falar com Fidel em pessoa.", None, .4, None),
 ("narrador", "O nome dele: Albino Silva. E um dos assuntos da conversa era justamente a base de Guantánamo.", None, .4, None),
 ("narrador", "Tá nos telegramas diplomáticos da época, hoje abertos pra quem quiser ler.", None, .8, None),
 # ---------------------------------------------------------------- PADRINHO
 ("narrador", "Daí pra frente, Cuba sempre dependeu de um padrinho de fora.", None, .3, "padrinho"),
 ("narrador", "Primeiro a União Soviética, que acabou em 1991. Depois a Venezuela, que mandava petróleo.",
  "Primeiro a União Soviética, que acabou em mil novecentos e noventa e um. Depois a Venezuela, que mandava petróleo.", .4, None),
 ("narrador", "Em 2015 teve até trégua: os dois países reataram relações.", "Em dois mil e quinze teve até trégua: os dois países reataram relações.", .4, None),
 ("narrador", "Durou pouco. E em janeiro de 2026, o padrinho da vez caiu.", "Durou pouco. E em janeiro de dois mil e vinte e seis, o padrinho da vez caiu.", .8, None),
 # ---------------------------------------------------------------- TORNEIRA
 ("narrador", "Dia 3 de janeiro. Tropas americanas capturam o presidente da Venezuela, Nicolás Maduro, e levam pra Nova York.",
  "Dia três de janeiro. Tropas americanas capturam o presidente da Venezuela, Nicolás Maduro, e levam pra Nova York.", .4, "torneira"),
 ("narrador", "Sem Maduro, o petróleo venezuelano para de chegar em Cuba.", None, .3, None),
 ("narrador", "O México suspende os envios. E Trump assina uma ordem: quem vender petróleo pra ilha pode levar tarifa.", None, .5, None),
 ("narrador", "Em março, a rede elétrica de Cuba desaba. O país inteiro no escuro.", None, .4, None),
 ("narrador", "Daí em diante, apagão virou rotina. Falta combustível, falta comida.", None, .6, None),
 ("narrador", "E Trump, em fevereiro: \"talvez a gente faça uma tomada amigável de Cuba\".", None, .4, None),
 ("narrador", "Em março: \"acho que vou ter a honra de tomar Cuba. Posso libertar ou tomar\".", None, .5, None),
 ("polly", "Libertar ou tomar. Qual dos dois?", None, .3, None),
 ("narrador", "Boa pergunta. Segura ela.", None, .6, None),
 ("narrador", "Enquanto isso, longe das câmeras, os dois governos conversavam.", None, .3, None),
 ("narrador", "Em fevereiro, segundo a imprensa americana, o secretário Marco Rubio encontra um neto de Raúl Castro.", None, .3, None),
 ("narrador", "Em abril, diplomatas americanos vão a Havana. Em maio, o diretor da CIA.",
  "Em abril, diplomatas americanos vão a Havana. Em maio, o diretor da Sía.", .3, None),
 ("narrador", "O recado, nas palavras dele: não deixem acontecer com vocês o que aconteceu com Maduro.", None, .6, None),
 ("narrador", "No mesmo mês vaza um relatório da inteligência americana: Cuba teria comprado mais de 300 drones militares.",
  "No mesmo mês vaza um relatório da inteligência americana: Cuba teria comprado mais de trezentos drones militares.", .3, None),
 ("narrador", "E discutido usar contra Guantánamo e contra a Flórida.", None, .4, None),
 ("narrador", "Cuba respondeu que era pretexto fabricado.", None, .5, None),
 ("narrador", "A conversa travou. A última rodada foi em outubro.", None, .4, None),
 ("narrador", "Em novembro, o partido de Trump perde a eleição pro Congresso. A nova maioria assume em 3 de janeiro.",
  "Em novembro, o partido de Trump perde a eleição pro Congresso. A nova maioria assume em três de janeiro.", .4, None),
 ("narrador", "Dezembro: mais sanções, e fuzileiros americanos treinando perto de Guantánamo.", None, .5, None),
 ("narrador", "Dia 28, as bombas. Trinta e duas, segundo Trump.", "Dia vinte e oito, as bombas. Trinta e duas, segundo Trump.", .4, None),
 ("narrador", "Do lado cubano, o balanço oficial foi de um ferido.", None, .4, None),
 ("narrador", "O governo americano mostrou fotos do que seria a fábrica de drones.", None, .3, None),
 ("narrador", "Prova pública de que Cuba ia atacar, até agora, não apareceu.", None, .5, None),
 ("narrador", "Cuba rompeu relações com os Estados Unidos no mesmo dia. E Trump avisou: essa foi a fase um.", None, .4, None),
 ("teo", "Fase um de quê?", None, .3, None),
 ("narrador", "Ele não explicou. Disse só: \"eles vão fazer o que a gente disser\".", None, 1.0, None),
 # ---------------------------------------------------------------- MESA (o dinheiro)
 ("narrador", "Chegou a pergunta que não quer calar. É pra libertar o povo, ou tem dinheiro nisso?", None, .5, "mesa"),
 ("narrador", "Primeiro, o que é justo dizer: o problema da liberdade existe.", None, .3, None),
 ("narrador", "O mesmo grupo governa Cuba desde 1959, num sistema de partido único.",
  "O mesmo grupo governa Cuba desde mil novecentos e cinquenta e nove, num sistema de partido único.", .3, None),
 ("narrador", "E a ONG Prisoners Defenders contou 1.353 presos políticos na ilha em outubro. É recorde.",
  "E a ong Prisoners Defenders contou mil, trezentos e cinquenta e três presos políticos na ilha em outubro. É recorde.", .6, None),
 ("narrador", "Agora olha o que estava na mesa de negociação.", None, .3, None),
 ("narrador", "Lembra do jornal americano? É o USA Today. Um ano de apuração, mais de 30 fontes.",
  "Lembra do jornal americano? É o iú és êi Tudêi. Um ano de apuração, mais de trinta fontes.", .4, None),
 ("narrador", "Segundo ele, Washington queria que Cuba privatizasse estatais. Porto, energia, mineração, turismo.", None, .3, None),
 ("narrador", "E os imóveis tomados depois de 1959, que valem bilhões.", "E os imóveis tomados depois de mil novecentos e cinquenta e nove, que valem bilhões.", .4, None),
 ("narrador", "Uma das fontes foi além: os Estados Unidos guardariam esses bens, e depois leiloariam pra empresas privadas.", None, .4, None),
 ("narrador", "Um funcionário cubano resumiu pro jornal: \"é mais que extorsão, é submissão\".",
  "Um funcionário cubano resumiu pro jornal: é mais que extorsão. É submissão.", .5, None),
 ("narrador", "A Casa Branca não comentou. E atenção: a reportagem não prova que foi isso que levou às bombas.", None, .7, None),
 ("narrador", "Segundo ponto: a conta antiga. Lembra dos 5.913 pedidos de indenização?",
  "Segundo ponto: a conta antiga. Lembra dos cinco mil, novecentos e treze pedidos de indenização?", .3, None),
 ("narrador", "E uma lei americana, de 1996, amarra tudo: o embargo só cai depois desse acerto.",
  "E uma lei americana, de mil novecentos e noventa e seis, amarra tudo: o embargo só cai depois desse acerto.", .4, None),
 ("narrador", "Na reunião de abril, em Havana, a indenização estava na lista dos americanos.", None, .6, None),
 ("narrador", "Terceiro ponto: o que tem debaixo da terra.", None, .3, None),
 ("nara", "Cobalto e níquel. Vão em bateria, em avião e em equipamento militar.", None, .4, None),
 ("narrador", "Cuba tem a quinta maior reserva de cobalto do planeta: 500 mil toneladas, nas contas do Serviço Geológico dos Estados Unidos.",
  "Cuba tem a quinta maior reserva de cobalto do planeta: quinhentas mil toneladas, nas contas do Serviço Geológico dos Estados Unidos.", .3, None),
 ("narrador", "É sete vezes o que os próprios americanos têm.", None, .4, None),
 ("narrador", "A maior mina fica em Moa. A sócia do governo cubano ali é uma empresa do Canadá, a Sherritt.",
  "A maior mina fica em Moa. A sócia do governo cubano ali é uma empresa do Canadá, a Chérrit.", .4, None),
 ("narrador", "Com o bloqueio do petróleo, a mina parou. Com as sanções de maio, a Sherritt se afastou de Cuba.",
  "Com o bloqueio do petróleo, a mina parou. Com as sanções de maio, a Chérrit se afastou de Cuba.", .4, None),
 ("narrador", "Aí apareceu um candidato a comprar o controle da empresa: a firma da família de Ray Washburne, do Texas.",
  "Aí apareceu um candidato a comprar o controle da empresa: a firma da família de Rei Uóshbârn, do Texas.", .3, None),
 ("narrador", "Ele teve cargo no primeiro governo Trump, e arrecada dinheiro de campanha pro partido.", None, .4, None),
 ("narrador", "O acordo é preliminar, e depende de licença do governo americano.", None, .4, None),
 ("narrador", "No primeiro pregão depois das bombas, as ações da Sherritt subiram mais de 60%.",
  "No primeiro pregão depois das bombas, as ações da Chérrit subiram mais de sessenta por cento.", .5, None),
 ("teo", "Então foi pelo cobalto!", None, .3, None),
 ("narrador", "Calma. A mina fica a 800 quilômetros do porto bombardeado.", "Calma. A mina fica a oitocentos quilômetros do porto bombardeado.", .3, None),
 ("narrador", "E um analista da CNN Brasil escreveu assim: não há evidência pública de que os minerais pesaram na decisão militar.",
  "E um analista da cê ene ene Brasil escreveu assim: não há evidência pública de que os minerais pesaram na decisão militar.", .5, None),
 ("narrador", "Tem outras explicações na praça: o calendário do Congresso, e a disputa antiga com Rússia e China.", None, .4, None),
 ("narrador", "E do lado cubano também tem dinheiro. Um conglomerado dos militares controla perto de 40% da economia.",
  "E do lado cubano também tem dinheiro. Um conglomerado dos militares controla perto de quarenta por cento da economia.", .6, None),
 ("narrador", "Então dá pra provar que foi por dinheiro? Não dá.", None, .4, None),
 ("narrador", "Dá pra dizer que não tinha dinheiro na mesa? Também não.", None, .5, None),
 ("polly", "Libertar ou tomar...", None, .4, None),
 ("narrador", "Pode ser uma, pode ser a outra, podem ser as duas. Com os fatos na mão, quem julga é você.", None, 1.0, None),
 # ---------------------------------------------------------------- ALIADOS
 ("narrador", "Próxima pergunta: quem entra na briga do lado de Cuba?", None, .4, "aliados"),
 ("narrador", "A Rússia chamou o ataque de agressão não provocada.", None, .3, None),
 ("narrador", "Putin ligou pro presidente cubano e prometeu \"firme solidariedade\".", None, .4, None),
 ("narrador", "Ajuda concreta? Até agora, nenhuma foi anunciada.", None, .4, None),
 ("narrador", "A Rússia tá presa na guerra da Ucrânia. Em março até mandou um petroleiro. Tropa é outra conversa.", None, .5, None),
 ("narrador", "A China condenou \"veementemente\" e pediu o fim das operações militares.", None, .3, None),
 ("narrador", "Só que o foco dela é Taiwan e o Pacífico. Analistas apostam em ajuda indireta, no máximo.", None, .5, None),
 ("narrador", "A Venezuela era a grande aliada. Hoje, quem governa lá coopera com Washington.", None, .4, None),
 ("narrador", "México, Canadá e Brasil assinaram uma nota juntos: nada de novos ataques, e ajuda humanitária pra ilha.",
  "México, Canadá e Brasil assinaram uma nota juntos. Nada de novos ataques, e ajuda humanitária pra ilha.", .4, None),
 ("narrador", "E os Estados Unidos também têm apoio: Argentina e Colômbia ficaram do lado do bombardeio.", None, .4, None),
 ("narrador", "Na ONU, o Conselho de Segurança se reuniu no dia seguinte. Terminou sem decisão.", None, .5, None),
 ("narrador", "O placar, até 30 de dezembro: muita nota de repúdio. Nenhum anúncio de soldado, navio ou avião.",
  "O placar, até trinta de dezembro: muita nota de repúdio. Nenhum anúncio de soldado, navio ou avião.", .5, None),
 ("nino", "Em 62, Cuba tinha mísseis soviéticos no quintal. Agora tem telefonema.",
  "Em sessenta e dois, Cuba tinha mísseis soviéticos no quintal. Agora tem telefonema.", 1.0, None),
 # ---------------------------------------------------------------- BRASIL
 ("narrador", "E o Brasil nisso tudo? Começa pelo que já aconteceu.", None, .4, "brasil"),
 ("narrador", "Nenhum brasileiro se feriu. Uns 160 vivem em Cuba, e a embaixada segue aberta, segundo o Itamaraty.",
  "Nenhum brasileiro se feriu. Uns cento e sessenta vivem em Cuba, e a embaixada segue aberta, segundo o Itamaraty.", .4, None),
 ("narrador", "A Copa Airlines, que liga o Brasil à ilha, cancelou voos por dois dias.",
  "A Copa Érlaines, que liga o Brasil à ilha, cancelou voos por dois dias.", .5, None),
 ("narrador", "O governo brasileiro condenou o ataque, e chamou de violação do direito internacional.", None, .3, None),
 ("narrador", "Aqui dentro, tem quem aplauda essa posição e tem quem critique.", None, .5, None),
 ("narrador", "No bolso, por enquanto, quase nada. Cuba pesa pouco no nosso comércio.", None, .3, None),
 ("narrador", "O risco que os analistas apontam é outro: a briga crescer e virar Estados Unidos contra China. Aí o dólar sente.", None, .6, None),
 ("narrador", "Tem também uma dívida. Cuba deve ao Brasil 1 bilhão e 90 milhões de dólares, pelas contas do Ministério da Fazenda.",
  "Tem também uma dívida. Cuba deve ao Brasil um bilhão e noventa milhões de dólares, pelas contas do Ministério da Fazenda.", .3, None),
 ("narrador", "A maior parte vem do porto de Mariel, financiado pelo BNDES. Os pagamentos atrasam desde 2018.",
  "A maior parte vem do porto de Mariel, financiado pelo bê ene dê é esse. Os pagamentos atrasam desde dois mil e dezoito.", .4, None),
 ("narrador", "Com a ilha sem luz e debaixo de bomba, ninguém sabe quando esse dinheiro volta.", None, .6, None),
 ("narrador", "E tem gente. Em 2025, os cubanos viraram os que mais pedem refúgio no Brasil: quase 42 mil pedidos.",
  "E tem gente. Em dois mil e vinte e cinco, os cubanos viraram os que mais pedem refúgio no Brasil: quase quarenta e dois mil pedidos.", .3, None),
 ("narrador", "Passaram os venezuelanos pela primeira vez. E de janeiro a setembro deste ano, mais 33 mil.",
  "Passaram os venezuelanos pela primeira vez. E de janeiro a setembro deste ano, mais trinta e três mil.", .4, None),
 ("narrador", "Quanto pior a crise na ilha, mais gente sai. Foi assim até aqui, e o Brasil já é um dos caminhos.", None, .6, None),
 ("narrador", "Por último, o precedente. É o segundo país da América Latina atacado pelos Estados Unidos, em menos de um ano.", None, .4, None),
 ("narrador", "E a região rachou. Dividida, negocia mais fraca com Washington.", None, .3, None),
 ("narrador", "Analistas avisam: condenar o ataque pode pesar nas negociações com os americanos. E abrir mão do princípio também cobra seu preço. É a sinuca do Itamaraty.", None, 1.0, None),
 # ---------------------------------------------------------------- VOLTA
 ("narrador", "E agora? Trump diz que conversa com Cuba \"de hora em hora\".", None, .3, "volta"),
 ("narrador", "O presidente cubano diz que não negocia sob pressão.", None, .4, None),
 ("narrador", "A fase dois, se vier, ninguém sabe qual é.", None, .6, None),
 ("narrador", "O que dá pra saber tá no porto de Havana. Em 1898, um navio americano explodiu ali, e os Estados Unidos entraram em Cuba.",
  "O que dá pra saber tá no porto de Havana. Em mil oitocentos e noventa e oito, um navio americano explodiu ali, e os Estados Unidos entraram em Cuba.", .4, None),
 ("narrador", "Em 2026, bombas americanas caíram ali.", "Em dois mil e vinte e seis, bombas americanas caíram ali.", .4, None),
 ("narrador", "São 128 anos, e a pergunta continua a mesma: quem manda na ilha?",
  "São cento e vinte e oito anos, e a pergunta continua a mesma: quem manda na ilha?", .6, None),
 ("narrador", "E os cheques do aluguel de Guantánamo? Continuam na gaveta.", None, .4, None),
 ("narrador", "Enquanto um lado manda o cheque e o outro não desconta, essa briga não acabou.", None, .5, None),
 ("narrador", "E no meio dela tem um povo inteiro. Sem luz, sem combustível, e agora olhando pro céu de madrugada.", None, .8, None),
 ("nino", "Pode checar: é tudo verdade. As fontes tão na descrição.", None, .5, None),
 ("narrador", "Me conta nos comentários: pra você, o que pesa mais nessa história? Segurança, liberdade ou dinheiro?", None, .4, None),
 ("narrador", "E se inscreve, que a gente segue contando o que tem por trás da notícia.", None, .4, None),
]

def roteiro():
    cenas, n = [], 0
    for voz, fala, fv, pausa, sec in B:
        if sec: n += 1
        c = {"voz": voz, "fala": fala, "fala_voz": fv or fala, "pausa": pausa, "cena": n}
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

# a lista do motor-nino tinha "eco\w*", que pega "economia"; aqui fica "eco" e "ecoa..." só
IA = r"\b(fascinante|mergulh\w+|jornada|em um mundo|prepare-se|descubra|revel\w+|vale (lembrar|ressaltar|destacar)|é importante (notar|ressaltar|destacar)|além disso|portanto|nesse sentido|no entanto|contudo|entretanto|incrível|impressionante|surpreendente|chocante|desvend\w+|explor\w+|neste vídeo|ao longo d|testemunh\w+|crucial|fundamental|verdadeiramente|simplesmente|não é apenas|não apenas|mais do que|em suma|em resumo|afinal de contas|sem dúvida|de fato|tapeçaria|intrincad\w+|multifacetad\w+|cenário|panorama|legado|eco|ecoa\w*|ressoa\w*)\b"

if __name__ == "__main__":
    r = roteiro()
    sai = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/cuba/eua-cuba.json"
    json.dump(r, open(sai, "w"), ensure_ascii=False, indent=1)
    voz = " ".join(c["fala_voz"] for c in r["cenas"]); tela = " ".join(c["fala"] for c in r["cenas"])
    p = len(limpa(voz)); pausas = sum(c["pausa"] for c in r["cenas"])
    print(f"blocos {len(r['cenas'])} | palavras na voz {p} | letras (crédito ElevenLabs) {sum(len(c['fala_voz']) for c in r['cenas'])}")
    for ppm in (143, 150, 162): s = p / ppm * 60; print(f"  a {ppm} ppm: {int(s)//60}min{int(s)%60:02d} de fala (as pausas escritas somam {pausas:.0f}s, parte já está no ritmo)")
    from collections import Counter
    print("  falas por voz:", dict(Counter(c["voz"] for c in r["cenas"])))
    ruim = []
    for c in r["cenas"]:
        for tr in re.split(r"[,.;:!?…]+", c["fala_voz"]):
            if len(tr.split()) > 12: ruim.append((len(tr.split()), tr.strip()))
    print(f"FÔLEGO: {len(ruim)} trecho(s) com mais de 12 palavras sem pausa"); [print("   ", n, t) for n, t in ruim]
    ia = [(m.group(0), c["fala"][:60]) for c in r["cenas"] for m in re.finditer(IA, c["fala"], flags=re.I)]
    print(f"LINGUAJAR DE IA: {len(ia)} achado(s)"); [print("   ", a) for a in ia]
    for nome in ("gANlhTo3l-k", "hXXbcEpantM"):
        f = f"/home/claude/work/cuba/bases/{nome}.txt"
        if os.path.exists(f):
            ig = iguais(tela, open(f).read()); ig2 = iguais(voz, open(f).read())
            print(f"CÓPIA x {nome}: {len(ig)} trecho(s) de 7+ palavras iguais na tela, {len(ig2)} na voz", (ig + ig2)[:6])
