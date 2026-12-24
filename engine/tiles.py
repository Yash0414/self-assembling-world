"""Tile definitions and adjacency lookup tables."""
from config import N, DIRS, opposite
class Tile:
    def __init__(self, kind, edges, weight):
        self.kind, self.edges, self.weight = kind, edges, weight  # edges: NESW

    def dirs(self, ch):
        return tuple(d for d in range(4) if self.edges[d] == ch)


def make_tiles():
    tiles = [Tile("park", "GGGG", 1.6), Tile("house", "GGGG", 3.2),
             Tile("block", "GGGG", 2.2), Tile("tower", "GGGG", 0.8),
             Tile("landmark", "GGGG", 0.0)]

    def road(dirs, weight):
        tiles.append(Tile("road", "".join("R" if d in dirs else "G" for d in range(4)), weight))

    for d in range(4):
        road((d,), 0.03)                                  # dead end
        road((d, (d + 1) % 4), 0.35)                      # corner
        road(tuple(x for x in range(4) if x != d), 0.22)  # T junction
    road((0, 2), 2.2)
    road((1, 3), 2.2)
    road((0, 1, 2, 3), 0.18)
    for d in range(4):
        tiles.append(Tile("river", "".join("W" if x in (d, (d + 1) % 4) else "G" for x in range(4)), 1.0))
    tiles += [Tile("river", "WGWG", 3.0), Tile("river", "GWGW", 3.0),
              Tile("bridge", "WRWR", 0.5), Tile("bridge", "RWRW", 0.5)]
    return tiles


TILES = make_tiles()
FULL = (1 << len(TILES)) - 1
ALLOWED = [[sum(1 << j for j, b in enumerate(TILES) if a.edges[d] == b.edges[opposite(d)])
            for a in TILES] for d in range(4)]
_union_cache = {}


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def support(d, mask):
    key = (d, mask)
    if key not in _union_cache:
        out = 0
        for t in bits(mask):
            out |= ALLOWED[d][t]
        _union_cache[key] = out
    return _union_cache[key]


def neighbours(c):
    i, j = c % N, c // N
    for d, (di, dj) in enumerate(DIRS):
        if 0 <= i + di < N and 0 <= j + dj < N:
            yield d, (j + dj) * N + i + di


