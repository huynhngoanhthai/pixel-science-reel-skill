"""Procedural 16-bit base plates for the baby_teeth reel (no AI image generator needed).

Run:  python projects/baby_teeth/make_plates.py
Writes frames/macro_clean.png and frames/micro_clean.png (1080x1920, drawn on a 270x480 grid).
Coordinates must match storyboard.json: macro gap gum line = (135, 322), micro gum top = 130.
"""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / ".agents/skills/pixel-science-reel/scripts"))
from plate_kit import W, H, X, Y, THR, ell, ell_d, ramp, outline, save  # noqa: E402

OUT = Path(__file__).parent / "frames"
rng = np.random.default_rng(11)


def tooth(img, cx, top, w, h, gum_side="bottom"):
    m = (X >= cx - w // 2) & (X <= cx + w // 2) & (Y >= top) & (Y <= top + h)
    corner = ((X - (cx - w // 2)) + (Y - top if gum_side == "bottom" else top + h - Y)) < 2
    corner |= (((cx + w // 2) - X) + (Y - top if gum_side == "bottom" else top + h - Y)) < 2
    m &= ~corner
    ramp(img, m, [(255, 255, 250), (246, 242, 226), (214, 206, 186)], (X - (cx - w // 2)) / w * 0.9 + 0.1)
    outline(img, m, (64, 46, 50))


def macro():
    img = np.zeros((H, W, 3), np.uint8)
    # Blueprint background with vignette and grid
    ramp(img, np.ones((H, W), bool), [(14, 32, 38), (8, 20, 24), (4, 10, 12)], ell_d(135, 240, 220, 330) - 0.3)
    grid = ((X % 15 == 0) | (Y % 15 == 0))
    img[grid] = (19, 48, 56)
    # Face (light from upper-left)
    # Full-frame close-up: skin everywhere above a rounded chin, neck in shadow below it
    ramp(img, np.ones((H, W), bool), [(150, 90, 70), (120, 68, 54)], (Y - 380) / 100)
    face = (Y < 250) | ell(135, 250, 240, 212)
    ramp(img, face, [(252, 212, 176), (240, 182, 142), (222, 156, 120), (190, 120, 94)],
         ell_d(95, 250, 230, 300) * 0.9 + (Y - 120) / 900)
    outline(img, face, (110, 58, 44))
    # Cheek blush
    for cx in (40, 230):
        b = ell(cx, 262, 34, 18) & face
        img[b & (THR < 0.5)] = (236, 136, 124)
    # Nose bottom + nostrils
    ramp(img, ell(135, 158, 40, 26) & (Y > 150), [(240, 182, 142), (206, 136, 104)], (Y - 150) / 30)
    for nx in (118, 152):
        img[ell(nx, 170, 8, 5)] = (120, 56, 46)
    img[(np.abs(X - 135) < 2) & (Y > 186) & (Y < 236)] = (222, 150, 116)  # philtrum shade
    # Lips + mouth
    lips = ell(135, 300, 100, 62)
    ramp(img, lips, [(232, 120, 128), (204, 82, 94), (160, 52, 66)], (Y - 238) / 124 * 0.6 + np.abs(X - 135) / 200)
    outline(img, lips, (96, 30, 40))
    img[ell(135, 352, 50, 4) & (THR < 0.6)] = (246, 160, 166)  # lower-lip highlight
    mouth = ell(135, 298, 84, 47)
    ramp(img, mouth, [(84, 22, 34), (52, 12, 22), (30, 6, 14)], 1.0 - ell_d(135, 298, 84, 47))
    outline(img, mouth, (24, 4, 10))
    # Tongue visible behind the lower front teeth (shows through the gap)
    tongue = ell(135, 312, 52, 16) & mouth
    ramp(img, tongue, [(236, 128, 140), (212, 96, 112), (176, 70, 88)], (Y - 296) / 24)
    img[tongue & (np.abs(X - 135) < 1) & (Y < 316)] = (176, 70, 88)
    # Upper gum + teeth
    ug = mouth & (Y >= 252) & (Y < 266)
    ramp(img, ug, [(246, 150, 160), (226, 112, 126)], (Y - 252) / 14)
    for cx in range(75, 200, 20):
        tooth(img, cx, 264, 17, 20, gum_side="top")
    # Lower gum (top edge at y=322) + teeth with a gap at x=135
    lg = mouth & (Y >= 322) & (Y < 340)
    ramp(img, lg, [(246, 150, 160), (226, 112, 126), (190, 84, 100)], (Y - 322) / 18)
    img[mouth & (Y == 322)] = (252, 176, 184)
    for cx in (75, 95, 115, 155, 175, 195):
        tooth(img, cx, 304, 15, 18)
    outline(img, mouth, (24, 4, 10))
    # Chin crease
    img[ell(135, 412, 40, 6) & ~ell(135, 410, 40, 6) & face] = (206, 136, 104)
    return img


def micro():
    img = np.zeros((H, W, 3), np.uint8)
    # Gum 130..178
    gum = (Y >= 130) & (Y < 178)
    ramp(img, gum, [(244, 150, 160), (228, 118, 132), (206, 94, 112)], (Y - 130) / 48 + np.sin(X / 9.0) * 0.06)
    img[(Y >= 128) & (Y < 131)] = (255, 184, 192)
    for _ in range(140):  # tiny capillaries in the gum
        x, y = rng.integers(4, W - 8), rng.integers(140, 172)
        img[y, x:x + rng.integers(3, 8)] = (180, 40, 60)
    # Cortical bone plate 178..192
    cort = (Y >= 178) & (Y < 192)
    ramp(img, cort, [(250, 242, 214), (236, 222, 186)], (Y - 178) / 14)
    img[Y == 178] = (150, 110, 90)
    # Spongy bone 192..392 with dithered trabecular pores (some red marrow)
    sp = (Y >= 192) & (Y < 392)
    ramp(img, sp, [(240, 226, 188), (226, 208, 166), (206, 186, 144)], (Y - 192) / 200 + 0.15)
    for _ in range(420):
        cx, cy = rng.integers(0, W), rng.integers(196, 388)
        rx, ry = rng.integers(3, 8), rng.integers(2, 5)
        p = ell(cx, cy, rx, ry) & sp
        img[p] = (196, 172, 128)
        if rng.random() < 0.35:
            img[ell(cx, cy, max(1, rx - 2), max(1, ry - 1)) & sp] = (196, 112, 104)
        outline(img, p, (176, 150, 110))
    # Inferior alveolar canal: artery + nerve running through the jaw
    canal = (Y >= 360) & (Y < 380)
    ramp(img, canal, [(120, 40, 52), (84, 24, 36)], np.abs(Y - 370) / 10)
    img[(Y >= 364) & (Y < 368)] = (220, 48, 52)
    img[(Y >= 372) & (Y < 375) & (THR < 0.75)] = (250, 216, 96)
    img[(Y == 360) | (Y == 379)] = (150, 110, 90)
    # Lower cortical plate 392..410 then muscle
    lc = (Y >= 392) & (Y < 410)
    ramp(img, lc, [(236, 222, 186), (250, 242, 214)], (Y - 392) / 18)
    img[Y == 409] = (150, 110, 90)
    mus = Y >= 410
    ramp(img, mus, [(170, 46, 56), (140, 30, 44), (110, 20, 34)], (Y - 410) / 70 + ((Y // 3) % 2) * 0.25)
    return img


if __name__ == "__main__":
    save(macro(), OUT, "macro_clean.png")
    save(micro(), OUT, "micro_clean.png")
    print("plates ->", OUT)
