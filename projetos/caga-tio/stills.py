"""quadros de conferencia com todas as camadas (legenda, destaque, ano), em folhas de contato"""
import sys, json, cv2, numpy as np
sys.path.insert(0, "/home/claude/factory")
import render_longo as R
import render as base


def motor(nome, vertical=False):
    rot = json.load(open(f"/home/claude/work/caga/{nome}_render.json", encoding="utf-8"))
    tp = json.load(open(f"/home/claude/work/caga/{nome}_tempos.json", encoding="utf-8"))
    L = R.Layout(vertical)
    planos, linha, fim = R.planejar(rot, tp, {})
    return R.Motor(planos, linha, fim, "/home/claude/work/palito/vazio", base.Emojis("/home/claude/assets/fluent"), {}, L), planos


def folha(imgs, rotulos, cols, larg):
    linhas, lin = [], []
    for im, r in zip(imgs, rotulos):
        h = int(im.shape[0] * larg / im.shape[1])
        p = cv2.resize(im, (larg, h), interpolation=cv2.INTER_AREA)
        cv2.rectangle(p, (0, 0), (len(r) * 11 + 10, 26), (255, 255, 255), -1)
        cv2.putText(p, r, (5, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 200), 2)
        lin.append(p)
        if len(lin) == cols:
            linhas.append(np.hstack(lin)); lin = []
    if lin:
        while len(lin) < cols:
            lin.append(np.full_like(lin[0], 255))
        linhas.append(np.hstack(lin))
    return np.vstack(linhas)


if __name__ == "__main__":
    nome, blocos, fracs, saida = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
    vertical = len(sys.argv) > 5 and sys.argv[5] == "v"
    m, planos = motor(nome, vertical)
    a, b = [int(x) for x in blocos.split("-")]
    imgs, rot = [], []
    for p in planos[a:b + 1]:
        for fr in [float(x) for x in fracs.split(",")]:
            t = p["t0"] + fr * (p["t1"] - p["t0"])
            imgs.append(m.quadro(t)); rot.append(f"b{p['i']} {t:.1f}s")
    cols = 4 if not vertical else 6
    cv2.imwrite(saida, folha(imgs, rot, cols, 480 if not vertical else 300), [cv2.IMWRITE_JPEG_QUALITY, 82])
    print(saida, len(imgs))
