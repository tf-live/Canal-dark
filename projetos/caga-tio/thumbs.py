"""thumbnails do video 2, desenhadas no mesmo estilo dos bonecos palito (1280x720)"""
import sys, cv2
sys.path.insert(0, "/home/claude/factory")
import palito
import render as base

W, H = 1280, 720


def cena_a():
    spec = {"fundo": "sala", "duracao": 5, "camera": {"zoom": 1.62, "zoom_fim": 1.62, "cx": 1035, "cy": 690},
            "atores": [
                {"id": "tio", "tipo": "tio", "x": 1180, "chao": 930, "escala": 1.35, "olha": -1, "nervoso": [[0, 9]],
                 "levanta": [[0, 9]]},
                {"id": "menina", "tipo": "pessoa", "x": 700, "chao": 930, "escala": 0.95, "olha": 1, "acessorio": "laco",
                 "cor": "#e63946", "segura": "bastao", "acoes": [{"t": 0, "acao": "bater", "alvo": "tio"}]}],
            "objetos": [{"tipo": "coco", "t": -2, "x": 1480, "chao": 930, "escala": 1.9},
                        {"tipo": "presente", "t": -2, "x": 1610, "chao": 930, "escala": 1.2, "cor": "#2a9d8f"},
                        {"tipo": "doce", "t": -2, "x": 1380, "chao": 930, "escala": 1.3}]}
    c = palito.Cena(spec, W, H)
    g = c.golpes["tio"][0] + 0.07
    return c.quadro(g, int(g * 30)), "COCÔ DE PRESENTE?!", "#e63946"


def cena_b():
    spec = {"fundo": "cidade_presepio", "duracao": 5, "camera": {"zoom": 2.0, "zoom_fim": 2.0, "cx": 760, "cy": 760},
            "atores": [
                {"id": "cag", "tipo": "caganer", "x": 600, "chao": 925, "escala": 1.0, "olha": 1},
                {"id": "menina", "tipo": "pessoa", "x": 930, "chao": 925, "escala": 0.85, "olha": -1, "acessorio": "laco",
                 "cor": "#e63946", "segura": "lupa", "acoes": [{"t": 0, "acao": "procurar"}]}],
            "objetos": [{"tipo": "exclamacao", "t": -2, "x": 600, "chao": 715, "escala": 0.9}]}
    c = palito.Cena(spec, W, H)
    return c.quadro(1.0, 30), "TEM UM CARA FAZENDO COCÔ NO PRESÉPIO", "#bc6c25"


for nome, f in (("A", cena_a), ("B", cena_b)):
    img, txt, corx = f()
    spr = base.render_destaque(txt, corx, largura_max=1180 if nome == "A" else 1100, tam=118 if nome == "A" else 84)
    base.colar(img, base.transformar(spr, 1.0, -3), W / 2, 112 if nome == "A" else 118)
    cv2.imwrite(f"render/Thumbnail - Caga Tio - {nome}.jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(nome, img.shape)
