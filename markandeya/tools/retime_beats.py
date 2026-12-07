#!/usr/bin/env python3
"""Measure exact Orion MP3 clip durations and compute natural beat timings for an episode.

Never re-synthesizes or modifies audio files. Safe by default (--dry-run); pass --apply
to rewrite beat `t:` timestamps and `totalSec:` in `episodes/<id>/script.js`.

Usage:
  python3 tools/retime_beats.py episodes/24-rajadharma --dry-run
  python3 tools/retime_beats.py episodes/25-foo --pad 1.5 --min-beat 8 --apply
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def probe_duration_sec(mp3: Path) -> float:
    """Return duration in seconds via ffprobe (returns 0.0 if missing/unreadable)."""
    if not mp3.is_file():
        return 0.0
    try:
        out = subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(mp3),
            ],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        return float(out)
    except Exception:  # noqa: BLE001
        return 0.0


def parse_beats(script_js: str) -> list[dict]:
    """Extract beat objects (t, plate, audio) from script.js in order."""
    beats_m = re.search(r"\bbeats\s*:\s*\[([\s\S]*?)\]\s*,?\s*\}\s*;", script_js)
    if not beats_m:
        return []
    body = beats_m.group(1)
    out = []
    for m in re.finditer(r"\{([^{}]*)\}", body):
        blk = m.group(1)
        tm = re.search(r"\bt\s*:\s*(\d+(?:\.\d+)?)", blk)
        if not tm:
            continue
        am = re.search(r'\baudio\s*:\s*"([^"]*)"', blk)
        pm = re.search(r'\bplate\s*:\s*"([^"]*)"', blk)
        out.append({
            "t": float(tm.group(1)),
            "plate": pm.group(1) if pm else "",
            "audio": am.group(1) if am else "",
            "span": (beats_m.start(1) + m.start(), beats_m.start(1) + m.end()),
        })
    return out


def compute_schedule(
    ep_dir: Path,
    *,
    pad_sec: float = 1.5,
    min_beat_sec: float = 8.0,
    tail_sec: float = 4.0,
) -> dict:
    script_path = ep_dir / "script.js"
    js = script_path.read_text(encoding="utf-8")
    beats = parse_beats(js)
    total_m = re.search(r"\btotalSec\s*:\s*(\d+(?:\.\d+)?)", js)
    cur_total = float(total_m.group(1)) if total_m else 0.0

    rows = []
    overruns = []
    cur_t = 0.0
    for i, b in enumerate(beats):
        mp3 = ep_dir / "audio" / b["audio"] if b["audio"] else None
        dur = probe_duration_sec(mp3) if mp3 else 0.0
        cur_win = (beats[i + 1]["t"] - b["t"]) if i + 1 < len(beats) else max(0.0, cur_total - b["t"])
        overrun = bool(dur > 0 and dur > cur_win - 0.8)
        if overrun:
            overruns.append({"beat": i, "audio": b["audio"], "clip_sec": round(dur, 2), "window_sec": round(cur_win, 2)})
        rows.append({
            "beat": i,
            "plate": b["plate"],
            "audio": b["audio"],
            "clip_sec": round(dur, 2),
            "cur_t": b["t"],
            "cur_window": round(cur_win, 2),
            "new_t": round(cur_t, 1),
            "overrun": overrun,
        })
        if b["audio"]:
            step = max(min_beat_sec, math.ceil((dur + pad_sec) * 2) / 2)
        else:
            step = tail_sec
        cur_t += step

    new_total = math.ceil(cur_t)
    return {
        "episode": ep_dir.name,
        "cur_total_sec": cur_total,
        "new_total_sec": new_total,
        "overruns": overruns,
        "beats": rows,
    }


def apply_schedule(ep_dir: Path, sched: dict) -> None:
    script_path = ep_dir / "script.js"
    js = script_path.read_text(encoding="utf-8")
    beats = parse_beats(js)
    if len(beats) != len(sched["beats"]):
        raise RuntimeError("Beat count mismatch while applying schedule")
    # Replace from back to front so offsets remain valid
    for b, row in reversed(list(zip(beats, sched["beats"]))):
        s, e = b["span"]
        blk = js[s:e]
        t_val = int(row["new_t"]) if float(row["new_t"]).is_integer() else row["new_t"]
        blk2 = re.sub(r"(\bt\s*:\s*)\d+(?:\.\d+)?", rf"\g<1>{t_val}", blk, count=1)
        js = js[:s] + blk2 + js[e:]
    js = re.sub(r"(\btotalSec\s*:\s*)\d+(?:\.\d+)?", rf"\g<1>{sched['new_total_sec']}", js, count=1)
    script_path.write_text(js, encoding="utf-8")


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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Analyze & retime episode beats from actual Orion MP3 durations.")
    ap.add_argument("episode", help="Episode dir or number (e.g. episodes/24-rajadharma or 24)")
    ap.add_argument("--pad", type=float, default=1.5, help="Breathing room after each clip in seconds (default 1.5)")
    ap.add_argument("--min-beat", type=float, default=8.0, help="Minimum spoken beat duration in seconds (default 8.0)")
    ap.add_argument("--apply", action="store_true", help="Write new beat timestamps + totalSec into script.js")
    ap.add_argument("--dry-run", action="store_true", help="Report only (default)")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args(argv)

    ep_dir = resolve_ep(args.episode)
    sched = compute_schedule(ep_dir, pad_sec=args.pad, min_beat_sec=args.min_beat)
    if args.apply and not args.dry_run:
        apply_schedule(ep_dir, sched)

    if args.json:
        print(json.dumps(sched, indent=2))
    else:
        print(f"Episode: {sched['episode']} | totalSec: {sched['cur_total_sec']}s -> {sched['new_total_sec']}s | overruns: {len(sched['overruns'])}")
        for r in sched["beats"]:
            flag = " !!OVERRUN" if r["overrun"] else ""
            print(f"  beat {r['beat']:02d} ({r['plate']:<10}): cur t={r['cur_t']:>5.1f}s (win {r['cur_window']:>4.1f}s) | clip={r['clip_sec']:>5.2f}s | suggested t={r['new_t']:>5.1f}s{flag}")
        if args.apply and not args.dry_run:
            print("Applied new beat timings to script.js.")
    return 1 if sched["overruns"] and not args.apply else 0


if __name__ == "__main__":
    raise SystemExit(main())
