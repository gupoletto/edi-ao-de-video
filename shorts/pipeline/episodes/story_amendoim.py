"""How is peanut butter made? (2D, padrão caprichado, curto). Mon 30/11/2026.
Search 30/11: "how peanut butter is made" median 438k.

Facts:
- peanuts are not nuts: they are legumes (bean family), and the pods grow underground (the flower stalk "pegs" down
  into the soil);
- it takes about 540 peanuts to make a 12-ounce jar of peanut butter (National Peanut Board);
- process: peanuts are roasted (around 160-170 C), cooled, blanched (skins rubbed off), split to remove the hearts,
  then ground; the grinding releases their oil, turning them into a paste; salt and often sugar and stabilizers
  are added;
- in "natural" peanut butter the oil separates and rises to the top.
Tone: curious -> lofi.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import core  # noqa: E402
import personagem as pq  # noqa: E402
from core import W, WHITE, Seg, render, text_center  # noqa: E402

core.MUSICA = "curioso"
AMENDOIM = (0.82, 0.62, 0.38)
CASCA = (0.80, 0.68, 0.48)
PASTA = (0.70, 0.45, 0.20)
TERRA = (0.42, 0.28, 0.16)
VERDE = (0.25, 0.60, 0.28)
AMAR = (1.0, 0.85, 0.35)
FUNDO = ((0.85, 0.65, 0.40), (0.38, 0.24, 0.12))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def vagem(ctx, x, y, s=1.0, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    for dx in (-28, 28):
        ctx.save()
        ctx.translate(dx, 0)
        ctx.scale(1, 0.85)
        anim.esfera(ctx, 0, 0, 36, CASCA)
        ctx.restore()
    ctx.restore()


def pote(ctx, x, y, nivel=1.0, s=1.0, oleo=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 220, 360)
    anim.cilindro(ctx, 0, -180, 300, 400, (0.92, 0.94, 0.96))
    ctx.set_source_rgb(*PASTA)
    ctx.rectangle(-135, 210 - 370 * nivel, 270, 370 * nivel)
    ctx.fill()
    if oleo > 0:
        ctx.set_source_rgba(0.95, 0.75, 0.30, 0.85 * oleo)
        ctx.rectangle(-135, 210 - 370 * nivel, 270, 40)
        ctx.fill()
    anim.bloco_3d(ctx, -150, -215, 300, 50, 20, (0.85, 0.20, 0.18))   # tampa
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    vagem(ctx, 540, 900 + 250 * (1 - entra), 2.4, 0.2 * math.sin(t * 2))
    anim.texto_pop(ctx, t - 0.3, ["NOT", "A", "NUT"], 540, 520, size=110, cor=WHITE, cor_destaque=(1, 0.4, 0.35),
                   destaque=2)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["IT'S", "A", "BEAN"], 540, 660, size=84, cor=AMAR)


def d_terra(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.55, 0.78, 0.95), (0.30, 0.55, 0.80), bokeh=(1, 1, 1))
    ctx.set_source_rgb(*TERRA)
    ctx.rectangle(0, 880, W, 1100)
    ctx.fill()
    for i in range(3):   # plantas com vagens debaixo da terra
        x = 240 + i * 300
        for k in range(5):
            a = k * 0.7 - 1.4
            ctx.save()
            ctx.translate(x + 50 * math.cos(a + math.pi / 2), 820 + 20 * math.sin(a + t))
            ctx.rotate(a)
            ctx.scale(1, 0.45)
            ctx.new_path()
            ctx.arc(0, 0, 40, 0, 2 * math.pi)
            ctx.set_source_rgb(*VERDE)
            ctx.fill()
            ctx.restore()
        ctx.set_source_rgb(0.85, 0.80, 0.55)
        ctx.set_line_width(4)
        for k in range(3):
            ctx.move_to(x, 880)
            ctx.line_to(x - 60 + k * 60, 1000 + (k % 2) * 40)
        ctx.stroke()
        for k in range(3):
            vagem(ctx, x - 60 + k * 60, 1020 + (k % 2) * 40, 0.6, 0.6 * k)
    anim.seta(ctx, t - 0.6, 540, 990, ang=math.pi / 2, cor=AMAR)
    anim.texto_pop(ctx, t - 0.4, ["GROWS", "UNDERGROUND"], 540, 540, size=80, cor=WHITE)


def d_torra(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.40, 0.20, 0.08), (0.12, 0.05, 0.02), bokeh=(1, 0.6, 0.3))
    anim.sombra_chao(ctx, 540, 1190, 640)
    anim.cilindro(ctx, 540, 740, 520, 420, (0.30, 0.30, 0.33))
    ctx.save()
    ctx.new_path()
    ctx.arc(540, 950, 170, 0, 2 * math.pi)
    ctx.clip()
    ctx.set_source_rgb(0.12, 0.06, 0.03)
    ctx.paint()
    k = ease(t / 3.0)
    for i in range(22):
        a = t * 3 + i * 0.29
        r = 30 + (i * 37) % 120
        cor = tuple(c * (1 - 0.3 * k) for c in AMENDOIM)
        ctx.save()
        ctx.translate(540 + r * math.cos(a), 950 + r * math.sin(a))
        ctx.rotate(a)
        ctx.scale(1, 0.7)
        anim.esfera(ctx, 0, 0, 20, cor)
        ctx.restore()
    ctx.restore()
    anim.contador(ctx, t - 0.3, 540, 560, 165, dur=1.0, sufixo=" °C", size=100, cor=(1, 0.6, 0.25))
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SKINS", "OFF"], 540, 680, size=84, cor=AMAR)


def d_moer(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    for dx, sgn in ((-110, 1), (110, -1)):   # mós girando
        anim.esfera(ctx, 540 + dx, 780, 100, (0.65, 0.67, 0.72))
        a = sgn * t * 4
        ctx.set_source_rgba(0.35, 0.36, 0.40, 1)
        ctx.set_line_width(8)
        ctx.move_to(540 + dx, 780)
        ctx.line_to(540 + dx + 90 * math.cos(a), 780 + 90 * math.sin(a))
        ctx.stroke()
    k = ease((t - 0.5) / 2.5)
    ctx.set_source_rgb(*PASTA)   # pasta escorrendo
    ctx.move_to(510, 860)
    ctx.curve_to(500, 960, 580, 1000, 560, 1060 + 60 * k)
    ctx.line_to(600, 1060 + 60 * k)
    ctx.curve_to(620, 1000, 560, 940, 580, 860)
    ctx.close_path()
    ctx.fill()
    anim.texto_pop(ctx, t - 0.4, ["OIL", "COMES", "OUT"], 540, 540, size=88, cor=WHITE, cor_destaque=AMAR, destaque=0)


def d_pote(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    pote(ctx, 540, 900, nivel=ease(t / 1.5), s=1.0)
    anim.contador(ctx, t - 0.3, 540, 520, 540, dur=1.3, sufixo=" PEANUTS", size=90, cor=WHITE)
    anim.texto_pop(ctx, t - 1.8, ["ONE", "JAR"], 540, 640, size=80, cor=AMAR)


SEGMENTS = [
    Seg(["Peanuts aren't nuts.", "They're beans."], d_gancho, {"title": "HOW IS PEANUT BUTTER MADE?"}, tail=0.2),
    Seg(["They're legumes, and the pods grow underground, not on trees."], d_terra,
        {"big": "THE PLANT", "color": (0.55, 0.95, 0.55)}, tail=0.2),
    Seg(["They're roasted,", "cooled, and the papery skins are rubbed off."], d_torra,
        {"big": "ROAST", "color": (1, 0.6, 0.25)}, tail=0.2),
    Seg(["Then they're ground. The grinding squeezes out their oil, and they turn into a smooth paste."], d_moer,
        {"big": "GRIND", "color": AMAR}, tail=0.2),
    Seg(["Add a pinch of salt, and it's done. One jar takes about five hundred forty peanuts."], d_pote,
        {"big": "DONE", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Smooth or crunchy?", "SMOOTH OR CRUNCHY?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
