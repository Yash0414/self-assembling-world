"""Procedural river paths and complete city constraint generation."""
import random
from config import N, DIRS
from engine.tiles import TILES
from engine.wfc import solve
def river_path(waypoint=None):
    """Self-avoiding meander from the north edge to the south edge."""
    for _ in range(80):
        start = (random.randrange(3, N - 3), 0)
        path, used, budget = [start], {start}, [2500]

        def walk(passed):
            i, j = path[-1]
            passed = passed or waypoint is None or (i, j) == waypoint
            if j == N - 1:
                return passed
            budget[0] -= 1
            if budget[0] < 0:
                return False
            moves = [(0, 1, 2.6), (1, 0, 1.0), (-1, 0, 1.0), (0, -1, 0.15)]
            moves.sort(key=lambda m: -random.random() ** (1.0 / m[2]))
            if waypoint and not passed:
                moves.sort(key=lambda m: abs(i + m[0] - waypoint[0]) + abs(j + m[1] - waypoint[1]))
            for di, dj, _w in moves:
                nxt = (i + di, j + dj)
                if not (0 <= nxt[0] < N and 0 <= nxt[1] < N) or nxt in used:
                    continue
                if any((nxt[0] + a, nxt[1] + b) in used and (nxt[0] + a, nxt[1] + b) != (i, j)
                       for a, b in DIRS):
                    continue
                path.append(nxt)
                used.add(nxt)
                if walk(passed):
                    return True
                path.pop()
                used.remove(nxt)
            return False

        if walk(False):
            flows = {}
            for k, (i, j) in enumerate(path):
                dirs = set()
                for other, fallback in ((k - 1, 0), (k + 1, 2)):
                    if 0 <= other < len(path):
                        oi, oj = path[other]
                        dirs.add(DIRS.index((oi - i, oj - j)))
                    else:
                        dirs.add(fallback)
                flows[j * N + i] = frozenset(dirs)
            return flows
    return None


def base_domains(river):
    dom = []
    for c in range(N * N):
        want = river.get(c, frozenset())
        dom.append(sum(1 << k for k, t in enumerate(TILES)
                       if frozenset(t.dirs("W")) == want and t.kind != "landmark"))
    return dom


def new_city():
    while True:
        river = river_path()
        if not river:
            continue
        dom = base_domains(river)
        # two avenues give the city a backbone (and guarantee bridges)
        rows = [j for j in range(3, N - 3)
                if [c for c in river if c // N == j and river[c] == frozenset((0, 2))]
                and sum(c // N == j for c in river) == 1]
        if not rows:
            continue
        cols = [i for i in range(2, N - 2)
                if all(river[c] == frozenset((1, 3)) for c in river if c % N == i)]
        if not cols:
            continue
        row, col = random.choice(rows), random.choice(cols)
        for i in range(N):
            dom[row * N + i] &= sum(1 << k for k, t in enumerate(TILES) if t.edges[1] == t.edges[3] == "R")
        for j in range(N):
            dom[j * N + col] &= sum(1 << k for k, t in enumerate(TILES) if t.edges[0] == t.edges[2] == "R")
        if all(dom):
            steps = solve(dom, range(N * N), (col, row))
            if steps:
                return river, steps


