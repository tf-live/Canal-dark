#!/usr/bin/env python3
"""Exporta as legendas (os mesmos pedacos que aparecem no video) em .srt e os capitulos em JSON.
uso: legendas_srt_ano.py roteiro.json tempos.json saida.srt capitulos.json"""
import json
import sys

import render_ano as RA


def hms(t, sep=","):
    t = max(0.0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d}{sep}{int(round((s - int(s)) * 1000)):03d}"


def main():
    rot = json.load(open(sys.argv[1], encoding="utf-8"))
    tempos = json.load(open(sys.argv[2], encoding="utf-8"))
    m = RA.Motor(rot, tempos)
    linhas = []
    for n, lg in enumerate(m.legendas, 1):
        txt = " ".join(lg["palavras"])
        linhas += [str(n), f"{hms(lg['ini'])} --> {hms(lg['fim'])}", txt, ""]
    open(sys.argv[3], "w", encoding="utf-8").write("\n".join(linhas))
    caps = [{"t": 0.0, "titulo": "O ano que teve 445 dias"}]
    for c in m.capitulos:
        caps.append({"t": round(c["t"], 2), "titulo": c["titulo"]})
    json.dump(caps, open(sys.argv[4], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for c in caps:
        mm, ss = divmod(int(c["t"]), 60)
        print(f"{mm:02d}:{ss:02d} {c['titulo']}")
    print(len(m.legendas), "legendas")


if __name__ == "__main__":
    main()
