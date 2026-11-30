"""How are donuts made? (2D, padrão caprichado, curto). Mon 30/11/2026. Search 30/11: "how donuts are made" median 756k.

Facts:
- the hole: a popular story credits sea captain Hanson Gregory (1847) with punching the center out because fried
  dough stayed raw in the middle; the hole lets hot oil reach the center so the whole ring cooks evenly;
- yeast donuts: dough is mixed, rolled, cut into rings, then proofed (left to rise) in a warm, humid cabinet;
- fried in oil around 175-190 C, roughly a minute per side, flipped once;
- glazed on a conveyor that runs them under a "waterfall" of sugar glaze;
- the pale white stripe around a yeast donut's middle is where it floated: that band sat above the oil.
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
DOURADO = (0.88, 0.58, 0.25)
MASSA = (0.97, 0.88, 0.68)
GLACE = (1.0, 0.98, 0.94)
ROSA = (1.0, 0.55, 0.72)
OLEO = (1.0, 0.72, 0.22)
AMAR = (1.0, 0.86, 0.35)
FUNDO = ((0.98, 0.62, 0.72), (0.55, 0.20, 0.35))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def donut(ctx, x, y, r, cor=DOURADO, cobertura=None, furo=True, faixa=False, granulado=False, cor_furo=None):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, 0.62)
    anim.sombra_chao(ctx, 0, r * 0.75, r * 2.2)
    anim.esfera(ctx, 0, 0, r, cor)
    if faixa:
        ctx.new_path()
        ctx.arc(0, 0, r * 0.98, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 0.95, 0.82, 0.8)
        ctx.set_line_width(r * 0.14)
        ctx.stroke()
    if cobertura:
        ctx.new_path()
        for k in range(41):   # borda ondulada da cobertura
            a = k / 40 * 2 * math.pi
            rr = r * (0.86 + 0.05 * math.sin(a * 7))
            ctx.line_to(rr * math.cos(a), rr * math.sin(a))
        ctx.close_path()
        ctx.set_source_rgb(*cobertura)
        ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.45)
        ctx.new_path()
        ctx.arc(-r * 0.3, -r * 0.35, r * 0.2, 3.3, 5.0)
        ctx.set_line_width(r * 0.08)
        ctx.stroke()
    if granulado:
        cores = [(0.3, 0.7, 1.0), (1, 0.9, 0.3), (0.4, 0.9, 0.5), (1, 1, 1)]
        for i in range(22):
            a = i * 0.29
            rr = r * (0.5 + 0.3 * ((i * 37 % 10) / 10))
            ctx.save()
            ctx.translate(rr * math.cos(a), rr * math.sin(a))
            ctx.rotate(i)
            ctx.set_source_rgb(*cores[i % 4])
            ctx.rectangle(-9, -3, 18, 6)
            ctx.fill()
            ctx.restore()
    if furo and cor_furo:   # furo pintado com a cor do que está atrás, com borda de sombra
        ctx.new_path()
        ctx.arc(0, 0, r * 0.36, 0, 2 * math.pi)
        ctx.set_source_rgb(*cor_furo)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.35, 0.22, 0.10, 0.6)
        ctx.set_line_width(r * 0.06)
        ctx.stroke()
    elif furo:
        ctx.new_path()
        ctx.arc(0, 0, r * 0.3, 0, 2 * math.pi)
        ctx.set_operator(0)   # CLEAR: furo de verdade
        ctx.fill()
        ctx.set_operator(2)   # OVER
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    ctx.push_group()
    donut(ctx, 540, 900 + 280 * (1 - entra), 230, cobertura=ROSA, granulado=True, furo=t > m1)
    ctx.pop_group_to_source()
    ctx.paint()
    anim.texto_pop(ctx, t - 0.3, ["WHY", "THE", "HOLE?"], 540, 520, size=100, cor=WHITE)
    if t > m1:
        anim.anel_destaque(ctx, t - m1, 540, 900, 90, cor=AMAR)
        anim.estouro(ctx, t - m1, 540, 900, cor=AMAR, r0=80, r1=180)


def d_cru(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.18, 0.10), (0.08, 0.04, 0.02), bokeh=OLEO)
    # bolo de massa sem furo cortado ao meio: centro cru
    ctx.save()
    ctx.translate(540, 920)
    anim.sombra_chao(ctx, 0, 180, 560)
    ctx.new_path()
    ctx.save()
    ctx.scale(1.5, 0.75)
    ctx.arc(0, 0, 180, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*DOURADO)
    ctx.fill()
    ctx.new_path()
    ctx.save()
    ctx.scale(1.5, 0.75)
    ctx.arc(0, 0, 120 * ease((t - 0.6) / 0.6), 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*MASSA)
    ctx.fill()
    ctx.restore()
    anim.texto_pop(ctx, t - 0.8, ["RAW", "MIDDLE"], 540, 540, size=100, cor=(1, 0.5, 0.45))
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["HOLE", "=", "EVEN", "COOKING"], 540, 680, size=64, cor=AMAR, intervalo=0.15)


def d_massa(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    ctx.set_source_rgb(*MASSA)   # massa aberta
    ctx.rectangle(140, 820, 800, 320)
    ctx.fill()
    n = min(6, int(t / 0.4))
    for i in range(6):   # cortador saindo argolas
        x = 230 + (i % 3) * 300
        y = 900 + (i // 3) * 160
        if i < n:
            core.evento_som("pop", t - 0.4 * (i + 1))
            sobe = min(1.0, (t - 0.4 * (i + 1)) * 2)
            ctx.push_group()
            donut(ctx, x, y - 30 * sobe, 80, cor=(0.90, 0.74, 0.48), cor_furo=MASSA)
            ctx.pop_group_to_source()
            ctx.paint()
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["RISE"], 540, 560, size=110, cor=WHITE)


def d_frita(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.35, 0.20, 0.06), (0.10, 0.05, 0.02), bokeh=OLEO)
    anim.sombra_chao(ctx, 540, 1180, 760)
    anim.bloco_3d(ctx, 170, 950, 740, 200, 50, (0.45, 0.47, 0.52))
    ctx.set_source_rgb(*OLEO)
    ctx.rectangle(190, 970, 700, 60)
    ctx.fill()
    vira = ease((t - 2.0) / 0.4)
    for i in range(3):
        x = 300 + i * 240
        ctx.push_group()
        ctx.save()
        ctx.translate(x, 960)
        ctx.scale(1, max(0.05, abs(1 - 2 * vira)))
        donut(ctx, 0, 0, 90, cor=DOURADO if vira > 0.5 else (0.95, 0.80, 0.55), faixa=vira > 0.5)
        ctx.restore()
        ctx.pop_group_to_source()
        ctx.paint()
    anim.bolhas(ctx, t, 200, 880, 930, 1030, n=40, r=6, alpha=0.8)
    anim.contador(ctx, t - 0.2, 540, 560, 185, dur=1.0, sufixo=" °C", size=100, cor=OLEO)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["THE", "WHITE", "STRIPE"], 540, 680, size=74, cor=GLACE)
        anim.anel_destaque(ctx, t - s.mark(1) - 0.3, 540, 960, 110, cor=AMAR)


def d_glace(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    ctx.set_source_rgba(*GLACE, 0.9)   # cascata de glacê
    ctx.rectangle(440, 600, 200, 400)
    ctx.fill()
    for i in range(20):
        f = (t * 2 + i * 0.05) % 1.0
        ctx.new_path()
        ctx.arc(450 + (i * 37) % 180, 600 + f * 400, 6, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.8)
        ctx.fill()
    ctx.set_source_rgb(0.25, 0.27, 0.30)
    ctx.rectangle(0, 1080, W, 22)
    ctx.fill()
    for i in range(6):
        x = -120 + ((t * 200 + i * 220) % 1300)
        ctx.push_group()
        donut(ctx, x, 1040, 85, cobertura=GLACE if x > 540 else None)
        ctx.pop_group_to_source()
        ctx.paint()
    anim.texto_pop(ctx, t - 0.3, ["SUGAR", "WATERFALL"], 540, 520, size=90, cor=WHITE)


SEGMENTS = [
    Seg(["Why do donuts have a hole?", "It's not for looks."], d_gancho,
        {"title": "HOW ARE DONUTS MADE?"}, tail=0.2),
    Seg(["Without it, the middle stays raw while the outside burns.", "The hole lets the hot oil cook it evenly."],
        d_cru, {"big": "THE REASON", "color": AMAR}, tail=0.2),
    Seg(["The dough is rolled, cut into rings,", "and left to rise in a warm, steamy cabinet."], d_massa,
        {"big": "CUT", "color": MASSA}, tail=0.2),
    Seg(["Then they float in hot oil and get flipped once.", "That pale stripe around the middle? It's the part that stayed above the oil."],
        d_frita, {"big": "FRY", "color": OLEO}, tail=0.2),
    Seg(["Last, they ride under a waterfall of sugar glaze."], d_glace,
        {"big": "GLAZE", "color": GLACE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Glazed or sprinkles?", "GLAZED OR SPRINKLES?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
