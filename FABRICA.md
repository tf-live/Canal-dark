# Fábrica do Infinito_X

Este é o manual da rotina que faz e programa, sozinha, um vídeo novo do canal **Infinito_X** (YouTube, @oinfinito_x, `UCYn-JdW1C4QGpsS0UwY4u8g`) a cada 5 dias. Quem lê é o Claude que acorda numa conversa nova, sem lembrar de nada. Leia inteiro antes de mexer em qualquer coisa.

## 0. Onde está tudo (leia primeiro, numa conversa nova)

A conversa do chat é descartável: **tudo o que importa vive aqui no repositório, na memória do Tiago e nas fichas dos agentes.** Pode começar uma conversa do zero a qualquer momento sem perder nada.

| O quê | Onde |
|---|---|
| O pedido do Tiago e o que ele autoriza | a seção 1 deste arquivo |
| O que já foi publicado, o que está programado e o próximo dia | `fabrica/agenda.json` |
| O que aconteceu em cada vídeo e as lições | `fabrica/diario.md` |
| Como subir no YouTube pelo vidIQ, passo a passo | `motor/PONTE_VIDIQ.md` |
| O que a curadoria confere | `motor/CURADORIA.md` |
| Os motores de cada vídeo, com o LEIA-ME de cada um | `motor-nino/`, `motor-mers/`, `motor/` |
| Roteiros, narrações, mapas de som, textos do YouTube | `roteiros/`, `narracoes/`, `som/`, `fabrica/textos/` |
| Como cada agente trabalha | fichas `irmaos-russo`, `vangogh`, `vanhalen`, `doutor-bugiganga` (ferramenta Skill) |

**Serviços ligados** (vidIQ, GitHub, Gmail, Drive) são da conta do Tiago, não da conversa: continuam ligados em qualquer conversa nova. **A chave do ElevenLabs** fica só nos Secrets do repositório — nunca peça, nunca mostre, nunca escreva no chat.

**O canal:** Infinito_X, `@oinfinito_x`, `UCYn-JdW1C4QGpsS0UwY4u8g`, conta `oinfinitox@gmail.com`.

## 1. O pedido do Tiago (25/12/2026, palavras dele)

> "Não precisa da minha aprovação, eu quero que você de 5 em 5 dias publique um vídeo sem eu precisar pedir ou mandar, sempre que veja temas em alta, chame o /irmaos-russo gere um roteiro, sem o linguajar de I.A, monte como um humano empolgado pra passar informações falaria, sempre com início, meio e fim, o /vanhalen tome muito cuidado com a sonora de cada vídeo, quero coisas cinematográficas, /doutor-bugiganga fique atento para que todos trabalhem da maneira correta e cuidados com gastos de créditos excessivos, procure meio de resolver em toda internet, caso não tenha, use os créditos de qualquer plataforma sem precisar me perguntar... Mantenha o InfinitoX sempre com um vídeo atualizado. Sempre que publicar um vídeo novo, verifica nos maiores assuntos quais temas estão em alta e faça um vídeo de curiosidades sobre esse tema, mas de uma forma incrível e diferente do que todos os canais de I.A estejam fazendo. Nosso foco é ganhar dinheiro pra manter a assinatura do Claude, mas sempre tenha como regra NÃO PLAGIAR CONTEÚDOS, pode usar como base... Me surpreendam."
>
> "E precisa não parecer tanto vídeo de I.A porque o YouTube pode derrubar."
>
> "Precisa ser temas sempre em alta e de muitas buscas."

**O que isso autoriza:** escolher o tema, escrever, narrar, montar, subir e **programar a publicação** no canal Infinito_X sem pedir o sim dele, e gastar os créditos que ele já tem (ElevenLabs, vidIQ) dentro do orçamento da seção 9.

**O que isso NÃO autoriza:** comprar crédito, plano ou qualquer coisa; mexer em vídeo que a fábrica não fez; publicar em outra conta ou rede; pedir ou digitar senha; apagar vídeo; responder comentário em nome dele. Nesses casos, pare e avise o Tiago.

## 2. O que cada rodada faz

1. Leia `fabrica/agenda.json`. Vídeo longo sai às **11h de Brasília**, de 5 em 5 dias. O próximo dia de vídeo é sempre 5 dias depois do último da lista.
2. Decida:
   - `"prova": "pendente"` na agenda → faça só a seção 3 (prova da sessão), anote o resultado e encerre.
   - Existe dia de vídeo `a_fazer` cuja `producao_a_partir_de` já chegou (sem esse campo: 3 dias antes do dia do vídeo) → **produza** (seções 3 a 8).
   - Existe vídeo `em_producao` há mais de 20 horas e faltam menos de 48 horas para o dia dele → outra rodada morreu no caminho: **assuma** de onde o `fabrica/diario.md` parou.
   - Nada disso → encerre sem fazer nada e sem mandar mensagem.
3. Antes de começar a produzir, marque o vídeo como `em_producao` com a hora (`desde`) e mande para o repositório, para outra rodada não fazer o mesmo.
4. No fim: agenda atualizada, diário com 5 linhas, tudo enviado com `[skip ci]`, e uma mensagem curta ao Tiago (o que foi programado, para quando, quanto gastou).

**Se travar** (sem acesso ao repositório, sem crédito, laudo que não libera depois de três voltas, ferramenta pedindo aprovação que ninguém vai dar): não publique nada pela metade. Escreva o que houve no diário, deixe a agenda como `a_fazer` e avise o Tiago em três linhas: o que travou, o que já está pronto, o que ele precisa fazer.

## 3. Arrumar a sessão (toda rodada que for produzir)

1. Repositório `tf-live/Canal-dark`, **público desde 30/12/2026** (pedido do Tiago): tudo o que entra aqui, e o registro de cada execução no Actions, qualquer pessoa lê. Chave, senha, link de envio ou dado pessoal não entra nunca. Use a ferramenta de adicionar repositório (`add_repo`, dono `tf-live`, repo `Canal-dark`, acesso de escrita) e clone como ela mandar.
2. `sh fabrica/prepara.sh` dentro do clone. Ele recria as pastas e os caminhos em que os motores nasceram (`/home/claude/canal-dark`, `/home/claude/factory/...`), instala o que falta, traz mapas, dicionário e o acervo de sons, e roda `fabrica/prova.py`, que precisa terminar com `PROVA OK`.
3. Carregue as fichas com a ferramenta Skill: `irmaos-russo`, `vangogh`, `vanhalen`, `doutor-bugiganga`, `video-making`. Elas mandam no ofício; este manual manda na ordem das coisas.
4. Commits: `git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit`, `git pull --rebase` antes do push, e **`[skip ci]` em todo commit**, menos no do roteiro (seção 5), que é o que dispara a narração.

## 4. Tema: em alta, com muita busca, do nosso jeito

Olhe primeiro `fabrica/pautas/` (pode haver pauta pronta para o dia) e o campo `tema` da agenda. Sem pauta:

1. **O que está em alta** (grátis): Google Trends, "Em alta", Brasil, 7 dias, ordenado por volume: `https://trends.google.com/trending?geo=BR&hl=pt-BR&hours=168&sort=search-volume` (navegador na nuvem). Junte os assuntos por família (clima, espaço, ciência, história, bichos, tecnologia, grandes eventos).
2. **Se rende vídeo de curiosidade**: busca no YouTube filtrada por "este mês" e ordenada por visualizações: `https://www.youtube.com/results?search_query=<tema>&sp=CAMSBAgEEAE%253D`. Serve quando canais pequenos e sem selo passam de 100 mil. Tema com muita busca e vídeo que não rende (aconteceu com Mega da Virada, BBB e calor extremo) fica de fora.
3. **Nosso ângulo**: assista de longe o que os campeões fizeram e ache o que nenhum contou (a história por trás, o personagem esquecido, a conta que ninguém fez). Sem "só nosso" escrito em uma frase, o tema não entra.
4. Não repita assunto da pasta `roteiros/` nem da agenda.

**Ficam de fora** (ninguém aprova antes de publicar, então a fábrica não arrisca): política partidária, eleição e governo atual; crime e polícia; tragédia recente contada pelo lado do choque; conselho de saúde, dinheiro ou lei; religião em disputa; fofoca e pessoa viva como alvo; teoria da conspiração; qualquer coisa para criança.

**Surto, doença e epidemia**: a fábrica sozinha não escolhe esse tema. Se o Tiago pedir (pediu o MERS em 26/12/2026), vale, com estas travas: número só de boletim oficial da OMS ou do Ministério da Saúde, lido na fonte no dia da produção; a data da informação dita no vídeo e escrita na descrição; nenhum conselho médico ("procure seu médico" não entra, remédio nenhum é citado); nenhum tom de pânico, nem no título, nem na capa, nem na trilha; o que não se sabe é dito como não sabido; e o vídeo explica por que aquilo não é a próxima pandemia, quando não for.

O que mais rendeu no canal até 25/12/2026: natureza e clima do Brasil com imagem real (Itaipu e a cheia do Paraná) e foguete (Shorts da Starship).

## 5. Roteiro (Irmãos Russo)

Siga a ficha `irmaos-russo` inteira. O que o Tiago reforçou:

- **Fala de gente empolgada**, não locução. Frase curta, "pra", "tá", pergunta, opinião, humor meio sarrista. Humor nunca em cima de vítima.
- **Início, meio e fim**: gancho que promete, meio em que cada parte causa a próxima, final que paga a promessa e volta ao começo.
- **Vídeo publicado num ano fala desse ano** no gancho e na capa.
- 8 a 15 minutos: 1.300 a 1.700 palavras faladas (150 por minuto).
- Cada fato importante em duas fontes, uma delas fora do YouTube. Tabela `fatos.md` na pasta do vídeo.
- Duas bases estudadas com transcrição (`vidiq_video_transcript`, 5 créditos cada) e a prova contra cópia com zero trecho de 7 palavras iguais.
- Modelo pronto com as provas automáticas (fôlego, tamanho, cópia e lista de palavras com cara de IA): `motor-nino/roteiro_nino.py`. Copie e troque o texto.
- Formato do arquivo: `roteiros/<tema>.json`, igual a `roteiros/el-nino-1877.json` (`voz`, `fala`, `fala_voz` com número por extenso, `pausa`, `secao`). Vozes: `narrador` (Will) e os personagens `tico`, `polly`, `nara`, `nino`, `teo`, com os códigos que estão no `elenco` daquele arquivo. Personagem fala pouco e curto.

**Exame 1 (Doutor Bugiganga), antes de gastar a narração:** agente separado (ferramenta Agent), que recebe só o roteiro, a tabela de fatos e as bases. O pedido pronto está em `fabrica/exame_roteiro.md`. Só segue com **LIBERADO**. Trava se conserta e se examina de novo.

**Narração:** mande `roteiros/<tema>.json` para o ramo principal **sem** `[skip ci]`. O fluxo "Fabrica de narracoes" gera `narracoes/<tema>/` (uns 5 a 10 minutos) e atualiza `logs/creditos.txt`. Se aparecer `narracoes/<tema>/erro.txt`, leia e resolva antes de tentar de novo. Trocar uma fala depois só regera a parte dela.

## 6. Imagem

- **Imagem real do assunto em pelo menos metade do vídeo**: foto, vídeo, mapa, documento de época. Pedido em `pedidos/midia/<tema>.json` e fluxo "Buscar midia livre" (Wikimedia Commons, NASA, NOAA; lê e confere a licença). Resultado no ramo `midia`. Mapas e imagens de satélite de qualquer dia saem do NASA Worldview pelo mesmo pedido (veja `pedidos/midia/nino-busca.json`).
- **Nunca** imagem gerada por IA fazendo papel de foto de fato real.
- **Personagens** (ficha `vangogh`): TiCo e Polly puxam; Vô Nino conta história; Dra. Nara explica ciência; Téo duvida. Cada cena com personagem passa pelo laudo de movimento.
- **Tela limpa**: nada de crédito, fonte, "imagem real" ou "animação" escrito no vídeo. Crédito só na descrição.
- Base para copiar: a pasta `motor-*` mais nova (veja o `LEIA-ME.md` dela). 1920x1080, 60 quadros, um arquivo por plano, juntados sem recomprimir.
- A máquina tem 2 núcleos e 8 GB: no máximo dois desenhos de personagem ao mesmo tempo.

## 7. Som de cinema (VanHalen)

Siga `vanhalen/LEIA-ME.md` e a ficha `vanhalen`. Receita da casa para ficar com cara de cinema e não de vídeo em série:

1. Um verbo por cena e uma camada mandando por vez: voz, ambiente, efeito, trilha ou silêncio.
2. Trilha que muda com a história (`clima` e `marcos` nos cortes), nunca o mesmo fundo do começo ao fim.
3. Meio segundo de silêncio antes de cada número grande ou revelação.
4. Ambiente do lugar em toda cena (sertão, mar, sala, rua): silêncio digital parece vídeo travado.
5. Efeito preso ao quadro do contato. Proibidos: `moeda` e `caixa-registradora`.
6. Assinatura do canal na abertura e respondida no fim.
7. Som grátis primeiro (acervo e fluxo "Buscar sons"). Crédito só quando o acervo não resolve.
8. O laudo (`vanhalen/laudo.py`) tem de dizer **LIBERADO** em cima do MP4 final.

## 8. Conferir, subir e programar

1. **Curadoria**: todos os itens de `motor/CURADORIA.md`, com folha de quadros do vídeo inteiro e quadros grandes onde há texto.
2. **Exame 2 (Doutor Bugiganga)**: agente separado, com o MP4 final, a folha de quadros, a transcrição e o laudo de som. Pedido pronto em `fabrica/exame_video.md`. Só sobe com **LIBERADO**.
3. **Capa**: só foto em domínio público, CC0 ou CC BY e personagens nossos; nada importante no canto de baixo à direita; texto de até 4 palavras; sem seta vermelha e sem "O PIOR ESTÁ VINDO".
4. **Título** (até 70 letras, com a palavra que as pessoas buscam), **descrição** (gancho em 2 linhas, capítulos, fontes com link, créditos das imagens), **tags**.
5. **Subir e programar**: `motor/PONTE_VIDIQ.md`, passos 1 a 4 e 6. O passo 5 (esperar o sim) não vale mais para os vídeos da fábrica. Programar para as 11h de Brasília do dia da agenda, categoria Educação. Marque conteúdo sintético sempre que a regra do YouTube pedir (cena realista criada por computador); na dúvida, marque. Declarar não tira monetização; esconder é o que pune.
6. **Conferir** com `vidiq_social_post_status` que ficou programado na data certa e anote o código do vídeo na agenda.

## 9. Orçamento de créditos (o Doutor confere)

| Onde | Teto por vídeo | Observação |
|---|---|---|
| ElevenLabs (narração) | 9.000 letras | Veja `logs/creditos.txt`. Se o saldo não cobre dois vídeos, avise o Tiago na mensagem final |
| vidIQ | 60 créditos | 2 transcrições (10), envio e conferência. Pesquisa de palavra-chave só se a busca grátis não bastar |
| Música, efeito ou imagem pagos | 0 por padrão | Só se não houver saída grátis em lugar nenhum; no máximo 100 créditos, anotados no diário com o motivo |
| Compras | nunca | Nem crédito, nem plano, nem banco de imagem |

Anote no diário o gasto de cada vídeo. Refazer narração inteira por capricho é gasto excessivo: conserte só a fala que mudou.

## 10. Não parecer vídeo de fábrica (regra do YouTube, conferida em 25/12/2026)

O YouTube não pune vídeo por usar IA. Pune conteúdo **feito em série, de molde, repetitivo ou enganoso**, e "persona de IA" dando conselho de saúde, dinheiro, lei ou política. Em janeiro de 2026 ele encerrou 16 canais assim. Por isso:

1. Cada vídeo tem ângulo e estrutura próprios. Olhe o roteiro anterior e **não repita a ordem dos blocos**: alterne lista, "e se" e história em atos.
2. Roteiro com opinião, humor e achado nosso. Nada de leitura de texto dos outros.
3. Imagem real e fontes na descrição.
4. Abertura, trilha e cenas variam. Nada de animação reciclada de um vídeo para o outro, fora a vinheta.
5. Um vídeo a cada 5 dias. Nunca vários no mesmo dia.
6. Título e capa honestos: prometem só o que o vídeo entrega.

## 11. Caderno da fábrica

Lições de cada rodada, uma linha cada. Leia antes de produzir; escreva no fim.

1. 25/12/2026: tema bom sem busca não serve. O Tiago recusou rio voador, lagosta e cratera porque não estavam em alta.
2. 25/12/2026: o comparador do Google Trends bloqueia acesso repetido; a lista "Em alta" e a busca do YouTube por visualizações resolvem.
3. 26/12/2026 (El Niño): a capa só aceita foto de domínio público, CC0 ou CC BY. A primeira usava CC BY-SA e teve de ser refeita. Confira a licença **antes** de montar a capa.
4. 26/12/2026: foto que não é do fato (a rua de Fortaleza em 1892 não é o cemitério de 1878) entra borrada, como fundo, nunca como prova. Onde não existe foto, desenhe o objeto (a máquina fotográfica de tripé) em vez de fingir.
5. 26/12/2026: o laudo do VanHalen reprova efeito que toca mais de 4 vezes num minuto. Ao escrever o mapa de som, conte as repetições antes de mixar: `plop` e `baque` são os que mais escapam.
6. 26/12/2026: gerar o mapa de som com o tempo das palavras da narração de verdade (nunca com tempo provisório), senão o efeito bate antes do contato e vira trava.
7. 26/12/2026: o motor de desenho quebra se um elemento encolhe até zero (`cairo: invalid matrix`). Em toda animação de entrada, o tamanho mínimo é 0,02, nunca 0.
8. 26/12/2026: o VanGogh reprovou um gesto de coçar a cabeça com `livre=False` (mão afundada na roupa). Rode `toon_n.py laudo tudo` **antes** de filmar as cenas, e troque o gesto em vez de insistir.
9. 26/12/2026: `motor-nino` é a referência mais nova de motor de vídeo (mapa do Pacífico, camada de temperatura medida de um mapa da NOAA, gráficos de oceano). Comece dele, não do jan3d.
10. 26/12/2026: a sessão pode morrer no meio. Tudo que estava solto em `/home/claude/factory` agora está em `fabrica/solto/`, e os dados grandes no ramo `dados`; `sh fabrica/prepara.sh` recria a sessão inteira.
