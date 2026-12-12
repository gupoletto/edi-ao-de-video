"""How are chicken nuggets made? (2D, padrão caprichado, curto). Sat 12/12/2026. Search: median 224k.

Facts:
- the chicken nugget was invented in the 1950s by Robert C. Baker, a food science professor at Cornell University
  (he published the recipe instead of patenting it);
- his trick: ground chicken bound together so it holds a shape, and a batter that stays on when frozen and fried;
- factory process: chicken meat is ground and mixed with seasoning, pressed into shapes by forming machines,
  coated in batter and breading, partly fried (par-fried) to set the coating, then frozen; restaurants fry them again.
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
NUGGET = (0.88, 0.62, 0.25)
CRU = (0.98, 0.82, 0.78)
EMPANADO = (0.95, 0.80, 0.50)
METAL = (0.70, 0.72, 0.78)
FUNDO = ((0.95, 0.55, 0.20), (0.45, 0.15, 0.05))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def nugget(ctx, x, y, s=1.0, cor=NUGGET, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(-60, -30)
    ctx.curve_to(-40, -60, 40, -55, 60, -25)
    ctx.curve_to(75, 10, 50, 45, 10, 45)
    ctx.curve_to(-35, 50, -75, 20, -60, -30)
    ctx.set_source_rgb(*cor)
    ctx.fill()
    for i in range(10):   # migalhas
        ctx.new_path()
        ctx.arc(-45 + (i * 23) % 90, -25 + (i * 17) % 55, 4, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.25)
        ctx.fill()
    ctx.restore()


def professor(ctx, x, y, t):
    anim.sombra_chao(ctx, x, y + 260, 260)
    ctx.set_source_rgb(0.97, 0.97, 0.97)   # jaleco
    ctx.rectangle(x - 110, y - 20, 220, 280)
    ctx.fill()
    anim.esfera(ctx, x, y - 100, 90, (0.95, 0.80, 0.68))
    ctx.set_source_rgb(0.1, 0.1, 0.1)   # óculos
    ctx.set_line_width(6)
    for dx in (-35, 35):
        ctx.new_path()
        ctx.arc(x + dx, y - 110, 24, 0, 2 * math.pi)
        ctx.stroke()
    ctx.set_source_rgb(0.15, 0.20, 0.50)   # capelo
    ctx.rectangle(x - 110, y - 205, 220, 30)
    ctx.fill()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.7))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    if t > m1:
        professor(ctx, 540, 880 - 60 * (1 - ease((t - m1) / 0.4)), t)
    for i in range(5):
        nugget(ctx, 300 + i * 120, 1060 + 170 * (1 - entra) + 25 * math.sin(i * 2), 1.4, ang=i * 0.5)
    anim.texto_pop(ctx, t - 0.3, ["INVENTED", "BY", "A..."], 540, 470, size=90, cor=WHITE, intervalo=0.14)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["PROFESSOR"], 540, 590, size=100, cor=(1, 0.9, 0.4))


def d_baker(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.20, 0.30, 0.55), (0.05, 0.08, 0.18), bokeh=(1, 1, 1))
    professor(ctx, 540, 900, t)
    anim.contador(ctx, t - 0.3, 540, 470, 1950, ini=2026, dur=0.9, fmt="{:.0f}s", size=100, cor=WHITE, som=None)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["NO", "PATENT"], 540, 590, size=86, cor=(1, 0.9, 0.4))


def d_moi(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    anim.sombra_chao(ctx, 540, 1180, 600)
    anim.cilindro(ctx, 540, 800, 440, 340, METAL)
    ctx.save()
    ctx.new_path()
    ctx.rectangle(330, 820, 420, 300)
    ctx.clip()
    ctx.set_source_rgb(*CRU)
    ctx.paint()
    a = t * 6
    ctx.set_source_rgb(0.85, 0.87, 0.9)
    ctx.set_line_width(16)
    ctx.move_to(540 - 150 * math.cos(a), 970 - 40 * math.sin(a))
    ctx.line_to(540 + 150 * math.cos(a), 970 + 40 * math.sin(a))
    ctx.stroke()
    ctx.restore()
    anim.texto_pop(ctx, t - 0.3, ["GROUND", "&", "SEASONED"], 540, 480, size=88, cor=WHITE)


def d_forma(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.7))
    ctx.set_source_rgb(0.25, 0.27, 0.30)
    ctx.rectangle(0, 1060, W, 24)
    ctx.fill()
    ciclo = (t * 1.2) % 1.0
    desce = ease(min(1.0, ciclo / 0.4)) * (1 - ease(max(0.0, (ciclo - 0.5) / 0.4)))
    anim.bloco_3d(ctx, 330, 700 + 220 * desce, 420, 80, 30, METAL)   # prensa
    for i in range(8):
        x = -60 + ((t * 200 + i * 150) % 1200)
        nugget(ctx, x, 1010, 0.9, CRU)
    if ciclo > 0.38 and ciclo < 0.42:
        core.evento_som("pop", 0)
    anim.texto_pop(ctx, t - 0.3, ["PRESSED", "INTO", "SHAPES"], 540, 480, size=86, cor=WHITE)


def d_frita(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.22, 0.06), (0.12, 0.05, 0.02), bokeh=(1, 0.6, 0.3))
    k = ease(t / 2.5)
    for i in range(6):   # nuggets passando: cru -> empanado -> frito
        x = 220 + i * 130
        f = min(1.0, max(0.0, k * 1.6 - i * 0.1))
        cor = tuple(a + (b - a) * f for a, b in zip(EMPANADO, NUGGET))
        nugget(ctx, x, 960, 0.9, cor)
    anim.bolhas(ctx, t, 160, 920, 900, 1060, n=30, r=8, alpha=0.6)
    anim.texto_pop(ctx, t - 0.3, ["BREADED", "&", "FRIED"], 540, 480, size=90, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["THEN", "FROZEN"], 540, 610, size=84, cor=(0.7, 0.9, 1))


SEGMENTS = [
    Seg(["Chicken nuggets were invented", "by a college professor."], d_gancho,
        {"title": "HOW ARE CHICKEN NUGGETS MADE?"}, tail=0.2),
    Seg(["In the nineteen fifties, food scientist Robert Baker made them.", "He never patented the recipe."],
        d_baker, {"big": "CORNELL", "color": WHITE}, tail=0.2),
    Seg(["First, chicken meat is ground up,", "mixed and seasoned."], d_moi, {"big": "GRIND", "color": CRU}, tail=0.2),
    Seg(["Then machines press it", "into those famous nugget shapes."], d_forma, {"big": "SHAPE", "color": WHITE}, tail=0.2),
    Seg(["They're breaded, quickly fried to lock the crunch,", "then frozen and shipped.", "Your fryer finishes the job."], d_frita,
        {"big": "FRY", "color": (1, 0.8, 0.3)}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Best nugget sauce?", "BEST SAUCE?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
