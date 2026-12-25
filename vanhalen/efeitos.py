"""Efeitos: cada som no instante certo, com variacao, distancia e a sala da cena.
batida: nasce no contato. passa: o meio cai no instante. sobe: termina no instante. cama: comeca no instante e fica."""
import json
import os

import numpy as np
from scipy.signal import resample

from base import ACERVO, SR, beiras, biquad, db, filtra, le, lin, na_sala, pan, poe

VOZ = -16.   # nivel da fala na mesa, em LUFS estereo: os volumes dos efeitos sao contados a partir dela


class Efeitos:
    def __init__(self, semente=1):
        c = json.load(open(os.path.join(ACERVO, "catalogo.json"), encoding="utf-8"))
        self.cat, self.proibidos = c["efeitos"], c["proibidos"]
        self.r = np.random.default_rng(semente)
        self.fila, self.mem, self.feitos = {}, {}, []

    def _escolhe(self, nome, var=None):
        """sorteia sem repetir ate acabarem as variacoes"""
        A = self.cat[nome]["arquivos"]
        if var:
            return A[(var - 1) % len(A)]
        f = self.fila.get(nome) or []
        if not f:
            ult = self.fila.get(nome + "!")
            f = list(self.r.permutation(len(A)))
            if len(f) > 1 and f[0] == ult:
                f = f[1:] + f[:1]
        i = f.pop(0)
        self.fila[nome], self.fila[nome + "!"] = f, i
        return A[i]

    def _le(self, f):
        if f not in self.mem:
            self.mem[f] = le(os.path.join(ACERVO, f))
        return self.mem[f]

    def som(self, nome, var=None, tom=0., longe=0., sala=None, dur=None, exato=False):
        """devolve (som, quanto ele comeca antes do instante em s, dados)"""
        if nome in self.proibidos:
            raise ValueError(f"o som '{nome}' esta proibido: {self.proibidos[nome]}")
        if nome not in self.cat:
            perto = [k for k in self.cat if nome.split("-")[0] in k][:6]
            raise ValueError(f"nao existe o efeito '{nome}'. Parecidos: {perto}")
        d, a = self.cat[nome], self._escolhe(nome, var)
        x = self._le(a["f"])
        s = tom + (0 if exato else float(self.r.uniform(-.45, .45)))
        r = 2 ** (s / 12)
        if abs(r - 1) > 1e-3:
            x = resample(x, max(64, int(len(x) / r)), axis=0).astype(np.float32)
        tipo, seco = d["tipo"], a["pico"] - a["bate"] < .06   # seco: um toque so. Senao e textura, e comeca no instante
        antes = {"batida": a["bate"] if seco else min(a["bate"], .03), "passa": a["pico"], "sobe": a["pico"], "cama": 0.}[tipo] / r
        if dur and dur < len(x) / SR and tipo != "sobe":
            x = beiras(x[: int((antes + dur) * SR)], 0, min(.25, dur * .4))
        elif dur and tipo == "cama":
            p, c = [x], int(min(.35, len(x) / SR * .25) * SR)
            y = np.zeros((int((dur + .5) * SR), 2), np.float32)
            t = 0
            while t < len(y):
                b = beiras(x, c / SR if t else .02, c / SR)
                poe(y, b, t / SR)
                t += len(x) - c
            x = beiras(y[: int(dur * SR)], .02, .3)
        x = self._corpo(x)
        if longe > 0:
            x = filtra(x, ("lp", 17000 * (.16 ** longe), .7), ("agudo", 3000, .7, -6. * longe)) * float(lin(-9 * longe))
        if sala:
            x = na_sala(x, sala, -15 + 11 * longe)
        return x, antes, dict(tipo=tipo, arq=a["f"], seco=seco, nivel=d["nivel"], familia=d["familia"], longe=longe)

    @staticmethod
    def _corpo(x):
        """som so de grave some no celular: cria harmonicos de 150 a 700 Hz para o ouvido completar"""
        g = filtra(x, ("lp", 170, .7), ("lp", 170, .7))
        tot = float((x ** 2).sum()) + 1e-9
        if float((g ** 2).sum()) / tot < .6:
            return x
        pk = float(np.abs(g).max()) + 1e-9
        h = filtra(np.tanh(g / pk * 4).astype(np.float32), ("hp", 170, .7), ("hp", 170, .7), ("lp", 900, .7))
        return x + h * (np.sqrt(tot / len(x)) / (np.sqrt(float((h ** 2).mean())) + 1e-9)) * float(lin(-7))

    def poe(self, pista, nome, t, nivel=0., lado=0., **k):
        """nivel: acerto em dB sobre o volume normal deste som"""
        x, antes, d = self.som(nome, **k)
        g = VOZ + d["nivel"] + nivel + 20 - 3
        poe(pista, pan(x, lado), t - antes, float(lin(g)))
        self.feitos.append(dict(nome=nome, t=round(t, 3), comeca=round(t - antes, 3), dur=round(len(x) / SR, 2), **d, lado=lado, ganho=round(g, 1)))
