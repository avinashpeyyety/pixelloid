#!/usr/bin/env python3
"""
Dual-engine (Grok Imagine + Gemini 3 Pro) plate rendering pipeline for Pixelloid epics.

Stage 1 (Grok Imagine 2.0): Generates warm, expressive 3:2 storybook-gouache base composition.
Stage 2 (Gemini 3 Pro Image): Refines Stage 1 using official series master plates to lock the
  exact carved lotus-wood cartouche border, character costumes/likenesses, warm gouache palette,
  and strict anatomy/zero-gore rules.
Stage 3 (Gemini 3.1 Flash Lite): Automated visual QA check (border, zero text, zero gore, 2 arms).

Usage:
  XAI_API_KEY=... GEMINI_API_KEY=... /usr/bin/python3 tools/render_plates_dual.py <manifest.json>
"""
import base64
import json
import os
import sys
import urllib.request
from pathlib import Path
from PIL import Image


def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def save_3x2_jpeg(raw_bytes: bytes, dest: Path, max_w: int = 1536) -> tuple[int, int]:
    tmp = dest.parent / f"_{dest.name}"
    tmp.write_bytes(raw_bytes)
    im = Image.open(tmp).convert("RGB")
    # Center-crop gently to exact 3:2 if needed, then resize to 1536x1024
    target_ratio = 3 / 2
    cur_ratio = im.width / im.height
    if abs(cur_ratio - target_ratio) > 0.03:
        if cur_ratio > target_ratio:
            new_w = int(im.height * target_ratio)
            x0 = (im.width - new_w) // 2
            im = im.crop((x0, 0, x0 + new_w, im.height))
        else:
            new_h = int(im.width / target_ratio)
            y0 = (im.height - new_h) // 2
            im = im.crop((0, y0, im.width, y0 + new_h))
    if im.width > max_w:
        im = im.resize((max_w, int(round(max_w / target_ratio))), Image.LANCZOS)
    im.save(dest, "JPEG", quality=88, optimize=True, progressive=True)
    tmp.unlink(missing_ok=True)
    return im.size


def stage1_grok(prompt: str, dest: Path, xai_key: str) -> Path:
    req = urllib.request.Request(
        "https://api.x.ai/v1/images/generations",
        data=json.dumps({
            "model": "grok-imagine-image-2.0",
            "prompt": prompt,
            "aspect_ratio": "3:2",
            "response_format": "b64_json",
        }).encode(),
        headers={
            "Authorization": f"Bearer {xai_key}",
            "Content-Type": "application/json",
            "User-Agent": "pixelloid-dual/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        res = json.loads(r.read().decode())
    raw = base64.b64decode(res["data"][0]["b64_json"])
    save_3x2_jpeg(raw, dest)
    return dest


def stage2_gemini_lock(grok_draft: Path, refs: list[Path], refine_prompt: str, dest: Path, gemini_key: str) -> Path:
    parts = [
        {"text": "STAGE 1 GROK IMAGINE BASE COMPOSITION (preserve its warm lighting, staging, and cinematic storytelling):"},
        {"inline_data": {"mime_type": "image/jpeg", "data": b64(grok_draft)}},
    ]
    for i, rp in enumerate(refs, 1):
        if rp.exists():
            parts.append({"text": f"OFFICIAL SERIES MASTER REFERENCE {i} (strictly match this carved lotus-wood border frame, gouache brushwork, and character costumes/faces):"})
            parts.append({"inline_data": {"mime_type": "image/jpeg", "data": b64(rp)}})
    parts.append({"text": refine_prompt})

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3-pro-image-preview:generateContent?key={gemini_key}"
    req = urllib.request.Request(
        url,
        data=json.dumps({
            "contents": [{"parts": parts}],
            "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
        }).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        resp = json.loads(r.read().decode())
    for cand in resp.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            if "inlineData" in part:
                raw = base64.b64decode(part["inlineData"]["data"])
                save_3x2_jpeg(raw, dest)
                return dest
    raise RuntimeError(f"Gemini Stage 2 returned no image for {dest.name}")


def stage3_qa(plate: Path, qa_rules: str, gemini_key: str) -> tuple[bool, list[str]]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite:generateContent?key={gemini_key}"
    prompt = (
        "Audit this 3:2 illustrated plate strictly against these rules:\n"
        f"{qa_rules}\n"
        "Only fail for concrete defects: extra arms/limbs on any human, gore/blood, baked-in text/letters, "
        "missing carved lotus-wood border frame, or blank orange/white sidebars.\n"
        'Return ONLY JSON: {"pass": true|false, "issues": ["short issue", ...]}'
    )
    payload = {
        "contents": [{"parts": [
            {"inline_data": {"mime_type": "image/jpeg", "data": b64(plate)}},
            {"text": prompt},
        ]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.0},
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        resp = json.loads(r.read().decode())
    res = json.loads(resp["candidates"][0]["content"]["parts"][0]["text"])
    return bool(res.get("pass")), list(res.get("issues") or [])


def build_thumbs(stills_dir: Path, poster_source: str) -> None:
    src = stills_dir / poster_source
    poster = Image.open(src).convert("RGB")
    poster.save(stills_dir / "poster.jpg", "JPEG", quality=88, optimize=True, progressive=True)
    for name, w, fmt in [("thumb.jpg", 480, "JPEG"), ("thumb@2x.jpg", 960, "JPEG"), ("thumb@2x.webp", 960, "WEBP")]:
        t = poster.resize((w, int(round(poster.height * w / poster.width))), Image.LANCZOS)
        t.save(stills_dir / name, fmt, quality=85, optimize=True)


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: render_plates_dual.py <manifest.json> [plate_name ...]", file=sys.stderr)
        return 2
    xai_key = os.environ.get("XAI_API_KEY", "").strip()
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not xai_key or not gemini_key:
        print("FAIL: both XAI_API_KEY and GEMINI_API_KEY are required", file=sys.stderr)
        return 2

    manifest = json.loads(Path(sys.argv[1]).read_text())
    only = set(sys.argv[2:]) if len(sys.argv) > 2 else None
    stills_dir = Path(manifest["stills_dir"])
    drafts_dir = stills_dir / "_grok_drafts"
    stills_dir.mkdir(parents=True, exist_ok=True)
    drafts_dir.mkdir(parents=True, exist_ok=True)

    refs = [Path(r) for r in manifest["master_refs"]]
    grok_style = manifest["grok_style"]
    gemini_style = manifest["gemini_style"]
    qa_rules = manifest["qa_rules"]

    for item in manifest["plates"]:
        fname = item["file"]
        if only and fname not in only:
            continue
        draft_path = drafts_dir / fname
        final_path = stills_dir / fname
        print(f"=== {fname}: Stage 1 (Grok Imagine 2.0) ===", flush=True)
        stage1_grok(grok_style + " " + item["scene"], draft_path, xai_key)
        print(f"=== {fname}: Stage 2 (Gemini 3 Pro Lock) ===", flush=True)
        stage2_gemini_lock(draft_path, refs, gemini_style + " " + item["scene"], final_path, gemini_key)
        ok, issues = stage3_qa(final_path, qa_rules, gemini_key)
        if not ok:
            print(f"  QA RETRY {fname}: {issues}", flush=True)
            fix_note = " FIX THESE DEFECTS STRICTLY: " + "; ".join(issues)
            stage2_gemini_lock(draft_path, refs, gemini_style + " " + item["scene"] + fix_note, final_path, gemini_key)
            ok, issues = stage3_qa(final_path, qa_rules, gemini_key)
        print(f"  QA {'PASS' if ok else 'WARN'}: {fname}" + ("" if ok else f" -> {issues}"), flush=True)

    if manifest.get("poster_source"):
        build_thumbs(stills_dir, manifest["poster_source"])
        print(f"Built poster.jpg + thumb* from {manifest['poster_source']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
