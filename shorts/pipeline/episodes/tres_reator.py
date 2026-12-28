"""A nuclear reactor just boils water (cinematic 3D, one continuous shot). Wed 30/12/2026 00:00Z. Search: "how does a
nuclear reactor work", median 46k (measured 26/12). First nuclear video of the channel.

Shots: blue-glowing core seen from above -> chain reaction, atom by atom -> pressurised water at ~600 F that does not
boil -> steam generator, turbine, generator -> control rods drop and the glow fades -> Quark asks.

Facts (pressurised-water reactor): core outlet water ~325 C (~617 F) at ~155 bar, so it stays liquid; it heats a
separate loop in the steam generator, whose steam drives the turbine. U-235 fission releases 2-3 neutrons (~2.4 on
average; drawn as 3). In a scram the control rods drop in ~2-4 s and stop the chain reaction (decay heat remains and
still needs cooling, so we only claim the chain reaction stops). The blue light is Cherenkov radiation.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import BLUE, GREEN, PINK, YELLOW, render  # noqa: E402
from plano import Plano, camera, ease  # noqa: E402


def estado(t, T, segs):
    s4 = segs[4]
    queda = T[4] + s4.starts[1] + 0.35          # "Rods drop in..."
    barras = min(1.0, max(0.0, (t - queda) / 0.9)) ** 2
    apaga = ease((t - queda - 0.5) / 1.6)
    rot = 0.0
    if t > T[3]:
        rot = 7.0 * (t - T[3]) + 2.0
    v = ease((t - T[2] - 2.0) / 1.5)
    K = [(0.0, [2.6, 11.5, 5.0], [0, 3.4, 0.2]),
         (T[1], [0.3, 4.6, 11.5], [0, 3.6, 0]),
         (T[1] + 1.1, [0.08, 3.25, 6.9], [0.05, 2.98, 1.6]),
         (T[2], [0.12, 3.25, 6.6], [0.08, 2.98, 1.6]),
         (T[2] + 1.4, [1.6, 4.8, 17.5], [1.2, 3.5, 0]),
         (T[3], [2.4, 4.8, 17.0], [1.9, 3.5, 0]),
         (T[3] + 1.2, [7.0, 5.6, 14.0], [7.0, 4.4, 0]),
         (T[3] + (T[4] - T[3]) * 0.48, [7.4, 5.6, 14.0], [7.4, 4.5, 0]),
         (T[3] + (T[4] - T[3]) * 0.48 + 1.4, [14.6, 5.6, 18.0], [14.4, 3.6, 0]),
         (T[4], [15.2, 5.6, 17.6], [14.9, 3.6, 0]),
         (T[4] + 1.5, [0.8, 6.4, 14.5], [0.2, 4.5, 0]),
         (max(T[-1], T[4] + 1.6), [0.0, 6.0, 12.8], [0.0, 4.4, 0])]
    cam, alvo = camera(K, t)
    return {"t": t, "fov": 40, "cam": cam, "alvo": alvo, "nucleo": (1.0 - 0.93 * apaga) * (1 - 0.72 * ease((t - T[1] - 0.2) / 0.8) * (1 - ease((t - T[2]) / 0.8))), "barras": barras,
            "reac": t - T[1] - 0.8, "reacVis": ease((t - T[1] - 0.3) / 0.6) * (1 - ease((t - T[2] - 0.1) / 0.6)),
            "fluxo": 0.16 * t, "bolhas": v, "vapor": v, "turb": rot, "luz": ease((t - T[4] + 2.2) / 0.6)}


def leitura(ctx, t, T):
    """Termômetro 2D no ato da água pressurizada: sobe até 600 °F."""
    import cairo
    a = ease((t - T[2] - 1.0) / 0.4) * (1 - ease((t - T[3] + 0.2) / 0.4))
    if a <= 0.01:
        return
    n = 70 + 530 * ease((t - T[2] - 1.0) / 1.8)
    ctx.set_source_rgba(0.03, 0.05, 0.10, 0.7 * a)
    ctx.rectangle(110, 470, 350, 160)
    ctx.fill()
    ctx.select_font_face("Poppins SemiBold", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(32)
    ctx.set_source_rgba(0.80, 0.88, 1.0, a)
    ctx.move_to(134, 516)
    ctx.show_text("REACTOR WATER")
    ctx.select_font_face("Poppins ExtraBold", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(88)
    ctx.set_source_rgba(1.0, 0.62, 0.35, a)
    ctx.move_to(132, 604)
    ctx.show_text(f"{n:.0f}°F")


P = Plano("reator.js", estado, leitura)
P.seg(["This is a nuclear reactor.", "And all it does is boil water."],
      {"title": "INSIDE A REACTOR"}, tail=0.1, sfx=[(0, 1.0, "whoosh")])
P.seg(["Split one uranium atom, and it shoots out neutrons", "that split the next ones. That's a chain reaction."],
      {"big": "CHAIN REACTION", "big_size": 80, "sub": "ONE SPLIT STARTS THE NEXT", "color": YELLOW}, tail=0.2)
P.seg(["It heats this water to six hundred degrees.", "But it can't boil. The pressure is too high."],
      {"big": "600°F, NO BOIL", "big_size": 80, "sub": "TOO MUCH PRESSURE", "color": PINK}, tail=0.2)
P.seg(["So it heats clean water next door. That turns to steam,",
       "the steam spins a turbine, and there's your electricity."],
      {"big": "JUST STEAM", "sub": "SPINNING A TURBINE", "color": BLUE}, tail=0.2)
P.seg(["Need to stop it?", "Control rods drop in, soak up the neutrons, and the chain reaction dies in seconds."],
      {"big": "OFF SWITCH", "sub": "CONTROL RODS EAT NEUTRONS", "color": GREEN}, tail=0.5)
P.pergunta("Would you live next to one?", "NEXT DOOR?")
SEGMENTS, FILME = P.segs, P.filme

if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=P.preparo)
