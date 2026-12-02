"""How is hot chocolate made? (2D, padrão caprichado, curto). Wed 02/12/2026. Search: median 509k.

Facts:
- the Aztec/Maya drank chocolate cold and bitter, often with chili, frothed by pouring it from a height; cacao beans
  were even used as money by the Aztecs;
- a 1545 Nahuatl price list puts a small rabbit at about 30 cacao beans;
- sugar and serving it hot became popular after it reached Spain (16th century);
- cocoa powder: cacao nibs ground into a paste, pressed to squeeze out most of the cocoa butter; the dry cake left
  is milled into powder (Coenraad van Houten's press, 1828);
- hot chocolate mix = cocoa powder + sugar + milk powder; mixed with hot milk.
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
CHOC = (0.38, 0.20, 0.10)
CACAU = (0.55, 0.30, 0.15)
MANTEIGA = (1.0, 0.92, 0.65)
PIMENTA = (0.92, 0.18, 0.12)
OURO = (1.0, 0.82, 0.30)
FUNDO = ((0.40, 0.22, 0.12), (0.10, 0.05, 0.02))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def caneca(ctx, x, y, s=1.0, nivel=1.0, chantilly=False, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 170, 360)
    anim.cilindro(ctx, 0, -120, 260, 280, (0.85, 0.20, 0.18))
    ctx.new_path()
    ctx.save()
    ctx.translate(0, -120 + 40 * (1 - nivel))
    ctx.scale(118, 20)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*CHOC)
    ctx.fill()
    ctx.set_source_rgb(0.85, 0.20, 0.18)
    ctx.set_line_width(26)
    ctx.new_path()
    ctx.arc(150, 20, 60, -1.2, 1.2)
    ctx.stroke()
    if chantilly:
        for i, (dx, dy, r) in enumerate(((-50, -140, 50), (40, -145, 50), (0, -180, 45), (-10, -215, 30))):
            anim.esfera(ctx, dx, dy, r, (0.99, 0.98, 0.95))
    ctx.restore()
    anim.fumaca(ctx, t, x, y - 170 * s, cor=(1, 1, 1), alpha=0.18)


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    caneca(ctx, 540, 880 + 250 * (1 - entra), 1.25, t=t)
    anim.texto_pop(ctx, t - 0.3, ["ICE", "COLD"], 540, 520, size=110, cor=(0.6, 0.85, 1.0))
    if t > m1:
        for i in range(5):   # pimentas caindo
            f = ((t - m1) * 1.2 + i * 0.2) % 1.0
            ctx.save()
            ctx.translate(330 + i * 100, 650 + f * 200)
            ctx.rotate(0.6 + i)
            ctx.scale(1, 0.35)
            anim.esfera(ctx, 0, 0, 34, PIMENTA)
            ctx.restore()
        anim.texto_pop(ctx, t - m1, ["WITH", "CHILI"], 540, 660, size=84, cor=PIMENTA)


def d_dinheiro(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.25, 0.45, 0.30), (0.06, 0.12, 0.08), bokeh=OURO)
    n = min(12, int(t * 5))
    for i in range(n):   # pilha de sementes de cacau como moedas
        ctx.save()
        ctx.translate(380 + (i % 4) * 110, 1050 - (i // 4) * 70)
        ctx.scale(1, 0.65)
        anim.esfera(ctx, 0, 0, 44, CACAU)
        ctx.restore()
        core.evento_som("tick", t - (i + 1) * 0.2)
    anim.texto_pop(ctx, t - 0.3, ["BEANS", "=", "MONEY"], 540, 540, size=96, cor=OURO)
    if len(s.items) > 1 and t > s.mark(1) + 1.6:
        anim.contador(ctx, t - s.mark(1) - 1.6, 540, 680, 30, dur=0.7, fmt="{:.0f}", sufixo=" = 1 RABBIT", size=72,
                      cor=WHITE)


def d_prensa(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    desce = ease((t - 0.4) / 1.0)
    anim.tremor(ctx, t - 1.4, forca=8, dur=0.3)
    anim.sombra_chao(ctx, 540, 1180, 600)
    anim.cilindro(ctx, 540, 940, 420, 160, CACAU)
    anim.bloco_3d(ctx, 330, 600 + 300 * desce, 420, 80, 30, (0.50, 0.52, 0.58))
    if t > 1.4:   # manteiga de cacau escorrendo pelos lados
        for lado in (-1, 1):
            k = ease((t - 1.4) / 1.0)
            ctx.set_source_rgb(*MANTEIGA)
            ctx.rectangle(540 + lado * 210 - 12, 980, 24, 160 * k)
            ctx.fill()
    anim.texto_pop(ctx, t - 1.5, ["SQUEEZE", "THE", "FAT"], 540, 540, size=88, cor=MANTEIGA)


def d_po(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    for i in range(40):   # pó caindo na caneca
        f = (t * 1.0 + i * 0.025) % 1.0
        ctx.new_path()
        ctx.arc(470 + (i * 37) % 140, 620 + f * 300, 4, 0, 2 * math.pi)
        ctx.set_source_rgba(*CACAU, 0.9)
        ctx.fill()
    caneca(ctx, 540, 960, 1.0, nivel=ease(t / 2.5), chantilly=t > 2.8, t=t)
    anim.texto_pop(ctx, t - 0.3, ["POWDER", "+", "HOT", "MILK"], 540, 520, size=84, cor=WHITE, intervalo=0.16)


SEGMENTS = [
    Seg(["Hot chocolate was first served", "ice cold, with chili."], d_gancho,
        {"title": "HOW IS HOT CHOCOLATE MADE?"}, tail=0.2),
    Seg(["The Aztecs loved it so much,", "they used cacao beans as money. About thirty bought a rabbit."], d_dinheiro,
        {"big": "CASH", "color": OURO}, tail=0.2),
    Seg(["Since eighteen twenty eight, roasted cacao is ground and squeezed in a press.", "The fat drips out."], d_prensa,
        {"big": "PRESS", "color": MANTEIGA}, tail=0.2),
    Seg(["The dry cake left behind is milled into cocoa powder.", "Add sugar and hot milk, and it's ready."], d_po,
        {"big": "COCOA", "color": OURO}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Marshmallows or whipped cream?", "MARSHMALLOWS OR CREAM?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
