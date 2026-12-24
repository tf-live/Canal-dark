# VanGogh: bonecos 3D de vinil com esqueleto de verdade

Motor e elenco do agente VanGogh. Seis personagens no mesmo molde (TiCo, Polly, Vô Nino, Dra. Nara, Mel e Téo), com o mesmo esqueleto: um movimento feito para um serve em todos.
Roda só com processador, sem placa de vídeo, sem internet e sem crédito. O desenho é feito em C (`motor.c`), que compila sozinho na primeira vez (precisa de `gcc`). Também usa `ffmpeg`, `numpy`, `scipy`, `opencv` e `Pillow`.

Depende da pasta `motor3d`, que fica ao lado: os movimentos gravados com atores (`motor3d/base/atores`) e o alinhador da voz (`motor3d/alinha.py`).

## Arquivos

| Arquivo | O que faz |
|---|---|
| `motor.c`, `motor.py` | Desenha os quadros: luz, sombra, material, foco |
| `malha.py` | Cria as formas (sem arquivo de modelo pronto) |
| `esqueleto.py` | Ossos, juntas, limite humano de cada junta, centro de massa |
| `cabeca.py`, `rosto.py`, `cabelo.py` | Cabeça-base, olhos, boca, sobrancelha, barba e cabelos |
| `roupa.py`, `pecas.py` | Roupas, sapatos, óculos e acessórios |
| `boneco.py` | Junta tudo, dobra a pele e a roupa com o osso, física de cabelo, brinco e cordão |
| `personagens.py` | O elenco. Personagem novo entra aqui |
| `anim.py`, `movimento.py` | Gestos gravados, emendas, olhar, mãos, pés no chão, peso e respiração |
| `fala.py` | Boca sincronizada com a narração |
| `direcao.py` | Expressões, câmera, cenário, raio-x dos ossos e filmagem |
| `confere.py` | Laudo do movimento: junta, pé, equilíbrio, tranco, mão no corpo |
| `filme_teste.py`, `som_teste.py` | Vídeo de teste de 41 segundos, com som |

## Como fazer o vídeo de teste

```
python3 filme_teste.py folha          # folha de quadros pequenos, para olhar
python3 filme_teste.py laudo          # números do movimento de cada ator
python3 filme_teste.py filma          # um arquivo por plano, 1080p a 60 quadros
python3 som_teste.py "Teste VanGogh.mp4"
```

Se a máquina cair no meio, rode o `filma` de novo: ele desenha em pedaços de 1 segundo e continua de onde parou.

## Defeito conhecido, ainda sem conserto (24/12/2026)

**Polly de braços cruzados.** A gola larga da jaqueta não acompanha os braços: as mangas atravessam a gola e as pontas dela ficam para fora, quadradas, nos dois ombros. Os braços também cruzam mais alto do que na imagem que o Tiago mandou como modelo. O laudo não acusa, porque mede os ossos e não a roupa.

Até o conserto, não use `Mv.cruza_bracos` com a Polly (é o que acontece no último plano do vídeo de teste) e olhe de perto o ombro dela em qualquer gesto novo.

## De onde vêm os movimentos

Gestos gravados com atores das bibliotecas Rocketbox (Microsoft, licença MIT) e Overte (Apache 2.0). As licenças estão em `motor3d/base/atores`.
