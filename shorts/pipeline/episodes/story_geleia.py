"""How is jam made? (2D, padrão caprichado, curto). Fri 11/12/2026. Search: median 172k.

Facts:
- jam sets because of pectin, a natural fiber in fruit; commercial pectin is mostly extracted from citrus peels and
  apple pomace (leftovers from juicing);
- pectin forms a gel when there is enough sugar and acid and the mix is boiled to about 104-105 C (220 F);
- process: fruit is cooked with sugar (and pectin/lemon), boiled to the set point, poured hot into jars and sealed;
  the "wrinkle test": a drop on a cold plate wrinkles when pushed if it's ready.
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
MORANGO = (0.85, 0.12, 0.20)
GELEIA = (0.75, 0.08, 0.18)
LARANJA = (1.0, 0.60, 0.10)
VERDE = (0.30, 0.65, 0.25)
FUNDO = ((0.95, 0.55, 0.60), (0.45, 0.10, 0.18))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def pote(ctx, x, y, s=1.0, nivel=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 220, 320)
    ctx.set_source_rgba(1, 1, 1, 0.35)
    ctx.rectangle(-130, -160, 260, 380)
    ctx.fill()
    topo = 210 - 360 * nivel
    ctx.set_source_rgb(*GELEIA)
    ctx.rectangle(-120, topo, 240, 210 - topo)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.25)
    ctx.rectangle(-100, -140, 30, 340)
    ctx.fill()
    ctx.set_source_rgb(0.95, 0.95, 0.95)   # tampa xadrez
    ctx.rectangle(-145, -220, 290, 70)
    ctx.fill()
    ctx.set_source_rgb(*MORANGO)
    for i in range(6):
        for j in range(2):
            if (i + j) % 2 == 0:
                ctx.rectangle(-145 + i * 48, -220 + j * 35, 48, 35)
    ctx.fill()
    ctx.restore()


def morango(ctx, x, y, r=50):
    ctx.save()
    ctx.translate(x, y)
    ctx.new_path()
    ctx.move_to(0, r * 1.2)
    ctx.curve_to(-r * 1.3, r * 0.2, -r * 0.9, -r, 0, -r * 0.8)
    ctx.curve_to(r * 0.9, -r, r * 1.3, r * 0.2, 0, r * 1.2)
    ctx.set_source_rgb(*MORANGO)
    ctx.fill()
    ctx.set_source_rgb(*VERDE)
    ctx.rectangle(-r * 0.4, -r * 1.0, r * 0.8, r * 0.25)
    ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    pote(ctx, 540, 960 + 250 * (1 - entra), 1.0)
    if t > m1:
        for i in range(4):   # cascas de laranja voando
            a = i * 1.6 + t
            ctx.save()
            ctx.translate(540 + 300 * math.cos(a), 900 + 220 * math.sin(a))
            ctx.rotate(a)
            ctx.new_path()
            ctx.arc(0, 0, 50, 0.3, math.pi - 0.3)
            ctx.set_source_rgb(*LARANJA)
            ctx.set_line_width(22)
            ctx.stroke()
            ctx.restore()
    anim.texto_pop(ctx, t - 0.3, ["THE", "SECRET", "GLUE?"], 540, 470, size=92, cor=WHITE, intervalo=0.14)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["ORANGE", "PEELS"], 540, 600, size=96, cor=(1, 0.8, 0.3))


def d_cozinha(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.20, 0.10), (0.12, 0.05, 0.02), bokeh=(1, 0.6, 0.3))
    anim.sombra_chao(ctx, 540, 1180, 600)
    anim.cilindro(ctx, 540, 800, 460, 340, (0.70, 0.72, 0.78))
    k = ease(t / 2.5)
    ctx.save()
    ctx.new_path()
    ctx.rectangle(320, 820, 440, 300)
    ctx.clip()
    ctx.set_source_rgb(*tuple(a + (b - a) * k for a, b in zip((0.95, 0.40, 0.45), GELEIA)))
    ctx.paint()
    for i in range(int(10 * (1 - k)) + 2):
        morango(ctx, 360 + (i * 61) % 360, 880 + (i * 37) % 180, 32)
    anim.bolhas(ctx, t, 330, 750, 830, 1110, n=25, r=9, alpha=0.6)
    ctx.restore()
    for i in range(16):   # açúcar caindo
        f = (t * 1.2 + i / 16) % 1.0
        ctx.new_path()
        ctx.arc(420 + (i * 23) % 200, 620 + f * 200, 6, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.9)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["FRUIT", "+", "SUGAR"], 540, 480, size=96, cor=WHITE)


def d_pectina(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    k = ease((t - 0.4) / 1.8)
    for i in range(10):   # fios de pectina se ligando numa rede
        for j in range(10):
            x = 240 + i * 66
            y = 720 + j * 52
            if k > (i + j) / 20:
                ctx.new_path()
                ctx.arc(x, y, 7, 0, 2 * math.pi)
                ctx.set_source_rgb(1, 0.85, 0.5)
                ctx.fill()
                if i < 9:
                    ctx.set_source_rgba(1, 0.85, 0.5, 0.7)
                    ctx.set_line_width(4)
                    ctx.move_to(x, y)
                    ctx.line_to(x + 66, y + 10 * math.sin(i + j + t * 2))
                    ctx.stroke()
    anim.texto_pop(ctx, t - 0.3, ["PECTIN", "NET"], 540, 480, size=100, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["TRAPS", "THE", "JUICE"], 540, 610, size=76, cor=(1, 0.8, 0.3))


def d_ponto(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    anim.contador(ctx, t - 0.3, 540, 470, 105, dur=1.0, fmt="{:.0f}", sufixo=" °C", size=110, cor=(1, 0.6, 0.25),
                  som=None)
    ctx.new_path()   # prato frio
    ctx.save()
    ctx.translate(540, 980)
    ctx.scale(280, 90)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(0.97, 0.97, 0.97)
    ctx.fill()
    k = ease((t - 1.2) / 0.8)   # dedo empurra e a gota enruga
    ctx.new_path()
    ctx.save()
    ctx.translate(540 - 30 * k, 975)
    ctx.scale(120, 40)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*GELEIA)
    ctx.fill()
    if k > 0:
        ctx.set_source_rgba(0.45, 0.02, 0.10, 0.9)
        ctx.set_line_width(5)
        for i in range(4):
            ctx.new_path()
            ctx.move_to(450 + i * 22, 950)
            ctx.curve_to(455 + i * 22, 965, 445 + i * 22, 985, 450 + i * 22, 1000 * k + 950 * (1 - k))
            ctx.stroke()
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["WRINKLE", "TEST"], 540, 600, size=86, cor=WHITE)


def d_potes(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    for i in range(3):
        k = ease((t - 0.3 - i * 0.4) / 0.8)
        pote(ctx, 260 + i * 280, 980, 0.65, nivel=max(k, 0.02))
    anim.texto_pop(ctx, t - 0.3, ["HOT", "INTO", "JARS"], 540, 480, size=96, cor=WHITE)


SEGMENTS = [
    Seg(["The secret glue in most jam", "comes from orange peels."], d_gancho, {"title": "HOW IS JAM MADE?"},
        tail=0.2),
    Seg(["First, ripe fruit is cooked down", "with a lot of sugar."], d_cozinha, {"big": "COOK", "color": WHITE}, tail=0.2),
    Seg(["Fruit fiber called pectin, mostly from citrus peels,", "builds a net that traps the juice."], d_pectina,
        {"big": "PECTIN", "color": (1, 0.8, 0.3)}, tail=0.2),
    Seg(["It boils to about a hundred and five degrees.", "A drop that wrinkles on a cold plate means it's ready."],
        d_ponto, {"big": "SET", "color": WHITE}, tail=0.2),
    Seg(["Then it's poured hot into jars,", "and sealed tight."], d_potes, {"big": "JAR", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Strawberry or grape jam?", "STRAWBERRY OR GRAPE?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
