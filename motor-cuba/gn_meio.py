"""Graficos so do meio do filme EUA x Cuba (padrinho e torneira, falas 57 a 86)."""
import gn as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})   # traz tambem os nomes com _ na frente
@functools.lru_cache(8)
def foto_cega(w=430, h=310, sem=1):
    """copia de foto vista sem o conteudo (a foto de verdade nao e livre): papel fotografico com borda branca e so um brilho.
    Nao finge imagem nenhuma: e um retangulo escuro com reflexo."""
    m = 34; s, c = _tela(w + 2 * m, h + 2 * m); r = np.random.default_rng(sem)
    c.rectangle(m, m, w, h); c.set_source_rgba(*cor('#f4f1ea')); c.fill()
    g = C.LinearGradient(m, m, m + w, m + h); g.add_color_stop_rgba(0, *cor('#30363f')); g.add_color_stop_rgba(.5, *cor('#3f4651')); g.add_color_stop_rgba(1, *cor('#262b33'))
    c.rectangle(m + 16, m + 16, w - 32, h - 32); c.set_source(g); c.fill()
    c.save(); c.rectangle(m + 16, m + 16, w - 32, h - 32); c.clip(); x0 = m + w * float(r.uniform(.15, .55)); c.move_to(x0, m); c.line_to(x0 + w * .16, m); c.line_to(x0 - w * .10, m + h); c.line_to(x0 - w * .26, m + h); c.close_path(); c.set_source_rgba(1, 1, 1, .07); c.fill(); c.restore()
    return som(_img(s), 9, 10, .45)
