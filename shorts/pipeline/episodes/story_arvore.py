"""How are Christmas trees grown? (2D, padrão caprichado, curto, Natal). Wed 16/12/2026. Search: median 171k.

Facts (US National Christmas Tree Association and tree farm figures):
- a typical 6-7 ft (about 2 m) Christmas tree takes around 7 years to grow (can be up to 10-15);
- growers trim ("shear") the trees every summer to make the classic cone shape and thicker branches;
- for each tree harvested, farmers usually plant one to three new seedlings;
- at harvest, trees are pulled through a baler that wraps them in netting to ship safely.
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
PINHO = (0.12, 0.50, 0.25)
TRONCO = (0.45, 0.30, 0.18)
OURO = (1.0, 0.82, 0.25)
CORES = [(0.95, 0.25, 0.25), (0.30, 0.60, 0.95), OURO, (0.95, 0.95, 0.95)]
FUNDO = ((0.30, 0.45, 0.70), (0.06, 0.10, 0.25))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def arvore(ctx, x, y, h=420, enfeites=0.0, rede=0.0, t=0.0, aparada=1.0):
    anim.sombra_chao(ctx, x, y + 10, h * 0.9)
    ctx.set_source_rgb(*TRONCO)
    ctx.rectangle(x - h * 0.05, y - h * 0.12, h * 0.1, h * 0.12)
    ctx.fill()
    for k in range(3):   # três camadas de triângulo
        top = y - h * (0.4 + 0.3 * k) - h * 0.1
        base = y - h * 0.1 - k * h * 0.22
        larg = h * (0.45 - k * 0.1) * (1 + 0.25 * (1 - aparada))
        ctx.new_path()
        ctx.move_to(x, top)
        ctx.line_to(x + larg, base)
        ctx.line_to(x - larg, base)
        ctx.close_path()
        ctx.set_source_rgb(*PINHO)
        ctx.fill()
    if enfeites > 0:
        for i in range(int(12 * enfeites)):
            yy = y - h * 0.15 - (i % 4) * h * 0.17
            xx = x + (((i * 37) % 100) / 100 - 0.5) * h * 0.5 * (1 - (i % 4) * 0.2)
            anim.esfera(ctx, xx, yy, h * 0.03, CORES[i % 4])
        anim.brilho(ctx, x, y - h * 0.95, h * 0.12, OURO, 0.8)
    if rede > 0:   # rede de transporte
        ctx.set_source_rgba(1, 1, 1, 0.6 * rede)
        ctx.set_line_width(3)
        for i in range(10):
            ctx.move_to(x - h * 0.3, y - h * 0.1 - i * h * 0.08)
            ctx.line_to(x + h * 0.3, y - h * 0.15 - i * h * 0.08)
        ctx.stroke()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    arvore(ctx, 540, 1200 + 250 * (1 - entra), 520, enfeites=1.0, t=t)
    anim.texto_pop(ctx, t - 0.3, ["YOUR", "TREE", "IS..."], 540, 470, size=96, cor=WHITE, intervalo=0.14)
    if t > m1:
        anim.contador(ctx, t - m1, 540, 600, 7, dur=0.5, fmt="{:.0f}", sufixo=" YEARS OLD", size=96, cor=OURO,
                      som=None)


def d_cresce(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.70, 0.95), (0.20, 0.45, 0.70), bokeh=(1, 1, 1))
    ctx.set_source_rgb(0.35, 0.60, 0.25)
    ctx.rectangle(0, 1160, W, 200)
    ctx.fill()
    k = ease(t / 2.5)
    for i in range(4):
        arvore(ctx, 180 + i * 240, 1180, 120 + 380 * k * (0.7 + 0.1 * i))
    anim.contador(ctx, t - 0.3, 540, 470, 7, dur=2.0, fmt="{:.0f}", sufixo=" SUMMERS", size=96, cor=WHITE,
                  som=None)


def d_poda(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.70, 0.95), (0.20, 0.45, 0.70), bokeh=(1, 1, 1))
    k = ease((t - 0.5) / 1.5)
    arvore(ctx, 540, 1200, 500, aparada=k, t=t)
    x = 820 - 520 * k   # lâmina passando
    ctx.set_source_rgb(0.80, 0.82, 0.86)
    ctx.save()
    ctx.translate(x, 900)
    ctx.rotate(-0.8)
    ctx.rectangle(-10, -120, 20, 240)
    ctx.fill()
    ctx.restore()
    for i in range(8):   # galhinhos voando
        f = ((t * 1.3) + i / 8) % 1.0
        ctx.set_source_rgb(*PINHO)
        ctx.rectangle(x + 40 + f * 120, 880 + i * 15 + f * 80, 18, 6)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["TRIMMED", "EVERY", "SUMMER"], 540, 470, size=68, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["PERFECT", "CONE"], 540, 600, size=86, cor=OURO)


def d_planta(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.45, 0.70, 0.95), (0.20, 0.45, 0.70), bokeh=(1, 1, 1))
    ctx.set_source_rgb(0.35, 0.60, 0.25)
    ctx.rectangle(0, 1160, W, 200)
    ctx.fill()
    ctx.set_source_rgb(*TRONCO)   # toco
    ctx.rectangle(500, 1130, 80, 40)
    ctx.fill()
    for i in range(3):   # mudinhas brotando
        k = max(ease((t - 0.5 - i * 0.4) / 0.5), 0.01)
        arvore(ctx, 300 + i * 240 + (240 if i else 0) * 0, 1180, 140 * k)
    anim.texto_pop(ctx, t - 0.3, ["CUT", "ONE,", "PLANT", "MORE"], 540, 470, size=86, cor=WHITE, intervalo=0.12)


def d_rede(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)
    x = -200 + 1000 * ease((t - 0.2) / 1.8)
    ctx.set_source_rgb(0.70, 0.72, 0.78)   # funil da enfardadeira
    ctx.rectangle(460, 780, 160, 360)
    ctx.fill()
    arvore(ctx, x, 1180, 360, rede=1.0 if x > 520 else 0.0)
    for i in range(30):   # neve
        f = (t * 0.5 + i / 30) % 1.0
        ctx.new_path()
        ctx.arc((i * 97) % W, 560 + f * 700, 5, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.8)
        ctx.fill()
    anim.texto_pop(ctx, t - 0.3, ["WRAPPED", "IN", "NET"], 540, 470, size=96, cor=WHITE)


SEGMENTS = [
    Seg(["Your Christmas tree", "is probably about seven years old."], d_gancho,
        {"title": "HOW ARE CHRISTMAS TREES GROWN?"}, tail=0.2),
    Seg(["That's how long a farm tree takes", "to grow about two meters tall. Seven summers."], d_cresce,
        {"big": "PATIENCE", "color": WHITE}, tail=0.2),
    Seg(["Every summer, farmers trim them by hand.", "That's what makes the perfect cone."], d_poda,
        {"big": "TRIM", "color": OURO}, tail=0.2),
    Seg(["And for each tree they cut,", "farmers plant one to three new ones."], d_planta,
        {"big": "REPLANT", "color": (0.7, 1, 0.7)}, tail=0.2),
    Seg(["At harvest, a machine wraps each tree in a net,", "so it rides home in one piece, ready for lights."], d_rede,
        {"big": "SHIP", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Real tree or fake tree?", "REAL OR FAKE?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=OURO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
