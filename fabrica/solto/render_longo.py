#!/usr/bin/env python3
"""Video longo 16:9 com fotos reais: movimento nas fotos (Ken Burns), legenda palavra por palavra,
ano no canto, destaques, emojis, card de post, credito de cada foto, efeitos e trilha original.

uso: render_longo.py roteiro.json tempos.json mapa_fotos.json pasta_midia pasta_emojis saida.mp4
       [--voz narracao.wav] [--stills 3.2,18.5] [--de 0 --ate 60] [--vertical]
mapa_fotos.json: {"BODE_NOITE": "bode_12.jpg", ...} e opcionalmente {"_creditos": "creditos.json"}
"""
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
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import render as base
import sfx as SFX

FPS = 30
FONTE_ANO = base.FONTE_DESTAQUE
FONTE_CREDITO = base.FONTE_LEGENDA_ALT


class Layout:
    def __init__(self, vertical):
        self.vertical = vertical
        if vertical:
            self.W, self.H = 1080, 1920
            self.leg_y, self.leg_tam, self.leg_larg = 1310, 80, 920
            self.dest_y, self.dest_larg, self.dest_tam = 380, 960, 120
            self.card_xy = (540, 820)
            self.ano_xy = (60, 165)
            self.grad_h = 0
        else:
            self.W, self.H = 1920, 1080
            self.leg_y, self.leg_tam, self.leg_larg = 968, 62, 1500
            self.dest_y, self.dest_larg, self.dest_tam = 165, 1500, 104
            self.card_xy = (960, 470)
            self.ano_xy = (60, 70)
            self.grad_h = 400


# ---------------------------------------------------------------- fotos
def ease_io(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


class Foto:
    FOLGA = 1.12

    def __init__(self, caminho, seed, L):
        self.L = L
        img = cv2.imread(caminho, cv2.IMREAD_COLOR)
        if img is None:
            raise FileNotFoundError(caminho)
        h, w = img.shape[:2]
        W2, H2 = int(L.W * self.FOLGA), int(L.H * self.FOLGA)
        ar, alvo = w / h, L.W / L.H
        if 1.25 <= ar <= 1.6 * alvo:  # paisagem (4:3, 3:2, 16:9): recorta e preenche a tela
            s = max(W2 / w, H2 / h)
            img = cv2.resize(img, (int(w * s + 0.5), int(h * s + 0.5)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
            y0, x0 = (img.shape[0] - H2) // 2, (img.shape[1] - W2) // 2
            self.src = img[y0:y0 + H2, x0:x0 + W2].copy()
        else:  # foto em pe (ou muito larga): fundo borrado + foto inteira por cima
            s = max(W2 / w, H2 / h)
            fundo = cv2.resize(img, (int(w * s + 0.5), int(h * s + 0.5)), interpolation=cv2.INTER_AREA)
            y0, x0 = (fundo.shape[0] - H2) // 2, (fundo.shape[1] - W2) // 2
            fundo = fundo[y0:y0 + H2, x0:x0 + W2]
            peq = cv2.resize(fundo, (W2 // 8, H2 // 8), interpolation=cv2.INTER_AREA)
            peq = cv2.GaussianBlur(peq, (0, 0), 6)
            fundo = cv2.resize(peq, (W2, H2), interpolation=cv2.INTER_LINEAR)
            fundo = cv2.convertScaleAbs(fundo, alpha=0.55, beta=0)
            # no vertical, a foto deitada ocupa mais tela (corta um pouco das laterais)
            s2 = min(W2 * (1.25 if L.vertical else 0.92) / w, H2 * 0.92 / h)
            fg = cv2.resize(img, (int(w * s2), int(h * s2)), interpolation=cv2.INTER_AREA if s2 < 1 else cv2.INTER_CUBIC)
            fy, fx = (H2 - fg.shape[0]) // 2, (W2 - fg.shape[1]) // 2
            ya, xa = max(0, fy), max(0, fx)
            fundo[ya:ya + min(H2, fg.shape[0]), xa:xa + min(W2, fg.shape[1])] = fg[ya - fy:ya - fy + min(H2, fg.shape[0]), xa - fx:xa - fx + min(W2, fg.shape[1])]
            self.src = fundo
        rng = np.random.default_rng(seed)
        zoom_in = rng.random() < 0.6
        self.z0, self.z1 = (1.0, 1.085) if zoom_in else (1.085, 1.0)
        m = (self.FOLGA - 1.085) / 2 + 0.03
        self.c0 = (rng.uniform(-m, m), rng.uniform(-m, m))
        self.c1 = (rng.uniform(-m, m), rng.uniform(-m, m))

    def quadro(self, u):
        e = ease_io(u)
        z = self.z0 + (self.z1 - self.z0) * e
        W, H = self.L.W, self.L.H
        hs, ws = self.src.shape[:2]
        cx = ws / 2 + (self.c0[0] + (self.c1[0] - self.c0[0]) * e) * W
        cy = hs / 2 + (self.c0[1] + (self.c1[1] - self.c0[1]) * e) * H
        # a fonte e FOLGA vezes maior que a saida; com z=1 mostra o miolo em escala 1:1
        s = z * self.FOLGA * W / ws
        M = np.array([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]], np.float32)
        return cv2.warpAffine(self.src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------- graficos
def render_ano(texto, cor):
    f = ImageFont.truetype(FONTE_ANO, 86)
    l, t, r, b = f.getbbox(texto)
    w, h = r - l + 52, b - t + 30
    img = Image.new("RGBA", (w + 24, h + 30), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([12, 20, 12 + w, 20 + h], 18, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    img = Image.alpha_composite(sh, img)
    arr = cv2.cvtColor(np.array(img), cv2.COLOR_RGBA2BGRA)
    import cairocffi as cairo
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, arr.shape[1], arr.shape[0])
    c = cairo.Context(s)
    base._ret_arredondado(c, 12, 12, w, h, 18)
    rr, gg, bb = [v / 255 for v in base.hex_rgb(cor)]
    c.set_source_rgba(rr, gg, bb, 1)
    c.fill()
    caixa = base._cairo_para_np(s)
    a = caixa[..., 3:4].astype(np.uint16)
    sombra_pm = base.premultiplicar(arr)
    comp = (caixa.astype(np.uint16) + (sombra_pm.astype(np.uint16) * (255 - a) + 127) // 255).clip(0, 255).astype(np.uint8)
    af = comp[..., 3:4].astype(np.float32) / 255.0
    rgb = np.where(af > 0, comp[..., :3] / np.maximum(af, 1e-6), 0).clip(0, 255).astype(np.uint8)
    pil = Image.fromarray(cv2.cvtColor(np.dstack([rgb, comp[..., 3]]), cv2.COLOR_BGRA2RGBA))
    ImageDraw.Draw(pil).text((12 + 26 - l, 12 + 15 - t), texto, font=f, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(20, 20, 20, 255))
    return base.pil_para_bgra_premult(pil)


def render_destaque(texto, cor, largura, tam):
    return base.render_destaque(texto, cor, largura_max=largura, tam=tam)


def render_credito(texto):
    f = ImageFont.truetype(FONTE_CREDITO, 21)
    l, t, r, b = f.getbbox(texto)
    w, h = r - l + 24, b - t + 14
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 8, fill=(0, 0, 0, 120))
    d.text((12 - l, 7 - t), texto, font=f, fill=(255, 255, 255, 215))
    return base.pil_para_bgra_premult(img)


def render_card(texto, hora, emojis):
    """Card de post generico (sem marca de rede social): avatar de bode, nome, texto e horario."""
    W, Hh = 900, 300
    import cairocffi as cairo
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W + 60, Hh + 60)
    c = cairo.Context(s)
    base._ret_arredondado(c, 30, 40, W, Hh, 34)
    c.set_source_rgba(0, 0, 0, 0.45)
    c.fill()
    sombra = cv2.GaussianBlur(base._cairo_para_np(s), (0, 0), 12)
    s2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, W + 60, Hh + 60)
    c2 = cairo.Context(s2)
    base._ret_arredondado(c2, 30, 30, W, Hh, 34)
    c2.set_source_rgba(1, 1, 1, 1)
    c2.fill()
    caixa = base._cairo_para_np(s2)
    a = caixa[..., 3:4].astype(np.uint16)
    comp = (caixa.astype(np.uint16) + (sombra.astype(np.uint16) * (255 - a) + 127) // 255).clip(0, 255).astype(np.uint8)
    af = comp[..., 3:4].astype(np.float32) / 255.0
    rgb = np.where(af > 0, comp[..., :3] / np.maximum(af, 1e-6), 0).clip(0, 255).astype(np.uint8)
    pil = Image.fromarray(cv2.cvtColor(np.dstack([rgb, comp[..., 3]]), cv2.COLOR_BGRA2RGBA))
    d = ImageDraw.Draw(pil)
    fn = base.fonte_legenda(40)
    fu = ImageFont.truetype(FONTE_CREDITO, 30)
    ft = base.fonte_legenda(58)
    d.text((200, 62), "Gävlebocken", font=fn, fill=(20, 20, 20, 255))
    d.text((200, 112), "@Gavlebocken", font=fu, fill=(110, 110, 110, 255))
    d.text((60, 180), texto, font=ft, fill=(15, 15, 15, 255))
    try:  # emoji desenhado (a fonte nao tem os simbolos de emoji)
        rel = emojis.bgra("Relieved face", 70)
        x_fim = 60 + ft.getlength(texto) + 18
        pil.alpha_composite(Image.fromarray(cv2.cvtColor(rel, cv2.COLOR_BGRA2RGBA)), (int(x_fim), 186))
    except FileNotFoundError:
        pass
    d.text((W - 150, 70), hora, font=fu, fill=(110, 110, 110, 255))
    av = emojis.bgra("Goat", 120)
    av_rgba = Image.fromarray(cv2.cvtColor(av, cv2.COLOR_BGRA2RGBA))
    circ = Image.new("RGBA", (130, 130), (0, 0, 0, 0))
    ImageDraw.Draw(circ).ellipse([0, 0, 129, 129], fill=(255, 236, 200, 255))
    pil.alpha_composite(circ, (55, 50))
    pil.alpha_composite(av_rgba, (60, 55))
    return base.pil_para_bgra_premult(pil)


def gradiente_inferior(L):
    if L.grad_h <= 0:
        return None
    y = np.linspace(0, 1, L.grad_h, dtype=np.float32)[:, None]
    a = (y ** 1.6) * 0.72
    fator = np.repeat(((1 - a) * 255).astype(np.uint8)[..., None], 3, axis=2)
    return np.repeat(fator, L.W, axis=1)


# ---------------------------------------------------------------- planejamento
def montar_anim(spec, planos, t0, t1, quando):
    """cena de bonecos palito do bloco. Tempos podem ser numeros (s desde o inicio da cena) ou "@palavra"
    (a hora em que a palavra e falada). "continua": true = mesma cena do bloco anterior, sem corte:
    as acoes, objetos e baloes deste bloco sao somados a ela."""
    import copy

    def conv(v, base_t):
        if isinstance(v, str) and v.startswith("@"):
            p = v[1:]
            atraso = 0.0
            if "+" in p:
                p, d = p.split("+", 1)
                atraso = float(d)
            return round(quando(p) + atraso - base_t, 3)
        return v

    T_UNICO = ("cobertor_t", "vinho_t", "raiz_t", "vazio_t", "fogo_t", "entra_t", "sai_t")
    T_FAIXA = ("levanta", "dormindo", "nervoso")

    def conv_estado(ator, est, base_t, somar=False):
        for k in T_UNICO:
            if k in est:
                ator[k] = conv(est[k], base_t)
        for k in T_FAIXA:
            if k in est:
                faixas = [[conv(a, base_t), conv(b, base_t)] for a, b in est[k]]
                ator[k] = (ator.get(k, []) if somar else []) + faixas
        if "engorda" in est:
            e = est["engorda"]
            ator["engorda"] = [conv(e[0], base_t), conv(e[1], base_t), e[2], e[3]]

    def conv_lista(itens, base_t):
        out = []
        for it in itens:
            it = dict(it)
            for k in ("t", "ate"):
                if k in it:
                    it[k] = conv(it[k], base_t)
            out.append(it)
        return out
    if spec.get("fases"):
        # varios "planos de camera" dentro do mesmo bloco: cada fase e uma cena propria com hora de inicio
        fases = []
        for fz in spec["fases"]:
            ini = conv(fz.get("t", 0), t0) if not isinstance(fz.get("t", 0), (int, float)) else fz.get("t", 0)
            sub = montar_anim(dict(fz, t=None), [], t0, t1, quando)
            sub["_ini"] = t0 + (ini or 0.0)
            fases.append(sub)
        cena = fases[-1]
        cena["_fases"] = fases
        return cena
    if spec.get("continua") and planos and planos[-1].get("anim"):
        cena = planos[-1]["anim"]
        b = cena["_t0"]
        for mv in conv_lista(spec.get("movs", []), b):
            cena.setdefault("camera", {}).setdefault("movs", []).append(mv)
        for ator in cena["atores"]:
            ator.setdefault("acoes", []).extend(conv_lista(spec.get("acoes", {}).get(ator["id"], []), b))
            if ator["id"] in spec.get("estado", {}):
                conv_estado(ator, spec["estado"][ator["id"]], b, somar=True)
        for k in ("objetos", "baloes", "notas"):
            cena.setdefault(k, []).extend(conv_lista(spec.get(k, []), b))
        for oid, quando_sai in spec.get("fim_objetos", {}).items():
            achou = False
            for o in cena.get("objetos", []):
                if o.get("id") == oid:
                    o["ate"] = conv(quando_sai, b)
                    achou = True
            if not achou:
                print(f"  aviso: objeto '{oid}' nao existe na cena")
        for ator in spec.get("novos_atores", []):
            a = copy.deepcopy(ator)
            a["acoes"] = conv_lista(a.get("acoes", []), b)
            conv_estado(a, dict(a), b)
            cena["atores"].append(a)
        cena["duracao"] = t1 - b + 0.5
        return cena
    cena = copy.deepcopy(spec)
    cena["_t0"] = t0
    for ator in cena.get("atores", []):
        ator["acoes"] = conv_lista(ator.get("acoes", []), t0)
        conv_estado(ator, dict(ator), t0)
    for k in ("objetos", "baloes", "notas"):
        cena[k] = conv_lista(cena.get(k, []), t0)
    if cena.get("camera", {}).get("movs"):
        cena["camera"]["movs"] = conv_lista(cena["camera"]["movs"], t0)
    cena["duracao"] = t1 - t0 + 0.5
    return cena


def planejar(roteiro, tempos, mapa):
    pals = tempos["palavras"]
    cenas = roteiro["cenas"]
    por = [[p for p in pals if p["cena"] == i] for i in range(len(cenas))]
    ini = []
    for i, ps in enumerate(por):
        if i == 0:
            ini.append(0.0)
        else:
            ini.append(max(por[i - 1][-1]["fim"] + 0.02, ps[0]["ini"] - 0.12))
    fim_total = por[-1][-1]["fim"] + 1.6
    if roteiro.get("fim_card"):
        fim_total = por[-1][-1]["fim"] + 0.4 + roteiro["fim_card"].get("duracao", 2.4)
    planos, linha_fotos = [], []
    for i, c in enumerate(cenas):
        t0 = ini[i]
        t1 = ini[i + 1] if i + 1 < len(cenas) else fim_total
        ps = por[i]

        def quando(palavra):
            n = 1
            if "#" in palavra:
                palavra, nn = palavra.split("#", 1)
                n = int(nn)
            alvo = base.norm(palavra)
            for p in ps:
                if base.norm(p["w"]) == alvo:
                    n -= 1
                    if n == 0:
                        return p["ini"]
            print(f"  aviso: '{palavra}' nao achada no bloco {i + 1}")
            return t0 + 0.3

        for fx in c.get("fotos", []):
            t = t0 if not fx.get("p") else quando(fx["p"])
            arq = mapa.get(fx["f"], fx["f"])
            if linha_fotos and linha_fotos[-1][1] == arq:
                continue
            linha_fotos.append((t, arq))
        # legendas: mesmo criterio do vertical, mas cabe mais por linha
        blocos, atual, letras = [], [], 0
        lim_pal, lim_let = (4, 26)
        for p in ps:
            txt = base.texto_legenda(p["w"])
            pontuado = bool(atual) and re.search(r"[.,!?;:…]$", atual[-1]["w"])
            if atual and (pontuado or len(atual) >= lim_pal or letras + len(txt) > lim_let):
                levar = []
                while not pontuado and len(atual) > 1 and (base.norm(atual[-1]["w"]) in base.PALAVRAS_LIGACAO
                                                            or re.fullmatch(r"\d+[º°]?", atual[-1]["w"])):
                    levar.insert(0, atual.pop())
                blocos.append(atual)
                atual = levar
                letras = sum(len(base.texto_legenda(x["w"])) + 1 for x in atual)
            atual.append(p)
            letras += len(txt) + 1
        if atual:
            blocos.append(atual)
        legendas = []
        for bi, b in enumerate(blocos):
            a = b[0]["ini"]
            prox = blocos[bi + 1][0]["ini"] if bi + 1 < len(blocos) else t1
            legendas.append({"ini": a, "fim": min(prox, b[-1]["fim"] + 0.6, t1),
                             "palavras": [base.texto_legenda(p["w"]) for p in b], "tempos": [p["ini"] for p in b]})
        extras = [dict(e, t=quando(e["palavra"]) + e.get("atraso", 0.0)) for e in c.get("extras", [])]
        dest = None
        if c.get("destaque"):
            d = c["destaque"]
            dest = dict(d, t=quando(d["palavra"]) if d.get("palavra") else t0)
        card = dict(c["card"], t=quando(c["card"]["palavra"])) if c.get("card") else None
        anim = montar_anim(c.get("anim"), planos, t0, t1, quando) if c.get("anim") else None
        planos.append({"i": i, "c": c, "t0": t0, "t1": t1, "legendas": legendas, "extras": extras,
                       "dest": dest, "card": card, "ano": c.get("ano"), "secao": c.get("secao"), "anim": anim})
    linha_fotos.sort(key=lambda x: x[0])
    if roteiro.get("fim_card"):
        planos[-1]["fim_card"] = dict(roteiro["fim_card"], t=por[-1][-1]["fim"] + 0.4)
    return planos, linha_fotos, fim_total


class Motor:
    TRANS = 0.4

    def __init__(self, planos, linha_fotos, fim_total, midia, emojis, creditos, L):
        self.planos, self.linha, self.fim = planos, linha_fotos, fim_total
        self.midia, self.emojis, self.L = midia, emojis, L
        self.creditos = creditos
        self.cache_foto, self.cache_cred, self.cache_leg = {}, {}, {}
        self.cache_ano, self.cache_dest, self.cache_card, self.cache_emo = {}, {}, {}, {}
        self.anim = any(p.get("anim") for p in planos)
        self.cache_cena = {}
        self.grad = None if self.anim else gradiente_inferior(L)
        self.cor_secao = "#ff4d4d"

    def foto(self, k):
        if k not in self.cache_foto:
            if len(self.cache_foto) > 6:
                self.cache_foto.pop(next(iter(self.cache_foto)))
            self.cache_foto[k] = Foto(os.path.join(self.midia, self.linha[k][1]), seed=k * 7 + 1, L=self.L)
        return self.cache_foto[k]

    def intervalo(self, k):
        t0 = self.linha[k][0]
        t1 = self.linha[k + 1][0] if k + 1 < len(self.linha) else self.fim
        return t0, t1

    def credito(self, k):
        if k is None:
            return None
        arq = self.linha[k][1]
        if arq not in self.cache_cred:
            c = self.creditos.get(arq)
            if c:
                autor = re.sub(r"\s+", " ", c.get("autor") or "autor desconhecido").strip()
                if len(autor) > 42:
                    autor = autor[:40].rstrip() + "…"
                lic = c.get("licenca", "")
                self.cache_cred[arq] = render_credito(f"Foto: {autor} • {lic} • Wikimedia Commons")
            else:
                self.cache_cred[arq] = None
        return self.cache_cred[arq]

    def cena(self, p):
        import palito
        chave = id(p["anim"])
        if chave not in self.cache_cena:
            if len(self.cache_cena) > 3:
                self.cache_cena.pop(next(iter(self.cache_cena)))
            self.cache_cena[chave] = palito.Cena(p["anim"], self.L.W, self.L.H, self.L.vertical)
        return self.cache_cena[chave]

    def cena_da_fase(self, anim, t):
        fases = anim.get("_fases")
        if not fases:
            return anim, None
        atual = fases[0]
        for fz in fases:
            if fz["_ini"] <= t:
                atual = fz
        i = fases.index(atual)
        return atual, (fases[i - 1] if i > 0 and t - atual["_ini"] < 0.3 else None)

    def render_anim(self, anim, t, q):
        fz, anterior = self.cena_da_fase(anim, t)
        img = self.cena({"anim": fz}).quadro(t - fz["_t0"], q)
        if anterior is not None:
            a = (t - fz["_ini"]) / 0.3
            img = cv2.addWeighted(self.cena({"anim": anterior}).quadro(t - anterior["_t0"], q), 1 - a, img, a, 0)
        return img

    def fundo_anim(self, t):
        p = next((x for x in self.planos if x["t0"] <= t < x["t1"]), self.planos[-1])
        q = int(round(t * FPS))
        img = self.render_anim(p["anim"], t, q)
        k = self.planos.index(p)
        if k > 0 and t - p["t0"] < self.TRANS and self.planos[k - 1].get("anim") is not None \
                and self.planos[k - 1]["anim"] is not p["anim"]:
            pa = self.planos[k - 1]
            ant = self.render_anim(pa["anim"], t, q)
            a = (t - p["t0"]) / self.TRANS
            img = cv2.addWeighted(ant, 1 - a, img, a, 0)
        return img, None

    def fundo(self, t):
        if self.anim:
            return self.fundo_anim(t)
        L = self.L
        k = 0
        for j, (tj, _) in enumerate(self.linha):
            if tj <= t:
                k = j
        t0, t1 = self.intervalo(k)
        dur = max(0.5, t1 - t0 + self.TRANS)
        img = self.foto(k).quadro((t - t0) / dur)
        if k > 0 and t - t0 < self.TRANS:
            p0, _ = self.intervalo(k - 1)
            durp = max(0.5, t0 - p0 + self.TRANS)
            ant = self.foto(k - 1).quadro((t - p0) / durp)
            a = (t - t0) / self.TRANS
            img = cv2.addWeighted(ant, 1 - a, img, a, 0)
        return img, k

    def emoji(self, nome, tam):
        k = (nome, tam)
        if k not in self.cache_emo:
            try:
                self.cache_emo[k] = self.emojis.sprite(nome, tam)
            except FileNotFoundError:
                print(f"  aviso: emoji '{nome}' nao existe")
                self.cache_emo[k] = None
        return self.cache_emo[k]

    def quadro(self, t):
        L = self.L
        p = next((x for x in self.planos if x["t0"] <= t < x["t1"]), self.planos[-1])
        img, k = self.fundo(t)
        if self.grad is not None:
            reg = img[L.H - L.grad_h:]
            img[L.H - L.grad_h:] = cv2.multiply(reg, self.grad, scale=1 / 255)
        cred = self.credito(k)
        if cred is not None:
            base.colar(img, cred, L.W - 20 - cred.shape[1] / 2, 20 + cred.shape[0] / 2)
        # ano
        if p["ano"]:
            if p["ano"] not in self.cache_ano:
                self.cache_ano[p["ano"]] = render_ano(p["ano"], "#ff4d4d")
            spr = self.cache_ano[p["ano"]]
            dt = t - p["t0"]
            esc = base.pop(dt, 0.3)
            x = L.ano_xy[0] + spr.shape[1] / 2
            base.colar(img, base.transformar(spr, esc, -2), x, L.ano_xy[1] + spr.shape[0] / 2)
        # destaque
        d = p["dest"]
        # na animacao o destaque entra, fica ~2,8 s e sai (nao briga com os baloes da cena)
        dur_dest = d.get("dur", 2.8) if (d and self.anim) else None
        if d and dur_dest is not None and t > d["t"] + dur_dest + 0.2:
            d = None
        if d and t >= d["t"]:
            kk = (d["texto"], d["cor"])
            if kk not in self.cache_dest:
                self.cache_dest[kk] = render_destaque(d["texto"], d["cor"], L.dest_larg, L.dest_tam)
            dt = t - d["t"]
            esc = base.pop(dt, 0.3) * (1 + 0.012 * math.sin(2 * math.pi * dt / 1.7))
            if dur_dest is not None and dt > dur_dest:
                esc *= max(0.0, 1 - (dt - dur_dest) / 0.2)
            if esc > 0.02:
                ang = -2.5 - 10 * (1 - base.ease_out_cubic(dt / 0.3))
                y_dest = L.dest_y + ((120 if L.vertical else 95) if p["ano"] else 0)  # nao encosta no ano do canto
                base.colar(img, base.transformar(self.cache_dest[kk], esc, ang), L.W / 2, y_dest)
        # card
        cd = p["card"]
        if cd and t >= cd["t"]:
            if p["i"] not in self.cache_card:
                self.cache_card[p["i"]] = render_card(cd["texto"], cd["hora"], self.emojis)
            dt = t - cd["t"]
            base.colar(img, base.transformar(self.cache_card[p["i"]], base.pop(dt, 0.35)), *L.card_xy)
        # emojis
        for j, e in enumerate(p["extras"]):
            dt = t - e["t"]
            if dt < 0:
                continue
            spr = self.emoji(e["emoji"], e["tam"])
            if spr is None:
                continue
            x = e["x"] if not L.vertical else (L.W - 170 if e["x"] > 960 else 170)
            y = e["y"] if not L.vertical else e["y"] + 380
            esc = base.pop(dt, 0.3)
            y += 7 * math.sin(2 * math.pi * dt / 1.8 + j)
            ang = 6 * math.sin(2 * math.pi * dt / 2.4 + j) - 16 * (1 - base.ease_out_cubic(dt / 0.3))
            base.colar(img, base.transformar(spr, esc, ang), x, y)
        # cartao final (Shorts): escurece e chama pro video completo
        fc = p.get("fim_card")
        if fc and t >= fc["t"]:
            dt = t - fc["t"]
            img[:] = cv2.convertScaleAbs(img, alpha=max(0.35, 1 - dt * 2.5))
            kk = ("fim", fc["texto"])
            if kk not in self.cache_dest:
                self.cache_dest[kk] = render_destaque(fc["texto"], fc.get("cor", "#ff3b3b"), L.dest_larg, L.dest_tam)
            base.colar(img, base.transformar(self.cache_dest[kk], base.pop(dt, 0.35), -3), L.W / 2, L.H * 0.45)
            return img
        # legenda
        for li, leg in enumerate(p["legendas"]):
            if leg["ini"] <= t < leg["fim"]:
                wi = 0
                for j, tw in enumerate(leg["tempos"]):
                    if t >= tw:
                        wi = j
                kk = (p["i"], li, wi)
                if kk not in self.cache_leg:
                    if len(self.cache_leg) > 300:
                        self.cache_leg.clear()
                    self.cache_leg[kk] = base.render_legenda(leg["palavras"], wi, tam=L.leg_tam, largura_max=L.leg_larg)
                s = self.cache_leg[kk]
                dl = t - leg["ini"]
                esc = 0.9 + 0.1 * base.ease_out_back(dl / 0.12) if dl < 0.12 else 1.0
                base.colar(img, base.transformar(s, esc) if esc != 1.0 else s, L.W / 2, L.leg_y)
                break
        return img


def trilha(planos, linha_fotos, duracao):
    ev = []
    for t, _ in linha_fotos[1:]:
        ev.append((t - 0.15, SFX.whoosh(0.32, seed=int(t * 10) % 97), 0.28))
    for p in planos:
        if p["secao"]:
            ev.append((p["t0"], SFX.whoosh(0.45, seed=p["i"] + 3), 0.75))
        if p["dest"]:
            ev.append((p["dest"]["t"], SFX.impacto(), 0.55))
        if p["ano"]:
            ev.append((p["t0"] + 0.02, SFX.pop(0.8), 0.5))
        if p["card"]:
            ev.append((p["card"]["t"], SFX.notificacao(), 0.6))
        for j, e in enumerate(p["extras"]):
            ev.append((e["t"], SFX.pop(1.0 + 0.1 * (j % 3)), 0.5))
    vistas = set()
    for p in planos:
        cena = p.get("anim")
        if cena is None or id(cena) in vistas:
            continue
        vistas.add(id(cena))
        import palito
        fases = cena.get("_fases") or [cena]
        for k, fz in enumerate(fases):
          ini = fz["_ini"] if len(fases) > 1 else fz["_t0"]
          fim = fases[k + 1]["_ini"] if k + 1 < len(fases) else 1e9
          for t, tipo in palito.Cena(fz, 64, 36).eventos_som():
            tt = fz["_t0"] + t
            if tt < ini - 0.05 or tt >= fim:
                continue
            if tipo == "toc":
                ev.append((tt, SFX.toc(seed=int(tt * 100) % 89), 0.75))
            else:
                ev.append((tt, SFX.pop(1.15), 0.45))
    return SFX.mixar(ev, duracao)


def ganho_db(voz, de, dur, alvo=-14.0):
    """ganho FIXO que leva a voz a -14 LUFS (medido antes, numa passada separada).
    Nada de loudnorm no meio da mixagem: ele segura ~3 s de audio e o amix cortava o FIM da narracao."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{de:.3f}", "-t", f"{dur:.3f}", "-i", voz,
                          "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    medido = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
    return alvo - medido


def duracao_stream(arq, tipo):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", tipo, "-show_entries", "stream=duration",
                          "-of", "csv=p=0", arq], capture_output=True, text=True).stdout.strip()
    return float(out)


def montar_audio(video, voz, ef, mus, dur, de, saida, musica, tempos=None):
    """junta voz + efeitos + trilha ao video e CONFERE que o audio vai ate o fim, com a ultima fala audivel"""
    tmp = saida[:-4] + ".tmp.mp4"
    if voz:
        g = ganho_db(voz, de, dur)
        filtro = (f"[1:a]atrim=start={de}:duration={dur},asetpts=PTS-STARTPTS,aresample=48000,volume={g:.2f}dB[v];"
                  f"[2:a]aresample=48000,volume=0.32[e];[3:a]aresample=48000,volume={musica}[m];"
                  "[v][e][m]amix=inputs=3:normalize=0:duration=longest,apad,"
                  "alimiter=limit=0.84:level=0:latency=1,pan=stereo|c0=c0|c1=c0[a]")
        entradas = ["-i", voz, "-i", ef, "-i", mus]
    else:
        filtro = (f"[1:a]aresample=48000,volume=0.6[e];[2:a]aresample=48000,volume={musica * 2}[m];"
                  "[e][m]amix=inputs=2:normalize=0:duration=longest,apad,alimiter=limit=0.84:level=0:latency=1,"
                  "pan=stereo|c0=c0|c1=c0[a]")
        entradas = ["-i", ef, "-i", mus]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video] + entradas +
                   ["-filter_complex", filtro, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{dur:.3f}", "-movflags", "+faststart", tmp], check=True)
    # conferencia 1: o audio tem de durar o mesmo que o video
    dv, da = duracao_stream(tmp, "v"), duracao_stream(tmp, "a")
    if da < dv - 0.1:
        sys.exit(f"ERRO: o audio acaba {dv - da:.2f}s antes do video em {saida}")
    # conferencia 2: a ultima fala tem de estar audivel (bem acima do fundo que sobra no fim)
    if tempos:
        bruto = subprocess.run(["ffmpeg", "-v", "error", "-i", tmp, "-map", "0:a", "-ac", "1", "-ar", "16000",
                                "-f", "f32le", "pipe:1"], capture_output=True).stdout
        x = np.frombuffer(bruto, dtype=np.float32).astype(np.float64)
        rms = lambda a, b: np.sqrt(np.mean(x[int(a * 16000):max(int(a * 16000) + 1, int(b * 16000))] ** 2)) + 1e-9
        ult = [p for p in tempos["palavras"] if p["fim"] - de <= dur][-3:]
        fala = rms(ult[0]["ini"] - de, ult[-1]["fim"] - de)
        fundo = rms(dur - 0.8, dur - 0.05)
        if 20 * np.log10(fala / fundo) < 6:
            sys.exit(f"ERRO: a ultima fala ('{' '.join(p['w'] for p in ult)}') nao esta audivel em {saida}")
    os.replace(tmp, saida)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roteiro")
    ap.add_argument("tempos")
    ap.add_argument("mapa")
    ap.add_argument("midia")
    ap.add_argument("emojis")
    ap.add_argument("saida")
    ap.add_argument("--voz")
    ap.add_argument("--stills")
    ap.add_argument("--vertical", action="store_true")
    ap.add_argument("--de", type=float, default=None)
    ap.add_argument("--ate", type=float, default=None)
    ap.add_argument("--musica", type=float, default=0.10)
    ap.add_argument("--remux", action="store_true", help="refaz so o audio de um video ja renderizado")
    ap.add_argument("--blocos", default=None, help="so renderiza estes blocos (ex.: 0,3,5) e sai; para rodar em paralelo")
    ap.add_argument("--reusar", action="store_true", help="aproveita os arquivos de bloco que ja existem")
    a = ap.parse_args()
    L = Layout(a.vertical)
    roteiro = json.load(open(a.roteiro, encoding="utf-8"))
    tempos = json.load(open(a.tempos, encoding="utf-8"))
    mapa = json.load(open(a.mapa, encoding="utf-8"))
    creditos = {}
    cpath = os.path.join(a.midia, "creditos.json")
    if os.path.exists(cpath):
        creditos = {c["arquivo"]: c for c in json.load(open(cpath, encoding="utf-8"))}
    planos, linha, fim = planejar(roteiro, tempos, mapa)
    motor = Motor(planos, linha, fim, a.midia, base.Emojis(a.emojis), creditos, L)
    pasta = os.path.dirname(os.path.abspath(a.saida))
    nome = os.path.splitext(os.path.basename(a.saida))[0]

    if a.remux:
        video = os.path.join(pasta, f"{nome}_video.mp4")
        if not os.path.exists(video):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.saida, "-map", "0:v", "-c", "copy", video], check=True)
        dur = duracao_stream(video, "v")
        montar_audio(video, a.voz, os.path.join(pasta, f"{nome}_efeitos.wav"), os.path.join(pasta, f"{nome}_musica.wav"),
                     dur, 0.0, a.saida, a.musica, tempos if a.voz else None)
        print(f"audio refeito: {a.saida} ({dur:.1f}s)")
        return

    if a.stills:
        for ts in a.stills.split(","):
            t = float(ts)
            out = os.path.join(pasta, f"{nome}_still_{t:06.1f}.jpg")
            cv2.imwrite(out, motor.quadro(t), [cv2.IMWRITE_JPEG_QUALITY, 88])
            print(out)
        return

    de = a.de if a.de is not None else 0.0
    ate = a.ate if a.ate is not None else fim
    so = {int(x) for x in a.blocos.split(",")} if a.blocos else None
    arquivos = []
    for p in planos:
        t0, t1 = max(p["t0"], de), min(p["t1"], ate)
        if t1 <= t0:
            continue
        f0, f1 = int(round(t0 * FPS)), int(round(t1 * FPS))
        if f1 <= f0:
            continue
        arq = os.path.join(pasta, f"{nome}_b{p['i'] + 1:02d}.mp4")
        if so is not None and p["i"] not in so:
            continue
        if a.reusar and os.path.exists(arq):
            arquivos.append((arq, f1 - f0))
            continue
        tmp = arq[:-4] + ".tmp.mp4"
        proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                                 "-s", f"{L.W}x{L.H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                                 "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for f in range(f0, f1):
            proc.stdin.write(motor.quadro(f / FPS).tobytes())
        proc.stdin.close()
        if proc.wait() != 0:
            sys.exit(f"falha no bloco {p['i'] + 1}")
        os.replace(tmp, arq)
        arquivos.append((arq, f1 - f0))
        print(f"  bloco {p['i'] + 1} pronto ({(f1 - f0) / FPS:.1f}s)", flush=True)
    if so is not None:
        return
    lista = os.path.join(pasta, f"{nome}_lista.txt")
    with open(lista, "w") as fl:
        for arq, _ in arquivos:
            fl.write(f"file '{arq}'\n")
    video = os.path.join(pasta, f"{nome}_video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", video], check=True)
    dur = sum(n for _, n in arquivos) / FPS
    ef = os.path.join(pasta, f"{nome}_efeitos.wav")
    efeitos = trilha([dict(p, t0=p["t0"] - de) for p in planos],
                     [(t - de, f) for t, f in linha], dur) if de == 0 else SFX.mixar([], dur)
    sf.write(ef, efeitos, SFX.SR)
    mus = os.path.join(pasta, f"{nome}_musica.wav")
    sf.write(mus, SFX.caixinha_de_musica(dur), SFX.SR)
    montar_audio(video, a.voz, ef, mus, dur, de, a.saida, a.musica, tempos if a.voz else None)
    print(f"pronto: {a.saida} ({dur:.1f}s)")


if __name__ == "__main__":
    main()
