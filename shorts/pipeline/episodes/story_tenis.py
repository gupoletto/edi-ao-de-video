"""How are sneakers made? (2D, padrão caprichado, curto, objeto). Thu 17/12/2026. Search: median 62k.

Facts:
- classic canvas sneakers are "vulcanized": the finished shoe goes into an oven so heat cures the rubber sole;
- the upper pieces are die-cut from sheets of fabric or leather by presses (like cookie cutters), stitched flat,
  then pulled tight over a foot-shaped mold called a "last";
- the name: rubber soles were so quiet you could sneak around in them (term from the late 1800s).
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
LONA = (0.20, 0.45, 0.90)
SOLA = (0.97, 0.97, 0.95)
BORRACHA = (0.85, 0.30, 0.25)
LARANJA = (1.0, 0.60, 0.15)
AMARELO = (1.0, 0.85, 0.25)
FUNDO = ((0.30, 0.70, 0.85), (0.05, 0.18, 0.35))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def tenis(ctx, x, y, s=1.0, sola=1.0, cor=LONA, cadarco=True):
    """Tênis de lona de perfil, bico para a direita (x, y = centro)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 110, 460)
    ctx.new_path()   # cabedal
    ctx.move_to(-220, 60)
    ctx.line_to(-220, -110)
    ctx.curve_to(-180, -130, -120, -120, -90, -90)
    ctx.curve_to(-20, -40, 120, -20, 200, 10)
    ctx.curve_to(240, 25, 240, 60, 230, 60)
    ctx.close_path()
    ctx.set_source_rgb(*cor)
    ctx.fill()
    if cadarco:
        for i in range(4):
            ctx.new_path()
            ctx.move_to(-70 + i * 50, -70 + i * 18)
            ctx.line_to(-40 + i * 50, -55 + i * 18)
            ctx.set_source_rgb(1, 1, 1)
            ctx.set_line_width(10)
            ctx.stroke()
    if sola > 0:
        ctx.set_source_rgb(*SOLA)
        ctx.rectangle(-235, 55, 485 * sola, 50)
        ctx.fill()
        ctx.set_source_rgb(*BORRACHA)
        ctx.rectangle(-235, 72, 485 * sola, 8)
        ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, (1.0, 0.55, 0.20), (0.35, 0.08, 0.05), bokeh=AMARELO)
    entra = ease(t / 0.5)
    anim.bloco_3d(ctx, 170, 760, 740, 460, 40, (0.30, 0.30, 0.34))   # forno
    ctx.set_source_rgba(1.0, 0.60, 0.20, 0.45 + 0.15 * math.sin(t * 6))
    ctx.rectangle(220, 810, 640, 360)
    ctx.fill()
    tenis(ctx, 540, 1000 + 200 * (1 - entra), 1.0)
    anim.fumaca(ctx, t, 540, 790, n=8)
    anim.texto_pop(ctx, t - 0.3, ["BAKED", "IN AN"], 540, 470, size=96, cor=WHITE, intervalo=0.16)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["OVEN!"], 540, 600, size=110, cor=AMARELO)


def d_corte(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)
    ctx.set_source_rgb(*LONA)   # folha de lona
    ctx.rectangle(160, 880, 760, 220)
    ctx.fill()
    batida = (t * 1.5) % 1.0
    desce = 1 - abs(batida * 2 - 1)
    anim.bloco_3d(ctx, 380, 680 + 200 * desce, 320, 70, 30, (0.55, 0.57, 0.62))   # prensa
    n = int(t * 1.5)
    for i in range(min(n, 4)):   # peças recortadas
        ctx.set_source_rgb(0.95, 0.95, 1.0)
        ctx.rectangle(200 + i * 180, 1130, 140, 60)
        ctx.fill()
        if abs(t * 1.5 - (i + 1)) < 0.05:
            core.evento_som("pop", t)
    anim.texto_pop(ctx, t - 0.3, ["STAMPED", "OUT"], 540, 470, size=90, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["COOKIE", "CUTTER"], 540, 600, size=86, cor=AMARELO, intervalo=0.14)


def d_forma(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)
    ctx.save()   # "last": pé de plástico
    ctx.translate(540, 980)
    ctx.scale(1.1, 1.1)
    ctx.new_path()
    ctx.move_to(-210, 50)
    ctx.curve_to(-230, -120, -120, -140, -60, -90)
    ctx.curve_to(40, -40, 210, -10, 220, 40)
    ctx.close_path()
    ctx.set_source_rgb(0.85, 0.80, 0.70)
    ctx.fill()
    ctx.restore()
    cobre = ease((t - 0.6) / 1.2)
    if cobre > 0:
        ctx.save()
        ctx.rectangle(0, 0, 300 + 700 * cobre, 1920)
        ctx.clip()
        tenis(ctx, 540, 985, 1.1, sola=0)
        ctx.restore()
    anim.texto_pop(ctx, t - 0.3, ["STITCHED"], 540, 470, size=96, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["PLASTIC", "FOOT"], 540, 600, size=90, cor=AMARELO, intervalo=0.14)
        anim.seta(ctx, t - s.mark(1), 300, 930, ang=math.pi * 1.25, cor=AMARELO)


def d_sola(ctx, t, s):
    anim.fundo_vivo(ctx, t, (1.0, 0.55, 0.20), (0.35, 0.08, 0.05), bokeh=AMARELO)
    tenis(ctx, 540, 980, 1.15, sola=ease((t - 0.4) / 0.9))
    if t > 1.4:
        anim.brilho(ctx, 540, 1060, 320, LARANJA, 0.5 * ease((t - 1.4) / 0.6))
        anim.fumaca(ctx, t - 1.4, 540, 900, n=8)
    anim.texto_pop(ctx, t - 0.3, ["RUBBER", "SOLE"], 540, 470, size=96, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["HEAT", "=", "TOUGH"], 540, 600, size=86, cor=AMARELO, intervalo=0.12)


def d_nome(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.25, 0.20, 0.45), (0.05, 0.04, 0.12), bokeh=AMARELO)
    passo = t * 2.2
    for i in range(2):
        xx = 200 + (passo * 120 + i * 160) % 760
        tenis(ctx, xx, 1080 - 40 * abs(math.sin(passo + i * 1.6)), 0.55)
    anim.texto_pop(ctx, t - 0.3, ["SO", "QUIET"], 540, 470, size=96, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["SNEAK!"], 540, 600, size=110, cor=AMARELO)


SEGMENTS = [
    Seg(["Some sneakers are baked", "in an oven, just like cookies."], d_gancho, {"title": "MAKING SNEAKERS"}, tail=0.2),
    Seg(["First, a press stamps the pieces out of fabric,", "like a cookie cutter."], d_corte,
        {"big": "CUT", "color": WHITE}, tail=0.2),
    Seg(["They're stitched together,", "then pulled tight over a plastic foot called a last."], d_forma,
        {"big": "SHAPE", "color": AMARELO}, tail=0.2),
    Seg(["The rubber sole is glued on,", "and the whole shoe bakes so the rubber gets tough."], d_sola,
        {"big": "BAKE", "color": WHITE}, tail=0.2),
    Seg(["And the name? The rubber soles were so quiet,", "you could sneak around in them."], d_nome,
        {"big": "THE NAME", "color": AMARELO}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Do you call them sneakers or trainers?", "SNEAKERS?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
