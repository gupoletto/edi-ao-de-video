"""How does a car gearbox work? (cinematic 3D mechanism). Mon 21/12/2026. Search: "how a gearbox works", median 723k
(30 days), #2 of the week's top 10.

Shots: engine block + input shaft with three gears meshed with three gears on the output shaft (wheel at the end) ->
engine spinning fast -> 1st gear lights up: small drives big, the wheel turns slowly but strongly -> shift to 2nd ->
top gear: big drives small (overdrive), the wheel spins faster than the engine -> Quark asks.

Facts:
- a car engine only makes useful torque above idle speed (roughly 800-6000+ rpm) and stalls if loaded at standstill;
  with no low gear it could not get the car moving;
- gear pairs trade speed for torque: a small gear driving a gear ~2.8x bigger turns it ~2.8x slower with ~2.8x the
  torque (minus losses); our 1st pair is 0.55 -> 1.55 (2.8:1);
- higher gears use closer sizes; top gears in many gearboxes are overdrive (output faster than input, <1:1), so the
  engine turns slower at highway speed.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

W_IN = 5.0                               # rad/s do eixo de entrada (visual)
RAZAO = {0: 0.0, 1: 0.55 / 1.55, 2: 0.85 / 1.25, 3: 1.15 / 0.95}
D = 0.55 + 1.55


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def seg_de(t, segs):
    k = next(i for i, s in enumerate(segs) if t < s.t0 + s.dur or i == len(segs) - 1)
    return k, t - segs[k].t0


def marcha_em(t, segs):
    k, lt = seg_de(t, segs)
    if k <= 1:
        return 0
    if k == 2:
        return 1 if lt > 0.6 else 0
    if k == 3:
        return 2 if lt > 1.2 else 1
    return 3


def ang_out(t, segs, dt=1 / 60):
    a, x = 0.0, 0.0
    while x < t:
        a += W_IN * RAZAO[marcha_em(x, segs)] * dt
        x += dt
    return a


def estado(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    e = {"t": t, "angIn": W_IN * t, "angOut": ang_out(t, segs), "marcha": marcha_em(t, segs), "carro": 1.0,
         "motorBrilho": 0.0, "fov": 40}
    if k == 0:
        q = ease(lt / d)
        e["cam"] = mistura([9, 5, 16], [6, 3.2, 12.5], q)
        e["alvo"] = [0, 0.2, 0]
    elif k == 1:
        e["motorBrilho"] = ease(lt / 0.6)
        q = ease(lt / 1.2)
        e["cam"] = mistura([6, 3.2, 12.5], [-1.5, 3.0, 11], q)
        e["alvo"] = mistura([0, 0.2, 0], [-3.6, 0.6, 0], q)
    elif k == 2:
        q = ease(lt / 1.2)
        e["cam"] = mistura([-1.5, 3.0, 11], [-0.6, 1.2, 10], q)
        e["alvo"] = mistura([-3.6, 0.6, 0], [-2.2, -0.3, 0], q)
    elif k == 3:
        q = ease(lt / d)
        e["cam"] = mistura([-0.6, 1.2, 10], [1.6, 1.6, 10], q)
        e["alvo"] = mistura([-2.2, 0, 0], [0, 0, 0], q)
    else:
        l4 = t - segs[4].t0
        q = ease(l4 / 2.0)
        e["cam"] = mistura([1.6, 1.6, 10], [7.0, 2.8, 14], q)
        e["alvo"] = mistura([0, 0, 0], [3.2, -0.6, 0], q)
    return e


FILME = tres.Filme("cambio.js", estado)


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
    seg(["Without gears, your car's engine would stall", "every time you tried to drive off."],
        {"title": "GEARBOXES"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["The engine spins fast, thousands of times a minute,", "but it's weak at low speed."],
        {"big": "FAST BUT WEAK", "big_size": 78, "sub": "THE ENGINE ON ITS OWN", "color": PINK}, tail=0.2),
    seg(["First gear: a small gear turns a big one.", "The wheel turns slower, but with almost three times the force."],
        {"big": "1ST GEAR", "sub": "SPEED BECOMES FORCE", "color": YELLOW}, tail=0.2),
    seg(["As you speed up, you shift,", "and the gears get closer in size."],
        {"big": "SHIFT UP", "sub": "LESS FORCE, MORE SPEED", "color": BLUE}, tail=0.2),
    seg(["In top gear, the small gear is on the wheel side,", "so the car cruises fast while the engine relaxes."],
        {"big": "TOP GEAR", "sub": "THE WHEEL OUTRUNS THE ENGINE", "color": GREEN}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Manual or automatic, which do you drive?", "MANUAL OR AUTO?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
