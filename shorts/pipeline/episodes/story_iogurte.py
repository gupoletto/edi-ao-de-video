"""How is yogurt made? (2D, padrão caprichado, curto). Tue 08/12/2026. Search: median 192k.

Facts:
- yogurt is milk fermented by two bacteria, Lactobacillus bulgaricus and Streptococcus thermophilus; they eat
  lactose and make lactic acid, which makes milk proteins thicken and gives the tang;
- live-culture yogurt has on the order of 100 million bacteria per gram, so a spoonful has over a billion
  (said "billions" for a cup / "over a billion" per spoon);
- process: milk heated (~85 C) to change proteins, cooled to ~43 C, cultures added, kept warm 4-7 hours;
- Greek yogurt is strained to remove whey: it takes about three to four times as much milk.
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
IOG = (0.99, 0.98, 0.95)
LEITE = (0.97, 0.97, 0.95)
SORO = (0.88, 0.92, 0.75)
BACT_A = (0.45, 0.85, 0.55)
BACT_B = (1.0, 0.55, 0.70)
MORANGO = (0.95, 0.30, 0.40)
FUNDO = ((0.55, 0.75, 0.95), (0.15, 0.30, 0.55))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def copo(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 190, 360)
    ctx.new_path()
    ctx.move_to(-160, -150)
    ctx.line_to(160, -150)
    ctx.line_to(130, 180)
    ctx.line_to(-130, 180)
    ctx.close_path()
    ctx.set_source_rgb(1, 1, 1)
    ctx.fill()
    ctx.set_source_rgb(*MORANGO)
    ctx.rectangle(-150, 0, 300, 70)
    ctx.fill()
    ctx.save()
    ctx.translate(0, -150)
    ctx.scale(160, 30)
    ctx.new_path()
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*IOG)
    ctx.fill()
    ctx.restore()


def bacteria(ctx, x, y, cor, ang, r=18, bastao=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    if bastao:   # bastão (lactobacilo)
        ctx.scale(2.4, 1)
    anim.esfera(ctx, 0, 0, r, cor)
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    copo(ctx, 540, 960 + 250 * (1 - entra), 1.1)
    if t > m1:
        tc = t - m1
        for i in range(24):   # bactérias saindo da colher
            a = i * 0.9 + t
            d = 120 + 200 * ease(tc / 0.6) * ((i % 4) + 1) / 4
            bacteria(ctx, 540 + d * math.cos(a), 800 + d * 0.6 * math.sin(a), BACT_A if i % 2 else BACT_B, a,
                     bastao=i % 2 == 0)
        anim.contador(ctx, tc, 540, 590, 1000000000, dur=0.9, fmt="{:,.0f}", size=74, cor=(1, 0.9, 0.3))
    anim.texto_pop(ctx, t - 0.3, ["ONE", "SPOON", "HOLDS..."], 540, 470, size=70, cor=WHITE, intervalo=0.14)


def d_aquece(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.20, 0.10), (0.12, 0.05, 0.02), bokeh=(1, 0.6, 0.3))
    anim.sombra_chao(ctx, 540, 1180, 600)
    anim.cilindro(ctx, 540, 780, 460, 360, (0.70, 0.72, 0.78))
    ctx.save()
    ctx.new_path()
    ctx.rectangle(320, 800, 440, 320)
    ctx.clip()
    ctx.set_source_rgb(*LEITE)
    ctx.paint()
    anim.bolhas(ctx, t, 330, 750, 810, 1110, n=20, r=8, alpha=0.5)
    ctx.restore()
    anim.contador(ctx, t - 0.3, 540, 520, 85, dur=0.8, fmt="{:.0f}", sufixo=" °C", size=100, cor=(1, 0.6, 0.25))
    if len(s.items) > 1:
        anim.contador(ctx, t - s.mark(1), 540, 650, 43, ini=85, dur=0.8, fmt="{:.0f}", sufixo=" °C", size=80,
                      cor=(0.7, 0.9, 1), som=None)


def d_cultura(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    ctx.new_path()   # gota de leite gigante como "microscópio"
    ctx.arc(540, 900, 300, 0, 2 * math.pi)
    ctx.set_source_rgb(*LEITE)
    ctx.fill()
    n = int(min(1.0, t / 2.5) * 40)
    for i in range(n):   # bactérias se multiplicando
        a = i * 2.4 + t * 0.4
        d = 260 * math.sqrt(((i * 37) % 100) / 100)
        bacteria(ctx, 540 + d * math.cos(a), 900 + d * math.sin(a), BACT_A if i % 2 else BACT_B, a, r=14,
                 bastao=i % 2 == 0)
    anim.texto_pop(ctx, t - 0.3, ["GOOD", "BACTERIA"], 540, 470, size=90, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SUGAR", "TO", "ACID"], 540, 565, size=58, cor=(1, 0.9, 0.3))


def d_engrossa(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    k = ease((t - 0.3) / 2.0)
    anim.contador(ctx, t - 0.3, 540, 500, 6, dur=0.8, fmt="{:.0f}", sufixo=" HOURS WARM", size=88, cor=WHITE,
                  som=None)
    ctx.save()   # colher em pé: só fica de pé quando engrossa
    ctx.translate(540, 900)
    ctx.rotate(1.2 * (1 - k))
    ctx.set_source_rgb(0.80, 0.82, 0.86)
    ctx.rectangle(-14, -260, 28, 260)
    ctx.fill()
    ctx.restore()
    ctx.save()
    ctx.translate(540, 980)
    ctx.scale(260, 60)
    ctx.new_path()
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*tuple(a + (b - a) * k for a, b in zip(LEITE, IOG)))
    ctx.fill()
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["THICK", "&", "TANGY"], 540, 630, size=80, cor=(1, 0.9, 0.3))


def d_grego(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    for i in range(4):   # quatro copos de leite viram um de grego
        k = ease((t - 0.5) / 1.5)
        x = 300 + i * 160 * (1 - k) + 240 * k * (1 if i else 0) * 0
        ctx.set_source_rgba(*LEITE, 1 - k * (0.9 if i else 0))
        ctx.rectangle(240 + i * 160 + (540 - 240 - i * 160 - 50) * k, 880, 100, 200)
        ctx.fill()
    for i in range(12):   # soro pingando
        f = (t * 1.2 + i / 12) % 1.0
        anim.esfera(ctx, 520 + (i % 3) * 20, 1120 + f * 120, 8, SORO)
    anim.texto_pop(ctx, t - 0.3, ["GREEK", "=", "STRAINED"], 540, 480, size=86, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["3x", "THE", "MILK"], 540, 610, size=80, cor=(1, 0.9, 0.3))


SEGMENTS = [
    Seg(["One spoonful of yogurt holds", "over a billion living bacteria."], d_gancho,
        {"title": "HOW IS YOGURT MADE?"}, tail=0.2),
    Seg(["Milk is heated up,", "then cooled to just warm, about like a hot bath."], d_aquece, {"big": "HEAT", "color": (1, 0.6, 0.25)},
        tail=0.2),
    Seg(["Two kinds of good bacteria go in.", "They eat the milk sugar and make acid."], d_cultura,
        {"big": "CULTURE", "color": BACT_A}, tail=0.2),
    Seg(["After about six warm hours,", "the acid makes the milk thick and tangy."], d_engrossa,
        {"big": "WAIT", "color": WHITE}, tail=0.2),
    Seg(["Greek yogurt is strained to drain the liquid.", "It takes about three times the milk."], d_grego,
        {"big": "GREEK", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Plain or with fruit?", "PLAIN OR FRUIT?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
