"""What happens if your car goes into water? (cinematic 3D what-if, safety). Wed 23/12/2026. Search: "what happens if
your car falls into water", median 133k (measured 22/12), #8 of the week's top 10 and rising.

Shots: a car rolls off a pier and splashes in -> it floats nose-down (heavy engine) and water starts coming in ->
underwater, the door is pushed shut by the water (pressure arrows) -> the side window, still above water, opens and
the driver climbs out and swims away -> the empty car fills and sinks to the bottom -> Quark asks.

Facts (Prof. Gordon Giesbrecht's research, widely used in safety guidance):
- a car typically floats for roughly 30 seconds to 2 minutes before sinking; the engine end sinks first;
- once water is outside the door, the pressure difference holds it shut: e.g. ~0.5 m average depth over ~1 m2 of
  door is ~5 kN, about 1,100 lb, so "about a thousand pounds" is a fair figure; doors usually only open once the car
  has filled and pressures equalise, which wastes the floating time;
- the recommended sequence is "Seatbelts, Windows, (Children), Out": unbuckle, open or break a side window right away
  (not the laminated windshield) and get out while the car is still floating.
No one is hurt in the animation; the driver escapes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

V = 7.0
T_PONTA = 2.0                  # s (no S0) em que as rodas deixam o píer


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def seg_de(t, segs):
    k = next(i for i, s in enumerate(segs) if t < s.t0 + s.dur or i == len(segs) - 1)
    return k, t - segs[k].t0


def no_carro(c, loc):
    """Ponto local do carro -> mundo (pitch em torno de z, nariz para baixo)."""
    p = -c["pitch"]
    x, y, z = loc
    return [c["p"][0] + x * math.cos(p) - y * math.sin(p), c["p"][1] + x * math.sin(p) + y * math.cos(p), c["p"][2] + z]


def carro_em(t, segs):
    """Posição/pitch do carro e tempo do impacto."""
    t1 = segs[1].t0
    tau = t - T_PONTA
    if tau < 0:
        return {"p": [-14 + V * t, 1.5, 0], "pitch": 0.0, "roll": 0.0}, None
    t_imp = 0.62
    if tau < t_imp:
        return {"p": [V * tau, 1.5 - 4.9 * tau * tau, 0], "pitch": 0.75 * tau, "roll": 0.0}, None
    x_imp = V * t_imp
    s = tau - t_imp
    x = x_imp + 1.8 * (1 - math.exp(-1.5 * s))
    bob = 0.35 * math.exp(-1.8 * s) * math.cos(5 * s)
    # afundamento: flutua (y -0.6) -> mais fundo (-1.2) até o S2 -> afunda de vez no S4
    t2, t4 = segs[2].t0, segs[4].t0
    if t < t2:
        y = -0.6 - 0.6 * ease((t - t1) / (t2 - t1)) if t > t1 else -0.6
        pitch = 0.3 + 0.15 * ease((t - t1) / (t2 - t1)) if t > t1 else 0.3 + 0.17 * math.exp(-2 * s)
    elif t < t4 + 0.8:
        y, pitch = -1.2, 0.45
    else:
        q = ease((t - t4 - 0.8) / 4.0)
        y = -1.2 + (-5.95 + 1.2) * q
        pitch = 0.45 + 0.25 * math.sin(math.pi * min(1.0, q * 1.2)) - 0.4 * q
    return {"p": [x, y + bob, 0], "pitch": pitch, "roll": 0.04 * math.sin(t * 1.3)}, T_PONTA + t_imp


def estado(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    c, t_imp = carro_em(t, segs)
    e = {"t": t, "fov": 40, "carro": c, "rodas": -(min(t, T_PONTA + 0.6) * V / 0.36), "aguaDentro": 0.0, "vidro": 0.0,
         "porta": 0.0, "setas": 0.0, "pessoa": {"modo": "carro", "p": [0.1, 0.95, 0.35], "nado": 0.0},
         "bolhas": 0.0, "respingo": 0.0}
    if t_imp is not None and 0 < t - t_imp < 1.3:
        e["respingo"] = (t - t_imp) / 1.3
    if k >= 1:
        e["aguaDentro"] = 0.35 * ease(lt / d) if k == 1 else (0.4 if k < 4 else 0.4 + 0.6 * ease(lt / 3))
    if k == 2:
        e["setas"] = ease((lt - 0.3) / 0.6)
        e["porta"] = 1.0 if 1.0 < lt < d - 0.5 else 0.0
    if k >= 3:
        e["vidro"] = ease((lt - 0.5) / 0.8) if k == 3 else 1.0
    # pessoa saindo pela janela traseira (+z) e nadando
    t3 = segs[3].t0
    if t >= t3 + 1.3:
        u = t - (t3 + 1.3)
        cam_pts = [[0.1, 0.95, 0.35], [-0.8, 1.55, 0.7], [-0.8, 1.7, 1.5]]
        if u < 1.6:
            q = ease(u / 1.6)
            a, b = (cam_pts[0], cam_pts[1]) if q < 0.5 else (cam_pts[1], cam_pts[2])
            loc = mistura(a, b, (q * 2) % 1.0 if q < 0.5 else (q - 0.5) * 2)
            e["pessoa"] = {"modo": "carro", "p": loc, "nado": 0.3}
        else:
            ini = no_carro(c, cam_pts[2]) if t < segs[4].t0 + 0.8 else None
            sx = c["p"][0] - 1.3 - 0.9 * (u - 1.6)
            sz = 1.9 + 0.15 * (u - 1.6)
            e["pessoa"] = {"modo": "mundo", "p": [sx, -0.2, min(6.0, sz)], "nado": 1.0}
    if k >= 4:
        e["bolhas"] = ease(lt / 0.8)
    carro = c["p"]
    if k == 0:
        q = ease(lt / d)
        e["cam"] = mistura([-12, 5, 13], [-2, 3.2, 12], q)
        e["alvo"] = mistura([-10, 1.5, 0], [carro[0], 0.5, 0], ease(lt / 2.6))
    elif k == 1:
        q = ease(lt / 1.2)
        e["cam"] = mistura([-2, 3.2, 12], [carro[0] + 2.5, 3.2, 12.5], q)
        e["alvo"] = mistura([carro[0], 0.5, 0], [carro[0] - 0.3, -0.3, 0], q)
    elif k == 2:
        door = no_carro(c, [-0.8, 0.7, 0.92])
        q = ease(lt / 1.0)
        e["cam"] = mistura([carro[0] + 2.5, 3.2, 12.5], [door[0] + 0.4, -0.9, 4.6], q)
        e["alvo"] = mistura([carro[0] - 0.3, -0.3, 0], door, q)
    elif k == 3:
        q = ease(lt / 1.0)
        door = no_carro(c, [-0.8, 0.7, 0.92])
        e["cam"] = mistura([door[0] + 0.4, -0.9, 4.6], [door[0] + 1.8, 3.2, door[2] + 9.0], q)
        e["alvo"] = mistura(door, [door[0] - 0.2, 0.6, door[2] + 0.6], q)
    elif k == 4:
        q = ease(lt / 1.2)
        d0 = no_carro(c, [-0.8, 0.7, 0.92])
        e["cam"] = mistura([7.5, 3.2, 9.9], [carro[0] + 3.5, -1.4, 13.0], q)
        e["alvo"] = mistura([5.5, 0.6, 1.5], [carro[0], max(-4.5, carro[1] + 0.5), 0], q)
    else:
        q = ease(lt / 2.0)
        pp = e["pessoa"]["p"]
        e["cam"] = mistura([carro[0] + 3.5, -1.4, 13.0], [pp[0] + 2.0, 2.4, pp[2] + 9.0], q)
        e["alvo"] = mistura([carro[0], -4.5, 0], [pp[0], -0.6, pp[2]], q)
    return e


FILME = tres.Filme("carroagua.js", estado)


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
    seg(["If your car goes into water,", "you have about one minute. Here's what to do."],
        {"title": "CAR IN WATER?"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["At first, it floats.", "The heavy engine drags the nose down, and water starts coming in."],
        {"big": "IT FLOATS... BRIEFLY", "big_size": 72, "sub": "30 SECONDS TO 2 MINUTES", "color": BLUE}, tail=0.2),
    seg(["Most people try the door. It won't open:", "the water pushes it shut with about a thousand pounds."],
        {"big": "DOOR: LOCKED SHUT", "big_size": 72, "sub": "WATER PRESSURE", "color": PINK}, tail=0.2),
    seg(["So forget the door. Unbuckle,", "open or break the side window right away, and climb out."],
        {"big": "WINDOW, NOT DOOR", "big_size": 76, "sub": "WHILE IT'S STILL FLOATING", "color": GREEN}, tail=0.2),
    seg(["Wait too long, and the window goes under too.", "Remember: seatbelt, window, out."],
        {"big": "SEATBELT. WINDOW. OUT.", "big_size": 62, "sub": "SAY IT ONCE, REMEMBER IT FOREVER", "color": YELLOW}, tail=0.8),
]
SEGMENTS.append(pq.seg_pergunta("Would you remember this in a panic?", "WOULD YOU REMEMBER?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
