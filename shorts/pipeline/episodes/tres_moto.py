"""How does a motorcycle turn? Countersteering (cinematic 3D). Sat 26/12/2026 00:00Z slot (Fri 25 evening in the US).
Search: "how a motorcycle works", median 287k (measured 24/12).

Shots: a bike swings into a right turn after a tiny flick of the bars the "wrong" way -> straight line, wheels
spinning (the moving bike stays upright) -> slow motion: the rider pushes the right grip forward, the front wheel
turns LEFT for a split second -> the bike falls into a lean to the right and the lean carves the turn -> steady turn:
countersteering, even on bicycles -> Quark asks.

Facts:
- above walking pace, single-track vehicles are steered into a turn by countersteering: a brief steer opposite to the
  turn moves the wheels out from under the centre of mass, so the bike leans into the turn; the lean then sustains it
  (yaw rate ~ g tan(lean) / speed). Pushing the right grip forward steers the front wheel left and leans the bike right;
- motorcycle safety courses teach "push right, go right"; the same happens on bicycles, mostly unconsciously.
The steer angle in the animation is exaggerated to be visible.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

V, DT, RW = 11.0, 1 / 60, 0.44


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def seg_de(t, segs):
    k = next(i for i, s in enumerate(segs) if t < s.t0 + s.dur or i == len(segs) - 1)
    return k, t - segs[k].t0


def comandos(t, segs):
    """inclinação alvo, esterço e ritmo do tempo (câmera lenta) no instante global t"""
    k, lt = seg_de(t, segs)
    if k == 0:
        est = -0.22 * max(0.0, 1 - abs(lt - 0.9) / 0.3) if lt < 1.2 else 0.04
        inc = 0.5 * ease((lt - 0.9) / 0.9)
        return inc, est, 1.0
    if k == 1:
        return 0.5 * (1 - ease(lt / 1.2)), 0.0, 1.0
    if k == 2:
        est = -0.38 * ease((lt - 0.4) / 0.5) * (1 - ease((lt - 2.6) / 0.6))
        inc = 0.18 * ease((lt - 1.0) / 2.2)
        return inc, est, 0.35
    if k == 3:
        return 0.18 + 0.34 * ease(lt / 1.8), 0.04 * ease(lt / 1.5), 0.5
    return 0.52, 0.04, 1.0


_C = {}


def simular(segs):
    key = tuple(round(s.t0, 3) for s in segs)
    if key in _C:
        return _C[key]
    total = segs[-1].t0 + segs[-1].dur + 1
    x = z = psi = roda = 0.0
    out, rastro = [], []
    t, n = 0.0, 0
    while t < total:
        inc, est, rate = comandos(t, segs)
        dtau = DT * rate
        w = 9.8 * math.tan(inc) / V + V * est / 1.4 * 0.12
        psi += w * dtau
        x += V * math.sin(psi) * dtau
        z -= V * math.cos(psi) * dtau
        roda += V / RW * dtau
        n += 1
        if n % 3 == 0:
            rastro.append((round(x, 2), round(z, 2)))
        out.append({"x": x, "z": z, "rumo": psi, "inc": inc, "est": est, "roda": roda, "rastro": rastro[-120:]})
        t += DT
    _C.clear()
    _C[key] = out
    return out


def estado(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    m = simular(segs)[min(int(t / DT), int((segs[-1].t0 + segs[-1].dur) / DT))]
    x, z, psi = m["x"], m["z"], m["rumo"]
    fw = [math.sin(psi), 0, -math.cos(psi)]
    rt = [math.cos(psi), 0, math.sin(psi)]
    p = [x, 0, z]

    def rel(a, b, c, h):
        return [p[0] - fw[0] * a + rt[0] * b, h, p[2] - fw[2] * a + rt[2] * b]

    e = {"t": t, "fov": 42, "moto": {k2: m[k2] for k2 in ("x", "z", "rumo", "inc", "est", "roda")}, "seta": 0.0,
         "setaInc": 0.0, "rastro": m["rastro"] if k >= 3 else None}
    if k == 0:
        e["cam"] = rel(6.5, 0.0, 0, 2.3)
        e["alvo"] = rel(-4, 0, 0, 0.9)
    elif k == 1:
        q = ease(lt / 1.0)
        e["cam"] = mistura(rel(6.5, 0.0, 0, 2.3), rel(0.5, -5.2, 0, 1.3), q)
        e["alvo"] = rel(0, 0, 0, 0.8)
    elif k == 2:
        e["seta"] = ease((lt - 0.3) / 0.3) * (1 - ease((lt - 2.8) / 0.4))
        q = ease(lt / 1.0)
        e["cam"] = mistura(rel(0.5, -5.2, 0, 1.3), rel(-3.6, 3.4, 0, 2.9), q)
        e["alvo"] = rel(-0.4, 0, 0, 0.9)
    elif k == 3:
        q = ease(lt / 1.2)
        e["cam"] = mistura(rel(-3.6, 3.4, 0, 2.9), rel(6.0, 3.8, 0, 2.2), q)
        e["alvo"] = mistura(rel(-0.4, 0, 0, 0.9), rel(-1.5, 0, 0, 0.9), q)
    else:
        q = ease((t - segs[4].t0) / 3.0)
        c0 = mistura(rel(6.0, 3.8, 0, 2.2), rel(-2.5, -7.0, 0, 1.9), q)
        afasta = 6.0 * math.sin(math.pi * q)
        e["cam"] = [c0[0] - fw[0] * afasta, c0[1] + 0.8 * math.sin(math.pi * q), c0[2] - fw[2] * afasta]
        e["alvo"] = mistura(rel(-1.5, 0, 0, 0.9), rel(0, 0, 0, 0.9), q)
    return e


FILME = tres.Filme("moto.js", estado)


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
    seg(["To turn right on a motorcycle,", "you steer left. Seriously."],
        {"title": "HOW MOTORCYCLES TURN"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["At speed, the spinning wheels and the moving bike", "keep it upright, almost by itself."],
        {"big": "SELF-BALANCING", "big_size": 78, "sub": "AS LONG AS IT'S MOVING", "color": BLUE}, tail=0.2),
    seg(["To turn right, the rider pushes the right grip forward.", "The front wheel turns left, for a split second."],
        {"big": "PUSH RIGHT", "sub": "FRONT WHEEL GOES LEFT", "color": YELLOW}, tail=0.2),
    seg(["That tips the bike into a lean to the right,", "and the lean is what carves the turn."],
        {"big": "LEAN = TURN", "sub": "THE BIKE FALLS INTO THE CURVE", "color": GREEN}, tail=0.2),
    seg(["It's called countersteering.", "And you do it on a bicycle too, without noticing."],
        {"big": "COUNTERSTEERING", "big_size": 72, "sub": "EVEN ON A BICYCLE", "color": PINK}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Did you know you steer the wrong way?", "THE WRONG WAY?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
