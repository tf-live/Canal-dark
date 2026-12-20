"""Busca fotos reais com licenca livre no Wikimedia Commons e baixa pro repositorio, com os creditos.

Le pedidos/imagens/<video>.json:
  {"largura": 2048, "itens": [{"id": "bode", "categoria": "Gävlebocken", "n": 30},
                               {"id": "gralha", "busca": "Coloeus monedula", "n": 4}]}
Grava midia/<video>/<id>_<k>.jpg e midia/<video>/creditos.json (autor, licenca, link de cada foto).
So aceita dominio publico, CC0, CC BY e CC BY-SA (essas duas pedem credito na descricao)."""
import glob
import hashlib
import html
import json
import os
import re
import time
import urllib.parse
import urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = "CanalDarkFabrica/1.0 (https://github.com/tf-live/Canal-dark; video com credito das fotos)"
LICENCAS_OK = re.compile(r"^(public domain|pd\b|pd-|cc0|cc by(-sa)? ?\d|cc-by(-sa)?-\d)", re.I)


def get(params, tentativas=4):
    url = API + "?" + urllib.parse.urlencode({**params, "format": "json", "formatversion": 2, "maxlag": 5})
    ultimo = None
    for n in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                dados = json.loads(r.read())
            if "error" in dados:
                ultimo = f"API: {dados['error'].get('code')} {dados['error'].get('info', '')[:150]}"
                time.sleep(4 * (n + 1))
                continue
            return dados
        except Exception as e:
            ultimo = f"{type(e).__name__}: {e}"
            time.sleep(4 * (n + 1))
    raise RuntimeError(ultimo)


def baixar(url, destino):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r, open(destino, "wb") as f:
        f.write(r.read())


def limpar(txt):
    txt = re.sub(r"<[^>]+>", " ", txt or "")
    return re.sub(r"\s+", " ", html.unescape(txt)).strip()


def info_arquivos(titulos, largura):
    out = []
    for i in range(0, len(titulos), 20):
        r = get({"action": "query", "titles": "|".join(titulos[i:i + 20]), "prop": "imageinfo",
                 "iiprop": "url|size|mime|extmetadata", "iiurlwidth": largura})
        out += r.get("query", {}).get("pages", [])
        time.sleep(0.3)
    return out


def candidatos(item):
    if item.get("categoria"):
        r = get({"action": "query", "list": "categorymembers", "cmtitle": "Category:" + item["categoria"],
                 "cmtype": "file", "cmlimit": 200})
        return [m["title"] for m in r.get("query", {}).get("categorymembers", [])]
    if item.get("arquivos"):
        return item["arquivos"]
    r = get({"action": "query", "list": "search", "srsearch": item["busca"], "srnamespace": 6, "srlimit": 40})
    return [m["title"] for m in r.get("query", {}).get("search", [])]


RELATORIO = []


def processar(pedido_path):
    video = os.path.splitext(os.path.basename(pedido_path))[0]
    bruto = open(pedido_path, "rb").read()
    h = hashlib.sha256(bruto).hexdigest()[:16]
    pasta = f"midia/{video}"
    marca = f"{pasta}/pedido.sha"
    if os.path.exists(marca) and open(marca).read().strip() == h and not os.path.exists(f"{pasta}/erro.txt"):
        return
    os.makedirs(pasta, exist_ok=True)
    for f in glob.glob(f"{pasta}/*"):
        os.remove(f)
    pedido = json.loads(bruto)
    largura = pedido.get("largura", 2048)
    creditos, problemas = [], []
    for item in pedido["itens"]:
        rel = {"id": item["id"], "pedido": item.get("busca") or item.get("categoria") or "arquivos",
               "achados": 0, "aceitos": 0, "recusados_licenca": [], "recusados_tipo": 0, "recusados_tamanho": 0}
        RELATORIO.append(rel)
        try:
            titulos = candidatos(item)
            rel["achados"] = len(titulos)
            paginas = info_arquivos(titulos, largura) if titulos else []
            k = 0
            for p in paginas:
                if k >= item.get("n", 4):
                    break
                ii = (p.get("imageinfo") or [{}])[0]
                meta = ii.get("extmetadata", {})
                lic = limpar(meta.get("LicenseShortName", {}).get("value", ""))
                mime = ii.get("mime", "")
                if not LICENCAS_OK.match(lic):
                    if len(rel["recusados_licenca"]) < 8:
                        rel["recusados_licenca"].append(lic or "(sem licenca)")
                    continue
                if mime not in ("image/jpeg", "image/png", "image/svg+xml", "image/tiff"):
                    rel["recusados_tipo"] += 1
                    continue
                if mime != "image/svg+xml" and min(ii.get("width", 0), ii.get("height", 0)) < item.get("min_lado", 700):
                    rel["recusados_tamanho"] += 1
                    continue
                url = ii.get("thumburl") or ii.get("url")
                k += 1
                nome = f"{item['id']}_{k}.jpg" if mime != "image/png" else f"{item['id']}_{k}.png"
                try:
                    baixar(url, f"{pasta}/{nome}")
                except Exception as e:
                    problemas.append(f"{p.get('title')}: {e}")
                    k -= 1
                    continue
                rel["aceitos"] += 1
                creditos.append({
                    "arquivo": nome, "id": item["id"], "titulo": p.get("title"),
                    "pagina": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(p.get("title", "").replace(" ", "_")),
                    "autor": limpar(meta.get("Artist", {}).get("value", ""))[:200],
                    "licenca": lic, "licenca_url": meta.get("LicenseUrl", {}).get("value", ""),
                    "descricao": limpar(meta.get("ImageDescription", {}).get("value", ""))[:300],
                    "data": limpar(meta.get("DateTimeOriginal", {}).get("value", ""))[:40],
                    "tamanho_original": [ii.get("width"), ii.get("height")],
                })
                time.sleep(0.4)
        except Exception as e:
            rel["erro"] = f"{type(e).__name__}: {e}"
            problemas.append(f"item {item.get('id')}: {type(e).__name__}: {e}")
    json.dump(creditos, open(f"{pasta}/creditos.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(RELATORIO, open(f"{pasta}/relatorio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    RELATORIO.clear()
    if problemas:
        open(f"{pasta}/problemas.txt", "w", encoding="utf-8").write("\n".join(problemas))
    open(marca, "w").write(h)
    print(f"{video}: {len(creditos)} fotos")


def main():
    for p in sorted(glob.glob("pedidos/imagens/*.json")):
        try:
            processar(p)
        except Exception as e:
            video = os.path.splitext(os.path.basename(p))[0]
            os.makedirs(f"midia/{video}", exist_ok=True)
            open(f"midia/{video}/erro.txt", "w").write(f"{type(e).__name__}: {e}\n")


if __name__ == "__main__":
    main()
