# Ep 03 — Sindhudurg: The Fort in the Sea · SuperGrok keyframe prompts

**Generate ONLY in SuperGrok consumer Imagine on grok.com (browser, Avinash's subscription). Never the paid xAI API for images.**

Workflow: (1) wait for Avinash's script approval; (2) generate the 2 new character sheets C-01..C-02 first and lock them; (3) for each shot, attach the listed reference images, paste the prompt, pick the best of the 4 variants, download, save as the exact target path; (4) build the contact sheet (`python3 shivaji/tools/contact_sheet.py <keyframe dir>`) and hand it to Avinash for review — **no animation until he approves**.

Reference locks from Ep01 (copied to the box): `/workspace/shivaji-refs/shivaji.png`. New locks once generated are also copied to `/workspace/shivaji-refs/`.

Style line appended to every prompt: _Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold._

Common suffix appended to every prompt: _pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9_

Size: 16:9 (1920×1080 or SuperGrok's 16:9 output). Character sheets: three views on one 16:9 sheet, like Ep01 `chars/*.png`.

## A. New character sheets (generate first)

### 1. C-01 · `hiroji-indulkar`
- Attach: `/workspace/shivaji-refs/shivaji.png` (style match only)
- Save to: `/workspace/shivaji-ep03-keyframes/chars/hiroji-indulkar.png` → after lock, copy to `/workspace/shivaji-refs/hiroji-indulkar.png` and repo `shivaji/episodes/03-sindhudurg/chars/hiroji-indulkar.png`
- Prompt:

```
Character sheet of Hiroji Indulkar, Shivaji Maharaj's master fort architect in his late forties (1664): calm, thoughtful craftsman with weathered kind eyes, neat grey-streaked moustache and short beard, modest folded Maratha pagadi turban, simple cotton angarkha with cloth sash, carrying a rolled parchment plan and wooden measuring compass; three views side by side (front full body, three-quarter full body, close-up face), plain background, warm steady expression. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 2. C-02 · `konkan-mason`
- Attach: `/workspace/shivaji-refs/shivaji.png` (style match only)
- Save to: `/workspace/shivaji-ep03-keyframes/chars/konkan-mason.png` → after lock, copy to `/workspace/shivaji-refs/konkan-mason.png` and repo `shivaji/episodes/03-sindhudurg/chars/konkan-mason.png`
- Prompt:

```
Character sheet of a cheerful Konkan master stonecutter and mason (~30 years old, 1664): sturdy sun-weathered build, bright friendly grin, short moustache, simple cotton head-wrap (rumal/pheta), sleeveless cotton vest or rolled-up plain kurta and tucked dhoti, barefoot, holding a wooden mallet and stone chisel; three views side by side (front full body, three-quarter full body, close-up face), plain background. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

## B. Keyframes (one per narration line)

### 3. Sh-01 (line 1)
- Attach: `/workspace/shivaji-refs/shivaji.png`
- Selective color: muted slate/moonlit blue (#34485E / #8DA3B8) on the sea horizon only
- Save to: `/workspace/shivaji-ep03-keyframes/shot01.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot01.png`
- Prompt:

```
Wide coastal view: Shivaji Maharaj (attached sheet) standing upright on the sandy Konkan shoreline in 1664 looking out across the wide Arabian Sea, breeze lifting the edge of his sash; two small wooden fishing boats resting on the beach in the background; big open sky. Selective color: muted moonlit slate-blue (#34485E and #8DA3B8) wash along the sea horizon only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 4. Sh-02 (line 2)
- Attach: (none — style only; optionally attach `/workspace/shivaji-refs/shivaji.png`)
- Selective color: muted leaf green (#7C8A5E) on distant hills and coastal palms only
- Save to: `/workspace/shivaji-ep03-keyframes/shot02.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot02.png`
- Prompt:

```
Wide landscape looking from a peaceful 17th-century Konkan fishing village of thatched huts and coconut palms toward tall Sahyadri hill forts silhouetted on ridges inland, calm sea edge on the left, gentle everyday village life. Selective color: muted leaf green (#7C8A5E) on the hills and coconut palms only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 5. Sh-03 (line 3)
- Attach: (none — style only)
- Selective color: deep and light moonlit blue (#34485E / #8DA3B8) on the ocean waves only
- Save to: `/workspace/shivaji-ep03-keyframes/shot03.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot03.png`
- Prompt:

```
Dramatic wide seascape: a lonely low rocky basalt island (Kurte island off Malvan) rising straight out of the Arabian Sea, tall white-crested waves crashing against dark jagged coastal rocks, seabirds circling overhead, empty wild rock before any fort exists. Selective color: deep and light moonlit slate-blue (#34485E and #8DA3B8) wash on the ocean waves only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 6. Sh-04 (line 4)
- Attach: `/workspace/shivaji-refs/shivaji.png`
- Selective color: muted earth (#9A8C74) on the rocky coastal headland only
- Save to: `/workspace/shivaji-ep03-keyframes/shot04.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot04.png`
- Prompt:

```
Medium-wide shot: Shivaji Maharaj (attached sheet) standing on a rocky Konkan cliff headland, pointing steadily across the sea spray toward the distant dark rocky island in the water; two Maratha companions in simple phetas listening attentively behind him; visionary, calm expression. Selective color: muted earth (#9A8C74) on the foreground headland rocks only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 7. Sh-05 (line 5)
- Attach: `/workspace/shivaji-refs/shivaji.png`, `/workspace/shivaji-refs/hiroji-indulkar.png`
- Selective color: muted earth (#9A8C74) on the beach sand and scroll edges only
- Save to: `/workspace/shivaji-ep03-keyframes/shot05.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot05.png`
- Prompt:

```
Shivaji Maharaj (attached sheet) and master architect Hiroji Indulkar (attached sheet) kneeling side by side on a quiet sandy Konkan beach, leaning over a large unrolled parchment sketch of a zigzag island fort held down at the corners by smooth sea pebbles; Hiroji pointing with a wooden compass, both focused and smiling gently. Selective color: muted earth (#9A8C74) wash on the warm sand only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 8. Sh-06 (line 6)
- Attach: `/workspace/shivaji-refs/konkan-mason.png`
- Selective color: light moonlit blue (#8DA3B8) on the sea water only
- Save to: `/workspace/shivaji-ep03-keyframes/shot06.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot06.png`
- Prompt:

```
Lively wide coastal scene: small wooden rowboats and barges crossing choppy water from the shore to the rocky island, loaded with dressed stone blocks, woven lime baskets, and ropes; Konkan mason (attached sheet) in the foreground boat raising a wooden mallet enthusiastically while sailors row; tiny silhouette figures working on the island rocks ahead. Selective color: light moonlit blue (#8DA3B8) on the sea water only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 9. Sh-07 (line 7)
- Attach: `/workspace/shivaji-refs/konkan-mason.png`, `/workspace/shivaji-refs/hiroji-indulkar.png`
- Selective color: torch orange (#D9772B) on the glowing furnace and poured molten lead stream only
- Save to: `/workspace/shivaji-ep03-keyframes/shot07.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot07.png`
- Prompt:

```
Close-up engineering scene on the rocky island shore: massive interlocking basalt stone foundation blocks fitted tightly together while two workers safely tilt a long-handled iron crucible to pour a bright stream of molten lead into the stone joints, Hiroji Indulkar (attached sheet) and Konkan mason (attached sheet) inspecting carefully beside a small clay furnace. Selective color: warm torch orange (#D9772B) glow on the furnace embers and molten stream only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 10. Sh-08 (line 8)
- Attach: `/workspace/shivaji-refs/shivaji.png`, `/workspace/shivaji-refs/konkan-mason.png`
- Selective color: muted earth (#9A8C74) on the shared basalt stone block only
- Save to: `/workspace/shivaji-ep03-keyframes/shot08.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot08.png`
- Prompt:

```
Storybook-framed tradition panel with a delicate hand-drawn ink border: Shivaji Maharaj (attached sheet) with his angarkha sleeves rolled up, smiling warmly as he helps the Konkan mason (attached sheet) carry a heavy cut stone block along a wooden ramp onto the rising fort wall; teamwork and joy, gentle comic warmth. Selective color: muted earth (#9A8C74) on the cut stone block only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 11. Sh-09 (line 9)
- Attach: `/workspace/shivaji-refs/hiroji-indulkar.png`
- Selective color: muted earth (#9A8C74) on the overlapping curved stone bastions only
- Save to: `/workspace/shivaji-ep03-keyframes/shot09.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot09.png`
- Prompt:

```
Clever three-quarter elevated architectural view of Sindhudurg's concealed sea entrance: two tall curved stone bastions overlapping like folded hands so the narrow wooden fort gate is completely tucked away sideways out of sight from the open ocean; Hiroji Indulkar (attached sheet) standing proudly on the parapet while a small sailing ship passes far out at sea, unable to see the hidden door. Selective color: muted earth (#9A8C74) wash on the overlapping curved bastions only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 12. Sh-10 (line 10)
- Attach: `/workspace/shivaji-refs/konkan-mason.png`
- Selective color: deep moonlit blue (#34485E) wash across the dramatic monsoon rain clouds only
- Save to: `/workspace/shivaji-ep03-keyframes/shot10.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot10.png`
- Prompt:

```
Wide atmospheric scene: heavy Konkan monsoon clouds and slanting rain sweeping across the island as tall zigzag basalt fort walls and round bastions rise steadily around the rocky coastline; small silhouetted builders in traditional woven-leaf rain hoods (irle) securing stone blocks bravely as sea spray splashes below. Selective color: deep moonlit slate-blue (#34485E) wash in the monsoon sky only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 13. Sh-11 (line 11)
- Attach: `/workspace/shivaji-refs/konkan-mason.png`, `/workspace/shivaji-refs/hiroji-indulkar.png`
- Selective color: light moonlit blue (#8DA3B8) on the surrounding endless sea only
- Save to: `/workspace/shivaji-ep03-keyframes/shot11.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot11.png`
- Prompt:

```
Medium shot on the stone fort wall: the Konkan mason (attached sheet) holding an empty terracotta water pot with a puzzled expression, turning to Hiroji Indulkar (attached sheet) as endless salty ocean stretches out in every direction behind them; thoughtful curiosity, gentle storytelling mood. Selective color: light moonlit blue (#8DA3B8) on the surrounding ocean only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 14. Sh-12 (line 12)
- Attach: `/workspace/shivaji-refs/konkan-mason.png`
- Selective color: light moonlit blue (#8DA3B8) on the sparkling fresh well water only
- Save to: `/workspace/shivaji-ep03-keyframes/shot12.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot12.png`
- Prompt:

```
Sunny courtyard inside the stone fort walls with three neat circular stone-rimmed wells visible in perspective; in the foreground, the Konkan mason (attached sheet) and a young helper pull up a brimming terracotta pot of clear fresh spring water on a rope, joyful smiles, splashing cool droplets, coconut palm fronds peeking over the wall. Selective color: light moonlit blue (#8DA3B8) on the fresh water and droplets only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 15. Sh-13 (line 13)
- Attach: `/workspace/shivaji-refs/shivaji.png`
- Selective color: muted earth (#9A8C74) on the smooth wet lime plaster impression only
- Save to: `/workspace/shivaji-ep03-keyframes/shot13.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot13.png`
- Prompt:

```
Storybook-framed tradition panel with a delicate hand-drawn ink border: close-up of a quiet stone ledge near the fort wall showing a clear handprint and a footprint gently pressed into smooth drying lime plaster, while Shivaji Maharaj (attached sheet) steps back beside it with a soft, warm smile; peaceful, reverent, kid-friendly detail. Selective color: muted earth (#9A8C74) on the lime plaster block only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 16. Sh-14 (line 14)
- Attach: `/workspace/shivaji-refs/shivaji.png`, `/workspace/shivaji-refs/hiroji-indulkar.png`
- Selective color: saffron Bhagwa (#E8892F) on the fluttering flag only
- Save to: `/workspace/shivaji-ep03-keyframes/shot14.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot14.png`
- Prompt:

```
Triumphant wide view of the completed Sindhudurg island fort in 1667, its long zigzag stone walls and bastions encircling the rocky island in the Arabian Sea; on the main bastion, Shivaji Maharaj (attached sheet) and Hiroji Indulkar (attached sheet) look up proudly as a tall double-tailed saffron Bhagwa flag snaps boldly in the sea wind. Selective color: saffron Bhagwa (#E8892F) on the flag only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 17. Sh-15 (line 15)
- Attach: (none — style only)
- Selective color: saffron Bhagwa (#E8892F) on small ship pennants + light moonlit blue (#8DA3B8) on the sea wake only
- Save to: `/workspace/shivaji-ep03-keyframes/shot15.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot15.png`
- Prompt:

```
Dynamic nautical sketch: three swift 17th-century Maratha coastal ships (galbats and gurabs) with crisp triangular lateen sails and curved prows gliding gracefully across the waves past the distant stone walls of Sindhudurg fort, playful sea spray curling off their bows like dolphins; peaceful patrol, no cannons firing. Selective color: saffron (#E8892F) on the small mast pennants and light moonlit blue (#8DA3B8) on the sea wakes only; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 18. Sh-16 (line 16)
- Attach: (none — style only)
- Selective color: deep & light moonlit blue (#34485E / #8DA3B8) on the twilight sea + tiny torch orange (#D9772B) lantern glow on the bastion
- Save to: `/workspace/shivaji-ep03-keyframes/shot16.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot16.png`
- Prompt:

```
Timeless wide twilight seascape: Sindhudurg fort silhouetted serenely against a moonlit sky centuries later, rolling Arabian Sea swells crashing cleanly against the ancient sturdy basalt walls, a single warm lantern glowing on the main bastion, crescent moon above. Selective color: deep and light moonlit blue (#34485E and #8DA3B8) on the twilight sea and sky, plus a tiny torch orange (#D9772B) lantern glow; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```

### 19. Sh-17 (line 17)
- Attach: `/workspace/shivaji-refs/shivaji.png`, `/workspace/shivaji-refs/hiroji-indulkar.png`, `/workspace/shivaji-refs/konkan-mason.png`
- Selective color: saffron Bhagwa (#E8892F) on the flag + muted earth (#9A8C74) on the seawall
- Save to: `/workspace/shivaji-ep03-keyframes/shot17.png` → repo `shivaji/episodes/03-sindhudurg/stills/shot17.png`
- Prompt:

```
Warm closing scene on Sindhudurg's sunlit seawall: Shivaji Maharaj (attached sheet), master architect Hiroji Indulkar (attached sheet), and the Konkan mason (attached sheet) standing together smiling out toward the horizon, a wooden mallet and rolled scroll resting on the parapet, the saffron Bhagwa flag waving gently above them, calm sea and wide sky behind. Selective color: saffron (#E8892F) on the flag and muted earth (#9A8C74) on the stone parapet; everything else uncoloured graphite and sepia. Same hand-drawn graphite and sepia-ink style as the attached reference sheet(s); warm off-white sketchbook paper (#F4EEDF) with faint grain; confident single strokes; max 3 main characters; no blood, no weapons drawn; no teal, no gold. pencil and ink line art, children's book sketch, warm off-white paper, light cross-hatching, mostly monochrome, no text, kind expressions, 16:9
```
