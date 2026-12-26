#!/usr/bin/env python3
"""Render do video de Ano-Novo (motor anime + abertura do canal + legendas + capitulos).
uso:
  render_ano.py roteiro.json tempos.json pasta_saida --grupo 0/2     (renderiza os planos do grupo 0 de 2)
  render_ano.py roteiro.json tempos.json pasta_saida --juntar --voz voz.wav --musica musica.wav --sfx sfx.wav
  render_ano.py roteiro.json tempos.json pasta_saida --stills 10,55.2   (quadros soltos para conferir)
  render_ano.py roteiro.json tempos.json pasta_saida --folha          (uma folha com 3 quadros de cada plano)"""
import argparse
import json
import math
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import abertura_infinito as AB
import anime as AN
import anime_fundos as AF
import cenas_ano as C
import render as base

FPS = 30
W, H = 1920, 1080
XF = 0.0                       # anime: corte seco entre planos
CARD = 2.2                     # titulo de capitulo (s)
F_LEG = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
F_SERIF = "/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf"
F_SERIF_R = "/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Regular.ttf"
F_CRIMSON_I = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-Italic.ttf"
NOMES_VOZ = {"povo": "CIDADÃO ROMANO", "pontifice": "PONTÍFICE", "sosigenes": "SOSÍGENES", "cesar": "JÚLIO CÉSAR",
             "cicero": "CÍCERO", "papa": "PAPA GREGÓRIO XIII", "dorminhoca": "MORADORA DE 1582", "ingles": "INGLÊS DE 1752",
             "sueca": "SUECA DE 1712"}
COR_VOZ = {"povo": "povo", "pontifice": "pontifice", "sosigenes": "sosigenes", "cesar": "cesar", "cicero": "cicero",
           "papa": "papa", "dorminhoca": "dorminhoca", "ingles": "ingles", "sueca": "sueca"}
CORES_CAP = ["#ff4d6d", "#ffb703", "#3ec1d3", "#8e7dff", "#4cd964", "#ff7b3a", "#f15bb5"]


# ====================================================================== fontes e sprites
_fontes = {}


def fonte(caminho, tam, peso=None):
    k = (caminho, tam, peso)
    if k not in _fontes:
        f = ImageFont.truetype(caminho, tam)
        if peso:
            try:
                f.set_variation_by_axes([peso])
            except Exception:
                pass
        _fontes[k] = f
    return _fontes[k]


def sprite_texto(linhas, f, cor=(255, 255, 255, 255), borda=0, cor_borda=(0, 0, 0, 255), sombra=8, entre=1.15, espac=0):
    """varias linhas centralizadas -> BGRA pre-multiplicado"""
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * entre)
    larg = [f.getlength(ln) + espac * max(0, len(ln) - 1) for ln in linhas]
    bw, bh = int(max(larg)) + 2 * borda + 60, lh * len(linhas) + 2 * borda + 60
    img = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    som = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(img), ImageDraw.Draw(som)
    y = 30 + borda
    for ln, lw in zip(linhas, larg):
        x = (bw - lw) / 2
        if espac:
            for ch in ln:
                if sombra:
                    ds.text((x, y + 5), ch, font=f, fill=(0, 0, 0, 200), stroke_width=borda + 2, stroke_fill=(0, 0, 0, 200))
                d.text((x, y), ch, font=f, fill=cor, stroke_width=borda, stroke_fill=cor_borda)
                x += f.getlength(ch) + espac
        else:
            if sombra:
                ds.text((x, y + 5), ln, font=f, fill=(0, 0, 0, 200), stroke_width=borda + 2, stroke_fill=(0, 0, 0, 200))
            d.text((x, y), ln, font=f, fill=cor, stroke_width=borda, stroke_fill=cor_borda)
        y += lh
    if sombra:
        som = som.filter(ImageFilter.GaussianBlur(sombra))
        img = Image.alpha_composite(som, img)
    return base.pil_para_bgra_premult(img)


def sprite_pilula(texto, f, cor_fundo, cor_texto, pad=(26, 12), raio=None, borda=None):
    larg = f.getlength(texto)
    asc, desc = f.getmetrics()
    w, h = int(larg + 2 * pad[0]), int(asc + desc + 2 * pad[1])
    img = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    som = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    ImageDraw.Draw(som).rounded_rectangle((12, 16, 12 + w, 16 + h), radius=raio or h // 2, fill=(0, 0, 0, 120))
    som = som.filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((12, 12, 12 + w, 12 + h), radius=raio or h // 2, fill=cor_fundo, outline=borda, width=3 if borda else 0)
    d.text((12 + pad[0], 12 + pad[1]), texto, font=f, fill=cor_texto)
    return base.pil_para_bgra_premult(Image.alpha_composite(som, img))


def hex_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def tam_cabe(txt, tam, larg):
    """tamanho de fonte para o texto caber na largura (titulo de capitulo longo nao pode sair da tela)"""
    w = fonte(F_LEG, tam, 900).getlength(txt)
    return max(40, int(tam * min(1.0, larg / max(1.0, w))))


# ====================================================================== legendas
PONT = re.compile(r"[.,;:!?…]$")


def montar_legendas(blocos):
    """divide as falas em pedacos curtos (no maximo 2 linhas) com o tempo de cada palavra"""
    chunks = []
    for b in blocos:
        ws = b["palavras"]
        atual = []
        for k, w in enumerate(ws):
            atual.append(w)
            txt = " ".join(x["w"] for x in atual)
            fim_frase = bool(PONT.search(w["w"]))
            if (len(atual) >= 3 and fim_frase and len(txt) > 18) or len(txt) > 46 or len(atual) >= 9 or k == len(ws) - 1:
                chunks.append({"voz": b["voz"], "palavras": [x["w"] for x in atual], "tempos": [x["ini"] for x in atual],
                               "ini": atual[0]["ini"] - 0.05, "fim": atual[-1]["fim"] + 0.35, "bloco": b["i"]})
                atual = []
    for a, b in zip(chunks, chunks[1:]):
        a["fim"] = min(a["fim"], b["ini"] - 0.02)
    return chunks


def sprite_legenda(palavras, destaque, tam=50):
    f = fonte(F_LEG, tam, 700)
    esp = f.getlength(" ")
    larg_max = 1280
    ws = [f.getlength(w) for w in palavras]
    total = sum(ws) + esp * (len(ws) - 1)
    if total <= larg_max or len(palavras) < 2:
        linhas = [list(range(len(palavras)))]
    else:
        # quebra equilibrada: as duas linhas com larguras parecidas, de preferencia depois de pontuacao
        melhor = None
        for k in range(1, len(palavras)):
            l1 = sum(ws[:k]) + esp * (k - 1)
            l2 = sum(ws[k:]) + esp * (len(ws) - k - 1)
            custo = max(l1, l2) - (70 if PONT.search(palavras[k - 1]) else 0)
            if melhor is None or custo < melhor[0]:
                melhor = (custo, k)
        k = melhor[1]
        linhas = [list(range(k)), list(range(k, len(palavras)))]
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.12)
    borda = 4
    larguras = [sum(f.getlength(palavras[i]) for i in ln) + esp * (len(ln) - 1) for ln in linhas]
    bw, bh = int(max(larguras)) + 2 * borda + 50, lh * len(linhas) + 2 * borda + 40
    img = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    som = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(img), ImageDraw.Draw(som)
    y = 20 + borda
    for li, ln in enumerate(linhas):
        x = (bw - larguras[li]) / 2
        for i in ln:
            cor = (255, 214, 110, 255) if i == destaque else (255, 255, 255, 255)
            ds.text((x, y + 4), palavras[i], font=f, fill=(0, 0, 0, 230), stroke_width=borda + 3, stroke_fill=(0, 0, 0, 230))
            d.text((x, y), palavras[i], font=f, fill=cor, stroke_width=borda, stroke_fill=(20, 14, 10, 255))
            x += f.getlength(palavras[i]) + esp
        y += lh
    som = som.filter(ImageFilter.GaussianBlur(6))
    return base.pil_para_bgra_premult(Image.alpha_composite(som, img))


# ====================================================================== planos
def fronteiras(blocos, dur):
    """instante em que cada bloco 'ganha' a imagem"""
    bnd = []
    for k, b in enumerate(blocos):
        if k == 0:
            bnd.append(0.0)
            continue
        ant = blocos[k - 1]
        if b.get("secao") and b["secao"] != "abertura":
            bnd.append(ant["t1"] + 0.35)
        else:
            bnd.append(max(ant["t1"] + 0.08, b["t0"] - 0.3))
    bnd.append(dur)
    return bnd


def montar_planos(rot, tempos):
    blocos = tempos["blocos"]
    por_i = {b["i"]: b for b in blocos}
    bnd = fronteiras(blocos, tempos["dur"])
    planos = []
    for ids, cenas in C.PLANOS:
        ini, fim = bnd[ids[0]], bnd[ids[-1] + 1]
        pal_glob = [(p["w"], p["ini"], p["fim"], k, por_i[i]["voz"]) for k, i in enumerate(ids) for p in por_i[i]["palavras"]]
        cortes = [ini]
        for fn, kw, palavra in cenas[1:]:
            alvo = C.norm(palavra)
            tc = next((a for w, a, z, k, v in pal_glob if C.norm(w).startswith(alvo) and a > cortes[-1] + 0.5), None)
            if tc is None:
                print(f"  aviso: corte '{palavra}' nao achado nos blocos {ids}")
                tc = (cortes[-1] + fim) / 2
            cortes.append(tc - 0.25)
        cortes.append(fim)
        for k, (fn, kw, _) in enumerate(cenas):
            a, z = cortes[k], cortes[k + 1]
            pal = [(w, p0 - a, p1 - a, kk, v) for w, p0, p1, kk, v in pal_glob]
            bl = [(por_i[i]["t0"] - a, por_i[i]["t1"] - a) for i in ids]
            T = C.Tempo(z - a, pal, bl, [por_i[i]["voz"] for i in ids])
            spec = fn(T, **kw)
            for at in spec.get("atores", []):          # tempo global (boca pela voz) e palavras de cada personagem (gestos)
                at["_t0"] = a
                if at.get("falas"):
                    fl = at["falas"]
                    at["_pal"] = [(w, p0, p1) for w, p0, p1, kk, v in pal
                                  if any(f0 - 0.05 <= (p0 + p1) / 2 <= f1 + 0.05 for f0, f1 in fl)]
            planos.append({"t0": a, "t1": z, "spec": spec, "ids": ids, "nome": fn.__name__,
                           "secao": por_i[ids[0]].get("secao") if k == 0 else None})
    # mesmo cenario no plano seguinte: corte seco (dissolver dois enquadramentos do mesmo lugar deixa "fantasma");
    # se a camera for a mesma, ela continua de onde parou (sem pulo)
    for ant, p in zip(planos, planos[1:]):
        if p["secao"]:
            continue
        if ant["spec"].get("fundo") == p["spec"].get("fundo"):
            p["corte_seco"] = True
            ca, cp = ant["spec"].get("camera", {}), p["spec"].get("camera", {})
            if all(abs(ca.get(k_, 0) - cp.get(k_, 0)) < 1e-6 for k_ in ("zoom", "cx", "cy")) and not ca.get("movs") and not cp.get("movs"):
                z_fim = ca.get("zoom_fim", ca["zoom"] * 1.05)
                deriva = z_fim / max(1e-6, ca["zoom"])
                cp["zoom"] = z_fim
                cp["zoom_fim"] = z_fim * (1 + (deriva - 1) * 0.6)
    return planos, bnd


class Motor:
    def __init__(self, rot, tempos):
        self.rot, self.tempos = rot, tempos
        self.blocos = tempos["blocos"]
        self.planos, self.bnd = montar_planos(rot, tempos)
        self.legendas = montar_legendas(self.blocos)
        self.cache_leg, self.cache_spr = {}, {}
        self.cenas = {}
        secs = [b for b in self.blocos if b.get("secao") and b["secao"] != "abertura"]
        self.capitulos = []
        for n, b in enumerate(secs, 1):
            self.capitulos.append({"t": self.bnd[b["i"]], "n": n, "titulo": C.CAPITULOS.get(b["secao"], b["secao"])})
        b3 = next(b for b in self.blocos if b["i"] == 3)
        a0 = b3["t1"] + 0.45
        for p in self.planos:                    # comeca colada no corte de plano (sem 3 quadros soltos de cena antes dela)
            if b3["t1"] <= p["t0"] <= b3["t1"] + 1.0:
                a0 = p["t0"]
                break
        self.abertura = (a0, a0 + AB.DUR)
        for c in self.capitulos:                 # cartao que cairia embaixo da abertura entra logo depois dela
            if self.abertura[0] - CARD < c["t"] < self.abertura[1]:
                c["t"] = self.abertura[1] + 0.1

    def cena(self, k):
        if k not in self.cenas:
            if len(self.cenas) > 4:
                self.cenas.pop(next(iter(self.cenas)))
            self.cenas[k] = AF.CenaA(self.planos[k]["spec"])
        return self.cenas[k]

    def plano_em(self, t):
        for k, p in enumerate(self.planos):
            if p["t0"] <= t < p["t1"]:
                return k
        return len(self.planos) - 1

    def fundo(self, t, q):
        k = self.plano_em(t)
        p = self.planos[k]
        img = self.cena(k).quadro(t - p["t0"])
        ent = p["spec"].get("entrada")
        dt = t - p["t0"]
        if ent == "chicote" and dt < 0.22:              # whip: borrao horizontal entrando
            kk = 1 - dt / 0.22
            img = cv2.blur(img, (int(1 + 140 * kk), 1))
        return img

    def spr(self, chave, fn):
        if chave not in self.cache_spr:
            self.cache_spr[chave] = fn()
        return self.cache_spr[chave]

    def quadro(self, t, q):
        a0, a1 = self.abertura
        if a0 <= t < a1:
            return AB.quadro(t - a0)
        img = self.fundo(t, q)
        # titulo de capitulo (faixa inclinada entrando com velocidade)
        for c in self.capitulos:
            dt = t - c["t"]
            if 0 <= dt < CARD:
                ent = AN.ease_back(min(1.0, dt / 0.32), 1.4)
                sai = AN.suave((dt - (CARD - 0.35)) / 0.35) if dt > CARD - 0.35 else 0.0
                a = min(1.0, dt / 0.15) * (1 - sai)
                img[:] = cv2.convertScaleAbs(img, alpha=1 - 0.45 * a)
                cor = CORES_CAP[(c["n"] - 1) % len(CORES_CAP)]
                faixa = self.spr(("faixa", c["n"]), lambda: sprite_faixa(cor))
                s1 = self.spr(("capn", c["n"]), lambda: sprite_texto([f"CAPÍTULO {c['n']}"], fonte(F_LEG, 40, 900), cor=(255, 255, 255, 255),
                                                                     borda=3, cor_borda=(20, 10, 30, 255), sombra=4, espac=8))
                s2 = self.spr(("capt", c["n"]), lambda: sprite_texto([c["titulo"].upper()], fonte(F_LEG, tam_cabe(c["titulo"].upper(), 92, 1640),
                                                                                                         900), cor=(255, 255, 255, 255),
                                                                     borda=6, cor_borda=(20, 10, 30, 255), sombra=10))
                dx = (1 - ent) * -W * 0.9 + sai * W * 0.9
                base.colar(img, faixa, W / 2 + dx * 1.1, 540, a)
                base.colar(img, s1, W / 2 + dx * 0.8, 455, a)
                base.colar(img, s2, W / 2 + dx * 0.6, 560, a)
        # legenda
        for li, lg in enumerate(self.legendas):
            if lg["ini"] <= t < lg["fim"]:
                if a0 - 0.2 <= t < a1:
                    break
                wi = 0
                for j, tw in enumerate(lg["tempos"]):
                    if t >= tw:
                        wi = j
                kk = (li, wi)
                if kk not in self.cache_leg:
                    if len(self.cache_leg) > 200:
                        self.cache_leg.clear()
                    self.cache_leg[kk] = sprite_legenda(lg["palavras"], wi)
                s = self.cache_leg[kk]
                yc = 1000 - s.shape[0] / 2 + 40
                base.colar(img, s, W / 2, yc)
                if lg["voz"] != "narrador":
                    nome = NOMES_VOZ.get(lg["voz"], lg["voz"].upper())
                    cor = AN.TIPOS.get(COR_VOZ.get(lg["voz"], ""), {}).get("cor_tag", "#c8a060")
                    tag = self.spr(("tag", nome), lambda: sprite_pilula(nome, fonte(F_LEG, 30, 800), hex_rgba(cor, 240), (255, 255, 255, 255),
                                                                       pad=(20, 8)))
                    base.colar(img, tag, W / 2, yc - s.shape[0] / 2 + 6)
                break
        return img


def sprite_faixa(cor):
    """faixa inclinada (paralelogramo) com borda escura e linhas de velocidade"""
    img = Image.new("RGBA", (W + 400, 330), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = hex_rgba(cor, 245)
    d.polygon([(140, 20), (W + 400, 0), (W + 260, 310), (0, 330)], fill=(20, 10, 30, 255))
    d.polygon([(160, 34), (W + 370, 16), (W + 245, 296), (24, 314)], fill=c)
    for k in range(14):
        y = 50 + k * 18
        d.line((60 + (k * 97) % 400, y, 60 + (k * 97) % 400 + 220, y), fill=(255, 255, 255, 70), width=4)
    return base.pil_para_bgra_premult(img)


def linha_dourada(larg):
    img = Image.new("RGBA", (larg + 40, 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line((20, 20, larg + 20, 20), fill=(220, 180, 90, 255), width=3)
    cx = (larg + 40) // 2
    d.polygon([(cx, 8), (cx + 12, 20), (cx, 32), (cx - 12, 20)], fill=(235, 195, 100, 255))
    return base.pil_para_bgra_premult(img)


# ====================================================================== render
def render_plano(m, k, pasta):
    p = m.planos[k]
    q0, q1 = int(round(p["t0"] * FPS)), int(round(p["t1"] * FPS))
    if k == len(m.planos) - 1:
        q1 = int(round(m.tempos["dur"] * FPS))
    saida = os.path.join(pasta, f"plano_{k:03d}.mp4")
    if os.path.exists(saida):
        return
    tmp = saida[:-4] + ".tmp.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp],
                            stdin=subprocess.PIPE)
    for q in range(q0, q1):
        img = m.quadro(q / FPS, q)
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit(f"ffmpeg falhou no plano {k}")
    os.replace(tmp, saida)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roteiro")
    ap.add_argument("tempos")
    ap.add_argument("pasta")
    ap.add_argument("--grupo", default=None)
    ap.add_argument("--juntar", action="store_true")
    ap.add_argument("--stills", default=None)
    ap.add_argument("--folha", action="store_true")
    ap.add_argument("--planos", default=None, help="so estes planos (ex.: 3,4,10)")
    ap.add_argument("--voz")
    ap.add_argument("--musica")
    ap.add_argument("--sfx")
    a = ap.parse_args()
    rot = json.load(open(a.roteiro, encoding="utf-8"))
    tempos = json.load(open(a.tempos, encoding="utf-8"))
    os.makedirs(a.pasta, exist_ok=True)
    env = os.path.join(os.path.dirname(os.path.abspath(a.tempos)), "envelope_voz.npy")
    voz = os.path.join(os.path.dirname(os.path.abspath(a.tempos)), "voz.wav")
    if not os.path.exists(env) and os.path.exists(voz):
        import envelope_voz
        np.save(env, envelope_voz.calcular(voz))
    if os.path.exists(env):
        AN.carregar_envelope(env)
    m = Motor(rot, tempos)
    print(f"{len(m.planos)} planos, {tempos['dur'] / 60:.1f} min")
    if a.stills:
        for tt in a.stills.split(","):
            t = float(tt)
            cv2.imwrite(os.path.join(a.pasta, f"still_{t:07.2f}.jpg"), m.quadro(t, int(t * FPS)), [cv2.IMWRITE_JPEG_QUALITY, 90])
        return
    if a.folha:
        sel = [int(x) for x in a.planos.split(",")] if a.planos else range(len(m.planos))
        imgs, rot_ = [], []
        for k in sel:
            p = m.planos[k]
            for u in (0.15, 0.55, 0.92):
                t = p["t0"] + (p["t1"] - p["t0"]) * u
                imgs.append(cv2.resize(m.quadro(t, int(t * FPS)), (640, 360), interpolation=cv2.INTER_AREA))
                rot_.append(f"{k} {p['nome']} b{p['ids'][0]} {t:.1f}s")
        for pg in range(0, len(imgs), 24):
            lote = imgs[pg:pg + 24]
            while len(lote) % 3:
                lote.append(np.full_like(lote[0], 255))
            linhas = []
            for r in range(0, len(lote), 3):
                fila = []
                for j in range(3):
                    im = lote[r + j].copy()
                    if pg + r + j < len(rot_):
                        cv2.putText(im, rot_[pg + r + j], (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                    fila.append(im)
                linhas.append(np.hstack(fila))
            cv2.imwrite(os.path.join(a.pasta, f"folha_{pg // 24:02d}.jpg"), np.vstack(linhas), [cv2.IMWRITE_JPEG_QUALITY, 82])
        return
    if a.grupo:
        g, n = (int(x) for x in a.grupo.split("/"))
        durs = [(p["t1"] - p["t0"], k) for k, p in enumerate(m.planos)]
        cargas = [0.0] * n
        dono = {}
        for d, k in sorted(durs, reverse=True):
            j = cargas.index(min(cargas))
            cargas[j] += d
            dono[k] = j
        sel = [k for k in range(len(m.planos)) if dono[k] == g]
        if a.planos:
            sel = [int(x) for x in a.planos.split(",")]
        for k in sel:
            render_plano(m, k, a.pasta)
            print(f"plano {k} ok", flush=True)
        return
    if a.juntar:
        lista = os.path.join(a.pasta, "lista.txt")
        with open(lista, "w") as fl:
            for k in range(len(m.planos)):
                arq = os.path.join(a.pasta, f"plano_{k:03d}.mp4")
                if not os.path.exists(arq):
                    sys.exit(f"falta o plano {k}")
                fl.write(f"file '{os.path.abspath(arq)}'\n")
        video = os.path.join(a.pasta, "video_mudo.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", video], check=True)
        print("video mudo ok")


if __name__ == "__main__":
    main()
