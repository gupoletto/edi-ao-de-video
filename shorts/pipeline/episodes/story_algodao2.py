"""How is cotton made? (2D, padrão caprichado, curto). Wed 09/12/2026. Search: median 152k.

Facts:
- the fluffy cotton grows inside the plant's fruit (the boll, a seed capsule); the fibers are hairs on the seeds;
- when the boll bursts open, machines pick it; the cotton gin (Eli Whitney, patented 1794) pulls the fibers off
  the seeds;
- the lint is pressed into bales of about 500 pounds; one bale makes about 215 pairs of jeans or over 1,200 T-shirts
  (Cotton Incorporated figures);
- spinning: fibers are combed (carded) into a soft rope and twisted into yarn, then woven or knitted.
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
ALGODAO = (0.99, 0.99, 0.97)
CASCA = (0.45, 0.30, 0.18)
VERDE = (0.35, 0.65, 0.30)
JEANS = (0.20, 0.35, 0.65)
METAL = (0.70, 0.72, 0.78)
FUNDO = ((0.55, 0.75, 0.90), (0.18, 0.35, 0.55))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def capulho(ctx, x, y, r=110, abre=1.0, t=0.0):
    """Capulho: fruto verde fechado (abre=0) que racha em gomos e mostra a pluma branca (abre=1)."""
    if abre < 1:
        anim.esfera(ctx, x, y, r * (0.8 + 0.2 * abre), VERDE)
    if abre > 0:
        for i in range(5):
            a = i * 2 * math.pi / 5 + 0.3
            anim.esfera(ctx, x + r * 0.45 * abre * math.cos(a), y + r * 0.45 * abre * math.sin(a), r * 0.55 * abre,
                        ALGODAO)
        for i in range(5):   # pontas secas
            a = i * 2 * math.pi / 5 + 0.3 + math.pi / 5
            ctx.save()
            ctx.translate(x + r * 0.9 * abre * math.cos(a), y + r * 0.9 * abre * math.sin(a))
            ctx.rotate(a)
            ctx.set_source_rgb(*CASCA)
            ctx.new_path()
            ctx.move_to(-r * 0.2, 0)
            ctx.line_to(r * 0.25, -r * 0.08)
            ctx.line_to(r * 0.25, r * 0.08)
            ctx.close_path()
            ctx.fill()
            ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    ctx.set_source_rgb(*CASCA)   # galho
    ctx.set_line_width(14)
    ctx.move_to(540, 1300)
    ctx.line_to(540, 900 + 250 * (1 - entra))
    ctx.stroke()
    capulho(ctx, 540, 880 + 250 * (1 - entra), 160, abre=ease((t - m1) / 0.5) if t > m1 else 0.0, t=t)
    anim.texto_pop(ctx, t - 0.3, ["COTTON", "GROWS", "IN", "A..."], 540, 470, size=70, cor=WHITE, intervalo=0.12)
    if t > m1:
        core.evento_som("pop", t - m1)
        anim.texto_pop(ctx, t - m1, ["FRUIT"], 540, 600, size=120, cor=(1, 0.9, 0.4))


def d_colhe(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.55, 0.80, 0.95), (0.25, 0.50, 0.75), bokeh=(1, 1, 1))
    for i in range(14):   # campo branco
        capulho(ctx, (i * 90 + 40) % W, 1000 + (i % 3) * 90, 45)
    x = -300 + 1600 * ease(t / 3.0)   # colheitadeira passando
    anim.bloco_3d(ctx, x - 200, 840, 300, 200, 40, (0.20, 0.55, 0.25))
    ctx.new_path()
    ctx.arc(x - 140, 1060, 50, 0, 2 * math.pi)
    ctx.arc(x + 40, 1060, 50, 0, 2 * math.pi)
    ctx.set_source_rgb(0.1, 0.1, 0.1)
    ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["PICKED", "BY", "MACHINE"], 540, 480, size=88, cor=WHITE)


def d_descaroca(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    for i in range(6):   # serras girando
        a = t * 6 + i
        x = 260 + i * 110
        ctx.new_path()
        ctx.arc(x, 880, 45, 0, 2 * math.pi)
        ctx.set_source_rgb(*METAL)
        ctx.fill()
        for k in range(8):
            b = a + k * math.pi / 4
            ctx.new_path()
            ctx.move_to(x + 45 * math.cos(b), 880 + 45 * math.sin(b))
            ctx.line_to(x + 60 * math.cos(b + 0.2), 880 + 60 * math.sin(b + 0.2))
            ctx.set_source_rgb(0.5, 0.52, 0.56)
            ctx.set_line_width(6)
            ctx.stroke()
    for i in range(10):   # pluma voando para cima, sementes caindo
        f = (t * 0.9 + i / 10) % 1.0
        anim.esfera(ctx, 250 + (i * 71) % 600, 820 - f * 200, 26, ALGODAO)
        anim.esfera(ctx, 280 + (i * 59) % 560, 950 + f * 200, 10, CASCA)
    anim.texto_pop(ctx, t - 0.3, ["THE", "GIN"], 540, 480, size=110, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SEEDS", "OUT"], 540, 610, size=80, cor=(1, 0.9, 0.4))


def d_fardo(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    anim.bloco_3d(ctx, 330, 840, 420, 300, 60, ALGODAO)
    ctx.set_source_rgb(0.35, 0.35, 0.38)
    for x in (400, 540, 680):
        ctx.rectangle(x - 6, 840, 12, 300)
    ctx.fill()
    anim.contador(ctx, t - 0.3, 540, 480, 500, dur=0.9, fmt="{:.0f}", sufixo=" POUNDS", size=100, cor=WHITE)


def d_jeans(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    n = int(min(1.0, t / 2.2) * 30)
    for i in range(n):   # pilha de calças
        x = 260 + (i % 6) * 110
        y = 1150 - (i // 6) * 70
        ctx.set_source_rgb(*JEANS)
        ctx.rectangle(x - 40, y - 50, 80, 55)
        ctx.fill()
        ctx.set_source_rgba(1, 0.8, 0.3, 0.8)
        ctx.rectangle(x - 40, y - 50, 80, 6)
        ctx.fill()
    anim.contador(ctx, t - 0.3, 540, 480, 215, dur=1.2, fmt="{:.0f}", sufixo=" JEANS", size=100, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["FROM", "ONE", "BALE"], 540, 600, size=80, cor=(1, 0.9, 0.4))


SEGMENTS = [
    Seg(["The fluffy cotton in your shirt", "grows inside a fruit."], d_gancho, {"title": "HOW IS COTTON MADE?"},
        tail=0.2),
    Seg(["When the fruit bursts open, machines pick the fluff."], d_colhe,
        {"big": "PICK", "color": WHITE}, tail=0.2),
    Seg(["A cotton gin rips the fibers off the seeds.", "It was patented in seventeen ninety four."], d_descaroca,
        {"big": "GIN", "color": WHITE}, tail=0.2),
    Seg(["The clean fluff is pressed into bales of about five hundred pounds."], d_fardo,
        {"big": "BALE", "color": WHITE}, tail=0.2),
    Seg(["Spun into thread and woven,", "one bale makes about two hundred fifteen pairs of jeans."], d_jeans,
        {"big": "JEANS", "color": (0.6, 0.75, 1)}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Did you know cotton was a fruit?", "DID YOU KNOW?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
