"""Why did one dead bulb kill the whole string of Christmas lights? (cinematic 3D). Fri 25/12/2026 (Christmas).
Search: "how christmas lights work", median 33k (measured 24/12); seasonal, for the Christmas-day prime slot.

Shots: a string of lights in a dark room; one bulb dies and the whole string goes dark -> series circuit: the current
(gold dots) runs through every bulb in turn -> close-up of a bulb: the filament snaps, the path breaks, everything
goes out -> the shunt coil under the filament takes over, the rest light up again -> LED strings -> Quark asks.

Facts:
- classic incandescent mini-light strings are wired in series (e.g. 50 bulbs of ~2.5 V on 120 V): one open filament
  opens the circuit for the whole string (or section);
- later bulbs include a shunt: a fine wire wrapped across the filament leads with an insulating coating; when the
  filament fails, the full line voltage across it breaks the coating down and the shunt conducts, so the rest stay lit;
- LED light strings use roughly 80-90% less energy than incandescent minis ("about 80% less power").
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

N = 11


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def seg_de(t, segs):
    k = next(i for i, s in enumerate(segs) if t < s.t0 + s.dur or i == len(segs) - 1)
    return k, t - segs[k].t0


B5 = [0.0, 1.38, 0.0]   # centro do bulbo da lâmpada 5


def estado(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    on = [1.0] * N
    e = {"t": t, "fov": 40, "luz": on, "fluxo": 0.0, "queimada": -1, "shunt": 0.0, "corte": 0.0, "led": 0.0}
    if k == 0:
        if lt > 1.6:   # uma lâmpada morre e o fio todo apaga (piscada antes)
            f = 0.0 if lt > 1.9 else 0.5
            e["luz"] = [f] * N
        e["cam"] = mistura([0, 0.8, 10], [0, 1.1, 8.2], ease(lt / d))
        e["alvo"] = [0, 1.3, 0]
    elif k == 1:
        e["fluxo"] = ease(lt / 0.5)
        q = ease(lt / d)
        e["cam"] = mistura([-4.5, 1.6, 5.5], [3.5, 1.6, 5.5], q)
        e["alvo"] = mistura([-4.8, 1.8, 0], [3.2, 1.8, 0], q)
    elif k == 2:
        e["corte"] = 1.0
        e["fluxo"] = 1.0
        if lt > 1.0:
            e["queimada"] = 5
            e["luz"] = [0.0] * N
        q = ease(lt / 0.9)
        e["cam"] = mistura([3.5, 1.6, 5.5], [0.55, 1.5, 2.0], q)
        e["alvo"] = mistura([3.2, 1.8, 0], B5, q)
        if lt > 2.2:
            q2 = ease((lt - 2.2) / 1.2)
            e["cam"] = mistura([0.55, 1.5, 2.0], [0, 1.1, 7.5], q2)
            e["alvo"] = mistura(B5, [0, 1.4, 0], q2)
    elif k == 3:
        e["corte"] = 1.0
        e["queimada"] = 5
        e["fluxo"] = 1.0
        s = ease((lt - 1.0) / 0.3)
        e["shunt"] = s
        e["luz"] = [s] * N
        e["luz"][5] = 0.0
        q = ease(lt / 0.9)
        e["cam"] = mistura([0, 1.1, 7.5], [0.5, 1.48, 1.95], q)
        e["alvo"] = mistura([0, 1.4, 0], [0, 1.33, 0], q)
        if lt > 2.2:
            q2 = ease((lt - 2.2) / 1.2)
            e["cam"] = mistura([0.5, 1.48, 1.95], [-1.5, 1.0, 8.0], q2)
            e["alvo"] = mistura([0, 1.33, 0], [0, 1.3, 0], q2)
    else:
        e["led"] = ease((t - segs[4].t0) / 1.0)
        e["fluxo"] = 0.4
        q = ease((t - segs[4].t0) / 4.0)
        e["cam"] = mistura([-1.5, 1.0, 8.0], [2.0, 0.6, 9.5], q)
        e["alvo"] = [0, 1.2, 0]
    return e


FILME = tres.Filme("luzes.js", estado)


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
    seg(["One dead bulb used to kill your whole string of Christmas lights.", "Here's why."],
        {"title": "CHRISTMAS LIGHTS"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["The bulbs were wired in a single line.", "Electricity had to pass through every one, in turn."],
        {"big": "ONE PATH", "sub": "THROUGH EVERY BULB", "color": YELLOW}, tail=0.2),
    seg(["So when one tiny filament snapped,", "the path broke, and every bulb went dark."],
        {"big": "ONE BREAK", "sub": "ALL OF THEM GO OUT", "color": PINK}, tail=0.2),
    seg(["The fix: a tiny backup wire coiled inside each bulb.", "When the filament dies, it takes over, and the rest light up."],
        {"big": "THE SHUNT", "sub": "A BACKUP PATH IN EVERY BULB", "color": GREEN}, tail=0.2),
    seg(["And today's LED lights use about 80 percent less power.", "Merry Christmas!"],
        {"big": "LEDs", "sub": "ABOUT 80% LESS POWER", "color": BLUE}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Do your lights still go out all at once?", "ALL AT ONCE?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
