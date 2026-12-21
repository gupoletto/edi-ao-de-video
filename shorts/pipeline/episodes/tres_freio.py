"""How do car brakes work? (cinematic 3D mechanism). Mon 21/12/2026. Search: "how car brakes work", median 740k (30 days),
#1 of the week's top 10.

Shots: spinning brake disc inside a ghost tyre -> foot presses the pedal, rod pushes the master cylinder piston ->
fluid particles race down the brake line -> 2D inset: small piston -> big piston, same pressure, bigger force ->
the caliper clamps the pads, the disc glows hot and stops -> Quark asks.

Facts:
- hydraulic brakes use Pascal's principle: brake fluid is (nearly) incompressible, so pressure from the master
  cylinder is transmitted equally through the lines to every wheel's caliper;
- force = pressure x area: the caliper pistons have a much larger area than the master cylinder piston, so the
  clamping force is several times the force on the master cylinder (plus the pedal lever and the booster);
- the pads squeeze the rotating disc; friction converts the car's kinetic energy into heat (discs can get very hot).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, PINK, RED, WHITE, YELLOW, Seg, render, round_rect, text_center  # noqa: E402

W0 = 14.0   # rad/s do disco antes de frear


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def seg_de(t, segs):
    k = next(i for i, s in enumerate(segs) if t < s.t0 + s.dur or i == len(segs) - 1)
    return k, t - segs[k].t0


def giro(t, segs):
    tb = segs[4].t0 + 0.4
    D = max(1.0, segs[4].dur - 0.4)
    if t < tb:
        return W0 * t
    tau = min(t - tb, D)
    return W0 * tb + W0 * (tau - tau * tau / (2 * D))


def estado(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    e = {"t": t, "pedal": 0.0, "fluxo": 0.0, "aperto": 0.0, "giro": giro(t, segs), "calor": 0.0, "pneu": 1.0,
         "brilhoLinha": 0.0, "fov": 40}
    if k >= 1:
        e["pedal"] = ease((lt - 0.5) / 0.8) if k == 1 else 1.0
        e["pneu"] = 1 - ease(lt / 1.0) if k == 1 else 0.0
    if k >= 2:
        e["fluxo"] = ease(lt / (d - 0.4)) if k == 2 else 1.0
        e["brilhoLinha"] = ease(lt / 0.8) if k == 2 else 1.0
    if k >= 3:
        e["aperto"] = ease((lt - 0.4) / 0.6) if k == 3 else 1.0
    if k >= 4:
        e["calor"] = ease((lt - 0.3) / 1.4) if k == 4 else max(0.4, 1 - 0.3 * lt)
    if k == 0:
        q = ease(lt / d)
        e["cam"] = mistura([5, 3.2, 12], [2.6, 2.0, 8.0], q)
        e["alvo"] = [-0.6, 0.4, -0.2]
    elif k == 1:
        q = ease(lt / 1.2)
        e["cam"] = mistura([2.6, 2.0, 8.0], [-3.6, 3.0, 5.2], q)
        e["alvo"] = mistura([-0.6, 0.4, -0.2], [-6.0, 2.2, -1.4], q)
    elif k == 2:
        q = ease(lt / d)
        e["cam"] = mistura([-3.6, 3.0, 5.2], [0.5, 3.2, 6.5], q)
        e["alvo"] = mistura([-6.0, 2.2, -1.4], [-1.5, 2.0, -0.5], q)
    elif k == 3:
        q = ease(lt / 1.2)
        e["cam"] = mistura([0.5, 3.2, 6.5], [2.8, 2.4, 5.6], q)
        e["alvo"] = mistura([-1.5, 2.0, -0.5], [0, 0.6, 0], q)
        e["fov"] = 40
    else:
        l4 = t - segs[4].t0
        q = ease(l4 / 2.0)
        e["cam"] = mistura([2.8, 2.4, 5.6], [4.2, 1.0, 7.6], q)
        e["alvo"] = mistura([0, 0.6, 0], [0, 0.2, 0], q)
    return e


FILME = tres.Filme("freio.js", estado)


def topo_escuro(ctx):
    import cairo
    g = cairo.LinearGradient(0, 0, 0, 470)
    g.add_color_stop_rgba(0, 0.02, 0.04, 0.10, 0.55)
    g.add_color_stop_rgba(1, 0.02, 0.04, 0.10, 0.0)
    ctx.rectangle(0, 0, 1080, 470)
    ctx.set_source(g)
    ctx.fill()


def pistoes(ctx, t):
    """Inset: o mesmo empurrão de pressão num pistão pequeno e num grande (força = pressão x área)."""
    a = ease(t / 0.4)
    round_rect(ctx, 150, 430, 780, 330, 34)
    ctx.set_source_rgba(0.03, 0.05, 0.10, 0.88 * a)
    ctx.fill()
    if a < 0.5:
        return
    ctx.set_source_rgba(0.35, 0.70, 1.0, 0.85)   # tubo com fluido ligando os dois
    ctx.rectangle(330, 640, 360, 40)
    ctx.fill()
    for x, w, h, cor, rot in ((300, 70, 150, WHITE, "SMALL"), (720, 210, 150, YELLOW, "BIG")):
        ctx.set_source_rgba(0.35, 0.70, 1.0, 0.85)
        ctx.rectangle(x - w / 2, 560, w, 120)
        ctx.fill()
        ctx.set_source_rgb(0.75, 0.78, 0.84)
        ctx.rectangle(x - w / 2, 545, w, 22)
        ctx.fill()
        text_center(ctx, rot, x, 725, 30, cor, "Bold")
    k = ease((t - 0.6) / 0.5)
    for x, n, cor, dy in ((300, 1, WHITE, 1), (720, 5, YELLOW, -1)):   # setas: entrada pequena, saída grande
        for i in range(n):
            xx = x - (n - 1) * 22 + i * 44
            y0 = 465 if dy > 0 else 535
            ctx.set_source_rgba(*cor, k)
            ctx.move_to(xx - 16, y0)
            ctx.line_to(xx + 16, y0)
            ctx.line_to(xx, y0 + dy * 30)
            ctx.close_path()
            ctx.fill()


def tela(ctx, t, s):
    FILME.quadro(ctx, s.t0 + t)
    topo_escuro(ctx)
    if SEGMENTS.index(s) == 3:
        pistoes(ctx, t)


def seg(itens, header, **kw):
    s = Seg(itens, tela, header, **kw)
    s.continuo = True
    return s


SEGMENTS = [
    seg(["Your foot can stop a two-ton car,", "using a trick only liquids can do."],
        {"title": "HOW BRAKES WORK"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["Press the pedal, and a rod pushes a small piston", "into a tube full of brake fluid."],
        {"big": "PUSH", "sub": "INTO THE MASTER CYLINDER", "color": YELLOW}, tail=0.2),
    seg(["Liquids can't be squeezed,", "so the push shoots down the lines to every wheel."],
        {"big": "PRESSURE", "sub": "SENT TO ALL FOUR WHEELS", "color": BLUE}, tail=0.2),
    seg(["At the wheel, the pistons are much bigger.", "Same pressure, bigger area, way more force."],
        {"big": "BIG PISTON", "sub": "YOUR PUSH, MULTIPLIED", "color": PINK}, tail=0.3),
    seg(["The pads clamp the spinning disc,", "and friction turns your speed into heat."],
        {"big": "FRICTION", "sub": "SPEED BECOMES HEAT", "color": RED}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Do you brake early or at the last second?", "EARLY OR LATE?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
