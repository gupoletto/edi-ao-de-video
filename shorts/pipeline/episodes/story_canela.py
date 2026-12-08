"""How are cinnamon rolls made? (2D, padrão caprichado, curto). Tue 08/12/2026. Search: median 286k.

Facts:
- cinnamon is tree bark: the inner bark of Cinnamomum trees is peeled off in strips and curls into "quills" (sticks)
  as it dries;
- cinnamon rolls (kanelbullar) are a big tradition in Sweden, which even has a national Cinnamon Bun Day on
  October 4 (since 1999);
- process: buttery sweet yeast dough is rolled flat, spread with butter, cinnamon and sugar, rolled up into a log,
  sliced into spirals, left to rise, baked and frosted.
Tone: cozy -> lofi.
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
MASSA = (0.96, 0.82, 0.58)
ASSADO = (0.82, 0.55, 0.28)
CANELA = (0.55, 0.28, 0.12)
GLACE = (0.99, 0.98, 0.94)
TRONCO = (0.42, 0.28, 0.16)
FUNDO = ((0.70, 0.40, 0.22), (0.22, 0.10, 0.05))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def rolinho(ctx, x, y, r=150, cor=ASSADO, glace=False, giro=0.0):
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source_rgb(*cor)
    ctx.fill()
    ctx.set_source_rgb(*CANELA)   # espiral de canela
    ctx.set_line_width(r * 0.09)
    ctx.new_path()
    for i in range(140):
        a = i / 140 * 6 * math.pi + giro
        rr = r * 0.92 * i / 140
        ctx.line_to(x + rr * math.cos(a), y + rr * math.sin(a))
    ctx.stroke()
    if glace:
        ctx.set_source_rgba(*GLACE, 0.95)
        ctx.set_line_width(r * 0.07)
        for k in range(5):
            ctx.new_path()
            ctx.move_to(x - r * 0.8, y - r * 0.6 + k * r * 0.3)
            ctx.curve_to(x - r * 0.2, y - r * 0.8 + k * r * 0.3, x + r * 0.2, y - r * 0.4 + k * r * 0.3,
                         x + r * 0.8, y - r * 0.6 + k * r * 0.3)
            ctx.stroke()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.7))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    rolinho(ctx, 540, 920 + 250 * (1 - entra), 190, glace=True, giro=t * 0.3)
    anim.texto_pop(ctx, t - 0.3, ["CINNAMON", "IS..."], 540, 480, size=96, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["TREE", "BARK"], 540, 610, size=110, cor=(1, 0.8, 0.5))


def d_casca(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.25, 0.50, 0.25), (0.06, 0.15, 0.06), bokeh=(1, 1, 0.8))
    ctx.set_source_rgb(*TRONCO)   # tronco
    ctx.rectangle(380, 560, 200, 700)
    ctx.fill()
    k = ease((t - 0.5) / 1.2)   # tira de casca se soltando e enrolando
    ctx.save()
    ctx.translate(580, 760)
    ctx.rotate(0.6 * k)
    ctx.set_source_rgb(*CANELA)
    ctx.rectangle(0, 0, 40 + 120 * k, 260 * (1 - 0.5 * k))
    ctx.fill()
    ctx.restore()
    if k >= 1:
        for i in range(3):   # paus de canela prontos
            ctx.set_source_rgb(*CANELA)
            ctx.rectangle(700, 960 + i * 60, 260, 40)
            ctx.fill()
            ctx.set_source_rgba(0.3, 0.15, 0.05, 1)
            ctx.new_path()
            ctx.arc(700, 980 + i * 60, 20, 0, 2 * math.pi)
            ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["PEELED", "&", "DRIED"], 540, 480, size=92, cor=WHITE)


def d_enrola(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.7))
    k = ease((t - 0.3) / 2.0)
    larg = 760 * (1 - k)
    ctx.set_source_rgb(*MASSA)   # massa aberta encolhendo
    ctx.rectangle(160 + 760 - larg, 860, larg, 200)
    ctx.fill()
    for i in range(int(larg / 40)):   # canela espalhada
        ctx.new_path()
        ctx.arc(170 + 760 - larg + i * 40 + 20, 900 + (i % 3) * 50, 8, 0, 2 * math.pi)
        ctx.set_source_rgb(*CANELA)
        ctx.fill()
    rolinho(ctx, 160 + 760 - larg, 960, 60 + 80 * k, cor=MASSA, giro=-k * 12)   # o rolo crescendo
    anim.texto_pop(ctx, t - 0.3, ["SPREAD", "&", "ROLL"], 540, 500, size=96, cor=WHITE)


def d_fatia(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.7))
    for i in range(6):   # espirais crescendo no forno
        k = ease((t - 0.3 - i * 0.15) / 0.5)
        cresce = 1 + 0.25 * ease((t - 1.5) / 1.5)
        cor = tuple(a + (b - a) * ease((t - 1.5) / 1.5) for a, b in zip(MASSA, ASSADO))
        if k > 0:
            rolinho(ctx, 300 + (i % 3) * 240, 820 + (i // 3) * 240, 90 * k * cresce, cor=cor)
    anim.brilho(ctx, 540, 940, 380, (1, 0.6, 0.2), 0.3 * ease((t - 1.5) / 1.5))
    anim.texto_pop(ctx, t - 0.3, ["SLICE", "&", "BAKE"], 540, 500, size=96, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["+", "FROSTING"], 540, 1250, size=70, cor=GLACE)


def d_suecia(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.10, 0.35, 0.70), (0.03, 0.10, 0.25), bokeh=(1, 1, 0.8))
    ctx.set_source_rgb(1.0, 0.82, 0.0)   # cruz amarela (bandeira)
    ctx.rectangle(0, 860, W, 120)
    ctx.fill()
    ctx.rectangle(300, 560, 120, 760)
    ctx.fill()
    rolinho(ctx, 700, 920, 150, glace=False, giro=t * 0.5)
    anim.texto_pop(ctx, t - 0.3, ["OCTOBER", "4"], 540, 480, size=100, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["BUN", "DAY"], 540, 600, size=90, cor=(1, 0.85, 0.2))


SEGMENTS = [
    Seg(["The cinnamon in a cinnamon roll", "is tree bark."], d_gancho, {"title": "HOW ARE CINNAMON ROLLS MADE?"},
        tail=0.2),
    Seg(["The inner bark is peeled off,", "and it curls into sticks as it dries.", "True cinnamon comes from Sri Lanka."], d_casca,
        {"big": "BARK", "color": (1, 0.8, 0.5)}, tail=0.2),
    Seg(["Sweet dough is spread with butter, cinnamon and sugar, then rolled into a log."], d_enrola,
        {"big": "ROLL", "color": MASSA}, tail=0.2),
    Seg(["It's sliced into spirals and baked.", "Then the frosting goes on."], d_fatia,
        {"big": "BAKE", "color": (1, 0.8, 0.5)}, tail=0.2),
    Seg(["Sweden loves them so much,", "October fourth is Cinnamon Bun Day."], d_suecia,
        {"big": "SWEDEN", "color": (1, 0.85, 0.2)}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Frosting or no frosting?", "FROSTING OR NOT?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
