"""World state, simulation updates and isometric scene drawing."""
import math
import random
from collections import deque
import pygame
from config import W, H, N, TW, TH, OX, OY, TITLE, BUILD_SECONDS, MID, DIRS, opposite
from engine.tiles import TILES, neighbours
from engine.river_generator import new_city, river_path, base_domains
from engine.wfc import solve
from rendering.geometry import iso, shade
from rendering.sprites import ground_sprite, structure_sprite
# ---------------------------------------------------------------- the world
class World:
    def __init__(self):
        self.sprites = {}
        self.t = 0.0
        self.manual_night = None
        self.events, self.target = [], 0.0
        self.stars = [(random.random() * W, random.random() * 1100, random.random() * 6.3) for _ in range(130)]
        self.font_big = pygame.font.SysFont("bahnschrift,segoeui,arial", 58, bold=True)
        self.font_small = pygame.font.SysFont("consolas,couriernew,monospace", 30)
        self.reset()

    def reset(self):
        self.river, steps = new_city()
        self.placed = [None] * (N * N)
        self.born = [0.0] * (N * N)
        self.seed = [random.randrange(10 ** 6) for _ in range(N * N)]
        self.counts = [len(TILES)] * (N * N)
        self.pins, self.cars = {}, []
        self.queue = deque(steps)
        self.rate = len(steps) / BUILD_SECONDS
        self.budget, self.done_at, self.night, self.start = 0.0, None, 0.0, self.t
        self.manual_night = None
        self.events.append(("new", None))

    # ---- editing
    def rebuild(self, river, pins, centre):
        changed = {c for c in set(river) | set(self.river) if river.get(c) != self.river.get(c)}
        changed.add(centre)
        finished = [(c, t) for c, t, _ in self.queue]
        current = self.placed[:]
        for c, t in finished:                       # tiles still waiting to drop
            current[c] = t
        for radius in range(2, N + 1):
            region = {c for c in range(N * N)
                      if any(max(abs(c % N - x % N), abs(c // N - x // N)) <= radius for x in changed)}
            dom = base_domains(river)
            for c in range(N * N):
                if c not in region:
                    dom[c] &= 1 << current[c]
                elif c in pins:
                    dom[c] = 1 << pins[c]
            if not all(dom):
                continue
            steps = solve(dom, region, (centre % N, centre // N))
            if steps:
                self.river, self.pins = river, pins
                for c, t in current_items(current):
                    if c not in region and self.placed[c] is None:
                        self.placed[c], self.born[c] = t, self.t
                for c in region:
                    self.placed[c] = None
                    self.seed[c] = random.randrange(10 ** 6)
                self.cars = [car for car in self.cars if car[0] not in region]
                self.queue = deque(steps)
                self.rate = max(25.0, len(steps) / 2.0)
                self.budget = 0.0
                return True

    def click(self, pos, button):
        x, y = pos[0] - OX, pos[1] - OY
        i = math.floor((x / (TW / 2) + y / (TH / 2)) / 2)
        j = math.floor((y / (TH / 2) - x / (TW / 2)) / 2)
        if not (0 <= i < N and 0 <= j < N):
            return
        c = j * N + i
        if button == 1:
            pins = dict(self.pins)
            if c in self.river:
                for k, t in enumerate(TILES):
                    if t.kind == "bridge" and frozenset(t.dirs("W")) == self.river[c]:
                        pins[c] = k
                        if self.rebuild(self.river, pins, c):
                            self.events.append(("landmark", None))
            else:
                pins[c] = next(k for k, t in enumerate(TILES) if t.kind == "landmark")
                if self.rebuild(self.river, pins, c):
                    self.events.append(("landmark", None))
        elif button == 3:
            river = river_path((i, j))
            if river:
                if self.rebuild(river, {p: t for p, t in self.pins.items() if p not in river}, c):
                    self.events.append(("river", None))

    # ---- simulation
    def update(self, dt):
        self.t += dt
        if self.queue:
            ramp = min(1.0, 0.25 + (self.t - self.start) / 3.0)   # slow, then avalanche
            self.budget += dt * self.rate * ramp * 1.15
            while self.queue and self.budget >= 1:
                self.budget -= 1
                c, t, self.counts = self.queue.popleft()
                self.placed[c], self.born[c] = t, self.t
                filled = sum(p is not None for p in self.placed) / (N * N)
                tall = TILES[t].kind in ("tower", "landmark")     # pitch climbs as the city fills
                self.events.append(("land", (int(filled * 14) + random.randrange(3), tall)))
            self.done_at = None
        elif self.done_at is None:
            self.done_at = self.t
            self.events.append(("solved", None))

        target = 0.0
        if self.done_at is not None and self.t - self.done_at > 2.0:
            target = 1.0
        if self.manual_night is not None:
            target = self.manual_night
        if target != self.target:
            self.target = target
            if target == 1.0:
                self.events.append(("night", None))
            elif not self.queue:
                self.events.append(("day", None))
        self.night += max(-dt / 3.0, min(dt / 3.0, target - self.night))

        roads = [c for c in range(N * N) if self.placed[c] is not None and TILES[self.placed[c]].dirs("R")]
        if roads and len(self.cars) < min(34, len(roads) // 2) and random.random() < dt * 14:
            c = random.choice(roads)
            exits = TILES[self.placed[c]].dirs("R")
            self.cars.append([c, random.choice(exits), random.choice(exits), 0.0,
                              random.choice([(255, 84, 112), (255, 214, 80), (90, 230, 255), (245, 245, 255)])])
        alive = []
        for car in self.cars:
            car[3] += dt * 1.6
            if car[3] >= 1:
                nxt = dict(neighbours(car[0])).get(car[2])
                if nxt is None or self.placed[nxt] is None:
                    continue
                back = opposite(car[2])
                exits = TILES[self.placed[nxt]].dirs("R")
                if back not in exits:
                    continue
                car[0], car[1], car[3] = nxt, back, car[3] - 1
                car[2] = random.choice([d for d in exits if d != back] or [back])
            alive.append(car)
        self.cars = alive

    # ---- rendering
    def sprite(self, kind, t, night, variant):
        key = (kind, t, night, variant)
        if key not in self.sprites:
            make = ground_sprite(TILES[t], night) if kind == "g" else structure_sprite(TILES[t], night, t * 97 + variant)
            self.sprites[key] = make
        return self.sprites[key]

    def blit_mix(self, surf, kind, t, variant, x, y):
        if self.night < 0.999:
            surf.blit(self.sprite(kind, t, False, variant), (x, y))
        if self.night > 0.001:
            s = self.sprite(kind, t, True, variant)
            s.set_alpha(int(255 * self.night))
            surf.blit(s, (x, y))

    def draw(self, surf):
        n = self.night
        top = lerp((58, 70, 132), (6, 6, 22), n)
        bottom = lerp((236, 150, 150), (38, 18, 66), n)
        for y in range(0, H, 8):
            surf.fill(lerp(top, bottom, y / H), (0, y, W, 8))
        if n > 0.05:
            for x, y, ph in self.stars:
                b = int(255 * n * (0.55 + 0.45 * math.sin(self.t * 2 + ph)))
                surf.fill((b, b, min(255, b + 30)), (x, y, 3, 3))

        order = sorted(range(N * N), key=lambda c: (c % N + c // N, c % N))
        lift = {}
        for c in order:
            i, j = c % N, c // N
            x, y = OX + (i - j) * TW / 2, OY + (i + j) * TH / 2
            t = self.placed[c]
            if t is None:                                    # undecided: flickering hologram
                certainty = 1 - self.counts[c] / len(TILES)
                flick = 0.5 + 0.5 * math.sin(self.t * 5 + self.seed[c])
                col = lerp((70, 80, 170), (90, 255, 230), certainty * 0.8 + flick * 0.2)
                z = 6 + 5 * flick
                pts = [iso(u, v, z, x, y) for u, v in ((.08, .08), (.92, .08), (.92, .92), (.08, .92))]
                pygame.draw.polygon(surf, col, pts, 2)
                continue
            age = self.t - self.born[c]
            z = 260 * max(0.0, 1 - age / 0.35) ** 2
            if 0.35 < age < 0.6:
                z = 9 * math.sin((age - 0.35) / 0.25 * math.pi)
            lift[c] = z
            self.blit_mix(surf, "g", t, 0, x - TW / 2 - 1, y - 1 - z)
            if 0.3 < age < 0.75:
                k = (age - 0.3) / 0.45
                pts = [iso(u, v, 0, x, y) for u, v in ((-k / 3, -k / 3), (1 + k / 3, -k / 3),
                                                       (1 + k / 3, 1 + k / 3), (-k / 3, 1 + k / 3))]
                pygame.draw.polygon(surf, lerp((180, 255, 245), bottom, k), pts, 2)

        for c in self.river:                                 # shimmering water
            if self.placed[c] is None or TILES[self.placed[c]].kind != "river":
                continue
            i, j = c % N, c // N
            x, y = OX + (i - j) * TW / 2, OY + (i + j) * TH / 2 - lift.get(c, 0)
            for k, d in enumerate(sorted(self.river[c])):
                p = (self.t * 0.6 + self.seed[c] * 0.13 + k * 0.5) % 1
                mx, my = MID[d]
                px, py = iso(0.5 + (mx - 0.5) * p, 0.5 + (my - 0.5) * p, 0, x, y)
                pygame.draw.line(surf, lerp((215, 248, 255), (90, 200, 255), n), (px - 5, py), (px + 5, py), 2)

        cars_by_cell = {}
        for car in self.cars:
            cars_by_cell.setdefault(car[0], []).append(car)
        for c in order:
            t = self.placed[c]
            if t is None:
                continue
            i, j = c % N, c // N
            x, y = OX + (i - j) * TW / 2, OY + (i + j) * TH / 2
            for _c, a, b, p, col in cars_by_cell.get(c, []):
                (au, av), (bu, bv), q = MID[a], MID[b], 1 - p
                u = q * q * au + 2 * q * p * 0.5 + p * p * bu
                v = q * q * av + 2 * q * p * 0.5 + p * p * bv
                px, py = iso(u, v, 3 if TILES[t].kind != "bridge" else 6, x, y)
                if n > 0.5:
                    pygame.draw.circle(surf, shade(col, 0.45), (px, py), 7)
                pygame.draw.circle(surf, col, (px, py), 4)
            if TILES[t].kind not in ("road", "river"):
                self.blit_mix(surf, "s", t, self.seed[c] % 9, x - TW / 2 - 1, y - 199 - lift.get(c, 0))

        solved = sum(p is not None for p in self.placed)
        self.text(surf, self.font_big, TITLE, 420, (255, 255, 255))
        status = "world solved" if solved == N * N else f"collapsing possibilities  {solved * 100 // (N * N):3d}%"
        self.text(surf, self.font_small, status, 490, (150, 255, 232))
        pygame.draw.rect(surf, (90, 255, 230), (W / 2 - 250, 525, 500 * solved / (N * N), 5))

    def text(self, surf, font, msg, y, colour):
        img = font.render(msg, True, colour)
        surf.blit(img, img.get_rect(center=(W / 2, y)))


def current_items(current):
    return ((c, t) for c, t in enumerate(current) if t is not None)


def lerp(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


