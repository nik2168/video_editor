# Tropical Nik: next Shorts ideas

## Context
User wants new Short ideas based on what's working. Live insights (Data API counters 11-13, Analytics through 11-10):

| Short | Age | Views | Notes |
|---|---|---|---|
| Bullet fired into the sky | 2 d | **8,373** | 81 likes, best so far |
| Feather vs Watermelon | 4 d | 5,768 | 66% avg viewed |
| Knight armor vs bullet | 7 d | 5,393 | 87% avg viewed |
| Earth covered in springs | 3 d | 1,453 | 105% viewed (loops), but low reach |
| Cat on a snowy road (horror) | 1 d | 130 | too early to judge |

What wins: **one plain yes/no physics question about a real object everyone knows** (bullet, armor, fruit), one dramatic 3D impact moment, an answer backed by a real number. Weapons and falling objects get the most views. "What if Earth was ___" gets the least reach.

## Ideas, ranked

1. **"Can a cat survive falling off this sign?"** *(banner + cat + physics)*: the cat from the banner falls off the TROPICAL letters. Real fact: a cat's terminal velocity is about 100 km/h (a human's is about 200), and cats spread out like a parachute. In the vet study of 132 high-rise falls (Whitney & Mehlhaff 1987), 90% survived. Reuses the `hills/` scene and cat model. **Top pick.**
2. **"A bullet dropped vs a bullet fired: which lands first?"**: they land at the same time. This is the classic MythBusters result and a direct sequel to the bullet hit. Reuses the gun-fire-sky shooter and road.
3. **"Can a penny from a skyscraper kill you?"**: no. A penny's terminal velocity is only about 40–80 km/h. It's the falling-object myth again, with the same hook shape as the bullet Short.
4. **"Why do cats always land on their feet?"**: the righting reflex, explained with angular momentum and a slow-motion twist in 3D. Cat model, banner lawn.
5. **"Knock on your car hood in winter"** *(cat + car sequel)*: cats crawl into warm engine bays. Nissan Japan's real #KnockKnockNeko campaign is the source. It's useful and reuses the cat-horror SUV, cat and snow. The cat-horror reach should be confirmed first.
6. **"How far away can you see a candle at night?"** *(banner)*: about 2.6 km (Krisciunas 2015). The lantern on the banner's picnic table, with the camera pulling back across the dusk valley.
7. **"Are you safe in a car when lightning hits?"**: yes, because the metal shell is a Faraday cage. The rubber tires don't matter. A car and lightning make a big graphics moment.
8. **"Can water stop a bullet?"**: yes. A bullet fired into water slows down within about 1 m. Bullet family, with a striking underwater slow-motion shot.

Skip for now: more "What if Earth was ___" ideas (lowest reach).

## Build approach (per pick)
- Scaffold from `src/hyperframes/videos/gun-fire-sky` (shooter, road, captions `build/captions.py`, dial). For banner ideas, use `src/assets/branding/tropical-nik/hills/` (dusk scene, cat).
- Follow the `rushborn-3d-short-look` rules: daylight unless it's a night idea, white captions of 1–2 words, a speedometer for speeds, a plain hook. Mark voice and AI disclosure. No intro. Make it 16:9-ready for the weekly compilation.
- Fact-check every number against its primary source before writing the script.

## Verification
- Re-run the read-only insights script (tool removed; check Studio analytics manually) after 48 h on cat-horror before betting on idea 5.
- After each upload, compare 48 h views with the bullet Short (8.4K).

## New ideas from the 2026 competitor scan (11-15, see docs/tropical-nik-competitors.md)
9. **"What if you dropped a tungsten rod from space?"**: the "rods from God" idea, a ~9 km/s impact over the hills valley. OutwardAnimates got 9.4M + 8.7M on this in its first week. Falling-object family, our proven winner. Try it at **70–90 s**.
10. **"What if you dropped a cat on every planet?"**: Bone Lab's "X on every planet" series (6.4M). The banner cat falls in each planet's gravity and air (Mars lands soft but there's no air, Jupiter is crushing). It turns into a series: "fire a bullet on every planet" comes next.
11. **"Who survives the lightning strike: car vs tree vs open field?"**: StickyBuilds' "A vs B vs C who survives" (14M). It reuses car-lightning.
12. **"Could you survive falling into a volcano / dig to Earth's core?"**: Bernard Films did "dig to the core" (37M). The camera dives down through layers with a depth/temperature dial.
13. **"Which armor stops it?" pick-one sim**: a Kawaken/Automa-style "which one would you choose" soft-body/press sim, 30 s, satisfying, needs no voice. It reuses the armor-bullets plates.
