"""How are underwater tunnels built? (cinematic 3D, immersed tube). Sun 20/12/2026. Search: "how underwater tunnels are
built", median 188k (30 days); the 3D bridge of 19/12 was the week's best (556 views in ~14 h).

Shots: a huge concrete tube element towed by tugs -> close on the sealed orange bulkheads (it floats) -> ballast water
in, it sinks under pontoons into a trench beside the previous element (camera goes underwater) -> the joint is pumped
out and the sea pressure squeezes the rubber seal shut (blue arrows) -> inside: lights on, cars driving -> Quark.

Facts (immersed tube method: Oresund, Busan-Geoje, Marmaray, Fehmarnbelt):
- tunnel elements are cast in a dry dock (casting basin) on land, sealed at both ends with temporary steel bulkheads;
  the dock is flooded and the elements float, then tugs tow them to the site;
- a trench is dredged in the seabed; the element is lowered from pontoons/catamarans by adding ballast water;
- it is pulled against the previous element so a rubber (GINA) gasket touches; the water between the two bulkheads
  is pumped out, and the hydrostatic pressure on the far end presses the element tight, making the joint watertight;
- the bulkheads are then removed, the trench is backfilled with rock, and the tunnel is fitted out for traffic;
- elements are typically 100-200 m long (a football field is ~100 m).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

FUNDO, HT = -34.0, 9.0
Y_BOIA, Y_FIM = -1.8, FUNDO + HT / 2
Z_FIM = 50.0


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
    e = {"t": t, "yb": Y_BOIA, "zb": Z_FIM + 0.6, "junta": 0.0, "seta": 0.0, "tampas": 1.0, "interior": False,
         "cabos": 0.0, "rebocador": 0.0, "fov": 40}
    if k == 0:
        e["zb"] = 260 - 140 * ease(lt / d)
        e["rebocador"] = 1.0
        zb = e["zb"]
        q = ease(lt / d)
        e["cam"] = [-70 + 25 * q, 26 - 12 * q, zb + 150 - 20 * q]
        e["alvo"] = [0, -2, zb + 30]
    elif k == 1:
        e["zb"] = 120 - (120 - Z_FIM - 0.6) * ease(lt / d)
        e["rebocador"] = 1.0
        zb = e["zb"]
        e["cam"] = [-40 + 8 * ease(lt / d), 7, zb + 92]
        e["alvo"] = [0, -1.0, zb + 48]
        e["fov"] = 42
    elif k == 2:
        e["cabos"] = 1.0
        e["yb"] = Y_BOIA + (Y_FIM - Y_BOIA) * ease((lt - 0.3) / (d - 0.6))
        q = ease(lt / d)
        e["cam"] = mistura([-60, 10, -40], [-42, -7, 165], q)
        e["alvo"] = mistura([0, -3, 20], [0, -28, 30], q)
        e["fov"] = 46
    elif k == 3:
        e["yb"] = Y_FIM
        e["zb"] = Z_FIM + 0.6 * (1 - ease((lt - 0.9) / 1.0))
        e["junta"] = ease((lt - 1.4) / 0.6)
        e["seta"] = ease((lt - 0.4) / 0.6)
        q = ease(lt / 1.5)
        e["cam"] = mistura([-42, -7, 165], [-72, -3, 178], q)
        e["alvo"] = mistura([0, -28, 30], [0, -30, 62], q)
        e["fov"] = 50
    else:
        e["yb"], e["zb"], e["tampas"], e["interior"] = Y_FIM, Z_FIM, 0.0, True
        l4 = t - segs[4].t0
        y = FUNDO + 1.23 + 2.1
        e["cam"] = [-7.6 + 1.2 * ease(l4 / 4), y, 96 - 6 * ease(l4 / 6)]
        e["alvo"] = [-7.6, y - 0.4, 0]
        e["fov"] = 48
    return e


FILME = tres.Filme("tunel.js", estado)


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
    seg(["Underwater tunnels aren't dug.", "They're built on land, floated out, and sunk."],
        {"title": "UNDER THE SEA?"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["Each piece is a giant concrete tube,", "sealed at both ends, so it floats like a boat."],
        {"big": "IT FLOATS", "sub": "LONGER THAN A FOOTBALL FIELD", "color": YELLOW}, tail=0.2),
    seg(["Then water is pumped in,", "and it sinks into a trench next to the last piece."],
        {"big": "SINK IT", "sub": "INTO A TRENCH ON THE SEABED", "color": BLUE}, tail=0.2),
    seg(["The water in the joint is pumped out,", "and the sea itself squeezes them together."],
        {"big": "SQUEEZE", "sub": "THE SEA SEALS THE JOINT", "color": PINK}, tail=0.3),
    seg(["Then the ends are opened,", "and cars drive right under the sea."],
        {"big": "DRIVE IT", "sub": "RIGHT UNDER THE SEA", "color": GREEN}, tail=0.8),
]
SEGMENTS.append(pq.seg_pergunta("Would you drive through a tunnel under the sea?", "UNDER THE SEA?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
