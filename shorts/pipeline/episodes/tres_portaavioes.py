"""How does an aircraft carrier launch and catch jets? (cinematic 3D). Tue 22/12/2026. Search: "how an aircraft carrier
launches planes", median 96k (30 days), #6 of the week's top 10.

Shots: a carrier at sea with a jet waiting on the catapult (steam) -> catapult launch, 0 to ~160 mph in ~2 s, the jet
leaves the bow -> landing approach on the angled deck, tailhook down -> the hook grabs a cable that stretches into a
V and stops the jet in ~2 s -> replay of a miss: at touchdown the pilot is at full power, the hook skips, the jet
simply flies off again (a "bolter") -> Quark asks.

Facts:
- US Navy carrier catapults (C-13 steam, EMALS) have a stroke of roughly 90 m, about the length of a football field
  (100 yd = 91 m), and accelerate jets to roughly 150-170 mph (~240-270 km/h) in about 2 seconds;
- landing jets catch one of the arresting wires (3 or 4 depending on the ship) with a tailhook; the arrested landing
  stops the jet from ~150 mph in roughly 2 seconds (and roughly 100 m);
- pilots advance the throttles to full (military) power at touchdown so that if the hook misses the wires ("bolter")
  they can take off again; the angled deck lets them do this without hitting jets parked forward.
Geometry is simplified (one catapult, four wires, generic jet silhouette, not a specific aircraft or ship).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import anim  # noqa: E402
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

ANG = math.radians(9)
U = (math.cos(ANG), 0.0, -math.sin(ANG))
N = (math.sin(ANG), 0.0, math.cos(ANG))
P0 = (-150.0, 20.0, 14.0)
H = 1.7                      # altura do centro da fuselagem sobre o convés
X0, ACAT, TCAT = 58.0, 37.5, 2.0
V_POUSO, S_TD, S_CABO = 67.0, 45.0, 52.0
GLIDE = math.tan(math.radians(3.5))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def seg_de(t, segs):
    k = next(i for i, s in enumerate(segs) if t < s.t0 + s.dur or i == len(segs) - 1)
    return k, t - segs[k].t0


def em(s, o=0.0, h=0.0):
    return [P0[0] + U[0] * s + N[0] * o, P0[1] + h, P0[2] + U[2] * s + N[2] * o]


def soma(a, b, k=1.0):
    return [x + y * k for x, y in zip(a, b)]


def lancamento(tau):
    """Jato da catapulta, tau = segundos desde o disparo."""
    if tau <= 0:
        return [X0, 20 + H, -12.0], 0.0, 0.0
    if tau <= TCAT:
        return [X0 + 0.5 * ACAT * tau * tau, 20 + H, -12.0], 0.0, ACAT * tau
    v = ACAT * TCAT
    x = X0 + 0.5 * ACAT * TCAT ** 2 + v * (tau - TCAT)
    k = tau - TCAT
    y = 20 + H + 2.0 * k * k + 4 * k - 0.0 * k
    return [x, y, -12.0], min(0.22, 0.12 * k), v


def aproximacao(tau):
    """tau = segundos em relação ao toque (negativo antes); devolve s, altura e pitch."""
    s = S_TD + V_POUSO * tau
    h = max(0.0, (S_TD - s) * GLIDE)
    return s, h, 0.07


def estado(t, segs):
    k, lt = seg_de(t, segs)
    d = segs[k].dur
    e = {"t": t, "fov": 40, "cabo": -1, "vapor": 0.0,
         "jato": {"p": [X0, 20 + H, -12], "rumo": 0.0, "pitch": 0.0, "gas": 0.5, "gancho": 0.0}}
    t_launch = segs[1].t0 + 1.0
    if k <= 1:
        tau = t - t_launch
        p, pitch, _ = lancamento(tau)
        e["jato"] = {"p": p, "rumo": 0.0, "pitch": pitch, "gas": 0.5 if tau < 0 else 1.0, "gancho": 0.0}
        e["vapor"] = 1.0 if tau < 0 else max(0.0, 1 - tau / 1.5)
        if k == 0:
            q = ease(lt / d)
            e["cam"] = mistura([-260, 95, -230], [20, 34, -70], q)
            e["alvo"] = mistura([0, 18, 0], [70, 21, -12], q)
        else:
            q = ease(lt / 1.0)
            e["cam"] = mistura([20, 34, -70], [168, 32, -62], q)
            e["alvo"] = mistura([70, 21, -12], soma(p, [10, 0, 0]), ease(lt / 0.9))
    elif k in (2, 3):
        t_td = segs[3].t0 + 0.2
        tau = t - t_td
        if tau < 0:
            s, h, pitch = aproximacao(tau)
            gas, cabo = 0.5, -1
        else:
            tc = (S_CABO - S_TD) / V_POUSO
            if tau < tc:
                s = S_TD + V_POUSO * tau
            else:
                x = min(tau - tc, 2.0)
                s = S_CABO + V_POUSO * x - 0.5 * (V_POUSO / 2.0) * x * x
            h, pitch = 0.0, 0.03
            gas = 1.0 if tau < 2.4 else 0.3
            cabo = 1 if tau >= tc else -1
        p = em(s, 0, H + h)
        e["jato"] = {"p": p, "rumo": ANG, "pitch": pitch, "gas": gas, "gancho": 1.0}
        e["cabo"] = cabo
        if k == 2:
            e["cam"] = soma(soma(p, U, -62), [N[0] * 14, 14, N[2] * 14])   # corte seco para a perseguição
            e["alvo"] = soma(p, U, 30)
        else:
            q = ease(lt / 1.0)
            ini = soma(soma(em(S_TD - 30, 0, H), U, -62), [N[0] * 14, 14, N[2] * 14])
            e["cam"] = mistura(ini, em(118, -80, 45), q)
            e["alvo"] = mistura(soma(p, U, 30), em(108, 0, 0), q)
    else:
        t_td = segs[4].t0 + 1.7
        tau = t - t_td
        if tau < 0:
            s, h, pitch = aproximacao(tau)
            gas = 0.5
        else:
            s = S_TD + V_POUSO * tau + 5 * tau * tau
            h = max(0.0, (s - 205) * 0.12) + max(0.0, (s - 205)) ** 2 * 0.002
            pitch = 0.03 if s < 205 else min(0.2, (s - 205) * 0.004 + 0.06)
            gas = 1.0
        p = em(s, 0, H + h)
        e["jato"] = {"p": p, "rumo": ANG, "pitch": pitch, "gas": gas, "gancho": 1.0 if k == 4 else 0.6}
        if k == 4:
            q = ease(lt / 1.0)
            e["cam"] = mistura(em(118, -80, 45), em(150, -48, 22), q)
            e["alvo"] = mistura(em(108, 0, 0), soma(p, U, 10), ease(lt / 0.8))
        else:
            q = ease(lt / 2.5)
            e["cam"] = mistura(em(150, -48, 22), em(260, -140, 80), q)
            e["alvo"] = soma(p, U, -20)
    return e


FILME = tres.Filme("portaavioes.js", estado)


def topo_escuro(ctx):
    import cairo
    g = cairo.LinearGradient(0, 0, 0, 470)
    g.add_color_stop_rgba(0, 0.02, 0.04, 0.10, 0.55)
    g.add_color_stop_rgba(1, 0.02, 0.04, 0.10, 0.0)
    ctx.rectangle(0, 0, 1080, 470)
    ctx.set_source(g)
    ctx.fill()


def tela(ctx, t, s):
    FILME.quadro(ctx, s.t0 + t)
    topo_escuro(ctx)
    i = SEGMENTS.index(s)
    if i == 1:
        anim.contador(ctx, t - 1.0, 540, 560, 160, dur=TCAT, size=120, cor=(1.0, 0.8, 0.2), sufixo=" MPH")
    elif i == 3:
        anim.contador(ctx, t - 0.3, 540, 560, 0, ini=150, dur=2.0, size=120, cor=(1.0, 0.45, 0.45), sufixo=" MPH")


def seg(itens, header, **kw):
    s = Seg(itens, tela, header, **kw)
    s.continuo = True
    return s


SEGMENTS = [
    seg(["A fighter jet needs a long runway.", "On a carrier, it gets about the length of a football field."],
        {"title": "AIRCRAFT CARRIERS"}, tail=0.3, sfx=[(0, 1.0, "whoosh")]),
    seg(["So a catapult throws it:", "zero to about 160 miles per hour, in two seconds."],
        {"big": "CATAPULT", "sub": "0 TO 160 MPH IN 2 SECONDS", "color": YELLOW}, tail=0.2),
    seg(["Landing is even harder.", "A hook on the tail has to grab one of the steel cables on the deck."],
        {"big": "TAILHOOK", "sub": "AIM FOR THE CABLES", "color": BLUE}, tail=0.2),
    seg(["The cable stretches and stops the jet,", "from about 150 miles per hour, in two seconds."],
        {"big": "CAUGHT", "sub": "150 TO 0 IN 2 SECONDS", "color": GREEN}, tail=0.3),
    seg(["The crazy part? At touchdown, pilots go full throttle.",
         "If the hook misses, the jet just takes off again."],
        {"big": "FULL THROTTLE", "big_size": 84, "sub": "IN CASE THE HOOK MISSES", "color": PINK}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Would you dare to land on a carrier?", "WOULD YOU DARE?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
