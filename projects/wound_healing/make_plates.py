"""Procedural 16-bit base plates for the wound_healing reel.

Run:  python projects/wound_healing/make_plates.py
Coordinates must match storyboard.json: macro cut centre = (135, 300);
micro skin top = 120, capillary y ~ 250. The engine draws the cut (V-shaped gap at x=135), blood,
clot, cells and new tissue, so the micro plate is INTACT skin.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / ".agents/skills/pixel-science-reel/scripts"))
from plate_kit import W, H, X, Y, ell, ell_d, ramp, outline, save  # noqa: E402

OUT = Path(__file__).parent / "frames"
rng = np.random.default_rng(11)
SKIN, CAP = 120, 250


def macro():
    img = np.zeros((H, W, 3), np.uint8)
    ramp(img, np.ones((H, W), bool), [(30, 30, 44), (20, 20, 32), (12, 12, 20)], ell_d(135, 300, 240, 320) - 0.2)
    img[(X % 15 == 0) | (Y % 15 == 0)] = (36, 36, 54)
    # Forearm coming up from the bottom, slightly tapered toward the wrist
    half = 78 - (480 - Y) * 0.06
    arm = np.abs(X - 135) <= half  # runs off the top of the frame toward the wrist
    ramp(img, arm, [(252, 214, 180), (240, 190, 152), (220, 162, 126), (190, 130, 100)],
         np.abs(X - 128) / np.maximum(half, 1) * 0.9)
    outline(img, arm, (120, 70, 50))
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    for vx in (112, 150):  # faint veins
        pts = [(vx + 6 * np.sin(y / 30.0), y) for y in range(0, 480, 4)]
        d.line(pts, fill=(196, 160, 170), width=2)
    for _ in range(70):  # fine arm hairs
        x, y = rng.uniform(70, 200), rng.uniform(10, 470)
        if abs(x - 135) < 78 - (480 - y) * 0.06 - 4:
            d.line([(x, y), (x + 3, y - 4)], fill=(170, 120, 90), width=1)
    return np.array(im)


def micro():
    img = np.zeros((H, W, 3), np.uint8)
    epi = (Y >= SKIN) & (Y < 140)
    ramp(img, epi, [(250, 214, 184), (238, 190, 156), (214, 160, 130)], (Y - SKIN) / 20)
    img[(Y >= SKIN - 2) & (Y < SKIN)] = (255, 232, 208)
    der = (Y >= 140) & (Y < 340)
    ramp(img, der, [(246, 166, 160), (234, 140, 138), (218, 118, 120)], (Y - 140) / 200 + np.sin(X / 7.0 + Y / 11.0) * 0.08)
    for _ in range(170):
        x, y = rng.integers(0, W - 10), rng.integers(146, 336)
        for k in range(10):
            img[y + int(round(np.sin((x + k) / 2.5))), x + k] = (252, 186, 178)
    cy = CAP + 4 * np.sin(X / 40.0)
    cap = np.abs(Y - cy) < 6
    ramp(img, cap, [(236, 70, 70), (196, 34, 40), (150, 20, 30)], np.abs(Y - cy) / 6)
    img[np.abs(Y - cy - 6) < 1] = (130, 30, 40)
    img[np.abs(Y - cy + 6) < 1] = (130, 30, 40)
    fat = (Y >= 340) & (Y < 430)
    img[fat] = (214, 170, 60)
    for fy in range(346, 442, 14):
        for fx in range((fy // 14) % 2 * 7, W + 14, 14):
            c = ell(fx, fy, 7, 7) & fat
            ramp(img, c, [(255, 238, 140), (250, 214, 84), (226, 182, 60)], ell_d(fx - 2, fy - 2, 9, 9))
            outline(img, c, (176, 130, 40))
    mus = Y >= 430
    ramp(img, mus, [(170, 46, 56), (140, 30, 44), (110, 20, 34)], (Y - 430) / 50 + ((Y // 3) % 2) * 0.25)
    return img


if __name__ == "__main__":
    save(macro(), OUT, "macro_clean.png")
    save(micro(), OUT, "micro_clean.png")
    print("plates ->", OUT)
