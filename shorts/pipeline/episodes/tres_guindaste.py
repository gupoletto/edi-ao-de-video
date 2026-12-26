"""How does a tower crane build itself taller? (cinematic 3D). Mon 28/12/2026 00:00Z. Search: "how do tower cranes
work", median 176k (measured 26/12) — mega-build series (tunnels, railway, carrier).

Shots (continuous camera, no hard cut at 5 s): low-angle wide of a tower crane next to a rising concrete building,
the jib slewing while a red mast section rises on the hook -> the section parks on the climbing frame's rail ->
the hydraulic jack pushes the climbing frame and the whole top (slewing unit, jib, counter-jib) up one section,
opening a gap -> the section slides into the gap and the bolts flash -> fast-forward: cycle after cycle while the
building rises, camera pulls back -> Quark asks.

Facts: top-climbing tower cranes raise themselves with a climbing frame (climbing cage) and a hydraulic cylinder that
lifts the upper part of the crane by one mast section; the crane lifts the new mast section itself, it is rolled in
on the climbing frame's rail and bolted. Mast sections are a few meters tall (here 3 m).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

H = 3.0
N0 = 7
XP = -2.3          # x da seção estacionada (e do carrinho)
PER = 1.8          # ciclo acelerado (s)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def tempos(segs):
    return [s.t0 for s in segs] + [segs[-1].t0 + segs[-1].dur]


def guindaste(t, T):
    """n, vao, giro, carrinho, secao, gancho, parafusos, andares"""
    sec = {"v": True, "x": XP, "y": 0.0, "z": 0.0}
    if t < T[4]:
        n = N0
        yM = 1.0 + n * H
        park = yM - H - 0.07
        giro, car, vao, gancho, par = 0.0, XP, 0.0, None, 0.0
        if t < T[1]:
            giro = 0.6 * (1 - ease(t / T[1]))
            car = -4.2
            y = 0.3 + (park - 4.0 - 0.3) * (t / T[1])
            sec.update(x=car * math.cos(giro), y=y, z=-car * math.sin(giro))
        elif t < T[2]:
            d = T[2] - T[1]
            u = (t - T[1]) / d
            car = -4.2 + (XP + 4.2) * ease((u - 0.35) / 0.35)
            y = park - 4.0 + 4.4 * ease(u / 0.4) - 0.4 * ease((u - 0.72) / 0.25)
            sec.update(x=car, y=y)
        elif t < T[3]:
            vao = H * ease((t - T[2] - 0.3) / (T[3] - T[2] - 0.6))
            sec.update(y=park + vao)
        else:
            d = T[4] - T[3]
            u = t - T[3]
            vao = H
            sec.update(x=XP * (1 - ease(u / 1.6)), y=yM)
            gancho = yM + H + 1.6 + 5 * ease(u / 1.2)
            par = max(0.0, min(1.0, (u - 1.6) / 0.3)) * (1 - max(0.0, min(1.0, (u - d + 0.3) / 0.3)))
        return N0, vao, giro, car, sec, gancho, par, 6.0
    # ciclos acelerados
    c = (t - T[4]) / PER
    k = int(c)
    f = c - k
    n = N0 + 1 + k
    yM = 1.0 + n * H
    park = yM - H - 0.07
    vao, gancho, par = 0.0, None, 0.0
    if f < 0.25:
        sec.update(y=park - 8 * (1 - ease(f / 0.25)))
    elif f < 0.55:
        vao = H * ease((f - 0.25) / 0.3)
        sec.update(y=park + vao)
    elif f < 0.8:
        vao = H
        sec.update(x=XP * (1 - ease((f - 0.55) / 0.25)), y=yM)
        gancho = yM + H + 1.6 + 4 * ease((f - 0.55) / 0.2)
    else:
        vao = H
        sec.update(x=0.0, y=yM)
        gancho = yM + H + 5.6
        par = 1.0 - ease((f - 0.9) / 0.1)
    return n, vao, 0.0, XP, sec, gancho, par, 6.0 + 0.95 * c


def estado(t, segs):
    T = tempos(segs)
    n, vao, giro, car, sec, gancho, par, andares = guindaste(t, T)
    yM = 1.0 + n * H
    K = [(0.0, lambda y: [20, 2.5, 30], lambda y: [-3, 17, 0]),
         (T[1], lambda y: [16, y - 6, 22], lambda y: [-2, y - 3, 0]),
         (T[1] + 1.2, lambda y: [-4, y, 23], lambda y: [-1.4, y - 1.5, 0]),
         (T[2], lambda y: [-4, y, 23], lambda y: [-1.4, y - 1.5, 0]),
         (T[2] + 1.0, lambda y: [8, y + 2, 21], lambda y: [-0.6, y + 0.5, 0]),
         (T[3], lambda y: [8, y + 2, 21], lambda y: [-0.6, y + 0.5, 0]),
         (T[3] + 1.0, lambda y: [-9, y + 3, 18], lambda y: [-0.8, y + 1, 0]),
         (T[4], lambda y: [-9, y + 3, 18], lambda y: [-0.8, y + 1, 0]),
         (T[4] + 2.5, lambda y: [22, 0.55 * y, 50], lambda y: [-3, 0.62 * y, 0]),
         (max(T[-1], T[4] + 2.6), lambda y: [25, 0.55 * y + 2, 56], lambda y: [-3, 0.62 * y, 0])]
    i = next((j for j in range(1, len(K)) if t < K[j][0]), len(K) - 1)
    (ta, ca, aa), (tb, cb, ab) = K[i - 1], K[i]
    q = ease((t - ta) / max(1e-6, tb - ta))
    return {"t": t, "fov": 40, "n": n, "vao": vao, "giro": giro, "carrinho": car, "secao": sec, "gancho": gancho,
            "parafusos": par, "andares": andares, "cam": mistura(ca(yM), cb(yM), q), "alvo": mistura(aa(yM), ab(yM), q)}


FILME = tres.Filme("guindaste.js", estado)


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
    seg(["Tower cranes build the tallest buildings on Earth.", "So how does the crane keep getting taller?"],
        {"title": "TOWER CRANES"}, tail=0.1, sfx=[(0, 1.0, "whoosh")]),
    seg(["First, it lifts a new piece of its own tower,", "and parks it right beside the top."],
        {"big": "ITS OWN PIECE", "big_size": 80, "sub": "THE RED SECTION", "color": PINK}, tail=0.2),
    seg(["Then a hydraulic jack pushes the whole top of the crane up,", "opening a gap in the tower."],
        {"big": "JACK IT UP", "sub": "A GAP OPENS", "color": BLUE}, tail=0.2),
    seg(["The new piece slides into the gap and gets bolted in.", "The crane is one section taller."],
        {"big": "SLIDE IN + BOLT", "big_size": 76, "sub": "+1 SECTION", "color": YELLOW}, tail=0.2),
    seg(["Repeat, piece after piece,", "and the crane climbs as the building rises."],
        {"big": "IT CLIMBS ITSELF", "big_size": 76, "sub": "PIECE BY PIECE", "color": GREEN}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("So how do they get it back down?", "GETTING DOWN?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
