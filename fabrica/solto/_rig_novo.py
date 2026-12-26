# ------------------------------------------------------------------ corpo: esqueleto articulado
# quadril -> cintura -> peito -> pescoco -> cabeca; ombro -> cotovelo -> punho -> mao (com dedos);
# quadril -> joelho -> tornozelo -> pe (cinematica inversa: o pe fica plantado e o joelho dobra sozinho).
# As poses mudam com mola, cada junta no seu tempo (o tronco puxa, o cotovelo e a mao vem atras), e por cima
# entram as camadas vivas: respiracao, troca do peso de uma perna pra outra, gestos no ritmo da fala (batida
# nas palavras fortes), boca pelo volume real da voz, cabelo e roupa balancando atrasados.
import zlib

LONGAS = ("toga", "manto", "papal", "habito", "vestido", "camisola", "moderna_vestido")
_LUZ = (0.38, -0.92)          # luz de cima e um pouco da frente (o x vira com o lado que o boneco olha)


def _seg(p, ang_graus, comp, f):
    a = math.radians(ang_graus)
    return (p[0] + f * math.sin(a) * comp, p[1] + math.cos(a) * comp)


def _hash01(i, s):
    x = (int(i) * 374761393 + int(s) * 668265263 + 1442695041) & 0xffffffff
    x = ((x ^ (x >> 13)) * 1274126177) & 0xffffffff
    x ^= x >> 16
    return (x & 0xffffff) / 16777216.0


def ruido(t, freq, s):
    """ruido suave em [-1, 1]: o movimento nunca repete igual (seno puro fica mecanico)"""
    x = t * freq
    i = math.floor(x)
    fr = x - i
    k = fr * fr * fr * (fr * (fr * 6 - 15) + 10)
    a, b = _hash01(i, s), _hash01(i + 1, s)
    return (a + (b - a) * k) * 2.0 - 1.0


def suave5(x):
    x = max(0.0, min(1.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)


def mola(s, zeta=0.65, wn=7.0):
    """resposta de mola amortecida: sai devagar, acelera, passa um pouquinho do ponto e assenta"""
    if s <= 0:
        return 0.0
    if s >= 2.4:
        return 1.0
    wd = wn * math.sqrt(max(1e-6, 1 - zeta * zeta))
    e = math.exp(-zeta * wn * s)
    return 1.0 - e * (math.cos(wd * s) + zeta * wn / wd * math.sin(wd * s))


def _curva(s, zeta, antecipa=0.0):
    """com antecipacao: antes de um gesto grande o membro recua um pouco (como gente de verdade)"""
    if antecipa > 0:
        pre = antecipa * math.sin(math.pi * s / 0.30) if 0 < s < 0.30 else 0.0
        return mola((s - 0.12) / 0.88, zeta) - pre
    return mola(s, zeta)


#            atraso  duracao  amortecimento
_JUNTAS = ((0.00, 0.62, 0.85),    # 0 inclinacao do tronco
           (0.02, 0.55, 0.75),    # 1 cabeca
           (0.05, 0.62, 0.70),    # 2 ombro de tras
           (0.11, 0.62, 0.62),    # 3 cotovelo de tras
           (0.03, 0.60, 0.70),    # 4 ombro da frente
           (0.09, 0.60, 0.60),    # 5 cotovelo da frente
           (0.15, 0.55, 0.50),    # 6 punho de tras
           (0.13, 0.55, 0.50),    # 7 punho da frente
           (0.00, 0.50, 0.75),    # 8 ombros (encolher / cair), em u
           (0.00, 0.45, 0.80))    # 9 agachar, em u

# punho (dobra da mao) de tras / da frente, ombros, agachar: o que a tabela de poses antiga nao tinha
_EXTRA = {
    "parado": (-8, -8, 0.0, 0.0), "falar": (-8, -24, 0.0, 0.0), "apontar": (-8, 0, 0.0, 0.0),
    "apontar_ceu": (-8, 0, 0.02, 0.0), "decretar": (-8, -32, 0.02, 0.0), "surpreso": (-28, -28, 0.05, 0.0),
    "chocado": (-30, -30, 0.07, 0.0), "pensar": (-10, 24, 0.0, 0.0), "comemorar": (0, 0, 0.04, 0.0),
    "duvida": (-38, -38, 0.07, 0.0), "bravo": (8, 8, 0.03, 0.02), "malicia": (18, 18, 0.01, 0.0),
    "rezar": (0, 0, 0.0, 0.0), "ler": (8, 8, 0.0, 0.0), "rir": (-10, -16, 0.02, 0.0), "cruzar": (0, 0, 0.0, 0.0),
    "placa": (0, 0, 0.03, 0.0), "acenar": (-8, -10, 0.02, 0.0), "triste": (-4, -4, -0.05, 0.02),
    "andar": (-8, -8, 0.0, 0.0), "correr": (0, 0, 0.0, 0.03),
}
_MAO_EXTRA = {"acenar": (None, "aceno")}

# quanto o peso troca de perna quando o boneco esta parado (0 = nada) e como ele gesticula falando
CALMAS = {"parado": 1.0, "falar": 1.0, "pensar": 0.8, "duvida": 0.8, "ler": 0.8, "cruzar": 1.0, "malicia": 0.7,
          "decretar": 0.5, "apontar": 0.6, "apontar_ceu": 0.5, "triste": 0.6, "rezar": 0.5, "acenar": 0.4,
          "surpreso": 0.3, "bravo": 0.3, "placa": 0.4, "rir": 0.3}
GESTO = {"parado": "livre", "falar": "fala", "decretar": "braco", "apontar": "braco", "apontar_ceu": "braco",
         "duvida": "ombros", "malicia": "maos", "bravo": "punho", "acenar": "nada", "comemorar": "nada",
         "correr": "nada", "andar": "nada"}


def _alvo(acao):
    p = _pose(acao)
    ex = _EXTRA.get(acao, (-6, -6, 0.0, 0.0))
    mt, mf = p[6], p[7]
    if acao in _MAO_EXTRA:
        a, b = _MAO_EXTRA[acao]
        mt, mf = a or mt, b or mf
    return [p[0], p[1], p[2], p[3], p[4], p[5], ex[0], ex[1], ex[2], ex[3]], mt, mf


def _linha(ator):
    """linha do tempo das acoes (inclui a volta para 'depois' quando a acao tem 'ate')"""
    segs = ator.get("_segs")
    if segs is None:
        acoes = sorted(ator.get("acoes") or [{"t": 0, "acao": "parado"}], key=lambda a: a["t"])
        segs = []
        for i, a in enumerate(acoes):
            prox = acoes[i + 1]["t"] if i + 1 < len(acoes) else 1e9
            segs.append((a["t"], a["acao"], a, False))
            if "ate" in a and a["ate"] < prox:
                segs.append((a["ate"], a.get("depois", "parado"), a, True))
        ator["_segs"] = segs
    return segs


def _misturar(de, para, dt):
    out = []
    for j, (atr, dur, z) in enumerate(_JUNTAS):
        dlt = para[j] - de[j]
        if dlt == 0:
            out.append(para[j])
            continue
        ant = 0.07 if (j in (0, 2, 4) and abs(dlt) > 45) else 0.0
        out.append(de[j] + dlt * _curva((dt - atr) / dur, z, ant))
    return out


def _k_mao(dt):
    return mola((dt - 0.13) / 0.55, 0.5)


def _pose_mista(ator, t):
    """pose de cada junta no instante t; se a acao muda no meio de uma transicao, parte de onde o corpo esta"""
    segs = _linha(ator)
    v, mt, mf = _alvo(segs[0][1])
    de = para = v
    maos_de = maos_para = (mt, mf)
    tc = -10.0
    atual, anterior = segs[0], None
    for sg in segs[1:]:
        if sg[0] > t:
            break
        dt = sg[0] - tc
        de = _misturar(de, para, dt)
        maos_de = maos_para if _k_mao(dt) >= 0.5 else maos_de
        para, mt, mf = _alvo(sg[1])
        maos_para = (mt, mf)
        tc = sg[0]
        anterior, atual = atual, sg
    dt = t - tc
    return _misturar(de, para, dt), (maos_para if _k_mao(dt) >= 0.5 else maos_de), atual, anterior, dt


def _caminhada(ator, t, u):
    """posicao x; durante andar/correr devolve tambem a distancia percorrida (a passada vem da distancia,
    entao o pe plantado nao escorrega no chao)"""
    acoes = sorted(ator.get("acoes") or [], key=lambda a: a["t"])
    x = ator.get("x", 960)
    for a in acoes:
        if a["acao"] in ("andar", "correr") and "para" in a:
            ini, fim = a["t"], a.get("ate", a["t"] + 2.0)
            x0, x1 = x, a["para"]
            if t >= fim:
                x = x1
                continue
            if t > ini:
                x = lerp(x0, x1, suave((t - ini) / max(0.01, fim - ini)))
                D = abs(x1 - x0)
                corre = a["acao"] == "correr"
                v_pico = 1.5 * D / max(0.01, fim - ini)
                S = (min(max(v_pico / 3.6, 1.0 * u), 2.4 * u) if corre else min(max(v_pico / 2.5, 0.6 * u), 1.45 * u))
                return x, {"d": abs(x - x0), "D": D, "S": S, "dir": 1 if x1 >= x0 else -1, "corre": corre}
            break
        elif a["acao"] == "pular_para" and t >= a["t"]:
            x = a["para"]
    return x, None


def _marcha(cam, u):
    """ciclo de passada: apoio (pe plantado), impulso (calcanhar sobe), balanco (pe passa por baixo e desce)"""
    d, D, S, corre = cam["d"], cam["D"], cam["S"], cam["corre"]
    phi = d / (2 * S)
    g = suave(min(1.0, d / (0.6 * S), (D - d) / (0.6 * S)))
    est = 0.38 if corre else 0.60
    h = (0.30 if corre else 0.15) * u
    pes = []
    for off in (0.5, 0.0):                         # pe de tras, pe da frente
        c = phi + off
        fr = c - math.floor(c)
        if fr < est:
            rel = est * S - fr * 2 * S
            lift = 0.0
            rot = -8 * (1 - suave(fr / (0.25 * est))) + 24 * suave((fr - 0.55 * est) / (0.45 * est))
        else:
            q = (fr - est) / (1 - est)
            rel = est * S + 2 * S * suave(q) - fr * 2 * S
            lift = h * math.sin(math.pi * q)
            rot = lerp(24, -8, suave(q))
        pes.append((rel, lift, rot))
    if corre:
        bob = 0.10 * u * math.cos(4 * math.pi * (phi - est / 2))
    else:
        bob = 0.045 * u * math.cos(4 * math.pi * phi)
    sA = max(-1.3, min(1.3, pes[1][0] / (est * S)))
    return pes, bob * g, g, sA


def _peso(t, s):
    """o peso do corpo passa de uma perna pra outra de tempos em tempos (e fica um tempo em cada)"""
    per = 4.4
    y = t / per + _hash01(3, s)
    i = math.floor(y)
    fr = y - i

    def val(k):
        return (0.45 + 0.55 * _hash01(k, s + 7)) * (1 if k % 2 else -1)
    return val(i - 1) + (val(i) - val(i - 1)) * suave5(fr / 0.32)


# ------------------------------------------------------------------ fala: boca pela voz e gestos no ritmo
_ENV = None
_ENV_FPS = 100.0


def carregar_envelope(caminho):
    global _ENV
    try:
        _ENV = np.load(caminho).astype(np.float32)
    except Exception:
        _ENV = None


def _boca(ator, t, sem):
    falas = ator.get("falas")
    if not falas:
        return 0.0
    if not any(a - 0.05 <= t <= b + 0.08 for a, b in falas):
        return 0.0
    if _ENV is not None and "_t0" in ator:
        i = (t + ator["_t0"]) * _ENV_FPS
        i0 = int(i)
        if 0 <= i0 < len(_ENV) - 1:
            fr = i - i0
            v = float(_ENV[i0] * (1 - fr) + _ENV[i0 + 1] * fr)
            return v if v > 0.10 else 0.0
        return 0.0
    return boca_falando(t, falas, sem)


def _energia_fala(t, falas):
    e = 0.0
    for a, b in falas or ():
        if a - 0.4 <= t <= b + 1.0:
            e = max(e, min(suave((t - a + 0.22) / 0.38), 1.0 - suave((t - b - 0.12) / 0.6)))
    return e


def _duas_maos(ator, t):
    """frases longas: a outra mao entra no gesto de vez em quando"""
    v = 0.0
    for a, b in ator.get("falas") or ():
        if b - a > 2.2 and a + 0.6 <= t <= b + 0.5:
            v = max(v, 0.5 + 0.5 * ruido(t, 0.25, int(a * 10) + 5))
    return max(0.0, min(1.0, (v - 0.35) / 0.4))


def _batidas(ator, t):
    """batida do gesto: a mao desce rapido na palavra forte e volta devagar"""
    bt = ator.get("_bt")
    if bt is None:
        bt = []
        pal = ator.get("_pal")
        if pal:
            ult = -9.0
            for w, a, b in pal:
                n = sum(ch.isalpha() for ch in w)
                if n >= 4 and a - ult >= 0.36:
                    bt.append((a, 1.0 if n >= 7 else 0.72))
                    ult = a
        else:
            for a, b in ator.get("falas") or ():
                k = a + 0.12
                while k < b - 0.15:
                    bt.append((k, 0.8))
                    k += 0.58
        ator["_bt"] = bt
    v = 0.0
    for tb, amp in bt:
        tau = t - tb + 0.10
        if 0.0 < tau < 0.9:
            x = tau / 0.12
            v = max(v, amp * x * math.exp(1.0 - x))
    return v


def _dinamica(acao, dt, t, sem):
    """movimento proprio de cada acao (pulo de comemoracao, susto, risada, aceno...) somado a pose"""
    d = {}
    if acao == "comemorar":
        c = (dt % 0.78) / 0.78
        if c < 0.18:
            dy = 0.20 * suave(c / 0.18)                               # agacha
        elif c < 0.30:
            dy = 0.20 - 0.50 * suave((c - 0.18) / 0.12)               # impulso
        elif c < 0.62:
            dy = -0.30 - 0.24 * math.sin(math.pi * (c - 0.30) / 0.32)  # no ar
        elif c < 0.72:
            dy = -0.30 + 0.48 * suave((c - 0.62) / 0.10)              # aterrissa (amortece)
        else:
            dy = 0.18 * (1 - suave((c - 0.72) / 0.28))                 # levanta
        no_ar = max(0.0, -dy - 0.05)
        d["dy"] = dy
        d["pe_lift"] = no_ar * 0.65
        d["pe_rot"] = 18 * min(1.0, no_ar / 0.2)
        d["lean"] = 7 * max(0.0, dy) / 0.2 - 4 * max(0.0, -dy) / 0.5
        d["cab"] = -6 * max(0.0, -dy) / 0.5
        pump = math.sin(2 * math.pi * c - 0.6)
        d["om_t"], d["om_f"] = -8 * pump, 8 * pump
    elif acao == "chocado":
        hop = math.sin(math.pi * dt / 0.40) if dt < 0.40 else 0.0
        d["dy"] = -0.26 * hop
        d["pe_lift"] = 0.14 * hop
        d["pe_rot"] = 10 * hop
        d["lean"] = -7 * hop
        if dt > 0.35:
            d["tremor"] = 0.010 * math.sin(t * 46) * min(1.0, (dt - 0.35) / 0.3)
        d["sh"] = 0.03
    elif acao == "surpreso":
        hop = math.sin(math.pi * dt / 0.30) if dt < 0.30 else 0.0
        d["dy"] = -0.07 * hop
        d["pe_lift"] = 0.03 * hop
        d["lean"] = -4 * hop
        d["cab"] = -3 * hop
    elif acao == "bravo":
        pisa = math.sin(math.pi * dt / 0.24) if dt < 0.24 else 0.0
        d["dy"] = 0.07 * pisa
        d["co_f"] = 5 * math.sin(t * 15 + sem)
        d["co_t"] = 4 * math.sin(t * 15 + sem + 1.3)
        d["tremor"] = 0.006 * math.sin(t * 40)
    elif acao == "rir":
        b = abs(math.sin(t * 8.6))
        d["dy"] = 0.022 * b
        d["sh"] = 0.03 * b
        d["cab"] = -4 + 3 * math.sin(t * 8.6)
        d["lean"] = -3 + 1.5 * b
    elif acao == "triste":
        d["cab"] = 2 * ruido(t, 0.25, sem + 33)
    elif acao == "pensar":
        d["cab"] = 3 * ruido(t, 0.3, sem + 31)
        d["co_f"] = 4 * ruido(t, 0.5, sem + 32)
    elif acao == "duvida":
        d["sh"] = 0.02 * ruido(t, 0.6, sem + 34)
    elif acao == "acenar":
        w = 2 * math.pi * 1.7 * dt
        amp = min(1.0, dt / 0.35)
        d["co_f"] = 24 * math.sin(w) * amp
        d["pu_f"] = 26 * math.sin(w - 1.1) * amp
        d["om_f"] = 3 * math.sin(w + 0.5) * amp
    elif acao == "malicia":
        w = t * 7.2
        d["co_t"] = 7 * math.sin(w)
        d["co_f"] = 7 * math.sin(w + math.pi)
        d["sh"] = 0.015 * math.sin(w)
    elif acao == "placa":
        d["dy"] = 0.015 * math.sin(t * 5.5)
        d["om_t"] = d["om_f"] = 2.5 * math.sin(t * 5.5 + 0.5)
    elif acao == "ler":
        d["cab"] = 2.0 * ruido(t, 0.6, sem + 41)
    elif acao in ("decretar", "apontar", "apontar_ceu"):
        d["om_f"] = 1.5 * ruido(t, 0.5, sem + 42)
    return d


def _grav(om):
    """braco solto (pendurado) fica a prumo mesmo com o tronco inclinado"""
    if om < -15 or om > 30:
        return 0.0
    return max(0.0, min(1.0, (30 - om) / 12))


def estado_rig(ator, t):
    """tudo o que o boneco faz no instante t: pose misturada + camadas vivas + caminhada + pes no chao"""
    E = ator.get("escala", 1.0)
    u = 64 * E
    sem = ator.get("_sem")
    if sem is None:
        sem = zlib.crc32(str(ator.get("id", "x")).encode()) & 0xffff
        ator["_sem"] = sem
    vec, (mt, mf), sg, ant, dts = _pose_mista(ator, t)
    inc, cab, om_t, co_t, om_f, co_f, pu_t, pu_f, sh, ag = vec
    _, acao, ac, depois = sg
    f = ac.get("olha") or ator.get("olha", 1)
    if depois:
        exp = ac.get("exp_depois") or ator.get("exp") or "normal"
    else:
        exp = ac.get("exp") or ator.get("exp") or EXPRESSAO_PADRAO.get(acao, "normal")
    x, cam = _caminhada(ator, t, u)
    if cam is None and acao in ("andar", "correr"):
        acao_corpo = "parado"
    else:
        acao_corpo = acao
    chao = ator.get("chao", CHAO)
    pdx = pdy = prot = tilt = 0.0
    # respiracao (peito sobe, ombros sobem, cabeca levanta de leve)
    br = math.sin(2 * math.pi * t / (4.6 if acao == "triste" else 3.7) + sem * 0.37)
    resp = 0.011 * br
    sh += 0.012 * br
    cab += -0.6 * br
    # nunca congelado: cabeca e tronco com micro-movimento
    cab += 1.5 * ruido(t, 0.32, sem + 11) + 0.6 * ruido(t, 1.15, sem + 12)
    inc += 0.7 * ruido(t, 0.22, sem + 13)
    om_t += 1.8 * ruido(t, 0.45, sem + 14)
    om_f += 1.8 * ruido(t, 0.40, sem + 15)
    co_t += 2.5 * ruido(t, 0.50, sem + 16)
    co_f += 2.5 * ruido(t, 0.55, sem + 17)
    # troca de peso entre as pernas (quadril vai pro lado da perna de apoio, ombros inclinam ao contrario)
    w = _peso(t, sem) * (CALMAS.get(acao_corpo, 0.0) if cam is None else 0.0)
    pdx += 0.055 * u * w
    prot += -2.4 * w
    tilt += 1.8 * w
    cab += -0.8 * w
    pdy += 0.012 * u * abs(w)
    # movimento proprio da acao (e o da acao anterior sumindo aos poucos, sem corte seco)
    dn = dict(_dinamica(acao_corpo, dts, t, sem))
    if ant is not None and dts < 0.4:
        k = 1.0 - suave(dts / 0.35)
        for kk, vv in _dinamica(ant[1], t - ant[0], t, sem).items():
            dn[kk] = dn.get(kk, 0.0) + vv * k
    pdy += dn.get("dy", 0.0) * u + ag * u
    inc += dn.get("lean", 0.0)
    cab += dn.get("cab", 0.0)
    om_t += dn.get("om_t", 0.0)
    om_f += dn.get("om_f", 0.0)
    co_t += dn.get("co_t", 0.0)
    co_f += dn.get("co_f", 0.0)
    pu_t += dn.get("pu_t", 0.0)
    pu_f += dn.get("pu_f", 0.0)
    sh += dn.get("sh", 0.0)
    tremor = dn.get("tremor", 0.0) * u
    if ac.get("tremer"):
        tremor += 0.012 * u * math.sin(t * 46)
    lift_pe = dn.get("pe_lift", 0.0) * u
    rot_pe = dn.get("pe_rot", 0.0)
    # fala: boca no volume da voz; gesto com batida nas palavras fortes e cabeca acompanhando
    falas = ator.get("falas") or ()
    abre = _boca(ator, t, sem)
    G = _energia_fala(t, falas)
    modo = GESTO.get(acao_corpo, "cabeca")
    if G > 0 and modo != "nada":
        bat = _batidas(ator, t) * G
        segura = ator.get("segura")
        if modo == "livre" and mf == "aberta":
            om_f = lerp(om_f, 30 + 8 * ruido(t, 0.35, sem + 21), G)
            co_f = lerp(co_f, 74 + 12 * ruido(t, 0.45, sem + 22), G)
            pu_f = lerp(pu_f, -26, G)
            om_f += 5 * bat
            co_f -= 16 * bat
            pu_f += 12 * bat
            if G > 0.5 and not segura:
                mf = "palma"
            G2 = G * _duas_maos(ator, t)
            if G2 > 0 and mt == "aberta":
                om_t = lerp(om_t, 20 + 6 * ruido(t, 0.3, sem + 23), G2)
                co_t = lerp(co_t, 56 + 10 * ruido(t, 0.4, sem + 24), G2)
                co_t -= 10 * bat * G2
        elif modo == "fala":
            om_f += 4 * ruido(t, 0.35, sem + 25) * G + 5 * bat
            co_f += 8 * ruido(t, 0.45, sem + 26) * G - 16 * bat
            pu_f += 12 * bat
            co_t -= 6 * bat
            if mf == "aberta" and not segura:
                mf = "palma"
        elif modo == "braco":
            om_f += 4 * bat
            co_f -= 6 * bat
            pu_f += 6 * bat
        elif modo == "ombros":
            sh += 0.035 * bat
            co_t -= 6 * bat
            co_f -= 6 * bat
        elif modo == "maos":
            co_t -= 6 * bat
            co_f -= 6 * bat
        elif modo == "punho":
            co_f -= 14 * bat
        cab += 3.2 * bat
        inc += 1.0 * bat
    # caminhada / corrida: bracos balancam ao contrario das pernas, corpo sobe e desce
    pes_rel, sA, g_m = None, 0.0, 0.0
    if cam is not None:
        pes_rel, bob, g_m, sA = _marcha(cam, u)
        pdy += bob
        lean_m = (12 if cam["corre"] else 4) * g_m
        inc += lean_m
        cab -= 0.5 * lean_m
        amp = 40 if cam["corre"] else 24
        om_f += -amp * g_m * sA
        om_t += amp * g_m * sA
        if cam["corre"]:
            co_f = lerp(co_f, 100, g_m)
            co_t = lerp(co_t, 100, g_m)
        else:
            co_f += 10 * g_m * max(0.0, -sA)
            co_t += 10 * g_m * max(0.0, sA)
    om_t -= inc * _grav(om_t)
    om_f -= inc * _grav(om_f)
    # pes no chao (tornozelo); o pe livre levanta o calcanhar e fica um pouco a frente
    s_pe = PROP["pe"]
    base_y = chao - 0.075 * u * s_pe
    st_x = (x - f * 0.09 * u, x + f * 0.13 * u)
    pes = []
    livre = 0 if w * f > 0 else 1
    for k in (0, 1):
        if pes_rel is not None:
            rel, lift, r = pes_rel[k]
            gx = x + cam["dir"] * rel + (-1 if k == 0 else 1) * f * 0.03 * u
            ax = lerp(st_x[k], gx, g_m)
            ay = base_y - lift * g_m
            r *= g_m
        else:
            ax, ay, r = st_x[k], base_y, 0.0
            if k == livre:
                ax += f * 0.03 * u * abs(w)
                r = 12 * abs(w)
        ay -= lift_pe
        r += rot_pe
        if r > 0:                                     # calcanhar sobe girando na ponta do pe
            ay -= 0.20 * u * s_pe * math.sin(math.radians(r))
        pes.append((ax, ay, r))
    return {"u": u, "f": f, "x": x, "pdx": pdx, "pdy": pdy, "prot": prot, "lean": inc, "tilt": tilt, "resp": resp,
            "sh": sh, "cab": cab, "braco_t": (om_t, co_t, pu_t, mt), "braco_f": (om_f, co_f, pu_f, mf), "pes": pes,
            "exp": exp, "abre": abre, "olhar": ac.get("olhar", 0.0), "acao": acao, "tremor": tremor, "sA": sA,
            "g": g_m, "sem": sem}


# ------------------------------------------------------------------ desenho dos membros
def _caminho_suave(ctx, pts, inicio=True):
    """curva suave passando pelos pontos (Catmull-Rom)"""
    if inicio:
        ctx.move_to(*pts[0])
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else pts[i + 1]
        ctx.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                     p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])


_S6 = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)


def _capsula(ctx, a, b, w0, w1, bojo=0.0, pos=0.35):
    """membro organico: grosso na raiz, musculo (bojo) e afinando ate a junta, pontas redondas"""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    r0, r1 = w0 / 2, w1 / 2
    ctx.new_sub_path()
    if L < 1e-3:
        ctx.arc(ax, ay, max(r0, r1), 0, 2 * math.pi)
        ctx.close_path()
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    rm = (r0 + r1) / 2
    rs = [r0 + (r1 - r0) * s + bojo * rm * math.exp(-((s - pos) / 0.27) ** 2) for s in _S6]
    esq = [(ax + ux * L * s + nx * r, ay + uy * L * s + ny * r) for s, r in zip(_S6, rs)]
    dirt = [(ax + ux * L * s - nx * r, ay + uy * L * s - ny * r) for s, r in zip(_S6, rs)][::-1]
    ang = math.atan2(uy, ux)
    _caminho_suave(ctx, esq)
    ctx.arc_negative(bx, by, rs[-1], ang + math.pi / 2, ang - math.pi / 2)
    _caminho_suave(ctx, dirt, inicio=False)
    ctx.arc_negative(ax, ay, rs[0], ang - math.pi / 2, ang - 1.5 * math.pi)
    ctx.close_path()


def _membros(ctx, segs, cor, lw, f=1, sombra=0.20):
    """varios segmentos como uma peca so: contorno por fora (sem risco nas juntas) e sombra de celula"""
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*TINTA, 1)
    ctx.set_line_width(lw * 2)
    for sg in segs:
        ctx.new_path()
        _capsula(ctx, *sg)
        ctx.stroke()
    cs = sombra_de(cor, sombra) if sombra else None
    lx, ly = _LUZ[0] * f, _LUZ[1]
    for (a, b, w0, w1, bojo, pos) in segs:
        ctx.new_path()
        _capsula(ctx, a, b, w0, w1, bojo, pos)
        set_cor(ctx, cor)
        if not cs:
            ctx.fill()
            continue
        ctx.fill_preserve()
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        if L < 1.0:
            ctx.new_path()
            continue
        ctx.save()
        ctx.clip()
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        if nx * lx + ny * ly > 0:
            nx, ny = -nx, -ny                         # n aponta pro lado da sombra
        r = max(w0, w1) / 2
        o = r * 0.28
        p0 = (a[0] - ux * r * 2 + nx * o, a[1] - uy * r * 2 + ny * o)
        p1 = (b[0] + ux * r * 2 + nx * o, b[1] + uy * r * 2 + ny * o)
        ctx.new_path()
        ctx.move_to(*p0)
        ctx.line_to(*p1)
        ctx.line_to(p1[0] + nx * r * 4, p1[1] + ny * r * 4)
        ctx.line_to(p0[0] + nx * r * 4, p0[1] + ny * r * 4)
        ctx.close_path()
        set_cor(ctx, cs)
        ctx.fill()
        ctx.restore()
        ctx.new_path()


def _uniao(ctx, desenhos, cor, lw, sombra=None):
    """varias formas com um contorno so por fora (palma + dedos)"""
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*TINTA, 1)
    ctx.set_line_width(lw * 2)
    for d in desenhos:
        ctx.new_path()
        d()
        ctx.stroke()
    for d in desenhos:
        ctx.new_path()
        d()
        set_cor(ctx, cor)
        if sombra:
            ctx.fill_preserve()
            ctx.save()
            ctx.clip()
            ctx.new_path()
            sombra()
            set_cor(ctx, sombra_de(cor, 0.18))
            ctx.fill()
            ctx.restore()
        else:
            ctx.fill()
        ctx.new_path()


def _dedo(x0, y0, ang, L, w0, w1):
    a = math.radians(ang)
    return ((x0, y0), (x0 + L * math.cos(a), y0 + L * math.sin(a)), w0, w1, 0.0, 0.5)


def desenhar_mao2(ctx, pun, ang, mao, f, u, pele, lw):
    """mao de anime com dedos. Espaco local: x do punho para a ponta dos dedos, y para o lado do polegar."""
    m = 0.42 * u * PROP.get("mao", 1.0)
    det = u > 46
    a = math.radians(ang)
    ctx.save()
    ctx.transform(cairo.Matrix(f * math.sin(a), math.cos(a), f * math.cos(a), -math.sin(a), pun[0], pun[1]))
    ctx.scale(m, m)
    lwl = lw / m
    som_costas = lambda: ctx.rectangle(-0.3, -0.45, 1.6, 0.29)

    def riscos(linhas, alfa=0.8):
        if not det:
            return
        ctx.new_path()
        for (x0, y0, x1, y1) in linhas:
            ctx.move_to(x0, y0)
            ctx.line_to(x1, y1)
        ctx.set_source_rgba(*TINTA, alfa)
        ctx.set_line_width(lwl * 0.5)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()

    def polegar_dobrado():
        ctx.move_to(0.10, 0.12)
        ctx.curve_to(0.20, 0.23, 0.36, 0.23, 0.46, 0.15)
        ctx.curve_to(0.51, 0.10, 0.47, 0.04, 0.40, 0.06)
        ctx.curve_to(0.30, 0.10, 0.20, 0.08, 0.14, 0.04)
        ctx.close_path()

    if mao in ("punho", "segura"):
        def punho():
            ctx.move_to(0.00, -0.17)
            ctx.curve_to(0.10, -0.25, 0.40, -0.26, 0.52, -0.18)
            ctx.curve_to(0.63, -0.12, 0.63, 0.12, 0.54, 0.18)
            ctx.curve_to(0.42, 0.25, 0.12, 0.25, 0.02, 0.18)
            ctx.curve_to(-0.05, 0.12, -0.05, -0.12, 0.00, -0.17)
            ctx.close_path()
        forma(ctx, punho, pele, sombra=som_costas, lw=lwl)
        riscos([(0.45, -0.12, 0.57, -0.10), (0.47, -0.02, 0.59, -0.01), (0.46, 0.08, 0.57, 0.09)])
        forma(ctx, polegar_dobrado, pele, lw=lwl * 0.9)
    elif mao == "aponta":
        _membros(ctx, [_dedo(0.40, 0.07, -2, 0.58, 0.14, 0.11)], pele, lwl, sombra=0.12)

        def punho_p():
            ctx.move_to(0.00, -0.16)
            ctx.curve_to(0.10, -0.23, 0.36, -0.24, 0.46, -0.16)
            ctx.curve_to(0.55, -0.10, 0.55, 0.12, 0.47, 0.16)
            ctx.curve_to(0.36, 0.22, 0.12, 0.23, 0.02, 0.17)
            ctx.curve_to(-0.05, 0.11, -0.05, -0.11, 0.00, -0.16)
            ctx.close_path()
        forma(ctx, punho_p, pele, sombra=som_costas, lw=lwl)
        riscos([(0.40, -0.10, 0.50, -0.08), (0.41, -0.01, 0.51, 0.00)])

        def polegar_p():
            ctx.move_to(0.08, 0.13)
            ctx.curve_to(0.18, 0.25, 0.34, 0.26, 0.44, 0.20)
            ctx.curve_to(0.49, 0.16, 0.46, 0.10, 0.39, 0.11)
            ctx.curve_to(0.29, 0.13, 0.19, 0.10, 0.13, 0.05)
            ctx.close_path()
        forma(ctx, polegar_p, pele, lw=lwl * 0.9)
    elif mao in ("palma", "aceno"):
        if mao == "aceno":
            dedos = [(0.50, -0.16, -24, 0.37), (0.54, -0.06, -8, 0.45), (0.54, 0.05, 8, 0.43), (0.50, 0.15, 22, 0.34)]
            pol = _dedo(0.14, 0.18, 62, 0.33, 0.16, 0.12)
        else:
            dedos = [(0.50, -0.15, -10, 0.40), (0.54, -0.05, -3, 0.46), (0.54, 0.05, 4, 0.44), (0.50, 0.14, 11, 0.36)]
            pol = _dedo(0.16, 0.17, 42, 0.32, 0.16, 0.12)

        def palma():
            ctx.move_to(-0.04, -0.17)
            ctx.curve_to(0.10, -0.22, 0.34, -0.23, 0.52, -0.20)
            ctx.curve_to(0.60, -0.10, 0.60, 0.10, 0.52, 0.19)
            ctx.curve_to(0.36, 0.23, 0.14, 0.22, 0.02, 0.19)
            ctx.curve_to(-0.05, 0.14, -0.05, -0.12, -0.04, -0.17)
            ctx.close_path()
        formas = [palma] + [(lambda sg=_dedo(x0, y0, an, L, 0.13, 0.10): _capsula(ctx, *sg)) for (x0, y0, an, L) in dedos]
        _uniao(ctx, formas, pele, lwl, sombra=som_costas)
        riscos([(0.20, -0.02, 0.38, 0.06)], 0.45)
        _membros(ctx, [pol], pele, lwl, sombra=0.10)
    else:                                              # aberta: dedos juntos, levemente curvados (mao relaxada)
        def aberta():
            ctx.move_to(-0.04, -0.17)
            ctx.curve_to(0.10, -0.22, 0.32, -0.24, 0.50, -0.21)
            ctx.curve_to(0.66, -0.19, 0.84, -0.17, 0.94, -0.10)
            ctx.curve_to(1.01, -0.05, 1.00, 0.05, 0.93, 0.08)
            ctx.curve_to(0.82, 0.12, 0.70, 0.13, 0.58, 0.14)
            ctx.curve_to(0.44, 0.16, 0.24, 0.21, 0.10, 0.20)
            ctx.curve_to(0.02, 0.19, -0.04, 0.16, -0.04, 0.10)
            ctx.close_path()
        forma(ctx, aberta, pele, sombra=som_costas, lw=lwl)
        riscos([(0.64, -0.08, 0.92, -0.04), (0.62, 0.02, 0.90, 0.04)])

        def polegar():
            ctx.move_to(0.10, 0.12)
            ctx.curve_to(0.18, 0.28, 0.32, 0.40, 0.46, 0.38)
            ctx.curve_to(0.56, 0.37, 0.58, 0.28, 0.50, 0.25)
            ctx.curve_to(0.40, 0.22, 0.32, 0.18, 0.28, 0.10)
            ctx.close_path()
        forma(ctx, polegar, pele, lw=lwl * 0.9)
    ctx.restore()


def _braco_especial(ctx, ombro, ang_om, mao, f, u, lw, cor_braco, pele, tras):
    """bracos cruzados e maos juntas (rezando)"""
    if mao == "cruzado":
        if tras:
            return
        y = ombro[1] + (0.62 if CHIBI else 0.85) * u

        def bracos():
            ctx.move_to(-0.55 * u, y - 0.12 * u)
            ctx.curve_to(-0.2 * u, y - 0.28 * u, 0.3 * u, y - 0.28 * u, 0.62 * u, y - 0.05 * u)
            ctx.curve_to(0.55 * u, y + 0.22 * u, -0.30 * u, y + 0.25 * u, -0.62 * u, y + 0.12 * u)
            ctx.close_path()
        forma(ctx, bracos, cor_braco, sombra=lambda: ctx.rectangle(-1 * u, y + 0.05 * u, 2 * u, 0.3 * u), lw=lw)
        for xx in (-0.45 * u, 0.50 * u):
            forma(ctx, lambda xx=xx: elipse(ctx, xx, y, 0.13 * u, 0.12 * u), pele, lw=lw * 0.8)
        return
    k = 1.0 if SHONEN else 0.9
    cot = _seg(ombro, ang_om, 0.95 * PROP["braco"] * u, f)
    maos = (f * (0.52 if CHIBI else 0.62) * u, ombro[1] + (0.40 if CHIBI else 0.55) * u)
    c = cor_braco if not tras else sombra_de(cor_braco, 0.14)
    _membros(ctx, [(ombro, cot, 0.36 * u * k, 0.26 * u * k, 0.08, 0.36), (cot, maos, 0.27 * u * k, 0.20 * u * k, 0.10, 0.25)],
             c, lw, f)
    if not tras:
        def junta():
            ctx.move_to(maos[0] - 0.08 * u, maos[1] + 0.12 * u)
            ctx.curve_to(maos[0] - 0.10 * u, maos[1] - 0.20 * u, maos[0] + f * 0.10 * u, maos[1] - 0.42 * u,
                         maos[0] + f * 0.13 * u, maos[1] - 0.10 * u)
            ctx.curve_to(maos[0] + f * 0.13 * u, maos[1] + 0.08 * u, maos[0] + 0.05 * u, maos[1] + 0.16 * u,
                         maos[0] - 0.08 * u, maos[1] + 0.12 * u)
        forma(ctx, junta, pele, sombra=lambda: ctx.rectangle(maos[0] - u, maos[1], 2 * u, u), lw=lw * 0.8)
        ctx.new_path()
        ctx.move_to(maos[0] + f * 0.02 * u, maos[1] + 0.10 * u)
        ctx.curve_to(maos[0] + f * 0.03 * u, maos[1] - 0.10 * u, maos[0] + f * 0.07 * u, maos[1] - 0.24 * u,
                     maos[0] + f * 0.10 * u, maos[1] - 0.30 * u)
        ctx.set_source_rgba(*TINTA, 0.7)
        ctx.set_line_width(lw * 0.5)
        ctx.stroke()


def desenhar_braco2(ctx, ombro, ang_om, ang_co, ang_pu, mao, f, u, lw, cor_braco, pele, tras, tipo, ator, t, manga=None):
    """ombro -> cotovelo -> punho -> mao. manga: ('curta', cor) sobre o braco nu ou ('punho', cor) no fim da manga"""
    if mao in ("cruzado", "junta"):
        _braco_especial(ctx, ombro, ang_om, mao, f, u, lw, cor_braco, pele, tras)
        return
    L1 = 0.86 * PROP["braco"] * u
    L2 = 0.80 * PROP["braco"] * u
    cot = _seg(ombro, ang_om, L1, f)
    pun = _seg(cot, ang_om + ang_co, L2, f)
    k = 1.0 if SHONEN else 0.9
    w_om, w_co, w_pu = 0.38 * u * k, 0.26 * u * k, 0.19 * u * k
    c = cor_braco if not tras else sombra_de(cor_braco, 0.14)
    _membros(ctx, [(ombro, cot, w_om, w_co * 1.04, 0.10, 0.36), (cot, pun, w_co * 1.08, w_pu, 0.14, 0.24)], c, lw, f)
    if manga and manga[0] == "curta":
        cm = manga[1] if not tras else sombra_de(manga[1], 0.14)
        fim = (ombro[0] + (cot[0] - ombro[0]) * 0.52, ombro[1] + (cot[1] - ombro[1]) * 0.52)
        _membros(ctx, [(ombro, fim, w_om * 1.22, w_co * 1.34, 0.0, 0.4)], cm, lw, f)
    elif manga and manga[0] == "punho":
        cp = manga[1] if not tras else sombra_de(manga[1], 0.14)
        a0 = (cot[0] + (pun[0] - cot[0]) * 0.80, cot[1] + (pun[1] - cot[1]) * 0.80)
        _membros(ctx, [(a0, pun, w_pu * 1.55, w_pu * 1.65, 0.0, 0.5)], cp, lw, f, sombra=0.12)
    item = ator.get("segura") if not tras else ator.get("segura_tras")
    if item == "placa" and not tras:
        desenhar_placa_mao(ctx, pun, u, lw, t, ator.get("placa_texto", "DEVOLVAM\nNOSSOS\n11 DIAS!"))
    elif item and not tras:
        desenhar_item(ctx, item, pun, f, u, lw, t, ang_om + ang_co)
    desenhar_mao2(ctx, pun, ang_om + ang_co + ang_pu, mao, f, u, pele if not tras else sombra_de(pele, 0.1), lw)


def _comp_perna(u):
    dist = 2.55 * PROP["perna"] * u - 0.06 * u - 0.075 * u * PROP["pe"]
    ls = dist / 0.990
    return 0.51 * ls, 0.49 * ls


def _ik(a, b, L1, L2, f):
    """joelho pela cinematica inversa (dobra pra frente); se o pe nao alcanca o chao, a perna estica"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d0 = math.hypot(dx, dy) or 1e-6
    d = max(abs(L1 - L2) + 1e-3, min(L1 + L2 - 1e-3, d0))
    base = math.atan2(dy, dx)
    c = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
    al = math.acos(max(-1.0, min(1.0, c)))
    th = base - al if f > 0 else base + al
    joelho = (a[0] + L1 * math.cos(th), a[1] + L1 * math.sin(th))
    tor = b if d0 <= L1 + L2 else (a[0] + dx / d0 * d, a[1] + dy / d0 * d)
    return joelho, tor


def _pe(ctx, tor, rot, f, u, cor, lw):
    s = PROP["pe"] * u

    def p():
        ctx.save()
        ctx.translate(*tor)
        ctx.scale(f, 1)
        ctx.rotate(math.radians(rot))
        ctx.move_to(-0.12 * s, -0.07 * s)
        ctx.curve_to(-0.17 * s, -0.01 * s, -0.16 * s, 0.07 * s, -0.10 * s, 0.075 * s)
        ctx.line_to(0.27 * s, 0.075 * s)
        ctx.curve_to(0.36 * s, 0.075 * s, 0.38 * s, 0.00 * s, 0.31 * s, -0.03 * s)
        ctx.curve_to(0.22 * s, -0.07 * s, 0.13 * s, -0.09 * s, 0.07 * s, -0.11 * s)
        ctx.curve_to(0.02 * s, -0.13 * s, -0.08 * s, -0.12 * s, -0.12 * s, -0.07 * s)
        ctx.close_path()
        ctx.restore()
    forma(ctx, p, cor, sombra=lambda: ctx.rectangle(tor[0] - 0.6 * s, tor[1] + 0.035 * s, 1.2 * s, 0.3 * s), lw=lw * 0.8)


def _perna(ctx, quad, tor, rot, f, u, lw, cor_perna, cor_pe, visivel, tras, L1, L2):
    joelho, tor = _ik(quad, tor, L1, L2, f)
    if visivel:
        c = cor_perna if not tras else sombra_de(cor_perna, 0.12)
        k = 1.0 if SHONEN else 0.92
        _membros(ctx, [(quad, joelho, 0.50 * u * k, 0.33 * u * k, 0.06, 0.30),
                       (joelho, tor, 0.35 * u * k, 0.22 * u * k, 0.20, 0.28)], c, lw, f, sombra=0.16)
    _pe(ctx, tor, rot, f, u, cor_pe if not tras else sombra_de(cor_pe, 0.15), lw)


def desenhar_personagem(ctx, ator, t):
    tipo = dict(TIPOS[ator["tipo_p"]])
    tipo.update(ator.get("visual", {}))
    st = estado_rig(ator, t)
    stl = estado_rig(ator, t - 0.12)                   # um instante antes: cabelo e roupa vem atrasados
    u = st["u"]
    E = u / 64
    lw = max(1.6, 3.0 * E)
    f = st["f"]
    sem = st["sem"]
    chao = ator.get("chao", CHAO)
    roupa = tipo.get("roupa", "tunica")
    cor = tipo.get("cor", "#c9a46c")
    pele = tipo["pele"]
    longa = roupa in LONGAS
    X = st["x"] + st["tremor"]
    yq0 = chao - 2.55 * PROP["perna"] * u             # quadril em repouso
    yom0 = yq0 - 1.75 * PROP["tronco"] * u
    uh = u * 1.28 * PROP["cabeca"]
    ycab0 = yom0 - (0.15 * u + 0.62 * uh if CHIBI else 0.18 * u + 0.66 * uh)
    yw0 = yq0 - 0.20 * u                              # cintura: o tronco dobra aqui
    px, py = X + st["pdx"], yq0 + st["pdy"]
    ang_p = math.radians(st["lean"]) * f + math.radians(st["tilt"])
    pr = math.radians(st["prot"])
    cpr, spr = math.cos(pr), math.sin(pr)
    # movimento secundario
    dxw = (stl["x"] + stl["pdx"]) - (st["x"] + st["pdx"])
    sway_cab = max(-0.14, min(0.14, f * dxw / uh * 0.30 + 0.0035 * (stl["cab"] - st["cab"])))
    sway_roupa = max(-0.45 * u, min(0.45 * u, 0.55 * dxw + f * 0.06 * u * st["sA"] * st["g"] + 0.025 * u * ruido(t, 0.5, sem + 51)))
    # sombra no chao (encolhe quando pula)
    alt = max(0.0, -st["pdy"]) / u
    ks = 1.0 / (1.0 + 0.8 * alt)
    ctx.save()
    ctx.translate(st["x"] + st["pdx"] * 0.6, chao + 2)
    ctx.scale(1, 0.14)
    ctx.arc(0, 0, (1.05 if CHIBI else 0.95) * u * ks, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.22 * ks)
    ctx.fill()
    # pernas (a de tras primeiro)
    cor_perna = {"tunica": pele, "casaca": "#efe9dc", "sobretudo": "#2f3036", "moderno": cor}.get(roupa, pele)
    cor_pe = {"casaca": "#1e1a18", "sobretudo": "#1e1a18", "moderno": "#f4f4f4"}.get(roupa, "#7a4f2c")
    L1, L2 = _comp_perna(u)
    for k, tras in ((0, True), (1, False)):
        lx = (-1 if tras else 1) * f * 0.08 * u
        dyl = 0.06 * u
        quad = (px + cpr * lx - spr * dyl, py + spr * lx + cpr * dyl)
        ax, ay, rot = st["pes"][k]
        _perna(ctx, quad, (ax, ay), rot, f, u, lw, cor_perna, cor_pe, not longa, tras, L1, L2)
    # bracos, roupa e cabeca
    lo = 0.46 if CHIBI else 0.56 if SHONEN else 0.50
    y_omb = yom0 + 0.12 * u - st["sh"] * u + (0.05 * u if tipo.get("idoso") else 0.0)
    ombro_t, ombro_f = (-f * lo * u, y_omb), (f * lo * u, y_omb)
    cor_manga = {"toga": pele, "tunica": pele, "casaca": cor, "sobretudo": cor, "papal": cor, "habito": cor,
                 "manto": cor, "vestido": "#f6f1e4", "camisola": cor, "moderno": cor, "moderna_vestido": pele}.get(roupa, cor)
    manga = {"toga": ("curta", cor), "tunica": ("curta", cor), "casaca": ("punho", "#f3efe6"),
             "sobretudo": ("punho", "#6a5a48"), "vestido": ("punho", "#ffffff")}.get(roupa)
    if manga is None and roupa in ("papal", "habito", "manto", "camisola", "moderno"):
        manga = ("punho", luz_de(cor_manga, 0.22))

    def peito():
        ctx.translate(px, yw0 + st["pdy"])
        ctx.rotate(ang_p)
        ctx.scale(1, 1 + st["resp"])
        ctx.translate(0, -yw0)

    def quadril():
        ctx.translate(px, py)
        ctx.rotate(pr)
        ctx.translate(0, -yq0)
    om_t, co_t, pu_t, mt = st["braco_t"]
    om_f, co_f, pu_f, mf = st["braco_f"]
    ctx.save()
    peito()
    desenhar_braco2(ctx, ombro_t, om_t, co_t, pu_t, mt, f, u, lw, cor_manga, pele, True, tipo, ator, t, manga)
    ctx.restore()
    ctx.save()
    quadril()
    desenhar_roupa(ctx, roupa, tipo, f, u, lw, yq0, yom0, chao, 0.0, t, sem, 0.0, parte="baixo", sway_px=sway_roupa,
                   barra_y=chao - 0.12 * u - max(0.0, st["pdy"]))
    ctx.restore()
    ctx.save()
    peito()
    desenhar_roupa(ctx, roupa, tipo, f, u, lw, yq0, yom0, chao, 0.0, t, sem, 0.0, parte="cima", sway_px=sway_roupa)
    ctx.save()
    hx, hy = f * 0.04 * u, ycab0 + 0.04 * u
    pvx, pvy = hx, hy + 0.62 * uh                     # a cabeca gira no pescoco, nao no meio do rosto
    ctx.translate(pvx, pvy)
    ctx.rotate(math.radians(st["cab"]) * f)
    ctx.translate(hx - pvx, hy - pvy)
    ctx.scale(f, 1)
    desenhar_cabeca(ctx, tipo, uh, t, st["exp"], st["abre"], sem, olhar=st["olhar"], lw=lw, sway_extra=sway_cab)
    ctx.restore()
    desenhar_braco2(ctx, ombro_f, om_f, co_f, pu_f, mf, f, u, lw, cor_manga, pele, False, tipo, ator, t, manga)
    ctx.restore()
    # onde a cabeca esta no mundo (emotes)
    lx, ly = f * 0.04 * u, (ycab0 + 0.04 * u - yw0) * (1 + st["resp"])
    return (px + math.cos(ang_p) * lx - math.sin(ang_p) * ly,
            yw0 + st["pdy"] + math.sin(ang_p) * lx + math.cos(ang_p) * ly)


