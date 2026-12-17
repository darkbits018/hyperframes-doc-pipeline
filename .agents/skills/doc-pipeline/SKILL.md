---
name: doc-pipeline
description: End-to-end 8-minute documentary production workflow using HyperFrames, Sarvam AI / Kokoro / Gemini TTS, and FFmpeg stitching.
---

# Documentary Production Pipeline

Follow this exact routine when the user asks to plan, script, voice, animate, or render a new documentary.

## 1. Storage Split
- **Code & Scripts:** Keep lightweight code, scripts, and HTML scenes inside this repository (`<slug>/`).
- **Heavy Media & Renders:** Read `MEDIA_ROOT` from `.env` (never store `.wav`, `.mp4`, or heavy B-roll in the code repo). All heavy assets live under `<MEDIA_ROOT>/<slug>/{images,voice,broll,renders,final}`.

## 2. Scaffold a New Documentary
Run:
```bash
python new_doc.py --slug <NN-topic-slug> --lang <Language>
```

## 3. Script & Visual Rules
- **Modular 1-minute scenes:** Always break an 8-minute documentary into **8 × 1-minute scenes** (`Scene 01`–`Scene 08`, ~130–145 words per scene).
- **Dual-language channels:** If making a second language version, create a separate `SCRIPT_<LANG>_8MIN.md` and reuse the same HyperFrames scene templates by swapping `data-var-text` and audio tracks.
- **AI Images:** Always specify `16:9 aspect ratio, no text, no watermarks` in image generation prompts so HyperFrames renders crisp typography on top.
- **Real Photos:** Use real archival/location photos for real people, places, and historical monuments.

## 4. Voiceover Generation
- **Indian languages** (`kn-IN`, `hi-IN`, `ta-IN`, `te-IN`, `ml-IN`, `mr-IN`, `bn-IN`, `gu-IN`, `pa-IN`, `od-IN`, `en-IN`):
  ```bash
  python generate_kannada_voice.py --doc <slug> --lang <code_id> --script <SCRIPT_FILE.md>
  ```
- **Non-Indian languages:** Use HyperFrames `Kokoro` TTS, `Gemini` TTS, or ElevenLabs.

## 5. HyperFrames Motion Graphics
- Start from the reusable templates in `templates/` (`hook-title.html`, `map-route.html`, `photo-callout.html`, `stat-timeline.html`).
- For non-Latin scripts (Kannada, Devanagari, Tamil, Telugu, etc.), place the matching `.ttf`/`.woff2` font in `assets/fonts/` and load it via `@font-face`.
- Render each 1-minute scene separately to `<MEDIA_ROOT>/<slug>/renders/scene-01.mp4`…`scene-08.mp4`.

## 6. Final Assembly
Run:
```bash
python stitch_video.py --doc <slug>
```
(Optionally pass `--bgm <path_to_music.mp3>` to mix background music under the narration.)
