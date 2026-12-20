# Curadoria — vale para TODO vídeo, antes de entregar

1. **Texto**: `ortografia.py` sem erro no roteiro, legendas, destaques, títulos, descrições e thumbs.
2. **Fatos**: tudo conferido em fonte (datas, idades, números). Na dúvida, sai do roteiro.
3. **Imagens**: uma por uma (lugar certo, sem marca/logo, licença livre, crédito na tela e na descrição).
   Thumb: só foto domínio público, CC0 ou CC BY; nada importante no canto de baixo à direita (o YouTube põe a duração ali).
4. **Voz**: transcrição (whisper, feita na fábrica) comparada com o roteiro; nenhuma marcação lida em voz alta.
5. **Sincronia** das legendas com a voz conferida.
6. **Áudio dos Shorts nunca trunca, repete nem "volta"**:
   - padrão: o Short tem roteiro e narração próprios (`roteiros/<video>-short-N.json`), sem emenda nenhuma;
   - se reaproveitar a narração do longo: só com `cortar_short.py` (blocos seguidos viram um trecho só,
     corte só em pausa real da voz, sem sobreposição, com fade) e `conferir_cortes.py` tem de dizer TUDO CERTO.
7. **Tema**: evitar assunto que foi muito publicado recentemente.
8. **Áudio até o fim**: o render confere sozinho e para com erro se o áudio acabar antes do vídeo ou se a
   última fala não estiver audível (a mixagem não usa mais loudnorm no meio: ele cortava os 3 s finais).
9. **Frames**: conferir quadros do vídeo inteiro (nada cortado, sobreposto ou com palavra solta na legenda).
