// Only what is unique to this video lives here. Shared parts are links into kits/3d-kit/js (never edit them for one video: pass options).
import { makeStage, parkWorld } from "./stage.js";
import { loadGirl } from "./girl.js";
import { T, DUR } from "./beats.js";
import { shots } from "./shots.js";
const S = makeStage(), park = await parkWorld(S.renderer), girl = await loadGirl(park.scene);
function place(t) {   /* pure function of t */
  S.setCamera(shots.at(t));
  girl.pose(t, { lookAt: t < T.look ? [0.6, 2.4, 4] : [-0.4, 1.5, 4], smile: 0.4, wide: 0.2 });
}
S.start({ sceneAt: () => park.scene, place, lensAt: () => ({ focus: 3, amt: 0, max: 20 }),   /* amt > 0 = depth of field */
  after(t, g) { g.uExp.value = 1.1; g.uVig.value = 0.14; g.uSplit.value = 0.08; g.uGrain.value = 0.004; g.uSharpen.value = 0.5; } });
