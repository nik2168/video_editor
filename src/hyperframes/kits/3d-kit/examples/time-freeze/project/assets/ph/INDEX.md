# Poly Haven assets (all CC0, polyhaven.com, 2K). HDRI in ../hdri3/
Models: `<slug>/<slug>_2k.gltf` (+ .bin + textures/). Sizes in metres from the glTF bounding box (X x Y x Z). Textures: `<slug>/<slug>_{diff,nor_gl,rough,disp,ao}_2k.jpg`, each tiles over 4.04 x 4.04 m on Poly Haven's scale (the API dimension field).

| slug | file | real-world size | notes |
|---|---|---|---|
| island_tree_01 | island_tree_01/island_tree_01_2k.gltf (1.6M tris) | ~4.8 x 5.0 x 4.8 m | broadleaf, use lod/ |
| island_tree_02 | island_tree_02/..._2k.gltf (1.07M tris) | ~4.2 x 3.4 x 4.1 m | broadleaf, use lod/ |
| tree_small_02 | tree_small_02/..._2k.gltf (2.06M tris) | ~2.9 x 4.5 x 4.3 m | slender, use lod/ |
| shrub_01 | shrub_01/..._2k.gltf (156k tris) | ~2.6 x 0.4 x 0.2 m (flat-lying bush, bbox as exported) | use lod/ |
| jacaranda_tree | jacaranda_tree/..._2k.gltf (3.86M tris) | n/a | purple blossom, NOT used (wrong for NYC) |
| painted_wooden_bench | painted_wooden_bench/..._2k.gltf (630 tris) | 1.17 x 0.89 x 0.50 m | park bench |
| modular_street_seating | modular_street_seating/..._2k.gltf (25k tris) | 4.3 x 0.95 x 0.77 m | long street seating |
| street_lamp_01 | street_lamp_01/..._2k.gltf (30.6k tris) | 0.7 x 3.87 x 0.39 m | lamp post |
| street_lamp_02 | street_lamp_02/..._2k.gltf (20.3k tris) | 0.39 x 1.28 x 0.81 m (+0.40 below origin) | low lamp |
| fire_hydrant | fire_hydrant/..._2k.gltf (86k tris) | 0.88 x 0.80 x 0.32 m | |
| metal_trash_can | metal_trash_can/..._2k.gltf (14k tris) | 1.78 x 0.91 x 0.56 m | |
| asphalt_04 | asphalt_04/ | road | |
| concrete_pavement, concrete_pavement_02 | .../ | sidewalk | |
| hexagonal_concrete_paving | .../ | hex pavers | |
| leafy_grass | .../ | grass/ground | |
| granite_wall, stone_wall_02 | .../ | rough grey stone (park wall) | |
| brick_wall_005 | .../ | brick | |
| grey_plaster, white_plaster_02 | .../ | facade / plaster | |
| modern_evening_street | ../hdri3/modern_evening_street_2k.hdr | urban street HDRI | chosen from the API tags (urban, natural light); not previewed by me, check the sun angle |

Not available as a Poly Haven model: a low stone/brick wall piece (use the stone textures on a box).

## lod/ (made with gltf-transform: weld + meshopt simplify, webp <=2K textures, no draco; originals untouched)
| file | tris | MB |
|---|---|---|
| island_tree_01_lod1 / lod2 | 202,696 / 31,564 | 14.8 / 6.3 |
| island_tree_02_lod1 / lod2 | 203,078 / 31,248 | 13.6 / 6.0 |
| tree_small_02_lod1 / lod2 | 205,063 / 32,921 | 14.2 / 5.6 |
| shrub_01_lod1 / lod2 | 78,006 / 23,308 | 3.3 / 1.8 |
Check stills: output/time-freeze/lod-check/<name>.png

## Removed 2026-11-25 (no scene loads them; Poly Haven, CC0, download again by name)
jacaranda_tree, tree_small_02, island_tree_01, island_tree_02 (full models; the small versions in lod/ stay), modular_street_seating, hexagonal_concrete_paving, granite_wall, stone_wall_02, grey_plaster, street_lamp_02
