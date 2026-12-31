# Motor do vídeo "EUA x Cuba" (30/12/2026)

Cópia do `motor-mers`, com os planos, os gráficos e as cenas deste vídeo. Mesma receita:
cada plano é uma função, o tempo vem das palavras da narração, a legenda é queimada
e os personagens 3D entram como clipes prontos. Vídeo de notícia em andamento: 15min57s, 173 planos, 13 cenas 3D.

## Como rodar (depois de `sh fabrica/prepara.sh`)

```bash
cp -r motor-cuba /home/claude/factory/cuba && cd /home/claude/factory/cuba
python3 -c "import fb; fb.palavras()"        # ANTES de qualquer coisa que importe cena.py
python3 filme.py tempos                       # confere que os planos se encaixam
python3 toon_n.py laudo tudo                  # o VanGogh examina o movimento
python3 toon_n.py filma t00,t01,...           # cenas de personagem (2 processos no máximo)
python3 filme.py render                       # o filme (2 processos juntos; 26 min para 16 min de vídeo)
python3 junta.py                              # MP4 mudo
python3 som_n.py                              # mapa de som -> som/eua-cuba.json
python3 capa_n.py recorte && python3 capa_n.py monta a
```

Depois, na raiz: `vanhalen/mesa.py som/eua-cuba.json <saida> <mudo.mp4>` e `vanhalen/laudo.py <saida> <saida>/pronto.mp4`.
O laudo procura as falas a partir da pasta duas acima de `<saida>`: fora do repositório, faça um atalho `narracoes` lá.

## Os arquivos

| Arquivo | O que tem |
|---|---|
| `f_n.py` | falas 0 a 56 (gancho, promessa, 1898, o dono, mísseis) e o carregador das outras partes |
| `f_meio.py` + `gn_meio.py` | falas 57 a 86 (padrinhos e 2026 mês a mês) |
| `f_mesa.py` + `gn_mesa.py` | falas 87 a 119 (o que estava na mesa, cobalto) |
| `f_fim.py` + `gn_fim.py` | falas 120 a 160 (aliados, Brasil, fecho) |
| `gn.py` | gráficos da casa neste vídeo: mesa, papel, fichas, carimbos, gaveta de cheques, jornal, telegramas, calendário, balança, sinuca, ilha apagada, países que acendem, rotas |
| `toon_n.py`, `tt_n.py` | as 13 cenas dos personagens e as horas delas |
| `som_n.py` | mapa de som (um lugar por plano, 36 trechos de trilha, 180 efeitos, 11 silêncios) |
| `fatos.md`, `roteiro_cuba.py`, `laudo_roteiro.md`, `youtube-cuba.txt`, `creditos.json` | apuração, gerador do roteiro, exame 1, pacote do YouTube e créditos das imagens |

## Lições deste vídeo

1. **`fb.p()` mede a palavra na voz.** O tempo antigo espalhava as palavras por igual dentro do bloco e errava até 1,5 s. Agora `legenda_medida(b)` usa o alinhamento da narração.
2. **Segundo ouvido da narração**: além da transcrição da fábrica (whisper pequeno), rodar outro transcritor (whisper turbo, `sherpa-onnx`) pegou 5 falas erradas: "CIA" lido "companhia", "submissão", "nada", "míssil". Sigla e nome estrangeiro vão no `fala_voz` do jeito que se fala ("Sía").
3. **Data em cima de foto**: o selo do ano é o tempo da história, mas em cima de foto ele vira legenda da foto. Foto de 1898 não leva selo de 1899; a foto do local dos mísseis é de 1/11/1962 e leva só "1962"; foto de hoje (ISS, U-2) fica na cor natural e sem selo; o "lado 2026" de uma comparação é mapa, não foto com data.
4. **Mapa da noite com as luzes acesas** desmente "sem luz" e, ao lado da palavra "bombas", parece clarão. Para apagão e madrugada: a ilha desenhada, apagada.
5. **Rota que não cabe**: Brasília a Havana não cabe no mapa das Américas (86° de largura) sem cair embaixo da legenda e do selo. Use o mapa-múndi (`MUNDO`) com 140° a 150°.
6. **Rótulo colado no selo do ano**: título centrado em x=960 encosta no selo quando o selo tem subtítulo. Passe o título para x≥1060 ou desça.
7. **Agente que pesquisa**: `WebFetch` dentro de agente pede aprovação e trava o agente. No pedido: "só WebSearch, nunca WebFetch".
8. **Partes escritas por agentes** (`f_mesa.py`, `f_fim.py`) entram por `exec` no fim do `f_n.py`: leia o código antes (sem rede, sem `subprocess`, sem `open` de escrita) e veja todo plano em tamanho cheio (`ver.py`).
9. **Som de tema sério**: nenhum efeito na palavra "bombas", nada de sirene nem explosão; a música para no apagão e meio segundo antes do dia 28. Efeito comprido (papel, página, gaveta, telefone, relógio) leva `dur` para não roer a fala. O laudo acusa efeito 30 dB abaixo do resto: suba uns 8 dB ou tire.
10. **Limite de uso da conta**: três agentes juntos mais a conversa estouraram a janela de 5 horas. Render e mesa são retomáveis; anote o andamento em arquivo a cada passo.
11. **O que o exame 2 (Doutor Bugiganga) pegou e o motor não tinha visto**: foto de arquivo de uma reunião (Conselho de Segurança, 2016) desfocada de fundo com a data da reunião de 2026 em cima: virou mapa com alfinete. Objeto desenhado com data antiga e valor de hoje (cheque de 1959 com US$ 4.085, que só vale de 1974 para cá). Capítulo arredondado para cima cai com a fala já começada: arredonde para baixo. Análise na voz do canal ("tropa é outra conversa", "negocia mais fraca", "perto de 40%") leva dono no letreiro: "segundo analistas", "é estimativa". Lista prometida no gancho (porto, mina, petróleo, turismo) tem de ser a lista paga no miolo.
12. **Personagens em tema sério**: o gesto `m_gestic_talk_nervous_01` e o `m_gestic_talk_self_assured_02` têm um momento de indicador esticado com polegar para cima (parece arminha): prefira `m_gestic_shrug_02`, `m_gestic_talk_relaxed_02` e `m_gestic_talk_neutral_03`. Rosto `neutro` ou `desconfiado` em fala séria (a boca aberta em "a" com rosto `pensativo` parece sorriso). Depois da frase mais triste, o personagem entra sério. Deixe 5% de folga acima do cabelo (TiCo) e 0,4 s de ar depois da última palavra.
13. **Número de bolsa tem hora e praça**: "+57%" era da plataforma Tradegate no dia do ataque; "+67%" era de Toronto na manhã seguinte. Ponha a data no letreiro.
14. **O que o reexame apontou e o que ficou para a oficina**: conserto de rosto se confere no instante apontado, com o quadro antigo ao lado. Os rostos `atento`, `desconfiado` e `pensativo` trazem sorriso embutido, e a vogal aberta mostra dente e lê como riso no quadro parado: em fala séria use `SERIO` e `fala_f(bloco, T0, força)` (0,58 na Polly, 0,8 no Vô Nino), os dois no `toon_n.py`. Quem troca o rosto troca também a semente se o olho ficou meio fechado: era piscada.
15. **País apagado em mapa da noite**: a tinta do polígono cobre a terra, mas a luz da cidade vaza para o mar. `Apaga(mapa, cidade)` (no `gn.py`) vai ANTES do `AcendePais`: usado em Havana e em Matanzas/Varadero. Sobram pontinhos de 3 a 6 px nos cayos e em Cienfuegos, da cor do contorno.
16. **Faixa da legenda**: letreiro com centro em y=850 passa de 880 (tamanho 56 vai a 894; carimbo de 84 vai a 924). Centro em 829 a 832 para letreiro e 804 a 822 para carimbo, e o carimbo fica à direita do puxador da gaveta (x≥1420).
17. **Continuidade entre dois planos do mesmo cenário**: o plano seguinte começa do jeito que o anterior terminou. A gaveta fechava com 11 cheques e o plano seguinte abria com 5, caindo de novo: `_cheques(-9., 11)` (todos já dentro).
18. **Retoque depois do carimbo**: o som não muda quando só a imagem muda. `mesa.junta(mudo, final.wav, pronto.mp4)` e o laudo de novo, porque o laudo confere o sha256 do arquivo enviado.

