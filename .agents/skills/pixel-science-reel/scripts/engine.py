"""
Universal 16-bit Pixel Science Reel Animation & Compositing Engine (@8bit_sciences style).
Config-driven via storyboard.json. Supports:
  - 5 mechanism presets: 'puncture', 'impact', 'friction', 'internal', 'tooth', 'gray_hair', 'melon_tea', 'wound', 'leukemia'
  - Hybrid mode: automatically uses external AI video clips (clips/shot_01.mp4, clips/shot_06.mp4)
    when present, or drives 30fps procedural pixel animation on top of 2 pixel-locked base plates
  - Native 270x480 pixel canvas -> 4x integer NEAREST scale (1080x1920)
  - Built-in crisp 5x7 bitmap pixel font, VCR time HUD, 1px white leader lines, typewriter callouts
  - Auto-exports publish.txt with Instagram/Shorts caption & hashtags
"""
import argparse
import json
import math
import subprocess
import sys
import unicodedata
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from audio_synth import synthesize_track

NW, NH = 270, 480
SCALE = 4
OUT_W, OUT_H = NW * SCALE, NH * SCALE

# Crisp 5x7 uppercase bitmap pixel font
FONT_5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
}
FONT_5X7.update({
    "Đ": ["01110", "01001", "01001", "11101", "01001", "01001", "01110"],
    ",": ["00000", "00000", "00000", "00000", "00110", "00100", "01000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
})
# Vietnamese diacritics, composed on top of the 5x7 base letter (text is NFD-decomposed per char)
VOWEL_MARKS = {"̂": ["00100", "01010"], "̆": ["10001", "01110"]}   # Â Ê Ô / Ă
TONE_MARKS = {"́": ["00010", "00100"], "̀": ["01000", "00100"],    # sắc, huyền
              "̉": ["01100", "00010", "00100"], "̃": ["01101", "10110"]}  # hỏi, ngã
GLYPH_ABOVE = 7  # rows reserved above the base letter for stacked marks


def glyph_rows(ch):
    """Bitmap for one (possibly accented) char: 7 rows of marks, 7 base rows, 2 rows below."""
    parts = unicodedata.normalize("NFD", ch)
    base_ch = ch if ch in FONT_5X7 else parts[0]
    rows = [list("00000") for _ in range(GLYPH_ABOVE)] + [list(r) for r in FONT_5X7.get(base_ch, FONT_5X7[" "])] + [list("00000") for _ in range(2)]
    marks = "" if ch in FONT_5X7 else parts[1:]
    bottom = GLYPH_ABOVE - 2  # leave one empty row above the letter
    for m in marks:
        if m in VOWEL_MARKS:
            for i, r in enumerate(VOWEL_MARKS[m]):
                rows[bottom - 1 + i] = list(r)
            bottom -= 3
    for m in marks:
        if m in TONE_MARKS:
            mk = TONE_MARKS[m]
            for i, r in enumerate(mk):
                rows[bottom - len(mk) + 1 + i] = list(r)
        elif m == "̛":  # horn (Ơ, Ư)
            rows[GLYPH_ABOVE - 1][4] = rows[GLYPH_ABOVE][4] = "1"
        elif m == "̣":  # nặng dot below
            rows[-1][2] = "1"
    return ["".join(r) for r in rows]


ICON_PLAY = ["10000", "11000", "11100", "11110", "11100", "11000", "10000"]
ICON_FF = ["10001000", "11001100", "11101110", "11111111", "11101110", "11001100", "10001000"]

# Reusable Pixel Sprites
MACROPHAGE_OPEN = [
    "....OOOOO.......", "..OOYYYYYOO.....", ".OYYHHHHHYYOO...", "OYHYYYYYYYYYYO..",
    "OYYYYNNNNYYOO...", "OYYYNNNNNYO.....", "OYYYNNDDNO......", "OYYYYNNNNYO.....",
    ".OYYYYYYYYYOO...", "..OOYYYYYYAAAO..", "....OYYYYYAAOO..", ".....OOOOOOO....",
]
MACROPHAGE_CLOSED = [
    "....OOOOO.......", "..OOYYYYYOO.....", ".OYYHHHHHYYOO...", "OYHYYYYYYYYYYO..",
    "OYYYYNNNNYYYYOO.", "OYYYNNNNNNYYYYYO", "OYYYNNDDNNYYYYYO", "OYYYYNNNNYYYYYAO",
    ".OYYYYYYYYYYYAAO", "..OOYYYYYYAAAAO.", "....OYYYYYAAOO..", ".....OOOOOOO....",
]
MACROPHAGE_PAL = {
    "O": (88, 38, 14, 255), "Y": (244, 170, 60, 255), "H": (255, 222, 134, 255),
    "A": (210, 120, 36, 255), "N": (176, 86, 48, 255), "D": (124, 48, 28, 255),
}

# Odontoclasts (root-dissolving cells) reuse the macrophage sprite in purple
ODONTOCLAST_PAL = {
    "O": (52, 24, 72, 255), "Y": (178, 112, 232, 255), "H": (226, 190, 255, 255),
    "A": (132, 72, 190, 255), "N": (104, 52, 150, 255), "D": (64, 28, 96, 255),
}


def draw_tooth(draw, cx, top, w, crown_h, root_len, adult=False):
    """Lower incisor: biting edge at `top`, crown below it, root tapering downward."""
    cx, top, hw = int(round(cx)), int(round(top)), w // 2
    outline = (52, 40, 44, 255)
    if root_len >= 1:
        rw = max(2, int(w * 0.3))
        rb = top + crown_h + int(root_len)
        draw.polygon([(cx - rw, top + crown_h - 2), (cx + rw, top + crown_h - 2), (cx + 2, rb), (cx - 2, rb)],
                     fill=(232, 214, 168, 255), outline=outline)
    neck = max(1, w // 6)  # incisor crowns narrow toward the gum
    crown = [(cx - hw, top + 2), (cx - hw + 2, top), (cx + hw - 2, top), (cx + hw, top + 2),
             (cx + hw - neck, top + crown_h), (cx - hw + neck, top + crown_h)]
    draw.polygon(crown, fill=(250, 248, 236, 255), outline=outline)
    draw.rectangle([cx - hw + 2, top + 2, cx - hw + 3, top + crown_h // 2], fill=(255, 255, 255, 255))
    draw.rectangle([cx + hw - 3, top + 3, cx + hw - 2, top + crown_h // 2], fill=(214, 206, 186, 255))
    if w >= 24:  # cutaway pulp chamber + canal
        pb = top + crown_h + max(0, int(root_len) - 6)
        draw.rectangle([cx - 3, top + crown_h // 3, cx + 2, top + crown_h - 2], fill=(238, 132, 146, 255))
        if pb > top + crown_h:
            draw.rectangle([cx - 1, top + crown_h - 2, cx, pb], fill=(226, 104, 120, 255))
    if adult:  # mamelon notches on a fresh adult incisor edge
        for nx in (cx - hw // 3, cx + hw // 3):
            draw.rectangle([nx, top, nx, top + 1], fill=outline)


def draw_melon_cube(draw, cx, cy, size, flesh=(236, 242, 214), skin=(88, 150, 60)):
    """Winter melon cube cut with the skin on: green skin strip on top, pale flesh below."""
    h = max(2, int(size)) // 2
    x0, y0, x1, y1 = int(cx) - h, int(cy) - h, int(cx) + h, int(cy) + h
    draw.rectangle([x0, y0, x1, y1], fill=(*flesh, 255), outline=(60, 70, 40, 255))
    draw.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + max(1, h // 3)], fill=(*skin, 255))
    draw.point((x0 + 2, y0 + h), fill=(255, 255, 255, 255))


def lerp_rgb(a, b, u):
    return tuple(int(a[k] + (b[k] - a[k]) * u) for k in range(3))


def draw_strand(draw, x0, y0, length, bend, color=(214, 214, 222, 255), hl=(255, 255, 255, 255)):
    """One hair strand rising from its root at (x0, y0), sweeping sideways by `bend` px at the tip."""
    if length < 2:
        return
    pts = [(x0 + bend * (s / length) ** 2, y0 - s) for s in range(0, int(length) + 1, 3)]
    draw.line(pts, fill=color, width=3)
    draw.line(pts, fill=hl, width=1)


MOSQUITO_UP = [
    "....WWWW..........", "...WGGGGW.........", "....WGGGGW........", ".....WGGW...OO....",
    "......OO..OOBBO...", "..OOOOBBBOOBBBO...", ".OBWRBWRBBOOOOBO..", "..OOOOOOO..O..O.O.",
    "....O..O..O....O.O", "...O....O.........",
]
MOSQUITO_DOWN = [
    "..................", "..................", "............OO....", "......OO..OOBBO...",
    "..OOOOBBBOOBBBO...", ".OBWRBWRBBOOOOBO..", "..WGGWOOO..O..O.O.", ".WGGGGWO..O....O.O",
    "..WWWW..O.........", "..................",
]
MOSQUITO_PAL = {
    "O": (26, 22, 28, 255), "B": (68, 62, 74, 255), "W": (225, 232, 240, 255),
    "G": (165, 180, 198, 210), "R": (195, 42, 42, 255),
}

BEE_UP = [
    "....WWWW........", "...WGGGGW.......", "....WGGW........", "..OOYBYBYBOO....",
    ".OYYBYBYBYYYO...", "OYYYBYBYBYYBWO..", ".OYYBYBYBYYYO...", "..OOYBYBYBOO....",
    "....O...O.......",
]
BEE_DOWN = [
    "................", "................", "..OOYBYBYBOO....", ".OYYBYBYBYYYO...",
    "OYYYBYBYBYYBWO..", ".OWGGWBYBYYYO...", "..WGGGGWYBOO....", "...WWWW.O.......",
    "................",
]
BEE_PAL = {
    "O": (28, 22, 18, 255), "Y": (250, 206, 44, 255), "B": (42, 34, 28, 255),
    "W": (235, 242, 255, 255), "G": (180, 210, 235, 210),
}


def draw_pixel_bitmap(draw, bitmap, x, y, scale, color=(255, 255, 255, 255), outline=(0, 0, 0, 255)):
    if outline:
        for r, row in enumerate(bitmap):
            for c, ch in enumerate(row):
                if ch == "1":
                    for dr in (-1, 0, 1):
                        for dc in (-1, 0, 1):
                            if dr == 0 and dc == 0:
                                continue
                            px, py = x + (c + dc) * scale, y + (r + dr) * scale
                            draw.rectangle([px, py, px + scale - 1, py + scale - 1], fill=outline)
    for r, row in enumerate(bitmap):
        for c, ch in enumerate(row):
            if ch == "1":
                px, py = x + c * scale, y + r * scale
                draw.rectangle([px, py, px + scale - 1, py + scale - 1], fill=color)


def draw_pixel_text(draw, text, x, y, scale):
    cx = x
    for ch in unicodedata.normalize("NFC", text).upper():
        draw_pixel_bitmap(draw, glyph_rows(ch), cx, y - GLYPH_ABOVE * scale, scale)
        cx += 6 * scale
    return cx - x


def measure_pixel_text(text, scale):
    return (len(text) * 6 * scale - scale, 7 * scale)


def draw_hud(overlay, icon, text):
    draw = ImageDraw.Draw(overlay)
    scale = 6
    x, y = 54, 78
    bmp = ICON_FF if icon == "FF" else ICON_PLAY
    draw_pixel_bitmap(draw, bmp, x, y, scale)
    draw_pixel_text(draw, text, x + len(bmp[0]) * scale + 18, y, scale)


def draw_callout(overlay, callout, t, w, h):
    elapsed = t - callout["start"]
    if elapsed < 0:
        return
    full_text = unicodedata.normalize("NFC", callout["text"]).upper()
    n_chars = min(len(full_text), max(1, int(elapsed * float(callout.get("type_speed", 26)))))
    shown_text = full_text[:n_chars]

    scale = 5
    lx, ly = int(callout["label_pos"][0] * w), int(callout["label_pos"][1] * h)
    ax, ay = int(callout["anchor"][0] * w), int(callout["anchor"][1] * h)
    text_w, text_h = measure_pixel_text(full_text, scale)
    sx, sy = lx + text_w // 2, ly + text_h + 14

    prog = min(1.0, elapsed / 0.25)
    cax, cay = int(sx + (ax - sx) * prog), int(sy + (ay - sy) * prog)

    draw = ImageDraw.Draw(overlay)
    draw.line([(sx, sy), (cax, cay)], fill=(0, 0, 0, 220), width=8)
    draw.line([(sx, sy), (cax, cay)], fill=(255, 255, 255, 255), width=4)
    if prog >= 0.95:
        r = 6
        draw.rectangle([ax - r - 2, ay - r - 2, ax + r + 2, ay + r + 2], fill=(0, 0, 0, 255))
        draw.rectangle([ax - r, ay - r, ax + r, ay + r], fill=(255, 255, 255, 255))
    draw_pixel_text(draw, shown_text, lx, ly, scale)


def draw_sprite(img, sprite, palette, cx, cy, px=1, flip=False):
    draw = ImageDraw.Draw(img, "RGBA")
    h, w = len(sprite), len(sprite[0])
    x0, y0 = int(round(cx)) - (w * px) // 2, int(round(cy)) - (h * px) // 2
    for r, row in enumerate(sprite):
        seq = row[::-1] if flip else row
        for c, ch in enumerate(seq):
            if ch in palette:
                x, y = x0 + c * px, y0 + r * px
                if px == 1:
                    draw.point((x, y), fill=palette[ch])
                else:
                    draw.rectangle([x, y, x + px - 1, y + px - 1], fill=palette[ch])


def draw_sparkle(draw, cx, cy, size, color=(255, 255, 255, 255)):
    if size <= 0:
        return
    draw.rectangle([cx, cy - size, cx, cy + size], fill=color)
    draw.rectangle([cx - size, cy, cx + size, cy], fill=color)
    if size >= 2:
        draw.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=color)


def load_clip_native(clip_path: Path, n_frames: int, fps: int) -> list[Image.Image]:
    cmd = [
        "ffmpeg", "-y", "-i", str(clip_path),
        "-vf", f"fps={fps},scale={NW}:{NH}:force_original_aspect_ratio=increase,crop={NW}:{NH}",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, check=True)
    raw = proc.stdout
    fb = NW * NH * 3
    total = max(1, len(raw) // fb)
    return [Image.frombytes("RGB", (NW, NH), raw[min(i, total - 1) * fb : (min(i, total - 1) + 1) * fb]) for i in range(n_frames)]


def deform_skin(base_arr: np.ndarray, amp: float, redness: float, y_epidermis: int = 142, blister_tint: bool = False) -> np.ndarray:
    """Physically shifts epidermis + dermis up (amp > 0 swelling) or down (amp < 0 impact compression)."""
    if abs(amp) <= 0.1 and redness <= 0.01:
        return base_arr.copy()
    out = base_arr.copy()
    cx, sigma = NW * 0.50, 40.0
    y_top, y_bot = max(0, y_epidermis - 42), min(NH, y_epidermis + 120)
    for x in range(NW):
        g = math.exp(-0.5 * ((x - cx) / sigma) ** 2)
        shift = int(round(amp * g))
        if shift > 0:
            for y in range(y_top, y_bot):
                sy = y + shift
                out[y, x] = base_arr[sy, x] if sy < y_bot else base_arr[y_bot - 1, x]
        elif shift < 0:
            s = -shift
            for y in range(y_top, y_bot):
                sy = y - s
                out[y, x] = base_arr[sy, x] if sy >= y_top else (0, 0, 0)
        if redness > 0.01 and g > 0.15:
            d0 = max(0, y_epidermis - max(0, shift) - 4)
            d1 = min(NH, y_epidermis + 78 - max(0, shift) // 2)
            strength = redness * g * (0.58 if blister_tint else 0.50)
            region = out[d0:d1, x].astype(np.float32)
            non_black = (region[:, 0] + region[:, 1] + region[:, 2]) > 30
            target = np.array([250.0, 224.0, 118.0] if blister_tint else [235.0, 68.0, 62.0], dtype=np.float32)
            region[non_black] = region[non_black] * (1.0 - strength) + target * strength
            out[d0:d1, x] = np.clip(region, 0, 255).astype(np.uint8)
    return out


def zoom_crop(img: Image.Image, zoom: float, cx_norm: float = 0.5, cy_norm: float = 0.5) -> Image.Image:
    if zoom <= 1.001:
        return img
    w, h = img.size
    cw, ch = max(16, int(round(w / zoom))), max(16, int(round(h / zoom)))
    cx, cy = int(round(w * cx_norm)), int(round(h * cy_norm))
    left = max(0, min(w - cw, cx - cw // 2))
    top = max(0, min(h - ch, cy - ch // 2))
    return img.crop((left, top, left + cw, top + ch)).resize((w, h), Image.Resampling.NEAREST)


def render_project(project_dir: Path) -> Path:
    sb_path = project_dir / "storyboard.json"
    sb = json.loads(sb_path.read_text(encoding="utf-8"))
    fps = int(sb.get("fps", 30))
    total_dur = float(sb.get("total_duration", 28.0))
    total_frames = int(round(total_dur * fps))
    slug = sb.get("slug", project_dir.name)
    mechanism = sb.get("mechanism", "puncture")

    # 1. Audio mix (5-channel 8-bit BGM or external BGM + Foley SFX)
    wav_path = project_dir / "build" / "sfx.wav"
    synthesize_track(project_dir, wav_path)

    # 2. Load 16-bit base plates + optional hybrid AI video clips
    assets = sb.get("assets", {})
    macro_plate = Image.open(project_dir / assets.get("macro_clean", "frames/macro_clean.png")).convert("RGB").resize((NW, NH), Image.Resampling.NEAREST)
    micro_plate = Image.open(project_dir / assets.get("micro_clean", "frames/micro_clean.png")).convert("RGB").resize((NW, NH), Image.Resampling.NEAREST)
    macro_arr, micro_arr = np.array(macro_plate), np.array(micro_plate)

    macro_clip_frames = None
    if assets.get("macro_clip") and (project_dir / assets["macro_clip"]).exists():
        print(f"[HYBRID] Using AI video clip for macro hook: {assets['macro_clip']}")
        macro_clip_frames = load_clip_native(project_dir / assets["macro_clip"], int(4.2 * fps), fps)

    healed_clip_frames = None
    if assets.get("healed_clip") and (project_dir / assets["healed_clip"]).exists():
        print(f"[HYBRID] Using AI video clip for healed ending: {assets['healed_clip']}")
        healed_clip_frames = load_clip_native(project_dir / assets["healed_clip"], int(4.2 * fps), fps)

    mcfg = sb.get("macro_config", {})
    ucfg = sb.get("micro_config", {})
    tx, ty = mcfg.get("target_xy", [148, 294])
    actor = mcfg.get("actor", "mosquito")
    bump_col = tuple(mcfg.get("bump_color", [224, 72, 68]))
    bump_max_r = int(mcfg.get("bump_max_radius", 11))
    zoom_tx, zoom_ty = mcfg.get("zoom_target_norm", [0.58, 0.61])
    tooth_w = int(mcfg.get("tooth_w", 10))
    tooth_h = int(round(tooth_w * 1.2))

    def ss(a, b, t):
        u = max(0.0, min(1.0, (t - a) / (b - a)))
        return u * u * (3.0 - 2.0 * u)

    cap_y0 = float(ucfg.get("capillary_y_base", 294.0))
    epi_y = int(ucfg.get("epidermis_y", 142))
    lymph_x = int(ucfg.get("lymph_x", 233))
    p_outer = tuple(ucfg.get("particle_color_outer", [116, 214, 34]))
    p_inner = tuple(ucfg.get("particle_color_inner", [198, 255, 86]))
    swell_max = float(ucfg.get("swell_amp", 22.0))
    swell_red = float(ucfg.get("swell_redness", 1.0))
    n_macs = int(ucfg.get("macrophage_count", 4))
    nerve_x, nerve_y = ucfg.get("nerve_xy", [48, 232])

    # 3. Deterministic particles & macrophage hunt waypoints
    rng = np.random.default_rng(42)
    num_particles = 16
    particles = []
    for i in range(num_particles):
        ang = rng.uniform(-math.pi * 0.85, -math.pi * 0.15)
        dist = rng.uniform(10.0, 52.0)
        particles.append({
            "spawn_t": 5.2 + (i / num_particles) * 3.0,
            "tx": NW * 0.50 + math.cos(ang) * dist * 1.15,
            "ty": (cap_y0 - 36.0) + math.sin(ang) * dist * 0.85 - rng.uniform(0, 22),
            "size": int(rng.choice([2, 3, 3])),
            "phase": rng.uniform(0, 6.28),
            "eaten_t": 999.0,
        })

    order = sorted(range(num_particles), key=lambda idx: particles[idx]["tx"])
    mac_targets = [[] for _ in range(n_macs)]
    for rank, idx in enumerate(order):
        mac_targets[min(n_macs - 1, rank * n_macs // num_particles)].append(idx)

    mac_waypoints = []
    for m_id in range(n_macs):
        hx = 78.0 + (116.0 * m_id / max(1, n_macs - 1))
        hy = cap_y0 - 6.0
        wps = [(15.0 + m_id * 0.12, hx, hy + 10), (15.5 + m_id * 0.12, hx, hy - 14)]
        for k, s_idx in enumerate(mac_targets[m_id]):
            eat_t = 16.0 + m_id * 0.15 + k * 0.82
            particles[s_idx]["eaten_t"] = eat_t
            wps.append((eat_t, particles[s_idx]["tx"], particles[s_idx]["ty"]))
        wps.append((20.2, hx, hy + 4))
        mac_waypoints.append(wps)

    sparkles = [
        {"spawn_t": 9.6 + (i / 24.0) * 1.4, "x": NW * 0.50 + rng.uniform(-68, 68), "y": rng.uniform(epi_y + 24, cap_y0 - 28), "phase": rng.uniform(0, 6.28), "size": int(rng.choice([1, 2, 2, 3]))}
        for i in range(24)
    ]
    lymph_drops = [{"offset": i / 14.0, "size": int(rng.choice([3, 4, 4]))} for i in range(14)]

    def cap_y(x):
        return cap_y0 - 7.0 * math.sin((x / NW) * math.pi * 1.15) + 9.0 * (x / NW)

    def interp_wps(wps, t):
        if t <= wps[0][0]:
            return wps[0][1], wps[0][2], False
        if t >= wps[-1][0]:
            return wps[-1][1], wps[-1][2], False
        for i in range(len(wps) - 1):
            t0, x0, y0 = wps[i]
            t1, x1, y1 = wps[i + 1]
            if t0 <= t <= t1:
                u = (t - t0) / max(0.001, t1 - t0)
                u = u * u * (3.0 - 2.0 * u)
                return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, (x1 < x0)
        return wps[-1][1], wps[-1][2], False

    def render_macro(t: float, healed: bool) -> Image.Image:
        if not healed and macro_clip_frames is not None:
            return macro_clip_frames[min(len(macro_clip_frames) - 1, max(0, int(t * fps)))]
        if healed and healed_clip_frames is not None:
            return healed_clip_frames[min(len(healed_clip_frames) - 1, max(0, int((t - 24.5) * fps)))]

        frame = Image.fromarray(macro_arr.copy(), "RGB").convert("RGBA")
        draw = ImageDraw.Draw(frame, "RGBA")
        if not healed:
            if actor in ("mosquito", "bee"):
                spr_u, spr_d, pal = (MOSQUITO_UP, MOSQUITO_DOWN, MOSQUITO_PAL) if actor == "mosquito" else (BEE_UP, BEE_DOWN, BEE_PAL)
                if t < 1.1:
                    u = t / 1.1
                    mx = 30 + (tx - 30) * u
                    my = 160 + (ty - 18 - 160) * u + math.sin(t * 16.0) * 8.0
                    draw_sprite(frame, spr_u if ((int(t * fps) // 2) % 2 == 0) else spr_d, pal, mx, my, px=3)
                elif t < 2.4:
                    my = ty - 16 + (1 if int(t * 20) % 2 == 0 else 0)
                    draw_sprite(frame, spr_u if (int(t * fps) % 2 == 0) else spr_d, pal, tx, my, px=3)
                    draw.rectangle([tx + 12, ty - 2, tx + 15, ty + 1], fill=(220, 28, 28, 255))
                elif t < 3.3:
                    u = (t - 2.4) / 0.9
                    draw_sprite(frame, spr_u if ((int(t * fps) // 2) % 2 == 0) else spr_d, pal, tx - 170 * u, (ty - 16) - 130 * u, px=3, flip=True)
            elif actor == "mallet" and t < 1.8:
                # Wooden mallet bonk + comic impact rays
                if t < 0.9:
                    my = int(ty - 90 + 82 * (t / 0.9) ** 2)
                else:
                    my = int(ty - 8 - 80 * ((t - 0.9) / 0.9))
                draw.rectangle([tx - 18, my - 22, tx + 18, my], fill=(168, 108, 56, 255), outline=(62, 34, 16, 255))
                if 0.85 <= t <= 1.25:
                    for ang in (-2.4, -1.9, -1.2, -0.7):
                        draw.line([(tx, ty - 4), (tx + int(24 * math.cos(ang)), ty - 4 + int(24 * math.sin(ang)))], fill=(255, 255, 255, 255), width=2)
            elif actor == "shoe_rub" and t < 2.6:
                dx = int(12 * math.sin(t * 16.0))
                draw.rectangle([tx - 24 + dx, ty - 10, tx + 24 + dx, ty + 4], fill=(195, 48, 52, 255), outline=(45, 16, 18, 255))
                if int(t * 15) % 2 == 0:
                    draw_sparkle(draw, tx + dx, ty - 12, 3, (255, 235, 120, 255))
            elif actor == "baby_tooth":
                # Wobbly baby tooth standing in the gap; target_xy = gum line under the gap
                s = math.sin(t * 22.0) if t >= 0.6 else 0.0
                dx = int(round(2 * s))
                draw_tooth(draw, tx + dx, ty - tooth_h, tooth_w, tooth_h, 0)
                if abs(s) > 0.7:
                    side = tooth_w // 2 + 3
                    for sx in (tx - side - 3, tx + side):
                        draw.rectangle([sx, ty - tooth_h + 2, sx + 2, ty - tooth_h + 2], fill=(255, 255, 255, 255))
                        draw.rectangle([sx, ty - tooth_h + 6, sx + 2, ty - tooth_h + 6], fill=(255, 255, 255, 255))

            elif actor == "gray_hair":
                # First gray strand grows out of the dark hair; target_xy = its root on the scalp
                ln = 230 * ss(0.3, 1.8, t)
                draw_strand(draw, tx, ty, ln, -40 * ln / 230)
                if 1.6 <= t < 3.4 and int(t * 10) % 3 != 0:
                    draw_sparkle(draw, int(tx - 12), int(ty - 150), 3)

            elif actor == "melon_tea":
                # Whole winter melon on the board -> knife chops -> cubes (skin left on)
                if t < 2.4:
                    draw.ellipse([tx - 70, ty - 22, tx + 70, ty + 26], fill=(80, 150, 60, 255), outline=(30, 60, 24, 255))
                    for sx in range(tx - 60, tx + 64, 12):
                        draw.line([(sx, ty - 14), (sx + 6, ty + 18)], fill=(130, 190, 90, 255), width=1)
                    draw.line([(tx - 40, ty - 14), (tx + 30, ty - 16)], fill=(200, 236, 170, 255), width=2)
                    for k in range(5):
                        t0 = 0.6 + k * 0.36
                        kx = tx - 50 + k * 25
                        if t >= t0 + 0.18:
                            draw.line([(kx, ty - 20), (kx, ty + 24)], fill=(230, 240, 200, 255), width=2)
                        if t0 <= t < t0 + 0.36:
                            by = int(ty - 40 + 64 * math.sin(math.pi * (t - t0) / 0.36))
                            draw.rectangle([kx - 3, by - 44, kx + 3, by], fill=(214, 220, 230, 255), outline=(70, 74, 84, 255))
                            draw.rectangle([kx - 3, by - 66, kx + 3, by - 44], fill=(90, 54, 30, 255), outline=(40, 24, 14, 255))
                else:
                    pop = ss(2.4, 2.7, t)
                    for i in range(10):
                        draw_melon_cube(draw, tx - 45 + (i % 5) * 22, ty - 8 + (i // 5) * 20, 6 + 10 * pop)

            elif actor == "cut":
                # Blade slices the skin, the cut line beads with blood; target_xy = centre of the cut
                x0, y0, x1, y1 = tx - 36, ty + 6, tx + 36, ty - 6
                u = ss(0.3, 1.0, t)
                if u > 0:
                    draw.line([(x0, y0), (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)], fill=(170, 18, 28, 255), width=2 if t < 1.0 else 3)
                if 0.2 <= t < 1.3:
                    bx, by = x0 - 20 + (x1 - x0 + 40) * ss(0.2, 1.2, t), y0 - 6 + (y1 - y0) * ss(0.2, 1.2, t)
                    draw.polygon([(bx - 4, by - 40), (bx + 4, by - 40), (bx + 4, by - 6), (bx, by + 2), (bx - 4, by - 6)], fill=(214, 220, 230, 255), outline=(70, 74, 84, 255))
                    draw.rectangle([bx - 5, by - 72, bx + 5, by - 40], fill=(60, 60, 70, 255), outline=(20, 20, 26, 255))
                for k, f in enumerate((0.15, 0.4, 0.62, 0.85)):
                    r = int(round(3 * ss(1.0 + k * 0.25, 1.8 + k * 0.25, t)))
                    if r > 0:
                        dx, dy = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
                        draw.ellipse([dx - r, dy - r, dx + r, dy + r], fill=(206, 24, 36, 255))
                        draw.point((dx - 1, dy - 1), fill=(255, 140, 140, 255))
                run = 30 * ss(2.0, 3.4, t)
                if run > 0:
                    dx, dy = x0 + (x1 - x0) * 0.4, y0 + (y1 - y0) * 0.4
                    draw.line([(dx, dy), (dx, dy + run)], fill=(206, 24, 36, 255), width=3)
                    draw.ellipse([dx - 3, dy + run - 2, dx + 3, dy + run + 4], fill=(206, 24, 36, 255))

            elif actor == "leukemia":
                # Marrow window: normal red cells, then one bad cell appears and doubles
                n_bad = 0 if t < 1.0 else min(10, int(2 ** ((t - 1.0) / 0.4)))
                draw_marrow(draw, t, lambda i: i < n_bad)
                if 1.0 <= t < 2.2 and int(t * 8) % 2 == 0:
                    draw_sparkle(draw, int(tx + marrow_dots[0][0]) + 6, int(ty + marrow_dots[0][1]) - 6, 3, (200, 150, 255, 255))

            if t >= 1.5 and actor not in ("baby_tooth", "gray_hair", "melon_tea", "cut", "leukemia"):
                u = min(1.0, (t - 1.5) / 1.4)
                r = int(round(2 + (bump_max_r - 2) * u))
                draw.ellipse([tx + 10 - r, ty - r // 2 - 2, tx + 10 + r, ty + r // 2 + 1], fill=(*bump_col, 210))
        else:
            u = max(0.0, min(1.0, (t - 24.5) / 1.4))
            if actor == "baby_tooth":
                aw = int(round(tooth_w * 1.3))
                ah = int(round(tooth_h * 1.3))
                draw_tooth(draw, tx, ty - ah, aw, ah, 0, adult=True)
            elif actor == "melon_tea":
                # Glass of iced winter melon tea on the board
                gx0, gx1, gb, gt = tx - 27, tx + 27, ty + 42, ty - 50
                lvl = gb - (gb - gt - 12) * ss(24.5, 25.3, t)
                draw.rectangle([gx0, gt, gx1, gb], fill=(220, 240, 250, 70), outline=(200, 230, 240, 255))
                if lvl < gb:
                    for yy in range(int(lvl), gb):
                        c = lerp_rgb((206, 140, 64), (150, 80, 30), (yy - lvl) / max(1, gb - lvl))
                        draw.line([(gx0 + 1, yy), (gx1 - 1, yy)], fill=(*c, 255))
                    for ix, iy in ((tx - 14, lvl + 4), (tx + 6, lvl + 2), (tx - 4, lvl + 16)):
                        draw.rectangle([ix, iy, ix + 11, iy + 10], fill=(220, 244, 255, 200), outline=(255, 255, 255, 255))
                draw.line([(tx + 10, gt - 26), (tx + 2, gb - 10)], fill=(230, 60, 60, 255), width=3)
                draw.rectangle([gx0 + 3, gt + 6, gx0 + 5, gb - 8], fill=(255, 255, 255, 150))
            elif actor == "gray_hair":
                for dx, dy, ln, bend in ((0, 0, 230, -40), (-46, 14, 250, -60), (40, 6, 220, -30), (-90, 40, 260, -70),
                                         (84, 30, 240, -36), (-20, 4, 210, -50), (22, 2, 240, -44), (120, 70, 200, -20)):
                    draw_strand(draw, tx + dx, ty + dy, ln, bend)
            elif actor == "cut":  # faint pink scar line fading
                draw.line([(tx - 36, ty + 6), (tx + 36, ty - 6)], fill=(236, 150, 150, int(200 - 150 * u)), width=2)
            elif actor == "leukemia":
                # Marrow packed with bad cells; symptoms on the skin: bruises + tiny red spots
                draw_marrow(draw, t, lambda i: i % 8)
                draw_bruises(draw, int(200 * ss(24.6, 25.4, t)))
            elif u < 1.0:
                r = int(round(bump_max_r * (1.0 - u)))
                if r > 0:
                    draw.ellipse([tx + 10 - r, ty - r // 2 - 2, tx + 10 + r, ty + r // 2 + 1], fill=(*bump_col, int(200 * (1.0 - u))))
            if t >= 25.3 and actor != "leukemia":  # no "healed" sparkle for a disease ending
                healed_sparkles(draw, t)
        return frame.convert("RGB")

    def healed_sparkles(draw, t):
        su = t - 25.3
        draw_sparkle(draw, tx - 6, ty - 38, 1 + int(2.5 * abs(math.sin(su * 4.5))))
        draw_sparkle(draw, tx + 8, ty - 22, 1 + int(2.0 * abs(math.sin(su * 4.5 + 1.4))))
        draw_sparkle(draw, tx - 16, ty - 24, 1 + int(2.0 * abs(math.sin(su * 4.5 + 2.8))))

    gum_y = int(ucfg.get("gum_y", epi_y))
    tooth_x = int(ucfg.get("tooth_x", NW // 2))
    BW, BCH, ROOT0 = 44, 50, 100  # baby incisor: width, crown height, full root length
    AW, ACH = 56, 64             # adult incisor

    def render_tooth_micro(t: float) -> Image.Image:
        # Adult tooth bud rises, presses the baby root, odontoclasts dissolve it,
        # the loose baby tooth pops out and the adult incisor erupts.
        frame = Image.fromarray(micro_arr.copy(), "RGB").convert("RGBA")
        draw = ImageDraw.Draw(frame, "RGBA")
        root_len = ROOT0 - 20 * ss(9.5, 15.0, t) - (ROOT0 - 20) * ss(15.2, 20.3, t)
        tip = gum_y + 6 + root_len
        if t < 21.8:
            adult_top = tip + 40 - 36 * ss(9.5, 15.0, t)
        else:
            adult_top = (gum_y + 10) + ((gum_y - ACH + 10) - (gum_y + 10)) * ss(21.9, 23.8, t)
        baby_top = gum_y - BCH + 6
        baby_dx = 3 * math.sin(t * 24.0) if 20.5 <= t < 21.8 else 0.0
        if t >= 21.8:
            baby_top -= 180 * ((t - 21.8) / 1.2) ** 2

        if t < 22.0:  # dental sac around the developing adult tooth
            draw.ellipse([tooth_x - AW // 2 - 7, adult_top - 7, tooth_x + AW // 2 + 7, adult_top + ACH + 10], fill=(156, 62, 74, 255))
        if 21.8 <= t < 24.0:  # empty socket in the gum
            draw.rectangle([tooth_x - BW // 2, gum_y - 2, tooth_x + BW // 2, gum_y + 8], fill=(140, 26, 36, 255))
        draw_tooth(draw, tooth_x, adult_top, AW, ACH, 12 + 30 * ss(4.0, 24.0, t), adult=True)
        if baby_top + BCH > 0:
            draw_tooth(draw, tooth_x + baby_dx, baby_top, BW, BCH, root_len)

        if 10.0 <= t < 15.0 and int(t * 12) % 2 == 0:  # pressure at the contact point
            cy = int((tip + adult_top) / 2)
            draw_sparkle(draw, tooth_x - 14, cy, 3, (255, 236, 110, 255))
            draw_sparkle(draw, tooth_x + 14, cy, 3, (255, 236, 110, 255))

        if 15.0 <= t <= 20.6:
            slide = 1.0 - ss(15.0, 15.6, t) + ss(20.0, 20.6, t)
            spr = MACROPHAGE_OPEN if int(t * 6.5) % 2 == 0 else MACROPHAGE_CLOSED
            bob = math.sin(t * 7.0) * 2
            cell_dx = int(BW * 0.3) + 16
            draw_sprite(frame, spr, ODONTOCLAST_PAL, tooth_x - cell_dx - 60 * slide, tip - 4 + bob, px=2)
            draw_sprite(frame, spr, ODONTOCLAST_PAL, tooth_x + cell_dx + 60 * slide, tip - 14 - bob, px=2, flip=True)
            if int(t * 8) % 3 == 0 and slide < 0.1:
                draw_sparkle(draw, tooth_x, int(tip), 2, (255, 248, 160, 255))
        return frame.convert("RGB")

    fol_x = int(ucfg.get("follicle_x", 175))
    bulb_y = int(ucfg.get("bulb_y", 352))
    shaft_base = bulb_y - 24     # where the new shaft leaves the hair matrix
    GROW = 50.0                  # time-lapse hair growth, native px per second
    mel_cells = [(fol_x - 15, bulb_y - 8), (fol_x - 8, bulb_y - 16), (fol_x + 8, bulb_y - 16), (fol_x + 15, bulb_y - 8)]
    mel_death = [15.6, 16.2, 16.8, 17.4]
    rng_h = np.random.default_rng(7)
    granules = [(st + ci * 0.075, ci, float(rng_h.uniform(-2.5, 2.5)))
                for ci in range(4) for st in np.arange(4.2, mel_death[ci], 0.3)]
    bubbles = [{"t": 9.6 + i * 0.25, "x": fol_x + rng_h.uniform(-40, 40), "y": bulb_y + rng_h.uniform(-46, 30),
                "r": int(rng_h.choice([2, 2, 3])), "ph": rng_h.uniform(0, 6.28)} for i in range(22)]

    def pigment_at(te):
        # Fraction of melanin put into hair that left the matrix at time te
        alive = sum(1 for d in mel_death if te < d) / 4.0
        return alive * (1.0 - 0.3 * ss(9.5, 15.0, te))

    def render_hair_micro(t: float) -> Image.Image:
        # Melanocytes feed melanin into the growing shaft; peroxide builds up, they die, new hair grows white.
        frame = Image.fromarray(micro_arr.copy(), "RGB").convert("RGBA")
        draw = ImageDraw.Draw(frame, "RGBA")
        dark, white = (58, 38, 28), (232, 232, 238)
        for y in range(0, shaft_base + 1):
            p = pigment_at(t - (shaft_base - y) / GROW)
            c = tuple(int(white[k] + (dark[k] - white[k]) * p) for k in range(3))
            if (y + GROW * t) % 6 < 1:  # cuticle scales scrolling upward
                c = tuple(int(v * 0.82) for v in c)
            draw.line([(fol_x - 3, y), (fol_x + 3, y)], fill=(*c, 255))
            edge = tuple(int(v * 0.6) for v in c)
            draw.point((fol_x - 4, y), fill=(*edge, 255))
            draw.point((fol_x + 4, y), fill=(*edge, 255))

        for i, (cx, cy) in enumerate(mel_cells):
            d = mel_death[i]
            if t < d:
                dim = 0.3 * ss(9.5, 15.0, t)
                body = tuple(int(a + (b - a) * dim) for a, b in zip((126, 72, 40), (168, 150, 140)))
                for ex, ey in ((fol_x, cy - 8), (cx + (cx - fol_x) // 2, cy - 4), (cx, cy + 6)):
                    draw.line([(cx, cy), (ex, ey)], fill=(*body, 255), width=1)
                draw.ellipse([cx - 4, cy - 3, cx + 4, cy + 3], fill=(*body, 255), outline=(60, 30, 16, 255))
                draw.point((cx, cy), fill=(40, 20, 10, 255))
            elif t < d + 0.5:
                u = (t - d) / 0.5
                r = int(2 + 8 * u)
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, int(255 * (1 - u))))
                g = max(0, int(4 * (1 - u)))
                draw.ellipse([cx - g, cy - g, cx + g, cy + g], fill=(150, 150, 156, 255))

        for st, ci, jx in granules:
            age = t - st
            if age < 0 or age >= 1.2:
                continue
            cx, cy = mel_cells[ci]
            if age < 0.4:
                u = age / 0.4
                gx, gy = cx + (fol_x + jx - cx) * u, cy + (shaft_base + 4 - cy) * u
            else:
                gx, gy = fol_x + jx, shaft_base + 4 - GROW * (age - 0.4)
            draw.rectangle([int(gx), int(gy), int(gx) + 1, int(gy) + 1], fill=(36, 20, 12, 255))

        for b in bubbles:
            if t >= b["t"]:
                bx = int(b["x"] + math.sin(t * 3 + b["ph"]) * 1.5)
                by = int(b["y"] + math.cos(t * 2.5 + b["ph"]) * 1.5)
                r = b["r"]
                draw.ellipse([bx - r, by - r, bx + r, by + r], outline=(170, 236, 255, 255))
                draw.point((bx - 1, by - 1), fill=(255, 255, 255, 255))
        return frame.convert("RGB")

    # --- melon_tea: cubes into the pot, brown sugar, melon releases water, slow simmer to dark syrup, strain
    cube_rest = [(x, 364) for x in (70, 96, 122, 148, 174, 200)] + [(x, 348) for x in (83, 109, 135, 161, 187)] + [(122, 332), (148, 332)]
    rng_t = np.random.default_rng(3)
    sugar = [(6.6 + i * 0.025, 135 + float(rng_t.uniform(-7, 7))) for i in range(80)]
    tea_bubbles = [(float(rng_t.uniform(56, 214)), float(rng_t.uniform(0, 1)), float(rng_t.uniform(30, 60))) for _ in range(18)]
    steam = [(float(rng_t.uniform(60, 210)), float(rng_t.uniform(0, 1)), float(rng_t.uniform(0, 6.28))) for _ in range(14)]

    def render_tea_micro(t: float) -> Image.Image:
        frame = Image.fromarray(micro_arr.copy(), "RGB").convert("RGBA")
        draw = ImageDraw.Draw(frame, "RGBA")
        bottom = 372
        if t >= 9.3:  # low blue flame under the pot
            for k, fx in enumerate(range(66, 210, 23)):
                fh = 8 + 4 * abs(math.sin(t * 9 + k))
                draw.polygon([(fx - 5, 398), (fx + 5, 398), (fx, 398 - fh)], fill=(80, 140, 255, 255))
                draw.polygon([(fx - 2, 398), (fx + 2, 398), (fx, 398 - fh * 0.5)], fill=(210, 236, 255, 255))

        level = bottom - 122 * ss(9.5, 14.0, t) + 40 * ss(14.5, 20.0, t)
        if level < bottom - 1:
            col = lerp_rgb((238, 214, 140), (204, 136, 56), ss(10.0, 15.0, t))
            col = lerp_rgb(col, (120, 56, 22), ss(15.0, 20.0, t))
            draw.rectangle([48, int(level), 222, bottom], fill=(*col, 235))
            draw.line([(48, int(level)), (222, int(level))], fill=(*lerp_rgb(col, (255, 255, 255), 0.4), 255), width=2)
            if t > 10.0:
                for bx, off, spd in tea_bubbles:
                    span = bottom - level - 4
                    if span > 6:
                        by = bottom - 2 - ((t * spd + off * span) % span)
                        draw.ellipse([bx - 2, by - 2, bx + 2, by + 2], outline=(*lerp_rgb(col, (255, 255, 255), 0.6), 255))
        lift = 0.0  # strainer: down 20.6-21.1, hold, up 22.4-23.6
        sieve_b = -60 + (bottom + 4 + 60) * ss(20.6, 21.1, t) - 460 * ss(22.4, 23.6, t)
        if t >= 22.4:
            lift = 460 * ss(22.4, 23.6, t)
        brown = ss(13.0, 20.0, t)
        size = 16 - 5 * ss(14.0, 20.0, t)
        flesh = lerp_rgb((236, 242, 214), (176, 112, 52), brown)
        skin = lerp_rgb((88, 150, 60), (96, 72, 30), brown)
        for i, (cx, cy) in enumerate(cube_rest):
            land = 4.2 + i * 0.13
            if t < land:
                continue
            y = 100 + (cy - 100) * min(1.0, ((t - land) / 0.5) ** 2)
            if t > 10.0:
                y += math.sin(t * 3.0 + i) * 1.5
            draw_melon_cube(draw, cx, y - lift, size, flesh, skin)

        pile = ss(6.8, 9.0, t) * (1.0 - ss(9.8, 11.5, t))
        if pile > 0.02:
            draw.ellipse([135 - 50 * pile, 326 - 14 * pile, 135 + 50 * pile, 326 + 8 * pile], fill=(164, 100, 44, 255), outline=(110, 62, 26, 255))
        for st, sx in sugar:
            gy = 60 + 300 * (t - st)
            if st <= t and gy < 322:
                draw.rectangle([int(sx), int(gy), int(sx) + 1, int(gy) + 1], fill=(150, 92, 40, 255))

        if t >= 11.0:
            strength = 0.5 + 0.5 * ss(14.0, 16.0, t)
            for sx, off, ph in steam:
                for j in range(5):
                    prog = (t * 0.35 + off + j * 0.2) % 1.0
                    yy = 160 - prog * 120
                    xx = sx + math.sin(prog * 8 + ph) * 6
                    draw.rectangle([int(xx), int(yy), int(xx) + 1, int(yy) + 1], fill=(240, 240, 245, int(200 * (1 - prog) * strength)))
        if -40 < sieve_b < 480 and 20.6 <= t <= 23.6:
            b = int(sieve_b)
            draw.arc([50, b - 60, 220, b], 0, 180, fill=(200, 204, 210, 255), width=3)
            for mx in range(62, 210, 8):
                my = b - 30 + int(30 * math.sqrt(max(0.0, 1 - ((mx - 135) / 85) ** 2)))
                draw.point((mx, my - 2), fill=(150, 154, 160, 255))
            draw.line([(50, b - 30), (220, b - 30)], fill=(220, 224, 230, 255), width=2)
            draw.line([(220, b - 30), (262, b - 170)], fill=(120, 80, 50, 255), width=4)
        return frame.convert("RGB")

    # --- wound: cut -> bleeding -> platelets + fibrin clot/scab -> white cells eat bacteria
    #     -> fibroblasts + new vessels fill the gap, skin closes under the scab -> scab falls off
    WCX, W0, GB = NW // 2, 34.0, 300  # gap centre x, half-width at the skin, gap bottom y
    rng_w = np.random.default_rng(9)

    def gap_hw(y, t):
        d = (y - epi_y) / (GB - epi_y)
        return W0 * (1.0 - 0.45 * ss(16.0, 22.0, t)) * math.sqrt(max(0.0, 1.0 - d * d)) if d <= 1 else 0.0

    w_rbc = [(4.0 + i * 0.12, 1 if i % 2 else -1, float(rng_w.uniform(-0.7, 0.7)), float(rng_w.uniform(epi_y + 10, cap_y0 - 20))) for i in range(20)]
    platelets = [(5.4 + i * 0.1, 1 if i % 2 else -1, float(rng_w.uniform(epi_y + 10, GB - 14)), float(rng_w.uniform(0.6, 0.95))) for i in range(24)]
    fibrin = [(7.0 + i * 0.12, float(rng_w.uniform(-0.9, 0.9)), float(rng_w.uniform(epi_y + 4, GB - 16)),
               float(rng_w.uniform(-0.9, 0.9)), float(rng_w.uniform(epi_y + 4, GB - 16))) for i in range(18)]
    germs = sorted([{"t": 9.6 + i * 0.12, "x": WCX + float(rng_w.uniform(-30, 30)), "y": float(rng_w.uniform(epi_y - 6, epi_y + 26)),
                     "ph": float(rng_w.uniform(0, 6.28)), "eaten": 99.0} for i in range(9)], key=lambda g: g["x"])
    wbc_wps = []
    for m in range(3):
        hx = WCX - 50 + 50 * m
        wps = [(10.4, hx, cap_y0), (11.2, hx, cap_y0 - 40)]
        for k, g in enumerate(germs[m * 3:m * 3 + 3]):
            g["eaten"] = 11.8 + m * 0.2 + k * 0.9
            wps.append((g["eaten"], g["x"], g["y"]))
        wps.append((15.2, hx, epi_y + 70))
        wbc_wps.append(wps)

    def render_wound_micro(t: float) -> Image.Image:
        frame = Image.fromarray(micro_arr.copy(), "RGB").convert("RGBA")
        draw = ImageDraw.Draw(frame, "RGBA")
        blood_top = GB - (GB - epi_y + 2) * ss(4.1, 5.4, t)
        tissue = GB - (GB - (epi_y + 18)) * ss(15.0, 20.5, t)
        cover = ss(18.0, 21.5, t)
        clot = lerp_rgb((214, 28, 40), (150, 24, 34), ss(7.0, 9.5, t))
        new_epi = lerp_rgb((255, 186, 176), (238, 190, 156), ss(22.5, 24.0, t))
        for y in range(epi_y - 2, GB + 1):
            hw = gap_hw(max(y, epi_y), t)
            if hw < 0.5:
                continue
            if y >= tissue:
                c = (255, 176, 168) if y % 5 == 0 else (238, 126, 128)  # granulation tissue + collagen
            elif y >= blood_top:
                c = clot
            else:
                c = (24, 8, 12)
            draw.line([(WCX - hw, y), (WCX + hw, y)], fill=(*c, 255))
            if y < epi_y + 20 and cover > 0:  # skin cells crawl in from both edges
                reach = hw * cover
                draw.line([(WCX - hw, y), (WCX - hw + reach, y)], fill=(*new_epi, 255))
                draw.line([(WCX + hw - reach, y), (WCX + hw, y)], fill=(*new_epi, 255))

        if t >= 15.5:  # new capillaries sprout up, then reconnect across the gap
            for f in (-0.5, 0.0, 0.5):
                x = WCX + f * gap_hw(cap_y0, t)
                top = max(tissue + 4, cap_y0 - 80 * ss(16.0, 20.0, t))
                if top < cap_y0 - 2:
                    draw.line([(x, cap_y0), (x, top)], fill=(200, 36, 48, 255), width=2)
                    draw.ellipse([x - 3, top - 3, x + 3, top + 3], outline=(200, 36, 48, 255))
            if tissue < cap_y0 - 8:
                hw = gap_hw(cap_y0, t) + 1
                draw.rectangle([WCX - hw, cap_y0 - 5, WCX + hw, cap_y0 + 5], fill=(196, 34, 40, 255))

        if 7.0 <= t:
            for st, fa, ya, fb, yb in fibrin:
                if t >= st and ya < tissue and yb < tissue:
                    draw.line([(WCX + fa * gap_hw(ya, t), ya), (WCX + fb * gap_hw(yb, t), yb)], fill=(250, 236, 200, int(220 * ss(st, st + 0.4, t))))
        for st, side, y, f in platelets:
            if t >= st and y < tissue:
                u = ss(st, st + 0.6, t)
                px = WCX + side * gap_hw(cap_y0, t) + (side * f * gap_hw(y, t) - side * gap_hw(cap_y0, t)) * u
                py = cap_y0 + (y - cap_y0) * u
                draw.rectangle([int(px), int(py), int(px) + 1, int(py) + 1], fill=(255, 226, 110, 255))
                draw.point((int(px) + 1, int(py) + 1), fill=(200, 150, 50, 255))
        for st, side, f, ty_ in w_rbc:  # blood gushing out of the cut vessel ends
            age = t - st
            if 0 <= age < 1.2:
                u = ss(0, 1.0, age)
                x = WCX + side * gap_hw(cap_y0, t) + (f * gap_hw(ty_, t) - side * gap_hw(cap_y0, t)) * u
                y = cap_y0 + (ty_ - cap_y0) * u
                ix, iy = int(x), int(y)
                draw.rectangle([ix - 2, iy - 1, ix + 2, iy + 1], fill=(135, 14, 18, 255))
                draw.rectangle([ix - 1, iy - 1, ix + 1, iy + 1], fill=(240, 60, 60, 255))
        joined = tissue < cap_y0 - 8
        for i in range(18):  # flow in the capillary, stopped at the cut until it reconnects
            x = ((i * (NW + 20) / 18) + t * 38.0) % (NW + 20) - 10
            if not joined and abs(x - WCX) < gap_hw(cap_y0, t) + 3:
                continue
            ix, iy = int(x), int(cap_y0 + 4 * math.sin(x / 40.0) + ((i % 3) - 1) * 3)
            draw.rectangle([ix - 2, iy - 1, ix + 2, iy + 1], fill=(135, 14, 18, 255))
            draw.rectangle([ix - 1, iy - 1, ix + 1, iy + 1], fill=(224, 38, 42, 255))

        if 15.0 <= t < 21.0:  # fibroblasts laying collagen at the growth front
            for k, f in enumerate((-0.45, 0.3, -0.1, 0.5)):
                y = tissue + 6 + k * 12
                if y > GB - 6:
                    continue
                x = WCX + f * gap_hw(y, t) + 3 * math.sin(t * 3 + k)
                a = int(255 * (1 - ss(20.4, 21.0, t)))
                draw.ellipse([x - 7, y - 2, x + 7, y + 2], fill=(255, 204, 150, a), outline=(170, 96, 60, a))
                draw.point((int(x), int(y)), fill=(120, 60, 40, a))

        if t >= 4.8 and t < 23.6:  # blood bead -> dry scab, pops off at the end
            hw = gap_hw(epi_y, t) + 6
            ry = 9 * ss(4.8, 5.8, t)
            lift = 200 * ss(22.2, 23.4, t)
            col = lerp_rgb(clot, (96, 46, 28), ss(9.5, 12.0, t))
            a = int(255 * (1 - ss(23.0, 23.6, t)))
            draw.ellipse([WCX - hw, epi_y - ry - lift, WCX + hw, epi_y + 4 - lift], fill=(*col, a), outline=(*lerp_rgb(col, (0, 0, 0), 0.4), a))
            if t > 10:
                for k in range(-2, 3):
                    draw.point((WCX + k * 9, epi_y - ry * 0.5 - lift), fill=(*lerp_rgb(col, (255, 255, 255), 0.3), a))

        for g in germs:  # bacteria land on the wound
            if t < g["t"] or t >= g["eaten"] + 0.25:
                continue
            if t >= g["eaten"]:
                draw_sparkle(draw, int(g["x"]), int(g["y"]), 3, (255, 248, 160, 255))
                continue
            fy = 40 + (g["y"] - 40) * ss(g["t"], g["t"] + 0.6, t)
            gx = g["x"] + math.sin(t * 6 + g["ph"])
            draw.rectangle([int(gx) - 3, int(fy) - 1, int(gx) + 3, int(fy) + 1], fill=(110, 220, 60, 255), outline=(30, 90, 20, 255))
        if 10.4 <= t <= 15.2:  # white blood cells squeeze out of the vessel and hunt
            for m, wps in enumerate(wbc_wps):
                mx, my, flip = interp_wps(wps, t)
                spr = MACROPHAGE_OPEN if int((t + m * 0.09) * 6.5) % 2 == 0 else MACROPHAGE_CLOSED
                draw_sprite(frame, spr, MACROPHAGE_PAL, mx, my, px=2, flip=flip)
        return frame.convert("RGB")

    # --- leukemia: stem cell makes normal blood cells -> DNA mutation -> blast doubles out of control,
    #     crowds the marrow (fewer normal cells) -> blasts spill into the blood (anaemia)
    rng_l = np.random.default_rng(13)
    marrow_dots = []  # macro marrow window (rx 16, ry 70) dot offsets
    while len(marrow_dots) < 26:
        fx, fy = float(rng_l.uniform(-13, 13)), float(rng_l.uniform(-62, 62))
        if (fx / 13) ** 2 + (fy / 64) ** 2 <= 1:
            marrow_dots.append((fx, fy))
    STEM, ORIG, VES_Y = (135, 285), (95, 300), 138
    cands = [(float(x + (y // 14 % 2) * 7 + rng_l.uniform(-2, 2)), float(y)) for y in range(184, 390, 14) for x in range(16, 254, 14)]
    cands = [c for c in cands if math.dist(c, STEM) > 22]
    cands.sort(key=lambda c: math.dist(c, ORIG) + rng_l.uniform(0, 14))
    blasts = [ORIG] + cands[:62]
    blast_birth = [10.0] + [11.0 + 1.2 * (k.bit_length()) for k in range(1, 63)]
    kinds = "rwrpr"
    normal = []  # (spawn time, kind, vessel entry x, keep-threshold)
    for i, ts in enumerate(np.arange(4.1, 24.0, 0.3)):
        normal.append((float(ts), kinds[i % 5], 135 + float(rng_l.uniform(-70, 70)), float(rng_l.uniform(0, 1))))
    escapes = [(20.4 + i * 0.22, blasts[20 + 2 * i]) for i in range(16)]
    ves_keep = [float(rng_l.uniform(0, 1)) for _ in range(15)]

    def blood_cell(draw, x, y, kind):
        x, y = int(x), int(y)
        if kind == "r":
            draw.ellipse([x - 4, y - 3, x + 4, y + 3], fill=(224, 40, 46, 255), outline=(120, 12, 20, 255))
            draw.rectangle([x - 1, y, x + 1, y], fill=(170, 20, 30, 255))
        elif kind == "w":
            draw.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(240, 236, 250, 255), outline=(150, 130, 180, 255))
            for dx, dy in ((-2, -1), (1, -2), (2, 1)):
                draw.rectangle([x + dx - 1, y + dy - 1, x + dx + 1, y + dy + 1], fill=(170, 130, 210, 255))
        elif kind == "p":
            draw.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(255, 220, 120, 255), outline=(190, 140, 40, 255))
        else:  # blast: big dark nucleus, thin rim, slight jitter
            draw.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(150, 110, 190, 255), outline=(40, 10, 60, 255))
            draw.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(80, 34, 120, 255))
            draw.point((x + 1, y - 1), fill=(220, 170, 255, 255))

    def draw_marrow(draw, t, is_bad):
        for i, (fx, fy) in enumerate(marrow_dots):
            x, y = tx + fx + math.sin(t * 2 + i), ty + fy + math.cos(t * 1.7 + i)
            if is_bad(i):
                draw.rectangle([x - 2, y - 2, x + 2, y + 2], fill=(120, 70, 170, 255), outline=(40, 10, 60, 255))
            else:
                draw.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(240, 70, 70, 255))

    def draw_bruises(draw, a):
        if a <= 0:
            return
        for bx, by, rx, ry in ((tx - 52, ty - 120, 14, 10), (tx + 50, ty + 90, 12, 9), (tx - 60, ty + 120, 10, 8)):
            draw.ellipse([bx - rx, by - ry, bx + rx, by + ry], fill=(110, 70, 150, a))
            draw.ellipse([bx - rx + 4, by - ry + 3, bx + rx - 4, by + ry - 3], fill=(80, 50, 130, a))
        for k in range(10):
            draw.point((tx + 44 + (k * 7) % 22, ty - 100 + (k * 11) % 26), fill=(200, 30, 40, a))

    def render_leuk_macro2(s: float, healed: bool) -> Image.Image:
        # Part 2 (s = t - 28): marrow test with a needle -> ... -> recovered leg, no bruises
        frame = Image.fromarray(macro_arr.copy(), "RGB").convert("RGBA")
        draw = ImageDraw.Draw(frame, "RGBA")
        if not healed:
            draw_marrow(draw, s, lambda i: i % 8)
            draw_bruises(draw, 200)
            u = ss(0.3, 1.2, s) - ss(2.6, 3.3, s)
            sx, sy, ex, ey = tx + 120, ty - 150, tx + 4, ty - 4
            L = math.hypot(ex - sx, ey - sy)
            dx, dy = (ex - sx) / L, (ey - sy) / L
            px, py = sx + (ex - sx) * u - dx * 40 * (1 - u), sy + (ey - sy) * u - dy * 40 * (1 - u)
            draw.line([(px, py), (px - dx * 50, py - dy * 50)], fill=(200, 206, 216, 255), width=2)
            bx0, by0 = px - dx * 50, py - dy * 50
            draw.line([(bx0, by0), (bx0 - dx * 60, by0 - dy * 60)], fill=(226, 236, 246, 255), width=11)
            fill = 56 * ss(1.3, 2.5, s)
            if fill > 1:
                draw.line([(bx0 - dx * 2, by0 - dy * 2), (bx0 - dx * fill, by0 - dy * fill)], fill=(150, 60, 120, 255), width=7)
            draw.line([(bx0 - dx * 60, by0 - dy * 60), (bx0 - dx * 74, by0 - dy * 74)], fill=(120, 126, 140, 255), width=4)
        else:
            draw_marrow(draw, s, lambda i: False)
            draw_bruises(draw, int(200 * (1 - ss(24.6, 25.6, s))))
            if s >= 25.3:
                healed_sparkles(draw, s)
        return frame.convert("RGB")

    death_rank = rng_l.permutation(63)
    drug = [(5.0 + i * 0.2, float(rng_l.uniform(20, 250)), float(rng_l.uniform(20, 250)), float(rng_l.uniform(180, 390))) for i in range(40)]

    def render_leuk_micro(t: float, part: int = 1) -> Image.Image:
        # part 1: onset. part 2 (t = seconds since the part started): chemo kills blasts, marrow recovers.
        frame = Image.fromarray(micro_arr.copy(), "RGB").convert("RGBA")
        draw = ImageDraw.Draw(frame, "RGBA")
        if part == 1:
            crowd, anemia = ss(14.5, 19.5, t), 0.75 * ss(17.0, 23.0, t)
        else:
            crowd, anemia = 1.0 - ss(16.5, 20.0, t), 0.75 * (1.0 - ss(19.0, 23.0, t))
        for i in range(15):  # background flow: red cells thin out (anaemia), blasts take over
            x = ((i * 20 + t * 40.0) % 300) - 15
            y = VES_Y + ((i % 3) - 1) * 9
            if ves_keep[i] > anemia:
                blood_cell(draw, x, y, "r")
            elif i % 2 == 0 and (t > 20.4 if part == 1 else t < 8.0 + i * 0.4):
                blood_cell(draw, x, y, "b")
        for ts, kind, ex, keep in normal:  # new cells leave the stem cell and enter the vessel
            age = t - ts
            if age < 0 or (keep < ss(14.5, 19.5, ts) if part == 1 else keep > ss(16.5, 20.0, ts)):
                continue
            if age < 0.8:
                u = ss(0, 0.8, age)
                x, y = STEM[0] + (ex - STEM[0]) * u, STEM[1] + (168 - STEM[1]) * u
            elif age < 1.0:
                x, y = ex, 168 - 30 * (age - 0.8) / 0.2
            else:
                x, y = ex + 40 * (age - 1.0), VES_Y
            if x < 290:
                blood_cell(draw, x, y, kind)
        sq = 1.0 - 0.25 * crowd  # stem cell gets squeezed and dims
        r = (11 + math.sin(t * 5) * (1 if crowd < 0.1 else 0)) * sq
        draw.ellipse([STEM[0] - r, STEM[1] - r, STEM[0] + r, STEM[1] + r], fill=(*lerp_rgb((210, 170, 236), (160, 140, 170), crowd), 255), outline=(90, 50, 130, 255))
        draw.ellipse([STEM[0] - r * 0.55, STEM[1] - r * 0.55, STEM[0] + r * 0.55, STEM[1] + r * 0.55], fill=(*lerp_rgb((130, 80, 180), (110, 96, 120), crowd), 255))

        if part == 2:
            for k, (bx, by) in enumerate(blasts):  # every blast is there; chemo kills them one by one
                d = 9.8 + death_rank[k] * 6.5 / 63
                if t < d:
                    blood_cell(draw, bx + (1 if int(t * 10 + k) % 4 == 0 else 0), by, "b")
                elif t < d + 0.4:
                    u = (t - d) / 0.4
                    rr = int(3 + 8 * u)
                    draw.ellipse([bx - rr, by - rr, bx + rr, by + rr], outline=(200, 255, 200, int(255 * (1 - u))))
                    g = int(5 * (1 - u))
                    draw.ellipse([bx - g, by - g, bx + g, by + g], fill=(140, 130, 150, 255))
            for ts, vx, mx, my in drug:  # chemo drops ride the blood, then seep into the marrow
                age = t - ts
                if age < 0:
                    continue
                travel = (vx + 5) / 70.0
                if age < travel:
                    x, y, a = -5 + 70 * age, VES_Y + 6, 255
                elif age < travel + 0.8:
                    u = ss(0, 0.8, age - travel)
                    x, y, a = vx + (mx - vx) * u, VES_Y + 6 + (my - VES_Y - 6) * u, 255
                else:
                    x, y, a = mx, my, int(255 * (1 - ss(0, 1.0, age - travel - 0.8)))
                if a > 0:
                    draw.rectangle([int(x) - 1, int(y) - 1, int(x) + 1, int(y) + 1], fill=(110, 230, 110, a))
                    draw.point((int(x), int(y)), fill=(230, 255, 230, a))
            return frame.convert("RGB")

        if 9.3 <= t < 10.6:  # a normal white-cell precursor ... hit by a DNA error
            blood_cell(draw, *ORIG, "w")
        if 9.8 <= t < 10.3:
            pts = [(ORIG[0] + (8 if k % 2 else -8), 170 + k * (ORIG[1] - 170) / 6) for k in range(7)]
            draw.line(pts, fill=(255, 240, 110, 255), width=2)
            draw_sparkle(draw, ORIG[0], ORIG[1], 5, (255, 255, 200, 255))
        for k, (bx, by) in enumerate(blasts):
            tb = blast_birth[k]
            if t < tb or (k == 0 and t < 10.6):
                continue
            px, py = blasts[k // 2] if k else ORIG
            u = ss(tb, tb + 0.5, t)
            jx = 1 if int(t * 10 + k) % 4 == 0 else 0
            blood_cell(draw, px + (bx - px) * u + jx, py + (by - py) * u, "b")
        if 10.3 <= t < 10.6:
            draw_sparkle(draw, ORIG[0], ORIG[1], 4, (220, 170, 255, 255))
        for ts, (bx, by) in escapes:  # blasts spill out into the blood
            age = t - ts
            if age < 0:
                continue
            if age < 0.6:
                x, y = bx, by + (168 - by) * ss(0, 0.6, age)
            elif age < 0.8:
                x, y = bx, 168 - 30 * (age - 0.6) / 0.2
            else:
                x, y = bx + 40 * (age - 0.8), VES_Y
            if x < 290:
                blood_cell(draw, x, y, "b")
        return frame.convert("RGB")

    def render_micro(t: float) -> Image.Image:
        if mechanism == "leukemia":
            return render_leuk_micro(t)
        if mechanism == "wound":
            return render_wound_micro(t)
        if mechanism == "melon_tea":
            return render_tea_micro(t)
        if mechanism == "tooth":
            return render_tooth_micro(t)
        if mechanism == "gray_hair":
            return render_hair_micro(t)
        # Swelling / compression envelope based on mechanism
        if mechanism == "impact" and 4.2 <= t < 6.4:
            # Downward blunt compression before hematoma rebounds upward!
            u = math.sin(((t - 4.2) / 2.2) * math.pi)
            amp, redness = -16.0 * u, 0.35 * u
        elif t < 9.5:
            amp, redness = 0.0, 0.0
        elif t < 11.4:
            u = (t - 9.5) / 1.9
            u = u * u * (3.0 - 2.0 * u)
            amp, redness = swell_max * u, swell_red * u
        elif t < 16.0:
            amp = swell_max + 1.5 * math.sin((t - 11.4) * 5.0)
            redness = swell_red
        elif t < 20.5:
            u = (t - 16.0) / 4.5
            amp, redness = swell_max - (swell_max * 0.28) * u, swell_red * (1.0 - 0.35 * u)
        elif t < 24.0:
            u = (t - 20.5) / 3.5
            u = u * u * (3.0 - 2.0 * u)
            amp, redness = (swell_max * 0.72) * (1.0 - u), (swell_red * 0.65) * (1.0 - u)
        else:
            amp, redness = 0.0, 0.0

        deformed = deform_skin(micro_arr, amp, redness, y_epidermis=epi_y, blister_tint=(mechanism == "friction"))
        frame = Image.fromarray(deformed, "RGB").convert("RGBA")
        draw = ImageDraw.Draw(frame, "RGBA")

        # Continuous flowing RBCs
        for i in range(18):
            x = ((i * (NW + 20) / 18) + t * 38.0) % (NW + 20) - 10
            y = cap_y(x) + ((i % 3) - 1) * 4.2 + math.sin(t * 4.0 + i) * 0.8
            ix, iy = int(round(x)), int(round(y))
            draw.rectangle([ix - 2, iy - 1, ix + 2, iy + 1], fill=(135, 14, 18, 255))
            draw.rectangle([ix - 1, iy - 1, ix + 1, iy + 1], fill=(224, 38, 42, 255))
            draw.point((ix - 1, iy - 1), fill=(255, 118, 110, 255))

        # Mechanism-specific Act 2 tool/trigger
        if mechanism == "puncture" and 4.0 <= t <= 9.45:
            if t < 5.1:
                u = (t - 4.0) / 1.1
                tip_y = int((cap_y0 - 8) * (u * u * (3.0 - 2.0 * u)))
                pulsing = False
            elif t < 8.6:
                tip_y = int(cap_y0 - 8 + round(math.sin(t * 14.0) * 1.5))
                pulsing = True
            else:
                tip_y = int((cap_y0 - 8) * (1.0 - (t - 8.6) / 0.85))
                pulsing = False
            cx = NW // 2
            draw.rectangle([cx - 2, 0, cx + 1, tip_y], fill=(26, 20, 34, 255))
            draw.rectangle([cx - 1, 0, cx - 1, tip_y], fill=(78, 66, 94, 255))
            if pulsing:
                py = int((t * 140) % max(10, tip_y))
                draw.rectangle([cx - 2, py, cx + 1, min(tip_y, py + 6)], fill=(*p_inner, 255))
            draw.rectangle([cx - 1, tip_y, cx, tip_y + 5], fill=(20, 16, 26, 255))
        elif mechanism == "impact" and 4.0 <= t <= 6.8:
            u = math.sin(max(0.0, min(1.0, (t - 4.2) / 2.2)) * math.pi)
            bar_y = int(epi_y - 26 + 34 * u)
            draw.rectangle([NW // 2 - 48, 0, NW // 2 + 48, bar_y], fill=(156, 96, 48, 255), outline=(60, 30, 14, 255))
        elif mechanism == "friction" and 4.0 <= t <= 9.5:
            dx = int(28 * math.sin((t - 4.0) * 10.0))
            draw.rectangle([NW // 2 - 44 + dx, epi_y - 18, NW // 2 + 44 + dx, epi_y - 1], fill=(190, 48, 52, 255), outline=(45, 14, 16, 255))
            if int(t * 14) % 2 == 0:
                draw_sparkle(draw, NW // 2 + dx, epi_y - 2, 3, (255, 240, 130, 255))

        # Foreign / inflammatory particles (saliva / pooled blood / fluid debris)
        for s in particles:
            if t >= s["spawn_t"] and t < s["eaten_t"]:
                travel = 1.0 - (1.0 - min(1.0, (t - s["spawn_t"]) / 0.9)) ** 2
                sx = NW * 0.50 + (s["tx"] - NW * 0.50) * travel + math.sin(t * 4.5 + s["phase"]) * 1.5
                sy = (cap_y0 - 30.0) + (s["ty"] - (cap_y0 - 30.0)) * travel + math.cos(t * 3.8 + s["phase"]) * 1.5 - max(0.0, amp) * 0.35
                ix, iy, r = int(round(sx)), int(round(sy)), s["size"]
                draw.ellipse([ix - r, iy - r, ix + r, iy + r], fill=(*p_outer, 255))
                draw.ellipse([ix - r + 1, iy - r + 1, ix + r - 1, iy + r - 1], fill=(*p_inner, 255))
            elif 0.0 <= (t - s["eaten_t"]) < 0.22:
                draw_sparkle(draw, int(round(s["tx"])), int(round(s["ty"] - max(0.0, amp) * 0.35)), 3, (255, 248, 160, 255))

        # Histamine / inflammation sparkles
        if 9.6 <= t <= 15.6:
            fade = 1.0 if t < 14.5 else max(0.0, 1.0 - (t - 14.5) / 1.1)
            for sp in sparkles:
                if t >= sp["spawn_t"]:
                    tw = 0.5 + 0.5 * math.sin(t * 9.0 + sp["phase"])
                    if tw > 0.35:
                        draw_sparkle(draw, int(sp["x"] + math.sin(t * 2.5 + sp["phase"]) * 2), int(sp["y"] - max(0.0, amp) * 0.45), max(1, int(round(sp["size"] * tw))), (255, 210, 255, int(245 * fade)))

        # Nerve spark
        if 12.2 <= t <= 14.8 and abs(math.sin((t - 12.2) * 14.0)) > 0.45:
            draw_sparkle(draw, nerve_x, nerve_y, 4, (255, 242, 110, 230))
            draw_sparkle(draw, nerve_x + 6, nerve_y - 16, 2, (255, 255, 200, 220))

        # Chomping macrophages
        if 15.0 <= t <= 20.5:
            for m_id, wps in enumerate(mac_waypoints):
                mx, my, flip = interp_wps(wps, t)
                spr = MACROPHAGE_OPEN if ((int((t + m_id * 0.09) * 6.5)) % 2 == 0) else MACROPHAGE_CLOSED
                draw_sprite(frame, spr, MACROPHAGE_PAL, mx, my - max(0.0, amp) * 0.25, px=2, flip=flip)

        # Lymphatic vessel fluid drainage
        if 20.5 <= t <= 24.5:
            for ld in lymph_drops:
                prog = (ld["offset"] + (t - 20.5) * 0.42) % 1.0
                ly = int(epi_y + 30 + prog * 235)
                lx = int(lymph_x + 5.0 * math.sin((ly - 170) / 55.0))
                r = ld["size"]
                draw.ellipse([lx - r, ly - r - 1, lx + r, ly + r + 1], fill=(165, 248, 255, 220))
                draw.ellipse([lx - r + 1, ly - r, lx + r - 1, ly + r], fill=(242, 255, 255, 255))

        return frame.convert("RGB")

    output_mp4 = project_dir / f"output_{slug}.mp4"
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{OUT_W}x{OUT_H}", "-pix_fmt", "rgb24", "-r", str(fps),
        "-i", "-", "-i", str(wav_path),
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        str(output_mp4),
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)

    try:
        for f_idx in range(total_frames):
            t = f_idx / fps
            # A mechanism with a part 2 replays the same macro/zoom/micro/macro timeline from t = 28 (s = t - 28)
            part2 = mechanism == "leukemia" and t >= 28.0
            s = t - 28.0 if part2 else t
            r_macro = render_leuk_macro2 if part2 else render_macro
            r_micro = (lambda x: render_leuk_micro(x, 2)) if part2 else render_micro
            if s < 3.45:
                native = r_macro(s, False)
            elif s < 4.05:
                u = (s - 3.45) / 0.60
                native = Image.blend(zoom_crop(r_macro(s, False), 1.0 + 2.4 * u * u, zoom_tx, zoom_ty), r_micro(4.0), u * u)
            elif s < 24.0:
                native = r_micro(s)
                if 15.2 <= s <= 20.2:
                    z = 1.0 + 0.16 * (min(1.0, (s - 15.2) / 0.7) if s < 15.9 else (min(1.0, (20.2 - s) / 0.7) if s > 19.5 else 1.0))
                    native = zoom_crop(native, z, 0.50, 0.50)
            elif s < 24.6:
                u = (s - 24.0) / 0.60
                native = Image.blend(r_micro(24.0), zoom_crop(r_macro(24.6, True), 1.0 + 2.2 * (1.0 - u) ** 2, zoom_tx, zoom_ty), u)
            else:
                native = r_macro(s, True)

            up = native.resize((OUT_W, OUT_H), Image.Resampling.NEAREST)
            overlay = Image.new("RGBA", (OUT_W, OUT_H), (0, 0, 0, 0))
            for hud in sb.get("hud_events", []):
                if hud["start"] <= t <= hud["end"]:
                    draw_hud(overlay, hud["icon"], hud["text"])
            for callout in sb.get("callouts", []):
                if callout["start"] <= t <= callout["end"]:
                    draw_callout(overlay, callout, t, OUT_W, OUT_H)

            proc.stdin.write(Image.alpha_composite(up.convert("RGBA"), overlay).convert("RGB").tobytes())
    finally:
        if proc.stdin:
            proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("FFmpeg encoding failed")

    # Export ready-to-post publish.txt
    topic_name = sb.get("topic", slug)
    default_caption = f"How {topic_name} Work #animation #science #medical #8bit"
    pub_path = project_dir / "publish.txt"
    pub_path.write_text(
        f"Topic: {topic_name}\n"
        f"Mechanism: {mechanism}\n"
        f"Video: {output_mp4.name} ({OUT_W}x{OUT_H}, {fps}fps, {total_dur:.1f}s)\n\n"
        f"Caption (Instagram Reels / YouTube Shorts / TikTok):\n"
        f"{sb.get('caption', default_caption)}\n",
        encoding="utf-8",
    )
    print(f"Rendered: {output_mp4}")
    print(f"Publish copy: {pub_path}")
    return output_mp4


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render 16-bit Pixel Science Reel")
    parser.add_argument("--project", required=True, help="Project directory containing storyboard.json")
    args = parser.parse_args()
    render_project(Path(args.project).resolve())
