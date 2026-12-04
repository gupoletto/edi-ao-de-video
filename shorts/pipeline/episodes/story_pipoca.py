"""How does popcorn pop? / How is popcorn made (2D, padrão caprichado, curto). Fri 04/12/2026. Search: median 218k.

Facts:
- popcorn is a special type of corn (Zea mays everta) with a hard, airtight hull; regular corn doesn't pop;
- each kernel holds a tiny drop of water inside its starch; popcorn is dried to about 14% moisture, the sweet spot;
- heated to about 180 C (355 F) the water turns to steam, pressure builds (~9 atmospheres / ~135 psi) until the
  hull bursts, and the soft starch puffs out and sets into foam: the kernel turns inside out;
- it pops to roughly 40 times its size; archaeologists found popcorn in Peru about 6,700 years old.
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
GRAO = (0.95, 0.70, 0.15)
CASCA = (0.85, 0.45, 0.10)
PIPOCA = (0.99, 0.97, 0.88)
AGUA = (0.45, 0.75, 1.0)
VERMELHO = (0.88, 0.15, 0.15)
FUNDO = ((0.25, 0.45, 0.85), (0.05, 0.10, 0.30))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def grao(ctx, x, y, r=60, cor=GRAO):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(0.85, 1.1)
    anim.esfera(ctx, 0, 0, r, cor)
    ctx.restore()


def pipoca(ctx, x, y, r=60, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    for i in range(5):   # bolhas de espuma de amido
        a = i * 2 * math.pi / 5
        anim.esfera(ctx, r * 0.45 * math.cos(a), r * 0.45 * math.sin(a), r * 0.55, PIPOCA)
    anim.esfera(ctx, 0, 0, r * 0.5, PIPOCA)
    ctx.set_source_rgb(*CASCA)   # pedacinho de casca
    ctx.new_path()
    ctx.arc(r * 0.2, r * 0.5, r * 0.18, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def balde(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 230, 380)
    for i, (dx, dy) in enumerate(((-110, -90), (-40, -130), (40, -120), (110, -85), (-75, -40), (70, -45), (0, -70))):
        pipoca(ctx, dx, dy, 55, rot=i)
    ctx.new_path()
    ctx.move_to(-170, -40)
    ctx.line_to(170, -40)
    ctx.line_to(130, 220)
    ctx.line_to(-130, 220)
    ctx.close_path()
    ctx.set_source_rgb(1, 1, 1)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    for i in range(6):   # listras vermelhas
        ctx.set_source_rgb(*VERMELHO)
        ctx.rectangle(-170 + i * 64, -40, 32, 270)
        ctx.fill()
    ctx.restore()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    balde(ctx, 540, 980 + 250 * (1 - entra), 1.15)
    anim.texto_pop(ctx, t - 0.3, ["EVERY", "KERNEL", "IS", "A..."], 540, 480, size=86, cor=WHITE, intervalo=0.14)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["TINY", "BOMB"], 540, 610, size=100, cor=(1, 0.85, 0.2))
        anim.estouro(ctx, t - m1, 540, 760, cor=(1, 0.85, 0.2), r0=80, r1=240)


def d_agua(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    k = ease((t - 0.2) / 0.6)
    grao(ctx, 540, 880, 60 + 160 * k)
    if t > 0.9:   # gotinha de água dentro
        r = 50 * ease((t - 0.9) / 0.4)
        anim.esfera(ctx, 540, 900, max(r, 0.001), AGUA)
        anim.anel_destaque(ctx, t - 1.0, 540, 900, 90, cor=AGUA)
    anim.texto_pop(ctx, t - 0.3, ["A", "DROP", "OF", "WATER"], 540, 500, size=86, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.contador(ctx, t - s.mark(1), 540, 1180, 14, dur=0.6, fmt="{:.0f}", sufixo="% WATER", size=70,
                      cor=AGUA, som=None)


def d_pressao(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.50, 0.15, 0.05), (0.15, 0.03, 0.01), bokeh=(1, 0.6, 0.3))
    k = ease(t / 2.2)
    anim.brilho(ctx, 540, 900, 300, (1, 0.45, 0.1), 0.5 * k)
    tre = 4 + 10 * k
    grao(ctx, 540 + tre * math.sin(t * 40), 900, 200, cor=tuple(a + (b - a) * k * 0.5 for a, b in zip(GRAO, CASCA)))
    for i in range(8):   # vapor girando dentro
        a = t * 4 + i * math.pi / 4
        anim.esfera(ctx, 540 + 90 * math.cos(a), 900 + 110 * math.sin(a), 14, (1, 1, 1))
    anim.contador(ctx, t - 0.3, 540, 520, 180, dur=1.0, sufixo=" °C", size=100, cor=(1, 0.6, 0.25))
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["9x", "AIR", "PRESSURE"], 540, 640, size=72, cor=WHITE, intervalo=0.14)


def d_estoura(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    if t < 0.4:
        grao(ctx, 540 + 12 * math.sin(t * 50), 900, 200, cor=CASCA)
    else:
        tc = t - 0.4
        core.evento_som("pop", tc)
        anim.tremor(ctx, tc, forca=14, dur=0.3)
        r = 80 + 180 * min(1.0, anim.mola(tc, 0.5))
        pipoca(ctx, 540, 900, r, rot=tc * 0.3)
        anim.estouro(ctx, tc, 540, 900, cor=PIPOCA, r0=150, r1=420)
    anim.texto_pop(ctx, t - 0.5, ["INSIDE", "OUT"], 540, 500, size=110, cor=WHITE)
    if len(s.items) > 1:
        anim.contador(ctx, t - s.mark(1), 540, 1200, 40, dur=0.8, fmt="{:.0f}", sufixo="x BIGGER", size=80,
                      cor=(1, 0.85, 0.2))


def d_antigo(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.75, 0.55, 0.30), (0.30, 0.18, 0.08), bokeh=(1, 0.9, 0.7))
    for i in range(int(min(t, 2.0) * 6)):   # pipocas chovendo dentro do balde
        f = ((t * 0.9 + i * 0.13) % 1.0)
        pipoca(ctx, 250 + (i * 97) % 580, 560 + f * 300, 34, rot=i + t)
    balde(ctx, 540, 1000, 0.9)
    anim.contador(ctx, t - 0.3, 540, 480, 6700, dur=1.2, fmt="{:,.0f}", sufixo=" YEARS", size=90, cor=WHITE)


SEGMENTS = [
    Seg(["Every popcorn kernel", "is a tiny bomb."], d_gancho, {"title": "HOW DOES POPCORN POP?"}, tail=0.2),
    Seg(["Inside each one there's a tiny drop of water.", "Farmers dry it to just fourteen percent."], d_agua,
        {"big": "WATER", "color": AGUA}, tail=0.2),
    Seg(["Heat it up, the water turns to steam,", "and the pressure climbs to nine times the air around you."], d_pressao,
        {"big": "HEAT", "color": (1, 0.6, 0.25)}, tail=0.2),
    Seg(["The shell bursts and the kernel flips inside out.", "About forty times bigger."], d_estoura,
        {"big": "POP!", "color": (1, 0.85, 0.2)}, tail=0.3),
    Seg(["People in Peru were popping it six thousand seven hundred years ago."], d_antigo,
        {"big": "ANCIENT", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Salty or sweet popcorn?", "SALTY OR SWEET?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
