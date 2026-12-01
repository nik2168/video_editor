// The giant (Rocketbox Female_Adult_08, MIT) at the origin, 1.7 units tall, facing +Z, her right = -X. She never changes size:
// the world shrinks around her (see beats.js). Everything is a pure function of (t, m):
//   m.reach 0..1  right arm straight out along ARMDIR (her fingers end on the Earth)
//   m.raise 0..1  from the reach pose up to straight overhead
//   m.hiL 0..1    a normal quick "raise your hand" with the LEFT hand
//   m.float 0..1  weightless: toes drop, slow bob
//   m.lookAt [x,y,z] + m.lookW (head + eyes), m.wide, m.smile, m.brow, m.jaw
// loadGirl(scene, { ghost: true }) = the same rig, right arm only, see-through with a cool glow (the "other" arm in the explanations).
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { clone as skClone } from "three/addons/utils/SkeletonUtils.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion();
const cl = (x) => Math.min(1, Math.max(0, x));
const sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const AX = V(1, 0, 0), AY = V(0, 1, 0);
const wq = (o) => o.getWorldQuaternion(Q()), wp = (o) => o.getWorldPosition(V(0, 0, 0));
const qAx = (ax, a) => Q().setFromAxisAngle(ax, a);
function setWQ(b, q) { b.quaternion.copy(wq(b.parent).invert().multiply(q)); b.updateMatrixWorld(true); }
function rotW(b, dq) { setWQ(b, dq.clone().multiply(wq(b))); }
// two-bone IK by minimal rotations from the current pose; the elbow bends toward `pole` (world point)
export function ik(upper, lower, end, target, pole, soft = 0.999) {   /* also used for other rigs (the cat leg in shrink-atom) */
  const S = wp(upper), l1 = S.distanceTo(wp(lower)), l2 = wp(lower).distanceTo(wp(end));
  const toT = target.clone().sub(S), d = Math.min(toT.length(), (l1 + l2) * soft), dir = toT.normalize();
  const a = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - a * a));
  const pv = pole.clone().sub(S), side = pv.addScaledVector(dir, -pv.dot(dir)).normalize();
  const elbow = S.clone().addScaledVector(dir, a).addScaledVector(side, h);
  rotW(upper, Q().setFromUnitVectors(wp(lower).sub(S).normalize(), elbow.clone().sub(S).normalize()));
  const E = wp(lower); rotW(lower, Q().setFromUnitVectors(wp(end).sub(E).normalize(), S.clone().addScaledVector(dir, d).sub(E).normalize()));
}
const PALM = +(new URLSearchParams(location.search).get("palm") ?? -1);   // which side of the hand is the palm (rig handedness)
const QS = new URLSearchParams(location.search), PALM_R = +(QS.get("palmR") ?? 1), PALM_L = +(QS.get("palmL") ?? -1);   /* per-hand palm side (debug: ?palmR=1&palmL=-1) */
export const ARMDIR = V(-0.9, -0.1, 0.42).normalize();   // right, a touch down, forward
const UPDIR = V(-0.16, 0.97, 0.12).normalize();
const gltfP = new Map();

// Also loads any other Rocketbox adult (the boy): clips = extra AnimationClips from another Bip01 rig (rotations + pelvis travel only),
// height = standing height (from head/toe bones), idle = the fill clip, lighten = false keeps the model's own colours.
export async function loadGirl(scene, { ghost = false, file = "assets/models/girl-tf.glb", clips: extra = [], height = null, idle = null, lighten = true, palms = null } = {}) {
  const pR = palms?.[0] ?? PALM_R, pL = palms?.[1] ?? PALM_L;   /* which side of each hand is the palm differs per Rocketbox rig (M02: [-1, ?]) */
  if (!gltfP.has(file)) gltfP.set(file, new GLTFLoader().loadAsync(file));
  const g0 = await gltfP.get(file); if (typeof extra === "function") extra = extra(g0.animations);   /* clips may be a function of the model's own clips (e.g. upper/lower body masks) */
  const g = { scene: g0.scene, animations: [...g0.animations, ...extra.map((c) => { c.tracks = c.tracks.filter((tr) => /\.quaternion$/.test(tr.name) || /Bip01(_Pelvis)?\.position$/.test(tr.name)); return c; })] };
  const root = skClone(g.scene); scene.add(root);
  const meshes = [], gmats = [];
  root.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; meshes.push(o);
    if (ghost) {   // her own skin and textures, see-through, lit like her, with a cool rim so it reads as "not really there"
      o.material = [].concat(o.material).map((m) => { const c = m.clone(); c.transparent = true; c.opacity = 0.6; c.depthWrite = false; c.emissive = new THREE.Color(0x9cc8ff); c.emissiveIntensity = 0.35; c.fog = false; c.color.multiplyScalar(/head/i.test(m.name) ? 1.5 : 1.25); gmats.push(c); return c; }); if (o.material.length === 1) o.material = o.material[0];
      o.renderOrder = 20; o.castShadow = o.receiveShadow = false;
      if (o.isSkinnedMesh && o.geometry.index) { const ge = o.geometry.clone(), si = ge.attributes.skinIndex, sw = ge.attributes.skinWeight, arm = o.skeleton.bones.map((b) => /Bip01_R_(UpperArm|Forearm|Hand|Finger)/.test(b.name));
        const aw = (v) => { let w = 0; for (let j = 0; j < 4; j++) if (arm[si.getComponent(v, j)]) w += sw.getComponent(v, j); return w; }, ix = ge.index.array, keep = [];
        for (let i = 0; i < ix.length; i += 3) if (aw(ix[i]) > 0.5 && aw(ix[i + 1]) > 0.5 && aw(ix[i + 2]) > 0.5) keep.push(ix[i], ix[i + 1], ix[i + 2]);
        ge.setIndex(keep); o.geometry = ge; }
      return; }
    o.castShadow = o.receiveShadow = true;
    [].concat(o.material).forEach((m) => { if (m && !m.userData.lit) { m.userData.lit = 1; if (lighten) m.color?.multiplyScalar(/head/i.test(m.name) ? 1.5 : 1.25); else if (/body/.test(m.name)) m.color?.setScalar(0.86); else if (/head/i.test(m.name)) m.color?.multiplyScalar(1.22); } }); });   // lighter skin, as in cheetah-race v4.1
  const face = meshes.find((o) => o.morphTargetDictionary && "AK_09_EyeBlinkLeft" in o.morphTargetDictionary);
  const bone = (n) => root.getObjectByName("Bip01_" + n.replace(/ /g, "_"));
  const hip = root.getObjectByName("Bip01"), pelvis = bone("Pelvis"), spine = bone("Spine"), sp1 = bone("Spine1"), sp2 = bone("Spine2"), neck = bone("Neck"), head = bone("Head");
  const side = (S) => ({ C: bone(S + " Clavicle"), U: bone(S + " UpperArm"), F: bone(S + " Forearm"), H: bone(S + " Hand"), tip: bone(S + " Finger22"), th: bone(S + " Thigh"), ca: bone(S + " Calf"), fo: bone(S + " Foot"), toe: bone(S + " Toe0"),
    fin: [0, 1, 2, 3, 4].map((i) => ["", "1", "2"].map((j) => bone(`${S} Finger${i}${j}`))) });
  const R = side("R"), Lf = side("L");
  // the Rocketbox walk/run clips carry their forward travel on the pelvis (1.2-3.8 m per loop) and snap back every loop: take it out
  // (in place, like the crowd) and keep it as a speed, so the caller moves her root at the clip's own pace and the feet stay planted.
  for (const c of g.animations) if (!c.userData?.stripped) { c.userData = { stripped: 1, travel: 0 };
    for (const tr of c.tracks) { if (!/Pelvis\.position$/.test(tr.name)) continue; const v = tr.values, n = v.length / 3;
      for (const k of [0, 2]) { const d = v[(n - 1) * 3 + k] - v[k]; if (Math.abs(d) > Math.abs(c.userData.travel)) c.userData.travel = d; for (let i = 0; i < n; i++) v[i * 3 + k] -= d * (i / (n - 1)); } } }
  const mixer = new THREE.AnimationMixer(root), acts = {};
  for (const c of g.animations) { const a = mixer.clipAction(c); a.play(); a.setEffectiveWeight(0); acts[c.name] = a; }
  const IDLE = acts[idle] || acts.f_idle_breathe_01 || Object.values(acts)[0];
  const allB = []; root.traverse((o) => { if (!o.isMesh && o !== root) allB.push(o); }); const snap = allB.map((b) => [b.position.clone(), b.quaternion.clone()]);
  function clips(t, mix) {   // mix = { clipName: [weight, time] } (weights normalised; idle fills the rest). The mixer only rewrites a bone when the value changed: put back what it last wrote first
    allB.forEach((b, i) => { b.position.copy(snap[i][0]); b.quaternion.copy(snap[i][1]); });
    let wsum = 0; for (const n in acts) acts[n].setEffectiveWeight(0);
    if (mix) for (const n in mix) { const a = acts[n]; if (!a || mix[n][0] <= 0) continue; a.setEffectiveWeight(mix[n][0]); const d = a.getClip().duration; a.time = mix[n][2] ? Math.min(d - 1e-3, Math.max(0, mix[n][1])) : ((mix[n][1] % d) + d) % d; wsum += mix[n][0]; }
    IDLE.setEffectiveWeight(Math.max(0, 1 - wsum)); IDLE.time = t % IDLE.getClip().duration; mixer.update(0);
    allB.forEach((b, i) => { snap[i][0].copy(b.position); snap[i][1].copy(b.quaternion); }); root.updateMatrixWorld(true);
  }
  clips(0);
  if (height) { const hy = wp(head).y - wp(R.toe).y; root.scale.multiplyScalar(height * 0.9 / hy); root.updateMatrixWorld(true); root.position.y -= Math.min(wp(R.toe).y, wp(Lf.toe).y) - 0.02; root.updateMatrixWorld(true); }   // head bone ~0.9 of standing height; the skinned bbox is not reliable
  else { const b = new THREE.Box3().setFromObject(root); root.scale.multiplyScalar(1.7 / (b.max.y - b.min.y)); root.updateMatrixWorld(true); root.position.y -= new THREE.Box3().setFromObject(root).min.y; root.updateMatrixWorld(true); }
  root.userData.y0 = root.position.y;
  const unit = hip.getWorldScale(V(0, 0, 0)).x / root.scale.x;   // pelvis track units -> metres at scale 1 (times root.scale below)
  const speed = Object.fromEntries(g.animations.map((c) => [c.name, Math.abs(c.userData.travel) * unit * root.scale.x / c.duration]));
  const L = wp(R.U).distanceTo(wp(R.F)) + wp(R.F).distanceTo(wp(R.H));
  const locAx = (b, w) => w.clone().applyQuaternion(wq(b).invert());   // bone-local axis that points along world w now
  const HEAD_F = locAx(head, V(0, 0, 1)), NECK_F = locAx(neck, V(0, 0, 1)), HEAD_U = locAx(head, V(0, 1, 0)), HEAD_L = locAx(head, V(1, 0, 0));
  const fwdOf = () => V(Math.sin(root.rotation.y), 0, Math.cos(root.rotation.y));
  // flat hand: fingers along F, palm facing N (world unit vectors)
  function palm(s, sign, F, N, w) { const H0 = wp(s.H), f = tipOf(s).sub(H0).normalize(), sd = wp(s.fin[4][0]).sub(wp(s.fin[1][0])), n0 = f.clone().cross(sd).normalize().multiplyScalar(sign), n = n0.addScaledVector(f, -n0.dot(f)).normalize(), f2 = f.clone().cross(n).normalize();   /* right-handed bases (the old n x f was mirrored: no proper rotation) */
    const Nn = N.clone().addScaledVector(F, -N.dot(F)).normalize(), qc = Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(f, n, f2)), qt = Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(F, Nn, F.clone().cross(Nn)));
    rotW(s.H, Q().slerp(qt.multiply(qc.invert()), w)); root.updateMatrixWorld(true); }
  function aim(b, loc, dir, w, max) {
    const q = Q().setFromUnitVectors(loc.clone().applyQuaternion(wq(b)), dir), ang = 2 * Math.acos(Math.min(1, Math.abs(q.w)));
    rotW(b, Q().slerp(q, w * Math.min(1, max / Math.max(ang, 1e-6))));
  }
  const M = {}, add = (n, v) => { M[n] = Math.max(M[n] || 0, v); };
  const bump = (a, b, x) => sm(a, (a + b) / 2, x) * (1 - sm((a + b) / 2, b, x));
  const tipOf = (s) => wp(s.tip).add(AX.clone().applyQuaternion(wq(s.tip)).multiplyScalar(0.02));
  const fingerRest = [R, Lf].map((s) => s.fin.map((f) => f.map((b) => b.quaternion.clone())));
  function arm(s, P, pole, w) { const keep = [s.U, s.F, s.H].map((b) => b.quaternion.clone()); ik(s.U, s.F, s.H, P, pole); [s.U, s.F, s.H].forEach((b, i) => b.quaternion.copy(keep[i].slerp(b.quaternion, sm(0, 1, w)))); root.updateMatrixWorld(true); }

  const thumbPad = (s) => { const b = s.fin[0], p1 = wp(b[1]), p2 = wp(b[2]); return p2.clone().addScaledVector(p2.clone().sub(p1).normalize(), 0.6 * p2.distanceTo(p1)); };   /* pad = a little past the distal joint */
  function thumbTo(s, target, w, via) {   /* CCD from the distal joint back to the base; small steps keep it from flipping. via (opt-in, world point): the base joint first swings the knuckle toward it (round a phone edge), then only the two outer joints solve */
    const all = [s.fin[0][2], s.fin[0][1], s.fin[0][0]], keep = all.map((b) => b.quaternion.clone());
    if (via) { const b = s.fin[0][0], P = wp(b); rotW(b, Q().setFromUnitVectors(wp(s.fin[0][1]).sub(P).normalize(), via.clone().sub(P).normalize())); root.updateMatrixWorld(true); }
    const chain = via ? all.slice(0, 2) : all;
    for (let it = 0; it < (via ? 24 : 10); it++) for (const b of chain) { const P = wp(b), a = thumbPad(s).sub(P), c = target.clone().sub(P); if (a.lengthSq() < 1e-10 || c.lengthSq() < 1e-10) continue;
      const q = Q().setFromUnitVectors(a.normalize(), c.normalize()), ang = 2 * Math.acos(Math.min(1, Math.abs(q.w))); rotW(b, Q().slerp(q, Math.min(1, 0.35 / Math.max(ang, 1e-6)))); }
    all.forEach((b, i) => b.quaternion.copy(keep[i].slerp(b.quaternion, w))); root.updateMatrixWorld(true); }
  function pose(t, m = {}) {
    clips(t, m.mix);
    const fl = m.float ?? 0;
    root.position.y = root.userData.y0 + (m.y ?? 0) + fl * 0.012 * Math.sin(t * 0.9);
    if (fl > 0) { for (const f of [R.fo, Lf.fo]) rotW(f, qAx(AX, 0.5 * fl)); rotW(sp1, qAx(V(0, 0, 1), 0.02 * fl * Math.sin(t * 0.6))); }
    if ((m.step ?? 0) > 0.001) {   // one careful step with the LEFT foot (toward +Z, a little outward): lift, swing, plant, weight follows
      const s = m.step, sw = sm(0.0, 0.62, s), lift = Math.sin(Math.PI * sw) * 0.13, sh = sm(0.35, 1, s), feet = [R, Lf].map((a) => ({ a, pos: wp(a.fo), q: wq(a.fo), knee: wp(a.ca) }));
      hip.position.add(V(0.03 * sh, -0.012 * Math.sin(Math.PI * s), 0.15 * sh).divideScalar(root.scale.x)); hip.updateMatrixWorld(true);
      feet[1].pos.add(V(0.05 * sw, lift, 0.3 * sw));
      for (const f of feet) { ik(f.a.th, f.a.ca, f.a.fo, f.pos, f.knee.clone().add(V(0, 0, 0.6))); setWQ(f.a.fo, f.q); }
      rotW(Lf.fo, qAx(AX, -0.35 * Math.sin(Math.PI * sw))); root.updateMatrixWorld(true);
    }
    if (m.stagger) {   // weight thrown sideways: hips move by .hip (world, metres), one foot steps by .foot, the other stays planted
      const g = m.stagger, sa = g.side === "L" ? Lf : R, feet = [R, Lf].map((a) => ({ a, pos: wp(a.fo), q: wq(a.fo), knee: wp(a.ca) }));
      hip.position.add(V(...g.hip).applyQuaternion(wq(hip.parent).invert()).divideScalar(hip.parent.getWorldScale(V(0, 0, 0)).x)); hip.updateMatrixWorld(true);
      for (const f of feet) { if (f.a === sa) f.pos.add(V(...g.foot)); ik(f.a.th, f.a.ca, f.a.fo, f.pos, f.knee.clone().addScaledVector(fwdOf(), 0.6)); setWQ(f.a.fo, f.q); }
      root.updateMatrixWorld(true); }
    if (m.twist) { rotW(spine, qAx(AY, 0.3 * m.twist)); rotW(sp1, qAx(AY, 0.3 * m.twist)); rotW(sp2, qAx(AY, 0.4 * m.twist)); }   // chest turn (radians, + = to her left)
    if (m.bend) { const ax = V(...m.bend.slice(0, 3)); rotW(sp1, qAx(ax, 0.5 * m.bend[3])); rotW(sp2, qAx(ax, 0.5 * m.bend[3])); }   // [world axis, angle]
    if (m.pull) rotW(sp2, qAx(AY, 0.07 * m.pull));   // shoulder tug
    if (m.lean) rotW(sp2, qAx(AX, m.lean));   // small chest lean (looking down / back in wonder)
    root.updateMatrixWorld(true);
    // head first (the clavicles hang off the neck in this rig)
    let gaze = null;
    if (m.lookAt && (m.lookW ?? 1) > 0.001) { const lw = (m.lookW ?? 1) * (m.headW ?? 1); gaze = V(...m.lookAt); const d = gaze.clone().sub(wp(head)).normalize();
      const ht = m.headTurn ?? 0; aim(neck, NECK_F, d, 0.35 * lw, 0.35); aim(head, HEAD_F, d, (0.9 + 0.1 * ht) * lw, 0.7 + 0.9 * ht); }   // headTurn 0..1 (thumbnails): the head bone turns fully toward the gaze (the neck stays: the clavicles hang off it, so turning it moves the arm)
    if (m.headQ) { rotW(neck, Q().slerp(m.headQ, 0.35)); rotW(head, Q().slerp(m.headQ, 0.65)); }   // world-space knock on top of the gaze (the slap)
    // right arm: wrist target = shoulder + dir * L, hang -> reach (ARMDIR) -> raise (arc up to UPDIR)
    const reach = m.reach ?? 0, raise = m.raise ?? 0;
    if (reach > 0.001) {
      const S = wp(R.U), q = Q().slerp(Q().setFromUnitVectors(ARMDIR, UPDIR), sm(0, 1, raise)), d = ARMDIR.clone().applyQuaternion(q);
      arm(R, S.clone().addScaledVector(d, L * (0.998 - 0.03 * Math.sin(Math.PI * raise) - 0.04 * (m.pull ?? 0))), S.clone().add(V(-0.3, -0.5 + 0.5 * raise, -0.4)), reach);
      R.fin.forEach((f, i) => f.forEach((b, j) => { if (i) b.quaternion.slerp(fingerRest[0][i][j].clone().multiply(qAx(V(0, 0, 1), -0.12)), 0.6 * reach); })); root.updateMatrixWorld(true);   // fingers open a little
    }
    if ((m.hands ?? 0) > 0.001) {   // both hands up in front of her, palms toward her face (she looks at them)
      arm(R, V(-0.13, 1.2, 0.33), wp(R.U).add(V(-0.45, -0.5, 0.1)), m.hands); arm(Lf, V(0.13, 1.2, 0.33), wp(Lf.U).add(V(0.45, -0.5, 0.1)), m.hands); }
    if ((m.touch ?? 0) > 0.001) {   // palm flat on the tower: wrist IK, then the hand turns fingers-up with the palm facing the glass (-X)
      const bs = [R.U, R.F, R.H, ...R.fin.flat()], keep = bs.map((b) => b.quaternion.clone()), tgt = V(...(m.touchAt ?? [-0.5, 1.08, 0.25]));
      const solve = () => { bs.forEach((b, i) => b.quaternion.copy(keep[i]));
        const w = sm(0, 1, m.touch); arm(R, tgt, wp(R.U).add(V(-0.25, -0.6, -0.25)), m.touch);
        R.fin.forEach((fg, i) => fg.forEach((b, j) => { if (i) b.quaternion.slerp(fingerRest[0][i][j], 0.85 * w); })); root.updateMatrixWorld(true);   // fingers straight first, so the frame below is the flat hand
        // turn the whole hand into the glass: fingers up (a little forward), palm facing the tower (-X)
        const H0 = wp(R.H), f = tipOf(R).sub(H0).normalize(), sd = wp(R.fin[4][0]).sub(wp(R.fin[1][0])), n = f.clone().cross(sd).normalize().multiplyScalar(PALM), f2 = n.clone().cross(f);
        const F = V(0, 1, 0.3).normalize(), N = V(-1, 0, 0), qc = Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(f, n, f2.normalize())), qt = Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(F, N, N.clone().cross(F)));
        rotW(R.H, Q().slerp(qt.multiply(qc.invert()), w)); root.updateMatrixWorld(true); };
      // palm skin must sit ON the glass (m.wallX, world x of the tower face): never past it, and touching it once the reach is complete
      const skin = () => Math.min(wp(R.H).x - 0.022, ...R.fin.flat().map((b) => wp(b).x - 0.01), tipOf(R).x - 0.006);
      solve();
      if (m.wallX != null) for (let it = 0; it < 4; it++) { const d = m.wallX + 0.001 - skin(); if (!(d > 0 || m.touch > 0.98) || Math.abs(d) < 2e-4) break; tgt.x += d; solve(); }
    }
    if ((m.grab ?? 0) > 0.001 && m.grabAt) { const P = V(...m.grabAt); arm(R, P, m.grabPole ? V(...m.grabPole) : wp(R.U).add(V(0, -0.7, 0)).addScaledVector(P.clone().sub(wp(R.U)).normalize(), -0.3), m.grab);
      if (m.palm) { R.fin.forEach((f, i) => f.forEach((b, j) => { if (i) b.quaternion.slerp(fingerRest[0][i][j], 0.75 * m.grab * (m.palm.w ?? 1)); })); root.updateMatrixWorld(true); palm(R, pR, V(...m.palm.F).normalize(), V(...m.palm.N).normalize(), m.grab * (m.palm.w ?? 1)); } }
    if ((m.grabL ?? 0) > 0.001 && m.grabLAt) { const P = V(...m.grabLAt); arm(Lf, P, m.grabLPole ? V(...m.grabLPole) : wp(Lf.U).add(V(0, -0.7, 0)).addScaledVector(P.clone().sub(wp(Lf.U)).normalize(), -0.3), m.grabL);
      if (m.palmL) { Lf.fin.forEach((f, i) => f.forEach((b, j) => { if (i) b.quaternion.slerp(fingerRest[1][i][j], 0.75 * m.grabL * (m.palmL.w ?? 1)); })); root.updateMatrixWorld(true); }   /* same relaxed fingers as the right hand */
      if (m.palmL) palm(Lf, pL, V(...m.palmL.F).normalize(), V(...m.palmL.N).normalize(), m.grabL * (m.palmL.w ?? 1)); }
    if ((m.hiL ?? 0) > 0.001) { const S = wp(Lf.U); arm(Lf, S.clone().add(V(0.13, 0.31, 0.2)), S.clone().add(V(0.5, -0.45, -0.25)), m.hiL); }
    // fingers: curlR/curlL 0..1 bend fingers 1-4 (all three joints, about each bone's local Z, sign per rig = palms side) to wrap an edge;
    // thumbR/thumbL { at: world point, w } = CCD IK of the thumb chain so the thumb PAD reaches the point (typing). Off unless given.
    for (const [s, k, sg] of [[R, m.curlR, pR], [Lf, m.curlL, pL]]) if (k > 0.001) { s.fin.forEach((f, i) => { if (i) f.forEach((b, j) => b.quaternion.multiply(qAx(V(0, 0, 1), sg * k * [0.55, 0.85, 0.6][j]))); }); root.updateMatrixWorld(true); }
    for (const [s, th] of [[R, m.thumbR], [Lf, m.thumbL]]) if (th && (th.w ?? 1) > 0.001) thumbTo(s, V(...th.at), th.w ?? 1, th.via && V(...th.via));
    // eyes take what the head has not covered
    for (const n in M) M[n] = 0;
    if (gaze) { const hq = wq(head), f = HEAD_F.clone().applyQuaternion(hq), u = V(0, 1, 0), r = f.clone().cross(u).normalize(), up = r.clone().cross(f), d = gaze.clone().sub(wp(head).add(V(0, 0.07, 0.08))).normalize();
      const yaw = Math.atan2(d.dot(r), d.dot(f)), pt = Math.asin(Math.max(-1, Math.min(1, d.dot(up)))), w = m.lookW ?? 1;   // r = her left (screen right from the front)
      const dn = cl(-pt / 0.6) * w, upw = cl(pt / 0.6) * w, lt = cl(yaw / 0.7) * w, rt = cl(-yaw / 0.7) * w;   /* eyes: no overshoot past the target */
      add("AK_11_EyeLookDownLeft", dn); add("AK_12_EyeLookDownRight", dn); add("AK_17_EyeLookUpLeft", upw); add("AK_18_EyeLookUpRight", upw);
      add("AK_16_EyeLookOutRight", rt); add("AK_13_EyeLookInLeft", rt); add("AK_15_EyeLookOutLeft", lt); add("AK_14_EyeLookInRight", lt); add("AK_09_EyeBlinkLeft", 0.2 * dn); add("AK_10_EyeBlinkRight", 0.2 * dn); }
    const blink = bump(0, 0.14, (t + 0.37) % 3.4), wide = m.wide ?? 0, smile = m.smile ?? 0;
    add("AK_09_EyeBlinkLeft", blink * (1 - wide)); add("AK_10_EyeBlinkRight", blink * (1 - wide));
    add("AK_21_EyeWideLeft", wide); add("AK_22_EyeWideRight", wide); add("AK_25_JawOpen", Math.min(1, wide * 0.22 + (m.jaw ?? 0)));
    for (const n of ["AK_03_BrowInnerUp", "AK_04_BrowOuterUpLeft", "AK_05_BrowOuterUpRight"]) add(n, Math.max(wide * 0.8, m.brow ?? 0, 0.2 * smile));
    add("AK_44_MouthSmileLeft", smile); add("AK_45_MouthSmileRight", smile); add("AK_07_CheekSquintLeft", 0.5 * smile); add("AK_08_CheekSquintRight", 0.5 * smile);
    if (m.morph) for (const n in m.morph) add(n, m.morph[n]);
    if (face) for (const n in M) { const i = face.morphTargetDictionary[n]; if (i !== undefined) for (const o of meshes) if (o.morphTargetInfluences && (o === face || o.morphTargetDictionary?.[n] === i)) o.morphTargetInfluences[i] = cl(M[n]); }
    root.updateMatrixWorld(true);
  }
  const P = wp;
  /* centre of the palm ON the skin (p), the palm normal (n, out of the palm) and the finger direction (f) */
  const palmPt = (s, sign) => { const H0 = wp(s.H), b = wp(s.fin[2][0]), f = b.clone().sub(H0), len = f.length(); f.normalize(); const sd = wp(s.fin[4][0]).sub(wp(s.fin[1][0])), n = f.clone().cross(sd).normalize().multiplyScalar(sign); return { p: H0.lerp(b, 0.62).addScaledVector(n, 0.16 * len), n, f }; };
  return { root, pose, thumbPadR: () => thumbPad(R), thumbPadL: () => thumbPad(Lf), palmR: () => palmPt(R, pR), palmL: () => palmPt(Lf, pL), gmats, L, speed, acts, spine2: () => P(sp2), wristL: () => P(Lf.H), tipL: () => tipOf(Lf), shoulderL: () => P(Lf.U), headPt: (x, y, z) => { const q = wq(head); return P(head).addScaledVector(HEAD_L.clone().applyQuaternion(q), x).addScaledVector(HEAD_U.clone().applyQuaternion(q), y).addScaledVector(HEAD_F.clone().applyQuaternion(q), z); }, clipDur: (n) => acts[n].getClip().duration, shoulder: () => P(R.U), elbow: () => P(R.F), wrist: () => P(R.H), tip: () => tipOf(R), thumb: () => P(R.fin[0][2]), head: () => P(head), headQ: () => wq(head),
    chest: () => P(sp2).add(V(0.035, 0.05, 0.06)),   // heart: a little left of centre, front of the chest
    artery: () => [P(sp2).add(V(0.035, 0.05, 0.06)), P(R.C).lerp(P(R.U), 0.5), P(R.U), P(R.F), P(R.H), tipOf(R)],
    nerve: () => [P(head).add(V(0, 0.07, -0.01)), P(neck), P(R.C).lerp(P(R.U), 0.5), P(R.U), P(R.F), P(R.H), tipOf(R)],   // brain -> right fingertips
    nerves: () => [   // the rest of the body's wiring, for the hologram
      [P(head).add(V(0, 0.07, -0.01)), P(neck), P(sp2), P(sp1), P(spine), P(pelvis)],
      [P(neck), P(Lf.C).lerp(P(Lf.U), 0.5), P(Lf.U), P(Lf.F), P(Lf.H), tipOf(Lf)],
      [P(spine), P(R.th).lerp(P(pelvis), 0.25), P(R.ca), P(R.fo), P(R.toe)], [P(spine), P(Lf.th).lerp(P(pelvis), 0.25), P(Lf.ca), P(Lf.fo), P(Lf.toe)],
      ...[0, 1, 3, 4].map((i) => [P(R.H), P(R.fin[i][0]), P(R.fin[i][2])]), ...[0, 1, 2, 3, 4].map((i) => [P(Lf.H), P(Lf.fin[i][0]), P(Lf.fin[i][2])]),
    ] };
}
