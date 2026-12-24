"""Wave Function Collapse propagation and weighted solver."""
import math
import random
from collections import deque
from config import N
from engine.tiles import TILES, bits, support, neighbours
def propagate(dom, start):
    queue = deque(start)
    while queue:
        c = queue.popleft()
        for d, n in neighbours(c):
            new = dom[n] & support(d, dom[c])
            if new != dom[n]:
                if not new:
                    return False
                dom[n] = new
                queue.append(n)
    return True


def solve(dom, todo, origin):
    """Collapse every cell in `todo`. Returns [(cell, tile, option_counts)] or None."""
    dom = dom[:]
    if not propagate(dom, range(N * N)):
        return None
    todo, steps = set(todo), []
    while todo:
        def score(c):
            opts = [TILES[t].weight + 1e-6 for t in bits(dom[c])]
            total = sum(opts)
            entropy = -sum(w / total * math.log(w / total) for w in opts)
            dist = math.hypot(c % N - origin[0], c // N - origin[1])
            return entropy + 0.16 * dist + random.random() * 0.35

        c = min(todo, key=score)
        options = list(bits(dom[c]))
        downtown = max(0.0, 1.0 - math.hypot(c % N - N / 2, c // N - N / 2) / (N * 0.55))
        boost = {"tower": 0.1 + 5 * downtown ** 2, "block": 0.5 + 1.5 * downtown,
                 "house": 1.4 - downtown, "park": 1.0}
        weights = [TILES[t].weight * boost.get(TILES[t].kind, 1.0) + 1e-6 for t in options]
        t = random.choices(options, weights)[0]
        dom[c] = 1 << t
        if not propagate(dom, [c]):
            return None
        todo.remove(c)
        steps.append((c, t, [bin(m).count("1") for m in dom]))
    return steps


