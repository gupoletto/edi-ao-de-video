"""How does a car engine work? (cinematic 3D, inline four). Fri 25/12/2026. Search: "how does a car engine work",
median 915k (measured 24/12) — the top of the car-mechanics series (gearbox 423, clutch 360 views and rising).

Shots: a cut-away inline-4 running fast, flashes in every cylinder -> slow motion on cylinder 1: intake (fuel mist),
compression, spark and power -> the four cylinders take turns (firing order 1-3-4-2) so the crankshaft always gets a
push -> back to speed: ~100 explosions a second at 3,000 rpm -> Quark asks.

Facts:
- four-stroke cycle: intake, compression, power, exhaust = two crank revolutions per cylinder; an inline-4 fires
  twice per revolution, so at 3,000 rpm: 3000 / 60 x 2 = 100 power strokes per second;
- typical petrol compression ratios are about 10:1 (roughly 9-12:1), "squeezed to about a tenth";
- common inline-4 firing order is 1-3-4-2 (crank throws 1 & 4 together, 2 & 3 opposite);
- modern engines inject a fine spray of fuel (port or direct injection), ignited by the spark plug.
The 2018 single-cylinder episode (tres_motor, 01/11) is a different angle (one cylinder, no firing order).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

PI = math.pi
FAISCA = 1.1     # s dentro do trecho 3 em que a vela dispara (na palavra "spark")


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def seg_de(t, segs):
    k = next(i for i, s in enumerate(segs) if t < s.t0 + s.dur or i == len(segs) - 1)
    return k, t - segs[k].t0


def theta(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    if k == 0:   # 6 voltas desacelerando até o começo da admissão do cilindro 1
        return 12 * PI * (1 - (1 - min(1.0, lt / d)) ** 2)
    if k == 1:
        return 12 * PI + PI * ease((lt - 0.2) / (d - 0.4))
    if k == 2:
        return 13 * PI + PI * ease((lt - 0.2) / (d - 0.4))
    if k == 3:
        return 14 * PI + PI * ease((lt - FAISCA) / 1.0)
    if k == 4:   # duas voltas devagar: vê os quatro cilindros dispararem em ordem
        return 15 * PI + 4 * PI * ease(lt / d) * 0.999
    base = 19 * PI
    if k == 5:
        return base + 2 * PI * 4.0 * lt * min(1.0, lt / 1.5)
    s5 = segs[5]
    return base + 2 * PI * 4.0 * (s5.dur - 0.75) + 2 * PI * 4.0 * (t - segs[6].t0)


def estado(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    e = {"t": t, "fov": 40, "theta": theta(t, segs), "real": 1.0, "injecao": 0.0}
    if k in (1, 2, 3):
        e["real"] = 0.15
        e["injecao"] = 1.0 if k == 1 else 0.0
    if k == 4:
        e["real"] = ease(lt / 1.0) * 0.85 + 0.15
    if k == 0:
        q = ease(lt / d)
        e["cam"] = mistura([14, 8, 20], [9, 4.5, 17], q)
        e["alvo"] = [0.3, 1.4, 0]
    elif k == 1:
        q = ease(lt / 1.2)
        e["cam"] = mistura([9, 4.5, 17], [-0.4, 2.8, 11], q)
        e["alvo"] = mistura([0.3, 1.4, 0], [-3.0, 1.6, 0], q)
    elif k in (2, 3):
        q = ease(lt / d)
        a0 = [-0.4, 2.8, 11] if k == 2 else [-0.9, 2.7, 10]
        e["cam"] = mistura(a0, [-0.9, 2.7, 10] if k == 2 else [-0.8, 2.5, 9.4], q)
        e["alvo"] = [-3.0, 1.6, 0]
    elif k == 4:
        q = ease(lt / 1.4)
        e["cam"] = mistura([-0.8, 2.5, 9.4], [3, 4.2, 16], q)
        e["alvo"] = mistura([-3.0, 1.6, 0], [0.2, 1.4, 0], q)
    else:
        q = ease((t - segs[5].t0) / 3.0)
        e["cam"] = mistura([3, 4.2, 16], [10, 6, 17], q)
        e["alvo"] = [0.3, 1.4, 0]
    return e


FILME = tres.Filme("motor4.js", estado)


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
    if SEGMENTS.index(s) == 5:
        anim.contador(ctx, t - 0.4, 540, 560, 100, dur=1.4, size=120, cor=(1.0, 0.6, 0.2), sufixo=" / SEC")


def seg(itens, header, **kw):
    s = Seg(itens, tela, header, **kw)
    s.continuo = True
    return s


SEGMENTS = [
    seg(["Your car runs on explosions.", "Thousands of them, every single minute."],
        {"title": "HOW ENGINES WORK"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["Each piston drops and sucks in air,", "plus a fine mist of fuel."],
        {"big": "1. INTAKE", "sub": "AIR + FUEL MIST", "color": BLUE}, tail=0.2),
    seg(["Then it rises and squeezes that mix", "to about a tenth of its size."],
        {"big": "2. SQUEEZE", "sub": "10 TIMES SMALLER", "color": GREEN}, tail=0.2),
    seg(["A spark sets it off.", "Bang. The blast slams the piston down."],
        {"big": "3. BANG", "sub": "THE POWER STROKE", "color": YELLOW}, tail=0.2, sfx=[(0, FAISCA, "ding")]),
    seg(["The four pistons take turns: one, three, four, two,", "so the crankshaft always gets a push."],
        {"big": "1-3-4-2", "sub": "THEY TAKE TURNS", "color": PINK}, tail=0.2),
    seg(["At highway speed, that's about a hundred explosions", "every second, spinning your wheels."],
        {"big": "100 BANGS", "sub": "EVERY SECOND AT 3,000 RPM", "color": YELLOW}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Did you know your car runs on explosions?", "DID YOU KNOW?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
