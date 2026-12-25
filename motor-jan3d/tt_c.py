"""Hora de cada plano com personagem do video do Carnaval."""
import os; os.environ['VIDEO'] = 'carnaval'
from fb import p, t0, t1, ABRE, TOTAL, FPS
q = lambda t: round(t * FPS) / FPS
T = {k: (q(a), q(b)) for k, (a, b) in dict(
    k00=(t0(1) - .22, t0(2) - .20), k01=(t0(3) - .25, ABRE[0]), k02=(t0(8) - .20, t0(9) - .20), k03=(t0(12) - .20, t0(13) - .15),
    k04=(t0(17) - .25, t1(17) + .55), k05=(t0(20) - .20, t0(21) - .20), k06=(t0(22) - .20, t0(23) - .20), k07=(t0(27) - .20, t1(27) + .55),
    k08=(t0(29) - .20, t0(30) - .20), k09=(t0(34) - .20, t0(35) - .22), k10=(t0(35) - .22, t1(35) + .65), k11=(t0(39) - .20, t0(40) - .20),
    k12=(t0(44) - .20, t0(45) - .20), k13=(t0(46) - .25, p(46, 'E', 2) - .20), k14=(p(47, 'Se', 2) - .25, t1(47) + 1.15)).items()}
