"""Your key doesn't open the lock, it just moves five pins (cinematic 3D, one shot). Sat 02/01/2027 00:00Z (Fri evening
in the US). Search: "how does a lock work", median 32k, top 1.0M / 950k / 500k (measured 31/12).

Shots: a padlock swallows the key -> the brass turns to a cutaway: five pins -> key out, pins jam the cylinder -> each
pin is two pieces, cut at a different height -> key in, the pins dance and every cut lines up -> the cylinder turns, the
steel balls drop in and the shackle pops -> a key with one wrong tooth: stuck -> Quark asks.

Facts: pin tumbler lock: spring-loaded driver pins cross the shear line and block the plug; the right key lifts each key
pin so every split sits exactly at the shear line. Depth steps on common keys are ~0.4-0.6 mm (Schlage 0.015 in, Kwikset
0.023 in). Ball-locking padlocks release the shackle when the cam turns. No picking or bypass is shown.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease  # noqa: E402


def estado(t, T, segs):
    s0, s4 = segs[0], segs[4]
    raio = T[0] + s0.starts[1] - 0.25           # "It just moves..." -> corpo em corte
    errada = T[5]
    e = {"t": t, "fov": 40, "rot": 0.0, "arco": 0.0, "errada": 0, "linha": 0.0, "ok": 0.0, "alerta": 0.0, "abre": 0.0}
    e["capa"] = 1 - ease((t - raio) / 0.6)
    e["frente"] = 0.0
    entra = T[3] + 0.15
    if t < T[1] - 0.3:
        d = 11.0 * (1 - ease((t + 0.25) / 1.25))
    elif t < entra:
        d = 13.0 * ease((t - T[1] + 0.3) / 0.9)
        d = 60.0 if d > 12.9 else d
    else:
        d = 13.0 * (1 - ease((t - entra) / 2.5))
    e["d"] = d
    e["linha"] = ease((t - T[1] - 0.8) / 0.4) * (1 - ease((t - T[4] - 0.4) / 0.4))
    e["ok"] = ease((t - entra - 2.4) / 0.25)
    e["abre"] = ease((t - T[2] - 0.5) / 0.5) * (1 - ease((t - T[3] + 0.4) / 0.35))
    gira = T[4] + 0.7
    e["frente"] = ease((t - T[4] - 0.2) / 0.4)
    e["rot"] = math.pi / 2 * ease((t - gira) / 0.9)
    q = (t - gira - 0.95) / 0.35
    e["arco"] = 0.0 if q < 0 else min(1.0, 1 - math.exp(-5 * q) * math.cos(9 * q))
    if T[1] + 0.9 < t < T[2] - 0.2:             # sem chave: tenta girar e trava
        e["rot"] = 0.035 * abs(math.sin((t - T[1] - 0.9) * 13)) * ease((t - T[1] - 0.9) / 0.3)
    if t >= errada:
        v = t - errada
        e.update(errada=1, d=6.0 * (1 - ease(v / 0.7)), arco=0.0, frente=0.0, ok=0.0, linha=ease((v - 0.3) / 0.3),
                 alerta=ease((v - 0.75) / 0.25) * (0.7 + 0.3 * math.sin(v * 12)),
                 rot=0.035 * abs(math.sin(max(0.0, v - 0.9) * 13)))
    K = [(0.0, [-13, 9, 45], [0, 6.0, 0]),
         (T[1] - 0.6, [-7, 8.0, 34], [0.6, 7.0, 0]),
         (T[1] + 0.8, [-4, 6.0, 26], [1.7, 4.0, 0]),
         (T[2] - 0.3, [-3, 5.6, 24.5], [1.8, 3.9, 0]),
         (T[2] + 0.9, [0.5, 5.0, 20.5], [2.4, 3.9, 0]),
         (T[3] - 0.3, [2.0, 5.0, 20.5], [2.4, 3.9, 0]),
         (T[3] + 1.0, [-3, 5.0, 25], [1.4, 3.6, 0]),
         (T[4] - 0.3, [-4, 5.0, 24], [1.5, 3.8, 0]),
         (gira + 0.8, [-9, 11.0, 47], [0, 8.6, 0]),
         (T[5] - 0.02, [-7, 11.0, 46], [0, 8.8, 0])]
    if t < errada:
        e["cam"], e["alvo"] = camera(K, t)
    else:
        fim = max(T[-1], T[6] + 0.3)
        e["cam"], e["alvo"] = camera([(errada, [-3, 5.0, 25], [1.6, 3.8, 0]), (T[6] - 0.2, [0.5, 5.0, 17], [2.1, 4.0, 0]),
                                      (fim, [-7, 9.0, 40], [0, 7.0, 0])], t)
    return e


P = Plano("cadeado.js", estado)
P.seg(["Your key doesn't really open this lock.", "It just moves five tiny pins out of the way."],
      {"title": "NOT THE KEY"}, tail=0.1, sfx=[(0, 0.5, "tick"), (1, 0.0, "whoosh")])
P.seg(["Without a key, springs jam those pins", "right through the cylinder, so it can't turn."],
      {"big": "JAMMED", "sub": "FIVE PINS IN THE WAY", "color": PINK}, tail=0.2)
P.seg(["But every pin is cut in two,", "each one at a different spot."],
      {"big": "CUT IN TWO", "sub": "BLUE + RED", "color": YELLOW}, tail=0.3)
P.seg(["Slide in the key, and its teeth push every pin", "until all five cuts line up."],
      {"big": "ALL 5 LINE UP", "big_size": 86, "sub": "WATCH THE LINE", "color": BLUE}, tail=0.3)
P.seg(["Now nothing's in the way, and the whole thing turns."],
      {"big": "IT TURNS", "sub": "CLICK", "color": GREEN}, tail=0.5, sfx=[(0, 1.65, "thud")])
P.seg(["One tooth off by half a millimeter, and it's stuck."],
      {"big": "WRONG KEY", "sub": "OFF BY A HAIR", "color": PINK}, tail=0.5)
P.pergunta("How many keys do you carry?", "HOW MANY?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
