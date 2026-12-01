"""How are glass Christmas ornaments made? (2D, padrão caprichado, curto). Tue 01/12/2026.
Search 01/12: "how ornaments are made" median 276k.

Facts:
- glass baubles are traditionally said to come from Lauscha, Germany, a glass-blowing town; the craft took off there
  in the mid-1800s;
- a glass tube is heated in a flame until soft and blown into a ball (by mouth, or into a mold for shapes);
- the inside is silvered: a silver nitrate solution is swirled inside and reacts to coat the glass with a thin
  mirror layer of silver (the same chemistry as old mirrors);
- the outside is dipped in paint, hand-decorated with glitter and details, and the neck is cut and capped with a
  metal top and loop.
Tone: festive -> alegre.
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
VERM = (0.88, 0.12, 0.15)
OURO = (1.0, 0.80, 0.30)
PRATA = (0.86, 0.88, 0.92)
VIDRO = (0.80, 0.92, 0.95)
FOGO = (0.40, 0.65, 1.0)
FUNDO = ((0.18, 0.08, 0.10), (0.05, 0.02, 0.03))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def bola(ctx, x, y, r, cor, tampa=True, alpha=1.0, brilho=True):
    if brilho:
        anim.brilho(ctx, x, y, r * 1.6, cor, 0.25 * alpha)
    ctx.save()
    ctx.translate(x, y)
    anim.esfera(ctx, 0, 0, r, cor, alpha=alpha)
    if tampa:
        anim.cilindro(ctx, 0, -r - 26, r * 0.38, 30, OURO)
        ctx.set_source_rgb(*OURO)
        ctx.set_line_width(5)
        ctx.new_path()
        ctx.arc(0, -r - 38, 14, math.pi, 2 * math.pi)
        ctx.stroke()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    balanca = 0.12 * math.sin(t * 2.5)
    px, py = 540, 640   # ponto de onde o enfeite pende
    bx = px + 300 * math.sin(balanca)
    by = py + 300 * math.cos(balanca) + 260 * (1 - entra)
    ctx.set_source_rgb(*OURO)
    ctx.set_line_width(3)
    ctx.move_to(px, py)
    ctx.line_to(bx, by - 170 - 40)
    ctx.stroke()
    bola(ctx, bx, by, 170, VERM)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["REAL", "SILVER", "INSIDE"], 540, 540, size=78, cor=PRATA, intervalo=0.15)


def d_lauscha(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.20, 0.25, 0.40), (0.05, 0.06, 0.12), bokeh=(1, 1, 1))
    for i in range(5):   # vilarejo com neve
        x = 160 + i * 190
        h = 160 + (i % 2) * 50
        anim.bloco_3d(ctx, x - 70, 1050 - h, 140, h, 30, (0.85, 0.80, 0.72))
        ctx.new_path()
        ctx.move_to(x - 85, 1050 - h)
        ctx.line_to(x, 1050 - h - 90)
        ctx.line_to(x + 85, 1050 - h)
        ctx.close_path()
        ctx.set_source_rgb(0.55, 0.20, 0.15)
        ctx.fill()
        ctx.set_source_rgba(1, 0.85, 0.5, 0.9)
        ctx.rectangle(x - 20, 1050 - h + 50, 40, 40)
        ctx.fill()
    for i in range(60):   # neve
        x = (i * 397 % W) + 20 * math.sin(t + i)
        y = 620 + ((i * 211 + t * 60) % 600)
        ctx.new_path()
        ctx.arc(x, y, 3, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.8)
        ctx.fill()
    anim.contador(ctx, t - 0.3, 540, 540, 1850, ini=2026, dur=1.0, fmt="{:.0f}", sufixo="s", size=100, cor=WHITE,
                  som=None)
    anim.texto_pop(ctx, t - 1.3, ["GERMANY"], 540, 660, size=80, cor=OURO)


def d_sopro(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.10, 0.10, 0.18), (0.02, 0.02, 0.05), bokeh=FOGO)
    k = ease((t - 1.0) / 2.0)
    for i in range(3):   # chama do maçarico
        anim.brilho(ctx, 300, 980, 110 - i * 25, (0.4, 0.6, 1.0) if i else (1, 0.7, 0.3), 0.6)
    ctx.set_source_rgba(*VIDRO, 0.8)   # tubo de vidro
    ctx.rectangle(160, 900, 560, 40)
    ctx.fill()
    bola(ctx, 720 + 110 * k, 920, 30 + 150 * k, VIDRO, tampa=False, alpha=0.55)
    if 0.1 < k < 0.95:
        anim.faiscas(ctx, t, 300, 960, n=14, vel=160, cor=(1, 0.8, 0.4), vida=0.6)
    anim.texto_pop(ctx, t - 0.3, ["BLOWN", "BY", "HAND"], 540, 540, size=96, cor=WHITE)


def d_prata(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=PRATA)
    k = ease((t - 0.8) / 2.0)
    cor = tuple(a + (b - a) * k for a, b in zip(VIDRO, PRATA))
    ctx.save()   # bola girando enquanto o líquido espalha
    ctx.translate(540, 920)
    ctx.rotate(t * 1.5)
    ctx.translate(-540, -920)
    bola(ctx, 540, 920, 180, cor, tampa=False, alpha=0.6 + 0.4 * k)
    ctx.restore()
    for i in range(8):   # gotas de nitrato de prata entrando
        f = (t * 1.5 + i * 0.12) % 1.0
        if t < 1.5:
            anim.esfera(ctx, 540, 620 + f * 200, 8, PRATA)
    anim.texto_pop(ctx, t - 0.3, ["LIQUID", "SILVER"], 540, 540, size=96, cor=PRATA)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["A", "MIRROR"], 540, 670, size=80, cor=WHITE)


def d_pintura(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    cores = [VERM, (0.15, 0.55, 0.30), (0.20, 0.35, 0.85), OURO]
    for i, cor in enumerate(cores):   # bolas mergulhando na tinta e saindo coloridas
        x = 210 + i * 220
        k = ease((t - 0.3 - i * 0.4) / 0.6)
        c = tuple(a + (b - a) * k for a, b in zip(PRATA, cor))
        bola(ctx, x, 900, 85, c)
        if k > 0.95:
            for j in range(8):   # glitter
                a = j * 0.8 + t * 2
                ctx.new_path()
                ctx.arc(x + 60 * math.cos(a), 900 + 60 * math.sin(a), 3, 0, 2 * math.pi)
                ctx.set_source_rgba(1, 1, 0.8, 0.9)
                ctx.fill()
        core.evento_som("pop", t - 0.3 - i * 0.4)
    anim.texto_pop(ctx, t - 0.3, ["PAINT", "+", "GLITTER"], 540, 540, size=92, cor=WHITE)


SEGMENTS = [
    Seg(["That shiny ornament on your tree", "has real silver inside."], d_gancho,
        {"title": "HOW ARE ORNAMENTS MADE?"}, tail=0.2),
    Seg(["Glass ornaments took off in a small German town of glass blowers, in the eighteen hundreds."], d_lauscha,
        {"big": "WHERE", "color": OURO}, tail=0.2),
    Seg(["A glass tube is heated until it's soft, then blown into a thin bubble."], d_sopro,
        {"big": "BLOW", "color": VIDRO}, tail=0.2),
    Seg(["Then a silver liquid is swirled inside. It coats the glass in a thin layer of real silver.",
         "Just like an old mirror."], d_prata, {"big": "SILVER", "color": PRATA}, tail=0.2),
    Seg(["Finally, it's dipped in color, decorated by hand, and topped with a metal cap."], d_pintura,
        {"big": "DECORATE", "color": OURO}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("When do you put up your tree?", "WHEN'S YOUR TREE UP?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
