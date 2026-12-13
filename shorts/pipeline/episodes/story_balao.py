"""How are balloons made? (2D, padrão caprichado, curto). Sun 13/12/2026. Search: median 958k.

Facts:
- latex balloons are made from natural latex, the milky sap of rubber trees, collected by cutting thin grooves in the
  bark (tapping) so the sap drips into cups;
- the first rubber balloons were made by Michael Faraday in 1824 for his experiments with hydrogen;
- factory: balloon-shaped molds ("formers") are dipped in a coagulant, then in liquid latex, a brush rolls the lip,
  they're cured (vulcanized) in an oven, and blasts of air/brushes strip the balloons off.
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
CORES = [(0.95, 0.25, 0.30), (0.25, 0.60, 0.95), (1.0, 0.80, 0.20), (0.35, 0.80, 0.40), (0.75, 0.35, 0.90)]
LATEX = (0.97, 0.95, 0.88)
TRONCO = (0.45, 0.32, 0.20)
METAL = (0.70, 0.72, 0.78)
FUNDO = ((0.45, 0.75, 0.95), (0.15, 0.35, 0.65))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def balao(ctx, x, y, r=90, cor=CORES[0], fio=True, t=0.0):
    if fio:
        ctx.set_source_rgba(1, 1, 1, 0.8)
        ctx.set_line_width(3)
        ctx.new_path()
        ctx.move_to(x, y + r * 1.15)
        ctx.curve_to(x + 20 * math.sin(t * 2), y + r * 1.6, x - 20, y + r * 2.0, x, y + r * 2.6)
        ctx.stroke()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(0.88, 1.05)
    anim.esfera(ctx, 0, 0, r, cor)
    ctx.restore()
    ctx.new_path()
    ctx.move_to(x - 10, y + r * 1.15)
    ctx.line_to(x + 10, y + r * 1.15)
    ctx.line_to(x, y + r * 1.02)
    ctx.close_path()
    ctx.set_source_rgb(*cor)
    ctx.fill()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    for i in range(5):
        k = ease((t - i * 0.12) / 0.6)
        balao(ctx, 200 + i * 170, 930 + 300 * (1 - k) + 20 * math.sin(t * 2 + i), 90, CORES[i], t=t)
    anim.texto_pop(ctx, t - 0.3, ["MADE", "FROM..."], 540, 470, size=96, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["TREE", "SAP"], 540, 600, size=110, cor=(1, 0.95, 0.6))


def d_seiva(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.25, 0.50, 0.25), (0.06, 0.15, 0.06), bokeh=(1, 1, 0.8))
    ctx.set_source_rgb(*TRONCO)
    ctx.rectangle(380, 560, 240, 720)
    ctx.fill()
    k = ease((t - 0.3) / 0.8)   # sulcos em diagonal
    ctx.set_source_rgb(0.30, 0.20, 0.12)
    ctx.set_line_width(10)
    for i in range(4):
        ctx.move_to(380, 700 + i * 60)
        ctx.line_to(380 + 240 * k, 740 + i * 60)
    ctx.stroke()
    for i in range(6):   # gotas brancas
        f = (t * 0.9 + i / 6) % 1.0
        anim.esfera(ctx, 610, 960 + f * 120, 12, LATEX)
    ctx.set_source_rgb(0.55, 0.40, 0.25)   # copinho
    ctx.rectangle(570, 1090, 90, 70)
    ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["RUBBER", "TREE", "MILK"], 540, 470, size=90, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["LATEX"], 540, 600, size=100, cor=LATEX)


def d_faraday(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.25, 0.20), (0.08, 0.06, 0.04), bokeh=(1, 0.9, 0.7))
    anim.contador(ctx, t - 0.3, 540, 470, 1824, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    balao(ctx, 540, 900, 110 + 20 * ease((t - 0.8) / 1.0), (0.95, 0.95, 0.90), t=t)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SCIENCE", "TOOL"], 540, 600, size=90, cor=(1, 0.95, 0.6))


def d_molde(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    ctx.set_source_rgb(*LATEX)   # tanque de látex
    ctx.rectangle(140, 1040, 800, 200)
    ctx.fill()
    mergulho = 0.5 - 0.5 * math.cos(t * 2.5)
    for i in range(6):   # formas descendo e subindo coloridas
        x = 210 + i * 132
        y = 820 + 200 * mergulho
        ctx.set_source_rgb(*METAL)
        ctx.rectangle(x - 6, 600, 12, y - 700)
        ctx.fill()
        cor = CORES[i % 5] if t > 1.2 else (0.85, 0.85, 0.85)
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(0.8, 1.1)
        anim.esfera(ctx, 0, 0, 55, cor)
        ctx.restore()
    anim.texto_pop(ctx, t - 0.3, ["DIPPED", "IN", "LATEX"], 540, 470, size=90, cor=WHITE)


def d_solta(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    for i in range(8):   # balões voando das formas
        f = (t * 0.6 + i / 8) % 1.0
        balao(ctx, 140 + (i * 113) % 820, 1250 - f * 700, 50, CORES[i % 5], fio=False)
    anim.brilho(ctx, 540, 940, 380, (1, 0.6, 0.2), 0.25)
    anim.texto_pop(ctx, t - 0.3, ["BAKED", "&", "BLOWN", "OFF"], 540, 470, size=86, cor=WHITE, intervalo=0.12)


SEGMENTS = [
    Seg(["Your party balloons", "are made from tree sap."], d_gancho, {"title": "HOW ARE BALLOONS MADE?"},
        tail=0.2),
    Seg(["Rubber trees are cut, and they drip a white milk.", "It's called latex."], d_seiva,
        {"big": "SAP", "color": LATEX}, tail=0.2),
    Seg(["The first rubber balloon was made in eighteen twenty four,", "by scientist Michael Faraday."],
        d_faraday, {"big": "THE FIRST", "color": WHITE}, tail=0.2),
    Seg(["Today, balloon shaped molds dip into liquid latex,", "and come out coated."], d_molde,
        {"big": "DIP", "color": WHITE}, tail=0.2),
    Seg(["They're baked to toughen up,", "and blasts of air pop them off the molds."], d_solta,
        {"big": "BAKE", "color": (1, 0.8, 0.4)}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("What's your favorite balloon color?", "FAVORITE COLOR?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
