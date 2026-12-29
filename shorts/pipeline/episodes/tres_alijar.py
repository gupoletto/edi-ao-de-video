"""Why planes dump tons of fuel in midair (cinematic 3D). Wed 30/12/2026 20:00Z. Search: "why do planes dump fuel",
median 31k (measured 29/12; top 10.8M). Aviation twists are the channel's best recent topic (jet engine start: 978 in
13 h).

Shots: long-haul jet over a sea of clouds with fuel mist streaming from the wings -> wings turn see-through: tanks full
of fuel -> weight readout vs landing limit -> close on a nozzle, tanks draining -> smaller jets have no such system and
fly holding loops -> landing -> Quark asks.

Facts (Boeing 777-300ER): max take-off weight ~351 t (775,000 lb), max landing weight ~251 t (554,000 lb), so about
100 t apart; tanks hold ~145 t of fuel, mostly in the wings; jettison rate ~2-2.5 t per minute. Dumped at altitude
(guidance: above ~5,000-6,000 ft) most of the fuel evaporates before reaching the ground. Single-aisle jets such as the
737 and A320 cannot dump fuel and burn it off in holding patterns when needed. An overweight landing is possible in an
emergency, but it requires an inspection, so the script says "heavier than it's allowed to land".
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease, mistura  # noqa: E402

YP = -160
BASE = 6.15        # altura do centro da fuselagem com o trem no chão


def peso(t, T):
    """Toneladas americanas mostradas (mil lb / 2): 387 -> 277."""
    return 387 - 110 * ease((t - T[2] - 2.6) / (T[4] - T[2] - 3.0))


def estado(t, T, segs):
    s4 = segs[4]
    pousa = T[4] + s4.starts[1] - 0.1           # "Then they land." -> plano do pouso
    e = {"t": t, "fov": 40, "pos": [0, 0.5 * math.sin(t * 0.8), 0], "rumo": 0.0, "rola": 0.03 * math.sin(t * 0.7),
         "arfa": 0.03, "fan": 26 * t, "trem": 0.0, "roda": 0.0, "nuv": 95 * t, "chao": 0.0, "volta": 0.0, "ovalU": 0.0,
         "ovalR": 0.0, "fumaca": -1.0, "toqueX": 0.0}
    e["raiox"] = ease((t - T[1] - 0.3) / 0.7) * (1 - ease((t - T[4] + 0.6) / 0.5))
    e["jorro"] = (1 - ease((t - T[1] - 0.1) / 0.8)) if t < T[3] - 0.4 else ease((t - T[3] + 0.4) / 0.7)
    e["nivel"] = 1 - 0.72 * ease((t - T[3]) / (T[4] - T[3]))
    if t < T[4]:
        K = [(0.0, [-118, 24, 40], [-18, -3, 3]),
             (T[1] - 0.5, [-86, 30, 62], [-16, -3, 6]),
             (T[1] + 1.5, [-4, 84, 50], [-2, 0, 4]),
             (T[2], [2, 80, 46], [-2, 0, 4]),
             (T[2] + 1.4, [78, 13, 62], [3, -5, 0]),
             (T[3] - 0.3, [72, 11, 66], [3, -5, 0]),
             (T[3] + 1.5, [-46, 13, 46], [-14, -1.5, 23]),
             (T[4], [-62, 17, 56], [-16, -2.5, 21])]
        e["cam"], e["alvo"] = camera(K, t)
    else:
        # jato em espera sobre o aeroporto, depois o pouso
        u = t - T[4]
        e.update(chao=1.0, jorro=0.0, nivel=0.28, raiox=0.0, volta=1.0, ovalU=0.10 + 0.13 * u, ovalR=0.10 + 0.13 * u,
                 rola=0.30, arfa=0.0)
        q = ease(u / 3.5)
        e["cam"], e["alvo"] = mistura([-90, 400, 560], [70, 380, 580], q), [14, -25, 0]
        if t >= pousa:
            v = t - pousa
            toque = 1.15
            x = -150 + 72 * v - 3.5 * max(0.0, v - toque) ** 2
            y = YP + BASE + 0.25 + 9.5 * max(0.0, 1 - v / toque) ** 1.4
            e.update(volta=0.0, pos=[x, y, 0], rumo=0.0, rola=0.0, arfa=0.075 * (1 - ease((v - toque - 0.1) / 1.2)), trem=1.0,
                     roda=0.0 if v < toque else 60 * (v - toque), fumaca=v - toque, toqueX=-150 + 72 * toque)
            e["cam"] = [x + 100 - 8 * v, YP + 13 + 1.5 * v, 92]
            e["alvo"] = [x + 2, YP + 4.5, 0]
    return e


def balanca(ctx, t, T):
    """Peso atual x limite de pouso (toneladas curtas)."""
    import cairo
    a = ease((t - T[2] - 0.7) / 0.4) * (1 - ease((t - T[4] + 0.35) / 0.3))
    if a <= 0.01:
        return
    p, lim = peso(t, T), 277
    ok = p <= lim + 0.6
    x, y, w = 130, 480, 700
    ctx.set_source_rgba(0.03, 0.05, 0.10, 0.72 * a)
    ctx.rectangle(x - 24, y - 14, w + 48, 172)
    ctx.fill()
    ctx.select_font_face("Poppins SemiBold", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(32)
    ctx.set_source_rgba(0.82, 0.89, 1.0, a)
    ctx.move_to(x, y + 26)
    ctx.show_text("PLANE WEIGHT")
    ctx.select_font_face("Poppins ExtraBold", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(56)
    cor = (0.35, 0.95, 0.55) if ok else (1.0, 0.45, 0.40)
    ctx.set_source_rgba(*cor, a)
    txt = f"{p:.0f} TONS"
    ctx.move_to(x + w - ctx.text_extents(txt).x_advance, y + 38)
    ctx.show_text(txt)
    ctx.set_source_rgba(1, 1, 1, 0.22 * a)
    ctx.rectangle(x, y + 62, w, 30)
    ctx.fill()
    ctx.set_source_rgba(*cor, a)
    ctx.rectangle(x, y + 62, w * p / 400, 30)
    ctx.fill()
    xl = x + w * lim / 400
    ctx.set_source_rgba(1, 1, 1, a)
    ctx.rectangle(xl - 3, y + 52, 6, 50)
    ctx.fill()
    ctx.select_font_face("Poppins SemiBold", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(30)
    rot = "LANDING LIMIT: 277"
    ctx.move_to(xl - ctx.text_extents(rot).width / 2, y + 138)
    ctx.show_text(rot)


P = Plano("alijar.js", estado, balanca)
P.seg(["This plane is pouring tons of fuel into the sky.", "On purpose."],
      {"title": "WHY WASTE FUEL?"}, tail=0.2, sfx=[(0, 1.0, "whoosh")])
P.seg(["A long flight starts with over a hundred tons of fuel,", "hidden inside the wings."],
      {"big": "100+ TONS", "sub": "THE WINGS ARE FUEL TANKS", "color": YELLOW}, tail=0.2)
P.seg(["But if it has to turn back early,", "it's a hundred tons heavier than it's allowed to land."],
      {"big": "TOO HEAVY", "sub": "TO LAND", "color": PINK}, tail=0.3)
P.seg(["So pumps blast it out near the wingtips, two tons a minute.", "Up high, most of it evaporates before it hits the ground."],
      {"big": "2 TONS A MINUTE", "big_size": 78, "sub": "IT TURNS INTO MIST", "color": BLUE}, tail=0.3)
P.seg(["Smaller jets can't even do that. They fly in circles, burning it off.", "Then, they finally land."],
      {"big": "OR FLY CIRCLES", "big_size": 80, "sub": "SMALLER JETS", "color": GREEN}, tail=0.9)
P.pergunta("Would you stay calm on board?", "STAY CALM?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
