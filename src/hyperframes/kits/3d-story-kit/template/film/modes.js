// This video's own 3D scenes. A mode is async (spec) => { S, at(t, k), html?(dom) => (t) => void }.
//   S       the studio from studio("dark" | "light"): scene, camera, floor, dark flag
//   at      poses everything for time t (seconds into the shot) and k = t / spec.dur. Pure function of t: no clocks, no random.
//   html    optional DOM layer (pinned labels, counters) painted after the WebGL frame
// spec carries the shot's options from shots.py plus dur and beat_times (seconds of each "beats" phrase).
// Rules and worked examples: .claude/skills/3d-story-skill/three.md; the m1 example has 12 real modes (plus debug helpers inspect/pieces/cluster).
import { THREE, V, sm, lerp, model, fit, studio, glide } from "./kit/studio.js";
import { beat, slab, textTex, pins, world, fontsReady } from "./kit/lib3d.js";

export const MODES = {
  // Template mode: a hero object on the dark grid set, a slow orbit-and-push, one label, a second label on the first beat.
  // spec.model = a .glb name in assets/three/models (real downloaded model, the default for any hero object);
  // without it a lettered slab stands in so the scaffold renders before any model exists.
  async demo(spec) {
    await fontsReady();
    const S = studio(spec.set || "dark", { spot: [1.2, 9, 2.5], power: 1 });
    const hero = spec.model ? fit(await model(spec.model), 1.6)
      : slab(1.6, 0.12, 1.0, textTex([spec.text || "YOUR OBJECT"], { w: 1024, h: 640, font: "400 150px Anton" }), 0x111111, { coat: 0.8 });
    if (!spec.model) hero.position.y = 0.06;
    S.scene.add(hero);
    // camera keys: [k, [position], [look-at], fov]; one eased glide over the whole shot
    const cam = glide(S, [[0, [-1.7, 1.35, 2.3], [0, 0.2, 0], 34], [1, [0.9, 1.15, 2.0], [0, 0.25, 0], 32]]);
    const b0 = beat(spec, 0, spec.dur * 0.55);
    return {
      S,
      at: (t, k) => { cam(k); hero.rotation.y = lerp(-0.25, 0.15, k); hero.position.y = (spec.model ? 0 : 0.06) + 0.25 * sm(b0, b0 + 0.6, t); },
      html: (dom) => {
        const p = pins(dom), a = p.add(spec.label || "the hero object"), b = p.add(spec.label2 || "on the beat", "red");
        return (t) => { p.place(a, S, world(hero, 0, 0.32, 0), sm(0.4, 0.9, t)); p.place(b, S, world(hero, 0.75, 0.1, 0.35), sm(b0 + 0.3, b0 + 0.8, t)); };
      },
    };
  },
};
