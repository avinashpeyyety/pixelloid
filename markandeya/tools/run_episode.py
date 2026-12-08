#!/usr/bin/env python3
"""Unified idempotent Mārkaṇḍeya Purāṇa (Devī Māhātmyam) episode pipeline runner.

Orchestrates all gates in docs/PIPELINE_CHECKLIST.md order, enforces Orion-only voice
preservation for already-voiced episodes, checks family-friendly devotional zero-gore
iconography rules in plate-bible.json, and saves resumable pipeline-state.json.

Usage:
  /usr/bin/python3 tools/run_episode.py 01 --dry-run
  /usr/bin/python3 tools/run_episode.py episodes/02-madhu-kaitabha --from stills
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
GATES_ORDER = ["dialogue", "logic", "iconography", "stills", "voice", "retime", "install"]
FORBIDDEN_GORE_RE = re.compile(r"\b(blood|bleeding|gore|severed head|decapitat\w*|corpse|skulls?\s+garland|wounds?\s+dripping)\b", re.I)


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


def has_existing_orion_audio(ep_dir: Path) -> bool:
    aud = ep_dir / "audio"
    return aud.is_dir() and any(aud.glob("orion-*.mp3"))


def check_devotional_iconography(ep_dir: Path) -> dict:
    """Pre-flight check on plate-bible.json prompts: flag any accidental gore tokens outside negative clauses."""
    pb = ep_dir / "plate-bible.json"
    if not pb.is_file():
        return {"ok": False, "issues": ["Missing plate-bible.json"]}
    data = json.loads(pb.read_text(encoding="utf-8"))
    issues = []
    plates = data.get("plates") or []
    if isinstance(plates, dict):
        plates = list(plates.values())
    for p in plates:
        if not isinstance(p, dict):
            continue
        pid = p.get("id") or p.get("file") or "?"
        prompt = str(p.get("prompt") or "")
        # Strip explicit negative clauses ("no blood", "never gore", "without wounds") before scanning
        cleaned = re.sub(r"\b(?:no|never|without|zero)\s+[^.;,]+", "", prompt, flags=re.I)
        m = FORBIDDEN_GORE_RE.search(cleaned)
        if m:
            issues.append(f"plate '{pid}' prompt contains disallowed gore token '{m.group(0)}'")
    return {"ok": len(issues) == 0, "plates_checked": len(plates), "issues": issues}


def build_gate_commands(ep_dir: Path, *, dry_run: bool = False) -> list[tuple[str, list[str] | None, str]]:
    py = sys.executable
    ep_rel = str(ep_dir.relative_to(ROOT)) if ROOT in ep_dir.parents else str(ep_dir)
    voiced = has_existing_orion_audio(ep_dir)

    cmds: list[tuple[str, list[str] | None, str]] = [
        ("dialogue", [py, str(TOOLS / "dialogue_review.py"), ep_rel, "--report"], "GATE D-dialogue"),
        ("logic", [py, str(TOOLS / "logic_review.py"), f"{ep_rel}/plate-bible.json", "--report"], "GATE A/B plate-bible"),
        ("iconography", ["__INTERNAL_ICONOGRAPHY__"], "Devotional zero-gore & iconography prompt check"),
        ("stills", [py, str(TOOLS / "stills_review.py"), ep_rel, "--require"], "GATE C stills dimensions & locks"),
    ]
    if voiced:
        cmds.append(("voice", None, "SKIPPED (Orion audio/orion-*.mp3 already exists — never re-synthesize)"))
    else:
        vcmd = [py, str(TOOLS / "render_orion_voice.py"), ep_rel]
        if dry_run:
            vcmd.append("--dry-run")
        cmds.append(("voice", vcmd, "Orion TTS narration (pronounce.json applied)"))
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
        if cmd == ["__INTERNAL_ICONOGRAPHY__"]:
            chk = check_devotional_iconography(ep_dir)
            ok = chk["ok"]
            results.append({
                "gate": name,
                "status": "PASS" if ok else "FAIL",
                "detail": f"{chk.get('plates_checked', 0)} plates clean" if ok else "; ".join(chk["issues"]),
            })
            if not ok:
                overall = "FAIL"
                break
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
    ap = argparse.ArgumentParser(description="Run all Mārkaṇḍeya Purāṇa pipeline gates for an episode.")
    ap.add_argument("episode", help="Episode dir or number (e.g. 01 or episodes/01-king-and-merchant)")
    ap.add_argument("--from", dest="from_gate", choices=GATES_ORDER, default=None)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    ep_dir = resolve_ep(args.episode)
    res = run_pipeline(ep_dir, from_gate=args.from_gate, dry_run=args.dry_run)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"=== Mārkaṇḍeya Purāṇa Pipeline: {res['episode']} ({res['overall']}) ===")
        for g in res["gates"]:
            print(f"  [{g['status']:<11}] {g['gate']:<12} — {g['detail']}")
    return 0 if res["overall"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
