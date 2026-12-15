"""How are pancakes made? (2D, padrão caprichado, curto). Tue 15/12/2026. Search: median 104k.

Facts:
- Guinness record: the largest pancake, about 15 m (49 ft) wide and about 3 tonnes, made in Rochdale, UK, in 1994;
- fluffiness: baking powder (baking soda + a dry acid) releases carbon dioxide bubbles when wet and heated, which
  puff the batter;
- the cue to flip: bubbles rise to the top and pop, leaving holes that stay open;
- the golden-brown color and toasty flavor come from the Maillard reaction between proteins and sugars on the hot pan.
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
MASSA = (0.99, 0.92, 0.70)
DOURADO = (0.88, 0.62, 0.28)
CALDA = (0.70, 0.40, 0.10)
MANTEIGA = (1.0, 0.90, 0.45)
METAL = (0.25, 0.25, 0.28)
FUNDO = ((0.95, 0.65, 0.35), (0.45, 0.22, 0.08))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def panqueca(ctx, x, y, r=170, cor=DOURADO, furos=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, 0.35)
    ctx.new_path()
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.set_source_rgb(*cor)
    ctx.fill()
    for i in range(int(18 * furos)):
        a = i * 2.4
        d = r * 0.8 * math.sqrt(((i * 37) % 100) / 100)
        ctx.new_path()
        ctx.arc(d * math.cos(a), d * math.sin(a), 8, 0, 2 * math.pi)
        ctx.set_source_rgba(0.55, 0.40, 0.20, 0.8)
        ctx.fill()
    ctx.restore()


def pilha(ctx, x, y, n=5, t=0.0):
    anim.sombra_chao(ctx, x, y + 30, 460)
    for i in range(n):
        ctx.set_source_rgb(*tuple(c * 0.85 for c in DOURADO))
        ctx.rectangle(x - 170, y - i * 40 - 20, 340, 22)
        ctx.fill()
        panqueca(ctx, x, y - i * 40 - 20, 170)
    anim.bloco_3d(ctx, x - 40, y - n * 40 - 50, 80, 30, 20, MANTEIGA)
    ctx.set_source_rgba(*CALDA, 0.9)   # calda escorrendo
    ctx.set_line_width(14)
    ctx.move_to(x - 100, y - n * 40 - 20)
    ctx.curve_to(x - 150, y - n * 40 + 40, x - 160, y - 80, x - 165, y + 10 * math.sin(t))
    ctx.stroke()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    pilha(ctx, 540, 1100 + 250 * (1 - entra), 6, t)
    anim.texto_pop(ctx, t - 0.3, ["ONE", "PANCAKE", "WEIGHED..."], 540, 470, size=58, cor=WHITE, intervalo=0.14)
    if t > m1:
        anim.contador(ctx, t - m1, 540, 620, 3, dur=0.5, fmt="{:.0f}", sufixo=" TONS", size=110, cor=(1, 0.95, 0.6),
                      som=None)


def d_recorde(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.55, 0.75, 0.95), (0.20, 0.40, 0.65), bokeh=(1, 1, 1))
    k = ease((t - 0.3) / 1.5)
    panqueca(ctx, 540, 1000, 120 + 330 * k)
    for i in range(3):   # pessoinhas em volta para escala
        x = 160 + i * 380
        ctx.set_source_rgb(0.20, 0.25, 0.40)
        ctx.rectangle(x - 10, 1080, 20, 60)
        ctx.fill()
        ctx.new_path()
        ctx.arc(x, 1070, 14, 0, 2 * math.pi)
        ctx.fill()
    anim.contador(ctx, t - 0.3, 540, 470, 15, dur=1.0, fmt="{:.0f}", sufixo=" METERS WIDE", size=88, cor=WHITE,
                  som=None)


def d_bolhas(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    ctx.new_path()   # frigideira
    ctx.save()
    ctx.translate(540, 960)
    ctx.scale(330, 120)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*METAL)
    ctx.fill()
    panqueca(ctx, 540, 955, 260, MASSA, furos=ease((t - 1.0) / 1.5))
    for i in range(10):   # bolhas subindo e estourando
        f = (t * 1.2 + i / 10) % 1.0
        x = 360 + (i * 41) % 360
        ctx.new_path()
        ctx.arc(x, 950 - f * 20, 10 * (1 - f) + 2, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - f))
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["GAS", "BUBBLES"], 540, 470, size=100, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["BAKING", "POWDER"], 540, 600, size=84, cor=(1, 0.95, 0.6))


def d_vira(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    k = ease((t - 0.6) / 0.7)   # panqueca subindo e girando
    y = 960 - 380 * math.sin(k * math.pi)
    ctx.save()
    ctx.translate(540, y)
    ctx.scale(1, math.cos(k * math.pi) + 0.001 if abs(math.cos(k * math.pi)) > 0.05 else 0.05)
    panqueca(ctx, 0, 0, 220, DOURADO if k > 0.5 else MASSA, furos=0.6 if k <= 0.5 else 0.0)
    ctx.restore()
    if 0.95 < k:
        core.evento_som("pop", t - 1.3)
    anim.texto_pop(ctx, t - 0.3, ["HOLES", "=", "FLIP", "TIME"], 540, 470, size=90, cor=WHITE, intervalo=0.12)


def d_dourado(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    k = ease((t - 0.3) / 1.5)
    panqueca(ctx, 540, 960, 260, tuple(a + (b - a) * k for a, b in zip(MASSA, DOURADO)))
    anim.fumaca(ctx, t, 540, 900, cor=(1, 1, 1), alpha=0.2)
    anim.texto_pop(ctx, t - 0.3, ["GOLDEN", "=", "FLAVOR"], 540, 470, size=96, cor=WHITE)


SEGMENTS = [
    Seg(["The biggest pancake ever made", "weighed about three tons."], d_gancho, {"title": "HOW ARE PANCAKES MADE?"},
        tail=0.2),
    Seg(["It was fifteen meters wide.", "About as wide as a basketball court, made in England."], d_recorde,
        {"big": "RECORD", "color": WHITE}, tail=0.2),
    Seg(["Normal ones get fluffy from baking powder.", "It makes tiny gas bubbles in the batter."], d_bolhas,
        {"big": "FLUFF", "color": (1, 0.95, 0.6)}, tail=0.2),
    Seg(["When the bubbles pop and leave little holes,", "it's time to flip."], d_vira,
        {"big": "FLIP", "color": WHITE}, tail=0.2),
    Seg(["The hot pan turns the outside golden,", "and that's where the flavor comes from."], d_dourado,
        {"big": "GOLDEN", "color": (1, 0.95, 0.6)}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Syrup or Nutella on pancakes?", "SYRUP OR NUTELLA?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
