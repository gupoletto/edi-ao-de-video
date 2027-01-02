"""Why a soda can has to hiss before it opens (cinematic 3D, one shot). Sun 03/01/2027 15:00Z. Search: "why soda can has a
hole in tab", median 25k, top 34.2M / 15.9M (measured 02/01). Everyday object + twist (escalator: 1,434).

Shots: a finger lifts the tab, psst -> the can splits open: pressure pushes up on the lid -> tab phase 1: nose is the pivot,
the rivet lifts and a tiny vent cracks -> phase 2: the rivet is the pivot, the nose pushes the door in along the scored
line -> tab spins around and its hole holds a straw -> Quark asks.

Facts: a sealed soda can holds roughly 30 psi or more at room temperature (car tire: 30-35 psi). The stay-on tab first works
as a second-class lever (fulcrum at the nose, lifting the rivet and venting the can), then as a first-class lever
(fulcrum at the rivet) pushing the scored panel in; without venting, the pressure would push back on the panel (~20 lb).
The tab hole does hold a straw, though that is not why it was designed, so the script calls it a bonus.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
import core  # noqa: E402
from core import BLUE, GREEN, PINK, SR, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease, etiqueta, projetar  # noqa: E402


def _psst():
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    esp = np.fft.rfft(np.random.default_rng(7).standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    esp *= np.exp(-((f - 5200) / 2600) ** 2)
    a = np.fft.irfft(esp, n)
    a /= np.abs(a).max()
    clique = np.exp(-t * 90) * np.sin(2 * np.pi * 1900 * t) * 0.5
    return (0.55 * a * np.minimum(1, t / 0.006) * np.exp(-t * 4.2) + clique).astype(np.float32)


core.SFX["psst"] = _psst


def estado(t, T, segs):
    h = 0.75                                              # psst do gancho
    vent = T[2] + segs[2].starts[1] + 1.15                # psst explicado
    emp = T[3] + segs[3].starts[1] - 0.1                  # bico empurra a porta
    vira = T[4] - 0.1
    can = T[4] + segs[4].starts[1] + 0.3
    e = {"t": t, "fov": 40, "corteZ": 12.0, "ang1": 0.0, "ang2": 0.0, "porta": 0.0, "press": 0.0, "vaza": 0.0, "dedo": 1.0,
         "risco": 0.0, "ponto1": 0.0, "ponto2": 0.0, "gira": 0.0, "canudo": 0.0, "gas": 0.0}
    if t < T[1] - 0.1:
        e["ang1"] = 0.20 * ease((t - 0.25) / 0.55)
        e["vaza"] = ease((t - h) / 0.08) * (1 - ease((t - h - 0.9) / 1.2))
        volta = ease((t - T[1] + 0.7) / 0.5)              # rebobina: lata fechada de novo
        e["ang1"] *= 1 - volta
        e["dedo"] = 1 - volta
    else:
        e["dedo"] = ease((t - T[2] - 0.1) / 0.6)
        e["ang1"] = 0.22 * ease((t - vent + 1.1) / 1.2) * (1 - ease((t - emp) / 0.4))
        e["vaza"] = ease((t - vent) / 0.08) * (1 - ease((t - vent - 0.7) / 1.2))
    e["corteZ"] = 12.0 - 12.0 * ease((t - T[1] + 0.2) / 1.0) + 12.0 * ease((t - vira) / 0.7)
    e["press"] = ease((t - T[1] - 0.8) / 0.5) * (1 - ease((t - vent) / 0.9))
    e["gas"] = ease((t - vent) / 0.2) * (1 - 0.6 * ease((t - vent - 1.5) / 1.5))
    q = ease((t - emp) / 1.5)
    e["ang2"] = 0.95 * q
    nx, ny = 3.0 * np.cos(e["ang2"] + e["ang1"]), 3.0 * np.sin(e["ang2"] + e["ang1"])
    e["porta"] = float(max(0.0, np.arctan2(max(0.0, ny - 0.75), max(0.15, nx - 1.5)))) if t > emp else 0.0
    if q >= 1:
        e["porta"] = float(np.arctan2(3.0 * np.sin(0.95) - 0.75, 3.0 * np.cos(0.95) - 1.5))
    e["risco"] = ease((t - T[3] - 1.0) / 0.4) * (1 - ease((t - T[4]) / 0.3))
    e["ponto1"] = ease((t - T[2] - 0.9) / 0.3) * (1 - ease((t - T[3] - 0.1) / 0.3))
    e["ponto2"] = ease((t - T[3] - 0.3) / 0.3) * (1 - ease((t - T[4] + 0.3) / 0.3))
    if t > vira:
        e["ang2"] = 0.95 * (1 - ease((t - vira - 0.3) / 0.5))
        e["dedo"] = 1 - ease((t - vira) / 0.3)
        e["gira"] = np.pi * ease((t - vira - 0.9) / 0.8)
        e["canudo"] = ease((t - can) / 0.6)
    e["ang2"], e["gira"] = float(e["ang2"]), float(e["gira"])
    K = [(0.0, [-9, 20, 36], [-3.2, 0.0, 0]),
         (T[1] - 0.6, [-7, 16, 33], [-2.0, -0.6, 0]),
         (T[1] + 1.2, [-6, 9, 47], [0.3, -6.5, 0]),
         (T[2] - 0.4, [0, 6, 42], [0.3, -4.5, 0]),
         (T[2] + 1.0, [-1, 7.0, 29], [-1.0, -0.6, 0]),
         (vent + 0.5, [1, 6.5, 27], [0.0, 0.0, 0]),
         (T[3] - 0.1, [1, 6.0, 27], [0.3, -0.4, 0]),
         (T[3] + 1.5, [3, 6.5, 25], [0.8, -0.8, 0]),
         (T[4] - 0.3, [4, 6.0, 27], [0.8, -1.2, 0]),
         (T[4] + 1.3, [-9, 24, 29], [0.5, -0.6, 0]),
         (can + 0.8, [-14, 24, 40], [1.0, 1.5, 0]),
         (max(T[-1], can + 1.5), [-18, 24, 52], [0.5, -2.5, 0])]
    e["cam"], e["alvo"] = camera(K, t)
    return e


def rotulos(ctx, t, T):
    e = estado(t, T, P.segs)

    def marca(p, txt, cor, a):
        x, y = projetar(e["cam"], e["alvo"], 40, p)
        etiqueta(ctx, txt, x, y, cor, a, 38)
    verde = (0.45, 1.0, 0.72)
    marca([4.6, 2.6, 0], "PIVOT: THE NOSE", verde, e["ponto1"])
    marca([0.5, 4.3, 0], "PIVOT: THE RIVET", verde, e["ponto2"])


P = Plano("lata.js", estado, rotulos)
P.seg(["That hiss isn't just a sound.", "Without it, you couldn't open this can."],
      {"title": "NOT JUST A SOUND"}, tail=0.4, sfx=[(0, 0.75, "psst")])
P.seg(["Inside, the gas pushes up on the lid", "about as hard as the air in a car tire."],
      {"big": "LIKE A CAR TIRE", "big_size": 80, "sub": "PUSHING ON THE LID", "color": PINK}, tail=0.3)
P.seg(["So the tab cheats.", "First, it lifts the rivet, just enough to crack a tiny gap."],
      {"big": "STEP 1: LIFT", "big_size": 90, "sub": "AND LET THE GAS OUT", "color": YELLOW}, tail=0.5, sfx=[(1, 1.15, "psst")])
P.seg(["With the pressure gone, the same tab switches jobs,", "and its nose pushes the door in, along a thin line cut in the metal."],
      {"big": "STEP 2: PUSH", "big_size": 90, "sub": "EASY NOW", "color": BLUE}, tail=0.3)
P.seg(["Bonus: spin the tab around,", "and its hole holds your straw."],
      {"big": "STRAW HOLDER", "big_size": 88, "sub": "YOU'RE WELCOME", "color": GREEN}, tail=0.5)
P.pergunta("Did you know the straw trick?", "DID YOU KNOW?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
