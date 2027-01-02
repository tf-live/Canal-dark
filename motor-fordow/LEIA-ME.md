# Usina de Fordow (2/1/2027): como este vídeo foi feito

| Pasta | O que tem |
|---|---|
| `roteiro.txt`, `roteiro_fordow.py`, `shorts/montanha.txt` | Texto final e o gerador dos blocos (`roteiros/usina-fordow.json`, `roteiros/short-fordow.json`) |
| `fatos.md`, `exame/` | Fatos com fonte e laudos do exame |
| `maquete/` | A maquete 3D em three.js: relevo de satélite, túneis da planta publicada, interior assado em Embree (`assa.py`) |
| `filme/` | Os planos do vídeo (`f_f.py`, `f_f1.py`), os bonecos, o som (`som_f.py`) e o Short (`shorts/montanha.py`) |

## Maquete 3D em várias máquinas

1. `python3 maquete/prova3.py cena1,cena2` tira três fotos de cada cena no tempo da narração (`dados/marcas.json`). Para a tela em pé: mais um argumento, `pe`.
2. `maquete/pedido.json` diz as cenas, a duração e quantas máquinas. `maquete/manda.sh <ramo> <ramo de saída>` manda o pacote para um ramo solto e dispara `.github/workflows/maquete.yml`.
3. Os clipes e as âncoras (pontos do 3D na tela, para os rótulos) saem no ramo de saída. 11.800 quadros levaram 25 minutos em 19 máquinas, sem gastar crédito.
4. Os dados pesados não ficam no ramo principal: estão no ramo `maquete-fordow-2`, pasta `dados`.
5. Os clipes prontos estão nos ramos `maquete-fordow-clipes`, `-clipes2`, `-clipes3` e `-clipes4`: a mesma cena em dois ramos, vale a do número maior.

## Lições

- Câmera que dá a volta entre pontos muito desiguais passa do lugar: use `caminho(chaves, true)`.
- Peça opaca some atrás do vidro do raio X: marque o material como transparente para ele ser desenhado por último.
- O Landsat 7 tem faixas pretas desde maio de 2003: `scripts/terreno.py` completa com a passagem mais perto (`"completa": true`) e o `revela.py` emenda o tom.
- Foto de satélite de antes e depois se revela com a mesma curva, a partir das bandas brutas: a imagem pronta do Sentinel estoura no deserto.
- `confere_letra.py` acha letreiro em cima de legenda em todos os planos antes de gravar.
- Encosta de perto com foto de satélite de 10 m vira céu listrado: nas cenas do pátio, `U.suave` troca a foto por cor média com a luz do sol calculada.
- Túnel que termina dentro da moldura da porta briga com ela e rasga a borda: termine o túnel na face de trás (`L - .46`) e ponha soleira.
- Toda porta que a câmera atravessa se confere em tamanho cheio, no segundo da travessia.
- Selo com data é só da imagem. O ano do fato vai no letreiro de baixo; foto de outro dia leva "foto de arquivo".
