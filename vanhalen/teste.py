"""Prova da mesa: mixa um trecho curto e depois estraga o resultado de 14 jeitos. O laudo tem de pegar todos.
Rode depois de mexer em qualquer programa daqui: python vanhalen/teste.py   (uns 3 minutos, nao gasta credito)"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import laudo as L  # noqa: E402
import mesa as M  # noqa: E402
from base import SR, grava, le, limitador, lin, lra, lufs, pico_real, poe  # noqa: E402
from rascunho import rascunho  # noqa: E402

RAIZ = os.path.dirname(AQUI)
i = lambda t: int(round(t * SR))  # noqa: E731


def mapa_de_prova():
    m = rascunho("bichos-sumidos", RAIZ, so=(4, 7), comeca=.5)
    C = m["cenas"]
    a, b, d = C[1]["em"] - .1, C[3]["em"] - .1, m["duracao"]
    m["ambientes"] = [dict(nome="caatinga", de=0, ate=a), dict(nome="nascente", de=a, ate=d, nivel=1)]
    m["trilha"] = [dict(clima="curioso", de=0, ate=b, forca=[.4, .7], marcos=[a], fecho="seco"), dict(clima="emocao", de=C[3]["ate"], ate=d, forca=.5, fecho="nota")]
    m["efeitos"] = [dict(nome="baque", t=a, cena=False), dict(nome="camera", t=C[3]["ate"] + .5, var=1, nivel=3)] + [dict(nome="passo-folhas", t=round(C[2]["em"] + 3 + k * .52, 2), nivel=2, lado=-.3 + .1 * k) for k in range(5)]
    m["raiz"] = RAIZ
    m["duracao"] = round(m["duracao"] * 24) / 24 + 1 / 24 - 1e-7   # duracao quebrada, como a de um video de 24 quadros
    return m


def main():
    erro = 0

    def confere(nome, ok, info=""):
        nonlocal erro
        erro += not ok
        print(("ok    " if ok else "FALHOU"), nome, info)

    # 1. medidores contra o ffmpeg
    rng = np.random.default_rng(1)
    t = np.arange(SR * 12) / SR
    x = (np.stack([np.sin(2 * np.pi * 440 * t), np.sin(2 * np.pi * 443 * t)], 1) * (.05 + .2 * (np.sin(t) > 0))[:, None] + rng.normal(0, .01, (len(t), 2))).astype(np.float32)
    with tempfile.TemporaryDirectory() as T:
        grava(T + "/a.wav", x)
        e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", T + "/a.wav", "-af", "ebur128=framelog=quiet:peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        v = [float(e.split(k)[-1].split()[0]) for k in ("I:", "LRA:", "Peak:")]
    confere("medidores iguais aos do ffmpeg", abs(lufs(x) - v[0]) < .15 and abs(lra(x) - v[1]) < .9 and abs(pico_real(x) - v[2]) < .25, f"{lufs(x):.1f}/{v[0]} {lra(x):.1f}/{v[1]} {pico_real(x):.1f}/{v[2]}")
    y, _ = limitador(x * 6, -1.5)
    confere("limitador respeita o teto", pico_real(y) <= -1.45, f"{pico_real(y):.2f}")

    # 2. mixagem boa sai liberada
    S = tempfile.mkdtemp()
    m = mapa_de_prova()
    P0, rel = M.mixa(m, RAIZ, S)
    d = L.examina(S)
    confere("mixagem boa sai LIBERADA", d["veredito"] == "LIBERADO", json.dumps([q["o_que"] for q in d["achados"]], ensure_ascii=False))
    confere("volume e pico no alvo", abs(rel["final"]["lufs"] + 14) < .1 and rel["final"]["pico"] <= -1.4, str(rel["final"]))
    n = len(P0["final"])
    C, f = m["cenas"], m["cenas"][3]["ate"]
    tb = m["efeitos"][0]["t"]

    def fim_cortado(P, r): P["voz"][i(f - .5):] = 0
    def repete(P, r):
        a = i(C[2]["em"] + 2)
        P["voz"][a + i(.6):a + i(6)] = P["voz"][a:a + i(5.4)].copy()
    def desloca(P, r): P["voz"] = np.roll(P["voz"], i(.3), 0)
    def cedo(P, r):
        k = P["efeitos"][i(tb - .1):i(tb + 1.5)].copy()
        P["efeitos"][i(tb - .1):i(tb + 1.5)] = 0
        P["efeitos"][i(tb - 1.3):i(tb + .3)] += k
    def mudo(P, r):
        for p in ("voz", "trilha", "ambiente", "efeitos"):
            P[p][i(C[3]["ate"] + .9):i(C[3]["ate"] + 1.45)] = 0
    def fala_baixa(P, r): P["voz"][i(C[1]["em"]):i(C[1]["em"] + 3)] *= .27
    def trilha_alta(P, r): P["trilha"] *= 5
    def esconde(P, r): poe(P["efeitos"], rng.normal(0, .5, (i(.45), 2)).astype(np.float32), C[1]["em"] + 2)
    def moeda(P, r):
        u = np.arange(i(.5)) / SR
        s = ((np.sin(2 * np.pi * 3950 * u) + .7 * np.sin(2 * np.pi * 5260 * u)) * np.exp(-u * 9) * .12).astype(np.float32)
        for k in range(11):
            poe(P["efeitos"], np.repeat(s[:, None], 2, 1), 1 + k * 1.5)
    def proibido(P, r): r["efeitos"].append(dict(r["efeitos"][0], nome="moeda", t=3.))
    def pico(P, r): P["final"] = np.clip(P["final"] * 1.5, -1, 1)
    def volume(P, r): P["final"] = P["final"] * .6
    def mono(P, r):
        P["trilha"][:, 1] *= -1
        P["final"] = P["voz"] * .02 + P["trilha"] * 6
    def curto(P, r): P["final"] = P["final"][: n - i(.6)]

    casos = [(fim_cortado, "falta um pedaco"), (repete, "nao bate"), (desloca, "nao bate"), (cedo, "contato"), (mudo, "silencio digital"), (fala_baixa, "mais baixa"), (trilha_alta, "acima do resto"),
             (esconde, "escondida"), (moeda, "metal"), (proibido, "proibido"), (pico, "pico real"), (volume, "volume em"), (mono, "em mono"), (curto, "mais curto")]
    prontos = {"pico", "volume", "mono", "curto"}
    for fn, espera in casos:
        T = tempfile.mkdtemp()
        P = {k: v.copy() for k, v in P0.items()}
        r = json.loads(json.dumps(rel))
        fn(P, r)
        if fn.__name__ not in prontos:
            P["final"] = limitador(P["voz"] + P["trilha"] + P["ambiente"] + P["efeitos"], -1.5)[0]
        for k, v in P.items():
            grava(f"{T}/{k}.wav", v)
        json.dump(m, open(T + "/mapa.json", "w"))
        json.dump(r, open(T + "/mesa.json", "w"))
        if fn is curto:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s=64x64:r=24:d={n / SR}", T + "/v.mp4"])
            M.junta(T + "/v.mp4", T + "/final.wav", T + "/pronto.mp4")
        d = L.examina(T)
        a = [q for q in d["achados"] if espera in q["o_que"]]
        confere(f"laudo pega: {fn.__name__}", bool(a), a[0]["onde"] + " " + a[0]["o_que"] if a else str([q["o_que"] for q in d["achados"]][:3]))
        shutil.rmtree(T, ignore_errors=True)
    shutil.rmtree(S, ignore_errors=True)
    print("TUDO CERTO" if not erro else f"{erro} FALHA(S)")
    return erro


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
