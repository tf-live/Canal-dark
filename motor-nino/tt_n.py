"""Hora de cada plano com personagem do video do El Nino."""
from fb import p, t0, t1, ABRE, TOTAL, FPS
q = lambda t: round(t * FPS) / FPS
T = {k: (q(a), q(b)) for k, (a, b) in dict(
    n00=(t0(9) - .22, t1(10) + .55), n01=(t0(22) - .22, t0(23) - .10), n02=(t0(26) - .22, t1(28) + .5), n03=(t0(34) - .22, t0(35) - .12),
    n04=(t0(39) - .22, t1(39) + .5), n05=(t0(50) - .22, t0(51) - .2), n06=(t0(55) - .22, p(55, 'assopra') - .12), n07=(t0(69) - .22, t0(70) - .2),
    n08=(t0(80) - .22, t0(81) - .2), n09=(t0(87) - .22, t0(88) - .2)).items()}
