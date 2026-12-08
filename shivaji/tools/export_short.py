#!/usr/bin/env python3
"""Export a 9:16 vertical sketchbook Short (1080x1920, #F4EEDF paper frame) for any Shivaji episode.

Usage:
  python3 tools/export_short.py 03 --dry-run
  python3 tools/export_short.py 03 --out /tmp/ep03-short.mp4
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import make_captions

ROOT = Path(__file__).resolve().parents[1]


def build_short_plan(ep_dir: Path, out_path: Path) -> dict:
    mp4s = sorted((ep_dir / "media").glob("ep*.mp4")) if (ep_dir / "media").is_dir() else []
    src = mp4s[0] if mp4s else None
    vtt = ep_dir / "media" / "captions.vtt"
    return {
        "episode": ep_dir.name,
        "resolution": "1080x1920",
        "palette_bg": "#F4EEDF",
        "source_mp4": str(src) if src else "",
        "source_exists": bool(src and src.is_file()),
        "captions_vtt": str(vtt),
        "captions_exist": vtt.is_file(),
        "output": str(out_path),
    }


def render_short(ep_dir: Path, out_path: Path) -> Path:
    plan = build_short_plan(ep_dir, out_path)
    if not plan["source_exists"]:
        raise SystemExit(f"No source MP4 in {ep_dir}/media/")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    vf = "scale=1080:-2:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=#F4EEDF,format=yuv420p"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", plan["source_mp4"],
            "-vf", vf,
            "-c:v", "libx264", "-tune", "stillimage", "-preset", "medium", "-crf", "23",
            "-c:a", "copy", "-movflags", "+faststart", str(out_path),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return out_path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Export a 9:16 vertical sketchbook Short for a Shivaji episode.")
    ap.add_argument("episode", help="Episode dir or number (e.g. 03)")
    ap.add_argument("--out", default="")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    ep_dir = make_captions.resolve_ep(args.episode)
    out = Path(args.out) if args.out else (ep_dir / "media" / f"{ep_dir.name}-short.mp4")
    plan = build_short_plan(ep_dir, out)
    if args.dry_run:
        print(json.dumps(plan, indent=2))
        return 0
    render_short(ep_dir, out)
    print(f"Exported vertical sketchbook Short -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
