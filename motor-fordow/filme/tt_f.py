"""Hora de cada cena com Polly e TiCo (3 falas curtas)."""
from fb import p, t0, t1, ABRE, TOTAL, FPS
q = lambda t: round(t * FPS) / FPS
FALAS = dict(t00=9, t01=25, t02=68)
T = {k: (q(t0(b) - .24), q(ABRE[0]) if k == 't00' else q(t0(b + 1) - .24)) for k, b in FALAS.items()}
