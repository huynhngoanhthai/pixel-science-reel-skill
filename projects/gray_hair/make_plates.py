"""Procedural 16-bit base plates for the gray_hair reel.

Run:  python projects/gray_hair/make_plates.py
Coordinates must match storyboard.json: macro scalp root = (135, 300);
micro skin top = 110, follicle x = 175, bulb center y = 352. The engine draws the hair shaft,
melanocytes, melanin and peroxide bubbles, so the micro plate has an EMPTY follicle.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / ".agents/skills/pixel-science-reel/scripts"))
from plate_kit import W, H, X, Y, THR, ell, ell_d, ramp, outline, save  # noqa: E402

OUT = Path(__file__).parent / "frames"
rng = np.random.default_rng(5)
FX, SKIN, BULB = 175, 110, 352


def macro():
    img = np.zeros((H, W, 3), np.uint8)
    ramp(img, np.ones((H, W), bool), [(14, 32, 38), (8, 20, 24), (4, 10, 12)], ell_d(135, 200, 220, 330) - 0.3)
    img[(X % 15 == 0) | (Y % 15 == 0)] = (19, 48, 56)
    scalp = ell(135, 620, 280, 320)  # dome top at y=300
    ramp(img, scalp, [(246, 204, 170), (232, 178, 140), (206, 148, 114)], ell_d(80, 330, 260, 200) * 0.8)
    outline(img, scalp, (120, 66, 50))
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    # Thick dark hair: strands rooted on the dome, sweeping up and slightly left
    roots = []
    for _ in range(260):
        x0 = float(rng.uniform(-20, 290))
        y0 = 620 - 320 * np.sqrt(max(0.0, 1 - ((x0 - 135) / 280) ** 2)) + rng.uniform(1, 30)
        roots.append((x0, y0))
    roots.sort(key=lambda r: -r[1])  # back rows first
    for x0, y0 in roots:
        length = rng.uniform(170, 300)
        bend = rng.uniform(-70, -20)
        pts = [(x0 + bend * (s / length) ** 2, y0 - s) for s in range(0, int(length), 3)]
        shade = rng.choice([0, 1, 2])
        d.line(pts, fill=[(36, 24, 20), (52, 34, 26), (70, 46, 34)][shade], width=3)
        d.line(pts, fill=[(64, 44, 34), (88, 60, 44), (110, 76, 56)][shade], width=1)
    return np.array(im)


def micro():
    img = np.zeros((H, W, 3), np.uint8)
    # Epidermis 110..128
    epi = (Y >= SKIN) & (Y < 128)
    ramp(img, epi, [(250, 214, 184), (238, 190, 156), (214, 160, 130)], (Y - SKIN) / 18)
    img[(Y >= SKIN - 2) & (Y < SKIN)] = (255, 232, 208)
    # Dermis 128..330 with wavy collagen fibres
    der = (Y >= 128) & (Y < 330)
    ramp(img, der, [(246, 166, 160), (234, 140, 138), (218, 118, 120)], (Y - 128) / 202 + np.sin(X / 7.0 + Y / 11.0) * 0.08)
    for _ in range(160):
        x, y = rng.integers(0, W - 10), rng.integers(134, 326)
        for k in range(10):
            yy = y + int(round(np.sin((x + k) / 2.5)))
            img[yy, x + k] = (252, 186, 178)
    # Horizontal capillary across the dermis
    cap = (np.abs(Y - (240 + 6 * np.sin(X / 40.0))) < 5)
    ramp(img, cap, [(236, 70, 70), (196, 34, 40), (150, 20, 30)], np.abs(Y - (240 + 6 * np.sin(X / 40.0))) / 5)
    # Subcutaneous fat 330..430
    fat = (Y >= 330) & (Y < 430)
    img[fat] = (214, 170, 60)
    for cy in range(336, 432, 14):
        for cx in range((cy // 14) % 2 * 7, W + 14, 14):
            c = ell(cx, cy, 7, 7) & fat
            ramp(img, c, [(255, 238, 140), (250, 214, 84), (226, 182, 60)], ell_d(cx - 2, cy - 2, 9, 9))
            outline(img, c, (176, 130, 40))
    # Muscle 430..480
    mus = Y >= 430
    ramp(img, mus, [(170, 46, 56), (140, 30, 44), (110, 20, 34)], (Y - 430) / 50 + ((Y // 3) % 2) * 0.25)

    # Hair follicle: outer sheath tube + bulb, empty channel for the shaft
    tube = (np.abs(X - FX) <= 14) & (Y >= SKIN - 1) & (Y <= BULB - 10)
    bulb = ell(FX, BULB, 26, 28)
    fol = tube | bulb
    ramp(img, fol, [(252, 200, 186), (240, 176, 164)], np.abs(X - FX) / 26)
    outline(img, fol, (150, 70, 72))
    chan = (np.abs(X - FX) <= 6) & (Y >= SKIN - 1) & (Y <= BULB - 20)
    img[chan] = (214, 134, 130)
    img[chan & ((np.abs(X - FX) == 6))] = (180, 100, 100)
    # Dermal papilla with capillary loop at the bulb base
    pap = ell(FX, BULB + 12, 11, 10)
    ramp(img, pap, [(236, 120, 140), (210, 90, 116)], ell_d(FX, BULB + 12, 11, 10))
    outline(img, pap, (140, 40, 60))
    img[ell(FX, BULB + 14, 5, 5) & ~ell(FX, BULB + 14, 3, 3)] = (200, 30, 40)
    # Sebaceous gland (left of the follicle)
    for cx, cy in ((154, 168), (148, 180), (158, 186)):
        g = ell(cx, cy, 8, 7)
        ramp(img, g, [(255, 240, 170), (240, 210, 120)], ell_d(cx - 2, cy - 2, 10, 9))
        outline(img, g, (170, 130, 60))
    # Arrector pili muscle (right side, diagonal)
    am = (np.abs((X - 190) * 0.75 + (Y - 210)) < 4) & (X > 188) & (X < 250)
    ramp(img, am, [(214, 84, 96), (176, 56, 72)], (THR > 0.5).astype(float))
    return img


if __name__ == "__main__":
    save(macro(), OUT, "macro_clean.png")
    save(micro(), OUT, "micro_clean.png")
    print("plates ->", OUT)
