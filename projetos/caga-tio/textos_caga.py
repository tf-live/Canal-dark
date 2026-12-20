"""Descricoes (com capitulos pelos tempos reais) e o guia 'Como subir' do video 2 (Caga Tio)."""
import json
import os
import subprocess

AQUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(AQUI, "textos"), exist_ok=True)

CAPITULOS = {"inicio": "O tronco que faz cocô de presente", "onde": "Onde isso acontece", "tio": "Quem é o Tió",
             "comida": "Um mês dando comida pro tronco", "ritual": "A noite da pancadaria",
             "origem": "De onde veio essa ideia?", "caganer": "O Caganer: o cara do cantinho",
             "2005": "A briga com a prefeitura", "feira": "Onde comprar o seu", "final": "Recapitulando"}

FONTES = """📚 FONTES
• Smithsonian Magazine — o tronco de Natal da Catalunha: https://www.smithsonianmag.com/smart-news/catalonia-christmas-log-delivers-presents-unusual-way-180953736/
• Smithsonian Magazine — o Caganer no presépio: https://www.smithsonianmag.com/smart-news/catalonian-nativity-scenes-feature-man-pooping-mangers-corner-180957610/
• Wikipedia — Tió de Nadal: https://en.wikipedia.org/wiki/Ti%C3%B3_de_Nadal
• Wikipedia — Caganer: https://en.wikipedia.org/wiki/Caganer
• 3Cat (TV pública da Catalunha) — de onde vem a tradição: https://www.3cat.cat/3catinfo/fer-cagar-el-tio-una-tradicio-dorigen-precristia/noticia-amp/2258654/
• The World — o Natal escatológico de Barcelona: https://theworld.org/stories/2021-12-22/barcelona-celebrates-very-merry-scatological-christmas
• Religion News Service (2007) — o Caganer no presépio de Barcelona: https://religionnews.com/?p=29335
• Fira de Santa Llúcia — história (desde 1786): https://en.firadesantallucia.cat/historia.php
• Prefeitura de Barcelona — Fira de Santa Llúcia: https://barcelona.cat/culturapopular/en/node/776"""

INTRO_LONGO = """Na Catalunha, a criançada passa dezembro inteiro dando comida pra um tronco, cobre ele com um cobertorzinho... e na véspera de Natal desce a lenha nele, cantando, até ele fazer cocô de presente. 🪵💩🎁
E no presépio ainda tem um sujeito agachado, de calça arriada, fazendo cocô no cantinho. Ele já foi até tirado do presépio oficial de Barcelona, e deu revolta.

E aí: você teria coragem de levar um Tió pra casa? Comenta aí!"""

CREDITOS = """🎨 Animação, trilha e efeitos sonoros: originais do canal. Narração com voz gerada por IA.

#curiosidades #natal #catalunha #cagatio #caganer #tradicoes"""

INTRO_S1 = """Na Catalunha, as crianças passam dezembro inteiro dando comida pra um tronco... e no Natal descem a lenha nele até ele fazer cocô de presente. 🪵🎁
Vídeo completo, com a história toda (e o cara que faz cocô no presépio), no canal!

#curiosidades #natal #cagatio #shorts"""

INTRO_S2 = """No presépio catalão tem um sujeito agachado fazendo cocô no cantinho: o Caganer. Em 2005 a prefeitura de Barcelona tirou ele do presépio oficial... e deu revolta. 🚽
Vídeo completo no canal!

#curiosidades #natal #caganer #shorts"""


def mmss(t):
    t = int(t)
    return f"{t // 60:02d}:{t % 60:02d}"


def capitulos():
    rot = json.load(open(os.path.join(AQUI, "caga-tio.json"), encoding="utf-8"))
    pal = json.load(open(os.path.join(AQUI, "caga-tio_tempos.json"), encoding="utf-8"))["palavras"]
    caps = []
    for i, c in enumerate(rot["cenas"]):
        if c.get("secao") in CAPITULOS:
            ps = [p for p in pal if p["cena"] == i]
            t = 0 if not caps else max(0, ps[0]["ini"] - 0.3)
            caps.append((t, CAPITULOS[c["secao"]]))
    # YouTube: comeca em 00:00, minimo 3 capitulos, cada um com 10 s ou mais
    assert caps[0][0] == 0 and len(caps) >= 3
    assert all(b[0] - a[0] >= 10 for a, b in zip(caps, caps[1:])), caps
    return "\n".join(f"{mmss(t)} {nome}" for t, nome in caps)


def gravar(nome, texto):
    p = os.path.join(AQUI, "textos", nome)
    open(p, "w", encoding="utf-8").write(texto.strip() + "\n")
    return p


longo = gravar("descricao_longo.txt", f"{INTRO_LONGO}\n\n⏱️ CAPÍTULOS\n{capitulos()}\n\n{FONTES}\n\n{CREDITOS}")
s1 = gravar("descricao_s1.txt", INTRO_S1)
s2 = gravar("descricao_s2.txt", INTRO_S2)
for p in (longo, s1, s2):
    n = len(open(p, encoding="utf-8").read())
    assert n < 5000, (p, n)
    print(p, n, "caracteres")

guia = {
    "nome": "VÍDEO 2: CAGA TIÓ (O TRONCO QUE FAZ COCÔ DE PRESENTE)",
    "ordem": ["Vídeo longo hoje: o Natal é dia 25, então quanto antes, melhor.",
              "Short 1 no mesmo dia e Short 2 amanhã.",
              "Nos dois Shorts, em \"Vídeo relacionado\", escolha o vídeo longo (vira um link direto pra ele)."],
    "todos": ["\"Conteúdo alterado ou sintético\": marque SIM (a voz é de IA; é mais seguro declarar).",
              "Público: \"Não é conteúdo para crianças\".",
              "Idioma do vídeo: Português (Brasil)."],
    "videos": [
        {"rotulo": "VÍDEO LONGO", "arquivo": "1 - Longo - Caga Tio.mp4",
         "titulos": ["O tronco que faz cocô de presente no Natal (é sério)",
                     "O Natal mais escatológico do mundo: Caga Tió e o Caganer",
                     "Eles espancam um tronco até ele fazer cocô, e é tradição de Natal"],
         "thumbnail": "Thumbnail - Caga Tio - A.jpg (recomendada) ou Thumbnail - Caga Tio - B.jpg",
         "tags": ["curiosidades", "caga tió", "tió de nadal", "caganer", "catalunha", "natal",
                  "curiosidades de natal", "tradições de natal", "barcelona"],
         "descricao": longo},
        {"rotulo": "SHORT 1", "arquivo": "2 - Short - O tronco que faz coco.mp4",
         "titulos": ["As crianças batem nesse tronco até ele fazer cocô de presente 🎁 #shorts"], "descricao": s1},
        {"rotulo": "SHORT 2", "arquivo": "3 - Short - O cara do presepio.mp4",
         "titulos": ["Tem um cara fazendo cocô nesse presépio (e é tradição) #shorts"], "descricao": s2},
    ]}
json.dump(guia, open(os.path.join(AQUI, "textos", "guia.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
subprocess.run(["python3", "/home/claude/factory/guia_upload.py", os.path.join(AQUI, "textos", "guia.json"),
                os.path.join(AQUI, "textos", "Como subir - Video 2 - Caga Tio.txt")], check=True)
