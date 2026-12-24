
import subprocess
from pathlib import Path
import imageio_ffmpeg

ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

video = Path("output/reel_20261224_203039.mp4")
gif = Path("output/demo.gif")

command = [
    ffmpeg,
    "-y",
    "-ss", "2",
    "-t", "8",
    "-i", str(video),
    "-vf",
    "fps=10,scale=540:-1:flags=lanczos,split[s0][s1];"
    "[s0]palettegen=max_colors=128[p];"
    "[s1][p]paletteuse=dither=bayer:bayer_scale=5",
    str(gif)
]

subprocess.run(command, check=True)

print(f"\nGIF created: {gif.resolve()}")
print(f"GIF size: {gif.stat().st_size / (1024 * 1024):.2f} MB")
