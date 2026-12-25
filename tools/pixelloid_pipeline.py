#!/usr/bin/env python3
"""
Pixelloid Unified Build Pipeline Orchestrator (shared core + per-segment templates).

Stdlib Python 3 only. Never flattens segment templates — delegates validation,
building, and rendering to each segment's own tools while providing one uniform
CLI across all 4 segments:
  - mahabharata (Bharata)   — oil-painted 1728x1152 plates + carved teakwood lotus border
  - markandeya  (Purana)    — oil-painted 1728x1152 plates + carved teakwood lotus border
  - shivaji     (Shivaji)   — sketchbook draw-on animation (monochrome + selective color)
  - chacha      (Chacha)    — kids comic-strip panels + JSON segment loader + player.js

Usage:
  python3 tools/pixelloid_pipeline.py status --all
  python3 tools/pixelloid_pipeline.py plan --all
  python3 tools/pixelloid_pipeline.py validate --all
  python3 tools/pixelloid_pipeline.py validate --segment mahabharata --episode 27-forest-departure
  python3 tools/pixelloid_pipeline.py build --all --dry-run
  python3 tools/pixelloid_pipeline.py sync-nomad --all --dry-run
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
PIXELLOID_ROOT = TOOLS_DIR.parent
REGISTRY_PATH = TOOLS_DIR / "segments.json"


# ---------------------------------------------------------------------------
# Pure-stdlib image dimension reader (JPEG + PNG)
# ---------------------------------------------------------------------------

def image_wh(path: Path) -> tuple[int, int] | None:
    """Return (width, height) for a JPEG or PNG file using stdlib only."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if len(data) < 24:
        return None
    # PNG signature
    if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        w = int.from_bytes(data[16:20], "big")
        h = int.from_bytes(data[20:24], "big")
        return w, h
    # JPEG signature
    if data[:2] == b"\xff\xd8":
        i = 2
        n = len(data)
        while i + 3 < n:
            if data[i] != 0xFF:
                i += 1
                continue
            while i < n and data[i] == 0xFF:
                i += 1
            if i >= n:
                break
            marker = data[i]
            i += 1
            if marker in (0xD8, 0xD9, 0x01) or 0xD0 <= marker <= 0xD7:
                continue
            if i + 2 > n:
                break
            seglen = int.from_bytes(data[i : i + 2], "big")
            if marker in (
                0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
            ):
                if i + 7 > n:
                    break
                h = int.from_bytes(data[i + 3 : i + 5], "big")
                w = int.from_bytes(data[i + 5 : i + 7], "big")
                return w, h
            i += seglen
    return None


# ---------------------------------------------------------------------------
# Registry & episode discovery
# ---------------------------------------------------------------------------

def load_registry() -> dict[str, Any]:
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def seg_root(seg: dict[str, Any]) -> Path:
    return (PIXELLOID_ROOT / seg["rel_path"]).resolve()


def resolve_segments(registry: dict[str, Any], name: str | None, all_flag: bool) -> list[dict[str, Any]]:
    segs = registry["segments"]
    if all_flag or not name:
        return segs
    needle = name.strip().lower()
    for s in segs:
        if s["id"] == needle or needle in [a.lower() for a in s.get("aliases", [])]:
            return [s]
    valid = ", ".join(s["id"] for s in segs)
    raise SystemExit(f"Unknown segment '{name}'. Valid segments: {valid}")


def discover_episodes(seg: dict[str, Any]) -> list[dict[str, Any]]:
    """Return sorted list of episode descriptors for a segment."""
    root = seg_root(seg)
    layout = seg["episode_layout"]
    kind = layout["kind"]
    eps: list[dict[str, Any]] = []

    if kind == "numbered_dir":
        ep_base = root / layout["dir"]
        rx = re.compile(layout["dir_regex"])
        if ep_base.is_dir():
            for child in sorted(ep_base.iterdir()):
                if not child.is_dir():
                    continue
                m = rx.match(child.name)
                if not m:
                    continue
                num = int(m.group(1))
                eps.append({
                    "num": num,
                    "id": child.name,
                    "slug": m.group(2),
                    "path": child,
                })
    elif kind == "chacha_json":
        idx_path = root / layout["index_file"]
        if idx_path.is_file():
            entries = json.loads(idx_path.read_text(encoding="utf-8"))
            for item in entries:
                num = int(str(item.get("id", "0")).strip())
                ep_key = f"ep{num:02d}"
                seg_file = root / item["file"]
                eps.append({
                    "num": num,
                    "id": ep_key,
                    "slug": seg_file.stem,
                    "title": item.get("title", ""),
                    "json_path": seg_file,
                    "assets_dir": root / layout["media_dir"] / ep_key,
                    "path": seg_file,
                })
    eps.sort(key=lambda e: e["num"])
    return eps


def pick_episodes(eps: list[dict[str, Any]], episode_arg: str | None, all_episodes: bool) -> list[dict[str, Any]]:
    if not eps:
        return []
    if episode_arg:
        q = episode_arg.strip().lower()
        for e in eps:
            if (
                e["id"].lower() == q
                or e["slug"].lower() == q
                or f"{e['num']:02d}" == q
                or str(e["num"]) == q
                or f"ep{e['num']:02d}" == q
            ):
                return [e]
        avail = ", ".join(e["id"] for e in eps[-5:])
        raise SystemExit(f"Episode '{episode_arg}' not found (recent: {avail})")
    if all_episodes:
        return eps
    return [eps[-1]]


def is_episode_done(seg: dict[str, Any], ep: dict[str, Any]) -> bool:
    """Return True only if an episode is built/complete (not just drafted)."""
    layout = seg["episode_layout"]
    kind = layout["kind"]
    if kind == "numbered_dir":
        ep_dir: Path = ep["path"]
        for req in layout.get("required_files", []):
            if not (ep_dir / req).is_file():
                return False
        stills_dir = ep_dir / layout["media_dir"]
        stills = sorted(stills_dir.glob(layout["media_glob"])) if stills_dir.is_dir() else []
        if len(stills) < layout.get("min_media_count", 1):
            return False
        if layout.get("audio_dir"):
            aud_dir = ep_dir / layout["audio_dir"]
            auds = sorted(aud_dir.glob(layout["audio_glob"])) if aud_dir.is_dir() else []
            if not auds:
                return False
        built_glob = layout.get("built_glob")
        if built_glob:
            if not list(ep_dir.glob(built_glob)):
                return False
        return True
    if kind == "chacha_json":
        root = seg_root(seg)
        json_path: Path = ep["json_path"]
        if not json_path.is_file():
            return False
        try:
            ep_data = json.loads(json_path.read_text(encoding="utf-8"))
            panels = ep_data.get("panels") or []
            if len(panels) < layout.get("min_media_count", 1):
                return False
            for p in panels:
                img_rel = p.get("image") or p.get("img") or ""
                if not img_rel or not (root / img_rel).is_file():
                    return False
            return True
        except Exception:
            return False
    return True


def next_episode_hint(seg: dict[str, Any], eps: list[dict[str, Any]]) -> str:
    unfinished = [e for e in eps if not is_episode_done(seg, e)]
    if unfinished:
        return f"{unfinished[0]['id']} (unfinished)"
    next_num = (eps[-1]["num"] + 1) if eps else 1
    return seg["episode_layout"]["next_prefix_fmt"].format(num=next_num)


# ---------------------------------------------------------------------------
# Stage 1: status & plan
# ---------------------------------------------------------------------------

def stage_status(seg: dict[str, Any]) -> dict[str, Any]:
    root = seg_root(seg)
    eps = discover_episodes(seg)
    done_eps = [e for e in eps if is_episode_done(seg, e)]
    unfinished_eps = [e for e in eps if not is_episode_done(seg, e)]
    nomad_target = Path(seg["nomad"]["target_base"]).expanduser() / seg["nomad"]["target_subpath"]
    return {
        "segment": seg["id"],
        "display_name": seg["display_name"],
        "repo": seg["repo"],
        "root": str(root),
        "root_exists": root.is_dir(),
        "template": seg["template"]["type"],
        "episode_count": len(done_eps),
        "total_dirs": len(eps),
        "episodes": [e["id"] for e in eps],
        "unfinished": [e["id"] for e in unfinished_eps],
        "latest": done_eps[-1]["id"] if done_eps else (eps[-1]["id"] if eps else None),
        "next": next_episode_hint(seg, eps),
        "nomad_mirror_exists": nomad_target.is_dir(),
        "status": "PASS" if root.is_dir() and len(done_eps) > 0 else "FAIL",
    }


def stage_plan(seg: dict[str, Any]) -> dict[str, Any]:
    st = stage_status(seg)
    st["template_details"] = seg["template"]
    st["tools"] = seg["tools"]
    st["gates"] = seg["gates"]
    return st


# ---------------------------------------------------------------------------
# Stage 2: validate (strictly read-only — never modifies files)
# ---------------------------------------------------------------------------

def run_subprocess(cmd: list[str], cwd: Path) -> tuple[int, str]:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    combined = (proc.stdout + "\n" + proc.stderr).strip()
    return proc.returncode, combined


def check_media_resolution(
    files: list[Path],
    min_w: int,
    min_h: int,
    aspect_target: float,
    aspect_tol: float,
) -> list[str]:
    issues: list[str] = []
    for p in files:
        wh = image_wh(p)
        if wh is None:
            issues.append(f"{p.name}: unreadable image header")
            continue
        w, h = wh
        if w < min_w or h < min_h:
            issues.append(f"{p.name}: {w}x{h} below min {min_w}x{min_h}")
        if h > 0:
            ratio = w / h
            if abs(ratio - aspect_target) > aspect_tol:
                issues.append(f"{p.name}: aspect {ratio:.2f} outside {aspect_target:.2f}±{aspect_tol:.2f}")
    return issues


def validate_oil_segment(seg: dict[str, Any], ep: dict[str, Any]) -> dict[str, Any]:
    root = seg_root(seg)
    ep_dir: Path = ep["path"]
    ep_rel = str(ep_dir.relative_to(root))
    tpl = seg["template"]
    layout = seg["episode_layout"]
    checks: list[dict[str, Any]] = []

    # 1. Structural check: required files, plate count, resolution
    struct_issues: list[str] = []
    for req in layout.get("required_files", []):
        if not (ep_dir / req).is_file():
            struct_issues.append(f"missing {req}")
    stills_dir = ep_dir / layout["media_dir"]
    plates = sorted(stills_dir.glob(layout["media_glob"])) if stills_dir.is_dir() else []
    if len(plates) < layout.get("min_media_count", 1):
        struct_issues.append(f"only {len(plates)} plates (min {layout['min_media_count']})")
    struct_issues.extend(
        check_media_resolution(
            plates, tpl["min_width"], tpl["min_height"], tpl["aspect_target"], tpl["aspect_tol"]
        )
    )
    aud_dir = ep_dir / layout["audio_dir"]
    mp3s = sorted(aud_dir.glob(layout["audio_glob"])) if aud_dir.is_dir() else []
    if not mp3s:
        struct_issues.append("no orion-*.mp3 audio clips found")
    checks.append({
        "name": "structural",
        "status": "PASS" if not struct_issues else "FAIL",
        "detail": f"{len(plates)} plates, {len(mp3s)} orion clips" if not struct_issues else "; ".join(struct_issues),
    })

    # 2. Delegate: install_review.py (read-only: NO --report flag)
    py = sys.executable
    rc, out = run_subprocess([py, seg["tools"]["install_review"], ep_rel], root)
    checks.append({
        "name": "install_review",
        "status": "PASS" if rc == 0 else "FAIL",
        "detail": out.splitlines()[0] if out else f"rc={rc}",
    })

    # 3. Delegate: stills_review.py (read-only)
    rc, out = run_subprocess([py, seg["tools"]["stills_review"], ep_rel], root)
    summary_line = " | ".join(line.strip() for line in out.splitlines()[:2]) if out else f"rc={rc}"
    checks.append({
        "name": "stills_review",
        "status": "PASS" if rc == 0 else "FAIL",
        "detail": summary_line,
    })

    # 4. Delegate: logic_review.py (only when plate-bible.json exists; read-only: NO --report)
    pb = ep_dir / "plate-bible.json"
    if pb.is_file():
        rc, out = run_subprocess([py, seg["tools"]["logic_review"], f"{ep_rel}/plate-bible.json"], root)
        checks.append({
            "name": "logic_review",
            "status": "PASS" if rc == 0 else "FAIL",
            "detail": out.splitlines()[0] if out else f"rc={rc}",
        })
    else:
        checks.append({
            "name": "logic_review",
            "status": "SKIP",
            "detail": "uses dual-manifest.json (no plate-bible.json)",
        })

    ok = all(c["status"] in ("PASS", "SKIP") for c in checks)
    return {"episode": ep["id"], "status": "PASS" if ok else "FAIL", "checks": checks}


def validate_shivaji_segment(seg: dict[str, Any], ep: dict[str, Any]) -> dict[str, Any]:
    root = seg_root(seg)
    ep_dir: Path = ep["path"]
    ep_rel = str(ep_dir.relative_to(root))
    checks: list[dict[str, Any]] = []

    # 1. Delegate: shivaji/tools/run_episode.py --json (read-only)
    py = sys.executable
    rc, out = run_subprocess([py, seg["tools"]["validator"], ep_rel, "--json"], root)
    detail = f"rc={rc}"
    if rc == 0:
        try:
            data = json.loads(out)
            overall = data.get("overall", "UNKNOWN")
            pass_cnt = sum(1 for g in data.get("gates", []) if g.get("status") == "PASS")
            tot_cnt = len(data.get("gates", []))
            detail = f"{overall} ({pass_cnt}/{tot_cnt} gates PASS)"
        except json.JSONDecodeError:
            detail = out.splitlines()[0] if out else "ok"
    checks.append({
        "name": "run_episode",
        "status": "PASS" if rc == 0 else "FAIL",
        "detail": detail,
    })

    # 2. Structural check on stills if present
    stills_dir = ep_dir / "stills"
    stills = sorted(stills_dir.glob("shot*.png")) + sorted(stills_dir.glob("shot*.jpg")) if stills_dir.is_dir() else []
    tpl = seg["template"]
    res_issues = check_media_resolution(
        stills, tpl["min_width"], tpl["min_height"], tpl["aspect_target"], tpl["aspect_tol"]
    )
    checks.append({
        "name": "structural",
        "status": "PASS" if not res_issues else "FAIL",
        "detail": f"{len(stills)} keyframes verified" if not res_issues else "; ".join(res_issues[:3]),
    })

    ok = all(c["status"] in ("PASS", "SKIP") for c in checks)
    return {"episode": ep["id"], "status": "PASS" if ok else "FAIL", "checks": checks}


def validate_chacha_segment(seg: dict[str, Any], ep: dict[str, Any]) -> dict[str, Any]:
    root = seg_root(seg)
    tpl = seg["template"]
    checks: list[dict[str, Any]] = []

    # 1. Structural check: segment JSON, panels on disk, resolution, cast-locks registration
    issues: list[str] = []
    json_path: Path = ep["json_path"]
    panel_files: list[Path] = []
    if not json_path.is_file():
        issues.append(f"missing {json_path.name}")
    else:
        try:
            ep_data = json.loads(json_path.read_text(encoding="utf-8"))
            panels = ep_data.get("panels") or []
            if len(panels) < seg["episode_layout"]["min_media_count"]:
                issues.append(f"only {len(panels)} panels (min {seg['episode_layout']['min_media_count']})")
            for p in panels:
                img_rel = p.get("image") or p.get("img") or ""
                img_path = root / img_rel
                if not img_rel or not img_path.is_file():
                    issues.append(f"missing panel image: {img_rel}")
                else:
                    panel_files.append(img_path)
        except Exception as exc:
            issues.append(f"invalid JSON in {json_path.name}: {exc}")

    # Resolution & aspect checks (pure stdlib)
    issues.extend(
        check_media_resolution(
            panel_files, tpl["min_width"], tpl["min_height"], tpl["aspect_target"], tpl["aspect_tol"]
        )
    )

    # cast-locks.json registration check
    locks_path = root / seg["episode_layout"]["cast_locks"]
    if not locks_path.is_file():
        issues.append("missing cast-locks.json")
    else:
        locks = json.loads(locks_path.read_text(encoding="utf-8"))
        ep_lock = locks.get("episodes", {}).get(ep["id"])
        if not ep_lock:
            issues.append(f"{ep['id']} not registered in cast-locks.json")
        else:
            known_chars = set(locks.get("characters", {}).keys())
            for fname, chars in ep_lock.get("panels", {}).items():
                if not (ep["assets_dir"] / fname).is_file():
                    issues.append(f"cast-locks references missing file {fname}")
                unknown = [c for c in chars if c not in known_chars]
                if unknown:
                    issues.append(f"{fname}: unknown cast ids {unknown}")

    checks.append({
        "name": "structural_and_locks",
        "status": "PASS" if not issues else "FAIL",
        "detail": f"{len(panel_files)} panels 16:9 >=1200x650 + cast-locks registered" if not issues else "; ".join(issues[:4]),
    })

    # 2. Delegate: verify_panels.py (requires GEMINI_API_KEY for LLM visual gate)
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key:
        py = sys.executable
        rc, out = run_subprocess([py, seg["tools"]["validator"], ep["id"]], root)
        tail = out.splitlines()[-1] if out else f"rc={rc}"
        checks.append({
            "name": "verify_panels",
            "status": "PASS" if rc == 0 else "FAIL",
            "detail": tail,
        })
    else:
        checks.append({
            "name": "verify_panels",
            "status": "SKIP",
            "detail": "GEMINI_API_KEY unset (deterministic checks passed; set GEMINI_API_KEY for LLM continuity gate)",
        })

    ok = all(c["status"] in ("PASS", "SKIP") for c in checks)
    return {"episode": ep["id"], "status": "PASS" if ok else "FAIL", "checks": checks}


def stage_validate(seg: dict[str, Any], episode_arg: str | None, all_episodes: bool) -> dict[str, Any]:
    eps = discover_episodes(seg)
    targets = pick_episodes(eps, episode_arg, all_episodes)
    ep_results = []
    for ep in targets:
        if seg["id"] in ("mahabharata", "markandeya"):
            ep_results.append(validate_oil_segment(seg, ep))
        elif seg["id"] == "shivaji":
            ep_results.append(validate_shivaji_segment(seg, ep))
        elif seg["id"] == "chacha":
            ep_results.append(validate_chacha_segment(seg, ep))
    ok = bool(ep_results) and all(r["status"] == "PASS" for r in ep_results)
    return {
        "segment": seg["id"],
        "display_name": seg["display_name"],
        "template": seg["template"]["type"],
        "episodes_checked": len(ep_results),
        "total_episodes": len(eps),
        "status": "PASS" if ok else "FAIL",
        "results": ep_results,
    }


# ---------------------------------------------------------------------------
# Stage 3: build / install (safe by default: dry-run unless --apply)
# ---------------------------------------------------------------------------

def stage_build(
    seg: dict[str, Any],
    episode_arg: str | None,
    all_episodes: bool,
    apply_changes: bool,
) -> dict[str, Any]:
    root = seg_root(seg)
    eps = discover_episodes(seg)
    targets = pick_episodes(eps, episode_arg, all_episodes)
    py = sys.executable
    ep_results = []

    for ep in targets:
        if seg["id"] in ("mahabharata", "markandeya"):
            ep_rel = str(ep["path"].relative_to(root))
            cmd = [py, seg["tools"]["builder"], ep_rel]
            uses_dual = (ep["path"] / "dual-manifest.json").is_file() and not (ep["path"] / "plate-bible.json").is_file()
            if uses_dual:
                # v2.1+ dual-manifest.json episodes skip legacy plate-bible.json gate
                cmd.extend(["--from", "stills"])
            if not apply_changes:
                cmd.append("--dry-run")
            rc, out = run_subprocess(cmd, root)
            detail = out.splitlines()[0] if out else f"rc={rc}"
            if uses_dual and rc == 0:
                detail += " [dual-manifest.json -> --from stills]"
            ep_results.append({
                "episode": ep["id"],
                "mode": "APPLY" if apply_changes else "DRY_RUN",
                "cmd": " ".join(cmd),
                "status": "PASS" if rc == 0 else "FAIL",
                "detail": detail,
            })
        elif seg["id"] == "shivaji":
            ep_rel = str(ep["path"].relative_to(root))
            cmd = [py, seg["tools"]["builder"], ep_rel]
            if not apply_changes:
                cmd.append("--dry-run")
            rc, out = run_subprocess(cmd, root)
            detail = f"rc={rc}"
            if rc == 0 and not apply_changes:
                try:
                    plan = json.loads(out)
                    detail = f"plan ready: {len(plan.get('shots', []))} shots -> {Path(plan['output_mp4']).name}"
                except json.JSONDecodeError:
                    detail = out.splitlines()[0] if out else "dry-run ok"
            elif out:
                detail = out.splitlines()[-1]
            ep_results.append({
                "episode": ep["id"],
                "mode": "APPLY" if apply_changes else "DRY_RUN",
                "cmd": " ".join(cmd),
                "status": "PASS" if rc == 0 else "FAIL",
                "detail": detail,
            })
        elif seg["id"] == "chacha":
            # Static JSON-loaded comic strip: verify registration & assets (no binary build step)
            v = validate_chacha_segment(seg, ep)
            ep_results.append({
                "episode": ep["id"],
                "mode": "APPLY" if apply_changes else "DRY_RUN",
                "cmd": "static JSON comic-strip registration check (no build artifact needed)",
                "status": v["status"],
                "detail": v["checks"][0]["detail"],
            })

    ok = bool(ep_results) and all(r["status"] == "PASS" for r in ep_results)
    return {
        "segment": seg["id"],
        "display_name": seg["display_name"],
        "template": seg["template"]["type"],
        "mode": "APPLY" if apply_changes else "DRY_RUN",
        "status": "PASS" if ok else "FAIL",
        "results": ep_results,
    }


# ---------------------------------------------------------------------------
# Stage 4: sync-nomad (safe by default: dry-run unless --apply)
# ---------------------------------------------------------------------------

def stage_sync_nomad(
    registry: dict[str, Any],
    seg: dict[str, Any],
    apply_changes: bool,
) -> dict[str, Any]:
    src = seg_root(seg)
    nomad = seg["nomad"]
    target_base = Path(nomad["target_base"]).expanduser()
    dest = target_base / nomad["target_subpath"]

    if not target_base.is_dir():
        return {
            "segment": seg["id"],
            "display_name": seg["display_name"],
            "mode": "APPLY" if apply_changes else "DRY_RUN",
            "status": "FAIL",
            "detail": f"Nomad mirror base missing: {target_base}",
        }

    cmd = ["rsync", "-av", "--delete"]
    if not apply_changes:
        cmd.append("--dry-run")
    for ex in nomad.get("rsync_excludes", []):
        cmd.extend(["--exclude", ex])
    cmd.extend([str(src) + "/", str(dest) + "/"])

    rc, out = run_subprocess(cmd, PIXELLOID_ROOT)
    lines = [ln for ln in out.splitlines() if ln.strip()]
    summary = lines[-1] if lines else f"rc={rc}"
    return {
        "segment": seg["id"],
        "display_name": seg["display_name"],
        "mode": "APPLY" if apply_changes else "DRY_RUN",
        "src": str(src),
        "dest": str(dest),
        "cmd": " ".join(cmd),
        "status": "PASS" if rc == 0 else "FAIL",
        "detail": summary,
    }


def run_offline_audit(registry: dict[str, Any]) -> dict[str, Any]:
    audit_path = Path(registry.get("offline_audit_script", "")).expanduser()
    if not audit_path.is_file():
        return {"status": "SKIP", "detail": f"not found: {audit_path}"}
    rc, out = run_subprocess([sys.executable, str(audit_path)], audit_path.parent)
    tail = out.splitlines()[-1] if out else f"rc={rc}"
    return {"status": "PASS" if rc == 0 else "FAIL", "script": str(audit_path), "detail": tail}


# ---------------------------------------------------------------------------
# Pretty printing
# ---------------------------------------------------------------------------

def print_summary_table(rows: list[tuple[str, str, str, str]]) -> None:
    print("\n=== Pixelloid Pipeline Summary ===")
    headers = ("SEGMENT", "TEMPLATE", "STATUS", "DETAILS")
    widths = [
        max(len(headers[0]), *(len(r[0]) for r in rows)),
        max(len(headers[1]), *(len(r[1]) for r in rows)),
        max(len(headers[2]), *(len(r[2]) for r in rows)),
    ]
    fmt = f"  {{:<{widths[0]}}}  {{:<{widths[1]}}}  {{:<{widths[2]}}}  {{}}"
    print(fmt.format(*headers))
    print("  " + "-" * (sum(widths) + 28))
    for r in rows:
        print(fmt.format(*r))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Unified Pixelloid pipeline orchestrator (shared core + per-segment templates)."
    )
    ap.add_argument(
        "stage",
        choices=["status", "plan", "validate", "build", "install", "sync-nomad"],
        help="Pipeline stage to run",
    )
    ap.add_argument("--segment", "-s", default=None, help="Segment name (mahabharata, markandeya, shivaji, chacha)")
    ap.add_argument("--all", action="store_true", help="Run across all 4 segments")
    ap.add_argument("--episode", "-e", default=None, help="Specific episode slug/number (default: latest)")
    ap.add_argument("--all-episodes", action="store_true", help="Run validate/build across every episode in the segment")
    ap.add_argument("--dry-run", action="store_true", help="Dry-run mode (default for build/install/sync-nomad)")
    ap.add_argument("--apply", action="store_true", help="Execute mutating build/install/sync-nomad steps")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args(argv)

    if args.apply and args.dry_run:
        raise SystemExit("Cannot pass both --dry-run and --apply")

    apply_changes = bool(args.apply)
    registry = load_registry()
    segments = resolve_segments(registry, args.segment, args.all)

    payload: dict[str, Any] = {"stage": args.stage, "segments": []}
    summary_rows: list[tuple[str, str, str, str]] = []
    any_fail = False

    for seg in segments:
        if args.stage == "status":
            res = stage_status(seg)
            detail = f"{res['episode_count']} eps | latest={res['latest']} | next={res['next']}"
        elif args.stage == "plan":
            res = stage_plan(seg)
            detail = f"next={res['next']} | gates={len(res['gates'])}"
        elif args.stage == "validate":
            res = stage_validate(seg, args.episode, args.all_episodes)
            checked = ", ".join(f"{r['episode']}:{r['status']}" for r in res["results"])
            detail = f"checked {res['episodes_checked']}/{res['total_episodes']} ({checked})"
        elif args.stage in ("build", "install"):
            res = stage_build(seg, args.episode, args.all_episodes, apply_changes)
            checked = ", ".join(f"{r['episode']}:{r['mode']}" for r in res["results"])
            detail = f"{checked}"
        elif args.stage == "sync-nomad":
            res = stage_sync_nomad(registry, seg, apply_changes)
            detail = f"{res['mode']} -> {res.get('dest', '?')}"
        else:
            raise SystemExit(f"Unsupported stage: {args.stage}")

        payload["segments"].append(res)
        if res["status"] != "PASS":
            any_fail = True
        summary_rows.append((seg["id"], seg["template"]["type"], res["status"], detail))

    if args.stage == "sync-nomad":
        audit_res = run_offline_audit(registry) if apply_changes else {
            "status": "DRY_RUN",
            "detail": f"would run {registry.get('offline_audit_script')}",
        }
        payload["offline_audit"] = audit_res

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        for res in payload["segments"]:
            print(f"\n[{res['status']}] {res['display_name']} ({res['segment']})")
            if args.stage == "status":
                print(f"  Template : {res['template']}")
                print(f"  Episodes : {res['episode_count']} (latest: {res['latest']} | next: {res['next']})")
                print(f"  Nomad    : {'mirror present' if res['nomad_mirror_exists'] else 'mirror missing'}")
            elif args.stage == "plan":
                print(f"  Template : {res['template']} — {res['template_details']['description']}")
                print(f"  Next Ep  : {res['next']} (after {res['latest']})")
                print("  Gates    :")
                for g in res["gates"]:
                    print(f"    - {g}")
            elif args.stage == "validate":
                for er in res["results"]:
                    print(f"  Episode {er['episode']} [{er['status']}]:")
                    for c in er["checks"]:
                        print(f"    [{c['status']:<4}] {c['name']:<20} — {c['detail']}")
            elif args.stage in ("build", "install"):
                for er in res["results"]:
                    print(f"  Episode {er['episode']} [{er['status']} / {er['mode']}]: {er['detail']}")
            elif args.stage == "sync-nomad":
                print(f"  {res['mode']}: {res.get('src')} -> {res.get('dest')}")
                print(f"  Result: {res['detail']}")

        if args.stage == "sync-nomad" and "offline_audit" in payload:
            oa = payload["offline_audit"]
            print(f"\n[OFFLINE AUDIT: {oa['status']}] {oa['detail']}")

        print_summary_table(summary_rows)

    return 1 if any_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
