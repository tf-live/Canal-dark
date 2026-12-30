# Motor do vídeo do MERS (dezembro de 2026)

Cópia do `motor-nino`, com os planos, os gráficos e as cenas deste vídeo. Mesma receita:
cada plano é uma função, o tempo vem das palavras da narração, a legenda é queimada
e os personagens 3D entram como clipes prontos.

## Como rodar (depois de `sh fabrica/prepara.sh`)

```bash
cp -r motor-mers /home/claude/factory/mers && cd /home/claude/factory/mers
python3 -c "import fb; fb.palavras()"        # ANTES de qualquer coisa que importe cena.py
python3 filme.py tempos                       # confere que os planos se encaixam
python3 toon_n.py laudo tudo                  # o VanGogh examina o movimento
python3 toon_n.py filma m00,m01,...           # cenas de personagem (2 processos no máximo)
python3 filme.py render                       # o filme (2 processos juntos)
python3 junta.py                              # MP4 mudo
python3 som_n.py                              # mapa de som
python3 capa_n.py recorte && python3 capa_n.py monta a
```

Depois, na raiz: `vanhalen/mesa.py som/mers-china-2026.json <saida> <mudo.mp4>` e `vanhalen/laudo.py <saida>`.

## O que nasceu neste vídeo (em `gn.py`)

| Gráfico | O que mostra |
|---|---|
| `predio(qual, u, ...)` | o caminho do ar como prédio de 5 andares, com os buracos de fechadura (DPP4) no nariz do camelo e no fim do pulmão da gente. É a tese do vídeo numa imagem |
| `fechaduras(...)` | ACE2 e DPP4 lado a lado, as duas portas |
| `contatos(t0, tfim, n, doentes, ...)` | grade de gente que entra uma a uma: serve para os 367 contatos e para os 37 de cada 100 |
| `genoma(...)` | duas fitas de código lado a lado, Urumqi e o camelo do Cazaquistão |
| `linha(t0, marcos)` | linha do tempo 2012 → 2015 → 2026 |
| `_virus`, `_buraco` | o vírus de espinhos e o buraco de fechadura, desenhados por nós |

## O que aprendemos aqui

1. `p(bloco, palavra)` só acha o que está na **legenda**. Número por extenso que só existe em `fala_voz` quebra o plano.
2. O `palavras.json` do alinhamento fino tem de nascer antes de `cena.py` entrar no caminho, senão o `direcao` do vangogh atrapalha o `palco`.
3. As bases dos mapas (`mundo.jpg`, `br2.jpg`) não vêm com a mídia do vídeo: copie antes de renderizar.
4. Os efeitos têm nome fixo em `vanhalen/acervo/catalogo.json` (89). Nome inventado derruba a mesa.
5. `conta_ate` aceita 4 argumentos; porcentagem e sinal vão no `fmt` do `Conta`.
6. Nada importante abaixo de y=880: a legenda queimada ocupa de 950 a 1045.
7. Cena 3D custa caro (~1,1 quadro por segundo). 58 s de personagem em 13 min de vídeo deu 40 min de desenho em dois processos.
