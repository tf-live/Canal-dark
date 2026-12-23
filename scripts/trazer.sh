#!/usr/bin/env bash
# Traz o que a fábrica já produziu (ramo ze-saida). Se a consulta falhar, para tudo:
# seguir sem os arquivos antigos faria pagar de novo e apagar o que já existe.
set -euo pipefail
mkdir -p saida
cod=0
git ls-remote --exit-code --heads origin ze-saida >/dev/null || cod=$?
if [ "$cod" = 0 ]; then
  git fetch -q --depth 1 origin ze-saida
  git archive FETCH_HEAD | tar -x -C saida
  echo "Produção anterior: $(find saida -type f | wc -l) arquivos."
elif [ "$cod" = 2 ]; then
  echo "Primeira produção: ainda não há nada guardado."
else
  echo "Não consegui consultar a produção anterior (erro $cod)." >&2
  exit 1
fi
