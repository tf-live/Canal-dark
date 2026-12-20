# Vídeo 2 — Caga Tió (o tronco que faz cocô de presente) + o Caganer

Finalizado em 20/12/2026: vídeo longo (16:9, ~6min56) + 2 Shorts (9:16), todos em animação de bonecos palito.

- Roteiros de narração: `roteiros/caga-tio.json`, `caga-tio-short-1.json`, `caga-tio-short-2.json`
  (cada Short tem narração própria, sem emenda)
- Narração: `narracoes/caga-tio*/` (ElevenLabs, voz Will) · tempos das palavras: `*_tempos.json`
- Direção de animação de cada bloco: `cenas.py` → gera os `*_render.json`
  (tempos como `"@palavra"`, `"@palavra#2"` ou `"@palavra+0.3"`: a hora em que a palavra é falada)
- Motor: `motor/palito.py` (bonecos, Tió, câmera) + `motor/palito_kit.py` (poses, objetos e cenários extras)
  + `motor/render_longo.py` (legendas, destaques, trilha e mixagem)
- Conferência: `stills.py` (quadros com todas as camadas), `curadoria_video.py` (formato, loudness e
  folhas de contato tiradas do MP4 final), `thumbs.py` (thumbnails A e B)
- Descrições, títulos e guia de upload: `textos/`

## Renderizar de novo
```
python3 cenas.py                                # gera os *_render.json
python3 paralelo.py caga-tio_render.json caga-tio_tempos.json   # divide os blocos em 2 grupos
python3 motor/render_longo.py caga-tio_render.json caga-tio_tempos.json mapa_vazio.json vazio/ emojis/ saida/longo.mp4 \
        --voz caga-tio_narracao.wav --blocos <grupo>          # um processo por grupo
python3 motor/render_longo.py ... --reusar                    # junta os blocos e mixa o áudio
python3 motor/render_longo.py caga-tio-short-1_render.json caga-tio-short-1_tempos.json ... --vertical
```
