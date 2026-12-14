"""How are light bulbs made? (2D, padrão caprichado, curto). Mon 14/12/2026. Search: median 200k.

Facts:
- the "Centennial Light", a hand-blown carbon-filament bulb at a fire station in Livermore, California, has been
  glowing almost continuously since 1901 (Guinness longest-burning bulb);
- incandescent bulbs: a tungsten filament, coiled and coiled again, heats to about 2,500-3,000 C and glows;
- the glass is filled with an inert gas such as argon (or vacuum) so the filament doesn't burn up in oxygen;
- Edison's 1879 bulb used a carbonized filament; his team later used carbonized bamboo that lasted over 1,000 hours.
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
VIDRO = (0.85, 0.92, 1.0)
LUZ = (1.0, 0.85, 0.40)
BASE = (0.70, 0.72, 0.78)
FUNDO = ((0.20, 0.22, 0.40), (0.04, 0.05, 0.12))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lampada(ctx, x, y, s=1.0, acesa=1.0, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    if acesa > 0:
        anim.brilho(ctx, 0, -40, 260, LUZ, 0.6 * acesa * (0.95 + 0.05 * math.sin(t * 9)))
    ctx.new_path()
    ctx.arc(0, -60, 140, math.pi * 0.8, math.pi * 0.2)
    ctx.line_to(55, 110)
    ctx.line_to(-55, 110)
    ctx.close_path()
    ctx.set_source_rgba(*VIDRO, 0.35 + 0.4 * acesa)
    ctx.fill()
    ctx.set_source_rgba(*(LUZ if acesa > 0.3 else (0.35, 0.35, 0.40)), 1)   # filamento em mola
    ctx.set_line_width(5)
    ctx.new_path()
    for i in range(40):
        xx = -50 + i * 2.5
        ctx.line_to(xx, -60 + 10 * math.sin(i * 1.2))
    ctx.stroke()
    ctx.set_source_rgb(0.4, 0.4, 0.45)
    ctx.set_line_width(4)
    ctx.move_to(-50, -60)
    ctx.line_to(-20, 110)
    ctx.move_to(50, -60)
    ctx.line_to(20, 110)
    ctx.stroke()
    ctx.set_source_rgb(*BASE)   # rosca
    for k in range(4):
        ctx.rectangle(-55, 110 + k * 22, 110, 18)
    ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=LUZ)
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    lampada(ctx, 540, 940 + 250 * (1 - entra), 1.2, acesa=1.0, t=t)
    anim.texto_pop(ctx, t - 0.3, ["ON", "SINCE..."], 540, 470, size=100, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.contador(ctx, t - m1, 540, 610, 1901, ini=2026, dur=0.8, fmt="{:.0f}", size=120, cor=LUZ, som=None)


def d_bombeiros(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.55, 0.25, 0.20), (0.15, 0.06, 0.05), bokeh=LUZ)
    anim.bloco_3d(ctx, 260, 820, 560, 380, 60, (0.85, 0.20, 0.15))   # quartel
    ctx.set_source_rgb(0.95, 0.95, 0.90)
    for i in range(3):
        ctx.rectangle(310 + i * 170, 960, 130, 240)
    ctx.fill()
    lampada(ctx, 540, 900, 0.45, acesa=1.0, t=t)
    anim.texto_pop(ctx, t - 0.3, ["A", "FIRE", "STATION"], 540, 470, size=90, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["CALIFORNIA"], 540, 600, size=86, cor=LUZ)


def d_filamento(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=LUZ)
    k = ease((t - 0.3) / 1.5)
    ctx.set_source_rgb(*tuple(a + (b - a) * k for a, b in zip((0.45, 0.45, 0.50), LUZ)))
    ctx.set_line_width(8)
    ctx.new_path()   # mola grande (zoom)
    for i in range(200):
        a = i * 0.25
        ctx.line_to(180 + i * 3.6, 920 + 70 * math.sin(a))
    ctx.stroke()
    anim.brilho(ctx, 540, 920, 360, LUZ, 0.4 * k)
    anim.contador(ctx, t - 0.3, 540, 470, 3000, dur=1.2, fmt="{:,.0f}", sufixo=" °C", size=100, cor=(1, 0.7, 0.3),
                  som=None)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["COILED", "TWICE"], 540, 600, size=84, cor=WHITE)


def d_gas(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=LUZ)
    lampada(ctx, 540, 940, 1.1, acesa=0.3, t=t)
    for i in range(16):   # bolinhas de argônio entrando
        f = (t * 0.8 + i / 16) % 1.0
        a = i * 0.8
        anim.esfera(ctx, 540 + 100 * math.cos(a) * f, 880 + 80 * math.sin(a) * f, 10, (0.75, 0.55, 1.0))
    anim.texto_pop(ctx, t - 0.3, ["NO", "OXYGEN", "INSIDE"], 540, 470, size=88, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["ARGON", "GAS"], 540, 600, size=90, cor=(0.8, 0.65, 1.0))


def d_edison(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.25, 0.20), (0.08, 0.06, 0.04), bokeh=LUZ)
    anim.contador(ctx, t - 0.3, 540, 470, 1879, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    lampada(ctx, 540, 960, 0.9, acesa=ease((t - 0.8) / 0.6), t=t)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["BAMBOO", "FILAMENT"], 540, 600, size=84, cor=LUZ)


SEGMENTS = [
    Seg(["A light bulb in California", "has been on since nineteen oh one."], d_gancho,
        {"title": "HOW ARE LIGHT BULBS MADE?"}, tail=0.2),
    Seg(["It hangs in a fire station,", "and it's still glowing."], d_bombeiros,
        {"big": "STILL ON", "color": LUZ}, tail=0.2),
    Seg(["Inside a classic bulb, a tungsten wire heats to three thousand degrees.", "It's coiled, then coiled again."],
        d_filamento, {"big": "FILAMENT", "color": LUZ}, tail=0.2),
    Seg(["The air is pumped out and swapped for argon,", "so the wire can't burn up."], d_gas,
        {"big": "GAS", "color": (0.8, 0.65, 1.0)}, tail=0.2),
    Seg(["Edison's team made it practical in eighteen seventy nine.", "Later they even used bamboo."], d_edison,
        {"big": "EDISON", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Warm light or cool light?", "WARM OR COOL?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=LUZ)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
