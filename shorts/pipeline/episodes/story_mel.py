"""How is honey made? (2D, padrão caprichado, curto). Sun 29/11/2026. Search 29/11: "how honey is made" median 215k.

Facts:
- a worker honey bee makes about 1/12 of a teaspoon of honey in its whole life (common beekeeping figure);
- bees visit around 2 million flowers to make one pound (~450 g) of honey;
- foragers carry nectar in a "honey stomach"; enzymes (like invertase) start breaking down the sugars; house bees
  pass it mouth to mouth and deposit it in wax cells;
- bees fan their wings to evaporate water: nectar is roughly 70-80% water, finished honey about 17-18%;
- when it's ready, bees cap the cells with wax; beekeepers cut off the caps and spin the frames in an extractor
  (a centrifuge), then strain it.
Tone: calm/curious -> lofi? Use "misterio"? -> keep "curioso" (lofi).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import core  # noqa: E402
import personagem as pq  # noqa: E402
from core import W, WHITE, Seg, render, text_center  # noqa: E402

core.MUSICA = "curioso"
MEL = (1.0, 0.70, 0.12)
CERA = (0.98, 0.86, 0.45)
PRETO = (0.12, 0.10, 0.08)
FLOR = (1.0, 0.55, 0.75)
FUNDO = ((0.55, 0.38, 0.10), (0.18, 0.10, 0.02))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def abelha(ctx, x, y, s=1.0, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    asa = 0.5 + 0.5 * math.sin(t * 40)
    ctx.set_source_rgba(1, 1, 1, 0.6)   # asas batendo
    for lado in (-1, 1):
        ctx.save()
        ctx.translate(lado * 10, -28)
        ctx.scale(1, 0.4 + 0.6 * asa)
        ctx.new_path()
        ctx.arc(lado * 18, -10, 22, 0, 2 * math.pi)
        ctx.fill()
        ctx.restore()
    ctx.save()
    ctx.scale(1.4, 1)
    anim.esfera(ctx, 0, 0, 30, (1.0, 0.80, 0.15))
    ctx.restore()
    ctx.set_source_rgb(*PRETO)
    for dx in (-14, 10):
        ctx.rectangle(dx, -28, 9, 56)
    ctx.fill()
    ctx.new_path()
    ctx.arc(42, -4, 14, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def favo(ctx, x0, y0, n_col, n_lin, r, cheio, tampa=0.0):
    for c in range(n_col):
        for l in range(n_lin):
            x = x0 + c * r * 1.75
            y = y0 + l * r * 1.52 + (r * 0.76 if c % 2 else 0)
            ctx.new_path()
            for k in range(6):
                a = k * math.pi / 3
                ctx.line_to(x + r * math.cos(a), y + r * math.sin(a))
            ctx.close_path()
            ctx.set_source_rgb(*(MEL if (c * 7 + l * 3) % 10 / 10 < cheio else (0.35, 0.22, 0.08)))
            ctx.fill_preserve()
            ctx.set_source_rgb(*CERA)
            ctx.set_line_width(5)
            ctx.stroke()
            if (c * 5 + l) % 10 / 10 < tampa:
                ctx.new_path()
                ctx.arc(x, y, r * 0.75, 0, 2 * math.pi)
                ctx.set_source_rgb(*CERA)
                ctx.fill()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=MEL)
    abelha(ctx, 540 + 160 * math.sin(t * 1.4), 900 + 60 * math.sin(t * 2.3), 2.4, t)
    m1 = s.mark(1) if len(s.items) > 1 else 99
    anim.texto_pop(ctx, t - 0.3, ["ONE", "BEE'S", "WHOLE", "LIFE"], 540, 520, size=80, cor=WHITE, intervalo=0.16)
    if t > m1:
        tc = t - m1
        core.evento_som("pop", tc)
        k = max(core.mola(tc, 0.45), 0.001)
        ctx.save()   # colherzinha com uma gotinha
        ctx.translate(540, 1150)
        ctx.scale(k, k)
        ctx.set_source_rgb(0.80, 0.82, 0.86)
        ctx.save()
        ctx.scale(1.6, 0.7)
        ctx.new_path()
        ctx.arc(0, 0, 60, 0, 2 * math.pi)
        ctx.fill()
        ctx.restore()
        ctx.rectangle(90, -10, 220, 20)
        ctx.fill()
        anim.esfera(ctx, 0, -4, 12, MEL)
        ctx.restore()
        anim.texto_pop(ctx, tc, ["1/12", "TEASPOON"], 540, 650, size=80, cor=MEL)


def d_flores(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.35, 0.60, 0.35), (0.08, 0.20, 0.08), bokeh=(1, 1, 0.8))
    for i in range(9):   # campo de flores
        x = 140 + (i % 5) * 200 + (100 if i >= 5 else 0)
        y = 1000 + (i // 5) * 120
        ctx.set_source_rgb(0.25, 0.55, 0.25)
        ctx.set_line_width(6)
        ctx.move_to(x, y + 120)
        ctx.line_to(x, y)
        ctx.stroke()
        for k in range(6):
            a = k * math.pi / 3 + t * 0.3
            ctx.new_path()
            ctx.arc(x + 22 * math.cos(a), y + 22 * math.sin(a), 16, 0, 2 * math.pi)
            ctx.set_source_rgb(*FLOR)
            ctx.fill()
        anim.esfera(ctx, x, y, 10, (1, 0.85, 0.2))
    fase = (t * 0.7) % 1.0
    i = int(t * 0.7) % 9
    x = 140 + (i % 5) * 200 + (100 if i >= 5 else 0)
    abelha(ctx, x + 60 * math.sin(fase * 6), 930 - 60 * math.sin(fase * math.pi), 1.3, t)
    anim.contador(ctx, t - 0.3, 540, 560, 2000000, dur=1.5, sufixo=" FLOWERS", size=74, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["FOR", "ONE", "JAR"], 540, 690, size=72, cor=MEL)


def d_secar(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=MEL)
    favo(ctx, 210, 760, 8, 4, 50, cheio=ease(t / 3.0))
    for i in range(3):   # abelhas abanando
        abelha(ctx, 300 + i * 240, 700 + 10 * math.sin(t * 5 + i), 1.1, t)
    anim.contador(ctx, t - 0.4, 540, 560, 18, ini=80, dur=2.0, fmt="{:.0f}", sufixo="% WATER", size=90, cor=WHITE)


def d_colheita(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=MEL)
    favo(ctx, 210, 760, 8, 4, 50, cheio=1.0, tampa=1.0 - ease((t - 1.0) / 1.2))
    faca_x = 180 + 760 * ease((t - 1.0) / 1.2)   # faca quente tirando a tampa
    ctx.set_source_rgb(0.82, 0.84, 0.88)
    ctx.rectangle(faca_x, 730, 16, 340)
    ctx.fill()
    if len(s.items) > 1:
        m = s.mark(1)
        for i in range(12):   # mel escorrendo
            f = ((t - m) * 1.2 + i * 0.08) % 1.0
            if t > m:
                anim.esfera(ctx, 260 + i * 50, 1080 + f * 120, 10, MEL)
        anim.texto_pop(ctx, t - m, ["SPUN", "OUT"], 540, 560, size=96, cor=MEL)
    else:
        anim.texto_pop(ctx, t - 0.3, ["WAX", "LIDS"], 540, 560, size=96, cor=CERA)


SEGMENTS = [
    Seg(["In its whole life, one honey bee makes", "about a twelfth of a teaspoon of honey."], d_gancho,
        {"title": "HOW IS HONEY MADE?"}, tail=0.2),
    Seg(["Bees visit around two million flowers", "for a single jar."], d_flores,
        {"big": "TEAMWORK", "color": FLOR}, tail=0.2),
    Seg(["Back at the hive, they pass the nectar mouth to mouth, store it in wax cells, and fan it with their wings until it thickens."],
        d_secar, {"big": "THE HIVE", "color": MEL}, tail=0.2),
    Seg(["When it's ready, bees seal each cell with wax. Beekeepers slice the lids off,", "and spin the honey out."],
        d_colheita, {"big": "HARVEST", "color": CERA}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Honey on toast or in tea?", "TOAST OR TEA?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=MEL)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
