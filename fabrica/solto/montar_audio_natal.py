#!/usr/bin/env python3
"""Junta a narracao com varias vozes do documentario de Natal num audio so, com as pausas certas.
Corta cada bloco da sua parte (pelos tempos por caractere da ElevenLabs), poe pausas (troca de voz, capitulo, respiro
dramatico), aplica efeito no anjo (eco de sala grande) e no coro do Gloria, iguala o volume das vozes e grava:
  voz.wav  e  tempos.json (blocos com inicio/fim e palavras com tempo, ja com a grafia certa pra legenda)
uso: montar_audio_natal.py roteiro.json pasta_narracao pasta_saida"""
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

import numpy as np
import soundfile as sf

SR = 48000
TAG = re.compile(r"\[[^\]]*\]")
PAUSA_VOZ = 0.42          # entre falas de vozes diferentes
PAUSA_CAPITULO = 2.3      # antes de um capitulo novo (entra o titulo do capitulo)
PAUSAS_EXTRA = {77: 0.6, 78: 0.4, 138: 0.9, 139: 0.7, 146: 0.6, 147: 0.5, 151: 0.4, 155: 1.0, 128: 0.5, 110: 0.3}


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)


def decodificar(mp3):
    bruto = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", mp3, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                           capture_output=True, check=True).stdout
    return np.frombuffer(bruto, np.float32).copy()


def filtrar(x, filtro):
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, "a.wav"), os.path.join(d, "b.wav")
        sf.write(a, x, SR, subtype="FLOAT")
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", a, "-af", filtro, "-ar", str(SR), "-ac", "1", b], check=True)
        y, _ = sf.read(b, dtype="float32")
    return y


def loudness(x):
    with tempfile.TemporaryDirectory() as d:
        a = os.path.join(d, "a.wav")
        sf.write(a, x, SR, subtype="FLOAT")
        err = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", a, "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])


def palavras_com_offset(texto):
    """palavras do texto falado (sem as marcacoes [excited] etc.) com a posicao de cada caractere"""
    out = []
    for m in re.finditer(r"\S+", texto):
        w = m.group(0)
        if TAG.fullmatch(w) or (w.startswith("[") and "]" in w):
            continue
        if not norm(w):
            continue
        out.append((w, m.start(), m.end()))
    return out


def main():
    rot_p, pasta, saida = sys.argv[1:4]
    os.makedirs(saida, exist_ok=True)
    rot = json.load(open(rot_p, encoding="utf-8"))
    cenas = rot["cenas"]
    info = json.load(open(os.path.join(pasta, "info.json"), encoding="utf-8"))
    blocos = {}          # i -> dict(audio, palavras rel., voz)
    for parte in info["partes"]:
        base = os.path.join(pasta, parte["arquivo"][:-4])
        tj = json.load(open(base + ".json", encoding="utf-8"))
        al = tj.get("alignment") or {}
        chars = al.get("characters", [])
        ini = al.get("character_start_times_seconds", [])
        fim = al.get("character_end_times_seconds", [])
        texto = tj["texto"]
        if "".join(chars) != texto:
            # alinha os caracteres da API com o texto enviado (por seguranca)
            sm = difflib.SequenceMatcher(None, texto, "".join(chars), autojunk=False)
            mapa = {}
            for a, b, n in sm.get_matching_blocks():
                for k in range(n):
                    mapa[a + k] = b + k
            idx = [mapa.get(k) for k in range(len(texto))]
        else:
            idx = list(range(len(texto)))
        audio = decodificar(base + ".mp3")
        dur_parte = len(audio) / SR
        pos = 0
        for i in tj["cenas"]:
            tv = cenas[i].get("fala_voz") or cenas[i]["fala"]
            a0 = texto.index(tv, pos)
            pos = a0 + len(tv)
            ws = []
            for w, s0, s1 in palavras_com_offset(tv):
                ks = [idx[a0 + k] for k in range(s0, s1) if idx[a0 + k] is not None]
                if not ks:
                    continue
                ws.append((w, ini[ks[0]], fim[ks[-1]]))
            if not ws:
                sys.exit(f"bloco {i} sem tempos")
            blocos[i] = {"t0": ws[0][1], "t1": ws[-1][2], "palavras": ws, "parte": parte["arquivo"], "voz": parte["voz"],
                         "audio": audio, "dur_parte": dur_parte}
    faltam = [i for i in range(len(cenas)) if i not in blocos]
    if faltam:
        sys.exit(f"faltam blocos na narracao: {faltam}")

    # ---- corta cada bloco com folga (sem invadir o vizinho da mesma parte)
    segs = []
    for i in range(len(cenas)):
        b = blocos[i]
        ant = blocos.get(i - 1) if i > 0 and blocos[i - 1]["parte"] == b["parte"] else None
        prox = blocos.get(i + 1) if i + 1 < len(cenas) and blocos[i + 1]["parte"] == b["parte"] else None
        pre = 0.07 if ant is None else min(0.07, (b["t0"] - ant["t1"]) / 2)
        pos_ = 0.28 if prox is None else min(0.28, (prox["t0"] - b["t1"]) / 2)
        a = max(0.0, b["t0"] - pre)
        z = min(b["dur_parte"], b["t1"] + pos_)
        x = b["audio"][int(a * SR):int(z * SR)].copy()
        n = min(len(x), int(0.012 * SR))         # micro fade para nao estalar
        if n > 1:
            x[:n] *= np.linspace(0, 1, n)
            x[-n:] *= np.linspace(1, 0, n)
        natural = None if ant is None else b["t0"] - ant["t1"]
        segs.append({"i": i, "x": x, "offset": b["t0"] - a, "voz": b["voz"], "natural": natural})

    # ---- efeitos: anjo com eco de sala grande; Gloria com coro; sonho com mais eco
    for s in segs:
        i = s["i"]
        if s["voz"] == "anjo":
            sonho = i in (42, 135)
            if i == 93:
                filtro = ("chorus=0.6:0.9:55|70|42:0.45|0.38|0.34:0.22|0.33|0.27:2|2.6|1.7,"
                          "aecho=0.8:0.8:90|170|260:0.32|0.22|0.14,highpass=f=90")
            elif sonho:
                filtro = "aecho=0.8:0.82:120|240|360:0.3|0.2|0.12,highpass=f=100"
            else:
                filtro = "aecho=0.8:0.85:70|140:0.22|0.12,highpass=f=80"
            cauda = np.zeros(int(0.6 * SR), np.float32)
            s["x"] = filtrar(np.concatenate([s["x"], cauda]), filtro)
            # tira o silencio que sobrou no fim da cauda
            env = np.abs(s["x"])
            vivos = np.where(env > 0.004)[0]
            if len(vivos):
                s["x"] = s["x"][:min(len(s["x"]), vivos[-1] + int(0.08 * SR))]

    # ---- iguala o volume de cada voz ao do narrador
    por_voz = {}
    for s in segs:
        por_voz.setdefault(s["voz"], []).append(s["x"])
    alvo = loudness(np.concatenate(por_voz["narrador"]))
    ganhos = {}
    for v, xs in por_voz.items():
        try:
            L = loudness(np.concatenate(xs + [np.zeros(SR, np.float32)]))
            ganhos[v] = float(np.clip(alvo - L, -6, 6)) if v != "narrador" else 0.0
        except Exception:
            ganhos[v] = 0.0
    print("ganhos por voz (dB):", {k: round(v, 1) for k, v in ganhos.items()})
    for s in segs:
        if ganhos[s["voz"]]:
            s["x"] = s["x"] * (10 ** (ganhos[s["voz"]] / 20))

    # ---- monta a linha do tempo com as pausas
    t = 0.8                                    # respiro antes da primeira fala
    pedacos = [np.zeros(int(t * SR), np.float32)]
    saida_blocos = []
    voz_ant = None
    for s in segs:
        i = s["i"]
        c = cenas[i]
        if i > 0:
            if c.get("secao") and c.get("secao") != "abertura":
                gap = PAUSA_CAPITULO
            elif s["voz"] != voz_ant:
                gap = PAUSA_VOZ
            elif s["natural"] is not None:
                gap = float(np.clip(s["natural"], 0.5, 1.0))
            else:
                gap = PAUSA_VOZ
            gap += PAUSAS_EXTRA.get(i, 0.0)
            # o corte ja trouxe um pedaco de silencio; desconta para a pausa ficar do tamanho certo
            ja = (s["offset"]) + (saida_blocos[-1]["_cauda"] if saida_blocos else 0)
            g = max(0.0, gap - ja)
            pedacos.append(np.zeros(int(g * SR), np.float32))
            t += g
        b = blocos[i]
        ini_bloco = t + s["offset"]
        ws = [(w, ini_bloco + (a - b["t0"]), ini_bloco + (z - b["t0"])) for w, a, z in b["palavras"]]
        # palavras da legenda com a grafia do roteiro (a voz pode ter recebido "Mac Gauan" no lugar de "McGowan")
        leg = [w for w in c["fala"].split() if norm(w)]
        falas_v = [w for w, _, _ in ws]
        sm = difflib.SequenceMatcher(None, [norm(w) for w in falas_v], [norm(w) for w in leg], autojunk=False)
        palavras = []
        for op, a1, a2, b1, b2 in sm.get_opcodes():
            if b2 == b1:
                continue
            if a2 == a1:                       # palavra so na legenda: encaixa no tempo da anterior
                tt = palavras[-1]["fim"] if palavras else ws[0][1]
                for k in range(b1, b2):
                    palavras.append({"w": leg[k], "ini": tt, "fim": tt + 0.05})
                continue
            t_a, t_z = ws[a1][1], ws[a2 - 1][2]
            n = b2 - b1
            for k in range(n):
                palavras.append({"w": leg[b1 + k], "ini": round(t_a + (t_z - t_a) * k / n, 3), "fim": round(t_a + (t_z - t_a) * (k + 1) / n, 3)})
        pedacos.append(s["x"].astype(np.float32))
        dur_seg = len(s["x"]) / SR
        fim_fala = ws[-1][2]
        saida_blocos.append({"i": i, "voz": s["voz"], "secao": c.get("secao"), "ref": c.get("ref"),
                             "t0": round(ws[0][1], 3), "t1": round(fim_fala, 3), "palavras": palavras,
                             "_cauda": (t + dur_seg) - fim_fala})
        t += dur_seg
        voz_ant = s["voz"]
    pedacos.append(np.zeros(int(4.0 * SR), np.float32))     # final: musica e "Feliz Natal" respiram
    voz = np.concatenate(pedacos)
    pico = float(np.max(np.abs(voz)))
    if pico > 0.98:
        voz *= 0.98 / pico
    sf.write(os.path.join(saida, "voz.wav"), voz, SR, subtype="PCM_16")
    for b in saida_blocos:
        b.pop("_cauda", None)
    json.dump({"dur": round(len(voz) / SR, 3), "blocos": saida_blocos, "ganhos": ganhos},
              open(os.path.join(saida, "tempos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"ok: {len(voz) / SR / 60:.1f} min, {len(saida_blocos)} blocos")


if __name__ == "__main__":
    main()
