# Curadoria — vale para TODO vídeo, antes de entregar

1. **Texto**: `ortografia.py` sem erro no roteiro, legendas, destaques, títulos, descrições e thumbs.
2. **Fatos**: tudo conferido em fonte (datas, idades, números). Na dúvida, sai do roteiro.
3. **Imagens**: uma por uma (lugar certo, sem marca/logo, licença livre ou de imprensa, crédito só na descrição).
   **Tela limpa, sempre** (regra do Tiago, 25/12/2026): nada de crédito, fonte, "imagem real" ou "animação" escrito no vídeo,
   a não ser que ele peça.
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
10. **Animação (bonecos palito)**: nenhum bloco começa com tela vazia esperando a palavra-chave (algo já
    aparece no começo); nada cortado na borda (no vertical cabem só ~675 px do mundo na largura); balões,
    rótulos e ícones sem cobrir rosto, legenda ou um ao outro; folhas de contato do MP4 final conferidas.
11. **Anos na tela**: o selo de ano fica o bloco inteiro; se o bloco fala de mais de um ano (ou de algo que
    se repete até hoje), usar o ano como texto na cena, só no trecho certo.
12. **Som pela mesa do VanHalen** (`vanhalen/LEIA-ME.md`), em todo vídeo feito a partir de 25/12/2026, longo ou curto,
    do canal Dark e do Zé Banana: narração, ambiente, trilha, efeitos e final saem da mesa, e o laudo tem de dizer **LIBERADO**
    em cima do MP4 que vai ser enviado. Vídeo que já estava pronto nessa data não muda. O áudio não precisa do sim do Tiago;
    publicar continua precisando.
