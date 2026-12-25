"""Personagens do video dos 5 bichos."""
import os; os.environ['VIDEO'] = 'bichos'
from cena import *
from tt_b import T
def plan(n): a, b = T[n]; return a, b - a
cam2 = lambda d, a, b, f=23: D.caminho([(0, *a, f), (d, *b, f)])
@plano
def m00():
    T0, d = plan('m00'); cam = cam2(d, ((.10, .95, 2.40), (0, .885, 0)), ((.05, .945, 2.20), (0, .89, 0)), 22)
    a = ator('teo', d, [('rb:m_idle_look_around_01', .6, 6.)], 0, 0, 5, cam, troca((0, np.array([-1.2, 1.0, 1.])), (.75, np.array([0., .55, 1.1])), (1.45, None)), caras=[(0, 'desconfiado'), (.75, 'confuso', .2), (1.45, 'surpresa', .18)], seed=31); return Cena('m00', d, cam, [a], 'mata_c', (.45, .5, 1.25), luz='mata')
@plano
def m01():
    T0, d = plan('m01'); cam = cam2(d, ((.10, .93, 3.35), (0, .80, 0)), ((.02, .92, 2.98), (0, .81, 0))); v = p(2, 'verdade') - T0
    a = ator('tico', d, [('rb:m_gestic_listen_neutral_02', 1., 7.)], -.35, 0, 13, cam, troca((0, None), (v + .1, cab('polly', .35)), (v + 1.0, None)), caras=[(0, 'confiante'), (v, 'alegre', .25)], seed=5, cruza=0.)
    b = ator('polly', d, [('rb:f_idle_move_01', .8, 7.)], .35, 0, -13, cam, troca((0, cab('tico', -.35)), (.5, None)), caras=[(0, 'sorriso'), (v - .05, 'piscadela', .14), (v + .7, 'alegre', .22)], seed=14); return Cena('m01', d, cam, [a, b], 'mata_b', (.5, .5, 1.12), borra=8, luz='mata')
@plano
def m02():
    T0, d = plan('m02'); cam = cam2(d, ((-.12, .94, 2.55), (0, .82, 0)), ((-.06, .94, 2.35), (0, .83, 0)))
    a = ator('biologo', d, [('rb:m_gestic_talk_excited_01', .3, 5.)], 0, 0, -8, cam, troca((0, np.array([1.6, 1.5, 1.2])), (d - .5, None)), caras=[(0, 'surpresa'), (.7, 'alegre', .25)], falas=[fala(7, T0)], seed=41); return Cena('m02', d, cam, [a], 'mata_a', (.5, .5, 1.15), luz='mata')
@plano
def m03():
    T0, d = plan('m03'); cam = cam2(d, ((.10, .95, 2.05), (0, .865, 0)), ((.04, .95, 1.86), (0, .875, 0)), 22)
    a = ator('biologo', d, [('rb:m_gestic_shrug_02', .1, 4.)], 0, 0, 5, cam, caras=[(0, 'confuso'), (.85, 'surpresa', .2)], falas=[fala(7, T0)], seed=42); return Cena('m03', d, cam, [a], 'mata_a', (.6, .45, 1.35), luz='mata')
@plano
def m04():
    T0, d = plan('m04'); g = p(13, 'Vocês') - T0; cam = D.caminho([(0, (.12, .95, 2.95), (0, .82, 0), 23), (g, (.08, .95, 2.70), (0, .83, 0), 23), (d, (.02, .95, 2.35), (0, .85, 0), 23)])
    a = ator('tico_praia', d, [('rb:m_gestic_shrug_02', .1, 2.4), ('rb:m_gestic_talk_relaxed_02', .4, 6.)], 0, 0, 6, cam, caras=[(0, 'confuso'), (p(13, 'Sempre') - T0, 'tedio', .25), (g, 'alegre', .25)], falas=[fala(13, T0)], seed=43); return Cena('m04', d, cam, [a], 'sup_barco', (.62, .52, 1.2), borra=7, luz='dia')
@plano
def m05():
    T0, d = plan('m05'); cam = cam2(d, ((-.10, .94, 2.75), (0, .82, 0)), ((-.03, .94, 2.35), (0, .84, 0)))
    a = ator('nara', d, [('rb:f_cheer_01', .25, 5.)], 0, 0, 4, cam, caras=[(0, 'surpresa'), (.95, 'alegre', .2)], falas=[fala(23, T0)], seed=44); return Cena('m05', d, cam, [a], 'caat', (.5, .5, 1.05), borra=6, luz='ocaso')
@plano
def m06():
    T0, d = plan('m06'); g = p(25, 'Isso') - T0; cam = D.caminho([(0, (.10, .94, 2.95), (0, .82, 0), 23), (g, (.06, .94, 2.65), (0, .83, 0), 23), (d, (0., .94, 2.35), (0, .845, 0), 23)])
    a = ator('torcedor', d, [('rb:m_gestic_talk_excited_02', .4, 3.4), ('rb:m_gestic_talk_self_assured_02', .4, 6.)], 0, 0, 3, cam, caras=[(0, 'alegre'), (g, 'confiante', .25), (d - .9, 'alegre', .2)], falas=[fala(25, T0)], seed=45); return Cena('m06', d, cam, [a], 'est_b', (.30, .5, 1.0), borra=8, luz='noite', clara=1.05, confete=70)
@plano
def m07():
    T0, d = plan('m07'); g = p(33, 'E', 1) - T0; cam = D.caminho([(0, (.22, .94, 2.75), (.04, .83, 0), 23), (d, (.05, .94, 2.45), (.02, .84, 0), 23)])
    a = ator('ornitologo', d, [('rb:m_idle_look_around_01', .8, 6.5)], 0, 0, 8, cam, troca((0, np.array([-1.5, 1.05, 1.3])), (.70, np.array([1.7, 1.45, 1.0])), (2.3, np.array([1.9, 1.3, .8]))), caras=[(0, 'atento'), (.70, 'surpresa', .2), (1.7, 'atento', .3)], seed=46); return Cena('m07', d, cam, [a], 'rol_hab', (.5, .42, 1.15), luz='dia')
@plano
def m08():
    T0, d = plan('m08'); g = p(34, 'Não') - T0; cam = cam2(d, ((-.08, .95, 2.15), (0, .865, 0)), ((-.04, .95, 1.90), (0, .875, 0)), 22)
    a = ator('ornitologo', d, [('rb:m_gestic_thoughtful_01', .6, 7.)], 0, 0, -4, cam, troca((0, np.array([1.5, 1.3, 1.1])), (g, None)), caras=[(0, 'atento'), (g, 'confuso', .25), (d - 1.1, 'pensativo', .3)], falas=[fala(34, T0)], seed=47, livre=False); return Cena('m08', d, cam, [a], 'rol_hab', (.38, .40, 1.45), luz='dia')
@plano
def m09():
    T0, d = plan('m09'); g = p(37, 'maior') - T0; cam = cam2(d, ((.06, .93, 3.30), (0, .80, 0)), ((-.02, .92, 2.90), (0, .81, 0)))
    a = ator('tico', d, [('rb:m_gestic_thoughtful_01', .5, 7.)], -.35, 0, 14, cam, troca((0, None), (1.6, cab('polly', .35)), (g + .5, None)), caras=[(0, 'pensativo'), (g, 'surpresa', .22), (g + .9, 'alegre', .25)], seed=6, livre=False)
    b = ator('polly', d, [('rb:f_gestic_talk_neutral_02', .5, 7.)], .35, 0, -14, cam, troca((0, cab('tico', -.35)), (1.2, None), (g + .7, cab('tico', -.35))), caras=[(0, 'sorriso'), (1.2, 'confiante', .25), (g + .6, 'alegre', .25)], seed=15); return Cena('m09', d, cam, [a, b], 'cer_a', (.5, .5, 1.12), luz='ocaso')
@plano
def m10():
    T0, d = plan('m10'); cam = cam2(d, ((-.12, .99, 3.0), (0, .90, 0)), ((-.04, .99, 2.75), (0, .905, 0)))
    a = ator('teo_marcgrave', d, [('rb:m_gestic_thoughtful_01', .4, 6.)], 0, 0, -6, cam, troca((0, np.array([1.8, 1.55, 1.0])), (1.9, np.array([.5, .55, 1.2])), (d - .55, np.array([1.8, 1.5, 1.]))), caras=[(0, 'atento'), (1.0, 'pensativo', .3), (d - .9, 'sorriso', .3)], falas=[fala(40, T0)], seed=48, livre=False); return Cena('m10', d, cam, [a], 'post_b', (.52, .5, 1.05), borra=5, luz='dia', clara=.96)
@plano
def m11():
    T0, d = plan('m11'); cam = cam2(d, ((.14, .92, 2.55), (0, .80, 0)), ((.05, .92, 2.25), (0, .815, 0)))
    a = ator('polly_jaleco', d, [('rb:f_gestic_talk_excited_01', .3, 6.)], 0, 0, 6, cam, caras=[(0, 'surpresa'), (.8, 'alegre', .22)], falas=[fala(45, T0)], seed=16); return Cena('m11', d, cam, [a], 'mus_a', (.42, .5, 1.2), luz='dentro')
@plano
def m12():
    T0, d = plan('m12'); g = p(47, 'Esse') - T0; cam = D.caminho([(0, (.05, .93, 3.0), (0, .80, 0), 23), (g, (.0, .93, 2.85), (0, .805, 0), 23), (d, (-.06, .93, 2.60), (-.03, .815, 0), 23)])
    a = ator('nino', d, [('rb:m_gestic_listen_deny_03', .2, 1.7), ('rb:m_gestic_talk_self_assured_02', .4, 6.)], -.34, 0, 14, cam, troca((0, cab('polly_jaleco', .35)), (g, None)), caras=[(0, dict(base='tedio', sorriso=.2)), (g, 'confiante', .25), (d - .8, 'alegre', .25)], falas=[fala(47, T0)], seed=9)
    b = ator('polly_jaleco', d, [('rb:f_idle_neutral_02', .5, 6.)], .35, 0, -14, cam, troca((0, cab('nino', -.34))), caras=[(0, 'alegre'), (.45, 'surpresa', .2), (g + .5, 'tedio', .35)], seed=17, cruza=g + .3); return Cena('m12', d, cam, [a, b], 'mus_a', (.55, .5, 1.15), luz='dentro')
@plano
def m13():
    T0, d = plan('m13'); g = p(54, 'Esse') - T0; cam = D.caminho([(0, (.10, .95, 2.85), (0, .83, 0), 23), (g, (.06, .95, 2.60), (0, .84, 0), 23), (d, (.0, .95, 2.30), (0, .855, 0), 23)])
    a = ator('candango', d, [('rb:m_gestic_shrug_02', .1, 2.2), ('rb:m_gestic_laugh_loud', .5, 5.)], 0, 0, 4, cam, caras=[(0, 'surpresa'), (g, 'alegre', .22), (d - .8, 'gargalhada', .2)], falas=[fala(54, T0)], seed=49); return Cena('m13', d, cam, [a], 'bsb_b', (.5, .5, 1.05), borra=6, luz='ocaso', tinge=(1.12, .93, .72))
@plano
def m14():
    T0, d = plan('m14'); cam = cam2(d, ((.0, .93, 3.95), (0, .79, 0)), ((.0, .93, 3.60), (0, .80, 0)), 24)
    a = ator('tico', d, [('rb:m_gestic_talk_neutral_03', .4, 5.)], -.33, .08, 8, cam, caras=[(0, 'confuso'), (1.2, 'sorriso', .3)], seed=5)
    b = ator('polly', d, [('rb:f_gestic_talk_neutral_02', .8, 5.)], .33, .08, -8, cam, caras=[(0, 'atento'), (1.3, 'alegre', .3)], seed=14)
    c = ator('teo', d, [('rb:m_gestic_listen_neutral_01', .5, 5.)], -.98, -.22, 22, cam, troca((0, cab('tico', -.33)), (1.1, None)), caras=[(0, 'desconfiado')], seed=33)
    e = ator('nara', d, [('rb:f_gestic_listen_excited_01', .5, 5.)], .98, -.22, -22, cam, troca((0, cab('polly', .33)), (.8, None)), caras=[(0, 'alegre')], seed=34); return Cena('m14', d, cam, [c, e, a, b], 'mata_b', (.5, .5, 1.05), borra=8, luz='mata')
@plano
def m15():
    T0, d = plan('m15'); g = p(59, 'Até') - T0; cam = D.caminho([(0, (.08, .93, 3.30), (0, .80, 0), 23), (g, (.03, .92, 3.0), (0, .81, 0), 23), (d, (0., .92, 2.85), (0, .815, 0), 23)])
    a = ator('tico', d, [('rb:m_gestic_talk_neutral_05', .4, 8.)], -.35, 0, 12, cam, troca((0, None), (1.4, cab('polly', .35)), (2.6, None)), caras=[(0, 'sorriso'), (2.2, 'confiante', .3), (g, 'alegre', .25)], seed=7, acena=('right', g - .15, d + 1.))
    b = ator('polly', d, [('rb:f_idle_move_01', 1., 9.)], .35, 0, -12, cam, troca((0, cab('tico', -.35)), (1.0, None)), caras=[(0, 'sorriso'), (3.2, 'piscadela', .14), (3.9, 'alegre', .25)], seed=18, acena=('left', g + .05, d + 1.)); return Cena('m15', d, cam, [a, b], 'mata_b', (.45, .5, 1.12), borra=8, luz='mata')
if __name__ == '__main__': main(PL)
