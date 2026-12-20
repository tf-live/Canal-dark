"""ferramenta de teste: desenha cenas palito soltas (sem narracao) e monta folhas de contato"""
import sys, json, cv2, numpy as np
sys.path.insert(0, "/home/claude/factory")
import palito


def still(spec, t, W=1920, H=1080, vertical=False):
    return palito.Cena(spec, W, H, vertical).quadro(t, int(t * 30))


def folha(imgs, cols=3, larg=640, rotulos=None):
    hs = []
    linha = []
    for i, im in enumerate(imgs):
        h = int(im.shape[0] * larg / im.shape[1])
        p = cv2.resize(im, (larg, h), interpolation=cv2.INTER_AREA)
        if rotulos:
            cv2.putText(p, rotulos[i], (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        linha.append(p)
        if len(linha) == cols:
            hs.append(np.hstack(linha)); linha = []
    if linha:
        while len(linha) < cols:
            linha.append(np.full_like(linha[0], 255))
        hs.append(np.hstack(linha))
    return np.vstack(hs)
