"""Laudo de som: examina o que saiu da mesa e diz LIBERADO ou VOLTA. Video sem LIBERADO nao sai.

python vanhalen/laudo.py pasta-de-saida [video.mp4]      exame completo (usa as pistas separadas, o mapa e o MP4 pronto)
python vanhalen/laudo.py --so-medir video.mp4            mede volume, pico e duracao de um video qualquer, sem julgar

Cada achado tem lugar (tempo), o que esta errado, o que a pessoa ouve, conserto e peso: trava (volta) ou ajuste (melhora)."""
import hashlib
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ACERVO, SR, db, duracao, filtra, le, lra, lufs, nivel_curto, pico_real, rms_ms  # noqa: E402

FALA = (("hp", 300, .7), ("lp", 4200, .7))
CELULAR = (("hp", 420, .7), ("hp", 420, .7), ("lp", 9000, .7))
PODE_REPETIR = {"passo", "tecla", "galope", "caneta", "relogio", "botao", "mouse"}


def _t(s):
    return f"{int(s // 60)}:{s % 60:05.2f}"


class Laudo:
    def __init__(self):
        self.L, self.M, self.nao = [], {}, []

    def acha(self, peso, onde, oque, ouve, conserto):
        self.L.append(dict(peso=peso, onde=onde, o_que=oque, o_que_se_ouve=ouve, conserto=conserto))


def tecnico(l, x, arq, mapa, video):
    l.M["volume"], l.M["respiro"], l.M["pico"] = round(lufs(x), 1), round(lra(x), 1), round(pico_real(x), 1)
    v, p, r = l.M["volume"], l.M["pico"], l.M["respiro"]
    if abs(v + 14) > .7:
        l.acha("trava" if abs(v + 14) > 1.5 else "ajuste", "video todo", f"volume em {v} LUFS", "mais baixo ou mais alto que os videos vizinhos", "passar de novo na mesa, alvo -14 LUFS")
    if p > -.9:
        l.acha("trava" if p > -.4 else "ajuste", "video todo", f"pico real em {p} dBTP", "pode raspar depois que a plataforma comprime", "limitador em -1,5 dBTP")
    if r < 1.4 or r > 13:
        l.acha("ajuste", "video todo", f"respiro (LRA) de {r} LU", "tudo no mesmo volume, cansa" if r < 1.4 else "ora some, ora assusta", "abrir pausas para a trilha" if r < 1.4 else "aproximar as falas da trilha")
    if arq.lower().endswith((".mp4", ".mov")):
        i = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,sample_rate,channels,bit_rate,duration", "-of", "json", arq], capture_output=True, text=True).stdout)["streams"]
        a, g = next((s for s in i if s["codec_type"] == "audio"), None), next((s for s in i if s["codec_type"] == "video"), None)
        if not a:
            l.acha("trava", "video todo", "o arquivo nao tem som", "mudo", "juntar o audio")
            return
        l.M["formato"] = f"{a['codec_name']} {int(a['sample_rate']) // 1000} kHz, {a['channels']} canais, {int(a.get('bit_rate', 0)) // 1000} kbps"
        if a["sample_rate"] != "48000" or a["channels"] != 2:
            l.acha("ajuste", "arquivo", l.M["formato"], "a plataforma converte e perde qualidade", "48 kHz estereo")
        if g:
            d = float(a["duration"]) - float(g["duration"])
            l.M["audio_menos_video_ms"] = round(d * 1000)
            if d < -.06 or d > .12:
                l.acha("trava", _t(float(g["duration"])), f"o audio e {abs(d):.2f} s mais {'curto' if d < 0 else 'longo'} que o video", "corte seco ou mudo no fim", "exportar a mesa com a duracao do video")
    if x.ndim > 1 and np.abs(x.mean(0)).max() > .003:
        l.acha("ajuste", "video todo", "onda fora do centro", "perde volume e pode estalar", "corte de grave em 20 Hz")


def vozes(l, P, mapa, mesa, base):
    v, cama = P["voz"], P["trilha"] + P["ambiente"] + P["efeitos"]
    dur = len(v) / SR
    fv, fc = filtra(v, *FALA), filtra(cama, *FALA)
    a, b = rms_ms(fv, 40), rms_ms(fc, 40)
    ce, cc = rms_ms(filtra(v.mean(1), *CELULAR), 40), rms_ms(filtra(cama.mean(1), *CELULAR), 40)
    niveis, folgas, cel = [], [], []
    for e, m in zip(mesa["vozes"], mapa["vozes"]):
        o = le(os.path.join(base, e["arquivo"]), mono=True)[int(e["de"] * SR):][: int(e["dur"] * SR)]
        i, n = int(e["em"] * SR), len(o)
        s = v[i:i + n].mean(1)
        if len(s) < n - int(.03 * SR):
            l.acha("trava", _t(e["em"]), f"a fala de {e['quem']} nao cabe no video", "a ultima palavra some", "alongar o video ou adiantar a fala")
            continue
        # a fala inteira esta la, uma vez so e no lugar?
        ro, rs = rms_ms(filtra(o, *FALA), 24), rms_ms(filtra(s, *FALA), 24)
        k = min(len(ro), len(rs))
        ro, rs = ro[:k], rs[:k]
        tem = ro > np.percentile(ro, 95) - 26
        dif = rs - ro
        med = np.median(dif[tem]) if tem.any() else 0
        some = tem & (dif < med - 16)
        w = np.convolve(some.astype(float), np.ones(70) / 70, "same") > .85
        if w.any():
            q = np.flatnonzero(w)
            l.acha("trava", _t(e["em"] + q[0] / 1000), f"falta um pedaco de {len(q) + 70} ms na fala de {e['quem']}", "palavra cortada", "refazer a voz desse trecho")
        z = np.convolve(np.where(ro > np.percentile(ro, 95) - 40, ro, np.percentile(ro, 95) - 40), np.ones(9) / 9, "same")
        y = np.convolve(np.where(rs > np.percentile(rs, 95) - 40, rs, np.percentile(rs, 95) - 40), np.ones(9) / 9, "same")
        J = 700
        for p in range(0, max(1, k - J), 350):
            c0, c1 = z[p:p + J], y[p:p + J]
            if c0.std() < 3 or tem[p:p + J].mean() < .4:
                continue
            c = np.corrcoef(c0, c1)[0, 1]
            if c < (.4 if e["sala"] or e["jeito"] != "narracao" else .55):
                l.acha("trava", _t(e["em"] + p / 1000), f"a fala de {e['quem']} nao bate com a gravacao (semelhanca {c:.2f})", "repete, volta ou muda de lugar", "conferir cortes e emendas da voz")
                break
        fim = np.flatnonzero(tem)
        if len(fim) and e["em"] + fim[-1] / 1000 > dur - .15:
            l.acha("trava", _t(dur), "a ultima palavra encosta no fim do video", "parece cortado", "deixar pelo menos 0,3 s depois da ultima fala")
        for f0, f1 in e["frases"]:
            p0, p1 = int(f0 * 1000), int(f1 * 1000)
            if p1 - p0 < 350:
                continue
            fala = a[p0:p1] > np.percentile(a[p0:p1], 90) - 18
            fg = float(10 * np.log10((10 ** (a[p0:p1][fala] / 10)).mean()) - 10 * np.log10((10 ** (b[p0:p1][fala] / 10)).mean() + 1e-12))
            cg = float(10 * np.log10((10 ** (ce[p0:p1][fala] / 10)).mean()) - 10 * np.log10((10 ** (cc[p0:p1][fala] / 10)).mean() + 1e-12))
            folgas.append((fg, f0, e["quem"]))
            cel.append((cg, f0, e["quem"]))
            if p1 - p0 > 900 and not m.get("nivel") and not m.get("longe") and e["jeito"] in ("narracao", "cena", "clipe"):
                niveis.append((lufs(v[int(f0 * SR):int(f1 * SR)]), f0, e["quem"]))
            esc = (a[p0:p1] > np.percentile(a[p0:p1], 95) - 10) & (a[p0:p1] - b[p0:p1] < 4)
            w = np.convolve(esc.astype(float), np.ones(60) / 60, "same") > .9
            if w.any():
                l.acha("trava", _t(f0 + np.flatnonzero(w)[0] / 1000), "uma silaba fica escondida pela trilha ou por um efeito", "palavra que nao se entende", "abaixar o efeito ou mudar 0,2 s")
    for nome, L, ok, trava, ch in (("voz_sobre_a_cama", folgas, 12, 8.5, "no volume normal"), ("voz_no_celular", cel, 11, 7.5, "no alto-falante do celular")):
        if not L:
            continue
        s = np.array([q[0] for q in L])
        l.M[nome] = f"mediana {np.median(s):.0f} dB, pior {s.min():.0f} dB"
        for q in sorted(L)[:4]:
            if q[0] < ok:
                l.acha("trava" if q[0] < trava else "ajuste", _t(q[1]), f"voz de {q[2]} so {q[0]:.1f} dB acima do resto {ch}", "tem de fazer forca para entender", f"abaixar trilha ou ambiente uns {ok - q[0] + 1:.0f} dB nessa fala")
    if len(niveis) > 2:
        s = np.array([q[0] for q in niveis])
        l.M["volume_das_falas"] = f"variam {s.std():.1f} dB entre si"
        for q in niveis:
            d = q[0] - np.median(s)
            if abs(d) > 4.5:
                l.acha("trava" if abs(d) > 7 else "ajuste", _t(q[1]), f"fala de {q[2]} {abs(d):.1f} dB mais {'alta' if d > 0 else 'baixa'} que as outras", "a pessoa mexe no volume", "acertar o nivel dessa fala")
    h = rms_ms(filtra(v.mean(1), ("hp", 5000, .7), ("hp", 5000, .7), ("lp", 10500, .7)), 6)
    r = rms_ms(v.mean(1), 40)
    ref = np.percentile(r[r > -50], 90) if (r > -50).any() else -99
    s = float(np.percentile(h[r > -50], 99.5) - ref) if (r > -50).any() else -99
    l.M["s_mais_forte"] = f"{s:.0f} dB em relacao a voz"
    if s > -4:
        l.acha("ajuste", "voz", f"S {s:.1f} dB em relacao a voz", "S que fura o ouvido no fone", "de-esser mais forte")


def cama(l, P, mapa, mesa):
    x = P["final"]
    dur = len(x) / SR
    r = rms_ms(x, 20)
    total = np.zeros(len(r), bool)
    for z in mapa.get("silencios", []):
        if z.get("total"):
            total[int(z["de"] * 1000) - 30:int(z["ate"] * 1000) + 30] = True
    q = (r < -72) & ~total
    q[-60:] = False
    e = np.flatnonzero(np.diff(np.concatenate([[0], q.astype(int), [0]])))
    for a, b in zip(e[::2], e[1::2]):
        if b - a > 140:
            l.acha("trava" if b - a > 450 else "ajuste", _t(a / 1000), f"{(b - a) / 1000:.2f} s de silencio digital", "parece que o video travou", "ligar um ambiente nesse trecho, mesmo que so o ar da sala")
    t = 0.
    for a, b in sorted((a["de"], a["ate"]) for a in mapa.get("ambientes", [])) + [(dur, dur)]:
        if a - t > .5 and not total[int(t * 1000) + 100:int(a * 1000) - 100].all():
            l.acha("ajuste", _t(t), f"{a - t:.1f} s sem nenhum lugar por baixo", "o som fica solto, sem ar", "ligar um ambiente, mesmo baixinho")
        t = max(t, b)
    n1 = float(np.max(nivel_curto(x[: int(1.0 * SR)], .4)))
    l.M["primeiro_segundo"] = f"{n1:.0f} LUFS"
    if n1 < -34:
        l.acha("trava" if n1 < -45 else "ajuste", "0:00", f"o primeiro segundo tem so {n1:.0f} LUFS", "a pessoa passa o dedo antes do som comecar", "voz, efeito ou trilha ja no primeiro instante")
    f = float(np.median(r[-130:-40])) if len(r) > 400 else -99
    if f > -36 and mapa.get("fim", 1) > .1:
        l.acha("ajuste", _t(dur), f"o som ainda esta em {f:.0f} dB quando o video acaba", "parece que cortaram o fim", "alongar o video ou deixar a trilha terminar antes")
    c = mesa.get("silaba", {}).get("cedeu_mais_de_1dB", 0)
    if c > 8:
        l.acha("ajuste", "trilha", f"a protecao de silaba agiu em {c:.0f}% do tempo", "a trilha treme no ritmo da fala", "abaixar a trilha ou o ambiente 2 dB em vez de depender dela")
    # estereo que some em mono
    k = int(dur)
    y = x[: k * SR].reshape(k, SR, 2)
    e2, em = (y ** 2).mean((1, 2)), (y.mean(2) ** 2).mean(1)
    p = 10 * np.log10(em / (e2 + 1e-12) + 1e-9)
    p = np.where(10 * np.log10(e2 + 1e-12) > -45, p, 0)
    l.M["perda_em_mono"] = f"pior segundo {p.min():.1f} dB"
    if p.min() < -3.5:
        l.acha("trava" if p.min() < -6 else "ajuste", _t(int(p.argmin())), f"em mono esse trecho perde {-p.min():.1f} dB", "no celular o som some", "diminuir a abertura estereo ou conferir fase invertida")
    # estalo: um pulo de amostra tem energia ate 24 kHz, coisa que voz e trilha quase nao tem.
    # No ambiente ha pingo e galho de verdade: la so interessam as entradas e saidas
    ent = [a[k] for a in mapa.get("ambientes", []) for k in ("de", "ate")]
    y = P["voz"] + P["trilha"]
    for t in ent:
        i, j = max(0, int((t - .4) * SR)), min(len(y), int((t + .4) * SR))
        if j - i > 999:
            y[i:j] += P["ambiente"][i:j] * np.minimum(1, np.hanning(j - i) * 4)[:, None].astype(np.float32)
    h = filtra(y.mean(1), ("hp", 17500, .7), ("hp", 17500, .7), ("hp", 17500, .7), ("hp", 17500, .7))
    m = np.abs(h[: len(h) // 24 * 24]).reshape(-1, 24).max(1)
    viz = np.maximum.reduce([np.roll(m, s) for s in (-60, -45, -30, -20, -12, 12, 20, 30, 45, 60)])
    pul = (m > .0025) & (m > viz * 9)
    toca = [(q["comeca"] - .02, q["comeca"] + q["dur"] + .02) for q in mesa.get("efeitos", [])]
    ult = -9
    for i in np.flatnonzero(pul):
        t = i * 24 / SR
        if t - ult > .3 and not any(a <= t <= b for a, b in toca):
            l.acha("ajuste", _t(t), "estalo isolado", "um clique no fone", "conferir emenda ou corte sem entrada suave")
            ult = t


def efeitos(l, P, mapa, mesa, x):
    E = mesa.get("efeitos", [])
    pro = json.load(open(os.path.join(ACERVO, "catalogo.json"), encoding="utf-8"))["proibidos"]
    e = P["efeitos"]
    env = rms_ms(e, 3)
    resto = nivel_curto(P["voz"] + P["trilha"] + P["ambiente"], .4)
    so = nivel_curto(e, .4)
    voz = rms_ms(P["voz"], 60) > -42
    for q in E:
        if q["nome"] in pro:
            l.acha("trava", _t(q["t"]), f"som proibido: {q['nome']}", pro[q["nome"]], "trocar o efeito")
        viz = [o for o in E if o is not q and o["comeca"] < q["t"] + .15 and o["comeca"] + o["dur"] > q["comeca"] - .05]
        i = int(q["t"] * 1000)
        if q["tipo"] == "batida" and not viz and q["dur"] > .03 and 160 < i < len(env) - 300:
            j = env[i - 150:i + 260]
            c = int(np.flatnonzero(j > j.max() - (9 if q["seco"] else 22))[0]) - 150
            cedo = int(np.flatnonzero(env[max(0, i - 1500):i + 260] > j.max() - 9)[0]) - min(i, 1500)
            if c < (-45 if q["seco"] else -90) or c > (90 if q["seco"] else 400):
                l.acha("trava" if abs(c) > 120 else "ajuste", _t(q["t"]), f"{q['nome']} bate {abs(c)} ms {'antes' if c < 0 else 'depois'} do contato", "imagem e som desencontrados", "prender o efeito no quadro do contato")
            elif q["seco"] and cedo < -400 and not any(o is not q and o["comeca"] < q["t"] and o["comeca"] + o["dur"] > q["t"] - 1.5 for o in E):
                l.acha("trava", _t(q["t"] + cedo / 1000), f"{q['nome']} toca {-cedo / 1000:.1f} s antes do contato", "o som entrega a cena antes da imagem", "prender o efeito no quadro do contato")
        if q["tipo"] == "batida" and q["seco"] and 30 < i < len(env) - 100:   # com outros sons por cima: pelo menos tem de haver o toque
            falta = -20 + q["ganho"] + mesa["final"]["ganho"] - 9 * (q.get("longe") or 0) - float(env[i - 20:i + 90].max())
            if falta > 13:
                l.acha("trava", _t(q["t"]), f"{q['nome']} nao toca no instante do contato", "a imagem bate e nao se ouve nada", "conferir o tempo do efeito no mapa")
        k = min(max(0, int((q["t"] - .1) * 10)), len(so) - 1)
        d = float(np.max(so[k:k + 4]) - np.median(resto[k:k + 4])) if k + 1 < len(resto) else 0
        if d < -30 and not viz:
            l.acha("ajuste", _t(q["t"]), f"{q['nome']} esta {-d:.0f} dB abaixo do resto", "ninguem ouve", "subir uns 8 dB ou tirar")
        if d > 5 and voz[max(0, i - 40):i + 200].mean() > .7:
            l.acha("ajuste", _t(q["t"]), f"{q['nome']} {d:.0f} dB acima da fala, com alguem falando", "o efeito atropela a palavra", "abaixar ou esperar a pausa")
    por = {}
    for q in E:
        por.setdefault(q["nome"], []).append(q["t"])
    for nome, T in por.items():
        fam = next(q["familia"] for q in E if q["nome"] == nome)
        if fam in PODE_REPETIR:
            continue
        T = np.sort(T)
        for i, t in enumerate(T):
            n = int(((T >= t) & (T < t + 60)).sum())
            if n > 4:
                l.acha("trava" if n > 7 else "ajuste", _t(t), f"{nome} toca {n} vezes em um minuto", "irrita: foi a reclamacao da moeda no video do Natal", "variar o som ou deixar so os mais importantes")
                break
    l.M["efeitos"] = f"{len(E)} no total, {len(por)} tipos"
    # tilintar agudo repetido, venha de onde vier (a moeda do Natal)
    f = rms_ms(filtra(P["efeitos"] + P["trilha"], ("hp", 2500, .8), ("hp", 2500, .8), ("lp", 9000, .7)), 6)
    g = rms_ms(P["efeitos"] + P["trilha"], 6)
    d = np.maximum(0, f - np.roll(f, 12))
    pk = np.flatnonzero((d > 14) & (f > -40) & (f > g - 5))
    T, mono = [], (P["efeitos"] + P["trilha"]).mean(1)
    fr = np.fft.rfftfreq(8192, 1 / SR)
    for i in pk:
        if (T and i - T[-1] <= 90) or i + 230 > len(f):
            continue
        w = np.abs(np.fft.rfft(mono[(i + 25) * 48:(i + 25) * 48 + 6144] * np.hanning(6144), 8192))[(fr > 2200) & (fr < 9000)]
        if len(w) and db(w.max() / (np.median(w) + 1e-9)) > 30:   # nota limpa que fica soando: metal
            T.append(int(i))
    T = np.array(T) / 1000
    for t in T:
        n = int(((T >= t) & (T < t + 20)).sum())
        if n >= 8:
            l.acha("ajuste", _t(t), f"{n} toques agudos de metal em 20 s", "lembra a moeda que irritou no video do Natal", "tirar ou trocar por som mais grave")
            break


def musica(l, mapa, mesa):
    for s, m in zip(mesa.get("trilha", []), [t for t in mapa.get("trilha", []) if "clima" in t]):
        for c in m.get("marcos", []):
            if s["de"] + .6 < c < s["ate"] - .6 and s["compassos"]:
                d = min(abs(c - k) for k in s["compassos"])
                if d > .05:
                    l.acha("ajuste", _t(c), f"a trilha vira {d * 1000:.0f} ms fora do corte", "musica e imagem desencontradas", "acertar o marco")


def examina(pasta, video=None):
    mapa = json.load(open(os.path.join(pasta, "mapa.json"), encoding="utf-8"))
    mesa = json.load(open(os.path.join(pasta, "mesa.json"), encoding="utf-8"))
    base = mapa.get("raiz") or os.path.dirname(os.path.dirname(os.path.abspath(pasta)))
    P = {k: le(os.path.join(pasta, k + ".wav")) for k in ("voz", "trilha", "ambiente", "efeitos", "final")}
    video = video or (os.path.join(pasta, "pronto.mp4") if os.path.exists(os.path.join(pasta, "pronto.mp4")) else None)
    l = Laudo()
    x = le(video) if video else P["final"]
    tecnico(l, x, video or os.path.join(pasta, "final.wav"), mapa, video)
    # o som do arquivo pronto e mesmo o da mesa?
    if video:
        a, b = rms_ms(x, 20), rms_ms(P["final"], 20)
        k = min(len(a), len(b))
        a, b = np.maximum(a[:k], -60), np.maximum(b[:k], -60)
        c = [np.corrcoef(a[200 + s:k - 200 + s], b[200:k - 200])[0, 1] for s in range(-150, 151, 3)]
        s = int(np.argmax(c)) * 3 - 150
        l.M["som_no_video"] = f"igual ao da mesa ({max(c):.3f}), atraso {s} ms"
        if max(c) < .97:
            l.acha("trava", "video todo", "o som do video nao e o que saiu da mesa", "versao errada", "juntar de novo")
        elif abs(s) > 25:
            l.acha("trava", "video todo", f"o som esta {abs(s)} ms fora do video", "boca e voz desencontradas", "juntar de novo com a mesa")
    vozes(l, P, mapa, mesa, base)
    cama(l, P, mapa, mesa)
    efeitos(l, P, mapa, mesa, x)
    musica(l, mapa, mesa)
    for a in mesa.get("avisos", []):
        l.acha("trava", "mapa", a, "fala cortada", "corrigir o mapa")
    l.nao += ["se a trilha e bonita: isso e ouvido de gente", "se o som combina com a imagem quadro a quadro, a nao ser pelos tempos do mapa"]
    ver = "VOLTA" if any(q["peso"] == "trava" for q in l.L) else "LIBERADO"
    arq = video or os.path.join(pasta, "final.wav")
    h = hashlib.sha256()
    with open(arq, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return dict(veredito=ver, arquivo=os.path.basename(arq), sha256=h.hexdigest(), medidas=l.M, achados=l.L, nao_conferido=l.nao)


def texto(d):
    s = [f"# Laudo de som: {d['veredito']}", "", f"Arquivo: {d['arquivo']}", ""] + [f"- {k.replace('_', ' ')}: {v}" for k, v in d["medidas"].items()] + [""]
    if d["achados"]:
        s += ["| nº | onde | o que está errado | o que se ouve | conserto | peso |", "|---|---|---|---|---|---|"]
        s += [f"| {i} | {q['onde']} | {q['o_que']} | {q['o_que_se_ouve']} | {q['conserto']} | {q['peso']} |" for i, q in enumerate(sorted(d["achados"], key=lambda q: q["peso"] != "trava"), 1)]
    else:
        s += ["Nenhum achado."]
    return "\n".join(s + ["", "Não dá para conferir por medida: " + "; ".join(d["nao_conferido"]) + "."])


def main():
    if sys.argv[1] == "--so-medir":
        for a in sys.argv[2:]:
            x = le(a)
            print(f"{os.path.basename(a)}: {lufs(x):.1f} LUFS, respiro {lra(x):.1f} LU, pico {pico_real(x):.1f} dBTP, {len(x) / SR:.2f} s de som, {duracao(a):.2f} s de video")
        return 0
    d = examina(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    json.dump(d, open(os.path.join(sys.argv[1], "laudo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    t = texto(d)
    open(os.path.join(sys.argv[1], "laudo.md"), "w", encoding="utf-8").write(t + "\n")
    print(t)
    return 0 if d["veredito"] == "LIBERADO" else 1


if __name__ == "__main__":
    sys.exit(main())
