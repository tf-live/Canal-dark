# Motor 3D do Infinito_X (visual de anime)

Bonequinhos cabeçudos com esqueleto de verdade, movimento de bibliotecas profissionais de animação humana (corpo, mãos e dedos), boca desenhada som por som e física de cabelo, barba e roupa.
Roda só com processador (sem placa de vídeo). O desenho é feito em C (`motor3d.c`), que compila sozinho na primeira vez (precisa de `gcc`).

## Visual

- Visual de anime: traço preto, sombra dura, cor chapada, fundo com pincelada, linhas de foco e de velocidade.
- `filme2.py` já liga o visual de anime sozinho. No `filme_teste.py` antigo, quem liga é a variável `M3D_ANIME=1`.

## Arquivos

| Arquivo | O que faz |
|---|---|
| `motor3d.c`, `motor.py` | Desenha os quadros (malha, sombra, traço, pintura do fundo) |
| `vrm.py`, `chibi.py` | Abre o corpo base e muda a proporção para bonequinho |
| `rosto.py` | Rosto de anime (maxilar, nariz, queixo que desce) e a boca desenhada, com 15 formas de fala |
| `figura.py`, `costura.py`, `elenco.py` | Roupas, cabelos e barbas. Elenco: apresentador, folião, chefe, bispo e mulher da panqueca |
| `captura.py`, `fbx.py` | Lê os movimentos das bibliotecas (corpo e dedos) e passa para o nosso esqueleto |
| `anim.py`, `bvh.py`, `boneco.py` | Movimento: pés plantados, mão fora da barba e do corpo, dedos, física |
| `alinha.py`, `labial.py` | Escuta a narração, acha o momento de cada som e monta a boca (P, B e M sempre fecham os lábios) |
| `cenario.py`, `cenas3d.py` | Cenários: vila inglesa, rua colonial, salão do concílio e escritório |
| `direcao.py`, `camadas.py` | Câmera, atores, filmagem, cartões, rótulos e efeitos de anime |
| `confere.py` | Curadoria automática: tremida, pé escorregando, mão dentro da barba ou do corpo |
| `filme2.py`, `som_teste3.py` | Teste 3, de 44 segundos: movimento real e boca sincronizada (versão atual) |
| `filme_teste.py`, `som_teste.py`, `som_teste_anime.py` | Testes 1 e 2, guardados para comparar |

## Como renderizar o teste

```
python3 filme2.py foto 0 2.6,7.1          # quadros soltos para olhar (plano 0, tempos em segundos)
python3 filme2.py folha 0 0 10 0.4        # folha de conferência de um plano
python3 filme2.py tempos                  # tempos das falas, para o som
python3 filme2.py render 0,1,2,3,4,5,6,7 60
python3 confere.py
python3 som_teste3.py mudo.mp4 final.mp4  # junta voz, música e efeitos
```

## Como usar um movimento novo

`captura.pega('rb:m_gestic_shrug_02')` busca na biblioteca Rocketbox e `captura.pega('ov:talk')` na Overte. Os que já foram usados estão em `base/atores/`. Para usar outros, baixe os repositórios `microsoft/Microsoft-Rocketbox` (pasta `Assets/Animations`) e `overte-org/overte` (pasta `interface/resources/avatar/animations`) e aponte a variável `ATORES_FONTE` para a pasta onde ficaram (`rocketbox/` e `overte/`).

## Regras do canal

- Personagens sempre nossos. Nunca copiar personagem de anime, jogo ou marca.
- Sem armas. Roupa da época da história.
- Todo vídeo passa pela curadoria antes da entrega.

## Bases livres usadas

- `base/vroid/HairSample_Male.vrm` e `Vivi.vrm`: modelos de amostra do VRoid, licença CC0 (está escrita dentro do próprio arquivo), uso comercial liberado. Servem de corpo e de cabelo; rosto, roupas, barbas e acessórios foram refeitos por nós.
- `base/atores/rb_*.npz`: movimentos da biblioteca Microsoft Rocketbox, licença MIT (Copyright 2020 Microsoft). Texto completo em `base/atores/LICENCA-Rocketbox-MIT.md`. Foram convertidos para o nosso esqueleto.
- `base/atores/ov_*.npz`: movimentos do projeto Overte, licença Apache 2.0. Texto completo em `base/atores/LICENCA-Overte-Apache-2.0.txt`. Foram convertidos para o nosso esqueleto.
- `base/movimentos/`: 11 trechos da biblioteca de captura de movimento da Universidade Carnegie Mellon, livre para uso comercial. Texto de crédito que eles sugerem: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
- `base/fala.npz`: modelo que acha os sons da fala, treinado por nós com as nossas próprias narrações.
