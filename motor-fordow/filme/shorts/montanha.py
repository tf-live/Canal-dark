"""Short da usina de Fordow (2/1/2027): a montanha por dentro, com a maquete 3D em pe. O que nao tem planta nem foto leva a etiqueta ESTIMATIVA.
Video de verdade (Forca Aerea dos EUA) so no lancamento das bombas, com o nome do que e."""
from ira_v import *
S = Short('montanha'); L = S.L; p, t0, t1, TOT = L.p, L.t0, L.t1, L.dur
_f = open(os.path.dirname(os.path.abspath(__file__)) + '/../f_f.py', encoding='utf-8').read(); exec(_f[_f.index('class Maq:'):_f.index('# ---------------------------------------------------------------- satelite')].replace("Video(f, 0., q.dur)", "B.Video(f, 0., q.dur)"), globals())   # mesmas pecas do filme grande
MQ = SD + '/maquete_pe'; C3 = {}; LAR = '#ff9a4a'
def P3(a, z, cena, **m):
    """plano com a maquete em pe; guarda duracao e marcas para o motor 3D"""
    def d(f):
        a_, z_ = qd(a) / FPS, qd(z) / FPS; C3[cena] = dict(dur=round(z_ - a_, 5), **{k: round(v - a_, 3) for k, v in m.items()})
        def g(q): mq = Maq(cena, q); return mq, f(q, mq)
        g.__name__ = f.__name__; S.plano(a, z)(g); return f
    return d
c = [0.] + [L.corte(t0(k)) for k in range(1, 10)]; alvo = L.corte(p(4, 'O')); _q = p(5, 'quatro') - .05
EST = lambda y=170: LV('ESTIMATIVA', y, .25, tam=46, co=AMB)
@P3(0, c[1], 'voo')
def abre(q, m): return J(SELO(170), TV('O QUE TEM EMBAIXO\nDESTA MONTANHA?', 400, -1., tam=118), LV('IRÃ, A UNS 30 km DE QOM', 1120, q.t(0, 'no') - .1, tam=52))
@P3(c[1], c[2], 'raiox', rx=c[1] + .15, planta=p(1, 'usina') - .1, estima=c[2] + 9)
def dentro(q, m):
    a = q.t(1, 'Fôrdou') - .15; return J(TV('FORDOW', 402, a, tam=230), LV('USINA NUCLEAR', 190, q.t(1, 'usina') - .1, tam=58), Rot(lambda t: m.a('salao', t), 'SALÃO', 30, 300, q.t(1, 'salão') - .1, sub='250 metros', tam=56, ts=.7))
@P3(c[2], c[3], 'salao')
def maquinas(q, m): return J(EST(), LV('JUN 2025', 286, q.t(2, 'junho') - .15, tam=72), TV('QUASE 3 MIL\nMÁQUINAS', 570, q.t(2, 'quase') - .15, tam=170), LV('DE ENRIQUECER URÂNIO', 1110, q.t(2, 'enriquecer') - .15, tam=56))
@P3(c[3], c[4], 'corte', abre=c[3] + .05, entra=c[4] + 9)
def rocha(q, m): return J(EST(), Cota(lambda t: m.a('crista', t), lambda t: m.a('teto', t), 'UNS 80 METROS', max(1.1, q.t(3, 'oitenta') - .2), dx=-40, dy=-10, sub='de rocha', tam=62), TV('BOMBA COMUM\nNÃO CHEGA', 400, q.t(3, 'Bomba') - .1, tam=140, co=AMB))
@S.plano(c[4], alvo)
def bombas(q):
    a = q.t(4, 'doze') - .2; b = q.t(4, 'catorze') - .25
    return Pas((0, VF('v_b2hammer', 4.0, q, 1., z=1.75, yc=720)), (a, VF('v_mop', .2, q, .9, z=1.75, yc=720))), J(LV('JUN 2025', 190, .05, a - .05, sub='os B-2 da missão, antes de decolar', tam=60), LV('ARQUIVO', 190, a + .05, sub='a GBU-57, em teste nos EUA', tam=60), TV('OS EUA JOGARAM', 1080, q.t(4, 'Estados') - .1, a - .05, tam=100), TV('12 BOMBAS', 1040, a, b - .05, tam=190, co=AMB), TV('QUASE 14 TONELADAS\nCADA UMA', 1060, b, tam=100))
@P3(alvo, c[5], 'ventila', acende=p(4, 'poços') - .15)
def pocos(q, m): return J(EST(), TV('O ALVO', 330, q.t(4, 'alvo') - .1, tam=170), LV('POÇOS DE VENTILAÇÃO', 1080, q.t(4, 'poços') - .1, tam=62, co=LAR))
@P3(c[5], c[6], 'poco', tampa=c[5] + .6, b1=p(5, 'arrancou') - .05, desce=p(5, 'concreto') + .5, b2=_q, b3=_q + .6, b4=_q + 1.2, b5=_q + 1.8)
def buraco(q, m):
    a, b = q.t(5, 'primeira') - .15, q.t(5, 'outras') - .1
    return J(EST(104), LV('SEGUNDO O PENTÁGONO', 186, .15, tam=50, co=GOV), TV('1ª: ARRANCA\nA TAMPA', 376, a, b - .05, tam=112), TV('MAIS 4:\nBURACO\nABAIXO', 640, b, tam=120, co=AMB, x=680, wmax=480), LV('E UMA DE RESERVA', 1010, _q - q.a + 1.55, tam=46, co=CIN, x=680))
@S.plano(c[6], c[7])
def inspetor(q): return FF('f_insp1', q, (.5, .5, 1.04), (.5, .5, 1.22), y0=330, y1=1230), J(LV('ARQUIVO', 190, .05, sub='treino de inspetores da ONU, 2017', tam=60, co=CIN), TV('NENHUM INSPETOR\nENTROU LÁ DEPOIS', 1060, q.t(6, 'nenhum') - .1, tam=110))
@P3(c[7], c[8], 'noite')
def denovo(q, m): return J(EST(), LV('2 JAN 2027', 290, .1, tam=86), LV('ESTADOS UNIDOS E ISRAEL', 424, q.t(7, 'Estados') - .1, tam=56, co=GOV), TV('ATACADA\nDE NOVO', 694, q.t(7, 'atacaram') - .1, tam=180, co=AMB), LV('SEGUNDO O PRÓPRIO IRÃ', 1110, q.t(7, 'segundo') - .1, tam=56, co=IRA_))
@P3(c[8], c[9], 'interroga')
def sobrou(q, m): return J(EST(), TV('O QUE SOBROU?', 360, .05, tam=170), TV('NINGUÉM DE FORA SABE', 1070, q.t(8, 'Ninguém') - .1, tam=92, co=AMB))
@P3(c[9], TOT, 'tunel')
def fim(q, m): return J(SELO(170), EST(290), TV('ENTRE NELA,\nEM 3D', 564, q.t(9, 'entra') - .1, tam=180), LV('O QUE É ESTIMATIVA, A GENTE AVISA', 1100, q.t(9, 'avisa') - .1, tam=50))
if __name__ == '__main__':
    if sys.argv[1] == 'marcas':
        S.confere(); M_ = '/home/claude/canal-dark/motor-fordow/maquete/'; json.dump(C3, open(M_ + 'dados/marcas_pe.json', 'w')); PS = dict(poco=1.45, corte=1.2); json.dump({'fps': 30, 'maquinas': 19, 'pedaco': 80, 'cenas': [{'cena': 's_' + k, 'dur': v['dur'], 'peso': PS.get(k, 1.)} for k, v in C3.items()]}, open(M_ + 'pedido_pe.json', 'w')); print(C3); print(sum(v['dur'] for v in C3.values()), 's')
    else: roda(S)
