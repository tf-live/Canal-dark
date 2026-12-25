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
- **Topete do TiCo, refeito inteiro** (era liso, com riscos finos e contorno de capacete; o Doutor Bugiganga travou). Agora:
  - sete mechas grossas riscadas na imagem, em degrau (`telha`), cada uma acabando numa **língua de ponta redonda que sai do contorno** num lugar diferente (`propria`, `solto`, `meia`);
  - atrás delas, oito mechas que a imagem de frente não mostra (a de contorno rodada para trás, `roda_x`), para o topete ter volume de lado e de cima;
  - **a capa acompanha a folha por baixo** (`vol_da_folha`): sem isso o topete alto ficava oco e de lado virava barbatana;
  - a nuca e os lados são **uma folha só**, penteada para trás (`escorre`), que nasce por baixo do topete e fecha a risca. Eram mechas avulsas: de trás pareciam telhas, com a capa lisa aparecendo entre elas;
  - perto do contorno a profundidade do ponto vem **dada à mão** (`(x, y, None, z)`): ali um ponto de imagem a mais muda a profundidade em centímetros e a mecha saía em zigue-zague. O ponto mais alto do topete fica em cima da testa, não no meio da cabeça.
  - cada mecha tem as **próprias colunas de malha**: entre uma e a vizinha só existe ligação (o degrau) enquanto estão coladas. Quando sobrava metade dos triângulos de ligação depois de elas se separarem, aparecia um leque riscado no vão, como um pente. O lado de baixo só é desenhado onde a mecha solta e tem espessura.
- **Cor da pele**: a curva de cor desbotava a pele no claro. Agora a cor forte continua forte (`r_viva` em `motor.c`) e o tom da pele dos seis foi acertado pelos pontos medidos nas imagens.
- **Pescoço**: fica na sombra embaixo do queixo (no TiCo, `cor_pescoco` acertado pelo ponto medido na imagem).
- **Barba e sobrancelha do TiCo**: a barba é em anel (bigode, cavanhaque e faixa do queixo), com a bochecha limpa e rosada, pela tabela `LIM_BARBA['curta']` medida na imagem; o Téo continua com a cheia (`tipo='cheia'`). A sobrancelha é quase reta, com a ponta de dentro alta e grossa.
- **Brincos da Polly**: argolas mais finas e de ouro claro (`ouro_claro`).

A comparação se faz com `semelhanca.py` (lado a lado, contorno por cima da imagem, cor nos mesmos pontos). Ela procura as duas imagens em `referencia/tico.png` e `referencia/polly.png`. **As imagens ainda não estão no repositório**: se faltarem, peça ao Tiago.

**Regra**: rosto, cabelo e cor só se aprovam com a imagem do Tiago ao lado e o contorno por cima. Olhar só o boneco engana.

## Óculos do TiCo (25/12/2026)

O Tiago mandou trocar os óculos pretos das imagens: o TiCo agora usa um modelo próprio, de acetato verde-oliva fumê, aro grosso e redondo, com uma plaquinha dourada em cada haste onde se lê TF e o símbolo do canal Infinito_X (`Rp.oculos(..., mat='acetato', placa=True)` em `personagens.py`). É desenho próprio, não cópia de óculos de marca. Nos óculos, portanto, **não** vale comparar com a imagem de referência. O preto antigo continua disponível: `Rp.oculos(c, grossa=1.16)`.

Acabamento pedido pelo Doutor Bugiganga:

- **Peça transparente não vira mancha**: aro, ponte e charneira entram um no outro, e o acetato mostrava a emenda escura. Agora, em cada camada transparente, só aparece a peça que está mais perto (`motor.c`, passada das camadas).
- **Apoio e sombra**: plaquetas do aro até a pele, dos dois lados do nariz; a pele escurece de leve onde o acetato encosta (`boneco.py`) e a armação agora faz sombra macia no rosto (`projeta=1`).
- **Haste**: sobe, apoia em cima da orelha e desce por trás dela, com a ponta arredondada. Antes acabava espetada na frente da orelha.
- **Plaquinha**: o infinito ganhou contorno escuro mais grosso, para ler de longe (`faz_placa.py`).

## O que ainda falta para ficar igual às imagens do Tiago

- **TiCo**: no topete da imagem os gomos são mais gordos e mais foscos (massinha), têm larguras diferentes e no meio sobem mais em pé (uns 47 graus, contra uns 23 no boneco); os três gomos do alto, do lado da ponta, são maiores. Na têmpora, de frente, ainda aparece uma faixa castanha lisa junto do rosto, onde a imagem tem grisalho. O cavanhaque da imagem é uma linha fina em arco; o meu tem canto vivo e barra mais grossa. A jaqueta dele é mais gorda que a minha e a estampa dela é mais discreta. De lado, o olho de longe passa do contorno do rosto.
- **Polly**: os fios soltos do coque (mais finos e mais bagunçados na imagem), o nariz mais marcado e o brilho do couro da jaqueta.
- **Braços cruzados dos dois**: na imagem os antebraços ficam deitados, com uma mão escondida e a outra pousada no braço; os meus fazem um X com as duas mãos à mostra.
- **Parede do cenário de teste**: a da imagem é mais escura.

## De onde vêm os movimentos

Gestos gravados com atores das bibliotecas Rocketbox (Microsoft, licença MIT) e Overte (Apache 2.0). As licenças estão em `motor3d/base/atores`.
