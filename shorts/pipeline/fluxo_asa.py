"""Escoamento potencial em volta de um perfil de Joukowski com condição de Kutta (circulação que deixa o ar sair
suave pelo bordo de fuga). Trajetórias de partículas calculadas no plano zeta (círculo) e levadas ao plano do perfil
z = zeta + 1/zeta. Usado por episodes/tres_voo.py (cena cenas3d/asa.js)."""
import cmath
import math

MU = complex(-0.09, 0.09)
A = abs(1 - MU)
BETA = -cmath.phase(1 - MU)


def vel_zeta(zeta, alfa, U=1.0):
    g = 4 * math.pi * A * U * math.sin(alfa + BETA)
    d = zeta - MU
    return U * (cmath.exp(-1j * alfa) - A * A * cmath.exp(1j * alfa) / (d * d)) + 1j * g / (2 * math.pi * d)


def zeta_de_z(z):
    r = cmath.sqrt(z * z - 4)
    c1, c2 = (z + r) / 2, (z - r) / 2
    return c1 if abs(c1 - MU) >= abs(c2 - MU) else c2


def trajetoria(y0, alfa, x0=-7.0, x1=7.0, dt=0.01, tmax=30.0):
    """lista de (t, x, y, v) no plano do perfil, já girado para o vento ficar horizontal"""
    rot = cmath.exp(-1j * alfa)
    z0 = complex(x0, y0) / rot          # ponto de partida no referencial do perfil
    zeta = zeta_de_z(z0)
    out, t = [], 0.0

    def f(zt):
        J = 1 - 1 / (zt * zt)
        if abs(J) < 0.04:
            J = 0.04 * J / (abs(J) + 1e-9)
        Wz = vel_zeta(zt, alfa) / J
        return Wz.conjugate() / J, abs(Wz)

    while t < tmax:
        z = (zeta + 1 / zeta) * rot
        k1, v = f(zeta)
        if abs(k1) > 50:
            k1 = k1 / abs(k1) * 50
        mid = zeta + k1 * dt / 2
        if abs(mid - MU) < A * 1.0005:
            mid = MU + (mid - MU) / abs(mid - MU) * A * 1.001
        k2, _ = f(mid)
        if abs(k2) > 50:
            k2 = k2 / abs(k2) * 50
        out.append((t, z.real, z.imag, v))
        zeta = zeta + k2 * dt
        if abs(zeta - MU) < A * 1.0005:
            zeta = MU + (zeta - MU) / abs(zeta - MU) * A * 1.001
        if z.real > x1:
            break
        t += dt
    return out


if __name__ == "__main__":
    a = math.radians(8)
    for y in (0.35, -0.35):
        tr = trajetoria(y, a)
        vs = [p[3] for p in tr if -1.5 < p[1] < 1.5]
        print(y, "tempo", round(tr[-1][0], 2), "vel média sobre/sob o perfil", round(sum(vs) / len(vs), 3))
