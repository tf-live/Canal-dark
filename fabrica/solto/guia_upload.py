#!/usr/bin/env python3
"""Monta o 'Como subir' de um video (longo + Shorts) a partir de um JSON com titulos e arquivos.
uso: guia_upload.py guia.json saida.txt"""
import json
import sys

g = json.load(open(sys.argv[1], encoding="utf-8"))
L = [f"COMO SUBIR — {g['nome']}", "=" * (12 + len(g['nome'])), "", "ORDEM SUGERIDA"]
L += [f"{i}) {x}" for i, x in enumerate(g["ordem"], 1)]
L += ["", "EM TODOS OS VÍDEOS"] + [f"• {x}" for x in g["todos"]]
for v in g["videos"]:
    L += ["", "-" * 60, f"{v['rotulo']}  (arquivo: {v['arquivo']})", "-" * 60]
    if len(v["titulos"]) > 1:
        L.append("TÍTULO (escolha 1):")
        L += [f"• {t}" + ("   ← recomendado" if i == 0 else "") for i, t in enumerate(v["titulos"])]
    else:
        L.append(f"TÍTULO: {v['titulos'][0]}")
    if v.get("thumbnail"):
        L += ["", f"THUMBNAIL: {v['thumbnail']}"]
    if v.get("tags"):
        L += ["", "TAGS: " + ", ".join(v["tags"])]
    L += ["", "DESCRIÇÃO (copie tudo abaixo):", "", open(v["descricao"], encoding="utf-8").read().strip()]
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(L) + "\n")
print(sys.argv[2])
