"""Vertical MP4 recorder with synchronized synthesized soundtrack."""
import subprocess
import time
from pathlib import Path
import pygame
from config import W, H, FPS
OUT = Path(__file__).resolve().parents[1] / "output"
def record(world, sounds, canvas, screen, window_size, seconds=21):
    try:
        import imageio_ffmpeg
    except ImportError:
        print("To record, run:  python -m pip install imageio-ffmpeg")
        return
    OUT.mkdir(exist_ok=True)
    path = OUT / f"reel_{time.strftime('%Y%m%d_%H%M%S')}.mp4"
    silent, audio = path.with_suffix(".video.mp4"), path.with_suffix(".wav")
    writer = imageio_ffmpeg.write_frames(str(silent), (W, H), fps=FPS, quality=8, macro_block_size=8)
    writer.send(None)
    if sounds.live:
        pygame.mixer.pause()
    world.events.clear()
    world.reset()
    timeline, total = [], int(seconds * FPS)
    for frame in range(total):
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                writer.close()
                world.events.clear()
                if sounds.live and not sounds.muted:
                    pygame.mixer.unpause()
                print("Recording stopped early (video only):", silent)
                return
        world.update(1 / FPS)
        timeline += [(frame / FPS, name, value) for name, value in world.events]
        world.events.clear()
        world.draw(canvas)
        writer.send(pygame.image.tobytes(canvas, "RGB"))
        if frame % 6 == 0:
            screen.blit(pygame.transform.smoothscale(canvas, window_size), (0, 0))
            pygame.display.set_caption(f"RECORDING {frame * 100 // total}%  (ESC to stop)")
            pygame.display.flip()
    writer.close()
    sounds.soundtrack(timeline, total / FPS, audio)
    done = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
                           "-i", str(silent), "-i", str(audio), "-c:v", "copy",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", str(path)])
    if sounds.live and not sounds.muted:
        pygame.mixer.unpause()
    if done.returncode:
        print("Could not join sound and video; both files are in", OUT)
        return
    silent.unlink()
    audio.unlink()
    print("Saved", path)


