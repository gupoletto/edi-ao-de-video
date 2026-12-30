"""A turbo runs on your car's garbage (cinematic 3D, one shot). Fri 01/01/2027 00:00Z. Search: "how does a turbo work",
median 41k (measured 29/12); the flutter sound is a comment magnet ("Why do turbos go STU-TU-TU?", 333k).

Shots: the glowing turbine wheel spinning -> exhaust drops from the engine and blasts through it -> along the shaft to
the cold wheel sucking air in -> up the pipe to the engine: bigger bang -> throttle closes: air slams back through the
wheel and flutters (synthesised sound) -> Quark asks.

Facts: exhaust gas drives a turbine wheel; a shared shaft spins the compressor wheel, which packs more air (and so more
fuel) into the cylinders. Small car turbos reach ~200,000 rpm and more. When the throttle closes without a blow-off
valve, pressurised air surges back through the compressor: that is the flutter ("compressor surge").
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
import core  # noqa: E402
from core import BLUE, GREEN, PINK, SR, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease  # noqa: E402

DT = 1 / 240
_S = {}
VOZ = 1.75      # s de narração por cima do som


def _stututu():
    """Som do refluxo: rajadas de ar cada vez mais lentas; baixas sob a voz (até VOZ s), fortes depois dela."""
    n = int(3.1 * SR)
    t = np.arange(n) / SR
    ruido = np.random.default_rng(4).standard_normal(n)
    esp = np.fft.rfft(ruido)
    f = np.fft.rfftfreq(n, 1 / SR)
    esp *= np.exp(-((f - 1100) / 900) ** 2) + 0.35 * np.exp(-((f - 320) / 160) ** 2)
    ar = np.fft.irfft(esp, n)
    ar /= np.abs(ar).max()
    fase = 15 * t - 1.3 * t * t
    rajada = np.maximum(0, np.cos(2 * np.pi * fase)) ** 2.2
    vol = np.where(t < VOZ, 0.16, 0.62 * np.exp(-np.maximum(0, t - VOZ) * 0.9)) * np.clip((n / SR - t) / 0.15, 0, 1)
    return (ar * rajada * vol).astype(np.float32)


core.SFX["stututu"] = _stututu


def ritmo(t, T, solta):
    """rpm relativo do eixo (0..1): sobe na abertura e cai quando o motorista tira o pé."""
    if t < solta:
        return 0.75 + 0.25 * ease((t - T[2]) / 2.0)
    return 1.0 - 0.55 * ease((t - solta) / 1.6)


def fases(t, T, solta):
    k = (tuple(round(x, 2) for x in T), round(solta, 2))
    if k not in _S:
        a = vai = vem = man = 0.0
        tab = []
        for i in range(int(T[-1] / DT) + 3):
            x = i * DT
            r = ritmo(x, T, solta)
            tab.append((a, vai, vem, man))
            a += 26.0 * r * DT
            vai += 0.42 * r * DT
            v = x - solta
            if v < 0:
                vem += 0.42 * r * DT
            else:                       # refluxo: o ar vai e volta em solavancos (mesmo ritmo do som)
                f = 15 * v - 1.3 * v * v
                vem += (-0.24 * np.exp(-v * 0.35) * (1 + 1.9 * np.cos(2 * np.pi * f)) * (1 - ease((v - 2.9) / 0.4)) + 0.16 * ease((v - 3.0) / 0.5)) * DT
            man += (11.0 if x < solta else 11.0 - 5.0 * ease((x - solta) / 0.8)) * DT
        _S[k] = tab
    tab = _S[k]
    return tab[min(len(tab) - 1, max(0, int(t / DT)))]


def estado(t, T, segs):
    s4 = segs[4]
    solta = T[4] + s4.starts[1]
    a, vai, vem, man = fases(t, T, solta)
    v = t - solta
    treme = 0.08 * np.exp(-max(0.0, v) * 0.7) * np.sin(2 * np.pi * (15 * v - 1.3 * v * v)) if v > 0 else 0.0
    K = [(0.0, [-8.2, 1.6, 8.0], [-3.9, 0.0, 0.0]),
         (T[1] - 0.4, [-6.6, 2.0, 13.0], [-3.6, -0.1, 0.0]),
         (T[1] + 1.2, [-4.8, 9.0, 27.0], [-3.7, 7.2, 0.0]),
         (T[2] - 0.6, [-6.2, 2.6, 17.0], [-4.0, 0.6, 0.0]),
         (T[2] + 0.9, [0.4, 1.8, 17.5], [0.0, -0.2, 0.0]),
         (T[3] - 0.8, [6.6, 2.0, 15.0], [4.0, -0.1, 0.0]),
         (T[3] + 1.0, [3.4, 14.0, 26.0], [1.6, 12.6, 0.0]),
         (T[4] - 0.2, [0.8, 14.4, 23.0], [0.3, 13.4, 0.0]),
         (solta - 0.2, [6.8, 3.4, 16.5], [4.4, 1.3, 0.0]),
         (T[5] - 0.2, [6.4, 2.6, 14.0], [4.3, 0.7, 0.0]),
         (max(T[-1], T[5] + 0.2), [3.0, 6.0, 30.0], [0.6, 4.6, 0.0])]
    cam, alvo = camera(K, t)
    cam[0] += treme
    return {"t": t, "fov": 40, "cam": [float(c) for c in cam], "alvo": alvo, "ang": float(a), "vai": float(vai),
            "vem": float(vem), "man": float(man), "quente": 1.0 - (0.65 * ease(v / 0.6) if v > 0 else 0.0),
            "ar": 0.25 + 0.75 * ease((t - T[2] - 1.0) / 1.2),
            "forca": 0.12 + 0.88 * ease((t - T[3] - 1.7) / 1.2) - (0.8 * ease(v / 0.4) if v > 0 else 0.0),
            "refluxo": (1.0 if v > 0 else 0.0) * float(np.exp(-max(0.0, v - 2.9) * 6)),
            "brT": 1 - ease((t - T[2]) / 0.6),
            "brE": ease((t - T[2] - 0.1) / 0.4) * (1 - ease((t - T[2] - 2.2) / 0.6)),
            "brC": ease((t - T[2] - 1.6) / 0.6) * (1 - ease((t - T[3] - 0.6) / 0.6))}


P = Plano("turbo.js", estado)
P.seg(["This wheel spins two hundred thousand times a minute.", "And it runs on your car's garbage."],
      {"title": "POWERED BY TRASH"}, tail=0.1, sfx=[(0, 1.0, "whoosh")])
P.seg(["Engines throw away hot exhaust.", "A turbo makes that gas blast through a wheel on its way out."],
      {"big": "HOT EXHAUST", "big_size": 86, "sub": "FREE ENERGY", "color": PINK}, tail=0.2)
P.seg(["That wheel shares a shaft with a second one,", "which sucks in fresh air and packs it into the engine."],
      {"big": "ONE SHAFT", "sub": "HOT SIDE SPINS COLD SIDE", "color": BLUE}, tail=0.2)
P.seg(["More air burns more fuel, so every bang gets bigger.", "A small engine pulls like a big one."],
      {"big": "BIGGER BANG", "big_size": 88, "sub": "MORE AIR + MORE FUEL", "color": YELLOW}, tail=0.2)
P.seg(["And when you let off the gas?", "The trapped air slams back through the wheel."],
      {"big": "THAT SOUND", "sub": "AIR FLUTTERING BACK", "color": GREEN}, tail=1.35, sfx=[(1, 0.0, "stututu")])
P.pergunta("Turbo, or no turbo?", "TURBO?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
