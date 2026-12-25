"""Personagens do video do Carnaval."""
import os; os.environ['VIDEO'] = 'carnaval'
from cena import *
from tt_c import T
def plan(n): a, b = T[n]; return a, b - a
cam2 = lambda d, a, b, f=23: D.caminho([(0, *a, f), (d, *b, f)])
@plano
def k00():
    T0, d = plan('k00'); g = p(1, 'Pera') - T0; cam = D.caminho([(0, (.12, .95, 2.75), (0, .83, 0), 23), (g, (.08, .95, 2.50), (0, .84, 0), 23), (d, (.02, .95, 2.42), (0, .85, 0), 23)])
    a = ator('tico_folia', d, [('rb:m_gestic_shrug_02', .1, 2.6), ('rb:m_idle_scratch_head_01', .8, 6.)], 0, 0, 6, cam, troca((0, None), (1.3, np.array([1.0, 1.4, 1.4])), (2.2, None), (g + 1.2, np.array([-.7, 1.4, 1.6]))), caras=[(0, 'alegre'), (1.35, 'confuso', .22), (g, 'surpresa', .18), (g + .9, 'pensativo', .25)], falas=[fala(1, T0)], seed=61, livre=False); return Cena('k00', d, cam, [a], 'blo_b', (.5, .45, 1.2), borra=9, luz='dia', confete=70)
@plano
def k01():
    T0, d = plan('k01'); v = p(3, 'verdade') - T0; cam = cam2(d, ((.10, .93, 3.35), (0, .80, 0)), ((.02, .92, 2.98), (0, .81, 0)))
    a = ator('tico', d, [('rb:m_gestic_listen_neutral_02', 1., 7.)], -.35, 0, 13, cam, troca((0, None), (v + .1, cab('polly', .35)), (v + 1.0, None)), caras=[(0, 'confiante'), (v, 'alegre', .25)], seed=62, cruza=0.)
    b = ator('polly', d, [('rb:f_idle_move_01', .8, 7.)], .35, 0, -13, cam, troca((0, cab('tico', -.35)), (.5, None)), caras=[(0, 'sorriso'), (v - .05, 'piscadela', .14), (v + .7, 'alegre', .22)], seed=63); return Cena('k01', d, cam, [a, b], 'lua_b', (.42, .55, 1.15), borra=5, luz='lua')
@plano
def k02():
    T0, d = plan('k02'); g = p(8, 'ultima') - T0; cam = cam2(d, ((-.12, .95, 2.75), (0, .83, 0)), ((-.04, .95, 2.30), (0, .85, 0)))
    a = ator('tico_folia', d, [('rb:m_gestic_talk_relaxed_02', .3, 3.), ('rb:m_gestic_shrug_02', .1, 4.)], 0, 0, -6, cam, troca((0, np.array([1.2, 1.4, 1.2])), (.8, None)), caras=[(0, 'pensativo'), (.8, 'confuso', .25), (g, 'surpresa', .22), (d - 1.0, 'alegre', .2)], falas=[fala(8, T0)], seed=64); return Cena('k02', d, cam, [a], 'oli_a', (.5, .5, 1.12), borra=9, luz='dia', confete=60)
@plano
def k03():
    T0, d = plan('k03'); g = p(12, 'Isso') - T0; cam = cam2(d, ((.12, .95, 2.65), (0, .83, 0)), ((.03, .95, 2.15), (0, .86, 0)))
    a = ator('tico_folia', d, [('rb:m_gestic_talk_excited_01', .3, 1.9), ('rb:m_cheer_04', .4, 4.)], 0, 0, 5, cam, caras=[(0, 'surpresa'), (g, 'alegre', .2), (d - .9, 'gargalhada', .2)], falas=[fala(12, T0)], seed=65); return Cena('k03', d, cam, [a], 'oli_b', (.5, .5, 1.12), borra=9, luz='dia', confete=60)
@plano
def k04():
    T0, d = plan('k04'); g = p(17, 'por') - T0; cam = cam2(d, ((.06, .93, 3.30), (0, .80, 0)), ((-.02, .92, 2.90), (0, .81, 0)))
    a = ator('tico', d, [('rb:m_gestic_thoughtful_01', .5, 8.)], -.35, 0, 14, cam, troca((0, None), (1.2, cab('polly', .35)), (g + .4, None)), caras=[(0, 'pensativo'), (g, 'confuso', .25)], seed=66, livre=False)
    b = ator('polly', d, [('rb:f_gestic_talk_neutral_02', .5, 8.)], .35, 0, -14, cam, troca((0, cab('tico', -.35)), (g, None)), caras=[(0, 'atento'), (g, 'confuso', .25), (d - 1.1, 'sorriso', .3)], seed=67); return Cena('k04', d, cam, [a, b], 'pas', (.5, .5, 1.1), borra=12, luz='dentro')
@plano
def k05():
    T0, d = plan('k05'); g = p(20, 'E') - T0; cam = D.caminho([(0, (.10, .98, 3.0), (0, .86, 0), 23), (g, (.05, .98, 2.75), (0, .87, 0), 23), (d, (-.02, .97, 2.45), (0, .88, 0), 23)])
    a = ator('nino_bispo', d, [('rb:m_gestic_presentation_left_01', .3, 2.9), ('rb:m_gestic_talk_self_assured_02', .4, 6.)], 0, 0, 5, cam, troca((0, np.array([-1.3, .85, 1.3])), (.7, None), (g + .1, np.array([1.3, .85, 1.3])), (g + 1.0, None)), caras=[(0, 'confiante'), (g, 'bravo', .25), (d - 1.3, 'confiante', .3)], falas=[fala(20, T0)], seed=68); return Cena('k05', d, cam, [a], 'nic_c', (.5, .45, 1.12), borra=8, luz='dentro')
@plano
def k06():
    T0, d = plan('k06'); g = p(22, 'sou') - T0; cam = cam2(d, ((-.12, .95, 2.55), (0, .83, 0)), ((-.02, .95, 2.05), (0, .86, 0)))
    a = ator('polly_lua', d, [('rb:f_gestic_talk_excited_01', .3, 6.)], 0, 0, -6, cam, caras=[(0, 'confiante'), (g, 'alegre', .22), (g + .7, 'piscadela', .14)], falas=[fala(22, T0)], seed=69); return Cena('k06', d, cam, [a], 'lua_c', (.66, .50, 1.5), borra=4, luz='lua')
@plano
def k07():
    T0, d = plan('k07'); g = p(27, 'ninguem') - T0; cam = cam2(d, ((.12, .95, 2.60), (0, .83, 0)), ((.03, .95, 2.05), (0, .86, 0)))
    a = ator('polly_lua', d, [('rb:f_gestic_talk_excited_02', .3, 6.5)], 0, 0, 6, cam, troca((0, None), (g - .5, np.array([-1.3, .9, 1.2])), (g + .3, None)), caras=[(0, 'sorriso'), (g - .1, 'surpresa', .2), (g + .7, 'bravo', .22), (d - .7, 'tedio', .3)], falas=[fala(27, T0)], seed=70); return Cena('k07', d, cam, [a], 'lua_b', (.60, .58, 1.45), borra=5, luz='lua')
@plano
def k08():
    T0, d = plan('k08'); g = p(29, 'E') - T0; cam = D.caminho([(0, (-.10, .97, 2.85), (0, .85, 0), 23), (g, (-.05, .97, 2.60), (0, .86, 0), 23), (d, (.02, .97, 2.25), (0, .87, 0), 23)])
    a = ator('papa', d, [('rb:m_gestic_talk_angry_01', .3, 2.4), ('rb:m_gestic_presentation_left_02', .3, 5.)], 0, 0, -5, cam, troca((0, np.array([1.2, .7, 1.3])), (.7, None), (g + .1, np.array([.8, 1.7, 1.2])), (g + 1.1, None)), caras=[(0, 'bravo'), (g, 'confiante', .25), (g + .9, 'bravo', .22), (d - .7, 'confiante', .25)], falas=[fala(29, T0)], seed=71); return Cena('k08', d, cam, [a], 'bicc', (.5, .32, 1.35), borra=7, luz='dentro')
@plano
def k09():
    T0, d = plan('k09'); g = p(34, 'Entao') - T0; cam = D.caminho([(0, (.10, .96, 2.80), (0, .84, 0), 23), (g, (.06, .96, 2.60), (0, .85, 0), 23), (d, (.0, .96, 2.15), (0, .87, 0), 23)])
    a = ator('chefe', d, [('rb:m_gestic_shrug_02', .1, 2.1), ('rb:m_gestic_talk_self_assured_02', .4, 5.)], 0, 0, 5, cam, caras=[(0, 'surpresa'), (g, 'confiante', .25), (d - .9, 'alegre', .25)], falas=[fala(34, T0)], seed=72); return Cena('k09', d, cam, [a], 'esc_o', (.55, .5, 1.15), borra=8, luz='dentro')
@plano
def k10():
    T0, d = plan('k10'); g = p(35, 'pelo') - T0; cam = cam2(d, ((-.05, .93, 3.15), (0, .81, 0)), ((-.02, .93, 2.75), (0, .82, 0)))
    a = ator('tico_folia', d, [('rb:m_gestic_talk_nervous_01', .4, 5.)], -.34, .05, 16, cam, troca((0, cab('chefe', .36)), (g + .6, None), (g + 1.3, cab('chefe', .36))), caras=[(0, 'triste'), (g + .2, dict(base='triste', olho=1.1)) if False else (g + .2, 'surpresa', .25), (d - .7, 'triste', .25)], falas=[fala(35, T0)], seed=73)
    b = ator('chefe', d, [('rb:m_gestic_listen_neutral_02', .6, 6.)], .36, 0, -14, cam, troca((0, cab('tico_folia', -.34)), (1.3, None)), caras=[(0, 'confiante'), (1.2, 'tedio', .3)], seed=74, cruza=0.); return Cena('k10', d, cam, [a, b], 'esc_o', (.45, .5, 1.15), borra=8, luz='dentro')
@plano
def k11():
    T0, d = plan('k11'); g = p(39, 'Nem') - T0; cam = D.caminho([(0, (.12, .95, 2.20), (0, .865, 0), 23), (g, (.08, .95, 2.45), (0, .85, 0), 23), (d, (.0, .95, 2.75), (0, .83, 0), 23)])
    a = ator('tico_folia', d, [('rb:m_gestic_talk_excited_02', .3, 2.8), ('rb:m_gestic_listen_deny_05', .3, 6.)], 0, 0, 5, cam, caras=[(0, 'surpresa'), (g, 'triste', .25), (d - 1.4, 'tedio', .3)], falas=[fala(39, T0)], seed=75); return Cena('k11', d, cam, [a], 'blo_a', (.45, .5, 1.12), borra=9, luz='dia', confete=60)
@plano
def k12():
    T0, d = plan('k12'); g = p(44, 'mandava') - T0; cam = cam2(d, ((.10, .95, 2.55), (0, .83, 0)), ((.0, .95, 2.05), (0, .86, 0)))
    a = ator('polly_lua', d, [('rb:f_gestic_talk_excited_01', 1.2, 7.)], 0, 0, 5, cam, caras=[(0, 'alegre'), (.7, 'confiante', .22), (g, 'alegre', .22), (d - .5, 'piscadela', .14)], falas=[fala(44, T0)], seed=76); return Cena('k12', d, cam, [a], 'ecl_b', (.66, .52, 1.5), borra=3, luz='ocaso')
@plano
def k13():
    T0, d = plan('k13'); g = p(46, 'ou') - T0; cam = cam2(d, ((.0, .93, 3.30), (0, .80, 0)), ((.0, .93, 2.95), (0, .81, 0)))
    a = ator('tico', d, [('rb:m_gestic_talk_neutral_03', .4, 7.)], -.35, 0, 10, cam, troca((0, None), (g, cab('polly', .35)), (g + 1.0, None)), caras=[(0, 'sorriso'), (1.2, 'alegre', .25), (g, 'desconfiado', .25)], seed=77)
    b = ator('polly', d, [('rb:f_gestic_talk_neutral_02', .8, 7.)], .35, 0, -10, cam, troca((0, cab('tico', -.35)), (.8, None)), caras=[(0, 'atento'), (g, 'alegre', .25)], seed=78); return Cena('k13', d, cam, [a, b], 'galo_b', (.5, .45, 1.1), borra=7, luz='dia', confete=60)
@plano
def k14():
    T0, d = plan('k14'); g = p(47, 'ate') - T0; cam = D.caminho([(0, (.08, .93, 3.30), (0, .80, 0), 23), (g, (.03, .92, 3.0), (0, .81, 0), 23), (d, (0., .92, 2.85), (0, .815, 0), 23)])
    a = ator('tico', d, [('rb:m_gestic_talk_neutral_05', .4, 8.)], -.35, 0, 12, cam, troca((0, None), (.6, cab('polly', .35)), (1.4, None)), caras=[(0, 'sorriso'), (g, 'alegre', .25)], seed=79, acena=('right', g - .15, d + 1.))
    b = ator('polly', d, [('rb:f_idle_move_01', 1., 9.)], .35, 0, -12, cam, troca((0, cab('tico', -.35)), (.7, None)), caras=[(0, 'sorriso'), (.9, 'piscadela', .14), (g, 'alegre', .25)], seed=80, acena=('left', g + .05, d + 1.)); return Cena('k14', d, cam, [a, b], 'esc_b', (.5, .4, 1.1), borra=8, luz='noite', confete=70)
if __name__ == '__main__': main(PL)
