"""What happens if someone tries to open a plane door mid-flight? (cinematic 3D). Fri 18/12/2026: pilot of the return
to 3D "what happens if" (the format with the channel's best median, see tendencias/2026-12-18.md).

Shots: airliner cruising above the clouds -> close on the front door, someone wiggles the handle -> blue arrows show the
cabin pressure pushing the door out -> "8 tons, like 5 cars" -> cross-section inset: the plug door is bigger than its
hole, so pressure seals it -> same plane parked at the gate: no pressure, the door moves in and swings open -> Quark.

Facts:
- at cruise, airliner cabins are pressurized to roughly a 6,000-8,000 ft altitude; the difference to the outside air is
  about 8 psi (~55 kPa; the Boeing 737 limit is ~8.35 psi);
- a main door is roughly 0.85 m x 1.85 m (~1.6 m^2): 55 kPa x 1.6 m^2 = ~88 kN, ~9 tonnes-force -> we say "about
  eight tons", "like five cars" (a car ~1.5 t);
- passenger doors are plug doors: larger than the opening, they must move inward before swinging out, so cabin
  pressure pushes them into the frame; nobody can open one at cruise;
- on the ground the cabin is depressurized and the door opens normally (inward, then out on its hinge arm).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, WHITE, YELLOW, Seg, mola, render, round_rect, text_center  # noqa: E402

V = 230.0                    # m/s em cruzeiro (~830 km/h)
Y_CRUZ = 1000.0
PORTA = (11.0, 4.3, 2.0)     # centro da porta no referencial do avião (aviao: YC = 4.3, RF = 2.0)
Y_SOLO = 0.35                # origem do avião acima do chão com o trem embaixo


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def seg_de(t, segs):
    k = next(i for i, s in enumerate(segs) if t < s.t0 + s.dur or i == len(segs) - 1)
    return k, t - segs[k].t0


def estado(t, segs):
    k, lt = seg_de(t, segs)
    solo = k >= 4
    if solo:
        pos = [0.0, Y_SOLO, 0.0]
    else:
        pos = [V * t, Y_CRUZ + 0.25 * math.sin(t * 0.9), 0.0]
    porta = [pos[0] + PORTA[0], pos[1] + PORTA[1], PORTA[2]]

    def rel(dx, dy, dz):
        return [porta[0] + dx, porta[1] + dy, porta[2] + dz]

    destaque = pressao = alavanca = tremor = dentro = abre = 0.0
    fov = 38
    if k == 0:
        q = ease(lt / max(0.1, segs[0].dur - 0.3))
        cam = mistura(rel(45, 9, 62), rel(6.5, 1.4, 9.0), q)
        alvo = mistura([pos[0] + 2, pos[1] + 4, 0], rel(0, -0.6, 0), q)
        fov = 40 - 4 * q
        destaque = ease((lt - segs[0].dur + 1.4) / 0.6)
        alavanca = 0.35 * math.sin(lt * 14) * ease((lt - 1.4) / 0.3)
    elif k == 1:
        cam = mistura(rel(6.5, 1.4, 9.0), rel(6.0, 1.2, 8.0), ease(lt / 3.0))
        alvo = rel(0, -0.6, 0)
        fov = 36
        destaque = 1.0
        pressao = ease((lt - 0.4) / 1.2)
    elif k == 2:
        cam = mistura(rel(6.0, 1.2, 8.0), rel(7, 2.2, 13), ease(lt / 1.6))
        alvo = mistura(rel(0, -0.6, 0), rel(-0.3, -0.5, 0), ease(lt / 1.6))
        fov = 36
        destaque = 1.0
        pressao = 1.0
    elif k == 3:
        cam = mistura(rel(7, 2.2, 13), rel(5.5, 1.0, 9.5), ease(lt / 1.2))
        alvo = rel(0, 1.7, 0)
        fov = 36
        destaque = 1.0
        pressao = 1.0
        tremor = 0.008 * math.sin(lt * 40)
        alavanca = 0.3 * math.sin(lt * 16) * ease((lt - 0.5) / 0.3)
    else:
        l4 = t - segs[4].t0
        q = ease(l4 / 1.6)
        cam = mistura(rel(38, 6, 44), rel(-7.0, -0.4, 11), q)
        alvo = mistura([pos[0] + 3, 3.5, 0], rel(0.3, 1.0, 0), q)
        fov = 38
        destaque = 0.6 * (1 - ease((l4 - 3.0) / 1.0))
        dentro = ease((l4 - 1.2) / 0.5)
        abre = ease((l4 - 1.8) / 1.4)
        alavanca = -0.9 * ease((l4 - 0.8) / 0.4)
    return {"cam": cam, "alvo": alvo, "fov": fov, "t": t, "pos": pos, "solo": solo, "destaque": destaque,
            "pressao": pressao, "alavanca": alavanca, "tremor": tremor, "dentro": dentro, "abre": abre}


FILME = tres.Filme("porta.js", estado)


def carro(ctx, x, y, s, cor):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    round_rect(ctx, -60, -22, 120, 34, 10)
    ctx.set_source_rgb(*cor)
    ctx.fill()
    round_rect(ctx, -34, -46, 64, 30, 10)
    ctx.fill()
    ctx.set_source_rgb(0.12, 0.12, 0.14)
    for dx in (-34, 34):
        ctx.new_path()
        ctx.arc(dx, 14, 15, 0, 2 * math.pi)
        ctx.fill()
    ctx.restore()


def toneladas(ctx, t):
    round_rect(ctx, 150, 420, 780, 290, 36)
    ctx.set_source_rgba(0.04, 0.05, 0.09, 0.82)
    ctx.fill()
    anim.contador(ctx, t - 0.2, 540, 515, 8, ini=0, dur=1.1, fmt="{:.0f}", sufixo=" TONS", size=120, cor=YELLOW,
                  som="tick")
    cores = [(0.95, 0.30, 0.30), (0.30, 0.65, 0.95), (0.98, 0.80, 0.25), (0.40, 0.85, 0.50), (0.85, 0.45, 0.95)]
    for i, c in enumerate(cores):
        u = (t - 1.3 - i * 0.16) / 0.25
        if u > 0:
            carro(ctx, 260 + i * 140, 650, 0.9 * max(0.01, mola(u * 0.25, 0.4)), c)


def corte(ctx, t):
    """Corte da parede: a porta plug é maior por dentro que o buraco e o ar só a aperta contra o batente."""
    round_rect(ctx, 170, 500, 740, 470, 36)
    ctx.set_source_rgba(0.04, 0.05, 0.09, 0.86)
    ctx.fill()
    text_center(ctx, "INSIDE", 330, 560, 34, BLUE, "Bold")
    text_center(ctx, "OUTSIDE", 760, 560, 34, WHITE, "Bold", alpha=0.8)
    ctx.set_source_rgb(0.62, 0.66, 0.72)   # parede com buraco afunilado para fora
    ctx.move_to(520, 590)
    ctx.line_to(570, 590)
    ctx.line_to(570, 690)
    ctx.line_to(520, 670)
    ctx.close_path()
    ctx.fill()
    ctx.move_to(520, 870)
    ctx.line_to(570, 850)
    ctx.line_to(570, 950)
    ctx.line_to(520, 950)
    ctx.close_path()
    ctx.fill()
    em = 1.0 - ease((t - 0.2) / 0.6)
    dx = -90 * em + 3 * math.sin(t * 30) * (1 - em)   # entra pela esquerda e fica apertada
    ctx.move_to(505 + dx, 662)   # porta: mais larga do lado de dentro
    ctx.line_to(562 + dx, 685)
    ctx.line_to(562 + dx, 855)
    ctx.line_to(505 + dx, 878)
    ctx.close_path()
    ctx.set_source_rgb(*YELLOW)
    ctx.fill()
    a = ease((t - 0.8) / 0.4)
    for i, y in enumerate((710, 770, 830)):   # ar da cabine empurrando para fora
        puls = 12 * math.sin(t * 9 + i)
        ctx.set_source_rgba(*BLUE, a)
        ctx.rectangle(330 + puls, y - 8, 140, 16)
        ctx.fill()
        ctx.move_to(470 + puls, y - 24)
        ctx.line_to(500 + puls, y)
        ctx.line_to(470 + puls, y + 24)
        ctx.close_path()
        ctx.fill()
    text_center(ctx, "BIGGER THAN THE HOLE", 540, 925, 40, YELLOW, "ExtraBold", alpha=ease((t - 1.2) / 0.4))


def topo_escuro(ctx):
    import cairo
    g = cairo.LinearGradient(0, 0, 0, 470)
    g.add_color_stop_rgba(0, 0.02, 0.04, 0.10, 0.62)
    g.add_color_stop_rgba(1, 0.02, 0.04, 0.10, 0.0)
    ctx.rectangle(0, 0, 1080, 470)
    ctx.set_source(g)
    ctx.fill()


def tela(ctx, t, s):
    FILME.quadro(ctx, s.t0 + t)
    topo_escuro(ctx)
    k = SEGMENTS.index(s) if s in SEGMENTS else -1
    if k == 2:
        toneladas(ctx, t)
    elif k == 3:
        corte(ctx, t)


def seg(itens, header, **kw):
    s = Seg(itens, tela, header, **kw)
    s.continuo = True
    return s


SEGMENTS = [
    seg(["What happens if someone tries to open", "a plane door in the middle of a flight?"],
        {"title": "OPEN THE DOOR?"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["Up here, the cabin air is pumped to a much", "higher pressure than the thin air outside."],
        {"big": "PRESSURE", "sub": "INSIDE PUSHES OUT", "color": BLUE}, tail=0.2),
    seg(["That pushes on the door with about eight tons.", "Like five cars parked on it."],
        {"big": "HUGE FORCE", "sub": "ON ONE SMALL DOOR", "color": YELLOW}, tail=0.3),
    seg(["And the door is a plug, bigger than its hole.", "The harder the air pushes, the tighter it seals."],
        {"big": "PLUG DOOR", "sub": "NOBODY CAN PULL IT", "color": PINK}, tail=0.3),
    seg(["Only on the ground, with the pressure gone,", "it moves inward first, then swings open."],
        {"big": "ON THE GROUND", "sub": "NO PRESSURE, IT OPENS", "color": GREEN}, tail=0.6),
]
SEGMENTS.append(pq.seg_pergunta("Would you sit next to the emergency exit?", "EXIT ROW?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
