"""How is wrapping paper made? (2D, padrão caprichado, curto, Natal). Wed 16/12/2026. Search: median 717k.

Facts:
- modern gift wrap took off in 1917 in Kansas City, when the Hall brothers' store (later Hallmark) ran out of
  tissue paper during the Christmas rush and sold fancy French envelope-lining paper instead; it sold out, and they
  started making it (said as "the story goes");
- production: giant rolls of paper run through high-speed rotary presses, one inked cylinder per color, dried,
  then slit and wound onto cardboard tubes;
- shiny foil or glitter paper usually can't be recycled; a common test is the scrunch test (if it stays balled up,
  it's likely recyclable).
Tone: Christmas fun -> alegre.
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
VERMELHO = (0.85, 0.15, 0.20)
VERDE = (0.15, 0.55, 0.30)
OURO = (1.0, 0.82, 0.25)
PAPEL = (0.98, 0.96, 0.92)
METAL = (0.70, 0.72, 0.78)
FUNDO = ((0.20, 0.45, 0.30), (0.04, 0.12, 0.08))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def estampa(ctx, x0, y0, w, h, cor, t=0.0):
    ctx.save()
    ctx.rectangle(x0, y0, w, h)
    ctx.clip()
    ctx.set_source_rgb(*cor)
    ctx.paint()
    for i in range(-2, int(w / 60) + 3):   # estrelinhas e listras
        for j in range(int(h / 60) + 2):
            x = x0 + i * 60 + (j % 2) * 30
            y = y0 + j * 60
            ctx.save()
            ctx.translate(x, y)
            ctx.rotate(0.3)
            ctx.new_path()
            for k in range(10):
                r = 14 if k % 2 == 0 else 6
                a = k * math.pi / 5
                ctx.line_to(r * math.cos(a), r * math.sin(a))
            ctx.close_path()
            ctx.set_source_rgb(*OURO)
            ctx.fill()
            ctx.restore()
    ctx.restore()


def presente(ctx, x, y, s=1.0, cor=VERMELHO, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 160, 380)
    estampa(ctx, -150, -100, 300, 250, cor, t)
    ctx.set_source_rgb(*OURO)
    ctx.rectangle(-18, -100, 36, 250)
    ctx.rectangle(-150, 10, 300, 30)
    ctx.fill()
    for lado in (-1, 1):   # laço
        ctx.save()
        ctx.translate(lado * 45, -115)
        ctx.scale(1.4, 0.8)
        ctx.new_path()
        ctx.arc(0, 0, 38, 0, 2 * math.pi)
        ctx.set_source_rgb(*OURO)
        ctx.fill()
        ctx.restore()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    presente(ctx, 540, 960 + 250 * (1 - entra), 1.2, t=t)
    anim.texto_pop(ctx, t - 0.3, ["A", "STORE", "RAN", "OUT..."], 540, 470, size=86, cor=WHITE, intervalo=0.12)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["OF", "TISSUE", "PAPER"], 540, 600, size=86, cor=OURO, intervalo=0.12)


def d_1917(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.35, 0.28, 0.22), (0.10, 0.07, 0.05), bokeh=OURO)
    anim.contador(ctx, t - 0.3, 540, 470, 1917, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    for i in range(3):   # folhas de papel estampado sendo vendidas
        k = ease((t - 0.8 - i * 0.3) / 0.5)
        ctx.save()
        ctx.translate(300 + i * 240, 980 - 40 * k)
        ctx.rotate(-0.1 + i * 0.1)
        estampa(ctx, -100, -130, 200, 260, [VERMELHO, VERDE, (0.25, 0.40, 0.80)][i], t)
        ctx.restore()
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SOLD", "OUT!"], 540, 600, size=96, cor=OURO)


def d_rolos(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    cores = [VERMELHO, VERDE, OURO]
    for i, c in enumerate(cores):   # cilindros de tinta
        x = 260 + i * 280
        anim.esfera(ctx, x, 800, 90, METAL)
        ctx.new_path()
        ctx.arc(x, 800, 60, 0, 2 * math.pi)
        ctx.set_source_rgb(*c)
        ctx.fill()
    off = (t * 240) % 60
    ctx.save()   # papel correndo por baixo ganhando cor
    ctx.rectangle(0, 940, W, 180)
    ctx.clip()
    estampa(ctx, -60 + off, 940, W + 120, 180, VERMELHO, t)
    ctx.restore()
    anim.texto_pop(ctx, t - 0.3, ["ONE", "ROLLER", "PER", "COLOR"], 540, 470, size=84, cor=WHITE, intervalo=0.12)


def d_corta(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    for i in range(4):   # rolinhos prontos
        k = ease((t - 0.3 - i * 0.25) / 0.5)
        x = 250 + i * 190
        ctx.save()
        ctx.translate(x, 960 + 200 * (1 - k))
        estampa(ctx, -60, -200, 120, 400, [VERMELHO, VERDE, (0.25, 0.40, 0.80), VERMELHO][i], t)
        ctx.restore()
    anim.texto_pop(ctx, t - 0.3, ["SLIT", "&", "ROLLED"], 540, 470, size=96, cor=WHITE)


def d_amassa(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    k = ease((t - 0.5) / 0.8)   # folha virando bola
    r = 200 - 110 * k
    ctx.save()
    ctx.translate(540, 940)
    ctx.rotate(k * 2)
    ctx.new_path()
    for i in range(14):
        a = i * 2 * math.pi / 14
        rr = r * (1 + 0.15 * k * math.sin(i * 3))
        ctx.line_to(rr * math.cos(a), rr * math.sin(a))
    ctx.close_path()
    ctx.set_source_rgb(*VERMELHO)
    ctx.fill()
    ctx.restore()
    anim.texto_pop(ctx, t - 0.3, ["SCRUNCH", "TEST"], 540, 470, size=100, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["STAYS", "=", "RECYCLE"], 540, 600, size=80, cor=OURO)


SEGMENTS = [
    Seg(["Wrapping paper took off because a store", "ran out of tissue paper."], d_gancho,
        {"title": "HOW IS WRAPPING PAPER MADE?"}, tail=0.2),
    Seg(["The story goes, in nineteen seventeen they sold fancy envelope paper instead.", "It sold out."],
        d_1917, {"big": "THE STORY", "color": WHITE}, tail=0.2),
    Seg(["Today, giant rolls race through printers,", "one roller for every color."], d_rolos,
        {"big": "PRINT", "color": WHITE}, tail=0.2),
    Seg(["Then it's sliced and wound onto tubes."], d_corta, {"big": "ROLL", "color": OURO}, tail=0.2),
    Seg(["Want to recycle it? Scrunch it.", "If it stays in a ball, it usually can be."], d_amassa,
        {"big": "TIP", "color": OURO}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Do you rip it or unwrap it slowly?", "RIP OR UNWRAP?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
