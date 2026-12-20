#!/usr/bin/env python3
"""Fabrica de Shorts: roteiro em cenas + tempos das palavras (+ narracao) -> MP4 vertical 1080x1920.

uso:
  render.py roteiro.json tempos.json pasta_emojis saida.mp4 [--voz narracao.wav] [--previa] [--stills 3.2,18.5]
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cairocffi as cairo
import cairosvg
import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import sfx as SFX

W, H, FPS = 1080, 1920, 30
FONTE_LEGENDA = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
FONTE_LEGENDA_ALT = "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
FONTE_DESTAQUE = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
AMARELO = (255, 225, 77)
PALAVRAS_LIGACAO = {"o", "a", "os", "as", "um", "uma", "de", "da", "do", "das", "dos", "e", "que", "em", "no",
                    "na", "nos", "nas", "pra", "pro", "por", "com", "ao", "num", "numa", "se", "tao", "mais",
                    "aos", "pelo", "pela", "pelos", "pelas", "pras", "pros", "sem", "como", "quando", "ou", "nem",
                    "mas", "sobre", "entre", "ate", "seu", "sua", "seus", "suas", "meu", "minha", "nosso", "nossa",
                    "esse", "essa", "este", "esta", "aquele", "aquela"}

EMOJI_CENTRO = (540, 860)
EMOJI_TAM = 520
DESTAQUE_Y = 370
LEGENDA_Y = 1305
EXTRAS_DY = 50  # desloca os extras junto com o emoji principal


# ---------------------------------------------------------------- utilidades
def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s)


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hex_bgr(h):
    r, g, b = hex_rgb(h)
    return (b, g, r)


def ease_out_back(x, s=1.9):
    x = min(max(x, 0.0), 1.0) - 1.0
    return x * x * ((s + 1) * x + s) + 1.0


def ease_out_cubic(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def pop(tl, dur=0.32):
    if tl < 0:
        return 0.0
    return ease_out_back(tl / dur) if tl < dur else 1.0


def premultiplicar(bgra):
    a = bgra[..., 3:4].astype(np.uint16)
    out = bgra.copy()
    out[..., :3] = ((bgra[..., :3].astype(np.uint16) * a + 127) // 255).astype(np.uint8)
    return out


def transformar(spr, escala, angulo=0.0):
    if spr is None or escala <= 0.02:
        return None
    h, w = spr.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), angulo, escala)
    c, s = abs(M[0, 0]), abs(M[0, 1])
    nw, nh = int(h * s + w * c) + 2, int(h * c + w * s) + 2
    M[0, 2] += nw / 2 - w / 2
    M[1, 2] += nh / 2 - h / 2
    return cv2.warpAffine(spr, M, (nw, nh), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def colar(dst, spr, cx, cy, opacidade=1.0):
    """Cola sprite BGRA pre-multiplicado centralizado em (cx, cy)."""
    if spr is None:
        return
    h, w = spr.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if xb <= xa or yb <= ya:
        return
    s = spr[ya - y0:yb - y0, xa - x0:xb - x0]
    if opacidade < 0.999:
        s = (s.astype(np.uint16) * int(opacidade * 256) >> 8).astype(np.uint8)
    roi = dst[ya:yb, xa:xb]
    a = s[..., 3:4].astype(np.uint16)
    roi[:] = np.minimum(255, s[..., :3].astype(np.uint16) + (roi.astype(np.uint16) * (255 - a) + 127) // 255)


def somar(dst, spr, cx, cy):
    h, w = spr.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if xb <= xa or yb <= ya:
        return
    dst[ya:yb, xa:xb] = cv2.add(dst[ya:yb, xa:xb], spr[ya - y0:yb - y0, xa - x0:xb - x0])


def pil_para_bgra_premult(img):
    return premultiplicar(cv2.cvtColor(np.array(img), cv2.COLOR_RGBA2BGRA))


# ---------------------------------------------------------------- recursos
class Emojis:
    def __init__(self, pasta):
        self.pasta = pasta
        self.cache = {}

    def svg(self, nome):
        base = os.path.join(self.pasta, nome)
        for sub in ("Color", os.path.join("Default", "Color")):
            d = os.path.join(base, sub)
            if os.path.isdir(d):
                arqs = sorted(f for f in os.listdir(d) if f.endswith(".svg"))
                if arqs:
                    return os.path.join(d, arqs[0])
        raise FileNotFoundError(f"emoji nao encontrado: {nome}")

    def bgra(self, nome, tam):
        """BGRA NAO pre-multiplicado."""
        k = (nome, tam)
        if k not in self.cache:
            png = cairosvg.svg2png(url=self.svg(nome), output_width=tam, output_height=tam)
            self.cache[k] = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_UNCHANGED)
        return self.cache[k]

    def sprite(self, nome, tam):
        return premultiplicar(self.bgra(nome, tam))


_fontes = {}


def fonte_legenda(tam):
    k = ("leg", tam)
    if k not in _fontes:
        try:
            f = ImageFont.truetype(FONTE_LEGENDA, tam)
            f.set_variation_by_axes([900])
        except Exception:
            f = ImageFont.truetype(FONTE_LEGENDA_ALT, tam)
        _fontes[k] = f
    return _fontes[k]


def texto_legenda(palavra):
    p = palavra.upper()
    if p.endswith("..."):
        return p
    return re.sub(r"[.,;:]+$", "", p)


def render_legenda(palavras, destaque_idx, tam=82, largura_max=900):
    f = fonte_legenda(tam)
    esp = f.getlength(" ")
    linhas, cur = [[]], 0.0
    for i, w in enumerate(palavras):
        wl = f.getlength(w)
        if linhas[-1] and cur + esp + wl > largura_max:
            linhas.append([])
            cur = 0.0
        if linhas[-1]:
            cur += esp
        linhas[-1].append(i)
        cur += wl
    # nao termina linha com artigo/preposicao ("EM / CHAMAS" vira "/ EM CHAMAS")
    for k in range(len(linhas) - 1):
        while len(linhas[k]) > 1 and norm(palavras[linhas[k][-1]]) in PALAVRAS_LIGACAO:
            linhas[k + 1].insert(0, linhas[k].pop())
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.02)
    borda = 9
    larguras = [sum(f.getlength(palavras[i]) for i in ln) + esp * (len(ln) - 1) for ln in linhas]
    bw, bh = int(max(larguras)) + 2 * borda + 40, lh * len(linhas) + 2 * borda + 40
    img = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    sombra = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(img), ImageDraw.Draw(sombra)
    y = 20 + borda
    for li, ln in enumerate(linhas):
        x = (bw - larguras[li]) / 2
        for i in ln:
            cor = AMARELO + (255,) if i == destaque_idx else (255, 255, 255, 255)
            ds.text((x, y + 8), palavras[i], font=f, fill=(0, 0, 0, 170), stroke_width=borda, stroke_fill=(0, 0, 0, 170))
            d.text((x, y), palavras[i], font=f, fill=cor, stroke_width=borda, stroke_fill=(10, 10, 10, 255))
            x += f.getlength(palavras[i]) + esp
        y += lh
    sombra = sombra.filter(ImageFilter.GaussianBlur(7))
    return pil_para_bgra_premult(Image.alpha_composite(sombra, img))


def _cairo_para_np(surf):
    surf.flush()
    h, w, st = surf.get_height(), surf.get_width(), surf.get_stride()
    return np.ndarray((h, w, 4), np.uint8, buffer=surf.get_data(), strides=(st, 4, 1)).copy()


def _ret_arredondado(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def render_destaque(texto, cor_hex, largura_max=960, tam=136):
    f = ImageFont.truetype(FONTE_DESTAQUE, tam)
    while f.getlength(texto) > largura_max - 110 and tam > 70:
        tam -= 6
        f = ImageFont.truetype(FONTE_DESTAQUE, tam)
    l, t, r, b = f.getbbox(texto)
    tw, th = r - l, b - t
    padx, pady, m = 46, 26, 34
    bw, bh = tw + 2 * padx, th + 2 * pady
    W2, H2 = bw + 2 * m, bh + 2 * m + 14
    # sombra e caixa com cairo (anti-aliasing de verdade)
    s1 = cairo.ImageSurface(cairo.FORMAT_ARGB32, W2, H2)
    c1 = cairo.Context(s1)
    _ret_arredondado(c1, m, m + 14, bw, bh, 30)
    c1.set_source_rgba(0, 0, 0, 0.55)
    c1.fill()
    sombra = cv2.GaussianBlur(_cairo_para_np(s1), (0, 0), 9)
    s2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, W2, H2)
    c2 = cairo.Context(s2)
    rr, gg, bb = [v / 255 for v in hex_rgb(cor_hex)]
    _ret_arredondado(c2, m, m, bw, bh, 30)
    c2.set_source_rgba(rr, gg, bb, 1)
    c2.fill_preserve()
    c2.set_source_rgba(1, 1, 1, 1)
    c2.set_line_width(7)
    c2.stroke()
    caixa = _cairo_para_np(s2)
    a = caixa[..., 3:4].astype(np.uint16)
    base = (caixa.astype(np.uint16) + (sombra.astype(np.uint16) * (255 - a) + 127) // 255).clip(0, 255).astype(np.uint8)
    # desfaz pre-multiplicacao para o PIL escrever o texto
    a = base[..., 3:4].astype(np.float32) / 255.0
    rgb = np.where(a > 0, base[..., :3] / np.maximum(a, 1e-6), 0).clip(0, 255).astype(np.uint8)
    img = Image.fromarray(cv2.cvtColor(np.dstack([rgb, base[..., 3]]), cv2.COLOR_BGRA2RGBA))
    ImageDraw.Draw(img).text((m + padx - l, m + pady - t), texto, font=f, fill=(255, 255, 255, 255),
                             stroke_width=6, stroke_fill=(15, 15, 15, 255))
    return pil_para_bgra_premult(img)


def render_selo(texto):
    f = ImageFont.truetype(FONTE_LEGENDA_ALT, 34)
    l, t, r, b = f.getbbox(texto)
    w, h = r - l + 56, b - t + 30
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    _ret_arredondado(c, 0, 0, w, h, h / 2)
    c.set_source_rgba(0, 0, 0, 0.55)
    c.fill()
    base = _cairo_para_np(s)
    a = base[..., 3:4].astype(np.float32) / 255.0
    rgb = np.where(a > 0, base[..., :3] / np.maximum(a, 1e-6), 0).clip(0, 255).astype(np.uint8)
    img = Image.fromarray(cv2.cvtColor(np.dstack([rgb, base[..., 3]]), cv2.COLOR_BGRA2RGBA))
    ImageDraw.Draw(img).text((28 - l, 15 - t), texto, font=f, fill=(255, 255, 255, 235))
    return pil_para_bgra_premult(img)


class Fundo:
    """Degrade + bolhas de luz andando, desenhado em 1/4 do tamanho e ampliado."""

    def __init__(self, topo, base, cor, seed):
        qw, qh = W // 4, H // 4
        t = np.linspace(0, 1, qh, dtype=np.float32)[:, None, None]
        grad = np.array(hex_bgr(topo), np.float32) * (1 - t) + np.array(hex_bgr(base), np.float32) * t
        grad = np.repeat(grad, qw, axis=1)
        yy, xx = np.mgrid[0:qh, 0:qw].astype(np.float32)
        r = np.sqrt(((xx - qw / 2) / (qw / 2)) ** 2 + ((yy - qh / 2) / (qh / 2)) ** 2)
        vin = np.clip(1.0 - 0.32 * np.clip(r - 0.55, 0, 2), 0.5, 1.0)[..., None]
        self.base = np.clip(grad * vin, 0, 255).astype(np.uint8)
        rng = np.random.default_rng(seed)
        acc = np.array(hex_bgr(cor), np.float32)
        self.bolhas = []
        for _ in range(4):
            bs = int(rng.uniform(110, 190))
            yy, xx = np.mgrid[0:bs, 0:bs].astype(np.float32)
            d = np.sqrt((xx - bs / 2) ** 2 + (yy - bs / 2) ** 2) / (bs / 2)
            spr = (np.clip(1 - d, 0, 1)[..., None] ** 2 * acc * rng.uniform(0.35, 0.6)).astype(np.uint8)
            self.bolhas.append((spr, rng.uniform(0, qw), rng.uniform(0, qh), rng.uniform(0, 6.28), rng.uniform(0.25, 0.5)))

    def quadro(self, t):
        q = self.base.copy()
        for spr, bx, by, fase, vel in self.bolhas:
            somar(q, spr, bx + 45 * math.sin(t * vel + fase), by + 70 * math.cos(t * vel * 0.8 + fase))
        return cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)


# ---------------------------------------------------------------- planejamento
def planejar(roteiro, tempos):
    palavras = tempos["palavras"]
    cenas = roteiro["cenas"]
    por_cena = [[p for p in palavras if p["cena"] == i] for i in range(len(cenas))]
    ini = []
    for i, ps in enumerate(por_cena):
        if i == 0:
            ini.append(0.0)
        else:
            fim_ant = por_cena[i - 1][-1]["fim"]
            ini.append(max(fim_ant + 0.02, ps[0]["ini"] - 0.12))
    fim_total = por_cena[-1][-1]["fim"] + 1.3
    planos = []
    for i, cena in enumerate(cenas):
        t0 = ini[i]
        t1 = ini[i + 1] if i + 1 < len(cenas) else fim_total
        ps = por_cena[i]

        def quando(palavra, padrao=None):
            alvo = norm(palavra)
            for p in ps:
                if norm(p["w"]) == alvo:
                    return p["ini"]
            print(f"  aviso: palavra '{palavra}' nao achada na cena {i + 1}")
            return t0 + 0.4 if padrao is None else padrao

        # legendas: blocos de ate 3 palavras / 16 letras, quebrando na pontuacao
        blocos, atual, letras = [], [], 0
        for p in ps:
            txt = texto_legenda(p["w"])
            pontuado = bool(atual) and re.search(r"[.,!?;:…]$", atual[-1]["w"])
            if atual and (pontuado or len(atual) >= 3 or letras + len(txt) > 16):
                # nao deixa artigo/preposicao pendurado no fim do bloco ("POR ISSO O")
                levar = []
                while not pontuado and len(atual) > 1 and (norm(atual[-1]["w"]) in PALAVRAS_LIGACAO
                                                            or re.fullmatch(r"\d+[º°]?", atual[-1]["w"])):
                    levar.insert(0, atual.pop())
                blocos.append(atual)
                atual = levar
                letras = sum(len(texto_legenda(x["w"])) + 1 for x in atual)
            atual.append(p)
            letras += len(txt) + 1
        if atual:
            blocos.append(atual)
        legendas = []
        for bi, b in enumerate(blocos):
            a = b[0]["ini"]
            prox = blocos[bi + 1][0]["ini"] if bi + 1 < len(blocos) else t1
            z = min(prox, b[-1]["fim"] + 0.55, t1)
            legendas.append({"ini": a, "fim": z, "palavras": [texto_legenda(p["w"]) for p in b],
                             "tempos": [p["ini"] for p in b]})
        extras = []
        for e in cena.get("extras", []):
            extras.append(dict(e, t=quando(e["palavra"]) + e.get("atraso", 0.0)))
        dest_t = quando(cena["destaque_palavra"]) if cena.get("destaque_palavra") else t0
        efeito = dict(cena.get("efeito", {}))
        if efeito.get("palavra"):
            efeito["t"] = quando(efeito["palavra"])
        planos.append({"i": i, "cena": cena, "t0": t0, "t1": t1, "legendas": legendas,
                       "extras": extras, "dest_t": dest_t, "efeito": efeito})
    return planos, fim_total


# ---------------------------------------------------------------- desenho
class Cena:
    def __init__(self, plano, emojis, previa):
        self.p = plano
        c = plano["cena"]
        self.fundo = Fundo(c["fundo"][0], c["fundo"][1], c["cor"], seed=plano["i"] * 17 + 3)
        self.emoji_bgra = emojis.bgra(c["emoji"], EMOJI_TAM)
        self.emoji = premultiplicar(self.emoji_bgra)
        ef = plano["efeito"].get("tipo")
        if ef == "pulsa_ate":
            cinza = cv2.cvtColor(cv2.cvtColor(self.emoji_bgra[..., :3], cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
            mist = cv2.addWeighted(cinza, 0.8, self.emoji_bgra[..., :3], 0.2, 0)
            self.emoji_cinza = premultiplicar(np.dstack([mist, self.emoji_bgra[..., 3]]))
        if ef == "camuflagem":
            self.hsv = cv2.cvtColor(self.emoji_bgra[..., :3], cv2.COLOR_BGR2HSV)
        self.extras = [(e, emojis.sprite(e["emoji"], e["tam"])) for e in plano["extras"]]
        self.destaque = render_destaque(c["destaque"], c["cor"]) if c.get("destaque") else None
        self.cache_leg = {}
        self.selo = render_selo("PRÉVIA • A VOZ ENTRA DEPOIS") if previa else None

    def legenda_sprite(self, li, wi):
        k = (li, wi)
        if k not in self.cache_leg:
            self.cache_leg[k] = render_legenda(self.p["legendas"][li]["palavras"], wi)
        return self.cache_leg[k]

    def desenhar(self, t):
        p = self.p
        tl = t - p["t0"]
        img = self.fundo.quadro(t)
        # emoji principal
        esc = pop(tl, 0.42) * (1 + 0.025 * math.sin(2 * math.pi * tl / 2.4))
        ang = 3.0 * math.sin(2 * math.pi * tl / 3.3)
        cy = EMOJI_CENTRO[1] + 14 * math.sin(2 * math.pi * tl / 2.2)
        spr = self.emoji
        ef = p["efeito"]
        tipo = ef.get("tipo")
        if tipo == "pulsa_ate":
            if t < ef["t"]:
                batida = max(0.0, math.sin(2 * math.pi * 1.25 * tl)) ** 8
                esc *= 1 + 0.09 * batida
            else:
                spr = self.emoji_cinza
                dt = t - ef["t"]
                if dt < 0.35:  # tremidinha quando para
                    ang += 6 * math.sin(dt * 60) * (1 - dt / 0.35)
        elif tipo == "camuflagem" and t >= ef["t"]:
            hsv = self.hsv.copy()
            desloc = int(((t - ef["t"]) * 140) % 180)
            hsv[..., 0] = ((hsv[..., 0].astype(np.int16) + desloc) % 180).astype(np.uint8)
            spr = premultiplicar(np.dstack([cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR), self.emoji_bgra[..., 3]]))
        elif tipo == "sino":
            ciclo = tl % 2.2
            ang = 16 * math.sin(2 * math.pi * 3.0 * ciclo) * math.exp(-ciclo * 2.2)
        colar(img, transformar(spr, esc, ang), EMOJI_CENTRO[0], cy)
        # extras
        for k, (e, s) in enumerate(self.extras):
            dt = t - e["t"]
            if dt < 0:
                continue
            ex = pop(dt, 0.3)
            ey = e["y"] + EXTRAS_DY + 8 * math.sin(2 * math.pi * dt / 1.7 + k * 1.3)
            ea = 6 * math.sin(2 * math.pi * dt / 2.3 + k) + (1 - ease_out_cubic(dt / 0.3)) * -18
            colar(img, transformar(s, ex, ea), e["x"], ey)
        # destaque
        if self.destaque is not None and t >= p["dest_t"]:
            dt = t - p["dest_t"]
            de = pop(dt, 0.3) * (1 + 0.015 * math.sin(2 * math.pi * dt / 1.6))
            da = -3 - 11 * (1 - ease_out_cubic(dt / 0.3))
            colar(img, transformar(self.destaque, de, da), W / 2, DESTAQUE_Y)
        # legenda
        for li, leg in enumerate(p["legendas"]):
            if leg["ini"] <= t < leg["fim"]:
                wi = 0
                for j, tw in enumerate(leg["tempos"]):
                    if t >= tw:
                        wi = j
                s = self.legenda_sprite(li, wi)
                le = 0.86 + 0.14 * ease_out_back((t - leg["ini"]) / 0.14) if t - leg["ini"] < 0.14 else 1.0
                colar(img, transformar(s, le) if le != 1.0 else s, W / 2, LEGENDA_Y)
                break
        if self.selo is not None:
            colar(img, self.selo, W / 2, 112)
        return img


# ---------------------------------------------------------------- audio
def trilha_efeitos(planos, duracao):
    ev = []
    for p in planos:
        ev.append((p["t0"], SFX.whoosh(seed=p["i"] + 1), 0.9))
        if p["cena"].get("destaque"):
            ev.append((p["dest_t"], SFX.impacto(), 0.8))
        for k, e in enumerate(p["extras"]):
            ev.append((e["t"], SFX.pop(1.0 + 0.12 * (k % 3)), 0.7))
        ef = p["efeito"]
        if ef.get("tipo") == "pulsa_ate":
            b = 0.0
            while p["t0"] + b < ef["t"] - 0.1:
                ev.append((p["t0"] + b, SFX.coracao(), 0.8))
                b += 1 / 1.25
            ev.append((ef["t"], SFX.bipe_reto(1.1), 0.9))
        if ef.get("tipo") == "sino":
            ev.append((p["t0"] + 0.05, SFX.ding(), 0.8))
    return SFX.mixar(ev, duracao)


# ---------------------------------------------------------------- principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roteiro")
    ap.add_argument("tempos")
    ap.add_argument("emojis")
    ap.add_argument("saida")
    ap.add_argument("--voz")
    ap.add_argument("--previa", action="store_true")
    ap.add_argument("--stills")
    a = ap.parse_args()

    roteiro = json.load(open(a.roteiro, encoding="utf-8"))
    tempos = json.load(open(a.tempos, encoding="utf-8"))
    planos, duracao = planejar(roteiro, tempos)
    emojis = Emojis(a.emojis)
    pasta = os.path.dirname(os.path.abspath(a.saida))
    base = os.path.splitext(os.path.basename(a.saida))[0]

    if a.stills:
        cenas = {}
        for ts in a.stills.split(","):
            t = float(ts)
            p = next(p for p in planos if p["t0"] <= t < p["t1"])
            if p["i"] not in cenas:
                cenas[p["i"]] = Cena(p, emojis, a.previa)
            out = os.path.join(pasta, f"{base}_still_{t:05.1f}.jpg")
            cv2.imwrite(out, cenas[p["i"]].desenhar(t), [cv2.IMWRITE_JPEG_QUALITY, 90])
            print(out)
        return

    arquivos = []
    for p in planos:
        cena = Cena(p, emojis, a.previa)
        f0, f1 = int(round(p["t0"] * FPS)), int(round(p["t1"] * FPS))
        nome = os.path.join(pasta, f"{base}_cena{p['i'] + 1:02d}.mp4")
        tmp = nome[:-4] + ".tmp.mp4"
        proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                                 "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                                 "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp],
                                stdin=subprocess.PIPE)
        for f in range(f0, f1):
            proc.stdin.write(cena.desenhar(f / FPS).tobytes())
        proc.stdin.close()
        if proc.wait() != 0:
            sys.exit(f"falha ao codificar a cena {p['i'] + 1}")
        os.replace(tmp, nome)
        arquivos.append(nome)
        print(f"cena {p['i'] + 1}: {f1 - f0} quadros")

    lista = os.path.join(pasta, f"{base}_lista.txt")
    with open(lista, "w") as fl:
        for n in arquivos:
            fl.write(f"file '{n}'\n")
    so_video = os.path.join(pasta, f"{base}_video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista,
                    "-c", "copy", so_video], check=True)

    dur_video = sum(int(round(p["t1"] * FPS)) - int(round(p["t0"] * FPS)) for p in planos) / FPS
    efeitos = os.path.join(pasta, f"{base}_efeitos.wav")
    sf.write(efeitos, trilha_efeitos(planos, dur_video), SFX.SR)
    tmp = a.saida[:-4] + ".tmp.mp4"
    if a.voz:
        filtro = ("[1:a]aresample=44100,loudnorm=I=-14:TP=-1.5:LRA=11,apad[v];[2:a]volume=0.35,apad[e];"
                  "[v][e]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]")
        entradas = ["-i", a.voz, "-i", efeitos]
    else:
        filtro = "[1:a]loudnorm=I=-20:TP=-2,aresample=44100[a]"
        entradas = ["-i", efeitos]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", so_video] + entradas +
                   ["-filter_complex", filtro, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-t", f"{dur_video:.3f}", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, a.saida)
    print(f"pronto: {a.saida} ({dur_video:.1f}s)")


if __name__ == "__main__":
    main()
