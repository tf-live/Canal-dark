# Mesa de som do VanHalen

Todo vídeo novo do canal Dark e do Zé Banana passa por aqui. Os que estavam prontos em 25/12/2026 ficam como estão.

A mesa recebe um **mapa de som** e entrega o áudio pronto para YouTube, Instagram e TikTok, com as pistas separadas. O **laudo** examina e diz LIBERADO ou VOLTA. Sem LIBERADO, o vídeo não sai.

## Passo a passo

```bash
pip install --break-system-packages soundfile          # numpy, scipy e ffmpeg já costumam estar aqui
sh vanhalen/trazer_acervo.sh                            # sons gravados, uns 82 MB, uma vez por sessão
python3 vanhalen/rascunho.py <roteiro> som/<video>.json # mapa com todas as falas no lugar e o tempo de cada cena
# o VanHalen completa o mapa: ambientes, trilha, efeitos e silêncios
python3 vanhalen/mesa.py som/<video>.json saida/<video> video.mp4
python3 vanhalen/laudo.py saida/<video>                 # sai com código 1 se for VOLTA
```

Saem `final.wav`, `voz.wav`, `trilha.wav`, `ambiente.wav`, `efeitos.wav`, `pronto.mp4` (imagem copiada sem mexer, som em AAC 384 kbps, 48 kHz), `mesa.json` e `laudo.md`.
Um vídeo de 11 minutos leva uns 3 minutos de mesa, 1 de laudo e 4 GB de memória. Mexeu em algum programa daqui? Rode `python3 vanhalen/teste.py`.

## O mapa de som

```json
{
  "video": "nome", "canal": "dark", "duracao": 92.4, "semente": 1,
  "vozes": [
    {"quem": "narrador", "arquivo": "narracoes/x/parte_01.mp3", "em": 0.4, "de": 0, "ate": 8.6, "jeito": "narracao"},
    {"quem": "Zé", "arquivo": "clipes/z12.mp4", "em": 8.0, "jeito": "clipe", "lado": -0.05}
  ],
  "ambientes": [{"nome": "floresta", "de": 0, "ate": 12.5, "nivel": 0}],
  "trilha": [{"clima": "misterio", "de": 0, "ate": 17.4, "forca": [0.3, 0.6], "marcos": [9.1], "fecho": "seco"}],
  "efeitos": [{"nome": "porta-bate", "t": 12.48, "nivel": 0, "lado": -0.3, "longe": 0.2}],
  "silencios": [{"de": 17.4, "ate": 19.8}]
}
```

| Campo | Regra |
|---|---|
| `vozes` | `em` é onde entra no vídeo; `de` e `ate`, o pedaço do arquivo. `jeito`: narracao, cena (ganha a sala do ambiente), clipe (vem de vídeo: tira ruído e refaz a sala), telefone, radio, pensamento, alto-falante. `longe` de 0 a 1, `lado` de -1 a 1 |
| `ambientes` | Sempre um ligado: silêncio digital parece vídeo travado. Entra 0,28 s antes do corte (`antecipa`) e se cruza com o próximo |
| `trilha` | `forca` de 0 a 1, ou começo e fim. `marcos`: cortes em que a música tem de virar, o compasso cai neles. `fecho`: segue, seco (corta no instante) ou nota (repouso). `assina`: true na abertura, "fim" no encerramento. Música pronta: `{"arquivo": "x.mp3", "de": 0, "ate": 30}` |
| `efeitos` | `t` é o quadro do contato (o VanGogh manda a tabela). `var` fixa a variação: o mesmo botão tem sempre o mesmo som. `cena: false` para impacto que não pertence ao lugar |
| `silencios` | Tira a trilha e abaixa o lugar. `total: true` apaga tudo, só de propósito |
| `fim` | Segundos em que o som some no fim (0,7). Short que emenda no começo: `0.05` |
| `som_direto` | Barulho do próprio clipe que vale manter: `{"arquivo", "em", "de", "ate", "nivel"}` |

**Climas**: curioso (base do canal), misterio, suspense, tensao, epico, emocao, epoca, espaco, tecnico, samba, comedia, aprontando, correria.
Tudo em ré menor ou fá maior, então um trecho entra no outro sem tropeço.

**Assinaturas**: a do canal Dark tem cinco notas que sobem e param em pergunta; no encerramento, a última nota responde. A do Zé sobe e erra uma nota; no fim, ele conserta.

**Lugares**: quarto, sala, estudio, escritorio, museu, biblioteca, laboratorio, servidor, floresta, mata, nascente, cerrado, caatinga, fazenda, praia, mar, pedras, submarino, rio, chuva, chuva-janela, tempestade, neve, deserto, noite, fogueira, caverna, igreja, palacio, rua, transito, feira, obra, carnaval-rua, estadio, plateia, saguao, evento, bastidor, cabine, espaco, nave.

**Efeitos**: `python3 -c "import json;print(*json.load(open('vanhalen/acervo/catalogo.json'))['efeitos'])"`. Passo é um toque por vez: um para cada pé no chão.

## O que a mesa faz sozinha

- **Voz**: corrige o timbre pelo que falta de verdade em cada pessoa, segura o S, aproxima o volume das frases e deixa todas em -16 LUFS.
- **Espaço**: a trilha fica uns 15 a 18 dB abaixo da fala e cede mais na faixa da voz do que no grave. Sílaba que ficaria escondida ganha proteção só naquele instante.
- **Efeito**: nunca repete a mesma gravação em seguida, ganha a sala do lugar e, se for só grave, um reforço para aparecer no celular.
- **Final**: -14 LUFS, pico real até -1,5 dBTP, 48 kHz estéreo, e continua inteiro em mono.

## O que o laudo barra

Fala cortada, repetida ou fora do lugar; última palavra encostada no fim; voz escondida, no volume normal e no alto-falante do celular; efeito fora do contato; silêncio digital; primeiro segundo mudo; volume e pico errados; som que some em mono; áudio maior ou menor que o vídeo; som proibido; efeito repetido demais.
Ele não sabe se a música é bonita. Isso é ouvido de gente.

## Regras da casa

1. **Proibidos**: `moeda` e `caixa-registradora`. O Tiago reclamou do sininho que repetia no vídeo do Natal.
2. **Grátis primeiro.** Som ou música que gasta crédito só quando o acervo não resolve; de 20 créditos para cima, com o preço dito antes e o sim do Tiago.
3. Som novo entra pelo pedido `vanhalen/pedidos/<nome>.json` e pelo fluxo **Buscar sons**, que deixa os arquivos no ramo `sons`. Depois: `python3 vanhalen/novo_som.py`.
4. A origem e a licença de cada som ficam em `acervo/LICENCAS.md`.
5. O acervo mora no ramo `acervo-som`, com um commit só, para o ramo principal não ficar pesado.
