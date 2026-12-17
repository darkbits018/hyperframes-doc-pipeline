# Documentary Maker Pipeline (HyperFrames + Sarvam AI + FFmpeg)

Reusable 8-minute (8 × 1-minute scene) documentary workflow for YouTube — works in **any language** (Kannada, Hindi, Tamil, Telugu, English, etc.).

## What's Inside
* `new_doc.py` — Scaffolds a new documentary (`DIRECTION_AND_PLAN.md`, `SCRIPT_*.md`, `IMAGES_AND_PROMPTS.md`, and `MEDIA_ROOT` subfolders).
* `generate_kannada_voice.py` — Batch TTS generator via Sarvam AI (supports 11 Indian languages via `--lang`).
* `templates/` — 4 reusable Vox/Johnny Harris style HyperFrames scenes (`hook-title.html`, `map-route.html`, `photo-callout.html`, `stat-timeline.html`).
* `stitch_video.py` — Concatenates rendered `scene-01.mp4`…`scene-08.mp4` into `final/<doc>.mp4` with optional `--bgm` mixing.
* `.agents/skills/doc-pipeline/SKILL.md` — Project skill so Antigravity follows the exact workflow automatically.

## Setup on a New PC (Give this prompt to Antigravity)
> Clone this repo and set up the documentary-maker pipeline from scratch:
> 1. Ask me **which language(s)** I want to make documentaries in (e.g., Kannada, Hindi, Tamil, Telugu, English, etc.) and **where** I want heavy renders/media saved (`MEDIA_ROOT`, e.g., `D:\documentaries`).
> 2. Check and install **Node.js**, **FFmpeg**, and **Python `.venv`** if missing, then run `npm install`.
> 3. Copy `.env.example` to `.env`, set `MEDIA_ROOT`, and ask for my `SARVAM_API_KEY` (if using any of the 11 Indian languages) or configure Gemini/Kokoro/ElevenLabs TTS if using non-Indian languages.
> 4. Tell me what supporting assets or changes are needed for my chosen language(s) — specifically: which **font files** (e.g., Noto Sans Kannada / Devanagari / Tamil / Telugu) to download into `assets/fonts/doc-font.ttf`, which **TTS `--lang` code** to pass to `generate_kannada_voice.py`, and what **script filename** (`SCRIPT_<LANG>_8MIN.md`) to use.

## Quick Workflow
```bash
# 1. Scaffold a new documentary
python new_doc.py --slug 01-my-topic --lang Hindi

# 2. Generate voiceovers (example: Hindi)
python generate_kannada_voice.py --doc 01-my-topic --lang hi-IN --script SCRIPT_HINDI_8MIN.md

# 3. Render 1-minute HyperFrames scenes into MEDIA_ROOT/01-my-topic/renders/
# 4. Stitch into final 8-minute MP4
python stitch_video.py --doc 01-my-topic
```
