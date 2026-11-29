"""How are marshmallows made? (2D, padrão caprichado, curto). Sun 29/11/2026. Search 29/11: median 479k.

Facts:
- marshmallows are named after a plant, the marsh mallow (Althaea officinalis), which grows in marshes;
- ancient Egyptians mixed the plant's sap with honey as a treat; 1800s French confectioners whipped the root's gooey
  sap with sugar; later gelatin replaced the root;
- today: sugar and corn syrup are cooked into a hot syrup (around 115-120 C), mixed with gelatin, and whipped with
  air until it roughly doubles in volume;
- the fluffy mix is pushed out in long ropes, dusted with cornstarch so it doesn't stick, and cut into pieces.
Tone: fun -> alegre? Use "calmo" -> lofi for variety.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import core  # noqa: E402
import personagem as pq  # noqa: E402
from core import W, WHITE, Seg, render, text_center  # noqa: E402

core.MUSICA = "calmo"   # -> lofi
BRANCO = (0.99, 0.98, 0.96)
ROSA = (1.0, 0.80, 0.88)
VERDE = (0.30, 0.62, 0.32)
FLOR = (0.95, 0.75, 0.88)
AMAR = (1.0, 0.85, 0.35)
FUNDO = ((0.45, 0.62, 0.78), (0.12, 0.20, 0.30))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def marsh(ctx, x, y, r, cor=BRANCO, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    anim.sombra_chao(ctx, 0, r * 0.9, r * 2.0)
    anim.cilindro(ctx, 0, -r * 0.6, r * 1.6, r * 1.3, cor)
    ctx.restore()


def planta(ctx, x, y, t, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.set_source_rgb(*VERDE)
    ctx.set_line_width(10)
    ctx.move_to(0, 0)
    ctx.curve_to(10 * math.sin(t), -120, -10, -220, 0, -320)
    ctx.stroke()
    for i in range(4):
        y0 = -80 - i * 60
        lado = 1 if i % 2 else -1
        ctx.save()
        ctx.translate(0, y0)
        ctx.rotate(lado * 0.8)
        ctx.scale(1, 0.45)
        ctx.new_path()
        ctx.arc(lado * 40, 0, 40, 0, 2 * math.pi)
        ctx.set_source_rgb(*VERDE)
        ctx.fill()
        ctx.restore()
    for i in range(5):
        a = i * 2 * math.pi / 5 + t * 0.2
        ctx.new_path()
        ctx.arc(26 * math.cos(a), -330 + 26 * math.sin(a), 20, 0, 2 * math.pi)
        ctx.set_source_rgb(*FLOR)
        ctx.fill()
    anim.esfera(ctx, 0, -330, 12, AMAR)
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    marsh(ctx, 540, 1000 + 250 * (1 - entra), 120)
    if t > m1:
        tc = t - m1
        k = ease(tc / 0.6)
        ctx.save()
        ctx.translate(780, 1100)
        ctx.scale(max(k, 0.001), max(k, 0.001))
        planta(ctx, 0, 0, t)
        ctx.restore()
        core.evento_som("pop", tc)
        anim.texto_pop(ctx, tc, ["A", "PLANT"], 540, 560, size=100, cor=WHITE, cor_destaque=FLOR, destaque=1)


def d_historia(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.72, 0.60, 0.38), (0.30, 0.20, 0.10), bokeh=AMAR)
    planta(ctx, 300, 1150, t, 1.1)
    anim.sombra_chao(ctx, 720, 1150, 300)   # pote de mel
    anim.cilindro(ctx, 720, 950, 200, 180, (0.95, 0.70, 0.20))
    anim.contador(ctx, t - 0.3, 540, 560, 4000, dur=1.2, sufixo=" YEARS AGO", size=80, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["NOW:", "GELATIN"], 540, 690, size=76, cor=AMAR)


def d_xarope(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    anim.sombra_chao(ctx, 540, 1180, 640)
    anim.cilindro(ctx, 540, 760, 520, 380, (0.78, 0.80, 0.84))
    ctx.save()
    ctx.new_path()
    ctx.rectangle(290, 780, 500, 340)
    ctx.clip()
    infla = ease((t - 1.0) / 2.5)
    ctx.set_source_rgb(*BRANCO)
    ctx.rectangle(290, 1120 - 160 - 180 * infla, 500, 160 + 180 * infla)
    ctx.fill()
    for i in range(int(50 * infla)):   # bolhas de ar sendo batidas
        ctx.new_path()
        ctx.set_source_rgba(0.85, 0.88, 0.92, 0.9)
        ctx.arc(300 + (i * 53) % 480, 1100 - (i * 37) % int(140 + 180 * infla), 6, 0, 2 * math.pi)
        ctx.fill()
    ctx.restore()
    for i in range(2):   # batedor
        a = t * 9 + i * math.pi
        ctx.set_source_rgba(0.85, 0.87, 0.9, 1)
        ctx.set_line_width(10)
        ctx.move_to(540, 620)
        ctx.line_to(540 + 70 * math.cos(a), 1000)
        ctx.stroke()
    anim.contador(ctx, t - 0.3, 540, 560, 118, dur=1.0, sufixo=" °C", size=96, cor=(1, 0.6, 0.3))
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["DOUBLES", "IN", "SIZE"], 540, 690, size=72, cor=WHITE)


def d_corda(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    ctx.set_source_rgb(0.25, 0.27, 0.30)
    ctx.rectangle(0, 1080, W, 24)
    ctx.fill()
    ctx.set_source_rgb(*BRANCO)   # corda longa saindo do bico
    ctx.rectangle(0, 990, 640, 90)
    ctx.fill()
    for i in range(30):   # amido caindo
        f = (t * 1.2 + i * 0.033) % 1.0
        ctx.new_path()
        ctx.set_source_rgba(1, 1, 1, 0.8)
        ctx.arc(80 + (i * 61) % 520, 760 + f * 230, 4, 0, 2 * math.pi)
        ctx.fill()
    faca = abs(math.sin(t * 4))
    ctx.set_source_rgb(0.80, 0.82, 0.86)
    ctx.rectangle(650, 860 + 120 * faca, 12, 140)
    ctx.fill()
    for i in range(4):   # pedaços cortados seguindo
        x = 700 + ((t * 140 + i * 110) % 440)
        marsh(ctx, x, 1060, 42, cor=ROSA if i % 2 else BRANCO)
    anim.texto_pop(ctx, t - 0.4, ["DUSTED", "&", "CUT"], 540, 560, size=86, cor=WHITE)


def d_aperta(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    aperta = 0.5 + 0.5 * math.sin(t * 3)
    ctx.save()
    ctx.translate(540, 1000)
    ctx.scale(1 + 0.25 * aperta, 1 - 0.35 * aperta)
    marsh(ctx, 0, 0, 160)
    ctx.restore()
    for lado in (-1, 1):   # dedos apertando
        anim.esfera(ctx, 540 + lado * (230 + 40 * (1 - aperta)), 960, 60, (0.95, 0.78, 0.62))
    anim.contador(ctx, t - 0.3, 540, 560, 50, dur=1.0, sufixo="% AIR", size=110, cor=WHITE)


SEGMENTS = [
    Seg(["Marshmallows are named after", "a plant that grows in swamps."], d_gancho,
        {"title": "HOW ARE MARSHMALLOWS MADE?"}, tail=0.2),
    Seg(["Ancient Egyptians mixed its sap with honey.", "Today, gelatin does the job instead."], d_historia,
        {"big": "THE MALLOW", "color": FLOR}, tail=0.2),
    Seg(["Sugar syrup is boiled, mixed with gelatin,", "and whipped with air until it doubles in size."], d_xarope,
        {"big": "WHIP", "color": BRANCO}, tail=0.2),
    Seg(["Then it's squeezed into long ropes, dusted with cornstarch so it won't stick, and chopped."], d_corda,
        {"big": "CHOP", "color": ROSA}, tail=0.2),
    Seg(["Give one a squeeze. About half of it is just air."], d_aperta,
        {"big": "SQUISH", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Toasted or straight from the bag?", "TOASTED OR RAW?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
