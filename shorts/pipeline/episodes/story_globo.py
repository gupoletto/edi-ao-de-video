"""How are snow globes made? (2D, padrão caprichado, curto, Natal). Wed 16/12/2026. Search: median 144k.

Facts:
- the modern snow globe was invented by accident around 1900 in Vienna by Erwin Perzy, a surgical-instrument maker
  trying to make a brighter lamp for operating rooms: he put a water-filled glass globe in front of a light and
  added particles to reflect it; the flakes falling reminded him of snow (he patented the snow globe);
- his family's company still makes snow globes in Vienna, and the exact snow recipe is kept secret;
- assembly: the little scene is glued to the base, the globe is filled with water plus glycerin (so the snow falls
  slowly) and "snow" (plastic flakes or glitter), then sealed.
Tone: Christmas cozy -> lofi.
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
VIDRO = (0.80, 0.90, 1.0)
BASE = (0.55, 0.30, 0.15)
PINHO = (0.12, 0.50, 0.25)
OURO = (1.0, 0.82, 0.25)
FUNDO = ((0.25, 0.25, 0.45), (0.05, 0.05, 0.12))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def globo(ctx, x, y, s=1.0, t=0.0, neve=1.0, agua=1.0, cena=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 230, 380)
    anim.bloco_3d(ctx, -170, 140, 340, 90, 30, BASE)
    ctx.new_path()
    ctx.arc(0, 0, 200, 0, 2 * math.pi)
    ctx.set_source_rgba(*VIDRO, 0.15 + 0.2 * agua)
    ctx.fill()
    ctx.save()
    ctx.new_path()
    ctx.arc(0, 0, 196, 0, 2 * math.pi)
    ctx.clip()
    if cena:   # casinha + pinheiro
        ctx.set_source_rgb(0.95, 0.95, 0.97)
        ctx.rectangle(-200, 120, 400, 100)
        ctx.fill()
        ctx.set_source_rgb(0.85, 0.25, 0.20)
        ctx.rectangle(-90, 30, 100, 90)
        ctx.fill()
        ctx.new_path()
        ctx.move_to(-110, 30)
        ctx.line_to(-40, -30)
        ctx.line_to(30, 30)
        ctx.close_path()
        ctx.set_source_rgb(0.95, 0.95, 0.97)
        ctx.fill()
        ctx.new_path()
        ctx.move_to(90, -60)
        ctx.line_to(140, 120)
        ctx.line_to(40, 120)
        ctx.close_path()
        ctx.set_source_rgb(*PINHO)
        ctx.fill()
    for i in range(int(50 * neve)):   # neve caindo devagar
        f = (t * 0.15 + i / 50) % 1.0
        xx = -180 + (i * 53) % 360 + 10 * math.sin(t + i)
        ctx.new_path()
        ctx.arc(xx, -190 + f * 380, 5, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.9)
        ctx.fill()
    ctx.restore()
    ctx.new_path()
    ctx.arc(-70, -90, 60, math.pi * 1.1, math.pi * 1.5)
    ctx.set_source_rgba(1, 1, 1, 0.6)
    ctx.set_line_width(10)
    ctx.stroke()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    globo(ctx, 540, 930 + 250 * (1 - entra), 1.15, t=t)
    anim.texto_pop(ctx, t - 0.3, ["INVENTED", "BY..."], 540, 470, size=96, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["ACCIDENT"], 540, 600, size=110, cor=OURO)


def d_lampada(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.25, 0.20), (0.08, 0.06, 0.04), bokeh=OURO)
    anim.contador(ctx, t - 0.3, 540, 470, 1900, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    anim.brilho(ctx, 300, 930, 200, OURO, 0.8)   # lâmpada
    anim.esfera(ctx, 300, 930, 60, (1.0, 0.95, 0.70))
    globo(ctx, 700, 930, 0.8, t=t, neve=ease((t - 1.0) / 1.0), cena=False)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["BRIGHTER", "LAMP?"], 540, 600, size=86, cor=OURO)


def d_neve(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    globo(ctx, 540, 930, 1.1, t=t * 3, cena=False)
    anim.texto_pop(ctx, t - 0.3, ["LOOKED", "LIKE", "SNOW"], 540, 470, size=76, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["VIENNA"], 540, 615, size=96, cor=OURO)


def d_monta(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    globo(ctx, 540, 930, 1.1, t=t, neve=ease((t - 1.2) / 1.0), agua=ease((t - 0.4) / 0.8))
    for i in range(10):   # glicerina pingando
        f = (t * 1.2 + i / 10) % 1.0
        if t < 1.4:
            anim.esfera(ctx, 540, 560 + f * 160, 9, (0.85, 0.95, 1.0))
    anim.texto_pop(ctx, t - 0.3, ["WATER", "+", "GLYCERIN"], 540, 470, size=86, cor=WHITE, intervalo=0.12)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SLOW", "SNOW"], 540, 600, size=90, cor=OURO)


def d_segredo(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    for i in range(3):
        globo(ctx, 240 + i * 300, 950, 0.55, t=t + i)
    anim.texto_pop(ctx, t - 0.3, ["SECRET", "SNOW", "RECIPE"], 540, 470, size=90, cor=WHITE)


SEGMENTS = [
    Seg(["Snow globes were invented", "by accident."], d_gancho, {"title": "HOW ARE SNOW GLOBES MADE?"}, tail=0.2),
    Seg(["Around nineteen hundred, a Vienna inventor tried to make", "a brighter lamp for surgeons."],
        d_lampada, {"big": "THE IDEA", "color": WHITE}, tail=0.2),
    Seg(["He put a globe of water in front of the light,", "added tiny flakes, and they looked like snow."],
        d_neve, {"big": "OOPS", "color": OURO}, tail=0.2),
    Seg(["Today, the scene is glued in, then water and glycerin go in,", "so the snow falls slowly."], d_monta,
        {"big": "FILL", "color": WHITE}, tail=0.2),
    Seg(["His family still makes them,", "and the snow recipe is a secret."], d_segredo,
        {"big": "SECRET", "color": OURO}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Do you shake every snow globe you see?", "SHAKE IT?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
