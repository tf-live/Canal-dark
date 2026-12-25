"""Traz para o repositorio os efeitos e ambientes escolhidos na biblioteca de sons do vidIQ (busca gratis, sem gastar credito).
O espaco de trabalho do Claude nao alcanca o vidIQ; este programa roda no GitHub Actions, que alcanca.

Uso: python scripts/sons.py vanhalen/pedidos/<pedido>.json saida/
Pedido: {"base": "https://mcp.vidiq.com/mcp/downloads/sounds/", "sons": {"nome-do-som": "codigo do link", ...}}
Os links do vidIQ valem poucas horas. O relatorio diz o que veio e o que falhou."""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

SITES = {"mcp.vidiq.com", "assets.vidiq.com"}


def baixar(url, tent=4):
    erro = None
    for n in range(tent):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "CanalDarkFabrica/1.0"}), timeout=120) as r:
                return r.read()
        except Exception as e:
            erro = e
            time.sleep(2 * (n + 1))
    raise erro


def main(pedido, saida):
    p = json.load(open(pedido, encoding="utf-8"))
    base = p.get("base", "")
    os.makedirs(saida, exist_ok=True)
    rel = {"ok": [], "falhou": {}}
    for nome, cod in p["sons"].items():
        if not re.fullmatch(r"[a-z0-9-]{2,60}", nome):
            rel["falhou"][nome] = "nome invalido"
            continue
        url = cod if cod.startswith("https://") else base + cod
        u = urllib.parse.urlparse(url)
        if u.scheme != "https" or u.hostname not in SITES:
            rel["falhou"][nome] = "endereco fora da lista"
            continue
        try:
            d = baixar(url)
            ext = "wav" if d[:4] == b"RIFF" else "mp3" if d[:3] == b"ID3" or d[:2] in (b"\xff\xfb", b"\xff\xf3") else None
            if not ext:
                raise RuntimeError("nao e audio: " + repr(d[:40]))
            open(os.path.join(saida, f"{nome}.{ext}"), "wb").write(d)
            rel["ok"].append(nome)
        except Exception as e:
            rel["falhou"][nome] = str(e)[:200]
    json.dump(rel, open(os.path.join(saida, "relatorio.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(rel["ok"]), "sons;", "falhas:", rel["falhou"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
