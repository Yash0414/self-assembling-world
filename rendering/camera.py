"""Smooth cursor-anchored zoom and middle-mouse panning."""
from dataclasses import dataclass
import pygame
from config import W, H, MIN_ZOOM, MAX_ZOOM

@dataclass
class Camera:
    zoom: float = 1.0
    target_zoom: float = 1.0
    offset_x: float = 0.0
    offset_y: float = 0.0
    target_offset_x: float = 0.0
    target_offset_y: float = 0.0
    dragging: bool = False
    last_mouse: tuple[int, int] = (0, 0)
    anchor: tuple[float, float] | None = None

    def handle_event(self, event, window_size):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 2:
            self.dragging = True
            self.last_mouse = event.pos
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 2:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            dx = event.pos[0] - self.last_mouse[0]
            dy = event.pos[1] - self.last_mouse[1]
            self.offset_x += dx
            self.offset_y += dy
            self.target_offset_x += dx
            self.target_offset_y += dy
            self.last_mouse = event.pos
        elif event.type == pygame.MOUSEWHEEL:
            mouse = pygame.mouse.get_pos()
            self.set_zoom(self.target_zoom * (1.16 ** event.y), mouse, window_size)

    def set_zoom(self, value, mouse, window_size):
        old = self.target_zoom
        new = max(MIN_ZOOM, min(MAX_ZOOM, value))
        if abs(new-old) < 1e-6: return
        # Keep the world point under the cursor stationary as the target zoom changes.
        sx, sy = window_size
        cx, cy = sx/2, sy/2
        world_x = (mouse[0] - cx - self.target_offset_x) / old
        world_y = (mouse[1] - cy - self.target_offset_y) / old
        self.target_zoom = new
        self.target_offset_x = mouse[0] - cx - world_x * new
        self.target_offset_y = mouse[1] - cy - world_y * new

    def reset(self):
        self.zoom = self.target_zoom = 1.0
        self.offset_x = self.offset_y = 0.0
        self.target_offset_x = self.target_offset_y = 0.0
        self.dragging = False

    def update(self, dt):
        blend = min(1.0, max(0.0, dt * 12.0))
        self.zoom += (self.target_zoom - self.zoom) * blend
        self.offset_x += (self.target_offset_x - self.offset_x) * blend
        self.offset_y += (self.target_offset_y - self.offset_y) * blend

    def render(self, source, destination):
        sw, sh = destination.get_size()
        # Source is aspect-fitted at zoom 1.0, then zoomed around the viewport centre.
        base = min(sw / W, sh / H)
        scale = base * self.zoom
        size = (max(1, int(W*scale)), max(1, int(H*scale)))
        frame = pygame.transform.smoothscale(source, size)
        rect = frame.get_rect(center=(sw/2 + self.offset_x, sh/2 + self.offset_y))
        destination.fill((5, 6, 18))
        destination.blit(frame, rect)

    def window_to_canvas(self, pos, window_size):
        sw, sh = window_size
        base = min(sw / W, sh / H)
        scale = base * self.zoom
        if scale <= 0: return (-1, -1)
        left = sw/2 + self.offset_x - W*scale/2
        top = sh/2 + self.offset_y - H*scale/2
        return ((pos[0]-left)/scale, (pos[1]-top)/scale)
