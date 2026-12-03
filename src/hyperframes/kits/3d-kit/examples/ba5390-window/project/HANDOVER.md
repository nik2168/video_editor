# BA 5390 Short: handover for SFX + final 60 fps render (2026-11-26)

The picture is locked. Your job: add sound effects, then render the 1080p60 final. Do not change shots, cameras, poses, voice, captions or timing.

## State
- Project: `src/hyperframes/videos/ba5390-window` (3d-kit project, 9:16, 68.4 s). Kit `K = src/hyperframes/kits/3d-kit`, skill `/3d-kit-skill`.
- Latest picture: `videos/ba5390-window/iterations/preview-v3-1080p30.mp4` (true 1080p, 30 fps, voice + captions, no SFX). Watch it first.
- Voice: `assets/voice/vo.wav` (Kokoro am_michael, 67.66 s), wired in `index.html` as `<audio id="vo">`. Word times: `assets/voice/words.json`, beat names in `assets/beats.js`.
- Smoke test passes: `node K/smoke.cjs .`

## Shot list (seconds) for the SFX cues
| t | shot | sound idea |
|---|---|---|
| 0–4.47 | hook: captain on the roof at 17,000 ft | heavy wind roar, cloth flutter |
| 4.47–7.4 | exterior flyby | jet pass |
| 7.4–11.03 | night hangar, mechanic drives screws (1.3 s per screw, turns at +0.38, +0.69, +1.0 s) | hangar room tone, screwdriver ratchet turns |
| 11.03–17.25 | screw macro: last three turns 11.08–12.1, driver lifts ~12.2–12.5, screws rise out 13.5–15 | metal turns, small metal slide |
| 17.25–23.4 | climb, chase from behind | jet engines, climb |
| 23.4 | window blows out (pane, mist, paper) | sharp bang + decompression rush |
| 24.53–30.78 | cockpit: captain pulled through the opening | wind blast inside, alarm optional |
| 30.78–35.4 | exterior: plane dives | engine pitch up, wind |
| 35.4–39.07 | cockpit: steward holds his legs | wind inside, strain |
| 39.07–43.65 | captain's face in the wind | harsh wind |
| 43.65–47.23 | cockpit hold, close | wind inside |
| 47.23–52.87 | over the captain to the engine, focus pull at ~51.9 | wind + engine whine rising on "engine" |
| 52.87–57.01 | descent through cloud | calmer wind, engines |
| 57.01–64.17 | landing: long lens, touchdown at 59.35 (tyre smoke), roll-out | approach engines, tyre chirp at 59.35, reverse thrust / roll |
| 64.17–65.72 | plane flying again | soft jet cruise |
| 65.72–68.4 | captain in his seat, thumbs up (hand up by ~66.4) | calm cockpit hum, soft end |

## Rules that apply (from the user's standing notes)
- Real recorded sounds, not synthesized: use the `/real-sfx` skill.
- Soft SFX: no bright repeated ticks, pings or sparkles; subtle scene foley; whooshes are fine.
- No background music on Shorts. Voice stays clearly on top; final loudness −14 LUFS.
- No AI/voice disclosure anywhere.
- One heavy job at a time: everything through `sh K/heavy.sh`.
- When the render starts, paste `src/tools/render-progress.sh` in chat for the user.
- Save everything under `videos/ba5390-window/`; final file `videos/ba5390-window/ba5390-window.mp4`.

## Final render
`sh K/heavy.sh node K/render.cjs . final` (1080p60; the 30 fps run took about 3 min, expect about 6). Read every `CHECK:` line. Then mix the SFX track with the voice, normalise to −14 LUFS, copy to `videos/ba5390-window/ba5390-window.mp4`, and run `sh K/freeze.sh ba5390-window` only after the user approves.

## Known small things (leave unless the user asks)
- Trees round the airfield render without leaves.
- Bright sun glint on the hull in the engine shot.
- Mechanic wears a hoodie and cap.
