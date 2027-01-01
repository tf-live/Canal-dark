"""Mapa de som do Projeto Meridian (VanHalen): tudo preso nas palavras e nos cortes do filme.
Um verbo por parte: alertar (gancho), prometer, situar (Quantico), explicar (o estudo), apresentar (os tres), medir (as cinco areas),
virar (quem esta na sala), pesar (o conflito), julgar (a Justica), contar os dias (o acordo), travar (o comando), abrir (o mundo),
trazer pra casa (o Brasil), lembrar (1953 e 1961) e fechar.
Tema serio: nenhum som de tiro, de explosao ou de sirene. A musica para em "E crime." e em "Oito dias.".
Os efeitos saem dos proprios planos: cada papel, ficha, carimbo e numero que entra na tela avisa a hora em que entra, e o som cai nela."""
import os, sys, json; sys.argv = ['x', 'nada']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filme as V, voz_mapa as VM
from filme import p, t0, t1, ABRE, TOTAL, PL, ROT
F = sys.modules[V.fb.PL[0][3].__module__]
N = {n: (a, z) for n, a, z, *_ in PL}; A = lambda n: N[n][0]; Z = lambda n: N[n][1]
vz, _ = VM.vozes(V.fb.NOME, ROT, t0, dict(tico=-.12, nino=.12, polly=.06, teo=-.06, nara=.06))
# Emendas medidas no som (exame de 01/01/2027): nestas falas o corte de entrada caia depois do comeco do som (a vogal, o sopro ou o "s" ficava
# no fim do recorte anterior, solto, e a frase entrava sem a primeira letra). O corte volta para o silencio anterior e a fala anda junto.
CORTE = {9: 39.64, 17: 71.48, 19: 82.86, 20: 84.62, 21: 89.19, 314: 69.58}
for i_, v_ in enumerate(vz):
    if v_['cena'] in CORTE:
        n_ = CORTE[v_['cena']]; d_ = v_['de'] - n_; assert 0 < d_ < .3, (v_, n_); v_['em'] = round(v_['em'] - d_, 3); v_['de'] = n_
        a_ = vz[i_ - 1]; assert a_['arquivo'] == v_['arquivo'] and a_['cena'] == v_['cena'] - 1, (a_, v_); a_['ate'] = min(a_['ate'], n_)
        assert a_['em'] + a_['ate'] - a_['de'] < v_['em'] - .12, ('emenda sem ar', v_['cena'], a_['em'] + a_['ate'] - a_['de'], v_['em'])
AVISO = []
def w(b, palavra, n=1):
    try: return p(b, palavra, n)
    except Exception as e: AVISO.append((b, palavra, n, repr(e)[:80])); return t0(b)

# ---------------------------------------------------------------- lugares: um por plano, pelo que se ve
ESPACO = set('''a_mapa c_base c_segundo g_ohio g_estaleiro k_ucrania w_mundo w_genebra x_tres x_ceu x_chao x_mina x_reserva x_encosta y_urss y_diad
a_expres k_cislunar k_forca k_sats k_china k_artemis k_pisar k_ficcao e_tamanho k_espinha k_sputnik'''.split())
PLATEIA = set('a_plateia a_minuto a_musk c_plateia d_chefe e_tres g_luckey h_terceiro n_serviu'.split())       # a plateia de Quantico, em desenho
RUA = set('''c_longe c_sozinho d_senado d_mitre k_estudar k_congresso k_revisao k_2019 k_grok l_justica n_depende o_acao o_decisao s_lei w_onu w_guterres x_lei y_porao z_fim
a_detalhe b_naovai c_hegseth d_aviso d_michael h_gingrich h_camara h_diz n_vies s_critica'''.split())
MAR = set('k_teste g_sub g_trump g_29'.split())
PAPEIS = set('h_capitulo k_tratado k_arpanet y_aviso y_cim y_trecho o_lei72 k_regra'.split())
SALA = set()
def lugar_de(n):
    if n in ESPACO: return 'espaco', -4
    if n in PLATEIA: return 'plateia', -11
    if n in RUA: return 'rua', -10
    if n in MAR: return 'mar', -10
    if n in PAPEIS: return 'biblioteca', -4
    if n in SALA: return 'sala', -5
    return 'estudio', -3
amb = []
for n, a, z, *_ in PL:
    lu, nv = lugar_de(n)
    if amb and amb[-1]['nome'] == lu and amb[-1]['nivel'] == nv and abs(amb[-1]['ate'] - a) < .05: amb[-1]['ate'] = round(z, 3)
    else: amb.append(dict(nome=lu, de=round(max(0, a), 3), ate=round(z, 3), nivel=nv))
amb.append(dict(nome='espaco', de=round(ABRE[0], 3), ate=round(ABRE[1], 3), nivel=0)); amb.sort(key=lambda a: a['de'])

# ---------------------------------------------------------------- trilha
tr = []
def T(clima, a, z, forca, marcos=(), fecho='segue', **k):
    if z - a > 1.2: tr.append(dict(clima=clima, de=round(a, 3), ate=round(z, 3), forca=forca, marcos=[round(m, 3) for m in marcos if a + .8 < m < z - .8], fecho=fecho, **k))
M = lambda *ns: [A(n) for n in ns]
CRIME = (w(182, 'É') - .55, t1(182) + .30); OITO = (w(243, 'Oito') - .55, t1(243) + .35)
# 1. gancho: alertar
T('suspense', .15, Z('a_expres') - .3, [.26, .44], M('a_minuto', 'a_musk', 'a_inventor', 'a_expres'), 'seco')
T('misterio', A('a_missao'), ABRE[0] - .15, [.30, .50], M('a_dominios', 'a_detalhe', 'a_vendem'), 'seco')
T('epico', ABRE[0], ABRE[1], .8, (), 'segue', assina=True)
# 2. promessa
T('curioso', ABRE[1] + .1, Z('b_naovai') - .3, [.30, .44], M('b_post', 'b_perguntas', 'b_aviso', 'b_guarda', 't00'), 'nota')
# 3. Quantico: situar
T('tensao', A('c_base'), Z('c_corte') - .3, [.24, .44], M('c_hegseth', 'c_camiseta', 'c_discurso', 'c_comando', 'c_outros'), 'seco')
T('misterio', A('c_segundo'), Z('c_segunda') - .3, [.28, .46], M('c_longe', 'c_mesmas', 'c_prazo', 'c_sala'), 'nota')
# 4. o estudo: explicar
T('tecnico', A('d_naoe'), Z('t01') - .25, [.28, .46], M('d_duas', 'd_chefe', 'd_senado', 'd_mitre'))
T('curioso', A('d_codir'), Z('d_21') - .3, [.28, .46], M('d_forcas', 'd_chamada', 'd_21'), 'nota')
# 5. Musk
T('suspense', A('e_tres'), Z('e_pazes') - .3, [.28, .50], M('e_doge', 'e_130', 'e_saiu', 'e_briga', 'e_pazes'), 'seco')
T('tecnico', A('e_tamanho'), Z('e_criticos') - .3, [.30, .52], M('e_xai', 'e_8bi', 'e_tem', 'e_domo', 'e_criticos'), 'nota')
# 6. Luckey
T('curioso', A('g_luckey'), Z('g_fabrica') - .3, [.30, .46], M('g_oculus', 'g_anduril', 'g_fabrica'))
T('tecnico', A('g_fury'), Z('g_61') - .3, [.28, .48], M('g_sub', 'g_programa', 'g_ohio', 'g_61'), 'seco')
T('curioso', A('g_figurino'), Z('g_29') - .3, [.30, .46], M('g_trump', 'g_estaleiro', 'g_29'), 'nota')
# 7. Gingrich
T('epoca', A('h_terceiro'), Z('h_capitulo') - .3, [.28, .46], M('h_gingrich', 'h_camara', 'h_lua', 'h_perdeu', 'h_capitulo'))
T('misterio', A('h_ota'), Z('h_registro') - .3, [.28, .46], M('h_31', 'h_diz', 'h_importa', 'h_registro'), 'nota')
# 8. as cinco areas: medir
T('suspense', A('k_estudar'), Z('k_10mi') - .3, [.28, .52], M('k_cinco', 'k_terrenos', 'k_ficcao', 'k_ucrania', 'k_96', 'k_10mi'), 'seco')
T('tecnico', A('k_congresso'), Z('t03') - .25, [.28, .46], M('k_regra', 'k_define', 'k_niveis', 'k_critica'))
T('misterio', A('k_revisao'), Z('k_2019') - .3, [.28, .44], M('k_2019'), 'seco')
T('curioso', A('k_laser'), Z('k_caro') - .3, [.28, .48], M('t04', 'k_conta', 'k_teste', 'k_fraco', 'k_caro'), 'nota')
T('espaco', A('k_cislunar'), Z('k_pisar') - .3, [.28, .50], M('k_forca', 'k_china', 'k_artemis', 'k_tratado', 'k_pisar'), 'seco')
T('tecnico', A('k_ia'), Z('k_cinco_emp') - .3, [.28, .48], M('k_grok', 'k_humanoide', 'k_cinco_emp'))
T('epoca', A('k_argumento'), Z('k_arpanet') - .3, [.30, .50], M('k_espinha', 'k_nem', 'k_sputnik', 'k_arpanet'), 'nota')
# 9. a virada
T('misterio', A('l_ateaqui'), Z('l_justica') - .3, [.30, .54], M('l_sala', 'l_vende', 'l_justica'), 'seco')
# 10. o conflito: pesar. A musica para em "E crime."
T('suspense', A('n_21'), Z('t05') - .25, [.28, .52], M('n_conta', 'n_dois', 'n_lista', 'n_contratos', 'n_interesse', 'n_serviu'), 'seco')
T('tecnico', A('n_depende'), CRIME[0] - .1, [.22, .32], (), 'seco')
T('misterio', CRIME[1] + .1, Z('n_bush') - .3, [.26, .46], M('n_qual', 'n_painter', 'n_bush'), 'seco')
T('tecnico', A('n_enorme'), Z('n_menos') - .3, [.28, .46], M('n_exemplo', 'n_outro', 'n_menos'))
T('misterio', A('n_protecoes'), Z('n_vies') - .3, [.28, .46], M('n_mitre_diz', 'n_vies'), 'nota')
# 11. a Justica: julgar
T('suspense', A('o_naoconv'), Z('o_nada') - .3, [.28, .50], M('o_acao', 'o_lei72', 'o_precisa', 'o_nada'), 'seco')
T('tecnico', A('o_general'), Z('o_registro') - .3, [.28, .46], M('o_conselho', 'o_pedido', 'o_registro'))
T('tensao', A('o_decisao'), Z('t06') - .25, [.26, .48], M('o_juiza', 'o_opacas', 'o_governo'), 'seco')
T('epoca', A('o_2018'), Z('o_no') - .3, [.28, .46], M('o_2020', 'o_no'), 'nota')
# 12. os oito dias: contar. A musica para em "Oito dias."
T('misterio', A('r_papel'), Z('r_maior') - .3, [.23, .37], M('r_achou', 'r_sem', 'r_90', 'r_valor', 'r_maior'), 'seco')
T('suspense', A('r_calend'), OITO[0] - .1, [.34, .62], (), 'seco')
T('misterio', OITO[1] + .1, Z('r_spacex') - .3, [.24, .42], M('r_site', 'r_pentagono', 'r_spacex'), 'seco')
T('tecnico', A('r_entregar'), Z('r_google') - .3, [.28, .46], M('r_prof', 'r_vagas', 'r_google'))
T('suspense', A('r_auditoria'), Z('r_michael') - .3, [.28, .50], M('r_michael'), 'nota')
# 13. o comando: travar
T('tensao', A('s_travou'), Z('s_ira') - .3, [.26, .48], M('s_prazo', 's_dinheiro', 's_lei', 's_quatro', 's_ira'), 'seco')
T('curioso', A('s_novo'), Z('s_analistas') - .3, [.28, .46], M('s_memo', 's_critica', 's_analistas'), 'nota')
# 14. o mundo
T('misterio', A('w_mundo'), Z('w_instituto') - .3, [.28, .46], M('w_instituto'), 'seco')
T('emocao', A('w_onu'), Z('w_cruz') - .3, [.28, .44], M('w_prazo', 'w_genebra', 'w_2028', 'w_cruz'), 'nota')
# 15. o Brasil: trazer pra casa
T('curioso', A('x_tres'), Z('x_eua') - .3, [.28, .46], M('x_onu', 'x_seis', 'x_humano', 'x_eua'))
T('tecnico', A('x_ceu'), Z('x_fato') - .3, [.28, .48], M('x_starlink', 'x_mercado', 'x_ouseja', 'x_fato'), 'seco')
T('suspense', A('x_chao'), Z('x_750') - .3, [.28, .50], M('x_hegseth', 'x_ima', 'x_mina', 'x_controle', 'x_negocio', 'x_dfc', 'x_comprador', 'x_750'), 'seco')
T('emocao', A('x_reserva'), Z('x_encosta') - .3, [.30, .50], M('x_lei', 'x_encosta'), 'nota')
# 16. o final: lembrar
T('epoca', A('y_promessa'), Z('y_diretriz') - .3, [.28, .50], M('y_1953', 'y_ike', 'y_urss', 'y_porao', 'y_caminho', 'y_nome', 'y_diretriz'), 'nota')
T('misterio', A('y_nao2026'), Z('y_parte2') - .2, [.28, .44], M('y_parte2'), 'seco')
T('epoca', A('y_1961'), Z('y_trecho') - .3, [.26, .48], M('y_aviso', 'y_cim', 'y_trecho'), 'seco')
T('emocao', A('y_mesmo'), Z('y_desempata') - .3, [.30, .60], M('y_65', 'y_pergunta', 'y_respostas', 'y_desempata'), 'nota')
# 17. o fecho
T('curioso', A('z_datas'), Z('t10') - .25, [.30, .50], M('z_fechado', 't09', 't10'))
T('curioso', A('z_fim'), TOTAL - 5.0, [.42, .55])
T('curioso', TOTAL - 4.9, TOTAL - .1, .7, (), 'segue', assina='fim')

# ---------------------------------------------------------------- efeitos: os planos contam a hora de cada coisa que entra
EV = []; atual = ['', 0.]
def grava(nome, tipo, i_t=None, kw='t0', padrao=0.):
    orig = getattr(F, nome)
    def wrap(*a, **k):
        t = k.get(kw, a[i_t] if i_t is not None and len(a) > i_t else padrao)
        if isinstance(t, (int, float)) and 0 <= t < 60: EV.append((atual[1] + t, tipo, atual[0]))
        return orig(*a, **k)
    setattr(F, nome, wrap)
for nome, tipo, i_t in (('FI', 'ficha', 3), ('FO', 'folha', 3), ('CT', 'cita', 4), ('CB', 'carimbo', 3), ('TI', 'titulo', 3), ('Num', 'numero', 3), ('dia', 'dia', 5), ('IC', 'icone', 3),
                        ('AcendePais', 'acende', 2), ('Rota', 'rota', 3), ('Pop', 'icone', 3)): grava(nome, tipo, i_t)
grava('Pin', 'pino', 5, padrao=.3); grava('SO', 'foto', 3, kw='t0_'); grava('PR', 'foto0', None); grava('TF', 'foto0', None)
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
FAM = dict(folha=(('papel', 1), ('pagina', 0)), foto=(('papel', -2), ('pagina', -1)), foto0=(('papel', -3), ('pagina', -2)), cita=(('pagina', -1), ('papel', -2)),
           carimbo=(('baque-mesa', -3), ('trava', -2), ('baque', -4)), ficha=(('botao', -2), ('tecla', -1), ('estalo-dedo', -2), ('mouse', -2)), titulo=(('baque', -3), ('baque-grao', -3), ('revela', -5)),
           numero=(('tecla', -1), ('baque-grao', -3)), dia=(('pagina', 0), ('papel', -2)), icone=(('estalo-dedo', -2), ('botao', -2), ('mouse', -2)), pino=(('botao', -3),), acende=(('ar-sobe', -4), ('ar-fino', -4)),
           rota=(('ar-passa', 2),), barra=(('ar-sobe', -4), ('baque-grao', -3)), lado=(('baque-mesa', -3), ('baque', -4)), marco=(('botao', -2), ('tecla', -2)), mapa=(('ar-sobe', -3), ('ar-passa', -4)),
           corte=(('ar-fino', -3),))
ATRASO = dict(folha=.10, foto=.10, foto0=.30, cita=.12, carimbo=.08, ficha=.12, titulo=.05, numero=.05, dia=.06, icone=.06, pino=.10, acende=.10, rota=.20, barra=.10, lado=.10, marco=.08, mapa=0., corte=0.)
PESO = dict(carimbo=9, lado=8, dia=7, folha=6, cita=6, numero=6, titulo=5, foto=5, foto0=4, ficha=4, mapa=4, icone=3, barra=3, acende=3, rota=3, marco=2, pino=2, corte=1)
LIVRES = {'botao', 'tecla', 'mouse'}; DUR = {'papel': 1.2, 'pagina': 1.3, 'relogio': 3.4, 'cascalho': 1.4, 'estatica': 1.6}
ef = []; usados = {}; rod = {}
def E(nome, t, nivel=0, lado=0, **k):
    if nome in DUR: k.setdefault('dur', DUR[nome])
    ef.append(dict(nome=nome, t=round(t, 3), nivel=nivel, lado=lado, cena=False, **k)); usados.setdefault(nome, []).append(t)
# a mao: o que o plano nao conta sozinho
MAO = [('relogio', A('a_minuto') + .2, 4, .2, {}), ('relogio', A('r_calend') + .3, 3, 0, dict(dur=3.6)), ('cascalho', A('x_chao') + .25, -4, 0, {}),
       ('caneta-risco', w(233, 'Assinado') - .10, 1, .2, {}), ('grave-cai', w(271, 'travou') - .05, -6, 0, {})]
for nome, t, nv, ld, k in MAO: E(nome, t, nv, ld, **k)
ocupado = sorted(e['t'] for e in ef)
cand = sorted(((t + ATRASO[tp], tp, n) for t, tp, n in EV), key=lambda x: (-PESO[x[1]], x[0]))
aceitos = []
for t, tp, n in cand:       # primeiro os que mais importam; um efeito a cada 0,42 s no maximo
    if any(abs(t - u) < (.60 if PESO[tp] >= 6 else 1.0 if PESO[tp] >= 5 else 1.6 if PESO[tp] >= 3 else 2.4) for u in ocupado): continue
    if any(a <= t <= z for a, z in (CRIME, OITO)) and tp not in ('carimbo', 'titulo'): continue
    aceitos.append((t, tp, n)); ocupado.append(t)
for t, tp, n in sorted(aceitos):
    fam = FAM[tp]; i0 = rod.get(tp, 0); escolha = None
    for j in range(len(fam)):
        nome, nv = fam[(i0 + j) % len(fam)]
        if nome in LIVRES or sum(1 for u in usados.get(nome, ()) if t - 60 < u < t + 60) < 3: escolha = (nome, nv); rod[tp] = (i0 + j + 1) % len(fam) if tp in ('ficha', 'icone', 'marco') else i0; break
    if not escolha: continue
    lado = {'ficha': (-.3, 0, .3), 'icone': (-.3, .3), 'lado': (-.3, .3)}.get(tp, (0,)); k_ = len(usados.get(escolha[0], ()))
    E(escolha[0], t, escolha[1], lado[k_ % len(lado)], **({'var': 1 + k_ % 3} if escolha[0] == 'papel' else {}))
ef = sorted(ef, key=lambda e: e['t'])

# ---------------------------------------------------------------- silencios: "E crime.", "Oito dias." e o folego antes do que pesa
def antes(b, palavra, n=1): x = w(b, palavra, n); return (x - .45, x - .06)
sil = [CRIME, OITO, antes(23, 'Não'), antes(9, 'Dois'), antes(167, 'vende'), antes(170, '19'), antes(201, 'Sem'), antes(234, 'Sem'), antes(239, 'Cinco'), antes(245, 'Nenhum'), antes(249, 'não'), antes(292, 'Não'),
       antes(342, 'complexo'), antes(348, 'Como'), antes(352, 'não')]
sil = [dict(de=round(a, 3), ate=round(z, 3)) for a, z in sorted(sil) if z - a > .12]

# remendo de pronuncia do nome SpaceX (01/01/2027): a parte remendada entra no lugar da original. Tem o mesmo tamanho, amostra por amostra,
# e so muda dentro da palavra (remendo_spacex.py gera os arquivos a partir das narracoes do repositorio)
import os as _os
_rem = 0
for v_ in vz:
    r_ = v_['arquivo'].replace('/parte_', '/remendo/parte_').replace('.mp3', '.flac')
    if _os.path.exists('/home/claude/canal-dark/' + r_): v_['arquivo'] = r_; _rem += 1
print('falas lidas de parte remendada:', _rem, 'em', len({v_['arquivo'] for v_ in vz if '/remendo/' in v_['arquivo']}), 'partes')
m = dict(video='projeto-meridian', canal='dark', duracao=round(TOTAL, 3), semente=31, vozes=vz, ambientes=amb, trilha=tr, efeitos=ef, silencios=sil, fim=.7)
json.dump(m, open('/home/claude/canal-dark/som/projeto-meridian.json', 'w'), ensure_ascii=False, indent=1)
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
