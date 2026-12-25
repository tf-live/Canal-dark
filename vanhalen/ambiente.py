"""Ambiente: o ar do lugar. Nunca silencio digital, nunca volta que se percebe, nunca mais alto que a historia.
Cada lugar junta gravacoes curtas em trechos sobrepostos, sorteados, e completa com um chao de ruido do mesmo timbre."""
import json
import os

import numpy as np
from scipy.signal import oaconvolve

from base import ACERVO, SR, aplica_ms, compressor, curva_fir, filtra, le, lin, lufs, poe, rms_ms

# lugar: camadas [(gravacao, dB)], sala para as vozes de cena, acerto de volume, chao de ruido (dB), sons soltos [(efeito, de quantos em quantos segundos, dB)]
LUGARES = {
    "quarto": dict(c=[("sala-quarto", 0)], sala="quarto", nivel=-7, chao=-3),
    "sala": dict(c=[("sala-reuniao", 0)], sala="sala", nivel=-7, chao=-3),
    "estudio": dict(c=[("sala-estudio", 0)], sala="estudio", nivel=-10, chao=-2),
    "escritorio": dict(c=[("escritorio", 0), ("sala-reuniao", -3)], sala="escritorio", nivel=-4, chao=-8),
    "museu": dict(c=[("igreja-b", 0), ("sala-reuniao", -5)], sala="palacio", nivel=-6, chao=-6, soltos=[("passo-pedra", 11, -20)]),
    "biblioteca": dict(c=[("sala-reuniao", 0), ("igreja-b", -8)], sala="sala", nivel=-7, chao=-4, soltos=[("pagina", 13, -20)]),
    "laboratorio": dict(c=[("sala-reuniao", 0)], sala="escritorio", nivel=-5, chao=-3, zumbido=-16),
    "servidor": dict(c=[("sala-reuniao", -6)], sala="escritorio", nivel=-2, chao=2, zumbido=-10),
    "floresta": dict(c=[("floresta-b", 0), ("floresta-a", -5), ("passaros", -11)], sala="floresta", nivel=0, chao=-14),
    "mata": dict(c=[("mata-a", -2), ("mata-b", 0), ("rio-b", -13)], sala="floresta", nivel=0, chao=-14),
    "nascente": dict(c=[("rio-a", 0), ("floresta-b", -4)], sala="floresta", nivel=0, chao=-16),
    "cerrado": dict(c=[("floresta-c", 0), ("vento-deserto-b", -8), ("noite-grilos-b", -17)], sala="floresta", nivel=0, chao=-14),
    "caatinga": dict(c=[("vento-deserto-a", 0), ("noite-grilos-b", -13), ("passaros", -14)], sala="floresta", nivel=-1, chao=-14),
    "fazenda": dict(c=[("floresta-a", 0), ("vento-deserto-b", -12)], sala="floresta", nivel=-1, chao=-14, soltos=[("cabra", 14, -20)]),
    "praia": dict(c=[("mar-praia", 0), ("vento-deserto-b", -12)], sala="praia", nivel=0, chao=-16),
    "mar": dict(c=[("mar-bravo", 0), ("vento-nevasca", -9)], sala=None, nivel=1, chao=-16),
    "pedras": dict(c=[("mar-pedras", 0)], sala="praia", nivel=0, chao=-16),
    "submarino": dict(c=[("debaixo-dagua-a", 0), ("debaixo-dagua-b", -8)], sala=None, nivel=1, chao=-8),
    "rio": dict(c=[("rio-b", 0), ("rio-a", -3), ("passaros", -16)], sala="floresta", nivel=0, chao=-16),
    "chuva": dict(c=[("chuva-firme", 0), ("chuva-forte", -7)], sala="rua", nivel=0, chao=-10),
    "chuva-janela": dict(c=[("chuva-telhado", 0), ("sala-quarto", -9)], sala="quarto", nivel=-2, chao=-10),
    "tempestade": dict(c=[("tempestade-a", -3), ("chuva-firme", 0), ("vento-nevasca", -8)], sala="rua", nivel=2, chao=-10, soltos=[("trovao", 12, -15)]),
    "neve": dict(c=[("vento-nevasca", 0), ("vento-neve", -4)], sala=None, nivel=0, chao=-10),
    "deserto": dict(c=[("vento-deserto-a", 0), ("vento-deserto-b", -2)], sala=None, nivel=-1, chao=-12),
    "noite": dict(c=[("noite-grilos-b", 0), ("noite-grilos-a", -9), ("vento-deserto-b", -12)], sala="floresta", nivel=-3, chao=-14, soltos=[("coruja", 17, -21)]),
    "fogueira": dict(c=[("fogueira", 2), ("noite-grilos-b", -6)], sala="floresta", nivel=-1, chao=-14),
    "caverna": dict(c=[("caverna-gotas", 0), ("igreja-b", -7)], sala="caverna", nivel=0, chao=-10),
    "igreja": dict(c=[("igreja-a", 0), ("igreja-b", -3)], sala="igreja", nivel=-3, chao=-8),
    "palacio": dict(c=[("igreja-b", 0), ("plateia-saguao", -12)], sala="palacio", nivel=-4, chao=-8),
    "rua": dict(c=[("cidade-rua", 0), ("cidade-calcada", -3)], sala="rua", nivel=0, chao=-12),
    "transito": dict(c=[("cidade-transito", 0), ("cidade-rua", -4)], sala="rua", nivel=0, chao=-12),
    "feira": dict(c=[("feira-a", 0), ("feira-b", -2)], sala="rua", nivel=0, chao=-14),
    "obra": dict(c=[("cidade-rua", -3), ("vento-deserto-b", -4)], sala="rua", nivel=0, chao=-12, soltos=[("baque-grao", 6, -22), ("madeira-range", 9, -23)]),
    "carnaval-rua": dict(c=[("feira-b", 0), ("plateia-murmurio-b", -2)], sala="rua", nivel=1, chao=-14, soltos=[("vibracao", 9, -17)]),
    "estadio": dict(c=[("plateia-murmurio-b", 0), ("plateia-murmurio-a", -5)], sala="auditorio", nivel=1, chao=-10, soltos=[("vibracao", 7, -14)]),
    "plateia": dict(c=[("plateia-murmurio-b", 0), ("plateia-murmurio-a", -3)], sala="auditorio", nivel=-2, chao=-10, soltos=[("tosse", 15, -22)]),
    "saguao": dict(c=[("plateia-saguao", 0), ("plateia-murmurio-b", -5)], sala="saguao", nivel=-1, chao=-10),
    "evento": dict(c=[("plateia-saguao", -3), ("plateia-murmurio-b", -5), ("sala-reuniao", -4)], sala="auditorio", nivel=-1, chao=-8, zumbido=-22),
    "bastidor": dict(c=[("sala-reuniao", 0), ("plateia-murmurio-b", -12)], sala="bastidor", nivel=-3, chao=-4, zumbido=-15),
    "cabine": dict(c=[("sala-reuniao", 0), ("plateia-saguao", -16)], sala="sala", nivel=-4, chao=-3, zumbido=-12),
    "espaco": dict(c=[], sala=None, nivel=-1, chao=0, timbre="espaco"),
    "nave": dict(c=[], sala="corredor", nivel=0, chao=0, timbre="nave", zumbido=-9),
}
TIMBRES = {"espaco": ([20, 40, 80, 160, 400, 1000, 4000, 16000], [-10, 0, -3, -12, -26, -40, -56, -70]), "nave": ([20, 50, 100, 200, 400, 1000, 3000, 8000, 16000], [-14, -2, 0, -4, -9, -16, -24, -34, -48])}


class Ares:
    def __init__(self, semente=1):
        self.cat = json.load(open(os.path.join(ACERVO, "catalogo.json"), encoding="utf-8"))["ambientes"]
        self.r = np.random.default_rng(semente)
        self.mem = {}

    def _mono(self, nome):
        """gravacao pronta para emendar: um canal, sem estouro que denuncie a volta"""
        if nome not in self.mem:
            x = le(os.path.join(ACERVO, self.cat[nome]["f"]))
            cor = np.corrcoef(x[:, 0], x[:, 1])[0, 1]
            m = x.mean(1) if cor > .3 else x[:, int((x ** 2).mean(0).argmax())]
            m = m.copy()
            med = float(np.median(rms_ms(m, 60)))
            m, _ = compressor(m, med + 5, 3.5, 4, 160, 6)
            self.mem[nome] = (m / (np.sqrt((m ** 2).mean()) + 1e-9) * .05).astype(np.float32)
        return self.mem[nome]

    def _correnteza(self, m, n):
        """emenda pedacos sorteados da gravacao, com passagem longa e sem repetir o mesmo ponto em seguida"""
        L = len(m)
        y = np.zeros(n + SR, np.float32)
        cruz = int(min(.9, L / SR * .22) * SR)
        t, ult = -int(self.r.uniform(.2, 1.5) * SR), []
        while t < n:
            g = int(min(self.r.uniform(2.6, 4.6) * SR, L * .8))
            for _ in range(12):
                a = int(self.r.integers(0, L - g + 1))
                if all(abs(a - u) > .9 * SR for u in ult):
                    break
            ult = (ult + [a])[-2:]
            p = m[a:a + g].copy()
            w = np.sin(np.linspace(0, np.pi / 2, cruz)).astype(np.float32)
            p[:cruz] *= w
            p[-cruz:] *= w[::-1]
            poe(y, p, t / SR, float(lin(self.r.uniform(-1.2, 1.2))))
            t += g - cruz
        return y[:n]

    def _chao(self, n, freqs, ganhos):
        """ruido infinito com o timbre pedido, estereo largo, que ondula devagar"""
        h = curva_fir(np.maximum(freqs, 12), ganhos, 2049)
        y = np.empty((n, 2), np.float32)
        B = 1 << 21
        for c in (0, 1):
            for i in range(0, n, B):
                k = min(B, n - i)
                z = self.r.standard_normal(k + 4096).astype(np.float32)
                y[i:i + k, c] = oaconvolve(z, h, "same")[2048:2048 + k]
        m = y.mean(1, keepdims=True)
        y = m * 1.1 + (y - m) * .8
        k = n // SR + 3
        onda = np.interp(np.arange(n // 48 + 1) / 1000, np.arange(k), self.r.normal(0, 1.1, k))
        return aplica_ms(y / (np.sqrt((y ** 2).mean()) + 1e-9) * .05, onda)

    def _timbre(self, m):
        k = (len(m) - 8192) // 4096
        P = np.array([np.abs(np.fft.rfft(m[i * 4096:i * 4096 + 8192] * np.hanning(8192))) ** 2 for i in range(k)])
        P = np.percentile(P, 35, axis=0)
        f = np.fft.rfftfreq(8192, 1 / SR)
        fc = 40 * 2 ** (np.arange(0, 27) / 3)
        g = np.array([10 * np.log10(P[(f >= c / 1.12) & (f < c * 1.12)].mean() + 1e-12) if ((f >= c / 1.12) & (f < c * 1.12)).any() else -120 for c in fc])
        return fc, np.maximum(g - g.max(), -70)

    def faz(self, lugar, dur, soltos=None):
        """dur segundos do lugar, estereo, em -24 LUFS mais o acerto do lugar. soltos: funcao que toca os sons avulsos"""
        d = LUGARES[lugar]
        n = int(round(dur * SR))
        y = np.zeros((n, 2), np.float32)
        for nome, g in d["c"]:
            m = self._mono(nome)
            meio, lado = self._correnteza(m, n), self._correnteza(m, n)
            lado = filtra(lado, ("hp", 190, .7)) * .62
            y += np.stack([meio + lado, meio - lado], 1) * float(lin(g))
        if d.get("chao") is not None:
            t = TIMBRES[d["timbre"]] if d.get("timbre") else self._timbre(self._mono(d["c"][0][0]))
            y += self._chao(n, *t) * float(lin(d["chao"]))
        if d.get("zumbido") is not None:   # rede eletrica do Brasil: 60 Hz e seus multiplos
            t = np.arange(n) / SR
            z = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in ((60, .5, 0), (120, 1, 1), (180, .35, 2), (240, .3, .4), (360, .12, 1.7))).astype(np.float32)
            y += (z / np.sqrt((z ** 2).mean()) * .05 * float(lin(d["zumbido"])))[:, None]
        y *= float(lin(-24 - lufs(y)))
        if soltos:
            for nome, cada, g in d.get("soltos", []):
                t = float(self.r.uniform(.35, .9) * cada)
                while t < dur - 1:
                    soltos(y, nome, t, g, float(self.r.uniform(-.8, .8)))
                    t += float(self.r.uniform(.6, 1.5) * cada)
        return y * float(lin(d["nivel"]))
