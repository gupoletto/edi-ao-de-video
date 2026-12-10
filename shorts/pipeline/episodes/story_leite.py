"""How is milk made (processed)? (2D, padrão caprichado, curto). Thu 10/12/2026. Search: median 1.24M.

Facts:
- homogenization: milk is pumped at very high pressure through tiny gaps, smashing fat globules so small they stay
  mixed and cream doesn't float to the top;
- a dairy cow gives roughly 6-8 gallons (~25-30 liters) a day; milked by machine 2-3 times a day;
- milk is chilled to about 4 C right away;
- pasteurization (Louis Pasteur's idea, 1860s): commonly heated to about 72 C for 15 seconds, then cooled fast, to
  kill harmful bacteria.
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
LEITE = (0.98, 0.98, 0.96)
CREME = (1.0, 0.94, 0.75)
METAL = (0.70, 0.72, 0.78)
VACA = (0.98, 0.98, 0.98)
MANCHA = (0.10, 0.10, 0.12)
FUNDO = ((0.45, 0.70, 0.95), (0.12, 0.30, 0.55))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def garrafa(ctx, x, y, s=1.0, nivel=1.0, creme=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 230, 280)
    ctx.set_source_rgba(1, 1, 1, 0.35)
    ctx.rectangle(-110, -150, 220, 380)
    ctx.fill()
    ctx.rectangle(-60, -240, 120, 100)
    ctx.fill()
    topo = 230 - 370 * nivel
    ctx.set_source_rgb(*LEITE)
    ctx.rectangle(-100, topo, 200, 230 - topo)
    ctx.fill()
    if creme > 0:
        ctx.set_source_rgb(*CREME)
        ctx.rectangle(-100, topo, 200, 90 * creme)
        ctx.fill()
    ctx.set_source_rgb(0.25, 0.50, 0.90)
    ctx.rectangle(-70, -260, 140, 30)
    ctx.fill()
    ctx.restore()


def vaca(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 190, 480)
    ctx.save()
    ctx.scale(1.5, 0.9)
    anim.esfera(ctx, 0, 0, 160, VACA)
    ctx.restore()
    for (dx, dy, r) in ((-90, -40, 50), (60, 30, 40), (130, -60, 35)):
        ctx.new_path()
        ctx.arc(dx, dy, r, 0, 2 * math.pi)
        ctx.set_source_rgb(*MANCHA)
        ctx.fill()
    anim.esfera(ctx, 250, -90, 80, VACA)
    ctx.set_source_rgb(1.0, 0.75, 0.80)
    ctx.save()
    ctx.translate(300, -70)
    ctx.scale(1.2, 0.8)
    ctx.new_path()
    ctx.arc(0, 0, 38, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    ctx.set_source_rgb(*MANCHA)
    for dx in (-150, -70, 70, 150):
        ctx.rectangle(dx - 18, 110, 36, 90)
    ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    garrafa(ctx, 540, 930 + 250 * (1 - entra), 1.1)
    if t > m1:
        for i in range(14):   # jatos saindo de furinhos
            f = ((t - m1) * 2 + i / 14) % 1.0
            anim.esfera(ctx, 300 + f * 480, 700 + (i % 5) * 20, 8, LEITE)
    anim.texto_pop(ctx, t - 0.3, ["FIRED", "THROUGH..."], 540, 470, size=90, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["TINY", "HOLES"], 540, 600, size=100, cor=(1, 0.95, 0.6))


def d_vaca(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.55, 0.80, 0.95), (0.30, 0.55, 0.30), bokeh=(1, 1, 1))
    vaca(ctx, 470, 960, 0.9)
    anim.contador(ctx, t - 0.3, 540, 480, 30, dur=1.0, fmt="{:.0f}", sufixo=" LITERS A DAY", size=86, cor=WHITE,
                  som=None)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["CHILLED", "TO", "4°C"], 540, 600, size=76, cor=(0.7, 0.9, 1))


def d_pasteur(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.22, 0.10), (0.12, 0.05, 0.02), bokeh=(1, 0.6, 0.3))
    for i in range(3):   # tubos aquecidos em serpentina
        y = 820 + i * 120
        ctx.set_source_rgb(*METAL)
        ctx.rectangle(220, y, 640, 50)
        ctx.fill()
        for j in range(8):
            f = (t * 1.5 + j / 8 + i * 0.3) % 1.0
            anim.esfera(ctx, 230 + f * 620, y + 25, 12, LEITE)
    anim.brilho(ctx, 540, 940, 340, (1, 0.5, 0.15), 0.35)
    anim.contador(ctx, t - 0.3, 540, 480, 72, dur=0.8, fmt="{:.0f}", sufixo=" °C", size=110, cor=(1, 0.6, 0.25))
    if len(s.items) > 1:
        anim.contador(ctx, t - s.mark(1), 540, 610, 15, dur=0.6, fmt="{:.0f}", sufixo=" SECONDS", size=76,
                      cor=WHITE, som=None)


def d_creme(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    garrafa(ctx, 330, 960, 0.9, creme=ease((t - 0.5) / 1.2))
    garrafa(ctx, 750, 960, 0.9, creme=0.0)
    text_center(ctx, "RAW", 330, 680, 56, color=WHITE)
    text_center(ctx, "HOMOGENIZED", 750, 680, 56, color=WHITE)
    anim.texto_pop(ctx, t - 0.3, ["NO", "CREAM", "ON", "TOP"], 540, 470, size=84, cor=WHITE, intervalo=0.12)


SEGMENTS = [
    Seg(["Your milk was fired through tiny holes", "at crazy high pressure."], d_gancho,
        {"title": "HOW IS MILK MADE?"}, tail=0.2),
    Seg(["Machines milk each cow two or three times a day.", "That's about thirty liters, chilled right away."], d_vaca,
        {"big": "COW", "color": WHITE}, tail=0.2),
    Seg(["It's heated to seventy two degrees for fifteen seconds", "to kill bad germs. That's pasteurizing."], d_pasteur,
        {"big": "HEAT", "color": (1, 0.6, 0.25)}, tail=0.2),
    Seg(["Then the tiny holes smash the fat so small,", "the cream never floats to the top.", "Then it's bottled and shipped cold."], d_creme,
        {"big": "SMASH", "color": CREME}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Whole milk or skim?", "WHOLE OR SKIM?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
