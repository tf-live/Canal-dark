#!/usr/bin/env python3
"""Monta a descricao do YouTube: texto, capitulos (pelos tempos reais), fontes e creditos das imagens usadas.
uso: descricao.py roteiro.json tempos.json mapa_fotos.json creditos.json fontes.txt saida.txt"""
import json
import re
import sys

CAPITULOS = {"gancho": "O bode mais azarado do mundo", "origem": "Por que um bode de Natal?",
             "1966": "1966: o primeiro bode (e o primeiro fogo)", "guerra": "A guerra pra proteger o bode",
             "2012": "O post mais azarado da internet", "hall": "Hall da fama dos ataques",
             "crime": "É crime... e tem aposta", "inimigos": "Os inimigos que ninguém esperava",
             "2026": "O bode de 2026", "final": "E esse ano?"}

LICENCAS = {"CC BY 2.0": "https://creativecommons.org/licenses/by/2.0/",
            "CC BY 3.0": "https://creativecommons.org/licenses/by/3.0/",
            "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/",
            "CC BY-SA 2.0": "https://creativecommons.org/licenses/by-sa/2.0/",
            "CC BY-SA 2.5": "https://creativecommons.org/licenses/by-sa/2.5/",
            "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/",
            "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/"}


def limpar_autor(a):
    """Tira restos de marcacao do Commons: 'The original uploader was X at English Wikipedia .' -> 'X (Wikipedia em inglês)'."""
    a = (a or "").strip()
    a = re.sub(r"^The original uploader was\s+", "", a)
    a = re.sub(r"\s+at English Wikipedia\s*\.?$", " (Wikipedia em inglês)", a)
    a = re.sub(r"\(\s*[a-z]{2}:(?:Användare|User|Usuário):([^)]+?)\s*\)", r"(\1)", a)
    a = re.sub(r"\(\s+", "(", a)
    a = re.sub(r"\s+\)", ")", a)
    a = re.sub(r"\s+([.,])", r"\1", a).strip(" .")
    return a


def mmss(t):
    t = int(t)
    return f"{t // 60:02d}:{t % 60:02d}"


def main():
    rot_p, tem_p, mapa_p, cred_p, fontes_p, saida = sys.argv[1:7]
    roteiro = json.load(open(rot_p, encoding="utf-8"))
    pal = json.load(open(tem_p, encoding="utf-8"))["palavras"]
    mapa = json.load(open(mapa_p, encoding="utf-8"))
    cred = {c["arquivo"]: c for c in json.load(open(cred_p, encoding="utf-8"))}
    caps = []
    for i, c in enumerate(roteiro["cenas"]):
        if c.get("secao") in CAPITULOS:
            ps = [p for p in pal if p["cena"] == i]
            t = 0 if not caps else max(0, ps[0]["ini"] - 0.3)
            caps.append(f"{mmss(t)} {CAPITULOS[c['secao']]}")
    usadas = []
    for c in roteiro["cenas"]:
        for f in c["fotos"]:
            arq = mapa.get(f["f"], f["f"])
            if arq not in usadas:
                usadas.append(arq)
    linhas, lics = [], set()
    for arq in usadas:
        c = cred.get(arq)
        if not c:
            continue
        lic = c["licenca"].replace(" (adaptado)", "")
        extra = " — adaptado (marcador e nomes)" if "adaptado" in c["licenca"] else ""
        titulo = c["titulo"].replace("File:", "").rsplit(".", 1)[0]
        autor = limpar_autor(c["autor"]) or "autor desconhecido"
        linha = f"• \"{titulo}\" — {autor} — {lic}{extra}"
        if linha in linhas:  # mesma foto usada em mais de uma cena
            continue
        linhas.append(linha)
        if lic in LICENCAS:
            lics.add(lic)
    texto = []
    texto.append(open(fontes_p, encoding="utf-8").read().strip())
    if len(caps) >= 3:
        texto.append("\n⏱️ CAPÍTULOS\n" + "\n".join(caps))
    texto.append("\n📸 IMAGENS (Wikimedia Commons)\n" + "\n".join(linhas))
    texto.append("\nLicenças: " + " | ".join(f"{l}: {LICENCAS[l]}" for l in sorted(lics)))
    texto.append("Ilustrações: Fluent Emoji, da Microsoft (licença MIT). Trilha e efeitos sonoros: originais do canal.")
    out = "\n".join(texto)
    open(saida, "w", encoding="utf-8").write(out)
    print(f"{len(out)} caracteres, {len(caps)} capitulos, {len(linhas)} imagens creditadas")


if __name__ == "__main__":
    main()
