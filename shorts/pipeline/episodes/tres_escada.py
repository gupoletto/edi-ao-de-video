"""Escalator brushes are not for cleaning shoes, and how stairs turn flat (cinematic 3D, one shot). Thu 31/12/2026
17:00Z. Search: "how does an escalator work", median 9k but top 1.2M (measured 30/12): outlier-driven pick, with the
well-known "brushes" twist as the hook.

Shots: a shoe riding next to the brushes -> the gap between moving step and still wall flashes red -> the side fades and
two hidden tracks light up: blue for the front wheels, red for the back wheels -> at the top the steps fold flat -> one
green step flips upside down and rides back underneath -> Quark asks.

Facts: the skirt brushes (skirt deflectors) keep shoes and clothes away from the gap between step and skirt panel; each
step has two pairs of rollers (chain and trailing) on two separate tracks, and the changing distance between the tracks
keeps the treads level on the slope and flat at the landings; steps return upside down under the escalator. Geometry
is real: 30 deg, 0.40 m treads, ~0.2 m rise, closed chain path of 22.7 m with 55 steps.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease  # noqa: E402


def estado(t, T, segs):
    s = 0.15 + 0.42 * t
    corte = ease((t - T[2] - 0.2) / 0.9)
    K = [(0.0, [-1.05, 0.62, 0.02], [0.05, 0.12, 0.44]),
         (T[1] - 0.2, [-0.72, 0.40, 0.14], [0.08, 0.08, 0.47]),
         (T[1] + 1.2, [-0.50, 0.24, 0.27], [0.06, 0.03, 0.51]),
         (T[2] - 0.2, [-0.44, 0.21, 0.30], [0.08, 0.03, 0.51]),
         (T[2] + 1.6, [4.4, 1.9, 5.0], [4.55, 1.15, 0.0]),
         (T[3], [5.2, 2.25, 4.6], [5.3, 1.6, 0.0]),
         (T[3] + 1.5, [7.6, 3.75, 5.2], [7.6, 2.8, 0.0]),
         (T[4] - 0.4, [8.9, 3.6, 4.8], [8.95, 2.8, 0.0]),
         (T[4] + 0.6, [9.6, 3.2, 4.3], [9.5, 2.72, 0.0]),
         (T[4] + 2.4, [9.4, 3.0, 4.4], [9.25, 2.62, 0.0]),
         (T[5] + 0.2, [4.9, 2.4, 17.5], [4.75, 0.7, 0.0]),
         (max(T[-1], T[5] + 0.3), [4.9, 2.6, 19.0], [4.75, 0.7, 0.0])]
    cam, alvo = camera(K, t)
    segue = 1 - ease((t - T[2] + 0.2) / 1.7)
    return {"t": t, "fov": 40, "cam": cam, "alvo": alvo, "s": s, "corte": corte, "pe": 5, "segue": segue,
            "tenis": 1.0 if t < T[2] + 1.7 else 0.0,
            "brE": (0.4 + 0.6 * abs(((t * 1.3) % 2) - 1)) * (1 - ease((t - T[1] - 0.6) / 0.6)),
            "brG": ease((t - T[1] - 0.9) / 0.4) * (1 - ease((t - T[2] + 0.1) / 0.3)),
            "brT": ease((t - T[2] - 1.1) / 0.6) * (1 - 0.6 * ease((t - T[5]) / 0.8)),
            "marca": ease((t - T[3] - 1.6) / 0.6)}


P = Plano("escada.js", estado)
P.seg(["These escalator brushes", "are not for cleaning your shoes."],
      {"title": "NOT A SHOE BRUSH"}, tail=0.4, sfx=[(0, 1.0, "whoosh")])
P.seg(["They keep your foot away from this gap,", "where moving steps slide past a wall that doesn't move."],
      {"big": "THE GAP", "sub": "IT CAN GRAB A SHOE", "color": PINK}, tail=0.3)
P.seg(["And the weird part is underneath.", "Every step rides on four wheels, on two hidden tracks."],
      {"big": "2 HIDDEN TRACKS", "big_size": 78, "sub": "BLUE WHEELS · RED WHEELS", "color": BLUE}, tail=0.3)
P.seg(["On the slope, the tracks hold each step level.", "At the top they line up, and the stairs fold flat."],
      {"big": "STAIRS GO FLAT", "big_size": 82, "sub": "THE TRACKS DO IT", "color": YELLOW}, tail=0.3)
P.seg(["Then every step flips upside down,", "and rides back under your feet."],
      {"big": "UPSIDE DOWN", "big_size": 88, "sub": "FOLLOW THE GREEN STEP", "color": GREEN}, tail=1.2)
P.pergunta("Did you ever clean your shoes there?", "BE HONEST")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
