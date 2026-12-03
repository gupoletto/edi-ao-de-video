"""How are ice cream cones made? (2D, padrão caprichado, curto). Thu 03/12/2026. Search: median 941k.

Facts:
- the cone was popularized at the 1904 St. Louis World's Fair: the popular story says an ice cream vendor ran out of
  dishes and a waffle seller next door rolled his thin waffles into cones (several people claimed credit; said as
  "the story goes");
- rolled cones: thin waffle batter (flour, sugar, oil, water) is baked for about a minute between hot patterned iron
  plates, then rolled around a cone mold while still hot and soft; it hardens in seconds as it cools;
- molded "cake" cones are baked directly in cone-shaped molds;
- factories bake thousands per hour on rotating carousels of hot plates.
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
WAFFLE = (0.90, 0.66, 0.34)
MASSA = (0.98, 0.90, 0.70)
ROSA = (1.0, 0.65, 0.78)
CREME = (0.99, 0.96, 0.86)
FERRO = (0.35, 0.36, 0.40)
FUNDO = ((0.40, 0.75, 0.90), (0.10, 0.30, 0.45))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def cone(ctx, x, y, s=1.0, bola=None):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(-90, 0)
    ctx.line_to(90, 0)
    ctx.line_to(0, 260)
    ctx.close_path()
    ctx.set_source_rgb(*WAFFLE)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    ctx.set_source_rgba(0.6, 0.38, 0.15, 0.8)
    ctx.set_line_width(4)
    for k in range(-5, 6):
        ctx.move_to(-90 + k * 20, 0)
        ctx.line_to(k * 20 + 50, 220)
        ctx.move_to(90 - k * 20, 0)
        ctx.line_to(-k * 20 - 50, 220)
    ctx.stroke()
    ctx.restore()
    if bola:
        anim.esfera(ctx, 0, -60, 100, bola)
    ctx.restore()


def waffle_plano(ctx, x, y, r, cor=WAFFLE):
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source_rgb(*cor)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    ctx.set_source_rgba(0.6, 0.38, 0.15, 0.6)
    ctx.set_line_width(3)
    for k in range(-10, 11):
        ctx.move_to(x - r, y + k * 22)
        ctx.line_to(x + r, y + k * 22)
        ctx.move_to(x + k * 22, y - r)
        ctx.line_to(x + k * 22, y + r)
    ctx.stroke()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    cone(ctx, 540, 880 + 250 * (1 - entra), 1.0, bola=ROSA)
    anim.contador(ctx, t - 0.1, 540, 520, 1904, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["RAN", "OUT", "OF", "BOWLS"], 540, 640, size=72, cor=(1, 0.9, 0.3), intervalo=0.15)


def d_feira(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.95, 0.80, 0.55), (0.60, 0.40, 0.20), bokeh=(1, 1, 1))
    for i, (x, cor) in enumerate(((330, (0.85, 0.25, 0.25)), (750, (0.25, 0.45, 0.85)))):   # duas barracas
        anim.bloco_3d(ctx, x - 150, 900, 300, 220, 40, (0.95, 0.92, 0.85))
        for j in range(5):
            ctx.set_source_rgb(*(cor if j % 2 else (1, 1, 1)))
            ctx.rectangle(x - 160 + j * 64, 840, 64, 60)
            ctx.fill()
    k = ease((t - 1.0) / 1.2)   # waffle voando de uma barraca para a outra e virando cone
    x = 750 - 420 * k
    y = 820 - 160 * math.sin(k * math.pi)
    if k < 0.6:
        waffle_plano(ctx, x, y, 60)
    else:
        cone(ctx, x, y - 40, 0.5)
    anim.texto_pop(ctx, t - 0.3, ["WAFFLE", "TO", "THE", "RESCUE"], 540, 540, size=78, cor=WHITE, intervalo=0.15)


def d_chapa(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.35, 0.20, 0.10), (0.10, 0.05, 0.02), bokeh=(1, 0.6, 0.3))
    fecha = ease((t - 0.5) / 0.4) * (1 - ease((t - 2.6) / 0.4))
    anim.brilho(ctx, 540, 940, 300, (1, 0.5, 0.15), 0.4 * fecha)
    anim.bloco_3d(ctx, 290, 1000, 500, 60, 30, FERRO)   # chapa de baixo
    k = ease((t - 0.5) / 2.0)
    waffle_plano(ctx, 540, 975, 150, tuple(a + (b - a) * k for a, b in zip(MASSA, WAFFLE)))
    anim.bloco_3d(ctx, 290, 740 + 200 * fecha, 500, 60, 30, FERRO)   # chapa de cima descendo
    anim.contador(ctx, t - 0.3, 540, 540, 60, dur=1.0, fmt="{:.0f}", sufixo=" SECONDS", size=90, cor=WHITE)


def d_enrola(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    k = ease((t - 0.3) / 1.5)
    if k < 0.95:   # disco se fechando em volta da forma
        ctx.save()
        ctx.translate(540, 880)
        ctx.scale(1 - 0.6 * k, 1)
        waffle_plano(ctx, 0, 0, 170)
        ctx.restore()
        ctx.set_source_rgb(0.75, 0.77, 0.82)   # forma cônica de metal
        ctx.new_path()
        ctx.move_to(490, 760)
        ctx.line_to(590, 760)
        ctx.line_to(540, 1040)
        ctx.close_path()
        ctx.fill()
    else:
        cone(ctx, 540, 760, 1.1)
    anim.texto_pop(ctx, t - 0.3, ["ROLLED", "WHILE", "HOT"], 540, 520, size=88, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["CRUNCH", "IN", "SECONDS"], 540, 650, size=70, cor=(1, 0.9, 0.3))


def d_fabrica(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 0.9, 0.7))
    ctx.set_source_rgb(0.25, 0.27, 0.30)
    ctx.rectangle(0, 1100, W, 24)
    ctx.fill()
    for i in range(8):
        x = -100 + ((t * 230 + i * 160) % 1300)
        cone(ctx, x, 830, 0.55, bola=[ROSA, CREME, (0.45, 0.25, 0.12)][i % 3] if x > 640 else None)
    anim.contador(ctx, t - 0.3, 540, 540, 5000, dur=1.2, sufixo=" AN HOUR", size=80, cor=WHITE)


SEGMENTS = [
    Seg(["The ice cream cone became famous in nineteen oh four,", "when a vendor ran out of bowls."], d_gancho,
        {"title": "HOW ARE ICE CREAM CONES MADE?"}, tail=0.2),
    Seg(["The story goes, a waffle maker next door rolled his waffles into cones. Problem solved."], d_feira,
        {"big": "THE FAIR", "color": (1, 0.9, 0.3)}, tail=0.2),
    Seg(["Thin waffle batter bakes for about a minute between hot patterned plates."], d_chapa,
        {"big": "BAKE", "color": (1, 0.6, 0.25)}, tail=0.2),
    Seg(["Still soft and hot, it's rolled around a cone shape.", "It cools and turns crunchy in seconds."], d_enrola,
        {"big": "ROLL", "color": WAFFLE}, tail=0.5),
    Seg(["Factories do it on spinning wheels of hot plates, thousands an hour."], d_fabrica,
        {"big": "AT SCALE", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Cone or cup?", "CONE OR CUP?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
