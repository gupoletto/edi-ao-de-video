"""How is cheesecake made? (2D, padrão caprichado, curto, comida). Thu 17/12/2026. Search: median 118k.

Facts:
- cream cheese was invented in 1872 by William Lawrence in Chester, New York; the "Philadelphia" brand (1880) was
  named after the city only because Philadelphia was famous for fine dairy;
- cheesecake: crushed cookies + butter pressed into a pan; cream cheese beaten with sugar and eggs, poured on top;
- it bakes slowly, often in a water bath, so the top doesn't crack, then chills for hours.
Tone: sweet, upbeat -> divertido.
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
CREME = (0.98, 0.93, 0.78)
CROSTA = (0.72, 0.48, 0.25)
MORANGO = (0.90, 0.15, 0.25)
PRATA = (0.80, 0.82, 0.88)
AMARELO = (1.0, 0.82, 0.30)
FUNDO = ((0.95, 0.55, 0.60), (0.45, 0.12, 0.25))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def cheesecake(ctx, x, y, s=1.0, creme=1.0, morango=1.0, rachado=0.0):
    """Cheesecake inteiro: base de biscoito, creme e morangos em cima (y = topo)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 230, 460)
    anim.cilindro(ctx, 0, 170, 420, 50, CROSTA)
    if creme > 0:
        h = 170 * creme
        anim.cilindro(ctx, 0, 170 - h, 420, h, CREME)
    if rachado > 0:
        ctx.new_path()
        ctx.move_to(-120, 170 - 170 * creme + 5)
        for i in range(6):
            ctx.line_to(-120 + 48 * (i + 1) * rachado, 170 - 170 * creme + 5 + (14 if i % 2 else -6))
        ctx.set_source_rgb(0.55, 0.40, 0.25)
        ctx.set_line_width(6)
        ctx.stroke()
    for i in range(int(7 * morango)):
        a = i / 7 * 2 * math.pi
        anim.esfera(ctx, 140 * math.cos(a), 170 - 170 * creme + 30 * math.sin(a), 30, MORANGO)
    ctx.restore()


def bloco_queijo(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 60, 150, 360)
    anim.bloco_3d(ctx, -150, 0, 360, 140, 60, PRATA)
    ctx.set_source_rgb(0.20, 0.30, 0.65)
    ctx.rectangle(-110, 40, 280, 60)
    ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)
    entra = ease(t / 0.5)
    bloco_queijo(ctx, 480, 900 + 300 * (1 - entra), 1.2)
    anim.texto_pop(ctx, t - 0.3, ["NOT", "FROM"], 540, 470, size=96, cor=WHITE, intervalo=0.16)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["PHILLY!"], 540, 600, size=110, cor=AMARELO)
        anim.estouro(ctx, t - s.mark(1), 540, 1000, cor=AMARELO)


def d_nova_york(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.35, 0.45, 0.70), (0.08, 0.10, 0.25), bokeh=AMARELO)
    anim.contador(ctx, t - 0.3, 540, 470, 1872, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    for i in range(5):   # prédios
        h = 260 + (i * 97) % 220
        anim.bloco_3d(ctx, 170 + i * 150, 1090 - h, 120, h, 30, (0.30, 0.35, 0.55))
    bloco_queijo(ctx, 480, 1090, 0.7)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["FAMOUS", "DAIRY", "NAME"], 540, 600, size=76, cor=AMARELO,
                       intervalo=0.14)


def d_base(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)
    esm = ease((t - 0.3) / 1.2)
    for i in range(12):   # biscoitos virando farelo
        a = i * 2.4
        r = 34 * (1 - esm) + 10
        anim.esfera(ctx, 540 + 170 * math.cos(a) * (1 - 0.6 * esm), 820 + 90 * math.sin(a) + 250 * esm, r, CROSTA)
    if t > 1.2:
        anim.cilindro(ctx, 540, 1080, 420, 50 * ease((t - 1.2) / 0.5), CROSTA)
    anim.texto_pop(ctx, t - 0.3, ["CRUSHED", "COOKIES"], 540, 470, size=86, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["+", "BUTTER"], 540, 600, size=90, cor=AMARELO)


def d_creme(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)
    cheesecake(ctx, 540, 860, 1.0, creme=ease((t - 0.8) / 1.4), morango=0)
    if t < 2.2:   # creme caindo
        for i in range(8):
            f = (t * 1.6 + i / 8) % 1.0
            anim.esfera(ctx, 540 + 8 * math.sin(i), 700 + f * 180, 22, CREME)
    anim.texto_pop(ctx, t - 0.3, ["CREAM", "CHEESE"], 540, 470, size=90, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SUGAR", "+", "EGGS"], 540, 600, size=80, cor=AMARELO, intervalo=0.12)


def d_forno(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.95, 0.55, 0.25), (0.35, 0.10, 0.05), bokeh=AMARELO)
    anim.bloco_3d(ctx, 120, 760, 840, 520, 40, (0.30, 0.30, 0.34))   # forno
    ctx.set_source_rgba(1.0, 0.70, 0.30, 0.35)
    ctx.rectangle(170, 810, 740, 420)
    ctx.fill()
    ctx.set_source_rgba(0.55, 0.80, 1.0, 0.7)   # banho-maria
    ctx.rectangle(230, 1100, 620, 90)
    ctx.fill()
    anim.bolhas(ctx, t, 240, 840, 1110, 1190, n=16, r=7)
    cheesecake(ctx, 540, 940, 0.62, morango=0)
    anim.texto_pop(ctx, t - 0.3, ["WATER", "BATH"], 540, 470, size=96, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["NO", "CRACKS"], 540, 600, size=90, cor=AMARELO, intervalo=0.14)


def d_pronto(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)
    cheesecake(ctx, 540, 820, 1.15, morango=ease((t - 0.3) / 1.0))
    anim.texto_pop(ctx, t - 0.3, ["CHILL", "OVERNIGHT"], 540, 470, size=86, cor=WHITE, intervalo=0.14)


SEGMENTS = [
    Seg(["Philadelphia cream cheese", "was never from Philadelphia."], d_gancho, {"title": "MAKING CHEESECAKE"},
        tail=0.2),
    Seg(["It was made in New York,", "named after Philly, famous for its dairy."], d_nova_york,
        {"big": "NEW YORK", "color": WHITE}, tail=0.2),
    Seg(["To make cheesecake, cookies are crushed", "and pressed into a pan with butter."], d_base,
        {"big": "CRUST", "color": AMARELO}, tail=0.2),
    Seg(["Cream cheese is whipped smooth", "with sugar and eggs, and poured on top."], d_creme,
        {"big": "FILLING", "color": WHITE}, tail=0.2),
    Seg(["It bakes slowly in a water bath,", "so the top doesn't crack."], d_forno,
        {"big": "SLOW BAKE", "color": AMARELO}, tail=0.2),
    Seg(["Then it chills for hours before the first slice."], d_pronto, {"big": "COLD", "color": WHITE},
        tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Plain cheesecake or with strawberries on top?", "TOPPING?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
