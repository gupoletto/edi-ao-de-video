"""Why do train tracks sit on rocks? (cinematic 3D, construction). Thu 24/12/2026. Search: "how railway tracks are
built", median 437k (measured 23/12), #7 of the week's top 10.

Shots: a train rushes away down the track, the camera drops to the loose stones -> on the levelled formation the
ballast (sharp crushed stone) piles up -> concrete sleepers are laid, then the rails, welded into one long piece
(sparks) -> a yellow tamping machine shakes the stones tight under every sleeper -> a train passes: load arrows fan
out into the ground and rain drains straight through the stones -> Quark asks.

Facts:
- railway track ("ballasted track") = rails fastened to sleepers (ties) bedded in ballast: crushed, angular stone
  that interlocks; ballast spreads the load into the formation, holds sleepers against sliding (lateral and
  longitudinal resistance), drains rain water quickly and slows vegetation;
- concrete sleepers are typically spaced ~0.6 m; rails are commonly flash-butt or thermite welded into continuous
  welded rail (CWR), which runs for kilometres without joints;
- tamping machines lift the track and vibrate tines into the ballast to pack it under each sleeper;
- trains weigh hundreds to thousands of tonnes (heavy freight trains exceed 10,000 t).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lin(x):
    return min(1.0, max(0.0, x))


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def seg_de(t, segs):
    k = next(i for i, s in enumerate(segs) if t < s.t0 + s.dur or i == len(segs) - 1)
    return k, t - segs[k].t0


def estado(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    e = {"t": t, "fov": 40, "lastro": 1.0, "dorm": 1.0, "trilho": 1.0, "solda": 0.0,
         "soc": {"x": 0, "on": False, "vib": 0}, "trem": {"x": 0, "on": False}, "setas": 0.0, "chuva": 0.0}
    if k == 0:
        e["trem"] = {"x": 6 - 26 * lt, "on": True}
        q = ease((lt - 1.2) / (d - 1.2))
        e["cam"] = mistura([19, 3.2, 11], [25, 1.3, 3.2], q)
        e["alvo"] = mistura([3, 1.2, 0], [20, 0.25, 0], q)
    elif k == 1:
        e["lastro"], e["dorm"], e["trilho"] = ease((lt - 0.3) / (d * 0.75)), 0.0, 0.0
        q = ease(lt / 1.2)
        e["cam"] = mistura([25, 1.3, 3.2], [30, 4.5, 10], q)
        e["alvo"] = mistura([20, 0.25, 0], [14, 0, 0], q)
    elif k == 2:
        e["dorm"] = 0.85 + 0.15 * lin(lt / (d * 0.5))
        e["trilho"] = 0.88 + 0.12 * ease((lt - d * 0.45) / (d * 0.35)) if lt > d * 0.45 else 0.0
        e["solda"] = 1.0 if lt > d * 0.78 else 0.0
        q = ease(lt / 1.2)
        e["cam"] = mistura([30, 4.5, 10], [27, 3.2, 8], q)
        e["alvo"] = mistura([14, 0, 0], [15, 0.4, 0], q)
    elif k == 3:
        sx = 0 + 14 * lin(lt / d)
        e["soc"] = {"x": sx, "on": True, "vib": 1.0}
        q = ease(lt / 1.2)
        e["cam"] = mistura([27, 3.2, 8], [sx + 12, 4.5, 12], q)
        e["alvo"] = mistura([15, 0.4, 0], [sx, 1.4, 0], q)
    elif k == 4:
        e["trem"] = {"x": -4 - 9 * lt, "on": True}
        e["setas"] = ease((lt - 0.4) / 0.6)
        e["chuva"] = ease((lt - 1.8) / 0.8)
        q = ease(lt / 1.3)
        e["cam"] = mistura([26, 4.5, 12], [30, 1.4, 0.6], q)
        e["alvo"] = mistura([14, 1.4, 0], [20, 0.0, 0], q)
    else:
        e["trem"] = {"x": -4 - 9 * (t - segs[4].t0), "on": True}
        e["setas"], e["chuva"] = 1.0, 1.0
        q = ease(lt / 2.0)
        e["cam"] = mistura([30, 1.4, 0.6], [33, 6, 12], q)
        e["alvo"] = mistura([20, 0.0, 0], [12, 0.8, 0], q)
    return e


FILME = tres.Filme("ferrovia.js", estado)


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
    seg(["Train tracks sit on a pile of loose rocks.", "That's not cheap. It's genius."],
        {"title": "TRACKS ON ROCKS?"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["First, the ground is levelled,", "then buried under sharp, broken stone called ballast."],
        {"big": "BALLAST", "sub": "SHARP STONES, NOT ROUND", "color": BLUE}, tail=0.2),
    seg(["Concrete sleepers go on top, then the rails,", "welded into one piece, kilometers long."],
        {"big": "SLEEPERS + RAILS", "big_size": 80, "sub": "WELDED, NO GAPS", "color": YELLOW}, tail=0.2),
    seg(["A machine shakes the stones tight under every sleeper.", "The sharp edges lock together, so the track can't move."],
        {"big": "TAMPED TIGHT", "sub": "THE ROCKS LOCK IN PLACE", "color": PINK}, tail=0.2),
    seg(["When a train passes, the rocks spread its weight into the ground.", "And rain drains right through them."],
        {"big": "SPREAD + DRAIN", "sub": "NO PUDDLES, NO SINKING", "color": GREEN}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Did you ever wonder about those rocks?", "EVER WONDERED?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
