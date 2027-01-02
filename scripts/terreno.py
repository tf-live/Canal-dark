"""Traz o relevo de verdade e fotos de satelite livres de um lugar, para montar a maquete 3D de um video.

Uso (no GitHub Actions):  python scripts/terreno.py pedidos/terreno/<nome>.json /tmp/terreno
Pedido: {"lat":..,"lon":..,"raio_m":4000,"janelas":[{"nome":"antes","de":"2025-06-01","ate":"2025-06-21","quantas":2}, ...],
         "landsat":[{"nome":"l2004","de":"2004-04-01","ate":"2004-09-30"}]}
Fontes, todas de uso livre com credito na descricao:
  relevo     Copernicus DEM GLO-30 (ESA/Airbus)
  satelite   Copernicus Sentinel-2 L2A, 10 m (catalogo Earth Search)
  antigas    Landsat 5/7 (USGS, dominio publico), pelo Planetary Computer
Saida: relevo.npz (metros, UTM, 10 m), <nome>_<data>.png e lista.json com data, nuvem e codigo da cena."""
import json
import math
import os
import sys

import numpy as np
import rasterio
import requests
from PIL import Image, ImageFilter
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.vrt import WarpedVRT
from rasterio.warp import transform

os.environ.setdefault("AWS_NO_SIGN_REQUEST", "YES")
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")


def grade(lat, lon, raio, passo):
    epsg = (32600 if lat >= 0 else 32700) + int((lon + 180) // 6) + 1
    x, y = transform("EPSG:4326", f"EPSG:{epsg}", [lon], [lat])
    x, y = x[0], y[0]
    n = int(2 * raio / passo)
    return epsg, x, y, from_origin(x - raio, y + raio, passo, passo), n


def le(href, epsg, tr, n, reamostra=Resampling.cubic, bandas=None):
    with rasterio.open(href) as src:
        with WarpedVRT(src, crs=f"EPSG:{epsg}", transform=tr, width=n, height=n, resampling=reamostra) as v:
            return v.read(bandas)


def borda(m, px):
    """engorda a mascara: o ponto colado na faixa preta ja vem misturado com ela"""
    return np.asarray(Image.fromarray(m.astype("uint8") * 255).filter(ImageFilter.MaxFilter(2 * px + 1))) > 0


def busca(api, col, lon, lat, de, ate, lim=60, extra=None):
    d = 0.01
    corpo = {"collections": [col], "bbox": [lon - d, lat - d, lon + d, lat + d], "datetime": f"{de}T00:00:00Z/{ate}T23:59:59Z", "limit": lim}
    if extra:
        corpo["query"] = extra
    r = requests.post(api + "/search", json=corpo, timeout=90)
    r.raise_for_status()
    return r.json()["features"]


def main(pedido, saida):
    p = json.load(open(pedido))
    os.makedirs(saida, exist_ok=True)
    lat, lon, raio = p["lat"], p["lon"], p.get("raio_m", 4000)
    epsg, x0, y0, tr, n = grade(lat, lon, raio, 10)
    lista = {"epsg": epsg, "x": x0, "y": y0, "lat": lat, "lon": lon, "raio_m": raio, "cenas": []}
    gr = raio / 111320 * 1.15   # o lugar pode cair na emenda de duas folhas do relevo: junta todas as que tocam a area
    z = np.zeros((n, n), "float32")
    for la in range(math.floor(lat - gr), math.floor(lat + gr) + 1):
        for lo in range(math.floor(lon - gr / math.cos(math.radians(lat))), math.floor(lon + gr / math.cos(math.radians(lat))) + 1):
            nome = f"Copernicus_DSM_COG_10_{'N' if la >= 0 else 'S'}{abs(la):02d}_00_{'E' if lo >= 0 else 'W'}{abs(lo):03d}_00_DEM"
            try:
                # vizinho mais proximo na borda e cubico dentro: a emenda some porque cada folha so preenche o que e dela
                q = le(f"/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/{nome}/{nome}.tif", epsg, tr, n, bandas=1).astype("float32")
                m = le(f"/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/{nome}/{nome}.tif", epsg, tr, n, Resampling.nearest, 1) > 0
                z = np.where(m & (q > 0) & (z == 0), q, z)
                print("folha", nome, float(m.mean()), flush=True)
            except Exception as e:
                print("folha falhou", nome, repr(e)[:200], flush=True)
    np.savez_compressed(f"{saida}/relevo.npz", z=z.astype("float32"))
    lista["relevo"] = {"min": float(z.min()), "max": float(z.max()), "centro": float(z[n // 2, n // 2])}
    print("relevo", lista["relevo"], flush=True)
    for j in p.get("janelas", []):
        try:
            fs = busca("https://earth-search.aws.element84.com/v1", "sentinel-2-l2a", lon, lat, j["de"], j["ate"], 100)
        except Exception as e:
            print("busca falhou", j["nome"], e)
            continue
        fs.sort(key=lambda f: (f["properties"].get("eo:cloud_cover", 100) // 5, f["properties"]["datetime"]) if not j.get("recentes") else -int(f["properties"]["datetime"][:10].replace("-", "")))
        print(j["nome"], len(fs), [(f["properties"]["datetime"][:10], round(f["properties"].get("eo:cloud_cover", -1))) for f in fs[:14]], flush=True)
        vistos = set()
        for f in fs:
            dia = f["properties"]["datetime"][:10]
            if dia in vistos or len(vistos) >= j.get("quantas", 1):
                continue
            try:
                a = le(f["assets"]["visual"]["href"], epsg, tr, n, bandas=[1, 2, 3])
                if (a.sum(0) == 0).mean() > .02:
                    continue
                Image.fromarray(np.moveaxis(a, 0, -1)).save(f"{saida}/{j['nome']}_{dia}.png")
                if j.get("bruto"):
                    b = np.concatenate([le(f["assets"][k]["href"], epsg, tr, n, bandas=[1]) for k in ("red", "green", "blue", "nir")])
                    np.savez_compressed(f"{saida}/{j['nome']}_{dia}_bruto.npz", b=b.astype("uint16"))
                vistos.add(dia)
                lista["cenas"].append({"nome": j["nome"], "data": f["properties"]["datetime"], "nuvem": f["properties"].get("eo:cloud_cover"), "codigo": f["id"]})
            except Exception as e:
                print("cena falhou", f["id"], repr(e)[:200], flush=True)
    for j in p.get("landsat", []):
        try:
            tok = requests.get("https://planetarycomputer.microsoft.com/api/sas/v1/token/landsat-c2-l2", timeout=60).json()["token"]
            fs = busca("https://planetarycomputer.microsoft.com/api/stac/v1", "landsat-c2-l2", lon, lat, j["de"], j["ate"], 100)
            fs = [f for f in fs if f["properties"].get("platform") in ("landsat-5", "landsat-7", "landsat-4")]
            fs.sort(key=lambda f: f["properties"].get("eo:cloud_cover", 100))
            if j.get("perto"):   # a data citada no video manda: a cena mais perto dela vem primeiro
                fs.sort(key=lambda f: abs(int(f["properties"]["datetime"][:10].replace("-", "")) - int(j["perto"].replace("-", ""))))
            print(j["nome"], [(f["id"], round(f["properties"].get("eo:cloud_cover", -1))) for f in fs[:12]], flush=True)
            pega = lambda f: np.concatenate([le(f["assets"][k]["href"] + "?" + tok, epsg, tr, n, Resampling.bilinear if j.get("completa") else Resampling.cubic, [1]) for k in ("red", "green", "blue")]).astype("float32")
            f = fs[0]
            b = pega(f)
            origem = np.zeros(b.shape[1:], "uint8")   # de qual passagem veio cada ponto (0 = a principal)
            # o Landsat 7 tem faixas pretas desde maio de 2003: completa com a passagem mais perto, no mesmo tom (pratica comum do USGS)
            for g in (fs[1:] if j.get("completa") else []):
                falta = borda(b.min(0) < 7300, 5) if g is fs[1] else buraco
                print("  falta", round(float(falta.mean()), 4), flush=True)
                buraco = falta
                if falta.mean() < .0005 or g["properties"].get("eo:cloud_cover", 100) > 10:
                    continue
                c = pega(g)
                bom = ~borda(c.min(0) < 7300, 5)
                junto = ~falta & bom
                if junto.mean() < .2:
                    continue
                for i in range(3):
                    x, y = c[i][junto], b[i][junto]
                    c[i] = (c[i] - x.mean()) * (y.std() / max(1e-3, x.std())) + y.mean()
                usa = falta & bom
                b[:, usa] = c[:, usa]
                origem[usa] = origem.max() + 1
                buraco = falta & ~usa
                lista["cenas"].append({"nome": j["nome"] + "_remendo", "data": g["properties"]["datetime"], "nuvem": g["properties"].get("eo:cloud_cover"), "codigo": g["id"]})
            r = np.clip((b * 2.75e-5 - .2) / .45, 0, 1) ** (1 / 1.6)
            dia = f["properties"]["datetime"][:10]
            if j.get("completa"):
                np.savez_compressed(f"{saida}/{j['nome']}_{dia}_origem.npz", o=origem, b=b.astype("uint16"))
            Image.fromarray((np.moveaxis(r, 0, -1) * 255).astype("uint8")).save(f"{saida}/{j['nome']}_{dia}.png")
            lista["cenas"].append({"nome": j["nome"], "data": f["properties"]["datetime"], "nuvem": f["properties"].get("eo:cloud_cover"), "codigo": f["id"]})
            print(j["nome"], f["id"], flush=True)
        except Exception as e:
            print("landsat falhou", j["nome"], repr(e)[:300], flush=True)
    for j in p.get("aster", []):   # ASTER (NASA/METI), 15 m, uso livre: verde, vermelho e infravermelho
        try:
            tok = requests.get("https://planetarycomputer.microsoft.com/api/sas/v1/token/aster-l1t", timeout=60).json()["token"]
            fs = busca("https://planetarycomputer.microsoft.com/api/stac/v1", "aster-l1t", lon, lat, j["de"], j["ate"], 100)
            fs = [f for f in fs if "VNIR" in f["assets"]]
            fs.sort(key=lambda f: f["properties"].get("eo:cloud_cover", 100))
            print(j["nome"], [(f["properties"]["datetime"][:10], round(f["properties"].get("eo:cloud_cover", -1))) for f in fs[:30]], flush=True)
            feitas = 0
            for f in fs:
                if feitas >= j.get("quantas", 1):
                    break
                a = le(f["assets"]["VNIR"]["href"] + "?" + tok, epsg, tr, n, Resampling.cubic).astype("float32")
                if (a[:3].sum(0) == 0).mean() > .25:
                    continue
                dia = f["properties"]["datetime"][:10]
                np.savez_compressed(f"{saida}/{j['nome']}_{dia}_bruto.npz", b=a[:3].astype("uint8"))
                lista["cenas"].append({"nome": j["nome"], "data": f["properties"]["datetime"], "nuvem": f["properties"].get("eo:cloud_cover"), "codigo": f["id"]})
                feitas += 1
        except Exception as e:
            print("aster falhou", j["nome"], repr(e)[:300], flush=True)
    json.dump(lista, open(f"{saida}/lista.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
