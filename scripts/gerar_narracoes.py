"""Gera a narracao de cada roteiro em roteiros/*.json que ainda nao tem narracao (ou que mudou).
Saida em narracoes/<nome>/: parte_01.mp3, parte_01.json (tempos por caractere), info.json; erro.txt se der problema."""
import glob
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eleven

LIMITE = 2400  # caracteres por pedido; roteiro longo vira varias partes


def texto_voz(cena):
    return cena.get("fala_voz") or cena["fala"]


def dividir(roteiro):
    blocos, atual, tam = [], [], 0
    for i, c in enumerate(roteiro["cenas"]):
        t = len(texto_voz(c)) + 2
        if atual and tam + t > LIMITE:
            blocos.append(atual)
            atual, tam = [], 0
        atual.append(i)
        tam += t
    if atual:
        blocos.append(atual)
    return blocos


def main():
    cfg = json.load(open("config.json", encoding="utf-8"))
    voz = (cfg.get("voz_id") or "").strip()
    if not voz:
        print("config.json ainda sem voz_id: nada a gerar.")
        return
    assinatura_cfg = json.dumps({k: cfg.get(k) for k in ("voz_id", "modelo", "estabilidade", "similaridade")}, sort_keys=True)
    for caminho in sorted(glob.glob("roteiros/*.json")):
        nome = os.path.splitext(os.path.basename(caminho))[0]
        bruto = open(caminho, "rb").read()
        h = hashlib.sha256(bruto + assinatura_cfg.encode()).hexdigest()[:16]
        pasta = f"narracoes/{nome}"
        info_p = f"{pasta}/info.json"
        if os.path.exists(info_p):
            try:
                ant = json.load(open(info_p, encoding="utf-8"))
                if ant.get("hash") == h and not ant.get("erro"):
                    continue
            except Exception:
                pass
        os.makedirs(pasta, exist_ok=True)
        for f in glob.glob(f"{pasta}/*"):
            os.remove(f)
        info = {"hash": h, "modelo": cfg.get("modelo"), "voz_id": voz, "partes": []}
        try:
            roteiro = json.loads(bruto)
            for n, idx in enumerate(dividir(roteiro), 1):
                texto = "\n\n".join(texto_voz(roteiro["cenas"][i]) for i in idx)
                audio, tempos, modo = eleven.tts(texto, voz, cfg)
                with open(f"{pasta}/parte_{n:02d}.mp3", "wb") as fa:
                    fa.write(audio)
                json.dump({"texto": texto, "cenas": idx, "modo": modo, **(tempos or {})},
                          open(f"{pasta}/parte_{n:02d}.json", "w", encoding="utf-8"), ensure_ascii=False)
                info["partes"].append({"arquivo": f"parte_{n:02d}.mp3", "cenas": idx, "modo": modo,
                                       "caracteres": len(texto)})
            print(f"ok: {nome} ({len(info['partes'])} parte(s))")
        except (eleven.FaltaChave, eleven.ErroAPI, Exception) as e:
            open(f"{pasta}/erro.txt", "w", encoding="utf-8").write(f"{type(e).__name__}: {e}\n")
            info["erro"] = True
            print(f"erro em {nome}: {e}")
        json.dump(info, open(info_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
