---
name: armor-bullets-models
description: "Where CC0 3D models come from for Three.js videos, and when to download one vs build it procedurally"
metadata:
  node_type: memory
  type: reference
  originSessionId: b5902fc4-af1f-473e-871e-61c207b5c80f
  modified: 2026-11-06T09:44:19.174Z
---

2026-11-06, from "first try to find if any opensource model available, if not then improve this".

**Quaternius Ultimate Nature Pack** is the reliable CC0 3D source: 150 models (trees, pines, bushes,
rocks, cacti, dead/autumn/snow variants) in OBJ/FBX/BLEND, no glTF.
`https://opengameart.org/sites/default/files/ultimate_nature_pack_by_quaternius_1.zip` — a direct
download, no key, no account. OGA's *search* pages 403 automated fetches but `sites/default/files/...`
serves fine. quaternius.com and itch.io both need a browser session, so go via OGA.
Six models live in `src/hyperframes/videos/armor-bullets/assets/models/` with a CREDITS.md.
Loaded with the vendored `OBJLoader`; the pack's `.mtl` is unused since they get re-materialised as
silhouettes. The full three.js addons tree (GLTFLoader, Draco, meshopt, KTX2) is vendored per project,
so offline model loading always works.

**Poly Pizza** (~10.6k CC0/CC-BY glB, direct download URLs) needs a free API key; `.env` has none.
Worth adding if a video ever needs a wide prop search.

**No usable CC0 knight / plate armour exists.** Sketchfab's are CC-BY, Meshy's CC0 ones are AI-generated
and unreliable, Quaternius has none.

**When NOT to download:** anything that ends up a distant silhouette in bokeh (castle walls, banners,
spears) is cheaper and better procedural — a downloaded mesh is indistinguishable at 40 m. And never swap
a downloaded mesh in for a model the shaders are written against: in armor-bullets the dents, torn hole,
hot rim, bruise and ~2000 mail rings all key off `armory.js`'s own cuirass geometry via `chestAt()` and
object-space position, and low-poly CC0 bodies lack the vertex density for a smooth dent anyway.

Related: [[armor-bullets-short]], [[threejs-skills]], [[real-page-captures]]
