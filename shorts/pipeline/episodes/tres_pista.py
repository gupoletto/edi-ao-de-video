"""This runway is built to break on purpose (cinematic 3D). Sun 03/01/2027 00:00Z (Saturday evening in the US). Search: "how
do planes stop on the runway", median 40k; "He Built a Runway That Breaks on Purpose" 1.05M, "The Tower Says Go. The
Runway Says Stop." 1.08M (measured 01/01).

Shots: a jet plows into the block bed past the runway, concrete flying -> rewind: the jet runs out of runway, highway and
river ahead -> close on the bed: a block lifts out, full of air bubbles -> wheels crush through the blocks -> the jet stops
short of the highway -> Quark asks.

Facts: EMAS (engineered materials arresting system): a bed of crushable, lightweight cellular cement or foamed-glass
blocks past the runway end; tires crush it and lose energy. Standard beds are designed to stop aircraft entering at up to
70 knots (~80 mph). FAA: installed at about 70 US airports and has stopped more than 20 overrunning aircraft safely; the
crushed blocks are replaced afterwards. Block height here ~1 m is exaggerated (real beds are up to ~0.5-0.75 m deep).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease, etiqueta, projetar, topo_escuro  # noqa: E402

DT = 0.05
_TR = {}


def corrida(nome, t0, x0, v0, freio, dur, antes=0.0):
    """Posições do avião: velocidade constante até a roda do nariz (x + 23) entrar no leito, depois freio (m/s²)."""
    k = (nome, round(t0, 2), round(x0, 1))
    if k not in _TR:
        x, v, xs = x0, v0, []
        for _ in range(int(dur / DT) + 2):
            xs.append(round(x, 3))
            d = x + 23
            a = freio * (0.35 + 0.65 * ease((x - 2) / 8)) if d > 0 else antes
            v = max(0.0, v - a * DT)
            x += v * DT
        _TR[k] = {"t0": round(t0, 3), "dt": DT, "xs": xs}
    return _TR[k]


def em(tr, t):
    u = max(0.0, min(len(tr["xs"]) - 1.001, (t - tr["t0"]) / tr["dt"]))
    i = int(u)
    return tr["xs"][i] + (tr["xs"][i + 1] - tr["xs"][i]) * (u - i)


def vel(tr, t):
    return (em(tr, t + 0.05) - em(tr, t - 0.05)) / 0.1


def estado(t, T, segs):
    corta = T[1]
    entra = T[3] + 0.35                        # roda do nariz toca o leito
    if t < corta:
        tr = corrida("a", -0.4, -38.0, 27.0, 5.2, T[1] + 1.5)
    else:
        tr = corrida("b", corta, -23.0 - 33.0 * (entra - corta), 33.0, 6.1, T[-1] - corta + 3)
    x, v = em(tr, t), vel(tr, t)
    dentro = ease((x + 24) / 4) * min(1.0, v / 12)
    e = {"t": t, "fov": 40, "x": x, "traj": tr, "roda": (x / 0.7) % (2 * math.pi), "fan": 14 * t,
         "sobe": 0.10 * dentro * math.sin(t * 31) * math.sin(t * 13 + 1), "arfa": -0.012 * dentro + 0.005 * dentro * math.sin(t * 27),
         "corte": 0.0, "marca": 0.5 + 0.5 * math.sin(t * 7), "freio": 0.0}
    if t < corta:
        q = ease(t / corta)
        e["cam"] = [x + 60 - 6 * q, 6.5 + 5.5 * q, 25 - 1 * q]
        e["alvo"] = [x + 20 - 5 * q, 0.6 - 0.8 * q, 0]
        return e
    e["corte"] = ease((t - T[2] - 0.7) / 0.7) * (1 - ease((t - T[3] + 0.25) / 0.3))
    e["freio"] = ease((t - T[1] - 0.8) / 0.5)
    xe = em(tr, entra)
    if t < T[3] - 0.1:
        K = [(T[1], [em(tr, T[1]) - 62, 30, 38], [em(tr, T[1]) + 45, -6, 0]),
             (T[1] + 1.9, [em(tr, T[1] + 1.9) - 40, 42, 46], [em(tr, T[1] + 1.9) + 120, -4, 0]),
             (T[2] - 0.6, [-62, 40, 48], [120, -8, 0]),
             (T[2] + 1.0, [39, 7.6, 32.5], [30.2, 2.0, 19.5]),
             (T[3] - 0.1, [37.6, 6.6, 29.6], [30.4, 2.1, 19.8])]
        e["cam"], e["alvo"] = camera(K, t)
        return e
    f = T[4] + segs[4].starts[1] - 0.2 if len(segs[4].starts) > 1 else T[4] + 2
    u = t - T[3] + 0.1
    # roda do nariz de perto, depois o trem principal, depois o avião inteiro parando antes da rodovia
    a_cam, a_alvo = [x + 42, 8.0, 13.0], [x + 20.5, -0.8, 0]
    b_cam, b_alvo = [x - 36, 11.5, 21], [x - 1.0, -1.5, 0.5]
    c_cam, c_alvo = [x - 62, 40, 72], [x + 34, -8, -4]
    q1, q2 = (1.0 if u > 1.25 else 0.0), ease((t - T[4] - 0.1) / 1.6)
    cam = [p + (q - p) * q1 for p, q in zip(a_cam, b_cam)]
    alvo = [p + (q - p) * q1 for p, q in zip(a_alvo, b_alvo)]
    e["cam"] = [p + (q - p) * q2 for p, q in zip(cam, c_cam)]
    e["alvo"] = [p + (q - p) * q2 for p, q in zip(alvo, c_alvo)]
    g = ease((t - f) / 3.0)
    e["cam"] = [e["cam"][0] + 6 * g, e["cam"][1] - 3 * g, e["cam"][2] - 5 * g]
    return e


def painel(ctx, t, T):
    """Velocidade do avião durante a parada (mph)."""
    topo_escuro(ctx, 0.35)
    e = estado(t, T, P.segs)
    a = ease((t - T[3] - 0.3) / 0.3) * (1 - ease((t - T[5] + 0.2) / 0.2))
    mph = vel(e["traj"], t) * 2.237
    if a > 0.01:
        cor = (0.45, 1.0, 0.6) if mph < 1 else (1.0, 0.86, 0.3)
        etiqueta(ctx, f"{mph:.0f} MPH", 540, 470, cor, a, 64)
    b = ease((t - T[1] - 1.9) / 0.3) * (1 - ease((t - T[2] + 0.3) / 0.3))
    for p, txt in (([129 + 46, 3, 0], "HIGHWAY"), ([129 + 150, 3, -10], "RIVER")):
        x, y = projetar(e["cam"], e["alvo"], 40, p)
        etiqueta(ctx, txt, x, y, (1.0, 0.55, 0.5), b, 38)


P = Plano("pista.js", estado, painel)
P.seg(["This runway is built to break.", "On purpose."],
      {"title": "BUILT TO BREAK"}, tail=0.5, sfx=[(0, 0.1, "thud"), (0, 0.5, "whoosh")])
P.seg(["If a landing goes wrong, a jet can run out of runway.", "And past the end, there might be a highway."],
      {"big": "OUT OF RUNWAY", "big_size": 84, "sub": "THEN WHAT?", "color": PINK}, tail=0.2)
P.seg(["So the last stretch is covered in concrete blocks,", "pumped full of air bubbles."],
      {"big": "FULL OF AIR", "sub": "CONCRETE THAT CRUSHES", "color": BLUE}, tail=0.5)
P.seg(["The wheels smash right through them,", "like a bike hitting deep sand."],
      {"big": "IT GRABS THE JET", "big_size": 78, "sub": "WATCH THE SPEED", "color": YELLOW}, tail=0.3, sfx=[(0, 0.3, "thud")])
P.seg(["In seconds, the whole jet stops.", "In the US, it's already saved more than twenty planes."],
      {"big": "20+ PLANES SAVED", "big_size": 76, "sub": "AND EVERYONE ON BOARD", "color": GREEN}, tail=0.3)
P.pergunta("Crash, or perfect stop?", "YOUR CALL")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
