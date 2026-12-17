# Documentary Maker Pipeline (HyperFrames + Sarvam AI)

Reusable 8-minute (8 × 1-minute scene) documentary workflow for YouTube.

## Setup on a New PC (Give this prompt to Antigravity)
> Clone this repo and set up the documentary-maker pipeline from scratch:
> 1. Ask me **which language(s)** I want to make documentaries in (e.g., Kannada, Hindi, Tamil, Telugu, English, etc.) and **where** I want heavy renders/media saved (`MEDIA_ROOT`, e.g., `D:\documentaries`).
> 2. Check and install **Node.js**, **FFmpeg**, and **Python `.venv`** if missing, then run `npm init -y && npm install hyperframes @ffmpeg-installer/ffmpeg`.
> 3. Copy `.env.example` to `.env`, set `MEDIA_ROOT`, and ask for my `SARVAM_API_KEY` (if using any of the 11 Indian languages) or configure Gemini/Kokoro/ElevenLabs TTS if using non-Indian languages.
> 4. Tell me what supporting assets or changes are needed for my chosen language(s) — specifically: which **font files** (e.g., Noto Sans Kannada / Devanagari / Tamil / Telugu) to download into `assets/fonts/`, which **TTS `--lang` code** to pass to `generate_kannada_voice.py`, and what **script filename** (`SCRIPT_<LANG>_8MIN.md`) to use.

## Running Voice Generation (Any Supported Language)
- Sarvam AI supports `kn-IN`, `hi-IN`, `ta-IN`, `te-IN`, `ml-IN`, `mr-IN`, `bn-IN`, `gu-IN`, `pa-IN`, `od-IN`, and `en-IN`.
- Example:
  ```bash
  python generate_kannada_voice.py --doc 01-rani-chennabhairadevi-pepper-queen --lang hi-IN --script SCRIPT_HINDI_8MIN.md
  ```
- For HyperFrames visuals, place the matching `.ttf`/`.woff2` font for your language inside `assets/fonts/` and load it via `@font-face`.
