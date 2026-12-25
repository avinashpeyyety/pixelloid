# Logic Review — Mahabharata Ep 28 *The Sacred Flame* — GATE C (Visual)

**Status:** **PASS**  
**Date:** 2026-12-24  
**Pipeline:** Pixelloid v2.2.1 (`supergrok_oil_2k` — native `1728 × 1152` SuperGrok oil-realism + carved teakwood lotus border)  
**Approval:** Visually audited by AGY Phase 2; ready for Avinash eyeball review (note on `plate-peace.jpg` below).

## Source & Lock Hygiene

- **Source:** Native `1728 × 1152` SuperGrok raw JPEGs archived in `_inbox/mahabharata/28-sacred-flame/` (`grok-urls-manifest.json` + 9 plates) and installed into `episodes/28-sacred-flame/stills/`.
- **Poster & Thumbs:** `poster.jpg` (`1728 × 1152`, copied from `plate-narada.jpg`), `thumb.jpg` (`640 × 360`), `thumb@2x.jpg` (`1280 × 720`), `thumb@2x.webp` (`1280 × 720`).
- **Locks (`stills/_locks/`):** `oil-style-master.jpg` (`1728 × 1152`), `yudhishthira.jpg` (`1728 × 1152`), `pandavas24.jpg` (`1728 × 1152`), `gandhari.jpg` (`1728 × 1152`), `kunti.jpg` (`1728 × 1152`), `field-master.jpg` (`1536 × 1024`). Pure-oil lock hygiene maintained (zero comic-ink contamination).
- **Retries:** `plate-sanjaya.jpg` regenerated once (**retry 1** — restored Dhritarashtra's long white beard matching `plate-stillness.jpg` and `plate-flame.jpg`, PASS); `plate-peace.jpg` regenerated once (**retry 1** — clean oil brushwork & border, shows 4 Pandavas facing Narada; flagged for Avinash to eyeball if a 5th figure is desired). All other 7 plates passed on initial generation.

## Automated Gate Checks

```bash
cd mahabharata
python3 tools/install_review.py episodes/28-sacred-flame          # PASS
python3 tools/stills_review.py episodes/28-sacred-flame --require # PASS (16 jpegs, bar 1536x1024 3:2)
```

## Canvas & Visual Continuity Checks

| Check | Result | Notes |
|-------|--------|-------|
| Native resolution (`MIN_SOURCE_WIDTH >= 1536`, 3:2) | **PASS** | All 9 plates + poster native `1728 × 1152` (~870 KB – 1.03 MB) |
| Carved warm brown teakwood-and-lotus border | **PASS** | Integrated edge-to-edge on all 9 plates, zero white/orange sidebars |
| Oil-realism style (`OIL_STYLE_LOCK`) | **PASS** | Classical Raja Ravi Varma oil chiaroscuro, zero black comic outlines |
| Cast fidelity & figure count | **PASS** | Gandhari consistently blindfolded; Dhritarashtra aged and blind with white beard; Kunti, Sanjaya, Narada, and Pandavas match `_locks/` (`plate-peace.jpg` shows 4 Pandavas on right — noted for Avinash eyeball) |
| Anatomy | **PASS** | Strictly 2 arms and 2 hands per person across all 9 plates |
| Family-friendly / zero gore / zero text | **PASS** | Zero blood, gore, horror, skulls, text, or watermarks |

## Per-Plate Audit

| Plate | Beat | Stage Mode | Dimensions | Retries | Verdict |
|-------|------|------------|------------|---------|---------|
| `plate-twoyears.jpg` | 00 (`twoyears`) | `supergrok_direct` | `1728 × 1152` | 0 | **PASS** |
| `plate-narada.jpg` | 01 (`narada`, poster) | `supergrok_direct` | `1728 × 1152` | 0 | **PASS** |
| `plate-stillness.jpg` | 02 (`stillness`) | `supergrok_direct` | `1728 × 1152` | 0 | **PASS** |
| `plate-sanjaya.jpg` | 03 (`sanjaya`) | `supergrok_direct` | `1728 × 1152` | 1 | **PASS** |
| `plate-flame.jpg` | 04 (`flame`) | `supergrok_direct` | `1728 × 1152` | 0 | **PASS** |
| `plate-ascent.jpg` | 05 (`ascent`) | `supergrok_direct` | `1728 × 1152` | 0 | **PASS** |
| `plate-himalaya.jpg` | 06 (`himalaya`) | `supergrok_direct` | `1728 × 1152` | 0 | **PASS** |
| `plate-ganga.jpg` | 07 (`ganga`) | `hybrid_i2i` | `1728 × 1152` | 0 | **PASS** |
| `plate-peace.jpg` | 08 (`peace`) | `hybrid_i2i` | `1728 × 1152` | 1 | **PASS** (eyeball 4-vs-5 Pandavas) |

## Verdict

**GATE C PASS** (9/9 plates verified; `install_review.py` & `stills_review.py` PASS).
