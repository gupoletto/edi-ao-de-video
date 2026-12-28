"""Train wheels are secretly cones, and that is how trains steer (cinematic 3D, one shot). Tue 29/12/2026 17:00Z.
Search: "how do trains turn", median 47k (measured 28/12; top video 1.4M). The 24/12 video was the ballast.

Shots: a train rushes through a curve -> the body fades and only one wheelset is left -> yellow lines show the tread is
a cone -> in a curve the axle slides outward: the outside wheel (blue ring) rolls on its fat side, the inside one (red)
on its thin side -> so the outside covers more track per turn and the axle steers itself -> flange as a backup, sparks.

Physics: rolling radius r = r0 +/- lambda*y (lambda = conicity, y = sideways shift); both wheels turn together on a solid
axle, so the pair curves with radius r0*b/(lambda*y). Real tread conicity ~1:20 to 1:40 and shifts of a few mm; here cone
and shift are drawn ~10x bigger (stated on screen). Flanges touch only in tight curves, one source of curve squeal.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease  # noqa: E402

DT = 1 / 120
_S = {}


def velocidade(t, T):
    v = 21 + (2.6 - 21) * ease((t - T[1] + 1.3) / 1.5)
    if t > T[2]:
        v += 0.9 * ease((t - T[2]) / 0.8)
    if t > T[3]:
        v += 1.2 * ease((t - T[3]) / 1.0)
    if t > T[5] - 0.2:
        v += 5 * ease((t - T[5] + 0.2) / 1.0)
    return v


def andar(t, T):
    """Metros andados: calibrado para entrar na 2ª curva (s = 128) no começo do ato 3."""
    k = tuple(round(x, 2) for x in T)
    if k not in _S:
        x, tab = 0.0, []
        for i in range(int(T[-1] / DT) + 3):
            tab.append(x)
            x += velocidade(i * DT, T) * DT
        base = 129.0 - tab[int(T[2] / DT)]
        _S[k] = [v + base for v in tab]
    tab = _S[k]
    return tab[min(len(tab) - 1, max(0, int(t / DT)))]


def estado(t, T, segs):
    s = andar(t, T)
    raspa = T[4] + 1.5
    d = 0.046 * ease((t - T[2] - 0.7) / 1.6) + 0.021 * ease((t - raspa) / 0.6)
    K = [(0.0, [25, 1.9, 7.6], [3, 1.6, 0]),
         (T[1] - 1.0, [13, 2.3, 6.8], [1, 1.35, 0]),
         (T[1] + 0.5, [5.2, 1.5, 2.6], [0, 0.32, 0]),
         (T[1] + 2.0, [5.7, 0.62, 0.3], [0, 0.34, 0]),
         (T[2], [5.7, 0.62, 0.1], [0, 0.34, 0]),
         (T[3], [5.6, 0.70, 0.0], [0, 0.34, 0]),
         (T[3] + 1.4, [4.4, 4.3, 0.1], [-0.6, 0.0, 0]),
         (T[4], [4.3, 4.6, 0.1], [-0.7, 0.0, 0]),
         (T[4] + 1.5, [1.9, 0.72, -0.42], [0, 0.16, 0.62]),
         (T[5], [2.0, 0.70, -0.5], [0, 0.16, 0.62]),
         (max(T[-1], T[5] + 0.1), [3.6, 1.1, -0.9], [0, 0.3, 0.3])]
    cam, alvo = camera(K, t)
    return {"t": t, "fov": 40, "cam": cam, "alvo": alvo, "s": s, "giro": s / 0.46, "desl": d,
            "trem": 1 - ease((t - T[1] + 1.1) / 0.9),
            "cone": ease((t - T[1] - 1.2) / 0.4) * (1 - ease((t - T[2] - 0.3) / 0.5)),
            "aneis": ease((t - T[2] - 0.8) / 0.4) * (1 - ease((t - T[4] - 0.2) / 0.5)),
            "rastro": [andar(T[3] - 0.3, T), s if t > T[3] - 0.3 else 0.0],
            "faisca": ease((t - raspa - 0.4) / 0.3) * (1 - ease((t - T[5] - 0.2) / 0.5))}


P = Plano("trem_cone.js", estado)
P.seg(["Trains have no steering wheel.", "So how do they turn?"],
      {"title": "HOW TRAINS TURN"}, tail=0.5, sfx=[(0, 1.0, "whoosh")])
P.seg(["Look at the wheels. They're not flat.", "They're secretly shaped like cones."],
      {"big": "SECRET CONES", "big_size": 88, "sub": "SHAPE EXAGGERATED", "color": YELLOW}, tail=0.3)
P.seg(["In a curve, the axle slides outward.", "Now the outside wheel rolls on its fat side, and the inside one on its thin side."],
      {"big": "FAT SIDE, THIN SIDE", "big_size": 66, "sub": "BLUE = BIGGER · RED = SMALLER", "color": BLUE}, tail=0.2)
P.seg(["With every spin, the bigger side covers more track.", "So the axle steers itself."],
      {"big": "IT STEERS ITSELF", "big_size": 74, "sub": "NO MOTOR, NO COMPUTER", "color": GREEN}, tail=0.3)
P.seg(["And this metal lip? It's just the backup.", "When it scrapes the rail in a sharp curve, you hear that squeal."],
      {"big": "THE BACKUP", "sub": "THE LIP THAT SQUEALS", "color": PINK}, tail=0.4)
P.pergunta("Ever heard a train squeal?", "HEARD IT?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
