"""How is butter made? (2D, padrão caprichado, curto). Tue 08/12/2026. Search: median 1.25M.

Facts:
- butter is what happens when you keep whipping cream: whipped cream traps air, but more agitation breaks the fat
  globules' membranes, fat clumps into butter grains and separates from liquid buttermilk;
- it takes about 21 pounds of whole milk to make 1 pound of butter (US dairy figure, said "about twenty pounds");
- the grains are washed in cold water, kneaded ("worked") to squeeze out liquid, salted (or not) and shaped;
- US butter must be at least 80% fat; the yellow color comes from beta-carotene from grass the cows eat.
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
MANTEIGA = (1.0, 0.86, 0.40)
CREME = (0.99, 0.97, 0.90)
LEITE = (0.97, 0.97, 0.95)
SORO = (0.90, 0.92, 0.85)
METAL = (0.70, 0.72, 0.78)
VERDE = (0.35, 0.70, 0.30)
FUNDO = ((0.95, 0.75, 0.35), (0.45, 0.28, 0.08))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def tablete(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 110, 460)
    anim.bloco_3d(ctx, -220, -60, 440, 160, 70, MANTEIGA)
    ctx.restore()


def tigela(ctx, x, y, conteudo, t, bolhas=False):
    anim.sombra_chao(ctx, x, y + 170, 520)
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(260, 170)
    ctx.arc(0, 0, 1, 0, math.pi)
    ctx.restore()
    ctx.set_source_rgb(0.85, 0.30, 0.25)
    ctx.fill()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(250, 50)
    ctx.new_path()
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*conteudo)
    ctx.fill()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    tablete(ctx, 540, 960 + 250 * (1 - entra), 1.1)
    anim.texto_pop(ctx, t - 0.3, ["WHIPPED", "CREAM..."], 540, 480, size=92, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["GONE", "TOO", "FAR"], 540, 610, size=100, cor=(1, 1, 0.6), intervalo=0.12)


def d_bate(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    k = ease((t - 0.8) / 2.0)
    cor = tuple(a + (b - a) * k for a, b in zip(CREME, MANTEIGA))
    tigela(ctx, 540, 900, cor, t)
    a = t * 9   # batedor girando
    ctx.set_source_rgb(*METAL)
    ctx.set_line_width(10)
    for i in range(4):
        dx = 50 * math.cos(a + i * math.pi / 2)
        ctx.move_to(540, 600)
        ctx.curve_to(540 + dx * 2, 700, 540 + dx * 2, 860, 540, 900)
    ctx.stroke()
    if k > 0.4:   # grãos de manteiga se juntando
        for i in range(int(12 * k)):
            anim.esfera(ctx, 400 + (i * 47) % 280, 880 + (i * 13) % 30, 16 + 8 * k, MANTEIGA)
    anim.texto_pop(ctx, t - 0.3, ["KEEP", "WHIPPING"], 540, 480, size=96, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["FAT", "CLUMPS"], 540, 1180, size=70, cor=(1, 1, 0.6))


def d_soro(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    tigela(ctx, 540, 940, SORO, t)
    for i in range(10):   # bolotas de manteiga boiando
        anim.esfera(ctx, 380 + (i * 37) % 320, 925 + 6 * math.sin(t * 3 + i), 26, MANTEIGA)
    k = ease((t - 0.6) / 1.0)   # o soro escorrendo para uma jarra
    ctx.set_source_rgba(*SORO, 0.9)
    ctx.rectangle(860, 980, 20, 160 * k)
    ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["BUTTER", "+", "BUTTERMILK"], 540, 520, size=76, cor=WHITE, intervalo=0.12)


def d_leite(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.70, 0.95), (0.15, 0.35, 0.60), bokeh=(1, 1, 1))
    n = int(min(1.0, t / 2.0) * 21)
    for i in range(n):   # garrafas de leite empilhando
        x = 220 + (i % 7) * 105
        y = 1080 - (i // 7) * 150
        ctx.set_source_rgb(*LEITE)
        ctx.rectangle(x - 30, y - 100, 60, 110)
        ctx.fill()
        ctx.set_source_rgb(0.30, 0.55, 0.90)
        ctx.rectangle(x - 30, y - 120, 60, 22)
        ctx.fill()
    tablete(ctx, 540, 640, 0.45)
    anim.contador(ctx, t - 0.3, 540, 500, 21, dur=1.6, fmt="{:.0f}", sufixo=" LBS OF MILK", size=84, cor=WHITE,
                  som=None)


def d_cor(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.40, 0.70, 0.30), (0.10, 0.25, 0.08), bokeh=(1, 1, 0.8))
    for i in range(40):   # capim balançando
        x = (i * 29) % W
        ctx.set_source_rgb(*VERDE)
        ctx.set_line_width(8)
        ctx.move_to(x, 1300)
        ctx.line_to(x + 20 * math.sin(t * 2 + i), 1120 + (i % 5) * 20)
        ctx.stroke()
    tablete(ctx, 540, 900, 0.9)
    anim.texto_pop(ctx, t - 0.3, ["YELLOW", "FROM", "GRASS"], 540, 500, size=92, cor=(1, 1, 0.6))


SEGMENTS = [
    Seg(["Butter is just whipped cream", "that went too far."], d_gancho, {"title": "HOW IS BUTTER MADE?"}, tail=0.2),
    Seg(["Keep whipping, and the fat in the cream starts clumping together.", "Little golden grains appear."], d_bate,
        {"big": "CHURN", "color": MANTEIGA}, tail=0.2),
    Seg(["It splits into butter and buttermilk.", "The butter is rinsed and squeezed."], d_soro,
        {"big": "SPLIT", "color": WHITE}, tail=0.2),
    Seg(["It takes about twenty pounds of milk to make one pound of butter."], d_leite,
        {"big": "MILK", "color": WHITE}, tail=0.2),
    Seg(["And that yellow color comes from the grass the cows eat.", "Real butter is at least eighty percent fat."], d_cor,
        {"big": "GRASS", "color": (1, 1, 0.6)}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Salted or unsalted butter?", "SALTED OR UNSALTED?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
