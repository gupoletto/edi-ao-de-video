"""How are plastic bottles made? (2D, padrão caprichado, curto). Mon 14/12/2026. Search: median 2.49M.

Facts:
- PET bottles start as "preforms": small, thick test-tube shapes with the screw thread already finished, made by
  injection molding;
- in stretch blow molding, the preform is heated, a rod stretches it down and high-pressure air blows it out against a
  bottle-shaped mold in a fraction of a second; the mold is chilled so the bottle sets immediately;
- fast machines blow tens of thousands of bottles an hour;
- recycled PET can be spun into polyester fiber, e.g. fleece jackets.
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
PET = (0.75, 0.90, 1.0)
TAMPA = (0.20, 0.50, 0.95)
METAL = (0.70, 0.72, 0.78)
CASACO = (0.95, 0.40, 0.30)
FUNDO = ((0.30, 0.65, 0.95), (0.06, 0.20, 0.45))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def garrafa(ctx, x, y, k=1.0, s=1.0, alpha=0.75):
    """k=0: pré-forma (tubinho); k=1: garrafa cheia de ar. Interpola largura e altura."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    larg = 34 + 86 * k
    alt = 150 + 250 * k
    ctx.new_path()
    ctx.move_to(-28, -alt / 2 - 20)
    ctx.line_to(28, -alt / 2 - 20)
    ctx.line_to(28, -alt / 2 + 20)
    ctx.curve_to(larg, -alt / 2 + 40 + 20 * k, larg, -alt / 2 + 60, larg, -alt / 2 + 90 * k + 30)
    ctx.line_to(larg, alt / 2 - 30)
    ctx.curve_to(larg, alt / 2, larg * 0.6, alt / 2 + 10, 0, alt / 2 + 10)
    ctx.curve_to(-larg * 0.6, alt / 2 + 10, -larg, alt / 2, -larg, alt / 2 - 30)
    ctx.line_to(-larg, -alt / 2 + 90 * k + 30)
    ctx.curve_to(-larg, -alt / 2 + 60, -larg, -alt / 2 + 40 + 20 * k, -28, -alt / 2 + 20)
    ctx.close_path()
    ctx.set_source_rgba(*PET, alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(1, 1, 1, 0.8)
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.5)
    ctx.rectangle(-larg * 0.6, -alt / 2 + 80, 10, alt * 0.6)
    ctx.fill()
    ctx.set_source_rgb(*TAMPA)
    ctx.rectangle(-32, -alt / 2 - 50, 64, 32)
    ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    k = ease((t - m1) / 0.4) if t > m1 else 0.0
    garrafa(ctx, 540, 920 + 250 * (1 - entra), 1.0 - k, 1.3)
    anim.texto_pop(ctx, t - 0.3, ["EVERY", "BOTTLE", "WAS..."], 540, 470, size=72, cor=WHITE, intervalo=0.14)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["THIS", "TINY"], 540, 600, size=110, cor=(1, 0.95, 0.5))


def d_preforma(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    for i in range(10):   # pré-formas caindo em fila
        f = (t * 0.8 + i / 10) % 1.0
        garrafa(ctx, 160 + (i % 5) * 190, 700 + f * 500, 0.0, 0.9)
    anim.texto_pop(ctx, t - 0.3, ["PREFORM"], 540, 470, size=110, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["THREAD", "ALREADY", "DONE"], 540, 600, size=72, cor=(1, 0.95, 0.5),
                       intervalo=0.12)


def d_sopra(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.20, 0.08), (0.12, 0.05, 0.02), bokeh=(1, 0.6, 0.3))
    k = ease((t - 1.0) / 0.35)   # sopro rápido dentro do molde
    ctx.set_source_rgb(*METAL)   # duas metades do molde
    ctx.rectangle(330, 700, 90, 480)
    ctx.rectangle(660, 700, 90, 480)
    ctx.fill()
    anim.brilho(ctx, 540, 940, 180, (1, 0.5, 0.15), 0.5 * (1 - k))
    garrafa(ctx, 540, 940, k, 1.15, alpha=0.85)
    if k > 0 and k < 1:
        anim.tremor(ctx, t - 1.0, forca=6, dur=0.2)
    if t > 1.0:
        core.evento_som("pop", t - 1.0)
    anim.texto_pop(ctx, t - 0.3, ["HEATED", "&", "BLOWN"], 540, 470, size=96, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["IN", "A", "BLINK"], 540, 600, size=84, cor=(1, 0.95, 0.5))


def d_linha(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    ctx.set_source_rgb(0.25, 0.27, 0.30)
    ctx.rectangle(0, 1100, W, 24)
    ctx.fill()
    for i in range(8):
        x = -150 + ((t * 500 + i * 170) % 1400)
        garrafa(ctx, x, 960, 1.0, 0.6)
    anim.contador(ctx, t - 0.3, 540, 470, 50000, dur=1.2, fmt="{:,.0f}", sufixo=" AN HOUR", size=86, cor=WHITE)


def d_casaco(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.35, 0.55, 0.35), (0.08, 0.18, 0.08), bokeh=(1, 1, 0.9))
    k = ease((t - 0.5) / 1.2)
    for i in range(5):   # garrafas virando fios
        garrafa(ctx, 200 + i * 60, 900 - 200 * k, 1.0, 0.45, alpha=0.75 * (1 - k))
    ctx.set_source_rgb(*CASACO)   # jaqueta de fleece
    ctx.new_path()
    ctx.move_to(600, 760)
    ctx.line_to(820, 760)
    ctx.line_to(900, 880)
    ctx.line_to(850, 920)
    ctx.line_to(820, 880)
    ctx.line_to(820, 1120)
    ctx.line_to(600, 1120)
    ctx.line_to(600, 880)
    ctx.line_to(570, 920)
    ctx.line_to(520, 880)
    ctx.close_path()
    ctx.save()
    ctx.translate(0, 0)
    ctx.set_source_rgba(*CASACO, k)
    ctx.fill()
    ctx.restore()
    anim.texto_pop(ctx, t - 0.3, ["RECYCLED", "INTO..."], 540, 470, size=92, cor=WHITE, intervalo=0.14)
    anim.texto_pop(ctx, t - 1.3, ["JACKETS"], 540, 600, size=100, cor=(1, 0.8, 0.6))


SEGMENTS = [
    Seg(["Every plastic bottle you've ever held", "started out this tiny."], d_gancho, {"title": "HOW ARE BOTTLES MADE?"}, tail=0.2),
    Seg(["It's called a preform, a little plastic tube.", "The screw top is already finished."], d_preforma,
        {"big": "STEP 1", "color": WHITE}, tail=0.2),
    Seg(["It's heated, dropped in a mold, and blasted with air.", "It inflates in a blink."], d_sopra,
        {"big": "BLOW", "color": (1, 0.6, 0.25)}, tail=0.2),
    Seg(["Fast machines can blow", "about fifty thousand bottles every hour."], d_linha,
        {"big": "FAST", "color": WHITE}, tail=0.2),
    Seg(["And recycled bottles can be spun", "into cozy fleece jackets."], d_casaco,
        {"big": "RECYCLE", "color": (0.7, 1, 0.7)}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Do you recycle your bottles?", "DO YOU RECYCLE?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
