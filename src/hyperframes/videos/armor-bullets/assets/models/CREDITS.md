# 3D models

## Ultimate Nature Pack — Quaternius

- Source: https://opengameart.org/content/low-poly-nature-pack-1
  (author's site: https://quaternius.com)
- Licence: **CC0 1.0 Universal (public domain)** — https://creativecommons.org/publicdomain/zero/1.0/
  No attribution required; credited here anyway.
- Downloaded 2026-11-06 from `ultimate_nature_pack_by_quaternius_1.zip` (150 models, OBJ/FBX/BLEND).

Six models kept, all from the pack's `OBJ/` folder. They are loaded with the vendored
`OBJLoader` and re-materialised as near-black dusk silhouettes in `assets/world.js`, so the
pack's own `.mtl` files are not used and were not copied.

| File | Used for |
|---|---|
| `CommonTree_Dead_1.obj` | bare trees on the ridge |
| `CommonTree_Dead_4.obj` | bare trees on the ridge |
| `CommonTree_2.obj` | full treeline |
| `PineTree_1.obj` | full treeline |
| `Rock_1.obj` | foreground and mid-ground scatter |
| `Rock_6.obj` | foreground and mid-ground scatter |

The castle wall, towers and banner poles on the horizon are procedural (`assets/world.js`) —
at ~40 m in bokeh they are flat silhouettes, so a downloaded mesh would not read differently.
