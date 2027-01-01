# Motor do vídeo "Elon Musk no Pentágono: o Projeto Meridian, a Justiça e o Brasil nisso"

Vídeo longo do Infinito_X publicado em 01/01/2027 (YouTube `lAoPXLQ0SfM`, 28min17s, 363 falas, 254 planos e a abertura) e os dois Shorts dele ("os oito dias" e "o Brasil aparece duas vezes"). Pedido do Tiago em 31/12/2026, a partir de uma postagem que circulava sem data.

## O que tem aqui

| Arquivo | Para que serve |
|---|---|
| `fatos.md` | A apuração, com fonte e data de leitura. Toda fala e todo texto de tela tem linha aqui (seções A a O) |
| `roteiro_meridian.py` | Monta `roteiros/projeto-meridian.json` |
| `video.py`, `fb.py`, `filme.py`, `junta.py` | O motor: tempos, planos, legenda e junção (60 qps) |
| `f_m.py` a `f_m5.py` | Os planos, na ordem do vídeo |
| `gn.py`, `gm.py`, `gj.py`, `gk.py`, `gr.py`, `fg.py`, `tt_m.py` | Peças de tela: letreiro, ficha, citação, carimbo, folhinha, mapa, balança, régua do discurso |
| `toon_m.py`, `cena.py` | As cenas 3D com o elenco |
| `som_m.py`, `voz_mapa.py` | O mapa de som (`som/projeto-meridian.json`), que a mesa do VanHalen mixa |
| `remendo_spacex.py`, `remendo_confere.py` | A troca da palavra "SpaceX" na narração (ver abaixo) |
| `shorts/` | Os dois Shorts: `oito.py`, `brasil.py`, as peças (`meridian_v.py`, `base_v.py`, `pecas_v.py`), a linha de voz (`voz_m.py`), o som (`som_mv.py`) e a junção (`junta_m.py`) |
| `exame/`, `shorts/exame/` | Os laudos do Doutor Bugiganga, todos de agente separado |
| `youtube-meridian.txt`, `descricao-youtube.txt`, `shorts/youtube-*.txt` | Título, descrição, capítulos, fontes, créditos e etiquetas |

## Como foi examinado

1. Vídeo longo: exame final (13 travas, 12 ajustes, nenhuma pedia refazer o vídeo), reexame (LIBERADO) e segundo reexame depois das duas últimas mudanças (LIBERADO). Laudo de som: LIBERADO.
2. Shorts: exame (2 travas em cada) e reexame (os dois LIBERADOS). Laudo de som: LIBERADO.

Ajustes que ficaram no longo, todos pequenos: a legenda passa 3 a 5 quadros do corte em alguns pontos; cartões de citação entram 0,2 a 0,4 s antes da voz; a boca da Polly e as pontas escuras do cabelo; mãos na faixa da legenda em duas cenas 3D; a frase sobre a Ucrânia no Congresso tem fonte só em parte (O8 de `fatos.md`).

## Regras que nasceram neste vídeo

- **Foto de pessoa achada na internet não entra** no vídeo nem na capa: só desenho, mapa, prédio, objeto, documento e o elenco do canal.
- **Carimbo de foto tem data e lugar da própria foto**; sem data na fonte, "sem data". Número comprido no nome do arquivo pode ser a data de verdade: a foto aérea de Minaçu saiu por isso (O16).
- **A tela não conta antes da voz**: letreiro, carimbo, ficha e legenda de virada entram em dois tempos.
- **Nome estrangeiro conhecido se escreve como é.** A grafia inventada "Spêice Éx" saiu com a vogal de "mais" ("Spáice X"). "SpaceX", escrito assim, sai certo. "Spêis Éx" sai com o "s" fraco entre as vogais e "Speis Éx" com a vogal errada (roteiros `remendo-spacex-a` a `-d`).
- **Grafia para a voz se mede antes de narrar o vídeo inteiro**: uma frase de teste, a vogal medida (primeiro formante) e o que o transcritor escreve.

## O remendo da palavra "SpaceX"

A narração já estava montada com a imagem quando a pronúncia foi medida. Regravar as partes mudaria o tempo de todas as falas delas, então só a palavra foi trocada:

1. A fábrica regravou as 14 frases com a grafia "SpaceX": soltas (`remendo-spacex-a`) e com a frase vizinha de cada lado (`remendo-spacex-d`), que sai com entonação mais parecida com a original.
2. `python3 remendo_spacex.py mede` mostra, frase por frase, as duas gravações e o encaixe; `aplica` grava `narracoes/<vídeo>/remendo/parte_NN.flac` (fora do repositório, refeitos por este programa) e `relatorio.json`.
3. O corte é no chiado do "S" dos dois lados. A palavra nova é mais curta (a antiga tinha uma sílaba a mais): com vírgula ou ponto depois, a folga vira pausa; no meio da frase, vai para os fechamentos do "p" e do "k" e para os chiados. Nada é esticado e o tom não é mexido.
4. Fora dos trechos trocados a narração é igual, amostra por amostra (10,5 s mexidos em 14 minutos de partes). `som_m.py` aponta as partes remendadas; no Short, a linha de voz recebe os mesmos trechos.
5. `python3 remendo_confere.py`: vogal nova com primeiro formante de 366 a 427 Hz (a antiga, 531 a 736), transcritor escrevendo "SpaceX" nos 13 pontos e nenhum estalo nas emendas. A cena 260 já media certo e ficou como estava.

Ninguém ouviu o resultado: os exames são por medida e por transcritor. Se o Tiago notar emenda estranha, o minuto dela está em `relatorio.json`.

## Para rodar

Mesmo caminho dos outros motores (ver `motor-cuba/LEIA-ME.md`): `filme.py render`, `junta.py`, `som_m.py`, `vanhalen/mesa.py`, `vanhalen/laudo.py`. Os Shorts: `shorts/oito.py render`, `shorts/junta_m.py oito`.
