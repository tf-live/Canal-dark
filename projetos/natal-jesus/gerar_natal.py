#!/usr/bin/env python3
"""Roteiro do video 3: A historia real do Natal (documentario ~30 min, varias vozes).
Cada bloco tem UM falante. So o texto falado (fala_voz) vai pra fabrica; 'fala' e o que aparece na legenda.
As falas dos personagens sao traducoes/adaptacoes fieis do texto biblico (Lucas 1-2, Mateus 1-2); 'ref' aparece na tela."""
import json
import re
import sys

PRONUNCIA = {"Priene": "Priêne", "katáluma": "catáluma", "Yeshua": "Iêshua", "Kepler": "Képler",
             "Kenneth Bailey": "Kênet Bêili", "McGowan": "Mac Gáuan", "Magnificat": "Magníficat",
             "tékton": "técton", "Ein Karem": "Ein Karém", "Spoiler": "Spóiler"}


def voz(txt):
    for a, b in PRONUNCIA.items():
        txt = re.sub(rf"(?<!\w){re.escape(a)}(?!\w)", b, txt)
    return txt


N, MA, JO, AN, IS, ZA, SI, P1, P2, HE, MG, AR = ("narrador", "maria", "jose", "anjo", "isabel", "zacarias", "simeao",
                                                 "pastor1", "pastor2", "herodes", "mago", "arauto")

# (secao, voz, fala, marcacao de emocao para a voz, referencia na tela)
R = [
    # ------------------------------------------------------------ abertura
    ("abertura", N, "Existe uma noite que dividiu a história em duas. Literalmente: até o calendário que você usa hoje conta os anos a partir dela.", "", ""),
    (None, N, "Só que, entre presépios, filmes e peças de escola, muita coisa foi sendo acrescentada... e muita coisa importante foi ficando de fora.", "", ""),
    (None, N, "Hoje a gente vai contar essa história do jeito que a Bíblia conta, com a ajuda de estudiosos que passaram a vida inteira investigando esses textos.", "", ""),
    (None, N, "E um dos primeiros investigadores foi o próprio Lucas. Logo no começo do seu evangelho, ele avisa que pesquisou tudo com cuidado, desde o princípio, ouvindo quem viu de perto.", "", "Lucas 1:1-4"),
    (None, N, "Muitos estudiosos acham que uma dessas testemunhas foi a própria Maria. Duas vezes, Lucas faz questão de contar que ela guardava tudo no coração.", "", "Lucas 2:19 e 2:51"),
    (None, N, "E tem outra coisa que pouca gente percebe: só dois evangelhos contam o nascimento de Jesus, Mateus e Lucas. E cada um conta de um ângulo. Lucas segue Maria: o anjo, os pastores, o Templo. Mateus segue José: os sonhos, os magos, a fuga para o Egito.", "", ""),
    (None, N, "Não são versões que brigam. São duas câmeras filmando a mesma história. E hoje a gente vai juntar as duas.", "", ""),
    (None, N, "Então pega um café, ou um pedaço de panetone, e vem com a gente. Essa é a história real do Natal.", "", ""),
    # ------------------------------------------------------------ o mundo
    ("mundo", N, "Pra entender essa noite, a gente precisa voltar uns dois mil anos e olhar o mapa. O mundo era de Roma. E Roma tinha um dono: o imperador César Augusto.", "", ""),
    (None, N, "Augusto tinha acabado com décadas de guerra civil, e o império o tratava quase como um deus. Numa inscrição de pedra do ano nove antes de Cristo, achada na cidade de Priene, ele é chamado de salvador... e o dia do seu nascimento, de boa notícia para o mundo.", "", "Inscrição de Priene (9 a.C.)"),
    (None, N, "Guarda essas duas palavras: salvador e boa notícia. Elas vão voltar.", "", ""),
    (None, N, "Na Judeia, quem mandava em nome de Roma era o rei Herodes, o Grande. Um construtor genial, que reformou o Templo de Jerusalém e ergueu palácios e fortalezas. E um homem tão desconfiado que mandou matar a própria esposa e três dos próprios filhos.", "", ""),
    (None, N, "Conta-se que até o imperador fez piada com isso: melhor ser porco de Herodes do que filho dele. Como os judeus não comem carne de porco... o porco, pelo menos, estava a salvo.", "[sarcastic]", "Macróbio, Saturnais 2.4.11"),
    (None, N, "Imagina o clima: soldados romanos nas estradas, impostos pesados para Roma e para o rei, e um governante que não confiava nem na própria família.", "", ""),
    (None, N, "E o povo judeu, debaixo de tudo isso, esperava. Havia séculos, os profetas falavam de um rei da família de Davi, um Messias, que viria salvar o seu povo. A pergunta era: quando?", "", ""),
    # ------------------------------------------------------------ Zacarias e Isabel
    ("zacarias", N, "A resposta começa num lugar inesperado: no Templo de Jerusalém, com um sacerdote idoso chamado Zacarias.", "", "Lucas 1:5-25"),
    (None, N, "Ele e a esposa, Isabel, eram justos diante de Deus. Mas carregavam uma tristeza: nunca tiveram filhos. E os dois já eram de idade avançada.", "", ""),
    (None, N, "Naquele dia, Zacarias foi sorteado para entrar no santuário e queimar incenso diante de Deus. Com tantos sacerdotes, muitos faziam isso uma única vez na vida.", "", ""),
    (None, N, "Lá fora, uma multidão orava, esperando o sacerdote sair. E foi ali dentro, sozinho no meio da fumaça do incenso, que Zacarias viu um anjo, em pé, ao lado do altar.", "", "Lucas 1:10-11"),
    (None, AN, "Não tenha medo, Zacarias. A sua oração foi ouvida. Isabel, sua mulher, vai lhe dar um filho, e você vai chamá-lo de João. Ele vai ser motivo de alegria para muita gente. Vai ter o espírito e o poder do profeta Elias, e vai preparar o povo para o Senhor.", "", "Lucas 1:13-17"),
    (None, ZA, "Como vou ter certeza disso? Eu já sou velho... e a minha mulher também já tem bastante idade.", "[nervous]", "Lucas 1:18"),
    (None, AN, "Eu sou Gabriel. Eu fico na presença de Deus, e fui enviado para lhe trazer esta boa notícia. E, como você não acreditou, vai ficar mudo até o dia em que tudo isso acontecer.", "", "Lucas 1:19-20"),
    (None, N, "Lá fora, o povo estranhava a demora. Quando Zacarias finalmente saiu, não conseguia dizer uma palavra. Só fazia sinais. Imagina explicar uma visita de anjo... por mímica.", "", ""),
    (None, N, "Pouco tempo depois, Isabel ficou grávida. E escondeu a gravidez por cinco meses, dizendo que Deus tinha olhado por ela.", "", "Lucas 1:24-25"),
    # ------------------------------------------------------------ Anunciação
    ("anunciacao", N, "No sexto mês da gravidez de Isabel, o mesmo anjo Gabriel foi enviado a outro lugar: Nazaré, uma vilazinha da Galileia que não aparece em nenhuma profecia do Antigo Testamento.", "", "Lucas 1:26-38"),
    (None, N, "Os arqueólogos estimam que viviam ali só algumas centenas de pessoas. Casas de pedra, um poço, oliveiras, gente simples. Era o tipo de lugar de onde, como alguém diria mais tarde, não podia sair nada de bom.", "", "João 1:46"),
    (None, N, "Lá morava uma jovem chamada Maria. Ela estava prometida em casamento a um homem chamado José, descendente do rei Davi.", "", ""),
    (None, N, "Naquela época, o noivado judaico já era um compromisso tão sério quanto o casamento: só podia ser desfeito com um divórcio. Mas os noivos ainda moravam separados.", "", ""),
    (None, N, "A Bíblia não diz onde Maria estava. Uma tradição antiga conta que foi perto do poço da vila, e até hoje há duas igrejas em Nazaré lembrando esse momento. O que Lucas registra são as palavras do anjo.", "", ""),
    (None, AN, "Alegre-se, cheia da graça de Deus! O Senhor está com você.", "", "Lucas 1:28"),
    (None, N, "Lucas diz que Maria ficou muito perturbada com essas palavras, pensando no que aquela saudação queria dizer.", "", ""),
    (None, AN, "Não tenha medo, Maria. Deus olhou para você com bondade. Você vai ficar grávida e terá um filho, e vai chamá-lo de Jesus. Ele será grande, será chamado Filho do Altíssimo... e o seu reino não terá fim.", "", "Lucas 1:30-33"),
    (None, MA, "Como isso vai acontecer, se eu sou virgem?", "", "Lucas 1:34"),
    (None, AN, "O Espírito Santo virá sobre você, e o poder do Altíssimo vai cobri-la com a sua sombra. Por isso o menino será chamado santo, Filho de Deus. Até Isabel, sua parente, vai ter um filho na velhice... porque para Deus nada é impossível.", "", "Lucas 1:35-37"),
    (None, N, "Repara na diferença. Zacarias perguntou como ia ter certeza, e pediu uma prova. Maria perguntou como ia acontecer, e só quis entender. E a resposta dela é uma das frases mais corajosas da Bíblia:", "", ""),
    (None, MA, "Aqui está a serva do Senhor. Que aconteça comigo conforme a sua palavra.", "", "Lucas 1:38"),
    (None, N, "Uma jovem, numa vila esquecida, dizendo sim a algo que podia custar a sua reputação, o seu noivado... e até a sua segurança. Porque uma noiva grávida, naquele tempo, era um escândalo.", "", ""),
    # ------------------------------------------------------------ José
    ("jose", N, "E aqui entra o lado da história que Mateus conta: o lado de José.", "", "Mateus 1:18-25"),
    (None, N, "José era o que o Novo Testamento chama de tékton: um artesão, que trabalhava com madeira e talvez com pedra. A uns seis quilômetros de Nazaré, a cidade de Séforis estava sendo reconstruída, e alguns estudiosos imaginam que ele trabalhou lá.", "", "Mateus 13:55"),
    (None, N, "Agora imagina a cena. José descobre que a noiva está grávida. E ele sabe que o filho não é dele.", "", ""),
    (None, N, "Ele podia expor Maria em público. Mas Mateus diz que José era um homem justo, e não quis envergonhá-la. Resolveu terminar o noivado em segredo.", "", "Mateus 1:19"),
    (None, N, "Ele ainda pensava nisso quando pegou no sono. E, num sonho, um anjo do Senhor apareceu.", "", ""),
    (None, AN, "José, filho de Davi, não tenha medo de receber Maria como sua esposa. O que foi gerado nela vem do Espírito Santo. Ela vai ter um filho, e você vai chamá-lo de Jesus, porque ele vai salvar o seu povo dos seus pecados.", "", "Mateus 1:20-21"),
    (None, N, "Jesus, em hebraico Yeshua, quer dizer: Deus salva. E Mateus lembra uma profecia de Isaías: a virgem ficará grávida e terá um filho, e ele será chamado Emanuel... que quer dizer Deus conosco.", "", "Isaías 7:14 · Mateus 1:23"),
    (None, N, "Quando acordou, José fez exatamente o que o anjo mandou e recebeu Maria em casa. Curiosidade: a Bíblia não registra uma única palavra dita por José. Mas o que ele faz fala por ele.", "", ""),
    # ------------------------------------------------------------ a visita e o nascimento de João
    ("visita", N, "Enquanto isso, Maria foi às pressas visitar Isabel, numa cidade nas montanhas da Judeia. A tradição aponta para Ein Karem, perto de Jerusalém: uns cento e cinquenta quilômetros de viagem.", "", "Lucas 1:39-56"),
    (None, N, "Assim que ouviu a saudação de Maria, o bebê de Isabel deu um pulo dentro da barriga. E Isabel, cheia do Espírito Santo, exclamou:", "", ""),
    (None, IS, "Bendita é você entre as mulheres, e bendito é o fruto do seu ventre! Quem sou eu, para que a mãe do meu Senhor venha me visitar? Quando ouvi a sua voz, o bebê pulou de alegria dentro de mim!", "[excited]", "Lucas 1:42-44"),
    (None, N, "E Maria respondeu com um cântico que a igreja canta até hoje, conhecido como Magnificat.", "", ""),
    (None, MA, "A minha alma engrandece o Senhor, e o meu espírito se alegra em Deus, meu Salvador, porque ele olhou para a pequenez da sua serva. Ele derrubou dos tronos os poderosos... e levantou os humildes.", "", "Lucas 1:46-52"),
    (None, N, "Repara no que ela está cantando. Lá em Roma, um imperador era chamado de salvador. Aqui, uma moça pobre canta que Deus derruba os poderosos dos seus tronos. O Natal já começa virando o mundo de cabeça pra baixo.", "", ""),
    (None, N, "Maria ficou com Isabel uns três meses. Depois, nasceu o filho de Isabel. No oitavo dia, os parentes já tinham decidido: o menino ia se chamar Zacarias, igual ao pai.", "", "Lucas 1:57-66"),
    (None, IS, "Não! Ele vai se chamar João.", "", "Lucas 1:60"),
    (None, N, "Ninguém da família tinha esse nome. Então perguntaram ao pai, por sinais. Zacarias pediu uma tabuinha e escreveu: o nome dele é João. Na mesma hora, a sua boca se abriu.", "", "Lucas 1:63-64"),
    (None, ZA, "Bendito seja o Senhor, o Deus de Israel, porque visitou o seu povo e o libertou!", "[excited]", "Lucas 1:68"),
    (None, N, "E depois de tantos meses calado... pode ter certeza: ele tinha muita coisa pra falar.", "[laughs]", ""),
    # ------------------------------------------------------------ a viagem
    ("viagem", N, "Alguns meses depois, chegou uma ordem de Roma. César Augusto decretou um recenseamento, e cada um devia se alistar na cidade dos seus antepassados.", "", "Lucas 2:1-5"),
    (None, AR, "Por ordem de César Augusto, imperador de Roma: todos devem se alistar, cada um na sua cidade!", "", ""),
    (None, N, "Lucas diz que esse foi o primeiro recenseamento, quando Quirino governava a Síria. E aqui mora um dos debates mais famosos entre os estudiosos: segundo o historiador Flávio Josefo, Quirino fez um censo no ano seis depois de Cristo, uns dez anos depois da morte de Herodes.", "", "Lucas 2:2"),
    (None, N, "Há quem veja aí um erro de data. Outros lembram que a frase em grego também pode ser traduzida como um censo anterior ao de Quirino. O debate continua. O que é certo é o resultado: José e Maria precisavam ir para Belém.", "", ""),
    (None, N, "Eram uns cento e cinquenta quilômetros de Nazaré até Belém. Vários dias de caminhada, provavelmente junto com outras famílias, descendo pelo vale do rio Jordão e depois subindo as montanhas da Judeia.", "", ""),
    (None, N, "De dia, sol forte e poeira. De noite, frio. E nas estradas, o risco de assaltantes, que Jesus usaria anos depois numa das suas parábolas mais famosas. Para uma mulher grávida, não era nenhum passeio.", "", ""),
    (None, N, "E sim, a gente colocou um burrinho na história. Mas ele não está na Bíblia! Ele apareceu num livro do século dois, o Protoevangelho de Tiago... e nunca mais saiu do presépio.", "[laughs]", ""),
    (None, N, "O boi também não está em Lucas nem em Mateus. Ele veio de um versículo de Isaías: o boi conhece o seu dono, e o jumento, a manjedoura do seu senhor.", "", "Isaías 1:3"),
    (None, N, "Mas por que Belém? Porque Belém era a cidade do rei Davi. Foi ali que Davi, ainda menino, cuidava das ovelhas do pai, antes de virar rei.", "", ""),
    (None, N, "E uns setecentos anos antes, o profeta Miqueias tinha escrito: e você, Belém, pequena entre as cidades de Judá, de você sairá aquele que vai governar o meu povo.", "", "Miqueias 5:2"),
    (None, N, "Ah, e um detalhe: Belém, em hebraico, quer dizer casa do pão. Guarda isso também.", "", ""),
    # ------------------------------------------------------------ o nascimento
    ("nascimento", N, "E chegamos à parte que todo mundo conhece. Ou acha que conhece.", "", ""),
    (None, N, "Na versão das peças de escola, José e Maria chegam de noite, batem de porta em porta, e um dono de hospedaria mal-humorado responde: não tem vaga!", "", ""),
    (None, N, "Pois é... esse dono de hospedaria não aparece na Bíblia. Foi mal, a todo mundo que fez esse papel na escola.", "[laughs]", ""),
    (None, N, "Lucas não diz que eles chegaram naquela noite. Ele diz: enquanto estavam lá, chegou o tempo de Maria dar à luz. Ou seja, eles podem ter passado dias em Belém.", "", "Lucas 2:6"),
    (None, N, "E a palavra que muitas bíblias traduzem como hospedaria é, em grego, katáluma. O mesmo Lucas usa essa palavra para a sala onde Jesus fez a última ceia: um cômodo de hóspedes, numa casa de família.", "", "Lucas 22:11"),
    (None, N, "Quando quer falar de uma hospedaria de verdade, como na parábola do bom samaritano, Lucas usa outra palavra. Por isso estudiosos como Kenneth Bailey, que viveu décadas no Oriente Médio, propõem outra cena.", "", "Lucas 10:34"),
    (None, N, "José chega à terra dos seus antepassados e é recebido por parentes, como mandava a hospitalidade. Mas o cômodo de hóspedes já estava cheio, provavelmente de gente que chegou antes para o mesmo recenseamento.", "", ""),
    (None, N, "Nas casas simples da região, os animais passavam a noite num canto mais baixo, dentro da própria casa. E as manjedouras, os cochos onde eles comiam, ficavam ali. Já no século dois, outra tradição falava de uma gruta, que hoje fica debaixo da Basílica da Natividade.", "", ""),
    (None, N, "Numa casa cheia ou numa gruta, o essencial é o mesmo. E Lucas conta o momento mais importante da história humana... numa única frase.", "", ""),
    (None, N, "E ela deu à luz o seu filho primogênito, envolveu-o em panos e o deitou numa manjedoura, porque não havia lugar para eles no cômodo de hóspedes.", "", "Lucas 2:7"),
    (None, N, "Nenhum anjo nessa frase. Nenhuma trombeta. Uma jovem mãe, um pai cansado e um recém-nascido enrolado em panos, como toda mãe cuidadosa fazia com o seu bebê.", "", ""),
    (None, N, "Imagina o primeiro choro. Maria exausta, segurando o filho pela primeira vez. José ali do lado, sem saber direito o que fazer, mas sem sair de perto. Uma cena que se repete todos os dias no mundo inteiro... só que, desta vez, era Deus quem chorava no colo da mãe.", "", ""),
    (None, N, "O Criador do universo... deitado no cocho onde os animais comiam. Na cidade cujo nome quer dizer casa do pão. Desde os primeiros séculos, muitos cristãos viram aí um sinal: aquele menino ia dizer, um dia, eu sou o pão da vida.", "", "João 6:35"),
    (None, N, "O apóstolo João resumiu esse mistério assim: o Verbo se fez carne, e habitou entre nós. E Paulo diria que ele esvaziou a si mesmo e assumiu a forma de servo. Deus não mandou um recado. Ele veio.", "", "João 1:14 · Filipenses 2:7"),
    # ------------------------------------------------------------ os pastores
    ("pastores", N, "Naquela mesma noite, nos campos perto de Belém, um grupo de pastores vigiava os rebanhos.", "", "Lucas 2:8-20"),
    (None, N, "Pastor era gente simples, que passava a noite ao relento. Tempos depois, textos de rabinos chegariam a colocar a profissão numa lista de ofícios de má fama.", "", ""),
    (None, N, "Alguns estudiosos lembram que os campos de Belém criavam ovelhas que iam para os sacrifícios no Templo, ali perto. Se for isso, os pastores que cuidavam dos cordeiros do Templo foram os primeiros a ver aquele que João Batista chamaria de Cordeiro de Deus.", "", "João 1:29"),
    (None, N, "E foi justamente pra eles, e não pra Herodes nem pra César, que o céu resolveu anunciar a notícia. A Bíblia não registra a conversa deles... mas a gente imagina que foi mais ou menos assim.", "", ""),
    (None, P1, "Ei... acorda. Acorda! Tem uma luz ali.", "[whispers]", ""),
    (None, P2, "Luz? Que luz? Ainda é madrugada, homem...", "", ""),
    (None, N, "Um anjo do Senhor apareceu diante deles, e a glória de Deus brilhou ao redor. Lucas diz que eles ficaram com muito medo.", "", ""),
    (None, AN, "Não tenham medo! Eu trago uma boa notícia, que vai ser de grande alegria para todo o povo: hoje, na cidade de Davi, nasceu para vocês um Salvador, que é o Cristo, o Senhor.", "", "Lucas 2:10-11"),
    (None, N, "Lembra da inscrição de Augusto? Salvador. Boa notícia. As mesmas palavras. Para muitos estudiosos, Lucas faz esse contraste de propósito: o verdadeiro Salvador não está num trono em Roma... está num cocho em Belém.", "", ""),
    (None, AN, "E este será o sinal para vocês: vão encontrar um bebê envolto em panos e deitado numa manjedoura.", "", "Lucas 2:12"),
    (None, N, "E o sinal era perfeito para eles. Um rei num palácio, nenhum pastor ia poder visitar. Mas um bebê numa manjedoura, numa casa simples como a deles... ali eles iam se sentir em casa.", "", ""),
    (None, N, "E, de repente, junto com o anjo, apareceu uma multidão do exército do céu, louvando a Deus.", "", ""),
    (None, AN, "Glória a Deus nas alturas, e paz na terra às pessoas que ele ama!", "[excited]", "Lucas 2:14"),
    (None, N, "E, tão de repente como apareceram, os anjos se foram. E os pastores ficaram ali, no escuro, olhando uns para os outros.", "", ""),
    (None, P2, "Você viu o que eu vi?", "", ""),
    (None, P1, "Vi! E ouvi! Vamos pra Belém agora!", "[excited]", "Lucas 2:15"),
    (None, P2, "E as ovelhas?", "", ""),
    (None, P1, "As ovelhas se viram!", "[laughs]", ""),
    (None, N, "A Bíblia não diz quem ficou com as ovelhas. Mas diz que eles foram depressa. E encontraram tudo exatamente como o anjo tinha dito: Maria, José e o bebê deitado na manjedoura.", "", "Lucas 2:16"),
    (None, N, "Depois, saíram contando pra todo mundo o que tinham visto e ouvido. Os primeiros a espalhar a notícia do Natal foram pastores com cheiro de ovelha.", "", ""),
    (None, N, "E Lucas fecha a cena com um detalhe delicado: Maria guardava todas essas coisas, e pensava nelas no seu coração.", "", "Lucas 2:19"),
    # ------------------------------------------------------------ no Templo: Simeão e Ana
    ("templo", N, "Oito dias depois, o menino foi circuncidado e recebeu o nome que o anjo tinha dado: Jesus.", "", "Lucas 2:21"),
    (None, N, "E, passados os dias da purificação, José e Maria levaram Jesus ao Templo de Jerusalém para apresentá-lo a Deus, como mandava a lei de Moisés.", "", "Lucas 2:22-24"),
    (None, N, "A oferta deles diz muito: um par de rolinhas ou dois pombinhos. A lei permitia essa oferta para quem não tinha condições de oferecer um cordeiro. Era a oferta dos pobres.", "", "Levítico 12:8"),
    (None, N, "No Templo, um homem idoso chamado Simeão esperava. Deus tinha prometido que ele não morreria antes de ver o Messias.", "", ""),
    (None, N, "Quando viu aquele casal simples com o bebê, Simeão tomou o menino nos braços e disse:", "", ""),
    (None, SI, "Agora, Senhor, já podes deixar o teu servo partir em paz, como prometeste. Porque os meus olhos viram a tua salvação: luz para iluminar as nações.", "", "Lucas 2:29-32"),
    (None, N, "José e Maria ficaram admirados com o que se dizia do menino. Mas, antes de devolvê-lo, Simeão olhou para Maria e disse uma coisa que ela nunca ia esquecer.", "", "Lucas 2:33"),
    (None, SI, "E uma espada vai atravessar a sua própria alma.", "[sad]", "Lucas 2:35"),
    (None, N, "No meio da festa, Simeão já apontava para a cruz. Logo depois chegou Ana, uma profetisa já bem idosa, que vivia no Templo orando. Ela agradeceu a Deus, e falava do menino a todos que esperavam a libertação de Jerusalém.", "", "Lucas 2:36-38"),
    # ------------------------------------------------------------ os magos
    ("magos", N, "Agora, a parte do Natal que mais ganhou enfeite ao longo dos séculos: os magos.", "", "Mateus 2:1-12"),
    (None, N, "Mateus diz apenas que vieram magos do Oriente. Não diz que eram reis. Não diz que eram três. E não diz o nome de nenhum deles.", "", ""),
    (None, N, "O número três veio dos três presentes. E os nomes Gaspar, Melchior e Baltasar só aparecem uns quinhentos anos depois, em textos e mosaicos.", "", ""),
    (None, N, "Os magos eram, provavelmente, sábios de uma classe sacerdotal da Pérsia ou da Babilônia: gente que estudava o céu e acreditava que as estrelas anunciavam grandes acontecimentos.", "", ""),
    (None, N, "E os camelos? Também não estão em Mateus. Vieram de profecias que os cristãos ligaram a essa visita: Isaías fala de camelos trazendo ouro e incenso, e um salmo fala de reis trazendo presentes. Daí os magos viraram reis... e ganharam camelos.", "", "Isaías 60:6 · Salmo 72:10"),
    (None, N, "E o que eles viram? Ninguém sabe ao certo. Em mil seiscentos e seis, o astrônomo Johannes Kepler propôs uma resposta: no ano sete antes de Cristo, os planetas Júpiter e Saturno se encontraram três vezes no céu, na constelação de Peixes.", "", ""),
    (None, N, "Para os astrólogos antigos, Júpiter era o planeta dos reis. Outros pesquisadores falam de um cometa, ou de uma estrela nova anotada por astrônomos chineses, por volta do ano cinco antes de Cristo.", "", ""),
    (None, N, "E muitos teólogos lembram que, para Mateus, o importante não é explicar a estrela. É mostrar que até o céu apontava para aquele menino, como dizia uma antiga profecia: uma estrela sairá de Jacó.", "", "Números 24:17"),
    (None, N, "Da Babilônia até Jerusalém eram mais de mil quilômetros. Meses de viagem, por desertos e estradas de caravana, atrás de um sinal no céu.", "", ""),
    (None, N, "Chegando lá, os magos fizeram uma coisa lógica... e desastrosa: foram direto ao palácio do rei, em Jerusalém. Afinal, onde mais nasceria um rei?", "", ""),
    (None, MG, "Onde está o rei dos judeus que acaba de nascer? Nós vimos a estrela dele no Oriente e viemos adorá-lo.", "", "Mateus 2:2"),
    (None, N, "Imagina chegar no palácio do homem mais desconfiado do mundo... e perguntar onde está o novo rei.", "[sarcastic]", ""),
    (None, N, "Mateus diz que Herodes ficou perturbado, e Jerusalém inteira com ele. Quando Herodes ficava nervoso, todo mundo tinha motivo pra ficar também.", "", ""),
    (None, N, "Ele reuniu os sacerdotes e os escribas e perguntou onde o Messias deveria nascer. A resposta veio na hora.", "", ""),
    (None, AR, "Em Belém da Judeia. Porque assim escreveu o profeta.", "", "Mateus 2:5-6"),
    (None, N, "Herodes chamou os magos em segredo, descobriu quando a estrela tinha aparecido... e fez a sua melhor cara de bom moço.", "", ""),
    (None, HE, "Vão e procurem com cuidado esse menino. Quando o encontrarem, me avisem... para que eu também vá adorá-lo.", "", "Mateus 2:8"),
    (None, N, "Spoiler: ele não queria adorar ninguém.", "[sarcastic]", ""),
    (None, N, "Os magos partiram, e a estrela foi à frente deles até parar sobre o lugar onde estava o menino. Mateus diz que, ao verem a estrela, eles se encheram de alegria.", "", "Mateus 2:9-10"),
    (None, N, "E repara: Mateus fala de uma casa. E chama Jesus de menino, não de recém-nascido. Por isso muitos estudiosos acham que os magos chegaram meses depois, talvez mais de um ano depois.", "", "Mateus 2:11"),
    (None, N, "Eles se ajoelharam, adoraram o menino e abriram os seus tesouros: ouro, incenso e mirra.", "", ""),
    (None, N, "Desde os primeiros séculos, os cristãos viram um sentido em cada presente. Ouro, para um rei. Incenso, que se queimava no culto a Deus. E mirra, usada para perfumar os mortos... um anúncio de que aquele menino ia sofrer.", "", ""),
    (None, N, "Avisados em sonho para não voltar até Herodes, os magos voltaram para a sua terra... por outro caminho.", "", "Mateus 2:12"),
    # ------------------------------------------------------------ a fuga para o Egito
    ("fuga", N, "Logo que os magos partiram, José teve outro sonho.", "", "Mateus 2:13-23"),
    (None, AN, "Levante-se, pegue o menino e a mãe dele e fuja para o Egito. Fique lá até eu avisar, porque Herodes vai procurar o menino para matá-lo.", "", "Mateus 2:13"),
    (None, N, "E, de novo, José não diz nada. Levanta no meio da noite, pega a família e vai. O Egito tinha grandes comunidades judaicas, onde uma família estrangeira podia recomeçar.", "", ""),
    (None, N, "Mateus vê ali o eco de uma profecia de Oseias: do Egito chamei o meu filho. E a igreja do Egito guarda, até hoje, a tradição de vários lugares por onde a família teria passado.", "", "Oseias 11:1 · Mateus 2:15"),
    (None, N, "O Filho de Deus começou a vida como refugiado.", "", ""),
    (None, N, "Quando percebeu que os magos não voltariam, Herodes ficou furioso. E deu uma ordem cruel: matar todos os meninos de dois anos para baixo, em Belém e arredores.", "", "Mateus 2:16"),
    (None, N, "Belém era uma vila pequena, de algumas centenas de habitantes. Por isso estudiosos estimam que foram poucas crianças, provavelmente menos de vinte. Pequeno demais para os historiadores de Roma... mas não para as mães de Belém.", "", ""),
    (None, N, "Mateus lembra a profecia de Jeremias: Raquel chora pelos seus filhos, e não quer ser consolada.", "", "Jeremias 31:15"),
    (None, N, "Pouco tempo depois, Herodes morreu. A maioria dos historiadores coloca a morte dele no ano quatro antes de Cristo. Ou seja: Jesus nasceu alguns anos antes disso, entre sete e quatro antes de Cristo.", "", ""),
    (None, N, "Então o anjo voltou a falar com José em sonho: os que queriam matar o menino já tinham morrido. E a família voltou para Nazaré. Ali Jesus cresceu, e ficou conhecido como Jesus de Nazaré.", "", "Mateus 2:19-23"),
    # ------------------------------------------------------------ final
    ("final", N, "Espera aí: Jesus nasceu antes de Cristo? Pois é. No ano quinhentos e vinte e cinco, um monge chamado Dionísio, o Exíguo, calculou o ano do nascimento de Jesus para montar o calendário que usamos até hoje. E errou por alguns anos.", "", ""),
    (None, N, "O dia vinte e cinco de dezembro também não está na Bíblia. Ele aparece num calendário de Roma do século quatro. Uns dizem que a data substituiu uma festa pagã do sol. Outros, como o historiador Andrew McGowan, mostram que cristãos antigos calcularam a data a partir da Páscoa.", "", ""),
    (None, N, "Mas nada disso muda o principal. O Natal nunca foi sobre a data exata. É sobre o que aconteceu.", "", ""),
    (None, N, "Um Deus que podia ter vindo num palácio... escolheu uma casa cheia, numa vila pequena, nos braços de uma família pobre.", "", ""),
    (None, N, "Que foi anunciado primeiro a pastores, adorado por estrangeiros, e que virou refugiado antes de aprender a andar.", "", ""),
    (None, N, "Repara em quem recebeu Jesus naquele primeiro Natal: uma moça de uma vila sem importância, um artesão que não disse uma palavra, pastores com cheiro de ovelha, estrangeiros que estudavam estrelas, e dois idosos que esperaram a vida inteira. Os poderosos... ficaram de fora.", "", ""),
    (None, N, "Séculos antes, Isaías tinha escrito: o povo que andava nas trevas viu uma grande luz... porque um menino nos nasceu, um filho nos foi dado.", "", "Isaías 9:2 e 9:6"),
    (None, N, "Emanuel. Deus conosco. Não um Deus distante, olhando de longe. Deus aqui, no meio da bagunça, da pobreza, do medo... e da esperança.", "", ""),
    (None, N, "Por isso, neste Natal, no meio da correria, da ceia e dos presentes, a gente te convida a fazer como Maria: guardar essa história no coração.", "", ""),
    (None, N, "Daqui do canal, a gente te deseja um Natal cheio de paz, com quem você ama por perto. E, se a saudade apertar, lembra: foi exatamente pra isso que ele veio. Pra ninguém ficar sozinho no escuro.", "", ""),
    (None, N, "Se essa história tocou você, compartilha com alguém que precisa ouvir. E conta aqui nos comentários: de onde você está assistindo neste Natal?", "", ""),
    (None, N, "Feliz Natal!", "", ""),
]


def montar():
    cenas = []
    for secao, quem, fala, tag, ref in R:
        c = {"voz": quem, "fala": fala, "fala_voz": (tag + " " if tag else "") + voz(fala)}
        if secao:
            c["secao"] = secao
        if ref:
            c["ref"] = ref
        cenas.append(c)
    return {"titulo": "A história real do Natal", "vozes_por_bloco": True, "cenas": cenas}


if __name__ == "__main__":
    r = montar()
    palavras = sum(len(c["fala"].split()) for c in r["cenas"])
    chars = sum(len(c["fala_voz"]) for c in r["cenas"])
    por_voz = {}
    for c in r["cenas"]:
        por_voz[c["voz"]] = por_voz.get(c["voz"], 0) + len(c["fala_voz"])
    print(f"blocos: {len(r['cenas'])} | palavras: {palavras} | caracteres de voz: {chars} | ~{palavras / 150:.1f} min a 150 ppm")
    print("por voz:", dict(sorted(por_voz.items(), key=lambda x: -x[1])))
    pasta = sys.argv[1] if len(sys.argv) > 1 else "."
    json.dump(r, open(f"{pasta}/natal-jesus.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
