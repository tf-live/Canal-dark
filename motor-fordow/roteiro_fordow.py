"""Roteiro do video da usina de Fordow. Le motor-fordow/roteiro.txt (N|, P|, T| falas; #| partes; @| imagem) e gera roteiros/usina-fordow.json.
Uso: python3 roteiro_fordow.py [saida.json]  -> divide em blocos curtos, escreve numero por extenso para a voz e roda as provas."""
import json, re, sys, os
AQUI = os.path.dirname(os.path.abspath(__file__))
ELENCO = {"narrador": "CstacWqMhJQlnfLPxRG4", "tico": "tS45q0QcrDHqHoaWdCDR", "polly": "33B4UnXyTNbgLmdEDh5P"}
NOMES = {"narrador": "Will", "tico": "TiCo", "polly": "Polly"}
TITULO = "EUA vs IRÃ: usina de Fordow, o estopim dos ataques"
SEC = ["gancho", "promessa", "segredo", "dentro", "estopim", "sobrou", "hoje", "fecho"]
U = "zero um dois três quatro cinco seis sete oito nove dez onze doze treze catorze quinze dezesseis dezessete dezoito dezenove".split()
D = ",,vinte,trinta,quarenta,cinquenta,sessenta,setenta,oitenta,noventa".split(",")
C = ",cento,duzentos,trezentos,quatrocentos,quinhentos,seiscentos,setecentos,oitocentos,novecentos".split(",")
def ext(n, fem=False):
    if n < 20: r = U[n]
    elif n < 100: r = D[n // 10] + (" e " + U[n % 10] if n % 10 else "")
    elif n == 100: r = "cem"
    elif n < 1000: r = C[n // 100] + (" e " + ext(n % 100) if n % 100 else "")
    else:
        m, q = divmod(n, 1000); r = ("mil" if m == 1 else ext(m) + " mil")
        if q: r += (" e " if q < 100 or q % 100 == 0 else " ") + ext(q)
    if fem: r = re.sub(r"\bum$", "uma", re.sub(r"\bdois$", "duas", r)); r = re.sub(r"entos\b", "entas", r)
    return r
# nome estrangeiro conhecido se escreve como e (licao do Meridian); sigla vai do jeito que se fala
VOZ = [("Fordow", "Fôrdou"), ("2.780 máquinas", "duas mil setecentas e oitenta máquinas"), ("83,7", "oitenta e três vírgula sete"), ("em 3D", "em três dê"), ("Al Ghadir", "Al Gadir"), ("Yair Lapid", "Iaír Lapíd"), ("GBU-43/B", "gê bê u quarenta e três, barra bê"), ("GBU-57", "gê bê u cinquenta e sete"), ("C-130", "cê cento e trinta"), ("B-2", "bê dois"),
       ("MOAB", "môab"), ("GPS", "gê pê ésse"), ("TNT", "tê ene tê"), ("CIA", "Sía"), ("CNN", "cê ene ene"), ("FMI", "éfe ême i"), ("ANP", "á ene pê"),
       ("ONU", "Onu"), ("J. D. Vance", "JD Vance"), ("George W. Bush", "George Bush"), ("USS Cole", "Cole")]
def voz(t):
    for a, b in VOZ: t = t.replace(a, b)
    t = re.sub(r"(\d)\.(\d{3})", r"\1\2", t)
    t = re.sub(r"(\d+) (pessoas|mortes)", lambda m: ext(int(m[1]), True) + " " + m[2], t)
    t = re.sub(r"(\d+) dessas mortes", lambda m: ext(int(m[1]), True) + " dessas mortes", t)
    return re.sub(r"\d+", lambda m: ext(int(m[0])), t)
def parte(txt, lim=22):
    """frases agrupadas ate umas 22 palavras: um bloco = um plano ou dois"""
    fr = re.findall(r"[^.!?]+[.!?]+(?:\s|$)", re.sub(r"(\d)\.(\d{3})", r"\1§\2", txt).replace("J. D.", "J¤ D¤").replace("W. Bush", "W¤ Bush")); ou = []
    for f in (x.strip() for x in fr):
        if ou and len((ou[-1] + " " + f).split()) <= lim: ou[-1] += " " + f
        else: ou.append(f)
    return [x.replace("§", ".").replace("¤", ".") for x in ou]
ARQ = os.environ.get("TXT", os.path.join(AQUI, "roteiro.txt"))
def roteiro():
    cenas, n = [], 0; nova = False
    for l in open(ARQ, encoding="utf-8"):
        l = l.rstrip("\n")
        if not l: continue
        k, t = l[0], l[2:].strip()
        if k == "#": n += 1; nova = True; continue
        if k == "@":
            if "silêncio" in t and cenas: cenas[-1]["pausa"] = 1.4
            continue
        ps = parte(t) if k == "N" else [t]
        for i, f in enumerate(ps):
            c = {"voz": {"N": "narrador", "P": "polly", "T": "tico"}[k], "fala": f, "fala_voz": voz(f), "pausa": .6 if i == len(ps) - 1 else .35, "cena": n}
            if nova:
                if cenas: cenas[-1]["pausa"] = max(1.1, cenas[-1]["pausa"])
                c["secao"] = SEC[n - 1]; nova = False
            cenas.append(c)
    return {"titulo": os.environ.get("TIT", TITULO), "vozes_por_bloco": True, "elenco": ELENCO, "elenco_nomes": NOMES, "cenas": cenas}
if __name__ == "__main__":
    r = roteiro(); sai = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/fordow/usina-fordow.json"
    json.dump(r, open(sai, "w"), ensure_ascii=False, indent=1); c = r["cenas"]
    orig = "".join(l[2:] for l in open(ARQ, encoding="utf-8") if l[0] in "NPT"); junto = "".join(x["fala"] for x in c)
    assert re.sub(r"\s", "", orig) == re.sub(r"\s", "", junto), "perdeu texto na divisao"
    p = sum(len(x["fala_voz"].split()) for x in c); print("blocos", len(c), "| palavras na voz", p, "| min a 150:", round(p / 150, 1), "| letras", sum(len(x["fala_voz"]) for x in c))
    print("sobrou numero ou sigla:", sorted({m for x in c for m in re.findall(r"\b[A-Z]{2,}\b|\d+", x["fala_voz"])}))
    for x in c:
        for t in re.split(r"[,.;:!?…]+", x["fala_voz"]):
            if len(t.split()) > 15: print("  folego", len(t.split()), t.strip())
    print("maior bloco:", max(len(x["fala"].split()) for x in c)); print({x["secao"]: i for i, x in enumerate(c) if "secao" in x})
