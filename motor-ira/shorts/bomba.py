"""Short 1 de EUA vs IRA: a filmagem da Mae de Todas as Bombas caindo numa ilha do Ira.
Regra do exame: a filmagem de 2027 so aparece com o selo 2027; a de 2003, com 2003 grande o trecho inteiro. Nenhuma foto de lider."""
from ira_v import *
S = Short('bomba'); L = S.L; p, t0, t1, TOT = L.p, L.t0, L.t1, L.dur
M7 = 'v_moab2027'
d1 = L.corte(p(0, 'Na')); d2 = t0(1) - .14; d3 = t0(2) - .14; d4 = t0(3) - .14; d5 = L.corte(p(3, 'A')); d6 = t0(4) - .14; d7 = L.corte(p(4, 'Ela')); d8 = t0(5) - .14; d9 = t0(6) - .14; d10 = t0(7) - .14; d11 = L.corte(p(7, 'Isso'))
B27 = lambda **k: CARI(**k)
@S.plano(0, d1)
def abre(q):
    return VC(M7, 16.80, q, 2.65 / max(q.dur, 2.65), (.385, .54, 1.16)), J(B27(), TV('FILMAGEM REAL', 1120, q.t(0, 'real') - .25, tam=110, co=AMB))
@S.plano(d1, d2)
def solta(q):
    b = q.t(0, 'avião') - .2; c = q.t(0, 'solta') - .15
    return Pas((0, VF(M7, 4.05, q, .8, 1.5, yc=820)), (c, VF(M7, 8.06, q, .75, 1.75, yc=820))), J(B27(), LV('NA PRIMEIRA HORA DO ATAQUE', 1130, .2, c - .05, tam=50), TV('A MÃE DE TODAS\nAS BOMBAS', 1120, q.t(0, 'Mãe') - .15, tam=96, co=AMB))
@S.plano(d2, d3)
def peso(q):
    a = q.t(1, 'dez') - .1; b = q.t(1, 'não') - .15; c = q.t(1, 'cargueiro') - .2
    return FF('f_moabmuseu', q, (.42, .55, 1.0), (.52, .55, 1.14), y0=430, y1=1180), J(CARI(quando='2006', sub='MOAB em museu, na Flórida'), TV('QUASE 10 TONELADAS', 470, a, tam=88, co=AMB, t1=b - .05), TV('NÃO CABE\nNUM BOMBARDEIRO', 500, b, tam=84, t1=c - .05), TV('VAI NUM CARGUEIRO\nE SAI PELA RAMPA', 500, c, tam=78, co=AMB))
@S.plano(d3, d4)
def ilha(q):
    c = q.t(2, 'meio') - .25; d = q.t(2, 'O', 2) - .12; m = MAPA(ORI, q, (51.0, 23.6, 13), (50.4, 25.6, 8), .28)
    return Pas((0, VF(M7, 10.69, q, 1.4 / max(1.4, c), 1.45, yc=800, corta=130)), (c, m)), J(B27(t1=c - .05), LV('UMA ILHA MINÚSCULA DO IRÃ', 1130, .25, c - .05, tam=52), PinoMapa(m, 'farsi', 'GOLFO PÉRSICO', c + .1), TV('O COMUNICADO\nNÃO DIZ O NOME', 235, d + .2, tam=84), TV('NEM SE HOUVE VÍTIMAS', 1130, q.t(2, 'nem') - .1, tam=70, co='#d8d2c4'))
@S.plano(d4, d5)
def atomica(q):
    return VC(M7, 16.75, q, .9, (.385, .54, 1.25)), J(B27(), TV('BOMBA ATÔMICA?', 470, q.t(3, 'bomba') - .1, tam=100), CV('NÃO É', 1010, q.t(3, 'Não') - .05, tam=170, giro=-5.))
@S.plano(d5, d6)
def hiro(q):
    a = q.t(3, 'mais') - .1
    return MESA('noite'), J(Anim(bolas(.05, a)), TV('HIROSHIMA', 300, .05, tam=110), TV('MAIS DE 1.000 VEZES\nMAIS FORTE', 1080, a, tam=78, co=AMB))
@S.plano(d6, d7)
def fura(q):
    return FF('f_aletas', q, (.5, .45, 1.0), (.55, .42, 1.15), y0=420, y1=1180), J(CARI(quando='2006', sub='a cauda da MOAB, em museu'), TV('NÃO É FEITA\nPRA FURAR CONCRETO', 1080, q.t(4, 'furar') - .2, tam=74))
@S.plano(d7, d8)
def ar(q):
    a = q.t(4, 'onda') - .15
    return VF('v_moab2003', 12.35, q, .85, 1.55, yc=800, corta=120), J(CARI(quando='2003', sub='teste nos Estados Unidos', co=CIN), TV('EXPLODE NO AR', 1120, q.t(4, 'explode') - .1, tam=92, t1=a - .03), TV('A ONDA DE PRESSÃO\nÉ QUE DESTRÓI', 1100, a, tam=80, co=AMB))
@S.plano(d8, d9)
def assusta(q):
    a = q.t(5, 'usar') - .3; b = q.t(5, 'dois') - .1 if False else q.t(5, 'quando') - 1.0; c = q.t(5, 'arma') - .15
    d = q.t(5, 'próprio') - .25
    return Pas((0, FF('f_moab', q, (.42, .55, 1.0), (.34, .55, 1.14), y0=430, y1=1180)), (d, VF('v_moab2003', 9.95, q, 1.85 / (q.dur - d), 1.55, yc=800, corta=120, corta_pe=130))), J(CARI(quando='2003', sub='a MOAB na base de Eglin, Flórida', co=CIN, t1=d - .03), CARI(quando='2003', sub='teste nos Estados Unidos', co=CIN, t0=d), TV('PRA QUE USAR?', 470, a, tam=110, t1=b - .05), LV('SECRETÁRIO DE DEFESA DOS EUA', 440, q.t(5, 'secretário') - .1, tam=48, co=GOV), TV('ARMA PSICOLÓGICA', 1120, c, tam=92, co=AMB))
@S.plano(d9, d10)
def afeg(q):
    return VF('v_moab2017', 4.9, q, 1.1, 1.5, yc=800), J(CARI(quando='ABRIL DE 2017', sub='Afeganistão: o primeiro uso em combate', co=CIN), TV('SÓ UMA VEZ\nATÉ ENTÃO', 1085, q.t(6, 'uma') - .15, tam=92))
@S.plano(d10, d11)
def alvo(q):
    a = q.t(7, 'Guarda') - .15; b = q.t(7, 'ameaçava') - .15
    return VC(M7, 10.69, q, 1.4 / max(q.dur, 1.4), (.45, .57, 1.28)), J(B27(), LV('OS ESTADOS UNIDOS DIZEM', 440, .15, tam=52, co=GOV), TV('O ALVO ERA A GUARDA\nREVOLUCIONÁRIA', 605, a, tam=74), TV('QUE AMEAÇAVA NAVIOS', 1130, b, tam=72, co=AMB))
@S.plano(d11, TOT)
def fim(q):
    a = q.t(7, 'encerra') - .15; b = q.t(7, 'aumenta') - .2
    return VC(M7, 16.80, q, .6, (.385, .54, 1.16)), J(B27(), TV('ENCERRA A GUERRA?', 470, a, tam=92), TV('OU AUMENTA A CONTA?', 1120, b, tam=84, co=AMB))
if __name__ == '__main__': roda(S)
