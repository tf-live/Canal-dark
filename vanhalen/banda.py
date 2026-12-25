"""Banda: toca eventos com instrumentos gravados de verdade (dominio publico, Versilian Studios).
Cada evento: (tempo em s, instrumento, nota MIDI, duracao em s, forca de 0 a 1). Percussao usa nota 0."""
import json
import os

import numpy as np
from scipy.fft import next_fast_len
from scipy.signal import resample

from base import ACERVO, SR, db, filtra, le, lin, molha, pan, poe, resposta

# instrumento: lado, volume em dB, sala em dB, corta grave em Hz, (reserva), soltura em s
CADEIRAS = {
    "violinos_longo": (-.4, 0, -7, 180, .11, .45), "violinos_curto": (-.4, -1, -8, 160, .012, .12), "violinos_pizz": (-.4, 1, -9, 150, .004, .2), "violinos_tremolo": (-.4, -1, -7, 180, .07, .35),
    "violas_longo": (.12, 0, -7, 130, .11, .45), "violas_curto": (.12, -1, -8, 120, .012, .12), "violas_pizz": (.12, 1, -9, 110, .004, .2), "violas_tremolo": (.12, -1, -7, 130, .07, .35),
    "cellos_longo": (.32, 0, -8, 62, .1, .45), "cellos_curto": (.32, 0, -9, 62, .01, .12), "cellos_pizz": (.32, 0, -10, 60, .004, .25), "cellos_tremolo": (.32, -1, -8, 62, .07, .35),
    "baixo_longo": (.2, 1, -12, 34, .1, .4), "baixo_curto": (.2, 1, -11, 34, .01, .15), "baixo_pizz": (.2, 0, -12, 34, .004, .3),
    "flauta_longo": (-.12, -5, -6, 230, .05, .2), "flauta_curto": (-.12, -5, -7, 230, .006, .1), "oboe_longo": (.06, -6, -6, 220, .04, .18),
    "clarinete_longo": (-.05, -4, -6, 130, .05, .2), "clarinete_curto": (-.05, -3, -7, 130, .006, .1), "fagote_longo": (.14, -4, -7, 55, .05, .2), "fagote_curto": (.14, -1, -8, 55, .006, .1),
    "trompa_longo": (-.25, 0, -4, 80, .07, .35), "trompa_curto": (-.25, -3, -5, 80, .01, .15), "trombone_longo": (.34, -4, -5, 60, .06, .3), "trombone_curto": (.34, -3, -6, 60, .01, .15),
    "tuba_longo": (.42, -3, -6, 36, .06, .3), "tuba_curto": (.42, -1, -8, 36, .01, .15), "trompete_surdina": (.18, -9, -6, 200, .04, .2), "trompete_curto": (.18, -6, -6, 180, .008, .12),
    "piano": (-.12, 2, -9, 45, .002, .5), "harpa": (-.5, 0, -7, 50, .002, 1.2), "vibrafone": (-.22, 0, -7, 120, .002, .9), "vibrafone_arco": (-.22, -3, -4, 150, .25, .9), "tacas": (.05, -6, -3, 300, .5, 1.),
    "sininhos": (-.28, -13, -5, 500, .001, .8), "marimba": (.24, 1, -9, 80, .002, .4), "xilofone": (.3, -5, -8, 300, .001, .2), "kalimba": (-.18, -3, -9, 150, .002, .5), "sinos": (-.35, -8, -3, 200, .003, 1.5),
    "timpano": (.08, 1, -7, 34, .002, .8), "timpano_rufo": (.08, -2, -7, 34, .02, .5),
    "bumbo": (0, 2, -8, 26, .003, 1.), "bumbo_cresce": (0, 0, -8, 26, .02, .5), "bumbo_rufo": (0, -2, -8, 26, .05, .6), "bumbo_ronco": (0, -4, -5, 40, .05, .6), "caixa": (-.06, -3, -8, 120, .001, .3), "caixa_rufo": (-.06, -12, -7, 120, .02, .3), "caixa_aro": (-.06, -8, -9, 200, .001, .2),
    "tambor_mao": (.05, 0, -8, 40, .002, .8), "tambor_mao_seco": (.05, -2, -9, 45, .002, .3), "tamborim_mao": (-.2, -4, -8, 80, .002, .4), "tom": (.12, 1, -7, 45, .002, .6), "cajon_grave": (.03, -2, -10, 45, .001, .3), "cajon_tapa": (.03, -7, -10, 150, .001, .2), "cajon_dedo": (.03, -4, -10, 150, .001, .2),
    "bongo_agudo": (-.3, -9, -9, 150, .001, .2), "bongo_grave": (-.3, -8, -9, 90, .001, .3), "chimbal": (-.35, -10, -12, 400, .001, .1), "chocalho_vai": (.38, -4, -12, 600, .01, .1), "chocalho_vem": (.38, -6, -12, 600, .01, .1),
    "bloco": (.34, -7, -8, 300, .001, .15), "bloco_alto": (.34, -7, -8, 300, .001, .15), "claves": (-.33, -10, -8, 400, .001, .15), "triangulo": (-.4, -13, -7, 800, .001, .6), "triangulo_seco": (-.4, -9, -9, 800, .001, .1), "pandeirola": (.36, -9, -9, 600, .001, .2), "pandeirola_treme": (.36, -17, -8, 600, .02, .3), "reco": (-.36, -11, -9, 400, .001, .2), "catraca": (.3, -14, -9, 200, .001, .2), "chicote": (.2, -9, -7, 200, .001, .2), "vibraslap": (-.3, -13, -7, 300, .001, .5), "flexatone": (.25, -14, -7, 300, .001, .5),
    "prato_sobe": (.3, -3, -7, 200, 0, .8), "prato": (.3, -5, -6, 200, .001, 1.5), "prato_arco": (-.3, -13, -4, 250, .1, 1.), "prato_raspa": (.3, -14, -6, 300, .01, .5), "gongo": (.36, -5, -6, 45, .002, 2.), "gongo_raspa": (.36, -10, -4, 80, .05, 1.), "sinos_vento": (-.4, -17, -5, 500, .01, 1.), "mar_tambor": (0, -14, -6, 150, .1, 1.), "guizos": (-.35, -12, -8, 500, .001, .3), "agogo_alto": (-.32, -6, -9, 300, .001, .3), "agogo_baixo": (-.32, -4, -9, 250, .001, .3),
}


class Banda:
    def __init__(self, semente=1):
        self.cat = json.load(open(os.path.join(ACERVO, "catalogo.json"), encoding="utf-8"))["instrumentos"]
        self.rng = np.random.default_rng(semente)
        self.mem, self.crua, self.vez = {}, {}, {}

    def _arquivo(self, inst, nota, forca):
        """a gravacao mais perto da nota, na camada de forca certa, sem repetir a mesma tomada duas vezes seguidas"""
        L = self.cat[inst]
        k = min({a[0] for a in L}, key=lambda n: (abs(n - nota), n))
        L = [a for a in L if a[0] == k]
        cam = sorted({a[1] for a in L})
        c = cam[min(len(cam) - 1, int(forca * len(cam)))]
        L = sorted((a for a in L if a[1] == c), key=lambda a: a[2])
        i = self.vez.get((inst, k, c), int(self.rng.integers(len(L))))
        self.vez[(inst, k, c)] = i + 1
        return L[i % len(L)]

    def som(self, inst, nota, forca):
        a = self._arquivo(inst, nota, forca)
        ch = (a[3], nota)
        if ch not in self.mem:
            if a[3] not in self.crua:
                self.crua[a[3]] = le(os.path.join(ACERVO, "instrumentos", a[3]))
            x = self.crua[a[3]]
            r = 2 ** ((nota - a[0]) / 12 - a[5] / 1200) if a[0] else 2 ** ((nota or 0) / 12)
            if abs(r - 1) > 1e-4:
                n = next_fast_len(len(x))
                m = int(round(n / r))
                x = resample(np.pad(x, ((0, n - len(x)), (0, 0))), m, axis=0)[: int(len(x) / r)].astype(np.float32)
            self.mem[ch] = (x, a[6] / r)   # a[6]: quanto a gravacao demora para dizer a nota
        return self.mem[ch]

    def toca(self, eventos, dur, humano=1.):
        """devolve (seco, molhado), estereo, com dur segundos"""
        n = int(round(dur * SR))
        grupos = {}
        for e in eventos:
            grupos.setdefault(e[1], []).append(e)
        seco, envio = np.zeros((n, 2), np.float32), np.zeros((n, 2), np.float32)
        for inst, L in grupos.items():
            lado, vol, sala, hp, _, solta = CADEIRAS[inst]
            p = np.zeros((n, 2), np.float32)
            for t, _, nota, d, f in L:
                f = float(np.clip(f * (1 + self.rng.normal(0, .05) * humano), .03, 1))
                x, ataque = self.som(inst, nota, f)
                k = min(len(x), int((d + ataque + solta) * SR))
                y = x[:k]
                s = min(int(solta * SR), k)
                if k < len(x) and s > 1:
                    y = y.copy()
                    y[-s:] *= (np.cos(np.linspace(0, np.pi / 2, s)) ** 1.6)[:, None].astype(np.float32)
                poe(p, y, t - ataque + self.rng.normal(0, .004) * humano, f ** 1.15)
            p = filtra(p, ("hp", hp, .7)) if hp > 30 else p
            p = pan(p, lado) * float(lin(vol))
            seco += p
            envio += p * float(lin(sala))
        return seco, molha(envio, resposta("concerto"))
