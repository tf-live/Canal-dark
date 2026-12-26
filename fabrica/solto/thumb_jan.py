#!/usr/bin/env python3
"""Thumbnails dos videos de janeiro (cena do nosso motor + texto grande). uso: thumb_jan.py bichos|carnaval pasta"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import anime as AN
import anime_ext as AX
from cenas_ano import A, P

FONTE = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"


def fonte(tam, peso=900):
    f = ImageFont.truetype(FONTE, tam)
    try:
        f.set_variation_by_axes([peso])
    except Exception:
        pass
    return f


def cena(spec, t=1.4):
    spec.setdefault("duracao", 5)
    spec.setdefault("vinheta", 0.25)
    img = AX.CenaB(spec).quadro(t)
    return Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).resize((1280, 720), Image.LANCZOS)


def texto(img, txt, xy, tam, cor=(255, 255, 255), borda=10, ancora="mm", peso=900, sombra=True, ang=0):
    camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    f = fonte(tam, peso)
    if sombra:
        s = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(s).text((xy[0] + 6, xy[1] + 8), txt, font=f, fill=(0, 0, 0, 170), anchor=ancora, stroke_width=borda + 2,
                               stroke_fill=(0, 0, 0, 170))
        camada = Image.alpha_composite(camada, s.filter(ImageFilter.GaussianBlur(6)))
        d = ImageDraw.Draw(camada)
    d.text(xy, txt, font=f, fill=cor + (255,), anchor=ancora, stroke_width=borda, stroke_fill=(20, 12, 28, 255))
    if ang:
        camada = camada.rotate(ang, center=xy, resample=Image.BICUBIC)
    return Image.alpha_composite(img.convert("RGBA"), camada)


def etiqueta(img, txt, xy, tam=46, fundo=(62, 170, 230), cor=(20, 12, 28), ang=4):
    f = fonte(tam, 900)
    w = int(f.getlength(txt)) + 48
    h = int(tam * 1.45)
    tag = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(tag)
    d.rectangle((10, 10, 10 + w, 10 + h), fill=fundo + (255,), outline=(20, 12, 28, 255), width=5)
    d.text((10 + w / 2, 10 + h / 2), txt, font=f, fill=cor + (255,), anchor="mm")
    tag = tag.rotate(ang, expand=True, resample=Image.BICUBIC)
    base = img.convert("RGBA")
    base.alpha_composite(tag, (int(xy[0]), int(xy[1])))
    return base


def bichos(pasta):
    # A: o macaco dourado ao lado do livro de 1648
    spec = {"fundo": "drama", "fundo_p": {"c1": "#0d2416", "c2": "#e0a43a"},
            "camera": {"zoom": 1.0, "zoom_fim": 1.0, "cx": 960, "cy": 540},
            "objetos": [{"tipo": "livro1648", "x": 560, "y": 670, "escala": 0.92},
                        {"tipo": "galho", "x": 1460, "y": 900, "larg": 640},
                        {"tipo": "bicho", "bicho": "galego", "x": 1460, "y": 890, "escala": 5.4, "olha": -1, "acao": "fruta"}]}
    img = cena(spec)
    img = texto(img, "358 ANOS", (330, 112), 118, cor=(255, 214, 58))
    img = texto(img, "ESCONDIDO", (330, 222), 82)
    img = etiqueta(img, "É REAL!", (900, 26), 48)
    img.convert("RGB").save(os.path.join(pasta, "Thumbnail A - 5 bichos.jpg"), quality=92)
    # B: os cinco bichos e a pergunta
    objs = []
    for k, (b, e, x, kw) in enumerate((("soldadinho", 3.6, 170, {}), ("mico", 2.8, 560, {}), ("tatu", 2.5, 960, {}),
                                        ("rolinha", 3.6, 1360, {}), ("galego", 2.8, 1750, {"acao": "fruta"}))):
        objs.append({"tipo": "bicho", "bicho": b, "x": x, "y": 900, "escala": e, "olha": 1 if k < 2 else -1, **kw})
    img = cena({"fundo": "mata", "camera": {"zoom": 1.0, "zoom_fim": 1.0, "cx": 960, "cy": 540}, "objetos": objs})
    img = texto(img, "A CIÊNCIA", (640, 110), 104, cor=(255, 214, 58))
    img = texto(img, "NÃO ACHAVA", (640, 222), 104)
    img = etiqueta(img, "NO BRASIL!", (28, 18), 40, fundo=(43, 182, 115), ang=-4)
    img.convert("RGB").save(os.path.join(pasta, "Thumbnail B - 5 bichos.jpg"), quality=92)


def carnaval(pasta):
    # A: a Lua de oculos ao lado do calendario de 2028
    spec = {"fundo": "ceu_noite", "camera": {"zoom": 1.0, "zoom_fim": 1.0, "cx": 960, "cy": 540},
            "objetos": [{"tipo": "lua", "x": 520, "y": 660, "r": 300, "exp": "orgulho", "oculos": True},
                        {"tipo": "calendario", "x": 1440, "y": 720, "escala": 1.45, "de": (29, "fevereiro", "Carnaval 2028"),
                         "cor": "#c2185b"},
                        {"tipo": "confete", "t": 0.0, "n": 160}]}
    img = cena(spec)
    img = texto(img, "QUEM MANDA", (640, 78), 90)
    img = texto(img, "É A LUA", (640, 176), 100, cor=(255, 214, 58))
    img.convert("RGB").save(os.path.join(pasta, "Thumbnail A - Carnaval.jpg"), quality=92)
    # B: o foliao confuso entre fevereiro e marco
    spec = {"fundo": "rua_carnaval", "camera": {"zoom": 1.0, "zoom_fim": 1.0, "cx": 960, "cy": 540},
            "atores": [P("fol", "foliao", 960, 2.1, olha=1, acoes=[A(0, "duvida", exp="duvida")], chao=1320)],
            "objetos": [{"tipo": "calendario", "x": 330, "y": 620, "escala": 1.35, "de": ("?", "fevereiro", "Carnaval"), "cor": "#2f7fd0"},
                        {"tipo": "calendario", "x": 1590, "y": 620, "escala": 1.35, "de": ("?", "março", "Carnaval"), "cor": "#d6322b"},
                        {"tipo": "confete", "t": 0.0, "n": 120}]}
    img = cena(spec)
    img = texto(img, "POR QUE MUDA", (640, 96), 98)
    img = texto(img, "TODO ANO?", (640, 200), 104, cor=(255, 214, 58))
    img.convert("RGB").save(os.path.join(pasta, "Thumbnail B - Carnaval.jpg"), quality=92)


if __name__ == "__main__":
    qual, pasta = sys.argv[1:3]
    os.makedirs(pasta, exist_ok=True)
    {"bichos": bichos, "carnaval": carnaval}[qual](pasta)
    print("ok")
