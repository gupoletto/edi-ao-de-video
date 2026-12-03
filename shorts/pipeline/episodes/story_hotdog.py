"""How are hot dogs made? (2D, padrão caprichado, curto). Thu 03/12/2026. Search: "how hot dogs are made" median 188k.

Facts (US-style, USDA / National Hot Dog & Sausage Council descriptions):
- meat trimmings (beef/pork/chicken) are ground very fine with ice (keeps it cold while blending), salt, spices and
  curing agents (sodium nitrite, which keeps the pink color and prevents bacteria) into a smooth batter, an emulsion;
- the batter is pumped into long casings and twisted into links;
- the links are fully cooked (and often smoked) in big ovens, then showered with cold water;
- for "skinless" hot dogs the cellulose casing is peeled off by machine after cooking;
- Americans eat about 7 billion hot dogs between Memorial Day and Labor Day (NHDSC figure); the name "hot dog" was
  popularized in the 1890s-1900s.
Tone: animado -> pop.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import core  # noqa: E402
import personagem as pq  # noqa: E402
from core import W, WHITE, Seg, render, text_center  # noqa: E402

core.MUSICA = "animado"
SALSICHA = (0.88, 0.38, 0.28)
MASSA = (0.95, 0.65, 0.62)
PAO = (0.95, 0.75, 0.42)
MOSTARDA = (1.0, 0.85, 0.15)
KETCHUP = (0.85, 0.10, 0.10)
FUNDO = ((0.95, 0.70, 0.30), (0.55, 0.25, 0.10))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def salsicha(ctx, x, y, comp=360, ang=0.0, cor=SALSICHA, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    ctx.new_path()
    ctx.set_line_width(70)
    ctx.set_line_cap(1)
    ctx.move_to(-comp / 2, 0)
    ctx.line_to(comp / 2, 0)
    ctx.set_source_rgb(*cor)
    ctx.stroke()
    ctx.set_line_width(10)
    ctx.set_source_rgba(1, 1, 1, 0.3)
    ctx.move_to(-comp / 2 + 10, -18)
    ctx.line_to(comp / 2 - 10, -18)
    ctx.stroke()
    ctx.set_line_cap(0)
    ctx.restore()


def hotdog(ctx, x, y, t, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 70, 520)
    ctx.new_path()
    ctx.save()
    ctx.scale(1, 0.45)
    ctx.arc(0, 40, 240, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*PAO)
    ctx.fill()
    salsicha(ctx, 0, -6, 400)
    ctx.set_source_rgb(*MOSTARDA)   # zigue-zague de mostarda
    ctx.set_line_width(12)
    ctx.new_path()
    for i in range(14):
        ctx.line_to(-180 + i * 28, -16 + (14 if i % 2 else -14))
    ctx.stroke()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    hotdog(ctx, 540, 900 + 250 * (1 - entra), t, 1.2)
    anim.contador(ctx, t - 0.1, 540, 520, 7000000000, dur=1.4, fmt="{:,.0f}", size=84, cor=WHITE)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["IN", "ONE", "SUMMER"], 540, 640, size=80, cor=MOSTARDA)


def d_moer(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    anim.sombra_chao(ctx, 540, 1180, 640)
    anim.cilindro(ctx, 540, 740, 500, 400, (0.75, 0.77, 0.82))
    ctx.save()
    ctx.new_path()
    ctx.rectangle(300, 760, 480, 360)
    ctx.clip()
    k = ease(t / 2.5)
    ctx.set_source_rgb(*tuple(a + (b - a) * k for a, b in zip((0.75, 0.25, 0.22), MASSA)))
    ctx.paint()
    for i in range(int(20 * (1 - k))):   # pedaços sumindo
        anim.esfera(ctx, 330 + (i * 61) % 420, 800 + (i * 37) % 300, 22, (0.70, 0.22, 0.20))
    ctx.restore()
    for i in range(10):   # gelo caindo
        f = (t * 1.2 + i * 0.1) % 1.0
        anim.bloco_3d(ctx, 380 + (i * 47) % 300, 600 + f * 150, 26, 26, 8, (0.85, 0.95, 1.0), alpha=0.9)
    anim.texto_pop(ctx, t - 0.3, ["GROUND", "WITH", "ICE"], 540, 520, size=88, cor=WHITE, cor_destaque=(0.7, 0.9, 1),
                   destaque=2)


def d_tripa(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    k = ease((t - 0.3) / 2.0)   # massa enchendo a tripa longa e torcendo em gomos
    ctx.set_source_rgb(0.70, 0.72, 0.78)
    ctx.rectangle(100, 880, 120, 60)
    ctx.fill()
    n = int(5 * k)
    for i in range(n):
        salsicha(ctx, 300 + i * 150, 910, 50, cor=MASSA, s=1.0)
        if i < n - 1:   # torção entre gomos
            ctx.set_source_rgb(0.75, 0.45, 0.40)
            ctx.set_line_width(14)
            ctx.move_to(300 + i * 150 + 60, 910)
            ctx.line_to(300 + i * 150 + 90, 910)
            ctx.stroke()
        core.evento_som("pop", t - 0.3 - (i + 1) * 2.0 / 5)
    anim.texto_pop(ctx, t - 0.3, ["FILL", "&", "TWIST"], 540, 520, size=96, cor=WHITE)


def d_forno(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.35, 0.15, 0.06), (0.10, 0.04, 0.02), bokeh=(1, 0.6, 0.3))
    k = ease(t / 2.5)
    anim.brilho(ctx, 540, 900, 400, (1, 0.5, 0.15), 0.45)
    for r in range(3):   # cortinas de salsichas penduradas no defumador
        for i in range(6):
            x = 230 + i * 125
            y = 730 + r * 130
            salsicha(ctx, x, y, 100, ang=math.pi / 2, cor=tuple(a + (b - a) * k for a, b in zip(MASSA, SALSICHA)),
                     s=0.6)
    anim.fumaca(ctx, t, 540, 700, cor=(0.8, 0.8, 0.8), alpha=0.18)
    anim.texto_pop(ctx, t - 0.3, ["COOKED", "&", "SMOKED"], 540, 520, size=88, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SKIN", "PEELED", "OFF"], 540, 1170, size=66, cor=MOSTARDA)


SEGMENTS = [
    Seg(["Americans eat about seven billion hot dogs", "in just one summer."], d_gancho,
        {"title": "HOW ARE HOT DOGS MADE?"}, tail=0.2),
    Seg(["Meat is ground super fine with ice, salt and spices, until it's a smooth pink paste."], d_moer,
        {"big": "GRIND", "color": (0.7, 0.9, 1.0)}, tail=0.2),
    Seg(["The paste is pumped into long casings and twisted into links."], d_tripa,
        {"big": "LINKS", "color": MASSA}, tail=0.2),
    Seg(["They're cooked and smoked in giant ovens.", "For skinless ones, a machine peels the casing off.",
         "Then they're chilled and packed."],
        d_forno, {"big": "COOK", "color": (1, 0.6, 0.25)}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Mustard or ketchup on your hot dog?", "MUSTARD OR KETCHUP?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
