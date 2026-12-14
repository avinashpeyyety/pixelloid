# NEXT — markandeya (pixelloid)

## Hard rules (Avinash, 2026-11-02 / 2026-11-03)
- **Pace: 1 episode per week, maximum.** One Markandeya episode ships per Mon–Sun week. If one has already shipped this week, the run does no episode work and stops. Extra episodes only when Avinash asks.
- **Narration: Orion ONLY.** Every episode is narrated by xAI Grok TTS voice `orion` via `tools/render_orion_voice.py` (xAI API credits are authorized for Orion narration only). **No fallback voice of any kind** — no Kokoro / bm_george, no macOS say, no browser speech, no default voice. If Orion is unavailable (unknown voice, auth error, out of credits, 4xx/5xx), write `BLOCKED: awaiting Orion` with the exact error under **Now**, flag the episode, and do not ship it.
- **Images (Dual-Engine Pipeline):** `tools/render_plates_dual.py <dual-manifest.json>` combines **Stage 1 Grok Imagine 2.0** (warm painterly 3:2 storybook gouache composition) + **Stage 2 Gemini 3 Pro** (reference-locked to Ep 01 masters for the exact carved lotus-wood cartouche border, character locks, and zero-gore rules) + **Stage 3 Gemini 3.1 Flash Lite** visual QA. Prompt packs can still be imported via `tools/import_consumer_stills.py`.
- **Remasters only with Avinash's approval.** Never re-voice, re-plate or retime a shipped episode without a ticket from Avinash naming it. Re-renders reuse the existing `audio/*.mp3`.
- **Family-friendly and devotional.** No blood, gore, severed heads, skulls or corpses — ever (see `docs/CHARACTER_LOCKS.md`). Exactly two arms on every human; the Devi's ten arms are the only multi-arm figure besides the gods named in the locks.
- **Story order.** Devi Mahatmyam in canonical order (`docs/EPISODE_PLAN.md`). Don't skip ahead.
- **Unpublished until gates pass.** An episode's registry `status` stays `planned` (renders "Coming soon", no link) until GATE C (`stills_review --require` + `RR-gateC-visual.md`) and GATE D install PASS. Do not touch `mahabharata/` or `shivaji/` from Markandeya work.

## Now
- [x] **Ep 01 *The King and the Merchant*** — shipped & **LIVE** (`2026-11-03`, `js/episodes.js` `status: "live"`, `suratha.jpg` fixed, GATE C + install PASS, Orion narration `orion-00…08`, raga *Puriya Dhanashri*).
- [x] **Ep 02 *Madhu and Kaitabha*** — shipped & **LIVE** (`2026-12-08`, `js/episodes.js` `status: "live"`, 9 plates + poster + thumbs, Orion narration `orion-00…08`, 111s, raga *Malkauns*, formless Yoga-nidra light, zero gore).
- [ ] **Ep 03 *The Light of the Gods*** — next weekly sprint (first appearance of the Devi in form; raga *Durga*).
- [ ] Pipeline tools added (`run_episode.py`, `retime_beats.py`, `optimize_stills.py`, `export_video.py`, `tools/tests/`).

## Done
- [x] 2026-11-03 Series scaffold + Ep 01 *The King and the Merchant* shipped live (1728×1152, Orion narration, raga Puriya Dhanashri)
