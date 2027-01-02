"""Movies lie: fire sprinklers don't all go off at once (cinematic 3D). Sun 03/01/2027 19:00Z. Search: "how does a fire
sprinkler work", median 22k, top 928k "Why Fire Sprinklers Don't All Go Off at Once" (measured 02/01).

Shots: movie version: every sprinkler blasting -> rewind: one trash-can fire -> close on a sprinkler: a tiny glass bulb of
red liquid holds the plug -> heat: the air bubble shrinks, the glass shatters -> the plug drops, water hits the toothed plate
and spreads -> wide: only that one is open -> Quark asks.

Facts: standard glass-bulb heads open one by one, by heat (not smoke); a red bulb is rated 155 F (68 C); the liquid expands,
absorbs the air bubble and breaks the glass. NFPA: where sprinklers operated, one head was enough in roughly three out of
four fires. (Deluge systems, used in special hazards, do open all at once.) Heads are drawn larger than real.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
import core  # noqa: E402
from core import BLUE, GREEN, PINK, SR, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease, etiqueta, projetar  # noqa: E402


def _vidro():
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    g = np.random.default_rng(11)
    a = np.zeros(n)
    for _ in range(26):
        t0, f, d = g.uniform(0, 0.16) ** 1.4, g.uniform(2600, 9000), g.uniform(18, 55)
        u = np.maximum(0, t - t0)
        a += (t >= t0) * np.sin(2 * np.pi * f * u) * np.exp(-u * d) * g.uniform(0.3, 1)
    a += g.standard_normal(n) * np.exp(-t * 70) * 1.5
    return (0.5 * a / np.abs(a).max()).astype(np.float32)


def _agua(dur=2.6, vol=0.20):
    n = int(dur * SR)
    t = np.arange(n) / SR
    esp = np.fft.rfft(np.random.default_rng(3).standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    esp *= 1 / (1 + (f / 2600) ** 2) * (f > 250)
    a = np.fft.irfft(esp, n)
    return (vol * a / np.abs(a).max() * np.minimum(1, t / 0.08) * np.clip((dur - t) / 0.9, 0, 1)).astype(np.float32)


core.SFX["vidro"] = _vidro
core.SFX["agua"] = _agua


def estado(t, T, segs):
    corta = T[0] + segs[0].starts[1] - 0.05               # "In real life..." -> volta ao começo
    boom = T[2] + segs[2].starts[1] + 2.7                # "...and shatters the glass"
    e = {"t": t, "fov": 40, "fogo": 1.0, "fumaca": 0.6, "temp": 0.0, "bolha": 1.0, "quebra": -1.0, "agua": 0.0, "todos": 0.0,
         "sinal": 0.0}
    if t < corta:
        e["todos"], e["fogo"] = 1.0, 0.75
        q = t / corta
        e["cam"], e["alvo"] = [7 - 5 * q, -15 + 1.5 * q, 47 - 4 * q], [0, -11.5, 0]
        return e
    e["temp"] = ease((t - T[2] - 0.6) / (boom - T[2] - 0.6))
    e["bolha"] = 1 - ease((t - T[2] - 1.0) / (boom - T[2] - 1.35))
    e["quebra"] = t - boom if t >= boom else -1.0
    e["agua"] = ease((t - boom - 0.02) / 0.25)
    e["fogo"] = 1.0 - 0.97 * ease((t - boom - 1.0) / 2.8)
    e["fumaca"] = 0.6 + 0.4 * ease((t - T[1]) / 2) - 0.8 * ease((t - boom - 1.5) / 2.5)
    e["fumaca"] = max(0.0, e["fumaca"]) * (1 - 0.86 * ease((t - T[1] - 0.2) / 0.8) * (1 - ease((t - T[3] - 1.2) / 1.0)))
    e["sinal"] = ease((t - T[4] - 0.5) / 0.4) * (0.75 + 0.25 * np.sin(t * 5))
    e["sinal"] = float(e["sinal"])
    K = [(corta, [1.5, -14.5, 44], [0, -12.0, 2]),
         (T[1] - 0.3, [0.5, -12, 34], [0, -9.5, 3]),
         (T[1] + 1.5, [-2.2, -2.6, 11.5], [0, -1.9, 4]),
         (T[2] - 0.2, [-1.4, -2.0, 10.6], [0, -1.75, 4]),
         (boom - 0.1, [0.6, -1.9, 9.6], [0, -1.75, 4]),
         (boom + 0.7, [1.0, -3.0, 12.5], [0, -2.3, 4]),
         (T[3] + 1.5, [1.6, -4.4, 15], [0, -3.3, 4]),
         (T[3] + 3.2, [3, -13, 40], [0, -11.0, 3]),
         (T[4] + 0.9, [5, -14, 46], [0, -10.5, 0]),
         (max(T[-1], T[4] + 2), [-4, -14, 46], [0, -10.5, 0])]
    e["cam"], e["alvo"] = camera(K, t)
    return e


def rotulos(ctx, t, T):
    e = estado(t, T, P.segs)

    def marca(p, txt, cor, a, tam=40):
        x, y = projetar(e["cam"], e["alvo"], 40, p)
        etiqueta(ctx, txt, x, y, cor, a, tam)
    corta = T[0] + P.segs[0].starts[1] - 0.05
    marca([0, -9.5, 0], "MOVIE VERSION", (1.0, 0.86, 0.3), ease(t / 0.15) * (1 if t < corta else 0), 46)
    boom = T[2] + P.segs[2].starts[1] + 2.7
    f = 72 + 83 * ease((t - T[2] - 0.4) / (boom - T[2] - 0.5))
    a = ease((t - T[2] - 0.2) / 0.3) * (1 - ease((t - boom - 0.5) / 0.3))
    if a > 0.01:
        etiqueta(ctx, f"{f:.0f}°F", 760, 560, (1.0, 0.45, 0.35) if f > 150 else (1.0, 0.86, 0.3), a, 60)
    for x in (-7.4, 7.4):
        marca([x, -4.0, 4], "CLOSED", (0.45, 1.0, 0.65), ease((t - T[4] - 0.6) / 0.3) * (1 - ease((t - T[5] + 0.1) / 0.2)), 36)


P = Plano("sprinkler.js", estado, rotulos)
P.seg(["In movies, one fire sets off every sprinkler.", "In real life, only one of these opens."],
      {"title": "MOVIES LIE"}, tail=0.2, sfx=[(0, 0.0, "agua"), (1, 0.0, "whoosh")])
P.seg(["Each one is plugged by a tiny glass bulb,", "filled with red liquid."],
      {"big": "A GLASS BULB", "big_size": 90, "sub": "HOLDING BACK THE WATER", "color": PINK}, tail=0.3)
P.seg(["Smoke won't set it off, only heat.", "At a hundred and fifty-five degrees, the liquid swells and shatters the glass."],
      {"big": "ONLY HEAT", "sub": "NOT SMOKE", "color": YELLOW}, tail=0.3, sfx=[(1, 2.7, "vidro"), (1, 2.8, "agua")])
P.seg(["The plug drops, the water blasts out,", "and this little toothed plate spreads it over the fire."],
      {"big": "WATER!", "sub": "THE PLATE SPREADS IT", "color": BLUE}, tail=0.3, sfx=[(0, 0.0, "agua")])
P.seg(["The others never got hot enough, so they stay shut.", "And most of the time, one is all it takes."],
      {"big": "JUST ONE", "sub": "USUALLY ENOUGH", "color": GREEN}, tail=0.3)
P.pergunta("Did the movies fool you?", "FOOLED?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
