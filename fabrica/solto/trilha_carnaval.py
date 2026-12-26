"""Plano da trilha original do video do Carnaval (usa os instrumentos de trilha_jan / trilha_ano)."""
from trilha_ano import russo, valsa


def musica(tr, ini, fim, caps, A0, A1, dur, J):
    c = caps
    # ---------------- gancho
    t_29, t_lua = ini("c_29fev"), ini("c_e_a_lua")
    J.groove(tr, 0.15, t_29, ["C", "G", "Am", "F"], 116, bat="leve", vol=0.75)
    tr.por(t_29 + 0.3, J.stab([48, 60, 64, 67, 72], 0.15, 0.6))
    J.groove(tr, t_29 + 0.4, t_lua, ["C", "G", "Am", "F"], 116, bat="pop", vol=0.8)
    tr.por(t_lua, J.stab([48, 60, 64, 67, 72, 76], 0.17, 0.9))
    tr.por(t_lua, J.crash(0.12))
    J.coral(tr, t_lua, A0 - 2.0, ["C", "F", "C"], 1.6, vol=0.9)
    J.groove(tr, A0 - 2.0, A0, ["F", "G"], 116, bat="leve", vol=0.8, pad_vol=0)
    for k in range(16):
        tr.por(A0 - 2.0 + k * 0.125, J.snare(0.04 + 0.01 * k))
    tr.por(A0 - 2.0, J.riser(2.0, 0.12))
    J.abertura(tr, A0)
    # ---------------- convite (depois da abertura) e capitulo 1: a despedida da carne
    J.groove(tr, A1 + 0.3, c[1], ["C", "Am", "F", "G"], 120, bat="pop", vol=0.8)
    t_q, t_ult, t_piz, t_exa, t_mar, t_pan, t_ent, t_pro, t_apoio, t_mat = (
        ini(n) for n in ("c_quaresma", "c_ultima_festa", "c_pizza", "c_exatamente", "c_mardi_gras", "c_panqueca", "c_entrudo",
                         "c_proibir", "c_foliao_apoio", "c_matematica"))
    J.groove(tr, c[1] + 0.3, t_q, ["C", "G", "Am", "F"], 124, bat="festa", vol=0.75, sub=4)
    J.coral(tr, t_q, t_ult, ["Am", "F", "G", "C"], 2.4, vol=0.9)
    J.groove(tr, t_ult, t_piz, ["C", "G", "Am", "F"], 126, bat="festa", vol=0.9, sub=4)
    J.silencio_comico(tr, fim("c_pizza") - 0.1)
    J.groove(tr, t_exa + 0.2, t_mar, ["C", "G", "Am", "F"], 120, bat="pop", vol=0.75)
    valsa(tr, t_mar, t_ent, ["F", "C", "C", "F", "Bb", "F", "C", "F"], 150, vol=0.9)
    J.groove(tr, t_ent, t_pro, ["C", "G", "Am", "F"], 126, bat="festa", vol=0.85, sub=4)
    tr.por(t_pro + 0.2, J.stab([45, 57, 60, 64], 0.14, 0.5))
    J.groove(tr, t_pro + 0.4, t_apoio, ["Am", "F", "C", "G"], 116, bat="leve", vol=0.7)
    J.silencio_comico(tr, fim("c_foliao_apoio") - 0.1)
    tr.por(t_mat + 0.1, J.riser(max(0.8, c[2] - t_mat - 0.2), 0.08))
    # ---------------- capitulo 2: a conta
    t_perg = ini("c_pergunta")
    J.misterio(tr, c[2], t_perg, ["Am", "F", "C", "G"], 3.0, vol=0.8, sem=6)
    J.groove(tr, c[2] + 0.3, t_perg, ["Am", "F", "C", "G"], 104, bat="leve", vol=0.6, pad_vol=0.0)
    tr.por(t_perg + 0.2, J.stab([45, 57, 60, 64, 69], 0.15, 0.6))
    # ---------------- capitulo 3: quem manda e a Lua
    t_disc, t_nic, t_regra, t_l1, t_hist, t_vale = (
        ini(n) for n in ("c_discutiram", "c_niceia", "c_regra", "c_lua_fala1", "c_historiadores", "c_vale_hoje"))
    J.espaco(tr, c[3], t_disc, vol=1.0, sem=41)
    J.taiko(tr, t_disc, t_nic)
    J.coral(tr, t_nic, t_regra, ["D", "G", "A", "D"], 2.6, vol=1.0)
    J.groove(tr, t_regra, t_l1, ["G", "D", "Em", "C"], 112, bat="leve", vol=0.75)
    tr.por(t_l1 + 0.05, J.stab([50, 62, 66, 69, 74], 0.15, 0.6))
    J.groove(tr, t_l1 + 0.1, t_hist, ["D", "A", "Bm", "G"], 124, bat="festa", vol=0.85, sub=4)
    J.misterio(tr, t_hist, t_vale, ["Em", "C", "G", "D"], 3.0, vol=0.8, sem=11)
    tr.por(t_vale + 0.3, J.stab([47, 59, 62, 66, 71], 0.14, 0.6))
    J.pads(tr, t_vale + 0.3, c[4], ["G", "D"], 2.0, vol=0.04, brilho=0.4)
    # ---------------- capitulo 4: a Lua de tabela
    t_2019, t_24, t_5m, t_l2 = ini("c_2019"), ini("c_24_marco"), ini("c_5_marco"), ini("c_lua_fala2")
    J.misterio(tr, c[4], t_2019, ["Dm", "Bb", "C", "A"], 4.0, vol=0.9, sem=19)
    tr.por(t_2019 + 0.05, J.stab([50, 62, 65, 69], 0.16, 0.7))
    J.escuro(tr, t_2019 + 0.1, t_24)
    J.pads(tr, t_24, t_5m, ["F", "C", "Dm", "A"], 2.4, vol=0.05, brilho=0.4)
    J.groove(tr, t_5m, t_l2, ["Dm", "Bb", "F", "C"], 116, bat="pop", vol=0.75)
    J.silencio_comico(tr, fim("c_lua_fala2") - 0.1)
    # ---------------- capitulo 5: o papa e a tabela
    t_dez, t_nao, t_p27 = ini("c_dez_dias"), ini("c_nao_aceitou"), ini("c_2027_pascoas")
    J.coral(tr, c[5], t_dez, ["D", "G", "A", "D", "Bm", "G", "A", "D"], 2.6, vol=1.0)
    tr.por(ini("c_papa_fala") + 0.1, J.sino(J.hz(62), 4.0, 0.10))
    J.groove(tr, t_dez, t_nao, ["D", "A", "Bm", "G"], 116, bat="pop", vol=0.75)
    russo(tr, t_nao, t_p27, vol=0.95)
    J.groove(tr, t_p27, c[6], ["Dm", "A", "Dm", "A"], 112, bat="leve", vol=0.7)
    # ---------------- capitulo 6: e feriado ou nao e?
    t_che, t_pat = ini("c_chefe_fala"), ini("c_foliao_patrao")
    J.groove(tr, c[6] + 0.3, t_che, ["C", "G", "Am", "F"], 120, bat="pop", vol=0.8)
    J.pads(tr, t_che, t_pat, ["Am", "E"], 1.6, vol=0.04, brilho=0.3)
    J.silencio_comico(tr, fim("c_foliao_patrao") - 0.05)
    # ---------------- capitulo 7: o mais cedo e o mais tarde
    t_2285, t_neto, t_aniv, t_form = ini("c_2285"), ini("c_foliao_neto"), ini("c_aniversario"), ini("c_formula")
    tr.por(c[7], J.stab([48, 60, 64, 67, 72], 0.16, 0.7))
    tr.por(c[7], J.crash(0.12))
    J.groove(tr, c[7] + 0.4, t_2285, ["C", "G", "Am", "F"], 120, bat="pop", vol=0.8)
    tr.por(t_2285 - 1.0, J.riser(1.0, 0.1))
    tr.por((t_2285 + fim("c_2285")) / 2, J.stab([45, 57, 60, 64, 69], 0.17, 0.9))
    J.silencio_comico(tr, fim("c_foliao_neto") - 0.1)
    J.groove(tr, t_aniv, t_form, ["C", "F", "G", "C"], 126, bat="festa", vol=0.9, sub=4)
    J.groove(tr, t_form, c[8], ["Am", "F", "C", "G"], 112, bat="leve", vol=0.7)
    # ---------------- capitulo 8: o convidado especial de 2027 + final festivo
    t_l3, t_ano, t_at, t_ocu, t_pref, t_insc = (
        ini(n) for n in ("c_lua_fala3", "c_ano_novo_chines", "c_atencao", "c_oculos_escuros", "c_prefere", "c_inscreve"))
    J.espaco(tr, c[8], t_l3, vol=1.0, sem=55)
    tr.por(t_l3 + 0.05, J.stab([50, 62, 66, 69, 74], 0.15, 0.6))
    J.groove(tr, t_l3 + 0.1, t_ano, ["D", "Bm", "G", "A"], 124, bat="festa", vol=0.85, sub=4)
    J.pads(tr, t_ano, t_at, ["G", "D", "Em", "C"], 2.6, vol=0.05, brilho=0.4)
    for k in range(3):
        tr.por(t_at + 0.05 + k * 0.32, J.stab([45, 57, 60, 64], 0.12, 0.25))
    J.pads(tr, t_at + 1.0, t_pref, ["Am", "F", "C", "G"], 2.6, vol=0.045, brilho=0.3)
    J.groove(tr, t_pref, t_insc, ["C", "G", "Am", "F"], 120, bat="pop", vol=0.8)
    J.final_festivo(tr, t_insc, dur)
