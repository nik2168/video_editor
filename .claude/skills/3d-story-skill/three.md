# 3D modes: studio sets, camera, labels, models

A video's 3D scenes live in `src/hyperframes/videos/<slug>/film/modes.js`; they're its only per-video code. Shared
pieces come from `film/kit/` (a symlink to `src/hyperframes/kits/3d-story-kit/film/`). Rendering is Three.js r187 at
native 3840x2160, one shot at a time, driven frame by frame.

## Contract
```js
import { THREE, V, sm, cl, lerp, hash, model, fit, tex, studio, glide, thermal } from "./kit/studio.js";
import { beat, asset, slab, textTex, pins, world, glowMat, fontsReady } from "./kit/lib3d.js";
export const MODES = {
  async name(spec) {                                   // spec = shot options + dur + beat_times
    const S = studio("dark");                          // or "light"
    // build the scene; await models here (loading happens once, before frame 0)
    return {
      S,
      at: (t, k) => { /* pose everything for t seconds into the shot; k = t / dur */ },
      html: (dom) => { /* optional DOM labels */ return (t) => { /* place them */ }; },
    };
  },
};
```
- **Seek-safe**: every pose is a pure function of `t`. No clocks, no `Math.random` (use `hash(n)`), and no state
  carried between frames. Frames render out of order and at jumps.
- **Beats**: `const b0 = beat(spec, 0, fallbackSeconds)`, then reveal with `sm(b0, b0 + 0.5, t)`. Reveals land on the
  narrator's words.
- **One idea per mode, one camera move per mode.** A new idea is a new mode (M1 used 12), never a second move in the
  same mode.

## Kit pieces
**`studio.js`**
| piece | what it does |
|---|---|
| `studio("dark", {spot, power})` | the black void with a grid floor and one soft spot pool (ref B's dark set) |
| `studio("light", {power})` | the pale studio sweep with soft shadow (ref B's light set); a fixed key light, `spot` is ignored |
| `glide(S, [[k, pos, look, fov], ...])` | one eased camera move across the shot. Keep it to two or three keys; slow is better |
| `model(name)` | loads `assets/three/models/<name>.glb` (meshopt), clones its materials, turns on shadows |
| `fit(obj, size)` | scales the largest side to `size`, centres it and stands it on the floor; returns a wrapper |
| `tex(url)` | an sRGB texture |
| `thermal(root, {hots, reach})` | false-colour heat spreading over any material from hot points; animate `uniforms.heat.value` 0→1 |

**`lib3d.js`**
| piece | what it does |
|---|---|
| `textTex(lines, opts)`, `slab(w, h, d, topTexture, side, opts)` | build-it-yourself objects: a box with a printed top (chips, tiles, price tags, plates) |
| `pins(dom)` → `add(text, cls)`, `place(el, S, worldPoint, opacity)` | labels pinned to 3D points: letter-spaced caps with a leader line. Classes: `big`, `red`, `gold`, `flat` |
| `world(obj, x, y, z)` | a point in an object's local space, in world space (for pins and beams) |
| `glowMat(color, intensity)` | bright emissive packets and beams |
| `instr(text, color)` | a code tile (monospace text on a dark slab) |
| `pieces(mesh)`, `clusters(mesh)`, `keepAssembled(root, axis)`, `lieFlat(obj)` | surgery on downloaded meshes: split welded parts, keep one copy of an exploded+assembled model, lay a flat part down |
| `spinner(mesh)` + `rotor(t, w, a, b)` | spin a part about its own hub; the angle comes from a smooth ramp, so it's still seek-safe |
| `asset(path)` | `"../assets/three/" + path` for textures you made (die shots, frames) |
| `fontsReady()` | await before drawing canvas text |

DOM extras in `three.css`: `.count` (a corner counter, e.g. "4 COPIES") and `.ideas` (a numbered row of 2–4 ideas).

## The look (what made M1 work)
- **The hero fills the frame**, and it's the real object: a downloaded model, or a box built with its real texture.
  If a still shows it small in the middle of the grid, move the camera closer or narrow the fov.
- **Dark set for mechanism, light set for "the thing itself"** (M1: the Rosetta Stone on light, chips on dark).
- **Labels inside the frame** with clear air around them. Nothing covers the hero. Two to four labels at most, and
  each appears on its beat.
- **Not washed out**: on the dark set keep the spot `power` at 0.75–1.15 and the hero's roughness ≥ 0.3. A glow uses an
  emissive colour, not an emissive map.
- **Motion carries the idea**: packets travel, heat spreads, tiles translate, a part spins up. A static object with a
  camera drift is a card, not a 3D shot.

## The still loop (before any cut)
```
node src/hyperframes/kits/3d-story-kit/build/render.cjs src/hyperframes/videos/<slug> still \
  '{"kind":"three","mode":"unified","dur":7.9,"beat_times":[2.2,4.6]}' /tmp/u.jpg 1.5 3.5 7
```
This writes `/tmp/u-1.5.jpg`, `/tmp/u-3.5.jpg` and `/tmp/u-7.jpg`. Before the voice exists, estimate `dur` from the
line (words / 3.1 s) and put the beat where its phrase falls; redo the stills with the real values from
`build/timeline.json` once `timing.py` has run. Tile them (ffmpeg `hstack`) and look at them.
Check three times per mode (start, after the first beat, end) and against the look rules above. Batch several modes
in one `bash -c '…'` loop (zsh doesn't split `${ts//,/ }`), and sort stills with `sort -t- -k2 -g`. Use the real
`dur` and `beat_times` from `build/timeline.json`.

## Models
1. **Search order**: the kit and repo assets already on disk, then Objaverse, then Poly Pizza, polyfork and
   BlenderKit (`src/hyperframes/kits/3d-kit/bk2glb.py`); details in `.claude/skills/3d-kit-skill/PLAYBOOK.md` §2–§6.
   Sketchfab itself needs the user's login (they download, you take it from `~/Downloads`). Generate a model only as a
   last resort.
   **Objaverse** (Sketchfab uploads up to 2022, no login; this is how every M1 model was found):
   - search Sketchfab's public API, no key needed:
     `curl -s "https://api.sketchfab.com/v3/search?type=models&downloadable=true&q=e-reader" | jq '.results[] | {uid, name, user: .user.username, license: .license.label, faces: .faceCount}'`
   - map the uid to its file: `curl -sL https://huggingface.co/datasets/allenai/objaverse/resolve/main/object-paths.json.gz | gunzip | jq -r '.["<uid>"]'`
     → `glbs/000-NNN/<uid>.glb`. No entry = the model is newer than the snapshot; ask the user to download it.
   - download `https://huggingface.co/datasets/allenai/objaverse/resolve/main/glbs/000-NNN/<uid>.glb`.
   - licence: the `license.label` from the API. Use only "CC0 Public Domain" and "CC Attribution" (Sketchfab's
     CC BY 4.0); skip NonCommercial, NoDerivs and Editorial. The search shows the uploader's current label.
   - `object-paths.json.gz` is ~20 MB: download it once to a scratch folder and reuse it for every lookup.
2. Keep the raw file in `videos/<slug>/assets/models-raw/`. Write a row in `config/models.md` (its header has the
   columns: file, what, source URL `https://sketchfab.com/3d-models/<uid>`, author, licence, credit line; add tris,
   useful node names and a verdict in a notes column). `CREDITS.md` gets the credit line, copied by hand.
3. Optimize into the project:
   `npx -y @gltf-transform/cli optimize raw.glb src/hyperframes/videos/<slug>/assets/three/models/<name>.glb --compress meshopt --texture-compress webp --texture-size 2048`.
   Then preview it with the template's `demo` mode (keep it in `film/modes.js` until the end), which loads any model by name:
   `node $K/build/render.cjs $P still '{"kind":"three","mode":"demo","model":"<name>","dur":4}' /tmp/m.jpg 1 3`.
   `fit()` scales the largest side to the size you give (demo: 1.6), so label offsets in `world(hero, x, y, z)` are
   in those units: start near the top (y ≈ 0.3–0.9 for a standing object) and tune from the stills.
4. Expect trouble: two copies in one mesh (`keepAssembled`), a pivot off-centre (`spinner`), absurd units (`fit`), a
   bonus mesh to hide (find it by name and set `visible = false`), or one tangled mesh of hundreds of overlapping
   pieces. For that last case, rebuild the object from `slab()`s with the model's own texture, as M1 did for the chip
   (`m1Package()` in the example).

## Worked examples (`src/hyperframes/kits/3d-story-kit/examples/m1-air-still-good/film/`)
- **`blower`** (modes.js): a downloaded laptop fan. `keepAssembled` drops the exploded copy, `spinner` re-pivots the
  impeller on its hub, and `rotor` spins it up between 0.4 and 2.4 s. One slow push-in.
- **`unified`** (modes2.js): a built M1 package (`slab` plus the die texture). An orange "CPU writes" beam runs into
  memory and a frame tile appears. On beat 0 a blue "GPU reads" beam comes from the same spot, and on beat 1 the red
  label "same piece · same place" appears. This is the pattern for any "how data or energy moves" idea.
- Others to study: `spreader` (thermal heat through a plate), `cores` (tiles glowing on beats), `dgpu` (packets
  copied across a bus with a `.count`), `isa`/`rosetta` (code tiles translating), `media` (video frames rerouted
  to a dedicated block).
