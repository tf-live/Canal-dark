# Vídeo 3: A história real do Natal (documentário, ~29 min)

Publicação planejada: 24/12/2026. Estilo "livro ilustrado" (não é mais boneco palito), várias vozes.

## Como foi feito
1. `gerar_natal.py` escreve o roteiro (`roteiros/natal-jesus.json`): 156 blocos, com a voz de cada bloco
   (`vozes_por_bloco`) e o elenco (`elenco`: papel → voice_id da ElevenLabs).
2. A fábrica (GitHub Actions, `scripts/gerar_narracoes.py`) gera uma parte por trecho de mesma voz e
   reaproveita as partes que não mudaram (só a fala alterada gasta crédito).
3. `motor/montar_audio_natal.py` junta as partes com pausas (troca de voz, capítulo, respiro) e grava
   `voz.wav` + `tempos.json`. `motor/refazer_voz_natal.py` refaz a voz com cortes nos pontos de silêncio,
   sem mudar nenhum tempo (nunca corta começo nem fim de palavra).
4. `cenas_natal.py` diz qual cena aparece em cada bloco (cenários e personagens em `motor/natal.py` e
   `motor/natal_cenarios.py`).
5. `motor/trilha_natal.py` gera a trilha original (Noite Feliz é domínio público) e os efeitos, já com a
   música abaixando quando alguém fala.
6. `motor/render_natal.py` renderiza (2 processos: `--grupo 0/2` e `--grupo 1/2`), depois `--juntar`.
7. `motor/curadoria_natal.py` confere o MP4 final (durações, quadros pretos, folhas de contato, fim do áudio).

## Elenco
Will (narrador), Keren (Maria), Victor Power (anjo Gabriel), Ester (Isabel), Moutella (Zacarias),
Begonsi (Simeão), Adriano (Herodes), Lax e David (pastores), Fabio Oliveira (mago), Diego (arauto/escribas).
José não tem falas: a Bíblia não registra nenhuma palavra dele.
