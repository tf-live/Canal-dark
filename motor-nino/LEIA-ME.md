# Motor do vídeo do El Niño (dezembro de 2026)

Mesma família do `motor-jan3d`: cada plano é uma função, o tempo vem das palavras da narração,
a legenda é queimada e os personagens 3D entram como clipes prontos.

## Como rodar (depois de `sh fabrica/prepara.sh`)

```bash
cd /home/claude/factory/nino
python3 filme.py tempos                       # confere que os planos se encaixam, sem buraco
python3 folhas.py /home/claude/work/nino/prova/fl 1   # folhas de prova do filme inteiro
python3 ver.py saida.jpg plano:tempo ...      # quadros grandes de planos escolhidos
python3 toon_n.py laudo tudo                  # o VanGogh examina o movimento dos personagens
python3 toon_n.py filma n00,n02,...           # desenha as cenas de personagem (2 processos no máximo)
python3 filme.py render                       # desenha o filme (pode rodar 2 processos juntos)
python3 junta.py                              # junta tudo num MP4 mudo
python3 som_n.py                              # escreve o mapa de som
python3 capa_n.py recorte && python3 capa_n.py monta a   # a capa
```

Depois, na raiz do repositório: `vanhalen/mesa.py` e `vanhalen/laudo.py` (tem de dar LIBERADO).

## Os arquivos

| Arquivo | O que faz |
|---|---|
| `video.py` | diz qual é o vídeo, o roteiro e as pastas |
| `fb.py` | tempos: `t0(b)`, `t1(b)`, `p(bloco, palavra, n)` (a hora em que a palavra é dita), `plano`, `Q` |
| `fg, gr, gj, gk` | letreiros, contadores, mapas, fotos, carimbos, cortinas (vêm do jan3d) |
| `gn.py` | o que nasceu neste vídeo: mapa do Pacífico (`BasePac`), gangorra, prato de sopa, corte do oceano, termômetro, boias, camada de temperatura (`Tinge`), dado viciado, celular com SMS, máquina fotográfica antiga |
| `f_n.py` | os 109 planos do filme, na ordem |
| `tt_n.py`, `toon_n.py` | as 10 cenas com TiCo, Polly, Vô Nino, Dra. Nara e Téo |
| `som_n.py` | gera o mapa de som (ambientes, trilha, efeitos, silêncios) |
| `capa_n.py` | a capa: 1877 de um lado, o Pacífico de 2026 do outro |
| `roteiro_nino.py` | gera o roteiro JSON e roda as provas (fôlego, linguajar de IA, cópia) |
| `fatos.md` | cada afirmação do roteiro e a fonte dela |

## O que aprendemos aqui

1. `p(bloco, palavra)` procura primeiro no texto da legenda e depois no texto falado: assim `p(25, 'CPI')` acha mesmo que a voz diga "ce pe i".
2. Mapa do Pacífico: a janela não pode ser mais larga que a imagem, senão a borda vira risco. `MUN` até 236° e `PAC` até 196°.
3. Nada de piscar rápido em vermelho (fotossensibilidade): pulso lento de 1,4 Hz.
4. Efeito que toca muitas vezes por minuto irrita, e o laudo do VanHalen reprova: varie o som ou tire.
5. Foto que não é do fato (a rua de Fortaleza em 1892 não é o cemitério de 1878) entra borrada, como fundo, nunca como prova.
6. Capa: só foto de domínio público, CC0 ou CC BY. CC BY-SA não serve.
