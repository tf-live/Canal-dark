"""Hora dos planos do rato (sem carregar o motor dos bonecos)."""
from fb import p, t0, t1, FPS
q_ = lambda t: round(t * FPS) / FPS
R = {k: (q_(a), q_(b)) for k, (a, b) in dict(r01=(p(52, 'apareceram') - .15, p(52, 'Coletaram') - .12), r02=(p(52, 'Coletaram') - .12, t0(53) - .20), r03=(t0(53) - .20, p(53, 'Juscelino,') - .15 if False else p(53, 'Juscelino', 2) - .15), r06=(p(55, 'ratinho') - .20, t0(56) - .18), r07=(p(56, 'O') - .20, t0(57) - .30)).items()}
