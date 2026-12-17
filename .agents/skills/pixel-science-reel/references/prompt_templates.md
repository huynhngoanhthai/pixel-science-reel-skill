# 16-bit Pixel Art Prompt Templates (Pixel-Locked Workflow)

Always enforce **ZERO text, ZERO letters, ZERO numbers, ZERO arrows, ZERO UI/HUD overlays, ZERO watermarks** on every generated image or video clip.

---

## 1. Macro Clean Base Plate (`frames/macro_clean.png`)

### Style A: Outdoor / Everyday Scene (Best for bites, stings, sports, sunburn, blisters)
```text
9:16 vertical portrait 16-bit SNES/GBA retro pixel art illustration. Crisp visible pixel clusters, rich retro dithering, clean dark pixel outlines, vibrant color palette.
Scene: [OUTDOOR/INDOOR SETTING, e.g. twilight flower meadow with dithered indigo sky, pixel clouds, rolling dark-green hills, and tiny wildflowers at the bottom].
Subject: [BODY PART, e.g. a human forearm with a rolled-up olive-green sleeve entering from the right side across the middle-lower frame], showing clean, smooth, healthy skin with NO injury, NO insect, and NO sparkles yet.
Strict constraints: ZERO text, ZERO letters, ZERO numbers, ZERO arrows, ZERO UI/HUD overlays, ZERO watermarks. Pure clean 16-bit pixel art only.
```

### Style B: Dark Blueprint Grid (Best for head bumps, splinters, dental, internal body parts)
```text
9:16 vertical portrait 16-bit SNES/GBA retro pixel art medical illustration. Crisp pixel clusters, retro shading, clean dark outlines.
Background: Minimalist dark teal-black retro technical blueprint grid (#081418 with faint thin #133038 grid lines).
Subject: [BODY PART IN PROFILE, e.g. a bald human head in side profile / human fingertip close-up], clean healthy skin with NO impact rays and NO injury yet.
Strict constraints: ZERO text, ZERO letters, ZERO numbers, ZERO arrows, ZERO UI/HUD overlays, ZERO watermarks.
```

---

## 2. Micro Clean Anatomical Cutaway (`frames/micro_clean.png`)

```text
9:16 vertical portrait 16-bit SNES/GBA retro pixel art anatomical cross-section cutaway illustration. Crisp visible pixels, rich dithering, high contrast, inspired by retro medical science animations.
Exact vertical layer layout (top to bottom):
- Top 28% (y=0% to 28%): Solid pure black void (#000000) above the skin surface.
- Epidermis (y=28% to 37%): Flat, calm horizontal tan/peach skin layer across the entire width.
- Dermis (y=37% to 68%): Warm pink-coral tissue layer containing one tiny pixel hair follicle on the left side (around x=18%).
- Blood Vessel (y=58% to 64%): One horizontal bright red capillary running across the entire width, filled with subtle dark-red interior shading.
- Lymphatic Vessel (x=83% to 90%): One vertical bright green tubular lymphatic vessel running straight down the right side from the dermis through the fat layer to the bottom.
- Subcutaneous Fat (y=68% to 84%): Distinct yellow bubbly honeycomb fat cells layer.
- Muscle / Bone Base (y=84% to 100%): [Dark crimson striated muscle layer OR rigid white skull bone layer for head bump].
Strict constraints: Completely clean resting anatomy—NO needle, NO venom, NO swelling, NO macrophages, NO text, NO labels, NO leader lines, NO arrows, NO UI overlays.
```

---

## 2b. Tooth Plates (`mechanism: tooth`)

Macro (`frames/macro_clean.png`):
```text
9:16 vertical portrait 16-bit SNES/GBA retro pixel art illustration. Crisp pixel clusters, clean dark outlines.
Background: dark teal-black retro blueprint grid (#081418 with faint #133038 grid lines).
Subject: extreme close-up of a smiling 6-year-old child's wide open mouth, centered in the lower-middle of the frame, upper and lower rows of small white baby teeth clearly visible, with ONE EMPTY GAP in the middle of the LOWER front teeth showing pink gum (no tooth in the gap).
Strict constraints: ZERO text, ZERO letters, ZERO numbers, ZERO arrows, ZERO UI/HUD overlays, ZERO watermarks.
```

Micro (`frames/micro_clean.png`) — the engine draws both teeth, so the plate must have NO teeth:
```text
9:16 vertical portrait 16-bit SNES/GBA retro pixel art anatomical cross-section of a lower jaw. Crisp pixels, rich dithering, flat horizontal layers.
Exact layout (top to bottom):
- Top 27%: solid pure black void (#000000).
- 27% to 37%: flat horizontal pink gum layer with a light pink top edge, across the full width.
- 37% to 87%: cream/beige spongy jaw bone with subtle darker dithered pores.
- 87% to 100%: dark crimson tissue.
Strict constraints: NO teeth, NO roots, NO cells, NO text, NO labels, NO arrows, NO UI overlays. Pure clean layers only.
```

## 3. Optional Google Flow (Veo 3.1) Frames-to-Video Prompt Template (Hybrid Mode)

Use when you want AI-generated motion for a complex macro hook or custom transition (`clips/shot_01.mp4`):
```text
16-bit SNES retro pixel art animation, crisp nearest-neighbor pixel aesthetic, locked static camera, no blur, no text, no labels, no UI.
[DESCRIBE EXACT PHYSICAL ACTION BETWEEN START AND END FRAME, e.g. A pixel-art basketball flies in from the left and jams into the outstretched fingertip with white comic pixel impact lines, then bounces away as the knuckle swells red.]
Smooth 2D retro game animation.
```
