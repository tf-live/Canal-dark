"""Personagens do video da usina de Fordow: 3 perguntas curtas, serias. Fundo = a propria maquete, fora de foco. Ninguem sorri."""
from cena import *
from tt_f import T, FALAS
SERIO = dict(franze=.30, sorriso=-.55, sobe_e=.30, sobe_d=-.05); DUVIDA = dict(franze=.18, sorriso=-.55, sobe_e=.75, sobe_d=.25); INCREDULO = dict(franze=.05, sorriso=-.60, sobe_e=1.0, sobe_d=.60)
QUEM = dict(t00='polly', t01='tico', t02='polly')
FUNDO = dict(t00=('m_noite', .5, .5, 1.25), t01=('m_balde', .5, .55, 1.2), t02=('m_lado', .5, .5, 1.25))
LUZ_ = dict(t00='lua', t01='dentro', t02='ocaso'); CLARA = dict(t00=.95, t01=.72, t02=.66)
MOV = dict(t00=[('rb:f_gestic_talk_neutral_02', .4, 8.)], t01=[('rb:m_gestic_talk_neutral_03', .5, 2.35), ('rb:m_gestic_shrug_02', .45, 8.)], t02=[('rb:f_gestic_talk_neutral_02', 1.6, 8.)])
TETO = p(25, 'teto') - T['t01'][0]   # nessa palavra ele olha pra cima
def fala_f(b, T0, forca):
    orig = Fa.boca; Fa.boca = functools.partial(orig, forca=forca)
    try: return fala(b, T0)
    finally: Fa.boca = orig
def faz(n):
    def f():
        a, b = T[n]; d = b - a; i = int(n[1:]); qm = QUEM[n]; s = 1 if i % 2 else -1; cam = D.caminho([(0, (.12 * s, .95, 2.78 if qm == 'tico' else 2.68), (0, .84, 0), 23), (d, (.03 * s, .95, 2.44 if qm == 'tico' else 2.30), (0, .86, 0), 23)])
        at = ator(qm, d, MOV[n], 0, 0, 6 * s, cam, olha=(lambda t: np.array([.25, 2.3, 1.5]) if TETO - .30 <= t <= TETO + .42 else None) if qm == 'tico' else None, caras=[(0, SERIO), (.5, DUVIDA, .25)] + ([(TETO - .35, INCREDULO, .22)] if qm == 'tico' else []), falas=[fala_f(FALAS[n], a, .56 if qm == 'polly' else .60)], seed=800 + i)
        fo, x, y, z = FUNDO[n]; return Cena(n, d, cam, [at], fo, (x, y, z), borra=8, luz=LUZ_[n], clara=CLARA[n])
    f.__name__ = n; return f
for _n in T: PL[_n] = faz(_n)
if __name__ == '__main__': main(PL)
