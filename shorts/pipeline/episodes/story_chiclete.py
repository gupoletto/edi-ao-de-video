"""How is chewing gum made? (2D, padrão caprichado, curto). Wed 02/12/2026. Search: "how chewing gum is made" 102k.

Facts:
- most modern chewing gum base is synthetic: food-grade polymers (polyvinyl acetate, polyisobutylene), a type of
  plastic/rubber; it does not dissolve, which is why gum doesn't break down when you chew it;
- originally gum was made from chicle, the sap (latex) of the sapodilla tree in Central America; chicleros tapped
  the trees with zigzag cuts;
- process: gum base is melted and mixed with sweeteners (sugar or sugar alcohols), softeners and flavor in big
  kneading mixers; the dough is extruded and rolled into thin sheets, dusted, scored and cut into sticks or pellets
  (pellets are then coated);
- swallowing gum: it doesn't stay in your stomach for 7 years; it passes through the digestive system in days
  (a myth-busting fact).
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
ROSA = (1.0, 0.55, 0.75)
MENTA = (0.55, 0.95, 0.80)
SEIVA = (0.98, 0.96, 0.88)
TRONCO = (0.45, 0.30, 0.18)
FUNDO = ((0.20, 0.55, 0.65), (0.05, 0.15, 0.20))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    r = 80 + 170 * ease(t / 1.4)   # bola de chiclete crescendo
    if t > 2.0 and t < m1 + 0.2:
        r = 250 + 6 * math.sin(t * 20)
    anim.esfera(ctx, 540, 860, r, ROSA)
    anim.texto_pop(ctx, t - 0.3, ["YOU'RE", "CHEWING"], 540, 480, size=86, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["PLASTIC"], 540, 1160, size=110, cor=(1, 0.9, 0.3))
        anim.estouro(ctx, t - m1, 540, 860, cor=WHITE, r0=260, r1=380)


def d_arvore(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.20, 0.45, 0.22), (0.05, 0.12, 0.05), bokeh=(1, 1, 0.8))
    ctx.set_source_rgb(*TRONCO)
    ctx.rectangle(440, 600, 200, 400)
    ctx.fill()
    k = ease((t - 0.3) / 1.2)
    ctx.set_source_rgba(*SEIVA, 1)   # cortes em zigue-zague e a seiva escorrendo
    ctx.set_line_width(10)
    for i in range(4):
        y = 630 + i * 85
        ctx.move_to(440, y)
        ctx.line_to(440 + 200 * k, y + 60 * k)
    ctx.stroke()
    for i in range(5):
        f = (t * 1.0 + i * 0.2) % 1.0
        anim.esfera(ctx, 540, 960 + f * 60, 10, SEIVA)
    anim.texto_pop(ctx, t - 0.3, ["TREE", "SAP"], 540, 500, size=96, cor=SEIVA)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["NOW:", "SYNTHETIC"], 540, 1110, size=70, cor=(1, 0.9, 0.3))


def d_mistura(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    anim.sombra_chao(ctx, 540, 1180, 640)
    anim.bloco_3d(ctx, 230, 760, 620, 380, 60, (0.70, 0.72, 0.78))
    ctx.save()
    ctx.new_path()
    ctx.rectangle(250, 780, 580, 340)
    ctx.clip()
    ctx.set_source_rgb(*ROSA)
    ctx.paint()
    for k in range(2):   # pás em Z amassando
        a = t * 3 * (1 if k else -1) + k
        cx = 400 + k * 280
        ctx.set_source_rgba(0.85, 0.87, 0.9, 1)
        ctx.set_line_width(22)
        ctx.move_to(cx - 90 * math.cos(a), 950 - 90 * math.sin(a))
        ctx.line_to(cx + 90 * math.cos(a), 950 + 90 * math.sin(a))
        ctx.stroke()
    ctx.restore()
    for i in range(20):   # açúcar e sabor caindo
        f = (t * 1.2 + i * 0.05) % 1.0
        ctx.new_path()
        ctx.arc(300 + (i * 53) % 480, 600 + f * 160, 6, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.9)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["SUGAR", "+", "MINT"], 540, 520, size=96, cor=MENTA)


def d_rolos(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    for r in range(2):
        y = 860 + r * 110
        anim.esfera(ctx, 300, y, 55, (0.70, 0.72, 0.78))
    ctx.set_source_rgb(*ROSA)   # lâmina saindo fina
    ctx.rectangle(350, 900, 640, 22)
    ctx.fill()
    off = (t * 180) % 80
    ctx.set_source_rgba(0.6, 0.2, 0.4, 0.6)
    ctx.set_line_width(3)
    for i in range(10):   # marcas de corte em tabletes
        x = 380 + i * 80 + off
        if x < 990:
            ctx.move_to(x, 900)
            ctx.line_to(x, 922)
    ctx.stroke()
    for i in range(5):   # tabletes prontos caindo na esteira
        x = 420 + i * 120
        anim.bloco_3d(ctx, x, 1060, 90, 30, 14, ROSA)
    anim.texto_pop(ctx, t - 0.3, ["ROLLED", "&", "CUT"], 540, 520, size=96, cor=WHITE)


def d_mito(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.20, 0.30), (0.12, 0.05, 0.08), bokeh=(1, 0.8, 0.9))
    anim.contador(ctx, t - 0.3, 540, 560, 7, dur=0.6, fmt="{:.0f}", sufixo=" YEARS?", size=110, cor=WHITE, som=None)
    if t > 1.4:   # risco vermelho
        k = ease((t - 1.4) / 0.4)
        ctx.set_source_rgb(1, 0.3, 0.3)
        ctx.set_line_width(14)
        ctx.move_to(260, 560)
        ctx.line_to(260 + 560 * k, 500)
        ctx.stroke()
        core.evento_som("thud", t - 1.4)
    anim.texto_pop(ctx, t - 1.9, ["JUST", "A", "FEW", "DAYS"], 540, 760, size=88, cor=(0.6, 1, 0.6), intervalo=0.15)
    anim.esfera(ctx, 540, 1030, 70, ROSA)


SEGMENTS = [
    Seg(["The gum you're chewing", "is basically food grade plastic."], d_gancho,
        {"title": "HOW IS GUM MADE?"}, tail=0.2),
    Seg(["Gum used to be tree sap, from trees in Central America.", "Today the base is synthetic."], d_arvore,
        {"big": "THEN", "color": SEIVA}, tail=0.2),
    Seg(["The base is melted and kneaded with sugar, softeners and mint."], d_mistura,
        {"big": "MIX", "color": MENTA}, tail=0.2),
    Seg(["Then it's rolled into thin sheets, dusted, and cut into sticks."], d_rolos,
        {"big": "ROLL", "color": ROSA}, tail=0.2),
    Seg(["And no, swallowed gum doesn't stay in you for seven years. It passes in days."], d_mito,
        {"big": "MYTH", "color": (1, 0.6, 0.6)}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Mint gum or fruit gum?", "MINT OR FRUIT?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
