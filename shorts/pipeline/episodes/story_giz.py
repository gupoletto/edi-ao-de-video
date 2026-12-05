"""How are crayons made? (2D, padrão caprichado, curto). Sat 05/12/2026. Search: median 314k.

Facts (Crayola factory descriptions, said generically as "the biggest crayon maker"):
- crayons are mostly paraffin wax mixed with color pigment;
- the wax is melted (~ 240 F / 115 C), pigment powder is mixed in, and the liquid is poured over a big mold table
  with thousands of crayon-shaped holes; cooled with water for a few minutes, then pushed out;
- crayons are checked, and a machine wraps each one in a paper label (glued);
- the biggest maker produces nearly 3 billion crayons a year, about 12 million a day;
- the first boxes of eight (1903) sold for a nickel.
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
CORES = [(0.95, 0.20, 0.20), (1.0, 0.55, 0.10), (1.0, 0.85, 0.15), (0.25, 0.75, 0.30), (0.20, 0.50, 0.95),
         (0.55, 0.30, 0.85)]
CERA = (0.98, 0.96, 0.88)
METAL = (0.65, 0.67, 0.72)
FUNDO = ((0.30, 0.65, 0.95), (0.08, 0.20, 0.45))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def giz(ctx, x, y, cor, s=1.0, ang=0.0, rotulo=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    ctx.set_source_rgb(*cor)
    ctx.rectangle(-22, -120, 44, 240)
    ctx.fill()
    ctx.new_path()   # ponta
    ctx.move_to(-22, -120)
    ctx.line_to(0, -175)
    ctx.line_to(22, -120)
    ctx.close_path()
    ctx.fill()
    if rotulo:
        ctx.set_source_rgba(0, 0, 0, 0.35)
        ctx.rectangle(-22, -80, 44, 170)
        ctx.fill()
        ctx.set_source_rgb(*cor)
        ctx.rectangle(-22, -55, 44, 120)
        ctx.fill()
        ctx.set_source_rgba(0, 0, 0, 0.6)
        ctx.rectangle(-22, -80, 44, 8)
        ctx.rectangle(-22, 82, 44, 8)
        ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.3)
    ctx.rectangle(-14, -115, 8, 230)
    ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    for i, c in enumerate(CORES):
        giz(ctx, 315 + i * 90, 960 + 250 * (1 - entra) + 20 * math.sin(t * 3 + i), c, 1.0, ang=(i - 2.5) * 0.08)
    anim.contador(ctx, t - 0.1, 540, 500, 12000000, dur=1.3, fmt="{:,.0f}", size=96, cor=WHITE)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["EVERY", "DAY"], 540, 620, size=90, cor=(1, 0.85, 0.2))


def d_cera(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.25, 0.10), (0.12, 0.06, 0.02), bokeh=(1, 0.6, 0.3))
    anim.sombra_chao(ctx, 540, 1180, 600)
    anim.cilindro(ctx, 540, 780, 460, 360, METAL)
    k = ease((t - 0.8) / 1.5)
    ctx.save()
    ctx.new_path()
    ctx.rectangle(320, 800, 440, 320)
    ctx.clip()
    ctx.set_source_rgb(*tuple(a + (b - a) * k for a, b in zip(CERA, CORES[0])))
    ctx.paint()
    anim.bolhas(ctx, t, 330, 750, 810, 1110, n=20, r=8, alpha=0.5)
    ctx.restore()
    for i in range(20):   # pó de pigmento caindo
        f = (t * 1.2 + i * 0.05) % 1.0
        ctx.new_path()
        ctx.arc(450 + (i * 37) % 180, 620 + f * 180, 6, 0, 2 * math.pi)
        ctx.set_source_rgba(*CORES[0], 0.9)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["WAX", "+", "COLOR"], 540, 520, size=100, cor=WHITE)


def d_molde(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    anim.bloco_3d(ctx, 180, 780, 720, 360, 50, METAL)
    k = ease((t - 0.3) / 2.0)
    for r in range(5):   # furos se enchendo de cor, linha por linha
        for c in range(10):
            x = 225 + c * 66
            y = 820 + r * 66
            ctx.new_path()
            ctx.arc(x, y, 22, 0, 2 * math.pi)
            cheio = k * 10 > c
            ctx.set_source_rgb(*(CORES[r] if cheio else (0.35, 0.37, 0.42)))
            ctx.fill()
    anim.contador(ctx, t - 0.3, 540, 520, 1200, dur=1.5, fmt="{:,.0f}", sufixo=" AT ONCE", size=86, cor=WHITE)


def d_sai(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    sobe = ease((t - 0.4) / 0.8)
    anim.tremor(ctx, t - 0.4, forca=6, dur=0.2)
    for i in range(8):   # gizes subindo do molde
        giz(ctx, 225 + i * 90, 1100 - 200 * sobe, CORES[i % 6], 0.8, rotulo=False)
    anim.bloco_3d(ctx, 160, 1060, 760, 120, 40, METAL)
    anim.texto_pop(ctx, t - 0.3, ["COOL", "&", "PUSH", "OUT"], 540, 520, size=88, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["+", "PAPER", "LABEL"], 540, 640, size=72, cor=(1, 0.85, 0.2))


def d_caixa(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.95, 0.70, 0.20), (0.55, 0.30, 0.05), bokeh=(1, 1, 1))
    for i in range(8):   # caixa de 8
        cor = CORES[i % 6] if i < 6 else [(0.1, 0.1, 0.1), (0.55, 0.35, 0.20)][i - 6]
        giz(ctx, 300 + i * 68, 880, cor, 0.7)
    anim.bloco_3d(ctx, 250, 930, 580, 220, 40, (0.20, 0.55, 0.30))
    anim.contador(ctx, t - 0.3, 540, 500, 1903, ini=2026, dur=0.9, fmt="{:.0f}", size=100, cor=WHITE, som=None)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["A", "NICKEL"], 540, 620, size=90, cor=WHITE)


SEGMENTS = [
    Seg(["The biggest crayon maker makes about twelve million", "every single day."], d_gancho,
        {"title": "HOW ARE CRAYONS MADE?"}, tail=0.2),
    Seg(["It starts as wax. It's melted, and color powder is mixed in."], d_cera,
        {"big": "MELT", "color": (1, 0.6, 0.25)}, tail=0.2),
    Seg(["The hot wax floods a mold with over a thousand crayon holes."], d_molde,
        {"big": "MOLD", "color": WHITE}, tail=0.2),
    Seg(["Water cools it in minutes, and the crayons pop up.", "A machine glues on each label."], d_sai,
        {"big": "POP UP", "color": (1, 0.85, 0.2)}, tail=0.2),
    Seg(["The first box of eight came out in nineteen oh three.", "It cost a nickel."], d_caixa,
        {"big": "FIRST BOX", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("What's your favorite crayon color?", "FAVORITE COLOR?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
