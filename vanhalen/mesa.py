"""Mesa de som do VanHalen: le o mapa de som de um video e entrega o audio pronto, igual para YouTube, Instagram e TikTok.

python vanhalen/mesa.py som/<video>.json pasta-de-saida [video.mp4]

Saem: final.wav, voz.wav, trilha.wav, ambiente.wav, efeitos.wav, mesa.json (o que foi feito) e, se houver video, o MP4 com o som novo
(a imagem e copiada sem mexer). Depois da mesa vem sempre o laudo: python vanhalen/laudo.py pasta-de-saida
O mapa esta explicado no LEIA-ME.md."""
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voz as V  # noqa: E402
from ambiente import LUGARES, Ares  # noqa: E402
from base import (SR, aplica_ms, ataque_solta, beiras, compressor, db, duracao, filtra, grava, grave_linear, le, lin, limitador, lra, lufs, na_sala, pan,  # noqa: E402
                  pico_real, poe, rms_ms, _janela, _k_blocos, _L)
from efeitos import Efeitos  # noqa: E402
from musica import compoe  # noqa: E402

ALVO, TETO = -14., -1.5     # volume final em LUFS e pico real maximo em dBTP
FOLGA_TRILHA = 17.          # quantos dB a trilha fica abaixo da fala
AMBIENTE = -8.              # do volume cru do lugar (-24 LUFS) ate o lugar dele na mesa
JEITOS = {"narracao", "cena", "clipe", "telefone", "radio", "pensamento", "alto-falante"}


def _lugar_em(mapa, t):
    for a in mapa.get("ambientes", []):
        if a["de"] <= t < a["ate"]:
            return a["nome"]
    return None


def _jeito(x, j, sala, molhado):
    if j == "telefone":
        x = filtra(x, ("hp", 330, .8), ("hp", 330, .8), ("lp", 3300, .8), ("lp", 3300, .8), ("pico", 1500, .8, 4.))
        x = np.tanh(x * 9).astype(np.float32) / 9 * 1.5
    elif j == "radio":
        x = filtra(x, ("hp", 420, .8), ("hp", 420, .8), ("lp", 3000, .7), ("pico", 1800, 1., 5.))
        x = np.tanh(x * 16).astype(np.float32) / 11
        x = x + filtra(np.random.default_rng(3).normal(0, .004, len(x)).astype(np.float32), ("bp", 2000, .5))
    elif j == "alto-falante":
        x = filtra(x, ("hp", 170, .8), ("lp", 7500, .7), ("pico", 2200, .8, 3.))
        sala, molhado = sala or "auditorio", -7 if molhado is None else molhado
    elif j == "pensamento":
        x = filtra(x, ("lp", 6500, .7), ("grave", 250, .7, -2.))
        sala, molhado = "igreja", -13 if molhado is None else molhado
    return x, sala, molhado


def monta_voz(mapa, base, dur, rel):
    """cada pessoa ganha uma correcao de timbre so dela, medida em todas as falas juntas"""
    pista = np.zeros((int(round(dur * SR)), 2), np.float32)
    cru, grupo = {}, {}
    for v in mapa.get("vozes", []):
        if v.get("jeito", "narracao") not in JEITOS:
            raise ValueError(f"jeito de voz desconhecido: {v['jeito']}")
        ch = (v.get("quem", "narrador"), v["arquivo"])
        if ch not in cru:
            x = le(os.path.join(base, v["arquivo"]), mono=True)
            if v.get("limpa", v["arquivo"].lower().endswith((".mp4", ".mov"))):
                x = V.so_fala(V.tira_ruido(x))
            cru[ch] = x
            grupo.setdefault(ch[0], []).append(x)
    curva = {}
    for q, L in grupo.items():
        y = V.filtra(np.concatenate(L), ("hp", 72, .54), ("hp", 72, 1.31))
        curva[q] = V.curva(V.iguala(y)[0])
    # o arquivo inteiro passa junto pela cadeia: a diferenca de emocao entre uma cena e outra continua viva
    pronta, medida = {}, {}
    for ch, x in cru.items():
        medida[ch] = {}
        pronta[ch] = V.trata(x, eq=curva[ch[0]], relato=medida[ch])
    falas = []
    for v in mapa.get("vozes", []):
        j, q, t = v.get("jeito", "narracao"), v.get("quem", "narrador"), float(v["em"])
        ch = (q, v["arquivo"])
        d = medida[ch]
        x = pronta[ch][int(v.get("de", 0) * SR): int(v["ate"] * SR) if v.get("ate") else None]
        y = beiras(x, .004, .03)
        lug = _lugar_em(mapa, t + .1)
        sala = v.get("sala", LUGARES[lug]["sala"] if j in ("cena", "clipe") and lug else None)
        molhado = v.get("molhado")
        y, sala, molhado = _jeito(y, j, sala, molhado)
        if j in ("telefone", "radio", "pensamento", "alto-falante"):
            y = y * float(lin(V.SAIDA - lufs(y)))
        longe = float(v.get("longe", 0))
        if longe:
            y = filtra(y, ("lp", 15000 * .25 ** longe, .7)) * float(lin(-7 * longe))
        F = [(round(t + a, 3), round(t + b, 3)) for a, b in V.frases(y)]
        y = na_sala(y, sala, (-19 + 9 * longe) if molhado is None else molhado) if sala else np.repeat(y[:, None], 2, 1)
        y = pan(y, v.get("lado", 0)) * float(lin(v.get("nivel", 0)))
        poe(pista, y, t)
        falas.append(dict(quem=q, jeito=j, em=round(t, 3), dur=round(len(x) / SR, 3), sala=sala, frases=F, arquivo=v["arquivo"], de=v.get("de", 0), **d))
        if t + len(x) / SR > dur + .02:
            rel["avisos"].append(f"a fala de {q} em {t:.2f} s passa do fim do video")
    rel["vozes"], rel["timbres"] = falas, {q: [round(float(k), 1) for k in c] for q, c in curva.items()}
    return pista


def quando_fala(v, piso=-46., adianta=.2, segura=.42):
    """1 enquanto alguem fala (chega adianta segundos antes, segura nas pausas curtas), um valor por ms"""
    f = rms_ms(v, 30) > piso
    k = len(f)
    idx = np.flatnonzero(f)
    y = np.zeros(k, bool)
    if len(idx):
        q = np.flatnonzero(np.diff(idx) > 90)
        for a, b in zip(np.concatenate([[idx[0]], idx[q + 1]]), np.concatenate([idx[q], [idx[-1]]])):
            if b - a > 40:
                y[max(0, a - int(adianta * 1000)): min(k, b + int(segura * 1000))] = True
    return y


def _liso(alvo, desce, sobe):
    """curva em dB (negativa) que desce rapido e volta devagar, sem quina"""
    y = -ataque_solta(-alvo, desce, sobe, 0.)
    j = np.hanning(121)
    return np.convolve(np.pad(y, 60, "edge"), j / j.sum(), "valid")


def abre_espaco(cama, reduz, corpo=.8, brilho=.7):
    """abaixa a cama principalmente na faixa da fala: o grave e o brilho cedem menos, e a trilha continua inteira"""
    lo = grave_linear(cama, 230)
    hi = cama - grave_linear(cama, 5200, 513)
    mid = cama - lo - hi
    return aplica_ms(lo, reduz * corpo) + aplica_ms(mid, reduz) + aplica_ms(hi, reduz * brilho)


def silaba(voz, cama, alvo=7., teto=5.):
    """ultima protecao, para uso raro: um toque da cama em cima de uma silaba forte cede so naquele instante.
    Se agisse o tempo todo, a trilha tremeria no ritmo da fala."""
    f = (("hp", 350, .7), ("lp", 4200, .7))
    a, b = rms_ms(filtra(voz, *f), 45), rms_ms(filtra(cama, *f), 45)
    forte = a > np.percentile(a[a > -45], 90) - 11 if (a > -45).any() else a > 0
    q = np.where(forte, np.clip(alvo - (a - b), 0, teto), 0.)
    q = ataque_solta(np.maximum.reduce([np.roll(q, -k) for k in (0, 15, 30, 45)]), 18, 220, 0.)
    return aplica_ms(cama, -q), q


def mixa(mapa, base, saida=None):
    """devolve (dicionario de pistas, relatorio)"""
    dur = float(mapa["duracao"])
    n = int(round(dur * SR))
    s = int(mapa.get("semente", 1))
    rel = dict(video=mapa.get("video"), duracao=dur, avisos=[])
    # 1. voz
    voz = monta_voz(mapa, base, dur, rel)[:n]
    fala = quando_fala(voz)
    # 2. trilha
    info = []
    propria = [t for t in mapa.get("trilha", []) if "clima" in t]
    pronta = [t for t in mapa.get("trilha", []) if "arquivo" in t]
    trilha = compoe(propria, dur, mapa.get("canal", "dark"), s, info)[:n] if propria else np.zeros((n, 2), np.float32)
    for t in pronta:
        x = le(os.path.join(base, t["arquivo"]))[int(t.get("inicio", 0) * SR):]
        x = beiras(x[: int((t["ate"] - t["de"]) * SR)], t.get("entra", .05), t.get("sai", 1.2))
        poe(trilha, x, t["de"], float(lin(-20 + t.get("nivel", 0) - lufs(x))))
    trilha = filtra(trilha, ("grave", 85, .7, -3.), ("pico", 2800, .6, -1.5))
    rel["trilha"] = info
    # 3. ambientes: entram um pouco antes do corte e se cruzam
    ares, fx = Ares(s), Efeitos(s)
    amb = np.zeros((n, 2), np.float32)
    A = mapa.get("ambientes", [])
    solto = lambda y, nome, t, g, lado: poe(y, pan(fx.som(nome, longe=.6)[0], lado), t, float(lin(g + 4)))  # noqa: E731
    for k, a in enumerate(A):
        antes = 0. if a["de"] <= .05 else a.get("antecipa", .28)
        colado = any(abs(b["de"] - a["ate"]) < .05 for b in A)
        de, ate = a["de"] - antes, min(a["ate"] + (.3 if colado else a.get("sai", .5)), dur)
        x = ares.faz(a["nome"], ate - de, solto)
        x = beiras(x, 0.004 if de <= .05 else a.get("entra", .55), .008 if ate >= dur - .01 else (.6 if colado else a.get("sai", .5)))
        if a["nome"] not in ("espaco", "nave", "mar", "tempestade"):
            x = filtra(x, ("hp", 75, .7))
        poe(amb, x, de, float(lin(AMBIENTE + a.get("nivel", 0))))
    # 4. efeitos
    efe = np.zeros((n, 2), np.float32)
    for e in mapa.get("efeitos", []):
        k = {q: e[q] for q in ("var", "tom", "longe", "dur", "exato") if q in e}
        sala = e.get("sala", "auto")
        if sala == "auto":
            lug = _lugar_em(mapa, e["t"] + .01)
            sala = LUGARES[lug]["sala"] if lug and e.get("cena", True) else None
        fx.poe(efe, e["nome"], float(e["t"]), e.get("nivel", 0), e.get("lado", 0), sala=sala, **k)
    for e in mapa.get("som_direto", []):   # barulho de verdade que ja esta no clipe e vale a pena manter
        x = le(os.path.join(base, e["arquivo"]))[int(e.get("de", 0) * SR): int(e["ate"] * SR) if e.get("ate") else None]
        poe(efe, beiras(x, .01, .05), e["em"], float(lin(e.get("nivel", 0) - 12)))
    rel["efeitos"] = fx.feitos
    # 5. quem abre espaco para quem
    k = len(fala)
    f1 = fala.astype(float)
    nivel = _L(_janela(_k_blocos(trilha), 20)) if trilha.any() else np.full(2, -99.)
    nivel = np.interp(np.arange(k), np.arange(len(nivel)) * 100 + 1000, nivel)
    alvo = -np.clip(nivel - (V.SAIDA + 3 - FOLGA_TRILHA + mapa.get("trilha_nivel", 0)), 3, 15) * f1
    red = _liso(alvo, 70, 420)
    trilha = abre_espaco(trilha, red)
    sem = rms_ms(trilha, 800)[::1] < -52          # cena sem trilha: o lugar aparece mais
    sem = np.convolve(np.pad(sem[:k].astype(float), (0, max(0, k - len(sem)))), np.hanning(1201) / np.hanning(1201).sum(), "same")[:k]
    amb = abre_espaco(amb, _liso(-5. * f1, 110, 500) + 3. * sem, .8, .9)
    efe = abre_espaco(efe, _liso(-2.5 * f1, 60, 250), .3, .8)
    # 6. silencios de proposito
    for z in mapa.get("silencios", []):
        g = np.zeros(k)
        a, b = int(z["de"] * 1000), int(z["ate"] * 1000)
        g[a:b] = 1
        g = np.convolve(np.pad(g, 12, "edge"), np.hanning(27)[1:-1] / np.hanning(27).sum(), "valid")[:k]
        trilha = aplica_ms(trilha, -60 * g)
        amb = aplica_ms(amb, (-60 if z.get("total") else -9) * g)
        if not z.get("efeitos", True):
            efe = aplica_ms(efe, -60 * g)
    # 7. silaba por silaba
    cama = trilha + amb + efe
    _, q = silaba(voz, cama, mapa.get("silaba", 7.))
    trilha, amb, efe = (aplica_ms(p, -q * w) for p, w in ((trilha, 1.), (amb, 1.), (efe, .8)))
    rel["silaba"] = dict(cedeu_mais_de_1dB=round(float((q > 1).mean() * 100), 1))
    # 8. final: a mesa inteira respira com a historia (mais baixa no misterio, mais aberta no auge)
    onda = np.zeros(k)
    for t in propria:
        f = t.get("forca", .5)
        a, b = f if isinstance(f, (list, tuple)) else (f, f)
        i, j = int(t["de"] * 1000), min(k, int(t["ate"] * 1000))
        if j > i:
            onda[i:j] = (np.linspace(a, b, j - i) - .55) * mapa.get("respiro", 4.)
    j = np.hanning(1601)
    onda = np.convolve(np.pad(onda, 800, "edge"), j / j.sum(), "valid")
    pistas = dict(voz=voz, trilha=trilha, ambiente=amb, efeitos=efe)
    del voz, trilha, amb, efe, cama
    soma = pistas["voz"] + pistas["trilha"]
    soma += pistas["ambiente"]
    soma += pistas["efeitos"]
    _, c = compressor(soma, lufs(soma) + 3, 1.4, 35, 280, 10, maximo=1.5)
    curva = onda - c[:k] if len(c) >= k else onda[: len(c)] - c
    ganho = ALVO - lufs(soma)
    for _ in range(5):
        y, lim = limitador(aplica_ms(soma, ganho + curva), TETO)
        erro = ALVO - lufs(y)
        if abs(erro) < .05:
            break
        ganho += erro
    del soma
    # o fim some em vez de ser cortado. Em Short que emenda no comeco, use "fim": 0.05
    ult = max([b for v in rel["vozes"] for _, b in v["frases"]] or [0.])
    fim = max(int(.012 * SR), int(min(mapa.get("fim", .7), max(0., dur - ult - .05)) * SR))
    some = (np.cos(np.linspace(0, np.pi / 2, fim)) ** 2).astype(np.float32)[:, None]
    y[-fim:] *= some
    P = {}
    for p in list(pistas):
        P[p] = aplica_ms(pistas.pop(p), ganho + curva)
        P[p][-fim:] *= some
    P["final"] = y
    rel["final"] = dict(lufs=round(lufs(y), 2), lra=round(lra(y), 1), pico=round(pico_real(y), 2), limitador=round(lim, 1), ganho=round(float(ganho), 1))
    if saida:
        os.makedirs(saida, exist_ok=True)
        for p, x in P.items():
            grava(os.path.join(saida, p + ".wav"), x)
        json.dump(mapa, open(os.path.join(saida, "mapa.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(rel, open(os.path.join(saida, "mesa.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return P, rel


def junta(video, wav, saida, taxa="384k"):
    """poe o som no video sem tocar na imagem"""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", wav, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", taxa, "-ar", "48000", "-ac", "2",
                    "-movflags", "+faststart", saida], check=True)


def main():
    arq, saida = sys.argv[1], sys.argv[2]
    video = sys.argv[3] if len(sys.argv) > 3 else None
    mapa = json.load(open(arq, encoding="utf-8"))
    if video:
        d = duracao(video)
        if abs(d - mapa.get("duracao", d)) > .05:
            print(f"aviso: o mapa diz {mapa['duracao']:.2f} s e o video tem {d:.2f} s; vale o video")
        mapa["duracao"] = d
    base = mapa.get("raiz") or os.path.dirname(os.path.dirname(os.path.abspath(arq)))
    _, rel = mixa(mapa, base, saida)
    if video:
        junta(video, os.path.join(saida, "final.wav"), os.path.join(saida, "pronto.mp4"))
    print(json.dumps(rel["final"], ensure_ascii=False), "avisos:", rel["avisos"])


if __name__ == "__main__":
    main()
