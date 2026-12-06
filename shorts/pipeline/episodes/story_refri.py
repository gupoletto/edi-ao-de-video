"""How is soda made? (2D, padrão caprichado, curto). Sun 06/12/2026. Search: median 248k.

Facts:
- a sealed can of soda holds roughly 2-3 atmospheres of pressure at room temperature (~30-40 psi), similar to a car
  tire (said "about the same as a car tire");
- carbonation: CO2 gas is forced into very cold water under pressure; cold water holds much more CO2;
- syrup (sweetener, flavor, acid such as phosphoric/citric, color) is mixed with the carbonated water;
- filling lines fill and seal cans in a fraction of a second, up to around 2,000 cans a minute on fast lines,
  sealing immediately so the gas can't escape;
- when you open it, pressure drops and CO2 comes out as bubbles.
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
VERMELHO = (0.88, 0.15, 0.18)
REFRI = (0.35, 0.15, 0.06)
AGUA = (0.55, 0.80, 1.0)
METAL = (0.78, 0.80, 0.85)
FUNDO = ((0.90, 0.25, 0.25), (0.35, 0.05, 0.08))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lata(ctx, x, y, s=1.0, cor=VERMELHO, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 200, 260)
    anim.cilindro(ctx, 0, -190, 220, 380, cor)
    ctx.set_source_rgb(1, 1, 1)   # onda branca genérica (sem marca)
    ctx.set_line_width(14)
    ctx.new_path()
    for i in range(30):
        xx = -110 + i * 220 / 29
        ctx.line_to(xx, 0 + 20 * math.sin(xx * 0.04))
    ctx.stroke()
    ctx.restore()


def pneu(ctx, x, y, r=120, giro=0.0):
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source_rgb(0.12, 0.12, 0.13)
    ctx.fill()
    ctx.new_path()
    ctx.arc(x, y, r * 0.55, 0, 2 * math.pi)
    ctx.set_source_rgb(*METAL)
    ctx.fill()
    for i in range(5):
        a = giro + i * 2 * math.pi / 5
        ctx.set_source_rgb(0.5, 0.52, 0.56)
        ctx.set_line_width(10)
        ctx.move_to(x, y)
        ctx.line_to(x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a))
        ctx.stroke()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.8))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    lata(ctx, 380, 960 + 250 * (1 - entra), 1.0)
    if t > m1:
        tc = t - m1
        core.evento_som("pop", tc)
        pneu(ctx, 760, 990 + 300 * (1 - ease(tc / 0.4)), 150, giro=t * 3)
        anim.texto_pop(ctx, tc, ["=", "A", "CAR", "TIRE"], 540, 610, size=84, cor=(1, 0.9, 0.3), intervalo=0.12)
    anim.texto_pop(ctx, t - 0.3, ["SAME", "PRESSURE"], 540, 490, size=96, cor=WHITE)


def d_co2(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.20, 0.45, 0.70), (0.05, 0.12, 0.25), bokeh=(1, 1, 1))
    anim.sombra_chao(ctx, 540, 1180, 600)
    anim.cilindro(ctx, 540, 760, 440, 380, METAL)
    ctx.save()
    ctx.new_path()
    ctx.rectangle(330, 780, 420, 340)
    ctx.clip()
    ctx.set_source_rgb(*AGUA)
    ctx.paint()
    for i in range(30):   # CO2 sendo empurrado para dentro
        f = (t * 1.2 + i / 30) % 1.0
        anim.esfera(ctx, 360 + (i * 53) % 360, 780 + f * 340, 10, (1, 1, 1))
    ctx.restore()
    anim.texto_pop(ctx, t - 0.3, ["GAS", "INTO", "ICY", "WATER"], 540, 500, size=84, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["COLD", "HOLDS", "MORE"], 540, 640, size=72, cor=(0.7, 0.9, 1))


def d_xarope(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.8))
    k = ease((t - 0.3) / 1.8)
    ctx.set_source_rgba(1, 1, 1, 0.3)   # copo grande misturando
    ctx.rectangle(330, 700, 420, 460)
    ctx.fill()
    ctx.set_source_rgb(*tuple(a + (b - a) * k for a, b in zip(AGUA, REFRI)))
    ctx.rectangle(340, 760, 400, 390)
    ctx.fill()
    for i in range(20):
        f = (t * 1.5 + i / 20) % 1.0
        ctx.new_path()
        ctx.arc(360 + (i * 41) % 360, 1140 - f * 380, 7, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.8)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["SYRUP", "+", "FLAVOR"], 540, 520, size=90, cor=WHITE)


def d_linha(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    ctx.set_source_rgb(0.25, 0.27, 0.30)
    ctx.rectangle(0, 1100, W, 24)
    ctx.fill()
    for i in range(8):
        x = -150 + ((t * 600 + i * 170) % 1400)
        lata(ctx, x, 920, 0.5)
    anim.contador(ctx, t - 0.3, 540, 540, 2000, dur=1.2, fmt="{:,.0f}", sufixo=" A MINUTE", size=84, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SEALED", "INSTANTLY"], 540, 660, size=72, cor=(1, 0.9, 0.3))


def d_abre(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.8))
    lata(ctx, 540, 1000, 1.1)
    if t > 0.5:
        tc = t - 0.5
        core.evento_som("pop", tc)
        anim.estouro(ctx, tc, 540, 790, cor=(1, 1, 1), r0=40, r1=260)
        for i in range(24):
            f = (tc * 1.3 + i / 24) % 1.0
            anim.esfera(ctx, 540 + 160 * math.sin(i * 1.7) * f, 790 - f * 380, 12 * (1 - f) + 2, (1, 1, 1))
    anim.texto_pop(ctx, t - 0.6, ["PSSST!"], 540, 520, size=120, cor=WHITE)


SEGMENTS = [
    Seg(["A can of soda holds about the same pressure", "as a car tire."], d_gancho,
        {"title": "HOW IS SODA MADE?"}, tail=0.2),
    Seg(["Carbon dioxide is forced into ice cold water.", "Cold water holds way more gas."], d_co2,
        {"big": "FIZZ", "color": (0.7, 0.9, 1)}, tail=0.2),
    Seg(["Then it's mixed with syrup, flavor and a little acid."], d_xarope,
        {"big": "MIX", "color": WHITE}, tail=0.2),
    Seg(["Fast lines fill up to two thousand cans a minute,", "and seal them instantly."], d_linha,
        {"big": "FILL", "color": WHITE}, tail=0.2),
    Seg(["Open it, the pressure drops, and the gas escapes as bubbles.", "That's the fizz."], d_abre,
        {"big": "OPEN", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Can or glass bottle?", "CAN OR BOTTLE?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
