#!/usr/bin/env python3
"""Monta um Short a partir de blocos do video longo, reaproveitando a mesma narracao (sem gastar credito).

uso: cortar_short.py roteiro.json tempos.json narracao.wav "0,21,22,23,24" saida_prefixo [texto_cartao_final]
Gera <prefixo>_roteiro.json, <prefixo>_tempos.json, <prefixo>_narracao.wav e <prefixo>_cortes.txt.

Regras (para o audio NUNCA truncar nem "voltar"):
- blocos seguidos (ex.: 21,22,23,24) viram UM trecho so, sem corte no meio;
- cada corte cai dentro de uma pausa real da voz (achada pela energia do audio, nao pelos tempos
  das palavras, que podem errar alguns decimos de segundo);
- trechos nunca se sobrepoem (nada se repete) e cada borda ganha um fade curto;
- se nao existir pausa onde o corte precisa cair, o script PARA com erro: ai o Short precisa de
  narracao propria (roteiro separado na fabrica).
"""
import json
import sys

import numpy as np
import soundfile as sf

PASSO, JANELA = 0.005, 0.020   # envelope de energia: passo e janela (s)
SILENCIO = 0.06                # energia abaixo de 6% do nivel tipico de fala = pausa
PAUSA_MIN = 0.12               # pausa minima entre frases (fechamento de "t", "p", "c" dura menos que isso)
FADE = 0.012                   # fade em cada borda (s)
ENTRE = 0.30                   # respiro entre trechos no Short (s)
TOLERANCIA = 0.30              # erro possivel dos tempos das palavras (s)


def envelope(audio, sr):
    """energia em janelas de 20 ms a cada ~5 ms; devolve tambem o passo REAL em segundos
    (220 amostras a 44,1 kHz dao 4,989 ms, nao 5 ms: usar 5 ms fixo faz o tempo escorregar
    quase meio segundo no fim de um audio de 3 minutos)"""
    hop, win = int(PASSO * sr), int(JANELA * sr)
    n = max(1, (len(audio) - win) // hop)
    quad = np.square(audio[: n * hop + win].astype(np.float64))  # float64: em float32 a soma acumulada perde precisao
    acum = np.concatenate([[0.0], np.cumsum(quad)])
    idx = np.arange(n) * hop
    return np.sqrt((acum[idx + win] - acum[idx]) / win), hop / sr, win / sr


def pausas(env, t0, t1, limite):
    """lista de (inicio, fim) das pausas entre t0 e t1"""
    e, dt, jan = env
    i0, i1 = max(0, int(t0 / dt)), min(len(e), int(t1 / dt))
    quieto = e[i0:i1] < limite
    res, k = [], 0
    while k < len(quieto):
        if quieto[k]:
            j = k
            while j < len(quieto) and quieto[j]:
                j += 1
            a, b = (i0 + k + 1) * dt, (i0 + j - 1) * dt + jan
            if b - a >= PAUSA_MIN:
                res.append((a, b))
            k = j
        else:
            k += 1
    return res


def energia_em(env, t):
    e, dt, _ = env
    return float(e[min(len(e) - 1, max(0, int(t / dt)))])


def pausa_da_fronteira(env, limite, fim_antes, ini_depois):
    """a pausa entre duas frases: a mais longa perto da fronteira (os tempos das palavras so dizem onde procurar).
    Nunca escolhe uma pausa de efeito DENTRO de uma frase: ela tem de comecar depois do fim da frase de antes
    e terminar antes do comeco da frase de depois (com folga para o erro dos tempos)."""
    meio = (fim_antes + ini_depois) / 2
    ps = [p for p in pausas(env, meio - 0.8, meio + 0.8, limite)
          if p[1] >= fim_antes - TOLERANCIA and p[0] <= ini_depois + TOLERANCIA]
    if not ps:
        return None
    def nota(p):
        dist = 0.0 if p[0] <= meio <= p[1] else min(abs(p[0] - meio), abs(p[1] - meio))
        return (p[1] - p[0]) - 0.5 * dist
    return max(ps, key=nota)


def corte_inicio(env, limite, fim_antes, ini):
    """ponto de corte antes da primeira palavra do trecho"""
    if fim_antes is None:
        return 0.0
    p = pausa_da_fronteira(env, limite, fim_antes, ini)
    if not p:
        raise SystemExit(f"sem pausa antes de {ini:.2f}s: esse Short precisa de narracao propria")
    return max(p[0], p[1] - 0.06)          # deixa 60 ms de silencio antes da fala


def corte_fim(env, limite, fim, ini_depois, dur_total):
    """ponto de corte depois da ultima palavra do trecho"""
    if ini_depois is None:
        return dur_total
    p = pausa_da_fronteira(env, limite, fim, ini_depois)
    if not p:
        raise SystemExit(f"sem pausa depois de {fim:.2f}s: esse Short precisa de narracao propria")
    return p[0] + min(0.10, (p[1] - p[0]) / 2)   # guarda a cauda da ultima silaba, sem chegar na proxima


def main():
    rot_p, tem_p, wav, blocos_txt, pref = sys.argv[1:6]
    cartao = sys.argv[6] if len(sys.argv) > 6 else "VÍDEO COMPLETO NO CANAL"
    roteiro = json.load(open(rot_p, encoding="utf-8"))
    pal = json.load(open(tem_p, encoding="utf-8"))["palavras"]
    blocos = [int(x) for x in blocos_txt.split(",")]
    audio, sr = sf.read(wav, dtype="float32")
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    dur_total = len(audio) / sr
    env = envelope(audio, sr)
    limite = SILENCIO * np.percentile(env[0], 75)

    # blocos seguidos viram um trecho so
    trechos = []
    for b in blocos:
        if trechos and b == trechos[-1][-1] + 1:
            trechos[-1].append(b)
        else:
            trechos.append([b])

    pedacos = [np.zeros(int(0.25 * sr), np.float32)]
    t = 0.25
    novas, cenas, relatorio, fim_anterior = [], [], [], -1.0
    fade = np.linspace(0.0, 1.0, int(FADE * sr), dtype=np.float32)
    k_cena = 0
    for trecho in trechos:
        ps = [p for p in pal if p["cena"] in trecho]
        antes = [p for p in pal if p["cena"] == trecho[0] - 1]
        depois = [p for p in pal if p["cena"] == trecho[-1] + 1]
        a = corte_inicio(env, limite, antes[-1]["fim"] if antes else None, ps[0]["ini"])
        z = corte_fim(env, limite, ps[-1]["fim"], depois[0]["ini"] if depois else None, dur_total)
        if a <= fim_anterior or z <= a:
            raise SystemExit(f"trechos se sobrepoem ({a:.2f}s <= {fim_anterior:.2f}s): nada pode repetir")
        fim_anterior = z
        seg = audio[int(a * sr): int(z * sr)].copy()
        seg[: len(fade)] *= fade
        seg[-len(fade):] *= fade[::-1]
        borda = [max(energia_em(env, x - 0.015), energia_em(env, x)) / limite for x in (a, z)]
        relatorio.append(f"blocos {trecho[0]}-{trecho[-1]}: corte {a:.3f}s -> {z:.3f}s "
                         f"(energia nas bordas: {borda[0]:.2f} e {borda[1]:.2f} do limite de silencio)")
        mapa_cena = {b: k_cena + i for i, b in enumerate(trecho)}
        for p in ps:
            ini = min(max(0.0, p["ini"] - a), z - a)
            fim = min(max(ini, p["fim"] - a), z - a)
            novas.append({"w": p["w"], "cena": mapa_cena[p["cena"]], "ini": round(t + ini, 3), "fim": round(t + fim, 3)})
        for i, b in enumerate(trecho):
            c = dict(roteiro["cenas"][b])
            c["secao"] = "inicio" if (k_cena + i) == 0 else None
            cenas.append(c)
        k_cena += len(trecho)
        pedacos += [seg, np.zeros(int(ENTRE * sr), np.float32)]
        t += len(seg) / sr + ENTRE

    sf.write(pref + "_narracao.wav", np.concatenate(pedacos), sr)
    json.dump({"duracao_audio": t, "palavras": novas}, open(pref + "_tempos.json", "w", encoding="utf-8"), ensure_ascii=False)
    json.dump({"titulo": roteiro.get("titulo"), "formato": "vertical", "cenas": cenas,
               "fim_card": {"texto": cartao, "duracao": 2.4, "cor": "#ff3b3b"}},
              open(pref + "_roteiro.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(pref + "_cortes.txt", "w", encoding="utf-8").write("\n".join(relatorio) + "\n")
    print("\n".join(relatorio))
    print(f"short com {len(blocos)} blocos em {len(trechos)} trecho(s), {t + 2.8:.1f}s")


if __name__ == "__main__":
    main()
