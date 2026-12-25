"""How do airplanes fly? (cinematic 3D: takeoff + wind-tunnel wing). Sat 26/12/2026 prime slot. Search: "how do
airplanes fly", median 954k (measured 25/12).

Shots: an airliner thunders down the runway -> wind tunnel: the wing section is curved and tilted a few degrees into
the wind -> the air (dots) speeds up over the top (blue = fast, low pressure) and slows underneath (red = high
pressure) -> the wing throws air downward and the air pushes the wing up: lift -> back on the runway: more speed,
more lift, it rotates and lifts off -> Quark asks.

Facts:
- lift comes from the wing turning the airflow downward; equivalently, the pressure over the upper surface is lower
  than under the lower surface (faster flow on top). The flow in the animation is a real potential-flow solution
  (Joukowski airfoil, Kutta condition, angle of attack 8 degrees): ~1.3x freestream over the top, ~0.8x underneath;
  the upper air reaches the trailing edge first, so the "equal transit time" story is false;
- a narrow-body airliner weighs roughly 40-79 t at takeoff (A320 / 737 class), "about 70 tons" when loaded;
- typical rotation speeds for these jets are ~140-150 knots, about 160-170 mph ("about 160 miles per hour").
"""
import bisect
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fluxo_asa  # noqa: E402
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

ALFA = math.radians(8)
LINHAS = [y for y in [-1.9, -1.55, -1.25, -1.0, -0.8, -0.62, -0.45, -0.25, 0.0, 0.3, 0.6, 0.95, 1.3, 1.7]]
DELTA, RITMO = 0.33, 1.7
_TR = {}


def trajs():
    if not _TR:
        for y in LINHAS:
            tr = fluxo_asa.trajetoria(y, ALFA, x0=-6.5, x1=6.5, dt=0.02)
            _TR[y] = ([p[0] for p in tr], tr)
    return _TR


def pontos(t):
    out = []
    for j, (y, (ts, tr)) in enumerate(trajs().items()):
        dur = ts[-1]
        n = int(dur / DELTA)
        for k in range(n):
            age = (t * RITMO + k * DELTA + j * 0.11) % dur
            i = bisect.bisect_left(ts, age)
            if i >= len(tr):
                continue
            _, x, yy, v = tr[i]
            out.append([round(x, 3), round(yy, 3), round(v, 2)])
    return out


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def seg_de(t, segs):
    k = next(i for i, s in enumerate(segs) if t < s.t0 + s.dur or i == len(segs) - 1)
    return k, t - segs[k].t0


def estado_aviao(t, segs):
    k, lt = seg_de(t, segs)
    e = {"t": t, "fov": 38, "trem": 1.0, "hidr": 0.0, "falha": 0.0, "trava": 1.0, "fumaca": -1, "toqueX": 0}
    if k <= 1:
        tt = t
        x = 380 + 55 * tt + 1.2 * tt * tt
        e.update(pos=[x, 0, 0], pitch=0.0, roda=x / 0.6)
        e["cam"] = [535, 2.0, 30]
        e["alvo"] = [x + 4, 4.5, 0]
    else:
        t4 = segs[4].t0
        tt = max(0.0, t - t4)
        x = 1250 + 72 * tt + 1.5 * tt * tt
        rot = ease((tt - 1.6) / 1.4)
        y = max(0.0, (tt - 2.8)) ** 2 * 1.6 + max(0.0, tt - 2.8) * 4
        e.update(pos=[x, y, 0], pitch=0.17 * rot, roda=x / 0.6)
        e["cam"] = [x - 26, 4 + y * 0.5, 52]
        e["alvo"] = [x + 6, 5 + y, 0]
    return e


def estado_asa(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    e = {"t": t, "fov": 40, "alfa": ALFA, "pts": [], "fluxo": 0.0, "pressao": 0.0, "sust": 0.0, "down": 0.0}
    if k == 1:
        e["alfa"] = ALFA * ease((lt - 1.2) / 1.2)
        e["cam"] = mistura([4, 3.6, 14], [0.8, 2.5, 12.5], ease(lt / d))
        e["alvo"] = [0.0, 2.1, 0]
    elif k == 2:
        e["fluxo"] = ease(lt / 0.5)
        e["pressao"] = ease((lt - 1.6) / 0.8)
        e["pts"] = pontos(t)
        e["cam"] = mistura([0.8, 2.5, 12.5], [0.6, 2.3, 12.8], ease(lt / d))
        e["alvo"] = [0.0, 2.1, 0]
    elif k == 3:
        e["fluxo"] = 1.0
        e["pressao"] = 0.6
        e["sust"] = ease((lt - 1.4) / 0.6)
        e["down"] = ease((lt - 0.2) / 0.6)
        e["pts"] = pontos(t)
        e["cam"] = mistura([0.6, 2.3, 12.8], [1.2, 2.9, 13.5], ease(lt / d))
        e["alvo"] = [0.1, 2.4, 0]
    else:
        e["cam"] = [1.2, 2.9, 13.5]
        e["alvo"] = [0.1, 2.4, 0]
    return e


FA = tres.Filme("aviao.js", estado_aviao)
FB = tres.Filme("asa.js", estado_asa)
FILME = FA


def topo_escuro(ctx):
    import cairo
    g = cairo.LinearGradient(0, 0, 0, 470)
    g.add_color_stop_rgba(0, 0.02, 0.04, 0.10, 0.55)
    g.add_color_stop_rgba(1, 0.02, 0.04, 0.10, 0.0)
    ctx.rectangle(0, 0, 1080, 470)
    ctx.set_source(g)
    ctx.fill()


def tela(ctx, t, s):
    i = SEGMENTS.index(s)
    (FB if i in (1, 2, 3) else FA).quadro(ctx, s.t0 + t)
    topo_escuro(ctx)


def seg(itens, header, **kw):
    s = Seg(itens, tela, header, **kw)
    s.continuo = True
    return s


SEGMENTS = [
    seg(["This plane weighs about seventy tons.", "So how does it get off the ground?"],
        {"title": "HOW PLANES FLY"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["It's all in the wing: curved on top,", "and tilted up a few degrees into the wind."],
        {"big": "SHAPE + TILT", "sub": "THE WING MEETS THE AIR AT AN ANGLE", "color": YELLOW}, tail=0.2),
    seg(["Air rushing over the top speeds up, and its pressure drops.", "Underneath, it slows down and pushes harder."],
        {"big": "LOW ON TOP", "sub": "BLUE = FAST · RED = SLOW", "color": BLUE}, tail=0.2),
    seg(["The wing throws tons of air downward,", "and the air pushes the wing up. That's lift."],
        {"big": "LIFT", "sub": "AIR DOWN, WING UP", "color": GREEN}, tail=0.2),
    seg(["More speed means more lift.", "At about 160 miles per hour, it's enough to fly."],
        {"big": "160 MPH", "sub": "ENOUGH LIFT TO TAKE OFF", "color": PINK}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Window seat or aisle seat?", "WINDOW OR AISLE?",
                                fundo=lambda ctx, t, s: FA.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FA.renderizar(segs, total)
    FB.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
