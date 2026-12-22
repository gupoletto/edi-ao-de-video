"""Why do steel ships float? (cinematic 3D, glass tank). Wed 23/12/2026. Search: "how do ships float" (#5 of the
week's top 10, 164k in the 30-day measure; 13k on 22/12), angle from the week's research: "how does a steel ship
float".

Shots: in a glass tank a solid steel cube drops and sinks while a hollow hull made of the same amount of steel floats
-> the cube on the bottom (steel ~8x denser than water) -> the water each one pushes aside lights up blue (small for
the cube, big for the hull) -> the hull is pushed up and released: it sinks until buoyancy equals weight (arrows) ->
containers are loaded, it sits lower, down to the painted load line -> Quark asks.

Facts:
- steel density ~7,850 kg/m3, about 7.85x water (8x rounded); a solid steel block sinks;
- Archimedes: a floating body sinks until the weight of the water it displaces equals its own weight;
- shaped into a hollow hull, the same steel displaces far more water before the rim goes under, so it floats; in the
  model the cube (1.15 m side, 1.52 m3) and the hull walls (4 cm) use the same volume of steel, and the hull floats
  with a draft of ~0.83 of its 1.4 m height (computed: 1.52 x 7.85 / (6 x 2.4));
- ships carry a load line (Plimsoll mark) showing the deepest they may legally be loaded; big ships displace well over
  100,000 tonnes (large tankers, aircraft carriers).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

DT = 1 / 60
Y0, AREA = 3.0, 60.0
HL, HW, HH, C = 6.0, 2.4, 1.4, 1.15
V_ACO = C ** 3
M_CASCO = V_ACO * 7.85
M_CONT = 0.9
CONTS = [(-1.9, -0.55), (-1.9, 0.55), (0.0, -0.55), (0.0, 0.55), (1.9, -0.55), (1.9, 0.55)]
CUBO_X = -3.6


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def seg_de(t, segs):
    k = next(i for i, s in enumerate(segs) if t < s.t0 + s.dur or i == len(segs) - 1)
    return k, t - segs[k].t0


_CACHE = {}


def simular(segs):
    chave = tuple(round(s.t0, 3) for s in segs)
    if chave in _CACHE:
        return _CACHE[chave]
    total = segs[-1].t0 + segs[-1].dur + 1
    t_casco = 1.4                                  # casco solto no S0
    t_empurra = segs[3].t0 + 0.3                   # S3: casco erguido
    t_solta = segs[3].t0 + 1.1
    t_cont = [segs[4].t0 + 0.4 + 0.42 * i for i in range(6)]
    cy, cv = 6.0, 0.0                              # cubo (fundo do cubo)
    hy, hv = 6.5, 0.0                              # casco (fundo do casco)
    out = []
    t = 0.0
    while t < total:
        agua = Y0
        # cubo: queda livre, depois afunda devagar até o chão
        if cy > 0:
            if cy > agua:
                cv -= 9.8 * DT
            else:
                cv += (-2.6 - cv) * min(1.0, 6 * DT)
            cy = max(0.0, cy + cv * DT)
        sub_c = max(0.0, min(C, agua - cy))
        # casco: massa (com contêineres que já pousaram)
        n = sum(1 for tc in t_cont if t >= tc + 0.55)
        m = M_CASCO + n * M_CONT
        if t < t_casco:
            hy, hv = 6.5, 0.0
        elif t_empurra <= t < t_solta:
            alvo = agua - 0.25
            hy += (alvo - hy) * min(1.0, 5 * DT)
            hv = 0.0
        else:
            calado = max(0.0, min(HH, agua - hy))
            if hy > agua:
                a = -9.8
            else:
                a = 9.8 * (calado * HL * HW - m) / m - 1.6 * hv
            hv += a * DT
            hy += hv * DT
        calado = max(0.0, min(HH, agua - hy))
        agua = Y0 + (sub_c * C * C + calado * HL * HW) / AREA
        conts = []
        for i, tc in enumerate(t_cont):
            if t < tc:
                conts.append(None)
                continue
            x, z = CONTS[i]
            pouso = hy + 0.04 + 0.275
            y = max(pouso, pouso + 3.2 - 0.5 * 9.8 * (t - tc) ** 2)
            conts.append([x, y, z])
        peso = m
        empuxo = max(0.05, calado * HL * HW)
        out.append({"agua": agua, "cubo": [cy, sub_c], "casco": hy, "conts": conts, "k": min(2.5, peso / empuxo),
                    "cv": cv})
        t += DT
    _CACHE.clear()
    _CACHE[chave] = out
    return out


def estado(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    f = simular(segs)
    s = f[min(len(f) - 1, int(t / DT))]
    cy = s["cubo"][0]
    e = {"t": t, "fov": 40, "agua": s["agua"], "cubo": {"x": CUBO_X, "y": cy, "rot": 0.25 * min(1.0, max(0.0, 6 - cy) / 6)},
         "casco": {"y": s["casco"], "rot": 0.0}, "desloc": 0.0, "setas": 0.0, "setaK": 1.0, "conts": s["conts"],
         "respingo": None}
    # respingos: cubo e casco tocando a água
    for tx, x in ((0.78, CUBO_X), (1.4 + 0.52, 2.4)):
        if 0 < t - tx < 0.9:
            e["respingo"] = {"x": x, "y": Y0, "k": (t - tx) / 0.9}
    if k == 0:
        q = ease(lt / d)
        e["cam"] = mistura([3, 15, 30], [1.5, 12.5, 26], q)
        e["alvo"] = [0.8, 1.8, 0]
    elif k == 1:
        q = ease(lt / 1.2)
        e["cam"] = mistura([1.5, 12.5, 26], [-1.2, 5.0, 8.0], q)
        e["alvo"] = mistura([0.8, 1.8, 0], [CUBO_X, 0.6, 0], q)
    elif k == 2:
        e["desloc"] = ease((lt - 0.5) / 0.8)
        q = ease(lt / 1.4)
        e["cam"] = mistura([-1.2, 5.0, 8.0], [1.0, 12.5, 26], q)
        e["alvo"] = mistura([CUBO_X, 0.6, 0], [0.8, 1.6, 0], q)
    elif k == 3:
        e["setas"] = ease((lt - 0.4) / 0.5)
        e["setaK"] = s["k"]
        e["desloc"] = 0.6
        q = ease(lt / 1.2)
        e["cam"] = mistura([1.0, 12.5, 26], [4.0, 8.0, 17], q)
        e["alvo"] = mistura([0.8, 1.6, 0], [2.4, 3.0, 0], q)
    elif k == 4:
        q = ease(lt / 1.2)
        e["cam"] = mistura([4.0, 8.0, 17], [4.5, 10, 16], q)
        e["alvo"] = mistura([2.4, 3.0, 0], [2.4, 2.8, 0], q)
    else:
        q = ease(lt / 2.0)
        e["cam"] = mistura([4.5, 10, 16], [1.0, 13, 27], q)
        e["alvo"] = mistura([2.4, 2.8, 0], [0.8, 2.2, 0], q)
    return e


FILME = tres.Filme("navio.js", estado)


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
    seg(["A steel cube sinks instantly.", "The same steel, shaped like a ship, floats. Why?"],
        {"title": "WHY STEEL SHIPS FLOAT"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["Steel is about eight times heavier than water,", "so a solid block goes straight to the bottom."],
        {"big": "8X HEAVIER", "sub": "THAN THE SAME AMOUNT OF WATER", "color": PINK}, tail=0.2),
    seg(["But spread that steel into a hollow shell,", "and it pushes aside way more water."],
        {"big": "PUSHED-ASIDE WATER", "big_size": 70, "sub": "SMALL CUBE vs BIG HULL", "color": BLUE}, tail=0.2),
    seg(["It sinks only until that water weighs", "as much as the whole ship. Then the water holds it up."],
        {"big": "ARCHIMEDES", "sub": "WATER'S PUSH = SHIP'S WEIGHT", "color": YELLOW}, tail=0.2),
    seg(["Load it up, and it sits lower.", "That's why ships have a line painted on the side: sink past it, and you're overloaded."],
        {"big": "LOAD LINE", "sub": "HOW DEEP IT'S ALLOWED TO SIT", "color": GREEN}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("What's the heaviest thing you've seen float?", "HEAVIEST FLOAT?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
