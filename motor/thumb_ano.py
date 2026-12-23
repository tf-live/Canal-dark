import sys
import cv2
sys.path.insert(0, "/home/claude/factory")
import anime_fundos as AF  # noqa: E402
from cenas_ano import P, A, cam  # noqa: E402


def R(texto, x, y, tam=60, cor="#ffd23a", cor_txt="#1a1022", ang=-0.04):
    return {"tipo": "rotulo", "texto": texto, "x": x, "y": y, "t": -5, "tela": True, "tam": tam, "cor": cor, "cor_txt": cor_txt,
            "ang": ang}


def TX(texto, x, y, tam, cor="#ffd23a", ang=0.0):
    return {"tipo": "texto", "texto": texto, "x": x, "y": y, "t": -5, "tela": True, "tam": tam, "cor": cor, "ang": ang}


def CAL(x, y, s, de, destaque=True):
    return {"tipo": "calendario", "x": x, "y": y, "escala": s, "de": de, "destaque": destaque, "t": -5, "tela": True}


SPECS = {
    "A": {"fundo": "drama", "fundo_p": {"c1": "#2a0606", "c2": "#ff9a1a"}, "duracao": 10, "camera": cam(1.0, 1.0, 960, 540),
          "atores": [P("cesar", "cesar", 540, 2.85, olha=1, chao=1440, acoes=[A(0, "apontar", exp="malicioso")])],
          "objetos": [CAL(1400, 600, 1.55, (445, "1 ano", "dias!")), TX("O ANO MAIS LONGO", 1370, 150, 88, cor="#ffffff"),
                      R("ACONTECEU!", 400, 130, tam=64, cor="#46c3ff", cor_txt="#06121f", ang=-0.06)],
          "foco": [{"t": 0, "ate": 99, "cx": 560, "cy": 420, "alfa": 0.2, "r": 680}], "vinheta": 0.45},
    "B": {"fundo": "drama", "fundo_p": {"c1": "#081a3a", "c2": "#46c3ff"}, "duracao": 10, "camera": cam(1.0, 1.0, 960, 540),
          "atores": [P("povo", "povo", 590, 2.85, olha=1, chao=1420, acoes=[A(0, "chocado")])],
          "emotes": [{"t": 0.9, "ator": "povo", "tipo": "!", "dx": 120, "dy": -90, "tam": 1.2}],
          "objetos": [TX("445", 1490, 420, 330, cor="#ffd23a", ang=-0.05), TX("DIAS?!", 1490, 690, 150, cor="#ffffff", ang=-0.05),
                      R("NUM ANO SÓ", 1490, 900, tam=70, cor="#ff4d6d", cor_txt="#ffffff", ang=-0.05)],
          "foco": [{"t": 0, "ate": 99, "cx": 600, "cy": 420, "alfa": 0.22, "r": 680}], "vinheta": 0.45},
}

for nome, sp in SPECS.items():
    img = AF.CenaA(sp).quadro(1.25)
    cv2.imwrite(f"/home/claude/work/ano/thumb/thumb_{nome}_1080.png", img)
    small = cv2.resize(img, (1280, 720), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f"/home/claude/work/ano/thumb/thumb_{nome}.jpg", small, [cv2.IMWRITE_JPEG_QUALITY, 92])
print("ok")
