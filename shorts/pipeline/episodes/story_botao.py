"""How are buttons made? (2D, padrão caprichado, curto). Tue 15/12/2026. Search: median 148k.

Facts:
- in the early 1900s many buttons were cut from freshwater mussel shells (pearl buttons); Muscatine, Iowa, on the
  Mississippi River, was called the "Pearl Button Capital of the World" and made well over a billion buttons a year
  at its peak (often cited about 1.5 billion in 1905);
- workers drilled round blanks out of the shells, leaving shells full of holes;
- today most buttons are polyester resin: liquid resin is cast into sheets or rods, punched into blanks, then
  machines carve the shape, drill the holes and tumble-polish them.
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
CONCHA = (0.92, 0.88, 0.82)
NACAR = (0.85, 0.90, 0.95)
RIO = (0.35, 0.55, 0.75)
CORES = [(0.95, 0.35, 0.35), (0.30, 0.60, 0.95), (1.0, 0.80, 0.25), (0.40, 0.80, 0.45), (0.80, 0.45, 0.90)]
FUNDO = ((0.95, 0.70, 0.50), (0.45, 0.22, 0.12))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def botao(ctx, x, y, r=60, cor=CORES[0], furos=4):
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source_rgb(*cor)
    ctx.fill()
    ctx.new_path()
    ctx.arc(x, y, r * 0.78, 0, 2 * math.pi)
    ctx.set_source_rgba(0, 0, 0, 0.12)
    ctx.set_line_width(r * 0.08)
    ctx.stroke()
    for k in range(furos):
        a = k * 2 * math.pi / furos + math.pi / 4
        ctx.new_path()
        ctx.arc(x + r * 0.28 * math.cos(a), y + r * 0.28 * math.sin(a), r * 0.1, 0, 2 * math.pi)
        ctx.set_source_rgba(0.1, 0.05, 0.05, 0.7)
        ctx.fill()


def concha(ctx, x, y, s=1.0, furada=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(-200, 0)
    ctx.curve_to(-200, -140, 200, -140, 200, 0)
    ctx.curve_to(200, 80, -200, 80, -200, 0)
    ctx.set_source_rgb(*CONCHA)
    ctx.fill()
    ctx.set_source_rgba(0.60, 0.55, 0.50, 0.5)
    ctx.set_line_width(4)
    for k in range(5):
        ctx.new_path()
        ctx.arc(0, 30, 60 + k * 30, math.pi * 1.1, math.pi * 1.9)
        ctx.stroke()
    for k in range(int(8 * furada)):   # buracos onde os botões foram cortados
        ctx.new_path()
        ctx.arc(-140 + (k % 4) * 90, -40 + (k // 4) * 60, 22, 0, 2 * math.pi)
        ctx.set_source_rgb(0.15, 0.10, 0.08)
        ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    for i in range(5):
        k = ease((t - i * 0.1) / 0.5)
        botao(ctx, 230 + i * 155, 940 + 250 * (1 - k), 65, CORES[i])
    if t > m1:
        concha(ctx, 540, 1140, 0.8 * ease((t - m1) / 0.4) + 0.001)
    anim.texto_pop(ctx, t - 0.3, ["CUT", "FROM..."], 540, 470, size=100, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["SEASHELLS"], 540, 600, size=100, cor=(1, 0.95, 0.75))


def d_rio(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.70, 0.90), (0.15, 0.35, 0.55), bokeh=(1, 1, 1))
    ctx.set_source_rgb(*RIO)   # rio
    ctx.new_path()
    ctx.move_to(0, 980)
    for i in range(30):
        ctx.line_to(i * 40, 980 + 20 * math.sin(i * 0.5 + t * 2))
    ctx.line_to(W, 1300)
    ctx.line_to(0, 1300)
    ctx.close_path()
    ctx.fill()
    for i in range(5):
        concha(ctx, 160 + i * 190, 1160, 0.35)
    anim.texto_pop(ctx, t - 0.3, ["RIVER", "MUSSELS"], 540, 470, size=96, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["IOWA,", "1900s"], 540, 600, size=86, cor=(1, 0.95, 0.75))


def d_fura(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    k = ease(t / 2.5)
    concha(ctx, 540, 960, 1.3, furada=k)
    x = 540 - 180 + 360 * ((t * 0.8) % 1.0)   # broca descendo
    ctx.set_source_rgb(0.70, 0.72, 0.78)
    ctx.rectangle(x - 12, 680, 24, 200 + 40 * math.sin(t * 12))
    ctx.fill()
    for i in range(int(8 * k)):   # discos caindo
        botao(ctx, 260 + i * 70, 1200, 26, NACAR, furos=0)
    anim.texto_pop(ctx, t - 0.3, ["DRILLED", "OUT"], 540, 470, size=100, cor=WHITE)
    if len(s.items) > 1:
        anim.contador(ctx, t - s.mark(1), 540, 600, 1500000000, dur=1.0, fmt="{:,.0f}", sufixo=" A YEAR", size=58,
                      cor=(1, 0.95, 0.75))


def d_resina(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    k = ease((t - 0.3) / 1.5)
    ctx.set_source_rgba(*CORES[1], 0.85)   # placa de resina
    ctx.rectangle(180, 820, 720 * k, 300)
    ctx.fill()
    if t > 1.5:
        for i in range(10):   # perfurando discos
            kk = ease((t - 1.5 - i * 0.1) / 0.3)
            if kk > 0:
                ctx.new_path()
                ctx.arc(250 + (i % 5) * 140, 900 + (i // 5) * 140, 50, 0, 2 * math.pi)
                ctx.set_source_rgba(0.1, 0.1, 0.12, kk)
                ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["NOW:", "PLASTIC", "RESIN"], 540, 470, size=88, cor=WHITE, intervalo=0.12)


def d_polir(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    giro = t * 3
    ctx.new_path()
    ctx.arc(540, 940, 260, 0, 2 * math.pi)
    ctx.set_source_rgb(0.70, 0.72, 0.78)
    ctx.fill()
    for i in range(14):
        a = giro + i * 0.45
        d = 60 + (i * 37) % 160
        botao(ctx, 540 + d * math.cos(a), 940 + d * math.sin(a), 32, CORES[i % 5])
    anim.texto_pop(ctx, t - 0.3, ["HOLES", "&", "POLISH"], 540, 470, size=96, cor=WHITE)


SEGMENTS = [
    Seg(["A lot of buttons used to be cut", "straight out of seashells."], d_gancho, {"title": "HOW ARE BUTTONS MADE?"}, tail=0.2),
    Seg(["Around nineteen hundred, a river town in Iowa", "turned river mussel shells into buttons."], d_rio,
        {"big": "SHELLS", "color": (1, 0.95, 0.75)}, tail=0.2),
    Seg(["Workers drilled round discs right out of the shell.", "Over a billion buttons a year."], d_fura,
        {"big": "DRILL", "color": WHITE}, tail=0.2),
    Seg(["Today, most buttons are punched out", "of sheets of plastic resin."], d_resina,
        {"big": "TODAY", "color": WHITE}, tail=0.2),
    Seg(["Machines drill the little holes,", "then tumble them for hours until they shine."], d_polir,
        {"big": "SHINE", "color": (1, 0.95, 0.75)}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Two holes or four holes?", "TWO OR FOUR?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
