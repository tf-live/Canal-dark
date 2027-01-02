"""Busca videos e fotos reais de uso livre (Wikimedia Commons e NASA) para um video do canal.

Uso (dentro do GitHub Actions):  python scripts/midia_livre.py pedidos/midia/<video>.json saida/ [parte/total]
       python scripts/midia_livre.py juntar pasta_das_partes/ saida/

Cada item do pedido tem "id" e:
  "commons": nome do arquivo no Wikimedia Commons (a licenca e lida e conferida na hora), ou
  "busca": palavras para procurar no Commons ("quantos" = limite): devolve so uma folha de miniaturas numeradas, ou
  "url": endereco direto num site da NASA/NOAA (obra do governo dos EUA), com "autor" escrito no pedido, ou foto da sala
         de imprensa da Itaipu (material de divulgacao: "autor" obrigatorio e credito na descricao do video).
Opcoes: "inteiro" (video original, sem a copia leve), "de"/"ate" (segundos, corta o video), "lado" (maior lado da foto), "recorte" [x0, y0, x1, y1] em fracao.

So aceita dominio publico, CC0, CC BY e CC BY-SA. Grava creditos.json (autor, licenca, link) e relatorio.json.
Arquivo final sempre abaixo de 95 MB (limite do GitHub)."""
import html
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = "CanalDarkFabrica/1.0 (https://github.com/tf-live/Canal-dark; video com credito das imagens)"
LICENCAS_OK = re.compile(r"^(public domain|pd\b|pd-|cc0|cc by(-sa)? ?\d|cc-by(-sa)?-\d)", re.I)
SITES_GOV = re.compile(r"^https://([a-z0-9-]+\.)*(nasa\.gov|noaa\.gov)/")
SITES_IMPRENSA = re.compile(r"^https://www\.itaipu\.gov\.br/wp-content/uploads/")
# DVIDS: videos oficiais das Forcas Armadas dos EUA. So entra pagina que diz PUBLIC DOMAIN (conferida antes, na mao); o endereco e o do filme aberto da pagina
SITES_DVIDS = re.compile(r"^https://(www\.)?dvidshub\.net/video/\d+\.m3u8$")
LIMITE = 95 * 1024 * 1024


def limpar(txt):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", txt or ""))).strip()


def abrir(url, tent=4):
    erro = None
    for n in range(tent):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=300)
        except Exception as e:
            erro = e
            time.sleep(5 * (n + 1))
    raise erro


def baixar(url, destino):
    with abrir(url) as r, open(destino, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
    return os.path.getsize(destino)


def versao_leve(titulo):
    """endereco da copia em 1080p (ou menor) que o proprio Commons ja deixa pronta"""
    q = urllib.parse.urlencode({"action": "query", "titles": titulo, "prop": "videoinfo", "viprop": "derivatives",
                                "format": "json", "formatversion": 2})
    with abrir(API + "?" + q) as r:
        d = json.loads(r.read())["query"]["pages"][0].get("videoinfo", [{}])[0].get("derivatives", [])
    d = [x for x in d if x.get("transcodekey") and x.get("height", 9999) <= 1080 and "vp9" in x["transcodekey"]]
    if not d:
        return None
    m = max(d, key=lambda x: x["height"])
    src = m["src"]
    return ("https:" + src if src.startswith("//") else src), m["width"], m["height"]


def dados_commons(nome):
    q = urllib.parse.urlencode({"action": "query", "titles": "File:" + nome, "prop": "imageinfo", "redirects": 1,
                                "iiprop": "url|size|mime|extmetadata", "iiextmetadatalanguage": "en",
                                "format": "json", "formatversion": 2})
    with abrir(API + "?" + q) as r:
        p = json.loads(r.read())["query"]["pages"][0]
    if p.get("missing") or not p.get("imageinfo"):
        raise RuntimeError("nao existe no Commons")
    ii = p["imageinfo"][0]
    m = ii.get("extmetadata", {})
    lic = limpar(m.get("LicenseShortName", {}).get("value"))
    if not LICENCAS_OK.match(lic):
        raise RuntimeError("licenca nao aceita: " + (lic or "sem licenca"))
    return ii["url"], ii["mime"], {
        "titulo": p["title"], "autor": limpar(m.get("Artist", {}).get("value"))[:200], "licenca": lic,
        "licenca_url": m.get("LicenseUrl", {}).get("value", ""), "data": limpar(m.get("DateTimeOriginal", {}).get("value"))[:60],
        "descricao": limpar(m.get("ImageDescription", {}).get("value"))[:400],
        "pagina": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(p["title"].replace(" ", "_")),
        "original": [ii.get("width"), ii.get("height"), ii.get("size")]}


def procurar(item, saida):
    """procura no Commons e monta uma folha de miniaturas numeradas, para escolher com os olhos antes de usar"""
    from io import BytesIO
    from PIL import Image, ImageDraw
    q = urllib.parse.urlencode({"action": "query", "generator": "search", "gsrsearch": item["busca"], "gsrnamespace": 6,
                                "gsrlimit": item.get("quantos", 24), "prop": "imageinfo", "iiurlwidth": 640,
                                "iiprop": "url|size|mime|extmetadata", "iiextmetadatalanguage": "en",
                                "format": "json", "formatversion": 2})
    for n in range(5):
        with abrir(API + "?" + q) as r:
            d = json.loads(r.read())
        pgs = sorted(d.get("query", {}).get("pages", []), key=lambda p: p.get("index", 0))
        if pgs or "error" not in d:
            break
        print("busca", item["id"], json.dumps(d["error"], ensure_ascii=False)[:200], flush=True)
        time.sleep(12 * (n + 1))
    lista, tela = [], []
    for p in pgs:
        ii = (p.get("imageinfo") or [{}])[0]
        m = ii.get("extmetadata", {})
        lic = limpar(m.get("LicenseShortName", {}).get("value"))
        if not LICENCAS_OK.match(lic) or not ii.get("thumburl"):
            continue
        try:
            with abrir(ii["thumburl"], 2) as r:
                im = Image.open(BytesIO(r.read())).convert("RGB")
        except Exception:
            continue
        im.thumbnail((460, 340))
        c = Image.new("RGB", (470, 370), (18, 18, 18))
        c.paste(im, (5, 24))
        ImageDraw.Draw(c).text((6, 5), f"{len(lista)}: {p['title'][5:72]}", fill=(255, 235, 60))
        tela.append(c)
        lista.append({"n": len(lista), "commons": p["title"][5:], "licenca": lic, "tipo": ii.get("mime"),
                      "tamanho": [ii.get("width"), ii.get("height")], "autor": limpar(m.get("Artist", {}).get("value"))[:120],
                      "data": limpar(m.get("DateTimeOriginal", {}).get("value"))[:40],
                      "descricao": limpar(m.get("ImageDescription", {}).get("value"))[:240]})
        time.sleep(.2)
    base = os.path.join(saida, "busca_" + item["id"])
    json.dump(lista, open(base + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if tela:
        f = Image.new("RGB", (470 * 4, 370 * -(-len(tela) // 4)), (18, 18, 18))
        for i, c in enumerate(tela):
            f.paste(c, (470 * (i % 4), 370 * (i // 4)))
        f.save(base + ".jpg", quality=86)
    return len(lista)


def video(bruto, base, item):
    corta = "de" in item or "ate" in item
    if os.path.getsize(bruto) < 60 * 1024 * 1024 and not corta:
        saida = base + os.path.splitext(bruto)[1]
        os.replace(bruto, saida)
        return saida
    for crf in (18, 21, 24, 27):
        saida = base + ".mp4"
        ini = ["-ss", str(item["de"])] if "de" in item else []
        dur = ["-t", str(item["ate"] - item.get("de", 0))] if "ate" in item else []
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ini, "-i", bruto, *dur, "-vf", "scale='min(1920,iw)':-2",
                        "-c:v", "libx264", "-preset", "fast", "-crf", str(crf), "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "160k", saida], check=True)
        if os.path.getsize(saida) < LIMITE:
            break
    os.remove(bruto)
    return saida


def foto(bruto, base, item):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(bruto)
    icc = im.info.get("icc_profile")
    lado = item.get("lado", 4200)
    if "recorte" in item:
        x0, y0, x1, y1 = item["recorte"]
        im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
    elif max(im.size) <= lado and im.format == "JPEG":
        im.close()
        os.replace(bruto, base + ".jpg")
        return base + ".jpg"
    if im.mode not in ("RGB", "L"):
        im = im.convert("RGB")
    if max(im.size) > lado:
        im.thumbnail((lado, lado), Image.LANCZOS)
    im.save(base + ".jpg", quality=93, subsampling=0, **({"icc_profile": icc} if icc else {}))
    os.remove(bruto)
    return base + ".jpg"


def juntar(partes, saida):
    os.makedirs(saida, exist_ok=True)
    tudo = {"creditos.json": [], "relatorio.json": []}
    for raiz, _, arqs in os.walk(partes):
        for a in arqs:
            c = os.path.join(raiz, a)
            if a in tudo:
                tudo[a] += json.load(open(c, encoding="utf-8"))
            else:
                os.replace(c, os.path.join(saida, a))
    for a, v in tudo.items():
        json.dump(v, open(os.path.join(saida, a), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def main():
    if sys.argv[1] == "juntar":
        return juntar(sys.argv[2], sys.argv[3])
    pedido, saida = json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2]
    os.makedirs(saida, exist_ok=True)
    if len(sys.argv) > 3:
        i, n = map(int, sys.argv[3].split("/"))
        pedido["itens"] = pedido["itens"][i::n]
    creditos, relatorio = [], []
    for it in pedido["itens"]:
        r = {"id": it["id"]}
        try:
            if "busca" in it:
                r["achados"] = procurar(it, saida)
                relatorio.append(r)
                print(json.dumps(r, ensure_ascii=False), flush=True)
                continue
            if "commons" in it:
                url, mime, cred = dados_commons(it["commons"])
            else:
                url = it["url"]
                imprensa = bool(SITES_IMPRENSA.match(url))
                if not (SITES_GOV.match(url) or SITES_DVIDS.match(url) or imprensa):
                    raise RuntimeError("endereco fora da NASA/NOAA, do DVIDS e da sala de imprensa da Itaipu")
                mime = "video/mp4" if url.lower().endswith((".mp4", ".mov", ".webm", ".m3u8")) else "image/jpeg"
                cred = {"titulo": it.get("titulo", os.path.basename(url)), "autor": it["autor"],
                        "licenca": "Divulgacao para a imprensa, com credito" if imprensa else "Dominio publico (governo dos EUA)", "pagina": it.get("pagina", url)}
            if "commons" in it and mime.startswith("video") and not it.get("inteiro"):  # "inteiro": pega o arquivo original
                leve = versao_leve(cred["titulo"])
                if leve:
                    url = leve[0]
                    r["versao"] = list(leve[1:])
            ext = os.path.splitext(urllib.parse.urlparse(url).path)[1] or ".bin"
            bruto = f"/tmp/bruto{ext}"
            t0 = time.time()
            if ext == ".m3u8":   # filme em pedacos: o ffmpeg junta sem mexer na imagem
                bruto = "/tmp/bruto.mp4"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-user_agent", UA, "-i", url, "-c", "copy", bruto], check=True, timeout=600)
                r["baixado"] = os.path.getsize(bruto)
            else:
                r["baixado"] = baixar(url, bruto)
            r["segundos"] = round(time.time() - t0)
            base = os.path.join(saida, it["id"])
            f = (video if mime.startswith("video") or mime == "application/ogg" else foto)(bruto, base, it)   # .ogv do Commons vem como application/ogg
            r["arquivo"], r["tamanho"] = os.path.basename(f), os.path.getsize(f)
            if r["tamanho"] > LIMITE:
                os.remove(f)
                raise RuntimeError("ficou acima do limite do GitHub")
            creditos.append({"arquivo": os.path.basename(f), "id": it["id"], **cred})
        except Exception as e:
            r["erro"] = f"{type(e).__name__}: {e}"[:300]
        relatorio.append(r)
        print(json.dumps(r, ensure_ascii=False), flush=True)
        time.sleep(1)
    json.dump(creditos, open(f"{saida}/creditos.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(relatorio, open(f"{saida}/relatorio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
