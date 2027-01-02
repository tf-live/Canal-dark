"""Hora de cada cena com Polly e TiCo (11 falas curtas)."""
from fb import p, t0, t1, ABRE, TOTAL, FPS
q = lambda t: round(t * FPS) / FPS
FALAS = dict(t00=9, t01=23, t02=36, t03=64, t04=94, t05=114, t06=134, t07=161, t08=191, t09=208, t10=242)
T = {k: (q(ABRE[1] if k == 't00' else t0(b) - .24), q(t0(b + 1) - .24)) for k, b in FALAS.items()}
