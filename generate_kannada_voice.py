"""Reusable Sarvam AI Kannada TTS generator for all documentary scripts.

Usage (after activating .venv):
    python generate_kannada_voice.py --doc 01-rani-chennabhairadevi-pepper-queen
    python generate_kannada_voice.py --doc 01-rani-chennabhairadevi-pepper-queen --scene 1 --overwrite
    python generate_kannada_voice.py --doc 02-kagal-fort-aghanashini-watchtower --speaker priya
"""

import argparse
import base64
import io
import json
import os
import re
import urllib.error
import urllib.request
import wave
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
SARVAM_TTS_URL = "https://api.sarvam.ai/text-to-speech"
MAX_CHARS_PER_CALL = 2400


def load_env_config() -> dict[str, str]:
    """Load key=value pairs from local .env file and environment."""
    config: dict[str, str] = {}
    env_path = ROOT_DIR / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            config[k.strip()] = v.strip().strip('"').strip("'")
    for key in ("SARVAM_API_KEY", "MEDIA_ROOT"):
        if os.environ.get(key):
            config[key] = os.environ[key].strip()
    return config


def load_api_key(config: dict[str, str]) -> str:
    """Return SARVAM_API_KEY or raise a clear setup error."""
    key = config.get("SARVAM_API_KEY", "").strip()
    if key:
        return key
    raise RuntimeError(
        "SARVAM_API_KEY not found. Add SARVAM_API_KEY=your_key to "
        f"{ROOT_DIR / '.env'} or set it as an environment variable."
    )


def parse_scenes(script_path: Path) -> dict[int, str]:
    """Extract Scene 01..08 narration text from SCRIPT_KANNADA_8MIN.md."""
    content = script_path.read_text(encoding="utf-8")
    pattern = re.compile(r"^##\s+Scene\s+(\d+).*?\n(.*?)(?=^##\s+Scene\s+\d+|\Z)", re.MULTILINE | re.DOTALL)
    scenes: dict[int, str] = {}

    for match in pattern.finditer(content):
        scene_num = int(match.group(1))
        raw_text = match.group(2).strip()
        # Remove markdown formatting like **bold** and horizontal rules ---
        clean_lines = [
            line for line in raw_text.splitlines()
            if not line.strip().startswith("---")
        ]
        clean_text = "\n".join(clean_lines)
        clean_text = clean_text.replace("**", "").strip()
        scenes[scene_num] = clean_text

    if not scenes:
        raise ValueError(f"No scenes found in {script_path}")
    return scenes


def chunk_text(text: str, limit: int = MAX_CHARS_PER_CALL) -> list[str]:
    """Split text into chunks under the API character limit along paragraph boundaries."""
    if len(text) <= limit:
        return [text]

    chunks: list[str] = []
    current = ""
    for para in text.split("\n\n"):
        candidate = f"{current}\n\n{para}".strip() if current else para
        if len(candidate) <= limit:
            current = candidate
        else:
            if current:
                chunks.append(current)
            current = para
    if current:
        chunks.append(current)
    return chunks


def call_sarvam_tts(text: str, api_key: str, lang: str, model: str, speaker: str, pace: float) -> bytes:
    """Call Sarvam AI REST TTS endpoint and return decoded WAV bytes."""
    payload = json.dumps({
        "text": text,
        "language_code": lang,
        "model": model,
        "speaker": speaker,
        "pace": pace,
        "speech_sample_rate": 22050,
    }).encode("utf-8")

    req = urllib.request.Request(
        SARVAM_TTS_URL,
        data=payload,
        headers={
            "api-subscription-key": api_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Sarvam API error {exc.code}: {body}") from exc

    return base64.b64decode(data["audios"][0])


def concat_wav_bytes(wav_parts: list[bytes]) -> bytes:
    """Concatenate one or more WAV byte buffers into a single WAV file."""
    if len(wav_parts) == 1:
        return wav_parts[0]

    out_buf = io.BytesIO()
    with wave.open(out_buf, "wb") as out_wav:
        for idx, part in enumerate(wav_parts):
            with wave.open(io.BytesIO(part), "rb") as in_wav:
                if idx == 0:
                    out_wav.setparams(in_wav.getparams())
                out_wav.writeframes(in_wav.readframes(in_wav.getnframes()))
    return out_buf.getvalue()


def generate_for_doc(
    doc_slug: str,
    api_key: str,
    media_root: Path,
    script_name: str,
    lang: str,
    model: str,
    speaker: str,
    pace: float,
    only_scene: int | None,
    overwrite: bool,
) -> None:
    """Generate TTS WAV files for a documentary folder."""
    script_path = ROOT_DIR / doc_slug / script_name
    if not script_path.exists():
        raise FileNotFoundError(f"Script not found: {script_path}")

    out_dir = media_root / doc_slug / "voice"
    out_dir.mkdir(parents=True, exist_ok=True)

    scenes = parse_scenes(script_path)
    target_nums = [only_scene] if only_scene else sorted(scenes.keys())

    for num in target_nums:
        if num not in scenes:
            print(f"[SKIP] Scene {num:02d} not found in {script_path.name}")
            continue

        out_file = out_dir / f"scene-{num:02d}.wav"
        if out_file.exists() and not overwrite:
            print(f"[SKIP] {out_file} already exists (use --overwrite to regenerate)")
            continue

        chunks = chunk_text(scenes[num])
        print(f"[TTS] {doc_slug} | Scene {num:02d} ({lang}, {len(scenes[num])} chars, {len(chunks)} chunk)...")
        wav_parts = [call_sarvam_tts(c, api_key, lang, model, speaker, pace) for c in chunks]
        out_file.write_bytes(concat_wav_bytes(wav_parts))
        print(f"[OK]  Saved -> {out_file}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate TTS audio via Sarvam AI.")
    parser.add_argument("--doc", required=True, help="Documentary folder name (e.g. 01-rani-chennabhairadevi-pepper-queen)")
    parser.add_argument("--script", default="SCRIPT_KANNADA_8MIN.md", help="Script filename inside the doc folder (default: SCRIPT_KANNADA_8MIN.md)")
    parser.add_argument("--lang", default="kn-IN", help="Sarvam language code, e.g. kn-IN, hi-IN, ta-IN, te-IN, en-IN (default: kn-IN)")
    parser.add_argument("--scene", type=int, default=None, help="Generate only a specific scene number (e.g. 1)")
    parser.add_argument("--model", default="bulbul:v3", help="Sarvam TTS model (default: bulbul:v3)")
    parser.add_argument("--speaker", default="shubh", help="Sarvam speaker voice (default: shubh)")
    parser.add_argument("--pace", type=float, default=1.0, help="Speech pace (default: 1.0)")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing .wav files")
    args = parser.parse_args()

    config = load_env_config()
    api_key = load_api_key(config)
    media_root = Path(config.get("MEDIA_ROOT") or r"X:\documentaries")

    generate_for_doc(
        doc_slug=args.doc,
        api_key=api_key,
        media_root=media_root,
        script_name=args.script,
        lang=args.lang,
        model=args.model,
        speaker=args.speaker,
        pace=args.pace,
        only_scene=args.scene,
        overwrite=args.overwrite,
    )


if __name__ == "__main__":
    main()
