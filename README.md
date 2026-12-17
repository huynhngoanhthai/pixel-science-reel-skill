# Pixel Science Reel Skill (`@8bit_sciences` Style Pipeline)

An end-to-end **Antigravity Agent Skill** for producing viral, language-agnostic **16-bit SNES/GBA pixel-art everyday science & medical explainer Reels** (1080×1920, 30fps, 25–33s) inspired by `@8bit_sciences`.

## Demo Reference Video (`How Mosquito Bites Work`)

<p align="center">
  <img src="docs/demo_mosquito_bite.gif" alt="How Mosquito Bites Work - 16-bit Pixel Science Reel Demo" width="320" />
</p>

> **Full 1080×1920 30fps MP4 with 5-Channel 8-bit Chiptune BGM & SFX:**
> [Download / Watch `docs/demo_mosquito_bite.mp4` (5.5 MB)](https://github.com/10291124jcjc-dotcom/pixel-science-reel-skill/raw/main/docs/demo_mosquito_bite.mp4)

![6-Act Output Preview](docs/preview_contact_sheet.png)

## Why This Pipeline Works
* **Pixel-Locked Consistency**: Uses 2 spotless 16-bit base plates (`macro_clean.png` + `micro_clean.png`) so hair follicles, capillaries, fat cells, and backgrounds never drift or melt.
* **True 30fps Procedural Pixel Animation**: Native `270×480` pixel canvas integer-upscaled 4× (`Image.NEAREST`) to `1080×1920`—every red blood cell, saliva droplet, bulging epidermis dome, hunting macrophage, and draining lymph bubble stays razor-sharp.
* **9 Built-In Mechanism Presets**: `puncture` (bites/stings/splinters), `impact` (head bumps/bruises), `friction` (blisters/burns), `internal` (cramps/congestion), `tooth` (baby teeth falling out), `gray_hair` (hair turning gray), `melon_tea` (cooking winter melon tea), `wound` (cuts healing), and `leukemia` (how leukemia starts)
* **Vietnamese On-Screen Text**: the pixel font renders full Vietnamese diacritics; all callouts/HUD must be Vietnamese—all driven cleanly by `storyboard.json`.
* **Hybrid AI Video Ready**: Drop optional Google Flow / Veo / Kling clips into `clips/shot_01.mp4` or `clips/shot_06.mp4` and the engine seamlessly blends them into the exact same pixel HUD, leader line, and 8-bit audio pipeline.
* **5-Channel 8-bit Chiptune BGM + Foley SFX**: Includes 3 built-in retro chiptune moods (`curious`, `tense`, `warm`) + an external `bgm_file` slot with automatic SFX ducking.
* **Automated Visual QA & Publishing Copy**: Extracts a 6-panel contact sheet and generates ready-to-post `publish.txt`.

---

## Repository Structure

```text
.
├── .agents/
│   └── skills/
│       └── pixel-science-reel/
│           ├── SKILL.md                      # Antigravity Skill definition & SOP
│           ├── references/
│           │   ├── prompt_templates.md       # 16-bit base plate & Google Flow prompts
│           │   ├── storyboard_schema.md      # storyboard.json schema & coordinate guide
│           │   └── topic_bank.md             # 32 curated viral everyday science topics
│           └── scripts/
│               ├── engine.py                 # Universal 30fps pixel animation compositor
│               ├── audio_synth.py            # 5-ch 8-bit BGM (3 moods) + external BGM mixer
│               └── qa_verify.py              # 6-panel visual QA contact sheet generator
├── examples/
│   └── mosquito_bite/                        # Ready-to-run complete example project
│       ├── frames/
│       │   ├── macro_clean.png
│       │   └── micro_clean.png
│       ├── storyboard.json
│       └── publish.txt
├── docs/
│   └── preview_contact_sheet.png
├── requirements.txt
└── README.md
```

---

## Quick Start

### 1. Prerequisites
* Python 3.10+
* FFmpeg in `PATH`

```bash
pip install -r requirements.txt
```

### 2. Render the Included Example (`How Mosquito Bites Work`)
```bash
python .agents/skills/pixel-science-reel/scripts/engine.py --project examples/mosquito_bite
python .agents/skills/pixel-science-reel/scripts/qa_verify.py --project examples/mosquito_bite
```

Outputs:
* `examples/mosquito_bite/output_mosquito_bite.mp4` (1080×1920, 30fps, H.264 + 192k AAC)
* `examples/mosquito_bite/publish.txt`
* `examples/mosquito_bite/build/contact_sheet.png`

### 3. Use as an Antigravity Skill
Clone this repo into your workspace (`.agents/skills/pixel-science-reel/` is auto-discovered by Antigravity), or copy `.agents/skills/pixel-science-reel/` into `~/.gemini/config/skills/pixel-science-reel/` to make it available globally across all projects.

Then simply ask Antigravity:
> "Use the `pixel-science-reel` skill to produce a new 16-bit explainer video for **How Head Bumps Work**."
