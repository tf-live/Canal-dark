# Motor "espaco"

Motor proprio (C + Python) que desenha foguete, torre, Terra, orbita, fumaca e fogo em 3D, sem placa de video. Feito para o video da Starship (voo 16).

- Compilar: `gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o libespaco.so espaco.c -lm`
- `espaco.py` conversa com o C; `modelos*.py` tem foguete, torre, predio e satelites; `palcos.py` a base; `cenas_voo.py` decolagem, separacao, reentrada e captura.
- `filme_star.py` e o filme inteiro, plano por plano: `tempos`, `folha`, `foto` e `render`.
- `fs_*.py` sao as cenas (3D, personagens e graficos). Os personagens vem da pasta `motor3d`.
- Som: `inst_star.py` (instrumentos), `trilha_star.py` (musica), `eventos_star.py` + `som_star.py` (efeitos), `mix_star.py` (mistura em -14 LUFS).
- `capa_star.py` + `capa_texto.py` fazem a capa; `junta_star.py` junta tudo.
- As imagens reais vem do workflow de midia livre (pedidos/midia/starship-16*.json); `faz_texturas.py` prepara a Terra de noite com imagens da NASA.

## Shorts (pasta `shorts/`)

Tres Shorts em pe (1080x1920, 60 quadros) feitos a partir do video da Starship: `luz.py`, `perna.py` e `videogame.py`.

1. `sh_voz.py` monta a voz (narracao 8% mais rapida, cortes so no silencio, sem repetir pedaco).
2. `sh_base.py` tem a tela em pe, a legenda, os selos e a gravacao. Cada Short aceita `tempos`, `folha`, `foto` e `render`.
3. `sh_som.py <nome>` faz trilha, efeitos e mistura em -14 LUFS. As batidas grandes caem antes ou depois da palavra, nunca em cima.
4. `junta.sh <nome> <saida.mp4>` junta os planos e poe o som.
5. Curadoria: `ver.py` (quadros do arquivo pronto), `cortes.py` (quadro perdido ou parado), `repete.py` (voz repetida), `olha_som.py` (espectrograma) e `ouve.py` (reconhecimento da fala, rodar com `python3 -I`).
