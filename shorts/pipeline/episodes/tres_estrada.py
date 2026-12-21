"""How are roads built? (cinematic 3D, construction). Tue 22/12/2026. Search: "how roads are built", median 509k
(30 days), #3 of the week's top 10.

Shots: a car on a finished road -> the camera drops to a cut at the end of the road and shows the layers -> the soil
is compacted by a vibrating roller -> coarse stone (subbase) then crushed stone (base) are spread and rolled -> a
paver lays hot asphalt (steam), a roller follows -> rain on the crowned surface runs off to the sides -> Quark asks.

Facts:
- a flexible (asphalt) pavement is a stack of layers on compacted soil (subgrade): subbase of coarser aggregate, base
  of crushed stone, then asphalt layers (binder + surface). On major roads the whole structure is commonly 0.5-1 m
  thick, so "up to a meter of rock" is fair; the asphalt itself is only ~5-30 cm of it;
- each layer is compacted by rollers; graded aggregate interlocks and spreads wheel loads over a wider area so the
  soil underneath isn't overstressed;
- hot-mix asphalt is typically placed at roughly 135-160 C (~275-320 F), "about 300 F", and must be compacted before
  it cools;
- roads are crowned (cross slope ~2%) so rain drains to the edges; water in the base/subgrade (and freeze-thaw) is the
  main cause of potholes and pavement failure. The crown in the animation is exaggerated to be visible.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

XF, XI = 20.0, 0.0
TOPO = [-0.55, -0.25, -0.10, 0.0]          # topo de cada camada (a capa tem abaulamento acima de 0)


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


def frente(p):
    return XI + (XF - XI) * p


def estado(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    e = {"t": t, "fov": 40, "h": [1, 1, 1], "p": 1.0, "rolo": {"x": 0, "y": 0, "on": False, "vib": 0},
         "pav": {"x": 0, "on": False}, "vapor": 0.0, "chuva": 0.0, "carro": {"x": 0, "on": False}}
    if k == 0:
        e["carro"] = {"x": 8 - 11 * lt, "on": True}
        q = ease(lt / d)
        e["cam"] = mistura([4, 16, 22], [30, 1.0, 5.0], q)
        e["alvo"] = mistura([2, 0, 0], [20, -0.5, 0], q)
    elif k == 1:
        e["h"], e["p"] = [0, 0, 0], 0.0
        rx = 2 + 14 * lin(lt / d)
        e["rolo"] = {"x": rx, "y": -1.0, "on": True, "vib": 1}
        q = ease(lt / 1.2)
        e["cam"] = mistura([30, 1.0, 5.0], [rx + 12, 3.5, 9], q)
        e["alvo"] = mistura([20, -0.5, 0], [rx + 1, -0.8, 0], q)
    elif k == 2:
        h0, h1 = ease(lt / (d * 0.42)), ease((lt - d * 0.48) / (d * 0.42))
        e["h"], e["p"] = [h0, h1, 0], 0.0
        top = -1.0 + 0.45 * h0 + 0.30 * h1
        e["rolo"] = {"x": 12 + 4 * __import__("math").sin(lt * 1.6), "y": top, "on": True, "vib": 1}
        q = ease(lt / 1.0)
        e["cam"] = mistura([28, 3.5, 9], [29, 3.4, 9.5], q)
        e["alvo"] = mistura([17, -0.8, 0], [15, -0.6, 0], q)
    elif k == 3:
        h2 = ease(lt / (d * 0.25))
        p = ease((lt - d * 0.3) / (d * 0.62))
        e["h"], e["p"] = [1, 1, h2], p
        xf = frente(p)
        e["pav"] = {"x": xf + 2.4, "on": True}
        e["vapor"] = 1.0
        e["rolo"] = {"x": xf - 9, "y": 0.12 if p > 0.3 else -0.1, "on": True, "vib": 0}
        q = ease(lt / 1.2)
        e["cam"] = mistura([29, 3.4, 9.5], [xf + 19, 6.5, 15], q)
        e["alvo"] = mistura([15, -0.6, 0], [xf - 3, 0, 0], q)
    elif k == 4:
        e["chuva"] = ease(lt / 0.6)
        q = ease(lt / 1.4)
        e["cam"] = mistura([39, 6.5, 15], [33, 1.6, 0.0], q)
        e["alvo"] = mistura([17, 0, 0], [20, -0.35, 0], q)
    else:
        e["chuva"] = 1 - ease(lt / 1.0)
        e["carro"] = {"x": 12 - 9 * lt, "on": True}
        q = ease(lt / 2.5)
        e["cam"] = mistura([33, 1.6, 0.0], [32, 6, 12], q)
        e["alvo"] = mistura([20, -0.35, 0], [12, 0, 0], q)
    return e


FILME = tres.Filme("estrada.js", estado)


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
    if SEGMENTS.index(s) == 3:
        anim.contador(ctx, t - 0.6, 540, 560, 300, dur=1.2, size=120, cor=(1.0, 0.55, 0.2), sufixo=" °F")


def seg(itens, header, **kw):
    s = Seg(itens, tela, header, **kw)
    s.continuo = True
    return s


SEGMENTS = [
    seg(["The asphalt you drive on is just a thin skin.", "Underneath, there's up to a meter of rock."],
        {"title": "HOW ROADS ARE BUILT"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["It starts with dirt.", "Rollers shake and pack it down, so the road won't sink later."],
        {"big": "PACK THE SOIL", "sub": "VIBRATING ROLLERS", "color": PINK}, tail=0.2),
    seg(["Then come layers of stone: big rocks at the bottom, smaller on top.",
         "They lock together and spread a truck's weight."],
        {"big": "LAYERS OF STONE", "big_size": 80, "sub": "BIG ROCKS, THEN GRAVEL", "color": BLUE}, tail=0.2),
    seg(["Last, the asphalt goes down at about 300 degrees,", "and rollers press it flat before it cools."],
        {"big": "HOT ASPHALT", "sub": "ROLLED BEFORE IT COOLS", "color": YELLOW}, tail=0.2),
    seg(["And the top is curved, so rain runs off to the sides.", "Because water is what really destroys roads."],
        {"big": "CURVED FOR RAIN", "big_size": 80, "sub": "WATER MAKES POTHOLES", "color": GREEN}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Which road near you has the worst potholes?", "WORST POTHOLES?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
