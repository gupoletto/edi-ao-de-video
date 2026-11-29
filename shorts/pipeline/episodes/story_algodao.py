"""How is cotton candy made? (2D, padrão caprichado, versão curta ~27 s). Sun 29/11/2026.
Search 29/11: "how candy is made" median 2.69M.

Facts:
- the electric cotton candy machine was invented in 1897 by dentist William Morrison and confectioner John C. Wharton;
  they sold it as "Fairy Floss" at the 1904 St. Louis World's Fair;
- it's just sugar (plus color and flavor): a spinning head melts the sugar and flings it through tiny holes;
- the liquid sugar cools instantly into threads thinner than a hair, which pile up into fluff;
- a typical serving is about an ounce (~28 g) of sugar, mostly air by volume.
Lesson 29/11: average view ~12-14 s on 30-35 s videos -> keep it ~27 s, payoff earlier.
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
ROSA = (1.0, 0.62, 0.80)
AZUL = (0.55, 0.80, 1.0)
ACUCAR = (0.99, 0.99, 0.97)
AMAR = (1.0, 0.88, 0.35)
FUNDO = ((0.55, 0.35, 0.70), (0.15, 0.08, 0.25))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def nuvem(ctx, x, y, r, cor, t, fios=True):
    """Algodão-doce: bolas fofas sobrepostas + fios."""
    for i in range(9):
        a = i * 0.7
        rr = r * (0.55 + 0.15 * math.sin(i * 1.3))
        anim.brilho(ctx, x + r * 0.5 * math.cos(a), y + r * 0.4 * math.sin(a), rr * 1.4, cor, 0.9)
    if fios:
        ctx.set_source_rgba(1, 1, 1, 0.35)
        ctx.set_line_width(1.5)
        for i in range(30):
            a = i * 0.21 + t * 0.2
            ctx.move_to(x + r * 0.2 * math.cos(a), y + r * 0.2 * math.sin(a))
            ctx.curve_to(x + r * math.cos(a + 0.5), y + r * math.sin(a + 0.5) * 0.8,
                         x + r * 0.9 * math.cos(a + 1.0), y + r * 0.7 * math.sin(a + 1.0), x + r * math.cos(a + 1.4),
                         y + r * 0.8 * math.sin(a + 1.4))
        ctx.stroke()


def palito(ctx, x, y, h=230):
    ctx.set_source_rgb(0.95, 0.92, 0.85)
    ctx.new_path()
    ctx.move_to(x - 14, y)
    ctx.line_to(x + 14, y)
    ctx.line_to(x + 5, y + h)
    ctx.line_to(x - 5, y + h)
    ctx.close_path()
    ctx.fill()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=ROSA)
    entra = ease(t / 0.5)
    palito(ctx, 540, 960 + 200 * (1 - entra))
    nuvem(ctx, 540, 860 + 200 * (1 - entra), 230, ROSA, t)
    m1 = s.mark(1) if len(s.items) > 1 else 99
    if t > m1:   # dente sorridente com óculos de dentista
        tc = t - m1
        core.evento_som("pop", tc)
        k = max(core.mola(tc, 0.45), 0.001)
        ctx.save()
        ctx.translate(820, 620)
        ctx.scale(k, k)
        ctx.new_path()
        ctx.move_to(-60, -50)
        ctx.curve_to(-60, -90, 60, -90, 60, -50)
        ctx.line_to(45, 60)
        ctx.line_to(15, 40)
        ctx.line_to(0, 70)
        ctx.line_to(-15, 40)
        ctx.line_to(-45, 60)
        ctx.close_path()
        ctx.set_source_rgb(*ACUCAR)
        ctx.fill()
        ctx.restore()
        anim.texto_pop(ctx, tc, ["A", "DENTIST"], 420, 560, size=96, cor=WHITE, cor_destaque=AMAR, destaque=1,
                       largura=600)


def d_maquina(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=ROSA)
    anim.sombra_chao(ctx, 540, 1180, 700)
    anim.cilindro(ctx, 540, 900, 600, 260, (0.85, 0.88, 0.92))   # bacia
    giro = t * 14
    ctx.save()   # cabeça girando no centro
    ctx.translate(540, 960)
    ctx.scale(1, 0.4)
    for k in range(8):
        a = giro + k * math.pi / 4
        anim.esfera(ctx, 60 * math.cos(a), 60 * math.sin(a), 16, (0.65, 0.68, 0.72))
    ctx.restore()
    for i in range(int(30 * ease(t / 1.2))):   # fios voando para fora
        a = i * 0.21 + giro * 0.3
        r = 90 + ((t * 300 + i * 23) % 200)
        ctx.set_source_rgba(*ROSA, 0.8)
        ctx.set_line_width(2)
        ctx.move_to(540 + 70 * math.cos(a), 960 + 28 * math.sin(a))
        ctx.line_to(540 + r * math.cos(a), 960 + r * 0.4 * math.sin(a))
        ctx.stroke()
    anim.contador(ctx, t - 0.3, 540, 560, 3000, dur=1.2, sufixo=" RPM", size=90, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["THINNER", "THAN", "HAIR"], 540, 690, size=70, cor=AMAR)


def d_enrola(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=AZUL)
    k = ease(t / 3.0)
    giro = t * 4
    palito(ctx, 540, 900 + 0 * giro)
    nuvem(ctx, 540, 860, 80 + 180 * k, AZUL if int(t) % 2 else ROSA, t)
    anim.texto_pop(ctx, t - 0.4, ["JUST", "SUGAR", "+", "AIR"], 540, 540, size=86, cor=WHITE, intervalo=0.16)
    if len(s.items) > 1:
        anim.contador(ctx, t - s.mark(1), 540, 680, 30, dur=0.8, fmt="{:.0f}", sufixo=" g", size=90, cor=AMAR)


def d_fim(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=ROSA)
    for i, (x, cor) in enumerate(((330, ROSA), (540, AZUL), (750, ROSA))):
        palito(ctx, x, 980)
        nuvem(ctx, x, 920, 130, cor, t)
    anim.contador(ctx, t - 0.3, 540, 560, 1904, ini=1897, dur=0.8, fmt="{:.0f}", size=100, cor=WHITE, som=None)
    anim.texto_pop(ctx, t - 1.2, ["FAIRY", "FLOSS"], 540, 690, size=80, cor=AMAR)
    anim.confete(ctx, t, n=30)


SEGMENTS = [
    Seg(["Cotton candy was invented by", "a dentist. Seriously."], d_gancho,
        {"title": "HOW IS COTTON CANDY MADE?"}, tail=0.2),
    Seg(["A spinning head melts plain sugar and flings it through tiny holes.",
         "It cools into threads thinner than a hair."], d_maquina, {"big": "SPIN", "color": ROSA}, tail=0.2),
    Seg(["The threads pile up into fluff, wrapped around a stick.", "A whole cone is only about thirty grams of sugar. The rest is air."], d_enrola,
        {"big": "FLUFF", "color": AZUL}, tail=0.2),
    Seg(["The dentist sold it at the nineteen oh four World's Fair. He called it fairy floss."], d_fim,
        {"big": "THE DEBUT", "color": AMAR}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Pink or blue cotton candy?", "PINK OR BLUE?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=ROSA)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
