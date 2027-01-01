"""A vending machine never looks at your coin (cinematic 3D, one shot). Sat 02/01/2027 19:00Z. Search: "how does a vending
machine know coins", median 29k, top 3.4M / 416k / 238k (measured 01/01). Everyday object + twist: the escalator video hit
1,181 views in 16 h.

Shots: a coin drops in the slot, the front fades away -> it rolls past a magnet and slows down (glowing eddy currents) ->
a plastic token flies past, a steel washer sticks -> copper coils feel the coin -> gate: real one drops in the tube, the
fake is sent back -> Quark asks.

Facts: coin acceptors use a ramp; the magnet does not attract US quarters (copper core, copper-nickel faces), but moving
metal in a magnetic field gets eddy currents that brake it, by an amount set by the metal. Steel slugs stick, plastic is not
slowed. Electronic acceptors use inductive coils to sense the alloy and size, then a gate sorts accept / return. Time
inside the sensors is well under a second in reality (slow motion here).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease, etiqueta, projetar  # noqa: E402

RM = 1.25
Z = -3.0
COMUM = [(-7.6, 14.0), (-7.6, 11.2), (-7.2, 10.15), (6.4, 6.6), (7.9, 5.6), (8.2, 4.4), (7.6, 3.2), (7.0, 2.45), (-4.8, -0.8)]
COFRE = COMUM + [(-6.6, -1.9), (-7.8, -3.6), (-8.1, -6.0), (-8.1, -13.4)]
VOLTA = COMUM + [(-5.6, -2.0), (-5.2, -4.2), (-4.2, -6.0), (-3.2, -6.6), (6.4, -9.3), (7.4, -11.0), (7.4, -13.95)]


def trilha(pts):
    p = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    return p, d


CAM_OK, CAM_RUIM = trilha(COFRE), trilha(VOLTA)


def em(tr, s):
    p, d = tr
    s = min(max(0.0, s), d[-1])
    return float(np.interp(s, d, p[:, 0])), float(np.interp(s, d, p[:, 1]))


def s_de_x(tr, i, x):
    """comprimento percorrido quando a moeda passa por x no trecho i -> i+1"""
    p, d = tr
    return d[i] + (d[i + 1] - d[i]) * (x - p[i][0]) / (p[i + 1][0] - p[i][0])


def anda(t, chaves, suave=0.16):
    """s(t) por quadros-chave, com média móvel para tirar os trancos."""
    a = np.array(chaves, float)
    u = np.linspace(-suave, suave, 9)
    return float(np.mean(np.interp(t + u, a[:, 0], a[:, 1])))


def marcos(T, segs):
    tr = CAM_OK
    im0, im1 = s_de_x(tr, 2, -3.4), s_de_x(tr, 2, 2.9)
    b1, b2 = s_de_x(tr, 7, 3.6), s_de_x(tr, 7, -0.8)
    return im0, im1, b1, b2, tr[1][8], tr[1][-1]


def estado(t, T, segs):
    im0, im1, b1, b2, fim, tot = marcos(T, segs)
    t4b = T[4] + segs[4].starts[1]
    K = [(0.0, 0.0), (0.75, 0.6), (1.1, 2.8), (T[1] - 0.3, im0 - 3.0), (T[1] + 0.9, im0), (T[2] - 0.5, im1), (T[2] + 0.2, im1 + 3.2),
         (T[2] + 1.2, CAM_OK[1][7] + 1.0), (T[3] + 0.2, CAM_OK[1][7] + 1.4), (T[3] + 1.0, b1 - 0.4), (T[3] + 2.1, b1 + 0.5),
         (T[3] + 2.9, b2 - 0.4), (T[4] - 0.3, b2 + 0.6), (T[4] + 0.5, fim), (T[4] + 1.3, tot)]
    s = anda(t, K)
    x, y = em(CAM_OK, s)
    z = Z
    vira = 0.0
    if t < 0.95:                       # entra pela fenda, de fora para dentro
        q = ease(t / 0.8)
        x, y, z, vira = -7.6 - 3.5 * (1 - q), 12.9 - 3.0 * (1 - q), 26 - 29 * q, 1.5708 * ease((t - 0.1) / 0.5) 
    else:
        vira = 1.5708 * (1 - ease((t - 0.95) / 0.35))
    ms = [{"x": x, "y": y, "z": z, "giro": -s / RM if x > -7.5 or y < 11 else 0.0, "vira": vira, "tipo": 0}]
    if t > T[4] + 1.3:
        ms[0]["giro"] = -tot / RM
    # ficha de plástico: passa direto pelo ímã e sai rápido demais
    a = T[2] + 0.55
    if a < t < a + 1.9:
        v = t - a
        s1 = 3.4 + 12.5 * v
        fx, fy = em(CAM_OK, min(s1, CAM_OK[1][3]))
        if s1 > CAM_OK[1][3]:
            w = (s1 - CAM_OK[1][3]) / 12.5
            fx, fy = 6.4 + 11 * w, 6.6 - 3.0 * w - 30 * w * w
        ms.append({"x": fx, "y": fy, "z": Z + 0.3, "giro": -s1 / RM, "tipo": 1})
    # arruela de aço: gruda
    b = T[2] + 1.95
    if t > b and t < T[3] + 1.2:
        s2 = anda(t, [(b, 3.4), (b + 0.95, s_de_x(CAM_OK, 2, -1.2)), (b + 9, s_de_x(CAM_OK, 2, -1.2))], 0.05)
        fx, fy = em(CAM_OK, s2)
        g = ease((t - b - 0.9) / 0.15)
        treme = 0.06 * np.sin(t * 60) * np.exp(-max(0.0, t - b - 1.0) * 7) * g
        ms.append({"x": fx + treme, "y": fy + 0.35 * g, "z": Z + 0.1, "giro": -s2 / RM, "tipo": 2})
    # disco falso: bobinas reprovam, portão devolve
    c = t4b - 0.75
    if t > c:
        s3 = anda(t, [(c, b1 - 3), (c + 0.55, b2), (c + 0.95, fim), (c + 1.6, CAM_RUIM[1][12]), (c + 2.5, CAM_RUIM[1][13]), (c + 2.9, CAM_RUIM[1][-1])], 0.08)
        fx, fy = em(CAM_RUIM, s3)
        ms.append({"x": fx, "y": fy, "z": Z, "giro": (s3 if s3 < fim else 2 * fim - s3) / RM, "tipo": 3})
    e = {"t": t, "fov": 40, "moedas": ms, "painel": 1 - ease((t - 1.0) / 0.55), "cofre": 7 + (1 if t > T[4] + 1.35 else 0)}
    no = ease((t - T[1] - 0.5) / 0.4) * (1 - ease((t - T[2] + 0.5) / 0.4))
    e["red"] = no * ease((t - T[1] - 2.0) / 0.5)
    e["campo"] = max(ease((t - T[1] + 0.2) / 0.5) * (1 - ease((t - T[2]) / 0.5)), ease((t - b - 0.8) / 0.2) * (1 - ease((t - T[3] + 0.1) / 0.3)))
    def perto(s0, m, s_):
        return float(np.exp(-((s_ - s0) / 1.9) ** 2))
    e["bob"] = [max(perto(b1, 0, s), perto(b1, 0, s3) if t > c else 0), max(perto(b2, 0, s), perto(b2, 0, s3) if t > c else 0)]
    e["portao"] = ease((t - c - 0.55) / 0.25) * (1 - ease((t - c - 2.6) / 0.4))
    if t > T[4] + 1.3:
        ms[0] = {"x": -8.1, "y": -13.4 - 30 * min(0.4, max(0.0, t - T[4] - 1.3)) ** 2, "z": Z, "giro": -tot / RM, "vira": 0.0, "tipo": 0}
        if ms[0]["y"] < -16.0:
            ms.pop(0)
            ms.insert(0, {"x": 0, "y": -400, "z": 0, "giro": 0, "tipo": 0})
    KC = [(0.0, [-4, 13, 74], [-13.5, 7.5, 0]),
          (0.75, [-13, 14.5, 40], [-7.0, 10.5, 0]),
          (1.5, [-12, 14, 33], [-4.4, 8.4, -2]),
          (T[1] - 0.2, [-8, 12, 31], [-2.6, 7.2, -3]),
          (T[1] + 1.6, [-3, 9.5, 21], [-0.6, 7.2, -3]),
          (T[2] - 0.4, [1.5, 9.5, 21], [0.8, 7.0, -3]),
          (T[2] + 0.7, [1, 10, 34], [0.3, 6.6, -3]),
          (T[3] - 0.5, [-3, 9.5, 31], [-0.4, 6.8, -3]),
          (T[3] + 0.9, [5, 3.0, 26], [3.2, 0.2, -3]),
          (T[4] - 0.5, [-1, 2.0, 26], [0.4, -0.8, -3]),
          (T[4] + 0.9, [-4, -6, 42], [-0.4, -10.6, -3]),
          (T[5] - 0.3, [2, -6, 42], [0.6, -11.2, -3]),
          (max(T[-1], T[5] + 0.5), [3, 4, 52], [0, -2.0, -3])]
    e["cam"], e["alvo"] = camera(KC, t)
    return e


def rotulos(ctx, t, T):
    e = estado(t, T, P.segs)
    im0, im1, b1, b2, fim, tot = marcos(T, P.segs)

    def marca(p, txt, cor, a, tam=40):
        x, y = projetar(e["cam"], e["alvo"], 40, p)
        etiqueta(ctx, txt, x, y, cor, a, tam)
    fora = 1 - ease((t - T[4] + 0.1) / 0.3)
    marca([3.6, 4.0, Z], "METAL OK", (0.45, 1.0, 0.6), ease((t - T[3] - 1.9) / 0.2) * fora)
    marca([-1.6, 2.7, Z], "SIZE OK", (0.45, 1.0, 0.6), ease((t - T[3] - 3.2) / 0.2) * fora)
    a = T[2] + 0.55
    marca([2.2, 10.6, Z], "TOO FAST", (1.0, 0.82, 0.3), ease((t - a - 0.45) / 0.15) * (1 - ease((t - a - 1.35) / 0.2)))
    marca([-1.0, 4.4, Z], "STUCK", (1.0, 0.5, 0.45), ease((t - a - 2.35) / 0.15) * (1 - ease((t - T[3] - 0.1) / 0.2)))


P = Plano("moeda.js", estado, rotulos)
P.seg(["A vending machine never looks at your coin.", "It just lets it roll."],
      {"title": "IT CAN'T SEE IT"}, tail=0.1, sfx=[(0, 0.65, "tick"), (0, 1.0, "whoosh")])
P.seg(["First, past a magnet. Real coins don't stick,", "but the magnet still slows them down."],
      {"big": "MAGNET TEST", "big_size": 90, "sub": "IT ACTS LIKE A BRAKE", "color": PINK}, tail=0.5)
P.seg(["Every metal slows by a different amount.", "So fakes roll too fast, or get stuck."],
      {"big": "FAKES FAIL", "sub": "TOO FAST OR STUCK", "color": YELLOW}, tail=0.7)
P.seg(["Then, copper coils feel the metal inside,", "and measure the size."],
      {"big": "COILS FEEL IT", "big_size": 88, "sub": "WITHOUT TOUCHING", "color": BLUE}, tail=0.9)
P.seg(["Real one? It drops in the tube.", "Fake? A little gate kicks it right back out."],
      {"big": "REAL OR FAKE", "big_size": 90, "sub": "THE GATE DECIDES", "color": GREEN}, tail=0.5)
P.pergunta("Ever had a good coin rejected?", "REJECTED?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
