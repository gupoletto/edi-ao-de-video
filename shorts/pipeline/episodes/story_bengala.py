"""How are candy canes made? (2D, padrão caprichado, curto). Tue 01/12/2026.
Search 01/12: "how candy canes are made" median 162k.

Facts:
- a popular story says candy canes began in 1670 when a choirmaster in Cologne bent sugar sticks into shepherd's
  crooks to keep children quiet during the long Christmas service (historians call it a legend; said as legend);
- the first candy canes were plain white; red stripes became common around 1900;
- method: sugar and corn syrup are cooked to the hard-crack stage (~150 C), poured onto a cooling table, peppermint
  is added, the white part is "pulled" (stretched and folded) to trap air, which makes it opaque white;
- a red-colored batch is laid as stripes on the white log, the log is rolled and stretched into a long thin rope,
  twisted, cut, and the end is bent into the hook; the bend was done by hand until a priest-inventor's machine
  (Bob McCormack's company with Gregory Keller's machine, 1950s) automated it.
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
VERM = (0.88, 0.10, 0.15)
BRANCO = (0.98, 0.97, 0.95)
CALDA = (1.0, 0.80, 0.45)
MENTA = (0.55, 0.95, 0.80)
FUNDO = ((0.12, 0.35, 0.22), (0.03, 0.10, 0.06))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def bengala(ctx, x, y, s=1.0, ang=0.0, listras=True, curva=1.0):
    """Bengala doce: haste + gancho, listras diagonais vermelhas."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(0, 260)
    ctx.line_to(0, -120)
    if curva > 0:
        ctx.arc_negative(-70, -120, 70, 0, -math.pi * curva)
    ctx.set_line_width(40)
    ctx.set_line_cap(1)
    ctx.set_source_rgb(*BRANCO)
    ctx.stroke_preserve()
    if listras:
        ctx.set_source_rgb(*VERM)
        ctx.set_line_width(40)
        ctx.set_dash([22, 22])
        ctx.stroke()
        ctx.set_dash([])
    ctx.new_path()
    ctx.set_line_cap(0)
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    bengala(ctx, 590, 800 + 250 * (1 - entra), 1.3, 0.15 * math.sin(t * 2), listras=t > m1)
    if t > m1:
        anim.estouro(ctx, t - m1, 560, 800, cor=VERM, r0=150, r1=300)
        anim.texto_pop(ctx, t - m1, ["STRIPES", "CAME", "LATER"], 540, 540, size=80, cor=WHITE, cor_destaque=VERM,
                       destaque=0)
    else:
        anim.texto_pop(ctx, t - 0.3, ["ALL", "WHITE"], 540, 540, size=100, cor=WHITE)


def d_lenda(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.25, 0.18, 0.30), (0.06, 0.04, 0.08), bokeh=(1, 0.85, 0.5))
    for i in range(5):   # vitral / velas da igreja
        x = 200 + i * 170
        anim.brilho(ctx, x, 900, 80, (1, 0.75, 0.35), 0.7)
        ctx.set_source_rgb(0.95, 0.92, 0.85)
        ctx.rectangle(x - 10, 920, 20, 120)
        ctx.fill()
    bengala(ctx, 540, 950, 0.9, 0.0, listras=False, curva=ease((t - 0.8) / 0.8))
    anim.contador(ctx, t - 0.3, 540, 540, 1670, ini=2026, dur=1.0, fmt="{:.0f}", size=100, cor=WHITE, som=None)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["LEGEND"], 540, 670, size=80, cor=(1, 0.85, 0.5))


def d_calda(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.35, 0.18, 0.06), (0.10, 0.05, 0.02), bokeh=(1, 0.6, 0.3))
    anim.sombra_chao(ctx, 540, 1180, 700)
    anim.bloco_3d(ctx, 170, 1000, 740, 140, 50, (0.55, 0.57, 0.62))   # mesa de resfriamento
    k = ease(t / 2.0)
    ctx.save()   # calda se espalhando
    ctx.translate(540, 1000)
    ctx.scale(1, 0.25)
    ctx.new_path()
    ctx.arc(0, 0, 60 + 280 * k, 0, 2 * math.pi)
    ctx.set_source_rgb(*CALDA)
    ctx.fill()
    ctx.restore()
    ctx.set_source_rgb(*CALDA)   # jorro
    ctx.rectangle(525, 640, 30, 360 * (1 - ease((t - 1.6) / 0.5)))
    ctx.fill()
    anim.contador(ctx, t - 0.3, 540, 540, 150, dur=1.0, sufixo=" °C", size=100, cor=(1, 0.6, 0.25))
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["+", "PEPPERMINT"], 540, 670, size=78, cor=MENTA)


def d_puxar(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    k = 0.5 + 0.5 * math.sin(t * 3)   # massa sendo esticada e dobrada num gancho
    branco = ease(t / 3.0)
    cor = tuple(a + (b - a) * branco for a, b in zip(CALDA, BRANCO))
    ctx.set_source_rgb(0.55, 0.57, 0.62)
    ctx.set_line_width(14)
    ctx.move_to(540, 600)
    ctx.line_to(540, 720)
    ctx.stroke()
    ctx.set_source_rgb(*cor)
    ctx.set_line_width(70)
    ctx.set_line_cap(1)
    ctx.move_to(540, 720)
    ctx.curve_to(400 - 120 * k, 880, 400 - 120 * k, 1050, 540, 1050 + 60 * k)
    ctx.curve_to(680 + 120 * k, 1050, 680 + 120 * k, 880, 540, 720)
    ctx.stroke()
    ctx.set_line_cap(0)
    for i in range(int(30 * branco)):   # ar entrando
        ctx.new_path()
        ctx.arc(470 + (i * 53) % 140, 800 + (i * 37) % 240, 4, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.9)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["PULLED", "=", "WHITE"], 540, 520, size=88, cor=WHITE)


def d_corda(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    off = (t * 200) % 44   # corda listrada correndo e sendo cortada
    ctx.save()
    ctx.rectangle(0, 820, 620, 40)
    ctx.clip()
    ctx.set_source_rgb(*BRANCO)
    ctx.paint()
    ctx.set_source_rgb(*VERM)
    for i in range(-2, 20):
        x = i * 44 + off
        ctx.move_to(x, 860)
        ctx.line_to(x + 22, 820)
        ctx.line_to(x + 36, 820)
        ctx.line_to(x + 14, 860)
        ctx.close_path()
        ctx.fill()
    ctx.restore()
    faca = abs(math.sin(t * 4))
    ctx.set_source_rgb(0.82, 0.84, 0.88)
    ctx.rectangle(630, 720 + 90 * faca, 12, 140)
    ctx.fill()
    for i in range(4):   # bengalas prontas, dobrando
        x = 700 + i * 95
        bengala(ctx, x, 1010, 0.4, 0.0, curva=ease((t - 0.5 - i * 0.3) / 0.5))
    anim.texto_pop(ctx, t - 0.3, ["TWIST,", "CUT,", "BEND"], 540, 540, size=86, cor=WHITE, intervalo=0.25)


SEGMENTS = [
    Seg(["The first candy canes", "had no red stripes at all."], d_gancho,
        {"title": "HOW ARE CANDY CANES MADE?"}, tail=0.2),
    Seg(["Legend says a choirmaster bent sugar sticks into hooks in sixteen seventy,", "to keep kids quiet in church."],
        d_lenda, {"big": "THE LEGEND", "color": (1, 0.85, 0.5)}, tail=0.2),
    Seg(["Sugar and corn syrup are boiled very hot and poured on a cooling table.", "Then comes the peppermint."],
        d_calda, {"big": "COOK", "color": CALDA}, tail=0.2),
    Seg(["The candy is pulled and folded again and again. Trapped air turns it white."], d_puxar,
        {"big": "PULL", "color": WHITE}, tail=0.2),
    Seg(["Red stripes are laid on, and the log is stretched into a thin rope, twisted, cut, and bent into a hook."],
        d_corda, {"big": "SHAPE", "color": VERM}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Do you eat the hook first?", "HOOK FIRST?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
