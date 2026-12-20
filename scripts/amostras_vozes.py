"""Quando pedidos/vozes.json muda: junta vozes candidatas (as da sua conta, como um clone da sua voz,
e as brasileiras mais usadas da Voice Library), adiciona as da biblioteca na conta e grava uma amostra de cada.
Saida em amostras/: 1.mp3, 2.mp3, ... e vozes.json; erro.txt se der problema."""
import glob
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eleven

PEDIDO = "pedidos/vozes.json"


def brasileira(v):
    campos = [str(v.get(k, "")) for k in ("accent", "locale", "language", "description", "name", "descriptive")]
    for x in v.get("verified_languages") or []:
        campos += [str(x.get("locale", "")), str(x.get("accent", ""))]
    t = " ".join(campos).lower()
    return any(s in t for s in ("pt-br", "pt_br", "brazil", "brasil"))


def taxa_ok(v):
    """Evita vozes da biblioteca que cobram mais credito por caractere."""
    r = v.get("rate")
    try:
        return r is None or float(r) <= 1.0
    except (TypeError, ValueError):
        return True


def uso(v):
    return (v.get("usage_character_count_1y") or 0, v.get("cloned_by_count") or 0)


def buscar(genero):
    tentativas = [
        {"language": "pt", "locale": "pt-BR", "gender": genero, "page_size": 50, "sort": "usage_character_count_1y"},
        {"language": "pt", "locale": "pt-BR", "gender": genero, "page_size": 50},
        {"language": "pt", "gender": genero, "page_size": 80},
    ]
    for p in tentativas:
        try:
            vs = eleven.req("GET", "/v1/shared-voices", params=p).get("voices", [])
        except eleven.ErroAPI as e:
            print(f"busca {p} falhou: {e}")
            continue
        vs = [v for v in vs if brasileira(v) and taxa_ok(v)]
        if vs:
            return sorted(vs, key=uso, reverse=True)
    return []


def main():
    if not os.path.exists(PEDIDO):
        return
    bruto = open(PEDIDO, "rb").read()
    h = hashlib.sha256(bruto).hexdigest()[:16]
    marca = "amostras/pedido.sha"
    # pula se ja atendeu este pedido, a menos que a ultima tentativa tenha dado erro
    if os.path.exists(marca) and open(marca).read().strip() == h and not os.path.exists("amostras/erro.txt"):
        return
    os.makedirs("amostras", exist_ok=True)
    for f in glob.glob("amostras/*"):
        os.remove(f)
    cfg = json.load(open("config.json", encoding="utf-8"))
    pedido = json.loads(bruto)
    candidatos = []
    try:
        for v in eleven.req("GET", "/v1/voices").get("voices", []):
            if v.get("category") in ("cloned", "professional"):
                candidatos.append({"nome": v.get("name"), "voz_id": v["voice_id"], "origem": "sua conta",
                                   "detalhe": v.get("category")})
        ja = {c["voz_id"] for c in candidatos}
        for genero, qtd in pedido.get("biblioteca", {"male": 3, "female": 1}).items():
            for v in buscar(genero)[:qtd]:
                try:
                    novo = eleven.req("POST", f"/v1/voices/add/{v['public_owner_id']}/{v['voice_id']}",
                                      {"new_name": (v.get("name") or "Voz")[:40]})
                    vid = novo.get("voice_id", v["voice_id"])
                except eleven.ErroAPI as e:
                    print(f"nao deu pra adicionar {v.get('name')}: {e}")
                    vid = v["voice_id"]
                if vid in ja:
                    continue
                ja.add(vid)
                det = " ".join(str(v.get(k) or "") for k in ("gender", "age", "accent", "descriptive", "use_case")).strip()
                candidatos.append({"nome": v.get("name"), "voz_id": vid, "origem": "biblioteca", "detalhe": det})
        for k, c in enumerate(candidatos, 1):
            try:
                audio, _, _ = eleven.tts(pedido["texto"], c["voz_id"], cfg)
                with open(f"amostras/{k}.mp3", "wb") as fa:
                    fa.write(audio)
                c["arquivo"] = f"amostras/{k}.mp3"
            except eleven.ErroAPI as e:
                c["erro"] = str(e)[:300]
        json.dump(candidatos, open("amostras/vozes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open("amostras/chave_origem.txt", "w").write(f"chave lida de: {eleven.ORIGEM}\n")
        print(f"{len(candidatos)} amostras")
    except Exception as e:
        open("amostras/erro.txt", "w", encoding="utf-8").write(f"{type(e).__name__}: {e}\n")
        print(f"erro: {e}")
    open(marca, "w").write(h)


if __name__ == "__main__":
    main()
