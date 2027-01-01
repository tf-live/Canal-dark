"""Hora de cada plano com personagem do video Projeto Meridian (10 cenas curtas, uns 32 segundos de 3D)."""
from fb import p, t0, t1, ABRE, TOTAL, FPS
q = lambda t: round(t * FPS) / FPS
T = {k: (q(a), q(b)) for k, (a, b) in dict(
    t00=(t0(22) - .22, t0(23) - .20),             # Polly: o Elon Musk vai comandar soldado?
    t01=(t0(61) - .22, t0(62) - .20),             # Teo: entao os tres fazem o que?
    t02=(t0(103) - .22, p(103, 'Em') - .14),      # Vo Nino: desse eu lembro (o resto da fala vai sobre a foto de 2011)
    t03=(t0(133) - .22, t0(134) - .20),           # Polly: e quem decide o que e apropriado?
    t04=(t0(138) - .22, p(138, 'Um') - .14),      # Dra. Nara: a conta e simples (o resto vai sobre o desenho)
    t05=(t0(179) - .22, t0(180) - .18),           # Teo: e isso pode?
    t06=(t0(221) - .22, t0(222) - .20),           # Vo Nino: isso ja aconteceu uma vez
    t07=(t0(295) - .22, t0(296) - .20),           # Polly: ta, e o Brasil nisso?
    t09=(t0(359) - .22, t0(361) - .20),           # TiCo e Polly: as duas perguntas do fim
    t10=(t0(361) - .20, t0(362) - .20)).items()}  # Vo Nino: pode checar
