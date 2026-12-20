"""Gera a narracao de cada roteiro em roteiros/*.json que ainda nao tem narracao (ou que mudou).
Saida em narracoes/<nome>/: parte_01.mp3, parte_01.json (tempos por caractere), info.json; erro.txt se der problema.

Roteiro com varias vozes ("vozes_por_bloco": true): cada bloco tem "voz" (papel) e o roteiro tem "elenco"
{papel: voice_id} (e opcionalmente "ajustes" {papel: {estabilidade, similaridade}}). Blocos seguidos da mesma
voz viram uma parte. Cada parte tem a sua propria marca: se so uma fala mudar, so aquela parte e gerada de novo
(o resto e reaproveitado, sem gastar credito)."""
import glob
import hashlib
import json
import time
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


def dividir_por_voz(roteiro):
    """grupos de blocos seguidos com a mesma voz, cada um com no maximo LIMITE caracteres"""
    grupos, atual, tam, voz_atual = [], [], 0, None
    for i, c in enumerate(roteiro["cenas"]):
        v = c.get("voz", "narrador")
        t = len(texto_voz(c)) + 2
        if atual and (v != voz_atual or tam + t > LIMITE):
            grupos.append((voz_atual, atual))
            atual, tam = [], 0
        atual.append(i)
        tam += t
        voz_atual = v
    if atual:
        grupos.append((voz_atual, atual))
    return grupos


def gerar_multivoz(nome, roteiro, cfg, pasta, h):
    """gera parte por parte, reaproveitando as que ja existem com a mesma marca"""
    info_p = f"{pasta}/info.json"
    guardado = {}
    if os.path.exists(info_p):
        try:
            ant = json.load(open(info_p, encoding="utf-8"))
            for p in ant.get("partes", []):
                base = f"{pasta}/{p['arquivo'][:-4]}"
                if p.get("marca") and os.path.exists(base + ".mp3") and os.path.exists(base + ".json"):
                    guardado[p["marca"]] = {ext: open(base + ext, "rb").read() for ext in (".mp3", ".json", ".transcricao.json")
                                            if os.path.exists(base + ext)}
        except Exception:
            pass
    os.makedirs(pasta, exist_ok=True)
    for f in glob.glob(f"{pasta}/*"):
        os.remove(f)
    elenco = roteiro.get("elenco", {})
    ajustes = roteiro.get("ajustes", {})
    info = {"hash": h, "modelo": cfg.get("modelo"), "multivoz": True, "partes": []}
    novos = reuso = 0
    for n, (papel, idx) in enumerate(dividir_por_voz(roteiro), 1):
        voz_id = elenco.get(papel) or cfg.get("voz_id")
        cfg_p = dict(cfg, **ajustes.get(papel, {}))
        texto = "\n\n".join(texto_voz(roteiro["cenas"][i]) for i in idx)
        marca = hashlib.sha256(json.dumps([voz_id, texto, cfg_p.get("modelo"), cfg_p.get("estabilidade"),
                                           cfg_p.get("similaridade")], ensure_ascii=False).encode()).hexdigest()[:16]
        base = f"{pasta}/parte_{n:02d}"
        if marca in guardado:
            for ext, dados in guardado[marca].items():
                open(base + ext, "wb").write(dados)
            modo = json.load(open(base + ".json", encoding="utf-8")).get("modo", "?")
            reuso += 1
        else:
            audio, tempos, modo = eleven.tts(texto, voz_id, cfg_p)
            with open(base + ".mp3", "wb") as fa:
                fa.write(audio)
            json.dump({"texto": texto, "cenas": idx, "voz": papel, "modo": modo, **(tempos or {})},
                      open(base + ".json", "w", encoding="utf-8"), ensure_ascii=False)
            novos += 1
        info["partes"].append({"arquivo": f"parte_{n:02d}.mp3", "cenas": idx, "voz": papel, "voz_id": voz_id, "modo": modo,
                               "caracteres": len(texto), "marca": marca})
        # salva o andamento a cada parte: se cair no meio, o que ja foi gerado e aproveitado na proxima vez
        json.dump(dict(info, incompleto=True), open(info_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"ok: {nome} ({len(info['partes'])} partes: {novos} novas, {reuso} reaproveitadas)")
    return info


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
        try:
            rot_j = json.loads(bruto)
        except Exception:
            rot_j = {}
        multivoz = bool(rot_j.get("vozes_por_bloco"))
        # a narracao so e refeita quando o TEXTO FALADO muda (ajuste visual nao gasta credito)
        try:
            if multivoz:
                so_voz = json.dumps([[c.get("voz", "narrador"), texto_voz(c)] for c in rot_j["cenas"]] +
                                    [rot_j.get("elenco", {}), rot_j.get("ajustes", {})], ensure_ascii=False, sort_keys=True)
            else:
                so_voz = "\n\n".join(texto_voz(c) for c in rot_j["cenas"])
        except Exception:
            so_voz = bruto.decode("utf-8", "replace")
        h = hashlib.sha256(so_voz.encode() + assinatura_cfg.encode()).hexdigest()[:16]
        h_antigo = hashlib.sha256(bruto + assinatura_cfg.encode()).hexdigest()[:16]
        pasta = f"narracoes/{nome}"
        info_p = f"{pasta}/info.json"
        if os.path.exists(info_p):
            try:
                ant = json.load(open(info_p, encoding="utf-8"))
                if not ant.get("erro") and not ant.get("incompleto"):
                    # video ja finalizado/editado: nunca refaz a voz
                    if rot_j.get("narracao_travada"):
                        continue
                    if ant.get("hash") == h:
                        continue
                    if ant.get("hash") == h_antigo:  # info.json do jeito antigo: so atualiza a marca
                        ant["hash"] = h
                        json.dump(ant, open(info_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
                        continue
            except Exception:
                pass
        if multivoz:
            try:
                info = gerar_multivoz(nome, rot_j, cfg, pasta, h)
            except (eleven.FaltaChave, eleven.ErroAPI, Exception) as e:
                open(f"{pasta}/erro.txt", "w", encoding="utf-8").write(f"{type(e).__name__}: {e}\n")
                print(f"erro em {nome}: {e}")
                continue          # info.json fica marcado como incompleto: a proxima rodada continua de onde parou
            json.dump(info, open(info_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            continue
        os.makedirs(pasta, exist_ok=True)
        for f in glob.glob(f"{pasta}/*"):
            os.remove(f)
        info = {"hash": h, "modelo": cfg.get("modelo"), "voz_id": voz, "partes": []}
        try:
            roteiro = rot_j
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


def relatorio_creditos():
    """anota quanto credito da ElevenLabs ja foi usado no mes (sem mostrar a chave)"""
    try:
        sub = eleven.req("GET", "/v1/user/subscription", timeout=30)
        usado, limite = sub.get("character_count"), sub.get("character_limit")
        reset = sub.get("next_character_count_reset_unix")
        quando = time.strftime("%d/%m/%Y", time.gmtime(reset)) if reset else "?"
        txt = f"plano: {sub.get('tier')}\nusado: {usado} de {limite} caracteres\nrenova em: {quando}\n"
        if usado is not None and limite:
            txt += f"sobram: {limite - usado} ({100 * (limite - usado) / limite:.0f}%)\n"
        if sub.get("status"):
            txt += f"situacao: {sub.get('status')}\n"
        if sub.get("has_open_invoices"):
            txt += "fatura em aberto: sim\n"
        if sub.get("voice_limit"):
            txt += f"vozes na conta: {sub.get('voice_slots_used')} de {sub.get('voice_limit')}\n"
    except Exception as e:
        txt = f"nao deu pra ler os creditos: {e}\n"
    os.makedirs("logs", exist_ok=True)
    open("logs/creditos.txt", "w", encoding="utf-8").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
    relatorio_creditos()
