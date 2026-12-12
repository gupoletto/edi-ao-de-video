"""How is vanilla made? (2D, padrão caprichado, curto). Sat 12/12/2026. Search: median 80k.

Facts:
- vanilla comes from the seed pods of an orchid (Vanilla planifolia); outside its native Mexico, where specific bees
  pollinate it, nearly every flower is pollinated by hand;
- the quick hand method was discovered in 1841 by Edmond Albius, a 12-year-old enslaved boy on Réunion island;
- each flower opens for only about one day;
- the green pods have no vanilla smell at first: they are blanched, "sweated" and sun-dried for months until they
  turn dark brown and fragrant;
- it's the second most expensive spice, after saffron.
Tone: calm -> lofi.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import core  # noqa: E402
import personagem as pq  # noqa: E402
from core import W, WHITE, Seg, render, text_center  # noqa: E402

core.MUSICA = "calmo"
FLOR = (0.98, 0.95, 0.75)
VAGEM_V = (0.40, 0.65, 0.25)
VAGEM_M = (0.25, 0.15, 0.08)
FOLHA = (0.25, 0.55, 0.25)
FUNDO = ((0.35, 0.55, 0.30), (0.08, 0.18, 0.08))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def flor(ctx, x, y, s=1.0, abre=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    for i in range(6):
        a = i * math.pi / 3
        ctx.save()
        ctx.rotate(a)
        ctx.scale(1, 0.45 + 0.55 * abre)
        ctx.new_path()
        ctx.move_to(0, 0)
        ctx.curve_to(40, -40, 40, -120, 0, -150)
        ctx.curve_to(-40, -120, -40, -40, 0, 0)
        ctx.set_source_rgb(*FLOR)
        ctx.fill()
        ctx.restore()
    anim.esfera(ctx, 0, 0, 30, (1.0, 0.85, 0.35))
    ctx.restore()


def vagem(ctx, x, y, cor, s=1.0, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    ctx.set_line_width(26)
    ctx.set_line_cap(1)
    ctx.set_source_rgb(*cor)
    ctx.move_to(0, -140)
    ctx.curve_to(15, -40, -15, 40, 0, 140)
    ctx.stroke()
    ctx.set_line_cap(0)
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    flor(ctx, 540, 940 + 250 * (1 - entra), 1.3)
    if t > m1:   # mão com um palito tocando a flor
        k = ease((t - m1) / 0.5)
        ctx.set_source_rgb(0.95, 0.80, 0.68)
        ctx.new_path()
        ctx.arc(900 - 240 * k, 1150 - 150 * k, 70, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_source_rgb(0.85, 0.75, 0.55)
        ctx.set_line_width(10)
        ctx.move_to(900 - 240 * k, 1150 - 150 * k)
        ctx.line_to(660 - 240 * k + 240, 1000 - 150 * k + 50)
        ctx.stroke()
    anim.texto_pop(ctx, t - 0.3, ["EVERY", "FLOWER", "IS..."], 540, 470, size=74, cor=WHITE, intervalo=0.14)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["HAND", "POLLINATED"], 540, 590, size=84, cor=(1, 0.95, 0.6))


def d_orquidea(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    ctx.set_source_rgb(*FOLHA)   # cipó
    ctx.set_line_width(18)
    ctx.move_to(100, 1300)
    ctx.curve_to(400, 1000, 600, 1100, 980, 700)
    ctx.stroke()
    for i, (x, y) in enumerate(((330, 1060), (620, 1010), (850, 820))):
        flor(ctx, x, y, 0.6 * max(ease((t - i * 0.3) / 0.5), 0.01))
    anim.texto_pop(ctx, t - 0.3, ["IT'S", "AN", "ORCHID"], 540, 470, size=96, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["OPEN", "1", "DAY"], 540, 600, size=86, cor=(1, 0.95, 0.6))


def d_menino(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.25, 0.45, 0.70), (0.06, 0.12, 0.25), bokeh=(1, 1, 1))
    anim.contador(ctx, t - 0.3, 540, 470, 1841, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    flor(ctx, 540, 960, 0.9)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["A", "12-YEAR-OLD"], 540, 600, size=84, cor=(1, 0.95, 0.6))


def d_cura(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.70, 0.50, 0.25), (0.25, 0.15, 0.05), bokeh=(1, 0.9, 0.7))
    anim.brilho(ctx, 880, 640, 160, (1, 0.9, 0.4), 0.8)
    anim.esfera(ctx, 880, 640, 70, (1, 0.85, 0.2))
    k = ease((t - 0.3) / 2.2)
    for i in range(7):
        cor = tuple(a + (b - a) * k for a, b in zip(VAGEM_V, VAGEM_M))
        vagem(ctx, 220 + i * 100, 1000, cor, 1.0, ang=0.15 * math.sin(i))
    anim.texto_pop(ctx, t - 0.3, ["MONTHS", "IN", "THE", "SUN"], 540, 470, size=84, cor=WHITE, intervalo=0.12)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["GREEN", "TO", "BROWN"], 540, 600, size=80, cor=(1, 0.85, 0.5))


def d_caro(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    for i in range(3):
        vagem(ctx, 420 + i * 120, 980, VAGEM_M, 1.1, ang=0.2 * (i - 1))
    anim.texto_pop(ctx, t - 0.3, ["#2", "MOST", "EXPENSIVE"], 540, 470, size=70, cor=WHITE, intervalo=0.12)
    anim.texto_pop(ctx, t - 1.2, ["SPICE"], 540, 610, size=100, cor=(1, 0.95, 0.6))


SEGMENTS = [
    Seg(["Almost every vanilla flower on Earth", "is pollinated by hand."], d_gancho,
        {"title": "HOW IS VANILLA MADE?"}, tail=0.2),
    Seg(["Vanilla comes from an orchid.", "Each flower opens for just one day."], d_orquidea,
        {"big": "ORCHID", "color": FLOR}, tail=0.2),
    Seg(["The trick was found in eighteen forty one,", "by a twelve year old boy."], d_menino,
        {"big": "THE TRICK", "color": WHITE}, tail=0.2),
    Seg(["The green pods don't smell like vanilla yet.", "They dry in the sun for months, until they turn brown."],
        d_cura, {"big": "CURE", "color": (1, 0.85, 0.5)}, tail=0.2),
    Seg(["All that work is why vanilla is", "the second most expensive spice."], d_caro,
        {"big": "PRICEY", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Vanilla or chocolate ice cream?", "VANILLA OR CHOCOLATE?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
