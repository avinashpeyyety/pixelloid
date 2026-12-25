# NEXT — shivaji

## Hard rules
- **Images only via SuperGrok consumer app** (Avinash's subscription, grok.com Imagine in a browser). **Never** the paid xAI API for images, never paid tools.
- **Narration: Orion ONLY** (Avinash 2026-11-02) — xAI Grok TTS voice `orion` via `tools/render_orion_voice.py` (`config/narrator.json`). xAI API credits are authorized for Orion narration only. No Kokoro/bm_george, macOS say, browser speech or default voice. If Orion is unavailable → `BLOCKED: awaiting Orion` here and the episode does not ship.
- **Pace: 1 new episode per week** (weekly Shivaji tick, Wednesdays).
- No image generation for an episode until Avinash approves its script; no animation until he approves the keyframe contact sheet.
- Kid-friendly: no gore, no blood, no shown death. Legend/tradition always labelled "legend says / the story goes".
- Palette per README; **no teal, no gold**. Monochrome line-art + selective color only.
- Draw-on reveal with local free tools (Python + ffmpeg). 3–4 min runtime.
- Do not publish (no `shivaji/index.html` card / media) until all reviews pass. Pushing to `main` deploys GitHub Pages.

## Orion remaster queue (do NOT remaster without Avinash's approval)
- [ ] **Ep01 Sinhagad** — published 2026-10-28 (f29a099) with **Kokoro-82M bm_george** (local, `tts_ep01.py`), not Orion. Remaster = `python3 tools/render_orion_voice.py episodes/01-sinhagad --force` (17 lines, ~2.4k chars) → rebuild with `build_ep01.py` (expects `audio/lineNN.wav`; convert or point it at mp3) → replace `media/ep01-sinhagad.mp4`. Queued 2026-11-04; awaiting approval.

## Now — Ep03 "Sindhudurg: The Fort in the Sea" (1664–1667) · shipped 2026-11-19
- [x] Topic chosen from Ep03 candidates (Sindhudurg sea fort 1664: zero combat/gore, coastal engineering, fits muted blue/earth/torch/saffron palette cleanly)
- [x] Script → `episodes/03-sindhudurg/script.md` (17 lines, 428 words, sources/legend notes)
- [x] Shot list → `episodes/03-sindhudurg/shot-list.md`; cast → `cast-sheet.json`
- [x] Character locks generated & saved: reused Ep01 `chars/shivaji.png` + locked `episodes/03-sindhudurg/chars/hiroji-indulkar.png` & `chars/konkan-mason.png`
- [x] **Orion: OK** — full narration rendered 2026-11-18 → `episodes/03-sindhudurg/audio/line01–17.mp3` (159.24 s total, ~2,553 chars, 24 kHz/mono/128k, no ID3; `config/pronounce.json` updated).
- [x] **Keyframes 17/17 complete** (`stills/shot01.png`–`shot17.png`) + `contact_sheet.jpg` approved 2026-11-19.
- [x] **Built & Published 2026-11-19** — `build_ep03.py` → `episodes/03-sindhudurg/media/ep03-sindhudurg.mp4` (200.34 s, 4808 frames, ~3:20) + `poster.jpg`; card added to `shivaji/index.html`.

## Previous — Ep02 "Escape from Agra" (1666) · tick 2026-11-04 · local build 2026-12-24 (awaiting Avinash approval)
- [x] Topic chosen from Ep02 candidates (Agra chosen over Pratapgad: no combat, most kid-friendly; Coronation 1674 kept for later)
- [x] Script draft → `episodes/02-escape-from-agra/script.md` (17 lines, 451 words, sources/legend notes) — **still awaiting Avinash's script review**
- [x] Shot list → `episodes/02-escape-from-agra/shot-list.md`; cast → `cast-sheet.json`
- [x] Character locks: reused Ep01 `chars/shivaji.png`, `chars/jijabai.png`; **4 new sheets generated** via SuperGrok consumer Imagine (`episodes/02-escape-from-agra/chars/{sambhaji,aurangzeb,hiroji,madari}.png`, `1792×1008`)
- [x] SuperGrok prompt pack → `episodes/02-escape-from-agra/keyframe-prompts.md` (4 char sheets + 17 keyframes)
- [x] **Keyframes 17/17 generated** via SuperGrok consumer Imagine (`episodes/02-escape-from-agra/stills/shot01.png`–`shot17.png`, `1792×1008`, graphite/sepia sketchbook + selective color, zero teal/gold, zero gore)
- [x] **Contact sheet built** → `episodes/02-escape-from-agra/contact_sheet.jpg` (21 tiles: 17 shots + 4 new char sheets) — **contact-sheet approval still pending with Avinash** (note: eyeball `Sh-09` which includes a right-side portrait inset of Shivaji)
- [x] **Orion: OK** — probe HTTP 200 (4.25 s), full narration rendered 2026-11-04 → `episodes/02-escape-from-agra/audio/line01–17.mp3` (163.2 s total, ~2,530 chars, 24 kHz/mono/128k, no ID3; locked — NOT re-rendered). Whisper listen-back: all lines match; "Jijabai" heard as "Gigiabai/Jija Bai" (whisper bias) — Avinash to confirm pronunciation. If he edits the script, re-render only changed lines (`--only lineNN.mp3 --force`).
- [x] **Local video + captions built** (2026-12-24, `build_ep02.py` + `make_captions.py 02`) → `episodes/02-escape-from-agra/media/ep02-escape-from-agra.mp4`, `media/poster.jpg`, `media/captions.vtt` (`run_episode.py 02`: READY, 6/6 gates PASS).
- [ ] **Publish pending Avinash's script review + contact-sheet approval** — NOT added to `shivaji/index.html` yet.

## Ep01 (shipped)
- Published 2026-10-28 (f29a099): `episodes/01-sinhagad/media/ep01-sinhagad.mp4`, card in `shivaji/index.html`, hub card in `/index.html`.
- Open from Ep01: Avinash's v1 review / pronunciation check never recorded; optional Grok Imagine motion swap for Sh-09/11/12.

## Later
- [ ] Ep 04 candidates: Coronation at Raigad (1674), Pratapgad (1659 — would need careful bloodless treatment of Afzal Khan), Torna — Shivaji's First Fort (1646, age 16)
