"""Personagens do video EUA vs IRA: 11 cenas curtas de Polly e TiCo, serios, sobre o mapa da regiao fora de foco. Ninguem sorri; maos em gesto de conversa."""
from cena import *
from tt_i import T, FALAS
SERIO = dict(franze=.30, sorriso=-.35, sobe_e=.30, sobe_d=-.05); DUVIDA = dict(franze=.18, sorriso=-.30, sobe_e=.75, sobe_d=.25)
QUEM = dict(t00='polly', t01='tico', t02='polly', t03='tico', t04='polly', t05='tico', t06='tico', t07='polly', t08='polly', t09='tico', t10='polly')
FUNDO = dict(t00=('mapa_oriente', .55, .50, 1.5), t01=('mapa_ira', .6, .4, 1.4), t02=('mapa_ira', .4, .6, 1.5), t03=('mapa_ira', .5, .35, 1.7), t04=('mapa_ira', .45, .45, 1.3), t05=('mapa_ormuz', .5, .5, 1.3), t06=('mapa_oriente', .3, .35, 1.8), t07=('mapa_oriente', .4, .4, 1.5), t08=('mapa_oriente', .6, .45, 1.6), t09=('mapa_ormuz', .45, .4, 1.5), t10=('br2', .55, .5, 1.5))
MOV = dict(polly=('rb:f_gestic_talk_neutral_02', 'rb:f_gestic_talk_neutral_02'), tico=('rb:m_gestic_talk_relaxed_02', 'rb:m_gestic_shrug_02', 'rb:m_gestic_talk_neutral_03'))
def fala_f(b, T0, forca):
    orig = Fa.boca; Fa.boca = functools.partial(orig, forca=forca)
    try: return fala(b, T0)
    finally: Fa.boca = orig
def faz(n):
    def f():
        a, b = T[n]; d = b - a; i = int(n[1:]); qm = QUEM[n]; s = 1 if i % 2 else -1; cam = D.caminho([(0, (.12 * s, .95, 2.78 if qm == 'tico' else 2.68), (0, .84, 0), 23), (d, (.03 * s, .95, 2.44 if qm == 'tico' else 2.30), (0, .86, 0), 23)])
        mv = MOV[qm][i % len(MOV[qm])]; at = ator(qm, d, [(mv, .4 + .5 * (i % 3), 8.)], 0, 0, 6 * s, cam, caras=[(0, SERIO), (.5, DUVIDA, .25)], falas=[fala_f(FALAS[n], a, .56 if qm == 'polly' else .60)], seed=700 + i)
        fo, x, y, z = FUNDO[n]; return Cena(n, d, cam, [at], fo, (x, y, z), borra=7, luz='noite' if False else 'dentro', clara=.62)
    f.__name__ = n; return f
for _n in T: PL[_n] = faz(_n)
if __name__ == '__main__': main(PL)
