"""How does a car clutch work? (cinematic 3D mechanism). Tue 22/12/2026. Search: "how a clutch works", median 278k
(30 days), #4 of the week's top 10.

Shots: engine spinning its flywheel while the disc on the wheel side stands still (pedal down, at a red light) ->
the two discs close up -> pedal up: the diaphragm spring clamps them, the disc slips (hot, sparks) and then locks ->
pedal down again: the spring is pulled back, the wheel side is free -> released too fast: the engine is yanked to a
stop (stall) -> Quark asks.

Facts:
- the clutch disc (friction lining) sits between the engine's flywheel and the pressure plate; the disc is splined to
  the gearbox input shaft, the flywheel and pressure plate turn with the crankshaft;
- the diaphragm spring clamps the pressure plate against the disc; clamp loads in passenger-car clutches are
  typically in the 3-8 kN range (~700-1,800 lbf), so "about a thousand pounds" is a fair round figure;
- pressing the pedal pushes the release (throw-out) bearing into the diaphragm fingers, which pulls the pressure plate
  back and frees the disc; the engine keeps idling while the car is stopped;
- releasing the pedal gradually lets the disc slip (friction, heat) until both sides match speed; releasing it
  suddenly at low speed loads the engine below its idle torque and it stalls.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

W = 6.0           # rad/s do motor (visual)
DT = 1 / 60


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def seg_de(t, segs):
    k = next(i for i, s in enumerate(segs) if t < s.t0 + s.dur or i == len(segs) - 1)
    return k, t - segs[k].t0


def sep_em(t, segs):
    k, lt = seg_de(t, segs)
    if k <= 1:
        return 1.0
    if k == 2:
        return 1 - ease((lt - 0.3) / 2.6)
    if k == 3:
        return ease((lt - 0.2) / 0.6)
    if k == 4:
        return 1 - ease((lt - 1.0) / 0.12)
    return 0.0


_CACHE = {}


def fisica(segs):
    """Integra as velocidades do volante (motor) e do disco (rodas); devolve listas por passo de DT."""
    chave = tuple(round(s.t0, 3) for s in segs)
    if chave in _CACHE:
        return _CACHE[chave]
    total = segs[-1].t0 + segs[-1].dur + 1
    aV = aD = 0.0
    wE, wD = W, 0.0
    out = []
    t = 0.0
    while t < total:
        k, lt = seg_de(t, segs)
        sep = sep_em(t, segs)
        aperto = max(0.0, 1 - sep / 0.65)       # só agarra no fim do curso (ponto de embreagem)
        calor = 0.0
        if k == 4 and lt > 1.0:                 # soltou de vez: o carro parado segura o motor -> estol
            wE = max(0.0, wE - 14 * DT)
            wD = wE * 0.12
        elif aperto > 0:
            slip = wE - wD
            wD += slip * min(1.0, 1.4 * aperto * DT)
            calor = min(1.0, abs(slip) / W * 1.6) * aperto ** 0.5
        else:
            wD = max(0.0, wD - (0.9 if k >= 3 else 3.0) * DT)
            if k < 2:
                wD = 0.0
        aV += wE * DT
        aD += wD * DT
        out.append((aV, aD, calor, wE / W))
        t += DT
    _CACHE.clear()
    _CACHE[chave] = out
    return out


def estado(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    f = fisica(segs)
    aV, aD, calor, motor = f[min(len(f) - 1, int(t / DT))]
    tremor = 0.0
    if k == 4 and lt > 1.0:
        x = lt - 1.0
        tremor = 0.35 * (2.718 ** (-3 * x)) * __import__("math").sin(x * 38)
    e = {"t": t, "angV": aV, "angD": aD, "sep": sep_em(t, segs), "calor": calor, "tremor": tremor,
         "motor": motor if k < 5 else 0.0, "fov": 40}
    if k == 0:
        q = ease(lt / d)
        e["cam"] = mistura([11, 6, 15], [7.0, 3.5, 11], q)
        e["alvo"] = [-0.5, 0.6, 0]
    elif k == 1:
        q = ease(lt / 1.4)
        e["cam"] = mistura([7.0, 3.5, 11], [1.0, 2.2, 12.5], q)
        e["alvo"] = mistura([-0.5, 0.6, 0], [-2.5, 0.1, 0], q)
    elif k == 2:
        q = ease(lt / d)
        e["cam"] = mistura([1.0, 2.2, 12.5], [-0.6, 2.8, 12.0], q)
        e["alvo"] = [-2.5, 0.1, 0]
    elif k == 3:
        q = ease(lt / 1.3)
        e["cam"] = mistura([-0.6, 2.8, 12.0], [5.0, 4.5, 14.5], q)
        e["alvo"] = mistura([-2.5, 0.1, 0], [-0.5, 1.4, 0], q)
    elif k == 4:
        q = ease(lt / 1.0)
        e["cam"] = mistura([5.0, 4.5, 14.5], [1.0, 3.2, 13.5], q)
        e["alvo"] = mistura([-0.5, 1.4, 0], [-3.4, 0.7, 0], q)
    else:
        q = ease(lt / 2.5)
        e["cam"] = mistura([1.0, 3.2, 13.5], [5.0, 4.0, 16], q)
        e["alvo"] = mistura([-3.4, 0.7, 0], [-1.0, 0.2, 0], q)
    return e


FILME = tres.Filme("embreagem.js", estado)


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
    seg(["At a red light, your engine is still running,", "but your wheels aren't. How?"],
        {"title": "HOW A CLUTCH WORKS"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["The engine spins this heavy flywheel nonstop.", "Right next to it, a disc connected to the wheels."],
        {"big": "TWO DISCS", "sub": "ENGINE SIDE + WHEEL SIDE", "color": BLUE}, tail=0.2),
    seg(["Lift the pedal, and a spring squeezes them together", "with about a thousand pounds of force.",
         "They slip, get hot, then spin as one."],
        {"big": "1,000 LB SQUEEZE", "big_size": 78, "sub": "SLIP, THEN GRIP", "color": YELLOW}, tail=0.2),
    seg(["Press the pedal, and the spring is pulled back.", "The wheels are free, and the engine keeps running."],
        {"big": "PEDAL DOWN", "sub": "DISCS APART", "color": GREEN}, tail=0.2),
    seg(["But let go too fast,", "and the engine gets yanked to a stop. That's a stall."],
        {"big": "STALL!", "sub": "LET GO TOO FAST", "color": PINK}, tail=0.8),
]
SEGMENTS.append(pq.seg_pergunta("Have you ever stalled at a green light?", "EVER STALLED?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
