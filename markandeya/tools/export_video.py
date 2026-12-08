#!/usr/bin/env python3
"""Export any shipped Mahābhārata episode directly to 16:9 YouTube MP4 or 9:16 Vertical Shorts MP4.

Uses existing Orion narration (audio/*.mp3) + stills/plate-*.jpg + script.js subtitles via ffmpeg.
Never modifies episode source files.

Usage:
  python3 tools/export_video.py 24 --format landscape --dry-run
  python3 tools/export_video.py 24 --format shorts --out /tmp/ep24-short.mp4
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def resolve_ep(arg: str) -> Path:
    p = Path(arg)
    if p.is_dir():
        return p
    if (ROOT / arg).is_dir():
        return ROOT / arg
    matches = sorted((ROOT / "episodes").glob(f"{arg.zfill(2)}-*"))
    if matches:
        return matches[0]
    raise SystemExit(f"Episode not found: {arg}")


def parse_episode_for_export(ep_dir: Path) -> dict:
    js = (ep_dir / "script.js").read_text(encoding="utf-8")
    title = (re.search(r'\btitle\s*:\s*"([^"]*)"', js) or [None, ep_dir.name])[1]
    total = float((re.search(r"\btotalSec\s*:\s*(\d+(?:\.\d+)?)", js) or [None, "108"])[1])

    plates_map: dict[str, str] = {}
    pm = re.search(r"\bplates\s*:\s*\{([\s\S]*?)\}", js)
    if pm:
        for k, v in re.findall(r'([A-Za-z0-9_]+)\s*:\s*"([^"]+)"', pm.group(1)):
            plates_map[k] = v

    beats_m = re.search(r"\bbeats\s*:\s*\[([\s\S]*?)\]\s*,?\s*\}\s*;", js)
    beats = []
    if beats_m:
        for m in re.finditer(r"\{([^{}]*)\}", beats_m.group(1)):
            blk = m.group(1)
            tm = re.search(r"\bt\s*:\s*(\d+(?:\.\d+)?)", blk)
            if not tm:
                continue
            pl = re.search(r'\bplate\s*:\s*"([^"]*)"', blk)
            au = re.search(r'\baudio\s*:\s*"([^"]*)"', blk)
            tx = re.search(r'\btext\s*:\s*"((?:[^"\\]|\\.)*)"', blk)
            beats.append({
                "t": float(tm.group(1)),
                "plate": pl.group(1) if pl else "",
                "plate_file": plates_map.get(pl.group(1), "") if pl else "",
                "audio": au.group(1) if au else "",
                "text": (tx.group(1).replace('\\"', '"') if tx else ""),
            })
    for i, b in enumerate(beats):
        nxt = beats[i + 1]["t"] if i + 1 < len(beats) else total
        b["dur"] = max(2.0, nxt - b["t"])
    return {"episode": ep_dir.name, "title": title, "total_sec": total, "beats": beats}


def _srt_ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt(beats: list[dict]) -> str:
    lines = []
    idx = 1
    for b in beats:
        if not b["text"].strip():
            continue
        lines.append(f"{idx}\n{_srt_ts(b['t'])} --> {_srt_ts(b['t'] + max(1.0, b['dur'] - 0.3))}\n{b['text'].strip()}\n")
        idx += 1
    return "\n".join(lines)


def build_export_plan(ep_dir: Path, fmt: str, out_path: Path) -> dict:
    ep = parse_episode_for_export(ep_dir)
    w, h = (1080, 1920) if fmt == "shorts" else (1920, 1080)
    clips = []
    for b in ep["beats"]:
        still = ep_dir / "stills" / b["plate_file"]
        aud = (ep_dir / "audio" / b["audio"]) if b["audio"] else None
        clips.append({
            "still": str(still),
            "still_exists": still.is_file(),
            "audio": str(aud) if aud else "",
            "audio_exists": bool(aud and aud.is_file()),
            "t": b["t"],
            "dur": b["dur"],
        })
    return {
        "episode": ep["episode"],
        "title": ep["title"],
        "format": fmt,
        "resolution": f"{w}x{h}",
        "total_sec": ep["total_sec"],
        "output": str(out_path),
        "clips": clips,
    }


def render_video(ep_dir: Path, fmt: str, out_path: Path) -> Path:
    ep = parse_episode_for_export(ep_dir)
    w, h = (1080, 1920) if fmt == "shorts" else (1920, 1080)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        seg_files = []
        for i, b in enumerate(ep["beats"]):
            still = ep_dir / "stills" / b["plate_file"]
            if not still.is_file():
                continue
            seg = tmp / f"seg_{i:02d}.mp4"
            dur = b["dur"]
            if fmt == "shorts":
                # Ambient blurred vertical background + crisp 3:2 hero plate centered
                vf = (
                    f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=24:6,eq=brightness=-0.18[bg];"
                    f"[0:v]scale={w}:-2:force_original_aspect_ratio=decrease[fg];"
                    f"[bg][fg]overlay=(W-w)/2:(H-h)/2,fps=24,format=yuv420p"
                )
            else:
                vf = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps=24,format=yuv420p"

            aud = (ep_dir / "audio" / b["audio"]) if b["audio"] else None
            cmd = ["ffmpeg", "-y", "-loop", "1", "-t", f"{dur:.2f}", "-i", str(still)]
            if aud and aud.is_file():
                cmd += ["-i", str(aud), "-filter_complex", f"{vf}[v];[1:a]apad=whole_dur={dur:.2f}[a]", "-map", "[v]", "-map", "[a]"]
            else:
                cmd += ["-f", "lavfi", "-t", f"{dur:.2f}", "-i", "anullsrc=r=24000:cl=mono", "-filter_complex", f"{vf}[v]", "-map", "[v]", "-map", "1:a"]
            cmd += ["-c:v", "libx264", "-preset", "fast", "-crf", "20", "-c:a", "aac", "-b:a", "128k", "-shortest", str(seg)]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            seg_files.append(seg)

        concat_txt = tmp / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{s}'" for s in seg_files) + "\n", encoding="utf-8")
        srt_path = tmp / "subs.srt"
        srt_path.write_text(build_srt(ep["beats"]), encoding="utf-8")
        esc_srt = str(srt_path).replace(":", "\\:")
        style = "FontName=Georgia,FontSize=20,PrimaryColour=&H00F4E8C1,OutlineColour=&H8007050C,BorderStyle=1,Outline=2,MarginV=48"
        subprocess.run(
            [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                "-vf", f"subtitles='{esc_srt}':force_style='{style}'",
                "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-c:a", "copy", str(out_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    return out_path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Export a Mahābhārata episode to 16:9 YouTube or 9:16 Shorts MP4.")
    ap.add_argument("episode", help="Episode dir or number (e.g. 24 or episodes/24-rajadharma)")
    ap.add_argument("--format", choices=["landscape", "shorts"], default="landscape")
    ap.add_argument("--out", default="", help="Output .mp4 path (default: episodes/<id>/renders/<id>-<format>.mp4)")
    ap.add_argument("--dry-run", action="store_true", help="Print export plan JSON without invoking ffmpeg")
    args = ap.parse_args(argv)

    ep_dir = resolve_ep(args.episode)
    out = Path(args.out) if args.out else (ep_dir / "renders" / f"{ep_dir.name}-{args.format}.mp4")
    plan = build_export_plan(ep_dir, args.format, out)
    if args.dry_run:
        print(json.dumps(plan, indent=2))
        return 0
    render_video(ep_dir, args.format, out)
    print(f"Exported {args.format} video -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
