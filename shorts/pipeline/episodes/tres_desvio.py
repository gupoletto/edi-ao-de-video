"""How two thin blades of steel steer a whole train onto another track (cinematic 3D). Thu 31/12/2026 00:00Z. Search:
"how do trains change tracks", median 124k (measured 29/12; top 1.6M). Follows the wheel-cone video of 29/12, with a
different mechanism: the turnout.

Shots: train coming at a fork -> the two blades slide a few inches, one closes and one opens -> a single wheelset: its
flange (pink) follows the closed blade onto the branch -> the frog: a gap cut in the rail, the wheel jumps it (clunk)
while a guard rail holds the other wheel -> the whole train peels off -> Quark asks.

Facts: switch blades move about 4-6 inches (here 15 cm = 6 in) and taper to a thin point; the wheel flange follows the
closed blade; the frog is the crossing piece with a flangeway gap; guard rails on the opposite rail keep the wheelset
from taking the wrong side. Geometry here: 95 m radius branch, frog where the branch rail meets the main rail.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease  # noqa: E402

XJ = (2 * 95 * 2 * 0.7525) ** 0.5       # jacaré (16,9 m)


def interp(ch, t):
    if t <= ch[0][0]:
        return ch[0][1]
    for (a, va), (b, vb) in zip(ch, ch[1:]):
        if t < b:
            return va + (vb - va) * (t - a) / (b - a)
    return ch[-1][1]


def estado(t, T, segs):
    s3 = segs[3]
    troca = T[1] + 0.9
    chave = ease((t - troca) / 0.9)
    clunk = T[3] + s3.starts[1] + 0.55              # "Clunk!"
    fim = T[4] - 0.1
    # rodeiro solto: entra na lâmina no ato 2 e chega ao jacaré no "clunk"
    s = interp([(T[2] - 0.6, -4.5), (T[2] + 0.4, -1.2), (T[3] - 0.4, 6.4), (T[3] + 1.5, XJ - 1.3), (clunk, XJ),
                (clunk + 0.5, XJ + 0.75), (fim + 0.8, XJ + 4)], t)
    v = t - clunk
    pulo = max(0.0, 1 - abs(v) / 0.14) if abs(v) < 0.14 else 0.0
    rod = ease((t - T[2] + 0.7) / 0.5) * (1 - ease((t - fim) / 0.5))
    if t < T[2]:
        trem = {"s": -46 + 9.5 * t, "op": 1 - ease((t - T[1] + 0.9) / 0.7)}
    else:
        trem = {"s": -6 + 17 * (t - fim), "op": ease((t - fim) / 0.35)}
    K = [(0.0, [12.5, 3.1, -1.6], [-9, 0.55, 0.2]),
         (T[1] - 0.5, [8.0, 3.0, -0.6], [-2.5, -0.1, 0.1]),
         (T[1] + 0.9, [5.9, 2.9, 0.05], [1.1, -0.35, 0.05]),
         (T[2] - 0.2, [5.6, 2.7, 0.05], [1.1, -0.35, 0.05]),
         (T[2] + 1.0, [5.4, 1.5, 0.2], [0.2, 0.0, 0.0]),
         (T[3] - 0.4, [11.6, 1.5, 0.6], [6.4, 0.0, 0.2]),
         (T[3] + 0.5, [17.2, 1.6, 0.7], [11.8, -0.1, 0.6]),
         (T[3] + 1.5, [XJ + 3.9, 1.6, 0.35], [XJ, -0.42, 0.72]),
         (fim, [XJ + 3.6, 1.5, 0.3], [XJ, -0.40, 0.72]),
         (fim + 1.5, [33, 10.5, -8.5], [13, 0.0, 2.4]),
         (T[5], [41, 12.5, -9.5], [19, 0.3, 4.2]),
         (max(T[-1], T[5] + 0.1), [47, 14.0, -10], [24, 0.4, 6.0])]
    cam, alvo = camera(K, t)
    return {"t": t, "fov": 40, "cam": cam, "alvo": alvo, "chave": chave, "rod": [s, rod], "pulo": pulo, "trem": trem,
            "brL": (1 - 0.6 * ease((t - T[1] + 0.8) / 0.4) * (1 - ease((t - T[1] - 0.3) / 0.4))) * (1 - ease((t - T[3] - 0.2) / 0.5)),
            "brF": ease((t - T[3] - 0.6) / 0.5) * (1 - ease((t - fim) / 0.6)),
            "brC": ease((t - T[3] - 0.6) / 0.5) * (1 - ease((t - fim) / 0.6)),
            "ramal": ease((t - fim - 0.3) / 0.6) * (1 - ease((t - fim - 2.6) / 0.6)),
            "faisca": max(0.0, 1 - max(0.0, v) / 0.35) if v > -0.02 else 0.0}


P = Plano("desvio.js", estado)
P.seg(["Two thin blades of steel decide", "where this whole train goes."],
      {"title": "THE TRACK SWITCH"}, tail=0.3, sfx=[(0, 1.0, "whoosh")])
P.seg(["They slide just a few inches.", "One closes against the rail, and the other leaves a gap."],
      {"big": "ONLY A FEW INCHES", "big_size": 70, "sub": "THE YELLOW BLADES", "color": YELLOW}, tail=0.3)
P.seg(["Every wheel has a lip on the inside.", "The lip hugs the closed blade, and the train has to follow."],
      {"big": "FOLLOW THE LIP", "big_size": 80, "sub": "PINK = WHEEL LIP", "color": PINK}, tail=0.3)
P.seg(["But now it has to cross the other rail. So there's a gap cut in the steel.", "Clunk! That's the sound you hear."],
      {"big": "THE CLUNK", "sub": "THIS PART IS CALLED A FROG", "color": BLUE}, tail=0.5)
P.seg(["Four hundred tons, steered by a few inches of steel."],
      {"big": "400 TONS", "sub": "A FEW INCHES OF STEEL", "color": GREEN}, tail=0.9)
P.pergunta("Did you know that part's called a frog?", "A FROG?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
