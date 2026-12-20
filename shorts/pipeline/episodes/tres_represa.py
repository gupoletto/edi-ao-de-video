"""How are dams built? (cinematic 3D). Sun 20/12/2026. Search: "how dams are built", median 269k (30 days).

Shots: a river in a V-shaped valley -> x-ray of the mountain: a diversion tunnel, the river flows through it -> two
earth cofferdams close the river and the work site dries out -> the dam rises in concrete layers -> the tunnel is
plugged and the valley fills into a lake -> Quark asks.

Facts:
- before building a dam across a river, engineers divert it: diversion tunnels are bored through the canyon walls (the
  Hoover Dam used four, 1931-1932), then upstream and downstream cofferdams (earth/rock fill) close the river so the
  riverbed between them can be dewatered;
- concrete dams are built in lifts/blocks (Hoover Dam: about 3.25 million cubic yards, ~6.6 million tonnes);
- when the dam is high enough, the diversion tunnels are closed with concrete plugs and the reservoir fills.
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


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def seg_de(t, segs):
    k = next(i for i, s in enumerate(segs) if t < s.t0 + s.dur or i == len(segs) - 1)
    return k, t - segs[k].t0


def estado(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    e = {"t": t, "raiox": 0.0, "fluxo": 0.0, "ensec": 0.0, "meio": 1.0, "barragem": 0.0, "tampa": 0.0, "lago": 1.0,
         "fov": 40}
    if k == 0:
        q = ease(lt / d)
        e["cam"] = mistura([320, 120, 30], [210, 75, 22], q)
        e["alvo"] = [-60, 10, 0]
    elif k == 1:
        e["raiox"] = ease(lt / 0.6)
        e["fluxo"] = ease((lt - 0.6) / 0.6)
        q = ease(lt / 1.2)
        e["cam"] = mistura([210, 75, 22], [75, 55, 16], q)
        e["alvo"] = mistura([-60, 10, 0], [-5, 9, -45], q)
    elif k == 2:
        e["raiox"] = 1 - ease((lt - d + 0.8) / 0.6)
        e["fluxo"] = 1.0
        e["ensec"] = ease(lt / 1.2)
        e["meio"] = 1.0 - 1.6 * ease((lt - 1.2) / (d - 1.4))
        q = ease(lt / 1.4)
        e["cam"] = mistura([75, 55, 16], [130, 50, 12], q)
        e["alvo"] = mistura([-5, 9, -45], [0, 0, 0], q)
    elif k == 3:
        e.update(fluxo=1.0, ensec=1.0, meio=-0.6)
        e["barragem"] = ease((lt - 0.2) / (d - 0.5))
        q = ease(lt / d)
        e["cam"] = mistura([130, 50, 12], [215, 90, 20], q)
        e["alvo"] = mistura([0, 0, 0], [0, 30, 0], q)
    else:
        e.update(ensec=1.0, meio=-0.6, barragem=1.0)
        l4 = t - segs[4].t0
        e["tampa"] = 1.0
        e["fluxo"] = 1 - ease(l4 / 0.6)
        e["lago"] = 1 + 61 * ease((l4 - 0.6) / 3.2)
        q = ease(l4 / 3.0)
        e["cam"] = mistura([215, 90, 20], [270, 150, 25], q)
        e["alvo"] = mistura([0, 30, 0], [-90, 35, 0], q)
    return e


FILME = tres.Filme("represa.js", estado)


def topo_escuro(ctx):
    import cairo
    g = cairo.LinearGradient(0, 0, 0, 470)
    g.add_color_stop_rgba(0, 0.02, 0.04, 0.10, 0.62)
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
    seg(["How do they build a dam across a river?", "First, they move the whole river."],
        {"title": "MOVE THE RIVER?"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["They drill a tunnel through the mountain,", "and the river flows around the work site."],
        {"big": "TUNNEL", "sub": "THE RIVER TAKES A DETOUR", "color": BLUE}, tail=0.2),
    seg(["Two walls of dirt block the old riverbed,", "and the valley floor dries out."],
        {"big": "DRY VALLEY", "sub": "WALLS OF DIRT HOLD IT BACK", "color": YELLOW}, tail=0.2),
    seg(["Then the dam rises, layer by layer,", "millions of tons of concrete."],
        {"big": "LAYER BY LAYER", "big_size": 96, "sub": "MILLIONS OF TONS OF CONCRETE", "color": PINK}, tail=0.3),
    seg(["Finally, the tunnel is plugged,", "and the river fills the valley into a lake."],
        {"big": "LAKE", "sub": "THE RIVER IS BACK, BIGGER", "color": GREEN}, tail=0.8),
]
SEGMENTS.append(pq.seg_pergunta("Would you walk on top of a giant dam?", "WALK ON TOP?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
