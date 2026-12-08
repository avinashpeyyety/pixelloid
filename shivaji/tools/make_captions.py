#!/usr/bin/env python3
"""Generate synchronized WebVTT (.vtt) read-along captions from script.md + audio/lineNN.mp3 durations.

Never modifies audio or video files. Writes `episodes/<id>/media/captions.vtt` (or stdout with --dry-run).

Usage:
  python3 tools/make_captions.py 03
  python3 tools/make_captions.py episodes/01-sinhagad --dry-run
"""
from __future__ import annotations

import argparse
import re
import subprocess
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


def parse_script_lines(script_md: Path) -> list[tuple[int, str]]:
    text = script_md.read_text(encoding="utf-8")
    out: list[tuple[int, str]] = []
    for line in text.splitlines():
        m = re.match(r"^\s*(\d+)\.\s+(.+?)\s*$", line)
        if m:
            out.append((int(m.group(1)), m.group(2).strip()))
    return out


def probe_duration_sec(media: Path) -> float:
    if not media.is_file():
        return 0.0
    try:
        out = subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(media),
            ],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        return float(out)
    except Exception:  # noqa: BLE001
        return 0.0


def _vtt_ts(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def build_vtt(ep_dir: Path, *, lead_in: float = 0.6, gap_sec: float = 0.85) -> str:
    lines = parse_script_lines(ep_dir / "script.md")
    aud_dir = ep_dir / "audio"
    cues = ["WEBVTT", ""]
    # If final MP4 exists, scale total cue span cleanly to match MP4 duration
    mp4s = sorted((ep_dir / "media").glob("ep*.mp4")) if (ep_dir / "media").is_dir() else []
    mp4_dur = probe_duration_sec(mp4s[0]) if mp4s else 0.0

    durs = []
    for num, _txt in lines:
        mp3 = aud_dir / f"line{num:02d}.mp3"
        wav = aud_dir / f"line{num:02d}.wav"
        d = probe_duration_sec(mp3 if mp3.is_file() else wav)
        durs.append(d if d > 0 else 8.0)

    raw_total = lead_in + sum(durs) + gap_sec * max(0, len(durs) - 1)
    # Adjust inter-line gap proportionally if the rendered MP4 has a title card / tail
    if mp4_dur > raw_total + 1.0 and len(durs) > 1:
        extra = min(3.5, (mp4_dur - raw_total) / len(durs))
        gap_sec += extra

    cur = lead_in
    for (num, txt), d in zip(lines, durs):
        start = cur
        end = cur + max(1.5, d)
        cues.append(f"{num}")
        cues.append(f"{_vtt_ts(start)} --> {_vtt_ts(end)}")
        cues.append(txt)
        cues.append("")
        cur = end + gap_sec
    return "\n".join(cues)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Generate WebVTT captions for a Shivaji episode.")
    ap.add_argument("episode", help="Episode dir or number (e.g. 03 or episodes/03-sindhudurg)")
    ap.add_argument("--dry-run", action="store_true", help="Print preview without writing file")
    args = ap.parse_args(argv)

    ep_dir = resolve_ep(args.episode)
    vtt = build_vtt(ep_dir)
    out = ep_dir / "media" / "captions.vtt"
    if args.dry_run:
        print("\n".join(vtt.splitlines()[:20]))
        return 0
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(vtt, encoding="utf-8")
    print(f"Wrote {out} ({len(vtt)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
