
"""Launch Self-Assembling World."""
import sys
import time
import webbrowser

import pygame

from config import W, H, FPS, TITLE
from audio.sound_engine import RATE, Sounds
from simulation.world import World
from rendering.camera import Camera
from recording.video_recorder import record, OUT

INSTAGRAM_URL = "https://www.instagram.com/build_with_yaash/"


def main():
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

    pygame.mixer.pre_init(RATE, -16, 2, 512)
    pygame.init()

    desktop = pygame.display.get_desktop_sizes()[0]
    scale = min(1.0, (desktop[1] - 100) / H)

    size = (
        max(360, int(W * scale)),
        max(640, int(H * scale))
    )

    screen = pygame.display.set_mode(size, pygame.RESIZABLE)
    canvas = pygame.Surface((W, H))

    sounds = Sounds()
    world = World()
    camera = Camera()
    clock = pygame.time.Clock()
    paused = False
    running = True

    # Creator footer
    footer_font = pygame.font.SysFont("Arial", 24, bold=True)
    footer_text = footer_font.render(
        "@BUILD_WITH_YAASH  ↗",
        True,
        (255, 255, 255)
    )

    footer_rect = footer_text.get_rect()
    footer_rect.bottomright = (W - 35, H - 28)
    footer_rect.inflate_ip(32, 20)

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.VIDEORESIZE:
                size = event.size
                screen = pygame.display.set_mode(
                    size,
                    pygame.RESIZABLE
                )

            else:
                camera.handle_event(event, size)

                if event.type == pygame.MOUSEBUTTONDOWN:
                    canvas_pos = camera.window_to_canvas(
                        event.pos,
                        size
                    )

                    # Instagram footer click
                    if event.button == 1 and footer_rect.collidepoint(canvas_pos):
                        webbrowser.open(INSTAGRAM_URL)

                    # City interaction
                    elif event.button in (1, 3):
                        world.click(canvas_pos, event.button)

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False

                    elif event.key == pygame.K_m:
                        sounds.toggle()

                    elif event.key == pygame.K_n:
                        world.reset()

                    elif event.key == pygame.K_SPACE:
                        paused = not paused

                    elif event.key == pygame.K_l:
                        world.manual_night = (
                            0.0 if world.night > 0.5 else 1.0
                        )

                    elif event.key == pygame.K_HOME:
                        camera.reset()

                    elif event.key == pygame.K_s:
                        OUT.mkdir(exist_ok=True)
                        filename = f"shot_{time.strftime('%H%M%S')}.png"
                        pygame.image.save(canvas, str(OUT / filename))

                    elif event.key == pygame.K_v:
                        record(world, sounds, canvas, screen, size)
                        clock.tick()

        if not paused:
            world.update(dt)

        camera.update(dt)

        sounds.play(world.events)
        world.events.clear()

        # Draw city
        world.draw(canvas)

        # Draw creator footer
        footer_bg = pygame.Surface(
            footer_rect.size,
            pygame.SRCALPHA
        )

        pygame.draw.rect(
            footer_bg,
            (15, 20, 35, 220),
            footer_bg.get_rect(),
            border_radius=12
        )

        canvas.blit(footer_bg, footer_rect.topleft)

        text_rect = footer_text.get_rect(
            center=footer_rect.center
        )
        canvas.blit(footer_text, text_rect)

        # Render final frame
        camera.render(canvas, screen)

        pygame.display.set_caption(
            f"{TITLE} | {clock.get_fps():.0f} FPS | Zoom {camera.zoom:.1f}x"
        )

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
