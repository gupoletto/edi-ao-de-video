"""How are Oreos made? (2D, padrão caprichado, curto). Mon 07/12/2026. Search: median 238k.

Facts:
- the filling is officially "creme", and contains no dairy cream: mostly sugar and vegetable oil (US recipe);
- first sold in 1912, in New York (Nabisco's Chelsea bakery);
- wafers: chocolate dough is pressed into the cookie shape (with the stamped design) by a rotary moulder, baked,
  cooled; a machine squirts a dot of creme on one wafer and caps it with another;
- tens of billions are made each year (often cited ~40 billion); said "billions every year".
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
BISC = (0.16, 0.12, 0.12)
CREME = (0.98, 0.97, 0.93)
LEITE = (0.97, 0.97, 0.95)
METAL = (0.70, 0.72, 0.78)
FUNDO = ((0.25, 0.45, 0.85), (0.05, 0.10, 0.30))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def wafer(ctx, x, y, r, s_y=0.38):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, s_y)
    ctx.new_path()
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.set_source_rgb(*BISC)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.12)   # desenho em relevo
    ctx.set_line_width(r * 0.04)
    for k in range(12):
        a = k * math.pi / 6
        ctx.new_path()
        ctx.arc(r * 0.62 * math.cos(a), r * 0.62 * math.sin(a), r * 0.14, 0, 2 * math.pi)
        ctx.stroke()
    ctx.new_path()
    ctx.arc(0, 0, r * 0.35, 0, 2 * math.pi)
    ctx.stroke()
    ctx.restore()


def biscoito(ctx, x, y, r=200, abre=0.0):
    """Sanduíche de lado: wafer de baixo, creme, wafer de cima (abre > 0 levanta a tampa)."""
    anim.sombra_chao(ctx, x, y + r * 0.35, r * 2.2)
    ctx.set_source_rgb(*BISC)
    ctx.rectangle(x - r, y + r * 0.05, 2 * r, r * 0.18)
    ctx.fill()
    wafer(ctx, x, y + r * 0.23, r)
    ctx.set_source_rgb(*CREME)
    ctx.rectangle(x - r * 0.94, y - r * 0.1, 1.88 * r, r * 0.16)
    ctx.fill()
    ctx.save()
    ctx.translate(0, -abre * r * 1.2)
    ctx.set_source_rgb(*BISC)
    ctx.rectangle(x - r, y - r * 0.3, 2 * r, r * 0.18)
    ctx.fill()
    wafer(ctx, x, y - r * 0.3, r)
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    biscoito(ctx, 540, 950 + 250 * (1 - entra), 200, abre=0.6 * ease((t - 0.8) / 0.5))
    anim.texto_pop(ctx, t - 0.3, ["THE", "CREAM", "HAS..."], 540, 480, size=92, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["NO", "CREAM"], 540, 610, size=110, cor=(1, 0.9, 0.3))


def d_receita(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    anim.sombra_chao(ctx, 540, 1180, 600)
    anim.cilindro(ctx, 540, 780, 440, 360, METAL)
    ctx.save()
    ctx.new_path()
    ctx.rectangle(330, 800, 420, 320)
    ctx.clip()
    ctx.set_source_rgb(*CREME)
    ctx.paint()
    ctx.restore()
    for i in range(24):   # açúcar caindo e gotas de óleo
        f = (t * 1.2 + i / 24) % 1.0
        ctx.new_path()
        ctx.arc(400 + (i * 47) % 280, 600 + f * 200, 6 if i % 3 else 10, 0, 2 * math.pi)
        ctx.set_source_rgba(*((1, 1, 1) if i % 3 else (1, 0.85, 0.3)), 0.95)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["SUGAR", "+", "OIL"], 540, 520, size=100, cor=WHITE)


def d_molde(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    giro = t * 2.5   # rolo de molde girando e carimbando a massa
    anim.esfera(ctx, 540, 760, 160, METAL)
    for k in range(8):
        a = giro + k * math.pi / 4
        ctx.new_path()
        ctx.arc(540 + 120 * math.cos(a), 760 + 120 * math.sin(a), 26, 0, 2 * math.pi)
        ctx.set_source_rgb(0.45, 0.47, 0.52)
        ctx.fill()
    ctx.set_source_rgb(0.25, 0.27, 0.30)
    ctx.rectangle(0, 1030, W, 20)
    ctx.fill()
    for i in range(7):
        x = -100 + ((t * 260 + i * 180) % 1300)
        wafer(ctx, x, 1000, 70, 0.4)
    anim.texto_pop(ctx, t - 0.3, ["PRESSED", "&", "BAKED"], 540, 520, size=92, cor=WHITE)


def d_monta(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    ciclo = (t * 0.9) % 1.0   # bico solta o creme, a tampa desce
    ctx.set_source_rgb(*METAL)
    ctx.rectangle(500, 560, 80, 160)
    ctx.fill()
    wafer(ctx, 540, 1000, 180)
    if ciclo > 0.2:
        r = 140 * ease((ciclo - 0.2) / 0.3)
        ctx.save()
        ctx.translate(540, 985)
        ctx.scale(1, 0.38)
        ctx.new_path()
        ctx.arc(0, 0, max(r, 0.01), 0, 2 * math.pi)
        ctx.set_source_rgb(*CREME)
        ctx.fill()
        ctx.restore()
    if ciclo > 0.6:
        y = 700 + 260 * ease((ciclo - 0.6) / 0.3)
        wafer(ctx, 540, y, 180)
        if ciclo > 0.88:
            core.evento_som("pop", 0)
    anim.texto_pop(ctx, t - 0.3, ["SQUIRT", "&", "STACK"], 540, 480, size=92, cor=WHITE)


def d_ano(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    anim.contador(ctx, t - 0.3, 540, 500, 1912, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    for i in range(int(min(t, 2.5) * 6)):   # pilha crescendo
        biscoito(ctx, 540 + 14 * math.sin(i), 1100 - i * 32, 120)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["BILLIONS", "A", "YEAR"], 540, 620, size=76, cor=(1, 0.9, 0.3))


SEGMENTS = [
    Seg(["The cream in an Oreo", "has no cream in it."], d_gancho, {"title": "HOW ARE OREOS MADE?"}, tail=0.2),
    Seg(["It's officially called creme,", "and it's mostly sugar and vegetable oil."], d_receita,
        {"big": "CREME", "color": CREME}, tail=0.2),
    Seg(["The chocolate dough is pressed into that famous design,", "then baked in a long oven."], d_molde,
        {"big": "PRESS", "color": WHITE}, tail=0.2),
    Seg(["A machine squirts a dot of creme in the middle,", "and drops the top cookie on."], d_monta,
        {"big": "STACK", "color": CREME}, tail=0.2),
    Seg(["They've been doing it since nineteen twelve.", "Now they make billions every single year."], d_ano,
        {"big": "SINCE", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Twist it, dunk it, or just bite?", "TWIST OR DUNK?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
