#!/usr/bin/env python3
"""Unified Shivaji episode gate & health checker (zero-gore, Orion lock, stills, audio, captions).

Usage:
  python3 tools/run_episode.py 03 --dry-run
  python3 tools/run_episode.py 02 --json
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_GORE_RE = re.compile(r"\b(blood|bleeding|gore|behead\w*|severed head|corpse|slaughter)\b", re.I)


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


def check_episode(ep_dir: Path) -> dict:
    script_p = ep_dir / "script.md"
    gates = []

    # 1. Script + kid-friendly zero-gore check
    if not script_p.is_file():
        gates.append({"gate": "script", "status": "FAIL", "detail": "Missing script.md"})
        line_count = 0
    else:
        txt = script_p.read_text(encoding="utf-8")
        lines = [m.group(2) for m in re.finditer(r"^\s*(\d+)\.\s+(.+)$", txt, re.M)]
        line_count = len(lines)
        cleaned = re.sub(r"\b(?:no|never|without|zero)\s+[^.;,\n]+", "", txt, flags=re.I)
        gore = FORBIDDEN_GORE_RE.search(cleaned)
        if gore:
            gates.append({"gate": "script", "status": "FAIL", "detail": f"Disallowed gore token '{gore.group(0)}' in script.md"})
        else:
            gates.append({"gate": "script", "status": "PASS", "detail": f"{line_count} narration lines, zero-gore clean"})

    # 2. Audio check (Orion MP3s present)
    aud_dir = ep_dir / "audio"
    mp3s = sorted(aud_dir.glob("line*.mp3")) if aud_dir.is_dir() else []
    if len(mp3s) >= max(1, line_count):
        gates.append({"gate": "audio", "status": "PASS", "detail": f"{len(mp3s)} audio clips present (locked — reuse)"})
    else:
        gates.append({"gate": "audio", "status": "PENDING", "detail": f"{len(mp3s)}/{line_count} audio clips"})

    # 3. Stills check
    stills_dir = ep_dir / "stills"
    stills = sorted(stills_dir.glob("shot*.png")) + sorted(stills_dir.glob("shot*.jpg")) if stills_dir.is_dir() else []
    if len(stills) >= max(1, line_count):
        gates.append({"gate": "stills", "status": "PASS", "detail": f"{len(stills)} keyframes present"})
    else:
        gates.append({"gate": "stills", "status": "PENDING", "detail": f"{len(stills)}/{line_count} keyframes (awaiting SuperGrok)"})

    # 4. Contact sheet + MP4 + WebVTT captions
    has_cs = (ep_dir / "contact_sheet.jpg").is_file()
    mp4s = sorted((ep_dir / "media").glob("ep*.mp4")) if (ep_dir / "media").is_dir() else []
    has_vtt = (ep_dir / "media" / "captions.vtt").is_file()
    gates.append({"gate": "contact_sheet", "status": "PASS" if has_cs else "PENDING", "detail": "contact_sheet.jpg present" if has_cs else "not built yet"})
    gates.append({"gate": "video", "status": "PASS" if mp4s else "PENDING", "detail": mp4s[0].name if mp4s else "not rendered yet"})
    gates.append({"gate": "captions", "status": "PASS" if has_vtt else "PENDING", "detail": "media/captions.vtt present" if has_vtt else "run make_captions.py"})

    overall = "FAIL" if any(g["status"] == "FAIL" for g in gates) else ("READY" if all(g["status"] == "PASS" for g in gates) else "IN_PROGRESS")
    return {"episode": ep_dir.name, "overall": overall, "gates": gates}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Check all pipeline gates for a Shivaji episode.")
    ap.add_argument("episode", help="Episode dir or number (e.g. 03 or episodes/03-sindhudurg)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    res = check_episode(resolve_ep(args.episode))
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"=== Shivaji Pipeline: {res['episode']} ({res['overall']}) ===")
        for g in res["gates"]:
            print(f"  [{g['status']:<11}] {g['gate']:<14} — {g['detail']}")
    return 1 if res["overall"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
