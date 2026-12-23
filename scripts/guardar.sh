#!/usr/bin/env bash
# Guarda a produção no ramo ze-saida, sempre com um único registro, para o repositório não inchar.
set -euo pipefail
cd saida
rm -rf .git
git init -q -b ze-saida
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add -A
if git diff --cached --quiet 2>/dev/null; then echo "Nada para guardar."; exit 0; fi
git commit -q -m "Produção do Zé Banana"
git push -q --force "$ZE_REMOTO" ze-saida
echo "Guardado: $(git ls-files | wc -l) arquivos."
