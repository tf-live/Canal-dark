# Laudo do Doutor Bugiganga, exame 3: os consertos de Fordow (longo e Short)

Exame de 02/01/2027, sem internet, nos arquivos gravados às 11h14 (longo) e 11h15 (Short). Olhei começo, meio e fim dos 38 planos regravados do longo e dos 2 do Short. No longo inteiro, testei também as 77 emendas, as legendas em cima dos cortes e os trechos parados. Não mudei nada do vídeo.

**VEREDITO DO LONGO: LIBERADO**

**VEREDITO DO SHORT: LIBERADO**

Nenhum conserto abriu trava. O que está na tabela são dois acabamentos que não seguram a publicação.

## O que sobrou

| Nº | Vídeo e hora | Furo e prova | Conserto | Peso |
|---|---|---|---|---|
| 1 | Longo, 3:33 a 3:36 | Na boca do túnel, a borda esquerda está rasgada, como papelão, e há lascas escuras soltas no chão, bem quando a câmera entra. Não nasceu do conserto: já estava no arquivo antigo (3:32.5), e fui eu que deixei passar no exame 2. | Recuar a parede de dentro uns centímetros para trás da moldura de concreto e tirar as lascas do piso. | Ajuste |
| 2 | Longo, 3:50.3 a 3:51 | Os canos da direita agora entram na parede, mas a calha da esquerda ainda passa da borda e acaba no ar, na frente do reboco. | Cortar a calha na parede ou pôr nela a mesma peça dos canos. | Ajuste |

## Os 14 itens

1. **FECHOU.** ESTIMATIVA nos seis planos. Procurei no resto do vídeo e nenhuma cena de dentro ficou sem ela.
2. **FECHOU.** "JUN A SET 2025" de 7:03 a 7:15.
3. **FECHOU nos dois.** Longo: "madrugada de sábado, reconstrução" durante toda a cena. Short: ESTIMATIVA acima da data, do começo ao fim.
4. **FECHOU.** "2009, reconstrução, com satélite civil" entra junto com a primeira foto, aos 6:04, e fica 7 segundos.
5. **FECHOU.** Foto nova, sem nome de navio, com "ARQUIVO, petroleiro no Golfo Pérsico, 2005". Data, autor e licença conferem com o registro.
6. **FECHOU.** TEERÃ, WASHINGTON e VIENA com "foto de arquivo"; o ano do fato foi para o letreiro de baixo.
7. **FECHOU.** Aspas fora nos três pontos; no cartão do Caine, "em resumo, 26/6/2025".
8. **FECHOU.** "SENTINEL, satélite europeu".
9. **FECHOU.** "ao New York Times", sem data.
10. **FECHOU.** De 15 trechos parados, somando 16 segundos, para 2, somando 1,8 (4:40 e 4:49).
11. **FECHOU.** Nas 77 emendas, nenhuma legenda velha em cima do plano novo.
12. **FECHOU.** Morro, canos, letreiro do urânio, estrelas e capa. Sobrou só a calha da linha 2.
13. **FECHOU.** ESTIMATIVA no túnel do fim do Short.
14. **FECHOU.** Nenhum efeito passa de 4 vezes, a tecla do fim saiu, e o laudo de som não tem achado.

## Conserto que podia abrir furo, e não abriu

- **Aproximação lenta:** os círculos continuam em cima das clareiras de 2004, e as fotos não encostam no selo.
- **Emendas:** nenhum quadro solto nem salto duplo nas 77.
- **Som:** o áudio dos dois arquivos é igual ao da mesa, e a duração não mudou.

## Fora do vídeo, mas importante

A cópia do código em `canal-dark/motor-fordow/filme/` ainda é a antiga: `f_f.py`, `f_f1.py`, `filme.py`, `shorts/montanha.py` e `shorts/som_s.py` só estão consertados em `/home/claude/factory/fordow/`. Copie antes de guardar no repositório. Se alguém regravar a partir de lá, as travas voltam.

## O que não deu para conferir

- Os planos que não foram regravados passaram só pelos testes automáticos desta vez; o olho neles foi no exame 2.
- Na publicação: trocar o `@LONGO@` na descrição do Short, ligar o "Vídeo relacionado" e marcar conteúdo sintético nos dois.

## Para o caderno de furos (proposta)

79. 02/01/2027, Fordow: a borda rasgada da porta passou no exame 2 porque foi vista de longe. Toda porta que a câmera atravessa se olha em tamanho cheio, no segundo da travessia.

Provas: ampliações em `re/z/` (`u2.jpg` para a linha 1, `u3.jpg` para a linha 2).

## Exame 4: os dois ajustes (arquivo gravado às 11h32)

**VEREDITO DO LONGO: LIBERADO.** As duas linhas da tabela fecharam, e o conserto não abriu furo novo.

- **Porta, 3:32 a 3:36:** as duas bordas estão retas, as lascas saíram, entrou uma soleira de concreto e os canos têm tampa na ponta.
- **Fim do túnel, 3:49 a 3:51.5:** a calha da esquerda entra numa chapa na parede, e os dois canos, nas flanges.
- **Cortes (3:25.20, 3:36.02, 3:48.42 e 3:55.65):** secos, sem quadro solto e sem legenda sobrando. Dentro dos dois planos, nenhum tranco.
- **Etiquetas e legendas:** DA PLANTA e ESTIMATIVA no primeiro plano, ESTIMATIVA no segundo, legendas no lugar.
- **Arquivo:** 41.931 quadros e 698,85 s. Som LIBERADO.
- **O resto do vídeo:** só esses 2 dos 78 clipes foram gravados depois da liberação. Comparei 80 quadros de outros planos com as ampliações do exame 3: iguais, fora a compressão.

Sobra um degrau de uns 5 pixels onde o arco encontra a parede da porta (3:35.4). Em movimento não aparece. Não mexa por isso.

Arquivo liberado (md5): `865776cb1e111635eb65b9c2ee4006a6`. Provas: `re4/` (`cheio_esq.jpg`, `cheio_dir.jpg`, `cheio_calha.jpg`, `cortes.jpg`).

O aviso do exame 3 sobre o código também fechou: a cópia em `canal-dark/motor-fordow/filme/` agora é igual à consertada.
