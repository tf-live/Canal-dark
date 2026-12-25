"""Hora de cada plano com personagem do video dos bichos (serve ao estudio e ao filme)."""
import os; os.environ['VIDEO'] = 'bichos'
from fb import p, t0, t1, ABRE, TOTAL, FPS
q = lambda t: round(t * FPS) / FPS
T = {k: (q(a), q(b)) for k, (a, b) in dict(
    m00=(p(1, 'bem') - .20, t0(2) - .25), m01=(t0(2) - .25, ABRE[0]),
    m02=(t0(7) - .20, p(7, 'topete') - .08), m03=(p(7, 'Isso') - .22, t0(8) - .12),
    m04=(t0(13) - .20, t0(14) - .15), m05=(t0(23) - .22, t0(24) - .12), m06=(t0(25) - .20, t0(26) - .15),
    m07=(p(33, 'ouviu') - .20, t0(34) - .22), m08=(t0(34) - .22, t0(35) - .18), m09=(t0(37) - .20, p(37, 'Mas') - .25),
    m10=(t0(40) - .20, p(40, 'Anotado') - .18), m11=(t0(45) - .20, t0(46) - .20), m12=(t0(47) - .20, t0(48) - .15),
    m13=(t0(54) - .20, t0(55) - .25), m14=(t0(57) - .30, p(57, 'O', 2) - .15), m15=(t0(59) - .25, t1(59) + .75)).items()}
