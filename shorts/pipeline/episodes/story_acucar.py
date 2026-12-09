"""How is sugar made? (2D, padrão caprichado, curto). Wed 09/12/2026. Search: median 524k.

Facts:
- brown sugar is (usually) refined white sugar with some molasses added back;
- table sugar (sucrose) comes from sugarcane or sugar beets, and the refined product is the same molecule;
- process (cane): stalks are crushed to squeeze out juice, the juice is cleaned and boiled down into a thick syrup,
  sugar crystals grow in it; a centrifuge spins the crystals free of the dark molasses; raw sugar is refined
  (washed, filtered) into white sugar;
- sugarcane is a giant grass (can grow 4-6 m tall).
Tone: fun -> alegre.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import core  # noqa: E402
import personagem as pq  # noqa: E402
from core import W, WHITE, Seg, render, text_center  # noqa: E402

core.MUSICA = "divertido"
BRANCO = (0.99, 0.99, 0.98)
MASCAVO = (0.70, 0.45, 0.22)
MELACO = (0.25, 0.12, 0.04)
CANA = (0.55, 0.75, 0.30)
CALDO = (0.85, 0.80, 0.45)
METAL = (0.70, 0.72, 0.78)
FUNDO = ((0.55, 0.80, 0.95), (0.18, 0.40, 0.65))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def monte(ctx, x, y, r, cor, t=0.0):
    anim.sombra_chao(ctx, x, y + 20, r * 2.4)
    ctx.new_path()
    ctx.move_to(x - r * 1.2, y)
    ctx.curve_to(x - r * 0.8, y - r * 0.9, x + r * 0.8, y - r * 0.9, x + r * 1.2, y)
    ctx.close_path()
    ctx.set_source_rgb(*cor)
    ctx.fill()
    for i in range(18):   # cristais brilhando
        a = i * 2.4
        d = r * 0.6 * ((i * 37) % 100) / 100
        ctx.set_source_rgba(1, 1, 1, 0.5 + 0.5 * math.sin(t * 5 + i))
        ctx.rectangle(x + d * math.cos(a) - 3, y - r * 0.35 + d * 0.4 * math.sin(a) - 3, 6, 6)
        ctx.fill()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    k = ease((t - m1) / 0.8) if t > m1 else 0.0
    monte(ctx, 540, 1000 + 250 * (1 - entra), 190, tuple(a + (b - a) * k for a, b in zip(BRANCO, MASCAVO)), t)
    if t > m1:
        for i in range(6):   # melaço pingando no monte
            f = ((t - m1) * 1.4 + i / 6) % 1.0
            anim.esfera(ctx, 470 + i * 28, 700 + f * 200, 12, MELACO)
    anim.texto_pop(ctx, t - 0.3, ["BROWN", "SUGAR", "IS..."], 540, 480, size=76, cor=WHITE, intervalo=0.14)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["WHITE", "+", "MOLASSES"], 540, 610, size=80, cor=(1, 0.85, 0.5),
                       intervalo=0.12)


def d_cana(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.70, 0.95), (0.15, 0.35, 0.60), bokeh=(1, 1, 1))
    cresce = ease(t / 2.0)
    for i in range(9):   # canas crescendo
        x = 160 + i * 95
        h = (380 + (i % 3) * 60) * cresce
        ctx.set_source_rgb(*CANA)
        ctx.rectangle(x - 14, 1250 - h, 28, h)
        ctx.fill()
        ctx.set_source_rgb(0.40, 0.55, 0.20)
        for j in range(int(h / 70)):
            ctx.rectangle(x - 16, 1250 - j * 70 - 8, 32, 8)
            ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["A", "GIANT", "GRASS"], 540, 480, size=92, cor=WHITE)
    if len(s.items) > 1:
        anim.contador(ctx, t - s.mark(1), 540, 610, 5, dur=0.6, fmt="{:.0f}", sufixo=" METERS TALL", size=72,
                      cor=(1, 0.9, 0.3), som=None)


def d_prensa(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    for i, y in enumerate((820, 960)):   # dois rolos esmagando
        anim.esfera(ctx, 540, y, 110, METAL)
        ctx.set_source_rgb(0.45, 0.47, 0.52)
        ctx.set_line_width(8)
        a = t * 4 * (1 if i else -1)
        ctx.move_to(540 + 90 * math.cos(a), y + 90 * math.sin(a))
        ctx.line_to(540 - 90 * math.cos(a), y - 90 * math.sin(a))
        ctx.stroke()
    x = -100 + ((t * 300) % 700)   # cana entrando
    ctx.set_source_rgb(*CANA)
    ctx.rectangle(x - 200, 875, 200, 30)
    ctx.fill()
    for i in range(10):   # caldo escorrendo
        f = (t * 1.5 + i / 10) % 1.0
        anim.esfera(ctx, 600 + (i % 3) * 25, 1060 + f * 180, 10, CALDO)
    anim.texto_pop(ctx, t - 0.3, ["CRUSHED", "FOR", "JUICE"], 540, 480, size=88, cor=WHITE)


def d_ferve(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.22, 0.08), (0.12, 0.05, 0.02), bokeh=(1, 0.6, 0.3))
    anim.sombra_chao(ctx, 540, 1180, 600)
    anim.cilindro(ctx, 540, 780, 460, 360, METAL)
    k = ease(t / 2.5)
    ctx.save()
    ctx.new_path()
    ctx.rectangle(320, 800, 440, 320)
    ctx.clip()
    ctx.set_source_rgb(*tuple(a + (b - a) * k for a, b in zip(CALDO, MASCAVO)))
    ctx.paint()
    anim.bolhas(ctx, t, 330, 750, 810, 1110, n=25, r=9, alpha=0.6)
    for i in range(int(20 * k)):   # cristais nascendo
        ctx.set_source_rgba(1, 1, 1, 0.9)
        ctx.rectangle(340 + (i * 53) % 400, 830 + (i * 31) % 260, 10, 10)
        ctx.fill()
    ctx.restore()
    anim.texto_pop(ctx, t - 0.3, ["BOILED", "TO", "CRYSTALS"], 540, 480, size=88, cor=WHITE)


def d_centrifuga(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    giro = t * 10
    ctx.new_path()
    ctx.arc(540, 900, 260, 0, 2 * math.pi)
    ctx.set_source_rgb(*METAL)
    ctx.fill()
    ctx.new_path()
    ctx.arc(540, 900, 220, 0, 2 * math.pi)
    ctx.set_source_rgb(*tuple(a + (b - a) * ease(t / 2.5) for a, b in zip(MASCAVO, BRANCO)))
    ctx.fill()
    for i in range(16):   # melaço voando para fora
        a = giro + i * math.pi / 8
        d = 270 + ((t * 300 + i * 20) % 120)
        anim.esfera(ctx, 540 + d * math.cos(a), 900 + d * math.sin(a), 10, MELACO)
    anim.texto_pop(ctx, t - 0.3, ["SPUN", "CLEAN"], 540, 480, size=100, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["MOLASSES", "FLIES", "OFF"], 540, 1240, size=64, cor=(1, 0.85, 0.5))


SEGMENTS = [
    Seg(["Brown sugar is just white sugar", "with molasses added back."], d_gancho, {"title": "HOW IS SUGAR MADE?"},
        tail=0.2),
    Seg(["Most sugar starts as sugarcane, a giant grass.", "It can grow five meters tall."], d_cana,
        {"big": "CANE", "color": CANA}, tail=0.2),
    Seg(["The stalks are crushed between huge rollers", "to squeeze out the sweet juice."], d_prensa,
        {"big": "CRUSH", "color": CALDO}, tail=0.2),
    Seg(["The juice is boiled down until sugar crystals grow."], d_ferve,
        {"big": "BOIL", "color": (1, 0.6, 0.25)}, tail=0.2),
    Seg(["A spinning drum flings the dark molasses away.", "What's left is pure white sugar."], d_centrifuga,
        {"big": "SPIN", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("White or brown sugar in your coffee?", "WHITE OR BROWN?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
