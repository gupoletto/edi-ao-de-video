"""How are toothbrushes made? (2D, padrão caprichado, curto, objeto). Thu 17/12/2026. Search: median 48k.

Facts:
- William Addis, jailed in London around 1770, made a toothbrush from a bone saved from his dinner, drilling holes
  and tying in bristles; after his release he started a toothbrush company (Wisdom) that still exists;
- bristles were animal hair (hog) until nylon bristles arrived in 1938;
- today: the handle is injection molded (melted plastic squirted into a mold); each tuft of nylon is folded in half
  and pushed into its hole with a tiny metal staple (anchor), then the tufts are trimmed and rounded.
Tone: playful object -> alegre/divertido.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import core  # noqa: E402
import personagem as pq  # noqa: E402
from core import Seg, WHITE, render  # noqa: E402

core.MUSICA = "divertido"
CABO = (0.20, 0.75, 0.65)
CERDA = (0.95, 0.97, 1.0)
OSSO = (0.95, 0.90, 0.78)
METAL = (0.75, 0.78, 0.85)
AMARELO = (1.0, 0.85, 0.25)
FUNDO = ((0.40, 0.80, 0.85), (0.05, 0.22, 0.35))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def escova(ctx, x, y, s=1.0, tufos=10, cor=CABO, corpo=(1.0, 1.0)):
    """Escova deitada, cabeça à direita, cerdas para cima (x, y = centro do cabo)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 60, 640)
    ctx.save()
    ctx.rectangle(-340, -200, 680 * corpo[0], 400)
    ctx.clip()
    ctx.new_path()
    ctx.move_to(-320, 0)
    ctx.curve_to(-320, -30, 60, -30, 120, -20)
    ctx.line_to(320, -25)
    ctx.curve_to(345, -25, 345, 25, 320, 25)
    ctx.line_to(120, 20)
    ctx.curve_to(60, 30, -320, 30, -320, 0)
    ctx.close_path()
    ctx.set_source_rgba(*cor, corpo[1])
    ctx.fill()
    ctx.restore()
    for i in range(tufos):
        xx = 140 + i * 18
        ctx.set_source_rgb(*CERDA)
        ctx.rectangle(xx, -95, 12, 72)
        ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.45, 0.50), (0.10, 0.10, 0.12), bokeh=AMARELO)
    entra = ease(t / 0.5)
    escova(ctx, 520, 1000 + 250 * (1 - entra), 1.1)
    for i in range(6):   # grades
        ctx.set_source_rgb(0.25, 0.25, 0.28)
        ctx.rectangle(150 + i * 150, 700, 26, 560)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["INVENTED", "IN..."], 540, 470, size=92, cor=WHITE, intervalo=0.16)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["JAIL!"], 540, 600, size=110, cor=AMARELO)
        anim.tremor(ctx, t - s.mark(1), forca=10)


def d_osso(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.55, 0.45, 0.30), (0.12, 0.08, 0.05), bokeh=AMARELO)
    anim.contador(ctx, t - 0.3, 540, 470, 1770, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    ctx.save()   # osso
    ctx.translate(540, 1000)
    ctx.set_source_rgb(*OSSO)
    ctx.rectangle(-260, -28, 520, 56)
    ctx.fill()
    for dx in (-270, 270):
        for dy in (-30, 30):
            ctx.new_path()
            ctx.arc(dx, dy, 40, 0, 2 * math.pi)
            ctx.fill()
    n = int(ease((t - 0.8) / 1.2) * 6)
    for i in range(n):   # cerdas amarradas
        ctx.set_source_rgb(0.40, 0.30, 0.25)
        ctx.rectangle(120 + i * 22, -100, 12, 72)
        ctx.fill()
    ctx.restore()
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["DINNER", "BONE"], 540, 600, size=86, cor=AMARELO, intervalo=0.14)


def d_nylon(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)
    vira = ease((t - 1.0) / 0.8)
    cor = tuple(a * (1 - vira) + b * vira for a, b in zip((0.40, 0.30, 0.25), CERDA))
    ctx.save()
    ctx.translate(540, 1000)
    ctx.scale(2.2, 2.2)
    for i in range(10):
        ctx.set_source_rgb(*cor)
        ctx.rectangle(-170 + i * 34, -90, 20, 110)
        ctx.fill()
    ctx.restore()
    anim.texto_pop(ctx, t - 0.3, ["PIG", "HAIR"], 540, 470, size=96, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["NYLON", "1938"], 540, 600, size=90, cor=AMARELO, intervalo=0.14)


def d_molde(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)
    anim.bloco_3d(ctx, 150, 900, 780, 200, 40, METAL)   # molde
    enche = ease((t - 0.5) / 1.4)
    escova(ctx, 540, 1000, 1.05, tufos=0, corpo=(enche, 1.0))
    if t < 2.0:
        for i in range(6):   # plástico derretido
            f = (t * 1.8 + i / 6) % 1.0
            anim.esfera(ctx, 200, 620 + f * 300, 18, CABO)
    anim.texto_pop(ctx, t - 0.3, ["MELTED", "PLASTIC"], 540, 470, size=86, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["INTO", "A", "MOLD"], 540, 600, size=86, cor=AMARELO, intervalo=0.12)


def d_grampo(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)
    n = min(10, int(t * 4))
    escova(ctx, 380, 1120, 1.6, tufos=n)
    if n < 10 and t * 4 - n < 0.15:
        core.evento_som("pop", t)
    # zoom do grampo
    ctx.new_path()
    ctx.arc(880, 760, 130, 0, 2 * math.pi)
    ctx.set_source_rgba(1, 1, 1, 0.92)
    ctx.fill()
    ctx.set_source_rgb(*CERDA)
    ctx.set_source_rgb(0.55, 0.60, 0.70)
    ctx.rectangle(830, 670, 20, 140)
    ctx.rectangle(910, 670, 20, 140)
    ctx.fill()
    ctx.set_source_rgb(*METAL)
    ctx.rectangle(815, 800, 130, 22)
    ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["FOLDED", "IN HALF"], 540, 470, size=86, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["STAPLED!"], 540, 600, size=100, cor=AMARELO)
        anim.anel_destaque(ctx, t - s.mark(1), 880, 760, 140, cor=AMARELO)


SEGMENTS = [
    Seg(["The modern toothbrush", "was invented in jail."], d_gancho, {"title": "TOOTHBRUSHES"}, tail=0.2),
    Seg(["Around seventeen seventy, a London prisoner drilled holes", "in a bone from his dinner and tied in bristles."],
        d_osso, {"big": "PRISON", "color": WHITE}, tail=0.2),
    Seg(["Bristles were pig hair,", "until nylon arrived in nineteen thirty-eight."], d_nylon,
        {"big": "BRISTLES", "color": AMARELO}, tail=0.2),
    Seg(["Today, melted plastic is squirted", "into a mold to make the handle."], d_molde,
        {"big": "HANDLE", "color": WHITE}, tail=0.2),
    Seg(["Then each tuft is folded in half", "and stapled in with a tiny metal wire."], d_grampo,
        {"big": "TUFTS", "color": AMARELO}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("How old is the toothbrush you use right now?", "REPLACE IT?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AMARELO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
