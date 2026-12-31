"""The anchor doesn't hold the ship by itself, the chain does (cinematic 3D). Fri 01/01/2027 17:00Z. Search: "how do ship
anchors work", median 58k, top 904k / 844k / 599k (measured 31/12).

Shots: an anchor slams into the seafloor -> the camera pulls out: the ship above is enormous -> the ship backs away laying
chain on the bottom -> close-up: a flat pull digs the flukes in -> a gust: the chain lifts like a spring and settles ->
the ship comes back over it, pulls straight up and the anchor pops out -> Quark asks.

Facts: ships pay out chain (scope) of roughly 3-7 times the depth; the part lying on the seabed keeps the pull on the
anchor horizontal, so the flukes dig in, and the sagging catenary absorbs gusts and waves. Shortening the chain makes the
pull vertical and breaks the anchor out. A large ship's anchor weighs ~10-30 t against a loaded ship of 100,000-200,000 t
(thousands to one). The chain is a real catenary here; sizes are stylised (links and anchor larger than real).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease  # noqa: E402

H, ESC, PASSO, HASTE = 48.0, 5.0, 1.72, 10.2      # fundo, altura do escovém, passo do elo, coroa -> argola


def catenaria(ax, ay, comp, a):
    """Corrente saindo da argola (ax, ay): trecho no chão + catenária de parâmetro a até y = ESC.
    Devolve (pontos a cada PASSO, x do escovém)."""
    h = ESC - ay
    s = math.sqrt(h * h + 2 * a * h)
    x = a * math.acosh(1 + h / a)
    if s > comp:                                 # corrente toda no ar: linha quase reta
        s, x = comp, math.sqrt(max(0.0, comp * comp - h * h))
        chao = 0.0
        pts = [[ax + x * i * PASSO / comp, ay + h * i * PASSO / comp] for i in range(int(comp / PASSO) + 1)]
        return pts, ax + x
    chao = comp - s
    pts = []
    for i in range(int(comp / PASSO) + 1):
        d = i * PASSO
        if d <= chao:
            pts.append([ax + d, ay])
        else:
            q = d - chao
            pts.append([ax + chao + a * math.asinh(q / a), ay + math.sqrt(a * a + q * q) - a])
    return pts, ax + chao + x


def estado(t, T, segs):
    cai = 0.95                                   # toque no fundo
    crava = T[3] + 0.5
    raj = T[4] + 0.2
    puxa = T[5] - 0.1
    solta = T[5] + segs[5].starts[1] - 0.35     # "it pops right out"
    e = {"t": t, "fov": 40, "vento": 0.0, "onda": 0.8, "sulco": 0.0, "monteX": 9.0, "cor": 0.0, "seta": 0.0,
         "setaP": [14, -H + 6], "setaA": 0.0}
    poe = []
    dig = 3.4 * ease((t - crava) / 2.4)
    ax = 9.0 * ease((t - crava) / 2.4)
    ay = -H + 0.9 - dig
    ang = math.pi / 2 * (1 - ease((t - cai - 0.05) / 0.8))
    garra = 0.12 + 0.62 * ease((t - cai - 0.4) / 0.6)
    if t < cai:
        ay = -H + 0.9 + 30 * (1 - (t + 0.35) / (cai + 0.35)) ** 1.0
        garra = 0.12
    ang += 0.12 * ease((t - crava) / 1.5) * (1 if t < puxa else 1)
    # comprimento solto e tensão
    lay = ease((t - T[1] - 0.4) / (T[2] + 2.2 - T[1]))
    comp = 45 + 82 * lay
    a = 3 + 9 * lay + 26 * ease((t - crava) / 1.6) - 10 * ease((t - crava - 2.2) / 1.0)
    if t >= raj:
        v = t - raj
        g = ease(v / 1.5) * (1 - ease((v - 2.2) / 1.5))
        a += 95 * g
        e["vento"] = ease(v / 0.4) * (1 - ease((v - 2.3) / 0.8))
        e["onda"] = 0.8 + 1.3 * g
    if t >= puxa:
        q = ease((t - puxa) / max(0.5, solta - puxa))
        comp = comp + (H - 6.0 - comp + ESC) * q
        a = a + (2.0 - a) * q
        ang = 0.12 + (math.pi / 2 - 0.12) * ease((t - solta + 0.7) / 0.7)
        w = max(0.0, t - solta)
        sobe = 24.0 * (1 - math.exp(-w / 1.3)) * ease(w / 0.5)
        ay = -H + 0.9 - dig * (1 - ease((t - solta + 0.1) / 0.35)) + sobe
        garra = 0.74 - 0.6 * ease(w / 0.6)
        poe.append({"x": ax + 2, "y": -H, "u": w / 2.2, "f": 1.5})
    if cai <= t < cai + 2.4:
        poe.append({"x": 1.0, "y": -H, "u": (t - cai) / 2.4, "f": 1.35})
    if crava < t < crava + 3.0:
        poe.append({"x": ax + 5, "y": -H, "u": ((t - crava) % 1.0) * 0.8 + 0.05, "f": 0.75})
    e["poeira"] = poe
    e["sulco"] = ease((t - crava - 0.4) / 1.8)
    e["monteX"] = ax + 4.5
    e["anc"], e["ang"], e["garra"] = [ax, ay], ang, garra
    rx, ry = ax + HASTE * math.cos(ang), ay + HASTE * math.sin(ang)
    h = ESC - ry
    if t < T[1] + 0.4:                           # caindo e tombando: corrente quase vertical
        nx = 3.0
        n = max(2, int(math.hypot(nx - rx, h) / PASSO))
        pts = [[rx + (nx - rx) * (i / n) + 3.0 * math.sin(math.pi * i / n) * ease((t - cai) / 1.5), ry + h * i / n]
               for i in range(n + 1)]
        xe = nx
    elif t >= puxa and t > solta - 0.7:
        xe0 = e_navio(solta - 0.7, T, segs, puxa, solta, crava, raj)
        xe = xe0 + (ax + 0.5 - xe0) * ease((t - solta + 0.7) / 0.7)
        n = max(2, int(math.hypot(xe - rx, h) / PASSO))
        pts = [[rx + (xe - rx) * i / n, ry + h * i / n] for i in range(n + 1)]
    else:
        base = max(ry, -H + 0.7)
        pts, xe = catenaria(rx, base if ry > -H + 0.7 else -H + 0.7, comp, a)
        q = ease((t - T[1] - 0.4) / 0.8)
        xe = 3.0 + (xe - 3.0) * q if q < 1 else xe
        if q < 1:
            fx = pts[-1][0]
            pts = [[rx + (p[0] - rx) * (xe - rx) / max(1e-3, fx - rx), p[1]] for p in pts]
        if ry < -H + 0.7:                        # primeiros elos descem até a argola enterrada
            for i in range(4):
                pts[i][1] += (ry - pts[i][1]) * (1 - i / 4)
    e["corr"] = [[round(x, 3), round(y, 3)] for x, y in pts]
    e["navio"] = [xe, 0.35 * math.sin(t * 1.3) * e["onda"], 0.006 * math.sin(t * 1.1) * e["onda"]]
    e["cor"] = ease((t - T[2] - 0.1) / 0.5) * (1 - ease((t - T[3] - 0.2) / 0.5))
    if crava - 0.3 < t < T[4]:
        e["seta"] = ease((t - crava + 0.3) / 0.4) * (1 - ease((t - T[4] + 0.5) / 0.4))
        e["setaP"] = [rx - 11, -H + 3.2]
    if t > solta - 0.8:
        e["seta"] = ease((t - solta + 0.8) / 0.4) * (1 - ease((t - solta - 0.7) / 0.4))
        e["setaP"], e["setaA"] = [rx + 6, ry - 2], math.pi / 2
    K = [(0.0, [-20, -37, 38], [0, -39, 0]),
         (cai + 0.5, [-19, -40, 38], [3, -47.5, 0]),
         (T[1] - 0.3, [-21, -39, 42], [4, -46, 0]),
         (T[1] + 1.8, [-150, -10, 205], [48, -26, 0]),
         (T[2] + 0.2, [-128, -12, 212], [56, -28, 0]),
         (T[2] + 2.0, [-40, -36, 84], [40, -48, 0]),
         (T[3] - 0.4, [-24, -38, 74], [40, -49, 0]),
         (T[3] + 0.7, [-6, -42, 46], [6, -51, 0]),
         (T[4] - 0.5, [6, -41, 46], [14, -52, 0]),
         (T[4] + 0.9, [-30, -6, 235], [92, -27, 0]),
         (T[5] - 0.4, [-12, -6, 240], [96, -27, 0]),
         (solta - 0.4, [-8, -38, 78], [15, -45, 0]),
         (solta + 0.9, [-10, -36, 76], [12, -41, 0]),
         (max(T[-1], solta + 1.5), [-24, -22, 100], [18, -30, 0])]
    e["cam"], e["alvo"] = camera(K, t)
    e["longe"] = max(50.0, 0.9 * math.dist(e["cam"], e["alvo"]))
    return e


_X = {}


def e_navio(t, T, segs, puxa, solta, crava, raj):
    """x do escovém no instante em que o navio começa a ficar em cima da âncora (para a transição)."""
    k = round(solta, 3)
    if k not in _X:
        _X[k] = estado(t - 1e-3, T, segs)["navio"][0]
    return _X[k]


P = Plano("ancora.js", estado)
P.seg(["This anchor can't hold a ship by itself.", "Not even close."],
      {"title": "THE ANCHOR LIE"}, tail=0.2, sfx=[(0, 0.9, "thud")])
P.seg(["The ship weighs thousands of times more.", "So what's really holding it?"],
      {"big": "1 VS THOUSANDS", "big_size": 80, "sub": "NOT A FAIR FIGHT", "color": PINK}, tail=0.2)
P.seg(["The chain. Crews lay out way more than they need,", "so tons of it just rest on the seafloor."],
      {"big": "IT'S THE CHAIN", "big_size": 82, "sub": "MOST OF IT LIES FLAT", "color": YELLOW}, tail=0.2)
P.seg(["That keeps the pull flat along the bottom,", "and a flat pull makes the anchor dig in deeper."],
      {"big": "IT DIGS IN", "sub": "PULLED SIDEWAYS", "color": BLUE}, tail=0.3)
P.seg(["When a gust hits, the chain lifts like a giant spring,", "then settles right back down."],
      {"big": "A GIANT SPRING", "big_size": 80, "sub": "IT SOFTENS EVERY GUST", "color": GREEN}, tail=0.3)
P.seg(["And to leave? Just pull straight up.", "It pops right out."],
      {"big": "STRAIGHT UP", "big_size": 88, "sub": "AND IT LETS GO", "color": PINK}, tail=0.6)
P.pergunta("Anchor or chain: who gets the credit?", "WHO WINS?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
