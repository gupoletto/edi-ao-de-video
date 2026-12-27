"""How does a jet engine start? (cinematic 3D). Mon 28/12/2026 20:00Z. Search: "how does a jet engine start", median
91k (measured 27/12). New angle on the turbofan (05/11 was "suck, squeeze, bang, blow"); reuses cenas3d/turbina.js
with the new ground mode.

Shots (continuous camera): airliner at the gate, the APU in the tail lights up (heat shimmer) -> camera follows the
bleed air through the duct from the tail along the belly and wing to the engine -> engine cut open: the starter
spins the core faster and faster, no fuel yet (core-speed readout 0 -> ~25 %) -> fuel + igniters: light-off, the
core glows and the flow takes off -> the engine accelerates to idle on its own, the starter disengages, the duct
goes quiet, camera pulls back -> Quark asks.

Facts: airliners start their engines with compressed (bleed) air from the APU, a small gas-turbine engine in the tail
cone; the air drives an air-turbine starter geared to the high-pressure spool (N2). Fuel and igniters come on at
roughly 20-25 % N2 ("about a quarter speed"); the starter cuts out around 50 % N2 and the engine settles at idle
(~60 % N2).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

E = (3.4, -2.55, 6.6)
DT = 1 / 120


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def tempos(segs):
    return [s.t0 for s in segs] + [segs[-1].t0 + segs[-1].dur]


def orbita(ang, dist, alt, alvo):
    return [alvo[0] + math.sin(ang) * dist, alvo[1] + alt, alvo[2] + math.cos(ang) * dist]


def n2(t, T):
    """Rotação do núcleo (% N2)."""
    if t < T[2] + 0.3:
        return 0.0
    if t < T[3]:
        return 24.0 * ease((t - T[2] - 0.3) / (T[3] - T[2] - 0.3))
    if t < T[4]:
        return 24.0 + 10.0 * ease((t - T[3]) / (T[4] - T[3]))
    return 34.0 + 26.0 * ease((t - T[4]) / 2.6)


_ANG = {}


def angulos(t, T):
    key = tuple(round(x, 3) for x in T)
    if key not in _ANG:
        hp = fan = 0.0
        tab = []
        for i in range(int(T[-1] / DT) + 2):
            n = n2(i * DT, T)
            hp += 14.5 * n / 60 * DT
            fan += 6.9 * min(1.0, max(0.0, (n - 12) / 48)) * DT
            tab.append((hp, fan))
        _ANG[key] = tab
    tab = _ANG[key]
    return tab[min(len(tab) - 1, int(t / DT))]


def estado(t, segs):
    T = tempos(segs)
    hp, fan = angulos(t, T)
    n = n2(t, T)
    perto = [E[0] + 0.5, E[1] + 0.2, E[2]]
    e = {"t": t, "fov": 36, "nuvem": 0.0, "rolagem": 0.0, "solo": 1, "fan": fan, "lp": fan, "hp": hp,
         "corte": 0.0, "fogo": 0.0, "ate": -4.2, "bypass": 0.0, "nucleo": 0.0, "destaque": "", "pulso": 0.0,
         "apu": ease(t / 0.5) * (1 - ease((t - T[5] + 0.2) / 0.8)), "ar": 0.0, "arFase": 0.45 * t, "n2": n}
    if t >= T[1]:
        e["ar"] = ease((t - T[1] - 0.4) / (T[2] - T[1] - 0.6))
    if t >= T[4]:
        e["ar"] *= 1 - ease((t - T[4] - 1.2) / 0.8)
    if T[2] <= t:
        e["corte"] = ease((t - T[2] - 0.2) / 1.0) * (1 - ease((t - T[4] - 2.6) / 1.2))
        e["nucleo"] = 0.35 * ease((t - T[2] - 0.6) / 1.0)
        e["destaque"], e["pulso"] = "comp", 0.6 + 0.4 * math.sin(t * 6)
    if t >= T[3]:
        lo = T[3] + 1.3   # light-off
        e["fogo"] = ease((t - lo) / 0.5)
        e["nucleo"] = 0.35 + 0.65 * ease((t - lo) / 0.8)
        e["destaque"] = "" if t > lo else "comp"
    if t >= T[4]:
        e["bypass"] = ease((t - T[4] - 0.3) / 1.2)
        e["destaque"] = ""
    fx = -14 + (E[0] + 0.4 + 14) * (e["ar"] if T[1] <= t < T[2] + 0.5 else (0 if t < T[1] else 1))
    frente = [fx, -1.1, 1.9 + 3.5 * (fx + 14) / (E[0] + 14.4)]
    K = [(0.0, [-48, 10, 42], [-8, -2.5, 0]),
         (T[1], [-30, 5, 26], [-12, -1.0, 0])]
    if T[1] <= t < T[2] + 1.4:
        if t < T[1] + 0.8:
            q = ease((t - T[1]) / 0.8)
            cam = mistura(K[1][1], [frente[0] + 4, frente[1] - 1.9, frente[2] + 27], q)
            alvo = mistura(K[1][2], frente, q)
        elif t < T[2]:
            cam, alvo = [frente[0] + 4, frente[1] - 1.9, frente[2] + 27], frente
        else:
            q = ease((t - T[2]) / 1.4)
            cam = mistura([frente[0] + 4, frente[1] - 1.9, frente[2] + 27], orbita(1.0, 13, -1.9, perto), q)
            alvo = mistura(frente, perto, q)
    elif t < T[1]:
        q = ease(t / T[1])
        cam, alvo = mistura(K[0][1], K[1][1], q), mistura(K[0][2], K[1][2], q)
    elif t < T[4] + 1.0:
        u = (t - T[2] - 1.4) / max(0.1, T[4] + 1.0 - T[2] - 1.4)
        cam, alvo = orbita(1.0 - 0.45 * ease(u), 13 - 1.2 * ease(u), -1.9, perto), perto
    else:
        q = ease((t - T[4] - 1.0) / 2.8)
        cam = mistura(orbita(0.55, 11.8, -1.9, perto), [-22, 4, 36], q)
        alvo = mistura(perto, [2, -1.8, 0], q)
    e["cam"], e["alvo"] = cam, alvo
    return e


FILME = tres.Filme("turbina.js", estado)


def topo_escuro(ctx):
    import cairo
    g = cairo.LinearGradient(0, 0, 0, 470)
    g.add_color_stop_rgba(0, 0.02, 0.04, 0.10, 0.5)
    g.add_color_stop_rgba(1, 0.02, 0.04, 0.10, 0.0)
    ctx.rectangle(0, 0, 1080, 470)
    ctx.set_source(g)
    ctx.fill()


def leitura(ctx, n, alfa):
    """Contador de rotação do núcleo (canto esquerdo, abaixo do cabeçalho)."""
    import cairo
    if alfa <= 0.01:
        return
    ctx.save()
    ctx.set_source_rgba(0.03, 0.05, 0.10, 0.62 * alfa)
    ctx.rectangle(110, 500, 330, 150)
    ctx.fill()
    ctx.select_font_face("Poppins SemiBold", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(30)
    ctx.set_source_rgba(0.75, 0.86, 1.0, alfa)
    ctx.move_to(132, 540)
    ctx.show_text("CORE SPEED")
    ctx.select_font_face("Poppins ExtraBold", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(84)
    cor = (1.0, 0.85, 0.25) if n < 24.5 else (1.0, 0.55, 0.2) if n < 50 else (0.3, 0.9, 0.5)
    ctx.set_source_rgba(*cor, alfa)
    ctx.move_to(130, 628)
    ctx.show_text(f"{n:.0f}%")
    ctx.restore()


def tela(ctx, t, s):
    tt = s.t0 + t
    FILME.quadro(ctx, tt)
    topo_escuro(ctx)
    T = tempos(SEGMENTS)
    alfa = ease((tt - T[2] - 0.5) / 0.4) * (1 - ease((tt - T[5] + 0.6) / 0.4))
    leitura(ctx, n2(tt, T), alfa)


def seg(itens, header, **kw):
    s = Seg(itens, tela, header, **kw)
    s.continuo = True
    return s


SEGMENTS = [
    seg(["A jet engine can't start itself.", "It needs help from a tiny second engine."],
        {"title": "HOW JET ENGINES START"}, tail=0.1, sfx=[(0, 1.0, "whoosh")]),
    seg(["Hidden in the tail is the APU, a little jet engine.",
         "It blasts compressed air through a pipe to the engine."],
        {"big": "THE APU", "sub": "A TINY JET IN THE TAIL", "color": YELLOW}, tail=0.2),
    seg(["That air spins a starter, which turns the engine's core", "faster and faster, with no fuel yet."],
        {"big": "SPIN FIRST", "sub": "NO FUEL YET", "color": BLUE}, tail=0.2),
    seg(["At about a quarter speed, fuel sprays in and the igniters spark.", "Light-off!"],
        {"big": "LIGHT-OFF", "sub": "FUEL + SPARK", "color": PINK}, tail=0.3),
    seg(["Now it spins itself up to idle, the starter lets go,", "and the APU can rest."],
        {"big": "ON ITS OWN", "sub": "STARTER OFF", "color": GREEN}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Ever noticed the little engine in the tail?", "SPOTTED IT?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
