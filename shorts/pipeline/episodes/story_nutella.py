"""How is Nutella made? (2D, padrão caprichado, curto). Sun 06/12/2026. Search: median 575k.

Facts:
- the main ingredient by weight is sugar (first on the ingredient list), then palm oil; hazelnuts are about 13%;
- origin: after WWII cocoa was scarce in Italy; pastry maker Pietro Ferrero stretched chocolate with cheap local
  hazelnuts (1946, "Giandujot", a loaf you sliced); the spreadable version became Nutella in 1964;
- process: hazelnuts are roasted and ground into a paste, mixed with sugar, oil, cocoa and milk powder, and the mix is
  refined between rollers until the particles are tiny (smooth), then poured into jars;
- Ferrero buys roughly a quarter of the world's hazelnuts (commonly cited figure, said "about a quarter").
Tone: cozy -> lofi.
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
CREME = (0.42, 0.24, 0.13)
AVELA = (0.72, 0.48, 0.25)
ACUCAR = (0.98, 0.98, 0.98)
METAL = (0.70, 0.72, 0.78)
VERMELHO = (0.85, 0.15, 0.15)
FUNDO = ((0.55, 0.32, 0.18), (0.16, 0.08, 0.04))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def pote(ctx, x, y, s=1.0, nivel=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 230, 360)
    ctx.set_source_rgba(1, 1, 1, 0.35)
    ctx.rectangle(-150, -180, 300, 400)
    ctx.fill()
    ctx.set_source_rgb(*CREME)
    ctx.rectangle(-140, 210 - 380 * nivel, 280, 380 * nivel)
    ctx.fill()
    ctx.set_source_rgb(1, 1, 1)   # rótulo genérico (sem marca)
    ctx.rectangle(-150, -10, 300, 120)
    ctx.fill()
    ctx.set_source_rgb(*VERMELHO)
    ctx.rectangle(-150, 30, 300, 40)
    ctx.fill()
    ctx.set_source_rgb(1, 1, 1)
    ctx.rectangle(-160, -230, 320, 60)   # tampa
    ctx.fill()
    ctx.restore()


def avela(ctx, x, y, r=40, cor=AVELA):
    anim.esfera(ctx, x, y, r, cor)
    ctx.new_path()
    ctx.arc(x, y - r * 0.55, r * 0.5, math.pi, 2 * math.pi)
    ctx.set_source_rgba(0.45, 0.28, 0.12, 0.9)
    ctx.fill()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.7))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    pote(ctx, 540, 930 + 250 * (1 - entra), 1.0)
    anim.texto_pop(ctx, t - 0.3, ["#1", "INGREDIENT?"], 540, 480, size=92, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["SUGAR"], 540, 610, size=120, cor=ACUCAR)
        anim.estouro(ctx, t - m1, 540, 610, cor=(1, 1, 1), r0=60, r1=220)


def d_guerra(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.42, 0.35), (0.12, 0.11, 0.09), bokeh=(1, 1, 0.9))
    anim.contador(ctx, t - 0.3, 540, 520, 1946, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    k = ease((t - 1.0) / 0.8)
    anim.bloco_3d(ctx, 330, 860, 200, 160, 40, (0.30, 0.17, 0.08))   # pouco chocolate
    for i in range(int(12 * k)):   # muitas avelãs chegando
        avela(ctx, 640 + (i % 4) * 70, 1000 - (i // 4) * 70, 32)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["LOTS", "OF", "HAZELNUTS"], 540, 650, size=70, cor=AVELA)


def d_torra(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.22, 0.08), (0.12, 0.05, 0.02), bokeh=(1, 0.6, 0.3))
    anim.sombra_chao(ctx, 540, 1180, 640)
    anim.cilindro(ctx, 540, 760, 520, 360, METAL)   # tambor de torra
    k = ease(t / 2.2)
    for i in range(14):
        a = t * 3 + i * 0.45
        avela(ctx, 540 + 170 * math.cos(a) * ((i % 3) + 1) / 3, 930 + 90 * math.sin(a), 30,
              tuple(c * (1 - 0.35 * k) for c in AVELA))
    anim.brilho(ctx, 540, 930, 280, (1, 0.5, 0.15), 0.35)
    anim.texto_pop(ctx, t - 0.3, ["ROAST", "&", "GRIND"], 540, 520, size=96, cor=WHITE)


def d_rolos(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.7))
    for i in range(3):   # rolos refinando: a pasta passa e fica lisa
        y = 760 + i * 150
        anim.esfera(ctx, 380, y, 60, METAL)
        anim.esfera(ctx, 700, y, 60, METAL)
        ctx.set_source_rgb(*CREME)
        ctx.rectangle(440, y - 12 + 6 * (2 - i) * math.sin(t * 8 + i), 200, 24 - i * 6)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["SUGAR", "+", "OIL", "+", "COCOA"], 540, 520, size=74, cor=WHITE, intervalo=0.12)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SUPER", "SMOOTH"], 540, 1250, size=70, cor=AVELA)


def d_mundo(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.20, 0.45, 0.70), (0.05, 0.12, 0.25), bokeh=(1, 1, 1))
    anim.esfera(ctx, 540, 900, 230, (0.25, 0.55, 0.85))   # globo
    k = ease((t - 0.4) / 1.2)
    ctx.new_path()   # um quarto do globo cheio de avelã
    ctx.move_to(540, 900)
    ctx.arc(540, 900, 230, -math.pi / 2, -math.pi / 2 + math.pi / 2 * k)
    ctx.close_path()
    ctx.set_source_rgba(*AVELA, 0.95)
    ctx.fill()
    pote(ctx, 860, 1100, 0.35)
    anim.texto_pop(ctx, t - 0.3, ["1/4", "OF", "THE", "WORLD'S"], 540, 500, size=86, cor=WHITE, intervalo=0.14)
    anim.texto_pop(ctx, t - 1.2, ["HAZELNUTS"], 540, 610, size=90, cor=AVELA)


SEGMENTS = [
    Seg(["The number one ingredient in Nutella", "isn't hazelnut. It's sugar."], d_gancho,
        {"title": "HOW IS NUTELLA MADE?"}, tail=0.2),
    Seg(["After World War Two, chocolate was scarce in Italy.", "So a baker stretched it with hazelnuts."],
        d_guerra, {"big": "POSTWAR", "color": WHITE}, tail=0.2),
    Seg(["The hazelnuts are roasted and ground into a paste."], d_torra,
        {"big": "ROAST", "color": AVELA}, tail=0.2),
    Seg(["Sugar, oil, cocoa and milk go in,", "and rollers grind it super smooth.", "Then it's poured into jars."], d_rolos,
        {"big": "REFINE", "color": AVELA}, tail=0.2),
    Seg(["The company buys about a quarter of the world's hazelnuts."], d_mundo,
        {"big": "HUGE", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Spoon or bread?", "SPOON OR BREAD?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
