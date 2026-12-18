"""How are pretzels made? (2D, padrão caprichado, curto, comida). Fri 18/12/2026. Search: median 41k.

Facts:
- before baking, soft pretzels get a quick bath in food-grade lye (sodium hydroxide, also used in drain cleaner);
  it reacts away in the oven and makes the brown, shiny crust and the classic taste;
- legend: monks in Europe shaped leftover dough like arms crossed in prayer and gave them to kids as rewards;
- dough is rolled into a rope, twisted into the knot (by hand or machine), dipped, salted and baked.
Tone: food, upbeat -> divertido.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import core  # noqa: E402
import personagem as pq  # noqa: E402
from core import Seg, WHITE, render  # noqa: E402

core.MUSICA = "divertido"
MASSA = (0.95, 0.85, 0.65)
ASSADO = (0.55, 0.28, 0.10)
SAL = (1.0, 1.0, 1.0)
AMARELO = (1.0, 0.82, 0.30)
FUNDO = ((0.90, 0.60, 0.30), (0.30, 0.12, 0.05))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mix(a, b, k):
    return tuple(x * (1 - k) + y * k for x, y in zip(a, b))


def pretzel(ctx, x, y, s=1.0, cor=ASSADO, sal=1.0, forma=1.0):
    """Pretzel em laço (forma 0 = corda reta, 1 = laço)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.set_line_cap(1)
    ctx.set_line_width(58)
    ctx.set_source_rgb(*cor)
    if forma < 0.5:
        w = 360 * (1 - forma)
        ctx.move_to(-w, 0)
        ctx.line_to(w, 0)
        ctx.stroke()
    else:
        ctx.new_path()   # laço: dois lóbulos + cruzamento
        ctx.arc(-110, -40, 130, math.pi * 0.2, math.pi * 1.9)
        ctx.stroke()
        ctx.new_path()
        ctx.arc(110, -40, 130, math.pi * 1.1, math.pi * 0.8 + 2 * math.pi)
        ctx.stroke()
        ctx.move_to(-150, 120)
        ctx.line_to(60, -60)
        ctx.move_to(150, 120)
        ctx.line_to(-60, -60)
        ctx.stroke()
        for i in range(int(14 * sal)):
            a = i * 2.3
            ctx.set_source_rgb(*SAL)
            ctx.rectangle(-150 + (i * 47) % 300, -120 + (i * 31) % 160, 14, 10)
            ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)
    entra = ease(t / 0.5)
    pretzel(ctx, 540, 1000 + 250 * (1 - entra), 1.2)
    anim.texto_pop(ctx, t - 0.3, ["DIPPED", "IN..."], 540, 470, size=96, cor=WHITE, intervalo=0.16)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["LYE?!"], 540, 600, size=110, cor=AMARELO)
        anim.tremor(ctx, t - s.mark(1), forca=10)


def d_quimica(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.70, 0.85), (0.05, 0.18, 0.30), bokeh=AMARELO)
    anim.cilindro(ctx, 540, 820, 480, 380, (0.75, 0.85, 0.95), alpha=0.6)
    anim.bolhas(ctx, t, 330, 750, 860, 1180, n=20, r=8)
    mergulho = abs(math.sin(t * 2.0))
    pretzel(ctx, 540, 760 + 260 * mergulho, 0.7, cor=mix(MASSA, ASSADO, 0.15), sal=0)
    anim.texto_pop(ctx, t - 0.3, ["DRAIN", "CLEANER?"], 540, 470, size=86, cor=WHITE,
                   intervalo=0.12)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["FOOD", "GRADE"], 540, 600, size=86, cor=AMARELO, intervalo=0.14)


def d_forno(ctx, t, s):
    anim.fundo_vivo(ctx, t, (1.0, 0.55, 0.20), (0.35, 0.08, 0.05), bokeh=AMARELO)
    anim.bloco_3d(ctx, 120, 760, 840, 480, 40, (0.30, 0.30, 0.34))
    ctx.set_source_rgba(1.0, 0.65, 0.25, 0.4)
    ctx.rectangle(170, 810, 740, 380)
    ctx.fill()
    k = ease((t - 0.3) / 1.6)
    pretzel(ctx, 540, 1000, 0.75, cor=mix(MASSA, ASSADO, k), sal=k)
    anim.texto_pop(ctx, t - 0.3, ["BROWN", "+", "SHINY"], 540, 470, size=90, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SAFE", "TO EAT"], 540, 600, size=86, cor=AMARELO, intervalo=0.14)


def d_monge(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.55, 0.45, 0.35), (0.12, 0.08, 0.05), bokeh=AMARELO)
    ctx.save()   # monge com braços cruzados
    ctx.translate(540, 1000)
    ctx.set_source_rgb(0.40, 0.25, 0.15)
    ctx.new_path()
    ctx.move_to(-200, 260)
    ctx.line_to(-120, -120)
    ctx.line_to(120, -120)
    ctx.line_to(200, 260)
    ctx.close_path()
    ctx.fill()
    ctx.restore()
    anim.esfera(ctx, 540, 800, 90, (0.95, 0.80, 0.65))
    cruza = ease((t - 0.5) / 1.0)
    ctx.set_source_rgb(0.30, 0.18, 0.10)
    ctx.set_line_width(46)
    ctx.set_line_cap(1)
    for sgn in (-1, 1):
        ctx.move_to(540 + sgn * 170, 1010)
        ctx.line_to(540 - sgn * 120 * cruza, 1010 - 70 * cruza)
        ctx.stroke()
    anim.texto_pop(ctx, t - 0.3, ["ARMS", "IN", "PRAYER"], 540, 470, size=86, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["A REWARD"], 540, 600, size=96, cor=AMARELO)


def d_torce(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)
    f = ease((t - 0.4) / 1.4)
    pretzel(ctx, 540, 1000, 1.0, cor=MASSA, sal=0, forma=f)
    anim.texto_pop(ctx, t - 0.3, ["ROLLED", "+", "TWISTED"], 540, 470, size=86, cor=WHITE, intervalo=0.14)


SEGMENTS = [
    Seg(["Pretzels get a bath in lye,", "the same chemical in drain cleaner."], d_gancho, {"title": "MAKING PRETZELS"},
        tail=0.2),
    Seg(["It's a food-grade version,", "just a quick dip before baking."], d_quimica,
        {"big": "THE DIP", "color": WHITE}, tail=0.2),
    Seg(["In the oven it reacts away,", "and leaves that brown, shiny crust."], d_forno,
        {"big": "BAKE", "color": AMARELO}, tail=0.2),
    Seg(["The shape? Legend says monks made it", "look like arms crossed in prayer."], d_monge,
        {"big": "THE SHAPE", "color": WHITE}, tail=0.2),
    Seg(["Dough is rolled into a rope,", "twisted into the knot, and sprinkled with salt."], d_torce, {"big": "TWIST", "color": AMARELO},
        tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Do you like soft pretzels or crunchy pretzels?", "SOFT OR CRUNCHY?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
