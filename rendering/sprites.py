"""Cached tile ground and structure sprite construction."""
import math
import random
import pygame
from config import TW, TH
from rendering.geometry import iso, shade, diamond, box
# Direction coordinates: North, East, South, West
MID = {
    0: (0.5, 0.0),
    1: (1.0, 0.5),
    2: (0.5, 1.0),
    3: (0.0, 0.5),
}
def ground_sprite(tile, night):
    surf = pygame.Surface((TW + 2, TH + 16), pygame.SRCALPHA)
    ox, oy = TW / 2 + 1, 1
    dim = (lambda c: (int(c[0] * .30), int(c[1] * .30), int(c[2] * .52))) if night else (lambda c: c)
    base = {"park": (104, 184, 112), "house": (132, 190, 118), "river": (126, 188, 112),
            "bridge": (126, 188, 112), "road": (170, 172, 168)}.get(tile.kind, (178, 172, 176))
    for side, k in (((0, 1), 0.62), ((1, 0), 0.48)):          # slab thickness
        a, b = iso(*side, 0, ox, oy), iso(1, 1, 0, ox, oy)
        pygame.draw.polygon(surf, shade(dim((150, 116, 96)), k / 0.6),
                            [a, b, (b[0], b[1] + 12), (a[0], a[1] + 12)])
    diamond(surf, dim(base), ox, oy)

    def arm(d, half, col):
        mx, my = MID[d]
        if mx == 0.5:
            u0, u1, v0, v1 = 0.5 - half, 0.5 + half, min(my, 0.5 - half), max(my, 0.5 + half)
        else:
            u0, u1, v0, v1 = min(mx, 0.5 - half), max(mx, 0.5 + half), 0.5 - half, 0.5 + half
        pygame.draw.polygon(surf, col, [iso(u0, v0, 0, ox, oy), iso(u1, v0, 0, ox, oy),
                                        iso(u1, v1, 0, ox, oy), iso(u0, v1, 0, ox, oy)])

    water = (40, 92, 190) if night else (70, 170, 220)
    for d in tile.dirs("W"):
        arm(d, 0.30, water)
    for d in tile.dirs("R"):
        arm(d, 0.21, (38, 40, 58) if night else (74, 78, 92))
    for d in tile.dirs("R"):                                   # lane dashes
        mx, my = MID[d]
        a = iso(0.5 + (mx - 0.5) * 0.45, 0.5 + (my - 0.5) * 0.45, 0, ox, oy)
        b = iso(0.5 + (mx - 0.5) * 0.85, 0.5 + (my - 0.5) * 0.85, 0, ox, oy)
        pygame.draw.line(surf, (255, 190, 70) if night else (245, 232, 170), a, b, 2)
    return surf


def structure_sprite(tile, night, seed):
    rng = random.Random(seed)
    surf = pygame.Surface((TW + 2, TH + 200), pygame.SRCALPHA)
    ox, oy = TW / 2 + 1, 199
    b = lambda *a, **k: box(surf, ox, oy, *a, night=night, rng=rng, **k)
    if tile.kind == "park":
        spots = [(0.28, 0.3), (0.7, 0.32), (0.34, 0.72), (0.74, 0.74)]
        for u, v in sorted(rng.sample(spots, rng.randint(2, 4)), key=sum):
            x, y = iso(u, v, 0, ox, oy)
            leaf = rng.choice([(52, 150, 92), (78, 170, 90), (240, 140, 170)])
            if night:
                leaf = shade(leaf, 0.4)
            pygame.draw.line(surf, (80, 56, 48), (x, y), (x, y - 8), 3)
            pygame.draw.circle(surf, leaf, (x, y - 13), 8)
            pygame.draw.circle(surf, shade(leaf, 1.25), (x - 2, y - 15), 4)
    elif tile.kind == "house":
        wall = rng.choice([(244, 228, 208), (240, 196, 170), (196, 214, 232)])
        roof = rng.choice([(214, 84, 76), (74, 110, 168), (232, 140, 64)])
        h = rng.randint(14, 20)
        b(0.2, 0.2, 0.8, 0.8, 0, h, wall)
        dim = 0.42 if night else 1.0
        apex = iso(0.5, 0.5, h + 17, ox, oy)
        c = [iso(u, v, h, ox, oy) for u, v in ((0.15, 0.85), (0.85, 0.85), (0.85, 0.15))]
        pygame.draw.polygon(surf, shade(roof, dim), [c[0], c[1], apex])
        pygame.draw.polygon(surf, shade(roof, 0.72 * dim), [c[1], c[2], apex])
    elif tile.kind == "block":
        col = rng.choice([(226, 150, 134), (158, 180, 222), (232, 206, 150), (168, 206, 190)])
        h = rng.randint(30, 50)
        b(0.14, 0.14, 0.86, 0.86, 0, h, col)
        b(0.3, 0.3, 0.55, 0.55, h, h + 6, (190, 192, 200), windows=False)
    elif tile.kind == "tower":
        col = rng.choice([(130, 170, 232), (182, 150, 226), (120, 200, 214), (214, 218, 232)])
        h = rng.randint(64, 108)
        b(0.18, 0.18, 0.82, 0.82, 0, h, col)
        b(0.3, 0.3, 0.7, 0.7, h, h + rng.randint(10, 26), col)
    elif tile.kind == "landmark":
        col = (255, 196, 120)
        b(0.12, 0.12, 0.88, 0.88, 0, 70, col)
        b(0.24, 0.24, 0.76, 0.76, 70, 125, col)
        b(0.36, 0.36, 0.64, 0.64, 125, 160, col)
        x, y = iso(0.5, 0.5, 160, ox, oy)
        pygame.draw.line(surf, (235, 235, 245), (x, y), (x, y - 26), 2)
        pygame.draw.circle(surf, (255, 70, 120), (x, y - 26), 4)
    elif tile.kind == "bridge":
        d = tile.dirs("R")[0]
        along_v = d in (0, 2)
        for side in (0.27, 0.73):
            pts = []
            for k in range(9):
                t = k / 8
                u, v = (side, t) if along_v else (t, side)
                pts.append(iso(u, v, 4 + 9 * math.sin(math.pi * t), ox, oy))
                if k % 2 == 0:
                    pygame.draw.line(surf, (170, 80, 90), pts[-1], iso(u, v, 0, ox, oy), 2)
            pygame.draw.lines(surf, (255, 96, 150) if night else (214, 90, 90), False, pts, 4)
    return surf


