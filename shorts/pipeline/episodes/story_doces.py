"""How is candy made? (2D, padrão caprichado, curto). Sat 12/12/2026. Search: median 4.19M.

Facts (sugar stages, candy thermometer):
- most candy is sugar + water boiled to a target temperature; the hotter it goes, the less water is left and the
  harder the candy;
- soft ball ~112-116 C: fudge; firm ball ~118-120 C: caramels; hard ball ~121-130 C: nougat / gummies-like chews;
  soft crack ~132-143 C: taffy / butterscotch; hard crack ~146-154 C: lollipops and hard candy;
- above ~160 C the sugar caramelizes (turns brown and changes flavor);
- a few degrees decide everything, so candy makers use thermometers.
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
CALDA = (1.0, 0.85, 0.45)
FUDGE = (0.45, 0.25, 0.12)
CARAMELO = (0.80, 0.50, 0.15)
PIRULITO = (0.95, 0.25, 0.45)
METAL = (0.70, 0.72, 0.78)
FUNDO = ((0.55, 0.25, 0.65), (0.15, 0.05, 0.25))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def termometro(ctx, x, y, temp, tmin=100, tmax=160):
    ctx.set_source_rgb(0.95, 0.95, 0.95)
    ctx.rectangle(x - 22, y - 380, 44, 400)
    ctx.fill()
    ctx.new_path()
    ctx.arc(x, y + 30, 40, 0, 2 * math.pi)
    ctx.set_source_rgb(0.90, 0.15, 0.15)
    ctx.fill()
    h = 380 * (temp - tmin) / (tmax - tmin)
    ctx.rectangle(x - 12, y - h, 24, h + 10)
    ctx.fill()


def fudge(ctx, x, y, s=1.0):
    anim.bloco_3d(ctx, x - 70 * s, y - 40 * s, 140 * s, 80 * s, 30 * s, FUDGE)


def caramelo(ctx, x, y, s=1.0):
    anim.bloco_3d(ctx, x - 55 * s, y - 40 * s, 110 * s, 80 * s, 25 * s, CARAMELO)


def pirulito(ctx, x, y, s=1.0):
    ctx.set_source_rgb(0.97, 0.96, 0.92)
    ctx.rectangle(x - 6 * s, y + 50 * s, 12 * s, 140 * s)
    ctx.fill()
    ctx.new_path()
    ctx.arc(x, y, 70 * s, 0, 2 * math.pi)
    ctx.set_source_rgb(*PIRULITO)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.5)
    ctx.set_line_width(8 * s)
    ctx.new_path()
    for i in range(60):
        a = i / 60 * 4 * math.pi
        r = 60 * s * i / 60
        ctx.line_to(x + r * math.cos(a), y + r * math.sin(a))
    ctx.stroke()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    for i, (f, x) in enumerate(((fudge, 260), (caramelo, 540), (pirulito, 820))):
        k = ease((t - i * 0.2) / 0.5)
        f(ctx, x, 980 + 250 * (1 - k), 1.2)
    anim.texto_pop(ctx, t - 0.3, ["SAME", "SUGAR..."], 540, 470, size=96, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["JUST", "HOTTER"], 540, 600, size=100, cor=(1, 0.8, 0.3))


def d_ferve(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.20, 0.08), (0.12, 0.05, 0.02), bokeh=(1, 0.6, 0.3))
    anim.sombra_chao(ctx, 480, 1180, 560)
    anim.cilindro(ctx, 480, 800, 420, 340, METAL)
    ctx.save()
    ctx.new_path()
    ctx.rectangle(280, 820, 400, 300)
    ctx.clip()
    ctx.set_source_rgb(*CALDA)
    ctx.paint()
    anim.bolhas(ctx, t, 290, 670, 830, 1110, n=30, r=10, alpha=0.6)
    ctx.restore()
    termometro(ctx, 860, 1100, 100 + 15 * ease(t / 2.5))
    anim.texto_pop(ctx, t - 0.3, ["SUGAR", "+", "WATER"], 540, 480, size=96, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["WATER", "BOILS", "OFF"], 540, 610, size=76, cor=(0.7, 0.9, 1))


def d_etapa(ctx, t, s, temp, desenho, nome, cor):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 1))
    termometro(ctx, 860, 1100, 100 + (temp - 100) * ease(t / 0.8))
    k = max(anim.mola(t - 0.5, 0.6), 0.001)
    desenho(ctx, 450, 950, 1.8 * k)
    anim.contador(ctx, t - 0.2, 540, 480, temp, ini=100, dur=0.8, fmt="{:.0f}", sufixo=" °C", size=110,
                  cor=(1, 0.6, 0.25), som=None)
    anim.texto_pop(ctx, t - 0.9, [nome], 540, 600, size=96, cor=cor)


def d_fudge(ctx, t, s):
    d_etapa(ctx, t, s, 115, fudge, "FUDGE", (1, 0.85, 0.6))


def d_caramelo(ctx, t, s):
    d_etapa(ctx, t, s, 120, caramelo, "CARAMEL", (1, 0.8, 0.4))


def d_pirulito(ctx, t, s):
    d_etapa(ctx, t, s, 150, pirulito, "LOLLIPOP", (1, 0.6, 0.75))


def d_queima(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.35, 0.18, 0.08), (0.10, 0.04, 0.02), bokeh=(1, 0.6, 0.3))
    k = ease(t / 2.0)
    ctx.new_path()
    ctx.save()
    ctx.translate(540, 950)
    ctx.scale(300, 120)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*tuple(a + (b - a) * k for a, b in zip(CALDA, (0.45, 0.22, 0.05))))
    ctx.fill()
    anim.fumaca(ctx, t, 540, 860, cor=(1, 1, 1), alpha=0.2)
    termometro(ctx, 900, 1150, 100 + 65 * k, tmax=170)
    anim.texto_pop(ctx, t - 0.3, ["TOO", "HOT?"], 540, 480, size=100, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["CARAMELIZED"], 540, 610, size=84, cor=CARAMELO)


SEGMENTS = [
    Seg(["Fudge, caramel and lollipops are the same sugar,", "just boiled hotter."], d_gancho,
        {"title": "HOW IS CANDY MADE?"}, tail=0.2),
    Seg(["Sugar and water boil together,", "and the water slowly cooks off."], d_ferve,
        {"big": "BOIL", "color": (1, 0.6, 0.25)}, tail=0.2),
    Seg(["Stop at one hundred fifteen degrees, you get soft fudge."], d_fudge,
        {"big": "SOFT", "color": WHITE}, tail=0.1),
    Seg(["At a hundred twenty degrees, chewy caramel."], d_caramelo, {"big": "CHEWY", "color": WHITE}, tail=0.1),
    Seg(["At a hundred fifty degrees, rock hard lollipops."], d_pirulito, {"big": "HARD", "color": WHITE}, tail=0.1),
    Seg(["Go even hotter, and the sugar turns brown.", "It caramelizes."], d_queima,
        {"big": "BROWN", "color": CARAMELO}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Soft candy or hard candy?", "SOFT OR HARD?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
