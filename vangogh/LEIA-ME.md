# VanGogh: bonecos 3D de vinil com esqueleto de verdade

Motor e elenco do agente VanGogh. Seis personagens no mesmo molde (TiCo, Polly, Vô Nino, Dra. Nara, Mel e Téo), com o mesmo esqueleto: um movimento feito para um serve em todos.
Roda só com processador, sem placa de vídeo, sem internet e sem crédito. O desenho é feito em C (`motor.c`), que compila sozinho na primeira vez (precisa de `gcc`). Também usa `ffmpeg`, `numpy`, `scipy`, `opencv` e `Pillow`.

Depende da pasta `motor3d`, que fica ao lado: os movimentos gravados com atores (`motor3d/base/atores`) e o alinhador da voz (`motor3d/alinha.py`).

## Arquivos

| Arquivo | O que faz |
|---|---|
| `motor.c`, `motor.py` | Desenha os quadros: luz, sombra, material, foco |
| `malha.py` | Cria as formas (sem arquivo de modelo pronto), inclusive a folha de cabelo penteado (`folha`) |
| `esqueleto.py` | Ossos, juntas, limite humano de cada junta, centro de massa |
| `cabeca.py`, `rosto.py`, `cabelo.py` | Cabeça-base, olhos, boca, sobrancelha, barba e cabelos |
| `roupa.py`, `pecas.py` | Roupas, sapatos, óculos e acessórios |
| `boneco.py` | Junta tudo, dobra a pele e a roupa com o osso, física de cabelo, brinco e cordão |
| `pano.py` | Peça que veste por cima da manga (gola larga, capa): assenta sobre o braço em cada quadro |
| `toque.py` | Mede, na malha vestida, o contato entre mão, manga, corpo, gola, cabeça e fio de cabelo |
| `personagens.py` | O elenco. Personagem novo entra aqui |
| `anim.py`, `movimento.py` | Gestos gravados, emendas, olhar, mãos, pés no chão, peso e respiração |
| `fala.py` | Boca sincronizada com a narração |
| `direcao.py` | Expressões, câmera, cenário, raio-x dos ossos e filmagem |
| `prova.py` | Provador: veste o personagem em 9 poses fortes e mostra de frente, de lado e de costas |
| `semelhanca.py` | Compara o boneco com a imagem que o Tiago mandou, na mesma câmera: lado a lado, contorno por cima e cor nos mesmos pontos |
| `faz_placa.py`, `placa_tf.png` | A plaquinha dos óculos do TiCo: TF e o símbolo do canal Infinito_X. O primeiro refaz a figura |
| `confere.py` | Laudo do ator (junta, pé, equilíbrio, tranco, mão na roupa ou no rosto, manga no casaco, gola, fio) e da cena (rosto cortado ou tampado, um personagem dentro do outro, gente que some do quadro) |
| `filme_teste.py`, `som_teste.py` | Vídeo de teste de 41 segundos, com som |

## Como fazer o vídeo de teste

```
python3 prova.py polly.jpg polly       # provador: personagem ou roupa nova passa por aqui antes de filmar
python3 filme_teste.py folha          # folha de quadros pequenos, para olhar
python3 filme_teste.py laudo          # laudo do movimento, da roupa e do enquadramento
python3 filme_teste.py filma          # um arquivo por plano, 1080p a 60 quadros
python3 som_teste.py "Teste VanGogh.mp4"
```

Se a máquina cair no meio, rode o `filma` de novo: ele desenha em pedaços de 1 segundo e continua de onde parou.

## Consertos de 24 e 25/12/2026

O vídeo de teste de 24/12 foi feito com a versão antiga. Depois dele:

- **Gola da Polly**: acompanha o braço em vez de ser atravessada por ele, tem forro por dentro e abre em duas abas até o zíper.
- **Braços cruzados** (`Mv.cruza_bracos`): refeitos pelas imagens do TiCo e da Polly. A pose se mede sozinha no corpo e na roupa de cada boneco.
- **Mão**: dedos separados, com vinco entre eles; antes a mão aberta parecia punho. Não entra mais na manga, no casaco, na gola nem no rosto (`Mv.solta_maos`, dentro de `Mv.acaba`).
- **Mangas**: fechadas por dentro, e a boca da manga não entra mais no casaco. A jaqueta do TiCo ganhou forro.
- **Mecha de cabelo**: desvia do braço que sobe.
- **Vô Nino**: cotoveleira costurada na manga, tricô em volta do braço inteiro, cardigã embaixo do colarinho e sem a placa cinza no cabelo.
- **TiCo**: calça mais justa, cadarço no tênis, estampa mais visível na jaqueta, franja de ponta redonda e nariz que aparece de frente.
- **Moletom do Téo**: sem o furo escuro na ponta do V.
- **Tchau** (`Mv.acena`): palma para a câmera, balanço de verdade e ar entre a mão e a orelha.
- **Risada**: abre a boca junto com o som.
- **Pés**: sombra de contato no chão.
- **Cena**: ninguém com o rosto cortado ou tampado, ninguém dentro de ninguém, ninguém que some no corte (`Cf.quadro`).

## Semelhança com as imagens do Tiago (25/12/2026)

O Tiago comparou e achou o TiCo e a Polly diferentes das imagens dele, principalmente a boca. O rosto, o cabelo e a cor foram refeitos **medindo em cima das duas imagens**, com a mesma câmera delas:

- **Boca, nariz, olhos, sobrancelha, barba, orelha, brinco e óculos**: posição e tamanho tirados da imagem, ponto por ponto.
- **Cabelo**: as mechas do TiCo e da Polly são riscadas em cima da imagem (`cabelo.da_imagem`, listas `LEQUE_TICO`, `TOPETE`, `FRANJA`, `ROLOS`, `SOLTAS`). O topete e o cabelo preso dos lados são uma folha grossa com sulcos, como massinha (`malha.folha`), em vez de tubos soltos.
- **Cor da pele**: a curva de cor desbotava a pele no claro. Agora a cor forte continua forte (`r_viva` em `motor.c`) e o tom da pele dos seis foi acertado pelos pontos medidos nas imagens.
- **Pescoço**: fica na sombra embaixo do queixo. No TiCo a gola da camiseta sobe até o queixo, como na imagem.

A comparação se faz com `semelhanca.py` (lado a lado, contorno por cima da imagem, cor nos mesmos pontos). Ela procura as duas imagens em `referencia/tico.png` e `referencia/polly.png`. **As imagens ainda não estão no repositório**: se faltarem, peça ao Tiago.

**Regra**: rosto, cabelo e cor só se aprovam com a imagem do Tiago ao lado e o contorno por cima. Olhar só o boneco engana.

## Óculos do TiCo (25/12/2026)

O Tiago mandou trocar os óculos pretos das imagens: o TiCo agora usa um modelo próprio, de acetato verde-oliva fumê, aro grosso e redondo, com uma plaquinha dourada em cada haste onde se lê TF e o símbolo do canal Infinito_X (`Rp.oculos(..., mat='acetato', placa=True)` em `personagens.py`). É desenho próprio, não cópia de óculos de marca. Nos óculos, portanto, **não** vale comparar com a imagem de referência. O preto antigo continua disponível: `Rp.oculos(c, grossa=1.16)`.

## O que ainda falta para ficar igual às imagens do Tiago

- **TiCo**: a jaqueta dele é mais gorda que a minha, e o topete da imagem tem mais pontas soltas e gomos mais grossos. De lado, o olho de longe passa do contorno do rosto.
- **Polly**: os fios soltos do coque e o brilho do couro da jaqueta.
- **Parede do cenário de teste**: a da imagem é mais escura.

## De onde vêm os movimentos

Gestos gravados com atores das bibliotecas Rocketbox (Microsoft, licença MIT) e Overte (Apache 2.0). As licenças estão em `motor3d/base/atores`.
