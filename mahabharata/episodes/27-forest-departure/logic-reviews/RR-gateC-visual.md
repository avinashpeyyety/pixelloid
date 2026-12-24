# Logic Review — Mahabharata Ep 27 *The Forest Departure* — GATE C (Visual)

**Status:** **PASS**  
**Date:** 2026-12-24  
**Pipeline:** Pixelloid v2.2.1 (`supergrok_oil_2k` — native `1728 × 1152` SuperGrok oil-realism + carved teakwood lotus border)  
**Approval:** All 9/9 installed plates visually reviewed and approved by Avinash (2026-12-24).

## Source & Lock Hygiene

- **Source:** Native `1728 × 1152` SuperGrok raw JPEGs archived in `_inbox/mahabharata/27-forest-departure/` (`grok-urls-manifest.json` + 9 plates) and installed into `episodes/27-forest-departure/stills/`.
- **Poster & Thumbs:** `poster.jpg` (`1728 × 1152`, copied from `plate-walk.jpg`), `thumb.jpg` (`640 × 360`), `thumb@2x.jpg` (`1280 × 720`), `thumb@2x.webp` (`1280 × 720`).
- **Locks (`stills/_locks/`):** `oil-style-master.jpg` (`1728 × 1152`), `yudhishthira.jpg` (`1728 × 1152`), `pandavas24.jpg` (`1728 × 1152`), `gandhari.jpg` (`1728 × 1152`), `kunti.jpg` (`1728 × 1152`), `field-master.jpg` (`1536 × 1024`). Pure-oil lock hygiene maintained (zero comic-ink contamination).
- **Retries:** `plate-ashram.jpg` regenerated once (**retry 1**); all other 8 plates passed on initial generation.

## Automated Gate Checks

```bash
cd mahabharata
python3 tools/install_review.py episodes/27-forest-departure          # PASS
python3 tools/stills_review.py episodes/27-forest-departure --require # PASS (16 jpegs, bar 1536x1024 3:2)
```

## Canvas & Visual Continuity Checks

| Check | Result | Notes |
|-------|--------|-------|
| Native resolution (`MIN_SOURCE_WIDTH >= 1536`, 3:2) | **PASS** | All 9 plates + poster native `1728 × 1152` (~868 KB – 1.09 MB) |
| Carved warm brown teakwood-and-lotus border | **PASS** | Integrated edge-to-edge on all 9 plates, zero white/orange sidebars |
| Oil-realism style (`OIL_STYLE_LOCK`) | **PASS** | Classical Raja Ravi Varma oil chiaroscuro, zero black comic outlines |
| Cast fidelity & figure count | **PASS** | Gandhari consistently blindfolded; Dhritarashtra aged and blind with white beard; Kunti, Vidura, Yudhishthira, and the Five Pandavas match `_locks/` |
| Anatomy | **PASS** | Strictly 2 arms and 2 hands per person across all 9 plates |
| Family-friendly / zero gore / zero text | **PASS** | Zero blood, gore, skulls, text, or watermarks |

## Per-Plate Audit

| Plate | Beat | Stage Mode | Dimensions | Bytes | Retries | Verdict |
|-------|------|------------|------------|-------|---------|---------|
| `plate-fifteen.jpg` | 00 (`fifteen`) | `supergrok_direct` | `1728 × 1152` | 925,473 | 0 | **PASS** |
| `plate-asking.jpg` | 01 (`asking`) | `supergrok_direct` | `1728 × 1152` | 899,903 | 0 | **PASS** |
| `plate-kunti.jpg` | 02 (`kunti`) | `supergrok_direct` | `1728 × 1152` | 924,478 | 0 | **PASS** |
| `plate-walk.jpg` | 03 (`walk`, poster) | `hybrid_i2i` | `1728 × 1152` | 930,119 | 0 | **PASS** |
| `plate-ashram.jpg` | 04 (`ashram`) | `supergrok_direct` | `1728 × 1152` | 1,085,044 | 1 | **PASS** |
| `plate-visit.jpg` | 05 (`visit`) | `hybrid_i2i` | `1728 × 1152` | 932,392 | 0 | **PASS** |
| `plate-vidura.jpg` | 06 (`vidura`) | `supergrok_direct` | `1728 × 1152` | 966,021 | 0 | **PASS** |
| `plate-ganga.jpg` | 07 (`ganga`) | `hybrid_i2i` | `1728 × 1152` | 868,882 | 0 | **PASS** |
| `plate-dawn.jpg` | 08 (`dawn`) | `supergrok_direct` | `1728 × 1152` | 933,864 | 0 | **PASS** |

## Verdict

**GATE C PASS** (9/9 plates approved; `install_review.py` & `stills_review.py` PASS).
