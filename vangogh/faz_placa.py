"""Textura da plaquinha dos óculos do TiCo: as letras TF e o símbolo do canal Infinito_X (só o infinito com o X, sem o nome), em cima do dourado.
python3 faz_placa.py [saida.png]   O símbolo é redesenhado limpo, nas cores do logo (marca/logo.png): numa peça deste tamanho o recorte da arte original vira borrão"""
import sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
AQUI = os.path.dirname(os.path.abspath(__file__)); FONTE = next((f for f in ('/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf') if os.path.exists(f)), None)  # letra grossa e inclinada, como a do logo
def _grad(w, h, cima, baixo, meio=None):
    """degradê de cima para baixo (com uma cor no meio, se vier)"""
    y = np.linspace(0, 1, h)[:, None, None]; a, b = np.array(cima, float), np.array(baixo, float)
    if meio is None: g = a + (b - a) * y
    else: m = np.array(meio, float); g = np.where(y < .5, a + (m - a) * y * 2, m + (b - m) * (y - .5) * 2)
    return Image.fromarray(np.broadcast_to(g, (h, w, 3)).astype(np.uint8))
def simbolo(h):
    """o infinito de metal com o X azul, de altura h: imagem RGBA"""
    S = 4; H = h * S; W = int(H * 2.62); t = np.linspace(0, 2 * math.pi, 1600); A, B = W * .355, H * .86; x = A * np.cos(t) / (1 + np.sin(t) ** 2); y = B * np.sin(t) * np.cos(t) / (1 + np.sin(t) ** 2); y = y * (1 - .20 * x / A); cx, cy = W * .385, H * .50; pts = [(cx + a, cy + b) for a, b in zip(x, y)]
    fita = Image.new('L', (W, H), 0); df = ImageDraw.Draw(fita); r = H * .092
    for px, py in pts: df.ellipse((px - r, py - r, px + r, py + r), fill=255)  # carimbo de bolinhas: a fita sai lisa
    f = ImageFont.truetype(FONTE, int(H * 1.18)); xis = Image.new('L', (W, H), 0); d = ImageDraw.Draw(xis); bb = d.textbbox((0, 0), 'X', font=f); d.text((W - (bb[2] - bb[0]) - bb[0] - S, (H - (bb[3] - bb[1])) // 2 - bb[1]), 'X', font=f, fill=255)
    tudo = ImageChops.lighter(fita, xis); borda = tudo.filter(ImageFilter.MaxFilter(2 * (2 * S + 1) + 1)); im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.paste(Image.new('RGB', (W, H), (16, 22, 40)), mask=borda)
    im.paste(_grad(W, H, (255, 255, 255), (150, 164, 186), (226, 232, 242)), mask=fita); im.paste(Image.new('RGB', (W, H), (16, 22, 40)), mask=xis.filter(ImageFilter.MaxFilter(2 * S + 1))); im.paste(_grad(W, H, (120, 214, 255), (10, 92, 230), (30, 150, 255)), mask=xis); return im.resize((W // S, H // S), Image.LANCZOS)
def placa(saida, W=768, H=144, texto='TF'):
    S = 4; im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((2 * S, 2 * S, W * S - 2 * S, H * S - 2 * S), H * S * .46, fill=(214, 164, 72, 255), outline=(120, 86, 30, 255), width=3 * S)
    f = ImageFont.truetype(FONTE, int(H * S * .74)); bb = d.textbbox((0, 0), texto, font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]; sb = simbolo(int(H * .64)); sb = sb.resize((sb.size[0] * S, sb.size[1] * S), Image.LANCZOS); vao = int(H * S * .30); x = (W * S - (tw + vao + sb.size[0])) // 2
    d.text((x - bb[0], (H * S - th) // 2 - bb[1]), texto, font=f, fill=(34, 30, 20, 255)); im.alpha_composite(sb, (x + tw + vao, (H * S - sb.size[1]) // 2)); im.resize((W, H), Image.LANCZOS).save(saida); return saida
if __name__ == '__main__': print(placa(sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, 'placa_tf.png')))
