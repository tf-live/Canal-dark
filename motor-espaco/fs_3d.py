"""Cenas em 3D do foguete (recriacao nossa). Cada c_nome(q, ...) devolve uma fonte de imagem f(t) -> quadro."""
from fs_base import *
import modelos2 as M2
GRAMA = (-90., -262.)      # lugar seco e plano, longe da base
_sb = lambda c: c.sobe(DR) if isinstance(c, Cam) else c      # camera marcada com os bracos em 103 m
def m2(nome, *a):
    k = ('M2', nome) + a
    if k not in Pa._c: Pa._c[k] = E.malha(getattr(M2, nome)(*a))
    return Pa._c[k]
def pilha(t, y=YB, gelo=.4, motores=None, abas=(38, 38, 30, 30), M=None, fuligem=0.):
    G = T(0, y, 0) if M is None else M; Pa.super_heavy(t, G, motores, gelo=gelo, fuligem=fuligem); Pa.nave(t, G @ T(0, 72.3, 0), gelo=gelo * .8, abas=abas)
def base_toda(t, y=60., abre=(48, 48), braco=8., tq=1): Pa.base(t, tq); Pa.torre(t, y=y, abre=abre, braco_nave=braco)
def vapor(t, seg, pos, n=70, r0=.8, r1=7., vx=(3., 1.), vy=(.6, 1.6), al=.42, vida=6., sem=3, cor=(.95, .96, .98), esp=.6):
    """respiro de vapor frio que sai de um ponto e o vento leva"""
    g = np.random.default_rng(sem); f = g.random(n); a = (seg / vida + f) % 1. * vida; u = a / vida; e = g.normal(0, 1, (n, 3)) * esp * (.3 + a)[:, None] * .55; P_ = np.array(pos, float) + np.c_[vx[0] * a, g.uniform(*vy, n) * a, vx[1] * a] + e; t.tufos.append(np.c_[P_, r0 + (r1 - r0) * u ** .7, g.uniform(0, 6.28, n) + a * .25, al * np.clip(a / .4, 0, 1) * (1 - u) ** 1.2, np.tile(cor, (n, 1)), np.zeros(n), g.integers(0, 24, n), np.ones(n)])
def vapores(t, y=YB, forca=1.):
    s = t.tempo; vapor(t, s, (4.4, y + 66, 1.5), 60, .7, 7, al=.40 * forca, sem=3); vapor(t, s, (4.2, y + 112, -1.6), 46, .5, 5, al=.34 * forca, sem=5); vapor(t, s, (-2, y - 2, 9), 80, 1.2, 9, (4., 2.), (.2, .8), .40 * forca, 7., 7); vapor(t, s, (-12, 6, -9), 60, 1.2, 8, (4., -2.), (.2, .8), .32 * forca, 7., 9)
def explosao(t, s, pos, raio=30., n=260, sem=4, fogo=1., sobe=1., cor=(.23, .20, .18), estilhaco=0):
    """bola de fogo que vira fumaca preta; s = segundos desde o estouro"""
    if s <= 0: return
    g = np.random.default_rng(sem); d = g.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 1] = d[:, 1] * .8 + .15; k = g.uniform(.25, 1., n); q = raio * (1 - math.exp(-s * 2.6)) * k; P_ = np.array(pos, float) + d * q[:, None]; P_[:, 1] += sobe * (2.0 * s + .8 * s ** 1.5) * (1.2 - k * .6); r = raio * (.12 + .30 * g.random(n)) * min(1, s * 3.5) ** .5 * (1 + .16 * s); cal = np.exp(-s * g.uniform(.7, 1.7, n)) * g.uniform(2.6, 8., n) * fogo; al = np.clip(s / .08, 0, 1) * .92 * math.exp(-max(s - 5, 0) / 8); c = np.tile(cor, (n, 1)) * g.uniform(.7, 1.5, (n, 1)); t.tufos.append(np.c_[P_, r, g.uniform(0, 6.28, n) + s * g.uniform(-.3, .3, n), np.full(n, al), c, cal, g.integers(0, 24, n), np.ones(n)]); L_ = math.exp(-s * 1.5) * fogo; t.luz(np.array(pos, float) + (0, raio * .4, 0), np.array([60, 30, 11.]) * L_, raio * 1.3, .12)
    if estilhaco: 
        g2 = np.random.default_rng(sem + 1); m = estilhaco; v = g2.normal(0, 1, (m, 3)); v[:, 1] = np.abs(v[:, 1]) + .3; v *= g2.uniform(.6, 1.5, (m, 1)) * raio * .85
        for i in range(m):
            for j in range(22): a = max(0., s - .022 * j); P2 = np.array(pos, float) + v[i] * a + np.array([0, -4.9 * a * a, 0]); t.tufos.append(np.array([[*P2, raio * (.034 + .0016 * j) * (1 + a * .35), i + j * 1.7, .70 * math.exp(-a * .45) * (1 - j / 23.), .30, .27, .25, 5.2 * math.exp(-j * .28) * math.exp(-a * 1.1) * fogo, (i * 7 + j) % 24, 1.]]))
# ---------------------------------------------------------------- 1. abertura do video
def nave_espaco(t, seg, alt=262000, rolo=0., M=None, **k):
    """a nave no lugar certo da orbita, com o Sol no lugar certo"""
    la, lo, ru = na_orbita(seg); s = espaco(t, la, lo, ru, alt, quando=T0 + dt.timedelta(seconds=float(seg)), **k); return s
def c_leque(q, cams=None, dt0=21.6 * 60, exp=.80, giro=58, noite=2.1):
    """a nave sobre o Nordeste (em cima do Ceara), com o gas aceso pelo Sol; a camera olha para o sul e ve as cidades da costa"""
    def f(t, x):
        t.tempo = x + 20; nave_espaco(t, dt0 + x * 1.0, csol=(3.9, 3.6, 3.2), exp=exp, noite=noite); M = R('y', giro + x * .6) @ R('z', -86) @ R('y', 160) @ T(0, -22, 0); Pa.nave(t, M, abas=(20, 20, 20, 20)); o = (M @ np.array([0, -1, 0, 1.]))[:3]; d = -M[:3, 1]; k = 1 + .06 * sn(x * 3.1); t.luz((-70, 60, -70), (1.0, 1.15, 1.5), 150, 0)
        t.pluma(o, d, 2.2, .62, 1500, .105 * k, (.80, .90, 1.), (.34, .55, 1.), nesc=120, vel=5, sem=.3, ruido=.55, chato=.8); t.pluma(o, d, 1.8, .30, 700, .17 * k, (.95, .97, 1.), (.50, .70, 1.), nesc=60, vel=7, sem=.6, ruido=.6, chato=.8); t.pluma(o, d, 1.2, .14, 160, .7 * k, (1., 1., 1.), (.7, .85, 1.), nesc=16, vel=9, sem=.1, ruido=.5)
        (cams or Cam((0, (-520, 150, -330), (-120, 8, 190), 50), (q.dur * .55, (-205, 62, -120), (-24, 2, 40), 47), (q.dur + .1, (-96, 30, -52), (-6, 1, 9), 45)))(t, x)
    return E3(f, bloom=.075)
def c_plasma(q, seg=1 / 30, alt=72000, lat=24, lon=-150, cams=None, forca=1., cal=.95, sol=(.35, .62, .70), rolo=-28, soltas=1, treme=.35, exp=.60):
    def f(t, x):
        t.tempo = x + 3; espaco(t, lat, lon + x * .05, 95, alt, sol=sol, exp=exp); M = R('x', 3 * sn(x * .9)) @ R('z', rolo + 2.0 * sn(x * .7)) @ T(0, -22, 0); w = 7 * sn(x * 2.1); Pa.nave(t, M, calor=cal * (1 + .06 * sn(x * 9)), abas=(34 + w, 34 - w, 32 - w, 32 + w), soltas=soltas); plasma(t, M, (-1, .12, 0), forca)
        (cams or Cam((0, (84, -16, 86), (-10, 2, 0), 47), (q.dur + .1, (58, -6, 74), (-8, 4, 0), 45), treme=treme))(t, x)
    return E3(f, bloom=.065)
def nuvens_baixas(t, sem=3, n=46, raio=3600, alt=1250, tam=(170, 460), c=(0, 0)): q = campo_nuvens(sem, n, raio, alt, tam).copy(); q[:, 0] += c[0]; q[:, 2] += c[1]; q[:, 5] *= .58; q[:, 3] *= 1.12; t.tufos.append(q)   # ralas: borda macia de nuvem de verdade
def c_barriga(q, ini=-52., vel=1., cams=None, luz=MEIODIA, nuv=(3, (0, 0))):
    """queda de barriga: a camera cai junto"""
    def f(t, x):
        tau = ini + x * vel; dia(t, luz, (3600, 9000, .30, .20, 0, 0, .8, 14000, .35, 9000, 0, 0)); t.tempo = x + 9; M, n, ab = nave_cai(tau); Pa.nave(t, M, abas=ab, fuligem=.35, soltas=1); c = (M @ np.array([0, 24, 0, 1.]))[:3]; t.sombra(c, 34); nuvens_baixas(t, nuv[0], c=nuv[1]); u = x / q.dur; tr = np.array([sn(x * 13) * .05, sn(x * 17 + 1) * .05, 0]); a = np.array([46, 24, 74.]) if cams is None else cams(u); t.camera(c + a + tr, c + np.array([0, -5, 0]) if cams is None else c + cams(u, 1), 40)
    return E3(f)
def c_bracos(q, ini=-6.2, vel=.8, cam=None, luz=MEIODIA, fim=None, treme=.12, tq=1):
    def f(t, x):
        tau = ini + x * vel; tau = min(tau, fim) if fim is not None else tau; cena_captura_nave(t, tau, luz, tq=tq); _sb(cam or Cam((0, (52, 30, 62), (-6, 104, 0), 60), (q.dur + .1, (47, 40, 57), (-6, 98, 0), 56), treme=treme))(t, x)
    return E3(f)
def c_predio(q):
    """a nave pendurada ao lado de um predio de 17 andares"""
    def f(t, x):
        dia(t, MEIODIA); t.q.chao[2] = t.q.chao[3] = 0; t.tempo = x; X0, Z0 = GRAMA; t.poe(m2('predio'), T(X0 + 13, 0, Z0)); Pa.nave(t, T(X0 - 12, 0, Z0) @ R('y', 140 + 6 * x), abas=(20, 20, 20, 20), fuligem=.3); t.sombra((X0, 24, Z0), 62); Cam((0, (X0 + 26, 5, Z0 + 86), (X0 + 1, 27.5, Z0), 40), (q.dur + .1, (X0 + 8, 9, Z0 + 82), (X0 + 1, 27, Z0), 39))(t, x)
    return E3(f)
# ---------------------------------------------------------------- 2. apresentacao do foguete
def c_base_manha(q, cam=None, luz=None, gelo=.45, abre=(60, 60)):
    def f(t, x): dia(t, luz or AMANHECE, (2400, 8000, .42, .22, 60 * x, 0, .85, 14000, .55, 9000, 0, 0)); t.tempo = x + 5; base_toda(t, 64, abre, 6.); pilha(t, gelo=gelo); vapores(t); t.sombra((-8, 70, 0), 125); (cam or Cam((0, (150, 9, 120), (-6, 66, 0), 47), (q.dur + .1, (128, 40, 96), (-6, 78, 0), 47)))(t, x)
    return E3(f)
def c_campo(q, tl, tp, ts):
    """gramado do Maracana levanta e fica em pe ao lado do foguete. tl = comeca a levantar; tp = de pe"""
    Xc, Zc = GRAMA
    def f(t, x):
        dia(t, MEIODIA); t.tempo = x; pilha(t, y=0, gelo=.15, M=T(Xc, 0, Zc)); a = 90 * (1 - sv(tl, tp, x)); a += 1.6 * math.exp(-max(0, x - tp) * 4) * sn((x - tp) * 14) * (x > tp); t.poe(m2('gramado'), T(Xc + 58, 1.45, Zc) @ R('x', -a) @ T(0, -3, 0)); t.sombra((Xc + 26, 48, Zc), 100); u = sv(0, tp, x); Cam((0, (Xc + 120, 46, Zc + 205), (Xc + 34, 42, Zc - 14), 46), (tp, (Xc + 62, 24, Zc + 226), (Xc + 27, 62, Zc), 38), (q.dur + .1, (Xc + 44, 22, Zc + 218), (Xc + 27, 63, Zc), 37.5))(t, x)
    s = E3(f); s.pts = dict(f0=(Xc - 8, 0, Zc), f1=(Xc - 8, 124.4, Zc), c0=(Xc + 98, 1.5, Zc), c1=(Xc + 98, 106.5, Zc)); return s
def c_duas(q, ts, tb=99.):
    """as duas partes se afastam no ar"""
    def f(t, x):
        dia(t, TARDE, (2600, 9000, .30, .22, 0, 0, .8, 14000, .4, 9000, 0, 0)); t.tempo = x; k = sv(ts, ts + 1.1, x); y0 = 260.; gx, gz = GRAMA; G = T(gx, y0, gz) @ R('y', 20 + 9 * x); Pa.super_heavy(t, G @ T(0, -9 * k, 0), gelo=.1); Pa.nave(t, G @ T(0, 72.3 + 13 * k, 0) @ R('y', 120), abas=(12, 12, 10, 10)); t.sombra((gx, y0 + 62, gz), 90); Cam((0, (gx + 128, y0 + 72, gz + 160), (gx, y0 + 63, gz), 43), (q.dur + .1, (gx + 120, y0 + 60, gz + 160), (gx, y0 + 64, gz), 47))(t, x)
    s = E3(f); return s
def c_motores(q, liga, fogo=None):
    """33 motores vistos de baixo; liga = [(hora, quantos)]; fogo = hora de acender tudo"""
    ordem = [0, 1, 2] + list(range(3, 13)) + list(range(13, 33))
    def f(t, x):
        dia(t, TARDE, (2600, 9000, .34, .22, 0, 0, .85, 14000, .4, 9000, 0, 0), chao=False); t.tempo = x; g = np.zeros(33)
        for i, k in enumerate(ordem): a = np.interp(i + 1, [0] + [n for _, n in liga], [liga[0][0] - .25] + [h for h, _ in liga]); g[k] = .028 * sv(a, a + .10, x) + (.16 * math.exp(-max(0, x - a) * 7) if x > a else 0)
        if fogo is not None and x > fogo: g = np.maximum(g, .46 * sv(fogo, fogo + .18, x) * (1 + .06 * np.sin(x * 60 + np.arange(33) * 2.1)))
        M = T(0, 200, 0) @ R('y', 8 * x); Pa.super_heavy(t, M, g, gelo=.2); t.sombra((0, 206, 0), 14)
        for i in (0, 4, 9, 14, 19, 24, 29): xz = Pa.VH[i]; w = M @ np.array([xz[0], .2, xz[1], 1.]); t.luz(w[:3], np.array([7, 3.4, 1.4]) * g[i] * 1.1, 2.2)
        Cam((0, (2.6, 185.5, 5.2), (0, 203, 0), 52), (q.dur + .1, (-1.2, 184, 3.2), (0, 203, 0), 50), treme=.25 * (1 if fogo is not None and x > fogo else 0))(t, x)
    return E3(f, bloom=.050)
def c_nave_sozinha(q, cam=None, g0=200., vel=9.):
    def f(t, x): dia(t, TARDE, (2600, 9000, .30, .22, 0, 0, .8, 14000, .4, 9000, 0, 0)); t.tempo = x; y0 = 330.; Pa.nave(t, T(0, y0, 0) @ R('y', g0 + vel * x), abas=(12, 12, 10, 10)); t.sombra((0, y0 + 26, 0), 40); (cam or Cam((0, (58, y0 + 30, 74), (14, y0 + 26, 0), 42), (q.dur + .1, (54, y0 + 24, 70), (14, y0 + 26, 0), 41)))(t, x)
    return E3(f)
PATIO = (44., 66.)
def c_parede(q, tz, tl=99.):
    """anel de aco do tamanho do foguete no patio; mergulho ate a borda da chapa: 4 mm"""
    X0, Z0 = PATIO; an = 52.; c, s_ = cs(math.radians(an)), sn(math.radians(an)); bo = np.array([X0 + 4.498 * c, 3.2, Z0 + 4.498 * s_]); fo = np.array([c, 0, s_]); tg = np.array([-s_, 0, c])
    def f(t, x):
        dia(t, TARDE); t.tempo = x; base_toda(t, 60, (40, 40), 95); t.poe(m2('anel'), T(X0, 0, Z0)); u = float(sv(tz, tz + 2.6, x)); L_ = math.exp(math.log(15.) * (1 - u) + math.log(.075) * u) * (1 - .10 * lp(tz + 2.6, q.dur, x)) - .8 * lp(0, tz, x) * (1 - u); d = un(fo * (1.0 - .25 * u) + np.array([0, .30 + .62 * u, 0]) + tg * (.30 - .12 * u)); al = mix(np.array([X0, 1.7, Z0]), bo, sv(0, .55, u)); t.sombra((X0, 1, Z0), 26 if u < .35 else 6); t.camera(bo + d * L_, al, 44 - 16 * u)
    return E3(f)
def c_lata(q, tb=0.):
    """a latinha aumentada ate ficar com a largura do foguete, do lado do anel"""
    X0, Z0 = PATIO; K_ = 9. / .066
    def f(t, x):
        dia(t, TARDE); t.tempo = x; base_toda(t, 60, (40, 40), 95); u = float(rampa(x, (0, .02), (.35, .02), (1.15, 1.06), (1.4, .985), (1.6, 1.)))
        t.poe(m2('anel'), T(X0 + 3, 0, Z0 + 4)); t.poe(m2('lata'), T(X0 - 14, 0, Z0 - 2) @ S(K_ * u) @ R('y', 186 + 7 * x)); t.sombra((X0 - 4, 7, Z0), 34); Cam((0, (X0 + 14, 7.5, Z0 + 40), (X0 - 5, 6.4, Z0), 44), (q.dur + .1, (X0 + 9, 8.6, Z0 + 37), (X0 - 5, 6.8, Z0), 42))(t, x)
    s = E3(f); return s
def c_descarta(q, tj, tk):
    """foguete de antigamente larga o primeiro estagio e segue"""
    def f(t, x):
        t.tempo = x; s = espaco(t, 28, -72, 100, 92000, sol=(-.3, .62, .72)); inc = R('z', -52); a = max(0., x - tj); sep = 1.6 * a + 3.2 * a * a; M = inc @ T(0, -14, 0); Mb = inc @ T(0, -14 - sep, 0) @ T(0, 12, 0) @ R('x', -9 * a ** 1.6) @ R('z', 5 * a ** 1.4) @ T(0, -12, 0); t.poe(m2('velho_1'), Mb); t.poe(m2('velho_2'), M @ T(0, 25, 0))
        if x < tj - .25: o = (M @ np.array([0, -1.2, 0, 1.]))[:3]; fogo_vacuo(t, o, -M[:3, 1], 1.5, 1.4, 90, .30, ((1., .86, .66), (1., .52, .26)))
        if x > tj + .35: k = sv(tj + .35, tj + .7, x); o = (M @ np.array([0, 23.4, 0, 1.]))[:3]; fogo_vacuo(t, o, -M[:3, 1], .8, 1.1 * k, 70, .38)
        Cam((0, (-20, 6, 52), (0, 2, 0), 44), (q.dur + .1, (-34, 12, 58), (-4, -1, 0), 46))(t, x)
    return E3(f)
def c_queima(q):
    """segundo estagio queimando na volta"""
    def f(t, x):
        t.tempo = x + 2; espaco(t, -20, -110, 95, 78000, sol=(-.55, .22, .80), exp=.66); M = R('x', 40 * x) @ R('z', 70 + 26 * x) @ T(0, -6, 0); c = np.zeros(3); t.poe(m2('estagio_f'), M); v = un((-1, .16, .05))
        for k in range(5): t.pluma(c + np.array([2.6 - k * .3, 0, 0]) + (M[:3, 1] * (k - 2) * 2.2), v, 1.9, .06, 46, .40, (1., .74, .46), (1., .32, .16), nesc=4, vel=6, sem=.2 * k, ruido=.9)
        g = np.random.default_rng(5); n = 60; a = (g.random(n) + x * .55) % 1.; P_ = v * (a * 60)[:, None] + g.normal(0, 1, (n, 3)) * (.8 + a * 5)[:, None]; t.tufos.append(np.c_[P_, .22 + .3 * g.random(n), a * 9, .9 * (1 - a), np.tile([.5, .35, .25], (n, 1)), 9 * (1 - a) ** 1.5, g.integers(0, 24, n), np.ones(n)]); t.luz((6, 0, 0), (9, 3.6, 1.6), 8); Cam((0, (16, -5, 30), (-9, 1, 0), 46), (q.dur + .1, (12, -3, 27), (-10, 1, 0), 46), treme=.3)(t, x)
    return E3(f, bloom=.07)
# ---------------------------------------------------------------- 3. a torre
def c_sem_perna(q):
    def f(t, x): dia(t, TARDE, (2600, 9000, .34, .22, 0, 0, .85, 14000, .4, 9000, 0, 0)); t.tempo = x; y0 = 44.; Pa.super_heavy(t, T(-430, y0, -330) @ R('y', 24 + 5 * x), gelo=.2, fuligem=.75); t.sombra((-430, y0 + 14, -330), 60); Cam((0, (-396, 18, -282), (-430, y0 + 7, -330), 42), (q.dur + .1, (-401, 14, -288), (-430, y0 + 5, -330), 42))(t, x)
    s = E3(f); s.y0 = 44.; return s
def c_torre_pega(q, tf):
    """os bracos se fecham na direcao da camera"""
    def f(t, x):
        dia(t, TARDE); t.tempo = x; Pa.base(t, 1); a = float(rampa(x, (0, 46), (tf - .55, 40), (tf, 2.0), (tf + .1, 3.4), (tf + .22, 2.0), (tf + .5, 2.4))); Pa.torre(t, y=RAIL, abre=(a, a), braco_nave=95); t.sombra((-8, 90, 0), 122); _sb(Cam((0, (98, 74, 26), (-14, 98, 0), 42), (tf, (60, 93, 5), (-10, 99, 0), 46), (q.dur + .1, (50, 95, 3), (-10, 99.5, 0), 46), treme=0))(t, x, 1.2 * math.exp(-max(0, x - tf) * 5) if x > tf else 0)
    return E3(f)
def c_guindaste(q, tp=None):
    """os mesmos bracos poem a nave em cima do Super Heavy: sobe do lado, gira e pousa"""
    def f(t, x):
        dia(t, TARDE, (2600, 9000, .36, .22, 120 * x, 40 * x, .85, 14000, .42, 9000, 0, 0)); t.tempo = x; d = tp or q.dur; yn = float(rampa(x, (0, 30), (d * .50, 97.), (d * .76, 97.), (d * .95, YB + 72.35), (d, YB + 72.35))); fi = float(rampa(x, (0, 76), (d * .50, 76), (d * .74, 0), (d, 0))); a = math.radians(fi); D_ = -Mo.XP; Pa.base(t, 1); Pa.torre(t, y=yn + 38.35, abre=(fi + .6, -fi + .6), braco_nave=95); Pa.super_heavy(t, T(0, YB, 0), gelo=0); Pa.nave(t, T(Mo.XP + D_ * cs(a), yn, D_ * sn(a)) @ R('y', -fi), abas=(20, 20, 20, 20)); t.sombra((-6, 82, 0), 118); Cam((0, (112, 40, 136), (-6, 82, 0), 48), (d * .6, (104, 82, 124), (-6, 96, 0), 46), (q.dur + .1, (84, 104, 108), (-6, 104, 0), 44))(t, x)
    s = E3(f); return s

# ---------------------------------------------------------------- 4. voos antigos (o que nao tem imagem real livre)
def c_desmancha(q, tb=1.6, cam=None, sem=8, sol=(.30, .55, .78)):
    """voo 3: a nave se desfaz na volta"""
    def f(t, x):
        t.tempo = x + 2; espaco(t, -10, 60, 95, 65000, sol=sol, exp=.58); g = np.random.default_rng(sem); v = np.array([-1, .14, .02]); a = max(0., x - tb)
        if x < tb: M = R('x', 25 * x) @ R('z', -35 + 14 * x) @ T(0, -22, 0); Pa.nave(t, M, calor=1.05, abas=(30, 60, 20, 45)); plasma(t, M, v, .9)
        else:
            t.pluma((2, 0, 0), v, 6., .16, 60, 1.4 * math.exp(-a * 1.2), (1., .78, .5), (1., .36, .2), nesc=8, vel=5, ruido=1.)
            for i in range(26):
                d = g.normal(0, 1, 3) * (5, 8, 8); vl = g.normal(0, 1, 3) * (5, 6, 6) + v * g.uniform(0, 14); P_ = d + vl * a; r = g.uniform(.5, 2.4); M = T(*P_) @ R(tuple(g.normal(0, 1, 3)), g.uniform(-200, 200) * a) @ S((r, g.uniform(.3, 1.2) * r, .12 + .2 * g.random())); t.poe(m2('caco'), M, semsombra=1); t.pluma(P_, v, r * .8, .05, 26 * g.uniform(.6, 1.4), 1.1 * math.exp(-a * .35), (1., .75, .45), (1., .36, .22), nesc=3, vel=6, sem=.03 * i, ruido=.9)
        (cam or Cam((0, (46, -10, 74), (-8, 2, 0), 46), (q.dur + .1, (30, -8, 84), (-22, 2, 0), 47), treme=.4))(t, x)
    return E3(f, bloom=.065)
M2.caco = lambda: M2.caixa((0, 0, 0), (1, 1, 1), Mo.ESC)
MAR = (5200., 0.)
def _agua(t, s, pos, r=9., n=150, sem=5):
    """espuma e vapor quando o jato bate na agua"""
    if s <= 0: return
    g = np.random.default_rng(sem); tb = g.uniform(0, 6, n); a = np.maximum(s - tb, 0); viv = s > tb; an = g.uniform(0, 6.28, n); v = g.uniform(6, 26, n); d = r * .5 + v * (1 - np.exp(-.8 * a)) / .8; y = 1 + g.uniform(.6, 3.4, n) * a; t.tufos.append(np.c_[pos[0] + np.cos(an) * d, y, pos[2] + np.sin(an) * d, 1.5 + 3.4 * np.sqrt(a), an, np.clip(a / .3, 0, 1) * np.exp(-a / 5) * .8, np.tile([.95, .96, .98], (n, 1)), np.exp(-a / .4) * .7, g.integers(0, 24, n), np.ones(n)][viv])
def c_amerissa(q, quem='sh', ini=-5.):
    """pouso no mar, inteirinho"""
    def f(t, x):
        tau = ini + x; dia(t, TARDE, (2200, 8000, .42, .22, 0, 0, .85, 14000, .5, 9000, 0, 0)); t.tempo = x + 4; h = max(-7., float(rampa(tau, (-20, 520), (-9, 110), (-6, 44), (-3, 12), (0, .5), (3, -6)))); X, Zz = MAR
        if quem == 'sh': M = T(X, h, Zz) @ R('z', 1.2 * sn(tau)); Pa.super_heavy(t, M, acesos(3 if tau < .4 else 0), fuligem=.95); tau < .4 and fogo_sh(t, M, 1., 3); alt, yy = 72, 33
        else: M = T(X, h, Zz) @ R('z', 1.6 * sn(tau * 1.1)); Pa.nave(t, M, sl=(1, 1, 1) if tau < .4 else (0, 0, 0), abas=(12, 12, 10, 10), fuligem=.7); tau < .4 and fogo_nave(t, M, 3); alt, yy = 52, 25
        _agua(t, tau + 3.4, (X, 0, Zz)); t.sombra((X, h + alt / 2, Zz), alt * .8); Cam((0, (X + alt * 1.0, 7, Zz + alt * 1.55), (X, yy + 6, Zz), 44), (q.dur + .1, (X + alt * .9, 6, Zz + alt * 1.5), (X, yy, Zz), 44), treme=.2)(t, x)
    return E3(f)
NOITE_T = dict(sol=(.35, .55, .45), csol=(.10, .125, .19), zen=(.0045, .008, .022), hor=(.012, .017, .032), amb=(.012, .012, .016), exp=1.25)
def _cratera():
    """plataforma do voo 1: concreto arrancado, buraco na terra, vergalhao torto e a mesa antiga de seis pernas"""
    g = np.random.default_rng(12); na = 144; th = np.linspace(0, 2 * math.pi, na + 1); o = lambda k, f, p: k * np.sin(f * th + p)
    Rb = 20.5 * (1 + o(.13, 3, 1.) + o(.09, 5, 2.2) + o(.06, 11, .4) + o(.04, 17, 3.)); gr = cv2.GaussianBlur(g.normal(0, 1, (64, na // 2 + 1)).astype(np.float32), (0, 0), 1.6); gr = cv2.resize(gr / gr.std(), (na + 1, 64), interpolation=cv2.INTER_CUBIC); gr[:, -1] = gr[:, 0]
    def folha(r, y, mt):
        P_ = np.stack([r * np.cos(th), y, r * np.sin(th)], -1); du = np.gradient(P_, axis=0); dv = np.gradient(P_, axis=1); n = np.cross(dv, du); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; n *= np.sign(n[..., 1:2] + 1e-9); H_, W_ = r.shape; i = (np.arange((H_ - 1) * W_).reshape(H_ - 1, W_)[:, :-1]).ravel(); tr = np.concatenate([np.stack([i, i + 1, i + W_], 1), np.stack([i + 1, i + W_ + 1, i + W_], 1)]); k = len(tr)
        at = np.zeros((H_ * W_, 4)); at[:, 0], at[:, 1], at[:, 2] = P_[..., 0].ravel(), P_[..., 2].ravel(), 1.; return P_.reshape(-1, 3), n.reshape(-1, 3), at, tr.astype(np.int32), np.full(k, mt, np.int32)
    ter = Mo.M('terra_buraco', (.120, .078, .046), .97, 0.); con = Mo.M('concreto_velho', (.150, .140, .125), .95, 0.); caco = Mo.M('caco_conc', (.215, .200, .178), .95, 0.); fer = Mo.M('vergalhao', (.24, .12, .06), .8, .3)
    s_ = np.linspace(0, 1, 30)[:, None]; r1 = s_ * Rb; y1 = -10.5 * np.clip(1 - s_ ** 3., 0, 1) ** .8 + 1.0 * gr[:30] * np.sin(math.pi * np.clip(s_, 0, 1)) - .75; u = np.linspace(0, 1, 26)[:, None]; r2 = Rb + (92 - Rb) * u ** 2.2; y2 = (.55 + .75 * np.abs(gr[32:58])) * np.exp(-(r2 - Rb) / 2.4) * (r2 > Rb + .05) + .02 * gr[32:58]
    piso = folha(r2, y2, con); gs = [folha(r1, y1, ter)]
    beira = np.stack([np.repeat(Rb[None], 2, 0) * np.cos(th), np.stack([np.full(na + 1, -1.7), y2[0]]), np.repeat(Rb[None], 2, 0) * np.sin(th)], -1); gs.append(folha(np.repeat(Rb[None], 2, 0) * np.array([[.995], [1.]]), np.stack([np.full(na + 1, -1.9), y2[0]]), con))
    for _ in range(260):
        a = g.uniform(0, 6.28); fora = g.random() < .66; rb = 20.5; r = rb * (1.02 + 1.9 * g.random() ** 2.2) if fora else rb * .88 * math.sqrt(g.random()); t_ = g.uniform(.25, 1.7) * (1.25 if not fora else 1.); y = .1 if fora else -10.3 * max(0, 1 - (r / rb) ** 3.) ** .8 - .2; gs.append(Mo.caixa((r * cs(a), y + t_ * .25, r * sn(a)), (t_, t_ * g.uniform(.25, .7), t_ * g.uniform(.5, 1.3)), caco, R_=(R(tuple(g.normal(0, 1, 3)), g.uniform(-38, 38)) @ R('y', g.uniform(0, 360)))[:3, :3]))
    for _ in range(46): a = g.uniform(0, 6.28); r = 20.6; p0 = np.array([r * cs(a), -.5 - .9 * g.random(), r * sn(a)]); p1 = p0 + np.array([-cs(a) * g.uniform(.8, 2.6), g.uniform(-1.6, .5), -sn(a) * g.uniform(.8, 2.6)]); gs.append(Mo.viga(p0, p1, .09, fer))
    for k in range(6): a = math.radians(60 * k + 20); gs += [Mo.tubo((12.4 * cs(a), -11.5, 12.4 * sn(a)), (12.4 * cs(a), 20.2, 12.4 * sn(a)), 1.55, Mo.TORREC, 18), Mo.viga((12.4 * cs(a), -5.2, 12.4 * sn(a)), (12.4 * cs(a + math.radians(60)), -5.2, 12.4 * sn(a + math.radians(60))), 1.5, caco)]
    gs.append(Mo.revol([(8.8, 20.), (14.4, 20.), (14.4, 25.2), (8.8, 25.2), (8.8, 20.)], 64, Mo.TORRE)); return Mo.une(gs), piso
def c_cratera(q):
    """voo 1: o buraco que os motores abriram embaixo da mesa"""
    def f(t, x):
        if 'cratera' not in Pa._c: a_, b_ = _cratera(); Pa._c['cratera'], Pa._c['cratera_piso'] = E.malha(a_), E.malha(b_)
        dia(t, dict(TARDE, sol=(.52, .50, .70)), (2600, 9000, .42, .22, 0, 0, .85, 14000, .4, 9000, 0, 0)); t.tempo = x; X, Zz = -150., -330.; Y = 12.5; t.poe(Pa._c['cratera'], T(X, Y, Zz)); t.poe(Pa._c['cratera_piso'], T(X, Y, Zz), semsombra=1); poeira_captura(t, 7. + x * .5, pos=(X, Y - 5, Zz), n=46, forca=.42, alt=5, dur=9., fraca=.22, quente=0, cor=((.74, .68, .60), (.62, .54, .45))); t.sombra((X, Y + 4, Zz), 42); Cam((0, (X + 38, Y + 17.5, Zz + 42), (X, Y - .5, Zz), 48), (q.dur + .1, (X + 27, Y + 14, Zz + 33), (X, Y - 3.6, Zz), 47), treme=.05)(t, x)
    return E3(f)
def c_no_chao(q, tb=.7, noite=True):
    """a nave explode ainda no chao, de noite"""
    def f(t, x):
        dia(t, NOITE_T, (2600, 9000, .2, .22, 0, 0, .3, 14000, .2, 9000, 0, 0)); t.tempo = x; X, Zz = GRAMA; s = x - tb; t.poe(m2('mesinha'), T(X, 0, Zz)); 
        if s < .12: Pa.nave(t, T(X, 7, Zz) @ R('y', 130), abas=(25, 25, 20, 20), gelo=.5)
        for a in (-1, 1): t.luz((X + a * 38, 22, Zz + 30), np.array([5.5, 5.2, 4.6]) * (1 if s < .5 else .6), 26, .25)
        vapor(t, x, (X + 3, 16, Zz + 3), 40, .8, 6, al=.35); explosao(t, s, (X, 30, Zz), 40, 330, 4, 1.25, 1.2, estilhaco=26); explosao(t, s - .28, (X + 4, 14, Zz), 34, 200, 9, 1.1, 1.); t.sombra((X, 30, Zz), 60); Cam((0, (X + 74, 7, Zz + 150), (X, 30, Zz), 42), (q.dur + .1, (X + 78, 7, Zz + 156), (X, 38, Zz), 44), treme=0)(t, x, 1.6 * math.exp(-max(0, s) * 1.8) if s > 0 else 0)
    return E3(f, bloom=.075)
M2.mesinha = lambda: M2.une([M2.caixa((0, 6.4, 0), (13, 1.2, 13), M2.TORRE)] + [M2.viga((a * 5.5, 0, b * 5.5), (a * 5.5, 6, b * 5.5), 1.1, M2.CONC) for a in (-1, 1) for b in (-1, 1)] + [M2.viga((x, 0, z), (x, 21, z), .5, M2.TORREC) for x, z in ((38, 30), (-38, 30))] + [M2.caixa((x, 21.6, z), (3, 1.4, 1), M2.TORREC) for x, z in ((38, 30), (-38, 30))])
# ---------------------------------------------------------------- 5. voo 15 e voo 16
def c_casco42(q):
    """o numero 42 e o recado pintados no aco"""
    def f(t, x):
        if 'd42' not in Pa._c: Pa._c['d42'] = E.textura(M2.tex_letra([('42', 520, 250), ("DON'T", 250, 790), ('PANIC', 250, 1080)], 1024, 1290))
        dia(t, dict(TARDE, sol=(.80, .36, -.48))); t.tempo = x; y0 = 120.; M = T(0, y0, 0) @ R('y', 80 - 2.2 * x); Pa.nave(t, M, abas=(15, 15, 12, 12), letreiro=Pa._c['d42']); t.sombra((0, y0 + 26, 0), 40); Cam((0, (17, y0 + 24, 30), (0, y0 + 28.5, 0), 44), (q.dur + .1, (12, y0 + 22, 21), (0, y0 + 26.6, 0), 40))(t, x)
    return E3(f)
def c_desvia(q, td, te):
    """voo 15: sem combustivel, o Super Heavy desvia para o mar e se perde"""
    def f(t, x):
        dia(t, TARDE, (2400, 9000, .34, .22, 0, 0, .85, 14000, .4, 9000, 0, 0)); t.tempo = x + 4; X = float(rampa(x, (0, 330), (td, 420), (td + 1.6, 760), (te, 1360))); Y = float(rampa(x, (0, 1900), (td, 1150), (te, 150))); th = float(rampa(x, (0, -5), (td, -6), (td + .8, -19), (te, -9))); c = np.array([X, Y, 40.]); M = T(*c) @ R('z', th) @ R('x', 4) @ T(0, -40, 0); s = x - te
        if s < .1: n = 0 if x < td - .4 else 12; Pa.super_heavy(t, M, acesos(n), fuligem=.95, calor=.3); n and fogo_sh(t, M, .9, n)
        explosao(t, s, c - (0, 14, 0), 60, 380, 6, .62, .8, estilhaco=22); t.sombra(c, 60); a = np.array([-105, 46, 128.]); a2 = np.array([-150, 34, 170.]); k = sv(0, te, x); cam = c + mix(a, a2, k) if s < 0 else np.array([1360, 150, 40.]) + a2; al = c + (10, -6, 0) if s < 0 else np.array([1360, 150, 40.]) + (6, 2, 0); tr = 1.4 * math.exp(-max(0, s) * 2) if s > 0 else .25; q_ = lambda p: tr * .4 * np.array([sn(t.tempo * 23 + p), sn(t.tempo * 31 + p * 2), 0]); t.camera(cam, al + q_(1.), 42)
    return E3(f)
def tele_sh(olho, frac=.40, dx=.13):
    """camera parada no chao, com zoom de cobertura: acompanha o Super Heavy caindo e guarda o tamanho dele na tela"""
    o = np.array(olho, float)
    def f(t, x, tr=0.):
        M = booster_cai(t.tempo - 60)[0]; c = (M @ np.array([0, 36, 0, 1.]))[:3]; v = c - o; d = np.linalg.norm(v); fov = min(58., max(2.2, 2 * math.degrees(math.atan(72 / (2 * frac * d))))); r = un(np.cross(v, (0, 1., 0))); u = np.cross(r, v / d); m_ = 2 * d * math.tan(math.radians(fov / 2)); w = .006 * np.array([sn(x * 7.) + .6 * sn(x * 12.3), sn(x * 8.6 + 1) + .6 * sn(x * 14.1)]); t.camera(o, c + r * m_ * (1.78 * dx + w[0]) + u * m_ * w[1], fov)
    return f
def c_espera(q):
    """contagem parada: foguete gelado e vapor vazando no chao"""
    def f(t, x): dia(t, TARDE, (2300, 8000, .5, .22, 30 * x, 0, .85, 14000, .5, 9000, 0, 0)); t.tempo = x + 30; base_toda(t, 60, (55, 55), 6.); pilha(t, gelo=.62); vapores(t, forca=1.1); vapor(t, x + 6, (24, 1, 26), 150, 1.4, 15, (5., 2.5), (.2, 1.6), .62, 6.5, 12, esp=1.3); t.sombra((-8, 70, 0), 125); Cam((0, (158, 9, 152), (2, 64, 0), 45), (q.dur + .1, (138, 7, 134), (3, 66, 0), 46))(t, x)
    return E3(f)
def foguete_sobe(seg):
    """altura e inclinacao do foguete seg segundos depois de sair do chao"""
    s = max(0., seg - .4); h = 2.05 * s * s + .045 * s ** 3; return h, min(24., max(0., (s - 5) * 1.1)), 6.5 * sv(.5, 5., s) + (.02 * s ** 3 if s > 0 else 0)
def cena_decola(t, seg, luz=TARDE, tq=1, motor=True, chao=True, n=1500, fum=True):
    """seg = segundos desde que o foguete se mexe; a ignicao vem 3 s antes"""
    dia(t, luz); t.tempo = seg + 10; h, inc, dx = foguete_sobe(seg); y = YB + h; ig = sv(-3.0, -2.2, seg); M = T(dx, y, 0) @ R('z', -inc); Pa.base(t, tq); Pa.torre(t, y=60, abre=(60, 60), braco_nave=float(rampa(seg, (-6, 8), (-2.5, 92)))); g = np.zeros(33); g[13:] = sv(-3.0, -2.75, seg); g[3:13] = sv(-2.65, -2.4, seg); g[:3] = sv(-2.3, -2.1, seg); pilha(t, gelo=.45 * (1 - .5 * sv(0, 8, seg)), motores=g * .9, M=M)
    if ig > 0: fogo_sh(t, M, .35 + .65 * sv(-3., -1.2, seg), 33)
    if fum and seg > -3.1:
        s = seg + 3.1; fumaca_base(t, s, n, 9.5); fumaca_mesa(t, s, 260); 
        if h > 60: poeira_captura(t, s - 6, n=200, forca=1.2, alt=14, dur=6)
    if h > 40: # rastro
        k = 70; ys = np.linspace(y - 95, max(20, y - 95 - h * .9), k); xs = dx - (y - ys) * math.tan(math.radians(inc)) * .5; rastro(t, np.c_[xs, ys, np.zeros(k)], 8, 22, .42, calor0=1.6)
    vapor(t, seg + 40, (dx + 4.3, y + 66, 1.5), 40, .7, 6, al=.30, sem=3); return M, h
def c_decola(q, ini, cam, treme=.5, vel=1., luz=TARDE, n=1500, segue=0., **k):
    def f(t, x):
        seg = ini + x * vel; M, h = cena_decola(t, seg, luz, n=n, **k); c = (M @ np.array([0, 62, 0, 1.]))[:3]; t.sombra((-6, 70 + min(h, 60) * .4, 0), 135); tr = treme * sv(-3, -1, seg) * (1 / (1 + max(0, h - 60) / 160)); C_ = cam(t, x, tr)
        if segue: o = t.olho; al = mix(o + t.eixos[2] * 200, c + (0, 6, 0), segue * sv(30, 140, h)); t.camera(o, al, 2 * math.degrees(math.atan(1 / t.q.k)))
    return E3(f, bloom=.06)
def c_subida(q, ini=16., cams=None, alt0=0., vel=1.):
    """foguete subindo, camera acompanhando de lado"""
    def f(t, x):
        s = x * vel; dia(t, {**TARDE, 'fogd': 30000.}, (2600, 9000, .34, .20, 0, 0, .85, 14000, .4, 9000, 0, 0)); t.tempo = x + 30; Y = 900 + alt0 + 210 * s + 7 * s * s; X = 300 + 60 * s; inc = 14 + 1.2 * s; M = T(X, Y, 0) @ R('z', -inc) @ R('y', 25); Pa.super_heavy(t, M, np.ones(33) * .7, gelo=.12); Pa.nave(t, M @ T(0, 72.3, 0), abas=(38, 38, 30, 30)); fogo_sh(t, M, 1., 33); d = M[:3, 1]; o = M[:3, 3]; ks = np.linspace(105, 900, 90); rastro(t, o - d * ks[:, None] + np.c_[np.zeros(90), np.zeros(90), np.zeros(90)], 6.5, 34, .50, calor0=1.4); nuvens_baixas(t, 5, 40, 5200, 1700, (220, 560), (900, 0)); c = o + d * 40; t.sombra(c + d * 22, 80); (cams or Cam((0, (150, 26, 190), (0, -12, 0), 46), (q.dur + .1, (120, -34, 200), (-6, -22, 0), 48), treme=.30))(t, x); t.camera(c + t.olho, c + t.olho + t.eixos[2] * 100, 47)
    return E3(f, bloom=.06)
def c_separa(q, ts=1.5, cams=None, vel=1., flip=1.):
    """separacao a quente: a nave liga os motores ainda grudada, sopra e vai embora"""
    cam_ = cams or Cam((0, (-52, 30, 118), (-6, -8, 0), 46), (ts, (-40, 22, 86), (-2, -4, 0), 45), (ts + 1.6, (-46, 26, 96), (2, 0, 0), 46), (q.dur + .1, (-78, 34, 150), (8, 2, 0), 47), treme=.25)
    def f(t, x):
        s = (x - ts) * vel; t.tempo = x + 7; espaco(t, 26.1, -96.2, 100, 66000, quando=T0 + dt.timedelta(seconds=140), exp=.60, csol=(3.6, 3.35, 3.05)); I_ = R('z', -50) @ T(0, -72.3, 0); a = max(0., s - 1.15); sep = 1.4 * a + 2.9 * a * a; fl = max(0., s - 1.7) * flip; Mb = R('z', -50) @ T(0, -2.2 * a, 0) @ T(0, -36, 0) @ R('z', -4.5 * fl ** 1.65) @ T(0, 36, 0) @ T(0, -72.3, 0); Mn = R('z', -50) @ T(0, sep, 0); g = np.zeros(33); lig = 1 - sv(-.55, -.25, s); g[:] = .5 * lig; g[[0, 1, 2, 5, 9]] = .5; Pa.super_heavy(t, Mb, g, fuligem=.55, calor=.2 * sv(0, 1, s)); Pa.nave(t, Mn, sl=np.ones(3) * sv(0, .25, s), vac=np.ones(3) * sv(.05, .3, s), abas=(38, 38, 30, 30)); d = R('z', -50)[:3, 1]
        db = -Mb[:3, 1]; ob = (Mb @ np.array([0, .3, 0, 1.]))[:3]; fogo_vacuo(t, ob, db, 3.6 if lig > .5 else 1.6, 1.3 if lig > .5 else .7, 210 if lig > .5 else 120, .20, ((1., .80, .58), (.95, .50, .32)))
        if s > 0:
            k = sv(0, .2, s); on = (Mn @ np.array([0, .4, 0, 1.]))[:3]; 
            if sep < 9: # fogo sai pelos lados da trelica
                L_ = R('z', -50); f_ = k * (1 - sv(5, 9, sep)); cam_(t, x); vis = np.array(t.q.cam[:3], float) - (on - d * 1.2); vis /= np.linalg.norm(vis)
                for j in range(12): an = j * 30 + 12; v = (L_ @ np.array([cs(math.radians(an)), -.16, sn(math.radians(an)), 0]))[:3]; t.pluma(on - d * 1.2 + v * 4.1, v, .8, .22, 19 + 5 * sn(x * 31 + j), 3.0 * f_ * (1 - .93 * sv(.72, .93, abs(float(v @ vis)))), (1., .84, .62), (1., .48, .24), nesc=2.6, vel=9, sem=.08 * j, ruido=.95)
                t.luz(on - d * 2, np.array([30, 16, 7.]) * f_, 16, .1)
            fogo_vacuo(t, on, -d, 2.5, 1.25 * k, 170, .34, ((.90, .90, 1.), (.50, .56, .98))); g2 = np.random.default_rng(3); n = 90; a_ = np.maximum(0, s - g2.uniform(0, 1.6, n)); v = g2.normal(0, 1, (n, 3)); v -= (v @ d)[:, None] * d * .8; P_ = -d * 2 + v * (4 + 34 * (1 - np.exp(-a_ * 1.4)))[:, None] - d * (a_ * 9)[:, None]; t.tufos.append(np.c_[P_, 4 + 12 * np.sqrt(a_), g2.uniform(0, 6.28, n), .13 * np.exp(-a_ * .8) * (a_ > 0), np.tile([.8, .78, .80], (n, 1)), .30 * np.exp(-a_ * 3.), g2.integers(0, 24, n), np.ones(n)])
        t.sombra((0, 0, 0), 95); cam_(t, x)
    return E3(f, bloom=.065)
def c_cambalhota(q, tl=2.2):
    """o Super Heavy vira e religa os motores para voltar"""
    def f(t, x):
        t.tempo = x + 9; espaco(t, 26.2, -95.6, 100, 88000, quando=T0 + dt.timedelta(seconds=150), exp=.60, csol=(3.6, 3.35, 3.05)); th = float(rampa(x, (0, -120), (tl * .5, -205), (tl + .6, -262), (q.dur + 1, -272))); M = T(0, 0, 0) @ R('z', th) @ T(0, -38, 0); n = 0 if x < tl else 13; Pa.super_heavy(t, M, acesos(n) * .6, fuligem=.6, calor=.2); o = (M @ np.array([0, .3, 0, 1.]))[:3]; d = -M[:3, 1]
        if n: fogo_vacuo(t, o, d, 2.8, 1.3 * sv(tl, tl + .3, x), 190, .26, ((1., .82, .62), (.95, .50, .34)))
        for k, (y, sg) in enumerate(((66, 1), (66, -1), (66, 1))): # jatos frios que ajudam a virar
            if x < tl + .4 and sn(x * 3 + k) > -.2: p_ = (M @ np.array([0, y, sg * 4.6, 1.]))[:3]; v = (M @ np.array([.5 * (1 if k else -1), .1, sg, 0]))[:3]; t.pluma(p_, v, .5, .34, 26, .35, (.9, .95, 1.), (.5, .65, .95), nesc=4, vel=8, sem=.2 * k, ruido=.6)
        Pn = np.array([150 + 46 * x, 96 + 30 * x, -150 - 60 * x]); Mn = T(*Pn) @ R('z', -58); Pa.nave(t, Mn, sl=(1, 1, 1), vac=(1, 1, 1)); fogo_vacuo(t, Pn, -Mn[:3, 1], 2.4, 1.1, 170, .32); t.sombra((0, 0, 0), 60); Cam((0, (-46, 22, 116), (12, 8, 0), 48), (q.dur + .1, (-30, 12, 122), (4, 2, 0), 47), treme=.12)(t, x)
    return E3(f, bloom=.065)
def c_queda_sh(q, ini=-34., vel=1.):
    """caindo em cima da torre: a camera vai junto, olhando para baixo"""
    def f(t, x):
        tau = ini + x * vel; dia(t, {**TARDE, 'fogd': 60000.}, (3000, 9000, .0, .20, 0, 0, .0, 14000, .3, 14000, 0, 0)); t.tempo = x + 3; M, n = booster_cai(tau); h = M[1, 3]; Pa.base(t, 1); Pa.torre(t, y=RAIL, abre=(27, 27), braco_nave=95); Pa.super_heavy(t, M, acesos(n), fuligem=.95, calor=.25); n and fogo_sh(t, M, 1., n); nuvens_baixas(t, 9, 26, 3200, 1500, (150, 380), (1500, -900)); c = (M @ np.array([0, 60, 0, 1.]))[:3]; t.sombra(c - (0, 24, 0), 60); w = np.array([sn(x * 21) * .25, sn(x * 27 + 1) * .25, sn(x * 24 + 2) * .25]); u = x / q.dur; Cam((0, (25, 74, 29), (0, -34, 0), 50), (q.dur + .1, (17, 60, 23), (0, -46, 0), 50))(t, x); o = t.olho.copy(); fr = t.eixos[2].copy(); t.camera(c + o + w * .4, c + o + fr * 100 + w, 52)
    return E3(f)
def c_captura_sh(q, ini, cam, vel=1., luz=TARDE, treme=.2, **k):
    cam = _sb(cam)
    def f(t, x): tau = ini + x * vel; cena_captura_sh(t, tau, luz, **k); cam(t, x, treme * (1 if tau < 0 else math.exp(-tau * 2)) + (.9 * math.exp(-max(0, tau) * 5) if tau > 0 else 0))
    return E3(f, bloom=.06)
def c_captura_nave(q, ini, cam, vel=1., luz=MEIODIA, treme=.15, **k):
    cam = _sb(cam)
    def f(t, x): tau = ini + x * vel; cena_captura_nave(t, tau, luz, **k); cam(t, x, treme * (1 if tau < 0 else math.exp(-tau * 2)) + (.7 * math.exp(-max(0, tau) * 5) if tau > 0 else 0))
    return E3(f, bloom=.06)
# ---------------------------------------------------------------- 6. em orbita
class Globo:
    """a Terra vista de longe, norte para cima. caminho(t) = (lat, lon, altura km, abertura, desloca x, desloca y); pt(lat, lon, h) da o ponto na tela"""
    def __init__(s, caminho, quando=None, sol=None, exp=.62, noite=1.25, fps=30, nuvem=0.): s.cam, s.quando, s.sol, s.exp, s.noite, s.nuv = caminho, quando, sol, exp, noite, nuvem; s.src = E3(s._f, fps); s.k = None
    def _arma(s, t, x):
        la, lo, alt, fov, dx, dy = s.cam(x); alt *= 1000; q = s.quando(x) if callable(s.quando) else s.quando; espaco(t, la, lo, 0, alt, sol=s.sol, quando=q, exp=s.exp, noite=s.noite, giro_nuv=s.nuv, csol=(3.3, 3.2, 3.05)); t.camera((0, 0, 0), (0 + dy, -1, dx), fov, cima=(1, 0, 0)); s.M = base_local(la, lo, 0); s.c = np.array([0, -(RT + alt), 0])
    def _f(s, t, x): t.tempo = x; s._arma(t, x)
    def __call__(s, t): return s.src(t)
    def pts(s, x, lat, lon, h=0.):
        """-> xs, ys, visivel (1920x1080) no instante x"""
        T_ = tela(); s._arma(T_, x); la, lo = np.radians(np.atleast_1d(lat)), np.radians(np.atleast_1d(lon)); e = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1); L_ = e @ s.M; P_ = s.c + L_ * (RT + np.atleast_1d(h)[:, None] * 1000. if np.ndim(h) else RT + h * 1000.); d = P_; r, u, fr = T_.eixos; z = d @ fr; X = ((d @ r) / z * T_.q.k / T_.q.asp * .5 + .5) * W; Y = (.5 - (d @ u) / z * T_.q.k * .5) * H; ds = np.linalg.norm(d, axis=1); v = d / ds[:, None]; b = -(v @ s.c); cc = s.c @ s.c - RT * RT * .9995; disc = b * b - cc; te = -b - np.sqrt(np.maximum(disc, 0)); return X, Y, (disc < 0) | (te > ds - 2000.)
def cg(*ks):
    """caminho liso do globo: chaves (t, lat, lon, alt, fov[, dx, dy])"""
    K_ = [(k[0], list(k[1:]) + [0.] * (7 - len(k))) for k in ks]; return lambda x: rampa(x, *K_)
def c_satelites(q, t0s=1., passo=.85, cams=None, n=24, porta=True, sol=(.38, .70, .60), vel=2.6, exp=.60):
    """a nave solta os satelites um por um"""
    def f(t, x):
        t.tempo = x; espaco(t, -4 + x * .02, -12, 62, 268000, sol=sol, exp=exp); M = R('z', -90) @ R('y', 156) @ T(0, -24, 0); Pa.nave(t, M, porta=1, abas=(15, 15, 12, 12)); 
        for k in range(n):
            a = x - t0s - passo * k
            if a <= 0: continue
            d = vel * a - 3.0 * (1 - math.exp(-a * 1.2)) * .5; t.poe(m('satelite'), M @ T(-(1.5 + d), 35.6 + .02 * a * a, .05 * a) @ R('y', 90) @ R('x', 1.2 * a) @ R('z', .9 * a))
        t.sombra((0, 4, 0), 46); (cams or Cam((0, (-34, 30, 52), (8, 6, 0), 44), (q.dur + .1, (-22, 38, 58), (10, 12, 0), 44)))(t, x)
    return E3(f)
def m(nome, *a): return Pa.m(nome, *a)
def c_nave_orbita(q, cams=None, motor=None, sol=(.45, .60, .66), lat=-6, lon=-25, rumo=118, M0=None, exp=.60, porta=0):
    """nave de dia em orbita; motor = (liga, desliga)"""
    def f(t, x):
        t.tempo = x; espaco(t, lat, lon + x * .05, rumo, 266000, sol=sol, exp=exp); M = (R('z', -88) @ R('y', 160 + x * 1.5) @ T(0, -24, 0)) if M0 is None else M0(x); k = sv(motor[0], motor[0] + .35, x) * (1 - sv(motor[1], motor[1] + .3, x)) if motor else 0; Pa.nave(t, M, sl=(k, 0, 0), abas=(20, 20, 20, 20), porta=porta)
        if k > 0: xz = Pa.VS[0]; o = (M @ np.array([xz[0], .8, xz[1], 1.]))[:3]; fogo_vacuo(t, o, -M[:3, 1], .75, 1.15 * k, 84, .36); t.luz(o - M[:3, 1] * 5, np.array([7, 6.5, 8]) * k, 9, .1)
        t.sombra((0, 0, 0), 46); (cams or Cam((0, (-58, 22, 60), (-6, -2, 0), 45), (q.dur + .1, (-44, 26, 64), (-2, -1, 0), 45)))(t, x)
    return E3(f, bloom=.06)
def c_desorbita(q, liga, desliga):
    """do lado escuro da Terra, a nave vai de costas e freia com um motor"""
    def f(t, x):
        t.tempo = x + 4; espaco(t, -30 + x * .03, 71 + x * .06, 78, 268000, quando=T0 + dt.timedelta(hours=21, minutes=35, seconds=27), exp=1.05, noite=1.5); M = R('z', 86) @ R('y', 200) @ T(0, -24, 0); k = sv(liga, liga + .3, x) * (1 - sv(desliga, desliga + .25, x)); Pa.nave(t, M, sl=(k, 0, 0), abas=(20, 20, 20, 20)); xz = Pa.VS[0]; o = (M @ np.array([xz[0], .8, xz[1], 1.]))[:3]; t.luz((-20, 70, 90), (.55, .62, .85), 90, 0)
        if k > 0: fogo_vacuo(t, o, -M[:3, 1], .75, 1.2 * k, 96, .36, ((.86, .88, 1.), (.46, .52, .98))); t.luz(o - M[:3, 1] * 4, np.array([9, 8.6, 11.]) * k, 10, .1)
        Cam((0, (26, 20, 74), (4, 0, 0), 46), (q.dur + .1, (8, 14, 66), (6, 0, 0), 46))(t, x)
    return E3(f, bloom=.07)
def c_vira(q, tg=2.4):
    """vira a barriga para a frente e o ar comeca a brilhar"""
    def f(t, x):
        t.tempo = x + 2; espaco(t, 14, -170 + x * .05, 88, 118000, sol=(.62, .30, .72), exp=.60); a = sv(.2, tg + .4, x); M = R('z', 86 - (86 + 26) * a) @ R('y', 200 * (1 - a)) @ T(0, -22, 0); g = sv(tg, q.dur, x); Pa.nave(t, M, calor=.42 * g, abas=(34, 34, 32, 32))
        if g > 0: plasma(t, M, (-1, .10, 0), .30 * g, .8)
        t.sombra((0, 0, 0), 46); Cam((0, (30, 14, 82), (0, 0, 0), 45), (q.dur + .1, (56, -8, 74), (-4, 1, 0), 45))(t, x)
    return E3(f, bloom=.065)
def c_telhas(q, calor=(.35, .80)):
    """rente as telhas, com o fogo passando"""
    def f(t, x):
        t.tempo = x + 6; espaco(t, 24, -150 + x * .05, 95, 72000, sol=(.30, .62, .72), exp=.58); M = R('z', -28) @ T(0, -22, 0); u = x / q.dur; ca = calor[0] + (calor[1] - calor[0]) * sv(0, q.dur * .8, x); Pa.nave(t, M, calor=ca, abas=(34, 34, 32, 32), soltas=0); v = un((-1, .10, 0)); y = 8 + 20 * u; pz = lambda a, b, c: (M @ np.array([a, b, c, 1.]))[:3]
        for k in range(7): b = y - 9 + k * 3.4; t.pluma(pz(5.2, b, 2.2), un(v + (0, 0, .55)), 1.5, .10, 15, .22 + .30 * ca, (1., .64, .42), (.98, .26, .40), nesc=3, vel=7, sem=.17 * k, ruido=1.05)
        g = np.random.default_rng(3); n = 46; a = (g.random(n) + x * 1.4 * g.uniform(.7, 1.3, n)) % 1.; P_ = pz(5.0, y, 1.5) + np.outer(a * 26 - 4, un(v + (0, 0, .5))) + g.normal(0, 1, (n, 3)) * (.5, 4.5, 1.6); t.tufos.append(np.c_[P_, .035 + .05 * g.random(n), a * 9, .9 * np.ones(n), np.tile([.5, .3, .2], (n, 1)), 9 * (1 - a), g.integers(0, 24, n), np.ones(n)]); c = pz(4.5, y, 0); t.camera(pz(13.5, y - 8.5, 9.5), pz(4.3, y + 2.5, .6), 42); q_ = sn(t.tempo * 40) * .02; t.camera(t.olho + (0, q_, 0), t.olho + t.eixos[2] * 10, 42)
    return E3(f, bloom=.065)
ANG_ABA = -22
def c_aba_2024(q):
    """voo 4: a aba da frente quase derreteu"""
    def f(t, x):
        t.tempo = x + 3; espaco(t, -18, 80 + x * .05, 95, 58000, sol=(-.10, .50, .86), exp=.60); u = x / q.dur; i = min(4, int(u * 5)); M = R('z', -24) @ T(0, -40, 0); Pa.nave(t, M, calor=.55, abas=(34, 34, 200, 200)); B_ = M @ R('y', -116) @ T(4.32, 40., 0) @ R('z', 13.5) @ R('y', ANG_ABA); t.poe(m2('aba_roida', .16 + .13 * i), B_, {4: 1.05, 3: 6}); v = un((-1, .10, 0)); o = (B_ @ np.array([1.3, 1.6, 0, 1.]))[:3]
        for k in range(4): t.pluma(o + np.array([.3, -.9 + .9 * k, .1]), un(v + (0, .05 * k, .12)), .55, .09, 15, 1.1 + .5 * u, (1., .82, .52), (1., .38, .16), nesc=1.8, vel=8, sem=.21 * k, ruido=1.05)
        g = np.random.default_rng(7); n = 70; a = (g.random(n) + x * 1.1 * g.uniform(.7, 1.3, n)) % 1.; P_ = o + np.outer(a * 20, v) + g.normal(0, 1, (n, 3)) * (.4 + 1.8 * a)[:, None]; t.tufos.append(np.c_[P_, .04 + .07 * g.random(n), a * 9, .95 * np.ones(n), np.tile([.5, .3, .2], (n, 1)), 11 * (1 - a) ** 1.3, g.integers(0, 24, n), np.ones(n)]); t.luz(o + (.5, 0, 1.5), (7, 3.2, 1.3), 4, .1); c = (B_ @ np.array([1.5, 2.6, 0, 1.]))[:3]; w = .05 * np.array([sn(x * 37), sn(x * 43), 0]); t.camera(c + (7.5 - u, .6, 15.5) + w, c + (-1.6, .1, 0) + w, 40)
    return E3(f, bloom=.065)
def c_duas_telhas(q, ta=.8):
    """de volta, pendurada: a camera passa rente e mostra onde faltam duas telhas"""
    def f(t, x):
        tau = 30 + x; cena_captura_nave(t, tau, MEIODIA, poeira=False); yb = Y_NV - .45
        def pt(ix, iy, d, dy=0, da=0): a = ix * .295 / 4.5 + da; r = 4.55 + d; return np.array([r * cs(a), yb + iy * .295 * .866 + dy, r * sn(a)])
        A, B_ = pt(12, 58, 0), pt(-9, 21, 0); a1, b1 = pt(12, 58, 7.5, -1.5, .15), pt(-9, 21, 6.5, -1.2, .2); Cam((0, tuple(pt(12, 58, 26, -9, .5)), tuple(A + (0, -3, 0)), 44), (q.dur * .42, tuple(a1), tuple(A), 34), (q.dur * .58, tuple(pt(12, 58, 7.2, -1.8, .13)), tuple(A), 34), (q.dur * .92, tuple(b1), tuple(B_), 34), (q.dur + .1, tuple(b1), tuple(B_), 33))(t, x)
    s = E3(f); yb = Y_NV - .45; s.alvo = [np.array([4.56 * cs(i * .295 / 4.5), yb + j * .295 * .866, 4.56 * sn(i * .295 / 4.5)]) for i, j in ((12, 58), (-9, 21))]; return s
def c_manha_tira(q, ts=1.2, tg=3.6, td=7.4, ta=8.2):
    """de manha: a torre gira, desce o Super Heavy no chao e fica de bracos livres"""
    def f(t, x):
        dia(t, AMANHECE, (2400, 8000, .42, .22, 90 * x, 0, .85, 14000, .55, 9000, 0, 0)); t.tempo = x; fi = float(rampa(x, (0, 0), (ts, 0), (tg, 78), (td, 78))); y0 = float(rampa(x, (0, Y_SH), (tg - .3, Y_SH), (td, 3.2))); rl = y0 - Y_SH + RAIL; ab = float(rampa(x, (0, .6), (td + .1, .6), (ta, 24))); rl2 = rl if x < ta else float(rampa(x, (ta, rl), (ta + 3, 124))); fi2 = fi if x < ta + .3 else float(rampa(x, (ta + .3, 78), (ta + 2.6, 0))); a = math.radians(fi); D_ = -Mo.XP; Pa.base(t, 1); Pa.torre(t, y=rl2, abre=(fi2 + ab, -fi2 + ab), braco_nave=95); Pa.super_heavy(t, T(Mo.XP + D_ * cs(a), y0, D_ * sn(a)) @ R('y', -fi), fuligem=.85); y0 < 3.4 and t.poe(m2('mesinha'), T(Mo.XP + D_ * cs(a), -4.0, D_ * sn(a))); t.sombra((-8, 60, 0), 118); Cam((0, (132, 30, 128), (-6, 82, 0), 49), (q.dur + .1, (116, 36, 120), (-8, 70, 0), 51))(t, x)
    return E3(f)
def c_abastece(q):
    """duas naves lado a lado, uma abastecendo a outra, com a Lua no fundo"""
    def f(t, x):
        t.tempo = x; espaco(t, 12, 40 + x * .05, 80, 300000, sol=(-.42, .55, .72), exp=.62); g = 9.8 + 9 * (1 - sv(-.5, 2.2, x)); I_ = R('z', -84); Pa.nave(t, I_ @ T(0, -24, 0) @ R('y', 0), abas=(15, 15, 12, 12), soltas=0); Pa.nave(t, I_ @ T(-g, -24, 0) @ R('y', 180), abas=(15, 15, 12, 12), soltas=0) if False else Pa.nave(t, I_ @ T(0, -24, 0) @ T(-g, 0, 0) @ R('y', 180), abas=(15, 15, 12, 12), soltas=0)
        for y in (6, 22): 
            if g < 10.4: t.poe(Pa.m('sino'), I_ @ T(-g / 2, y - 24, 0) @ S((.6, .5, .6)), semsombra=1)
        t.poe(m2('lua'), T(260, 150, -520) @ R('y', 200) @ S(62)); t.sombra((0, 4, 0), 48); Cam((0, (-60, 30, 74), (6, 9, 0), 45), (q.dur + .1, (-48, 22, 80), (10, 11, 0), 45))(t, x)
    return E3(f)
def c_lua(q):
    """a Lua de perto"""
    def f(t, x): t.zera(); t.ceu(sol=(-.72, .30, .62), csol=(3.3, 3.2, 3.05), zen=(0, 0, 0), hor=(0, 0, 0), amb=(.004, .004, .005), fogd=0, exp=.62); q_ = t.q; q_.fundo = 1; q_.terra[:] = [0, -9e9, 0, 6.4e6, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]; q_.estrela = 1.; terra_tex(t); t.tempo = x; t.poe(m2('lua'), R('y', 200 + 1.5 * x) @ S(10)); Cam((0, (6, 3, 30), (4, 0, 0), 46), (q.dur + .1, (3, 2, 25), (3, 0, 0), 46))(t, x)
    return E3(f)
def c_pendurada(q, quem='nave', tau0=5., cam=None, luz=None):
    def f(t, x): (cena_captura_nave if quem == 'nave' else cena_captura_sh)(t, tau0 + x, luz or (MEIODIA if quem == 'nave' else TARDE)); _sb(cam or Cam((0, (88, 60, 92), (-4, 88, 0), 44), (q.dur + .1, (70, 96, 84), (-4, 90, 0), 42)))(t, x)
    return E3(f)
