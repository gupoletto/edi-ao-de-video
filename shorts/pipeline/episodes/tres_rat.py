"""When both engines die, a tiny propeller falls out of the plane (cinematic 3D). Fri 01/01/2027 20:00Z. Search: "ram air
turbine airplane", median 65k (measured 31/12; "No Fuel Over the Atlantic With 306 People" 412k). Aviation twists are the
channel's best topic (jet engine start: 1,056).

Shots: engines flame out over the ocean, the propeller drops from the belly -> dead fan, no power -> close on the prop
with the wind streaming through it -> see-through plane: blue hydraulic lines to the wings and tail, yellow electric line
to the cockpit -> gliding to an island runway, touchdown -> Quark asks.

Facts: the ram air turbine (RAT) deploys automatically (or by switch) when main power is lost; airflow spins it and it
drives a hydraulic pump and/or a small generator for flight controls and essential instruments. Air Transat 236 (24 Aug
2001, A330, 306 on board) ran out of fuel over the Atlantic and glided ~65 nautical miles (75 miles) for 19 minutes to
Lajes, Azores; everyone survived. The RAT is drawn a bit larger than real, on the belly behind the wing (as on Boeing
777/787; on the A330 it sits under the right wing).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease  # noqa: E402

YM = -150
BASE = 6.15
RX, RY, RZ = -9.5, -2.75, 1.7


def estado(t, T, segs):
    morre = 0.35
    cai = T[0] + 1.75                               # "...this tiny propeller..."
    e = {"t": t, "fov": 40, "pos": [0, 0.6 * math.sin(t * 0.9), 0], "rumo": 0.0, "rola": 0.05 * math.sin(t * 0.8),
         "arfa": -0.02, "trem": 0.0, "roda": 0.0, "nuv": 85 * t, "ilha": 0.0, "ilhaX": 0.0, "fumaca": -1.0, "toqueX": 0.0,
         "raiox": 0.0, "pulso": 0.0, "leme": 0.0}
    v = max(0.0, t - morre)
    e["fan"] = 24 * min(t, morre) + 24 * 1.1 * (1 - math.exp(-v / 1.1)) + 0.5 * v
    e["quente"] = 1 - ease(v / 0.9) if v < 0.9 else 0.0
    if 0.25 < v < 0.7:
        e["quente"] *= 0.45 + 0.55 * abs(math.sin(v * 24))
    k = (t - cai) / 0.55
    e["rat"] = 0.0 if k < 0 else min(1.06, ease(k) + (0.06 * math.sin(min(1.0, (k - 1) / 0.5) * math.pi) if k > 1 else 0))
    w = max(0.0, t - cai - 0.35)
    e["gira"] = 21 * (w - 0.9 * (1 - math.exp(-w / 0.9)))
    e["borrao"] = ease(w / 1.5)
    e["fluxo"] = max(0.35 * ease((t - cai) / 0.5) * (1 - ease((t - T[1]) / 0.6)),
                     ease((t - T[2]) / 0.6) * (1 - 0.7 * ease((t - T[3]) / 0.6)))
    if t < T[4]:
        e["raiox"] = ease((t - T[3] - 0.1) / 0.8)
        e["pulso"] = ease((t - T[3] - 0.5) / 2.0) * 1.02
        e["leme"] = 0.42 * math.sin((t - T[3]) * 3.4) * ease((t - T[3] - 1.6) / 0.6)
        e["rola"] += 0.10 * math.sin((t - T[3]) * 3.4 - 0.9) * ease((t - T[3] - 1.9) / 0.8)
        K = [(0.0, [46, 7, 44], [1, -2, 5]),
             (cai - 0.05, [6, -9.5, 20], [-7.4, -4.4, 2.2]),
             (cai + 0.9, [0.5, -8.5, 13.5], [-8.6, -5.0, 1.8]),
             (T[1] - 0.2, [0.5, -8.0, 13.0], [-8.6, -5.0, 1.8]),
             (T[1] + 1.3, [21, -3.5, 19.5], [8.0, -3.2, 9.6]),
             (T[2] - 0.5, [18, -3.0, 18.0], [8.4, -3.2, 9.6]),
             (T[2] + 0.1, [11, -9.5, 19], [0, -4.6, 5]),
             (T[2] + 1.0, [-1.2, -7.6, 9.0], [-9.0, -5.4, 1.7]),
             (T[3] - 0.3, [-3.4, -8.0, 10.0], [-9.2, -5.4, 1.7]),
             (T[3] + 0.5, [30, 4, 40], [-6, -4.6, 1.5]),
             (T[3] + 1.7, [76, 50, 72], [5.5, -5, 0]),
             (T[4], [66, 56, 74], [5.0, -5, 0])]
        e["cam"], e["alvo"] = camera(K, t)
        return e
    pousa = T[4] + segs[4].starts[1] - 0.15          # "and everyone..." -> toque
    e["rat"], e["fluxo"] = 1.0, 0.0
    if t < pousa:
        u = t - T[4]                                 # planando para a ilha
        e.update(ilha=1.0, ilhaX=560.0, nuv=T[4] * 85, rola=0.03 * math.sin(t), arfa=-0.05)
        e["pos"] = [-420 + 60 * u, -28 - 9 * u, 0]
        x, y, _ = e["pos"]
        e["cam"] = [x - 118 + 6 * u, y + 34, 62 - 5 * u]
        e["alvo"] = [x + 46, y - 14, -6]
        return e
    u = t - pousa
    toque = 1.0
    x = -150 + 70 * u - 4.0 * max(0.0, u - toque) ** 2
    if u > 4:
        x = -150 + 280 - 36 + 38 * (u - 4)
    y = YM + BASE + 0.25 + 9.0 * max(0.0, 1 - u / toque) ** 1.4
    e.update(ilha=1.0, ilhaX=0.0, nuv=0.0, pos=[x, y, 0], rola=0.0, arfa=0.07 * (1 - ease((u - toque - 0.1) / 1.1)), trem=1.0,
             roda=0.0 if u < toque else 60 * (u - toque), fumaca=u - toque, toqueX=-150 + 70 * toque)
    e["cam"] = [x + 108 - 9 * u, YM + 13 + 1.5 * u, 84 - 3 * u]
    e["alvo"] = [x + 6, YM + 2.5, 0]
    return e


P = Plano("rat.js", estado)
P.seg(["If every engine dies, this tiny propeller falls out of the plane.", "And it can save everyone on board."],
      {"title": "THE LAST BACKUP"}, tail=0.1, sfx=[(0, 0.3, "swish"), (0, 1.8, "thud")])
P.seg(["No engines means no main power,", "and without power, the pilots can't steer."],
      {"big": "NO POWER", "sub": "NO STEERING", "color": PINK}, tail=0.2)
P.seg(["But the plane is still slicing through the air,", "so the wind itself spins the blades."],
      {"big": "THE WIND SPINS IT", "big_size": 76, "sub": "NO FUEL NEEDED", "color": BLUE}, tail=0.2)
P.seg(["That makes just enough power to move the controls,", "and keep the cockpit screens alive."],
      {"big": "JUST ENOUGH", "big_size": 88, "sub": "STEERING + SCREENS", "color": YELLOW}, tail=0.3)
P.seg(["In 2001, a jet ran dry over the Atlantic and glided seventy-five miles.", "All three hundred and six people survived."],
      {"big": "75 MILES", "sub": "WITH ZERO ENGINES", "color": GREEN}, tail=0.5)
P.pergunta("Did you know planes had this?", "DID YOU KNOW?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
