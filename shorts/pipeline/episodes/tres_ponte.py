"""How do they build a bridge in the middle of a river? (cinematic 3D). Sat 19/12/2026. Search: "how bridges are built
underwater", median 927k (30 days) - the top 3D topic of the week.

Shots: river with a bridge missing its middle -> steel sheet piles are driven one by one into a box (cofferdam) ->
pumps throw the water out until the riverbed is dry (workers walk on it) -> concrete footing poured, pier rises out
of the water -> piles pulled out, the river flows back, the last deck spans drop in -> Quark asks.

Facts:
- a cofferdam is a temporary watertight enclosure: interlocking steel sheet piles are driven into the riverbed, braced
  inside (walers), and the water is pumped out so foundations can be built in the dry;
- the pier footing/pile cap is cast in the dry enclosure, then the pier column is built up above the water;
- once the pier is out of the water, the sheet piles are extracted (pulled out) and reused, and the river refills the
  space; the deck is then placed between the piers.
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
    e = {"t": t, "estacas": 0.0, "nivel": 0.0, "bomba": 0.0, "base": 0.0, "pilar": 0.0, "paredes": 1.0,
         "deck": 0.0, "gente": 0.0, "fov": 40}
    if k >= 1:
        e["estacas"] = 1.0 if k > 1 else ease((lt - 0.3) / (d - 0.8))
    if k >= 2:
        if k == 2:
            e["bomba"] = ease(lt / 0.4) * (1 - ease((lt - d + 0.4) / 0.4))
            e["nivel"] = -6.0 * ease((lt - 0.5) / (d - 1.0))
        else:
            e["nivel"] = -6.0
    if k >= 3:
        e["gente"] = 1.0 if k == 3 else 0.0
        e["base"] = ease((lt - 0.9) / 1.0) if k == 3 else 1.0
        e["pilar"] = ease((lt - 1.9) / (d - 2.3)) if k == 3 else 1.0
    if k >= 4:
        e["paredes"] = 1 - ease(lt / 1.2) if k == 4 else 0.0
        e["nivel"] = -6.0 * (1 - ease((lt - 0.6) / 1.0)) if k == 4 else 0.0
        e["deck"] = ease((lt - 1.6) / (d - 2.0)) if k == 4 else 1.0
    if k == 0:
        q = ease(lt / d)
        e["cam"] = mistura([-62, 30, 52], [-22, 15, 22], q)
        e["alvo"] = mistura([0, 8, 0], [0, 0, 0], q)
    elif k == 1:
        q = ease(lt / d)
        e["cam"] = mistura([-22, 15, 22], [-17, 13, 16], q)
        e["alvo"] = [0, -1, 0]
    elif k == 2:
        q = ease(lt / 1.2)
        e["cam"] = mistura([-17, 13, 16], [-11, 15, 11], q)
        e["alvo"] = mistura([0, -1, 0], [0, -4, 0], q)
    elif k == 3:
        q = ease((lt - 1.2) / (d - 1.2))
        e["cam"] = mistura([-11, 15, 11], [-26, 13, 25], q)
        e["alvo"] = mistura([0, -4, 0], [0, 3, 0], q)
    else:
        l4 = t - segs[4].t0
        q = ease(l4 / 2.5)
        e["cam"] = mistura([-26, 13, 25], [-52, 22, 42], q)
        e["alvo"] = mistura([0, 3, 0], [0, 6, 0], q)
    return e


FILME = tres.Filme("ponte.js", estado)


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
    seg(["How do they build a bridge in the middle of a river?", "They pump the river out."],
        {"title": "BUILT IN A RIVER?"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["First, steel walls are hammered into the riverbed,", "making a giant box in the water."],
        {"big": "STEEL BOX", "sub": "IT'S CALLED A COFFERDAM", "color": YELLOW}, tail=0.2),
    seg(["Then pumps throw the water out of the box,", "until the river bottom is dry."],
        {"big": "PUMP IT OUT", "sub": "A DRY HOLE IN THE RIVER", "color": BLUE}, tail=0.2),
    seg(["Workers pour a concrete base right on the riverbed,", "and the pier rises out of the water."],
        {"big": "BUILD IT DRY", "sub": "SIX METERS BELOW THE RIVER", "color": PINK}, tail=0.3),
    seg(["Then the steel walls come out, the river flows back,", "and the bridge closes the gap."],
        {"big": "RIVER BACK", "sub": "THE WALLS GET REUSED", "color": GREEN}, tail=0.8),
]
SEGMENTS.append(pq.seg_pergunta("Would you work at the bottom of a river?", "WORK DOWN THERE?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
