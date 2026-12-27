"""Pecas dos Shorts do MERS, em pe. Reaproveita os graficos do filme grande (predio, fechaduras)
num quadro 1080x1920, e acrescenta o que so existe nos Shorts."""
from pecas_v import *
from pecas_v import _bonecos, _boneco
import math
import cairocffi as C

AZE = '#0f1738'; VEM = '#e5403c'; VER = '#22b45e'; CEU = '#35c4ff'; ESC = (8, 7, 12), (22, 15, 17)
U = lambda a, b: (lambda t: min(1., max(0., (t - a) / (b - a))))      # rampa 0..1
class Nada:
    def __call__(s, im, t): return im

def em_pe(f, tx, ty, e):
    """desenha um grafico feito para 1920x1080 dentro da tela em pe"""
    def g(c, t):
        c.save(); c.translate(tx, ty); c.scale(e, e); f(c, t); c.restore()
    return g

# ----------------------------------------------------------- Short 1
def dez_bonecos(t0, tm, cols=5, x0=190, y0=551, dx=175, dy=330, quantos=4, esc=1.75):
    """dez pessoas; a partir de tm, `quantos` ficam vermelhos e tombam um pouco.
    Medidas: o boneco vai de y-109*esc a y+91*esc e tem 94*esc de largura. Com esc=1.75,
    dx=175 nao deixa dois se tocarem de lado, e as duas fileiras cabem entre o titulo
    (acaba em 325) e a placa de baixo (comeca em 1060): 360..710 e 690..1040."""
    pos = _bonecos(cols, 10, x0, y0, dx, dy)
    def f(c, t):
        for i, (x, y) in enumerate(pos):
            k = pop(t, t0 + i * .055, 99., .26)
            if k <= 0: continue
            doente = i >= 10 - quantos
            u = ease((t - tm - (i - (10 - quantos)) * .10) / .30) if doente else 0.
            c.save(); c.translate(x, y); c.scale(k, k); c.rotate(.12 * u)
            co = cor(VEM if u > .02 else '#cdd8f0')[:3]
            _boneco(c, 0, 0, esc, co, AZE, 1.)
            c.restore()
    return f

def seta_cima(t0, t1, x=440, y0=1010, y1=430):
    """seta que tenta subir pelo predio e volta: o virus nao alcanca o alto"""
    def f(c, t):
        k = pop(t, t0, 99., .25)
        if k <= 0: return
        u = ease((t - t0) / .55); v = ease((t - t1) / .35) if t > t1 else 0.
        ya = y0 + (y1 - y0) * u * (1 - v) * .78
        c.save(); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND)
        for w, co, a in ((26, AZE, .9), (13, AM if v < .02 else VEM, 1.)):
            c.set_source_rgba(*cor(co, a * k)); c.set_line_width(w)
            c.move_to(x, y0); c.line_to(x, ya); c.stroke()
            if v < .02:
                c.move_to(x - 30, ya + 40); c.line_to(x, ya); c.line_to(x + 30, ya + 40); c.stroke()
        if v > .02:                                   # o X de "nao chega"
            r = 36 * v
            for w, co in ((26, AZE), (13, VEM)):
                c.set_source_rgba(*cor(co, k)); c.set_line_width(w)
                c.move_to(x - r, ya - r); c.line_to(x + r, ya + r); c.stroke()
                c.move_to(x + r, ya - r); c.line_to(x - r, ya + r); c.stroke()
        c.restore()
    return f

# ----------------------------------------------------------- Short 2
def barra_genoma(t0, pc=.719, x=120, y=980, w=840, h=130):
    """barra que enche ate 72%: o quanto o primo do Ceara bate com o MERS"""
    def f(c, t):
        k = pop(t, t0, 99., .28)
        if k <= 0: return
        u = ease((t - t0 - .12) / .95)
        c.save()
        redondo(c, x, y, w, h, 20); c.set_source_rgba(*cor('#0d1430', .92 * k)); c.fill_preserve()
        c.set_source_rgba(*cor(OSS, k)); c.set_line_width(5); c.stroke()
        if u > 0:
            redondo(c, x + 7, y + 7, max(18., (w - 14) * pc * u), h - 14, 14)
            c.set_source_rgba(*cor(AM, k)); c.fill()
        texto(c, f'{pc * u * 100:.0f}%'.replace('.', ','), x + w / 2, y + h / 2 + 4, 76, AZE if u > .25 else BR, w=0)
        c.restore()
    return f

def amostras(t0, n=423, cols=23, x0=118, y0=640, dx=38, dy=30, achou=7):
    """423 pontinhos: as amostras de morcego. Os que deram coronavirus acendem."""
    pos = _bonecos(cols, n, x0, y0, dx, dy)
    def f(c, t):
        k = pop(t, t0, 99., .30)
        if k <= 0: return
        u = ease((t - t0 - .10) / 1.15); m = int(n * u)
        c.save()
        for i, (x, y) in enumerate(pos[:m]):
            viva = i % 61 == 7 and i // 61 < achou
            c.arc(x, y, 11.5 if viva else 8.5, 0, 6.2832)
            c.set_source_rgba(*cor(AM if viva else '#8fa1c8', (1. if viva else .72) * k)); c.fill()
        c.restore()
    return f
