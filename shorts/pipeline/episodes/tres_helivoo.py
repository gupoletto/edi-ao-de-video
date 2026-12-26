"""How do helicopters fly? (cinematic 3D). Sun 27/12/2026 19:00Z. Search: "how do helicopters fly", median 684k
(measured 26/12) — aviation follow-up to "how planes fly" (954k). The 06/11 video was autorotation (engine failure);
this one is normal flight.

Shots (one continuous camera move, no hard cut at 5 s — the week's retention leak was at the hook->shot-2 cut):
lift-off in a field with dust -> camera rises to the rotor: each blade is a wing (air arrows down, lift arrow) ->
collective: blades twist to a steeper angle and it climbs -> cyclic: the disc tilts forward, the lift arrow tilts and
the helicopter flies forward -> torque: tail rotor stopped, the body starts to spin the opposite way of the rotor;
tail rotor on, air blown sideways, the spin stops -> Quark asks.

Facts: rotor blades are rotating wings (airfoils); collective pitch raises/lowers all blades' angle for more/less
lift; cyclic pitch tilts the rotor disc to move in that direction; the tail rotor counters the torque reaction of the
main rotor. Tip speed: a light helicopter rotor (~5 m radius, ~400 rpm) has tips near 210 m/s ~ 470 mph -> "about 450".
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

X0 = 520.0
DT = 1 / 120


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def tempos(segs):
    return [s.t0 for s in segs] + [segs[-1].t0 + segs[-1].dur]


def velocidade(t, T):
    """Velocidade para a frente (m/s): acelera no ato 3, freia no começo do ato 4, volta a andar no Quark."""
    if T[3] <= t < T[4]:
        return 14 * ease((t - T[3] - 0.3) / 1.5)
    if T[4] <= t < T[5]:
        return 14 * (1 - ease((t - T[4]) / 1.0))
    if t >= T[5]:
        return 6 * ease((t - T[5]) / 1.5)
    return 0.0


_X = {}


def avanco(t, T):
    key = tuple(round(x, 3) for x in T)
    if key not in _X:
        xs, x = [0.0], 0.0
        for i in range(int(T[-1] / DT) + 2):
            x += velocidade(i * DT, T) * DT
            xs.append(x)
        _X[key] = xs
    xs = _X[key]
    return xs[min(len(xs) - 1, int(t / DT))]


def estado(t, segs):
    T = tempos(segs)
    x = X0 + avanco(t, T)
    if t < T[1]:
        y = 7 * ease((t - 0.5) / (T[1] - 0.5))
    elif t < T[2]:
        y = 7 + 0.12 * math.sin(2 * (t - T[1]))
    elif t < T[3]:
        y = 7 + 9 * ease((t - T[2]) / (T[3] - T[2]))
    else:
        y = 16 + 0.15 * math.sin(1.7 * (t - T[3]))
    e = {"t": t, "fov": 40, "pos": [x, y, 0], "motor": 1, "eixoMotor": 0, "roda": 0, "raiox": 0, "fumaca": -1,
         "fumacaX": [0, 0, 0], "luzAlerta": 0, "rotor": 9.0 * t, "cauda": 30.0 * t, "poeira": t if t < 4.9 else -1,
         "passo": 0.12, "fluxo": 0, "sust": 0, "inclina": 0, "pitch": 0, "yaw": 0, "giroRotor": 0, "giroCorpo": 0,
         "ventoCauda": 0}
    if T[1] <= t < T[3]:
        e["fluxo"] = -1
        e["sust"] = 0.7 * ease((t - T[1]) / 0.8) if t < T[2] else 0.7 + 0.3 * ease((t - T[2]) / 0.8)
    if T[2] <= t < T[3]:
        e["passo"] = 0.12 + 0.18 * ease((t - T[2]) / 0.8)
    if T[3] <= t < T[4]:
        q = ease((t - T[3]) / 0.8)
        e["inclina"], e["pitch"], e["sust"] = -0.22 * q, -0.12 * q, 1.0
    if T[4] <= t < T[5]:
        q = 1 - ease((t - T[4]) / 0.9)
        e["inclina"], e["pitch"], e["sust"] = -0.22 * q, -0.12 * q, q
        d = T[5] - T[4]
        tm = T[4] + 0.45 * d   # rotor de cauda volta a girar
        e["giroRotor"] = ease((t - T[4] - 0.3) / 0.5)
        if t < tm:
            u = max(0.0, t - T[4] - 0.4)
            e["yaw"] = -0.55 * u * u
            e["cauda"] = 30.0 * T[4]
            e["giroCorpo"] = ease(u / 0.5)
        else:
            y_m = -0.55 * max(0.0, tm - T[4] - 0.4) ** 2
            e["yaw"] = y_m * (1 - ease((t - tm) / (T[5] - tm - 0.3)))
            e["cauda"] = 30.0 * T[4] + 30.0 * (t - tm)
            e["giroCorpo"] = 1 - ease((t - tm) / 0.6)
            e["ventoCauda"] = ease((t - tm) / 0.4)
    if t >= T[5]:
        q = ease((t - T[5]) / 1.0)
        e["inclina"], e["pitch"] = -0.12 * q, -0.06 * q
    # câmera: um movimento contínuo, offsets relativos ao helicóptero
    K = [(0.0, [18, 1.2, 26], [0, 3, 0]),
         (T[1], [13, 0.0, 25], [0, 3.5, 0]),
         (T[1] + 1.2, [10, 8, 25], [-0.3, 3.6, 0]),
         (T[2], [9, 8.5, 24], [-0.3, 3.6, 0]),
         (T[2] + 1.0, [14, -4, 26], [0, 3, 0]),
         (T[3], [14, -11, 26], [0, 3, 0]),
         (T[3] + 1.2, [3, 1, 32], [3, 3, 0]),
         (T[4], [2, 1, 32], [3, 3, 0]),
         (T[4] + 1.2, [-7, 20, 20], [-1.5, 2.5, 0]),
         (T[5], [-7, 20, 20], [-1.5, 2.5, 0]),
         (max(T[-1], T[5] + 0.1), [-4, 14, 24], [-1, 3, 0])]
    i = next((j for j in range(1, len(K)) if t < K[j][0]), len(K) - 1)
    (ta, ca, aa), (tb, cb, ab) = K[i - 1], K[i]
    q = ease((t - ta) / max(1e-6, tb - ta))
    c, a = mistura(ca, cb, q), mistura(aa, ab, q)
    e["cam"] = [x + c[0], y + c[1], c[2]]
    e["alvo"] = [x + a[0], y + a[1], a[2]]
    e["cam"][1] = max(1.0, e["cam"][1])
    return e


FILME = tres.Filme("helicoptero.js", estado)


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
    seg(["A helicopter has no wings.", "So what holds it up?"],
        {"title": "HOW HELICOPTERS FLY"}, tail=0.1, sfx=[(0, 1.0, "whoosh")]),
    seg(["Actually, it does. Each rotor blade is a wing,", "with tips moving at about 450 miles per hour."],
        {"big": "SPINNING WINGS", "big_size": 80, "sub": "TIPS AT ~450 MPH", "color": YELLOW}, tail=0.2),
    seg(["Twist the blades to a steeper angle,", "they push more air down, and up it goes."],
        {"big": "MORE ANGLE = UP", "big_size": 76, "sub": "BLUE = AIR PUSHED DOWN", "color": BLUE}, tail=0.2),
    seg(["To fly forward, the pilot tilts the spinning disc,", "and the whole helicopter follows."],
        {"big": "TILT TO MOVE", "sub": "THE LIFT TILTS TOO", "color": GREEN}, tail=0.2),
    seg(["But the rotor also tries to spin the body the other way.",
         "The little tail rotor pushes back, so it flies straight."],
        {"big": "TAIL ROTOR", "sub": "STOPS THE SPIN", "color": PINK}, tail=0.6),
]
SEGMENTS.append(pq.seg_pergunta("Helicopter or airplane, which would you fly?", "HELI OR PLANE?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
