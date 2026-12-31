# Shorts de EUA vs Cuba (30 e 31/12/2026)

Dois vídeos em pé (1080x1920, 60 quadros), roteiro e narração próprios, filhos do longo `qZS548ZR1Yg`:
`cheque` (o aluguel de Guantánamo que Cuba não desconta, 49,9 s) e `charutos` (os 1.200 charutos de Kennedy antes do embargo, 49,1 s).
O kit em pé veio do `motor-mers/shorts` (que veio do `motor-nino/shorts`) e foi plugado no motor deste filme:
`base_v.py` acha o `fb`, o `gn` e o `fg` da pasta de cima, então cheque, gaveta, decreto, letreiro e carimbo do filme grande são os mesmos.

| Arquivo | Faz |
|---|---|
| `base_v.py`, `pecas_v.py`, `globo.py` | kit em pé herdado: tempos, legenda, plano, gravação |
| `cuba_v.py` | o que é só destes Shorts: peça do filme desenhada maior no traço (`nitido`), `GavetaV`, `Charutos`, `Risco` (assinatura), `Vira` (folha que vira), letreiro, texto e carimbo que cabem na tela em pé (`LV`, `TV`, `CV`) |
| `cheque.py`, `charutos.py` | os planos de cada Short |
| `voz_c.py` | linha da voz: corta só em silêncio, no ritmo gravado |
| `som_c.py` | mapa de som dos dois |
| `junta_c.py` | junta os planos, passa na mesa e no laudo |
| `mede_borda.py` | mede TODO quadro: nenhuma tinta de gráfico encosta na borda |
| `fatos_shorts.md`, `youtube-shorts-cuba.txt` | fatos com fonte e o pacote do YouTube |

Ordem: `voz_c.py cheque,charutos` → `cheque.py render` e `charutos.py render` → `mede_borda.py cheque` e `charutos` → `junta_c.py cheque` e `junta_c.py charutos`.
Render: 1 a 2 minutos cada (0,02 a 0,07 s por quadro).

## Lições destes Shorts
1. **Peça do filme grande fica mole se for esticada.** O cheque tem 430 px; em pé ele ocupa 960. `nitido(f, k, ...)` troca a tela de desenho por uma k vezes maior e desenha no traço. Não serve para peça com máscara de ruído de tamanho fixo (o carimbo embutido do cheque quebra): ali o carimbo entra como peça à parte (`CV`), e ainda ganha a batida.
2. **Abaixo de y=880 a direita da tela é dos botões do Shorts.** Letreiro, texto e carimbo de baixo ficam com centro em x=520 e até 760 a 800 px de largura (`_cx`, `_wm`), como a legenda do kit.
3. **O carimbo do filme entra em 1,9 vez o tamanho e passa da borda por 3 quadros** na tela em pé. O `mede_borda.py` pegou nos seis planos com carimbo. `BateV` calcula de quanto pode entrar sem sair da tela.
4. **Foto de arquivo com a data do fato em cima vira foto do fato** (a trava do exame do longo). No Short, a data do ataque vai em cima de mapa desenhado; o contrato de 1903 e o "fevereiro de 1962" vão em cima da mesa desenhada, nunca em cima de foto de outra data.
5. **A tela não entrega a virada antes da voz.** "Tira um papel" mostra o verso da folha; o título do decreto só aparece quando a voz diz "Era o decreto" (`Vira`).
6. **Plano de mesa vazia com voz por cima é foto parada.** "Kennedy ouve o número" ganhou o rosto dele; a gaveta só entra quando a voz diz "abre a gaveta".
7. **Mapa da noite em pé**: a base `noite_caribe` tem 15 graus de altura, então a largura máxima em pé é de uns 8 graus. Com 6,9 graus e centro em 23°N, a Flórida acesa fica no alto, Havana no meio e a legenda cai no mar.
8. **Número de outra fonte pode vir com a unidade trocada.** O despacho da Reuters de 2007 diz "US$ 4.085 por mês"; o tratado e as outras fontes dizem por ano. Vale a conta do tratado, e a divergência fica anotada no `fatos_shorts.md`.
