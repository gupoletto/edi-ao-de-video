"""How are socks made? (2D, padrão caprichado, curto). Sun 13/12/2026. Search: median 262k.

Facts:
- modern socks are knitted as a tube on circular knitting machines; the toe comes off the machine open and is sewn
  ("linked") closed afterwards;
- a circular sock machine knits a sock in a couple of minutes, with hundreds of tiny hooked needles;
- the heel pocket is knitted by the machine switching to back-and-forth knitting for part of the circle;
- some of the oldest known socks are from Roman-era Egypt, about 1,700 years old, knitted-looking (nålbinding) with
  a split toe for sandals (British Museum).
Tone: cozy -> lofi.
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
LA = (0.90, 0.30, 0.30)
LISTRA = (0.98, 0.95, 0.88)
METAL = (0.70, 0.72, 0.78)
EGITO = (0.95, 0.55, 0.25)
FUNDO = ((0.35, 0.45, 0.70), (0.08, 0.12, 0.25))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def meia(ctx, x, y, s=1.0, cor=LA, aberta=False, dedao=False):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.new_path()   # cano + pé em L
    ctx.move_to(-60, -220)
    ctx.line_to(60, -220)
    ctx.line_to(60, 20)
    ctx.curve_to(60, 40, 80, 60, 120, 60)
    ctx.line_to(200, 60)
    ctx.curve_to(250, 60, 250, 160, 200, 160)
    ctx.line_to(-10, 160)
    ctx.curve_to(-60, 160, -60, 120, -60, 80)
    ctx.close_path()
    ctx.set_source_rgb(*cor)
    ctx.fill()
    ctx.set_source_rgb(*LISTRA)
    for k in range(3):
        ctx.rectangle(-60, -200 + k * 45, 120, 18)
    ctx.fill()
    if aberta:   # ponta aberta
        ctx.set_source_rgb(0.12, 0.08, 0.08)
        ctx.save()
        ctx.translate(232, 110)
        ctx.scale(0.3, 1)
        ctx.new_path()
        ctx.arc(0, 0, 45, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
    if dedao:   # dedão separado (meia egípcia)
        ctx.set_source_rgb(0.12, 0.08, 0.08)
        ctx.set_line_width(8)
        ctx.move_to(200, 70)
        ctx.line_to(170, 120)
        ctx.stroke()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    meia(ctx, 440, 950 + 250 * (1 - entra), 1.3, aberta=t > m1)
    anim.texto_pop(ctx, t - 0.3, ["EVERY", "SOCK", "STARTS..."], 540, 470, size=70, cor=WHITE, intervalo=0.14)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["OPEN", "ENDED"], 540, 600, size=100, cor=(1, 0.9, 0.5))


def d_maquina(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    ctx.new_path()   # cilindro de agulhas visto de cima
    ctx.arc(540, 880, 220, 0, 2 * math.pi)
    ctx.set_source_rgb(*METAL)
    ctx.fill()
    for i in range(48):
        a = i * 2 * math.pi / 48 + t * 3
        sobe = 12 * (0.5 + 0.5 * math.sin(a * 3 - t * 12))
        ctx.set_source_rgb(0.45, 0.47, 0.52)
        ctx.set_line_width(5)
        ctx.move_to(540 + 200 * math.cos(a), 880 + 200 * math.sin(a))
        ctx.line_to(540 + (215 + sobe) * math.cos(a), 880 + (215 + sobe) * math.sin(a))
        ctx.stroke()
    k = ease((t - 0.5) / 2.0)   # tubo de malha descendo do meio
    ctx.set_source_rgb(*LA)
    ctx.rectangle(470, 880, 140, 360 * k)
    ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["HUNDREDS", "OF", "NEEDLES"], 540, 470, size=66, cor=WHITE, intervalo=0.12)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["KNIT", "IN", "A", "CIRCLE"], 540, 600, size=74, cor=(1, 0.9, 0.5),
                       intervalo=0.1)


def d_calcanhar(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    k = ease((t - 0.3) / 1.5)
    meia(ctx, 440, 980, 1.2, aberta=True)
    anim.anel_destaque(ctx, t - 0.8, 470 - 15, 1100, 90, cor=(1, 0.9, 0.5))
    anim.texto_pop(ctx, t - 0.3, ["HEEL", "POCKET"], 540, 470, size=100, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["BACK", "&", "FORTH"], 540, 600, size=84, cor=(1, 0.9, 0.5))


def d_costura(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    fecha = ease((t - 0.6) / 1.2)
    meia(ctx, 440, 980, 1.2, aberta=fecha < 1)
    ctx.set_source_rgb(*LISTRA)   # costura fechando a ponta
    ctx.set_line_width(6)
    ctx.set_dash([12, 8])
    ctx.move_to(440 + 232 * 1.2 * 0.95, 980 + 50 * 1.2)
    ctx.line_to(440 + 232 * 1.2 * 0.95, 980 + (50 + 120 * fecha) * 1.2)
    ctx.stroke()
    ctx.set_dash([])
    anim.texto_pop(ctx, t - 0.3, ["TOE", "SEWN", "SHUT"], 540, 470, size=96, cor=WHITE)
    if len(s.items) > 1:
        anim.contador(ctx, t - s.mark(1), 540, 600, 2, dur=0.5, fmt="{:.0f}", sufixo=" MINUTES A SOCK", size=66,
                      cor=(1, 0.9, 0.5), som=None)


def d_egito(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.85, 0.65, 0.35), (0.40, 0.22, 0.08), bokeh=(1, 0.9, 0.7))
    meia(ctx, 440, 980, 1.1, cor=EGITO, dedao=True)
    anim.contador(ctx, t - 0.3, 540, 470, 1700, dur=1.0, fmt="{:,.0f}", sufixo=" YEARS OLD", size=90, cor=WHITE,
                  som=None)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["MADE", "FOR", "SANDALS"], 540, 600, size=80, cor=(1, 0.95, 0.7))


SEGMENTS = [
    Seg(["Every single sock you own started out", "open at both ends."], d_gancho, {"title": "HOW ARE SOCKS MADE?"},
        tail=0.2),
    Seg(["A machine with hundreds of tiny needles", "knits it in a circle, like a tube."], d_maquina,
        {"big": "KNIT", "color": WHITE}, tail=0.2),
    Seg(["For the heel, the machine switches", "to knitting back and forth."], d_calcanhar,
        {"big": "HEEL", "color": (1, 0.9, 0.5)}, tail=0.2),
    Seg(["Then the open toe is sewn shut.", "A sock takes about two minutes."], d_costura,
        {"big": "SEW", "color": WHITE}, tail=0.2),
    Seg(["Some of the oldest socks are seventeen hundred years old,", "with a split toe for sandals."], d_egito,
        {"big": "ANCIENT", "color": (1, 0.95, 0.7)}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Socks with sandals: yes or no?", "YES OR NO?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
