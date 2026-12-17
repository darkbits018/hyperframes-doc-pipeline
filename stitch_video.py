"""Stitch rendered 1-minute scene MP4s into a final 8-minute documentary.

Usage:
    python stitch_video.py --doc 01-rani-chennabhairadevi-pepper-queen
    python stitch_video.py --doc 01-rani-chennabhairadevi-pepper-queen --bgm X:\\documentaries\\bgm.mp3
"""

import argparse
import os
import shutil
import subprocess
import tempfile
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


def find_ffmpeg() -> str:
    """Locate ffmpeg on PATH or in local/parent node_modules."""
    on_path = shutil.which("ffmpeg")
    if on_path:
        return on_path

    candidates = [
        ROOT_DIR / "node_modules" / "@ffmpeg-installer" / "win32-x64" / "ffmpeg.exe",
        ROOT_DIR.parent / "node_modules" / "@ffmpeg-installer" / "win32-x64" / "ffmpeg.exe",
    ]
    for cand in candidates:
        if cand.exists():
            return str(cand)

    raise FileNotFoundError("ffmpeg not found on PATH or in @ffmpeg-installer/win32-x64.")


def stitch(doc_slug: str, bgm_path: Path | None, out_name: str | None) -> None:
    """Concatenate scene-*.mp4 clips and optionally mix background music."""
    media_root = load_media_root()
    renders_dir = media_root / doc_slug / "renders"
    final_dir = media_root / doc_slug / "final"
    final_dir.mkdir(parents=True, exist_ok=True)

    clips = sorted(renders_dir.glob("scene-*.mp4"))
    if not clips:
        raise FileNotFoundError(f"No scene-*.mp4 files found in {renders_dir}")

    ffmpeg = find_ffmpeg()
    final_file = final_dir / (out_name or f"{doc_slug}.mp4")

    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tmp:
        for clip in clips:
            safe_path = str(clip).replace("'", "'\\''")
            tmp.write(f"file '{safe_path}'\n")
        concat_list = Path(tmp.name)

    try:
        if bgm_path:
            if not bgm_path.exists():
                raise FileNotFoundError(f"BGM file not found: {bgm_path}")
            cmd = [
                ffmpeg, "-y",
                "-f", "concat", "-safe", "0", "-i", str(concat_list),
                "-stream_loop", "-1", "-i", str(bgm_path),
                "-filter_complex", "[1:a]volume=0.12[bgm];[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]",
                "-map", "0:v", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                str(final_file),
            ]
        else:
            cmd = [
                ffmpeg, "-y",
                "-f", "concat", "-safe", "0", "-i", str(concat_list),
                "-c", "copy",
                str(final_file),
            ]

        print(f"[FFMPEG] Stitching {len(clips)} scenes -> {final_file}")
        subprocess.run(cmd, check=True)
        print(f"[OK] Final documentary ready: {final_file}")
    finally:
        concat_list.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Stitch rendered 1-minute documentary scenes.")
    parser.add_argument("--doc", required=True, help="Documentary folder slug")
    parser.add_argument("--bgm", default=None, help="Optional background music file path")
    parser.add_argument("--out", default=None, help="Optional output filename (default: <doc>.mp4)")
    args = parser.parse_args()

    stitch(
        doc_slug=args.doc,
        bgm_path=Path(args.bgm) if args.bgm else None,
        out_name=args.out,
    )


if __name__ == "__main__":
    main()
