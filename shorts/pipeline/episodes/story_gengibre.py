"""How are gingerbread houses made? (2D, padrão caprichado, curto, Natal). Mon 07/12/2026. Search: median 180k.

Facts:
- gingerbread houses became popular in Germany in the early 1800s, after the Brothers Grimm published Hansel and
  Gretel (1812), with its house made of sweets;
- the dough is extra stiff: flour, molasses or honey, ginger, cinnamon; rolled, cut into wall and roof panels from
  templates and baked hard so they don't bend;
- the "glue" is royal icing: egg whites + powdered sugar, which dries rock-hard;
- Guinness record (2013, Bryan, Texas): the largest gingerbread house used about 7,200 eggs, 1,800 pounds of butter
  and over 22,000 pieces of candy.
Tone: Christmas fun -> alegre.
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
GENGIBRE = (0.72, 0.42, 0.20)
GLACE = (0.99, 0.99, 0.97)
VERMELHO = (0.90, 0.18, 0.18)
VERDE = (0.20, 0.65, 0.30)
FUNDO = ((0.15, 0.40, 0.30), (0.03, 0.12, 0.08))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def casinha(ctx, x, y, s=1.0, montada=1.0, doces=1.0, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 200, 520)
    k = montada
    ctx.set_source_rgb(*GENGIBRE)   # parede
    ctx.rectangle(-200, -20 + 300 * (1 - k), 400, 220)
    ctx.fill()
    ctx.save()   # telhado descendo
    ctx.translate(0, -320 * (1 - ease(k)))
    ctx.new_path()
    ctx.move_to(-240, -10)
    ctx.line_to(0, -230)
    ctx.line_to(240, -10)
    ctx.close_path()
    ctx.set_source_rgb(*tuple(c * 0.85 for c in GENGIBRE))
    ctx.fill()
    ctx.set_source_rgb(*GLACE)   # glacê na beira do telhado
    ctx.set_line_width(16)
    ctx.set_line_cap(1)
    ctx.move_to(-240, -10)
    ctx.line_to(0, -230)
    ctx.line_to(240, -10)
    ctx.stroke()
    ctx.set_line_cap(0)
    ctx.restore()
    if k >= 1:
        ctx.set_source_rgb(0.45, 0.25, 0.10)   # porta
        ctx.rectangle(-45, 90, 90, 110)
        ctx.fill()
        for i in range(int(8 * doces)):   # balas
            cor = (VERMELHO, VERDE, (1, 0.85, 0.2), (0.3, 0.6, 1))[i % 4]
            anim.esfera(ctx, -160 + (i % 4) * 107, 20 + (i // 4) * 50, 18, cor)
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    casinha(ctx, 540, 960 + 250 * (1 - entra), 1.0, t=t)
    anim.contador(ctx, t - 0.1, 540, 500, 7200, dur=1.2, fmt="{:,.0f}", sufixo=" EGGS", size=100, cor=WHITE)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["ONE", "HOUSE"], 540, 620, size=90, cor=(1, 0.85, 0.3))


def d_grimm(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.20, 0.18, 0.30), (0.05, 0.04, 0.10), bokeh=(1, 0.9, 0.7))
    anim.contador(ctx, t - 0.3, 540, 500, 1812, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    k = ease((t - 0.6) / 0.8)   # livro abrindo
    ctx.save()
    ctx.translate(540, 950)
    for lado in (-1, 1):
        ctx.save()
        ctx.scale(lado * (0.2 + 0.8 * k), 1)
        ctx.set_source_rgb(0.96, 0.92, 0.82)
        ctx.rectangle(0, -170, 260, 340)
        ctx.fill()
        ctx.restore()
    ctx.restore()
    if k > 0.6:
        casinha(ctx, 540, 960, 0.4)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["HANSEL", "&", "GRETEL"], 540, 640, size=80, cor=(1, 0.85, 0.3))


def d_massa(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    ctx.set_source_rgb(*GENGIBRE)   # massa aberta
    ctx.rectangle(200, 760, 680, 380)
    ctx.fill()
    k = ease((t - 0.5) / 1.5)   # cortador desenhando as peças
    ctx.set_source_rgb(*GLACE)
    ctx.set_line_width(8)
    ctx.set_dash([20, 14])
    for (x, y, w, h) in ((230, 790, 300, 150), (560, 790, 290, 150), (230, 970, 300, 140)):
        ctx.rectangle(x, y, w * k, h)
    ctx.stroke()
    ctx.set_dash([])
    anim.texto_pop(ctx, t - 0.3, ["CUT", "THE", "WALLS"], 540, 520, size=92, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["BAKED", "HARD"], 540, 640, size=80, cor=(1, 0.85, 0.3))


def d_cola(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    casinha(ctx, 540, 960, 1.0, montada=ease((t - 0.8) / 1.2), doces=0.0, t=t)
    for i in range(10):   # claras + açúcar
        f = (t * 1.3 + i / 10) % 1.0
        anim.esfera(ctx, 300 + (i * 61) % 480, 560 + f * 150, 9, GLACE)
    anim.texto_pop(ctx, t - 0.3, ["EGG", "WHITE", "+", "SUGAR"], 540, 480, size=84, cor=WHITE, intervalo=0.12)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SUGAR", "CEMENT"], 540, 600, size=86, cor=(1, 0.85, 0.3))


def d_recorde(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.25, 0.30, 0.55), (0.06, 0.07, 0.18), bokeh=(1, 1, 1))
    casinha(ctx, 540, 1000, 0.55 + 0.6 * ease(t / 2.0), doces=ease((t - 0.5) / 1.5), t=t)
    for i in range(30):   # neve
        f = (t * 0.5 + i / 30) % 1.0
        ctx.new_path()
        ctx.arc((i * 97) % W, 600 + f * 700, 6, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.8)
        ctx.fill()
    anim.contador(ctx, t - 0.3, 540, 500, 22000, dur=1.2, fmt="{:,.0f}", sufixo=" CANDIES", size=90, cor=WHITE)


SEGMENTS = [
    Seg(["The world's biggest gingerbread house", "took over seven thousand eggs."], d_gancho,
        {"title": "HOW ARE GINGERBREAD HOUSES MADE?"}, tail=0.2),
    Seg(["They got popular in Germany in the eighteen hundreds,", "after Hansel and Gretel."], d_grimm,
        {"big": "THE STORY", "color": WHITE}, tail=0.2),
    Seg(["Stiff spiced dough is cut into walls and roof pieces,", "then baked hard."], d_massa,
        {"big": "CUT", "color": GENGIBRE}, tail=0.2),
    Seg(["The glue is royal icing, egg whites and sugar.", "It dries like cement."], d_cola,
        {"big": "GLUE", "color": GLACE}, tail=0.2),
    Seg(["That record house had over twenty two thousand candies on it."], d_recorde,
        {"big": "RECORD", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Would you eat the walls first?", "WALLS OR ROOF?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
