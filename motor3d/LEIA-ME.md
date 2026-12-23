# Motor 3D do Infinito_X (visual de anime)

Bonequinhos cabeçudos com esqueleto de verdade, movimento capturado, boca sincronizada com a voz e física de cabelo, barba e roupa.
Roda só com processador (sem placa de vídeo). O desenho é feito em C (`motor3d.c`), que compila sozinho na primeira vez (precisa de `gcc`).

## Visual

- `M3D_ANIME=1` liga o visual de anime: traço preto, sombra dura, cor chapada, fundo com pincelada, linhas de foco e de velocidade.
- Sem essa variável, sai o visual 3D suave.

## Arquivos

| Arquivo | O que faz |
|---|---|
| `motor3d.c`, `motor.py` | Desenha os quadros (malha, sombra, traço, pintura do fundo) |
| `vrm.py`, `chibi.py` | Abre o corpo base e muda a proporção para bonequinho |
| `figura.py`, `elenco.py` | Rostos, roupas, cabelos e barbas. Elenco: apresentador, folião, chefe, bispo e mulher da panqueca |
| `anim.py`, `bvh.py`, `boneco.py` | Movimento: pés plantados, mão fora da barba e do corpo, dedos, física |
| `labial.py` | Boca no tempo da narração (usa os tempos de letra da ElevenLabs) |
| `cenario.py`, `cenas3d.py` | Cenários: vila inglesa, rua colonial, salão do concílio e escritório |
| `direcao.py`, `camadas.py` | Câmera, atores, filmagem, cartões, rótulos e efeitos de anime |
| `confere.py` | Curadoria automática: tremida, pé escorregando, mão dentro da barba ou do corpo |
| `filme_teste.py`, `som_teste.py`, `som_teste_anime.py` | O teste de 44 segundos com trechos do vídeo do Carnaval |

## Como renderizar o teste

```
M3D_ANIME=1 python3 filme_teste.py folha          # folhas de conferência
M3D_ANIME=1 python3 filme_teste.py render 0,1,2 60 1920
python3 confere.py
```

## Regras do canal

- Personagens sempre nossos. Nunca copiar personagem de anime, jogo ou marca.
- Sem armas. Roupa da época da história.
- Todo vídeo passa pela curadoria antes da entrega.

## Bases livres usadas

- `base/vroid/HairSample_Male.vrm` e `Vivi.vrm`: modelos de amostra do VRoid, licença CC0 (está escrita dentro do próprio arquivo), uso comercial liberado. Servem de corpo e de cabelo; rosto, roupas, barbas e acessórios foram refeitos por nós.
- `base/movimentos/`: 11 trechos da biblioteca de captura de movimento da Universidade Carnegie Mellon, livre para uso comercial. Texto de crédito que eles sugerem: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
