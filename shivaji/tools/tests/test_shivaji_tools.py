"""Unit tests for Shivaji sketchbook pipeline tools (make_captions, run_episode, build_episode, export_short)."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import build_episode  # noqa: E402
import export_short  # noqa: E402
import make_captions  # noqa: E402
import run_episode  # noqa: E402


class ShivajiPipelineTests(unittest.TestCase):
    def test_configs_valid_json(self):
        for cfg in ("narrator.json", "pronounce.json"):
            p = ROOT / "config" / cfg
            self.assertTrue(p.is_file(), f"Missing {cfg}")
            self.assertIsInstance(json.loads(p.read_text(encoding="utf-8")), dict)

    def test_run_episode_ep03_clean_and_ep02_in_progress(self):
        r3 = run_episode.check_episode(run_episode.resolve_ep("03"))
        self.assertNotEqual(r3["overall"], "FAIL")
        by_g3 = {g["gate"]: g["status"] for g in r3["gates"]}
        self.assertEqual(by_g3["script"], "PASS")
        self.assertEqual(by_g3["audio"], "PASS")
        self.assertEqual(by_g3["stills"], "PASS")

        r2 = run_episode.check_episode(run_episode.resolve_ep("02"))
        self.assertEqual(r2["overall"], "IN_PROGRESS")

    def test_make_captions_ep03_webvtt(self):
        vtt = make_captions.build_vtt(make_captions.resolve_ep("03"))
        self.assertTrue(vtt.startswith("WEBVTT"))
        self.assertIn("1664", vtt)
        self.assertIn("-->", vtt)

    def test_build_plan_and_short_plan_ep03(self):
        ep03 = make_captions.resolve_ep("03")
        bp = build_episode.build_plan(ep03)
        self.assertEqual(len(bp["shots"]), 17)
        self.assertTrue(all(s["still_exists"] and s["audio_exists"] for s in bp["shots"]))
        sp = export_short.build_short_plan(ep03, Path("/tmp/ep03-s.mp4"))
        self.assertEqual(sp["resolution"], "1080x1920")
        self.assertEqual(sp["palette_bg"], "#F4EEDF")
        self.assertTrue(sp["source_exists"])


if __name__ == "__main__":
    unittest.main()
