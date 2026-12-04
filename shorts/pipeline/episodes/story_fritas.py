"""How are frozen french fries made? (2D, padrão caprichado, curto). Fri 04/12/2026. Search: median 431k.

Facts (frozen fry plants, e.g. as shown in industry/factory tours):
- potatoes are washed and steam-peeled: high-pressure steam for seconds, then the skin is blasted off;
- "water knife": potatoes are pumped through a pipe with water at high speed (commonly cited around 60-70 mph /
  ~100 km/h) and shot through a grid of blades, cutting perfect sticks in a split second;
- strips are blanched (hot water), dried, par-fried for about a minute, then frozen fast;
- at the restaurant they're fried a second time; frying twice is what makes them crispy outside and fluffy inside;
- the name: Belgium and France both claim fries (said as "both claim").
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
BATATA = (0.80, 0.62, 0.38)
POLPA = (0.99, 0.92, 0.62)
FRITA = (1.0, 0.78, 0.25)
VERMELHO = (0.88, 0.15, 0.15)
METAL = (0.70, 0.72, 0.78)
FUNDO = ((0.95, 0.30, 0.25), (0.40, 0.05, 0.05))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def batata(ctx, x, y, r=90, cor=BATATA, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(1.3, 1)
    anim.esfera(ctx, 0, 0, r, cor)
    ctx.restore()


def caixa_fritas(ctx, x, y, s=1.0, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 230, 360)
    for i in range(9):   # palitos saindo da caixa
        dx = -120 + i * 30
        ctx.save()
        ctx.translate(dx, -60)
        ctx.rotate((i - 4) * 0.06)
        ctx.set_source_rgb(*FRITA)
        ctx.rectangle(-13, -170 - (i % 3) * 25, 26, 200)
        ctx.fill()
        ctx.restore()
    ctx.new_path()
    ctx.move_to(-160, -60)
    ctx.line_to(160, -60)
    ctx.line_to(120, 220)
    ctx.line_to(-120, 220)
    ctx.close_path()
    ctx.set_source_rgb(*VERMELHO)
    ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.7))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    caixa_fritas(ctx, 540, 960 + 250 * (1 - entra), 1.1, t=t)
    anim.texto_pop(ctx, t - 0.3, ["SHOT", "THROUGH", "BLADES"], 540, 480, size=72, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.contador(ctx, t - m1, 540, 630, 60, dur=0.7, fmt="{:.0f}", sufixo="+ MPH", size=90, cor=(1, 0.9, 0.3))


def d_vapor(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    k = ease((t - 1.0) / 0.6)
    for i in range(3):
        x = 300 + i * 240
        cor = tuple(a + (b - a) * k for a, b in zip(BATATA, POLPA))
        batata(ctx, x, 900, 80, cor=cor, ang=0.2 * i)
        if t > 1.0:   # casca voando
            f = ease((t - 1.0) / 0.8)
            for j in range(4):
                a = j * 1.6 + i
                ctx.save()
                ctx.translate(x + math.cos(a) * 180 * f, 900 + math.sin(a) * 160 * f)
                ctx.rotate(a)
                ctx.set_source_rgba(*BATATA, 1 - f)
                ctx.rectangle(-20, -8, 40, 16)
                ctx.fill()
                ctx.restore()
    anim.fumaca(ctx, t, 540, 820, cor=(1, 1, 1), alpha=0.25)
    if t > 1.0:
        core.evento_som("whoosh", t - 1.0)
    anim.texto_pop(ctx, t - 0.3, ["STEAM", "PEELED"], 540, 520, size=100, cor=WHITE)


def d_faca(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.15, 0.40, 0.65), (0.03, 0.10, 0.20), bokeh=(0.8, 0.9, 1))
    ctx.set_source_rgba(0.6, 0.8, 1.0, 0.5)   # cano de água
    ctx.rectangle(0, 860, 600, 120)
    ctx.fill()
    for i in range(5):   # grade de lâminas
        ctx.set_source_rgb(*METAL)
        ctx.rectangle(600, 850 + i * 30, 30, 8)
        ctx.fill()
    for i in range(4):
        ctx.rectangle(600 + 0, 850, 30, 140)
    ctx.set_source_rgb(0.45, 0.47, 0.52)
    ctx.rectangle(590, 840, 50, 160)
    ctx.set_line_width(6)
    ctx.stroke()
    ciclo = (t * 1.2) % 1.0   # batata entrando e saindo em palitos
    if ciclo < 0.5:
        batata(ctx, -100 + ciclo / 0.5 * 690, 920, 55, cor=POLPA)
    else:
        f = (ciclo - 0.5) / 0.5
        for j in range(6):
            ctx.save()
            ctx.translate(660 + f * 380, 880 + j * 16 + (j - 2.5) * 20 * f)
            ctx.set_source_rgb(*POLPA)
            ctx.rectangle(0, -6, 110, 12)
            ctx.fill()
            ctx.restore()
    if 0.48 < ciclo < 0.55:
        anim.tremor(ctx, 0.05, forca=6, dur=0.2)
    anim.texto_pop(ctx, t - 0.3, ["WATER", "KNIFE"], 540, 520, size=100, cor=(0.7, 0.9, 1))


def d_duas(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.40, 0.20, 0.05), (0.10, 0.04, 0.01), bokeh=(1, 0.6, 0.3))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    anim.bloco_3d(ctx, 220, 900, 640, 240, 50, METAL)
    ctx.set_source_rgb(0.95, 0.70, 0.15)
    ctx.rectangle(240, 920, 600, 200)
    ctx.fill()
    k = ease(t / 3.0)
    for i in range(8):
        ctx.save()
        ctx.translate(320 + i * 62, 1000 + 15 * math.sin(t * 3 + i))
        ctx.rotate(0.3 * math.sin(i))
        ctx.set_source_rgb(*tuple(a + (b - a) * k for a, b in zip(POLPA, FRITA)))
        ctx.rectangle(-12, -60, 24, 120)
        ctx.fill()
        ctx.restore()
    anim.bolhas(ctx, t, 250, 830, 900, 1110, n=40, r=9, alpha=0.7)
    anim.texto_pop(ctx, t - 0.3, ["FRIED", "&", "FROZEN"], 540, 520, size=84, cor=WHITE, intervalo=0.14)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["FRIED", "AGAIN"], 540, 660, size=90, cor=FRITA)
        anim.anel_destaque(ctx, t - m1 - 0.3, 540, 1000, 200, cor=FRITA)


SEGMENTS = [
    Seg(["Frozen fries are shot through blades", "at over sixty miles an hour."], d_gancho,
        {"title": "HOW ARE FRENCH FRIES MADE?"}, tail=0.2),
    Seg(["First, a blast of steam pops the skins right off,", "in just a few seconds."], d_vapor,
        {"big": "PEEL", "color": POLPA}, tail=0.2),
    Seg(["Then water fires each potato through a grid of knives.", "Perfect sticks, in a split second."], d_faca,
        {"big": "CUT", "color": (0.7, 0.9, 1)}, tail=0.2),
    Seg(["They're fried once and frozen.", "The restaurant fries them again.", "That's how you get crispy outside, fluffy inside."], d_duas,
        {"big": "FRY x2", "color": FRITA}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Ketchup or mayo on your fries?", "KETCHUP OR MAYO?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
