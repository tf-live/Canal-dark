#!/bin/sh
# Traz os sons da mesa (ramo "acervo-som") para vanhalen/acervo. Rode uma vez por sessao, na raiz do repositorio.
set -e
cd "$(dirname "$0")/.."
git fetch -q --depth 1 origin acervo-som
rm -rf vanhalen/acervo && mkdir -p vanhalen/acervo
git archive FETCH_HEAD | tar -x -C vanhalen/acervo
python3 - <<'P'
import json, os
c = json.load(open("vanhalen/acervo/catalogo.json", encoding="utf-8"))
f = ["instrumentos/" + a[3] for L in c["instrumentos"].values() for a in L] + [a["f"] for e in c["efeitos"].values() for a in e["arquivos"]] + [a["f"] for a in c["ambientes"].values()]
falta = [a for a in f if not os.path.exists("vanhalen/acervo/" + a)]
print(f"acervo: {len(c['instrumentos'])} instrumentos, {len(c['efeitos'])} efeitos, {len(c['ambientes'])} ambientes, {len(f)} arquivos, faltando {len(falta)}")
raise SystemExit(1 if falta else 0)
P
