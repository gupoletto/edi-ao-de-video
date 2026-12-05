"""How are pickles made? (2D, padrão caprichado, curto). Sat 05/12/2026. Search: median 183k.

Facts:
- a pickle is a cucumber cured in brine (salt water) or vinegar;
- fermented pickles: lactic acid bacteria (Lactobacillus) naturally on the cucumber eat its sugars and make lactic
  acid, which makes it sour and preserves it; takes weeks;
- big pickle makers store cucumbers in huge outdoor brine tanks, often open to the sun (sunlight helps keep yeast
  and mold down), for weeks to months;
- then they're rinsed, sliced or left whole, and jarred in vinegar brine with dill and garlic;
- Americans eat about 9 pounds of pickles per person a year (often cited figure; said "about").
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
PEPINO = (0.25, 0.65, 0.20)
PICLES = (0.55, 0.62, 0.18)
SALMOURA = (0.85, 0.90, 0.60)
BACT = (1.0, 0.55, 0.75)
FUNDO = ((0.45, 0.75, 0.30), (0.10, 0.25, 0.08))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def pepino(ctx, x, y, cor=PEPINO, s=1.0, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    ctx.save()
    ctx.scale(2.4, 1)
    anim.esfera(ctx, 0, 0, 60, cor)
    ctx.restore()
    for i in range(7):   # verruguinhas
        ctx.new_path()
        ctx.arc(-110 + i * 36, -20 + (i % 2) * 30, 6, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.35)
        ctx.fill()
    ctx.restore()


def pote(ctx, x, y, s=1.0, t=0.0, cor=PICLES):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 250, 340)
    ctx.set_source_rgba(*SALMOURA, 0.55)
    ctx.rectangle(-150, -200, 300, 440)
    ctx.fill()
    for i in range(3):
        pepino(ctx, -70 + i * 70, 20 + 12 * math.sin(t * 2 + i), cor, 0.55, ang=math.pi / 2)
    ctx.set_source_rgba(1, 1, 1, 0.5)
    ctx.set_line_width(5)
    ctx.rectangle(-150, -200, 300, 440)
    ctx.stroke()
    ctx.set_source_rgb(0.85, 0.20, 0.18)   # tampa
    ctx.rectangle(-160, -250, 320, 60)
    ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.8))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    pote(ctx, 540, 960 + 250 * (1 - entra), 1.0, t=t)
    anim.texto_pop(ctx, t - 0.3, ["MADE", "SOUR", "BY..."], 540, 480, size=96, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["BACTERIA"], 540, 610, size=110, cor=BACT)
        for i in range(6):
            a = i * math.pi / 3 + t
            anim.esfera(ctx, 540 + 220 * math.cos(a), 960 + 260 * math.sin(a), 22, BACT)


def d_salmoura(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.55, 0.70), (0.06, 0.15, 0.22), bokeh=(1, 1, 1))
    for i in range(3):
        cai = ease((t - 0.3 - i * 0.3) / 0.5)
        pepino(ctx, 380 + i * 160, 600 + 360 * cai, PEPINO, 0.6, ang=0.3 * i)
        if cai >= 1:
            core.evento_som("pop", t - 0.8 - i * 0.3)
    ctx.set_source_rgba(*SALMOURA, 0.6)
    ctx.rectangle(240, 920, 600, 260)
    ctx.fill()
    for i in range(20):   # sal caindo
        f = (t * 1.2 + i * 0.05) % 1.0
        ctx.new_path()
        ctx.arc(300 + (i * 53) % 480, 680 + f * 220, 6, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.9)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["SALT", "WATER"], 540, 520, size=100, cor=WHITE)


def d_bacterias(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.8))
    k = ease(t / 3.0)
    pepino(ctx, 540, 900, tuple(a + (b - a) * k for a, b in zip(PEPINO, PICLES)), 1.4)
    n = min(14, int(t * 5))
    for i in range(n):   # bactérias se multiplicando ao redor
        a = i * 0.9 + t * 0.8
        rr = 250 + 40 * math.sin(i)
        anim.esfera(ctx, 540 + rr * math.cos(a), 900 + rr * 0.6 * math.sin(a), 16, BACT)
    anim.texto_pop(ctx, t - 0.3, ["SUGAR", "TO", "ACID"], 540, 520, size=96, cor=WHITE)


def d_tanques(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.55, 0.80, 0.95), (0.25, 0.50, 0.75), bokeh=(1, 1, 1))
    anim.brilho(ctx, 880, 640, 140, (1, 0.9, 0.4), 0.9)   # sol
    anim.esfera(ctx, 880, 640, 60, (1, 0.85, 0.2))
    for i in range(3):   # tanques abertos ao ar livre
        x = 250 + i * 290
        anim.cilindro(ctx, x, 900, 230, 260, (0.80, 0.70, 0.55))
        ctx.save()
        ctx.translate(x, 900)
        ctx.scale(100, 22)
        ctx.new_path()
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgb(*SALMOURA)
        ctx.fill()
    anim.contador(ctx, t - 0.3, 540, 520, 8, dur=0.6, fmt="{:.0f}", sufixo="+ WEEKS", size=96, cor=WHITE, som=None)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["IN", "THE", "SUN"], 540, 640, size=72, cor=(1, 0.85, 0.2))


def d_pote(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.8))
    pote(ctx, 540, 960, 0.95, t=t)
    for i in range(6):   # endro e alho entrando
        f = ease((t - 0.3 - i * 0.15) / 0.5)
        anim.esfera(ctx, 380 + i * 64, 560 + 260 * f, 14, (0.95, 0.95, 0.85) if i % 2 else (0.35, 0.60, 0.20))
    anim.texto_pop(ctx, t - 0.3, ["DILL", "+", "GARLIC"], 540, 500, size=90, cor=WHITE)


SEGMENTS = [
    Seg(["Pickles get their sour taste", "from bacteria."], d_gancho, {"title": "HOW ARE PICKLES MADE?"}, tail=0.2),
    Seg(["Fresh cucumbers are dropped into tanks of salty water."], d_salmoura, {"big": "BRINE", "color": SALMOURA}, tail=0.2),
    Seg(["Tiny good bacteria eat the cucumber's sugar and turn it into sour acid."], d_bacterias,
        {"big": "FERMENT", "color": BACT}, tail=0.2),
    Seg(["Big factories keep them in giant outdoor tanks for weeks.", "The sun helps keep mold away."], d_tanques,
        {"big": "TANKS", "color": WHITE}, tail=0.2),
    Seg(["Then they're jarred with vinegar, dill and garlic.", "Americans eat about nine pounds each, every year."], d_pote, {"big": "JAR", "color": (0.8, 1.0, 0.5)}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Pickles: yes or no?", "YES OR NO?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
