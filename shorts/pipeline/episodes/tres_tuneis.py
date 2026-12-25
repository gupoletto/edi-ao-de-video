"""How are tunnels dug under a city? (cinematic 3D). Sun 27/12/2026 00:00Z. Search: "how tunnels are dug", median 76k
(measured 25/12) — mega-build series (aircraft carrier, railway).

Shots: cutaway of a city with the ground sliced open and a tunnel boring machine (TBM) deep below -> the rotating
cutterhead with disc cutters -> muck travels through the screw conveyor onto the belt and out the back -> the erector
arm builds a ring of precast concrete segments inside the shield tail -> hydraulic jacks push off the new ring and
the machine advances; fast-forward ring after ring while the camera pulls back to the city -> Quark asks.

Facts: TBMs cut with disc cutters on a rotating cutterhead; an earth-pressure-balance machine removes the excavated
ground with a screw conveyor onto a belt; the lining is a ring of precast concrete segments placed by an erector
inside the tail of the shield; thrust jacks push against the last ring to move the machine forward one ring width.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

W = 1.5
XF0 = 0.0
XR0 = XF0 - 7.0 - 0.05


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def ciclo(t, segs):
    T3, T4 = segs[3].t0, segs[4].t0
    if t < T3:
        return 0.5 * t / T3
    if t < T4:
        return 0.5 + 0.5 * (t - T3) / (T4 - T3)
    u = t - T4
    return 1 + 0.5 * u / 1.6 if u < 1.6 else 1.5 + (u - 1.6) / 1.4


def maquina(c):
    n = int(c)
    f = c - n
    seg = [0.0, 0.0, 0.0]
    if f < 0.5:
        xf = XF0 + W * (n + f / 0.5)
        xr = XR0 + W * n
        return xf, xr, xf - 7.0 - xr, seg, 1.0
    xf = XF0 + W * (n + 1)
    xr = XR0 + W * n
    if f < 0.6:
        return xf, xr, (W + 0.05) + (0.02 - W - 0.05) * (f - 0.5) / 0.1, seg, 0.0
    seg = [min(1.0, max(0.0, (f - 0.6) / (0.4 / 3) - k)) for k in range(3)]
    return xf, xr, 0.02, seg, 0.0


def chaves(segs, total):
    T1, T2, T3, T4 = (segs[i].t0 for i in (1, 2, 3, 4))
    return [
        (0.0, [-5, -4, 40], [-6, -6, 0]),
        (T1, [-4, -6.5, 30], [-5, -7.5, 0]),
        (T1 + 1.3, [9, -8, 15], [-0.5, -10, -0.5]),
        (T2, [8, -8.2, 14.5], [-0.5, -10, -0.5]),
        (T2 + 1.2, [-3, -9, 15], [-3, -10.3, -1]),
        (T3, [-6, -9, 15], [-6, -10.3, -1]),
        (T3 + 0.8, [-7.8, -9.8, 12.5], [-7.8, -10, -1]),
        (T4, [-7.8, -9.8, 12.5], [-7.8, -10, -1]),
        (T4 + 1.0, [-6.5, -9.8, 13.5], [-6.5, -10, -1]),
        (T4 + 1.8, [-6.5, -9.8, 13.5], [-6.5, -10, -1]),
        (T4 + 4.2, [-9, -5, 46], [-13, -7, 0]),
        (max(total, T4 + 4.3), [-10, -4.5, 50], [-14, -7, 0]),
    ]


def estado(t, segs):
    total = segs[-1].t0 + segs[-1].dur
    c = ciclo(t, segs)
    xf, xr, haste, seg, mov = maquina(c)
    K = chaves(segs, total)
    i = next((j for j in range(1, len(K)) if t < K[j][0]), len(K) - 1)
    (ta, ca, aa), (tb, cb, ab) = K[i - 1], K[i]
    q = ease((t - ta) / max(1e-6, tb - ta))
    cam, alvo = mistura(ca, cb, q), mistura(aa, ab, q)
    cam[0] += xf
    alvo[0] += xf
    return {"t": t, "fov": 40, "cam": cam, "alvo": alvo, "xf": xf, "xr": xr, "haste": haste, "seg": seg,
            "giro": 1.1 * t, "lama": 0.25 * t, "mov": mov}


FILME = tres.Filme("tuneis.js", estado)


def topo_escuro(ctx):
    import cairo
    g = cairo.LinearGradient(0, 0, 0, 470)
    g.add_color_stop_rgba(0, 0.02, 0.04, 0.10, 0.6)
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
    seg(["How do you dig a tunnel under a city,", "without the buildings falling in?"],
        {"title": "DIGGING A TUNNEL"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["You send in a giant machine", "with a spinning steel face."],
        {"big": "TBM", "sub": "TUNNEL BORING MACHINE", "color": YELLOW}, tail=0.2),
    seg(["Steel discs crush the rock,", "and a giant screw carries it out the back."],
        {"big": "CRUSH + CARRY", "big_size": 80, "sub": "ROCK OUT THE BACK", "color": PINK}, tail=0.2),
    seg(["Behind it, a robot arm builds a ring of concrete,", "piece by piece."],
        {"big": "CONCRETE RINGS", "big_size": 76, "sub": "PIECE BY PIECE", "color": BLUE}, tail=0.2),
    seg(["Then jacks push off that ring and shove the whole machine forward.",
         "Ring after ring, the tunnel builds itself."],
        {"big": "PUSH + REPEAT", "big_size": 80, "sub": "ONE RING AT A TIME", "color": GREEN}, tail=0.6),
]
SEGMENTS.append(pq.seg_pergunta("Would you work down there?", "DOWN THERE?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
