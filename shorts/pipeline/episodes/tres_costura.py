"""How a sewing machine ties a stitch without the needle ever letting go (cinematic 3D, one shot). Wed 30/12/2026
17:00Z. Search: "how does a sewing machine work", median 306k (measured 29/12; outlier 2.4M on this same question).

Shots: machine sewing fast -> close on the needle: the eye is at the pointed end -> needle rises, the thread bulges
into a loop and the rotating hook catches it -> the hook carries the loop all the way around the bobbin -> take-up lever
pulls tight, both threads lock in the middle of the cloth -> back to full speed -> Quark asks.

Facts: lockstitch (rotary hook). The needle's eye is near its point; the slack loop forms as the needle starts to rise;
the hook passes the loop around the bobbin case, so the lower thread ends up inside the loop; the take-up lever
tightens it. Home machines run at up to ~800-1,000 stitches per minute. Stitch length and cloth thickness are enlarged.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease  # noqa: E402


def interp(chaves, t):
    if t <= chaves[0][0]:
        return chaves[0][1]
    for (a, va), (b, vb) in zip(chaves, chaves[1:]):
        if t < b:
            return va + (vb - va) * (t - a) / (b - a)
    return chaves[-1][1]


def estado(t, T, segs):
    s2 = segs[2]
    gira = T[2] + s2.starts[1]              # "a spinning hook grabs it"
    # fase: rápido na abertura, câmera lenta guiada pela narração, rápido no fim
    F = [(0.0, 0.0), (T[1] - 0.9, 3.4 * (T[1] - 0.9)), ]
    base = int(F[-1][1]) + 2
    F += [(T[1] + 0.2, base + 0.02), (T[1] + 1.2, base + 0.14), (T[2] - 0.2, base + 0.49), (gira - 0.1, base + 0.595),
          (T[3], base + 0.655), (T[4] - 0.5, base + 0.90), (T[4] + 1.6, base + 1.0), (T[4] + 2.4, base + 1.35)]
    if t > T[4] + 2.4:
        x = t - T[4] - 2.4
        fase = base + 1.35 + 0.7 * x + 1.1 * x * x if x < 1.4 else base + 1.35 + 0.98 + 2.156 + 3.6 * (x - 1.4)
    else:
        fase = interp(F, t)
    K = [(0.0, [-9, 9.5, 27], [4.5, 4.6, 0]),
         (T[1] - 0.8, [-3.0, 3.0, 13.5], [0.2, 1.0, 0]),
         (T[1] + 0.9, [-1.8, 1.5, 8.6], [0.0, 0.25, 0]),
         (T[2] - 0.6, [-1.3, -0.2, 8.8], [0.0, -1.0, 0]),
         (T[2] + 0.8, [1.0, -1.3, 8.8], [0.05, -2.1, 0]),
         (T[3], [1.3, -1.7, 10.0], [0.0, -2.6, 0]),
         (T[4] - 0.4, [1.6, -1.6, 10.4], [0.0, -2.6, 0]),
         (T[4] + 0.9, [-1.2, 0.7, 7.4], [-0.75, -0.55, 0]),
         (T[4] + 2.6, [-1.5, 1.0, 8.0], [-0.7, -0.6, 0]),
         (T[5], [-5.0, 5.0, 19.0], [1.2, 1.8, 0]),
         (max(T[-1], T[5] + 0.1), [-7.0, 6.5, 23.0], [2.5, 3.0, 0])]
    cam, alvo = camera(K, t)
    perto = ease((t - T[1] + 1.6) / 1.2) * (1 - ease((t - T[5] + 0.9) / 0.9))
    return {"t": t, "fov": 40, "cam": cam, "alvo": alvo, "fase": fase, "corte": perto, "corpo": 1.0,
            "brFuro": ease((t - T[1] - 0.8) / 0.4) * (1 - ease((t - T[2] + 0.5) / 0.4)),
            "brGancho": ease((t - gira + 0.2) / 0.4) * (1 - ease((t - T[4]) / 0.5)),
            "brBobina": ease((t - T[3] - 0.3) / 0.5) * (1 - ease((t - T[4] - 0.3) / 0.6))}


P = Plano("costura.js", estado)
P.seg(["This needle never lets go of its thread.", "So who's tying the stitches?"],
      {"title": "WHO TIES THE KNOT?"}, tail=0.2, sfx=[(0, 1.0, "whoosh")])
P.seg(["Look closely. The hole is at the tip,", "so the needle pushes the thread down through the cloth."],
      {"big": "HOLE AT THE TIP", "big_size": 78, "sub": "NOT AT THE TOP", "color": YELLOW}, tail=0.2)
P.seg(["When it pulls back up, the thread bulges into a loop.", "And a spinning hook grabs it."],
      {"big": "THE HOOK", "sub": "HIDDEN UNDER THE TABLE", "color": PINK}, tail=0.2)
P.seg(["The hook swings that loop all the way around a second spool,", "with its own thread."],
      {"big": "A SECOND THREAD", "big_size": 76, "sub": "BLUE = THE HIDDEN SPOOL", "color": BLUE}, tail=0.3)
P.seg(["Pull tight, and the two threads lock inside the cloth.", "Up to a thousand times a minute."],
      {"big": "LOCKED", "sub": "1,000 STITCHES A MINUTE", "color": GREEN}, tail=0.5)
P.pergunta("Did you know there were two threads?", "TWO THREADS?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
