"""How is ice cream made in a factory? (2D, padrão caprichado, curto). Sun 06/12/2026. Search: median 1.85M.

Facts (industrial ice cream):
- mix of milk, cream, sugar and stabilizers is pasteurized, homogenized and aged cold for hours;
- a continuous freezer whips air in while freezing: "overrun" can reach 100% in cheap ice cream, meaning up to half
  of the tub's volume is air (premium has less, ~20-50%);
- the soft ice cream is filled into tubs, then hardened in a blast tunnel at about -40 C;
- the fast, cold freeze keeps ice crystals tiny: that's what makes it smooth.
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
ROSA = (1.0, 0.68, 0.80)
CREME = (0.99, 0.95, 0.82)
CHOC = (0.45, 0.26, 0.14)
LEITE = (0.97, 0.97, 0.95)
METAL = (0.70, 0.72, 0.78)
GELO = (0.75, 0.92, 1.0)
FUNDO = ((0.40, 0.75, 0.95), (0.10, 0.25, 0.50))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def pote(ctx, x, y, s=1.0, cheio=1.0, ar=0.0, t=0.0):
    """Pote de sorvete; 'ar' (0–1) desenha a metade de cima como bolhas de ar."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 210, 420)
    ctx.new_path()
    ctx.move_to(-200, -160)
    ctx.line_to(200, -160)
    ctx.line_to(170, 200)
    ctx.line_to(-170, 200)
    ctx.close_path()
    ctx.set_source_rgb(1, 1, 1)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    topo = 200 - 360 * cheio
    ctx.set_source_rgb(*ROSA)
    ctx.rectangle(-210, topo, 420, 400)
    ctx.fill()
    if ar > 0:
        meio = 200 - 180
        for i in range(26):
            bx = -170 + (i * 67) % 340
            by = topo + 20 + (i * 41) % max(1, int(meio - topo))
            r = (14 + (i % 4) * 6) * ar
            ctx.new_path()
            ctx.arc(bx + 3 * math.sin(t * 3 + i), by, max(r, 0.01), 0, 2 * math.pi)
            ctx.set_source_rgba(1, 1, 1, 0.85)
            ctx.fill()
    ctx.restore()
    ctx.set_source_rgb(0.95, 0.35, 0.55)   # faixa do rótulo
    ctx.rectangle(-185, 40, 370, 60)
    ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    pote(ctx, 540, 920 + 250 * (1 - entra), 1.0, ar=ease((t - m1) / 0.6) if t > m1 else 0.0, t=t)
    anim.texto_pop(ctx, t - 0.3, ["HALF", "THE", "TUB", "IS..."], 540, 480, size=84, cor=WHITE, intervalo=0.14)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["AIR"], 540, 610, size=120, cor=(1, 0.9, 0.3))


def d_mistura(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.30, 0.32, 0.36), (0.08, 0.09, 0.10), bokeh=(1, 1, 1))
    anim.sombra_chao(ctx, 540, 1180, 600)
    anim.cilindro(ctx, 540, 760, 460, 380, METAL)
    ctx.save()
    ctx.new_path()
    ctx.rectangle(320, 780, 440, 340)
    ctx.clip()
    ctx.set_source_rgb(*LEITE)
    ctx.paint()
    a = t * 4   # pá girando
    ctx.set_source_rgb(0.85, 0.87, 0.9)
    ctx.set_line_width(20)
    ctx.move_to(540 - 150 * math.cos(a), 950 - 40 * math.sin(a))
    ctx.line_to(540 + 150 * math.cos(a), 950 + 40 * math.sin(a))
    ctx.stroke()
    ctx.restore()
    for i, (cor, nome) in enumerate(((LEITE, 0), (CREME, 1), ((1, 1, 1), 2))):   # leite, creme e açúcar caindo
        for j in range(8):
            f = (t * 1.1 + j * 0.125 + i * 0.3) % 1.0
            ctx.new_path()
            ctx.arc(420 + i * 120 + 10 * math.sin(j), 600 + f * 200, 9 if i < 2 else 5, 0, 2 * math.pi)
            ctx.set_source_rgba(*cor, 0.95)
            ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["MILK", "+", "CREAM", "+", "SUGAR"], 540, 520, size=72, cor=WHITE, intervalo=0.12)


def d_batedor(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    ctx.set_source_rgb(*METAL)   # cano do freezer contínuo com a rosca girando
    ctx.rectangle(140, 840, 800, 160)
    ctx.fill()
    for i in range(10):
        x = 160 + ((i * 80 + t * 160) % 800)
        ctx.set_source_rgba(0.45, 0.47, 0.52, 1)
        ctx.set_line_width(14)
        ctx.move_to(x, 850)
        ctx.line_to(x + 40, 990)
        ctx.stroke()
    for i in range(14):   # ar sendo bombeado
        f = (t * 0.9 + i / 14) % 1.0
        anim.esfera(ctx, 200 + f * 700, 920 + 30 * math.sin(i * 2 + t * 5), 12, (1, 1, 1))
    anim.texto_pop(ctx, t - 0.3, ["WHIPPED", "WHILE", "FREEZING"], 540, 520, size=80, cor=WHITE)
    if len(s.items) > 1:
        anim.contador(ctx, t - s.mark(1), 540, 1170, 100, dur=0.8, fmt="{:.0f}", sufixo="% MORE", size=80,
                      cor=(1, 0.9, 0.3), som=None)


def d_tunel(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.55, 0.80, 0.95), (0.15, 0.35, 0.55), bokeh=(1, 1, 1))
    anim.bloco_3d(ctx, 120, 760, 840, 360, 60, GELO, alpha=0.6)   # túnel gelado
    for i in range(3):
        x = -200 + ((t * 220 + i * 360) % 1300)
        pote(ctx, x, 960, 0.45)
    for i in range(30):   # neve
        f = (t * 0.7 + i / 30) % 1.0
        ctx.new_path()
        ctx.arc(140 + (i * 83) % 800, 780 + f * 320, 6, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.9)
        ctx.fill()
    anim.contador(ctx, t - 0.3, 540, 540, -40, dur=1.0, fmt="{:.0f}", sufixo=" °C", size=110, cor=GELO)


def d_cristal(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 1, 1))
    for lado, (x, n, r, rot) in enumerate(((330, 6, 60, "SLOW"), (750, 40, 14, "FAST"))):
        ctx.new_path()
        ctx.arc(x, 900, 170, 0, 2 * math.pi)
        ctx.set_source_rgb(*ROSA)
        ctx.fill()
        for i in range(n):   # cristais de gelo: grandes (lento) x pequenos (rápido)
            a = i * 2.4
            d = 120 * ((i * 37) % 100) / 100
            ctx.save()
            ctx.translate(x + d * math.cos(a), 900 + d * math.sin(a))
            ctx.rotate(a)
            ctx.set_source_rgba(*GELO, 0.95)
            ctx.rectangle(-r / 2, -r / 2, r, r)
            ctx.fill()
            ctx.restore()
        text_center(ctx, rot, x, 1140, 60, color=WHITE)
    anim.texto_pop(ctx, t - 0.3, ["TINY", "CRYSTALS", "=", "SMOOTH"], 540, 520, size=78, cor=WHITE, intervalo=0.14)


SEGMENTS = [
    Seg(["Up to half of a tub of ice cream", "is just air."], d_gancho, {"title": "HOW IS ICE CREAM MADE?"}, tail=0.2),
    Seg(["Milk, cream and sugar are mixed, heated to kill germs, and chilled for hours."], d_mistura,
        {"big": "MIX", "color": CREME}, tail=0.2),
    Seg(["Then a machine freezes it while whipping in air.", "Cheap ice cream can double in size."], d_batedor,
        {"big": "WHIP", "color": WHITE}, tail=0.2),
    Seg(["The tubs ride through a tunnel at minus forty degrees,", "to harden fast."], d_tunel,
        {"big": "FREEZE", "color": GELO}, tail=0.2),
    Seg(["Freezing that fast keeps the ice crystals tiny.", "That's why it's smooth."], d_cristal,
        {"big": "SMOOTH", "color": ROSA}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Chocolate, vanilla or strawberry?", "WHICH FLAVOR?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
