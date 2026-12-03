# 3D video playbook — real models first

Read this before step 2 (Assets) of `SKILL.md`. It is what the local sessions learned making the hits:
time-freeze, giant-light (+ "if you grow so big" growth Short), Alkemade fall, Gimli Glider, two-words, BA 5390.
K = `src/hyperframes/kits/3d-kit`. Notes cited as `memory/<name>.md`.

## 1. Golden rule
- **Every hero object, character, vehicle, building and set is a real downloaded model.** Time goes to camera, light,
  animation and timing — not to modelling boxes in Three.js. User: "First try to find if any opensource model
  available, if not then improve this" (`memory/armor-bullets-models.md`).
- Procedural only for: distant silhouettes, shader effects (fire, clouds, fog, sparks, glass), ground/sky, or an object a
  real search proved has no free model. Never swap a downloaded mesh in for one a shader is written against.
- Search order: kit/assets already on disk (§4) → no-key sources (§2) → Sketchfab via the user's login.
  Max ~20 min per object, then list candidates (link, licence, size) and ask the user.
- Low-poly / toy models fail the realism bar (Gimli cars, giant-light stylised props were both rejected). Prefer
  PBR, photo-scanned, or realistic models; low-poly only if the video's look is low-poly (Yoin series).
- Show the user the asset list with licences at the look gate; real proof (photos, NASA, data) for explanations
  (`memory/real-proof-for-explanations.md`).

## 2. Sources that work (no key unless noted)
| Source | Best for | How to get it | Licence |
|---|---|---|---|
| Poly Haven | props, rocks, furniture, trees*, PBR textures, HDRIs | `https://api.polyhaven.com/files/<id>` → gltf 1k/2k + includes; textures `https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/<slug>/<slug>_{diff,nor_gl,rough}_2k.jpg`; list: `https://api.polyhaven.com/assets?t=models` | CC0 |
| ambientCG | ground, brick, asphalt, facades | `https://ambientcg.com/api/v2/full_json?q=<q>` → `https://ambientcg.com/get?file=<id>_2K-JPG.zip` | CC0 |
| Microsoft Rocketbox | realistic humans with face shapes (FACS/ARKit/visemes) | github `microsoft/Microsoft-Rocketbox`, use `<Name>_facial.fbx`; previews `raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/Assets/Avatars/<Adults\|Children\|Professions>/<Name>/<Name>.png` | MIT |
| NASA 3D Resources | spacecraft, astronaut, ISS, LM | GitHub raw glbs (Draco — DRACOLoader is wired in `K/js/util.js`) | public domain |
| NASA SVS / CGI Moon Kit | Moon/planet textures | SVS 4720 LROC 2K; skip the 1 GB `ldem_64` | public domain |
| Solar System Scope 8K, ESO eso0932a | planets, Sun, Milky Way | direct downloads | CC BY 4.0 |
| Objaverse | Sketchfab models without a login (planes, vehicles, clothes) | HF dataset `allenai/objaverse` glbs; licence is in the metadata | mostly CC-BY — verify |
| Poly Pizza | animals, vehicles, landmarks | fetch the model page, take the `static.poly.pizza/<id>.glb` link (search API needs a key) | CC0 / CC-BY |
| polyfork.dev | general glbs | `https://polyfork.dev/api/assets?q=<q>&free=1` → `/cdn/<id>.glb` | treat as CC BY 4.0, credit |
| Quaternius Ultimate Nature | nature (OBJ/FBX) | `https://opengameart.org/sites/default/files/ultimate_nature_pack_by_quaternius_1.zip` | CC0 |
| BlendSwap | animals, odd objects (cheetah #23509, frog #29791) | page download | CC-BY/CC0 — check the original author |
| Sketchfab | the best realistic vehicles, planes, buildings, animals | **user downloads** (needs login) to `~/Downloads`; licence is in glb `asset.extras` | CC0 / CC-BY only |
| Wikimedia Commons | real photos for proof cards | `K/fetch.py` (auto 1280 px thumbs, ~5 originals → 429) | check extmetadata |
| Hunyuan3D-2.1 (HF Space) | last resort single object from a photo | `/shape_generation` with `HF_TOKEN` (free quota) | own output |

\* Poly Haven trees are 80–950 MB each: use them only via the LODs already in `K/assets/ph`, or not at all.
Batch every download: `python3 -I K/fetch.py <dir> list.txt` (lines `name.ext URL`, retries, rejects HTML pages).
Blender MCP (`search_assets` / `import_asset`: Poly Haven, Sketchfab, Poly Pizza) works when the add-on is on — check
`get_addon_status` first; it was off in giant-light and offline in cheetah-race.

## 3. Dead ends (don't retry)
- Poly Pizza search API (needs key); kenney.nl, OpenGameArt search pages, bigsoundbank → 403 to scripts; quaternius.com,
  itch.io need a browser.
- No CC0 knight exists. No free realistic rigged cat (the Sketchfab "An Animated Cat" is a game rip — user accepted risk).
- MetaHuman (needs Unreal). Poly Haven / Poly Pizza cars are toy low-poly.
- NC licences and game rips: never pick silently — the user decides (monetisation).

## 4. Already on disk — check first
- `src/assets/models/`: rocketbox (12 _facial, converted), girl-rb08, cheetah, bear, wood-frog, heart, cat-rig,
  an-animated-cat, blendswap-skater-cat, two-words (boy M02 etc.).
- `K/assets/models/`: ferrari(+lod), figo, fortuner, street-van, bird, dragonfly, boy-rb06, girl-rb08, girl-tf,
  manhattan(+full), dawn-redwood, people/, rocketbox/, nikhil-avatar. `K/assets/ph`, `ph2` (Poly Haven LODs + room
  props, see `ph/INDEX.md`), `hdri2`, `tex`.
- Kit worlds (`K/js`): park, street (Manhattan), space (black hole/Sun/Earth/galaxy), cockpit, forest, land, cloud2
  (air scenes), room, campus, garden, hills, desert, nighthouse. Characters: cast (Rocketbox faces/blink/talk), girl
  (giant poses, IK), people (pedestrians), aviator (WW2 airman), phone. Default to an existing world; a new world
  costs ~8 h (Charkhi) and needs the user's yes.
- These are gitignored (big). In a cloud session they are absent — see §9.

## 5. Preparing models
- Rocketbox: `examples/time-freeze/project/build/rb_to_glb.py` (Blender: relink TGAs, keep Biped + 176 face keys,
  retarget clips) → `gltf-transform resize --width 2048` + webp → 15–21 MB per character.
- Big meshes: `gltf-transform weld` + meshopt `simplify`, textures ≤2K webp, no Draco. Cars: simplify fails on UV
  seams — decimate per material in Blender, then quantize + webp 1K (car went 177 → 40 MB).
- 8 GB M1 GPU: many Rocketbox rigs × ~175 morphs = GL_OUT_OF_MEMORY → prune to the AUs used (`pruneMorphs` in
  `examples/time-freeze/project/assets/lineup.js`).
- Scale/ground: `fitModel()` (gimli main.js), `fitCar` (`K/js/park.js`), `dropOnto` (`K/js/util.js`). Scale Rocketbox
  from a standing idle and head-to-toe bones, not the bbox. Check facing per model (Ferrari −Z, bird/dragonfly +X,
  planes aligned nose +Z). Delete stray meshes (Icosphere). Particle fur does not export to glTF.
- Never overwrite an existing asset filename. Poly Haven leaf cards stay alpha-blend (`transparent=false` kills crowns).
- Plane surgery (cut a window, etc.): `examples/ba5390-window/video/config/scripts/prep_plane.py`.

## 6. Licences
Every download goes into `videos/<slug>/config/CREDITS.md` as a table: `Asset | File | Source URL / Sketchfab ID |
Author | Licence`. Allowed: CC0, public domain, MIT, CC-BY / CC BY-SA with credit (credit also in the description).
Verify Sketchfab "CC-BY" labels and BlendSwap CC0 re-uploads (credit the original). Examples:
`examples/*/video/config/CREDITS.md`.

## 7. Look recipe (what the hits share)
- Light: bright, crisp daylight or low golden sun, ONE sun + haze shared by every outdoor scene, light from the camera
  side, real shadows + soft contact shadows. Users asked other videos for "Alkemade's light" / "BA 5390's lighting".
- Lens: depth of field per shot via `lensAt(t)`, focus pulls; NO motion blur.
- Camera: always moving, smooth, easy to follow — eased multi-key paths, orbits, push-ins, pass-the-lens handovers;
  slow-mo/frozen moments = subtle moves and long holds (`memory/slow-mo-camera-gentle.md`). Subject ~40% from top;
  9:16 safe zone y 180–1440, x < 920 (`memory/shorts-safe-zone.md`).
- Bodies: hands on real grip points via IK, held things on the palm, slow head turns, eyes on the exact object, no
  clipping (chairs through chest, legs opposite torso), no floating objects, no z-fighting (box on floor, farmland
  under grass).
- Story: one real person, an impossible moment, they lived; plain hook (not ominous); thumbs-up or comment-question
  ending; never invent story facts. Captions 1–2 words, white with dark outline.
- Sound: Kokoro `am_michael` one take (~3.3 words/s), soft real SFX (whooshes, footsteps; no bright ticks/pings), no
  music on Shorts (two-words piano was the exception), -14 LUFS with limiter buses — not single-pass loudnorm (it
  ducked the voice under the shock hit).

Per hit (what worked → what the user corrected):
- **time-freeze** — one frozen drone take, `simT` speed curve, real Ferrari/Figo/Rocketbox/Poly Haven park, bird &
  dragonfly POVs → slow-mo too quick/shaky; dragonfly hero close-up; faces; last-shot light mismatch.
- **giant-light** — world scales 1/k around a 1.7-unit girl, near/far layers, voice-keyed Catmull-Rom camera → grow
  faster, orbit, aim below subject (40% from top), real models in the opening.
- **alkemade-fall** — morning light, Rocketbox-skinned airman, `fall()` v2 lagging limbs, cloud layers, orbit hook
  that drops past the lens → hook "didn't break a single bone", refine vs a skydiver reference.
- **gimli-glider** — Sketchfab 767/hangar/tower/cars, height fog, exponential pull-out to 41,000 ft, fog-wipe cut →
  v1 rated ~30% for glitches; floating Ferrari; z-fight flicker; wanted BA 5390 light.
- **two-words** — close-ups, orbit camera + DoF, IK typing hands, sad piano → floating phone/hands, glance, chair
  clipping, voice ducking.
- **ba5390-window** — CC0 One-Eleven cut in Blender, one SUN+HAZE, per-stage lens, real screws → v1 "not good at all"
  (clipping, bolts, light); grip looked overlaid; rated 65% until crisper + consistent light + plain ground.

## 8. Full local session
Follow the 9 gates in `SKILL.md` (script → assets → voice → project → look stills → camera pass → preview → notes
with `--range` → final). Normal times on the M1: 1080p30 preview 2.5–3 min for ~60 s; 60 fps final ~5 min; 4K final
~16 min; a whole Short ~3 h when it reuses a world, ~8 h with a new world.
Local-only pieces: `K/heavy.sh` (lockf + caffeinate, one heavy job at a time), `K/page.cjs` (mac-arm64 headless shell,
`--use-angle=metal`), Kokoro in `~/.cache/kokoro-onnx`, MLX Qwen 0.6B clones (`HF_HUB_OFFLINE=1`), SFX in
`src/assets/sfx-library` + per-video Freesound CC0, whisper medium.en for word times.

## 9. Cloud sessions (Claude cloud, Codex cloud)
No GPU, Linux, no gitignored assets (`src/assets/*`, kit `assets/`, `backup/`, `videos/`), no Kokoro/MLX/SFX libraries.
So in the cloud:
1. Do: script + facts, the asset hunt (§2) with a ready `list.txt` and `CREDITS.md`, scene code built on `K/js`
   worlds and the `examples/`, camera/shot plan keyed to the script.
2. Download models with `fetch.py` into the project if the sandbox allows network; otherwise leave `list.txt`.
3. Stills only if WebGL runs (swap `--use-angle=metal` for `--use-angle=swiftshader` locally in a copy, never in the
   kit). Don't judge quality from software-rendered stills.
4. Don't voice, final-render or mix in the cloud. Write `videos/<slug>/HANDOVER.md`: done, left, asset list, open
   licence questions. The Mac session does voice → look gate → render.

## 10. Time sinks seen
Hand-built stand-ins later replaced by real models (Liberty, skyline, cars); new worlds; building before voice/look
approval; full re-renders for one bad frame; 10 voice retakes; the 1.7B model silently downloading; 5 pose/clip
still rounds (BA 5390); grade flash one frame late; white-outs in clouds; peers overwriting assets; deleting a
project (giant-light) — keep stems and caption-free masters.

## 11. Example code (`K/examples/<slug>/`, reference only)
`project/` = scene source, `video/` = script, upload text, config (facts, CREDITS, mix scripts). Media not included.
To reuse a function, move it into `K/js` with options (kit rule) — never link an example. Index: `K/examples/README.md`.
