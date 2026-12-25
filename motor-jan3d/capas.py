"""Capas dos dois videos: personagem recortado + foto de verdade + texto curto."""
import os, sys; os.environ['VIDEO'] = sys.argv[1]
from cena import *
OUTC = '/home/claude/work/jan3d/capas'; os.makedirs(OUTC, exist_ok=True)
def recorte(nome, partes, vira, cam, cara, t, luz, arq, olha=None, seed=3, **k):
    c_ = lambda t: (np.array(cam[0]), np.array(cam[1]), cam[2]); a = ator(nome, 3., partes, 0, 0, vira, c_, olha, caras=[(0, cara)], seed=seed, **k); pl = D.Plano(None, [a], c_, 3., treme=0., luz=LUZ[luz], vin=.0, sat=1.08, brilho=.10); Tv = m.Tela(W, H, 2048); im = pl.desenha(Tv, t); al = np.clip(Tv.cor[..., 3] * 255, 0, 255).astype(np.uint8); cv2.imwrite(f'{OUTC}/{arq}.png', np.dstack([im[..., ::-1], al]))
if sys.argv[1] == 'bichos':
    recorte('tico', [('rb:m_gestic_talk_excited_01', .3, 4.)], -10, ((-.05, .95, 2.35), (0, .84, 0), 23), 'surpresa', 1.0, 'dia', 'tico_a', olha=lambda t: np.array([1.3, 1.25, 1.2]))
    recorte('tico', [('rb:m_gestic_talk_excited_01', .3, 4.)], -10, ((-.05, .95, 2.35), (0, .84, 0), 23), 'surpresa', 1.6, 'dia', 'tico_b', olha=lambda t: np.array([1.3, 1.25, 1.2]))
else:
    recorte('polly_lua', [('rb:f_gestic_talk_excited_01', .3, 5.)], 6, ((.05, .97, 2.25), (0, .86, 0), 23), 'confiante', 1.67, 'lua', 'lua_a')
    recorte('polly_lua', [('rb:f_gestic_talk_excited_02', .3, 5.)], 8, ((.05, .97, 2.25), (0, .86, 0), 23), 'alegre', 1.2, 'lua', 'lua_b')
