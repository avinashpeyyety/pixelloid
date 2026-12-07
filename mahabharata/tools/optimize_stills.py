#!/usr/bin/env python3
"""Optimize Mahābhārata delivery plates (WebP sidecars or progressive JPEG) without touching _locks/.

Usage:
  /usr/bin/python3 tools/optimize_stills.py --dry-run
  /usr/bin/python3 tools/optimize_stills.py episodes/24-rajadharma --webp --quality 82
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def list_delivery_plates(target: Path) -> list[Path]:
    if (target / "stills").is_dir():
        dirs = [target / "stills"]
    else:
        dirs = sorted(p / "stills" for p in (ROOT / "episodes").iterdir() if p.is_dir() and not p.name.startswith("_") and (p / "stills").is_dir())
    out = []
    for d in dirs:
        for p in sorted(d.glob("plate-*.jpg")):
            out.append(p)
        poster = d / "poster.jpg"
        if poster.is_file():
            out.append(poster)
    return out


def optimize_plates(plates: list[Path], *, mode: str = "dry-run", quality: int = 82) -> dict:
    total_before = sum(p.stat().st_size for p in plates)
    total_after = 0
    converted = 0

    if mode == "dry-run":
        est_webp = int(total_before * 0.22)
        return {
            "mode": "dry-run",
            "plates": len(plates),
            "bytes_before": total_before,
            "est_webp_bytes": est_webp,
            "est_savings_mb": round((total_before - est_webp) / (1024 * 1024), 2),
        }

    from PIL import Image  # requires Pillow (e.g. /usr/bin/python3)

    for p in plates:
        with Image.open(p) as im:
            rgb = im.convert("RGB")
            if mode == "webp":
                dst = p.with_suffix(".webp")
                rgb.save(dst, "WEBP", quality=quality, method=5)
                total_after += dst.stat().st_size
                converted += 1
            elif mode == "jpeg":
                tmp = p.with_suffix(".opt.jpg")
                rgb.save(tmp, "JPEG", quality=quality, optimize=True, progressive=True)
                if tmp.stat().st_size < p.stat().st_size:
                    tmp.replace(p)
                    converted += 1
                else:
                    tmp.unlink()
                total_after += p.stat().st_size

    return {
        "mode": mode,
        "plates": len(plates),
        "converted": converted,
        "bytes_before": total_before,
        "bytes_after": total_after,
        "savings_mb": round((total_before - total_after) / (1024 * 1024), 2),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Optimize episode delivery plates (never touches _locks/).")
    ap.add_argument("episode", nargs="?", default="", help="Optional episode dir (default: all episodes)")
    ap.add_argument("--webp", action="store_true", help="Write .webp sidecars alongside .jpg plates")
    ap.add_argument("--jpeg", action="store_true", help="Re-encode plates as progressive optimized JPEG in-place")
    ap.add_argument("--quality", type=int, default=82, help="Output quality 1-100 (default 82)")
    ap.add_argument("--dry-run", action="store_true", help="Estimate savings without writing files")
    ap.add_argument("--json", action="store_true", help="JSON output")
    args = ap.parse_args(argv)

    target = Path(args.episode) if args.episode else ROOT
    if args.episode and not target.is_dir() and (ROOT / args.episode).is_dir():
        target = ROOT / args.episode
    plates = list_delivery_plates(target)
    mode = "dry-run" if (args.dry_run or (not args.webp and not args.jpeg)) else ("webp" if args.webp else "jpeg")
    res = optimize_plates(plates, mode=mode, quality=args.quality)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        mb = res["bytes_before"] / (1024 * 1024)
        if mode == "dry-run":
            print(f"[dry-run] {res['plates']} delivery plates = {mb:.1f} MB -> est. WebP ~{res['est_webp_bytes']/(1024*1024):.1f} MB (save ~{res['est_savings_mb']:.1f} MB)")
        else:
            print(f"[{mode}] {res['converted']}/{res['plates']} plates optimized: {mb:.1f} MB -> {res['bytes_after']/(1024*1024):.1f} MB (saved {res['savings_mb']:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
