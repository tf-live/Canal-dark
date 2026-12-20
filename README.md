# Canal dark: fábrica de vídeos

O Claude escreve os roteiros aqui, o GitHub gera a narração no ElevenLabs sozinho, e o Claude monta o vídeo final (legendas, animações e efeitos) e te entrega pronto pra subir.

## Configuração (uma vez só)

1. No ElevenLabs, crie uma chave de API.
2. Aqui no GitHub, vá em **Settings → Secrets and variables → Actions → New repository secret**:
   - **Name:** `ELEVENLABS_API_KEY`
   - **Secret:** cole a chave
3. Clique em **Add secret**.

A chave fica guardada só nos Secrets do repositório. Ela não aparece no código, nos arquivos nem no chat.

## Pastas

| Pasta | O que tem |
|---|---|
| `roteiros/` | Os roteiros dos vídeos |
| `narracoes/` | As narrações geradas (MP3 + tempo de cada palavra) |
| `amostras/` | Amostras de vozes pra escolher |
| `motor/` | O programa que monta os vídeos |
| `config.json` | Voz e modelo escolhidos |

## Créditos dos recursos

- Ilustrações: [Fluent Emoji](https://github.com/microsoft/fluentui-emoji), da Microsoft (licença MIT).
- Fontes: Montserrat, Anton e Archivo Black, do Google Fonts (licença OFL).
- Efeitos sonoros: gerados pelo próprio motor (`motor/sfx.py`).
