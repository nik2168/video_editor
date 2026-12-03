// time-freeze cast. Pure functions of (t real, s sim, gt girl clock). No Math.random.
// girl (rb08 + Rocketbox clips, root travel stripped in girl.js): standing on the crosswalk when the world freezes, shocked; walks
//   (feet planted: position = integral of her speed, clip phase = distance / stride) to the boy, takes him by the back and shoves him
//   ahead, away from the Ferrari's path, in slow-mo; she keeps going a step, stops. The boy is pulled into her time when she touches him.
// boy (Rocketbox rb06, MIT; the stone-drop boy): same rig + pose code as the girl (girl.js). Later he is the one who gets slapped.
// crowd: Rocketbox adults walking / running / on the phone, on sim time (frozen with the world, slow in the slow-mo lines).
import * as THREE from "three";
import { clone as skClone } from "three/addons/utils/SkeletonUtils.js";
import { loadGirl } from "./girl.js";
import { ferAt } from "./crash.js";
import { L, T, SIM, girlT, simT } from "./beats.js";
import { S_LAND, S_WIND, S_SLAP } from "./gag.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const cl = (x) => Math.min(1, Math.max(0, x)), sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const hash = (n) => { const s = Math.sin(n * 91.7 + 0.3) * 43758.5453; return s - Math.floor(s); };
const SW = 0.15;   // sidewalk top
const kerbY = (x) => SW * sm(8.85, 9.15, Math.abs(x));

// ---- key places (metres). +Z = south (the Ferrari's way); the Ferrari lands and slides north-east of the boy, so the shove goes the other way
export const BOY0 = V(10.6, SW, 7.2);
const PDIR = V(0.76, 0, -0.65).normalize(), PYAW = Math.atan2(PDIR.x, PDIR.z);
const G_GRAB = BOY0.clone().addScaledVector(PDIR, -0.6);
const BOY_V = 1.25;   // his walking speed (north, -Z) before the freeze
export const GAG0 = L.n6.s - 0.3;   // from here on the boy and the girl are at the bench (the slap gag)
export const BG = V(11.8, SW, -4.3);   // the gag: the boy, mid-sidewalk between two benches, in open sun; shot from the park side so the avenue is behind them
// her clock at: walk start ("...right before this car" ), the grab, safe
const GW0 = girlT(L.n4.s + 0.2), GG = girlT(T.grab);
// integrate a speed curve v(x) from a to b (deterministic, seek-safe)
const integ = (v, a, b, dt = 1 / 240) => { let d = 0; for (let x = a; x < b; x += dt) d += v(Math.min(b, x + dt / 2)) * Math.min(dt, b - x); return d; };

async function rig(load, file) { const g = await load(file); return { scene: g.scene, clips: Object.fromEntries(g.animations.map((a) => [a.name, a])) }; }
function stripRoot(clip) {   // in-place: remove net travel of the pelvis (the clips are "static" but keep any drift out)
  for (const tr of clip.tracks) { if (!/Pelvis\.position$|Bip01\.position$/.test(tr.name)) continue; const v = tr.values, n = v.length / 3;
    for (const c of [0, 2]) { const d = v[(n - 1) * 3 + c] - v[c]; clip.userData = clip.userData || {}; clip.userData.travel = Math.max(clip.userData.travel || 0, Math.abs(d)); for (let i = 0; i < n; i++) v[i * 3 + c] -= d * (i / (n - 1)); } }
}
function person(R, scene, h = 1.74) {   // one Rocketbox instance with a clip mixer, height-fitted, feet on y = 0 at its group origin
  const o = skClone(R.scene), w = new THREE.Group(), turn = new THREE.Group(); turn.add(o); w.add(turn); scene.add(w);
  o.traverse((m) => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; m.frustumCulled = false; } });
  w.updateMatrixWorld(true); o.traverse((m) => { if (m.isSkinnedMesh) { m.skeleton.update(); m.computeBoundingBox?.(); } }); let head = null, foot = null; o.traverse((b) => { if (!head && /Bip01[ _]Head$/.test(b.name)) head = b; if (!foot && /Bip01[ _]L[ _]Toe0$/.test(b.name)) foot = b; });
  const hy = head && foot ? head.getWorldPosition(new THREE.Vector3()).y - foot.getWorldPosition(new THREE.Vector3()).y : 0; turn.scale.setScalar(hy > 1e-6 ? (h * 0.9) / hy : 1);   // head bone sits ~0.9 of standing height above the toes
  const mx = new THREE.AnimationMixer(o), acts = {}; for (const n in R.clips) { const a = mx.clipAction(R.clips[n]); a.play(); a.setEffectiveWeight(0); acts[n] = a; }
  let pel = null; o.traverse((b) => { if (!pel && /Bip01[ _]Pelvis$/.test(b.name)) pel = b; }); w.updateMatrixWorld(true); const unit = pel ? pel.parent.getWorldScale(new THREE.Vector3()).x : 1;
  const speed = Object.fromEntries(Object.entries(R.clips).map(([n, c]) => [n, (c.userData?.travel || 0) * unit / c.duration]));   // the clip's own ground speed (m/s): feet stay planted when travel = speed x clip time
  return { w, turn, o, mx, acts, speed, set(mix) { for (const n in acts) acts[n].setEffectiveWeight(0); for (const n in mix) { const a = acts[n]; if (!a) continue; a.setEffectiveWeight(mix[n][0]); const d = a.getClip().duration; a.time = ((mix[n][1] % d) + d) % d; } mx.update(0); } };
}

export async function buildCast({ scene, load }) {
  const girl = await loadGirl(scene);
  const R = { man: await rig(load, "people/man-tf.glb"), f02: await rig(load, "people/Female_Adult_02-tf.glb"), m09: await rig(load, "people/Male_Adult_09-tf.glb") };
  // ---- boy: Rocketbox rb06 (the stone-drop boy), same Bip01 rig and pose code as the girl; walk / run borrowed from the adult male clips
  const boy = await loadGirl(scene, { file: "assets/models/boy-rb06.glb", clips: ["m_walk_neutral_01", "m_run_neutral"].map((n) => R.man.clips[n].clone()), height: 1.66, idle: "m_idle_neutral_01", lighten: false });
  const BWALK = boy.speed.m_walk_neutral_01 > 0.3 ? boy.speed.m_walk_neutral_01 : 1.32, bw = boy.root;
  for (const r of Object.values(R)) for (const c of Object.values(r.clips)) stripRoot(c);
  // ---- his open water bottle (right hand) and the water it throws when the crash makes him flinch: frozen as a beaded ribbon in mid-air
  const bottle = new THREE.Group(), plastic = new THREE.MeshPhysicalMaterial({ color: 0xcfe6ff, roughness: 0.08, transmission: 0.0, transparent: true, opacity: 0.45, envMapIntensity: 2 });
  { const body = new THREE.Mesh(new THREE.CylinderGeometry(0.033, 0.033, 0.17, 20), plastic), neck = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.03, 0.04, 16), plastic), label = new THREE.Mesh(new THREE.CylinderGeometry(0.0335, 0.0335, 0.06, 20, 1, true), new THREE.MeshStandardMaterial({ color: 0x2c7fd6, roughness: 0.5 }));
    neck.position.y = 0.105; bottle.add(body, neck, label); bottle.traverse((m) => { if (m.isMesh) m.castShadow = true; }); scene.add(bottle); }
  const NW = 150, water = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshStandardMaterial({ color: 0xeaf6ff, roughness: 0.03, metalness: 0.0, transparent: true, opacity: 0.5, envMapIntensity: 5, depthWrite: false }), NW);
  water.frustumCulled = false; water.castShadow = false; scene.add(water);
  const drops = Array.from({ length: NW }, (_, i) => { const e = hash(i * 1.37), core = i < 90;
    return { sl: 0.18 + 0.44 * (core ? i / 90 : e), v: V(0.25 + 0.25 * (hash(i + 3.1) - 0.5) * (core ? 0.3 : 1.6), 0.95 + 0.5 * (hash(i + 5.3) - 0.5) * (core ? 0.3 : 1.5), -2.35 + 0.5 * (hash(i + 7.7) - 0.5) * (core ? 0.3 : 1.4)), r: core ? 0.006 + 0.006 * hash(i + 9.9) : 0.003 + 0.004 * hash(i + 11.1) }; });
  const WATER0 = V(10.83, 1.02, 7.0);   // bottle mouth at the freeze (set from the posed rig below), he walks north at BOY_V before that
  const m4 = new THREE.Matrix4(), qI = new THREE.Quaternion(), zero = new THREE.Matrix4().makeScale(0, 0, 0), sv = V(1, 1, 1), pv = V(0, 0, 0);
  // ---- crowd (sim time). kind: walk | run | phone ; x lane, z0 at sim 0, dir (+1 south / -1 north), clip phase
  const crowd = [], kinds = [];
  const add = (r, spec) => { const p = person(R[r], scene, spec.h ?? 1.72 + 0.1 * hash(crowd.length + 3)); crowd.push({ p, ...spec, ph: 3 * hash(crowd.length * 1.7) }); };
  // the runner (montage "every person"): jogging south toward the crash on the east sidewalk, frozen mid-stride
  add("man", { kind: "run", clip: "m_run_neutral", x: 11.0, z0: -16.5 - 3.4 * SIM.freeze, dir: 1, v: 3.4, ph: 0.31 });
  const spots = [ // east sidewalk (north of the crash), west sidewalk, crossers at the north crosswalk
    ["f02", "walk", 12.9, -26, 1], ["m09", "phone", 13.6, -21, 0], ["f02", "walk", 10.6, -34, -1], ["m09", "walk", 12.2, -42, 1], ["man", "walk", 11.4, 16, -1], ["f02", "walk", 13.2, 22, 1],
    ["m09", "walk", -11.0, -18, 1], ["f02", "phone", -12.6, -9.5, 0], ["man", "walk", -10.4, 12, -1], ["f02", "walk", -12.0, 20, 1], ["m09", "walk", -11.6, -30, -1], ["man", "phone", -12.9, 26, 0],
    ["man", "walk", -10.8, -24, 1], ["f02", "walk", -12.2, -15, -1], ["m09", "phone", -13.0, -20.5, 0], ["f02", "walk", -11.5, -27, 1], ["m09", "walk", -10.9, -13, -1], ["man", "walk", -12.4, -32, 1],
    ["f02", "cross", -4.0, -10.4, 1], ["m09", "cross", -6.5, -9.6, 1], ["man", "cross", 5.5, -10.2, -1],
  ];
  spots.forEach(([r, kind, x, z, dir]) => add(r, { kind, x, z0: z, dir, v: kind === "cross" ? 1.3 : kind === "phone" ? 0 : 1.25 + 0.15 * hash(x + z) }));
  // lines 6-8: the road ahead of the bird is alive: people crossing, a couple jogging over, timed (sim clock) to be in its lane as it arrives
  { const B0s = simT(L.n6.s - 0.6), arrive = (z) => B0s + (13 - z) / 9;
    [["f02", -3, 5.6, 1, 0], ["m09", -8.5, 2.3, -1, 0], ["man", -12, 6.3, 1, 1], ["f02", -17, 2.0, -1, 0], ["m09", -21.5, 5.9, 1, 0], ["f02", -26, 2.6, 1, 1], ["man", -31, 6.0, -1, 0], ["m09", -36, 2.2, 1, 0], ["f02", -41, 5.5, -1, 0],
      // the dragonfly stretch (the world at 0.12x, the bird only gets from z -43 to -50): a knot of people mid-stride just ahead of it
      ["man", -48.5, 5.5, -1, 0, 7.5], ["f02", -51, 2.5, 1, 1, 7.6], ["m09", -53.5, 6.3, 1, 0, 7.6], ["f02", -56.5, 3.4, -1, 0, 7.6], ["man", -60, 5.2, 1, 0, 7.6], ["m09", -64, 2.2, -1, 1, 7.6], ["f02", -69, 4.4, 1, 0, 7.6]]
      .forEach(([r, z, xT, dir, run, sT], i) => { const v = run ? 3.0 + 0.4 * hash(i + 2.2) : 1.2 + 0.25 * hash(i + 4.4); add(r, { kind: "cross", x: xT - dir * v * (sT ?? arrive(z)), z0: z, dir, v, late: 1, clip: run ? (r === "f02" ? "f_run_neutral_01" : "m_run_neutral") : undefined }); }); }
  // walking speeds (m/s at 1x) of the clips, for planted feet
  const VN = girl.speed.f_walk_neutral_01, VF = girl.speed.f_walk_fast_01, DN = girl.acts?.f_walk_neutral_01 ? 0 : 0;
  const durOf = (n) => girl.clipDur(n);
  // her speed (girl clock): still until GW0 (shocked, looking at the car), a hesitant start, a steady walk, through the grab she
  // keeps her momentum and shoves, then two slowing steps and she stops
  const VMAX = 1.3, vGirl = (g) => g < GW0 ? 0 : g < GG ? VMAX * sm(GW0, GW0 + 1.3, g) : VMAX * (1 + 0.15 * Math.sin(Math.PI * cl((g - GG) / 0.5))) * (1 - sm(GG + 0.3, GG + 1.8, g));
  const DGRAB = integ(vGirl, GW0, GG), G_START = G_GRAB.clone().addScaledVector(PDIR, -DGRAB);
  const gDist = (g) => integ(vGirl, GW0, g);
  const gPhase = (g) => integ((x) => { const v = vGirl(x), f = cl((v - VN) / (VF - VN)); return v / ((1 - f) * VN * durOf("f_walk_neutral_01") + f * VF * durOf("f_walk_fast_01")); }, GW0, g);
  // the boy once she touches him: a stumble forward (on her clock), then he gets his feet back
  const vBoy = (g) => g < GG ? 0 : 2.3 * sm(GG, GG + 0.25, g) * (1 - sm(GG + 0.4, GG + 1.8, g));
  // ---- moving traffic in the two west lanes (sim time; frozen with the world, slow in the slow-mo lines)
  // all Ferraris (a decimated copy, exterior only), each a different paint. Left-hand traffic: the hero drives south on the east side,
  // so both west lanes run north (-Z); one speed per lane so nobody drives through the car ahead.
  const { fitCar } = await import("./park.js"), { paint, satin } = await import("./crash.js");
  const lod = (await load("ferrari-lod.glb")).scene; { const drop = []; lod.traverse((m) => { if (!m.isMesh) return; if (/Alcantra|Leather|Seat|Stitch|Speaker|Cluster|Floor|Plastic_INT|Navigation|Steer|Carbon_Int|Chrome_Engine|Alpha/.test([].concat(m.material)[0].name)) drop.push(m); else { if (!m.geometry.attributes.normal) m.geometry.computeVertexNormals(); satin(m); } }); drop.forEach((m) => m.removeFromParent()); }
  const tints = [0xc40f1c, 0xf2c200, 0x18181a, 0x1247b5, 0xb4b8be, 0x0d6a38, 0xe8590c, 0x5a1a8a, 0x0e8fa0, 0x7a0d14];
  const traffic = Array.from({ length: 20 }, (_, j) => { const lane = j % 2, x = lane ? -6.0 : -2.3, obj = paint(lod.clone(true), tints[(j * 3 + lane) % tints.length]), car = fitCar(obj, 4.7, Math.PI);
    obj.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
    const g = new THREE.Group(); g.add(car); scene.add(g); return { g, x, dir: -1, ph: ((j >> 1) + 0.5 * lane + 0.3 * (hash(j + 5) - 0.5)) / 10, v: lane ? 10.5 : 12.5 }; });
  const tz = (c, s) => ((((c.ph * 520 + c.dir * c.v * s) % 520) + 520) % 520) - 260;
  for (const c of traffic) { const z = tz(c, SIM.freeze); c.inCrash = z > -16 && z < 34; }   // nobody drives through the crash: those cars sit out lines 1-5
  const clipOf = (c) => c.clip || (c.kind === "run" ? (c.p.acts.m_run_neutral ? "m_run_neutral" : "f_run_neutral_01") : c.kind === "phone" ? Object.keys(c.p.acts).find((n) => /phone/.test(n)) : Object.keys(c.p.acts).find((n) => /walk_neutral/.test(n)));

  const waterPt = () => WATER0.clone().add(V(0.05, -0.07, -0.23));
  const Y = V(0, 1, 0), qA = (ax, a) => new THREE.Quaternion().setFromAxisAngle(ax, a), mixV = (a, b, k) => a.clone().lerp(b, k), arr = (v) => v.toArray();
  // ---- the gag: they stand chatting by the park wall, half open to the road; she is at his front-left
  const FB = V(0.86, 0, -0.5).normalize(), LB = V(FB.z, 0, -FB.x), BYAW = Math.atan2(FB.x, FB.z);
  const GP = V(BG.x + 0.33, SW, BG.z - 0.45), GYAW = Math.atan2(BG.x - GP.x, BG.z - GP.z) + 0.3, FG = V(Math.sin(GYAW), 0, Math.cos(GYAW)), RG = V(-FG.z, 0, FG.x);
  const DHIT = LB.clone().multiplyScalar(-0.85).addScaledVector(FB, -0.35).normalize();   // the way the hand (and then his head) goes
  const CHEEK = [0.05, 0.03, 0.092];   // left cheek in head space (left, up, forward)
  const api = { girl, boy, crowd, boyHead: () => boy.head(), cheek: () => boy.headPt(...CHEEK), flyYaw: BYAW + Math.PI / 2, gagF: FB, gagL: LB, waterPt, boyChest: () => bw.position.clone().add(V(0, 1.2, 0)), girlHead: () => girl.head(), update(t, s, gt, camera) {
    // ---- crowd
    for (const c of crowd) { const cross = c.kind === "cross", d = c.dir * c.v * s, x = cross ? c.x + d : c.x, z = cross ? c.z0 : c.z0 + d;
      c.p.w.position.set(x, kerbY(x), z); c.p.w.visible = c.late ? t >= GAG0 && Math.abs(x) < 16 && !(x > 9 && Math.abs(z - BG.z) < 4) : !(t >= GAG0 && x > 9 && Math.abs(z - BG.z) < 4);   // nobody walks through the slap; the road-crossers only exist from line 6
      c.p.turn.rotation.y = c.kind === "phone" ? (x > 0 ? -Math.PI / 2 : Math.PI / 2) + 0.4 * hash(c.z0) : cross ? (c.dir > 0 ? Math.PI / 2 : -Math.PI / 2) : (c.dir > 0 ? 0 : Math.PI);
      const n = clipOf(c), dur = c.p.acts[n].getClip().duration, sp = c.p.speed[n];   // stride-matched: clip time = metres travelled / the clip's own speed
      c.p.set({ [n]: [1, c.ph * dur + (sp > 0.2 && c.v > 0 ? c.v * s / sp : s)] }); }
    if (t >= GAG0) return;
    // ---- boy: walking north with his water bottle until the freeze, frozen mid-step; she shoves him ahead (his clock = hers from the touch)
    const ss = Math.min(s, SIM.freeze), walkZ = BOY0.z - BOY_V * (ss - SIM.freeze), bd = integ(vBoy, GG, Math.max(GG, gt));
    const p = V(BOY0.x, SW, walkZ).addScaledVector(PDIR, bd), stopB = sm(GG + 1.5, GG + 2.1, gt);
    const bPh = 0.4 + (BOY_V * (ss + 4) + bd) / BWALK;   // stride-matched: clip seconds = metres walked / the clip's own speed
    const byaw = Math.PI + (PYAW - Math.PI) * sm(GG, GG + 0.7, gt) - 0.5 * sm(GG + 1.6, GG + 2.4, gt), bf = V(Math.sin(byaw), 0, Math.cos(byaw)), br = V(-bf.z, 0, bf.x);
    const car = ferAt(Math.max(s, -1)), carP = [car[0], car[1] + 0.5, car[2]], flinch = sm(0.12, 0.4, s), shove = sm(GG + 0.05, GG + 0.3, gt) * (1 - sm(GG + 0.5, GG + 1.5, gt));
    bw.position.set(p.x, 0, p.z); bw.rotation.set(0, byaw, 0);
    const hold = p.clone().add(V(0, 1.02 + 0.06 * flinch, 0)).addScaledVector(bf, 0.27).addScaledVector(br, 0.13);   // the bottle, carried in front of him
    boy.pose(gt, { mix: { m_walk_neutral_01: [1 - stopB, bPh] }, y: kerbY(p.x), lookAt: carP, lookW: 0.9 * flinch * (1 - 0.6 * shove), wide: 0.7 * flinch, brow: 0.6 * flinch, jaw: 0.2 * flinch,
      bend: [br.x, 0, br.z, 0.32 * shove - 0.08 * flinch * (1 - sm(GG, GG + 0.3, gt))], grab: 0.92, grabAt: arr(hold), grabPole: arr(p.clone().add(V(0, 0.8, 0)).addScaledVector(br, 0.5).addScaledVector(bf, -0.2)) });
    // bottle in his right hand, tipped forward by the flinch; water ribbon
    { const tip = sm(0.15, 0.5, Math.min(s, SIM.freeze + 0.5)); bottle.position.copy(boy.wrist()).addScaledVector(bf, 0.07).add(V(0, 0.03, 0)); bottle.quaternion.copy(qA(Y, byaw).multiply(qA(V(1, 0, 0), 0.2 + 1.15 * tip))); }
    bottle.visible = water.visible = true;
    drops.forEach((d, i) => { const age = s - d.sl; if (age < 0) { water.setMatrixAt(i, zero); return; }
      pv.copy(WATER0).add(V(0, 0, -BOY_V * (d.sl - SIM.freeze))).addScaledVector(d.v, age); pv.y -= 4.9 * age * age; if (pv.y < SW + 0.005) { water.setMatrixAt(i, zero); return; }
      const st = 1 + 0.7 * Math.min(1, age * 4) * (i < 90 ? 1 : 0); sv.set(d.r, d.r * (i < 90 ? 1 / Math.sqrt(st) : 1), d.r * st); qI.setFromUnitVectors(V(0, 0, 1), d.v.clone().add(V(0, -9.8 * age, 0)).normalize()); m4.compose(pv, qI, sv); water.setMatrixAt(i, m4); });
    water.instanceMatrix.needsUpdate = true;
    // ---- girl
    const g = gt, v = vGirl(g), dist = gDist(g), gp = G_START.clone().addScaledVector(PDIR, dist), f = cl((v - VN) / (VF - VN)), walkW = cl(v / 0.45), ph = gPhase(g);
    const mix = { f_walk_neutral_01: [walkW * (1 - f), ph * durOf("f_walk_neutral_01")], f_walk_fast_01: [walkW * f, ph * durOf("f_walk_fast_01")] };
    const toCar = Math.atan2(carP[0] - gp.x, carP[2] - gp.z), shock = sm(SIM.open + 1.0, SIM.open + 1.5, t);   // she sees the impact
    const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a)), stand = PYAW + 0.75 * wrap(toCar - PYAW);   // shortest-way blends
    const yaw = PYAW + wrap(stand - PYAW) * (1 - sm(GW0, GW0 + 0.9, g));
    const back = boy.spine2().addScaledVector(PDIR, -0.13).add(V(0, 0.02, 0));
    const lookBoy = sm(GW0 - 0.3, GW0 + 0.6, g) * (1 - sm(GG + 0.9, GG + 1.5, g));
    const look = V(...carP).lerp(boy.head(), lookBoy);
    const m = { mix, y: kerbY(gp.x), lookAt: look.toArray(), lookW: 0.9, wide: (0.55 - 0.3 * lookBoy) * shock, brow: 0.55 * shock, jaw: 0.08 * shock,
      lean: 0.16 * sm(GG - 0.1, GG + 0.25, g) * (1 - sm(GG + 0.45, GG + 1.2, g)), grab: sm(GG - 0.4, GG, g) * (1 - sm(GG + 0.7, GG + 1.1, g)), grabAt: back.toArray() };
    girl.root.position.set(gp.x, 0, gp.z); girl.root.rotation.y = yaw; girl.pose(g, m);
  },
  // the slap gag (sim time s; v = seconds after the hand lands). Chat -> the fly lands, he freezes -> she winds up -> slow-mo swing, the fly
  // gets away -> the hit: his head snaps, he staggers a step, hand to his cheek, "what?!"; she covers her mouth, then the shrug and a smile.
  gag(s, gt) {
    const v = s - S_SLAP, hit = v > 0, hold = sm(S_LAND - 0.2, S_LAND + 0.15, s), chat = 1 - hold;
    // ---- boy
    const kn = !hit ? 0 : Math.sin(Math.min(v, 0.07) / 0.07 * Math.PI / 2) * (0.3 + 0.7 * Math.exp(-Math.max(0, v - 0.07) * 3.5)) * (1 - sm(0.6, 1.2, v));
    const pain = hit ? sm(0, 0.04, v) * (1 - sm(0.3, 0.55, v)) : 0, what = hit ? sm(0.9, 1.3, v) : 0, st = hit ? sm(0.03, 0.32, v) : 0, sw = hit ? sm(0.06, 0.34, v) : 0;
    const gHead = GP.clone().add(V(0, 1.56, 0)), bHead0 = BG.clone().add(V(0, 1.52, 0)), flyEye = bHead0.clone().addScaledVector(LB, 0.4).addScaledVector(FB, 0.22).add(V(0, -0.06, 0));
    const toGirl = hit ? sm(0.7, 1.2, v) : chat;
    bw.position.set(BG.x, 0, BG.z); bw.rotation.set(0, BYAW, 0);
    const bm = { mix: { m_gestic_listen_excited_01: [0.55 * chat, s], m_gestic_laugh_low: [0.25 * chat, s + 3], m_gestic_shrug_01: [0.7 * sm(1.5, 2.0, v) * (1 - sm(3.1, 3.6, v)), Math.max(0, v - 1.5)] }, y: SW,
      lookAt: arr(mixV(flyEye, gHead, toGirl)), lookW: hit ? Math.max(1 - sm(0, 0.05, v), toGirl) : 0.9, headW: hit ? 0.7 * toGirl : 0.6 * chat,   /* he looks at her mostly with his eyes: the camera keeps a three-quarter face, not a flat profile */
      headQ: qA(Y, -0.6 * kn - 0.3 * hold * (1 - toGirl * (hit ? 1 : 0))).multiply(qA(FB, 0.14 * kn)), twist: 0.3 * what + 0.3 * chat,   /* the fly lands: he turns his face a little away from it; the slap knocks it further */
      bend: [FB.x, 0, FB.z, hit ? 0.16 * sm(0, 0.15, v) * (0.3 + 0.7 * (1 - sm(0.3, 1.0, v))) : 0],
      stagger: hit ? { side: "R", hip: arr(DHIT.clone().multiplyScalar(0.13 * st).add(V(0, -0.03 * Math.sin(Math.PI * st), 0))), foot: arr(DHIT.clone().multiplyScalar(0.26 * sw).add(V(0, 0.08 * Math.sin(Math.PI * sw), 0))) } : null,
      smile: 0.14 * chat, wide: 0.4 * hold * (hit ? 0 : 1) + 0.55 * what, brow: 0.3 * hold * (1 - pain) + 0.4 * what, jaw: 0.03 * pain + 0.16 * what,   /* this head distorts round the nose and mouth with big morphs: keep them small */
      morph: { AK_09_EyeBlinkLeft: pain, AK_10_EyeBlinkRight: pain } };   /* the hit: eyes shut cleanly for a moment (a flinch), nothing half-closed */
    boy.pose(s, bm);
    const gl = hit ? sm(0.3, 0.75, v) : 0;
    if (gl > 0) { bm.grabL = gl; bm.grabLAt = arr(boy.headPt(0.1, -0.075, 0.075)); bm.grabLPole = arr(bw.position.clone().add(V(0, 0.7, 0)).addScaledVector(LB, 0.45).addScaledVector(FB, 0.35)); boy.pose(s, bm); }   /* no forced palm turn: forcing it twisted the wrist */
    // ---- girl
    const notice = sm(S_LAND + 0.2, S_LAND + 0.5, s), talk = 1 - notice, wu0 = cl((s - (S_LAND + 0.6)) / 0.95), wu = wu0 * wu0 * wu0 * (wu0 * (wu0 * 6 - 15) + 10), u = cl((s - S_WIND) / (S_SLAP - S_WIND));
    const cheek = boy.headPt(...CHEEK), bh = boy.head();
    girl.root.position.set(GP.x, 0, GP.z); girl.root.rotation.y = GYAW;
    const gm = { mix: { f_gestic_talk_angry_01: [0.5 * talk, gt], f_gestic_shrug_01: [hit ? sm(1.7, 2.1, v) : 0, Math.max(0, v - 1.7)] }, y: SW,
      lookAt: arr(mixV(bh, cheek, notice * (1 - (hit ? sm(0.2, 0.6, v) : 0)))), lookW: 0.9,
      twist: -0.5 * wu * (1 - sm(0, 0.7, u)) + 0.32 * sm(0, 0.85, u) * (1 - (hit ? sm(0.15, 0.7, v) : 0)),
      lean: 0.05 * notice * (1 - wu) + 0.18 * sm(0.5, 1, u) * (1 - (hit ? sm(0.1, 0.5, v) : 0)) - 0.07 * (hit ? sm(0.15, 0.5, v) * (1 - sm(1.6, 2.1, v)) : 0),
      wide: hit ? 0.85 * (1 - sm(1.3, 2.0, v)) : 0.4 * notice * (1 - 0.7 * wu), brow: hit ? 0.7 : 0.5 * notice * (1 - wu),
      jaw: 0.12 * talk * (0.5 + 0.5 * Math.sin(s * 12)) + (hit ? 0.32 * sm(0, 0.15, v) * (1 - sm(1.2, 1.8, v)) : 0), smile: 0.35 * talk + (hit ? 0.5 * sm(1.6, 2.2, v) : 0),
      morph: { AK_19_EyeSquintLeft: 0.6 * wu * (hit ? 0 : 1), AK_20_EyeSquintRight: 0.6 * wu * (hit ? 0 : 1), AK_36_MouthPressLeft: 0.7 * wu * (hit ? 0 : 1), AK_37_MouthPressRight: 0.7 * wu * (hit ? 0 : 1) } };
    const si = sm(0.15, 0.85, wu0), sb = hit ? sm(0.2, 0.7, v) : 0;   // she steps in with her left foot as the hand comes up; rocks back after
    gm.stagger = si > 0 ? { side: "L", hip: arr(FG.clone().multiplyScalar(0.14 * si - 0.06 * sb).add(V(0, -0.02 * Math.sin(Math.PI * si), 0))), foot: arr(FG.clone().multiplyScalar(0.18 * si).add(V(0, 0.07 * Math.sin(Math.PI * si), 0))) } : null;
    girl.pose(gt, gm);
    const Sh = girl.shoulder(), toC = cheek.clone().sub(Sh).normalize(), mouth = girl.headPt(0.0, 0.0, 0.14);
    const rest = Sh.clone().addScaledVector(RG, 0.1).add(V(0, -0.52, 0)).addScaledVector(FG, 0.08), wind = Sh.clone().addScaledVector(RG, 0.2).add(V(0, 0.27, 0)).addScaledVector(FG, -0.1);
    const Fc = V(0, 0.72, 0).addScaledVector(FB, -0.6).addScaledVector(DHIT, 0.1).normalize()   /* fingers up his cheek toward the ear */, Cw = cheek.clone().addScaledVector(Fc, -0.085).addScaledVector(DHIT, -0.015).add(V(0, 0.06, 0));
    const k = Math.pow(u, 2.2)   /* still far out through the slow-mo, then it whips in: no hovering at his face */, back = hit ? sm(0.04, 0.3, v) : 0, down = hit ? sm(1.7, 2.2, v) : 0;
    let at = mixV(rest, wind, wu).addScaledVector(FG, 0.16 * Math.sin(Math.PI * wu));
    at = mixV(at, Cw, k).addScaledVector(FG, 0.1 * Math.sin(Math.PI * k)); if (hit) at.addScaledVector(DHIT, 0.05 * sm(0, 0.05, v));   /* a short push through his cheek, then the hand snaps back to her (below) */
    at = mixV(at, mouth.clone().add(V(0, -0.16, 0)).addScaledVector(RG, 0.07).addScaledVector(FG, 0.03), back);
    { const r = at.clone().sub(Sh), m = 0.9 * girl.L; if (r.length() > m) at.copy(Sh).addScaledVector(r.normalize(), m); }   // the elbow always keeps some bend
    const F = mixV(mixV(V(0, 0.95, 0).addScaledVector(FG, -0.2).addScaledVector(RG, 0.1), Fc, sm(0.2, 0.9, u)), V(0, 1, 0).addScaledVector(RG, -0.3), back), N = mixV(mixV(toC, DHIT, sm(0.3, 1, u)), FG.clone().negate(), back);
    const pole = mixV(mixV(Sh.clone().addScaledVector(RG, 0.35).add(V(0, -0.3, 0)).addScaledVector(FG, -0.25), Sh.clone().addScaledVector(RG, 0.3).add(V(0, -0.22, 0)).addScaledVector(FG, 0.12), sm(0.1, 0.8, u)), Sh.clone().addScaledVector(RG, 0.22).add(V(0, -0.5, 0)).addScaledVector(FG, 0.1), back);
    Object.assign(gm, { grab: sm(0, 0.3, wu0) * (1 - down), grabAt: arr(at), grabPole: arr(pole), palm: { F: arr(F), N: arr(N), w: sm(0.2, 0.8, wu0) * (1 - back) } });
    const lh = hit ? sm(0.12, 0.5, v) * (1 - down) : 0;   // her other hand comes up too: both hands at her mouth
    if (lh > 0) Object.assign(gm, { grabL: lh, grabLAt: arr(mouth.clone().add(V(0, -0.17, 0)).addScaledVector(RG, -0.07).addScaledVector(FG, 0.03)), grabLPole: arr(Sh.clone().addScaledVector(RG, -0.6).add(V(0, -0.5, 0)).addScaledVector(FG, 0.1)) });
    if (gm.grab > 0.001) girl.pose(gt, gm);
  },
  updateExtra(t, s, gt) {   // traffic (sim time)
    for (const c of traffic) { c.g.position.set(c.x, 0, tz(c, s)); c.g.visible = t >= GAG0 || !c.inCrash; }
    if (t >= GAG0) bottle.visible = water.visible = false;
  } };
  api.update(T.freeze, SIM.freeze, girlT(T.freeze)); bottle.updateMatrixWorld(true); WATER0.copy(bottle.localToWorld(V(0, 0.125, 0)));   // the water leaves the bottle mouth as it is at the freeze
  return api;
}
