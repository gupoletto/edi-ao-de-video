"""How is bubble tea made? (2D, padrão caprichado, curto). Thu 03/12/2026. Search: "how bubble tea is made" median 154k.

Facts:
- bubble tea (boba / pearl milk tea) was created in Taiwan in the 1980s (Taichung's Chun Shui Tang and Tainan's
  Hanlin both claim it);
- the "pearls" are tapioca, made from cassava root starch: starch + hot water (often brown sugar) kneaded into a
  dough, rolled into small balls; they are white/clear-ish and the dark color comes from brown sugar / caramel;
- pearls are boiled (around 20-30 min) until chewy and translucent, then soaked in brown sugar syrup;
- assembled: pearls in the cup, ice, black tea + milk, shaken; drunk through an extra-wide straw;
- the straw is wide (about 12 mm) so the pearls fit through.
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
CHA = (0.85, 0.65, 0.45)
PEROLA = (0.22, 0.12, 0.08)
MANDIOCA = (0.80, 0.60, 0.40)
CANUDO = (0.30, 0.80, 0.95)
ROSA = (1.0, 0.55, 0.70)
FUNDO = ((0.95, 0.60, 0.70), (0.45, 0.15, 0.30))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def copo(ctx, x, y, s=1.0, nivel=1.0, perolas=24, t=0.0, canudo=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 250, 320)
    ctx.new_path()   # copo trapézio
    ctx.move_to(-150, -230)
    ctx.line_to(150, -230)
    ctx.line_to(115, 240)
    ctx.line_to(-115, 240)
    ctx.close_path()
    ctx.set_source_rgba(1, 1, 1, 0.25)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    topo = 240 - 450 * nivel
    ctx.set_source_rgb(*CHA)
    ctx.rectangle(-160, topo, 320, 500)
    ctx.fill()
    for i in range(perolas):   # pérolas no fundo
        px = -95 + (i % 7) * 32 + (16 if (i // 7) % 2 else 0)
        py = 215 - (i // 7) * 30 + 3 * math.sin(t * 3 + i)
        anim.esfera(ctx, px, py, 16, PEROLA)
    ctx.restore()
    ctx.set_source_rgba(1, 1, 1, 0.6)
    ctx.set_line_width(5)
    ctx.new_path()
    ctx.move_to(-150, -230)
    ctx.line_to(150, -230)
    ctx.line_to(115, 240)
    ctx.line_to(-115, 240)
    ctx.close_path()
    ctx.stroke()
    if canudo:
        ctx.set_source_rgb(*CANUDO)
        ctx.save()
        ctx.rotate(0.15)
        ctx.rectangle(-17, -380, 34, 560)
        ctx.fill()
        ctx.restore()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    copo(ctx, 540, 960 + 250 * (1 - entra), 1.0, t=t)
    anim.texto_pop(ctx, t - 0.3, ["THE", "BUBBLES", "ARE..."], 540, 480, size=92, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["A", "ROOT"], 540, 600, size=100, cor=(1, 0.9, 0.3))
        anim.anel_destaque(ctx, t - m1, 540, 1150, 90, cor=(1, 0.9, 0.3))


def d_raiz(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.30, 0.18), (0.12, 0.07, 0.04), bokeh=(1, 0.9, 0.7))
    k = ease((t - 0.3) / 0.8)
    ctx.save()   # mandioca: raiz comprida
    ctx.translate(540, 880)
    ctx.rotate(-0.3)
    ctx.scale(k + 0.001, 1)
    ctx.new_path()
    ctx.save()
    ctx.scale(3.2, 1)
    ctx.arc(0, 0, 75, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*MANDIOCA)
    ctx.fill()
    ctx.restore()
    if t > 1.4:   # nuvem de amido branco
        for i in range(30):
            f = ((t - 1.4) * 0.8 + i * 0.033) % 1.0
            ctx.new_path()
            ctx.arc(380 + (i * 47) % 320, 1000 + f * 140, 7, 0, 2 * math.pi)
            ctx.set_source_rgba(1, 1, 1, 0.9 * (1 - f))
            ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["CASSAVA", "ROOT"], 540, 520, size=96, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["=", "TAPIOCA"], 540, 650, size=80, cor=(1, 0.9, 0.3))


def d_bolinhas(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    n = min(15, int((t - 0.3) * 6)) if t > 0.3 else 0
    for i in range(n):   # bolinhas sendo enroladas, pop pop pop
        x = 300 + (i % 5) * 120
        y = 820 + (i // 5) * 120
        r = 40 * max(ease((t - 0.3 - i / 6) / 0.2), 0.001)
        anim.esfera(ctx, x, y, r, PEROLA)
        core.evento_som("pop", t - 0.3 - i / 6)
    anim.texto_pop(ctx, t - 0.3, ["ROLLED", "INTO", "PEARLS"], 540, 520, size=88, cor=WHITE)


def d_ferve(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.35, 0.18, 0.10), (0.10, 0.05, 0.02), bokeh=(1, 0.6, 0.3))
    anim.sombra_chao(ctx, 540, 1180, 600)
    anim.cilindro(ctx, 540, 780, 460, 360, (0.65, 0.67, 0.72))
    ctx.save()
    ctx.new_path()
    ctx.rectangle(320, 800, 440, 320)
    ctx.clip()
    ctx.set_source_rgb(0.55, 0.32, 0.12)   # calda de açúcar mascavo
    ctx.paint()
    for i in range(14):
        a = t * 2 + i
        anim.esfera(ctx, 400 + (i * 61) % 300 + 15 * math.sin(a), 880 + (i * 43) % 200 + 10 * math.cos(a), 26, PEROLA)
    anim.bolhas(ctx, t, 330, 750, 810, 1110, n=25, r=8, alpha=0.6)
    ctx.restore()
    anim.contador(ctx, t - 0.3, 540, 540, 30, dur=1.0, fmt="{:.0f}", sufixo=" MINUTES", size=90, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["+", "BROWN", "SUGAR"], 540, 660, size=72, cor=(1, 0.75, 0.4))


def d_monta(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    nivel = ease((t - 0.5) / 1.5)
    copo(ctx, 540, 900, 0.95, nivel=max(nivel, 0.12), t=t, canudo=t > 2.2)
    if t > 2.2:
        core.evento_som("pop", t - 2.2)
        anim.seta(ctx, t - 2.4, 760, 580, ang=math.pi, cor=(1, 0.9, 0.3))
    anim.texto_pop(ctx, t - 0.3, ["TEA", "+", "MILK"], 540, 460, size=96, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["EXTRA", "WIDE", "STRAW"], 540, 1250, size=66, cor=CANUDO)


SEGMENTS = [
    Seg(["The bubbles in bubble tea", "are made from a root."], d_gancho, {"title": "HOW IS BUBBLE TEA MADE?"}, tail=0.2),
    Seg(["Cassava root is turned into a fine white starch.", "That's tapioca."], d_raiz,
        {"big": "ROOT", "color": MANDIOCA}, tail=0.2),
    Seg(["The starch is kneaded with hot water and rolled into tiny balls."], d_bolinhas,
        {"big": "ROLL", "color": (1, 0.9, 0.3)}, tail=0.2),
    Seg(["They boil for about thirty minutes,", "then soak in brown sugar syrup. That's the dark color."], d_ferve,
        {"big": "BOIL", "color": (1, 0.6, 0.25)}, tail=0.2),
    Seg(["Then add tea, milk and ice.", "The straw is extra wide so the pearls fit."], d_monta,
        {"big": "SHAKE", "color": CANUDO}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Have you ever tried bubble tea?", "TRIED IT?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
