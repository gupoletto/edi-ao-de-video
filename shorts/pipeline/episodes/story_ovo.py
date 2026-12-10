"""How are eggs made? (2D, padrão caprichado, curto). Thu 10/12/2026. Search: median 1.23M.

Facts (hen physiology):
- an eggshell has thousands of tiny pores (often cited 7,000 to 17,000) that let air and moisture through, so a chick
  could breathe;
- a hen takes about 24-26 hours to make one egg; the yolk is released from the ovary, the white (albumen) is added in
  a few hours, then membranes, and the shell takes about 20 hours of that time in the shell gland;
- the shell is about 95% calcium carbonate (the same mineral as chalk and limestone);
- supermarket eggs are unfertilized: no chick inside.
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
CASCA = (0.98, 0.92, 0.82)
GEMA = (1.0, 0.75, 0.15)
CLARA = (0.95, 0.97, 1.0)
GALINHA = (0.98, 0.96, 0.92)
CRISTA = (0.90, 0.15, 0.15)
FUNDO = ((0.95, 0.75, 0.35), (0.50, 0.28, 0.08))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ovo(ctx, x, y, s=1.0, cor=CASCA, poros=0.0, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * 0.78, s)
    anim.esfera(ctx, 0, 0, 200, cor)
    ctx.restore()
    if poros > 0:   # furinhos aparecendo
        for i in range(int(60 * poros)):
            a = i * 2.4
            d = 170 * s * math.sqrt(((i * 37) % 100) / 100)
            ctx.new_path()
            ctx.arc(x + d * 0.78 * math.cos(a), y + d * math.sin(a), 4 * s, 0, 2 * math.pi)
            ctx.set_source_rgba(0.45, 0.30, 0.15, 0.8)
            ctx.fill()


def galinha(ctx, x, y, s=1.0, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 170, 360)
    anim.esfera(ctx, 0, 0, 160, GALINHA)
    anim.esfera(ctx, 120, -140, 75, GALINHA)
    for k in range(3):   # crista
        ctx.new_path()
        ctx.arc(100 + k * 25, -215, 18, 0, 2 * math.pi)
        ctx.set_source_rgb(*CRISTA)
        ctx.fill()
    ctx.new_path()
    ctx.move_to(190, -145)
    ctx.line_to(235, -130)
    ctx.line_to(190, -115)
    ctx.close_path()
    ctx.set_source_rgb(1, 0.7, 0.2)
    ctx.fill()
    ctx.new_path()
    ctx.arc(140, -155, 9, 0, 2 * math.pi)
    ctx.set_source_rgb(0.05, 0.05, 0.05)
    ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    ovo(ctx, 540, 930 + 250 * (1 - entra), 1.15, poros=ease((t - m1) / 0.6) if t > m1 else 0.0)
    anim.contador(ctx, t - 0.1, 540, 480, 7000, dur=1.2, fmt="{:,.0f}", size=110, cor=WHITE)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["TINY", "HOLES"], 540, 600, size=96, cor=(1, 1, 0.7))


def d_respira(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    ovo(ctx, 540, 930, 1.0, poros=1.0)
    for i in range(14):   # ar entrando e saindo
        f = (t * 0.8 + i / 14) % 1.0
        a = i * 2 * math.pi / 14
        d = 260 + 120 * (f if i % 2 else 1 - f)
        anim.esfera(ctx, 540 + d * math.cos(a), 930 + d * math.sin(a), 10, (1, 1, 1))
    anim.texto_pop(ctx, t - 0.3, ["SO", "A", "CHICK", "CAN", "BREATHE"], 540, 480, size=76, cor=WHITE,
                   intervalo=0.12)


def d_relogio(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.35, 0.55, 0.85), (0.08, 0.15, 0.35), bokeh=(1, 1, 1))
    galinha(ctx, 540, 960, 1.1, t)
    anim.contador(ctx, t - 0.3, 540, 480, 26, dur=1.0, fmt="{:.0f}", sufixo=" HOURS", size=110, cor=WHITE, som=None)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["PER", "EGG"], 540, 600, size=86, cor=(1, 1, 0.7))


def d_camadas(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    k1 = ease((t - 0.2) / 0.5)   # gema, depois clara, depois casca
    k2 = ease((t - 1.0) / 0.7)
    k3 = ease((t - 2.0) / 1.2)
    if k3 > 0:
        ovo(ctx, 540, 930, 1.0 * k3 + 0.001, CASCA)
    if k2 > 0 and k3 < 1:
        ctx.save()
        ctx.translate(540, 930)
        ctx.scale(0.75, 0.95)
        ctx.new_path()
        ctx.arc(0, 0, 190 * k2, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(*CLARA, 0.8)
        ctx.fill()
    if k3 < 0.9:
        anim.esfera(ctx, 540, 940, 80 * k1 + 0.001, GEMA)
    anim.texto_pop(ctx, t - 0.3, ["YOLK", "+", "WHITE", "+", "SHELL"], 540, 480, size=76, cor=WHITE,
                   intervalo=0.4)
    if len(s.items) > 1:
        anim.contador(ctx, t - s.mark(1), 540, 600, 20, dur=0.8, fmt="{:.0f}", sufixo=" HOURS ON SHELL", size=64,
                      cor=(1, 1, 0.7), som=None)


def d_giz(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    ovo(ctx, 360, 930, 0.8)
    ctx.set_source_rgb(0.97, 0.97, 0.95)   # pedaço de giz
    ctx.save()
    ctx.translate(760, 930)
    ctx.rotate(-0.4)
    ctx.rectangle(-140, -35, 280, 70)
    ctx.fill()
    ctx.restore()
    text_center(ctx, "=", 560, 950, 120, color=WHITE)
    anim.texto_pop(ctx, t - 0.3, ["SAME", "AS", "CHALK"], 540, 480, size=96, cor=WHITE)


SEGMENTS = [
    Seg(["Every eggshell has around seven thousand", "tiny holes in it."], d_gancho, {"title": "HOW ARE EGGS MADE?"},
        tail=0.2),
    Seg(["They let air pass through, so a chick inside could breathe.", "Store eggs have no chick, though."], d_respira,
        {"big": "AIR", "color": WHITE}, tail=0.2),
    Seg(["A hen needs about a whole day", "to make just one egg."], d_relogio,
        {"big": "ONE DAY", "color": WHITE}, tail=0.2),
    Seg(["First the yolk, then the white, then the shell.", "The shell alone takes about twenty hours."],
        d_camadas, {"big": "LAYERS", "color": GEMA}, tail=0.2),
    Seg(["And that shell is mostly the same mineral as chalk.", "Pretty wild, right?"], d_giz,
        {"big": "SHELL", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Scrambled, fried or boiled?", "HOW DO YOU LIKE THEM?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
