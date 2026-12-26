# Shorts do El Niño (26/12/2026)

Dois vídeos em pé (1080x1920, 60 quadros), roteiro e narração próprios, filhos do vídeo longo ZJCMPmrOqPY.

| Arquivo | Faz |
|---|---|
| `calor.py` | lê os mapas oficiais (NASA MUR e NOAA Coral Reef Watch) e devolve o calor do mar em graus |
| `globo.py` | a Terra vista de qualquer lugar, com o calor medido por cima; a cor só entra no fim, para a água esquentar passando pelo vermelho |
| `base_v.py` | base em pé: tempos, legenda, plano, gravação |
| `pecas_v.py` | alfinete e seta no globo, boias, cardume que some, quadro de pistas, barômetro, 20 e 500 bonequinhos, cartões do que faltou, mão com celular |
| `menino.py`, `vinte.py` | os planos de cada Short |
| `gente_v.py` | TiCo e Dra. Nara em pé, com a fala do vídeo longo |
| `voz_v.py` | linha da voz: corta só em silêncio, 8% mais rápida |
| `som_v.py` | mapa de som, preso nas palavras |
| `junta_v.py` | junta os planos, passa na mesa e no laudo |

Ordem: `calor.py` → `voz_v.py` → `gente_v.py filma` → `menino.py render` e `vinte.py render` (dois processos) → `junta_v.py menino` e `junta_v.py vinte`.
Precisa de `PYTHONPATH` com `espaco`, `m3d` e a raiz da oficina. Tempo: uns 25 minutos em duas CPUs.
Imagens: pedidos `pedidos/midia/nino-shorts*.json`. Textos do YouTube: `fabrica/textos/short-nino-*.md`.
