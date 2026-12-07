"""How is hot sauce made? (2D, padrão caprichado, curto). Mon 07/12/2026. Search: median 154k.

Facts:
- the heat comes from capsaicin, which binds to pain/heat receptors in mammals; birds lack that receptor sensitivity,
  so they eat chilies without feeling the burn and spread the seeds (that's the evolutionary explanation);
- classic method (e.g. Louisiana-style): ripe red peppers are mashed with salt and left to ferment/age, some brands
  in oak barrels for up to three years; then mixed with vinegar, stirred for weeks and strained;
- heat is rated on the Scoville scale (Wilbur Scoville, 1912): originally, how much sugar water was needed to dilute
  the heat until tasters couldn't feel it.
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
PIMENTA = (0.92, 0.16, 0.10)
CABO = (0.25, 0.60, 0.20)
MOLHO = (0.80, 0.15, 0.08)
CARVALHO = (0.55, 0.35, 0.18)
FUNDO = ((0.95, 0.55, 0.15), (0.45, 0.10, 0.04))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def pimenta(ctx, x, y, s=1.0, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(-30, -100)
    ctx.curve_to(40, -110, 50, 20, 10, 120)
    ctx.curve_to(0, 140, -10, 130, -15, 110)
    ctx.curve_to(-40, 20, -70, -80, -30, -100)
    ctx.set_source_rgb(*PIMENTA)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.3)
    ctx.set_line_width(8)
    ctx.move_to(-20, -80)
    ctx.curve_to(10, -60, 15, 0, 5, 60)
    ctx.stroke()
    ctx.set_source_rgb(*CABO)
    ctx.rectangle(-22, -125, 24, 30)
    ctx.fill()
    ctx.restore()


def passaro(ctx, x, y, t):
    ctx.save()
    ctx.translate(x, y)
    anim.esfera(ctx, 0, 0, 80, (0.30, 0.55, 0.90))
    anim.esfera(ctx, 60, -60, 45, (0.30, 0.55, 0.90))
    ctx.new_path()
    ctx.arc(75, -70, 9, 0, 2 * math.pi)
    ctx.set_source_rgb(0.05, 0.05, 0.05)
    ctx.fill()
    ctx.new_path()   # bico
    ctx.move_to(100, -60)
    ctx.line_to(140, -50)
    ctx.line_to(100, -40)
    ctx.close_path()
    ctx.set_source_rgb(1, 0.75, 0.2)
    ctx.fill()
    a = 0.5 * math.sin(t * 12)   # asa batendo
    ctx.save()
    ctx.rotate(a)
    ctx.new_path()
    ctx.move_to(-20, -10)
    ctx.curve_to(-120, -90, -150, -20, -60, 30)
    ctx.set_source_rgb(0.22, 0.42, 0.75)
    ctx.fill()
    ctx.restore()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.7))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    pimenta(ctx, 420, 950 + 250 * (1 - entra), 1.6, ang=-0.3)
    passaro(ctx, 720, 960 + 250 * (1 - entra), t)
    anim.texto_pop(ctx, t - 0.3, ["BIRDS", "DON'T", "FEEL..."], 540, 480, size=90, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["THE", "BURN"], 540, 610, size=110, cor=(1, 0.9, 0.3))


def d_sementes(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.70, 0.95), (0.15, 0.35, 0.60), bokeh=(1, 1, 1))
    x = -200 + 1400 * ease(t / 3.0)
    passaro(ctx, x, 760 + 40 * math.sin(t * 3), t)
    for i in range(8):   # sementes caindo e virando brotos
        t0 = i * 0.3
        if t > t0:
            f = min(1.0, (t - t0) / 0.8)
            sx = -200 + 1400 * ease(t0 / 3.0)
            anim.esfera(ctx, sx, 800 + f * 330, 8, (0.98, 0.90, 0.55))
            if f >= 1:
                ctx.set_source_rgb(*CABO)
                ctx.rectangle(sx - 4, 1100, 8, 40)
                ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["FREE", "DELIVERY"], 540, 520, size=96, cor=WHITE)


def d_amassa(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.7))
    anim.sombra_chao(ctx, 540, 1180, 640)
    anim.cilindro(ctx, 540, 800, 460, 340, (0.70, 0.72, 0.78))
    ctx.save()
    ctx.new_path()
    ctx.rectangle(320, 820, 440, 300)
    ctx.clip()
    ctx.set_source_rgb(*MOLHO)
    ctx.paint()
    ctx.restore()
    for i in range(6):   # pimentas caindo
        f = (t * 1.0 + i / 6) % 1.0
        pimenta(ctx, 380 + i * 60, 560 + f * 280, 0.4, ang=i)
    for i in range(16):   # sal
        f = (t * 1.3 + i / 16) % 1.0
        ctx.new_path()
        ctx.arc(700 + (i * 13) % 60, 600 + f * 230, 5, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.9)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["MASH", "+", "SALT"], 540, 500, size=96, cor=WHITE)


def d_barril(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.35, 0.22, 0.12), (0.10, 0.06, 0.03), bokeh=(1, 0.8, 0.5))
    for i in range(3):
        x = 260 + i * 280
        anim.cilindro(ctx, x, 820, 230, 300, CARVALHO)
        ctx.set_source_rgb(0.35, 0.35, 0.38)
        for yy in (870, 1010):
            ctx.rectangle(x - 118, yy, 236, 14)
        ctx.fill()
    anim.contador(ctx, t - 0.3, 540, 520, 3, dur=0.6, fmt="{:.0f}", sufixo=" YEARS", size=110, cor=WHITE, som=None)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["+", "VINEGAR"], 540, 640, size=80, cor=(1, 0.9, 0.3))


def d_scoville(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.7))
    k = ease((t - 0.3) / 2.0)   # copo de água com açúcar diluindo a pimenta
    for i in range(5):
        x = 260 + i * 140
        cor = tuple(a + (b - a) * (i / 4) * k for a, b in zip(MOLHO, (0.85, 0.95, 1.0)))
        ctx.set_source_rgba(1, 1, 1, 0.35)
        ctx.rectangle(x - 50, 880, 100, 220)
        ctx.fill()
        ctx.set_source_rgb(*cor)
        ctx.rectangle(x - 44, 940, 88, 154)
        ctx.fill()
    anim.contador(ctx, t - 0.3, 540, 520, 1912, ini=2026, dur=0.8, fmt="{:.0f}", size=100, cor=WHITE, som=None)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SUGAR", "WATER", "TEST"], 540, 640, size=76, cor=(1, 0.9, 0.3))


SEGMENTS = [
    Seg(["Birds can eat the hottest chili peppers", "and not feel the burn."], d_gancho,
        {"title": "HOW IS HOT SAUCE MADE?"}, tail=0.2),
    Seg(["Peppers want birds to eat them,", "because birds spread the seeds."], d_sementes,
        {"big": "WHY", "color": WHITE}, tail=0.2),
    Seg(["For hot sauce, ripe red peppers are mashed up with salt."], d_amassa,
        {"big": "MASH", "color": (1, 0.9, 0.3)}, tail=0.2),
    Seg(["Some brands age the mash in oak barrels for up to three years.", "Then vinegar goes in."], d_barril,
        {"big": "AGE", "color": (1, 0.8, 0.5)}, tail=0.2),
    Seg(["Heat is rated in Scoville units, from nineteen twelve:", "how much sugar water kills the burn."],
        d_scoville, {"big": "SCOVILLE", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("How spicy can you handle?", "HOW SPICY?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
