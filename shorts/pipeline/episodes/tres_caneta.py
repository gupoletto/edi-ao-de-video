"""Why a full pen stops writing (cinematic 3D, one shot). Mon 04/01/2027 00:00Z (Sunday evening in the US). Search: "why
does a full pen stop writing", median 30k, top 6.6M / 1.8M / 672k (measured 02/01).

Shots: a pen leaves a blue line that fades to nothing -> cutaway: full of ink, a tiny ball at the tip -> the ball rolls, picks
up ink and paints the paper -> dried ink glues the ball -> upside down: gravity pulls the ink back and an air bubble gets
in -> fast circles: friction warms the ball, it breaks free and the line is back -> Quark asks.

Facts: ballpoint balls are ~0.5-1.0 mm wide (tungsten carbide); ink is carried by the rolling ball and fed by gravity; ink
can dry at the tip, and writing upside down or a knock can let air in behind the ball. Scribbling shears and warms the ink
so the ball turns again. Ink only comes out while the ball rolls.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease, etiqueta, projetar  # noqa: E402

RB = 1.6
DT = 1 / 60
PRE = 2.0
_C = {}


def caminho(T, segs):
    """Posição da caneta no papel (x, z), se a bolinha rola e se sai tinta, a cada DT."""
    k = tuple(round(x, 2) for x in T)
    if k in _C:
        return _C[k]
    seca = T[2] + segs[2].starts[1] + 0.9
    rab, solta = T[4] + 0.3, T[4] + segs[4].starts[1] - 0.1
    x = z = gira = 0.0
    tab = []
    falha = T[0] + 0.7
    for i in range(-int(PRE / DT), int((T[-1] + 1.5) / DT)):       # já vem riscando antes do 1º quadro
        t = i * DT
        vx, vz = 9.0, 0.0
        tinta, rola = 1.0, 1.0
        if t < T[1]:
            vz = 7.0 * math.cos(t * 7.5)
            tinta = 1 - ease((t - falha) / 0.5)
            rola = tinta
        elif t < T[2]:
            vx = 5.0
        elif t < T[3]:
            vx = 5.0
            tinta = rola = 1 - ease((t - seca) / 0.5)
        elif t < T[4]:
            vx = 4.0
            tinta = rola = 1 - ease((t - T[3] - 1.5) / 0.8)
        else:
            w = 15.0
            r = 3.4 * ease((t - rab) / 0.4) * (1 - ease((t - T[5] + 0.2) / 0.5))
            vx = 1.5 + 4.5 * ease((t - T[5] + 0.4) / 0.6) + r * w * math.cos(w * (t - rab)) * 0.62
            vz = r * w * math.sin(w * (t - rab)) * 0.62
            tinta = rola = ease((t - solta) / 0.5)
        x += vx * DT
        z += vz * DT
        gira += math.hypot(vx, vz) * DT / RB * rola
        tab.append((x, z, tinta, gira))
    _C[k] = tab
    return tab


def estado(t, T, segs):
    tab = caminho(T, segs)
    def ind(q):
        return min(len(tab) - 1, int(round((q + PRE) / DT)))
    i = ind(t)
    x, z, tinta, gira = tab[i]
    seca0 = T[2] + segs[2].starts[1] + 0.4
    solta = T[4] + segs[4].starts[1] - 0.1
    ini = 0 if t < T[1] else ind(T[1]) if t < T[3] else ind(T[3]) if t < T[4] else ind(T[4])
    passo = max(1, (i - ini) // 400)
    rastro = [[round(tab[j][0] - x, 3), round(tab[j][1] - z, 3), round(tab[j][2], 2)] for j in range(ini, i + 1, passo)]
    e = {"t": t, "fov": 40, "s": x, "zig": z, "bola": gira, "caminho": rastro or [[0, 0, 0]], "flui": gira * 1.3, "nivel": 40.0,
         "corte": ease((t - T[0] - segs[0].starts[1] + 0.3) / 0.7), "calor": 0.0, "ar": 0.0, "vira": 0.0, "reto": 0.0, "marca": 0.0}
    e["reto"] = ease((t - T[1] + 0.6) / 0.8)
    e["seca"] = ease((t - seca0) / 0.9) if t < T[3] else (0.0 if t < T[4] else 1 - ease((t - solta + 0.5) / 0.6))
    if T[3] <= t < T[4]:
        e["vira"] = math.pi * ease((t - T[3] - 0.05) / 0.8)
        e["ar"] = ease((t - T[3] - 1.3) / 1.2)
        e["nivel"] = 40.0
    if t >= T[4]:
        e["calor"] = ease((t - T[4] - 0.6) / 0.6) * (1 - ease((t - T[5] + 0.3) / 0.5))
        e["reto"] = 1 - 0.6 * ease((t - T[5] + 0.4) / 0.8)
    K = [(0.0, [-15, 20, 47], [-2.0, 5.0, 0]),
         (1.5, [-9, 14, 30], [-2.0, 1.6, 0]),
         (T[1] - 0.7, [-4, 10, 33], [0.6, 4.0, 0]),
         (T[1] + 0.8, [-3, 6.0, 19], [0.2, 1.7, 0]),
         (T[2] - 0.3, [-1.5, 5.0, 17.5], [0.2, 1.5, 0]),
         (T[2] + 1.6, [1.5, 4.6, 15.5], [0.2, 1.35, 0]),
         (T[3] - 0.05, [1.0, 4.4, 14.5], [0.2, 1.25, 0]),
         (T[3] + 1.0, [-1, 2.5, 23], [0.2, 2.6, 0]),
         (T[4] - 0.05, [0, 2.8, 20], [0.2, 2.9, 0])]
    K2 = [(T[4], [-4, 12, 23], [0.0, 1.2, 0]),
          (T[4] + 1.6, [-3, 13, 25], [-1.0, 1.0, 0]),
          (T[5], [-5, 15, 32], [-3.0, 1.0, 0]),
          (max(T[-1], T[5] + 0.5), [-8, 17, 38], [-4.5, 1.5, 0])]
    e["cam"], e["alvo"] = camera(K if t < T[4] else K2, t)
    return e


def rotulos(ctx, t, T):
    e = estado(t, T, P.segs)

    def marca(p, txt, cor, a):
        x, y = projetar(e["cam"], e["alvo"], 40, p)
        etiqueta(ctx, txt, x, y, cor, a, 40)
    marca([5.2, 2.0, 0], "TINY BALL", (1.0, 0.86, 0.3), ease((t - T[1] - 0.7) / 0.3) * (1 - ease((t - T[1] - 2.6) / 0.3)))
    s = T[2] + P.segs[2].starts[1]
    marca([-5.0, 3.1, 0], "DRIED INK", (1.0, 0.5, 0.45), ease((t - s - 1.0) / 0.3) * (1 - ease((t - T[3] + 0.15) / 0.15)))
    marca([4.6, 2.9, 0], "AIR BUBBLE", (1.0, 0.5, 0.45), ease((t - T[3] - 2.0) / 0.3) * (1 - ease((t - T[4] + 0.15) / 0.15)))


P = Plano("caneta.js", estado, rotulos)
P.seg(["This pen just died.", "But look inside: it's completely full."],
      {"title": "FULL, BUT DEAD"}, tail=0.3, sfx=[(1, 0.0, "whoosh")])
P.seg(["At the tip, there's a tiny ball, about as wide as a pinhead.", "It rolls through the ink, and paints it onto the paper."],
      {"big": "IT'S A PAINT ROLLER", "big_size": 72, "sub": "A VERY SMALL ONE", "color": BLUE}, tail=0.2)
P.seg(["No rolling, no ink.", "So if ink dries around the ball, it's glued in place."],
      {"big": "STUCK", "sub": "GLUED BY ITS OWN INK", "color": PINK}, tail=0.5)
P.seg(["Or write upside down. The ink slides back,", "and an air bubble sneaks in."],
      {"big": "UPSIDE DOWN", "big_size": 88, "sub": "THE INK RUNS AWAY", "color": YELLOW}, tail=0.5)
P.seg(["That's why scribbling works.", "The friction breaks the ball free, and it rolls again."],
      {"big": "SCRIBBLE!", "sub": "IT REALLY WORKS", "color": GREEN}, tail=0.6)
P.pergunta("Scribble it, or toss it?", "SCRIBBLE OR TOSS?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
