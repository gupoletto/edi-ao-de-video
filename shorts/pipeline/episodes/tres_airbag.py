"""How do airbags work? (cinematic 3D, slow-motion crash test). Thu 24/12/2026 (00:00Z slot). Search: "how airbags
work", median 29k (measured 23/12); #10-style safety what-if that pairs with the car-in-water video.

Shots: a test car with a yellow crash dummy rushes at a concrete barrier -> impact in slow motion, the front crumples
and the crash sensor fires (flash) -> the bag bursts out of the wheel hub (gas) -> stopwatch: ~30 ms, a blink takes
~100 ms -> the dummy sinks into the bag as it deflates through its vents -> Quark asks.

Facts:
- crash sensors (accelerometers) detect the sudden deceleration and the control unit fires an igniter in the inflator;
  a propellant (historically sodium azide, today mostly guanidine nitrate based or stored gas hybrids) produces gas
  that fills the bag;
- frontal airbags inflate in roughly 20-30 milliseconds after the trigger, with the bag fabric moving at up to about
  200 mph (~320 km/h); a human blink lasts about 100-150 ms;
- the bag deflates through vent holes as the occupant presses into it, so it cushions instead of bouncing them back.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

V = 8.0
X_CONTATO = 3.7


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
    tc = segs[1].t0 + 0.5
    tau = t - tc
    x = X_CONTATO - V * (-tau) if tau < 0 else X_CONTATO + 0.6 * ease(tau / 0.6)
    e = {"t": t, "fov": 40, "carro": {"x": x}, "amassa": ease(tau / 0.6) if tau > 0 else 0.0, "corpo": 0.0, "bolsa": 0.0,
         "murcha": 0.0, "flash": 0.0, "gas": 0.0}
    if 0.4 < tau < 1.2:
        e["flash"] = max(0.0, 1 - abs(tau - 0.6) / 0.4)
    t2, t3, t4 = segs[2].t0, segs[3].t0, segs[4].t0
    if t >= t2:
        e["bolsa"] = ease((t - t2 - 0.3) / 1.0)
        e["gas"] = max(0.0, 1 - abs(t - t2 - 1.0) / 1.0)
    if t >= t3:
        e["corpo"] = 0.55 * ease((t - t3 - 0.3) / 1.6)
    if t >= t4:
        e["murcha"] = ease((t - t4 - 0.4) / 2.0)
        e["corpo"] = 0.55 + 0.12 * ease((t - t4 - 0.4) / 2.0)
    if k == 0:
        q = ease(lt / d)
        e["cam"] = mistura([x - 7, 3.0, 9], [x + 1.5, 2.2, 7], q)
        e["alvo"] = [x + 1.5, 1.0, 0.2]
    elif k == 1:
        q = ease(lt / 1.0)
        e["cam"] = mistura([x + 1.5, 2.2, 7], [5.0, 1.8, 5.2], q)
        e["alvo"] = mistura([x + 1.5, 1.0, 0.2], [5.4, 1.0, 0.2], q)
    elif k == 2:
        q = ease(lt / 1.0)
        e["cam"] = mistura([5.0, 1.8, 5.2], [x + 0.7, 1.7, 3.8], q)
        e["alvo"] = mistura([5.4, 1.0, 0.2], [x + 0.2, 1.15, 0.35], q)
    elif k == 3:
        q = ease(lt / d)
        e["cam"] = mistura([x + 0.7, 1.7, 3.8], [x + 0.3, 1.6, 3.5], q)
        e["alvo"] = [x + 0.05, 1.2, 0.35]
    elif k == 4:
        q = ease(lt / d)
        e["cam"] = mistura([x + 0.3, 1.6, 3.5], [x - 0.3, 1.8, 4.0], q)
        e["alvo"] = [x + 0.05, 1.2, 0.35]
    else:
        q = ease(lt / 2.0)
        e["cam"] = mistura([x - 0.3, 1.8, 4.0], [x - 3, 2.6, 8], q)
        e["alvo"] = mistura([x + 0.05, 1.2, 0.35], [x + 0.8, 1.0, 0.2], q)
    return e


FILME = tres.Filme("airbag.js", estado)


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
    i = SEGMENTS.index(s)
    if i == 2:
        anim.contador(ctx, t - 0.3, 540, 560, 30, dur=1.0, size=120, cor=(1.0, 0.85, 0.3), sufixo=" MS")


def seg(itens, header, **kw):
    s = Seg(itens, tela, header, **kw)
    s.continuo = True
    return s


SEGMENTS = [
    seg(["Your airbag opens faster than you can blink.", "Here's a crash, in slow motion."],
        {"title": "HOW AIRBAGS WORK"}, tail=0.2, sfx=[(0, 1.0, "whoosh")]),
    seg(["When the car hits, a sensor feels it stop suddenly,", "and fires a tiny charge."],
        {"big": "SENSOR", "sub": "FEELS THE SUDDEN STOP", "color": PINK}, tail=0.2),
    seg(["The chemicals turn into gas instantly,", "and the bag bursts out at up to 200 miles per hour."],
        {"big": "200 MPH", "sub": "GAS FILLS THE BAG", "color": YELLOW}, tail=0.2),
    seg(["All of that in about thirty milliseconds.", "A blink takes about a hundred."],
        {"big": "30 MS vs BLINK", "big_size": 80, "sub": "A BLINK IS ~100 MS", "color": BLUE}, tail=0.2),
    seg(["Then it deflates through tiny holes,", "so your head sinks into a cushion, not a hard balloon."],
        {"big": "IT DEFLATES", "sub": "SOFT LANDING", "color": GREEN}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Have you ever seen an airbag go off?", "EVER SEEN ONE?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
