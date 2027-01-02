"""Mapa de som de EUA vs IRA (VanHalen): tudo preso nas palavras e nos cortes do filme.
Guerra em andamento: nenhuma sirene e nenhum tiro. Quando a cena mostra a bomba de verdade (teste de 2003), o som e so um grave seco, sem susto.
O filme do teste de 2003 veio sem som (medido: -91 dB). Nao ha o que preservar dele.
A musica cala antes de: "ninguem sabe dizer se ele sobreviveu", o menino de dois anos, a explosao do teste, "Pode ter perdido outro", a pergunta final."""
import os, sys, json; sys.argv = ['x', 'nada']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filme as V, voz_mapa as VM
from filme import p, t0, t1, ABRE, TOTAL, PL, ROT
F = sys.modules[V.fb.PL[0][3].__module__]
N = {n: (a, z) for n, a, z, *_ in PL}; A = lambda n: N[n][0]; Z = lambda n: N[n][1]
vz, _ = VM.vozes(V.fb.NOME, '/home/claude/canal-dark/roteiros/eua-vs-ira.json', t0, dict(tico=-.12, nino=.12, polly=.06, teo=-.06, nara=.06))
for k_, r_ in json.load(open('/home/claude/work/ira/remendo_mapa.json')).items():   # falas refeitas na madrugada de 2/1
    v_ = [v for v in vz if v['cena'] == int(k_)][0]; v_.update(arquivo=r_['arq'], de=r_['de'], ate=r_['ate'], em=round(t0(int(k_)) - (r_['q0'] - r_['de']), 3))
AVISO = []
def w(b, palavra, n=1):
    try: return p(b, palavra, n)
    except Exception as e: AVISO.append((b, palavra, n, repr(e)[:80])); return t0(b)

# ---------------------------------------------------------------- lugares: um por plano, pelo que se ve
NOITE = set('a_noite a_cargueiro c_mojtaba c_resposta c_juntos'.split())
ESPACO = set('a_doze c_golfo e_mossa f_corredor f_ormuz k_vizinhos g_provincias c_alvos g_grupos'.split())
MAR = set('e_1988 f_abril f_31 f_baixo h_navios k_mar e_oleo i_reagan f_resposta'.split())
AR = set('a_solta d_abre d_saida d_explode d_pressao d_teste d_b2 e_b2 m_recado d_bombardeiro d_lento'.split())
DESERTO = set('d_2017 d_alcis d_eglin i_carter d_serve'.split())
RUA = set('c_sirene c_bunker g_casa e_1979 e_golpe f_janeiro f_urnas g_governo j_vidas j_gente j_convoca k_diesel k_frete k_itamaraty l_politica h_75 k_bolsos'.split())
PAPEIS = set('e_cia e_trato f_termos h_sanner h_corrida i_gates'.split())
def lugar_de(n):
    if n in NOITE: return 'noite', -12
    if n in ESPACO: return 'espaco', -4
    if n in MAR: return 'mar', -10
    if n in AR: return 'deserto', -7
    if n in DESERTO: return 'deserto', -5
    if n in RUA: return 'rua', -11
    if n in PAPEIS: return 'biblioteca', -4
    return 'estudio', -3
amb = []
for n, a, z, *_ in PL:
    lu, nv = lugar_de(n)
    if amb and amb[-1]['nome'] == lu and amb[-1]['nivel'] == nv and abs(amb[-1]['ate'] - a) < .05: amb[-1]['ate'] = round(z, 3)
    else: amb.append(dict(nome=lu, de=round(max(0, a), 3), ate=round(z, 3), nivel=nv))
amb.append(dict(nome='espaco', de=round(ABRE[0], 3), ate=round(ABRE[1], 3), nivel=0)); amb.sort(key=lambda a: a['de'])

# ---------------------------------------------------------------- trilha: mais presente que o de costume (pedido do Tiago: impactante e seria)
tr = []
def T(clima, a, z, forca, fecho='segue', marcos=None, **k):
    """marcos: por padrao, todos os cortes de plano de dentro do trecho, com pelo menos 7 s entre um e outro"""
    if marcos is None:
        marcos = []
        for n, x, _z, *_ in PL:
            if a + 4 < x < z - 4 and (not marcos or x - marcos[-1] >= 7): marcos.append(x)
    if z - a > 1.2: tr.append(dict(clima=clima, de=round(a, 3), ate=round(z, 3), forca=forca, marcos=[round(m, 3) for m in marcos], fecho=fecho, **k))
def TT_(clima, de, ate, forca, fecho='seco', **k): T(clima, A(de) + .02, Z(ate) - .3, forca, fecho, **k)
# 1. gancho: alertar. A musica para no corte da bomba caindo
T('tensao', .12, A('a_solta') - .55, [.34, .62], 'seco')
T('suspense', A('a_solta') + .05, Z('a_mae') - .3, [.58, .72], 'seco')
T('misterio', A('a_47'), ABRE[0] - .15, [.34, .60], 'seco')
T('epico', ABRE[0], ABRE[1], .85, 'segue', marcos=(), assina=True)
# 2. promessa
T('tecnico', ABRE[1] + .1, Z('b_partes') - .2, [.32, .50]); TT_('misterio', 'b_aviso', 'b_aviso', [.30, .24], 'nota')
# 3. a noite do ataque: narrar
TT_('tensao', 'c_juntos', 'c_bunker', [.34, .60]); T('suspense', A('c_mojtaba') + .05, w(22, 'Irã', 2) - .47, [.40, .52])
TT_('tensao', 'c_resposta', 'c_golfo', [.38, .62]); T('misterio', A('c_mortos') + .05, w(28, 'morte') - .5, [.24, .30])
T('misterio', A('c_dias') + .05, Z('c_dias') - .3, [.30, .50], 'seco')
# 4. a bomba: explicar
T('suspense', A('d_abre') + .05, Z('d_apelido') - .3, [.48, .60], 'seco'); TT_('tecnico', 'd_tamanho', 'd_forca', [.34, .52], 'nota')
TT_('misterio', 'd_hiro', 'd_fraca', [.34, .48], 'nota'); TT_('tecnico', 'd_bombardeiro', 'd_saida', [.34, .58], 'segue')
T('suspense', A('d_explode') + .05, Z('d_explode') - .30, [.50, .62], 'seco'); T('tensao', A('d_pressao') + 1.05, Z('d_exagero') - .3, [.56, .46], 'nota')
TT_('misterio', 'd_alcis', 'd_medida', [.32, .46], 'nota'); TT_('epoca', 'd_eglin', 'd_fabrica', [.32, .50]); TT_('suspense', 'd_assustar', 'd_2017', [.36, .60])
TT_('tensao', 'd_agora', 'd_agora', [.34, .52]); TT_('tecnico', 'd_monte', 'd_porque', [.34, .54]); TT_('misterio', 'd_psico', 'd_duvida', [.32, .46], 'nota'); TT_('suspense', 'd_lento', 'd_lento', [.36, .58])
# 5. os 73 anos: lembrar
TT_('epoca', 'e_volta', 'e_oleo', [.34, .50]); TT_('misterio', 'e_golpe', 'e_xa', [.34, .54], 'nota'); TT_('epoca', 'e_cal53', 'e_cal79', [.36, .62])
TT_('tensao', 'e_1983', 'e_1988', [.32, .48]); TT_('emocao', 'e_603', 'e_mortos', [.30, .44], 'nota'); TT_('suspense', 'e_medo', 'e_uranio', [.38, .50])
TT_('tecnico', 'e_2015', 'e_trato', [.32, .46], 'nota'); TT_('suspense', 'e_2018', 'e_60', [.36, .60]); TT_('tensao', 'e_2020', 'e_aniq', [.38, .64])
# 6. 2026: contar
T('misterio', A('f_janeiro') + .05, Z('f_contas') - .3, [.26, .38], 'nota'); TT_('tensao', 'f_28fev', 'f_ormuz', [.38, .62]); TT_('tecnico', 'f_corredor', 'f_120', [.34, .54])
TT_('curioso', 'f_abril', 'f_termos', [.32, .44]); TT_('suspense', 'f_lados', 'f_baixo', [.34, .54]); TT_('tecnico', 'f_urnas', 'f_urnas', [.32, .44], 'nota'); TT_('tensao', 'f_oito', 'f_31', [.38, .66])
# 7. Israel: cruzar
TT_('misterio', 'g_terceiro', 'g_rompe', [.34, .48]); TT_('suspense', 'g_grupos', 'g_arsenal', [.34, .54]); TT_('tensao', 'g_2023', 'g_exec', [.32, .58]); TT_('misterio', 'g_fechou', 'g_divisao', [.34, .50])
TT_('emocao', 'g_casa', 'g_provincias', [.30, .44], 'nota'); TT_('tecnico', 'g_governo', 'g_longa', [.32, .48]); TT_('suspense', 'g_puxa', 'g_kent', [.34, .54]); TT_('misterio', 'g_fato', 'g_fato', [.34, .44], 'nota')
# 8. os motivos: carimbar
TT_('tecnico', 'h_mesa', 'h_soldados', [.34, .46]); TT_('suspense', 'h_cole', 'h_semanas', [.34, .50]); TT_('misterio', 'h_corrida', 'h_corrida', [.32, .46], 'nota'); TT_('suspense', 'h_75', 'h_plano', [.34, .52])
TT_('misterio', 'h_fentanil', 'h_resto', [.34, .48], 'nota'); TT_('tensao', 'h_leituras', 'h_critica', [.32, .56]); TT_('misterio', 'h_naMesa', 'h_naMesa', [.34, .42], 'nota')
# 9. os outros presidentes: comparar
TT_('epoca', 'i_antes', 'i_bush', [.34, .50]); TT_('tecnico', 'i_obama', 'i_trump', [.32, .52]); TT_('suspense', 'i_medos', 'i_gates', [.38, .60]); TT_('misterio', 'i_escudos', 'i_defesa', [.32, .48]); TT_('tensao', 'i_resultado', 'i_resultado', [.34, .56])
# 10. o Ira: pesar
T('emocao', A('j_vidas') + .05, Z('j_vidas') - .3, [.28, .40], 'nota'); TT_('misterio', 'j_economia', 'j_economia', [.32, .46]); T('suspense', A('j_poder') + .05, w(228, 'Pode', 2) - .45, [.34, .44]); TT_('emocao', 'j_gente', 'j_convoca', [.30, .44], 'nota')
# 11. o mundo e o Brasil: medir
TT_('misterio', 'k_vizinhos', 'k_mar', [.30, .44], 'nota'); TT_('tensao', 'k_eua', 'k_barril', [.34, .56]); TT_('tecnico', 'k_tem', 'k_bolsos', [.32, .50]); TT_('misterio', 'k_itamaraty', 'k_itamaraty', [.30, .40], 'nota')
# 12. as tres portas e o fecho
TT_('suspense', 'l_portas', 'l_escalada', [.38, .60]); TT_('tecnico', 'l_politica', 'l_mesa', [.34, .52]); TT_('misterio', 'l_qual', 'm_dois', [.36, .46], 'nota'); TT_('epoca', 'm_linha', 'm_linha', [.36, .54])
T('suspense', A('m_recado') + 1.0, Z('m_recado') - .3, [.52, .60], 'seco'); T('misterio', A('m_pergunta') + .05, w(266, 'recado') - .5, [.32, .30], 'seco')
T('misterio', A('m_fim') + .05, TOTAL - 5.0, [.38, .52]); T('misterio', TOTAL - 4.9, TOTAL - .1, .7, 'segue', marcos=(), assina='fim')

# ---------------------------------------------------------------- efeitos: os planos contam a hora de cada coisa que entra
EV = []; atual = ['', 0.]
def grava(nome, tipo, i_t=None, kw='t0', padrao=0.):
    orig = getattr(F, nome)
    def wrap(*a, **k):
        t = k.get(kw, a[i_t] if i_t is not None and len(a) > i_t else padrao)
        if isinstance(t, (int, float)) and 0 <= t < 60: EV.append((atual[1] + t, tipo, atual[0]))
        return orig(*a, **k)
    setattr(F, nome, wrap)
def grava_se(nome, tipo, i_t):
    if hasattr(F, nome): grava(nome, tipo, i_t)
for nome, tipo, i_t in (('FI', 'ficha', 3), ('FO', 'folha', 3), ('CT', 'cita', 4), ('CB', 'carimbo', 3), ('TI', 'titulo', 3), ('Num', 'numero', 3), ('dia', 'dia', 5), ('IC', 'icone', 3),
                        ('AcendePais', 'acende', 2), ('Rota', 'rota', 3), ('LT', 'titulo', 3), ('DT', 'selo', 2)): grava_se(nome, tipo, i_t)
grava('Pin', 'pino', 5, padrao=.3); grava('SO', 'foto', 3, kw='t0_'); grava('PR', 'foto0', None)
def lista(nome, tipo, pega):
    orig = getattr(F, nome)
    def wrap(*a, **k):
        for t in pega(a, k):
            if isinstance(t, (int, float)) and 0 <= t < 60: EV.append((atual[1] + t, tipo, atual[0]))
        return orig(*a, **k)
    setattr(F, nome, wrap)
lista('barras', 'barra', lambda a, k: [x[0] for x in a[0]])
lista('dois_lados', 'lado', lambda a, k: [x[0] for x in list(a[0]) + list(a[1]) if str(x[1]).startswith('!')])
lista('linha', 'marco', lambda a, k: [x[3] for x in (a[0] if a else k.get('eventos', ()))])
lista('faixa_txt', 'titulo', lambda a, k: list(k.get('quando') or ()))
TIPO = F.TIPO
for n, a, z, f, *_ in PL:
    if TIPO.get(n) == '3d': continue
    atual[:] = [n, a]; f(V.fb.Q(a, z))
    if n in ESPACO and TIPO.get(n) == 'real': EV.append((a + .75, 'mapa', n))
    elif TIPO.get(n) == 'real': EV.append((a + .12, 'corte', n))
EV.sort()
# cada tipo tem a sua familia de sons; o mesmo som nao passa de 4 vezes por minuto (botao, tecla e mouse podem), e dois efeitos nao se atropelam
FAM = dict(selo=(('mouse', -5), ('botao', -6)), folha=(('papel', 1), ('pagina', 0)), foto=(('papel', -2), ('pagina', -1)), foto0=(('papel', -3), ('pagina', -2)), cita=(('pagina', -1), ('papel', -2)),
           carimbo=(('baque-mesa', -3), ('trava', -2), ('baque', -4)), ficha=(('botao', -2), ('tecla', -1), ('estalo-dedo', -2), ('mouse', -2)), titulo=(('baque', -6), ('baque-grao', -6), ('papel', -4), ('revela', -8)),
           numero=(('tecla', -1), ('baque-grao', -3)), dia=(('pagina', 0), ('papel', -2)), icone=(('estalo-dedo', -2), ('botao', -2), ('mouse', -2)), pino=(('botao', -3),), acende=(('ar-sobe', -4), ('ar-fino', -4)),
           rota=(('ar-passa', 2),), barra=(('ar-sobe', -4), ('baque-grao', -3)), lado=(('baque-mesa', -3), ('baque', -4)), marco=(('botao', -2), ('tecla', -2)), mapa=(('ar-sobe', -3), ('ar-passa', -4)),
           corte=(('ar-fino', -3),))
ATRASO = dict(selo=.06, folha=.10, foto=.10, foto0=.30, cita=.12, carimbo=.08, ficha=.12, titulo=.05, numero=.05, dia=.06, icone=.06, pino=.10, acende=.10, rota=.20, barra=.10, lado=.10, marco=.08, mapa=0., corte=0.)
PESO = dict(selo=1, carimbo=9, lado=8, dia=7, folha=6, cita=6, numero=6, titulo=5, foto=5, foto0=4, ficha=4, mapa=4, icone=3, barra=3, acende=3, rota=3, marco=2, pino=2, corte=1)
LIVRES = {'botao', 'tecla', 'mouse'}; DUR = {'papel': 1.2, 'pagina': 1.3, 'relogio': 3.4, 'cascalho': 1.4, 'estatica': 1.6}
ef = []; usados = {}; rod = {}
def E(nome, t, nivel=0, lado=0, **k):
    if nome in DUR: k.setdefault('dur', DUR[nome])
    ef.append(dict(nome=nome, t=round(t, 3), nivel=nivel, lado=lado, cena=False, **k)); usados.setdefault(nome, []).append(t)
# a mao: o que o plano nao conta sozinho. Os baques da bomba caem no quadro da explosao (12,8 s do filme de 2003)
import f_i
_boom = lambda plano, chave, vel: A(plano) + (12.8 - f_i.VT[chave]) / vel
MAO = [('grave-cai', _boom('d_pressao', 'estouro', 1.), 2, 0, {}), ('grave-cai', _boom('m_recado', 'fim', .8), 0, 0, {}), ('ar-passa', A('a_cargueiro') + w(2, 'rampa') - A('a_cargueiro') + .1, 2, 0, {}), ('grave-cai', A('a_solta') + 3.32, 1, 0, {}), ('grave-cai', w(265, 'recado') - 1.08, 0, 0, {}), ('grave-cai', w(62, 'bomba') - .08, -2, 0, {}), ('ar-passa', A('d_saida') + .5, 0, .2, {}),
       ('relogio', A('a_47') + .3, 2, .2, {}), ('relogio', w(207, 'dez') - .3, 2, 0, dict(dur=2.4))]
for nome, t, nv, ld, k in MAO: E(nome, t, nv, ld, **k)
def antes(b, palavra, n=1, f=.5): x = w(b, palavra, n); return (x - f, x - .06)
CALA = [(A('a_solta') - .5, A('a_solta') + .02), (w(22, 'Irã', 2) - .42, t1(22) + .2), (w(28, 'morte') - .45, w(28, 'São') - .1), (A('d_pressao') + .2, _boom('d_pressao', 'estouro', 1.) - .03),
        antes(28, 'Vão'), antes(38, 'mil'), antes(52, 'não'), antes(79, 'sessenta'), antes(109, 'trinta'), antes(122, 'Durou'), antes(156, 'gente'), antes(220, 'pergunta'), (w(228, 'Pode', 2) - .4, w(228, 'E') - .1),
        antes(236, 'Gente'), antes(260, 'Quem'), antes(263, 'agressão'), (w(266, 'recado') - .45, t1(266) + .25)]
ocupado = sorted(e['t'] for e in ef)
cand = sorted(((t + ATRASO[tp], tp, n) for t, tp, n in EV), key=lambda x: (-PESO[x[1]], x[0]))
aceitos = []
for t, tp, n in cand:       # primeiro os que mais importam; um efeito a cada 0,42 s no maximo
    if any(abs(t - u) < (.80 if PESO[tp] >= 6 else 2.6 if PESO[tp] >= 5 else 2.2 if PESO[tp] >= 3 else 3.2) for u in ocupado): continue
    if any(a - .1 <= t <= z + .1 for a, z in CALA): continue
    aceitos.append((t, tp, n)); ocupado.append(t)
for t, tp, n in sorted(aceitos):
    fam = FAM[tp]; i0 = rod.get(tp, 0); escolha = None
    for j in range(len(fam)):
        nome, nv = fam[(i0 + j) % len(fam)]
        if nome in LIVRES or sum(1 for u in usados.get(nome, ()) if t - 60 < u < t + 60) < 3: escolha = (nome, nv); rod[tp] = (i0 + j + 1) % len(fam) if tp in ('ficha', 'icone', 'marco', 'titulo') else i0; break
    if not escolha: continue
    lado = {'ficha': (-.3, 0, .3), 'icone': (-.3, .3), 'lado': (-.3, .3)}.get(tp, (0,)); k_ = len(usados.get(escolha[0], ()))
    E(escolha[0], t, escolha[1], lado[k_ % len(lado)], **({'var': 1 + k_ % 3} if escolha[0] == 'papel' else {}))
ef = sorted(ef, key=lambda e: e['t'])

# ---------------------------------------------------------------- silencios: o folego antes do que pesa
print('cala', [(round(a, 2), round(z, 2)) for a, z in sorted(CALA)])
sil = [dict(de=round(a, 3), ate=round(z, 3)) for a, z in sorted(CALA)]
m = dict(video='eua-vs-ira', canal='dark', duracao=round(TOTAL, 3), semente=47, vozes=vz, ambientes=amb, trilha=tr, efeitos=ef, silencios=sil, fim=.7)
json.dump(m, open('/home/claude/canal-dark/som/eua-vs-ira.json', 'w'), ensure_ascii=False, indent=1)
print(len(vz), 'falas', len(amb), 'lugares', len(tr), 'musicas', len(ef), 'efeitos (de', len(EV), 'entradas na tela)', len(sil), 'silencios')
print('buracos', [(round(a['ate'], 2), round(b['de'], 2)) for a, b in zip(amb, amb[1:]) if b['de'] - a['ate'] > .06])
print('lugares em cima um do outro', [(a['nome'], round(a['ate'], 2), b['nome'], round(b['de'], 2)) for a, b in zip(amb, amb[1:]) if b['de'] < a['ate'] - .06])
print('musicas em cima uma da outra', [(x['clima'], round(x['ate'], 2), y['clima'], round(y['de'], 2)) for x, y in zip(tr, tr[1:]) if y['de'] < x['ate'] - .01])
print('sem musica (mais de 4 s)', [(round(x['ate'], 1), round(y['de'], 1)) for x, y in zip(tr, tr[1:]) if y['de'] - x['ate'] > 4])
por = {}
for e in ef: por.setdefault(e['nome'], []).append(e['t'])
print('repetidos (mais de 4 em 60 s)', [(n, round(t, 1), sum(1 for u in T_ if t <= u < t + 60)) for n, T_ in por.items() if n not in LIVRES | {'relogio', 'caneta-risco'} for t in T_ if sum(1 for u in T_ if t <= u < t + 60) > 4][:12])
print('efeitos por tipo', sorted(((len(v), k) for k, v in por.items()), reverse=True))
print('por minuto', [sum(1 for e in ef if 60 * i <= e['t'] < 60 * i + 60) for i in range(int(TOTAL // 60) + 1)])
print('palavras nao achadas', AVISO)
