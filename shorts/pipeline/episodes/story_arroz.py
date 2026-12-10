"""How is rice made? (2D, padrão caprichado, curto). Thu 10/12/2026. Search: median 542k.

Facts:
- all rice starts as brown rice under its hull; white rice is brown rice with the bran layer polished off;
- rice paddies are often flooded: rice tolerates standing water better than most weeds, so the water helps control
  them;
- after harvest the grains are dried, then a huller removes the inedible husk (giving brown rice); milling/polishing
  removes the bran and germ (giving white rice), which keeps longer;
- rice is a staple for more than half of the world's people.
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
BRANCO = (0.99, 0.98, 0.94)
INTEGRAL = (0.75, 0.55, 0.30)
CASCA = (0.85, 0.70, 0.35)
VERDE = (0.40, 0.75, 0.30)
AGUA = (0.45, 0.70, 0.90)
FUNDO = ((0.55, 0.75, 0.45), (0.15, 0.30, 0.12))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def grao(ctx, x, y, s=1.0, cor=BRANCO, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s * 0.45, s)
    anim.esfera(ctx, 0, 0, 60, cor)
    ctx.restore()


def tigela(ctx, x, y, cor):
    anim.sombra_chao(ctx, x, y + 150, 460)
    for i in range(40):
        grao(ctx, x - 180 + (i * 37) % 360, y - 30 + (i * 13) % 40, 0.5, cor, ang=i)
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(230, 160)
    ctx.arc(0, 0, 1, 0, math.pi)
    ctx.restore()
    ctx.set_source_rgb(0.85, 0.30, 0.25)
    ctx.fill()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    k = ease((t - m1) / 0.8) if t > m1 else 0.0
    tigela(ctx, 540, 930 + 250 * (1 - entra), tuple(a + (b - a) * k for a, b in zip(BRANCO, INTEGRAL)))
    anim.texto_pop(ctx, t - 0.3, ["WHITE", "RICE", "IS..."], 540, 470, size=92, cor=WHITE, intervalo=0.14)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["BROWN", "RICE"], 540, 600, size=100, cor=(1, 0.85, 0.5))


def d_campo(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.55, 0.80, 0.95), (0.30, 0.55, 0.75), bokeh=(1, 1, 1))
    ctx.set_source_rgb(*AGUA)   # campo alagado
    ctx.rectangle(0, 940, W, 400)
    ctx.fill()
    for i in range(18):   # mudas
        x = 60 + (i % 9) * 120
        y = 960 + (i // 9) * 140
        h = 120 * ease(t / 2.0)
        ctx.set_source_rgb(*VERDE)
        ctx.set_line_width(8)
        for d in (-12, 0, 12):
            ctx.move_to(x, y)
            ctx.line_to(x + d + 6 * math.sin(t * 2 + i), y - h)
        ctx.stroke()
    anim.texto_pop(ctx, t - 0.3, ["FLOODED", "FIELDS"], 540, 480, size=96, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["WEEDS", "DROWN"], 540, 610, size=84, cor=(1, 0.95, 0.6))


def d_casca(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    k = ease((t - 0.5) / 1.0)
    for lado in (-1, 1):   # casca se abrindo
        ctx.save()
        ctx.translate(540 + lado * 160 * k, 920)
        ctx.rotate(lado * 0.5 * k)
        ctx.scale(0.5, 1)
        ctx.new_path()
        ctx.arc(lado * 20, 0, 160, math.pi / 2 if lado > 0 else -math.pi / 2,
                -math.pi / 2 if lado > 0 else math.pi / 2)
        ctx.set_source_rgb(*CASCA)
        ctx.fill()
        ctx.restore()
    grao(ctx, 540, 920, 2.2, INTEGRAL)
    anim.texto_pop(ctx, t - 0.3, ["HUSK", "OFF"], 540, 480, size=100, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["=", "BROWN", "RICE"], 540, 610, size=80, cor=(1, 0.85, 0.5))


def d_polir(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    k = ease((t - 0.3) / 2.0)
    for i in range(12):   # grãos girando e clareando
        a = t * 3 + i * math.pi / 6
        grao(ctx, 540 + 220 * math.cos(a), 920 + 220 * math.sin(a), 0.9,
             tuple(a2 + (b - a2) * k for a2, b in zip(INTEGRAL, BRANCO)), ang=a)
    for i in range(16):   # farelo voando
        f = (t * 1.2 + i / 16) % 1.0
        anim.esfera(ctx, 540 + (300 + f * 150) * math.cos(i), 920 + (300 + f * 150) * math.sin(i), 6, INTEGRAL)
    anim.texto_pop(ctx, t - 0.3, ["POLISHED", "WHITE"], 540, 480, size=96, cor=WHITE)


def d_mundo(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.20, 0.45, 0.70), (0.05, 0.12, 0.25), bokeh=(1, 1, 1))
    anim.esfera(ctx, 540, 930, 240, (0.25, 0.55, 0.85))
    k = ease((t - 0.4) / 1.2)
    ctx.new_path()   # metade do globo
    ctx.move_to(540, 930)
    ctx.arc(540, 930, 240, -math.pi / 2, -math.pi / 2 + math.pi * k)
    ctx.close_path()
    ctx.set_source_rgba(*BRANCO, 0.9)
    ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["HALF", "THE", "WORLD"], 540, 480, size=96, cor=WHITE)


SEGMENTS = [
    Seg(["White rice is just brown rice", "with its skin polished off."], d_gancho,
        {"title": "HOW IS RICE MADE?"}, tail=0.2),
    Seg(["Rice often grows in flooded fields.", "The water drowns most weeds, but not rice."], d_campo,
        {"big": "GROW", "color": (0.85, 1, 0.65)}, tail=0.2),
    Seg(["After harvest, a machine strips off the hard husk.", "That's brown rice."], d_casca,
        {"big": "HUSK", "color": CASCA}, tail=0.2),
    Seg(["Polish off the brown layer, and you get white rice.", "It lasts much longer on the shelf."], d_polir,
        {"big": "POLISH", "color": WHITE}, tail=0.2),
    Seg(["More than half the people on Earth eat it every day."], d_mundo,
        {"big": "WORLD", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("White rice or brown rice?", "WHITE OR BROWN?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
