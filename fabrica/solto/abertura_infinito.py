"""Abertura curta do canal Infinito_X (vai em todos os videos, logo depois da introducao).
So o logo redondo (marca/logo.png): flash, mergulho no espaco, logo entrando com tranco, raios de luz,
brilho passando e o logo 'vindo pra cima' da camera no fim. 4,5 s."""
import math
import os
import random

import cairocffi as cairo
import cv2
import numpy as np

W, H = 1920, 1080
DUR = 4.5
MARCA = os.environ.get("MARCA_DIR", "/home/claude/canal-dark/marca")
_cache = {}


def _img(nome):
    if nome not in _cache:
        im = cv2.imread(os.path.join(MARCA, nome), cv2.IMREAD_COLOR)
        _cache[nome] = im
    return _cache[nome]


def _logo_rgba():
    if "logo_rgba" not in _cache:
        im = _img("logo.png")
        h, w = im.shape[:2]
        m = np.zeros((h, w), np.uint8)
        cv2.circle(m, (w // 2, h // 2), int(w * 0.488), 255, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 2.0)
        _cache["logo_rgba"] = (im, m)
    return _cache["logo_rgba"]


def suave(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ease_back(x, s=1.7):
    x = max(0.0, min(1.0, x)) - 1
    return x * x * ((s + 1) * x + s) + 1


def _espaco(t, vel=1.0):
    """campo de estrelas em 'dobra' (linhas de velocidade radiais)"""
    sup = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(sup)
    g = cairo.RadialGradient(W / 2, H / 2, 50, W / 2, H / 2, 1200)
    g.add_color_stop_rgba(0, 0.10, 0.16, 0.42, 1)
    g.add_color_stop_rgba(1, 0.01, 0.01, 0.06, 1)
    ctx.set_source(g)
    ctx.paint()
    rnd = random.Random(9)
    for k in range(260):
        a = rnd.uniform(0, 2 * math.pi)
        d0 = rnd.uniform(0, 1)
        d = ((d0 + t * 0.55 * vel * rnd.uniform(0.6, 1.4)) % 1.0)
        r1 = 30 + d ** 2.2 * 1300
        r0 = r1 * (1 - 0.18 * vel * (0.3 + d))
        ctx.set_source_rgba(0.75 + 0.25 * rnd.random(), 0.85, 1.0, min(1, 0.25 + d))
        ctx.set_line_width(1 + 3 * d)
        ctx.move_to(W / 2 + math.cos(a) * r0, H / 2 + math.sin(a) * r0)
        ctx.line_to(W / 2 + math.cos(a) * r1, H / 2 + math.sin(a) * r1)
        ctx.stroke()
    sup.flush()
    return np.ndarray((H, W, 4), np.uint8, buffer=sup.get_data())[:, :, :3].copy()


def _raios(t, cx, cy, alfa=1.0):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(sup)
    n = 22
    for k in range(n):
        a = k / n * 2 * math.pi + t * 0.35
        w = 0.06
        g = cairo.RadialGradient(cx, cy, 0, cx, cy, 1100)
        cor = (0.35, 0.75, 1.0) if k % 2 else (1.0, 0.85, 0.45)
        g.add_color_stop_rgba(0, cor[0], cor[1], cor[2], 0.55 * alfa)
        g.add_color_stop_rgba(1, cor[0], cor[1], cor[2], 0.0)
        ctx.set_source(g)
        ctx.move_to(cx, cy)
        ctx.line_to(cx + math.cos(a - w) * 1500, cy + math.sin(a - w) * 1500)
        ctx.line_to(cx + math.cos(a + w) * 1500, cy + math.sin(a + w) * 1500)
        ctx.close_path()
        ctx.fill()
    # brilhos (estrelinhas de 4 pontas)
    rnd = random.Random(4)
    for k in range(14):
        ang = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(380, 620)
        x, y = cx + math.cos(ang + t * 0.2) * r, cy + math.sin(ang + t * 0.2) * r * 0.8
        s = rnd.uniform(8, 22) * (0.6 + 0.4 * math.sin(t * 7 + k)) * alfa
        ctx.set_source_rgba(1, 1, 0.9, 0.9 * alfa)
        ctx.move_to(x, y - s * 2)
        for q in range(4):
            aa = q * math.pi / 2
            ctx.line_to(x + math.cos(aa + math.pi / 4) * s * 0.35, y + math.sin(aa + math.pi / 4) * s * 0.35)
            ctx.line_to(x + math.cos(aa + math.pi / 2) * s * 2, y + math.sin(aa + math.pi / 2) * s * 2)
        ctx.close_path()
        ctx.fill()
    sup.flush()
    arr = np.ndarray((H, W, 4), np.uint8, buffer=sup.get_data()).copy()
    return arr


def _somar(base, rgba):
    a = rgba[:, :, 3:4].astype(np.float32) / 255.0
    cor = rgba[:, :, :3].astype(np.float32)          # premultiplicado
    out = base.astype(np.float32) * (1 - a) + cor
    return np.clip(out, 0, 255).astype(np.uint8)


def _colar(base, img, mask, cx, cy, escala, alfa=1.0):
    h, w = img.shape[:2]
    M = np.float32([[escala, 0, cx - w * escala / 2], [0, escala, cy - h * escala / 2]])
    im2 = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    m2 = cv2.warpAffine(mask, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = (m2.astype(np.float32) / 255.0 * alfa)[:, :, None]
    return (base.astype(np.float32) * (1 - a) + im2.astype(np.float32) * a).clip(0, 255).astype(np.uint8)


def quadro(t):
    """so o logo redondo"""
    base = _espaco(t, vel=1.4 - 1.0 * suave(t / 1.0))
    k_r = suave((t - 0.10) / 0.5)
    base = _somar(base, _raios(t, W / 2, H / 2, alfa=k_r))
    img, mask = _logo_rgba()
    esc0 = 760 / img.shape[1]
    tl = t - 0.12
    esc = esc0 * (0.35 + 0.65 * ease_back(tl / 0.55, 1.9)) * (1 + 0.025 * math.sin(t * 3))
    if t > 3.55:                                          # vem pra cima da camera
        k = suave((t - 3.55) / 0.8)
        esc *= 1 + 2.6 * k ** 2
    if tl > 0:
        base = _colar(base, img, mask, W / 2, H / 2, esc)
    # brilho passando no logo
    if 1.35 <= t <= 2.15:
        k = (t - 1.35) / 0.8
        luz = np.zeros((H, W), np.float32)
        x = W / 2 - 500 + 1000 * k
        cv2.line(luz, (int(x + 150), H // 2 - 420), (int(x - 150), H // 2 + 420), 1.0, 70, cv2.LINE_AA)
        luz = cv2.GaussianBlur(luz, (0, 0), 18)
        circ = np.zeros((H, W), np.float32)
        cv2.circle(circ, (W // 2, H // 2), int(img.shape[1] * esc * 0.49), 1.0, -1, cv2.LINE_AA)
        base = np.clip(base.astype(np.float32) + (luz * circ)[:, :, None] * 120, 0, 255).astype(np.uint8)
    if t < 0.22:                                          # flash de entrada
        k = 1 - t / 0.22
        base = cv2.addWeighted(base, 1 - k * 0.9, np.full_like(base, 255), k * 0.9, 0)
    if t > 4.15:                                          # flash de saida
        k = min(1.0, (t - 4.15) / 0.3)
        base = cv2.addWeighted(base, 1 - k, np.full_like(base, 255), k, 0)
    return base


if __name__ == "__main__":
    import subprocess
    import sys
    saida = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/ano/abertura_teste.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30",
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", saida],
                         stdin=subprocess.PIPE)
    for n in range(int(DUR * 30)):
        p.stdin.write(quadro(n / 30).tobytes())
    p.stdin.close()
    p.wait()
    print("ok", saida)
