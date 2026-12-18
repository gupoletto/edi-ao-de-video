"""How are teddy bears made? (2D, padrão caprichado, curto, objeto/Natal). Fri 18/12/2026. Search: median 75k.

Facts:
- named after U.S. President Theodore "Teddy" Roosevelt, who in 1902 refused to shoot a bear tied to a tree on a
  hunting trip in Mississippi; a newspaper cartoon made it famous and a Brooklyn shop owner (Morris Michtom) sold
  "Teddy's bear"; at the same time Steiff in Germany made a jointed bear;
- today: fabric pieces are cut from patterns, sewn together inside out, then turned right side out;
- a machine blows fluffy stuffing in through a small opening; safety eyes lock with washers; last seam closed.
Tone: cozy -> calmo.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import core  # noqa: E402
import personagem as pq  # noqa: E402
from core import Seg, WHITE, render  # noqa: E402

core.MUSICA = "calmo"
PELO = (0.70, 0.45, 0.25)
CLARO = (0.90, 0.75, 0.55)
OURO = (1.0, 0.82, 0.30)
FUNDO = ((0.85, 0.45, 0.35), (0.25, 0.08, 0.08))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def urso(ctx, x, y, s=1.0, cheio=1.0, olhos=True, cor=PELO):
    """Urso sentado, centro da barriga em (x, y). cheio < 1 = murcho."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s * (0.6 + 0.4 * cheio))
    anim.sombra_chao(ctx, 0, 230, 380)
    for dx in (-130, 130):   # pés
        anim.esfera(ctx, dx, 180, 70, cor)
    anim.esfera(ctx, 0, 40, 190, cor)   # corpo
    anim.esfera(ctx, 0, 60, 110, CLARO)   # barriga
    for dx in (-200, 200):   # braços
        anim.esfera(ctx, dx, 0, 65, cor)
    for dx in (-110, 110):   # orelhas
        anim.esfera(ctx, dx, -330, 55, cor)
    anim.esfera(ctx, 0, -230, 140, cor)   # cabeça
    anim.esfera(ctx, 0, -190, 60, CLARO)   # focinho
    ctx.set_source_rgb(0.15, 0.08, 0.05)
    ctx.new_path()
    ctx.arc(0, -205, 18, 0, 2 * math.pi)
    ctx.fill()
    if olhos:
        for dx in (-55, 55):
            ctx.new_path()
            ctx.arc(dx, -260, 16, 0, 2 * math.pi)
            ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    entra = ease(t / 0.5)
    urso(ctx, 540, 1080 + 250 * (1 - entra), 0.9)
    anim.texto_pop(ctx, t - 0.3, ["NAMED", "AFTER A"], 540, 470, size=92, cor=WHITE, intervalo=0.16)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["PRESIDENT"], 540, 600, size=100, cor=OURO)


def d_cacada(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.55, 0.30), (0.05, 0.15, 0.08), bokeh=OURO)
    anim.contador(ctx, t - 0.3, 540, 470, 1902, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    ctx.set_source_rgb(0.40, 0.25, 0.12)   # árvore
    ctx.rectangle(220, 700, 70, 560)
    ctx.fill()
    anim.esfera(ctx, 255, 680, 160, (0.15, 0.45, 0.20))
    urso(ctx, 560, 1030, 0.75, cor=(0.30, 0.18, 0.10))
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["HE", "SAID", "NO"], 540, 600, size=90, cor=OURO, intervalo=0.14)


def d_desenho(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.60, 0.55, 0.45), (0.15, 0.12, 0.08), bokeh=OURO)
    ctx.set_source_rgb(0.96, 0.94, 0.88)   # jornal
    ctx.rectangle(200, 740, 680, 520)
    ctx.fill()
    urso(ctx, 540, 1060, 0.5 * ease((t - 0.3) / 0.6) + 0.01, cor=(0.35, 0.35, 0.35))
    anim.texto_pop(ctx, t - 0.3, ["TEDDY'S", "BEAR"], 540, 470, size=96, cor=WHITE, intervalo=0.16)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["A HIT!"], 540, 600, size=100, cor=OURO)


def d_costura(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    junta = ease((t - 0.3) / 1.6)
    pecas = [(-1, -1), (1, -1), (-1, 1), (1, 1)]
    for k, (sx, sy) in enumerate(pecas):   # retalhos se juntando
        x = 540 + sx * (40 + 220 * (1 - junta))
        y = 960 + sy * (40 + 200 * (1 - junta))
        ctx.set_source_rgb(*PELO)
        ctx.rectangle(x - 90, y - 90, 180, 180)
        ctx.fill()
    if junta > 0.9:
        ctx.set_source_rgb(1, 1, 1)
        ctx.set_line_width(5)
        ctx.set_dash([18, 12])
        ctx.rectangle(410, 830, 260, 260)
        ctx.stroke()
        ctx.set_dash([])
    anim.texto_pop(ctx, t - 0.3, ["CUT", "+", "SEWN"], 540, 470, size=96, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["INSIDE", "OUT"], 540, 600, size=90, cor=OURO, intervalo=0.14)


def d_enche(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    cheio = ease((t - 0.4) / 1.6)
    urso(ctx, 540, 1090, 0.88, cheio=cheio, olhos=t > 2.0)
    if t < 2.0:
        for i in range(10):   # enchimento soprado
            f = (t * 1.5 + i / 10) % 1.0
            anim.esfera(ctx, 920 - f * 330, 700 + 30 * math.sin(i), 22, (0.97, 0.97, 1.0))
    anim.texto_pop(ctx, t - 0.3, ["BLOWN", "STUFFING"], 540, 470, size=86, cor=WHITE, intervalo=0.14)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["EYES", "LOCK", "IN"], 540, 600, size=86, cor=OURO, intervalo=0.12)


SEGMENTS = [
    Seg(["Teddy bears are named", "after a U.S. President."], d_gancho, {"title": "TEDDY BEARS"}, tail=0.2),
    Seg(["In nineteen oh two, Teddy Roosevelt went hunting", "and refused to shoot a tied-up bear."], d_cacada,
        {"big": "THE HUNT", "color": WHITE}, tail=0.2),
    Seg(["A cartoon made it famous,", "and a Brooklyn toy shop sold Teddy's bear."], d_desenho,
        {"big": "FAMOUS", "color": OURO}, tail=0.2),
    Seg(["Today, fur pieces are cut and sewn", "inside out, then flipped."], d_costura,
        {"big": "SEW", "color": WHITE}, tail=0.2),
    Seg(["A machine blows in the stuffing,", "and the eyes lock in place."], d_enche,
        {"big": "STUFF", "color": OURO}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Do you still have your very first teddy bear?", "STILL HAVE IT?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
