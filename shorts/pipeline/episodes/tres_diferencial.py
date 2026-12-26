"""How does a car differential work? (cinematic 3D). Sun 27/12/2026 15:00Z. Search: "how does a differential work",
median 82k (measured 26/12) — car-mechanics series (clutch 549, gearbox 430, suspension).

One continuous shot (no hard cut; the week's leak was at the 5 s cut): a rear-drive car turns on a studio floor,
rear-wheel trails show the outside wheel rolling farther -> locked axle: the inside wheel scrubs and smokes ->
the body turns see-through and the camera dives into the rear axle: ring gear, carrier, spider gears, side gears;
driving straight the carrier turns as one piece -> in the turn the spider gears spin on their pin, one side gear
speeds up, the other slows -> camera pulls out to the top view of both trails -> Quark asks.

Kinematics (real, open differential): rear wheels roll v(1 -/+ kappa*track/2); carrier angle = average of the two
side-gear angles; spider gear spin = half the difference x (side gear radius / spider radius); ring = carrier;
pinion = ring x (ring radius / pinion radius). Turn radius 10 m, track 1.6 m -> outside wheel ~16 % faster than the
inside one.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import personagem as pq  # noqa: E402
import tres  # noqa: E402
from core import BLUE, GREEN, PINK, YELLOW, Seg, render  # noqa: E402

RW, TW, XT, WB = 0.33, 1.6, -1.35, 2.7
DT = 1 / 120
T_INI = -6.0
PASSO_TRILHA = 0.08
NT = 160


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def mistura(a, b, k):
    return [x + (y - x) * k for x, y in zip(a, b)]


def tempos(segs):
    return [s.t0 for s in segs] + [segs[-1].t0 + segs[-1].dur]


def perfil(t, T):
    """(velocidade m/s, curvatura 1/m, travado?)"""
    if t < T[2]:
        v = 7.0
    elif t < T[4]:
        v = 7.0 + (2.2 - 7.0) * ease((t - T[2]) / 1.0)
    else:
        v = 2.2 + (6.0 - 2.2) * ease((t - T[4] - 0.3) / 1.5)
    k = 0.1
    if T[2] <= t < T[3]:
        k = 0.1 * (1 - ease((t - T[2]) / 0.8))
    elif T[3] <= t < T[4]:
        k = 0.1 * ease((t - T[3]) / 0.8)
    return v, k, T[1] + 0.3 <= t < T[2]


_SIM = {}


def simular(T):
    key = tuple(round(x, 3) for x in T)
    if key in _SIM:
        return _SIM[key]
    x = z = psi = 0.0
    th = [0.0, 0.0, 0.0]   # esquerda, direita, frente
    reg, trilha = [], []
    n = int((T[-1] - T_INI) / DT) + 2
    prox = T_INI
    for i in range(n):
        t = T_INI + i * DT
        v, k, trav = perfil(t, T)
        if trav:
            dl = dr = v
        else:
            dl, dr = v * (1 - k * TW / 2), v * (1 + k * TW / 2)
        th[0] += dl * DT / RW
        th[1] += dr * DT / RW
        th[2] += v * DT / RW
        psi += v * k * DT
        x += v * math.cos(psi) * DT
        z += -v * math.sin(psi) * DT
        if t >= prox:
            c, s = math.cos(psi), math.sin(psi)
            ax, az = x + XT * c, z - XT * s
            trilha.append(((ax + (-TW / 2) * s, az + (-TW / 2) * c), (ax + (TW / 2) * s, az + (TW / 2) * c)))
            prox += PASSO_TRILHA
        reg.append((x, z, psi, th[0], th[1], th[2], k, len(trilha)))
    _SIM[key] = (reg, trilha)
    return _SIM[key]


def local(p, x, z, psi):
    c, s = math.cos(psi), math.sin(psi)
    return [x + p[0] * c + p[2] * s, p[1], z - p[0] * s + p[2] * c]


def estado(t, segs):
    T = tempos(segs)
    reg, trilha = simular(T)
    x, z, psi, tl, tr, tf, k, nt = reg[min(len(reg) - 1, max(0, int((t - T_INI) / DT)))]
    tr_pts = trilha[max(0, nt - NT + 1):nt]
    c, s = math.cos(psi), math.sin(psi)
    ax, az = x + XT * c, z - XT * s
    tr_pts = tr_pts + [((ax - TW / 2 * s, az - TW / 2 * c), (ax + TW / 2 * s, az + TW / 2 * c))]
    caixa = (tl + tr) / 2
    delta = (tl - tr) / 2
    e = {"t": t, "fov": 40, "pos": [x, z], "rumo": psi, "esterco": math.atan(WB * k), "rodaF": tf, "rodaE": tl,
         "rodaD": tr, "caixa": caixa, "sat": delta * 1.5, "pinhao": caixa * 3.8,
         "trilhaE": [list(p[0]) for p in tr_pts], "trilhaD": [list(p[1]) for p in tr_pts],
         "vidro": 1.0, "fumaca": 0.0, "brilhoSat": 0.0}
    if T[1] + 0.3 <= t < T[2]:
        e["fumaca"] = ease((t - T[1] - 0.3) / 0.4)
    if T[2] <= t < T[4]:
        e["vidro"] = 1 - 0.88 * ease((t - T[2] - 0.2) / 1.0)
    elif t >= T[4]:
        e["vidro"] = 0.12 + 0.88 * ease((t - T[4] - 0.8) / 1.2)
    if T[3] <= t < T[4]:
        e["brilhoSat"] = ease((t - T[3]) / 0.5)
    DX = XT
    K = [(0.0, [-12, 13, 0.5], [-2, 0, -1.2]),
         (T[1], [-11, 11, 0.3], [-1.8, 0, -1.2]),
         (T[1] + 1.0, [-6.5, 1.4, -3.8], [XT, 0.4, -0.8]),
         (T[2], [-6.2, 1.4, -3.6], [XT, 0.4, -0.8]),
         (T[2] + 1.6, [DX - 1.25, RW + 0.6, 0.95], [DX, RW, 0]),
         (T[3], [DX - 1.2, RW + 0.62, 0.85], [DX, RW, 0]),
         (T[3] + 1.4, [DX - 0.95, RW + 0.75, -1.15], [DX, RW, 0]),
         (T[4], [DX - 0.95, RW + 0.75, -1.15], [DX, RW, 0]),
         (T[4] + 2.2, [-10, 22, -1.5], [-0.5, 0, -2]),
         (max(T[-1], T[4] + 2.3), [-11, 24, -2], [-1, 0, -2.2])]
    i = next((j for j in range(1, len(K)) if t < K[j][0]), len(K) - 1)
    (ta, ca, aa), (tb, cb, ab) = K[i - 1], K[i]
    q = ease((t - ta) / max(1e-6, tb - ta))
    e["cam"] = local(mistura(ca, cb, q), x, z, psi)
    e["alvo"] = local(mistura(aa, ab, q), x, z, psi)
    return e


FILME = tres.Filme("diferencial.js", estado)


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


def seg(itens, header, **kw):
    s = Seg(itens, tela, header, **kw)
    s.continuo = True
    return s


SEGMENTS = [
    seg(["In every turn, your outside wheel rolls farther than the inside one.",
         "So how can one engine drive both?"],
        {"title": "THE DIFFERENTIAL"}, tail=0.1, sfx=[(0, 1.0, "whoosh")]),
    seg(["Lock them together, and one wheel has to skid", "and fight the turn."],
        {"big": "LOCKED = SKID", "sub": "THE INSIDE WHEEL SCRUBS", "color": PINK}, tail=0.2),
    seg(["The fix hides in the middle of the axle: the differential.",
         "Driving straight, the whole thing spins as one."],
        {"big": "DIFFERENTIAL", "sub": "STRAIGHT = ONE PIECE", "color": YELLOW}, tail=0.2),
    seg(["In a turn, these little gears start to spin,", "letting one wheel speed up while the other slows down."],
        {"big": "SPIDER GEARS", "sub": "RED SLOWER · BLUE FASTER", "color": BLUE}, tail=0.2),
    seg(["Both wheels keep pushing, nothing skids,", "and you never even notice."],
        {"big": "SMOOTH TURN", "sub": "OUTSIDE FAST · INSIDE SLOW", "color": GREEN}, tail=0.7),
]
SEGMENTS.append(pq.seg_pergunta("Did you know your wheels turn at different speeds?", "DID YOU KNOW?",
                                fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)))
SEGMENTS[-1].continuo = True


def preparo(segs, total):
    FILME.renderizar(segs, total)


if __name__ == "__main__":
    render(SEGMENTS, sys.argv[1], preparo=preparo)
