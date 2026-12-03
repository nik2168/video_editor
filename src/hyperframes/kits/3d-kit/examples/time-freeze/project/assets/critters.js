// time-freeze critters: the bird (white eagle model, CC BY GremorySaiyan; voiced as the pied flycatcher) and the darter dragonfly
// (CC BY Animal Animator, rigged, clips authored at 10x slow motion). Both live on sim time s, so they slow down with the world.
// Positions/paths are set by main.js through update(t, s, o) where o carries the per-line plan (see PLAN below).
import * as THREE from "three";

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const cl = (x) => Math.min(1, Math.max(0, x)), sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };

function fit(scene, len, fwdFix) {   // normalise: longest horizontal extent = len metres, centred, forward = +Z after fwdFix (yaw)
  const g = new THREE.Group(), inner = new THREE.Group(); inner.add(scene); g.add(inner); scene.updateMatrixWorld(true);
  scene.traverse((m) => { if (m.isSkinnedMesh) { m.skeleton.update(); m.frustumCulled = false; } if (m.isMesh) { m.castShadow = true; m.frustumCulled = false; } });
  const b = new THREE.Box3().setFromObject(scene), sz = b.getSize(V(0, 0, 0)), c = b.getCenter(V(0, 0, 0));
  const k = len / Math.max(sz.x, sz.z); scene.position.sub(c); inner.scale.setScalar(k); inner.rotation.y = fwdFix; return g;
}

export async function buildCritters({ scene, load, q }) {
  const birdG = await load("bird.glb"), flyG = await load("dragonfly.glb");
  const bird = fit(birdG.scene, 0.62, +(q("birdyaw") ?? -Math.PI / 2)), fly = fit(flyG.scene, 0.065, +(q("flyyaw") ?? -Math.PI / 2));   // both models face +X: turn them to +Z
  scene.add(bird, fly);
  fly.traverse((m) => { if (m.isMesh) [].concat(m.material).forEach((x) => { if (x.isMeshBasicMaterial) { const n = new THREE.MeshStandardMaterial({ map: x.map, color: x.color, transparent: x.transparent, alphaTest: x.alphaTest, side: x.side, roughness: 0.35, metalness: 0.1 }); m.material = n; } }); });   // the export is unlit: light it
  const bMix = new THREE.AnimationMixer(birdG.scene), bAct = bMix.clipAction(birdG.animations[0]); bAct.play();
  const fMix = new THREE.AnimationMixer(flyG.scene), fActs = {}; for (const c of flyG.animations) { const a = fMix.clipAction(c); a.play(); a.setEffectiveWeight(0); fActs[c.name.replace(/^\d+_/, "")] = a; }
  const setFly = (mix) => { for (const n in fActs) fActs[n].setEffectiveWeight(0); for (const n in mix) { const a = fActs[n]; if (!a) continue; a.setEffectiveWeight(mix[n][0]); const d = a.getClip().duration; a.time = ((mix[n][1] % d) + d) % d; } fMix.update(0); };
  return { bird, fly, update(o) {
    // bird: o.bird = { vis, pos, dir (unit), flapT }  dragonfly: o.fly = { vis, pos, yaw, pitch, clip: { name: [w, time] } }
    bird.visible = !!o.bird?.vis; if (bird.visible) { bird.position.copy(o.bird.pos); const d = o.bird.dir; bird.rotation.set(-Math.asin(Math.max(-1, Math.min(1, d.y))), Math.atan2(d.x, d.z), o.bird.bank ?? 0, "YXZ"); bAct.time = (o.bird.flapT % bAct.getClip().duration + bAct.getClip().duration) % bAct.getClip().duration; bMix.update(0); }
    fly.visible = !!o.fly?.vis; if (fly.visible) { fly.position.copy(o.fly.pos); fly.rotation.set(o.fly.pitch ?? 0, o.fly.yaw ?? 0, o.fly.roll ?? 0, "YXZ"); setFly(o.fly.clip || { Idle_Perched: [1, 0] }); }
  } };
}
