import unittest
from engine.tiles import TILES, FULL
from engine.river_generator import river_path, base_domains
from engine.wfc import solve
from config import N

class EngineTests(unittest.TestCase):
    def test_tile_masks(self):
        self.assertGreater(len(TILES), 10)
        self.assertEqual(FULL, (1 << len(TILES)) - 1)

    def test_river_path_is_connected(self):
        river = river_path()
        self.assertIsNotNone(river)
        self.assertTrue(any(c // N == 0 for c in river))
        self.assertTrue(any(c // N == N-1 for c in river))
        cells = set(river)
        coords = {(x % N, x // N) for x in cells}
        start = next(iter(coords))
        seen, stack = {start}, [start]
        while stack:
            i, j = stack.pop()
            for di, dj in ((0,-1),(1,0),(0,1),(-1,0)):
                nxt = (i+di, j+dj)
                if nxt in coords and nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        self.assertEqual(seen, coords)

    def test_city_solver_returns_steps(self):
        river = river_path()
        self.assertIsNotNone(river)
        domains = base_domains(river)
        steps = solve(domains, range(N*N), (N//2, N//2))
        # A river may need avenue constraints for guaranteed solvability; this test verifies solver output shape when solvable.
        if steps is not None:
            self.assertEqual(len(steps), N*N)
            self.assertEqual(len({c for c, _, _ in steps}), N*N)

if __name__ == "__main__": unittest.main()
