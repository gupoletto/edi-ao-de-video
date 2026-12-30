"""Why every airplane window has a tiny hole (cinematic 3D). Thu 31/12/2026 20:00Z. Search: "why airplane windows have a
tiny hole", median 26k (measured 30/12). Aviation twists lead the channel (jet engine start: 1,037).

Shots: from the seat, pushing in to the hole -> the wall splits open and shows three panes -> cabin air (orange dots)
pushes with arrows -> air streams through the hole, so the push moves to the outer pane -> the outer pane breaks and the
middle one takes over -> Quark asks.

Facts: cabin windows have an outer pane (carries the pressure), a middle pane with a small breather/bleed hole (fail-safe
backup), and an inner scratch pane. The hole equalises pressure across the middle pane and vents moisture so the window
does not fog. Load: ~8 psi (55 kPa) difference on a ~28 x 40 cm window = ~6.2 kN, ~1,390 lb ("over a thousand pounds").
Gaps between panes are drawn wider than real.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease, etiqueta, projetar  # noqa: E402

ZI, ZM, ZO, YF = -0.25, -1.15, -2.05, -1.05


def estado(t, T, segs):
    s1 = segs[1]
    quebra = T[4] + 1.05
    K = [(0.0, [2.6, 1.5, 8.6], [-0.1, 0.1, -1.0]),
         (T[1] - 0.9, [0.35, -0.5, 2.7], [0.0, -1.12, -1.1]),
         (T[1] - 0.1, [0.4, -0.55, 2.4], [0.0, -1.15, -1.1]),
         (T[1] + 1.5, [8.6, 1.0, 2.2], [-0.2, -0.45, -1.1]),
         (T[2], [8.8, 0.9, 1.6], [-0.2, -0.45, -1.1]),
         (T[3], [9.6, 0.7, 0.9], [-0.2, -0.45, -0.95]),
         (T[3] + 1.2, [5.6, -0.5, 0.4], [-0.1, -1.15, -1.2]),
         (T[4] - 0.3, [6.0, -0.4, 0.2], [-0.1, -1.1, -1.25]),
         (T[4] + 0.7, [9.2, 0.8, 0.5], [-0.2, -0.45, -1.35]),
         (T[5], [8.6, 0.7, 1.2], [-0.2, -0.45, -1.2]),
         (max(T[-1], T[5] + 0.1), [8.2, 0.7, 1.8], [-0.2, -0.45, -1.2])]
    cam, alvo = camera(K, t)
    corte = ease((t - T[1] - 0.15) / 1.0)
    toca = T[1] + s1.starts[1]
    # a força começa na lâmina do meio e passa para a de fora quando o ar cruza o furo
    passa = ease((t - T[3] - 1.6) / 1.2)
    forca = ease((t - T[2] - 0.8) / 0.7)
    z = ZM + (ZO - ZM) * passa
    volta = ease((t - quebra - 0.45) / 0.35)
    if t > quebra:
        z = ZO + (ZM - ZO) * volta
    return {"t": t, "fov": 40, "cam": cam, "alvo": alvo, "corte": corte,
            "pts": ease((t - T[2] - 0.1) / 0.6), "ar": passa, "racha": min(1.0, max(0.0, (t - quebra) / 0.9)),
            "fluxo": ease((t - T[3] - 0.9) / 0.6) * (1 - ease((t - T[4] - 0.2) / 0.5)),
            "forca": {"z": z + (0.17 if z < -1.6 else 0.10), "k": forca},
            "brI": ease((t - toca) / 0.3) * (1 - ease((t - T[2] + 0.1) / 0.4)),
            "brM": ease((t - T[2] - 0.9) / 0.4) * (1 - passa) + volta * (0.7 + 0.3 * (t % 0.8 < 0.4)),
            "brO": passa * (1 - ease((t - quebra) / 0.2)),
            "gelo": 1 - ease((t - T[1] - 0.2) / 0.5),
            "halo": ease((t - 1.0) / 0.4) * (1 - ease((t - T[1] - 0.6) / 0.5)) + ease((t - T[3] - 0.5) / 0.4) * (1 - ease((t - T[4]) / 0.4))}


def nomes(ctx, t, T):
    """Nome de cada lâmina no ato 2, preso ao corte."""
    a = ease((t - T[1] - 1.3) / 0.35) * (1 - ease((t - T[2] - 0.3) / 0.35))
    if a <= 0.01:
        return
    e = estado(t, T, P.segs)
    for txt, z, y, cor in (("PLASTIC", ZI, 1.55, (1.0, 0.82, 0.55)), ("MIDDLE", ZM, 0.95, (0.45, 1.0, 0.62)),
                           ("OUTER", ZO, 1.55, (0.50, 0.78, 1.0))):
        x, yy = projetar(e["cam"], e["alvo"], 40, [0, y, z])
        etiqueta(ctx, txt, x, yy, cor, a)


P = Plano("janela.js", estado, nomes)
P.seg(["There's a tiny hole in your airplane window.", "And it's supposed to be there."],
      {"title": "THAT TINY HOLE"}, tail=0.2, sfx=[(0, 1.0, "whoosh")])
P.seg(["There are really three panes.", "The one you touch is just plastic, protecting the other two."],
      {"big": "3 PANES", "sub": "NOT JUST ONE", "color": YELLOW}, tail=0.2)
P.seg(["Up high, the cabin air pushes on that window", "with over a thousand pounds."],
      {"big": "1,000+ POUNDS", "big_size": 84, "sub": "ON EVERY WINDOW", "color": PINK}, tail=0.3)
P.seg(["The hole lets that pressure slip past the middle pane,", "so only the outer one does the work."],
      {"big": "IT LETS AIR PASS", "big_size": 76, "sub": "THE OUTER PANE HOLDS IT ALL", "color": BLUE}, tail=0.4)
P.seg(["And if that one ever breaks, the middle pane takes over.", "It's your backup window."],
      {"big": "THE BACKUP", "sub": "MIDDLE PANE TAKES OVER", "color": GREEN}, tail=0.5)
P.pergunta("Ever noticed that little hole?", "SEEN IT?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
