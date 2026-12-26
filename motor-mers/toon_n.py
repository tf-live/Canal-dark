"""Personagens do video do MERS: TiCo, Polly, Vo Nino, Dra. Nara e Teo em cima de foto real fora de foco."""
from cena import *
from tt_n import T
def plan(n): a, b = T[n]; return a, b - a
cam2 = lambda d, a, b, f=23: D.caminho([(0, *a, f), (d, *b, f)])
# fundo de cada cena: (midia, recorte (cx, cy, zoom), desfoque, luz)
F = dict(m00=('m_virus', (.5, .5, 1.20), 9, 'dentro'), m01=('m_morcego', (.5, .5, 1.15), 10, 'ocaso'),
         m02=('m_hosp', (.5, .5, 1.18), 9, 'dentro'), m03=('m_camelo', (.5, .45, 1.20), 9, 'dia'),
         m04=('m_camelo2', (.5, .5, 1.15), 9, 'dia'), m05=('m_lab', (.5, .5, 1.20), 8, 'dentro'),
         m06=('m_coreia', (.5, .5, 1.15), 9, 'dentro'), m07=('m_uti', (.5, .5, 1.18), 8, 'dentro'),
         m08=('m_uti', (.45, .5, 1.25), 8, 'dentro'), m09=('m_camelo2', (.55, .5, 1.22), 9, 'dia'),
         m10=('m_ceara', (.5, .5, 1.15), 9, 'dia'), m11=('m_morcego3', (.5, .5, 1.18), 9, 'ocaso'),
         m12=('m_morcego2', (.5, .5, 1.18), 9, 'ocaso'), m13=('m_lab', (.45, .5, 1.25), 8, 'dentro'),
         m14=('m_oms', (.5, .5, 1.15), 9, 'dia'), m15=('m_ceara', (.45, .5, 1.22), 9, 'ocaso'))
def cena_(n, d, cam, at): f, rec, bo, lz = F[n]; return Cena(n, d, cam, at, f, rec, borra=bo, luz=lz)
UM = lambda s=1: (((.12 * s, .95, 2.60), (0, .83, 0)), ((.03 * s, .95, 2.08), (0, .86, 0)))

@plano
def m00():
    T0, d = plan('m00'); g = t0(13) - T0 - .12; cam = cam2(d, ((.11, .94, 2.95), (0, .82, 0)), ((.02, .94, 2.45), (0, .84, 0)))
    a = ator('tico', d, [('rb:m_gestic_talk_nervous_01', .3, 2.2), ('rb:m_gestic_listen_neutral_02', .8, 8.)], 0, 0, 8, cam,
             caras=[(0, 'surpresa'), (g - .15, 'confuso', .22)], falas=[fala(12, T0)], seed=201); return cena_('m00', d, cam, [a])
@plano
def m01():
    T0, d = plan('m01'); cam = cam2(d, *UM(-1))
    a = ator('polly', d, [('rb:f_gestic_talk_excited_01', .4, 7.)], 0, 0, -6, cam,
             caras=[(0, 'surpresa'), (.35, 'confuso', .2)], falas=[fala(16, T0)], seed=202); return cena_('m01', d, cam, [a])
@plano
def m02():
    T0, d = plan('m02'); g = t0(30) - T0 - .15; cam = D.caminho([(0, (.12, .96, 2.70), (0, .85, 0), 23), (d, (.02, .96, 2.25), (0, .86, 0), 23)])
    a = ator('teo', d, [('rb:m_gestic_talk_relaxed_02', .3, .3 + g), ('rb:m_gestic_shrug_02', .1, 4.)], 0, 0, 6, cam,
             caras=[(0, 'desconfiado'), (g, 'surpresa', .2)], falas=[fala(29, T0)], seed=203); return cena_('m02', d, cam, [a])
@plano
def m03():
    T0, d = plan('m03'); cam = cam2(d, *UM(1))
    a = ator('nino', d, [('rb:m_gestic_talk_self_assured_02', .4, 6.)], 0, 0, 5, cam,
             caras=[(0, 'confiante'), (.3, 'sorriso', .25)], falas=[fala(37, T0)], seed=204); return cena_('m03', d, cam, [a])
@plano
def m04():
    T0, d = plan('m04'); cam = cam2(d, *UM(-1))
    a = ator('nino', d, [('rb:m_gestic_talk_relaxed_02', .4, 6.)], 0, 0, -5, cam,
             caras=[(0, 'alegre'), (.4, 'piscadela', .14)], falas=[fala(41, T0)], seed=205); return cena_('m04', d, cam, [a])
@plano
def m05():
    T0, d = plan('m05'); cam = cam2(d, *UM(1))
    a = ator('nara', d, [('rb:f_gestic_talk_neutral_02', .4, 7.)], 0, 0, 5, cam,
             caras=[(0, 'pensativo'), (.3, 'atento', .22)], falas=[fala(49, T0)], seed=206); return cena_('m05', d, cam, [a])
@plano
def m06():
    T0, d = plan('m06'); cam = cam2(d, ((.10, .96, 2.75), (0, .85, 0)), ((.02, .96, 2.30), (0, .86, 0)))
    a = ator('teo', d, [('rb:m_gestic_talk_excited_01', .3, 6.)], 0, 0, 7, cam,
             caras=[(0, 'surpresa'), (.25, 'bravo', .2)], falas=[fala(60, T0)], seed=207); return cena_('m06', d, cam, [a])
@plano
def m07():
    T0, d = plan('m07'); g = p(67, 'embaixo') - T0; cam = cam2(d, ((.12, .95, 2.70), (0, .84, 0)), ((.02, .95, 2.20), (0, .85, 0)))
    a = ator('nara', d, [('rb:f_gestic_talk_excited_02', .4, 8.)], 0, 0, 6, cam,
             caras=[(0, 'atento'), (max(.2, g - .2), 'confiante', .22)], falas=[fala(67, T0)], seed=208); return cena_('m07', d, cam, [a])
@plano
def m08():
    T0, d = plan('m08'); cam = cam2(d, *UM(-1))
    a = ator('nara', d, [('rb:f_gestic_talk_neutral_02', .4, 7.)], 0, 0, -6, cam,
             caras=[(0, 'atento'), (.35, 'triste', .22)], falas=[fala(73, T0)], seed=209); return cena_('m08', d, cam, [a])
@plano
def m09():
    T0, d = plan('m09'); g = t0(79) - T0 - .15; cam = cam2(d, ((.11, .94, 2.85), (0, .83, 0)), ((.02, .94, 2.35), (0, .84, 0)))
    a = ator('tico', d, [('rb:m_gestic_talk_excited_01', .3, 2.0), ('rb:m_gestic_listen_neutral_01', .6, 8.)], 0, 0, 7, cam,
             caras=[(0, 'surpresa'), (.3, 'alegre', .2), (g, 'atento', .25)], falas=[fala(78, T0)], seed=210); return cena_('m09', d, cam, [a])
@plano
def m10():
    T0, d = plan('m10'); cam = cam2(d, *UM(1))
    a = ator('tico', d, [('rb:m_gestic_shrug_02', .2, 5.)], 0, 0, 5, cam,
             caras=[(0, 'atento'), (.2, 'alegre', .2)], falas=[fala(85, T0)], seed=211); return cena_('m10', d, cam, [a])
@plano
def m11():
    T0, d = plan('m11'); cam = cam2(d, *UM(-1))
    a = ator('polly', d, [('rb:f_gestic_talk_neutral_02', .4, 7.)], 0, 0, -6, cam,
             caras=[(0, 'confuso'), (.3, 'atento', .2)], falas=[fala(91, T0)], seed=212); return cena_('m11', d, cam, [a])
@plano
def m12():
    T0, d = plan('m12'); cam = cam2(d, *UM(1))
    a = ator('polly', d, [('rb:f_gestic_talk_excited_01', .4, 7.)], 0, 0, 6, cam,
             caras=[(0, 'sorriso'), (.3, 'alegre', .22)], falas=[fala(94, T0)], seed=213); return cena_('m12', d, cam, [a])
@plano
def m13():
    T0, d = plan('m13'); cam = cam2(d, ((.12, .95, 2.65), (0, .84, 0)), ((.02, .95, 2.20), (0, .85, 0)))
    a = ator('nara', d, [('rb:f_gestic_talk_excited_02', .4, 8.)], 0, 0, 6, cam,
             caras=[(0, 'confiante'), (.4, 'alegre', .22)], falas=[fala(101, T0)], seed=214); return cena_('m13', d, cam, [a])
@plano
def m14():
    T0, d = plan('m14'); cam = cam2(d, *UM(-1))
    a = ator('teo', d, [('rb:m_gestic_talk_nervous_01', .3, 6.)], 0, 0, -6, cam,
             caras=[(0, 'desconfiado'), (.3, 'confuso', .2)], falas=[fala(114, T0)], seed=215); return cena_('m14', d, cam, [a])
@plano
def m15():
    T0, d = plan('m15'); g = p(129, 'verdade') - T0; cam = cam2(d, *UM(1))
    a = ator('nino', d, [('rb:m_gestic_talk_self_assured_02', .4, 6.)], 0, 0, 5, cam,
             caras=[(0, 'confiante'), (max(.2, g - .3), 'piscadela', .14), (max(.5, g + .3), 'alegre', .22)], falas=[fala(129, T0)], seed=216); return cena_('m15', d, cam, [a])
if __name__ == '__main__': main(PL)
