"""How is instant ramen made? (2D, padrão caprichado, curto). Fri 04/12/2026. Search: median 664k.

Facts:
- instant ramen was invented by Momofuku Ando in 1958 (Chicken Ramen), working in a small shed behind his house in
  Ikeda, Osaka; he was 48;
- his breakthrough: flash-frying the noodles in hot oil (inspired by his wife frying tempura); frying removes the
  water and leaves tiny holes, so hot water rehydrates them in about 3 minutes;
- process: wheat flour + water + kansui (alkaline salts) dough, rolled into thin sheets, cut into noodles that are
  made wavy (they don't stick together and dry/cook evenly), steamed, cut into blocks, fried, cooled and packed;
- Cup Noodles followed in 1971.
Tone: fun -> pop.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import core  # noqa: E402
import personagem as pq  # noqa: E402
from core import W, WHITE, Seg, render, text_center  # noqa: E402

core.MUSICA = "animado"
MASSA = (0.98, 0.88, 0.55)
FRITO = (0.95, 0.72, 0.30)
OLEO = (0.95, 0.70, 0.15)
MADEIRA = (0.55, 0.35, 0.20)
VERMELHO = (0.90, 0.20, 0.18)
FUNDO = ((0.95, 0.40, 0.30), (0.45, 0.08, 0.08))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def bloco_lamen(ctx, x, y, s=1.0, cor=FRITO, t=0.0):
    """Bloco de macarrão instantâneo: quadrado de ondinhas."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    anim.sombra_chao(ctx, 0, 170, 380)
    ctx.new_path()
    ctx.rectangle(-170, -140, 340, 280)
    ctx.set_source_rgb(*cor)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    ctx.set_line_width(9)
    for i in range(14):   # ondinhas
        y0 = -150 + i * 22
        ctx.new_path()
        for j in range(60):
            xx = -180 + j * 6.2
            ctx.line_to(xx, y0 + 8 * math.sin(xx * 0.09 + i * 1.3 + t * 2))
        ctx.set_source_rgba(0.75, 0.50, 0.15, 0.85)
        ctx.stroke()
    ctx.restore()
    ctx.restore()


def d_gancho(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.7))
    m1 = s.mark(1) if len(s.items) > 1 else 99
    entra = ease(t / 0.5)
    bloco_lamen(ctx, 540, 900 + 250 * (1 - entra), 1.15, t=t)
    anim.texto_pop(ctx, t - 0.3, ["INVENTED", "IN", "A..."], 540, 500, size=92, cor=WHITE, intervalo=0.16)
    if t > m1:
        anim.texto_pop(ctx, t - m1, ["BACKYARD", "SHED"], 540, 630, size=90, cor=(1, 0.9, 0.3))


def d_galpao(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.35, 0.55, 0.75), (0.10, 0.20, 0.35), bokeh=(1, 1, 1))
    anim.sombra_chao(ctx, 540, 1140, 560)
    anim.bloco_3d(ctx, 330, 860, 420, 280, 50, MADEIRA)   # galpão
    ctx.new_path()
    ctx.move_to(300, 870)
    ctx.line_to(540, 700)
    ctx.line_to(780, 870)
    ctx.close_path()
    ctx.set_source_rgb(*VERMELHO)
    ctx.fill()
    ctx.set_source_rgb(1.0, 0.85, 0.45)   # janela acesa
    ctx.rectangle(480, 940, 120, 90)
    ctx.fill()
    anim.brilho(ctx, 540, 985, 120, (1, 0.85, 0.4), 0.4 + 0.15 * math.sin(t * 6))
    anim.contador(ctx, t - 0.3, 540, 520, 1958, ini=2026, dur=0.9, fmt="{:.0f}", size=110, cor=WHITE, som=None)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["AGE", "48"], 540, 640, size=80, cor=(1, 0.9, 0.3))


def d_ondas(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.7))
    k = ease((t - 0.3) / 1.2)
    ctx.set_line_width(14)
    ctx.set_line_cap(1)
    for i in range(8):   # fios saindo retos e virando ondas
        y0 = 780 + i * 40
        ctx.new_path()
        for j in range(80):
            x = 180 + j * 9
            ctx.line_to(x, y0 + 14 * k * math.sin(x * 0.08 + i))
        ctx.set_source_rgb(*MASSA)
        ctx.stroke()
    ctx.set_line_cap(0)
    anim.texto_pop(ctx, t - 0.3, ["WAVY", "ON", "PURPOSE"], 540, 520, size=88, cor=WHITE)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["NO", "STICKING"], 540, 1180, size=70, cor=(1, 0.9, 0.3))


def d_frita(ctx, t, s):
    anim.fundo_vivo(ctx, t, (0.40, 0.20, 0.05), (0.10, 0.04, 0.01), bokeh=(1, 0.6, 0.3))
    anim.sombra_chao(ctx, 540, 1180, 640)
    anim.bloco_3d(ctx, 220, 900, 640, 240, 50, (0.60, 0.62, 0.68))   # tanque de óleo
    ctx.set_source_rgb(*OLEO)
    ctx.rectangle(240, 920, 600, 200)
    ctx.fill()
    k = ease(t / 2.5)
    bloco_lamen(ctx, 540, 960, 0.75, cor=tuple(a + (b - a) * k for a, b in zip(MASSA, FRITO)), t=t)
    anim.bolhas(ctx, t, 250, 830, 900, 1110, n=40, r=9, alpha=0.7)
    anim.texto_pop(ctx, t - 0.3, ["FLASH", "FRIED"], 540, 520, size=100, cor=OLEO)
    if len(s.items) > 1:
        anim.texto_pop(ctx, t - s.mark(1), ["TINY", "HOLES"], 540, 650, size=80, cor=WHITE)


def d_tres(ctx, t, s):
    anim.fundo_vivo(ctx, t, *FUNDO, bokeh=(1, 0.9, 0.7))
    anim.sombra_chao(ctx, 540, 1170, 560)
    anim.cilindro(ctx, 540, 900, 460, 240, (0.95, 0.95, 0.92))   # tigela
    ctx.save()
    ctx.new_path()
    ctx.save()
    ctx.translate(540, 900)
    ctx.scale(220, 40)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.clip()
    ctx.set_source_rgb(0.85, 0.55, 0.25)
    ctx.paint()
    ctx.set_line_width(8)
    for i in range(8):
        ctx.new_path()
        for j in range(50):
            x = 320 + j * 9
            ctx.line_to(x, 870 + i * 9 + 6 * math.sin(x * 0.1 + i + t * 3))
        ctx.set_source_rgb(*MASSA)
        ctx.stroke()
    ctx.restore()
    anim.fumaca(ctx, t, 540, 860, cor=(1, 1, 1), alpha=0.2)
    anim.contador(ctx, t - 0.3, 540, 540, 3, dur=0.5, fmt="{:.0f}", sufixo=" MINUTES", size=100, cor=WHITE)


SEGMENTS = [
    Seg(["Instant ramen was invented", "in a backyard shed."], d_gancho, {"title": "HOW IS INSTANT RAMEN MADE?"}, tail=0.2),
    Seg(["In nineteen fifty eight,", "a forty eight year old named Momofuku Ando cracked it."], d_galpao,
        {"big": "THE SHED", "color": (1, 0.9, 0.3)}, tail=0.2),
    Seg(["The noodles are cut wavy on purpose,", "so they don't stick and cook evenly."], d_ondas,
        {"big": "WAVES", "color": MASSA}, tail=0.2),
    Seg(["Then they're flash fried.", "The water escapes and leaves tiny holes."], d_frita,
        {"big": "FRY", "color": OLEO}, tail=0.2),
    Seg(["That's why hot water brings them back in three minutes.", "Thirteen years later, he invented Cup Noodles."], d_tres,
        {"big": "READY", "color": WHITE}, tail=0.5),
]
SEGMENTS.append(pq.seg_pergunta("Do you drink the broth?", "DRINK THE BROTH?",
                                fundo=lambda ctx, t, s: anim.fundo_vivo(ctx, t, *FUNDO)))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
