"""Central configuration for Self-Assembling World."""
W, H = 1080, 1920
N = 15
TW, TH = 68, 40
OX, OY = W // 2, 720
FPS = 60
BUILD_SECONDS = 11.0
TITLE = "SELF-ASSEMBLING WORLD"
DIRS = ((0, -1), (1, 0), (0, 1), (-1, 0))
MID = ((0.5, 0.0), (1.0, 0.5), (0.5, 1.0), (0.0, 0.5))
MIN_ZOOM, MAX_ZOOM = 1.0, 3.5

def opposite(d: int) -> int:
    return (d + 2) % 4
