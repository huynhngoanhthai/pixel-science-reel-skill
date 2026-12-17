---
name: pixel-science-reel
description: >-
  End-to-end production pipeline for viral 16-bit pixel-art everyday biology and medical
  explainer Reels (9:16 vertical, 25–33s, @8bit_sciences style). Automates 4-act storyboard
  design, pixel-locked 16-bit base plate generation prompts, 30fps procedural pixel animation
  (or hybrid Google Flow/Veo clip compositing), crisp bitmap VCR time HUD, 1px white leader
  lines with typewriter callouts, 5-channel 8-bit chiptune BGM + SFX mixing, visual QA contact
  sheet verification, and Instagram/Shorts publishing copy.
---

# Pixel Science Reel Production Skill

Produce viral **16-bit SNES/GBA pixel-art everyday science & medical explainer Reels** (1080×1920, 30fps, 25–33s) inspired by `@8bit_sciences`.

## Core Winning Formula (Never Break These Rules)
1. **Zero Voiceover, Zero Intro Card, Zero Cover Text**: 100% visual storytelling + ultra-concise uppercase pixel callouts + retro 8-bit audio.
   **All on-screen text MUST be Vietnamese with full diacritics** (callouts, HUD, caption), e.g. `TẾ BÀO SẮC TỐ`, `▶▶ 3 THÁNG`. The pixel font composes every Vietnamese mark (sắc, huyền, hỏi, ngã, nặng, ^, ˘, horn, Đ). Keep labels ≤ 20 characters so they fit the frame.
2. **Strict 4-Act Narrative Arc (25–33s)**:
   - **Act 1 — Macro Hook (0–4s)**: Instantly relatable everyday injury/sensation on a human body part (outdoor pixel meadow/scene or dark blueprint grid). No title card.
   - **Act 2 — Micro Mechanism (4–15s)**: Zoom into a pure-black-top 16-bit anatomical cross-section (`▶ SLOW` → `▶▶ 10 MIN`) showing *why* the symptom happens (piercing, compression, shearing, fluid/venom release, swelling).
   - **Act 3 — Immune Cleanup & Drainage (15–24.5s)**: The viral satisfaction payoff (`▶▶ 12 HR` → `▶▶ DAY 2`): cute chunky pixel macrophages emerge from the capillary to chomp debris/pathogens, followed by glowing fluid draining down the green lymphatic vessel as swelling subsides.
   - **Act 4 — Macro Payoff & Loop (24.5–28s)**: Zoom back out to smooth, healed skin with twinkling white pixel sparkles and a crisp `HEALED` / `REPAIRED` callout.
3. **Pixel-Locked Visual Consistency**: Never generate 6 unrelated images from scratch. Generate **1 spotless Macro Base Plate** + **1 spotless Micro Cutaway Base Plate** (or reference-edit from the base plate) so every hair follicle, capillary, fat cell, and background pixel stays 100% locked.
4. **Crisp Native Pixel Grid**: Render procedural animation on a native `270×480` pixel canvas and integer-upscale 4× (`Image.NEAREST`) to `1080×1920` so every pixel edge, bitmap glyph, and 1px leader line is razor sharp.

---

## Standard End-to-End Workflow

### Step 1: Select Topic & Mechanism Preset
Pick a relatable everyday body phenomenon (see `references/topic_bank.md`) and choose one of the 4 built-in mechanism presets in `scripts/engine.py`:
- `puncture` — Piercing & injection (bee sting, mosquito bite, splinter, vaccine shot)
- `impact` — Blunt trauma & hematoma (head bump, jammed finger, shin bruise)
- `friction` — Shear / thermal blister (shoe blister, sunburn, minor burn)
- `internal` — Internal vascular / muscular spasm (muscle cramp, nosebleed, hiccups)
- `tooth` — Baby tooth replacement: adult tooth rises, odontoclasts dissolve the baby root, baby tooth pops out, adult incisor erupts (use `actor: baby_tooth` and the tooth plate prompts)
- `gray_hair` — Hair turning gray: melanocytes feed melanin into the growing shaft, H2O2 builds up, melanocytes die, new hair grows white (`actor: gray_hair`)
- `melon_tea` — Cooking process, not anatomy: winter melon cubes + brown sugar in a pot, melon releases water, slow simmer darkens the syrup, strain, iced glass (`actor: melon_tea`)
- `wound` — Cut healing: bleeding, platelets + fibrin clot and scab, white cells eat bacteria, fibroblasts + new vessels fill the gap, skin closes, scab falls off (`actor: cut`)
- `leukemia` — Disease onset, not healing: marrow stem cell makes normal blood cells, a DNA error creates a blast that doubles out of control, crowds the marrow and spills into the blood; ending shows symptoms + "see a doctor" (`actor: leukemia`)

No AI image generator? Draw the two base plates in code with `scripts/plate_kit.py` (dithered ramps, ellipses, outlines); see `projects/*/make_plates.py` for examples.

Create a new project directory, e.g. `projects/<slug>/` with `frames/`, `clips/` (optional), and `build/`.

### Step 2: Generate 2 Pixel-Locked 16-bit Base Plates
Use `image-generator` (or any 16-bit image generator) with the locked templates in `references/prompt_templates.md`:
1. `frames/macro_clean.png` — 9:16 16-bit SNES pixel art of the clean body part in its outdoor/indoor or dark-blueprint scene (**ZERO text, ZERO UI**).
2. `frames/micro_clean.png` — 9:16 16-bit SNES pixel art anatomical cross-section with solid `#000000` top 25% void, flat epidermis, pink dermis, horizontal red capillary, vertical green lymphatic vessel on the right, yellow bubbly subcutaneous fat, and crimson muscle at bottom (**ZERO text, ZERO UI, ZERO foreign objects**).

*(Optional Hybrid Mode)*: If a specific shot requires complex macro motion (e.g., basketball hitting a finger), generate an AI video clip via Google Flow (Veo Frames-to-Video) and place it in `clips/shot_XX.mp4` — the engine automatically blends AI video clips into the exact same HUD, callout, and 8-bit audio pipeline!

### Step 3: Author `storyboard.json`
Follow `references/storyboard_schema.md` to configure:
- `topic`, `slug`, `mechanism` (`puncture` | `impact` | `friction` | `internal` | `tooth` | `gray_hair` | `melon_tea` | `wound` | `leukemia`)
- `bgm_mood` (`curious` | `tense` | `warm`) or optional `bgm_file` (external `.mp3`/`.wav` track automatically ducked and mixed with 8-bit SFX!)
- `macro_config` & `micro_config` (exact coordinates, particle colors, swelling amplitude, macrophage count, lymph vessel x-position)
- `hud_events` (`▶ SLOW`, `▶▶ 5 MIN`, `▶▶ 12 HR`, `▶▶ DAY 2`)
- `callouts` (staggered short Vietnamese labels so leader lines NEVER cross over another text block)
- `sfx_events` (timestamped 8-bit foley cues)

### Step 4: Render 30fps Full-Dynamic Reel & Mix Audio
Run the unified engine from the project folder or pass `--project`:

```bash
python .agents/skills/pixel-science-reel/scripts/engine.py --project projects/<slug>
```

Outputs:
- `projects/<slug>/output_<slug>.mp4` (1080×1920, 30fps, H.264 CRF 17 + 192k AAC)
- `projects/<slug>/publish.txt` (ready-to-post Instagram/YouTube Shorts caption & hashtags)

### Step 5: Mandatory Visual QA Verification
Always run the QA script to extract a 6-panel contact sheet and verify alignment before delivering:

```bash
python .agents/skills/pixel-science-reel/scripts/qa_verify.py --project projects/<slug>
```

Inspect `projects/<slug>/build/contact_sheet.png` and verify:
- [ ] Zero leader lines crossing over text blocks
- [ ] Every anchor dot lands cleanly on its intended anatomical structure
- [ ] Swelling dome, macrophages, and lymph droplets align with the base plate layers
- [ ] Top-left VCR HUD (`▶` / `▶▶`) is crisp and unobstructed
- [ ] Final frame resolves cleanly to `HEALED` / `REPAIRED`

---

## Bundled Files
- `scripts/engine.py` — Universal 30fps procedural 16-bit pixel animation & hybrid clip compositor
- `scripts/audio_synth.py` — 5-channel NES/SNES chiptune BGM (3 moods) + external BGM ducking mixer + 8-bit Foley SFX
- `scripts/qa_verify.py` — 6-panel contact sheet extractor & publish package generator
- `references/prompt_templates.md` — Pixel-locked 16-bit macro & micro base plate + Google Flow prompt templates
- `references/storyboard_schema.md` — Complete `storyboard.json` specification & coordinate calibration guide
- `references/topic_bank.md` — 32 curated viral everyday biology/medical topics mapped to mechanism presets
