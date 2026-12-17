"""Helpers for drawing 16-bit base plates in code on the native 270x480 grid (no AI image generator needed)."""
from pathlib import Path
import numpy as np
from PIL import Image

W, H = 270, 480
Y, X = np.mgrid[0:H, 0:W]
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0
THR = BAYER[Y % 4, X % 4]


def ell(cx, cy, rx, ry):
    return ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 <= 1.0


def ell_d(cx, cy, rx, ry):
    return np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)


def ramp(img, mask, colors, t):
    """Ordered-dither a 0..1 field `t` across a list of palette colors inside `mask`."""
    t = np.clip(t, 0, 1) * (len(colors) - 1)
    lo = np.floor(t).astype(int)
    idx = np.clip(lo + (t - lo > THR), 0, len(colors) - 1)
    pal = np.array(colors, np.uint8)
    img[mask] = pal[idx[mask]]


def outline(img, mask, color):
    edge = mask & ~(np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1))
    img[edge] = color


def save(arr, out_dir: Path, name: str):
    out_dir.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr).resize((W * 4, H * 4), Image.Resampling.NEAREST).save(out_dir / name)
