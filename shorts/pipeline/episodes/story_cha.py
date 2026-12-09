"""How is tea made? (2D, padrão caprichado, curto). Wed 09/12/2026. Search: median 305k.

Facts:
- green, black, white and oolong tea all come from the same plant, Camellia sinensis; the difference is processing,
  mainly how much the leaves are allowed to oxidize (black = fully oxidized, green = heated early to stop it);
- process: young leaves (top two leaves and a bud) are plucked, withered, rolled (which breaks the cells), oxidized
  or not, then dried;
- the tea bag: the popular story says a New York merchant (Thomas Sullivan, ~1908) sent samples in small silk bags
  and customers dunked them whole (said as "the story goes").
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
VERDE = (0.35, 0.70, 0.30)
ESCURO = (0.30, 0.15, 0.08)
CHA_V = (0.70, 0.80, 0.35)
CHA_P = (0.65, 0.30, 0.10)
FUNDO = ((0.35, 0.60, 0.40), (0.08, 0.20, 0.12))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def folha(ctx, x, y, s=1.0, ang=0.0, cor=VERDE):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(0, -80)
    ctx.curve_to(50, -40, 50, 40, 0, 80)
    ctx.curve_to(-50, 40, -50, -40, 0, -80)
    ctx.set_source_rgb(*cor)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.35)
    ctx.set_line_width(4)
    ctx.move_to(0, -70)
    ctx.line_to(0, 70)
    ctx.stroke()
    ctx.restore()


def xicara(ctx, x, y, cor, s=1.0, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 110, 300)
    ctx.new_path()
    ctx.move_to(-130, -60)
    ctx.line_to(130, -60)
    ctx.curve_to(120, 60, 60, 100, 0, 100)
    ctx.curve_to(-60, 100, -120, 60, -130, -60)
    ctx.set_source_rgb(1, 1, 1)
    ctx.fill()
    ctx.save()
    ctx.translate(0, -60)
    ctx.scale(125, 22)
    ctx.new_path()
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*cor)
    ctx.fill()
    ctx.set_source_rgb(1, 1, 1)
    ctx.set_line_width(18)
    ctx.new_path()
    ctx.arc(140, 0, 40, -1.3, 1.3)
    ctx.stroke()
    ctx.restore()
    anim.fumaca(ctx, t, x, y - 80 * s, cor=(1, 1, 1), alpha=0.18)


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    xicara(ctx, 330, 980 + 250 * (1 - entra), CHA_V, 1.0, t)
    xicara(ctx, 750, 980 + 250 * (1 - entra), CHA_P, 1.0, t)
    if t > m1:
        folha(ctx, 540, 760, 1.2 * min(1.0, anim.mola(t - m1, 0.5) + 0.001), ang=0.3)
    anim.texto_pop(ctx, t - 0.3, ["GREEN", "&", "BLACK", "TEA"], 540, 470, size=86, cor=WHITE, intervalo=0.12)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["SAME", "PLANT"], 540, 600, size=100, cor=(1, 0.9, 0.4))


def d_colheita(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.70, 0.95), (0.15, 0.35, 0.60), bokeh=(1, 1, 1))
    for r in range(3):   # fileiras de arbustos
        for i in range(6):
            x = 150 + i * 160 + (r % 2) * 80
            y = 900 + r * 130
            anim.esfera(ctx, x, y, 80, tuple(c * (0.8 + 0.1 * r) for c in VERDE))
    k = ease((t - 0.5) / 1.0)   # duas folhas e um broto subindo
    for j, dx in enumerate((-40, 0, 40)):
        folha(ctx, 540 + dx, 860 - 180 * k, 0.5 if j != 1 else 0.35, ang=dx * 0.01, cor=(0.5, 0.85, 0.35))
    anim.texto_pop(ctx, t - 0.3, ["TWO", "LEAVES", "&", "A", "BUD"], 540, 480, size=80, cor=WHITE,
                   intervalo=0.12)


def d_enrola(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    for i in range(10):   # folhas murchando e enrolando
        k = ease((t - 0.3) / 2.0)
        x = 200 + (i % 5) * 170
        y = 820 + (i // 5) * 220
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(1 - 0.6 * k, 1 - 0.3 * k)
        folha(ctx, 0, 0, 1.5, ang=t * 0.5 * k + i)
        ctx.restore()
    anim.texto_pop(ctx, t - 0.3, ["WILTED", "&", "ROLLED"], 540, 480, size=92, cor=WHITE)


def d_oxida(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    k = ease((t - 0.4) / 2.2)
    folha(ctx, 330, 920, 1.6, ang=-0.3, cor=VERDE)   # esquerda: aquecida cedo, fica verde
    anim.brilho(ctx, 330, 920, 150, (1, 0.5, 0.2), 0.35)
    folha(ctx, 750, 920, 1.6, ang=0.3, cor=tuple(a + (b - a) * k for a, b in zip(VERDE, ESCURO)))
    text_center(ctx, "HEATED", 330, 1180, 56, color=WHITE)
    text_center(ctx, "OXIDIZED", 750, 1180, 56, color=WHITE)
    anim.texto_pop(ctx, t - 0.3, ["GREEN", "VS", "BLACK"], 540, 480, size=96, cor=WHITE)


def d_saquinho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.9))
    xicara(ctx, 540, 1040, tuple(a + (b - a) * ease((t - 1.2) / 1.5) for a, b in zip((0.95, 0.95, 0.9), CHA_P)),
           1.2, t)
    y = 620 + 300 * ease((t - 0.3) / 0.9)   # saquinho de seda descendo
    ctx.set_source_rgb(0.9, 0.9, 0.85)
    ctx.set_line_width(4)
    ctx.move_to(540, 560)
    ctx.line_to(540, y - 60)
    ctx.stroke()
    ctx.set_source_rgba(0.98, 0.96, 0.90, 0.95)
    ctx.rectangle(490, y - 60, 100, 120)
    ctx.fill()
    anim.contador(ctx, t - 0.3, 540, 470, 1908, ini=2026, dur=0.9, fmt="{:.0f}", size=100, cor=WHITE, som=None)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["HAPPY", "ACCIDENT"], 540, 590, size=80, cor=(1, 0.9, 0.4))


SEGMENTS = [
    Seg(["Green tea and black tea", "come from the exact same plant."], d_gancho, {"title": "HOW IS TEA MADE?"},
        tail=0.2),
    Seg(["Pickers take just the top two leaves and a bud,", "the softest part."], d_colheita,
        {"big": "PICK", "color": WHITE}, tail=0.2),
    Seg(["The leaves are wilted, then rolled to break them open."], d_enrola,
        {"big": "ROLL", "color": VERDE}, tail=0.2),
    Seg(["Heat them right away, you get green tea.", "Let them darken in the air, black tea."], d_oxida,
        {"big": "THE TRICK", "color": (1, 0.9, 0.4)}, tail=0.2),
    Seg(["The story goes, tea bags began around nineteen oh eight,", "when samples sent in silk bags got dunked."],
        d_saquinho, {"big": "TEA BAG", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Green tea or black tea?", "GREEN OR BLACK?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
