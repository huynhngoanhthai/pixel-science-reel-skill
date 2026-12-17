"""Procedural 16-bit base plates for the melon_tea (trà bí đao) reel.

Run:  python projects/melon_tea/make_plates.py
Coordinates must match storyboard.json: macro cutting board centre = (135, 350);
micro pot interior x 48..222, y 176..372 (empty: the engine draws melon, sugar, liquid, steam, flame).
"""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / ".agents/skills/pixel-science-reel/scripts"))
from plate_kit import W, H, X, Y, THR, ell, ell_d, ramp, outline, save  # noqa: E402

OUT = Path(__file__).parent / "frames"


def tiles(img, mask, c_tile, c_grout, size=18):
    ramp(img, mask, c_tile, ((X % size) + (Y % size)) / (2 * size))
    img[mask & ((X % size == 0) | (Y % size == 0))] = c_grout


def macro():
    img = np.zeros((H, W, 3), np.uint8)
    wall = Y < 300
    tiles(img, wall, [(250, 244, 226), (236, 228, 206), (220, 210, 186)], (180, 168, 148))
    # Window with green leaves outside (top)
    win = (X > 70) & (X < 200) & (Y > 40) & (Y < 150)
    ramp(img, win, [(196, 232, 250), (150, 206, 238)], (Y - 40) / 110)
    for cx, cy in ((90, 140), (110, 132), (180, 136), (160, 144)):
        img[ell(cx, cy, 16, 10) & win] = (92, 160, 72)
    img[win & ((np.abs(X - 135) < 2) | (np.abs(Y - 95) < 2))] = (150, 110, 80)
    outline(img, win, (120, 84, 60))
    # Wooden counter
    counter = Y >= 300
    ramp(img, counter, [(200, 140, 90), (176, 116, 72), (150, 96, 58)], (Y - 300) / 180 + np.sin(X / 6.0 + Y / 30.0) * 0.06)
    img[(Y >= 298) & (Y < 302)] = (120, 76, 48)
    # Cutting board
    board = (np.abs(X - 135) < 100) & (np.abs(Y - 360) < 40)
    board &= ~(((np.abs(X - 135) > 94) & (np.abs(Y - 360) > 34)))
    ramp(img, board, [(246, 214, 160), (232, 196, 140), (214, 176, 120)], (Y - 320) / 80 + np.sin(Y / 3.0) * 0.08)
    outline(img, board, (130, 90, 56))
    img[ell(222, 360, 4, 4)] = (130, 90, 56)  # hanging hole
    return img


def micro():
    img = np.zeros((H, W, 3), np.uint8)
    # Dark kitchen backdrop (labels sit in the top 110 px)
    tiles(img, np.ones((H, W), bool), [(30, 40, 46), (24, 32, 38), (18, 24, 28)], (14, 18, 22), size=24)
    # Stove body + burner grate
    stove = Y >= 400
    ramp(img, stove, [(70, 74, 82), (52, 56, 62), (36, 38, 44)], (Y - 400) / 80)
    img[(Y >= 398) & (Y < 401)] = (110, 114, 122)
    for kx in (40, 230):
        img[ell(kx, 446, 10, 10)] = (24, 24, 28)
        img[ell(kx, 446, 6, 6)] = (190, 190, 196)
    grate = (Y >= 376) & (Y < 384) & (X > 50) & (X < 220)
    img[grate] = (30, 30, 34)
    for gx in range(60, 216, 26):
        img[(np.abs(X - gx) < 3) & (Y >= 376) & (Y < 400)] = (30, 30, 34)
    # Pot: steel walls, cutaway interior
    body = (X >= 40) & (X <= 230) & (Y >= 168) & (Y <= 380)
    ramp(img, body, [(214, 220, 228), (176, 182, 192), (130, 136, 146)], np.abs(X - 110) / 140)
    inner = (X >= 48) & (X <= 222) & (Y >= 176) & (Y <= 372)
    ramp(img, inner, [(70, 74, 84), (52, 56, 64), (40, 42, 50)], (Y - 176) / 196)
    img[(Y >= 164) & (Y < 170) & (X >= 34) & (X <= 236)] = (232, 236, 240)  # rim
    for hx in (22, 248):  # handles
        h = (np.abs(X - hx) < 12) & (Y >= 186) & (Y < 196)
        img[h] = (40, 40, 44)
    outline(img, body, (40, 44, 52))
    return img


if __name__ == "__main__":
    save(macro(), OUT, "macro_clean.png")
    save(micro(), OUT, "micro_clean.png")
    print("plates ->", OUT)
