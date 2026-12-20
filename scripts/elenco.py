"""Teste de elenco: quando pedidos/elenco.json muda, escolhe vozes brasileiras da Voice Library para cada papel
(ou usa vozes que ja estao na conta), adiciona na conta e grava uma fala de amostra de cada candidata.
Saida em amostras/elenco/: <papel>_<n>.mp3, elenco.json, minhas_vozes.json; erro.txt se der problema geral."""
import glob
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eleven
from amostras_vozes import brasileira, taxa_ok, uso

PEDIDO = "pedidos/elenco.json"
SAIDA = "amostras/elenco"


def sotaque_br(v):
    """so vozes com sotaque brasileiro de verdade (nao basta 'falar' portugues como segunda lingua)"""
    sot = str(v.get("accent") or "").lower()
    return "brazil" in sot or "brasil" in sot


def buscar(filtro):
    base = {"language": "pt", "page_size": 60, "sort": "usage_character_count_1y"}
    tentativas = []
    for extra in ({"locale": "pt-BR"}, {}):
        p = dict(base, **extra, **filtro)
        tentativas.append(p)
        sem_busca = {k: v for k, v in p.items() if k != "search"}
        if sem_busca != p:
            tentativas.append(sem_busca)
        sem_idade = {k: v for k, v in sem_busca.items() if k != "age"}
        if sem_idade != sem_busca:
            tentativas.append(sem_idade)
    vistos, saida = set(), []
    for p in tentativas:
        try:
            vs = eleven.req("GET", "/v1/shared-voices", params=p).get("voices", [])
        except eleven.ErroAPI as e:
            print(f"busca {p} falhou: {e}")
            continue
        for v in sorted([v for v in vs if sotaque_br(v) and taxa_ok(v)], key=uso, reverse=True):
            if v["voice_id"] not in vistos:
                vistos.add(v["voice_id"])
                saida.append(v)
        if len(saida) >= 12:
            break
    return saida


def main():
    if not os.path.exists(PEDIDO):
        return
    bruto = open(PEDIDO, "rb").read()
    h = hashlib.sha256(bruto).hexdigest()[:16]
    marca = f"{SAIDA}/pedido.sha"
    if os.path.exists(marca) and open(marca).read().strip() == h and not os.path.exists(f"{SAIDA}/erro.txt"):
        return
    os.makedirs(SAIDA, exist_ok=True)
    for f in glob.glob(f"{SAIDA}/*"):
        os.remove(f)
    cfg = json.load(open("config.json", encoding="utf-8"))
    pedido = json.loads(bruto)
    try:
        minhas = eleven.req("GET", "/v1/voices").get("voices", [])
        json.dump([{"nome": v.get("name"), "voz_id": v["voice_id"], "categoria": v.get("category")} for v in minhas],
                  open(f"{SAIDA}/minhas_vozes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        nomes = {v["voice_id"]: v.get("name") for v in minhas}
        usados = set(pedido.get("evitar", []))
        resultado = []
        for papel in pedido["papeis"]:
            cands = [{"voz_id": vid, "nome": nomes.get(vid, "?"), "origem": "sua conta"} for vid in papel.get("ids", [])]
            if papel.get("buscar"):
                novos = 0
                for v in buscar(papel["buscar"]):
                    if novos >= papel.get("quantos", 1):
                        break
                    if v["voice_id"] in usados:
                        continue
                    try:
                        r = eleven.req("POST", f"/v1/voices/add/{v['public_owner_id']}/{v['voice_id']}",
                                       {"new_name": (v.get("name") or "Voz")[:40]})
                        vid = r.get("voice_id", v["voice_id"])
                    except eleven.ErroAPI as e:
                        print(f"nao deu pra adicionar {v.get('name')}: {e}")
                        if "already" not in str(e).lower():
                            continue
                        vid = v["voice_id"]
                    usados.update({v["voice_id"], vid})
                    det = " ".join(str(v.get(k) or "") for k in ("gender", "age", "accent", "descriptive", "use_case")).strip()
                    cands.append({"voz_id": vid, "nome": v.get("name"), "origem": "biblioteca", "detalhe": det})
                    novos += 1
            for k, c in enumerate(cands, 1):
                try:
                    ajustes = dict(cfg, **papel.get("ajustes", {}))
                    audio, _, _ = eleven.tts(papel["texto"], c["voz_id"], ajustes)
                    arq = f"{SAIDA}/{papel['papel']}_{k}.mp3"
                    with open(arq, "wb") as fa:
                        fa.write(audio)
                    c["arquivo"] = arq
                except eleven.ErroAPI as e:
                    c["erro"] = str(e)[:300]
            resultado.append({"papel": papel["papel"], "texto": papel["texto"], "candidatos": cands})
            print(f"{papel['papel']}: {len(cands)} candidata(s)")
        json.dump(resultado, open(f"{SAIDA}/elenco.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    except Exception as e:
        open(f"{SAIDA}/erro.txt", "w", encoding="utf-8").write(f"{type(e).__name__}: {e}\n")
        print(f"erro: {e}")
    open(marca, "w").write(h)


if __name__ == "__main__":
    main()
