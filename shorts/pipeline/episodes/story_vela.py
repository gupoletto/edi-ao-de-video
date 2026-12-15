"""How are candles made? (2D, padrão caprichado, curto). Tue 15/12/2026. Search: median 139k.

Facts:
- a candle flame doesn't burn the wick itself: heat melts the wax, the wick draws liquid wax up by capillary action,
  and the heat turns it into vapor; the wax vapor is what burns;
- most candles today are paraffin wax (a petroleum by-product); others are soy wax or beeswax;
- methods: dipping a wick again and again in hot wax, pouring melted wax into molds around a wick, or pressing
  powdered wax;
- wicks are braided cotton, often primed with wax so they light easily.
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
CERA = (0.98, 0.94, 0.85)
VERMELHA = (0.85, 0.20, 0.20)
CHAMA = (1.0, 0.75, 0.25)
PAVIO = (0.25, 0.20, 0.15)
FUNDO = ((0.30, 0.20, 0.35), (0.06, 0.04, 0.10))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def chama(ctx, x, y, s=1.0, t=0.0):
    anim.brilho(ctx, x, y - 40 * s, 200 * s, CHAMA, 0.5)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * (1 + 0.05 * math.sin(t * 13)), s)
    ctx.new_path()
    ctx.move_to(0, -130)
    ctx.curve_to(40, -70, 40, 0, 0, 10)
    ctx.curve_to(-40, 0, -40, -70, 0, -130)
    ctx.set_source_rgb(*CHAMA)
    ctx.fill()
    ctx.new_path()
    ctx.move_to(0, -60)
    ctx.curve_to(18, -30, 18, 0, 0, 5)
    ctx.curve_to(-18, 0, -18, -30, 0, -60)
    ctx.set_source_rgb(0.45, 0.65, 1.0)
    ctx.fill()
    ctx.restore()


def vela(ctx, x, y, s=1.0, cor=CERA, acesa=True, t=0.0, alt=360):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 20, 240)
    ctx.set_source_rgb(*cor)
    ctx.rectangle(-80, -alt, 160, alt)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.3)
    ctx.rectangle(-60, -alt, 18, alt)
    ctx.fill()
    ctx.set_source_rgb(*PAVIO)
    ctx.rectangle(-4, -alt - 40, 8, 42)
    ctx.fill()
    ctx.restore()
    if acesa:
        chama(ctx, x, y - (alt + 40) * s, s, t)


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=CHAMA)
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    vela(ctx, 540, 1180 + 250 * (1 - entra), 1.0, t=t)
    anim.texto_pop(ctx, t - 0.3, ["IT", "DOESN'T", "BURN..."], 540, 470, size=88, cor=WHITE, intervalo=0.14)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["THE", "WICK"], 540, 600, size=110, cor=CHAMA)


def d_vapor(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=CHAMA)
    ctx.set_source_rgb(*PAVIO)   # pavio em zoom
    ctx.rectangle(520, 820, 40, 380)
    ctx.fill()
    for i in range(14):   # cera subindo pelo pavio e virando vapor
        f = (t * 0.9 + i / 14) % 1.0
        y = 1200 - f * 500
        a = 1 - max(0.0, (f - 0.6) / 0.4)
        ctx.new_path()
        ctx.arc(540 + 8 * math.sin(i + t * 3), y, 10 + 12 * max(0.0, f - 0.6), 0, 2 * math.pi)
        ctx.set_source_rgba(*(CERA if f < 0.6 else CHAMA), a)
        ctx.fill()
    chama(ctx, 540, 760, 1.4, t)
    anim.texto_pop(ctx, t - 0.3, ["WAX", "GAS", "BURNS"], 540, 470, size=96, cor=WHITE)


def d_mergulho(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.40, 0.25, 0.15), (0.10, 0.06, 0.03), bokeh=CHAMA)
    ctx.set_source_rgb(*VERMELHA)   # tanque de cera
    ctx.rectangle(160, 1060, 760, 220)
    ctx.fill()
    mergulho = 0.5 - 0.5 * math.cos(t * 3)
    camadas = int(t * 1.5)
    for i in range(6):
        x = 240 + i * 120
        alt = 60 + 40 * min(camadas, 6)
        y = 880 + 180 * mergulho
        ctx.set_source_rgb(*PAVIO)
        ctx.rectangle(x - 3, 600, 6, y - 600)
        ctx.fill()
        ctx.set_source_rgb(*VERMELHA)
        ctx.rectangle(x - 18 - camadas * 2, y, 36 + camadas * 4, alt)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["DIPPED", "AGAIN", "&", "AGAIN"], 540, 470, size=84, cor=WHITE, intervalo=0.12)


def d_molde(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=CHAMA)
    for i in range(3):   # potes sendo enchidos
        k = ease((t - 0.3 - i * 0.4) / 0.8)
        x = 260 + i * 280
        ctx.set_source_rgba(1, 1, 1, 0.3)
        ctx.rectangle(x - 90, 820, 180, 280)
        ctx.fill()
        ctx.set_source_rgb(*CERA)
        ctx.rectangle(x - 80, 1090 - 260 * k, 160, 260 * k)
        ctx.fill()
        ctx.set_source_rgb(*PAVIO)
        ctx.rectangle(x - 3, 780, 6, 320)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["OR", "POURED", "IN", "MOLDS"], 540, 470, size=68, cor=WHITE, intervalo=0.12)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["MOSTLY", "PARAFFIN"], 540, 600, size=80, cor=CHAMA)


def d_acende(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=CHAMA)
    for i in range(5):
        acesa = t > 0.4 + i * 0.3
        vela(ctx, 220 + i * 160, 1150, 0.55, cor=[CERA, VERMELHA, (0.95, 0.85, 0.30), CERA, VERMELHA][i],
             acesa=acesa, t=t + i)
        if acesa:
            core.evento_som("pop", t - 0.4 - i * 0.3)
    anim.texto_pop(ctx, t - 0.3, ["THE", "WICK", "IS", "A", "STRAW"], 540, 470, size=84, cor=WHITE, intervalo=0.12)


SEGMENTS = [
    Seg(["Believe it or not, a candle flame", "doesn't burn the wick."], d_gancho, {"title": "HOW ARE CANDLES MADE?"}, tail=0.2),
    Seg(["The heat melts the wax, the wick sucks it up,", "and the wax turns into a gas. That's what burns."],
        d_vapor, {"big": "SCIENCE", "color": CHAMA}, tail=0.2),
    Seg(["Old school candles are dipped in hot wax,", "over and over, one layer at a time."], d_mergulho,
        {"big": "DIP", "color": WHITE}, tail=0.2),
    Seg(["Most today are poured into molds.", "The wax is usually paraffin."], d_molde,
        {"big": "POUR", "color": CERA}, tail=0.2),
    Seg(["So the wick is basically a straw", "feeding the flame."], d_acende,
        {"big": "LIGHT", "color": CHAMA}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Scented or unscented candles?", "SCENTED OR NOT?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=CHAMA)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
