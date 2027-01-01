"""Striped toothpaste has no stripes inside the classic tube (cinematic 3D, one shot). Sat 02/01/2027 15:00Z. Search: "how
does a toothpaste get stripes", median 30k, top 11.8M (measured 01/01). Everyday object + twist (escalator: 1,181 in 16 h).

Shots: a striped ribbon lands on a brush -> the front of the tube fades: inside it's plain white -> a small ring of red
paste sits around a hidden pipe -> squeeze: white goes down the pipe, red is pushed through tiny holes and paints the
stripes -> modern tubes: colors packed side by side, too thick to mix -> Quark asks.

Facts: Leonard Marinucci's 1950s design (US patent 2,789,731, sold as Stripe): white paste fills most of the tube, colored
paste surrounds an inner pipe at the nozzle and enters through small holes, laying stripes on the white. Many current
brands instead fill the tube with the colors already side by side; the pastes are thick (shear-thinning) and do not mix.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease, etiqueta, projetar, topo_escuro  # noqa: E402

FIO = 6.9


def estado(t, T, segs):
    abre = T[0] + segs[0].starts[1] - 0.2                # "But inside..." -> corte
    some = T[1] - 0.2
    sai = T[3] + 0.2
    novo = T[4] + 0.1
    e = {"t": t, "fov": 40, "modo": 0, "anel": 0.0}
    e["casca"] = 1 - ease((t - abre) / 0.7)
    e["cano"] = ease((t - T[2] - 0.2) / 0.4) * (1 - ease((t - T[3] - 0.3) / 0.5))
    e["furo"] = ease((t - T[2] - 2.0) / 0.4) * (1 - 0.55 * ease((t - T[3] - 2.0) / 0.5)) * (1 - ease((t - T[4] + 0.2) / 0.3))
    if t < some + 0.5:                                    # gancho: fita caindo na escova
        u = t + 0.9
        e["fio"] = FIO + 3
        e["deita"] = min(9.6, 3.4 * u)
        e["escx"] = -1.2 + 4.0 - max(0.0, e["deita"] - 1.6) + 0.0
        e["flui"] = 3.4 * min(u, 3.2)
        e["aperto"] = -6.0
        e["esc"] = 1 - ease((t - some) / 0.5)
        if t > some - 0.4:
            e["fio"] = (FIO + 3) * (1 - ease((t - some + 0.4) / 0.5))
            e["deita"] = 0.0 if t > some - 0.1 else e["deita"]
    elif t < novo:
        v = max(0.0, t - sai)
        e["flui"] = 11 + 3.6 * v
        e["fio"] = min(FIO + 3, 3.0 * max(0.0, v - 0.25))
        e["deita"] = min(8.8, 3.0 * max(0.0, v - 0.25 - FIO / 3.0))
        e["aperto"] = -6.0 + 6.2 * ease((t - T[3] + 0.9) / 1.0) + 0.75 * v
        e["esc"] = ease((t - sai - 0.4) / 0.9)
        e["escx"] = 2.8 - max(0.0, e["deita"] - 1.6)
    else:
        v = t - novo
        e["modo"] = 1
        e["flui"] = 30 + 3.4 * v
        e["fio"] = FIO + 3
        e["deita"] = min(8.8, 1.2 + 2.2 * v)
        e["escx"] = 2.8 - max(0.0, e["deita"] - 1.6)
        e["esc"] = 1.0
        e["aperto"] = 0.4 + 0.7 * v
    K = [(0.0, [-9, -4.0, 27], [-1.2, -7.2, 0]),
         (abre, [-7, 0.0, 36], [-0.5, -4.6, 0]),
         (abre + 1.3, [-4, 9.5, 52], [0.3, 8.0, 0]),
         (T[1] - 0.3, [-3, 10.0, 54], [0.3, 8.6, 0]),
         (T[1] + 2.4, [0, 9.0, 44], [0.3, 8.8, 0]),
         (T[2] - 0.5, [1, 4.5, 21], [0.3, 3.0, 0]),
         (T[2] + 1.8, [1, 5.0, 23], [0.3, 3.0, 0]),
         (T[3] - 0.5, [1.2, 3.6, 17], [0.3, 1.9, 0]),
         (T[3] + 1.0, [0.8, 3.4, 19], [0.3, 1.4, 0]),
         (T[3] + 2.7, [0.5, 2.4, 23], [0.1, -0.4, 0]),
         (T[3] + 4.3, [-1, 0.5, 27], [0.0, -4.2, 0]),
         (T[4] - 0.2, [-3, 0.0, 29], [-0.6, -5.4, 0]),
         (T[4] + 1.5, [-3, 6.0, 54], [0.3, 3.2, 0]),
         (max(T[-1], T[5] + 0.3), [-4, 6.0, 60], [0.3, 2.6, 0])]
    e["cam"], e["alvo"] = camera(K, t)
    return e


def rotulos(ctx, t, T):
    topo_escuro(ctx, 0.75)
    e = estado(t, T, P.segs)

    def marca(p, txt, cor, a):
        x, y = projetar(e["cam"], e["alvo"], 40, p)
        etiqueta(ctx, txt, x, y, cor, a, 38)
    fim = 1 - ease((t - T[3] + 0.2) / 0.3)
    marca([0.3, 13.5, 0], "JUST WHITE", (1, 1, 1), ease((t - T[1] - 0.5) / 0.3) * (1 - ease((t - T[1] - 2.2) / 0.3)))
    marca([0, 5.0, 0], "HIDDEN PIPE", (0.55, 0.88, 1.0), ease((t - T[2] - 0.4) / 0.3) * (1 - ease((t - T[3] + 0.8) / 0.3)))
    marca([3.6, 1.0, 0], "TINY HOLES", (1.0, 0.86, 0.3), ease((t - T[2] - 2.2) / 0.3) * fim)


P = Plano("pasta.js", estado, rotulos)
P.seg(["This toothpaste comes out striped.", "But inside the classic tube, there are no stripes."],
      {"title": "WHERE ARE THE STRIPES?"}, tail=0.3, sfx=[(1, 0.0, "whoosh")])
P.seg(["Almost all of it is plain white.", "The red is just a little ring, packed around the nozzle."],
      {"big": "NO STRIPES", "sub": "JUST RED AT THE BOTTOM", "color": PINK}, tail=0.3)
P.seg(["Hidden in that red, there's a pipe,", "with tiny holes near the exit."],
      {"big": "THE SECRET PIPE", "big_size": 78, "sub": "FULL OF TINY HOLES", "color": BLUE}, tail=0.5)
P.seg(["Squeeze, and white shoots down the pipe, while red gets pushed through the holes,", "painting stripes at the last second."],
      {"big": "STRIPES!", "sub": "PAINTED ON THE WAY OUT", "color": YELLOW}, tail=0.4)
P.seg(["Newer tubes just pack the colors side by side.", "The paste is so thick, they never mix."],
      {"big": "THE NEW WAY", "big_size": 92, "sub": "TOO THICK TO MIX", "color": GREEN}, tail=0.4)
P.pergunta("Squeeze from the middle, or the end?", "MIDDLE OR END?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
