"""How does an excavator lift tons with oil? (cinematic 3D). Mon 28/12/2026 17:00Z. Search: "how do hydraulics work",
median 168k (measured 26/12); "how excavator hydraulics work" 41k (27/12).

Shots (continuous camera): an excavator lifting a boulder -> X-ray of the boom cylinder: oil pushes the piston and
the rod slides out -> Pascal's rig: a thin piston and one 4x wider joined by oil; small push, 16x force -> back to
the machine: boom, arm and bucket cylinders glow in turn and the bucket dumps the rock -> Quark asks.

Facts: hydraulic oil is practically incompressible; pressure is the same everywhere in the oil (Pascal), so force
scales with piston area: 4x the diameter = 16x the area = 16x the force (and 1/16 of the travel). A 20-t class
excavator lifts several tonnes; the operator works boom/arm/bucket/swing with two joysticks.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

PB = (1.0, 1.95)
DOBRA, L1, L2, LS, Z = -0.55, 3.0, 2.4, 2.8, 0.35
P0 = (0.15, 0.3, 1.67)
P1 = (0.85, -1.2, 2.47)
P3 = (0.5, -0.6, 0.6)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def tempos(segs):
    return [s.t0 for s in segs] + [segs[-1].t0 + segs[-1].dur]


def angulos(t, T):
    if t < T[2]:
        return mistura(P0, P1, ease(t / (T[2] - 0.4)))
    if t < T[3]:
        return list(P1)
    u = (t - T[3]) / (T[4] - T[3] - 0.3)
    return [P1[0] + (P3[0] - P1[0]) * ease(u / 0.33),
            P1[1] + (P3[1] - P1[1]) * ease((u - 0.33) / 0.33),
            P1[2] + (P3[2] - P1[2]) * ease((u - 0.66) / 0.34)]


def pedra_presa(th):
    t1, t2, t3 = th
    a1, a2 = t1, t1 + DOBRA
    tip = (PB[0] + L1 * math.cos(a1) + L2 * math.cos(a2), PB[1] + L1 * math.sin(a1) + L2 * math.sin(a2))
    f2 = a2 + t2
    ponta = (tip[0] + LS * math.cos(f2), tip[1] + LS * math.sin(f2))
    f3 = f2 + t3
    ox, oy = 0.55, -0.2
    return [ponta[0] + ox * math.cos(f3) - oy * math.sin(f3), ponta[1] + ox * math.sin(f3) + oy * math.cos(f3), Z], f3


_SOLTA = {}


def pedra(t, T):
    key = tuple(round(x, 3) for x in T)
    if key not in _SOLTA:
        td = None
        tt = T[3]
        while tt < T[-1]:
            _, f3 = pedra_presa(angulos(tt, T))
            if f3 < 0.4:
                td = tt
                break
            tt += 1 / 120
        _SOLTA[key] = td
    td = _SOLTA[key]
    if td is None or t < td:
        return pedra_presa(angulos(t, T))[0]
    p0 = pedra_presa(angulos(td, T))[0]
    p1 = pedra_presa(angulos(td + 0.02, T))[0]
    vx = (p1[0] - p0[0]) / 0.02
    dt = t - td
    y = p0[1] - 4.9 * dt * dt
    x = p0[0] + vx * min(dt, math.sqrt(max(0.0, (p0[1] - 0.42) / 4.9)))
    return [x, max(0.42, y), Z]


def estado(t, segs):
    T = tempos(segs)
    th = angulos(t, T)
    e = {"t": t, "fov": 40, "th": th, "pedra": pedra(t, T), "raiox": 0.0, "brilho": [0, 0, 0],
         "pascal": {"p": 0.0, "g": 0.0}, "setas": 0.0}
    if T[1] <= t < T[3]:
        e["raiox"] = ease((t - T[1] - 0.6) / 0.6) * (1 - ease((t - T[2] - 0.6) / 0.5))
    if T[2] <= t < T[3] + 1.0:
        u = ease((t - T[2] - 1.3) / (T[3] - T[2] - 1.6))
        e["pascal"] = {"p": 0.8 * u, "g": 0.15 * u}
        e["setas"] = ease((t - T[2] - 1.1) / 0.4)
    elif t >= T[3] + 1.0:
        e["pascal"] = {"p": 0.8, "g": 0.15}
    if T[3] <= t < T[4]:
        u = (t - T[3]) / (T[4] - T[3] - 0.3)
        for k in range(3):
            c = 0.33 * k + 0.165
            e["brilho"][k] = max(0.0, 1 - abs(u - c) / 0.2)
    K = [(0.0, [18, 4.0, 7.5], [6.0, 1.3, 0]),
         (T[1], [17, 4.2, 7.0], [5.5, 1.6, 0]),
         (T[1] + 1.2, [4.6, 1.8, 6.2], [2.0, 1.75, 0.77]),
         (T[2], [4.6, 1.8, 6.2], [2.0, 1.75, 0.77]),
         (T[2] + 1.3, [-8.6, 2.2, 8.6], [-9, 1.3, 0]),
         (T[3], [-8.6, 2.2, 8.6], [-9, 1.3, 0]),
         (T[3] + 1.3, [18, 4.5, 7.5], [5.0, 1.3, 0]),
         (max(T[-1], T[3] + 1.4), [19, 5.0, 8], [5.0, 1.3, 0])]
    i = next((j for j in range(1, len(K)) if t < K[j][0]), len(K) - 1)
    (ta, ca, aa), (tb, cb, ab) = K[i - 1], K[i]
    q = ease((t - ta) / max(1e-6, tb - ta))
    e["cam"], e["alvo"] = mistura(ca, cb, q), mistura(aa, ab, q)
    return e


FILME = tres.Filme("escavadeira.js", estado)


def topo_escuro(ctx):
    import cairo
    g = cairo.LinearGradient(0, 0, 0, 470)
    g.add_color_stop_rgba(0, 0.02, 0.04, 0.10, 0.55)
    g.add_color_stop_rgba(1, 0.02, 0.04, 0.10, 0.0)
    ctx.rectangle(0, 0, 1080, 470)
    ctx.set_source(g)
    ctx.fill()


def tela(ctx, t, s):
    FILME.quadro(ctx, s.t0 + t)
    topo_escuro(ctx)


def seg(itens, header, **kw):
    s = Seg(itens, tela, header, **kw)
    s.continuo = True
    return s


SEGMENTS = [
    seg(["This arm can lift several tons,", "and the only thing pushing it is oil."],
        {"title": "HOW EXCAVATORS LIFT"}, tail=0.1, sfx=[(0, 1.0, "whoosh")]),
    seg(["A pump forces oil into a cylinder.", "Oil can't be squeezed, so the piston has to slide out."],
        {"big": "OIL CAN'T SQUEEZE", "big_size": 72, "sub": "SO THE PISTON MOVES", "color": YELLOW}, tail=0.2),
    seg(["Here's the trick: push a thin piston,", "and one four times wider pushes back sixteen times harder."],
        {"big": "SMALL PUSH, BIG FORCE", "big_size": 64, "sub": "4x WIDER = 16x FORCE", "color": GREEN}, tail=0.2),
    seg(["Three cylinders work the boom, the arm, and the bucket,", "and the operator just moves two joysticks."],
        {"big": "3 CYLINDERS", "sub": "BOOM · ARM · BUCKET", "color": BLUE}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Would you try driving one?", "TRY ONE?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
