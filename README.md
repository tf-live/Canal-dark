# Fábrica do Zé Banana

O Claude escreve o pedido aqui, o GitHub gera as imagens e os clipes na porta oficial do Google, a voz de cada personagem sai sempre igual, e o Claude monta o Reel com a legenda do canal.

## Configuração (uma vez só)

1. Em [aistudio.google.com](https://aistudio.google.com), crie uma chave do Gemini e coloque o saldo mínimo.
2. Neste repositório, em **Settings → Secrets and variables → Actions → New repository secret**:
   - **Name:** `GEMINI_API_KEY`
   - **Secret:** cole a chave

## Travas de gasto

- Todo pedido tem um teto em dólar. Se a conta passar do teto, nada é gerado.
- O mês inteiro também tem teto (`teto_mensal_usd`, no `config.json`).
- O que já ficou pronto não é gerado nem pago de novo.

## Pastas

| Pasta | O que tem |
|---|---|
| `pedidos/` | O pedido da vez: imagens, clipes, falas e teto de gasto |
| `referencias/` | As imagens oficiais do Zé e do elenco |
| `scripts/` | Os programas da fábrica |
| ramo `ze-saida` | O que já foi produzido e a planilha de gastos |
