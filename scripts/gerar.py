#!/usr/bin/env python3
"""Fábrica do Zé Banana: gera imagens e clipes pela API oficial do Google (Gemini).

Lê pedidos/atual.json, faz só o que ainda falta e guarda em saida/<pedido>/.
Também busca (de graça) arquivos já gerados no vidIQ, para quando o saldo do Google acabar.
A chave vem do segredo GEMINI_API_KEY do GitHub; nunca aparece no código nem nos registros.

Travas de gasto, conferidas ANTES de chamar o Google:
  - teto do pedido (teto_usd, dentro do próprio pedido)
  - teto do mês (teto_mensal_usd, no config.json)
"""
import base64
import csv
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

RAIZ = Path(os.environ.get("ZE_RAIZ", Path(__file__).resolve().parent.parent))
SAIDA = RAIZ / "saida"
GASTOS = SAIDA / "gastos.csv"

# US$, tabela oficial em aistudio.google.com/docs/pricing (conferida em 23/12/2026)
PRECO_VIDEO_SEG = {"360p": 0.0232, "720p": 0.0695, "1080p": 0.1043}
PRECO_IMAGEM = {"1K": 0.0336, "2K": 0.0504}
MODELO_VIDEO = "gemini-omni-1.2-flash"
MODELO_IMAGEM = "gemini-nano-banana-3"
HOSTS_VIDIQ = {"assets.vidiq.com", "videogen.vidiq.com", "mcp.vidiq.com", "ai-thumbnails.s3.amazonaws.com"}
PRAZO_MIN = float(os.environ.get("ZE_PRAZO_MIN", "80"))
MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}


class PedidoInvalido(Exception):
    pass


class PararTudo(Exception):
    """Problema que vai se repetir em todos os itens (chave, saldo): não adianta insistir."""


# ---------------------------------------------------------------- pedido

def _arquivo(rel):
    p = (RAIZ / rel).resolve()
    if RAIZ.resolve() not in p.parents:
        raise PedidoInvalido(f"arquivo fora do projeto: {rel}")
    if not p.is_file():
        raise PedidoInvalido(f"imagem não encontrada: {rel}")
    if p.suffix.lower() not in MIME:
        raise PedidoInvalido(f"formato de imagem não aceito: {rel}")
    return p


def conferir(pedido):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,40}", pedido.get("pedido", "")):
        raise PedidoInvalido("campo 'pedido' precisa ser um nome curto, só com letras minúsculas, números e hífen")
    if not isinstance(pedido.get("teto_usd"), (int, float)) or pedido["teto_usd"] <= 0:
        raise PedidoInvalido("falta o teto_usd (gasto máximo deste pedido)")
    vistos = set()
    for tipo in ("imagens", "clipes"):
        for it in pedido.get(tipo, []):
            chave = (tipo, it.get("id"))
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,30}", str(it.get("id", ""))) or chave in vistos:
                raise PedidoInvalido(f"id vazio, repetido ou com símbolo: {it.get('id')!r}")
            vistos.add(chave)
            if not str(it.get("prompt", "")).strip():
                raise PedidoInvalido(f"{it['id']}: falta o prompt")
            refs = it.get("referencias", [])
            if len(refs) > 6:
                raise PedidoInvalido(f"{it['id']}: no máximo 6 imagens de referência")
            for r in refs:
                _arquivo(r)
    for it in pedido.get("imagens", []):
        if it.get("tamanho", "1K") not in PRECO_IMAGEM:
            raise PedidoInvalido(f"{it['id']}: tamanho de imagem inválido")
        if not 1 <= int(it.get("opcoes", 1)) <= 4:
            raise PedidoInvalido(f"{it['id']}: opcoes vai de 1 a 4")
    for it in pedido.get("clipes", []):
        s = it.get("segundos")
        if not isinstance(s, int) or not 3 <= s <= 15:
            raise PedidoInvalido(f"{it['id']}: segundos precisa ser um número inteiro de 3 a 15")
        if it.get("resolucao", "720p") not in PRECO_VIDEO_SEG:
            raise PedidoInvalido(f"{it['id']}: resolução inválida")
        if it.get("quadro_inicial") and it.get("referencias"):
            raise PedidoInvalido(f"{it['id']}: use quadro_inicial OU referencias, não os dois")
        if it.get("quadro_inicial"):
            _arquivo(it["quadro_inicial"])


def conferir_buscas(pedido):
    ids = {c["id"] for c in pedido.get("clipes", [])}
    for b in pedido.get("buscar", []):
        u = urllib.parse.urlsplit(str(b.get("url", "")))
        livre = os.environ.get("ZE_SERVIDOR_TESTE", "")
        if not (livre and str(b["url"]).startswith(livre)) and (u.scheme != "https" or u.hostname not in HOSTS_VIDIQ):
            raise PedidoInvalido(f"endereço fora da lista permitida: {str(b.get('url'))[:80]}")
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,30}\.(mp4|mp3|wav|png|jpg|jpeg)", str(b.get("arquivo", ""))):
            raise PedidoInvalido(f"nome de arquivo inválido: {b.get('arquivo')!r}")
        if Path(b["arquivo"]).stem in ids and b["arquivo"].endswith(".mp4"):
            raise PedidoInvalido(f"{b['arquivo']}: já existe um clipe com esse nome no pedido")


def buscar(pedido, relatorio):
    """Traz arquivos prontos do vidIQ para o mesmo lugar dos clipes do Google. Não custa nada."""
    falhas = 0
    for b in pedido.get("buscar", []):
        pasta = {".mp4": "clipes", ".mp3": "sons", ".wav": "sons"}.get(Path(b["arquivo"]).suffix, "imagens")
        destino = SAIDA / pedido["pedido"] / pasta / b["arquivo"]
        marca = hashlib.sha256(b["url"].encode()).hexdigest()
        if ja_feito(destino, marca):
            continue
        try:
            with urllib.request.urlopen(b["url"], timeout=300) as r:
                dados = r.read()
            if not dados:
                raise RuntimeError("arquivo vazio")
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(dados)
            destino.with_suffix(".json").write_text(json.dumps({"impressao": marca, "origem": b["url"]}, indent=1), "utf-8")
            relatorio["itens"].append({"item": b["arquivo"], "tipo": "busca", "ok": True, "bytes": len(dados)})
            print(f"  ok    busca {b['arquivo']} ({len(dados) / 1e6:.1f} MB)", flush=True)
        except Exception as e:  # noqa: BLE001
            falhas += 1
            relatorio["itens"].append({"item": b["arquivo"], "tipo": "busca", "ok": False, "erro": str(e)[:300]})
            print(f"  FALHA busca {b['arquivo']}: {str(e)[:200]}", flush=True)
    return falhas


def enviar(pedido, relatorio):
    """Manda uma imagem retocada (pasta entrada/) para a biblioteca do vidIQ, pelo link de uso único dela."""
    falhas = 0
    for e in pedido.get("enviar", []):
        u = urllib.parse.urlsplit(str(e.get("url", "")))
        if u.scheme != "https" or u.hostname != "mcp.vidiq.com" or not u.path.startswith("/mcp/uploads/"):
            raise PedidoInvalido("envio só é permitido para a biblioteca do vidIQ")
        arq = _arquivo("entrada/" + str(e.get("arquivo", "")))
        try:
            r = urllib.request.Request(e["url"], data=arq.read_bytes(), method="PUT",
                                       headers={"Content-Type": MIME[arq.suffix.lower()]})
            with urllib.request.urlopen(r, timeout=120) as resp:
                ok = 200 <= resp.status < 300
        except Exception as x:  # noqa: BLE001
            ok, falhas = False, falhas + 1
            print(f"  FALHA envio {arq.name}: {str(x)[:200]}", flush=True)
        relatorio["itens"].append({"item": arq.name, "tipo": "envio", "ok": ok})
        if ok:
            print(f"  ok    envio {arq.name}", flush=True)
    return falhas


def custo(tipo, it):
    if tipo == "imagens":
        return PRECO_IMAGEM[it.get("tamanho", "1K")]
    return PRECO_VIDEO_SEG[it.get("resolucao", "720p")] * it["segundos"]


def impressao(tipo, it, n=1):
    """Assinatura do item: se nada mudou e o arquivo existe, não gera (nem paga) de novo."""
    h = hashlib.sha256()
    limpo = {k: v for k, v in it.items() if k != "opcoes"}
    h.update(json.dumps([tipo, limpo, n], sort_keys=True, ensure_ascii=False).encode())
    for r in it.get("referencias", []) + ([it["quadro_inicial"]] if it.get("quadro_inicial") else []):
        h.update(_arquivo(r).read_bytes())
    return h.hexdigest()


def tarefas(pedido):
    base = SAIDA / pedido["pedido"]
    for it in pedido.get("imagens", []):
        for n in range(1, int(it.get("opcoes", 1)) + 1):
            yield "imagens", it, n, base / "imagens" / f"{it['id']}-{n}.png"
    for it in pedido.get("clipes", []):
        yield "clipes", it, 1, base / "clipes" / f"{it['id']}.mp4"


def ja_feito(destino, marca):
    ficha = destino.with_suffix(".json")
    if not (destino.is_file() and destino.stat().st_size and ficha.is_file()):
        return False
    try:
        return json.loads(ficha.read_text("utf-8")).get("impressao") == marca
    except ValueError:
        return False


# ---------------------------------------------------------------- gastos

def gasto_do_mes(hoje=None):
    mes = (hoje or dt.date.today()).strftime("%Y-%m")
    if not GASTOS.is_file():
        return 0.0
    with GASTOS.open(encoding="utf-8", newline="") as f:
        return sum(float(l["usd"]) for l in csv.DictReader(f) if l["data"].startswith(mes))


def anotar_gasto(pedido, item, tipo, usd):
    novo = not GASTOS.is_file()
    GASTOS.parent.mkdir(parents=True, exist_ok=True)
    with GASTOS.open("a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        if novo:
            w.writerow(["data", "pedido", "item", "tipo", "usd"])
        w.writerow([dt.datetime.now().strftime("%Y-%m-%d %H:%M"), pedido, item, tipo, f"{usd:.4f}"])


# ---------------------------------------------------------------- Google

def _bloco_imagem(rel):
    p = _arquivo(rel)
    return {"type": "image", "mime_type": MIME[p.suffix.lower()], "data": base64.b64encode(p.read_bytes()).decode()}


def _chamar(cliente, **corpo):
    """Chama com paciência: em pico ou limite por minuto, espera e tenta de novo (até 4 vezes)."""
    espera = float(os.environ.get("ZE_ESPERA", "20"))
    for tentativa in range(1, 5):
        try:
            return cliente.interactions.create(**corpo)
        except Exception as e:  # noqa: BLE001 (a biblioteca tem duas famílias de erro)
            cod = getattr(e, "code", None) or getattr(e, "status_code", None)
            txt = str(e)[:500]
            if cod == 402:
                raise PararTudo("O saldo pré-pago do Google acabou (402). Coloque saldo no AI Studio, em Billing.") from None
            if cod in (401, 403) or "API key not valid" in txt or "API_KEY_INVALID" in txt:
                raise PararTudo(f"O Google recusou a chave ({cod}): {txt}") from None
            if cod in (429, 500, 502, 503, 504) and tentativa < 4:
                print(f"    Google ocupado ({cod}); nova tentativa em {espera * tentativa:.0f}s", flush=True)
                time.sleep(espera * tentativa)
                continue
            raise
    return None


def _baixar(cliente, bloco):
    """O vídeo volta dentro da resposta (data) ou como arquivo no Google (uri)."""
    if getattr(bloco, "data", None):
        d = bloco.data
        return d if isinstance(d, bytes) else base64.b64decode(d)
    uri = getattr(bloco, "uri", None) or ""
    m = re.search(r"files/([A-Za-z0-9_-]+)", uri)
    if not m:
        raise RuntimeError(f"resposta sem arquivo reconhecível: {uri[:80]}")
    nome = f"files/{m.group(1)}"
    limite = time.time() + 900
    while True:
        f = cliente.files.get(name=nome)
        estado = getattr(f.state, "name", str(f.state))
        if estado == "ACTIVE":
            return cliente.files.download(file=nome)
        if estado == "FAILED":
            raise RuntimeError("o Google não conseguiu terminar o arquivo")
        if time.time() > limite:
            raise RuntimeError("o arquivo não ficou pronto em 15 minutos")
        time.sleep(float(os.environ.get("ZE_PAUSA", "5")))


def gerar_item(cliente, tipo, it):
    if tipo == "imagens":
        entrada = [_bloco_imagem(r) for r in it.get("referencias", [])] + [{"type": "text", "text": it["prompt"]}]
        r = _chamar(cliente, model=it.get("modelo", MODELO_IMAGEM), input=entrada,
                    response_format={"type": "image", "aspect_ratio": it.get("proporcao", "9:16"),
                                     "image_size": it.get("tamanho", "1K"), "mime_type": "image/png"})
        bloco = r.output_image
    else:
        imgs = [it["quadro_inicial"]] if it.get("quadro_inicial") else it.get("referencias", [])
        entrada = [_bloco_imagem(r) for r in imgs] + [{"type": "text", "text": it["prompt"]}]
        corpo = dict(model=it.get("modelo", MODELO_VIDEO), input=entrada,
                     response_format={"type": "video", "aspect_ratio": it.get("proporcao", "9:16"),
                                      "resolution": it.get("resolucao", "720p"),
                                      "duration": f"{it['segundos']}s", "delivery": "uri"})
        if imgs:
            corpo["generation_config"] = {"video_config": {
                "task": "image_to_video" if it.get("quadro_inicial") else "reference_to_video"}}
        r = _chamar(cliente, **corpo)
        bloco = r.output_video
    if bloco is None:
        motivo = (r.output_text or "").strip()[:300] or f"situação: {getattr(r, 'status', '?')}"
        raise RuntimeError(f"o Google não devolveu o arquivo ({motivo})")
    return _baixar(cliente, bloco)


# ---------------------------------------------------------------- execução

def main(caminho):
    relatorio = {"pedido": None, "inicio": dt.datetime.now().isoformat(timespec="seconds"), "itens": []}
    destino_rel = SAIDA / "ultimo-relatorio.json"

    def salvar(situacao, detalhe=""):
        relatorio.update(situacao=situacao, detalhe=detalhe, fim=dt.datetime.now().isoformat(timespec="seconds"))
        SAIDA.mkdir(parents=True, exist_ok=True)
        destino_rel.write_text(json.dumps(relatorio, ensure_ascii=False, indent=1), "utf-8")
        print(f"\n== {situacao.upper()} {detalhe}", flush=True)

    try:
        pedido = json.loads(Path(caminho).read_text("utf-8"))
        relatorio["pedido"] = pedido.get("pedido")
        conferir(pedido)
        conferir_buscas(pedido)
        cfg = json.loads((RAIZ / "config.json").read_text("utf-8"))
    except (PedidoInvalido, ValueError, OSError) as e:
        salvar("pedido com erro", str(e))
        return 2

    falhas = enviar(pedido, relatorio) + buscar(pedido, relatorio)
    fila, pronto = [], 0
    for tipo, it, n, destino in tarefas(pedido):
        marca = impressao(tipo, it, n)
        if ja_feito(destino, marca):
            pronto += 1
        else:
            fila.append((tipo, it, n, destino, marca, custo(tipo, it)))
    previsto = sum(f[-1] for f in fila)
    mes = gasto_do_mes()
    relatorio.update(previsto_usd=round(previsto, 4), ja_prontos=pronto, gasto_no_mes_usd=round(mes, 4))
    print(f"Pedido {pedido['pedido']}: {len(fila)} para gerar, {pronto} já prontos, previsto US$ {previsto:.2f} "
          f"(teto do pedido US$ {pedido['teto_usd']:.2f}; mês US$ {mes:.2f} de {cfg['teto_mensal_usd']:.2f})", flush=True)
    if not fila:
        salvar("ok" if not falhas else "com falhas", "nada novo para gerar no Google")
        return 1 if falhas else 0
    if previsto > pedido["teto_usd"] + 1e-9:
        salvar("parado no teto", f"o pedido custaria US$ {previsto:.2f} e o teto dele é US$ {pedido['teto_usd']:.2f}")
        return 3
    if mes + previsto > cfg["teto_mensal_usd"] + 1e-9:
        salvar("parado no teto", f"passaria do teto do mês (US$ {cfg['teto_mensal_usd']:.2f})")
        return 3
    chave = os.environ.get("GEMINI_API_KEY", "").strip().strip("\"'").strip()
    if not chave:
        salvar("sem chave", "falta o segredo GEMINI_API_KEY no repositório")
        return 4

    from google import genai
    opcoes = {"timeout": 900_000}
    if os.environ.get("ZE_SERVIDOR_TESTE"):
        opcoes["base_url"] = os.environ["ZE_SERVIDOR_TESTE"]
    cliente = genai.Client(api_key=chave, http_options=opcoes)

    comeco, feitos = time.time(), 0
    for tipo, it, n, destino, marca, usd in fila:
        nome = destino.stem
        t0 = time.time()
        if t0 - comeco > PRAZO_MIN * 60:
            salvar("continua", f"{feitos} feitos; o resto sai na próxima rodada, sem pagar de novo pelo que já está pronto")
            return 6
        try:
            dados = gerar_item(cliente, tipo, it)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(dados)
            destino.with_suffix(".json").write_text(json.dumps(
                {"impressao": marca, "usd": round(usd, 4), "prompt": it["prompt"],
                 "quando": dt.datetime.now().isoformat(timespec="seconds")}, ensure_ascii=False, indent=1), "utf-8")
            anotar_gasto(pedido["pedido"], nome, tipo, usd)
            feitos += 1
            relatorio["itens"].append({"item": nome, "tipo": tipo, "ok": True, "usd": round(usd, 4),
                                       "bytes": len(dados), "segundos_de_espera": round(time.time() - t0)})
            print(f"  ok    {tipo[:-1]} {nome} ({len(dados) / 1e6:.1f} MB, {time.time() - t0:.0f}s)", flush=True)
        except PararTudo as e:
            relatorio["itens"].append({"item": nome, "tipo": tipo, "ok": False, "erro": str(e)})
            salvar("parado", str(e))
            return 5
        except Exception as e:  # noqa: BLE001
            falhas += 1
            relatorio["itens"].append({"item": nome, "tipo": tipo, "ok": False, "erro": str(e)[:500]})
            print(f"  FALHA {tipo[:-1]} {nome}: {str(e)[:300]}", flush=True)
    salvar("ok" if not falhas else "com falhas", f"{feitos} feitos, {falhas} com falha")
    return 0 if not falhas else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "pedidos" / "atual.json"))
