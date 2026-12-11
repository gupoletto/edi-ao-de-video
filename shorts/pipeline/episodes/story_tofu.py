"""How is tofu made? (2D, padrão caprichado, curto). Fri 11/12/2026. Search: median 192k.

Facts:
- tofu is made the way cheese is: soy milk is curdled with a coagulant, and the curds are pressed into blocks;
- coagulants: nigari (mostly magnesium chloride, from seawater) or gypsum (calcium sulfate);
- process: soybeans soaked overnight, ground with water, boiled, strained into soy milk (the leftover pulp is okara),
  coagulant added, curds ladled into cloth-lined molds and pressed;
- tradition credits its invention in China about 2,000 years ago (Han dynasty, to Liu An); said as "the legend says".
Tone: calm -> lofi.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import core  # noqa: E402
import personagem as pq  # noqa: E402
from core import W, WHITE, Seg, render, text_center  # noqa: E402

core.MUSICA = "calmo"
TOFU = (0.98, 0.96, 0.88)
SOJA = (0.95, 0.85, 0.50)
LEITE = (0.97, 0.95, 0.88)
MADEIRA = (0.65, 0.45, 0.25)
AGUA = (0.55, 0.75, 0.95)
FUNDO = ((0.40, 0.65, 0.55), (0.10, 0.22, 0.18))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def bloco(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 120, 440)
    anim.bloco_3d(ctx, -200, -60, 400, 180, 70, TOFU)
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    bloco(ctx, 540, 960 + 250 * (1 - entra), 1.1)
    anim.texto_pop(ctx, t - 0.3, ["MADE", "LIKE..."], 540, 470, size=96, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["CHEESE"], 540, 600, size=120, cor=(1, 0.9, 0.4))


def d_molho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    ctx.set_source_rgba(*AGUA, 0.5)   # bacia de água
    ctx.rectangle(260, 820, 560, 300)
    ctx.fill()
    cresce = 1 + 0.6 * ease((t - 0.3) / 2.0)
    for i in range(18):   # grãos inchando
        anim.esfera(ctx, 310 + (i % 6) * 90, 880 + (i // 6) * 80, 20 * cresce, SOJA)
    anim.texto_pop(ctx, t - 0.3, ["SOAKED", "OVERNIGHT"], 540, 480, size=88, cor=WHITE)


def d_moi(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    anim.sombra_chao(ctx, 540, 1180, 600)
    anim.cilindro(ctx, 540, 780, 440, 360, (0.70, 0.72, 0.78))
    ctx.save()
    ctx.new_path()
    ctx.rectangle(330, 800, 420, 320)
    ctx.clip()
    ctx.set_source_rgb(*LEITE)
    ctx.paint()
    anim.bolhas(ctx, t, 340, 740, 810, 1110, n=20, r=8, alpha=0.5)
    ctx.restore()
    for i in range(10):   # grãos caindo
        f = (t * 1.2 + i / 10) % 1.0
        anim.esfera(ctx, 420 + (i * 37) % 200, 600 + f * 200, 14, SOJA)
    anim.texto_pop(ctx, t - 0.3, ["SOY", "MILK"], 540, 480, size=100, cor=WHITE)


def d_coalha(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    ctx.new_path()
    ctx.save()
    ctx.translate(540, 920)
    ctx.scale(300, 180)
    ctx.arc(0, 0, 1, 0, math.pi)
    ctx.restore()
    ctx.set_source_rgb(0.85, 0.30, 0.25)
    ctx.fill()
    ctx.save()
    ctx.translate(540, 920)
    ctx.scale(290, 50)
    ctx.new_path()
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(0.92, 0.92, 0.80)
    ctx.fill()
    k = ease((t - 0.8) / 1.5)
    for i in range(int(16 * k)):   # coalhos se formando
        anim.esfera(ctx, 330 + (i * 53) % 420, 905 + (i * 11) % 30, 18 + 10 * k, TOFU)
    for i in range(6):   # nigari pingando
        f = (t * 1.5 + i / 6) % 1.0
        if t < 1.5:
            anim.esfera(ctx, 500 + i * 15, 640 + f * 240, 9, (0.85, 0.92, 1.0))
    anim.texto_pop(ctx, t - 0.3, ["+", "SEAWATER", "SALT"], 540, 480, size=84, cor=WHITE, intervalo=0.12)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["CURDS!"], 540, 600, size=96, cor=(1, 0.9, 0.4))


def d_prensa(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    desce = ease((t - 0.4) / 1.2)
    anim.tremor(ctx, t - 1.6, forca=6, dur=0.25)
    anim.bloco_3d(ctx, 300, 900, 480, 220, 60, MADEIRA)   # forma
    ctx.set_source_rgb(*TOFU)
    ctx.rectangle(320, 920 + 80 * desce, 440, 180 - 80 * desce)
    ctx.fill()
    anim.bloco_3d(ctx, 310, 640 + 260 * desce, 460, 60, 40, MADEIRA)   # tampa prensando
    for i in range(8):   # água escorrendo
        if desce > 0.5:
            f = (t * 1.3 + i / 8) % 1.0
            anim.esfera(ctx, 300 + (i % 2) * 480, 1120 + f * 120, 8, AGUA)
    anim.texto_pop(ctx, t - 0.3, ["PRESSED", "INTO", "BLOCKS"], 540, 480, size=86, cor=WHITE)


SEGMENTS = [
    Seg(["Believe it or not, tofu is made", "almost exactly like cheese."], d_gancho, {"title": "HOW IS TOFU MADE?"}, tail=0.2),
    Seg(["Dried soybeans soak overnight", "until they double in size."], d_molho,
        {"big": "SOAK", "color": SOJA}, tail=0.2),
    Seg(["They're ground with water, boiled,", "and strained into soy milk."], d_moi,
        {"big": "GRIND", "color": WHITE}, tail=0.2),
    Seg(["Then a pinch of salt from seawater makes it curdle.", "Just like milk turning into cheese."], d_coalha,
        {"big": "CURDLE", "color": (1, 0.9, 0.4)}, tail=0.2),
    Seg(["The curds are pressed into blocks.", "Legend says China invented it two thousand years ago."],
        d_prensa, {"big": "PRESS", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Tofu: yes or no?", "YES OR NO?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
