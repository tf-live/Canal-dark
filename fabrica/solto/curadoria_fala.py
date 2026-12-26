#!/usr/bin/env python3
"""Curadoria da fala: compara a transcricao da narracao com o texto que foi pra voz.
Aponta palavras trocadas/engolidas, marcacoes de emocao lidas em voz alta e trechos de baixa confianca.
uso: curadoria_fala.py pasta_narracao"""
import difflib
import glob
import json
import os
import re
import sys
import unicodedata

TAGS = {"sarcastic", "laughs", "laugh", "excited", "curious", "cheerful", "mischievously", "deadpan", "whispers",
        "sighs", "sarcástico", "risos", "nervous", "sad", "whisper"}
NUM = {"0": "zero", "1": "um", "2": "dois", "3": "tres", "7": "sete", "13": "treze", "18": "dezoito", "24": "vinte e quatro",
       "29": "vinte e nove", "30": "trinta", "50": "cinquenta", "51": "cinquenta e um", "60": "sessenta", "100": "cem",
       "109": "cento e nove"}


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)


def palavras(txt):
    txt = re.sub(r"\[[^\]]*\]", " ", txt)
    out = []
    for w in txt.split():
        n = norm(w)
        if not n:
            continue
        if n in NUM:
            out += NUM[n].split()
        elif re.fullmatch(r"\d{4}", n) or re.fullmatch(r"\d+h\d+", n):
            out.append(f"<{n}>")  # anos e horas: whisper escreve de varios jeitos; confere a parte
        else:
            out.append(n)
    return out


def main():
    pasta = sys.argv[1]
    total_dif = 0
    for meta_p in sorted(glob.glob(os.path.join(pasta, "parte_*.json"))):
        if meta_p.endswith(".transcricao.json"):
            continue
        tr_p = meta_p[:-5] + ".transcricao.json"
        if not os.path.exists(tr_p):
            print(f"{os.path.basename(meta_p)}: sem transcricao")
            continue
        meta = json.load(open(meta_p, encoding="utf-8"))
        tr = json.load(open(tr_p, encoding="utf-8"))
        esperado = palavras(meta["texto"])
        ouvido_w = [w for s in tr["segmentos"] for w in s["palavras"]]
        ouvido = []
        for w in ouvido_w:
            n = norm(w["w"])
            if n:
                ouvido.append(n)
        lidas_tags = [w for w in ouvido if w in TAGS]
        sm = difflib.SequenceMatcher(a=esperado, b=ouvido, autojunk=False)
        difs = []
        for op, a0, a1, b0, b1 in sm.get_opcodes():
            if op == "equal":
                continue
            ea, ob = " ".join(esperado[a0:a1]), " ".join(ouvido[b0:b1])
            if all(x.startswith("<") for x in esperado[a0:a1]) and b1 - b0 <= 7:
                continue  # ano/hora escrito por extenso
            difs.append((op, ea, ob))
        baixas = [f"{w['w']}({w['p']})" for w in ouvido_w if w.get("p", 1) < 0.35]
        sim = sm.ratio()
        print(f"\n== {os.path.basename(meta_p)}: semelhanca {sim:.1%}, {len(difs)} diferencas, tags lidas: {lidas_tags or 'nenhuma'}")
        for op, ea, ob in difs:
            print(f"   [{op}] roteiro: '{ea}'  |  ouvido: '{ob}'")
        if baixas:
            print(f"   baixa confianca: {', '.join(baixas[:25])}")
        total_dif += len(difs)
    print(f"\nTotal de diferencas: {total_dif}")


if __name__ == "__main__":
    main()
