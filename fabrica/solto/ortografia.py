#!/usr/bin/env python3
"""Curadoria de texto: confere a ortografia (pt-BR, Hunspell) de tudo que aparece na tela.
uso: ortografia.py roteiro.json [palavras_permitidas.txt]"""
import json
import re
import sys

from spylls.hunspell import Dictionary

DIC = "/home/claude/assets/dic/dictionaries/dictionaries/pt/index"
PERMITIDAS = {"pra", "pro", "pros", "tá", "tava", "bora", "gävle", "suécia", "thor", "tanngrisnir", "tanngnjóstr",
              "joulupukki", "jörgen", "stig", "gavlén", "volvo", "guinness", "twitter", "johannes", "estocolmo",
              "cleveland", "hacker", "fake", "news", "post", "internet", "ok", "gävlebocken", "gavlebocken", "antichamas"}


def palavras_da_tela(roteiro):
    for i, c in enumerate(roteiro["cenas"]):
        yield i, "fala", c["fala"]
        d = c.get("destaque")
        if isinstance(d, dict):
            yield i, "destaque", d["texto"]
        elif isinstance(d, str):
            yield i, "destaque", d
        if c.get("card"):
            yield i, "card", c["card"]["texto"]


def main():
    roteiro = json.load(open(sys.argv[1], encoding="utf-8"))
    extra = set()
    if len(sys.argv) > 2:
        extra = {l.strip().lower() for l in open(sys.argv[2], encoding="utf-8") if l.strip()}
    d = Dictionary.from_files(DIC)
    problemas = []
    vistos = set()
    for i, onde, texto in palavras_da_tela(roteiro):
        for w in re.findall(r"[A-Za-zÀ-ÿ]+(?:-[A-Za-zÀ-ÿ]+)*", texto):
            wl = w.lower()
            if wl in PERMITIDAS or wl in extra or (wl, i) in vistos:
                continue
            vistos.add((wl, i))
            if not (d.lookup(w) or d.lookup(wl) or d.lookup(w.capitalize())):
                sug = list(d.suggest(wl))[:3]
                problemas.append((i + 1, onde, w, sug))
    for b, onde, w, sug in problemas:
        print(f"bloco {b} ({onde}): '{w}' -> sugestoes: {', '.join(sug) or '-'}")
    print(f"{len(problemas)} palavra(s) pra revisar")


if __name__ == "__main__":
    main()
