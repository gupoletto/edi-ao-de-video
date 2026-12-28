"""Why a 700-ton ball hangs inside a skyscraper (cinematic 3D). Tue 29/12/2026 20:00Z. Skyscraper slot of the agenda
("how are skyscrapers built" 84k); angle picked on 28/12 from the outlier "300 tons of water stop this tower from
swaying" (1.9M). The 09/11 video was base isolation in an earthquake; this one is wind and a tuned mass damper.

Shots (one move): fly up a tower in a storm to the ball hanging near the top -> wide: two identical towers, the left
one without the ball sways -> close: the ball lags and swings against the building -> pistons glow (motion to heat)
-> wide comparison -> Quark asks.

Physics: 2-DOF simulation. Each tower is its first mode (period 3.4 s on screen, ~7 s in reality) under
the same gusty wind; the right one carries a tuned mass damper. Mass ratio and damping are set so the peak sway is
~40 % lower, matching the real figure quoted. Drawn motion is exaggerated (stated on screen). Facts (Taipei 101): steel sphere 5.5 m wide made of 41 welded plates,
660 t (~728 US tons), hung between floors 92 and 87; cuts sway by up to ~40 %; record swing of 1 m (3.3 ft) in Typhoon
Soudelor, 8 Aug 2015.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease  # noqa: E402

DT, INI = 1 / 240, -14.0
_SIM = {}


def simular(fim):
    k = round(fim, 2)
    if k in _SIM:
        return _SIM[k]
    w = 2 * math.pi / 3.4
    mu, wd, zd, z = 0.015, w / 1.015, 0.10, 0.04      # -> pico 41 % menor com a bola (igual ao fato)
    a = va = b = vb = r = vr = 0.0      # torre sem bola; torre com bola; bola relativa à torre
    out = []
    for i in range(int((fim - INI) / DT) + 2):
        t = INI + i * DT
        f = 0.36 * math.sin(w * t) * (1 + 0.25 * math.sin(0.9 * t)) + 0.10 * math.sin(1.7 * w * t + 1)
        va += (f - 2 * z * w * va - w * w * a) * DT
        a += va * DT
        fd = 2 * zd * wd * vr + wd * wd * r         # força da bola (mola + pistões) na torre, por massa da bola
        ab = f - 2 * z * w * vb - w * w * b + mu * fd
        vb += ab * DT
        b += vb * DT
        vr += (-fd - ab) * DT
        r += vr * DT
        out.append((a, b, r, vr))
    _SIM[k] = out
    return out


def estado(t, T, segs):
    sim = simular(T[-1])
    a, b, r, vr = sim[min(len(sim) - 1, int((t - INI) / DT))]
    pa = max(abs(s[0]) for s in sim)
    pr = max(abs(s[2]) for s in sim)
    esc = 11.0 / pa                               # mesmo exagero para as duas torres
    dB = b * esc
    xb = dB * (98 / 125) ** 1.6                  # a câmera dos closes acompanha metade do balanço da torre
    K = [(0.0, [30, 6, 74], [2, 62, 0]),
         (T[0] + 2.6, [11, 98, 24], [0, 96.4, 0]),
         (T[1], [10, 98, 21], [0, 96.4, 0]),
         (T[1] + 1.7, [-13, 40, 235], [-13, 68, 0]),
         (T[2], [-13, 44, 228], [-13, 68, 0]),
         (T[2] + 1.7, [3.5, 99.5, 20], [0, 96.6, 0]),
         (T[3], [-2.5, 99.0, 19.5], [0, 96.4, 0]),
         (T[3] + 1.2, [-4.0, 95.8, 17.0], [0, 94.7, 0]),
         (T[4], [-5.0, 95.9, 16.0], [0, 94.7, 0]),
         (T[4] + 1.7, [-13, 40, 230], [-13, 68, 0]),
         (T[5], [-13, 46, 222], [-13, 68, 0]),
         (max(T[-1], T[5] + 0.1), [-13, 48, 218], [-13, 68, 0])]
    cam, alvo = camera(K, t)
    perto = max(0.0, 1 - abs(cam[2] - 18) / 40)
    seg = min(1.0, 1.3 * perto)
    cam[0] += (xb + 0.95 * r / pr) * seg     # segue a torre e metade do balanço da bola
    alvo[0] += (xb + 0.95 * r / pr) * seg
    vidro = 1 - ease((t - 1.0) / 1.2)
    if T[1] <= t < T[2] + 0.4:
        vidro = ease((t - T[1] - 0.5) / 0.9)
    elif t >= T[2] + 0.4:
        vidro = 1 - ease((t - T[2] - 0.4) / 0.9)
    return {"t": t, "fov": 40, "cam": cam, "alvo": alvo, "dA": a * esc, "dB": dB, "bola": 1.9 * r / pr,
            "vidro": vidro, "torreA": 1.0, "vento": 1 - 0.75 * perto, "escVento": 14 + 90 * (1 - perto),
            "calor": ease((t - T[3] - 0.6) / 0.6) * (1 - ease((t - T[4] - 0.2) / 0.6)) * (0.55 + 0.45 * math.sin(t * 5) ** 2)}


def rotulos(ctx, t, T):
    """Etiquetas das duas torres nos planos abertos."""
    import cairo
    for ini, fim in ((T[1] + 1.4, T[2] + 0.2), (T[4] + 1.4, T[5] + 0.1)):
        a = ease((t - ini) / 0.35) * (1 - ease((t - fim) / 0.35))
        if a <= 0.01:
            continue
        ctx.select_font_face("Poppins ExtraBold", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        ctx.set_font_size(44)
        for txt, x, cor in (("NO BALL", 372, (1.0, 0.42, 0.42)), ("WITH BALL", 690, (0.45, 1.0, 0.6))):
            w = ctx.text_extents(txt).width
            ctx.set_source_rgba(0.03, 0.05, 0.10, 0.75 * a)
            ctx.rectangle(x - w / 2 - 20, 452, w + 40, 68)
            ctx.fill()
            ctx.set_source_rgba(*cor, a)
            ctx.move_to(x - w / 2, 502)
            ctx.show_text(txt)


P = Plano("torre.js", estado, rotulos)
P.seg(["There's a seven hundred ton ball", "hanging inside this skyscraper."],
      {"title": "THE GIANT BALL"}, tail=0.3, sfx=[(0, 1.0, "whoosh")])
P.seg(["Without it, storms would rock the tower back and forth,", "enough to make people upstairs seasick."],
      {"big": "TOWERS SWAY", "sub": "MOTION EXAGGERATED", "color": PINK}, tail=0.2)
P.seg(["But the ball is so heavy, it lags behind.", "The tower leans right, and the ball swings left."],
      {"big": "IT FIGHTS BACK", "big_size": 84, "sub": "THE BALL SWINGS LATE", "color": YELLOW}, tail=0.2)
P.seg(["Giant pistons underneath turn all that motion into heat."],
      {"big": "MOTION TO HEAT", "big_size": 80, "sub": "GIANT SHOCK ABSORBERS", "color": BLUE}, tail=0.3)
P.seg(["In Taipei 101, that cuts the sway by up to forty percent.",
       "In a 2015 typhoon, its ball swung over three feet."],
      {"big": "40% LESS SWAY", "big_size": 84, "sub": "TAIPEI 101", "color": GREEN}, tail=0.5)
P.pergunta("Would you live on the top floor?", "TOP FLOOR?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
