"""How does car suspension work? (cinematic 3D). Sat 26/12/2026 15:00Z. Search: "how car suspension works", median
157k (measured 25/12) — car-mechanics series (gearbox 426, clutch 545 views).

Shots: a car rolls over a speed bump: the wheels jump, the body barely moves -> the spring squeezes and soaks up the
hit -> with a spring alone the car keeps bouncing -> cut-away shock absorber: oil forced through small holes in the
piston turns the bounce into heat -> series of bumps, flat body -> Quark asks.

Physics: quarter-car model per axle (body 300 kg, wheel 40 kg, spring 22 kN/m, damper 2.2 kN·s/m ~ 0.43 damping
ratio, tyre 180 kN/m), bump 11 cm high, 1 m long, at 50 km/h; spring-only case uses a near-zero damper. Motion is
drawn 2.5x to be visible (body 6x in the spring-only shot). Facts: coil springs store the bump energy; hydraulic dampers force oil through valves /
orifices in the piston, dissipating energy as heat.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

XR = [1.45, -1.45]
V, H, W = 14.0, 0.11, 0.5
MB, MW, K, KT = 300.0, 40.0, 22000.0, 180000.0
EXAG = 2.5
DT = 0.0005


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def seg_de(t, segs):
    k = next(i for i, s in enumerate(segs) if t < s.t0 + s.dur or i == len(segs) - 1)
    return k, t - segs[k].t0


def estrada(x, tau, bumps):
    h = 0.0
    for tb in bumps:
        xb = XR[0] + V * (tb - tau)
        d = x - xb
        if abs(d) < W:
            h += H * math.cos(math.pi * d / (2 * W)) ** 2
    return h


# por trecho: (amortecimento, ritmo do tempo, instantes em que a lombada chega na roda dianteira, amortecedor visível)
CFG = {0: (2200, 1.0, [1.0], 1), 1: (2200, 0.5, [0.9], 0), 2: (40, 1.0, [0.6], 0), 3: (2200, 0.22, [0.25], 1),
       4: (2200, 1.0, [0.6, 1.6, 2.4, 3.3, 4.1], 1), 5: (2200, 1.0, [0.4, 1.3], 1)}
_SIM = {}


def simular(k, dur):
    if k in _SIM:
        return _SIM[k]
    c, rate, bumps, _ = CFG[k]
    T = dur * rate + 0.5
    n = int(T / DT)
    est = [[0.0, 0.0, 0.0, 0.0] for _ in XR]   # zb, vb, zw, vw
    out = []
    passo = int(round((1 / 120) / DT))
    for s in range(n):
        tau = s * DT
        reg = []
        for i, x in enumerate(XR):
            zb, vb, zw, vw = est[i]
            r = estrada(x, tau, bumps)
            fs = K * (zb - zw) + c * (vb - vw)
            ab = -fs / MB
            aw = (fs - KT * (zw - r)) / MW
            vb += ab * DT; vw += aw * DT; zb += vb * DT; zw += vw * DT
            est[i] = [zb, vb, zw, vw]
            reg.append((zb, zw, vb - vw))
        if s % passo == 0:
            out.append((tau, reg))
    _SIM[k] = (out, 1 / 120)
    return _SIM[k]


def estado(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    c, rate, bumps, amort = CFG[k]
    sim, h = simular(k, d)
    tau = lt * rate
    _, reg = sim[min(len(sim) - 1, int(tau / h))]
    zbF, zwF, rvF = reg[0]
    zbR, zwR, _ = reg[1]
    eb = 6.0 if k == 2 else EXAG   # só a mola: exagero maior para o quique ficar legível
    corpo = eb * (zbF + zbR) / 2
    incl = eb * (zbF - zbR) / (XR[0] - XR[1])
    lomb = [XR[0] + V * (tb - tau) for tb in bumps]
    e = {"t": t, "fov": 40, "corpo": corpo, "incl": incl, "rodas": [EXAG * zwF, EXAG * zwR], "giro": V * tau / 0.36,
         "lomb": lomb, "oleo": max(-1.0, min(1.0, rvF * 1.5)), "corte": 0.0, "amort": amort}
    VG = [9.0, 1.9, 5.6]          # visão geral 3/4 frontal
    AG = [0.2, 0.75, 0.6]
    MO = [3.1, 1.05, 4.9]         # perto da roda dianteira
    AM = [1.45, 0.8, 1.2]
    CO = [2.15, 0.9, 3.1]         # amortecedor em corte
    AC = [1.45, 0.68, 1.34]
    if k == 0:
        e["cam"] = mistura([10.5, 2.3, 6.8], VG, ease(lt / d))
        e["alvo"] = AG
    elif k == 1:
        q = ease(lt / 1.0)
        e["cam"], e["alvo"] = mistura(VG, MO, q), mistura(AG, AM, q)
    elif k == 2:
        q = ease(lt / 0.8)
        e["cam"], e["alvo"] = mistura(MO, VG, q), mistura(AM, AG, q)
    elif k == 3:
        e["corte"] = ease(lt / 0.6)
        q = ease(lt / 1.0)
        e["cam"], e["alvo"] = mistura(VG, CO, q), mistura(AG, AC, q)
    else:
        q = ease((t - segs[4].t0) / 1.6)
        e["cam"], e["alvo"] = mistura(CO, VG, q), mistura(AC, AG, q)
        e["corte"] = 1 - q
    return e


FILME = tres.Filme("suspensao.js", estado)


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
    seg(["Your car hits a speed bump at thirty miles an hour,", "and you barely feel it. Here's why."],
        {"title": "CAR SUSPENSION"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["Each wheel sits on a big spring.", "The bump squeezes it, and the spring soaks up the hit."],
        {"big": "THE SPRING", "sub": "TAKES THE HIT", "color": PINK}, tail=0.2),
    seg(["But a spring alone keeps bouncing,", "like a car on a pogo stick."],
        {"big": "BOING BOING", "sub": "SPRING ONLY", "color": YELLOW}, tail=0.2),
    seg(["So next to it sits a shock absorber.", "Oil gets forced through tiny holes, turning the bounce into heat."],
        {"big": "SHOCK ABSORBER", "big_size": 76, "sub": "OIL THROUGH TINY HOLES", "color": BLUE}, tail=0.2),
    seg(["The spring takes the hit, the shock stops the bounce.", "The wheels move, the car stays flat."],
        {"big": "SMOOTH RIDE", "sub": "SPRING + SHOCK", "color": GREEN}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Does your car feel every bump?", "EVERY BUMP?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
