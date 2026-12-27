"""How does car steering work? (cinematic 3D). Tue 29/12/2026 00:00Z. Search: "how does car steering work", median
82k (measured 26/12); "...rack and pinion" 61k (27/12). Car-mechanics series (clutch, gearbox, differential).

Continuous camera: a car turning on a studio floor -> body goes see-through, camera drops to the front axle:
the steering column turns the pinion (yellow), the rack (blue) slides sideways and the tie rods (orange) push and
pull the steering arms -> top view: the three axle lines meet at one turn centre and the inside wheel is turned
more (Ackermann) -> camera lowers to the wheels -> Quark asks.

Kinematics: steering ratio 14:1 (road-wheel angle = wheel angle / 14); curvature = tan(angle)/wheelbase; each front
wheel is set to the exact Ackermann angle atan2(L*k, 1 + z*k) (z = kingpin offset, L = 2.7 m). At the tight turn
(6.3 rad at the wheel, R ~ 5.6 m) the inside wheel turns ~29 deg and the outside ~23 deg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

RW, XT, XF, KP = 0.33, -1.35, 1.35, 0.68
L = XF - XT
XR = XF - 0.19
RAZAO = 14.0
DT = 1 / 120
T_INI = -4.0
PASSO = 0.08
NT = 160


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def tempos(segs):
    return [s.t0 for s in segs] + [segs[-1].t0 + segs[-1].dur]


def volante(t, T):
    if t < T[1]:
        return 5.5 * ease((t + 0.5) / 2.0)
    if t < T[2]:
        u = (t - T[1]) / (T[2] - T[1])
        return 5.5 * math.cos(math.pi * 1.5 * ease(u))
    if t < T[3]:
        return 6.3 * ease((t - T[2]) / (T[3] - T[2]))
    return 6.3


def velocidade(t, T):
    if t < T[1]:
        return 5.0
    if t < T[3]:
        return 5.0 + (2.0 - 5.0) * ease((t - T[1]) / 0.8)
    return 2.0 + (3.5 - 2.0) * ease((t - T[3]) / 1.0)


_SIM = {}


def simular(T):
    key = tuple(round(x, 3) for x in T)
    if key in _SIM:
        return _SIM[key]
    x = z = psi = giro = 0.0
    reg, trilha, prox = [], [], T_INI
    for i in range(int((T[-1] - T_INI) / DT) + 2):
        t = T_INI + i * DT
        v = velocidade(t, T)
        k = math.tan(volante(t, T) / RAZAO) / L
        psi += v * k * DT
        x += v * math.cos(psi) * DT
        z -= v * math.sin(psi) * DT
        giro += v * DT / RW
        if t >= prox:
            c, s = math.cos(psi), math.sin(psi)
            trilha.append(((x + XF * c - KP * s, z - XF * s - KP * c), (x + XF * c + KP * s, z - XF * s + KP * c)))
            prox += PASSO
        reg.append((x, z, psi, giro, k, len(trilha)))
    _SIM[key] = (reg, trilha)
    return _SIM[key]


def local(p, x, z, psi):
    c, s = math.cos(psi), math.sin(psi)
    return [x + p[0] * c + p[2] * s, p[1], z - p[0] * s + p[2] * c]


def estado(t, segs):
    T = tempos(segs)
    reg, trilha = simular(T)
    x, z, psi, giro, k, nt = reg[min(len(reg) - 1, max(0, int((t - T_INI) / DT)))]
    pts = trilha[max(0, nt - NT):nt]
    vol = volante(t, T)
    e = {"t": t, "fov": 40, "pos": [x, z], "rumo": psi, "volante": vol, "cremalheira": 0.012 * vol,
         "rodaE": math.atan2(L * k, 1 - KP * k), "rodaD": math.atan2(L * k, 1 + KP * k), "giro": giro,
         "trilhaE": [list(p[0]) for p in pts], "trilhaD": [list(p[1]) for p in pts],
         "vidro": 1.0, "linhas": 0.0, "centro": -1.0 / k if abs(k) > 1e-4 else -100.0, "brilho": 0.0}
    if T[1] <= t < T[3]:
        e["vidro"] = 1 - 0.88 * ease((t - T[1] - 0.2) / 0.8)
        e["brilho"] = ease((t - T[1] - 0.6) / 0.4) * (1 - ease((t - T[3] + 0.6) / 0.4))
    elif T[3] <= t < T[5]:
        e["vidro"] = 0.12 + 0.2 * ease((t - T[3]) / 0.8)
        e["linhas"] = ease((t - T[3] - 0.8) / 0.6)
    elif t >= T[5]:
        e["vidro"] = 0.32 + 0.68 * ease((t - T[5]) / 1.0)
        e["linhas"] = 1 - ease((t - T[5]) / 0.8)
    K = [(0.0, [9, 5.5, 7], [0.6, 0.0, 0.6]),
         (T[1], [8.5, 5.0, 6.5], [0.5, 0.4, -0.3]),
         (T[1] + 1.2, [XR + 2.4, 1.9, 2.4], [XR, 0.42, 0.1]),
         (T[2], [XR + 2.6, 2.0, 2.0], [XR, 0.42, 0.05]),
         (T[2] + 1.6, [XR + 3.2, 2.6, -1.6], [XR - 0.1, 0.4, 0.0]),
         (T[3], [XR + 3.2, 2.6, -1.6], [XR - 0.1, 0.4, 0.0]),
         (T[3] + 1.6, [0.0, 26, -0.5], [0.0, 0, -1.0]),
         (T[4], [0.0, 26, -0.5], [0.0, 0, -1.0]),
         (T[4] + 1.6, [XF + 3.2, 2.4, 3.0], [XF - 0.6, 0.2, -0.8]),
         (max(T[-1], T[4] + 1.7), [XF + 3.6, 2.6, 3.4], [XF - 0.6, 0.2, -0.8])]
    i = next((j for j in range(1, len(K)) if t < K[j][0]), len(K) - 1)
    (ta, ca, aa), (tb, cb, ab) = K[i - 1], K[i]
    q = ease((t - ta) / max(1e-6, tb - ta))
    e["cam"] = local(mistura(ca, cb, q), x, z, psi)
    e["alvo"] = local(mistura(aa, ab, q), x, z, psi)
    return e


FILME = tres.Filme("direcao.js", estado)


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
    seg(["You turn a small wheel, and the whole front of your car follows.", "So what's in between?"],
        {"title": "HOW STEERING WORKS"}, tail=0.1, sfx=[(0, 1.0, "whoosh")]),
    seg(["The steering column spins a small gear, the pinion,", "against a toothed bar called the rack."],
        {"big": "RACK + PINION", "sub": "YELLOW GEAR · BLUE BAR", "color": YELLOW}, tail=0.2),
    seg(["Spinning turns into sliding: the rack moves sideways,", "and rods push and pull the wheels."],
        {"big": "SPIN TO SLIDE", "sub": "ORANGE RODS = TIE RODS", "color": BLUE}, tail=0.2),
    seg(["Here's the clever part: the inside wheel turns more,", "because it rides a tighter circle."],
        {"big": "INSIDE TURNS MORE", "big_size": 70, "sub": "ALL LINES MEET AT ONE POINT", "color": PINK}, tail=0.2),
    seg(["Angled arms do that automatically,", "so your tires roll instead of scrubbing."],
        {"big": "NO SCRUB", "sub": "ANGLED STEERING ARMS", "color": GREEN}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Ever noticed your front wheels turn differently?", "NOTICED?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
