"""How is olive oil made? (2D, padrão caprichado, curto). Fri 11/12/2026. Search: median 120k.

Facts:
- modern mills crush whole olives, pits and all, into a paste;
- olives straight off the tree are extremely bitter (oleuropein), which is why table olives must be cured; oil
  extraction leaves most of that bitterness behind;
- the paste is slowly mixed (malaxation) ~30-45 minutes so oil droplets join, then a decanter centrifuge spins the oil
  apart from water and solids;
- it takes roughly 5 kg of olives for one liter of oil (varies roughly 4-8 kg);
- "extra virgin": mechanically extracted without heat or chemicals and with low free acidity (max 0.8%).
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
AZEITONA = (0.35, 0.45, 0.15)
PRETA = (0.18, 0.12, 0.20)
AZEITE = (0.80, 0.75, 0.20)
PASTA = (0.45, 0.40, 0.18)
METAL = (0.70, 0.72, 0.78)
FUNDO = ((0.65, 0.70, 0.35), (0.20, 0.25, 0.08))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def azeitona(ctx, x, y, r=40, cor=AZEITONA, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(0.75, 1)
    anim.esfera(ctx, 0, 0, r, cor)
    ctx.restore()


def garrafa(ctx, x, y, s=1.0, nivel=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 240, 260)
    ctx.new_path()
    ctx.move_to(-90, 230)
    ctx.line_to(-90, -60)
    ctx.curve_to(-90, -140, -35, -160, -35, -230)
    ctx.line_to(35, -230)
    ctx.curve_to(35, -160, 90, -140, 90, -60)
    ctx.line_to(90, 230)
    ctx.close_path()
    ctx.set_source_rgba(0.85, 0.95, 0.85, 0.35)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    ctx.set_source_rgb(*AZEITE)
    ctx.rectangle(-100, 230 - 460 * nivel, 200, 460 * nivel)
    ctx.fill()
    ctx.restore()
    ctx.set_source_rgb(0.15, 0.30, 0.15)
    ctx.rectangle(-40, -270, 80, 45)
    ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.8))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    garrafa(ctx, 380, 980 + 250 * (1 - entra), 1.0)
    if t > m1:
        k = ease((t - m1) / 0.4)   # azeitona partida mostrando o caroço
        azeitona(ctx, 760, 960, 110, AZEITONA)
        ctx.save()
        ctx.translate(760, 960)
        ctx.scale(0.6 * k + 0.001, 0.9 * k + 0.001)
        anim.esfera(ctx, 0, 0, 60, (0.75, 0.60, 0.40))
        ctx.restore()
    anim.texto_pop(ctx, t - 0.3, ["CRUSHED", "WITH..."], 540, 470, size=92, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["THE", "PITS"], 540, 600, size=110, cor=(1, 0.95, 0.5))


def d_amargo(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.70, 0.95), (0.15, 0.35, 0.60), bokeh=(1, 1, 1))
    ctx.set_source_rgb(0.40, 0.30, 0.18)   # galho
    ctx.set_line_width(16)
    ctx.move_to(150, 760)
    ctx.curve_to(400, 700, 700, 820, 950, 740)
    ctx.stroke()
    for i in range(7):
        x = 230 + i * 110
        azeitona(ctx, x, 830 + 20 * math.sin(i), 46, AZEITONA if i % 3 else PRETA)
    anim.texto_pop(ctx, t - 0.3, ["SUPER", "BITTER", "RAW"], 540, 480, size=90, cor=WHITE)


def d_moi(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    anim.sombra_chao(ctx, 540, 1180, 600)
    anim.cilindro(ctx, 540, 800, 460, 340, METAL)
    k = ease(t / 2.0)
    ctx.save()
    ctx.new_path()
    ctx.rectangle(320, 820, 440, 300)
    ctx.clip()
    ctx.set_source_rgb(*PASTA)
    ctx.paint()
    for i in range(int(14 * (1 - k)) + 1):
        azeitona(ctx, 360 + (i * 61) % 360, 880 + (i * 37) % 180, 30, AZEITONA, ang=t * 3 + i)
    ctx.restore()
    a = t * 5   # lâminas
    ctx.set_source_rgb(0.85, 0.87, 0.9)
    ctx.set_line_width(14)
    ctx.move_to(540 - 160 * math.cos(a), 960 - 40 * math.sin(a))
    ctx.line_to(540 + 160 * math.cos(a), 960 + 40 * math.sin(a))
    ctx.stroke()
    anim.texto_pop(ctx, t - 0.3, ["GREEN", "PASTE"], 540, 480, size=100, cor=WHITE)


def d_centrifuga(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.8))
    giro = t * 8
    ctx.new_path()
    ctx.arc(540, 900, 260, 0, 2 * math.pi)
    ctx.set_source_rgb(*METAL)
    ctx.fill()
    k = ease((t - 0.3) / 1.8)
    ctx.new_path()   # anel de azeite separando no centro
    ctx.arc(540, 900, 220, 0, 2 * math.pi)
    ctx.set_source_rgb(*PASTA)
    ctx.fill()
    ctx.new_path()
    ctx.arc(540, 900, 140 * k + 1, 0, 2 * math.pi)
    ctx.set_source_rgb(*AZEITE)
    ctx.fill()
    for i in range(10):
        b = giro + i * math.pi / 5
        anim.esfera(ctx, 540 + 180 * math.cos(b), 900 + 180 * math.sin(b), 10, (0.35, 0.28, 0.12))
    anim.texto_pop(ctx, t - 0.3, ["SPUN", "APART"], 540, 480, size=100, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["NO", "HEAT"], 540, 610, size=86, cor=(1, 0.95, 0.5))


def d_quilos(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 0.8))
    n = int(min(1.0, t / 2.0) * 40)
    for i in range(n):   # pilha de azeitonas
        azeitona(ctx, 220 + (i % 10) * 70, 1150 - (i // 10) * 60, 30, AZEITONA if i % 4 else PRETA, ang=i)
    garrafa(ctx, 860, 900, 0.5)
    anim.contador(ctx, t - 0.3, 540, 480, 5, dur=0.6, fmt="{:.0f}", sufixo=" KG OF OLIVES", size=86, cor=WHITE,
                  som=None)
    anim.texto_pop(ctx, t - 1.0, ["=", "1", "LITER"], 540, 600, size=86, cor=(1, 0.95, 0.5))


SEGMENTS = [
    Seg(["Olive oil is made by crushing whole olives,", "pits and all."], d_gancho,
        {"title": "HOW IS OLIVE OIL MADE?"}, tail=0.2),
    Seg(["Fresh off the tree, olives are so bitter you can't eat them."], d_amargo,
        {"big": "BITTER", "color": WHITE}, tail=0.2),
    Seg(["The mill grinds them into a thick green paste,", "then stirs it slowly."], d_moi, {"big": "GRIND", "color": (1, 1, 0.65)}, tail=0.2),
    Seg(["A fast spinning drum pulls the oil out.", "Extra virgin means no heat and no chemicals."], d_centrifuga,
        {"big": "SPIN", "color": (1, 1, 0.65)}, tail=0.2),
    Seg(["It takes about five kilos of olives for just one liter."], d_quilos,
        {"big": "WORTH IT", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Olive oil on bread: yes or no?", "YES OR NO?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
