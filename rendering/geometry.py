"""Isometric geometry and primitive drawing helpers."""
import pygame
from config import TW, TH
def iso(u, v, z=0.0, ox=0.0, oy=0.0):
    return (ox + (u - v) * TW / 2, oy + (u + v) * TH / 2 - z)


def shade(col, k):
    return tuple(max(0, min(255, int(x * k))) for x in col)


def diamond(surf, col, ox, oy, a=0.0, b=1.0, z=0.0):
    pygame.draw.polygon(surf, col, [iso(a, a, z, ox, oy), iso(b, a, z, ox, oy),
                                    iso(b, b, z, ox, oy), iso(a, b, z, ox, oy)])


def box(surf, ox, oy, u0, v0, u1, v1, z0, z1, col, night, rng, windows=True):
    p = lambda u, v, z: iso(u, v, z, ox, oy)
    dim = 0.38 if night else 1.0
    left = [p(u0, v1, z0), p(u1, v1, z0), p(u1, v1, z1), p(u0, v1, z1)]
    right = [p(u1, v1, z0), p(u1, v0, z0), p(u1, v0, z1), p(u1, v1, z1)]
    pygame.draw.polygon(surf, shade(col, 0.72 * dim), left)
    pygame.draw.polygon(surf, shade(col, 0.52 * dim), right)
    pygame.draw.polygon(surf, shade(col, 1.05 * dim),
                        [p(u0, v0, z1), p(u1, v0, z1), p(u1, v1, z1), p(u0, v1, z1)])
    if not windows:
        return
    lit_colours = [(255, 209, 102), (255, 170, 80), (130, 225, 255), (255, 110, 200)]
    accent = rng.choice(lit_colours)
    for face in (0, 1):
        z = z0 + 5
        while z + 5 < z1:
            for s in (0.18, 0.56):
                lit = rng.random() < 0.55
                if night:
                    colour = accent if lit else (22, 24, 48)
                else:
                    colour = shade(col, 0.34 if face == 0 else 0.26)
                if face == 0:
                    a, b = u0 + (u1 - u0) * s, u0 + (u1 - u0) * (s + 0.24)
                    quad = [p(a, v1, z), p(b, v1, z), p(b, v1, z + 5), p(a, v1, z + 5)]
                else:
                    a, b = v0 + (v1 - v0) * s, v0 + (v1 - v0) * (s + 0.24)
                    quad = [p(u1, a, z), p(u1, b, z), p(u1, b, z + 5), p(u1, a, z + 5)]
                pygame.draw.polygon(surf, colour, quad)
            z += 10


