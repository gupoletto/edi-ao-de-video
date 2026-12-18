"""How are pens made? (2D, padrão caprichado, curto, objeto). Fri 18/12/2026. Search: median 83k.

Facts:
- the hole in many pen caps (e.g. BIC) is a safety feature: if a child swallows the cap, air can still pass through
  (safety standard ISO 11540 for vented caps);
- the ballpoint was patented in 1938 by László Bíró, a Hungarian journalist inspired by quick-drying newspaper ink;
- the tip holds a tiny hard ball (about 1 mm, often tungsten carbide) that rolls thick ink onto the paper;
- barrel and cap are injection-molded plastic; the refill tube is filled with ink.
Tone: playful object -> animado.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import core  # noqa: E402
import personagem as pq  # noqa: E402
from core import Seg, WHITE, render  # noqa: E402

core.MUSICA = "animado"
AZUL = (0.15, 0.35, 0.85)
CORPO = (0.92, 0.94, 0.98)
METAL = (0.78, 0.80, 0.86)
AMARELO = (1.0, 0.85, 0.25)
FUNDO = ((0.35, 0.55, 0.95), (0.05, 0.10, 0.30))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def caneta(ctx, x, y, s=1.0, ang=0.0, tampa=True, tinta=1.0):
    """Caneta deitada (ponta à direita), centro em (x, y)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    ctx.set_source_rgba(*CORPO, 0.85)   # corpo transparente
    ctx.rectangle(-300, -28, 520, 56)
    ctx.fill()
    ctx.set_source_rgb(*AZUL)   # carga de tinta
    ctx.rectangle(-290, -8, 500 * tinta, 16)
    ctx.fill()
    ctx.new_path()   # ponta
    ctx.move_to(220, -28)
    ctx.line_to(300, -6)
    ctx.line_to(300, 6)
    ctx.line_to(220, 28)
    ctx.close_path()
    ctx.set_source_rgb(*METAL)
    ctx.fill()
    if tampa:
        ctx.set_source_rgb(*AZUL)
        ctx.rectangle(160, -36, 170, 72)
        ctx.fill()
        ctx.set_source_rgb(0.05, 0.08, 0.2)   # furo
        ctx.new_path()
        ctx.arc(318, 0, 12, 0, 2 * math.pi)
        ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)
    entra = ease(t / 0.5)
    caneta(ctx, 470, 980 + 250 * (1 - entra), 1.2)
    anim.texto_pop(ctx, t - 0.3, ["THE", "HOLE..."], 540, 470, size=96, cor=WHITE, intervalo=0.16)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SAVES", "LIVES"], 540, 600, size=100, cor=AMARELO, intervalo=0.14)
        anim.anel_destaque(ctx, t - s.mark(1), 470 + 318 * 1.2, 980, 70, cor=AMARELO)


def d_ar(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.95, 0.55, 0.45), (0.30, 0.08, 0.10), bokeh=AMARELO)
    ctx.save()   # tampa grande vista de frente
    ctx.translate(540, 980)
    ctx.set_source_rgb(*AZUL)
    ctx.rectangle(-160, -260, 320, 520)
    ctx.fill()
    ctx.set_source_rgb(0.05, 0.08, 0.2)
    ctx.new_path()
    ctx.arc(0, -200, 40, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()
    for i in range(6):   # ar passando pelo furo
        f = (t * 1.3 + i / 6) % 1.0
        ctx.new_path()
        ctx.arc(540, 780 - f * 110, 12 + 8 * f, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - f))
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["SWALLOWED?"], 540, 470, size=96, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["AIR", "GETS", "THROUGH"], 540, 600, size=80, cor=AMARELO,
                       intervalo=0.12)


def d_jornal(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.60, 0.55, 0.45), (0.15, 0.12, 0.08), bokeh=AMARELO)
    anim.contador(ctx, t - 0.3, 540, 470, 1938, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    ctx.set_source_rgb(0.95, 0.93, 0.86)   # jornal
    ctx.rectangle(240, 760, 600, 460)
    ctx.fill()
    for i in range(8):
        ctx.set_source_rgb(0.35, 0.35, 0.35)
        ctx.rectangle(280, 800 + i * 50, 520 * (0.6 + 0.4 * ((i * 37) % 10) / 10), 18)
        ctx.fill()
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["NEWSPAPER", "INK"], 540, 600, size=80, cor=AMARELO, intervalo=0.14)


def d_bolinha(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)
    ctx.save()   # ponta em zoom
    ctx.translate(540, 900)
    ctx.new_path()
    ctx.move_to(-260, -240)
    ctx.line_to(-40, 160)
    ctx.line_to(40, 160)
    ctx.line_to(260, -240)
    ctx.close_path()
    ctx.set_source_rgb(*METAL)
    ctx.fill()
    ctx.restore()
    gira = t * 6
    anim.esfera(ctx, 540, 1080, 70, (0.55, 0.58, 0.65))
    ctx.new_path()
    ctx.move_to(540 + 50 * math.cos(gira), 1080 + 50 * math.sin(gira))
    ctx.line_to(540 - 50 * math.cos(gira), 1080 - 50 * math.sin(gira))
    ctx.set_source_rgba(1, 1, 1, 0.6)
    ctx.set_line_width(6)
    ctx.stroke()
    w = 430 * ease((t - 0.6) / 1.6)   # risco de tinta no papel
    ctx.set_source_rgb(*AZUL)
    ctx.rectangle(540 - w, 1150, w, 14)
    ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["TINY", "BALL"], 540, 470, size=100, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["ROLLS", "THE INK"], 540, 600, size=86, cor=AMARELO, intervalo=0.14)


def d_fabrica(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)
    for i in range(4):   # canetas saindo em fila
        x = ((t * 260 + i * 300) % 1200) - 60
        caneta(ctx, x, 900 + i * 90, 0.55, tinta=ease((t - 0.3 * i) / 1.0))
    anim.texto_pop(ctx, t - 0.3, ["FILLED", "WITH INK"], 540, 470, size=90, cor=WHITE, intervalo=0.14)


SEGMENTS = [
    Seg(["The hole in your pen cap", "is there to save lives."], d_gancho, {"title": "MAKING PENS"}, tail=0.2),
    Seg(["If someone swallows the cap,", "air can still get through."], d_ar, {"big": "SAFETY", "color": WHITE},
        tail=0.2),
    Seg(["The ballpoint was invented in nineteen thirty-eight", "by a journalist who loved newspaper ink."], d_jornal,
        {"big": "THE IDEA", "color": AMARELO}, tail=0.2),
    Seg(["At the tip, a tiny metal ball", "rolls the ink onto the paper."], d_bolinha,
        {"big": "THE TIP", "color": WHITE}, tail=0.2),
    Seg(["Plastic bodies are molded,", "then each tube is filled with thick ink and capped."], d_fabrica,
        {"big": "FACTORY", "color": AMARELO}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Be honest: do you chew your pen caps?", "CHEWER?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
