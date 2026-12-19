"""The 5 deepest holes humans ever dug, to scale (#5 -> #1). Sat 19/12/2026, format: ranking (median > 1,000 on the
channel), engineering theme to pair with the 3D week.

Facts:
- Woodingdean Water Well (Brighton, England): hand-dug 1858-1862, 392 m (1,285 ft), deepest hand-dug well;
- Bingham Canyon Mine (Utah): open pit about 1.2 km deep (and 4 km wide); the Burj Khalifa (828 m) fits inside;
- Kidd Mine (Timmins, Ontario): about 3 km (9,889 ft), the deepest base-metal mine;
- Mponeng gold mine (South Africa): about 4 km deep, rock temperature up to ~66 C;
- Kola Superdeep Borehole (Russia, 1970-1989): 12,262 m, about 23 cm wide (like a dinner plate); Everest is 8,849 m.
Every hole is drawn at true relative depth; the scale zooms out when a deeper one arrives.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import personagem as pq  # noqa: E402
from core import BLUE, PINK, WHITE, YELLOW, Seg, render, round_rect, text_center  # noqa: E402

SUP, FUNDO_Y = 660, 1200          # superfície e fundo útil (px)
XS = [200, 370, 540, 710, 880]    # um poço por posição, do #5 ao #1
HOLES = [  # (rank, nome curto, metros, largura visual px, nota)
    (5, "HAND-DUG WELL", 392, 34, "DUG BY HAND, 1862"),
    (4, "BINGHAM CANYON", 1200, 120, "4 km WIDE AT THE TOP"),
    (3, "KIDD MINE", 3000, 30, "DEEPEST METAL MINE"),
    (2, "MPONENG MINE", 4000, 30, "ROCK AT 60°C"),
    (1, "KOLA BOREHOLE", 12262, 14, "ONLY 23 cm WIDE"),
]
DOTS = ["5", "4", "3", "2", "1"]


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def head(rank, name):
    return {"big": f"#{rank}", "sub": name, "dots": (DOTS, 5 - rank), "color": PINK if rank == 1 else BLUE}


def fmt(m):
    return f"{m / 1000:.1f} km".replace(".0 km", " km") if m >= 1000 else f"{int(m)} m"


def cenario(ctx, escala, t):
    """Céu noturno, camadas de rocha que esquentam com a profundidade e marcas de escala."""
    ctx.rectangle(0, 0, 1080, SUP)
    ctx.set_source_rgb(0.05, 0.08, 0.16)
    ctx.fill()
    for i in range(8):   # camadas
        y0 = SUP + i * (1920 - SUP) / 8
        k = i / 7
        ctx.rectangle(0, y0, 1080, (1920 - SUP) / 8 + 1)
        ctx.set_source_rgb(0.42 + 0.25 * k, 0.28 - 0.1 * k, 0.18 - 0.08 * k)
        ctx.fill()
    ctx.rectangle(0, SUP - 10, 1080, 12)   # grama
    ctx.set_source_rgb(0.30, 0.62, 0.28)
    ctx.fill()
    px = (FUNDO_Y - SUP) / escala
    passo = next(p for p in (100, 250, 500, 1000, 2000, 2500, 5000) if escala / p <= 7)
    m = passo
    while m < escala * 1.02:
        y = SUP + m * px
        ctx.set_source_rgba(1, 1, 1, 0.13)
        ctx.rectangle(0, y, 1080, 2)
        ctx.fill()
        text_center(ctx, fmt(m), 70, y - 8, 22, (0.9, 0.85, 0.8), "SemiBold", alpha=0.7)
        m += passo


def referencia(ctx, escala, metros, rotulo, alpha):
    if alpha <= 0 or metros > escala * 1.05:
        return
    y = SUP + metros * (FUNDO_Y - SUP) / escala
    ctx.set_source_rgba(*YELLOW, 0.8 * alpha)
    ctx.set_dash([16, 10])
    ctx.set_line_width(4)
    ctx.move_to(60, y)
    ctx.line_to(1020, y)
    ctx.stroke()
    ctx.set_dash([])
    text_center(ctx, rotulo, 540, y + 34, 28, YELLOW, "Bold", alpha=alpha)


def poco(ctx, x, metros, larg, escala, k, ativo, rank):
    h = metros * (FUNDO_Y - SUP) / escala * k
    if h > 0.5:
        ctx.rectangle(x - larg / 2, SUP - 2, larg, h + 2)
        ctx.set_source_rgb(0.06, 0.05, 0.05) if ativo else ctx.set_source_rgb(0.12, 0.09, 0.08)
        ctx.fill()
        if ativo:
            anim.brilho(ctx, x, SUP + h, 40, YELLOW, 0.5)
    text_center(ctx, f"#{rank}", x, SUP - 34, 34, YELLOW if ativo else WHITE, "ExtraBold", alpha=1.0 if ativo else 0.55)


def escala_de(i, t):
    """Escala (metros no fundo útil) do segmento do poço i: cresce do máximo anterior para o atual em 0,8 s."""
    atual = max(HOLES[j][2] for j in range(i + 1)) * 1.12
    ant = max(HOLES[j][2] for j in range(i)) * 1.12 if i > 0 else atual
    return ant + (atual - ant) * ease((t - 0.2) / 0.9)


def cena(i):
    rank, nome, metros, larg, nota = HOLES[i]

    def draw(ctx, t, s):
        esc = escala_de(i, t)
        cenario(ctx, esc, t)
        for j in range(i):
            r, _, m, w, _ = HOLES[j]
            poco(ctx, XS[j], m, w, esc, 1.0, False, r)
        k = ease((t - 0.5) / 1.4)
        poco(ctx, XS[i], metros, larg, esc, k, True, rank)
        if rank == 4:
            referencia(ctx, esc, 828, "BURJ KHALIFA 828 m", ease((t - 2.0) / 0.4))
        if rank == 1:
            referencia(ctx, esc, 8849, "MOUNT EVEREST 8,849 m", ease((t - 2.2) / 0.4))
        round_rect(ctx, 340, 470, 400, 110, 30)
        ctx.set_source_rgba(0.04, 0.05, 0.09, 0.85)
        ctx.fill()
        text_center(ctx, fmt(metros * k), 540, 542, 70, YELLOW if rank > 1 else PINK, "ExtraBold")
        if len(s.items) > 1:
            text_center(ctx, nota, 540, FUNDO_Y + 40, 42, WHITE, "ExtraBold", alpha=ease((t - s.mark(1)) / 0.3))
    return draw


def d_intro(ctx, t, s):
    esc = 12262 * 1.12
    cenario(ctx, esc, t)
    for j, (r, _, m, w, _) in enumerate(HOLES):
        poco(ctx, XS[j], m, w, esc, ease((t - 0.3 - j * 0.25) / 0.8), j == 4, r)
    round_rect(ctx, 290, 470, 500, 110, 30)
    ctx.set_source_rgba(0.04, 0.05, 0.09, 0.85)
    ctx.fill()
    text_center(ctx, "TO SCALE", 540, 542, 66, YELLOW, "ExtraBold", alpha=ease((t - 0.2) / 0.4))


def fundo_q(ctx, t, s):
    esc = 12262 * 1.12
    cenario(ctx, esc, t)
    for j, (r, _, m, w, _) in enumerate(HOLES):
        poco(ctx, XS[j], m, w, esc, 1.0, j == 4, r)


SEGMENTS = [
    Seg(["The five deepest holes humans ever dug,", "shown to scale."], d_intro,
        {"title": "DEEPEST HOLES"}, tail=0.2),
    Seg(["Number five, a well dug by hand,", "three hundred ninety two meters deep."], cena(0),
        head(5, "WOODINGDEAN WELL"), sfx=[(1, 0.6, "ding")]),
    Seg(["Number four, Bingham Canyon Mine.", "The Burj Khalifa fits inside."], cena(1),
        head(4, "BINGHAM CANYON MINE"), sfx=[(1, 0.6, "ding")]),
    Seg(["Number three, Kidd Mine.", "Three kilometers down."], cena(2),
        head(3, "KIDD MINE"), sfx=[(1, 0.6, "ding")]),
    Seg(["Number two, Mponeng gold mine.", "Four kilometers, and the rock hits sixty degrees."], cena(3),
        head(2, "MPONENG GOLD MINE"), sfx=[(1, 0.6, "ding")]),
    Seg(["And number one, the Kola Borehole.", "Twelve kilometers, deeper than Everest is tall."], cena(4),
        head(1, "KOLA SUPERDEEP BOREHOLE"), sfx=[(1, 0.6, "ding")], tail=0.6),
]
SEGMENTS.append(pq.seg_pergunta("Would you go down the deepest mine?", "GO DOWN?", fundo=fundo_q))

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1])
