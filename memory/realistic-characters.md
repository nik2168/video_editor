---
name: realistic-characters
description: 2026-11-21 free/open-source realistic humans with facial expressions = Microsoft Rocketbox _facial FBX (MIT); 12 converted in src/assets/models/rocketbox; lineup + faces sheet in videos/character-lineup
metadata:
  type: project
---
User asked for Zack D–style realistic free/open-source characters with natural faces. Chosen: Microsoft Rocketbox (MIT), the `<Name>_facial.fbx` export, which has FACS AU_* + ARKit AK_* + visemes. MetaHuman explained but skipped (needs Unreal install; user said stick to free + open source).
- 12 converted 11-21: Female_Adult_01/04/12/17, Female_Child_01, Male_Child_01, Male_Adult_04/05/10/12/17/20 → src/assets/models/rocketbox/*.glb (time-freeze build/rb_to_glb.py + gltf-transform resize 2048 + webp, ~15–21 MB each).
- Expression presets (FACES in time-freeze assets/lineup.js): smile/surprise/fear/angry/sad as AU weights; they read well in close-up.
- GOTCHA: 20 chars × ~175 morph targets = GL_OUT_OF_MEMORY in headless Chrome; prune morphs to the AUs you use (pruneMorphs in lineup.js).
- Previews for all 115 avatars: raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/Assets/Avatars/<Adults|Children|Professions>/<Name>/<Name>.png (branch is master). Textures ~90 MB/char raw TGA.
- User picks from videos/character-lineup (numbers in config/cast.txt). See [[videos-folder-layout]].
