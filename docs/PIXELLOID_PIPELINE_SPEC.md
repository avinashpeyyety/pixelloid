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

## 3. Current Episode Status (2026-12-20 — v2.2 Complete)
- **Pipeline 1 v2.2 SuperGrok Oil-Realism (`supergrok_oil_2k`) Complete:**
  - *Mahabharata Ep 25 (`25-northern-sun`):* **9 / 9 native `1728 × 1152` SuperGrok raw JPEGs** (`winter`, `return`, `question`, `names`, `blessing`, `farewell`, `counsel`, `ascent`, `ganga`) + refreshed `poster.jpg` & 16:9 thumbs — `install_review.py` **PASS**.
  - *Markandeya Ep 02 (`02-madhu-kaitabha`):* **9 / 9 native `1728 × 1152` SuperGrok raw JPEGs** (`ocean`, `lotus`, `asuras`, `prayer`, `hymn`, `light`, `contest`, `boon` with carved teakwood lotus frame, `dawn`) + pure-oil `_locks/vishnu02-master.jpg` (replaced old Nano Banana lock) + refreshed `poster.jpg` & 16:9 thumbs — `install_review.py` **PASS**.
  - Zero extra xAI API credits used (100% consumer SuperGrok session + raw `assets.grok.com` native JPEGs).


---

## 7. v2.1 Upgrade — SuperGrok Oil-Realism + Carved Teakwood Lotus Frame (`supergrok_oil_2k`)

**Audit Finding (Ep 05 / 06 / 15 / 24 & Markandeya Ep 01 vs. Nano Banana-only Ep 25 & Ep 02):**
1. **Native Resolution:** Built-in Nano Banana outputs `1248×832` (upscaled to `1728×1152`, softening fine texture), whereas **SuperGrok (`grok.com/imagine`)** renders **true native `1728×1152`** (`1.05–1.18 MB`).
2. **Carved Teakwood Lotus Frame:** Every Ep 05 / 06 / 15 / 24 / Markandeya Ep 01 plate shares the pixel-identical carved teakwood lotus border (`12.8%` frame area). Removing `"FORBID: borders"` and keeping the deterministic extracted frame asset (`mahabharata/tools/teak-lotus-frame.png` and `markandeya/tools/teak-lotus-frame.png`) guarantees 100% series-wide visual continuity.
3. **Style Lock (`OIL_STYLE_LOCK`):** Replace `"gouache & ink"` (which causes comic ink outlines and flatter lighting) with **luminous classical Indian Raja Ravi Varma oil-painted chiaroscuro realism**, volumetric golden-hour rim lighting, atmospheric mist, lifelike anatomy, zero dark ink outlines, and tighter heroic camera staging.
4. **2-Stage Hybrid Routing (`stage_mode` in `dual-manifest.json`):**
   - `supergrok_direct` (1–4 figures): Render directly on **SuperGrok (`grok.com/imagine`)** using consumer SuperGrok credits (zero extra `XAI_API_KEY` API spend) + `_locks/` references, ingest via `import_consumer_stills.py`.
   - `hybrid_i2i` (5+ figures, e.g. `plate-ascent.jpg` with all 5 Pandavas + Krishna + Bhishma): Use Nano Banana strictly as **Stage-1 composition/count lock**, then paint the final native `1728×1152` oil plate in **SuperGrok image-to-image** (and composite `teak-lotus-frame.png` if needed) so both cast accuracy AND museum-plate aura are 100% preserved.

---

## 8. v2.2 Hard Gates — Native Source Resolution & Pure-Oil Lock Hygiene

1. **Mandatory Source-Resolution Gate (`MIN_SOURCE_WIDTH >= 1536`, Raw Asset Download Only):**
   - **Never** ingest browser viewport screenshots (which cap at `1024 × 682` and blur when upscaled 1.7× to `1728 × 1152`).
   - Always download the raw native `assets.grok.com/.../image.jpg` bytes (`1728 × 1152`, ~780 KB – 1.1 MB) from the authenticated SuperGrok session and install directly with zero unnecessary re-compression.
   - Any candidate source image with `width < 1536` must be rejected prior to install.
2. **Pure-Oil `_locks/` Hygiene (Zero Nano Banana Comic-Ink Contamination):**
   - **Never** seed a SuperGrok `_locks/` style or scene master (such as `vishnu02-master.jpg`) from a Nano Banana 1K plate — SuperGrok faithfully reproduces any black comic ink outlines present in the reference image.
   - Always anchor the opening master plate on a verified pure-SuperGrok oil plate (e.g., Ep 05 `plate-answers.jpg`), then promote that clean native `1728 × 1152` SuperGrok render into `_locks/` for downstream continuity beats.

### 8.3 AGY ↔ GrokBot Raw-Asset Relay Protocol (v2.2.1 — Edge Download Handoff)

Because AGY's built-in browser sandbox blocks saving raw binary `blob:` downloads from `grok.com` and caps viewport screenshots at `1024 × 682` (while `assets.grok.com` returns `HTTP 403` without the user's authenticated SuperGrok session), raw full-resolution ingestion uses the following relay:

1. **AGY Generate & Visual QA:** AGY generates plates on SuperGrok, visually verifies composition/style/border, and emits a JSON download manifest:
   ```json
   {
     "series": "mahabharata | markandeya",
     "episode": "25-northern-sun",
     "drop_dir": "/Users/avinashpeyyety/Library/CloudStorage/OneDrive-Personal/ai-projects/pixelloid/_inbox/<series>/<episode>/",
     "min_width": 1536,
     "plates": [
       { "filename": "plate-winter.jpg", "url": "https://assets.grok.com/users/.../image.jpg" }
     ]
   }
   ```
2. **AGY → GrokBot Relay:** AGY emails the manifest to GrokBot (`avinashpeyyety-5vzwxa@mail.grokbot.com`) requesting authenticated Edge downloads on Mac.
3. **GrokBot Edge Download & Handoff:** GrokBot fetches each raw native `1728 × 1152` JPEG via the user's signed-in Edge session, writes them into `drop_dir` (or `~/Downloads/pixelloid-raw/`), and replies confirming `N/N` files landed.
4. **AGY Ingest, QA & Ship:** AGY verifies `width >= 1536` on every file, installs directly into `episodes/<ep>/stills/` (compositing `teak-lotus-frame.png` if needed), refreshes `poster.jpg` & 16:9 thumbs, runs `install_review.py`, syncs Nomad (`--exclude='*.html'` + `offline_audit.py`), and pushes to GitHub `origin/main`.
5. **Fallback (if Edge relay is unavailable):** AGY outputs a 1-shot authenticated `fetch()` DevTools console snippet for the user to paste once on `grok.com` in Edge, saving all native JPEGs to `~/Downloads/` in ~10 seconds.

---

## 9. Unified Pipeline Orchestrator + Per-Segment Templates (`tools/pixelloid_pipeline.py`)

To iterate cleanly across all four Pixelloid segments without flattening their distinct visual/audio templates, a shared top-level orchestrator (`tools/pixelloid_pipeline.py`, stdlib Python 3 only) reads a declarative segment registry (`tools/segments.json`) and exposes one uniform CLI for every segment.

### 9.1 Segment Registry (`tools/segments.json`)

| Segment ID | Series | Repo & Path | Unique Template (Never Flattened) | Delegated Tools |
|---|---|---|---|---|
| `mahabharata` | **Bharata** (*Mahabharata*) | `pixelloid/mahabharata` | `oil_painted_2k_teak_lotus` — 1728×1152 (3:2) oil plates, carved teakwood lotus border, Orion narration + WebAudio raga | `install_review.py`, `stills_review.py`, `logic_review.py`, `run_episode.py` |
| `markandeya` | **Purana** (*Markandeya Purana*) | `pixelloid/markandeya` | `oil_painted_2k_teak_lotus` — 1728×1152 (3:2) oil plates, carved teakwood lotus border, devotional zero-gore, Orion + WebAudio raga | `install_review.py`, `stills_review.py`, `logic_review.py`, `run_episode.py` |
| `shivaji` | **Shivaji** (*Chhatrapati Shivaji Maharaj*) | `pixelloid/shivaji` | `sketchbook_draw_on_chronicle` — sketchbook draw-on animation, monochrome ink + selective color (no teal/gold), MP4 + WebVTT | `run_episode.py`, `build_episode.py`, `make_captions.py` |
| `chacha` | **Chacha** (*Chacha Chaudhary*) | `../pixelloid-kids/chacha-chaudhary` | `kids_comic_strip_json_player` — 1980s Diamond Comics 16:9 panels, overlay speech bubbles, JSON segment loader + `player.js` | `verify_panels.py` + deterministic 16:9 / `cast-locks.json` checks |

### 9.2 Shared Stages vs. Segment-Specific Internals

- **Shared CLI (`tools/pixelloid_pipeline.py`):**
  ```bash
  python3 tools/pixelloid_pipeline.py <status|plan|validate|build|install|sync-nomad> \
    [--segment <name>|--all] [--episode <slug>] [--all-episodes] [--dry-run|--apply] [--json]
  ```
  - `status` / `plan`: lists shipped episodes, identifies the next episode number/slug, displays each segment's template and required gates, and checks Nomad mirror presence.
  - `validate`: strictly read-only (never writes files); runs stdlib structural/resolution checks and delegates to each segment's own review scripts.
  - `build` / `install`: delegates to each segment's own builder/installer (`--dry-run` by default; requires `--apply` to execute mutating steps).
  - `sync-nomad`: `rsync`s each segment to `~/Nomad/apps/pixelloid/<seg>` (or `~/Nomad/apps/pixelloid-kids/chacha-chaudhary` for Chacha) and runs `~/Nomad/shared/offline_audit.py` (`--dry-run` by default; requires `--apply`).
- **What Stays Segment-Specific:** Every segment owns its own art direction, aspect ratio, border/frame treatment, audio/narration engine, player HTML/JS/CSS, and QA gate scripts. The orchestrator never converts or merges segment formats.

### 9.3 Standing Iteration Rule ("iterate on pixelloid")

- **"iterate on pixelloid"** means: add **1 new episode** to each of **Bharata** (`mahabharata`), **Purana** (`markandeya`), **Shivaji** (`shivaji`), and **Chacha** (`../pixelloid-kids/chacha-chaudhary`) via the AGY CLI (`agy --model gemini-4-neon-medium`) using this shared pipeline (`plan` → author/render per segment template → `validate --all` → `build --all --apply` → `sync-nomad --all --apply`).
- Always preserve shipped episode media and locked Orion narration audio; images are generated via consumer SuperGrok in the browser (never paid xAI image APIs).
