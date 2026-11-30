"""How are Christmas lights made? (2D, padrão caprichado, curto). Mon 30/11/2026.
Search 30/11: "how christmas lights are made" median 653k.

Facts:
- the first electric Christmas tree lights: Edward H. Johnson, Thomas Edison's associate, in New York in 1882,
  with 80 red, white and blue bulbs hand-wired on his tree;
- before that, people put real candles on trees, a fire risk;
- old mini lights were wired in series: if one bulb failed/came loose, the whole string could go dark;
- modern LED strings: a tiny semiconductor chip glows when current flows; the plastic bulb over it is a lens; LEDs
  use far less power than incandescent bulbs (often around 80-90% less) and stay cool;
- factory: machines solder each LED onto the wire, then a plastic cap/lens is pressed on and every string is tested
  (lit up) before packing.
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
CORES = [(1.0, 0.25, 0.25), (0.25, 1.0, 0.40), (0.30, 0.55, 1.0), (1.0, 0.85, 0.25)]
FIO = (0.10, 0.35, 0.15)
PINHO = (0.10, 0.40, 0.20)
FUNDO = ((0.06, 0.10, 0.25), (0.01, 0.02, 0.06))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def cordao(ctx, x0, y0, x1, n, t, aceso=1.0, curva=60, cores=CORES, apagado_desde=None):
    pts = []
    for i in range(n):
        f = i / (n - 1)
        x = x0 + (x1 - x0) * f
        y = y0 + curva * math.sin(f * math.pi)
        pts.append((x, y))
    ctx.set_source_rgb(*FIO)
    ctx.set_line_width(5)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()
    for i, (x, y) in enumerate(pts):
        cor = cores[i % len(cores)]
        liga = aceso * (0.75 + 0.25 * math.sin(t * 3 + i))
        if apagado_desde is not None and i >= apagado_desde:
            liga = 0.0
        if liga > 0.05:
            anim.brilho(ctx, x, y + 22, 60, cor, 0.55 * liga)
        ctx.save()
        ctx.translate(x, y + 22)
        ctx.scale(0.7, 1.0)
        anim.esfera(ctx, 0, 0, 16, tuple(c * (0.35 + 0.65 * liga) for c in cor))
        ctx.restore()


def arvore(ctx, x, y, s, t, aceso=1.0, velas=False):
    for k in range(3):
        w = (260 - k * 70) * s
        top = y - (180 + k * 150) * s
        ctx.new_path()
        ctx.move_to(x - w, top + 200 * s)
        ctx.line_to(x, top)
        ctx.line_to(x + w, top + 200 * s)
        ctx.close_path()
        ctx.set_source_rgb(*PINHO)
        ctx.fill()
    ctx.set_source_rgb(0.40, 0.25, 0.12)
    ctx.rectangle(x - 30 * s, y + 20 * s, 60 * s, 80 * s)
    ctx.fill()
    for i in range(12):
        a = i * 1.7
        px = x + (i % 5 - 2) * 70 * s + 10 * math.sin(a)
        py = y - 60 * s - (i // 5) * 140 * s - (i % 3) * 30 * s
        if velas:
            ctx.set_source_rgb(0.95, 0.92, 0.85)
            ctx.rectangle(px - 5, py - 30, 10, 30)
            ctx.fill()
            anim.brilho(ctx, px, py - 40, 40, (1, 0.7, 0.3), 0.7)
            anim.esfera(ctx, px, py - 40, 8, (1, 0.8, 0.4))
        else:
            cor = CORES[i % 4]
            liga = aceso * (0.7 + 0.3 * math.sin(t * 4 + i))
            anim.brilho(ctx, px, py, 50, cor, 0.6 * liga)
            anim.esfera(ctx, px, py, 12, cor)


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.6))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    liga = ease(t / 0.4)
    arvore(ctx, 540, 1100, 1.0, t, aceso=liga)
    anim.contador(ctx, t - 0.1, 540, 520, 1882, ini=2026, dur=1.0, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["EDISON'S", "PARTNER"], 540, 650, size=76, cor=(1, 0.85, 0.3))


def d_velas(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.20, 0.10, 0.06), (0.05, 0.02, 0.01), bokeh=(1, 0.6, 0.3))
    arvore(ctx, 540, 1100, 1.0, t, velas=True)
    anim.texto_pop(ctx, t - 0.3, ["REAL", "CANDLES"], 540, 540, size=96, cor=(1, 0.6, 0.3))
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["FIRE", "HAZARD"], 540, 670, size=76, cor=(1, 0.35, 0.3))
        anim.fumaca(ctx, t, 540, 700, cor=(0.7, 0.7, 0.7), alpha=0.18)


def d_serie(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    queima = 1.4
    cordao(ctx, 100, 800, 980, 9, t, aceso=1.0 if t < queima else 0.0, curva=80)
    if t > queima:
        anim.estouro(ctx, t - queima, 540, 900, cor=(1, 0.4, 0.3), r0=30, r1=110)
    anim.texto_pop(ctx, t - 0.3, ["ONE", "DIES,", "ALL", "DIE"], 540, 560, size=84, cor=WHITE, intervalo=0.15)


def d_led(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(0.5, 0.7, 1))
    # LED aberto em corte: chip minúsculo brilhando sob a lente
    ctx.save()
    ctx.translate(540, 900)
    ctx.scale(1.8, 1.8)
    ctx.new_path()
    ctx.move_to(-60, 80)
    ctx.line_to(-60, -20)
    ctx.curve_to(-60, -110, 60, -110, 60, -20)
    ctx.line_to(60, 80)
    ctx.close_path()
    ctx.set_source_rgba(0.85, 0.95, 1.0, 0.35)
    ctx.fill()
    ctx.set_source_rgb(0.75, 0.77, 0.82)
    for dx in (-25, 25):
        ctx.rectangle(dx - 4, 30, 8, 120)
    ctx.fill()
    liga = 0.6 + 0.4 * math.sin(t * 4)
    anim.brilho(ctx, 0, 10, 90, (0.4, 0.8, 1.0), 0.8 * liga)
    ctx.set_source_rgb(0.6, 0.9, 1.0)
    ctx.rectangle(-8, 2, 16, 16)
    ctx.fill()
    ctx.restore()
    anim.anel_destaque(ctx, t - 0.8, 540, 918, 60, cor=(1, 0.9, 0.3))
    if len(s.items) > 1:
        anim.contador(ctx, t - s.mark(1), 540, 560, 85, dur=1.0, sufixo="% LESS POWER", size=70, cor=(0.5, 1, 0.6))
    else:
        anim.texto_pop(ctx, t - 0.4, ["TINY", "CHIP"], 540, 560, size=96, cor=WHITE)


def d_fabrica(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.22, 0.24, 0.30), (0.05, 0.06, 0.08), bokeh=(1, 0.9, 0.6))
    off = (t * 160) % 120
    ctx.set_source_rgb(*FIO)   # fio passando pela máquina
    ctx.set_line_width(6)
    ctx.move_to(0, 960)
    ctx.line_to(W, 960)
    ctx.stroke()
    for i in range(-1, 10):
        x = i * 120 + off
        aceso = 1.0 if x > 640 else 0.0
        cor = CORES[(i + 40) % 4]
        if aceso:
            anim.brilho(ctx, x, 985, 50, cor, 0.6)
        anim.esfera(ctx, x, 985, 14, tuple(c * (0.35 + 0.65 * aceso) for c in cor))
    anim.bloco_3d(ctx, 380, 720, 260, 180, 40, (0.55, 0.57, 0.62))   # soldadora
    desce = abs(math.sin(t * 5))
    ctx.set_source_rgb(0.80, 0.82, 0.86)
    ctx.rectangle(500, 900 + 30 * desce, 20, 40)
    ctx.fill()
    if desce > 0.97:
        anim.faiscas(ctx, t, 510, 960, n=12, vel=200, cor=(1, 0.9, 0.5), vida=0.4)
    anim.texto_pop(ctx, t - 0.3, ["EVERY", "STRING", "TESTED"], 540, 560, size=84, cor=WHITE)


SEGMENTS = [
    Seg(["The first electric Christmas lights went up in eighteen eighty two.", "Thanks to Thomas Edison's business partner."],
        d_gancho, {"title": "HOW ARE CHRISTMAS LIGHTS MADE?"}, tail=0.2),
    Seg(["Before that, people lit their trees with real candles.", "Not the safest idea."], d_velas,
        {"big": "BEFORE", "color": (1, 0.6, 0.3)}, tail=0.2),
    Seg(["Old strings were wired in a chain. One bad bulb, and the whole thing went dark."], d_serie,
        {"big": "THE CURSE", "color": (1, 0.4, 0.35)}, tail=0.2),
    Seg(["Today's lights are LEDs: a tiny chip that glows when electricity flows.",
         "They use way less power and stay cool."], d_led, {"big": "LED", "color": (0.5, 0.8, 1.0)}, tail=0.2),
    Seg(["Machines solder each one onto the wire, and every string gets lit up and tested before the box."],
        d_fabrica, {"big": "THE FACTORY", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Colored lights or warm white?", "COLORED OR WHITE?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
