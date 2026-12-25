# Motor "agua"

Motor próprio (C + Python) que desenha rio cheio, lago, usina, cânion, ponte, chuva e névoa em 3D, sem placa de vídeo. Feito para o vídeo da Itaipu e da cheia do Rio Paraná (25/12/2026). Nasceu do `motor-espaco`.

- `espaco.c` + `espaco.py`: o desenho. Água, terreno, concreto e calha são materiais novos; a sombra fica guardada e a água é pintada em xadrez para ir mais rápido.
- `usina.py`: a Itaipu (barragem, vertedouro com 14 comportas, casa de força, névoa). `canion.py`: cânion, Ponte da Amizade, gente, casas e ilhota.
- `ce.py`: atalhos de cena. `gr.py`: mapas, chuva, corte da barragem, contadores. `fb.py` e `fg.py`: base do filme e gráficos.
- `f1.py` e `f2.py`: as 113 cenas. `filme.py`: `tempos`, `folha`, `foto` e `render`. `desenha.sh N` desenha o que falta (pode rodar em dois processos).
- `mirante.py`: os personagens do VanGogh no mirante. `capa.py` e `capa_boneco.py`: a capa.
- `montar_voz.py`: junta a narração. `som_mapa.py`: escreve `som/itaipu-cheia.json` para a mesa do VanHalen. `junta.py`: junta tudo sem recomprimir. `espia.py`: folha de quadros das cenas prontas.
- Imagens reais: workflow de mídia (`pedidos/midia/itaipu*.json`) e sala de imprensa da Itaipu; a lista com crédito está em `creditos_midia.json`.

## O que a curadoria pegou aqui

1. Contador em cima do rosto do personagem: confira a posição do número com o quadro cheio, não só com a miniatura.
2. Casa "voando" sobre a água: ponha a casa na altura do terreno (`relevo_c`) e com base de concreto.
3. Relógio da cena diferente da fala: a hora na tela tem de ser a mesma da narração, e hora que a fonte não diz não aparece.
4. Legenda em cima de folha branca: escureça o pé da imagem.
5. Névoa estourada com sol baixo: `ac=dict(ksol=1., kceu=.9, ks=.62)`.
