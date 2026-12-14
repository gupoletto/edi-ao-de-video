"""How is toilet paper made? (2D, padrão caprichado, curto). Mon 14/12/2026. Search: median 1.09M.

Facts:
- toilet paper is made from wood pulp (or recycled paper) mixed with lots of water: the slurry hitting the forming
  screen is over 99% water;
- a huge steam-heated drum (Yankee dryer) dries the thin sheet in a fraction of a second; a blade scrapes it off the
  drum ("creping"), which makes tiny wrinkles that give softness and stretch;
- it's wound into giant parent rolls weighing tons, then rewound onto cardboard tubes into long "logs" that a log saw
  slices into rolls, like slicing bread;
- commercially packaged toilet paper was introduced in the US by Joseph Gayetty in 1857.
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
PAPEL = (0.98, 0.98, 0.96)
TUBO = (0.75, 0.58, 0.40)
MADEIRA = (0.65, 0.48, 0.30)
METAL = (0.70, 0.72, 0.78)
AGUA = (0.60, 0.80, 0.95)
FUNDO = ((0.60, 0.80, 0.95), (0.20, 0.40, 0.65))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def rolo(ctx, x, y, r=110, larg=220):
    anim.sombra_chao(ctx, x, y + r + 10, larg * 1.3)
    ctx.set_source_rgb(*PAPEL)
    ctx.rectangle(x - larg / 2, y - r, larg, 2 * r)
    ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.06)
    for i in range(6):
        ctx.rectangle(x - larg / 2 + i * larg / 6, y - r, 2, 2 * r)
    ctx.fill()
    ctx.save()
    ctx.translate(x + larg / 2, y)
    ctx.scale(0.35, 1)
    ctx.new_path()
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.set_source_rgb(0.93, 0.93, 0.91)
    ctx.fill()
    ctx.new_path()
    ctx.arc(0, 0, r * 0.4, 0, 2 * math.pi)
    ctx.set_source_rgb(*TUBO)
    ctx.fill()
    ctx.new_path()
    ctx.arc(0, 0, r * 0.32, 0, 2 * math.pi)
    ctx.set_source_rgb(0.25, 0.18, 0.12)
    ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    if t < m1:
        rolo(ctx, 480, 950 + 250 * (1 - entra), 120, 240)
    else:
        k = ease((t - m1) / 0.6)   # tora longa sendo fatiada
        rolo(ctx, 540, 950, 90, 860)
        ctx.set_source_rgb(*METAL)
        for i in range(int(5 * k) + 1):
            ctx.rectangle(150 + i * 170, 840, 8, 220)
        ctx.fill()
        core.evento_som("whoosh", t - m1)
    anim.texto_pop(ctx, t - 0.3, ["SLICED", "LIKE..."], 540, 470, size=96, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["BREAD"], 540, 600, size=120, cor=(1, 0.9, 0.5))


def d_polpa(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    anim.sombra_chao(ctx, 540, 1180, 600)
    anim.cilindro(ctx, 540, 800, 460, 340, METAL)
    ctx.save()
    ctx.new_path()
    ctx.rectangle(320, 820, 440, 300)
    ctx.clip()
    ctx.set_source_rgb(0.90, 0.88, 0.82)
    ctx.paint()
    anim.bolhas(ctx, t, 330, 750, 830, 1110, n=20, r=8, alpha=0.5)
    ctx.restore()
    for i in range(6):   # lascas de madeira caindo
        f = (t * 1.0 + i / 6) % 1.0
        anim.bloco_3d(ctx, 420 + (i * 37) % 200, 600 + f * 200, 40, 20, 8, MADEIRA)
    anim.contador(ctx, t - 0.3, 540, 470, 99, dur=1.0, fmt="{:.0f}", sufixo="% WATER", size=100, cor=AGUA,
                  som=None)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["WOOD", "PULP"], 540, 600, size=84, cor=WHITE)


def d_secador(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.20, 0.08), (0.12, 0.05, 0.02), bokeh=(1, 0.6, 0.3))
    giro = t * 4
    ctx.new_path()
    ctx.arc(540, 920, 260, 0, 2 * math.pi)
    ctx.set_source_rgb(*METAL)
    ctx.fill()
    for k in range(8):
        a = giro + k * math.pi / 4
        ctx.set_source_rgb(0.55, 0.57, 0.62)
        ctx.set_line_width(8)
        ctx.move_to(540, 920)
        ctx.line_to(540 + 240 * math.cos(a), 920 + 240 * math.sin(a))
        ctx.stroke()
    anim.brilho(ctx, 540, 920, 300, (1, 0.5, 0.15), 0.4)
    ctx.set_source_rgb(*PAPEL)   # folha saindo enrugada
    for i in range(12):
        x = 800 + i * 25
        ctx.rectangle(x, 1170 + 8 * math.sin(i * 1.5 + t * 6), 25, 12)
    ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["GIANT", "HOT", "DRUM"], 540, 470, size=92, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SCRAPED", "=", "SOFT"], 540, 600, size=84, cor=(1, 0.9, 0.5))


def d_tora(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    k = ease((t - 0.3) / 2.0)
    rolo(ctx, 540, 940, 90, 860)
    lamina = 150 + 780 * k   # serra circular descendo várias vezes
    ctx.new_path()
    ctx.arc(lamina, 820 + 40 * math.sin(t * 10), 90, 0, 2 * math.pi)
    ctx.set_source_rgb(*METAL)
    ctx.fill()
    ctx.set_source_rgb(*METAL)
    for i in range(int(6 * k)):
        ctx.rectangle(160 + i * 140, 840, 6, 200)
    ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["LOG", "SAW"], 540, 470, size=110, cor=WHITE)


def d_1857(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.25, 0.20), (0.08, 0.06, 0.04), bokeh=(1, 0.9, 0.7))
    anim.contador(ctx, t - 0.3, 540, 470, 1857, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    anim.bloco_3d(ctx, 380, 860, 320, 220, 40, (0.95, 0.90, 0.80))   # pacote de folhas
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["FLAT", "SHEETS"], 540, 600, size=90, cor=(1, 0.9, 0.5))


SEGMENTS = [
    Seg(["Toilet paper rolls are sliced", "like a loaf of bread."], d_gancho,
        {"title": "HOW IS TOILET PAPER MADE?"}, tail=0.2),
    Seg(["It starts as wood pulp mixed with water,", "more than ninety nine percent water."], d_polpa,
        {"big": "PULP", "color": WHITE}, tail=0.2),
    Seg(["A giant hot drum dries the sheet in a split second.", "Scraping it off makes it soft."], d_secador,
        {"big": "DRY", "color": (1, 0.6, 0.25)}, tail=0.2),
    Seg(["It's wound onto long logs,", "and a saw slices them into rolls."], d_tora,
        {"big": "SLICE", "color": WHITE}, tail=0.2),
    Seg(["Store bought toilet paper showed up in eighteen fifty seven,", "as flat sheets in a pack."], d_1857,
        {"big": "SINCE", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Over or under?", "OVER OR UNDER?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
