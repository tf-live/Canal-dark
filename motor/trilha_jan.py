#!/usr/bin/env python3
"""Trilha ORIGINAL dos videos de janeiro (sintetizada aqui, sem direitos de terceiros): musica.wav (abaixa quando ha voz)
e sfx.wav (efeitos colados nos acontecimentos de cada plano). Sem som de moeda/sininho repetido.
uso: trilha_jan.py cenas_bichos|cenas_carnaval roteiro.json tempos.json voz.wav pasta_saida"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trilha_natal import SR, Trilha, hz, sino, tambor  # noqa: E402,F401
from trilha_ano import (_bp, _lp, arpejo, baixo, boing, coral, crash, escuro, espaco, groove, grr, harpa, impacto,  # noqa: E402,F401
                        melodia, misterio, pads, plip, pluck, pop, riser, silencio_comico, snare, stab, taiko, thump,
                        virar_folha, whoosh)
import render_jan as RJ  # noqa: E402

RNG = np.random.default_rng(2701)


# ====================================================================== sons novos
def arrulho(vol=0.07):
    """pombinha: tres 'uuu' suaves, graves e com vibrato"""
    out = np.zeros(int(1.6 * SR), np.float32)
    for k, (f0, d) in enumerate(((520, 0.32), (500, 0.30), (470, 0.45))):
        n = int(d * SR)
        t = np.arange(n) / SR
        f = f0 * (1 - 0.08 * t / d) + 9 * np.sin(2 * np.pi * 6 * t)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * np.sin(4 * np.pi * np.cumsum(f) / SR)
        env = np.minimum(1, t / 0.06) * np.minimum(1, (d - t) / 0.12)
        i = int(k * 0.42 * SR)
        out[i:i + n] += (vol * x * env).astype(np.float32)
    return out


def piado(vol=0.05):
    """passarinho: dois 'fiu' rapidos"""
    out = np.zeros(int(0.5 * SR), np.float32)
    for k in range(2):
        n = int(0.09 * SR)
        t = np.arange(n) / SR
        f = 2600 + 1600 * t / 0.09
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.09) ** 2
        i = int(k * 0.16 * SR)
        out[i:i + n] += (vol * x).astype(np.float32)
    return out


def torcida(dur=3.0, vol=0.06):
    """estadio ao longe: ruido filtrado que sobe e desce"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    r = _bp(RNG.standard_normal(n), 300, 2400)
    env = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.8) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t))
    return (vol * r / (np.max(np.abs(r)) + 1e-9) * env).astype(np.float32)


def carimbada(vol=0.3):
    a = thump(vol)
    b = impacto(vol * 0.45, 1.3)[:len(a) * 3]
    out = np.zeros(max(len(a), len(b)), np.float32)
    out[:len(a)] += a
    out[:len(b)] += b
    return out


# ====================================================================== musica: bichos
def musica_bichos(tr, ini, fim, caps, A0, A1, dur):
    c = caps
    t_358 = ini("c_358")
    arpejo(tr, 0.15, t_358, ["Am", "F"], 104, batidas_acorde=4, sub=2, vol=0.65, inst=pluck)
    tr.por(t_358, stab([45, 57, 60, 64, 69], 0.16, 0.6))
    tr.por(t_358, crash(0.12))
    groove(tr, t_358, A0 - 2.0, ["Am", "F", "C", "G"], 112, bat="pop", vol=0.85)
    groove(tr, A0 - 2.0, A0, ["F", "G"], 112, bat="leve", vol=0.8, pad_vol=0)
    for k in range(16):
        tr.por(A0 - 2.0 + k * 0.125, snare(0.04 + 0.01 * k))
    tr.por(A0 - 2.0, riser(2.0, 0.12))
    abertura(tr, A0)
    # ---- Nº 5 soldadinho (descoberta na nascente)
    t_viram, t_det, t_colado, t_ref, t_sec = (ini(n) for n in ("c_viram", "c_detalhes_soldadinho", "c_colado", "c_refugio", "c_seculo20"))
    groove(tr, A1 + 0.3, c[1], ["C", "G", "Am", "F"], 112, bat="leve", vol=0.8)
    pads(tr, c[1], t_viram, ["C", "Am", "F", "G"], 3.0, vol=0.045, brilho=0.4)
    arpejo(tr, c[1], t_viram, ["C", "Am", "F", "G"], 92, batidas_acorde=6, sub=2, vol=0.55, inst=lambda f, d, v: harpa(f, 1.4, v * 1.2))
    tr.por(t_viram + 0.2, stab([48, 60, 64, 67, 72], 0.12, 0.5))
    groove(tr, t_viram + 0.3, t_colado, ["C", "G", "Am", "F"], 108, bat="leve", vol=0.75)
    pads(tr, t_colado, t_ref, ["Am", "F", "Am", "E"], 2.6, vol=0.05, brilho=0.2)
    arpejo(tr, t_ref, t_sec, ["F", "G", "C", "C"], 96, batidas_acorde=4, sub=2, vol=0.6, inst=lambda f, d, v: harpa(f, 1.6, v * 1.2))
    groove(tr, t_sec, c[2], ["Am", "F", "C", "G"], 112, bat="pop", vol=0.8)
    # ---- Nº 4 mico (vizinho de Sao Paulo)
    t_cai, t_1990, t_400, t_mortos = ini("c_caicara_fala"), ini("c_1990"), ini("c_400"), ini("c_dados_mortos")
    groove(tr, c[2] + 0.3, t_cai, ["G", "D", "Em", "C"], 116, bat="leve", vol=0.8)
    silencio_comico(tr, fim("c_caicara_fala") - 0.1)
    groove(tr, fim("c_caicara_fala") + 0.6, t_1990, ["G", "D", "Em", "C"], 116, bat="leve", vol=0.75)
    groove(tr, t_1990, t_400, ["G", "D", "Em", "C"], 120, bat="pop", vol=0.85)
    tr.por(t_400 + 0.1, riser(0.8, 0.08))
    pads(tr, t_400, t_mortos, ["Em", "C", "G", "D"], 2.2, vol=0.05, brilho=0.4)
    escuro(tr, t_mortos, c[3])
    # ---- Nº 3 tatu-bola (sumiu, voltou, virou mascote)
    t_ext, t_reap, t_masc, t_amea, t_75 = (ini(n) for n in ("c_extinto_tatu", "c_reapareceu", "c_mascote", "c_ameacado", "c_75"))
    groove(tr, c[3] + 0.3, ini("c_pegar"), ["Dm", "Bb", "C", "A"], 108, bat="leve", vol=0.75)
    misterio(tr, ini("c_pegar"), t_reap, ["Dm", "Bb", "Gm", "A"], 3.5, vol=0.9, sem=5)
    tr.por(t_reap + 0.5, stab([50, 62, 66, 69, 74], 0.16, 0.8))
    tr.por(t_reap + 0.5, crash(0.12))
    groove(tr, t_reap + 0.6, t_masc, ["D", "G", "A", "D"], 120, bat="pop", vol=0.85)
    groove(tr, t_masc, t_amea, ["D", "Bm", "G", "A"], 126, bat="festa", vol=0.95, sub=4)
    pads(tr, t_amea, t_75, ["Bm", "G", "D", "A"], 2.6, vol=0.05, brilho=0.3)
    tr.por(t_75 + 0.2, riser(1.2, 0.09))
    tr.por(fim("c_75") - 0.4, stab([47, 59, 62, 66, 71], 0.14, 0.6))
    # ---- Nº 2 rolinha (75 anos sumida, achada num atalho)
    t_bot, t_canto, t_apar, t_seg, t_doze, t_moral, t_tres = (
        ini(n) for n in ("c_botumirim", "c_canto", "c_apareceu", "c_segredo", "c_doze", "c_moral", "c_tres_seculos"))
    espaco(tr, c[4], t_bot, vol=1.0, sem=33)
    groove(tr, t_bot, t_canto, ["C", "G", "F", "C"], 108, bat="leve", vol=0.75)
    pads(tr, t_canto, t_apar, ["Am", "Em", "F", "C"], 3.0, vol=0.04, brilho=0.2)
    tr.por(t_apar + 0.1, stab([48, 60, 64, 67, 72, 76], 0.15, 0.8))
    coral(tr, t_apar + 0.1, t_seg, ["C", "F", "G", "C"], 2.4, vol=1.0)
    misterio(tr, t_seg, t_doze, ["Am", "F", "C", "G"], 3.0, vol=0.8, sem=9)
    groove(tr, t_doze, t_tres, ["C", "G", "Am", "F"], 116, bat="pop", vol=0.8)
    tr.por(t_tres - 1.0, riser(1.0, 0.1))
    tr.por(t_tres, stab([45, 57, 60, 64, 69], 0.16, 0.6))
    tr.por(t_tres, crash(0.12))
    # ---- Nº 1 macaco-prego-galego (o livro de 1648)
    t_sch, t_semex, t_2000, t_tri, t_2006, t_eq1, t_bateu, t_cb, t_nome, t_358b, t_can, t_per = (
        ini(n) for n in ("c_schreber", "c_sem_exemplar", "c_anos2000", "c_triagem", "c_2006", "c_equipe1", "c_bateu", "c_cient_b",
                         "c_nome_antigo", "c_358b", "c_canavial", "c_perigo"))
    pads(tr, c[5], t_semex, ["Dm", "Gm", "A", "Dm"], 3.0, vol=0.045, brilho=0.3)
    arpejo(tr, c[5], t_semex, ["Dm", "Gm", "C", "F", "Bb", "Gm", "A", "A"], 92, batidas_acorde=4, sub=2, vol=0.6,
           inst=lambda f, d, v: pluck(f, 0.35, v * 1.1))
    misterio(tr, t_semex, t_2000, ["Dm", "Bb", "C", "A"], 4.0, vol=0.9, sem=13)
    tr.por(t_2000 + 0.2, riser(max(0.8, t_tri - t_2000 - 0.3), 0.08))
    groove(tr, t_tri, t_2006, ["Am", "F", "C", "G"], 112, bat="leve", vol=0.75)
    tr.por(t_2006, stab([45, 57, 60, 64], 0.15, 0.5))
    tr.por(t_2006 + 0.45, stab([44, 56, 59, 63], 0.15, 0.5))
    tr.por(t_2006 + 0.9, stab([45, 57, 60, 64, 69], 0.17, 0.9))
    groove(tr, t_eq1, t_bateu, ["Am", "Dm", "E", "Am"], 108, bat="marcha", vol=0.7, pad_vol=0.02)
    tr.por(t_bateu + 0.1, stab([50, 62, 66, 69, 74], 0.17, 0.8))
    tr.por(t_bateu + 0.1, crash(0.13))
    silencio_comico(tr, fim("c_cient_b") - 0.1)
    coral(tr, t_nome, t_358b, ["D", "G", "A", "D"], 2.6, vol=1.0)
    tr.por(t_358b, stab([50, 62, 66, 69, 74], 0.16, 0.7))
    pads(tr, t_358b, t_per, ["D", "Bm", "G", "A"], 2.6, vol=0.05, brilho=0.4)
    arpejo(tr, t_can, t_per, ["D", "Bm", "G", "A"], 96, batidas_acorde=4, sub=2, vol=0.5, inst=lambda f, d, v: harpa(f, 1.4, v))
    escuro(tr, t_per, c[6])
    # ---- final: o rato-candango
    t_cf, t_proc, t_extr, t_cap, t_qual, t_insc = (
        ini(n) for n in ("c_candango_fala", "c_procuraram", "c_extinto_rato", "c_capital", "c_qual", "c_inscreve"))
    groove(tr, c[6] + 0.3, t_cf, ["F", "Dm", "Gm", "C"], 104, bat="leve", vol=0.75, inst=lambda f, d, v: pluck(f, 0.3, v))
    silencio_comico(tr, fim("c_candango_fala") - 0.1)
    misterio(tr, t_proc, t_extr, ["Am", "F", "Dm", "E"], 3.0, vol=0.8, sem=17)
    escuro(tr, t_extr, t_cap)
    pads(tr, t_cap, t_qual, ["F", "C", "Dm", "Am"], 2.6, vol=0.05, brilho=0.3)
    arpejo(tr, t_cap, t_qual, ["F", "C", "Dm", "Am"], 88, batidas_acorde=4, sub=2, vol=0.5, inst=lambda f, d, v: harpa(f, 1.6, v))
    groove(tr, t_qual, t_insc, ["C", "G", "Am", "F"], 120, bat="pop", vol=0.8)
    final_festivo(tr, t_insc, dur)


# ====================================================================== pedacos comuns
def abertura(tr, A0):
    bpm_ab = 131
    tr.por(A0 + 0.12, stab([50, 62, 66, 69, 74, 78], 0.2, 0.9))
    tr.por(A0 + 0.12, crash(0.16))
    tr.por(A0 + 0.12, impacto(0.32))
    groove(tr, A0 + 0.12, A0 + 4.1, ["D", "Bm", "G", "A"], bpm_ab, bat="festa", vol=1.0, sub=4)
    melodia(tr, A0 + 0.12, [(81, 0.5), (78, 0.5), (74, 0.5), (78, 0.5), (81, 1), (83, 1), (83, 0.5), (81, 0.5), (79, 0.5), (78, 0.5),
                             (76, 1), (81, 1)], bpm_ab, vol=1.1, t_max=A0 + 4.1)
    for k in range(8):
        tr.por(A0 + 3.6 + k * 0.0625, snare(0.06 + 0.012 * k))
    tr.por(A0 + 4.15, stab([50, 62, 66, 69, 74, 81], 0.2, 1.2))
    tr.por(A0 + 4.15, crash(0.15))


def final_festivo(tr, t_insc, dur):
    tr.por(t_insc - 1.2, riser(1.2, 0.1))
    tr.por(t_insc, stab([48, 60, 64, 67, 72], 0.17, 0.6))
    tr.por(t_insc, crash(0.12))
    t_fim = dur - 1.6
    groove(tr, t_insc, t_fim, ["C", "G", "Am", "F"], 128, bat="festa", vol=0.95, sub=4)
    melodia(tr, t_insc, [(72, 1), (76, 0.5), (79, 0.5), (77, 1), (76, 1), (74, 1), (76, 0.5), (79, 0.5), (84, 2),
                         (81, 1), (79, 1), (77, 1), (76, 1), (74, 1), (72, 1), (79, 2)], 128, vol=0.9, t_max=t_fim)
    tr.por(t_fim, stab([48, 60, 64, 67, 72, 76, 79], 0.2, 2.0))
    tr.por(t_fim, crash(0.15, 3.0))
    pads(tr, t_fim, dur + 2.5, ["C"], 4.5, vol=0.06, brilho=0.5)


# ====================================================================== efeitos (iguais para os dois videos)
def efeitos(m, dur):
    ef = Trilha(dur)
    A0 = m.abertura[0]
    W1, W2 = whoosh(0.42, 0.32, 1), whoosh(0.5, 0.36, 2)
    for c in m.capitulos:
        ef.por(c["t"] - 0.08, W2)
        ef.por(c["t"] + 0.28, thump(0.22))
    ef.por(A0 + 1.3, W1, 0.5)
    ef.por(A0 + 3.45, riser(0.7, 0.12))
    n_pop = 0
    for p in m.planos:
        sp, t0, t1 = p["spec"], p["t0"], p["t1"]
        d = t1 - t0
        if sp.get("entrada") == "chicote":
            ef.por(t0 - 0.06, W1, 0.9)
        impactos = []
        for s in sp.get("sfx", []):
            if s["t"] > d:
                continue
            ef.por(t0 + s["t"], impacto(0.28, grave=1.0 + 0.3 * (len(impactos) % 2)))
            impactos.append(t0 + s["t"])
        for fl in sp.get("flash", []):
            ts = t0 + fl
            if fl <= d and all(abs(ts - u) > 0.35 for u in impactos):
                ef.por(ts, impacto(0.2, 1.1))
                impactos.append(ts)
        for tm in sp.get("tremores", []):
            ts = t0 + tm["t"]
            if tm["t"] <= d and all(abs(ts - u) > 0.35 for u in impactos):
                ef.por(ts, impacto(0.18, 0.8))
        for em in sp.get("emotes", []):
            if em["t"] > d:
                continue
            som = {"!": impacto(0.12, 1.3), "?": boing(0.15), "suor": plip(0.11), "raiva": grr(0.12)}.get(em["tipo"])
            if som is not None:
                ef.por(t0 + em["t"], som)
        if sp.get("fundo") == "estadio":
            ef.por(t0, torcida(d, 0.05))
        for o in sp.get("objetos", []):
            tp = o.get("tipo")
            to = o.get("t")
            if tp == "rotulo" and to is not None and 0 <= to < d:
                ef.por(t0 + to - 0.04, whoosh(0.2, 0.10, len(o["texto"]) % 5))
            elif tp == "texto" and to is not None and 0.05 <= to < d:
                ef.por(t0 + to, thump(0.15))
            elif tp == "carimbo" and to is not None and 0 <= to < d:
                ef.por(t0 + to + 0.12, carimbada(0.28))
            elif tp == "contador":
                ta, dd = o.get("t0", 0.0), o.get("dur", 1.0)
                if ta < d:
                    ef.por(t0 + ta, riser(min(dd, d - ta) + 0.05, 0.06))
                if ta + dd < d:
                    ef.por(t0 + ta + dd, thump(0.18))
            elif tp == "calendario" and o.get("para") and o.get("t_vira") is not None and o["t_vira"] < d:
                ef.por(t0 + o["t_vira"], virar_folha(0.3))
            elif tp == "notas" and (to or 0) < d:
                ef.por(t0 + (to or 0) + 0.1, arrulho(0.06))
            elif tp == "bicho" and o.get("entra") == "pop" and to is not None and 0 <= to < d:
                n_pop += 1
                ef.por(t0 + to, pop(0.8 + 0.1 * (n_pop % 4), 0.09))
                if o.get("bicho") == "soldadinho":
                    ef.por(t0 + to + 0.25, piado(0.035))
            elif tp == "confete" and (to or 0) < d:
                ef.por(t0 + (to or 0), whoosh(0.6, 0.12, 9))
    return ef


# ====================================================================== principal
def main():
    cenas, rot_p, tempos_p, voz_p, saida = sys.argv[1:6]
    RJ.carregar(cenas)
    rot = json.load(open(rot_p, encoding="utf-8"))
    tempos = json.load(open(tempos_p, encoding="utf-8"))
    m = RJ.Motor(rot, tempos)
    dur = tempos["dur"]
    planos = m.planos
    A0, A1 = m.abertura
    caps = {c["n"]: c["t"] for c in m.capitulos}

    def ini(nome, n=1):
        return [p for p in planos if p["nome"] == nome][n - 1]["t0"]

    def fim(nome):
        return [p for p in planos if p["nome"] == nome][-1]["t1"]

    tr = Trilha(dur)
    if cenas == "cenas_bichos":
        musica_bichos(tr, ini, fim, caps, A0, A1, dur)
    else:
        import trilha_carnaval
        trilha_carnaval.musica(tr, ini, fim, caps, A0, A1, dur, sys.modules[__name__])
    x = tr.x[:int(dur * SR)].copy()
    v, _ = sf.read(voz_p, dtype="float32")
    if v.ndim > 1:
        v = v.mean(axis=1)
    jan = int(0.05 * SR)
    nj = len(v) // jan
    rms = np.sqrt(np.mean(v[:nj * jan].reshape(nj, jan) ** 2, axis=1) + 1e-12)
    ativo = (20 * np.log10(rms) > -38).astype(np.float32)
    alvo = np.where(ativo > 0, 0.36, 1.0).astype(np.float32)
    g = np.empty_like(alvo)
    cur = 1.0
    for k in range(len(alvo)):
        cur += (alvo[k] - cur) * (0.5 if alvo[k] < cur else 0.07)
        g[k] = cur
    x *= np.interp(np.arange(len(x)), np.arange(len(g)) * jan + jan / 2, g).astype(np.float32)
    x = np.tanh(x * 1.3) / 1.3
    os.makedirs(saida, exist_ok=True)
    seco = os.path.join(saida, "musica_seca.wav")
    sf.write(seco, x, SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", seco, "-af",
                    "aecho=0.8:0.7:60|120|190:0.25|0.16|0.1,highpass=f=35,lowpass=f=14000", "-ar", str(SR), "-ac", "1", "-c:a", "pcm_f32le",
                    os.path.join(saida, "musica.wav")], check=True)
    os.remove(seco)
    ef = efeitos(m, dur)
    sf.write(os.path.join(saida, "sfx.wav"), ef.x[:int(dur * SR)], SR, subtype="FLOAT")
    print("trilha ok", f"{dur:.1f}s")


if __name__ == "__main__":
    main()
