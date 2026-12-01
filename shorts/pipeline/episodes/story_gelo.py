"""How is ice made? (clear ice vs cloudy ice) (2D, padrão caprichado, curto). Tue 01/12/2026.
Search 01/12: "how ice is made" median 1.91M.

Facts:
- home ice cubes look cloudy because water freezes from the outside in: dissolved air (and minerals) gets pushed
  toward the center and trapped as tiny bubbles in the last part to freeze;
- clear ice is made by freezing water in one direction (directional freezing): from the top down or bottom up, so the
  bubbles are pushed ahead of the ice front and can escape or be cut off;
- big clear blocks (Clinebell machines) freeze from the bottom up over about 3 days while a pump keeps the water
  moving, then are cut into cubes with saws;
- before refrigerators, ice was harvested from frozen lakes in winter and stored in ice houses insulated with
  sawdust; Frederic Tudor, the "Ice King", shipped New England ice around the world in the 1800s.
Tone: calm/curious -> lofi.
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
GELO = (0.80, 0.92, 1.0)
NUVEM = (0.92, 0.95, 0.98)
AMAR = (1.0, 0.85, 0.35)
FUNDO = ((0.12, 0.30, 0.50), (0.02, 0.07, 0.15))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def cubo(ctx, x, y, s, turvo=0.0, t=0.0):
    """Cubo de gelo; turvo 0..1 = miolo branco de bolhas."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 110, 260)
    anim.bloco_3d(ctx, -90, -90, 180, 180, 70, GELO, alpha=0.75)
    if turvo > 0:
        anim.brilho(ctx, 10, -10, 90, NUVEM, 0.9 * turvo)
        for i in range(int(30 * turvo)):
            a = i * 2.4
            r = 45 * ((i * 37 % 10) / 10)
            ctx.new_path()
            ctx.arc(10 + r * math.cos(a), -10 + r * math.sin(a), 3, 0, 2 * math.pi)
            ctx.set_source_rgba(1, 1, 1, 0.9)
            ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.5)   # brilho na quina
    ctx.rectangle(-80, -80, 12, 120)
    ctx.fill()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=GELO)
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    cubo(ctx, 320, 950 + 250 * (1 - entra), 1.3, turvo=1.0, t=t)
    cubo(ctx, 760, 950 + 250 * (1 - entra), 1.3, turvo=0.0, t=t)
    text_center(ctx, "HOME", 320, 1140, 40, WHITE, "ExtraBold", alpha=entra)
    text_center(ctx, "BAR", 760, 1140, 40, WHITE, "ExtraBold", alpha=entra)
    anim.texto_pop(ctx, t - 0.3, ["WHY", "CLOUDY?"], 540, 540, size=100, cor=WHITE)
    if t > m1:
        anim.anel_destaque(ctx, t - m1, 335, 935, 90, cor=AMAR)
        anim.texto_pop(ctx, t - m1, ["AIR!"], 540, 680, size=90, cor=AMAR)


def d_fora_dentro(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=GELO)
    k = ease(t / 3.5)
    x0, y0, w = 540, 880, 340   # corte do cubo: gelo avançando das bordas para o centro
    ctx.set_source_rgba(0.35, 0.60, 0.90, 0.6)
    ctx.rectangle(x0 - w / 2, y0 - w / 2, w, w)
    ctx.fill()
    m = w / 2 * k
    ctx.set_source_rgba(*GELO, 0.95)
    ctx.rectangle(x0 - w / 2, y0 - w / 2, w, m)
    ctx.rectangle(x0 - w / 2, y0 + w / 2 - m, w, m)
    ctx.rectangle(x0 - w / 2, y0 - w / 2, m, w)
    ctx.rectangle(x0 + w / 2 - m, y0 - w / 2, m, w)
    ctx.fill()
    rest = max(10.0, w / 2 - m)
    for i in range(36):   # bolhas empurradas para o centro
        a = i * 2.4
        r = rest * 0.9 * ((i * 37 % 10) / 10)
        ctx.new_path()
        ctx.arc(x0 + r * math.cos(a), y0 + r * math.sin(a), 5, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.9)
        ctx.fill()
    for ang in (0, math.pi / 2, math.pi, -math.pi / 2):
        anim.seta(ctx, t - 0.3, x0 + math.cos(ang) * (w / 2 + 20) * -1, y0 + math.sin(ang) * (w / 2 + 20) * -1,
                  ang=ang, cor=AMAR, tam=60, som=None)
    anim.texto_pop(ctx, t - 0.3, ["OUTSIDE", "IN"], 540, 540, size=96, cor=WHITE)


def d_direcional(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=GELO)
    k = ease(t / 3.5)
    x0, y0, w, h = 540, 930, 400, 400
    ctx.set_source_rgba(0.35, 0.60, 0.90, 0.6)
    ctx.rectangle(x0 - w / 2, y0 - h / 2, w, h)
    ctx.fill()
    ctx.set_source_rgba(*GELO, 0.95)   # gelo subindo do fundo
    ctx.rectangle(x0 - w / 2, y0 + h / 2 - h * k * 0.9, w, h * k * 0.9)
    ctx.fill()
    frente = y0 + h / 2 - h * k * 0.9
    for i in range(16):   # bolhas fugindo para cima
        ctx.new_path()
        ctx.arc(x0 - w / 2 + 25 + (i * 53) % (w - 50), frente - 20 - (i * 17) % 60, 5, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.9)
        ctx.fill()
    anim.seta(ctx, t - 0.5, x0 + w / 2 + 50, frente, ang=-math.pi / 2, cor=AMAR, tam=60)
    anim.texto_pop(ctx, t - 0.3, ["ONE", "DIRECTION"], 540, 540, size=96, cor=WHITE)
    if len(s.items) > 1:
        anim.contador(ctx, t - s.mark(1), 540, 670, 3, dur=0.6, fmt="{:.0f}", sufixo=" DAYS", size=84, cor=AMAR,
                      som=None)


def d_serra(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=GELO)
    corte = ease((t - 0.5) / 1.5)
    for i in range(3):   # bloco grande sendo serrado em cubos
        for j in range(3):
            sep = 26 * corte
            cubo(ctx, 400 + i * (130 + sep), 830 + j * (120 + sep), 0.65)
    ctx.set_source_rgb(0.85, 0.87, 0.90)
    ctx.rectangle(300 + 500 * corte, 700, 10, 440)
    ctx.fill()
    if 0.05 < corte < 0.95:
        anim.faiscas(ctx, t, 305 + 500 * corte, 900, n=20, vel=260, cor=(1, 1, 1), vida=0.5)
    anim.texto_pop(ctx, t - 0.3, ["CRYSTAL", "CLEAR"], 540, 540, size=96, cor=GELO)


def d_historia(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.55, 0.70, 0.85), (0.20, 0.30, 0.45), bokeh=(1, 1, 1))
    ctx.set_source_rgb(0.85, 0.93, 1.0)   # lago congelado
    ctx.rectangle(0, 950, W, 400)
    ctx.fill()
    for i in range(4):   # blocos sendo puxados
        x = 140 + i * 230 + 30 * math.sin(t + i)
        anim.bloco_3d(ctx, x, 880, 160, 100, 40, GELO, alpha=0.85)
    anim.contador(ctx, t - 0.3, 540, 560, 1806, ini=1900, dur=1.0, fmt="{:.0f}", size=100, cor=WHITE, som=None)
    anim.texto_pop(ctx, t - 1.3, ["THE", "ICE", "KING"], 540, 680, size=80, cor=AMAR)


SEGMENTS = [
    Seg(["Why is your ice cloudy, but bar ice is crystal clear?", "It's trapped air."], d_gancho,
        {"title": "HOW IS ICE MADE?"}, tail=0.2),
    Seg(["In your freezer, water freezes from the outside in, pushing air bubbles into the middle,",
         "where they get stuck."], d_fora_dentro, {"big": "CLOUDY", "color": NUVEM}, tail=0.2),
    Seg(["Clear ice freezes in one direction only, so the bubbles escape ahead of it.",
         "Big blocks take about three days."], d_direcional, {"big": "CLEAR", "color": GELO}, tail=0.2),
    Seg(["Then giant saws slice the blocks into perfect cubes."], d_serra,
        {"big": "CUT", "color": GELO}, tail=0.2),
    Seg(["Before freezers, people cut ice from frozen lakes, and one man shipped it around the world."], d_historia,
        {"big": "BEFORE", "color": AMAR}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Cubes or crushed ice?", "CUBES OR CRUSHED?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO, bokeh=GELO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
