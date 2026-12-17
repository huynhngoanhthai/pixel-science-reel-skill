"""Procedural 16-bit base plates for the leukemia reel.

Run:  python projects/leukemia/make_plates.py
Coordinates must match storyboard.json: macro marrow window centre = (135, 300) (rx 16, ry 70);
micro blood vessel lumen y 118..158, marrow y 166..400 (EMPTY: the engine draws every cell).
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / ".agents/skills/pixel-science-reel/scripts"))
from plate_kit import W, H, X, Y, ell, ell_d, ramp, outline, save  # noqa: E402

OUT = Path(__file__).parent / "frames"
rng = np.random.default_rng(21)


def macro():
    img = np.zeros((H, W, 3), np.uint8)
    ramp(img, np.ones((H, W), bool), [(30, 30, 44), (20, 20, 32), (12, 12, 20)], ell_d(135, 300, 240, 320) - 0.2)
    img[(X % 15 == 0) | (Y % 15 == 0)] = (36, 36, 54)
    # Thigh, drawn see-through so the femur shows (anatomy-book style)
    leg = np.abs(X - 135) <= 96 - (480 - Y) * 0.03
    ramp(img, leg, [(214, 168, 146), (196, 148, 128), (172, 124, 108)], np.abs(X - 128) / 96)
    outline(img, leg, (110, 66, 52))
    bone = (np.abs(X - 135) <= 24 + 3 * np.sin(Y / 50.0)) | ell(135, 452, 46, 30)
    ramp(img, bone, [(250, 242, 220), (232, 220, 190), (206, 190, 156)], np.abs(X - 128) / 30)
    outline(img, bone, (130, 110, 80))
    # Cut-away window into the marrow cavity
    win = ell(135, 300, 16, 70)
    ramp(img, win, [(196, 52, 62), (160, 36, 50), (120, 24, 40)], ell_d(130, 290, 16, 70) + np.sin(X * 1.3 + Y * 0.7) * 0.15)
    outline(img, win, (90, 60, 40))
    return img


def micro():
    img = np.zeros((H, W, 3), np.uint8)
    # Blood vessel (sinusoid) across the top
    wall = ((Y >= 110) & (Y < 118)) | ((Y >= 158) & (Y < 166))
    ramp(img, wall, [(250, 180, 180), (230, 150, 156)], ((Y // 2) % 2) * 0.6)
    lumen = (Y >= 118) & (Y < 158)
    ramp(img, lumen, [(150, 30, 40), (120, 20, 32), (96, 14, 26)], np.abs(Y - 138) / 20)
    # Marrow stroma
    mar = (Y >= 166) & (Y < 400)
    ramp(img, mar, [(196, 84, 94), (176, 64, 78), (154, 48, 64)], (Y - 166) / 234 + np.sin(X / 9.0 + Y / 13.0) * 0.12)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    pts = [(float(rng.uniform(0, W)), float(rng.uniform(172, 396))) for _ in range(60)]
    for i, (x, y) in enumerate(pts):  # reticular fibre network
        x2, y2 = pts[(i * 7 + 3) % len(pts)]
        if abs(x2 - x) < 60 and abs(y2 - y) < 60:
            d.line([(x, y), (x2, y2)], fill=(214, 118, 124), width=1)
    img = np.array(im)
    for cx, cy, r in ((26, 214, 13), (246, 330, 12), (36, 372, 11), (232, 198, 10)):  # fat cells
        f = ell(cx, cy, r, r)
        ramp(img, f, [(255, 240, 150), (248, 214, 96)], ell_d(cx - 3, cy - 3, r + 3, r + 3))
        outline(img, f, (176, 130, 40))
    # Spongy bone (trabeculae) at the bottom
    tb = Y >= 400 + 8 * np.sin(X / 17.0)
    ramp(img, tb, [(250, 240, 214), (232, 218, 186), (206, 190, 156)], (Y - 400) / 80 + ((X // 6 + Y // 6) % 2) * 0.2)
    outline(img, tb, (150, 120, 80))
    return img


if __name__ == "__main__":
    save(macro(), OUT, "macro_clean.png")
    save(micro(), OUT, "micro_clean.png")
    print("plates ->", OUT)
