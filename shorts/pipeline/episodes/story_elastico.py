"""How are rubber bands made? (2D, padrão caprichado, curto). Sun 13/12/2026. Search: median 531k.

Facts:
- rubber bands are sliced from a long rubber tube, like cutting rings off a hose;
- the rubber band was patented in 1845 in London by Stephen Perry;
- factory: natural rubber is mixed (with pigments, curing agents), extruded into a long hollow tube, the tube is
  put on poles/mandrels and cured with heat (vulcanized) so it stays stretchy, then a machine slices it into rings;
- the width of each slice decides how wide the band is.
Tone: fun -> pop.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import core  # noqa: E402
import personagem as pq  # noqa: E402
from core import W, WHITE, Seg, render, text_center  # noqa: E402

core.MUSICA = "animado"
BEGE = (0.85, 0.70, 0.45)
CORES = [(0.95, 0.30, 0.30), (0.30, 0.60, 0.95), (0.40, 0.80, 0.40), (1.0, 0.80, 0.20), BEGE]
METAL = (0.70, 0.72, 0.78)
FUNDO = ((0.95, 0.70, 0.30), (0.50, 0.25, 0.08))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def tubo(ctx, x0, x1, y, r, cor):
    ctx.set_source_rgb(*cor)
    ctx.rectangle(x0, y - r, x1 - x0, 2 * r)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.3)
    ctx.rectangle(x0, y - r * 0.7, x1 - x0, r * 0.25)
    ctx.fill()
    ctx.save()
    ctx.translate(x1, y)
    ctx.scale(0.35, 1)
    ctx.new_path()
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.set_source_rgb(*tuple(c * 0.85 for c in cor))
    ctx.fill()
    ctx.new_path()
    ctx.arc(0, 0, r * 0.7, 0, 2 * math.pi)
    ctx.set_source_rgb(0.15, 0.10, 0.05)
    ctx.fill()
    ctx.restore()


def anel(ctx, x, y, r, cor, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(1, 0.55)
    ctx.new_path()
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.set_source_rgb(*cor)
    ctx.set_line_width(14)
    ctx.stroke()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    tubo(ctx, 140 - 400 * (1 - entra), 760, 950, 90, CORES[0])
    if t > m1:
        n = int(min(1.0, (t - m1) / 1.0) * 6)
        for i in range(n):   # anéis caindo da ponta
            anel(ctx, 860 + (i % 2) * 40, 1080 + i * 25, 90, CORES[0], ang=i * 0.2)
        core.evento_som("pop", t - m1)
    anim.texto_pop(ctx, t - 0.3, ["SLICED", "FROM", "A..."], 540, 470, size=92, cor=WHITE, intervalo=0.14)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["TUBE"], 540, 600, size=120, cor=(1, 0.95, 0.6))


def d_perry(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.25, 0.20), (0.08, 0.06, 0.04), bokeh=(1, 0.9, 0.7))
    anim.contador(ctx, t - 0.3, 540, 470, 1845, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    for i in range(5):
        anel(ctx, 540, 900 + i * 20, 150 - i * 8, CORES[i], ang=i * 0.3 + t * 0.2)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["LONDON", "PATENT"], 540, 600, size=86, cor=(1, 0.95, 0.6))


def d_extrusao(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    anim.bloco_3d(ctx, 60, 860, 220, 180, 40, METAL)   # extrusora
    comp = 200 + 700 * ease((t - 0.3) / 2.0)
    tubo(ctx, 280, 280 + comp, 950, 50, BEGE)
    anim.texto_pop(ctx, t - 0.3, ["SQUEEZED", "INTO", "A", "HOSE"], 540, 470, size=84, cor=WHITE, intervalo=0.12)


def d_cura(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.20, 0.08), (0.12, 0.05, 0.02), bokeh=(1, 0.6, 0.3))
    for i in range(4):   # tubos em varas no forno
        y = 780 + i * 110
        tubo(ctx, 160, 920, y, 36, BEGE)
    anim.brilho(ctx, 540, 940, 380, (1, 0.5, 0.15), 0.4)
    anim.texto_pop(ctx, t - 0.3, ["HEATED", "TO", "STAY", "STRETCHY"], 540, 470, size=80, cor=WHITE,
                   intervalo=0.12)


def d_fatia(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    tubo(ctx, 100, 600, 900, 70, CORES[1])
    ciclo = (t * 2.5) % 1.0   # lâmina batendo
    ctx.set_source_rgb(*METAL)
    ctx.rectangle(620, 720 + 120 * math.sin(ciclo * math.pi), 20, 200)
    ctx.fill()
    n = int(t * 4)
    for i in range(min(n, 14)):   # pilha de elásticos
        anel(ctx, 820 + (i % 3) * 30, 1100 - (i // 3) * 22, 75, CORES[i % 5], ang=i)
    anim.texto_pop(ctx, t - 0.3, ["SLICED", "INTO", "RINGS"], 540, 470, size=92, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["WIDER", "SLICE", "=", "WIDER", "BAND"], 540, 600, size=64,
                       cor=(1, 0.95, 0.6), intervalo=0.1)


SEGMENTS = [
    Seg(["Rubber bands are sliced from", "one long rubber tube."], d_gancho,
        {"title": "HOW ARE RUBBER BANDS MADE?"}, tail=0.2),
    Seg(["The rubber band was first patented in London,", "back in eighteen forty five."], d_perry,
        {"big": "THE FIRST", "color": WHITE}, tail=0.2),
    Seg(["Raw rubber is mixed with color,", "and squeezed out like a long hose."], d_extrusao,
        {"big": "SQUEEZE", "color": BEGE}, tail=0.2),
    Seg(["The tube is baked with heat,", "so it stays stretchy and snaps back."], d_cura,
        {"big": "BAKE", "color": (1, 0.6, 0.25)}, tail=0.2),
    Seg(["Then a fast blade slices it into rings.", "A wider slice makes a wider band.", "Then they're bagged by the thousands."], d_fatia,
        {"big": "SLICE", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Did you ever shoot a rubber band?", "GUILTY?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
