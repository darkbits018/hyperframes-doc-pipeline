"""Scaffold a new 8-minute documentary project (code + MEDIA_ROOT folders).

Usage:
    python new_doc.py --slug 05-my-topic --lang Kannada
"""

import argparse
import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent


def load_media_root() -> Path:
    """Read MEDIA_ROOT from environment or local .env (defaults to X:\\documentaries)."""
    if os.environ.get("MEDIA_ROOT"):
        return Path(os.environ["MEDIA_ROOT"].strip())

    env_path = ROOT_DIR / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == "MEDIA_ROOT" and v.strip():
                return Path(v.strip().strip('"').strip("'"))

    return Path(r"X:\documentaries")


def scaffold_doc(slug: str, lang: str) -> None:
    """Create local code folder, starter markdown docs, and MEDIA_ROOT subfolders."""
    doc_dir = ROOT_DIR / slug
    scenes_dir = doc_dir / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    media_root = load_media_root()
    media_dir = media_root / slug
    for sub in ("images", "voice", "broll", "renders", "final"):
        (media_dir / sub).mkdir(parents=True, exist_ok=True)

    plan_path = doc_dir / "DIRECTION_AND_PLAN.md"
    if not plan_path.exists():
        plan_path.write_text(
            f"# Documentary: {slug}\n\n"
            f"- **Primary Language:** {lang}\n"
            f"- **Code Folder:** `{doc_dir}`\n"
            f"- **Media Folder:** `{media_dir}`\n\n"
            "## 8-Minute Scene Plan (8 × 1-Minute Scenes)\n\n"
            "| Scene | Time | Title | Template / Visuals | Audio Mood |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| Scene 01 | 0:00–1:00 | Hook | `hook-title.html` | Tense drone |\n"
            "| Scene 02 | 1:00–2:00 | Context & Map | `map-route.html` | Investigative |\n"
            "| Scene 03 | 2:00–3:00 | Evidence 1 | `photo-callout.html` | Documentary |\n"
            "| Scene 04 | 3:00–4:00 | Data / Scale | `stat-timeline.html` | Steady pulse |\n"
            "| Scene 05 | 4:00–5:00 | Turning Point | `photo-callout.html` | Dramatic |\n"
            "| Scene 06 | 5:00–6:00 | Deep Dive | `map-route.html` | Rhythmic |\n"
            "| Scene 07 | 6:00–7:00 | Aftermath | `photo-callout.html` | Reflective |\n"
            "| Scene 08 | 7:00–8:00 | Legacy & Outro | `hook-title.html` | Uplifting |\n",
            encoding="utf-8",
        )

    lang_tag = lang.upper().replace(" ", "_")
    script_path = doc_dir / f"SCRIPT_{lang_tag}_8MIN.md"
    if not script_path.exists():
        sections = "\n".join(
            f"## Scene {i:02d} ({i-1}:00 – {i}:00)\nWrite 130–145 words of natural spoken {lang} here.\n"
            for i in range(1, 9)
        )
        script_path.write_text(
            f"# Complete 8-Minute {lang} Script — {slug}\n\n{sections}",
            encoding="utf-8",
        )

    img_path = doc_dir / "IMAGES_AND_PROMPTS.md"
    if not img_path.exists():
        img_path.write_text(
            f"# Images & AI Prompts — {slug}\n"
            f"Save all images inside `{media_dir / 'images'}`.\n\n"
            "## Real Photos\n1. `real-01-subject.jpg` — ...\n\n"
            "## AI Images (16:9, NO TEXT)\n"
            "1. `ai-01-scene.png` — *Prompt: Cinematic documentary style, 16:9 aspect ratio, no text, no watermarks.*\n",
            encoding="utf-8",
        )

    print(f"[OK] Code folder:  {doc_dir}")
    print(f"[OK] Media folder: {media_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold a new documentary folder.")
    parser.add_argument("--slug", required=True, help="Folder slug (e.g. 05-hampi-water-engineering)")
    parser.add_argument("--lang", default="Kannada", help="Primary language name (default: Kannada)")
    args = parser.parse_args()
    scaffold_doc(args.slug, args.lang)


if __name__ == "__main__":
    main()
