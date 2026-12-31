# Publicar no YouTube pelo vidIQ (ponte pelo GitHub)

O canal **Infinito_X** (@oinfinito_x, `UCYn-JdW1C4QGpsS0UwY4u8g`) está ligado ao vidIQ (conta vmixtiago@gmail.com) e pode publicar.
O espaço de trabalho do Claude não alcança o armazenamento do vidIQ, e releases do GitHub não podem ser criados por essa sessão.
Por isso o arquivo passa pelo **ramo `envios`** e pelo workflow **"Enviar video ao vidIQ"** (`.github/workflows/enviar_vidiq.yml`), que roda no GitHub (com internet) e transfere para o vidIQ.
Testado em 22/12/2026: vídeo e thumbnail chegaram na biblioteca do vidIQ.
**O repositório é público desde 30/12/2026**: o ramo só tem arquivo durante o envio, e o `enviar_vidiq.py` o esvazia no fim. Se aparecer "AVISO: o ramo envios continua com os arquivos", rode o envio de novo ou esvazie o ramo à mão, para o vídeo não ficar exposto antes da estreia.

## Passo a passo (cada vídeo)

1. **Curadoria completa** antes de tudo (regra do canal), com o **laudo de som LIBERADO** em cima do MP4 final:
   `python3 vanhalen/laudo.py saida/<video> <arquivo.mp4>`. Sem ele, o `enviar_vidiq.py` recusa o vídeo.
2. **Vídeo → vidIQ**
   - `vidiq_video_upload` com `localFile = {path: "/tmp/envio/<nome>.mp4", sizeBytes: <bytes exatos>, contentType: "video/mp4"}`.
   - Salvar o `command` devolvido EXATAMENTE (decodificar o JSON) num arquivo, por exemplo `comando.sh`. Vale 1 hora.
   - `python3 motor/enviar_vidiq.py --video <arquivo.mp4> --cmd comando.sh --laudo saida/<video>/laudo.json`
     (vídeo que já estava pronto em 25/12/2026: `--pronto-antes "<nome>"` no lugar do laudo)
   - `vidiq_video_upload` com o `uploadId` até `status: "ready"`.
   - Nome do arquivo sem espaço (ex.: `ano-445-dias.mp4`). Arquivo até 4000 MB (vai em partes de 90 MB).
3. **Thumbnail → vidIQ** (JPEG até 2 MB)
   - `vidiq_upload_image` sem `image` → `uploadUrl` + `transferId` (vale 10 min, uso único).
   - `python3 motor/enviar_vidiq.py --thumb thumb.jpg --img-url "<uploadUrl>"`
   - `vidiq_upload_image` com o `transferId` → `imageId`.
   - Dá pra mandar vídeo e thumbnail no mesmo comando (`--video --cmd --thumb --img-url`). `--seco` só prepara e confere, sem enviar.
4. **Rascunho do post**: `vidiq_social_post_draft_create` com destino YOUTUBE, `platformAccountId: UCYn-JdW1C4QGpsS0UwY4u8g`, mídia `[{type: video, id: uploadId}]`, `title` (até 100 caracteres), `text` (descrição com capítulos), `tags` (até 30 e 500 caracteres no total), `categoryId: 27` (Educação), `containsSyntheticMedia: true` (vozes de IA), `thumbnailImageId`, `privacyStatus: "public"` + `publishAt` com fuso (agendado). O rascunho não publica.
5. **Mostrar ao Tiago a versão exata** (título, descrição, tags, thumbnail, aviso de IA, data e hora) e **só publicar depois do "sim" dele**: `vidiq_social_post_publish` com `postId`, `revision` e `publicationIds`.
6. Conferir com `vidiq_social_post_status` e mandar o link.

## O que fica com o Tiago

- Uma vez só: no YouTube Studio, Configurações > Canal > Configurações avançadas > "não destinado a crianças" (o vidIQ não tem essa opção).
- Legenda .srt: o envio pelo vidIQ não inclui. Se quiser, ele sobe no Studio.
- Thumbnail personalizada só entra com o canal verificado no YouTube.

## Vídeo relacionado nos Shorts (só pelo YouTube Studio)

O vidIQ e a API do YouTube não têm esse campo. O Tiago pediu (25/12/2026) que esse passo seja feito por aqui, sem sobrar para ele.

1. Depois de publicar ou programar o Short, abrir `https://studio.youtube.com/video/<ID>/edit` no navegador na nuvem. Funciona com o Short ainda programado.
2. Se pedir login do Google, usar o cartão de login do navegador (ele digita, ninguém vê a senha). Conta do canal Infinito_X.
3. Clicar em **Vídeo relacionado**, escolher o vídeo longo da mesma história (precisa estar público) e **Salvar**.
   - **Short sem este passo não está pronto.** É tarefa do Claude, nunca do Tiago (ordem de 25/12, cobrada em 31/12/2026). Antes de dizer "publicado", abrir `https://www.youtube.com/shorts/<ID>` e ver o botão do vídeo longo embaixo do título (não precisa de login). Anotar `relacionado_conferido` na agenda.
   - A conta é a do canal, não a pessoal: a pessoal entra, mas não tem o Infinito_X.
4. Não mexer em mais nada. O Studio na nuvem mostra as datas em UTC: 21h de Brasília aparece como o dia seguinte.
