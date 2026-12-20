# Pixelloid Epic Chronicles — Production Pipeline Specification

**Repository:** `/Users/avinashpeyyety/Library/CloudStorage/OneDrive-Personal/ai-projects/pixelloid` (`origin: https://github.com/avinashpeyyety/pixelloid.git`)  
**Nomad Offline Studio Mirror:** `/Users/avinashpeyyety/Nomad/apps/pixelloid/`  
**Series Covered:**
1. **Pipeline 1 (Cinematic Painted Plates):** *Mahabharata* (`mahabharata/`) & *Markandeya Purana* (`markandeya/`)
2. **Pipeline 2 (Sketchbook Draw-On Chronicle):** *Chhatrapati Shivaji Maharaj* (`shivaji/`)

---

## 1. Pipeline 1 — Mahabharata & Markandeya Purana (2K Locked Plates)

### 1.1 Canonical Visual Fidelity Standard (GrokBot / AGY Parity)
- **Plate Resolution & Encoding:** Exact `3:2` landscape **`1728 × 1152`** (`1.99 MP`), `JPEG quality=94, subsampling=0 (4:4:4), optimize=True, progressive=True` (~850–1,150 KB/plate).
- **Native Render Size:** Request `aspectRatio: "3:2", imageSize: "2K"` (`2528 × 1696` native) and Lanczos-downscale cleanly to `1728 × 1152` — **never** default to 1K (`1264 × 848`), which loses ~46% pixels and ~70% file detail.
- **Episode Card Thumbnails:** Center-crop `3:2` poster (`1728 × 1152`) to `16:9` → `thumb.jpg` (`640 × 360`, q=90), `thumb@2x.jpg` (`1280 × 720`, q=90), `thumb@2x.webp` (`1280 × 720`, q=88).
- **Art Direction & Frame:** Premium Amar Chitra painted-comic gouache with crisp dark ink linework, engraved armor, warm classical lighting, and the **carved warm brown wood-and-lotus cartouche border** integrated edge-to-edge (zero white/orange sidebars, zero text/watermarks, zero blood/gore/skulls).

### 1.2 Per-Plate Visual Lock Architecture (`stills/_locks/`)
- **Strict Rule — Never Attach Finished Plates:** Only copy forward clean character locks, group locks, scene masters, and style/frame masters into `episodes/<ep>/stills/_locks/`:
  - *Mahabharata:* `krishna.jpg` (Ep 04 lock — ALWAYS Ref 1 when Krishna appears), `pandavas24.jpg` (5-brother group lock for 6–7 figure beats), `yudhishthira.jpg`, `arjuna.jpg`, `bhima.jpg`, `nakula_sahadeva.jpg`, `bhishma.jpg`, `kuru24-master.jpg`, `field-master.jpg`.
  - *Markandeya Purana:* `field-master.jpg` (style/frame only), `vishnu02-master.jpg` (exported from `plate-ocean.jpg` for cosmic-ocean continuity), and — **strictly on hermitage beats only** — `ashram01-master.jpg`, `medhas.jpg`, `suratha.jpg`, `samadhi.jpg`.
- **Single-Pass Multi-Reference Rendering (`mode: "locked_2k"`):**
  - Tool: `mahabharata/tools/render_plates_dual.py` & `markandeya/tools/render_plates_dual.py` (parity copy).
  - Feeds **only** the per-plate ordered `_locks/` + per-plate `scene`, `expected_people_count`, and `forbid` list directly into a single 2K multi-ref render pass — eliminating two-pass un-locked repaint softening and cross-scene character bleed.
  - Optional `mode: "dual"` (Stage 1 Grok Imagine 2.0 → Stage 2 Gemini 2K lock) remains supported if opted in per manifest.
  - Consumer Imagine path (`tools/import_consumer_stills.py`) remains fully compatible for SuperGrok consumer batches.

### 1.3 Mandatory QA Gates & Episode Artifacts
Every shipped episode passes:
1. **Gate B (Script / Logic / Bible):** `script.js` (9 beats, Ken Burns zoom/pan, source citations, raga preset), `dual-manifest.json` (per-plate refs, cast, `expected_people_count`, `forbid`), and `tools/logic_review.py` + `tools/dialogue_review.py`.
2. **Gate C (Visual Continuity Audit → `logic-reviews/RR-gateC-visual.md`):** Automated + visual check verifying:
   - Exact figure count (`expected_people_count` vs `observed_people_count`)
   - Required cast fidelity vs `_locks/` & **zero forbidden character bleed**
   - Anatomy (strictly 2 arms per mortal/Krishna/Pandavas/asuras; 4 arms on Lord Vishnu where specified)
   - Formless Mahamaya rule in *Markandeya* (pure golden lotus radiance, never humanoid)
   - Full edge-to-edge carved lotus-wood border, zero gore/blood/skulls/text
   - Up to 2 automatic defect-targeted re-renders on fail.
3. **Gate D (Install & Player Verification):** `tools/install_review.py episodes/<ep>` + `tools/stills_review.py` + `tools/retime_beats.py`.

### 1.4 Voice Narration & Ambient Raga Audio
- **Voice Lock:** **Orion-only** via xAI Grok TTS (`tools/render_orion_voice.py`, `config/narrator.json`, `config/pronounce.json`) → `audio/orion-00.mp3 .. orion-08.mp3`, MP3 **`24 kHz / 128 kbps / mono / no ID3`**.
- **Music:** Zero external audio files — procedural offline WebAudio raga synthesizer (`js/main.js` `RAGA_PRESETS`: e.g., Bhimpalasi, Bhairav, Durga, Bhairavi, Puriya Dhanashri), ducked cleanly under Orion narration.
- **Video Export:** `tools/export_video.py` renders vertical/landscape MP4s cleanly from the canonical plates + Orion audio.

---

## 2. Pipeline 2 — Chhatrapati Shivaji Maharaj (Draw-On Chronicle)

- **Format:** Illustrated sketchbook draw-on animation (`shivaji/episodes/01-sinhagad`, `02-escape-from-agra`, `03-sindhudurg`) with Swarajya Timeline, WebVTT captions, Sketchbook Field Notes, and Cast Gallery.
- **Narration:** Orion-only TTS via `shivaji/tools/render_orion_voice.py` (`config/narrator.json`, `config/pronounce.json`), `line01..NN.mp3`.
- **Assembly & Tooling (`shivaji/tools/`):**
  - `build_episode.py` / `assemble.py` / `render_ep.py` — frame assembly & draw-on animation builder
  - `contact_sheet.py` — visual review contact sheets
  - `make_captions.py` — synchronized WebVTT captions
  - `export_short.py` — vertical Shorts export
  - `run_episode.py` — unified gate checker (zero-gore regex, Orion voice lock, stills, audio, captions).

---

## 3. Current Episode Status (2026-12-20)
- **Pipeline 1 v2 Upgrade Committed Locally:** `pixelloid` `main` commit `a7338f2` (synced to `~/Nomad/apps/pixelloid/`, held locally until remaining 6 plates finish before pushing to GitHub).
- **Re-Rendered at Canonical `1728 × 1152` (`12 / 18` done):**
  - *Mahabharata Ep 25 (`25-northern-sun`):* **8 / 9 done** (`winter`, `return`, `question`, `names`, `blessing`, `farewell`, `counsel`, `ganga`); **1 remaining:** `plate-ascent.jpg`.
  - *Markandeya Ep 02 (`02-madhu-kaitabha`):* **4 / 9 done** (`ocean` + exported `_locks/vishnu02-master.jpg`, `asuras`, `prayer`, `hymn`); **5 remaining:** `plate-lotus.jpg`, `plate-light.jpg`, `plate-contest.jpg`, `plate-boon.jpg`, `plate-dawn.jpg`.
- **Blocker for final 6 plates:** Standalone `GEMINI_API_KEY` returned `HTTP 402 Payment Required` on 2K; built-in Nano Banana hit its 5-hour capacity window after 12 plates. Ready to complete the final 6 plates and push `pixelloid` once quota resets or `GEMINI_API_KEY` credits are topped up.


---

## 7. v2.1 Upgrade — SuperGrok Oil-Realism + Carved Teakwood Lotus Frame (`supergrok_oil_2k`)

**Audit Finding (Ep 05 / 06 / 15 / 24 & Markandeya Ep 01 vs. Nano Banana-only Ep 25 & Ep 02):**
1. **Native Resolution:** Built-in Nano Banana outputs `1248×832` (upscaled to `1728×1152`, softening fine texture), whereas **SuperGrok (`grok.com/imagine`)** renders **true native `1728×1152`** (`1.05–1.18 MB`).
2. **Carved Teakwood Lotus Frame:** Every Ep 05 / 06 / 15 / 24 / Markandeya Ep 01 plate shares the pixel-identical carved teakwood lotus border (`12.8%` frame area). Removing `"FORBID: borders"` and keeping the deterministic extracted frame asset (`mahabharata/tools/teak-lotus-frame.png` and `markandeya/tools/teak-lotus-frame.png`) guarantees 100% series-wide visual continuity.
3. **Style Lock (`OIL_STYLE_LOCK`):** Replace `"gouache & ink"` (which causes comic ink outlines and flatter lighting) with **luminous classical Indian Raja Ravi Varma oil-painted chiaroscuro realism**, volumetric golden-hour rim lighting, atmospheric mist, lifelike anatomy, zero dark ink outlines, and tighter heroic camera staging.
4. **2-Stage Hybrid Routing (`stage_mode` in `dual-manifest.json`):**
   - `supergrok_direct` (1–4 figures): Render directly on **SuperGrok (`grok.com/imagine`)** using consumer SuperGrok credits (zero extra `XAI_API_KEY` API spend) + `_locks/` references, ingest via `import_consumer_stills.py`.
   - `hybrid_i2i` (5+ figures, e.g. `plate-ascent.jpg` with all 5 Pandavas + Krishna + Bhishma): Use Nano Banana strictly as **Stage-1 composition/count lock**, then paint the final native `1728×1152` oil plate in **SuperGrok image-to-image** (and composite `teak-lotus-frame.png` if needed) so both cast accuracy AND museum-plate aura are 100% preserved.
