---
name: armor-bullets-short
description: "2026-11-05 first full Three.js Short on armor vs bullets; v3 (11-06) = 37.6 s MORNING battlefield, reference-built plate + cape, Mark clone voice, rendered, not uploaded"
metadata:
  node_type: memory
  type: project
  originSessionId: b5902fc4-af1f-473e-871e-61c207b5c80f
  modified: 2026-11-06T09:44:04.247Z
---

Project `src/hyperframes/videos/armor-bullets`, output `output/armor-bullets/armor-bullets.mp4`.
Original script (same angle as a Zack D ref, own words). Frozen-bullet structure, closed visor so no face
is needed. No music. v1 (29.4 s) is kept whole in `build/v1-backup/`.

**v3, 2026-11-06 (current).** User saw v2 and asked for: a plate-harness reference photo
(`~/Downloads/6198sUWHcKL…jpg`) driving the model, morning light + greenery instead of dusk, and "the
point hand visible without body" fixed. Picture-only pass: script, voice, captions, timing and SFX all
untouched, so the finished mastered audio was **stream-copied straight onto the new picture**
(`ffmpeg -map 0:v -map 1:a -c copy`) — no re-voice, no real-sfx run, no re-master, −14.0 LUFS preserved.
Worth reusing whenever only the picture changes.

**Two disembodied hands, two different causes.** (1) The shooter's fist had a 0.34 m sleeve stub that
ended in mid-air 0.5 m from the lens; it also floated through the whole 4.6–8.0 s orbit. Fix: run the
forearm 1.6 m back so the near plane clips it, and drop the gun entirely after the muzzle flash
(`gunOn = open || t < B.bang + 0.3`) — the flash and trail billboards read `gun.position` regardless of
visibility, and S.freeze cuts at 4.60 so it vanishes on a cut. (2) At 8–11 s the attacker's *body* was
simply outside the frame: at fov 28 a 9:16 frame is only ~1.1 m wide at 4 m, so only his gauntlet
showed. Fix was framing, not geometry — fov 40 and aim between the two figures. **Check the frame's
real width (`d*tan(fov/2)*9/16`) before assuming a model problem.**

**Morning instead of dusk:** raise `SUN_EL` 0.085→0.34 so the disc sits above frame at fov 28 (that
alone kills the orange cast), then repanel `makeEnvironment` — the PMREM is what decides whether the
steel looks black, and over-brightening it turned the armour white. Fog is the real depth tool:
FogExp2 at 0.0052 was too thin to separate anything (7 % at 50 m), which is why the castle had to be
painted black; at 0.011 it reads 0.2 % / 32 % / 87 % at knight / castle / far ridge. Big blank planes
still read as cardboard at any shade, so the keep was pushed to z −88 and dropped below the treeline.

**OBJLoader gotcha:** one `o` with two `usemtl` groups loads as a SINGLE mesh with a material **array**,
so `o.material.name` is undefined and indexing parts by position put bark on every canopy. Read
`o.material.map(m => m.name)` and hand InstancedMesh a material array.

**Camera idle motion:** the cold open used the impact `shake()` helper at ~10 Hz / 1.6 mm, which at
30 fps aliases into a buzz (user called it "shaking slightly way to tiny and faster"). Replaced with a
`breathe()` of two slow octaves (~0.24 and ~0.43 Hz, ~1.5 cm) whose frequencies are whole cycles over
`S.end`, so t=0 and t=S.end land on identical values and the loop stays seamless.

**v2, 2026-11-06 (superseded by v3 above):** 37.6 s, −14.0 LUFS. User's four asks: natural Zack-D script, the
`1.7B-take10-like` Mark voice, refined armour + animation, more background, fix the sword glitch,
open on gun + armour in full view. All done. New `assets/world.js` = dusk battlefield.

**The sword glitch's real cause** (worth remembering, it looked like an animation bug): there were
**two** swords. `dSword` parented to the attacker's hand plus a free-floating `swordE` that faded in
mid-beat while the attacker was hidden — the handoff teleported. The swing was also a *thrust* that then
eased back up, which read as a rewind. Fix: one sword, posed straight into world space by a continuous
arc (`swordPose`), arm aimed at the grip afterwards (no IK). Posing the blade first also guarantees the
tip is on the chest at the impact frame, so the authored spark burst finally fires where the steel is.

**Foreground gun that reads as a gun.** A gun aimed at the same subject the camera looks at is always
near end-on — it renders as a dark lump. What fixed it: a wider lens for that shot only (fov 40 vs 28),
aim the camera *right* of the subject so he sits left and the gun owns the right third, and yaw the gun
off its aim line. Two sign traps cost several iterations: `lookAt()` already puts the muzzle on the
target (a following `rotateY(PI)` points it backwards), and the body hangs *behind* the muzzle origin,
so yaw sign decides whether it swings into frame or out of it. Positive yaw = muzzle left, body right.
Check offsets against the frame half-width (`d*tan(fov/2)*9/16`) before guessing.

**Armour off a reference photo** (v3): the silhouette wins, cheapest first, are a **cape** (one
`grid()` sheet off the shoulder blades, parented to `torso` not `chest` so it survives the mail swap
and the ghost fade — hem length varies with u or it cuts off in a dead straight line), **big hanging
tassets**, **bigger pauldrons**, a **mail gap at the upper arm** between rerebrace and couter, brown
leather gauntlets and a combless helm. Arms and legs stay smooth tubes; at Short size the cape and
tassets carry it. Also: a flat brass buckle box sitting 35 mm proud of the belt read as a yellow
glitch square in four shots.

**Armour that is not a balloon:** narrow the waist and carry the width up (v1's curves bulged in the
middle), raise the medial ridge, and above all add an **overlapping placard with a hard horizontal edge** —
that single seam is what makes a macro shot of plate read. Fluting under ~5 mm is invisible at this scale.

**Reusable:** Qwen runs ~200 wpm; per-sentence `GAPS` in voice.py fill to length and those gaps hold the
SFX beats. Whole-file Whisper smears across gaps — use `build/timing.py` per sentence. `build/captions.py`
(new) turns words.json into ≤23-char caption cards. Nothing reads words.json at render time: `S`/`B` in
scene.js, the captions and `build/sfx/cues.json` are all hand-baked from it, so a re-time touches all three.
Part cache in `assets/voice/parts/` keys on index only — delete it when the script changes.
TTS respell: mace → mayce, chain mail → chain male.

**Gotchas:** `pow()` of a negative vUv under MSAA = NaN and bloom turns the frame black (clamp it).
`material.transparent` can't toggle at runtime without a recompile. Portrait fov 28 is only ~16° wide, so
macro subjects leave frame easily. A sun-glow billboard parked in front of the lens tints every shot orange —
gate it on the sun actually being in frame. `nohup … &` inside a backgrounded Bash call dies with the
wrapper: render in the foreground. OpenGameArt 403s automated fetches for *search*, but its
`sites/default/files/...` downloads work fine.

**Uploaded 2026-11-06** to Rushborn as **m15TkXcKSQw**, private, title "Can knight armor stop a
bullet?" (kit option 2, not the lint's option 1). It went up through the Uploads tab's Upload button,
which is an API `insert`, so the unaudited project pinned it private — the known trap in
[[youtube-uploader]]. It carries the PRE-grade thumbnail-3, since the upload landed before the grade.

**Packaging (2026-11-06):** title "Knight armor vs a 9mm" (lint 100/100), thumbnails built in
`src/hyperframes/thumbnails/armor-bullets/` (1080x1920, Kanit 900 italic, Ice #1FD1FF on THROUGH,
"IT GOES THROUGH" + an ice ring on the exit wound) and copied to `output/armor-bullets/thumbnail-*.png`.
Three gotchas for any Shorts thumbnail off a finished render: the frames carry **burnt-in captions**
(check the caption windows for a gap, or snapshot with `.cap,.nrg{display:none}` temporarily added to
index.html and restore it straight after); YouTube covers the **bottom ~380 px** with its own title and
view count, so nothing goes there; and the ring went on the wound by **projecting the 3D hit point**
through the shot's own camera maths, not by eyeballing it. Dropped a sword-impact variant: "IT GOES
THROUGH" over a sword contradicts the script, which says the sword slides off.

Related: [[armor-bullets-models]], [[grape-plasma-zd]], [[threejs-skills]], [[ref-script-flow]],
[[shorts-safe-zone]], [[natural-spoken-scripts]], [[humanizer-skill]]
