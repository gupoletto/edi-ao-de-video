"""Peças comuns dos episódios 3D de câmera contínua (desde 29/12/2026): curvas suaves, trilho de câmera por
quadros-chave, degradê do cabeçalho e a fábrica de segmentos. Referência: episodes/tres_reator.py."""
import cairo

import personagem as pq
import tres
from core import Seg


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def tempos(segs):
    """[início de cada segmento..., fim do vídeo]"""
    return [s.t0 for s in segs] + [segs[-1].t0 + segs[-1].dur]


def camera(chaves, t):
    """chaves = [(t, cam, alvo), ...] em ordem -> (cam, alvo) com aceleração suave entre as chaves."""
    if t <= chaves[0][0]:
        return list(chaves[0][1]), list(chaves[0][2])
    for (ta, ca, aa), (tb, cb, ab) in zip(chaves, chaves[1:]):
        if t < tb:
            q = ease((t - ta) / max(1e-6, tb - ta))
            return mistura(ca, cb, q), mistura(aa, ab, q)
    return list(chaves[-1][1]), list(chaves[-1][2])


def topo_escuro(ctx, forca=0.55):
    g = cairo.LinearGradient(0, 0, 0, 470)
    g.add_color_stop_rgba(0, 0.02, 0.04, 0.10, forca)
    g.add_color_stop_rgba(1, 0.02, 0.04, 0.10, 0.0)
    ctx.rectangle(0, 0, 1080, 470)
    ctx.set_source(g)
    ctx.fill()


class Plano:
    """Um vídeo = uma cena JS + estado(t, T, segs) com T = tempos(segs), num único plano contínuo."""

    def __init__(self, cena, estado, extra=None):
        self.filme = tres.Filme(cena, lambda t, segs: estado(t, tempos(segs), segs))
        self.extra = extra          # extra(ctx, t_global, T): desenho 2D por cima do 3D
        self.segs = []

    def _tela(self, ctx, t, s):
        self.filme.quadro(ctx, s.t0 + t)
        topo_escuro(ctx)
        if self.extra:
            self.extra(ctx, s.t0 + t, tempos(self.segs))

    def seg(self, falas, header, **kw):
        s = Seg(falas, self._tela, header, **kw)
        s.continuo = True
        self.segs.append(s)

    def pergunta(self, fala, titulo):
        s = pq.seg_pergunta(fala, titulo, fundo=lambda ctx, t, s: self.filme.quadro(ctx, s.t0 + t))
        s.continuo = True
        self.segs.append(s)

    def preparo(self, segs, total):
        self.segs = segs
        self.filme.renderizar(segs, total)


def projetar(cam, alvo, fov, p, w=1080, h=1920):
    """Ponto 3D -> pixel do vídeo (mesma câmera do three.js), para etiquetas 2D presas a um objeto."""
    import math

    def sub(a, b):
        return [x - y for x, y in zip(a, b)]

    def norm(a):
        n = math.sqrt(sum(x * x for x in a)) or 1.0
        return [x / n for x in a]

    def cruz(a, b):
        return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    f = norm(sub(alvo, cam))
    r = norm(cruz(f, [0, 1, 0]))
    u = cruz(r, f)
    d = sub(p, cam)
    x, y, z = (sum(a * b for a, b in zip(d, e)) for e in (r, u, f))
    k = (h / 2) / math.tan(math.radians(fov) / 2)
    return w / 2 + k * x / max(1e-3, z), h / 2 - k * y / max(1e-3, z)


def etiqueta(ctx, texto, x, y, cor=(1, 1, 1), alfa=1.0, tam=36):
    """Etiqueta com fundo escuro centrada em (x, y), presa à área segura dos Shorts (100 a 950 px)."""
    if alfa <= 0.01:
        return
    ctx.select_font_face("Poppins ExtraBold", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(tam)
    w = ctx.text_extents(texto).x_advance
    x = min(950 - w / 2 - 14, max(100 + w / 2 + 14, x))
    ctx.set_source_rgba(0.03, 0.05, 0.10, 0.78 * alfa)
    ctx.rectangle(x - w / 2 - 14, y - tam * 0.75, w + 28, tam * 1.5)
    ctx.fill()
    ctx.set_source_rgba(*cor, alfa)
    ctx.move_to(x - w / 2, y + tam * 0.36)
    ctx.show_text(texto)
