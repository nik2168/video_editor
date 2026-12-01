// giant-light LONG: pedestrians. Microsoft Rocketbox adults (MIT), walk + idle clips converted with build/rb_to_glb.py.
// Sidewalk walkers + a few people crossing the avenue. When she starts to grow (react time) the nearer ones stop, turn to her and look up.
// Seek-safe: every person is a pure function of t (seeded start + speed, clip time = t + phase, weights from t). No Math.random.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { clone as skClone } from "three/addons/utils/SkeletonUtils.js";

const hash = (n) => { const s = Math.sin(n * 91.7 + 0.3) * 43758.5453; return s - Math.floor(s); };
const cl = (x) => Math.min(1, Math.max(0, x)), sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const FILES = ["Male_Adult_03", "Female_Adult_02", "Male_Adult_09", "Female_Adult_11"];
const wrap = (v, lo, hi) => { const s = hi - lo; return ((((v - lo) % s) + s) % s) + lo; };

export function stripRootMotion(clip) {   // keep the bob and sway, drop the forward travel baked into the clip (travel is driven in code)
  for (const tr of clip.tracks) { if (!tr.name.endsWith(".position")) continue; const v = tr.values, n = v.length / 3;
    for (let c = 0; c < 3; c++) { let lo = Infinity, hi = -Infinity; for (let i = 0; i < n; i++) { lo = Math.min(lo, v[i * 3 + c]); hi = Math.max(hi, v[i * 3 + c]); }
      const d = v[(n - 1) * 3 + c] - v[c]; if (hi - lo > 0 && Math.abs(d) > 0.5 * (hi - lo)) for (let i = 0; i < n; i++) v[i * 3 + c] -= d * (i / (n - 1)); } }
}

export async function buildPeople(parent, { count = 14, crossers = 5, zMax = 130, lawn = 0, lawnC = [22, -8], lawnR = 22, red = null } = {}) {
  const gl = new GLTFLoader(), group = new THREE.Group(); parent.add(group);
  const rigs = await Promise.all(FILES.map(async (f) => {
    const g = await gl.loadAsync(`assets/models/people/${f}.glb`), walk = g.animations.find((a) => /walk/.test(a.name)), idle = g.animations.find((a) => /idle/.test(a.name));
    const probe = new THREE.Group(); probe.add(g.scene); probe.updateMatrixWorld(true); const bb = new THREE.Box3().setFromObject(g.scene), s = 1.74 / Math.max(1e-6, bb.max.y - bb.min.y);
    probe.scale.setScalar(s); probe.updateMatrixWorld(true);
    let pel = null; g.scene.traverse((b) => { if (!pel && /Pelvis$/.test(b.name)) pel = b; });
    const mx = new THREE.AnimationMixer(g.scene); mx.clipAction(walk).play(); mx.setTime(0); probe.updateMatrixWorld(true); const p0 = pel.getWorldPosition(new THREE.Vector3());
    mx.setTime(walk.duration - 1e-3); probe.updateMatrixWorld(true); const d = pel.getWorldPosition(new THREE.Vector3()).sub(p0); d.y = 0; mx.stopAllAction(); mx.uncacheRoot(g.scene);
    stripRootMotion(walk); probe.remove(g.scene);
    return { scene: g.scene, walk, idle, s, speed: d.length() / walk.duration, yaw: Math.atan2(d.x, d.z) };   // yaw = the clip's own walking direction
  }));
  const people = [], up = new THREE.Vector3(0, 1, 0);
  const make = (i, spec) => {
    const R = rigs[i % rigs.length], o = skClone(R.scene), w = new THREE.Group(), turn = new THREE.Group(); turn.add(o); w.add(turn); group.add(w);
    o.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.frustumCulled = false; } });
    const k = 0.94 + 0.12 * hash(i + 3); turn.scale.setScalar(R.s * k);
    const mx = new THREE.AnimationMixer(o), aw = mx.clipAction(R.walk), ai = mx.clipAction(R.idle); aw.play(); ai.play();
    let head = null; o.traverse((b) => { if (!head && /Head$/.test(b.name)) head = b; });
    if (spec.red) o.traverse((m) => { if (m.isMesh) { const mats = [].concat(m.material).map((x) => { const c = x.clone(); if (c.color) c.color.setRGB(1, 0.13, 0.1); if (c.emissive) c.emissive.setRGB(0.5, 0.02, 0.02); return c; }); m.material = mats.length === 1 ? mats[0] : mats; } });   /* the one person in red */
    people.push({ w, turn, mx, aw, ai, head, R, k, ph: 7 * hash(i + 31), ...spec, v: spec.stand ? 0 : R.speed * k * (0.92 + 0.16 * hash(i + 23)) });
  };
  for (let i = 0; i < count; i++) { const side = i % 2 ? 1 : -1, dir = hash(i + 11) > 0.5 ? 1 : -1; make(i, { kind: "side", x: side * (9.9 + 2.2 * hash(i + 7)), z0: -zMax + 2 * zMax * hash(i + 19), dir, stand: i % 6 === 5 }); }
  for (let j = 0; j < crossers; j++) { const i = count + j, dir = j % 2 ? 1 : -1; make(i, { kind: "cross", x0: -9 + 18 * hash(i + 5), z: (j < 4 ? -31 - 2.6 * hash(i + 9) : -58 - 6 * hash(i + 9)), dir, stand: false }); }
  for (let j = 0; j < lawn; j++) { const i = count + crossers + j; let x0 = lawnC[0] + (hash(i + 41) - 0.5) * 2 * lawnR, z0 = lawnC[1] + (hash(i + 43) - 0.5) * 2 * lawnR;   /* people out on the lawn */
    if (red && Math.hypot(x0 - red[0], z0 - red[1]) < 2.4) x0 += 3.5; x0 = Math.max(16.2, x0); make(i, { kind: "lawn", x0, z0, a: hash(i + 47) * 6.2832, stand: j % 4 === 0 }); }
  if (red) make(count + crossers + lawn, { kind: "lawn", x0: red[0], z0: red[1], a: red[2], stand: true, red: true });
  const posAt = (p, t) => p.kind === "lawn" ? [p.x0 + Math.sin(p.a) * p.v * t, p.z0 + Math.cos(p.a) * p.v * t] : p.kind === "side" ? [p.x, wrap(p.z0 + p.dir * p.v * t, -zMax, zMax)] : [wrap(p.x0 + p.dir * p.v * t, -9.6, 9.6), p.z];
  const tmpQ = new THREE.Quaternion(), parQ = new THREE.Quaternion(), pitchQ = new THREE.Quaternion();
  return { group, red: people.find((p) => p.red) || null, update(t, react = Infinity) {
    for (const p of people) {
      const tr = react + 0.35 * hash(p.ph * 13), near = p.kind === "cross" || Math.abs(posAt(p, Math.min(t, tr))[1]) < 70, r = near ? sm(tr, tr + 0.7, t) : 0;
      const [x, z] = posAt(p, near && t > tr ? tr : t); p.w.position.set(x, p.kind === "lawn" ? 0.3 : 0.16 * (p.kind === "side" ? 1 : 0), z);
      const travel = p.kind === "lawn" ? p.a : p.kind === "side" ? (p.dir > 0 ? 0 : Math.PI) : (p.dir > 0 ? Math.PI / 2 : -Math.PI / 2), face = p.stand && !r && p.kind !== "lawn" ? (x > 0 ? -Math.PI / 2 : Math.PI / 2) : travel;
      const toHer = Math.atan2(-x, -z); let dy = toHer - face; dy = Math.atan2(Math.sin(dy), Math.cos(dy));
      p.turn.rotation.y = face + dy * r - p.R.yaw;
      const walkW = p.stand ? 0 : 1 - r; p.aw.setEffectiveWeight(walkW); p.ai.setEffectiveWeight(1 - walkW); p.mx.setTime(t + p.ph);
      if (p.head && r > 0.001) {   // look up at her: pitch the head about its own right axis, in world space
        p.w.updateMatrixWorld(true); const f = new THREE.Vector3(Math.sin(face + dy * r), 0, Math.cos(face + dy * r)), ax = f.clone().cross(up).normalize();
        p.head.getWorldQuaternion(tmpQ); pitchQ.setFromAxisAngle(ax, -0.5 * r); tmpQ.premultiply(pitchQ); p.head.parent.getWorldQuaternion(parQ); p.head.quaternion.copy(parQ.invert().multiply(tmpQ)); }
    }
  } };
}
