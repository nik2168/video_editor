# giant-light credits
- Girl: Microsoft Rocketbox Female_Adult_08 (MIT), `assets/models/girl-rb08.glb`.
- Statue of Liberty: "Lady Liberty" by Anna M (Poly Pizza, CC-BY 3.0), recoloured, `assets/models/liberty.glb`.
- Sun surface map: Solar System Scope (CC BY 4.0), `assets/tex/sun_2k.jpg`.
- Earth day map, specular, normal, clouds, Moon map, water normals: three.js examples textures (MIT).
- Sky reflection image: Poly Haven "Kloofendal 43d Clear (Pure Sky)" (CC0).
- Voice: AI voice clone "Mark" (Qwen3-TTS) -> AI disclosure needed in the description.
- SFX: src/assets/sfx-library (freesound sources in its catalog.csv); wind from input/stone-drop/sfx-src (OpenGameArt, CC0); spark from input/car-lightning/sfx-src.
- Not shown in the final cut: `assets/models/whale.stl` (0 A.D. fin whale, Wildfire Games, CC BY-SA 3.0) from v1.

## Long version: science sets (assets/science.js)
- Finback whale, Elephant, Giraffe, Rhinoceros: Poly by Google, CC-BY 3.0, via Poly Pizza (poly.pizza/m/30S2g01Q8pn, /m/a27MA0rXyyj, /m/0VkNrGSGXOO, /m/11qk1uy0YGH).
- Boeing 747 (assets/models/airliner-747.glb): Miha Lunar, via Poly Pizza (poly.pizza/m/49CLof4tP2V), licence see page.
- International Space Station (assets/models/iss.glb): NASA 3D Resources, public domain (science.nasa.gov/3d-resources/international-space-station-iss-a/).
- Statue of Unity and Burj Khalifa in assets/ruler.js are procedural (true heights 182 m + 58 m base, 828 m), no model files.
- Street (assets/street.js): textures from ambientCG, CC0 (Facade001, Facade005, Facade006, Facade018A, Facade019A, Facade020A, Asphalt031, Concrete049; ambientcg.com/view?id=<name>), in assets/tex/street/.
- Street cars: Poly by Google, CC-BY 3.0, via Poly Pizza (poly.pizza/m/2Me_E4PMM5J "Taxi", /m/40_vZove67z "Taxi", /m/75h3mi6uHuC "Car", /m/akcsFuPMt3b "Van"); guard's van from ../car-lightning (see its CREDITS.md).

## Sound, long version (H3b): Wikimedia Commons, no BY-SA
- WWS_SaabJ35DDraken8211passingtwotimes.ogg: jet fly-by (one pass, lowpass 3 kHz). Work With Sounds / Torsten Nilsson. CC BY 4.0. https://commons.wikimedia.org/wiki/File:WWS_SaabJ35DDraken8211passingtwotimes.ogg
- WWS_FSRTarpan233vancarinterior.ogg: cockpit hum (lowpass 800 Hz, -3 st). Work With Sounds / Museum of Municipal Engineering. CC BY 4.0. https://commons.wikimedia.org/wiki/File:WWS_FSRTarpan233vancarinterior.ogg
- WWS_TheStationTunnelOfTheTampereStation.ogg: distant city rumble (20 s from 4 s, lowpass 500 Hz). Work With Sounds / Werstas. CC BY 4.0. https://commons.wikimedia.org/wiki/File:WWS_TheStationTunnelOfTheTampereStation.ogg
- Gentle_breeze_and_birds_singing.ogg: city bed, very low. ezwa. Public domain. https://commons.wikimedia.org/wiki/File:Gentle_breeze_and_birds_singing.ogg

- dawn-redwood.glb, cheetah-static.glb: reused from other Code Nik projects (see their credits). Savanna mountains, pond, house, acacias, grass: procedural.

## v5 realism pass
- Pedestrians: Microsoft Rocketbox Male_Adult_03/09, Female_Adult_02/11 + m/f_walk_neutral_01, m/f_idle_neutral_01 (MIT), github.com/microsoft/Microsoft-Rocketbox; converted with build/rb_to_glb.py (textures 1024).
- Cockpit pilots: Rocketbox Male_Adult_06 (MIT), driver-rb06.glb from car-lightning.
- Blue whale: "Blue Whale - Textured" by Bohdan Lvov, CC BY 4.0, https://sketchfab.com/3d-models/blue-whale-textured-d24d19021c724c3a9134eebcb76b0e0f
- Elephant: "Elephant" by Rukh3D, CC BY 4.0, https://sketchfab.com/3d-models/elephant-4ae161372d6a4219a87340339d1ffe03
- Trees: Quaternius CommonTree_2 / PineTree_1 (CC0).
- Street traffic ambience: BigSoundBank #0608 "Street and Roads" (CC0), https://bigsoundbank.com/street-and-roads-s0608.html
- Thumbnail Moon (t11): NASA SVS "CGI Moon Kit" LROC colour map 2K (svs.gsfc.nasa.gov/4720), public domain, `assets/tex/moon_lroc_2k.jpg`.

# time-freeze credits
- Darter Dragonfly: 38 Hz Real-Time Flight, Rigged, by Animal Animator (CC-BY 4.0), https://sketchfab.com/3d-models/darter-dragonfly-38-hz-real-time-flight-rigged-6e1af4c0f7e943cd8f85e3085f26fd71 -> `assets/models/dragonfly.glb` (simplified to 58k tris, 2K webp textures).
- Boy (v4): Microsoft Rocketbox Male_Adult rb06 (MIT), the stone-drop boy -> `assets/models/boy-rb06.glb`; walk clip from `people/man-tf.glb`. (v1-v3 used teen-boy by theskipper, CC-BY 4.0, https://sketchfab.com/3d-models/teen-boy-fff65cd5b0934eff8e3a281766a52bf5 -> `assets/models/boy.glb`, no longer loaded.)
- Cars (v4): every car is the Ferrari (`ferrari.glb`; SOURCE / LICENCE NOT RECORDED in any CREDITS.md in this repo: confirm before upload); `ferrari-lod.glb` is our decimated copy for traffic. figo/fortuner/street-van are no longer loaded.
- White Eagle Animation Fast Fly by GremorySaiyan (CC-BY 4.0), https://sketchfab.com/3d-models/white-eagle-animation-fast-fly-30203bf39e5145f19c79e83c550139d3 -> `assets/models/bird.glb`.
- New York City. Manhattan by truekit (CC-BY 4.0), https://sketchfab.com/3d-models/new-york-city-manhattan-372bc495b3a941308f4a3198bc45e17b -> `assets/models/manhattan-full.glb` (draco only) and the reduced `manhattan.glb`.
- People + girl animation: Microsoft Rocketbox avatars and animation clips (MIT), github.com/microsoft/Microsoft-Rocketbox -> `girl-tf.glb`, `people/*-tf.glb`.
- Poly Haven models, PBR textures and HDRI (CC0), polyhaven.com, listed in `assets/ph/INDEX.md`.
- Voice: AI voice clone "Mark" (Qwen3-TTS) -> AI disclosure needed in the description.
- SFX (assets/sfx-tf from Wikimedia Commons): "Ferrari 250 GTO, Engine Sound.ogg" (CC BY 4.0); "Glass breaking (Gravity Sound).wav" and "Glass breaking 3 (Gravity Sound).wav" (CC BY 4.0, Gravity Sound); "Car Horn.wav" (CC0); "Church people walking steps with reverb.ogg" (public domain, stephan); "Birds songs and cars passing by.ogg" (public domain, ezwa; downloaded, unused); "Cars passing over bridge.ogg" (public domain, Dsw4).
- SFX also: qubodup impacts (CC0, OpenGameArt), BigSoundBank #0608 street ambience (CC0), WWS Tarpan tram interior (Work With Sounds, CC BY 4.0), Birds_and_Wind Ambient (stone-drop), src/assets/sfx + sfx-library whooshes/thumps (owned library).
