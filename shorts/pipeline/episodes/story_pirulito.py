"""How are lollipops made? (2D, padrão caprichado, curto). Wed 02/12/2026. Search: "how lollipops are made" median 136k.

Facts:
- the name "lollipop" is often credited to George Smith of New Haven, Connecticut, who trademarked it in 1931 and
  said he named it after a famous racehorse, Lolly Pop (said as "says he named it");
- hard candy: sugar, corn syrup and water boiled to the hard-crack stage (~150 C), then flavor and color are added;
- the hot candy is poured or deposited into molds, a stick is pushed in, and it cools into glass-like hard candy
  (it doesn't crystallize because corn syrup interferes with sugar crystals: an amorphous solid);
- swirl lollipops (in the video): ropes of different colors twisted together and coiled.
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
CORES = [(1.0, 0.25, 0.45), (1.0, 0.80, 0.20), (0.30, 0.75, 1.0), (0.45, 0.90, 0.45)]
CALDA = (1.0, 0.82, 0.50)
FUNDO = ((0.45, 0.20, 0.55), (0.12, 0.05, 0.18))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def pirulito(ctx, x, y, r, t=0.0, espiral=True, cor=None, haste=True):
    if haste:
        ctx.set_source_rgb(0.97, 0.96, 0.92)
        ctx.rectangle(x - 8, y + r * 0.8, 16, min(r * 1.3, 190))
        ctx.fill()
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(t * 0.6)
    ctx.new_path()
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.set_source_rgb(*(cor or (0.98, 0.95, 0.95)))
    ctx.fill()
    if espiral:
        for k, c in enumerate(CORES):
            ctx.new_path()
            for i in range(120):
                a = i / 120 * 4 * math.pi + k * math.pi / 2
                rr = r * i / 120
                ctx.line_to(rr * math.cos(a), rr * math.sin(a))
            ctx.set_source_rgb(*c)
            ctx.set_line_width(r * 0.16)
            ctx.stroke()
    ctx.restore()
    anim.brilho(ctx, x - r * 0.3, y - r * 0.35, r * 0.4, (1, 1, 1), 0.5)


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.8, 0.9))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    pirulito(ctx, 540, 880 + 250 * (1 - entra), 160, t=t)
    anim.texto_pop(ctx, t - 0.3, ["NAMED", "AFTER", "A..."], 540, 500, size=96, cor=WHITE, intervalo=0.16)
    if t > m1:
        tc = t - m1
        core.evento_som("pop", tc)
        x = 1200 - 900 * ease(tc / 0.8)   # cavalo (silhueta) galopando
        ctx.save()
        ctx.translate(x, 1150)
        ctx.set_source_rgb(0.45, 0.28, 0.15)
        ctx.save()
        ctx.scale(1.6, 0.8)
        ctx.new_path()
        ctx.arc(0, 0, 60, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
        ctx.new_path()
        ctx.move_to(70, -20)
        ctx.line_to(130, -110)
        ctx.line_to(160, -90)
        ctx.line_to(110, -10)
        ctx.close_path()
        ctx.fill()
        for k, dx in enumerate((-60, -30, 40, 70)):
            ang = 0.4 * math.sin(t * 14 + k)
            ctx.save()
            ctx.translate(dx, 30)
            ctx.rotate(ang)
            ctx.rectangle(-7, 0, 14, 80)
            ctx.fill()
            ctx.restore()
        ctx.restore()
        anim.texto_pop(ctx, tc, ["RACEHORSE"], 540, 620, size=90, cor=(1, 0.85, 0.3))


def d_calda(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.40, 0.18, 0.06), (0.10, 0.04, 0.01), bokeh=(1, 0.6, 0.3))
    anim.sombra_chao(ctx, 540, 1180, 600)
    anim.cilindro(ctx, 540, 760, 460, 380, (0.65, 0.67, 0.72))
    ctx.save()
    ctx.new_path()
    ctx.rectangle(320, 780, 440, 340)
    ctx.clip()
    ctx.set_source_rgb(*CALDA)
    ctx.paint()
    anim.bolhas(ctx, t, 330, 750, 790, 1110, n=40, r=9, alpha=0.8)
    ctx.restore()
    anim.contador(ctx, t - 0.3, 540, 540, 150, dur=1.0, sufixo=" °C", size=100, cor=(1, 0.6, 0.25))
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["+", "COLOR", "+", "FLAVOR"], 540, 660, size=70, cor=WHITE, intervalo=0.14)


def d_forma(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.8, 0.9))
    for i in range(4):   # formas sendo enchidas e palitos entrando
        x = 210 + i * 220
        k = ease((t - 0.3 - i * 0.35) / 0.5)
        ctx.new_path()
        ctx.arc(x, 900, 90, 0, 2 * math.pi)
        ctx.set_source_rgb(0.55, 0.57, 0.62)
        ctx.fill()
        if k > 0:
            ctx.new_path()
            ctx.arc(x, 900, 78 * k, 0, 2 * math.pi)
            ctx.set_source_rgb(*CORES[i])
            ctx.fill()
        palito = ease((t - 1.6 - i * 0.2) / 0.4)
        if palito > 0:
            ctx.set_source_rgb(0.97, 0.96, 0.92)
            ctx.rectangle(x - 7, 1000 + 120 * (1 - palito), 14, 160)
            ctx.fill()
            core.evento_som("pop", t - 1.6 - i * 0.2)
    anim.texto_pop(ctx, t - 0.3, ["MOLD", "+", "STICK"], 540, 540, size=96, cor=WHITE)


def d_vidro(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.8, 0.9))
    pirulito(ctx, 540, 800, 180, t=t * 0.3, espiral=False, cor=(1.0, 0.35, 0.50))
    for i in range(8):   # moléculas bagunçadas (não cristal)
        a = i * 0.8 + t
        anim.esfera(ctx, 540 + 100 * math.cos(a) * ((i % 3) + 1) / 3, 820 + 100 * math.sin(a * 1.3) * ((i % 2) + 1) / 2,
                    12, (1, 1, 1))
    anim.texto_pop(ctx, t - 0.3, ["LIKE", "GLASS"], 540, 520, size=100, cor=WHITE)


def d_espiral(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.8, 0.9))
    k = ease(t / 2.0)
    for i, c in enumerate(CORES if k <= 0.6 else []):   # cordões coloridos se torcendo
        ctx.set_source_rgb(*c)
        ctx.set_line_width(26)
        ctx.new_path()
        for j in range(60):
            x = 160 + j * 13
            y = 700 + 30 * math.sin(j * 0.4 + i * math.pi / 2 + t * 4) * (1 - k)
            ctx.line_to(x, y)
        ctx.stroke()
    if k > 0.6:
        pirulito(ctx, 540, 860, 170 * ease((k - 0.6) / 0.4), t=t)
    anim.texto_pop(ctx, t - 0.3, ["TWIST", "&", "COIL"], 540, 520, size=96, cor=WHITE)


SEGMENTS = [
    Seg(["The lollipop was named after", "a racehorse."], d_gancho, {"title": "HOW ARE LOLLIPOPS MADE?"}, tail=0.2),
    Seg(["Sugar, corn syrup and water are boiled very hot,", "then flavor and color go in."], d_calda,
        {"big": "BOIL", "color": (1, 0.6, 0.25)}, tail=0.2),
    Seg(["The hot candy is poured into molds, and a stick is pushed into each one."], d_forma,
        {"big": "MOLD", "color": (1, 0.85, 0.3)}, tail=0.2),
    Seg(["It cools so fast that the sugar can't form crystals. It hardens like glass."], d_vidro,
        {"big": "SET", "color": (1, 0.6, 0.75)}, tail=0.2),
    Seg(["Swirl pops are colored ropes, twisted together and coiled into a spiral."], d_espiral,
        {"big": "SWIRL", "color": (1, 0.85, 0.3)}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Do you bite or lick lollipops?", "BITE OR LICK?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
