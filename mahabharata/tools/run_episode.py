#!/usr/bin/env python3
"""Unified idempotent Mahābhārata episode pipeline runner.

Orchestrates all gates in WORKFLOW.md order, persists resumable state to
episodes/<id>/logic-reviews/pipeline-state.json, and strictly enforces the
Orion-only narrator lock (never re-synthesizing orion_locked_episodes).

Usage:
  /usr/bin/python3 tools/run_episode.py 24 --dry-run
  /usr/bin/python3 tools/run_episode.py episodes/25-foo --from stills
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
GATES_ORDER = ["dialogue", "logic", "stills", "voice", "retime", "install"]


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


def locked_orion_ids() -> set[str]:
    p = ROOT / "config" / "narrator.json"
    if not p.is_file():
        return set()
    data = json.loads(p.read_text(encoding="utf-8"))
    return {str(x).zfill(2) for x in data.get("orion_locked_episodes", [])}


def build_gate_commands(ep_dir: Path, *, dry_run: bool = False) -> list[tuple[str, list[str] | None, str]]:
    py = sys.executable
    ep_rel = str(ep_dir.relative_to(ROOT)) if ROOT in ep_dir.parents else str(ep_dir)
    ep_num = ep_dir.name.split("-")[0].zfill(2)
    is_locked = ep_num in locked_orion_ids()

    cmds: list[tuple[str, list[str] | None, str]] = [
        ("dialogue", [py, str(TOOLS / "dialogue_review.py"), ep_rel, "--report"], "GATE D-dialogue"),
        ("logic", [py, str(TOOLS / "logic_review.py"), f"{ep_rel}/plate-bible.json", "--report"], "GATE A/B plate-bible"),
        ("stills", [py, str(TOOLS / "stills_review.py"), ep_rel, "--require"], "GATE C stills dimensions & locks"),
    ]
    if is_locked:
        cmds.append(("voice", None, f"SKIPPED (Ep {ep_num} is in orion_locked_episodes — reuse existing MP3s)"))
    else:
        vcmd = [py, str(TOOLS / "render_orion_voice.py"), ep_rel]
        if dry_run:
            vcmd.append("--dry-run")
        cmds.append(("voice", vcmd, "Orion TTS narration"))
    cmds.append(("retime", [py, str(TOOLS / "retime_beats.py"), ep_rel, "--dry-run"], "Check beat durations vs MP3 clips"))
    cmds.append(("install", [py, str(TOOLS / "install_review.py"), ep_rel], "GATE D final install check"))
    return cmds


def run_pipeline(ep_dir: Path, *, from_gate: str | None = None, dry_run: bool = False) -> dict:
    cmds = build_gate_commands(ep_dir, dry_run=dry_run)
    started = from_gate is None
    results = []
    overall = "PASS"

    for name, cmd, desc in cmds:
        if not started:
            if name == from_gate:
                started = True
            else:
                results.append({"gate": name, "status": "SKIPPED", "detail": f"before --from {from_gate}"})
                continue
        if cmd is None:
            results.append({"gate": name, "status": "LOCKED_SKIP", "detail": desc})
            continue
        if dry_run:
            results.append({"gate": name, "status": "DRY_RUN", "detail": desc, "cmd": " ".join(cmd)})
            continue
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        ok = proc.returncode == 0
        results.append({
            "gate": name,
            "status": "PASS" if ok else "FAIL",
            "detail": desc,
            "returncode": proc.returncode,
            "tail": (proc.stdout + proc.stderr).strip().splitlines()[-3:],
        })
        if not ok:
            overall = "FAIL"
            break

    state = {
        "episode": ep_dir.name,
        "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
        "dry_run": dry_run,
        "overall": overall,
        "gates": results,
    }
    if not dry_run:
        lr = ep_dir / "logic-reviews"
        lr.mkdir(parents=True, exist_ok=True)
        (lr / "pipeline-state.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return state


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run all Mahābhārata pipeline gates for an episode.")
    ap.add_argument("episode", help="Episode dir or number (e.g. 24 or episodes/24-rajadharma)")
    ap.add_argument("--from", dest="from_gate", choices=GATES_ORDER, default=None, help="Resume from a specific gate")
    ap.add_argument("--dry-run", action="store_true", help="Print planned commands without executing")
    ap.add_argument("--json", action="store_true", help="Emit JSON summary")
    args = ap.parse_args(argv)

    ep_dir = resolve_ep(args.episode)
    res = run_pipeline(ep_dir, from_gate=args.from_gate, dry_run=args.dry_run)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"=== Mahābhārata Pipeline: {res['episode']} ({res['overall']}) ===")
        for g in res["gates"]:
            print(f"  [{g['status']:<11}] {g['gate']:<10} — {g['detail']}")
    return 0 if res["overall"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
