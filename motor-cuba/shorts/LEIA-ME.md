# Shorts do MERS (26/12/2026)

Dois vídeos em pé (1080x1920, 60 quadros), roteiro e narração próprios, filhos do vídeo longo bVUvrz-9hDA.
O kit vertical veio do `motor-nino/shorts` e foi plugado no motor do MERS: `base_v.py` passa a achar
`fb`, `gn`, `fg` deste motor, então os gráficos do filme grande (o prédio das vias aéreas, as fechaduras)
são reaproveitados sem redesenhar.

| Arquivo | Faz |
|---|---|
| `base_v.py` | base em pé: tempos, legenda que nunca passa do corte, plano, gravação |
| `pecas_v.py` | peças herdadas do El Niño (bonecos, quadros, contadores) |
| `mers_v.py` | o que é só destes Shorts: `em_pe` (põe gráfico de 1920x1080 na tela em pé), `dez_bonecos`, `barra_genoma`, `amostras` |
| `fechadura.py` | planos do Short 1 (por que mata muito e contagia pouco) |
| `ceara.py` | planos do Short 2 (o primo do MERS no morcego do Ceará) |
| `voz_v.py` | linha da voz: corta só em silêncio, no ritmo gravado (VEL = 1.0) |
| `som_v.py` | mapa de som dos dois |
| `junta_v.py` | junta os planos, passa na mesa e no laudo |

Ordem: `voz_v.py fechadura,ceara` → `fechadura.py render` e `ceara.py render` → `junta_v.py fechadura` e `junta_v.py ceara`.
Render: uns 4 minutos cada, em duas CPUs (0,02 a 0,04 s por quadro).

## Lições destes Shorts
1. **Gráfico do filme grande não entra em pé sem medir.** Meça a tinta de verdade antes: o `predio`
   ocupa x 639..1451 (centro 1045, não 960) e o `fechaduras`, 1164 px de largura. Centrar em 960
   jogou o rótulo "ENTROU" para fora da tela.
2. **Gráfico largo demais não vai para o vertical.** O `genoma` tem 1842 px: em pé ficaria a 54% e
   ilegível. Trocado por foto.
3. **Meça a nitidez da foto antes de usar** (variância do laplaciano): m_morcego2 deu 622 e
   m_morcego 86. A segunda vira borrão numa tela de celular.
4. **m_ceara.jpg está deitada 90 graus dentro do arquivo**, sem marca de EXIF. No vídeo longo ela só
   aparece muito borrada, de fundo, e por isso passou. Não use nítida.
5. **Letreiro em pé cabe em uns 1000 px.** Conta de bolso: `caracteres × 0,58 × tamanho`, mais 68 px
   se for etiqueta (`EV_`/`ET`). Acima disso, corta na borda.
6. **Número que anima não pode voltar a zero no plano seguinte.** A barra de 72% aparece em dois
   planos seguidos: no segundo ela nasce com t0 negativo, já cheia.
7. **Dois planos seguidos na mesma foto com recorte diferente parecem defeito de codificação.**
   Entre `morcego` e `primeiro` (as duas no m_morcego2) entraram três planos.
8. **`_boneco` quer cor em tupla RGB**, não o texto do hexadecimal: passe `cor('#...')[:3]`.
9. **Nome de variável do mapa de som**: `tr` é a lista das trilhas. Não reaproveite a letra.
