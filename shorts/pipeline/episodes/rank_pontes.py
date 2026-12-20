"""The 5 longest bridges on Earth, to scale (#5 -> #1). Sun 20/12/2026, format: ranking; follows the 3D bridge of 19/12
(the week's best).

Facts (lengths from the usual "longest bridges" lists; all are high-speed-rail viaducts):
- #5 Weinan Weihe Grand Bridge (Zhengzhou-Xi'an HSR, China): 79.7 km (~1.9 marathons of 42.2 km);
- #4 Tianjin Grand Bridge (Beijing-Shanghai HSR): 113.7 km;
- #3 Cangde Grand Bridge (Beijing-Shanghai HSR): 115.9 km;
- #2 Changhua-Kaohsiung Viaduct (Taiwan HSR): 157.3 km;
- #1 Danyang-Kunshan Grand Bridge (Beijing-Shanghai HSR): 164.8 km (~3.9 marathons).
Three of the five are on the same line (Beijing-Shanghai). Bars are drawn at true relative length.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
from core import BLUE, PINK, WHITE, YELLOW, Seg, render, round_rect, text_center  # noqa: E402

X0, PXKM = 100, 860 / 170.0
PONTES = [  # (rank, km, y, nota)
    (5, 79.7, 690, "ALMOST 2 MARATHONS"),
    (4, 113.7, 785, "BEIJING-SHANGHAI TRAIN LINE"),
    (3, 115.9, 880, "SAME TRAIN LINE AS #4"),
    (2, 157.3, 975, "TAIWAN'S BULLET TRAIN"),
    (1, 164.8, 1070, "4 MARATHONS LONG"),
]
DOTS = ["5", "4", "3", "2", "1"]


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def head(rank, name):
    return {"big": f"#{rank}", "sub": name, "dots": (DOTS, 5 - rank), "color": PINK if rank == 1 else BLUE}


def cenario(ctx, t):
    ctx.rectangle(0, 0, 1080, 1920)
    ctx.set_source_rgb(0.05, 0.08, 0.16)
    ctx.fill()
    ctx.rectangle(0, 650, 1080, 1270)   # mar
    ctx.set_source_rgb(0.08, 0.25, 0.40)
    ctx.fill()
    for i in range(14):   # brilhos na água
        x = (i * 173 + t * 40) % 1080
        ctx.set_source_rgba(1, 1, 1, 0.06)
        ctx.rectangle(x, 660 + (i * 97) % 560, 60, 3)
        ctx.fill()
    xm = X0 + 42.2 * PXKM   # maratona
    ctx.set_source_rgba(*YELLOW, 0.7)
    ctx.set_dash([14, 10])
    ctx.set_line_width(3)
    ctx.move_to(xm, 660)
    ctx.line_to(xm, 1110)
    ctx.stroke()
    ctx.set_dash([])
    text_center(ctx, "MARATHON 42 km", xm, 1140, 26, YELLOW, "Bold", alpha=0.85)


def ponte(ctx, km, y, k, ativo, rank):
    w = km * PXKM * k
    if w > 1:
        ctx.rectangle(X0, y - 14, w, 28)
        ctx.set_source_rgb(0.85, 0.86, 0.88) if ativo else ctx.set_source_rgb(0.55, 0.57, 0.62)
        ctx.fill()
        ctx.set_source_rgb(0.40, 0.42, 0.46)
        px = X0 + 18
        while px < X0 + w - 4:   # pilares
            ctx.rectangle(px, y + 14, 5, 22)
            ctx.fill()
            px += 34
        if ativo:   # trem correndo em cima
            xt = X0 + (w - 90) * ((rank * 0.37 + k) % 1.0)
            ctx.set_source_rgb(*(PINK if rank == 1 else YELLOW))
            ctx.rectangle(xt, y - 28, 90, 14)
            ctx.fill()
    text_center(ctx, f"#{rank}", X0 - 50, y + 10, 32, YELLOW if ativo else WHITE, "ExtraBold", alpha=1 if ativo else 0.6)


def cena(i):
    rank, km, y, nota = PONTES[i]

    def draw(ctx, t, s):
        cenario(ctx, t)
        for j in range(i):
            r, kj, yj, _ = PONTES[j]
            ponte(ctx, kj, yj, 1.0, False, r)
        k = ease((t - 0.4) / 1.4)
        ponte(ctx, km, y, k, True, rank)
        round_rect(ctx, 340, 470, 400, 110, 30)
        ctx.set_source_rgba(0.04, 0.05, 0.09, 0.85)
        ctx.fill()
        text_center(ctx, f"{km * k:.0f} km", 540, 542, 70, PINK if rank == 1 else YELLOW, "ExtraBold")
        if len(s.items) > 1:
            text_center(ctx, nota, 540, 1205, 40, WHITE, "ExtraBold", alpha=ease((t - s.mark(1)) / 0.3))
    return draw


def d_intro(ctx, t, s):
    cenario(ctx, t)
    for j, (r, km, y, _) in enumerate(PONTES):
        ponte(ctx, km, y, ease((t - 0.3 - j * 0.2) / 0.8), j == 4, r)
    round_rect(ctx, 290, 470, 500, 110, 30)
    ctx.set_source_rgba(0.04, 0.05, 0.09, 0.85)
    ctx.fill()
    text_center(ctx, "TO SCALE", 540, 542, 66, YELLOW, "ExtraBold", alpha=ease((t - 0.2) / 0.4))


def fundo_q(ctx, t, s):
    cenario(ctx, t)
    for j, (r, km, y, _) in enumerate(PONTES):
        ponte(ctx, km, y, 1.0, j == 4, r)


SEGMENTS = [
    Seg(["The five longest bridges on Earth,", "shown to scale."], d_intro, {"title": "LONGEST BRIDGES"}, tail=0.2),
    Seg(["Number five, Weinan Weihe Bridge.", "Eighty kilometers, almost two marathons."], cena(0),
        head(5, "WEINAN WEIHE BRIDGE"), sfx=[(1, 0.6, "ding")]),
    Seg(["Number four, Tianjin Grand Bridge.", "One hundred fourteen kilometers."], cena(1),
        head(4, "TIANJIN GRAND BRIDGE"), sfx=[(1, 0.6, "ding")]),
    Seg(["Number three, Cangde Grand Bridge.", "Same train line as number four."], cena(2),
        head(3, "CANGDE GRAND BRIDGE"), sfx=[(1, 0.6, "ding")]),
    Seg(["Number two, a viaduct in Taiwan.", "One hundred fifty seven kilometers."], cena(3),
        head(2, "CHANGHUA-KAOHSIUNG VIADUCT"), sfx=[(1, 0.6, "ding")]),
    Seg(["And number one, Danyang Kunshan Grand Bridge.", "One hundred sixty five kilometers, four marathons."],
        cena(4), head(1, "DANYANG-KUNSHAN BRIDGE"), sfx=[(1, 0.6, "ding")], tail=0.6),
]
SEGMENTS.append(pq.seg_pergunta("Would you ride a train across it?", "RIDE IT?", fundo=fundo_q))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
