"""How is sushi made? (2D, padrão caprichado, curto). Sat 05/12/2026. Search: median 840k.

Facts:
- the earliest sushi (narezushi) was a way to preserve fish: salted fish packed in cooked rice to ferment for
  months; the rice was thrown away and only the fish eaten;
- vinegar later replaced the long fermentation to get the same sour taste fast; sushi rice is seasoned with rice
  vinegar, sugar and salt and fanned to cool and shine;
- nigiri was popularized in Edo (Tokyo) in the 1820s as street fast food (credited to Hanaya Yohei);
- in the US, fish served raw is usually frozen first (FDA guidance) to kill parasites.
Tone: calm/fun -> lofi.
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
ARROZ = (0.98, 0.97, 0.93)
SALMAO = (1.0, 0.50, 0.35)
NORI = (0.10, 0.20, 0.12)
MADEIRA = (0.80, 0.62, 0.38)
VERMELHO = (0.90, 0.20, 0.20)
FUNDO = ((0.20, 0.45, 0.55), (0.04, 0.12, 0.16))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def nigiri(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 80, 300)
    ctx.save()
    ctx.scale(1.8, 0.8)
    anim.esfera(ctx, 0, 30, 70, ARROZ)
    ctx.restore()
    ctx.save()
    ctx.scale(2.1, 0.6)
    anim.esfera(ctx, 0, -40, 72, SALMAO)
    ctx.restore()
    ctx.set_source_rgba(1, 1, 1, 0.55)   # listras de gordura
    ctx.set_line_width(7)
    for i in range(4):
        ctx.new_path()
        ctx.move_to(-110 + i * 55, -60)
        ctx.line_to(-80 + i * 55, -10)
        ctx.stroke()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    anim.bloco_3d(ctx, 290, 980 + 250 * (1 - entra), 500, 50, 30, MADEIRA)
    nigiri(ctx, 540, 900 + 250 * (1 - entra), 1.1)
    anim.texto_pop(ctx, t - 0.3, ["THE", "RICE", "WAS..."], 540, 500, size=96, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["THROWN", "AWAY"], 540, 630, size=96, cor=(1, 0.85, 0.3))


def d_barril(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.32, 0.18), (0.12, 0.08, 0.04), bokeh=(1, 0.9, 0.7))
    anim.sombra_chao(ctx, 540, 1190, 600)
    anim.cilindro(ctx, 540, 760, 440, 420, MADEIRA)   # barril de fermentação
    ctx.save()
    ctx.new_path()
    ctx.rectangle(320, 780, 440, 380)
    ctx.clip()
    for i in range(6):   # camadas de arroz e peixe
        ctx.set_source_rgb(*(ARROZ if i % 2 == 0 else SALMAO))
        ctx.rectangle(320, 800 + i * 60, 440, 60)
        ctx.fill()
    ctx.restore()
    anim.contador(ctx, t - 0.3, 540, 520, 6, dur=0.6, fmt="{:.0f}", sufixo=" MONTHS", size=96, cor=WHITE, som=None)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["EAT", "THE", "FISH", "ONLY"], 540, 640, size=72, cor=(1, 0.85, 0.3),
                       intervalo=0.14)


def d_vinagre(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    anim.sombra_chao(ctx, 540, 1150, 640)
    ctx.new_path()   # tigela larga de madeira (hangiri)
    ctx.save()
    ctx.translate(540, 1000)
    ctx.scale(300, 90)
    ctx.arc(0, 0, 1, 0, math.pi)
    ctx.restore()
    ctx.set_source_rgb(*MADEIRA)
    ctx.fill()
    for i in range(30):
        anim.esfera(ctx, 280 + (i * 89) % 520, 990 + (i * 7) % 30, 14, ARROZ)
    ang = 0.5 * math.sin(t * 8)   # leque abanando
    ctx.save()
    ctx.translate(760, 760)
    ctx.rotate(ang)
    ctx.new_path()
    ctx.move_to(0, 0)
    ctx.arc(0, 0, 150, -2.4, -0.8)
    ctx.close_path()
    ctx.set_source_rgb(*VERMELHO)
    ctx.fill()
    ctx.restore()
    for i in range(8):   # gotas de vinagre
        f = (t * 1.1 + i * 0.125) % 1.0
        anim.esfera(ctx, 420 + (i * 37) % 120, 720 + f * 250, 9, (0.95, 0.92, 0.75))
    anim.texto_pop(ctx, t - 0.3, ["VINEGAR", "SHORTCUT"], 540, 520, size=90, cor=WHITE)


def d_edo(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.75, 0.40, 0.30), (0.25, 0.10, 0.08), bokeh=(1, 0.9, 0.7))
    anim.bloco_3d(ctx, 260, 980, 560, 50, 30, MADEIRA)
    for i in range(3):
        k = max(anim.mola(t - 0.4 - i * 0.3, 0.5), 0.001)
        nigiri(ctx, 360 + i * 180, 930, 0.55 * k)
        core.evento_som("pop", t - 0.4 - i * 0.3)
    anim.texto_pop(ctx, t - 0.3, ["1820s", "FAST", "FOOD"], 540, 540, size=96, cor=WHITE, intervalo=0.16)


def d_gelo(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.55, 0.75, 0.95), (0.15, 0.30, 0.50), bokeh=(1, 1, 1))
    anim.bloco_3d(ctx, 330, 780, 420, 300, 50, (0.85, 0.95, 1.0), alpha=0.8)   # bloco de gelo
    ctx.save()
    ctx.translate(540, 940)
    ctx.scale(2.1, 0.6)
    anim.esfera(ctx, 0, 0, 72, SALMAO)
    ctx.restore()
    for i in range(12):   # neve
        f = (t * 0.6 + i * 0.083) % 1.0
        ctx.new_path()
        ctx.arc(260 + (i * 71) % 560, 700 + f * 480, 6, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.9)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["FROZEN", "FIRST"], 540, 520, size=100, cor=WHITE)


SEGMENTS = [
    Seg(["In the first sushi,", "the rice was thrown away."], d_gancho, {"title": "HOW IS SUSHI MADE?"}, tail=0.2),
    Seg(["Fish was packed in rice to ferment for months.", "People ate only the fish."], d_barril,
        {"big": "AT FIRST", "color": SALMAO}, tail=0.2),
    Seg(["Later, vinegar copied that sour taste in minutes.", "The rice is fanned to cool and shine."], d_vinagre,
        {"big": "RICE", "color": ARROZ}, tail=0.2),
    Seg(["Nigiri was street fast food in Tokyo, in the eighteen twenties."], d_edo,
        {"big": "NIGIRI", "color": SALMAO}, tail=0.2),
    Seg(["And in the US, raw sushi fish is usually frozen first, to kill parasites."], d_gelo,
        {"big": "SAFETY", "color": (0.7, 0.9, 1)}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Sushi: love it or hate it?", "LOVE IT OR HATE IT?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
