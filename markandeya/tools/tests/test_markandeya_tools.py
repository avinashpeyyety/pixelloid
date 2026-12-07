"""Unit tests for Mārkaṇḍeya Purāṇa pipeline tools, config integrity, and Orion-lock safety."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import export_video  # noqa: E402
import optimize_stills  # noqa: E402
import retime_beats  # noqa: E402
import run_episode  # noqa: E402


class MarkandeyaPipelineTests(unittest.TestCase):
    def test_configs_valid_json(self):
        for cfg in ("narrator.json", "pronounce.json", "cast-locks.json"):
            p = ROOT / "config" / cfg
            self.assertTrue(p.is_file(), f"Missing {cfg}")
            data = json.loads(p.read_text(encoding="utf-8"))
            self.assertIsInstance(data, dict)

    def test_run_episode_ep01_skips_existing_orion_and_passes_iconography(self):
        ep01 = run_episode.resolve_ep("01")
        res = run_episode.run_pipeline(ep01, dry_run=True)
        self.assertEqual(res["overall"], "PASS")
        by_gate = {g["gate"]: g["status"] for g in res["gates"]}
        self.assertEqual(by_gate["voice"], "LOCKED_SKIP")
        self.assertEqual(by_gate["iconography"], "PASS")

    def test_retime_beats_ep01(self):
        ep01 = retime_beats.resolve_ep("01")
        sched = retime_beats.compute_schedule(ep01)
        self.assertGreaterEqual(len(sched["beats"]), 9)
        self.assertGreater(sched["beats"][0]["clip_sec"], 1.0)

    def test_optimize_stills_ep01_skips_locks(self):
        plates = optimize_stills.list_delivery_plates(ROOT / "episodes" / "01-king-and-merchant")
        self.assertGreaterEqual(len(plates), 9)
        self.assertTrue(all("_locks" not in str(p) for p in plates))

    def test_export_video_ep01_shorts_plan(self):
        ep01 = export_video.resolve_ep("01")
        plan = export_video.build_export_plan(ep01, "shorts", Path("/tmp/mp01-s.mp4"))
        self.assertEqual(plan["resolution"], "1080x1920")
        self.assertTrue(all(c["still_exists"] for c in plan["clips"]))


if __name__ == "__main__":
    unittest.main()
