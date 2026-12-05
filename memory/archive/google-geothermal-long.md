---
name: google-geothermal-long
description: 2026-11-02 ~10 min 16:9 long-form "Google × Fervo geothermal" in the Cleo Abram (What If You Just Keep Digging) flat-2D cutaway style; new kits/cutaway; Russell phonon voice; style test stage
metadata:
  type: project
---
2026-11-02 started; plan ~/.claude/plans/lets-plan-to-work-nifty-neumann.md. Builds on [[google-geothermal-short]].

**User decisions**
- Angle: Google powering data centers + what geothermal is + how efficient + how much the world uses, NOT a pure dig journey.
- Look: the ref's theme/components "precisely"; ref = input/google-geothermal-long/ref (Cleo Abram).
- Audio: soft calm music bed; real evidence cut in.
- Voice: **Russell** (phonon 40m-en via ollama), not the user's clone.
- Intro: CODE; dark intro after the cold open.

**Where things live**
- Study: input/google-geothermal-long/style.md (palette sampled: lime #C9FF0B, rock #42362A, blue stage #2C7EE1, paper #EDEBDE/teal #145A58, space #171B1E; font Rubik picked by side-by-side render; ~16 cuts/min), study/ sheets + key frames.
- Facts: input/google-geothermal-long/facts.md (verified 2026-11-02).
  - Kenya ~40% not 45.
  - US geothermal fleet capacity factor 66%, The Geysers ~90%.
  - Gas CCGT avg ~45% (best 63%).
  - Project Red 3.5 MW = test peak, long-run 1.4 MW.
  - Cape first 33 MW unit COD 30 Sep 2026.
  - World 15.7–17.2 GW = 0.3%.
  - Google DCs 42.4 TWh 2025, 65% hourly CFE.
- Script v1 approved 2026-11-02: input/google-geothermal-long/script.md, 11 sections, 1,938 words.
- Project: src/hyperframes/videos/google-geothermal-long (pipeline copied from last-real-programmers).
  - voice.py → phonon API, ATEMPO 1.0, GAP 0.16.
  - pro.py → pro_voice.py --no-denoise --amount 0.8.
  - music.py: Impact Andante, hole under the intro, swell per chapter card.
  - sfx.py: auto cues for cutaway types; real library sounds in assets/sfx/kit.
- **Kit:** src/hyperframes/kits/cutaway/{cutaway.js,css}, registered via a `window.STORY_EXT` hook added to kits/story/story.js (no-op elsewhere).
  - Types: xsec (cutaway world: bores/turns/cracks/flows/gauge/brackets/labels/night/flames), planet, lava (chapter card, procedural assets/img/lava-tex.svg + Rubik 900), blue, news, paper (+quote), cbars, loop (ORC), map (assets/img/world.json, Natural Earth 110m).
  - build/kittest.py = all types in one silent comp.

**Gotchas**
- fromTo with immediateRender:false leaves elements visible before their cue → popIn sets opacity 0 first.
- story.css owns .lab/.bar/.val → kit uses cb-* names.
- Story extra `arw` clashes → blue uses `aim`.
- Inline JSON before an IIFE needs a trailing `;`.
- Python re.sub turns `\b` in the replacement into a backspace.
- Measure SVG paths at build time (sample()), never in callbacks.

**Style test (2026-11-02):** user: "everything is good". Refinements they asked for:
- Google logo when Google is first mentioned, plus a Sundar Pichai cutout/bobblehead.
- Real photos in the animation (like the ref's Kola card).
- Memes.
- A news-soundbite hype montage before the intro, like the ref's movie-quote montage.
- Movie clips.
- White graph-paper photo+diagram pages (the ref's Newton page) for energy use.
- Dark-grid layer stacks and news cards.

**Kit additions:**
- graph (photo card + Caveat hand-drawn chart/notes/circles), stack, endcard.
- Extras on any shot via `T.__extra` in story.js: `meme` (white card / logo card) and `pics` (rounded real photo cards).
- xsec `photos` + `night`; news grid/sub/srcl; cbars `pre`/`labW`; traffic/oven/solar/windmill/battery/tower art.
- story.js qc skips the name tag when there's no name.

**Assets:**
- Photos (agent) in assets/img/real + CREDITS.md. None licensed: Project Red, Tim Latimer, Fenton Hill, Quaise; fervo-blanford-rig.jpg is the honest stand-in.
- Clips (agent, `uvx yt-dlp`) in assets/clips + input/.../clips.md. montage.mp4 = news-01..04 + movie-04 + news-08 (12.3 s), sitting in a `# CLIP montage` voice hole.
- news-05 in s9, movie-03 (The Core) in s11, Fervo b-roll as `bv` in s6/s9.
- Skipped the IPO/+34% clips (misleading after the later stock drop).

**Gotchas:**
- A mid-section `# CLIP` shifts the voice part indices, so delete that section's cached parts.
- Cue phrases must match whisper-small tokens ("five", "Furvo").
- `&& grep -c` with 0 hits aborts the chain.

**Build (2026-11-03):** Russell cut FINAL 10:09.4 at output/google-geothermal-long/google-geothermal-long.mp4, -14 LUFS, plus .en.srt (medium.en + FIX list).
Fixes before the final: 5,400°C caption off-frame, empty land chart, 0.8 s black after the montage (s1 tail 0), blank before the panik meme.

**Puck cut (user, 2026-11-03):** a second render with Kokoro am_puck, the Russell cut kept.
- Project src/hyperframes/videos/google-geothermal-long-puck (assets symlinked).
- voice.py → kokoro-onnx via `uv run --no-project --with kokoro-onnx --with soundfile` (model in ~/.cache/kokoro-onnx).
- assemble NORM EQUIV for whisper spelling drift (furvo/fervo, 5/five); a few cues edited (Scientists, Geothermal, seventy/twenty).
- Output: output/google-geothermal-long/google-geothermal-long-puck.mp4, 11:45.9, rendered at -w 4 (user OK'd more workers). Plus -puck.en.srt and -puck.upload.txt with its own chapter times.
- The end card credit was patched to "Kokoro · am_puck" by an ffmpeg overlay; the shot list is fixed too. The upload kit (3 titles, chapters, sources, credits), credits.txt and thumbnails 1–2 (src/hyperframes/thumbnails/google-geothermal-long/thumb.html, `?tag=`) are done. Not uploaded.

**Puck v2 retention pass (2026-11-03):** plan ~/.claude/plans/lets-review-users-nikhilkoshal-documents-harmonic-badger.md.
- The review found:
  - 8.6 cuts/min (the ref has 16)
  - ~11 small corner memes
  - empty starts, label overlaps, and white-on-cream map labels
  - voice slips: "throws away" heard as "through", "Thanks" cut off
- **Script:** input/google-geothermal-long/script-puck.md, 1,808 words with a deal-first hook and `[beat]` marks. The Russell source stays as script.md.
- **Voice** (build/voice.py v2):
  - one Kokoro call per sentence, gaps .24 / ? .42 / [beat] .6, s7 at 0.94
  - sentence cache keyed by hash in assets/voice/parts2
  - v1 audio is backed up in assets/voice/v1
  - **Keep names raw:** Kokoro's phonemizer gets Fervo, Pichai, Larderello, Basel, Pohang and Piero Ginori Conti right. Spaced respellings ("Pi chai") stress every syllable.
  - Kokoro can clip a very short final sentence ("Thanks for watching." came out as "Thanks."), so merge it into the line before.
- **Kit:**
  - `dots` type (rows of lit cells, `start`, `ring`)
  - meme `lay: r|c`, `cut`, `cls: lit`
  - map labels on dark pills, with `side: "l"`
  - cbars never open empty
  - loop label keys `elec` / `cool`: "out" and "back" are cue keys in assemble.py `deep()` and turned "" into a time
- **assemble.py** now takes section ids to rebuild only those, and warns instead of crashing on a missing gv, bv or rig.
- **Gotcha:** memes on a pushed-camera shot scale with the push, so place them in camera space.
- **Assets:** HD meme clips are in the shared assets/gif. Credits are in clips.md and img/real/CREDITS.md. Text-filled templates are drake-fuel.jpg and panik-catch.png.
- **Output (rendered 2026-11-03):** output/google-geothermal-long/google-geothermal-long-puck-v2.mp4, 11:07, -14 LUFS. 14.4 visual changes/min (v1 8.6), 50 meme/cutout beats (one every 13.3 s). Plus -v2.en.srt and -v2.upload.txt. Not uploaded. Pending: the user picks voice A/B (output/voice-tests/geothermal-puck-ab), and the s5 Heat/Water/Cracks spacing fix is in the shot list but not yet rendered.

**Thumbnails v2 (2026-11-03):** the user rejected both Cleo-ref-layout thumbs (photo left, Pichai centre, cutaway right); they're deleted.
- The user wants a title like "Google has found the most efficient way to power data center..." and a thumbnail that carries the same promise.
- "Most efficient" is false per s8 (10–13% conversion), so the recommended title is "Google found 24/7 power for its data centers... underground".
- Research (views ÷ channel median, a public stand-in for CTR):
  - The Impossible Build "Google's Big Gamble", DC on lava: 8.3×
  - Tomorrow Engineered, face + DC + red arrow: 9.5×
  - CNBC "AI energy crisis", text only: 6.6×
  - Two Bit "Unraveling", busy labels: 0.48×
- Built 3 for YouTube Test & compare: output/.../thumbnail-1-191c.png, -2-free-heat.png (recommended), -3-house.png. Sources are t1/t2/t3 html in src/hyperframes/thumbnails/google-geothermal-long. Listed in -puck-v2.upload.txt. The user hasn't picked yet.

**Thumbnails v3 (2026-11-03):** five pairs follow the user's five "AI data centers" search references with a positive twist.
- Thumbnails 4–8 in output/.../thumbnail-4-ee… to -8-going-underground.png. Sources are t4–t8 html, with CREDITS.md in src/hyperframes/thumbnails/google-geothermal-long.
- Pichai cutout: pichai-serious.png, from Commons "Sundar Pichai (2023)" via hyperframes remove-background, then a matte erode and blue-spill fix.
- Recommended title: "How AI Data Centers Could Run Without Burning Anything". Test & compare with 7 (PROBLEM SOLVED?), 6 (COAL vs HEAT) and 4 (396 MW / $0).
- The user hasn't picked yet.
- **User picked thumbnail 7 (2026-11-03).** Final title is the user's own: "Google found 24/7 power for its AI Data Centers...". Chosen after "most efficient" was flagged as false (the video says 10–13%). Both are marked in -puck-v2.upload.txt.
- **Uploader entry (2026-11-03):** the playground Uploads tab only lists output/<slug>/<slug>.mp4 that has a <slug>.upload.txt next to it. So the v2 cut has its own folder, output/google-geothermal-long-v2/, made of hard links (mp4, srt, thumbnails) plus a cleaned kit. The kit holds one title per line with the pick first; notes go only in "(...)" lines; thumbnails are listed as "file.png: note". The chosen thumbnail is named thumbnail-1-pick-7-… because the tab's default is the first thumbnail-1*.
- **Uploaded (2026-11-03):** via the playground as syJTo4zkOxM (https://youtu.be/syJTo4zkOxM). Private, scheduled to go public 2026-11-03 14:00 UTC (7:30 PM IST). Title: "Google found 24/7 power for its AI Data Centers...". Thumbnail swapped to #11 (thumbnail-11-callout.png, compact yellow AI DATA CENTERS tag + FUEL COST $0) with thumbnails.set; YouTube serves it now.
- 11-03: thumbnail #12 t12-split-bright.html = user's AI ref layout (bright split, Pichai centre cut from the ref, red $$$ vs green $0) rebuilt with real Bełchatów + Fervo rig photos; in v2 playground folder; candidate for Test & Compare vs live #11.
- 11-03: #13 t13-dirty-vs-clean.html = #12 with left graded dark/smoggy (coal) and right bright/green (geothermal), per user.
- #13 left chips (11-03): Bełchatów '1 TON COAL / SEC' (42–45 Mt lignite/yr ≈1.3 t/s, airqualitynews) + '30M TONS CO₂ / YR' (30.1–38 Mt, EU ETS via notesfrompoland/wbj.pl).
- #14 t14-coal-vs-green.html = #13 with tags BURNS COAL vs GREEN ENERGY (user pick over $$$/$0).
- #14 chips removed; #15 t15-coal-vs-green-dc.html = #14 + Council Bluffs Google DC card (Google logo + AI DATA CENTER) bottom right, green arrow rig → card.
- 11-03 ~11:20 UTC: LIVE thumbnail swapped #11 → #14 (thumbnails().set), youtube.json updated.
- 11-03: #14 v2 = head touches top, split behind head (no line); re-uploaded live.
- #14 v3: arrows removed (user), re-uploaded live.
- #16 t16-coal-vs-green-money.html (local only, not uploaded): COAL $1M+ A DAY vs GREEN ENERGY $0 FUEL, for title 'Google found Free Energy for its AI Data Centers...' (not applied).
- 11-03 ~11:50 UTC: LIVE = thumbnail #16 + title 'Google found Free Energy for its AI Data Centers...' (snippet update kept desc/tags).
- 11-03: #16 tags made compact locally (one-line $1M+ /DAY, $0 FUEL, ~150px tall); NOT re-uploaded — live still has the taller version.
- #16 compact version uploaded live (11-03).
- 11-03 ~18:20 UTC: 0 views ~4h after going public. User retitled it in Studio to "Google's Wild Plan to Power Al With Earth's Core..." (typo: "Al" uses a lowercase L). The live thumb is still #16, which doesn't match the title. Built #17 t17-core-tap (Apollo 17 Earth cutaway + DC pipe, 5,400°C / FREE HEAT, recommended), #18 t18-pichai-core (24/7 POWER + red arrow) and #19 t19-dc-on-core (DC over a cut-away hot ground, FREE HEAT). All three are in the v2 folder. Not uploaded; the title typo isn't fixed yet.
- 11-04: #20 t20-coal-vs-zero-q.html = #16 with the green tag = blurred GEOTHERMAL (blur 6.5px, 36px) over "$0?" (curiosity gap, user idea). In v2 folder, not uploaded.
- 11-04: #21 t21-dc-free-energy.html = coal half removed, pichai-bright far left over a sharp blue server-rack photo (dc-racks.jpg, NOIRLab CC BY 4.0), plain white Anton FREE / ENERGY on the right, small "AI DATA CENTER" label (white, black shadow) top-centre with a curved white arrow down to the racks. In v2 folder, not uploaded.
- 11-04: #22 t22-rig-free-energy.html = #21 layout on the #16/#20 rig photo (full frame, same grade), FREE ENERGY in the sky centre, AI DATA CENTER label+arrow on the rig (flagged to user: it is a drilling rig, not a DC). Not uploaded.
- 11-04: #22 Pichai moved to .face left:-220px (user: 30% left, then slightly right). Label still AI DATA CENTER pending user call.
- 11-04: LIVE thumb = #24b (t24-ref-3panel.html?ext, three-panel Cleo-ref layout: Douglas County DC photo left, Pichai centre, cartoon crust right, Gemini star + DATA CENTER + infinity/battery in the sky). Set via thumbnails.set only (make fill would overwrite the title). Live title = "Did Google just find infinite energy ?" (user retitled in Studio; stray space not fixed). Depth label 13.2 KM is the user's call, unsourced (script 2+ km, Fervo ~5.9 km measured, Kola 12.2 km); flagged, user went ahead. google-dc-douglas.jpg licence unknown.
- 11-04: #26 t26-infinite-power, #27 t27-deep-earth, #28 t28-earths-core = user's three pasted concepts (charcoal #1C1B1B, Lilita cream #FFF4D2 over red #FF2A4D, Pichai right, mirrored to face the text). In v2 folder + upload kit, NOT uploaded; live is still #24b. pichai-serious-clean.png removes an EU star fragment on the hair edge (old pichai-serious.png still has it, visible on dark backgrounds). Rim light = SVG filter (alpha minus offset alpha, blur, amber flood); #28 fractures = narrow band of feTurbulence via feFuncA table. Flagged to user: EARTH'S CORE overstates (wells 2+ km), Tech Report badge on a CODE; video, #26 repeats "infinite" from the live title.
- 11-04: LIVE thumb now #23c (t23c-powered.html: Pichai left, full cartoon crust, Google DATA CENTER building, glowing L-well from lava into the entrance, 13.2 KM bracket), replacing #24b. Thumbnail only, title untouched. Title ideas offered, pick "Why Google Is Betting on a Hole in the Ground"; user has not chosen.

**V3 (2026-11-06) — Rushborn cut, 7:59.7, rendered, NOT uploaded.**
- Project src/hyperframes/videos/google-geothermal-long-v3 (forked from -puck; assets symlinked, voice/sfx/music local).
  Output output/google-geothermal-long-v3/ (mp4 + .en.srt + .upload.txt). syJTo4zkOxM stays live and untouched; v3 is a separate upload.
- User's asks: trim to 8 min, rewrite intro/story naturally, introduce Fervo as a company before its drill, blue instead of lime,
  don't repeat things, keep the news montage, and cut only memes that HIDE on-screen facts.
- **Script** input/google-geothermal-long-v3/script.md, 9 sections (was 11): s4-usage folded into s4-why-not-everywhere,
  s11-deeper dropped. ~1,430 words. Six repeated v2 lines each given one home.
- **Memes 38 -> 27** (one per ~18 s). Rule the user set: a meme may sit *beside* evidence, never over it. 7 full-bleed ones
  became side cards, 6 dropped (leo-cheers/stonks/elmo-rise/something-of-a-scientist/domino-effect/pointing-spiderman).
- **Accent**: kits/cutaway now takes `--accent` (CSS) + `window.CUT_ACCENT`/`CUT_COLD` (JS), defaulting to the old lime, so
  rate-limiter-60s and code-ident are untouched. v3 sets #1FD1FF (the Rushborn ice) in build/section.py, cold water -> #2C7EE1.
- **Ident**: compositions/ident.html, 6.4 s, generic (INFORMATION -> EXPLORE -> "what's inside", chevron mark, no channel name),
  built on the HUGE*-style engine from videos/code-ident and its measured beat.wav. Spliced after the cold open by assemble.py.
  Preview rendered standalone via a throwaway project (a sub-composition will not render on its own: "zero duration").
- **Voice**: Qwen3-TTS 1.7B clone of src/assets/voices/mark-el-6s at take07 (temp 1.0 / top_p 1.0 / rep 1.5), ~2.4x realtime.
  mark-el-6s = the ElevenLabs "Mark" preview flat-gained +5.6 dB to -19.7 LUFS (flat gain, not loudnorm: no limiter).
  build/voice.py caches sentences by **content hash**, not position, so editing one line re-rolls only that line.
- **End card** is data-driven now (`brand: {title, sub, cta}`); v3 uses RUSHBORN / @itsrushborn, and the title auto-sizes to its length.
- Watermark @itsrushborn (build/section.py MARK).

**V3 gotchas (cost real time):**
- An unresolved shot cue is **fatal** in assemble.py, not a warning. build/check_cues.py (new) validates every cue against the
  script before whisper runs.
- **Whisper restyles spoken numerals** and changes that styling whenever a section is re-voiced (the whole wav is re-decoded):
  "thirty day" came back as "30-day", "396" as "three hundred and ninety-six". Anchor cues on words, never numerals.
  check_cues.py cannot catch this because it compares against the script.
- Qwen misread two things that only a caption-vs-script diff caught: it dropped the word "question" entirely, and read
  "2028" as "two twenty eight". Always diff each section's medium.en transcript against the script before rendering.
- srt.py FIX regexes do not span a caption line break; multi-word fixes belong in SEQFIX/TOKFIX, which run on the word list.
- sfx.py needs assets/sfx/kit (symlink it when forking a project).

**2026-11-17:** all local files DELETED permanently (output, video project, thumbnails, Trash copies). Video lives on YouTube only; do not rebuild from local.

Kits cutaway + rushborn (mk-landscape.sh) deleted 2026-11-25 at the user's request; recover: git checkout HEAD -- src/hyperframes/kits/<name>.
