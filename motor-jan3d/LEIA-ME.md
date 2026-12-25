# Motor dos vídeos de janeiro de 2027 (5 bichos e Carnaval)

Fotos reais + mapas de satélite + folhinhas + personagens 3D do VanGogh. Cada cena é uma função em `f_b.py` (bichos) ou `f_c.py` (Carnaval), presa às palavras da narração.

| Arquivo | O que faz |
|---|---|
| `fb.py`, `fg.py`, `gr.py`, `gj.py`, `gk.py` | peças: foto que anda, mapa, etiqueta, folhinha, carimbo, contador, recorte |
| `cena.py`, `toon_b.py`, `toon_c.py` | personagens 3D em cima de foto desfocada (`folha`, `foto`, `filma`) |
| `rato_b.py` | o rato-candango em 3D |
| `f_b.py`, `f_c.py` | as cenas; `filme.py tempos|folha|render` confere e desenha (`VIDEO=bichos` ou `carnaval`) |
| `ver.py` | quadros grandes, com legenda, para a curadoria |
| `som_b.py`, `som_c.py` | mapa de som para a mesa do VanHalen |
| `capas.py`, `capa_monta.py` | capas |
| `filma.sh`, `desenha.sh` | desenham tudo em segundo plano; se cair, é só rodar de novo |

Aprendizado:
- `p(bloco, palavra, n)` conta a partir de 1.
- Dois personagens ao mesmo tempo e o filme cabem em 8 GB; mais que isso, o computador derruba um deles.
- Folha de prova pequena não basta: etiqueta cortada e conta errada (domingos da Quaresma) só apareceram no quadro grande.
- **Vídeo publicado em um ano fala desse ano.** O roteiro do Carnaval abria com 2028 e o Tiago pediu 2027 na frente (25/12/2026). Antes de gravar, confira a data de publicação e ponha o ano dela no gancho e na capa.
- Trocar só algumas falas: `remonta_2027.py` encaixa a fala nova e empurra o resto em passos de 1/60 s, então os planos já desenhados continuam valendo.
