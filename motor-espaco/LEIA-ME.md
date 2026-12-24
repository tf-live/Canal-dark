# Motor "espaco"

Motor proprio (C + Python) que desenha foguete, torre, Terra, orbita, fumaca e fogo em 3D, sem placa de video. Feito para o video da Starship (voo 16).

- Compilar: `gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o libespaco.so espaco.c -lm`
- `espaco.py` conversa com o C; `modelos*.py` tem foguete, torre, predio e satelites; `palcos.py` a base; `cenas_voo.py` decolagem, separacao, reentrada e captura.
- `filme_star.py` e o filme inteiro, plano por plano: `tempos`, `folha`, `foto` e `render`.
- `fs_*.py` sao as cenas (3D, personagens e graficos). Os personagens vem da pasta `motor3d`.
- Som: `inst_star.py` (instrumentos), `trilha_star.py` (musica), `eventos_star.py` + `som_star.py` (efeitos), `mix_star.py` (mistura em -14 LUFS).
- `capa_star.py` + `capa_texto.py` fazem a capa; `junta_star.py` junta tudo.
- As imagens reais vem do workflow de midia livre (pedidos/midia/starship-16*.json); `faz_texturas.py` prepara a Terra de noite com imagens da NASA.
