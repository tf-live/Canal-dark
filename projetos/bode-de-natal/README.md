# Vídeo 1 — O bode de Natal (Gävlebocken)

Finalizado em 20/12/2026: vídeo longo (16:9, ~7min10) + 2 Shorts (9:16).

- Roteiro final: `roteiros/bode-de-natal.json` (`narracao_travada: true` → a fábrica não gera a voz de novo)
- Narração: `narracoes/bode-de-natal/parte_01..03.mp3` + o corte descrito em `edicao.json`
- Tempos das palavras já com o corte: `tempos_final.json`
- Fotos: `fotos_manifesto.json` diz onde está cada foto usada; `mapa_gavle.jpg` é o mapa adaptado (CC BY-SA 3.0, NordNordWest)
- Créditos das fotos: `creditos.json` · Descrições prontas: `textos/`
- Motor de vídeo: `motor/render_longo.py` (longo) e `--vertical` (Shorts, cenas em `edicao.json`)
