"""Unit tests for the new Mahabharata pipeline automation tools (run_episode, retime_beats, optimize_stills, export_video)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import export_video  # noqa: E402
import optimize_stills  # noqa: E402
import retime_beats  # noqa: E402
import run_episode  # noqa: E402


class EnrichmentToolsTests(unittest.TestCase):
    def test_run_episode_respects_orion_lock_dry_run(self):
        ep24 = run_episode.resolve_ep("24")
        res = run_episode.run_pipeline(ep24, dry_run=True)
        self.assertEqual(res["overall"], "PASS")
        voice_gate = next(g for g in res["gates"] if g["gate"] == "voice")
        self.assertEqual(voice_gate["status"], "LOCKED_SKIP")

    def test_retime_beats_ep24_no_overruns(self):
        ep24 = retime_beats.resolve_ep("24")
        sched = retime_beats.compute_schedule(ep24)
        self.assertEqual(sched["overruns"], [])
        self.assertGreaterEqual(len(sched["beats"]), 9)
        self.assertGreater(sched["beats"][0]["clip_sec"], 1.0)

    def test_optimize_stills_dry_run_skips_locks(self):
        plates = optimize_stills.list_delivery_plates(ROOT / "episodes" / "24-rajadharma")
        self.assertTrue(len(plates) >= 9)
        self.assertTrue(all("_locks" not in str(p) for p in plates))
        res = optimize_stills.optimize_plates(plates, mode="dry-run")
        self.assertGreater(res["bytes_before"], 1_000_000)

    def test_export_video_plan_landscape_and_shorts(self):
        ep24 = export_video.resolve_ep("24")
        plan_s = export_video.build_export_plan(ep24, "shorts", Path("/tmp/ep24-s.mp4"))
        self.assertEqual(plan_s["resolution"], "1080x1920")
        self.assertTrue(all(c["still_exists"] for c in plan_s["clips"]))
        srt = export_video.build_srt(export_video.parse_episode_for_export(ep24)["beats"])
        self.assertIn("00:00:00,000 -->", srt)


if __name__ == "__main__":
    unittest.main()
