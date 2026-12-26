#!/usr/bin/env python3
"""confere se toda palavra-deixa (T.p) cai dentro do proprio plano. uso: checar_deixas.py cenas roteiro tempos"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_jan as RJ, cenas_natal as CN
cenas, rot_p, tem_p = sys.argv[1:4]
orig = CN.Tempo.p
miss = []
def p(self, chave, n=1, padrao=None, bloco=None):
    k = CN.norm(chave); achou = 0
    for w, a, b, bl, _ in self.palavras:
        if CN.norm(w).startswith(k):
            achou += 1
            if achou == n:
                if a < -0.05: miss.append((chave, 'ANTES DO PLANO', round(a, 2)))
                elif a > self.dur: miss.append((chave, 'DEPOIS DO PLANO', round(a, 2), round(self.dur, 2)))
                return a
    miss.append((chave, 'NAO ACHADA'))
    return orig(self, chave, n, padrao, bloco)
CN.Tempo.p = p
C = RJ.carregar(cenas)
def wrap(fn):
    def g(T, **kw):
        n0 = len(miss); r = fn(T, **kw)
        for i in range(n0, len(miss)): miss[i] = (fn.__name__,) + miss[i]
        return r
    g.__name__ = fn.__name__
    return g
C.PLANOS = [(ids, [(wrap(fn), kw, cue) for fn, kw, cue in cs]) for ids, cs in C.PLANOS]
m = RJ.Motor(json.load(open(rot_p)), json.load(open(tem_p)))
for x in miss: print(x)
print(len(m.planos), 'planos,', len(miss), 'problemas')
