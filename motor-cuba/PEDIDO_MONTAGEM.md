# Pedido de montagem: vídeo "EUA x Cuba" (Infinito_X, vaga de 31/12/2026, 11h)

Quem lê é o agente que monta o vídeo (VanGogh nas cenas, VanHalen no som). Quem escreveu é a conversa que apurou e escreveu o roteiro com o Tiago, dono do canal.
Você NÃO sobe nada no YouTube, NÃO manda roteiro para a pasta `roteiros/` e NÃO gasta crédito pago (vidIQ, ElevenLabs, imagem ou música paga). Só monta, confere e entrega os arquivos.

## 1. O que é o vídeo

Review completo do ataque dos EUA a Cuba (28/12/2026), pedido pelo Tiago em 30/12: como a briga começou, o dinheiro em jogo além de "libertar o povo", os aliados de Cuba e o efeito no Brasil. Cerca de 14min40, 161 falas.

- Roteiro: `/home/claude/canal-dark/roteiros/eua-cuba.json` quando o exame liberar (antes disso, o rascunho está em `/home/claude/work/cuba/eua-cuba.json`; pode haver ajuste pequeno de texto). Gerador: `motor-cuba/roteiro_cuba.py`.
- Fatos e fontes: `motor-cuba/fatos.md`. O que não está ali não entra na tela.
- Narração: `narracoes/eua-cuba/` (chega pelo fluxo "Fabrica de narracoes" depois que o roteiro for mandado). **Só comece o que depende de tempo de fala quando existir o arquivo `/home/claude/work/cuba/NARRACAO_PRONTA`.** Enquanto isso: estude o motor, escolha a mídia, planeje os planos.
- Motor: `motor-cuba/` é cópia do `motor-mers/` (a referência mais nova). Leia `motor-mers/LEIA-ME.md`, `motor-nino/LEIA-ME.md`, `FABRICA.md` (seções 6, 7, 8, 10 e 11), `motor/CURADORIA.md`, `vanhalen/LEIA-ME.md` e as fichas `vangogh` e `vanhalen` em `/root/.claude/skills/synced/*/`. Troque em `motor-cuba` o que é do MERS (video.py, f_n.py, gn.py, tt_n.py, toon_n.py, som_n.py, capa_n.py) pelo deste vídeo. A sessão já foi preparada com `sh fabrica/prepara.sh`. Trabalhe numa cópia em `/home/claude/factory/cuba` como o LEIA-ME manda e devolva o código final para `motor-cuba/`.
- Máquina: 2 núcleos, 8 GB. No máximo dois processos de desenho ao mesmo tempo. Cena 3D custa uns 1,1 quadro por segundo.

## 2. Mídia (grátis)

A busca já foi disparada: `pedidos/midia/cuba-busca.json` → resultado no ramo `midia` (folhas de miniaturas numeradas por item). Veja `scripts/midia_livre.py` para o formato.
1. Traga o ramo `midia`, olhe as folhas, escolha.
2. Escreva `pedidos/midia/cuba.json` com `{"id", "commons", "lado": 1920}` (ou `"url"` de site do governo dos EUA, com `"autor"`), mande com `[skip ci]` e dispare: `gh api -X POST repos/tf-live/canal-dark/actions/workflows/midia.yml/dispatches -f ref=main -f 'inputs[pedido]=pedidos/midia/cuba.json'`. Confira com `gh api "repos/tf-live/canal-dark/actions/runs?per_page=3"`. O ramo `midia` é trocado a cada pedido: copie o que precisar antes de pedir de novo.
3. Faltou algo, faça outra busca (`cuba-busca2.json`).

Regras de imagem (valem as do FABRICA.md e do caderno):
- Imagem real do assunto em pelo menos metade do vídeo: foto, mapa, documento de época. Fotos do governo dos EUA (Marinha, Força Aérea, Casa Branca, Arquivo Nacional, Biblioteca do Congresso) são domínio público e cobrem quase tudo: Maine em 1898, Guantánamo, U-2 e as fotos dos mísseis de 1962, Kennedy, F-35.
- **Nunca** imagem gerada fazendo papel de foto de fato real. Do bombardeio de 28/12 provavelmente não há foto livre: use mapa do porto de Havana, relógio, silhuetas e gráfico. Não encene explosão, fogo nem destruição.
- Foto que não é do fato entra borrada, de fundo, nunca como prova. Meça a nitidez antes de usar.
- Gente viva (Trump, Rubio, Díaz-Canel, Putin, Xi): só foto oficial de licença livre, sem recorte que ridicularize. Ray Washburne e o neto de Raúl Castro: sem foto, só nome em letreiro.
- Sem logotipo de jornal, de empresa ou de TV (USA Today, CNN, Sherritt, Copa). Nome em letreiro simples.
- Tela limpa: nada de crédito, "fonte:", "imagem real" ou "animação" na tela. Crédito só na descrição: guarde `creditos.json` de tudo o que usar.
- Capa: só domínio público, CC0 ou CC BY (CC BY-SA não serve em capa), texto de até 4 palavras, com "2026", sem seta vermelha, sem tom de pânico. Faça duas opções.
- Nada importante abaixo de y=880 (a legenda queimada ocupa de 950 a 1045). Nada piscando rápido em vermelho.
- Bandeiras e mapas certos. Cuba no lugar certo, Guantánamo no sudeste da ilha, Moa no nordeste (800 km de Havana), Havana a 145 km da Flórida.

## 3. Tom

Conflito em andamento, com gente ferida e um país sem luz. Manda a seriedade; o humor do roteiro mora só na burocracia e na história antiga (o cheque de Guantánamo, os charutos do Kennedy, o telefone de ouro). Nenhuma cena de personagem sorrindo em cima de fala sobre bomba, ferido, preso ou apagão. Sem trilha de fim do mundo, sem sirene, sem explosão de efeito.
O vídeo não toma partido: quando a fala diz "segundo Trump", "segundo o jornal", "Cuba diz", a tela mostra a mesma atribuição (nome de quem disse, data), nunca a afirmação solta como se fosse fato.

## 4. O que mostrar em cada seção (sugestão; o achado visual é seu)

| Seção (`secao`) | Falas | Ideia de imagem |
|---|---|---|
| `gancho` | o ataque, o que cada lado diz, o jornal | mapa noturno Flórida–Havana, relógio em 01:57, o porto visto de cima (foto real), dois letreiros lado a lado "EUA dizem" x "Cuba diz", mesa com quatro fichas: porto, mina, petróleo, turismo |
| `promessa` | as quatro perguntas, o aviso da data | as quatro perguntas entrando uma a uma; carimbo "vale até 30/12/2026"; Polly e Vô Nino (cena curta) |
| `porto` | 1898, Maine, Emenda Platt, Guantánamo, o cheque | fotos reais do Maine e da guerra de 1898; o texto da emenda como papel de época (desenhado, sem fingir documento); mapa com Guantánamo; contador 2.000 → 4.085; **a gaveta de cheques** (objeto desenhado por nós, volta no fim); TiCo e Téo |
| `dono` | Kennedy 1960, as porcentagens, telefone de ouro, revolução, 5.913 pedidos, embargo, charutos | Kennedy em campanha (foto real); barras 40% / 90% / 80%; telefone de ouro desenhado; Fidel em 1959 (foto real se houver livre); contador 5.913 e US$ 1,9 bi; charutos (foto real) e contador 1.000 → 1.200; a gaveta do Kennedy fechando; Polly e Téo |
| `misseis` | Baía dos Porcos, U-2, quase duas semanas, Jango e o general, o acordo | mapa da Baía dos Porcos; foto real do U-2 e dos sítios de mísseis; linha de 15 a 28 de outubro; Jango (foto real); rota Brasília → Havana; letreiro "general Albino Silva"; Vô Nino |
| `padrinho` | URSS, Venezuela, 2015 | linha do tempo 1991 → Venezuela → 2015 (bandeira subindo na embaixada, foto oficial) |
| `torneira` | 2026 mês a mês até as bombas | calendário de 2026 que anda (use e adapte `linha`); mapa com a rota do petróleo Venezuela → Cuba cortada; México; a ilha apagando no mapa; frases de Trump como citação com data; fichas das reuniões (fevereiro, abril, maio); "300 drones" como alegação ("inteligência americana diz"); Congresso, 3 de janeiro; 32 (segundo Trump) e 1 ferido (segundo Cuba) lado a lado; Polly e Téo |
| `mesa` | o dinheiro | balança "libertar" x "tomar" que não pende; 1.353 presos (Prisoners Defenders); ficha do USA Today com os setores; a versão do leilão marcada "1 fonte"; citação do funcionário cubano; 5.913 volta; lei de 1996; cobalto: barra Cuba 500 mil t x EUA 70 mil t; mapa Havana–Moa com 800 km; Sherritt +60% (seta, sem inventar gráfico de bolsa); letreiro "acordo preliminar"; ficha "não há evidência pública" (CNN Brasil); os 40% do conglomerado militar; Dra. Nara, Téo e Polly |
| `aliados` | Rússia, China, Venezuela, a nota de México, Canadá e Brasil, Argentina e Colômbia, ONU, o placar | mapa-múndi com os países acendendo; uma ficha por país com o que disse e o que fez; Conselho de Segurança (foto real); placar final "notas de repúdio: muitas / ajuda militar anunciada: 0"; Vô Nino |
| `brasil` | brasileiros em Cuba, voos, a nota, o comércio, a dívida, o refúgio, o precedente, a sinuca | mapa Brasil–Cuba; 160; rota aérea suspensa por 2 dias; Itamaraty (foto real); dívida 1,09 bi e porto de Mariel (foto real); barras do refúgio: 22.288 (2024) → 41.919 (2025), e 33.185 de janeiro a setembro de 2026; dois países atacados em menos de 12 meses no mapa (Venezuela 03/01, Cuba 28/12); mesa de sinuca desenhada |
| `volta` | hoje, o porto em 1898 e em 2026, a gaveta, o povo, despedida | o porto dividido em dois tempos; 128 anos; a gaveta de cheques de novo; Havana à noite; Vô Nino com "Pode checar"; assinatura do canal |

Personagens (ficha `vangogh`): há 14 falas de TiCo, Polly, Vô Nino, Téo e Dra. Nara, todas curtas. Não precisa cena 3D para todas: faça no máximo uns 50 segundos de 3D no total e resolva as outras como o motor do MERS resolveu. Rode `toon_n.py laudo tudo` antes de filmar.
Variedade (seção 10 do FABRICA.md): não repita a ordem nem os gráficos do MERS e do El Niño; cada vídeo tem cara própria.

## 5. Som (VanHalen)

Siga `vanhalen/LEIA-ME.md`: `som_n.py` escreve `som/eua-cuba.json` com o tempo das palavras da narração de verdade, `vanhalen/mesa.py` mixa, `vanhalen/laudo.py` tem de dizer **LIBERADO** em cima do MP4 final. Cinema contido: ambiente do lugar em toda cena, trilha que muda com a história, meio segundo de silêncio antes de número grande, assinatura do canal na abertura e respondida no fim. Proibidos `moeda` e `caixa-registradora`. Nada de sirene nem estrondo de bomba: a madrugada de Havana pede silêncio e um som grave, longe.

## 6. Conferência antes de entregar

- `filme.py tempos` sem buraco; folhas de prova do filme inteiro (`folhas.py`), olhadas por você.
- Todos os itens de `motor/CURADORIA.md`: ortografia dos letreiros, legenda igual à fala, número da tela igual ao do roteiro, mapa conferido no último quadro, capítulo que cai em quadro apresentável.
- Cada número na tela confere com `fatos.md`.
- Laudo de movimento do VanGogh e laudo de som do VanHalen.

## 7. Entrega

Escreva o andamento em `/home/claude/work/cuba/ANDAMENTO.md` (uma linha por etapa, com hora) para outra sessão poder continuar se você parar.
No fim, deixe e informe:
1. `/home/claude/work/cuba/saida/eua-cuba.mp4` (final, 1920x1080, com som e legenda) e o MP4 mudo;
2. o laudo de som (LIBERADO) e o de movimento;
3. as folhas de prova em `/home/claude/work/cuba/prova/`;
4. duas capas em `/home/claude/work/cuba/capa/`;
5. `creditos.json` das imagens usadas, com autor, licença e link;
6. a lista dos capítulos (tempo e nome de cada seção) para a descrição;
7. o que não deu para fazer como pedido e por quê.
Mande para o repositório. Antes de cada push: `git pull --rebase origin main` (o clone já foi completado com `--unshallow`; confira com `git rev-parse --is-shallow-repository`, que tem de dizer `false`, e se disser `true` rode antes `git fetch --unshallow origin main`). Commits com `git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit` e **`[skip ci]` em todos**. Mande só `motor-cuba/`, `pedidos/midia/` e `som/eua-cuba.json`. Não mexa em `fabrica/agenda.json`, `roteiros/`, no ramo `ze-banana` nem em vídeo já publicado.
