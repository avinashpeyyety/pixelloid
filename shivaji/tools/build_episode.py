#!/usr/bin/env python3
"""Reusable Shivaji sketchbook episode builder (replaces per-episode build_epNN.py copies).

Reads `stills/shotNN.png` + `audio/lineNN.mp3`, builds a web-optimized H.264 MP4
(`-tune stillimage -crf 24 -movflags +faststart`), extracts `media/poster.jpg`,
and generates synchronized `media/captions.vtt`.

Usage:
  python3 tools/build_episode.py 03 --dry-run
  python3 tools/build_episode.py episodes/02-escape-from-agra
"""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import make_captions

ROOT = Path(__file__).resolve().parents[1]


def build_plan(ep_dir: Path) -> dict:
    lines = make_captions.parse_script_lines(ep_dir / "script.md")
    shots = []
    for num, text in lines:
        still = ep_dir / "stills" / f"shot{num:02d}.png"
        if not still.is_file():
            still = ep_dir / "stills" / f"shot{num:02d}.jpg"
        aud = ep_dir / "audio" / f"line{num:02d}.mp3"
        dur = make_captions.probe_duration_sec(aud)
        shots.append({
            "num": num,
            "still": str(still),
            "still_exists": still.is_file(),
            "audio": str(aud),
            "audio_exists": aud.is_file(),
            "dur": round(dur, 2),
            "text": text,
        })
    ep_num = ep_dir.name.split("-")[0]
    slug = ep_dir.name.split("-", 1)[1] if "-" in ep_dir.name else ep_dir.name
    out_mp4 = ep_dir / "media" / f"ep{ep_num}-{slug}.mp4"
    return {"episode": ep_dir.name, "output_mp4": str(out_mp4), "shots": shots}


def render_episode(ep_dir: Path, *, crf: int = 24) -> Path:
    plan = build_plan(ep_dir)
    out_mp4 = Path(plan["output_mp4"])
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    missing = [s["num"] for s in plan["shots"] if not s["still_exists"] or not s["audio_exists"]]
    if missing:
        raise SystemExit(f"Cannot build {ep_dir.name}: missing stills/audio for shots {missing}")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        segs = []
        for s in plan["shots"]:
            seg = tmp / f"seg_{s['num']:02d}.mp4"
            dur = max(2.5, s["dur"] + 0.85)
            vf = "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,fps=24,format=yuv420p"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loop", "1", "-t", f"{dur:.2f}", "-i", s["still"],
                    "-i", s["audio"],
                    "-filter_complex", f"[0:v]{vf}[v];[1:a]apad=whole_dur={dur:.2f}[a]",
                    "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-tune", "stillimage", "-preset", "medium", "-crf", str(crf),
                    "-c:a", "aac", "-b:a", "128k", "-shortest", str(seg),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            segs.append(seg)
        concat = tmp / "concat.txt"
        concat.write_text("\n".join(f"file '{p}'" for p in segs) + "\n", encoding="utf-8")
        subprocess.run(
            [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
                "-c", "copy", "-movflags", "+faststart", str(out_mp4),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    # Refresh synchronized WebVTT captions
    vtt = make_captions.build_vtt(ep_dir)
    (out_mp4.parent / "captions.vtt").write_text(vtt, encoding="utf-8")
    return out_mp4


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build web-optimized Shivaji sketchbook MP4 + captions.vtt.")
    ap.add_argument("episode", help="Episode dir or number (e.g. 03)")
    ap.add_argument("--crf", type=int, default=24)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    ep_dir = make_captions.resolve_ep(args.episode)
    plan = build_plan(ep_dir)
    if args.dry_run:
        print(json.dumps(plan, indent=2))
        return 0
    out = render_episode(ep_dir, crf=args.crf)
    print(f"Built {out} ({out.stat().st_size / (1024*1024):.1f} MB) + captions.vtt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
