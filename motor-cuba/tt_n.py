"""Hora de cada plano com personagem do video EUA x Cuba (13 cenas curtas, uns 36 segundos de 3D)."""
from fb import p, t0, t1, ABRE, TOTAL, FPS
q = lambda t: round(t * FPS) / FPS
T = {k: (q(a), q(b)) for k, (a, b) in dict(
    t00=(t0(10) - .22, t0(12) - .62),             # Polly pergunta, Vo Nino responde
    t01=(t0(22) - .22, t0(23) - .20),             # TiCo: e hoje, quanto ta?
    t02=(t0(26) - .22, t0(27) - .20),             # Teo: bombardearam um pais onde pagam aluguel?
    t03=(t0(34) - .22, t0(35) - .18),             # Polly: telefone de ouro?!
    t04=(t0(45) - .22, t0(46) - .18),             # Teo: garantiu o dele e fechou a porta
    t05=(t0(52) - .22, t0(53) - .20),             # Vo Nino: e ai que o Brasil entra
    t06=(t0(68) - .22, t0(69) - .18),             # Polly: libertar ou tomar, qual dos dois?
    t07=(t0(85) - .22, t0(86) - .18),             # Teo: fase um de que?
    t08=(t0(102) - .22, p(102, 'Vao') - .14),     # Dra. Nara: cobalto e niquel (o resto da fala vai sobre o grafico)
    t09=(t0(111) - .22, t0(112) - .18),           # Teo: entao foi pelo cobalto!
    t10=(t0(118) - .22, t0(119) - .20),           # Polly: libertar ou tomar...
    t11=(p(132, 'Agora') - .32, t0(133) - .75),   # Vo Nino: agora tem telefonema (a primeira frase vai sobre a foto de 1962)
    t12=(t0(158) - .22, t0(159) - .20)).items()}  # Vo Nino: pode checar
