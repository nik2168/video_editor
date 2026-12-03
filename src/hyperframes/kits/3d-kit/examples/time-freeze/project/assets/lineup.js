/* Character lineup still: every human model we have, standing across the time-freeze avenue, facing the camera (looking north, towers left, park right).
   Capture: PAGE=lineup.html VIEW=3840x1600 QUERY= node build/thumbs.cjs <out> <shots.json>; shot { labels: 1 } shows the name tags. */
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import { clone as skClone } from "three/addons/utils/SkeletonUtils.js";
import { buildPark } from "./park.js";
import { paint } from "./crash.js";

const CAST = [   /* [label, file, height m, skin tweak like cast.js: "girl" | "boy" | null, row 0 = front] */
  ["1 Girl kid (F_Child_01)", "rocketbox/Female_Child_01.glb", 1.38, null, 0],
  ["2 Boy kid (M_Child_01)", "rocketbox/Male_Child_01.glb", 1.5, null, 0],
  ["3 Girl (F08)", "girl-tf.glb", 1.62, "girl", 0],
  ["4 Woman F01", "rocketbox/Female_Adult_01.glb", 1.66, null, 0],
  ["5 Woman F04", "rocketbox/Female_Adult_04.glb", 1.67, null, 0],
  ["6 Woman F12", "rocketbox/Female_Adult_12.glb", 1.62, null, 0],
  ["7 Woman F17", "rocketbox/Female_Adult_17.glb", 1.64, null, 0],
  ["8 Woman F02", "people/Female_Adult_02.glb", 1.66, null, 0],
  ["9 Woman F11", "people/Female_Adult_11.glb", 1.68, null, 0],
  ["10 Boy (M06)", "boy-rb06.glb", 1.66, "boy", 1],
  ["11 Teen boy", "boy.glb", 1.66, null, 1],
  ["12 Man M04", "rocketbox/Male_Adult_04.glb", 1.78, null, 1],
  ["13 Man M05", "rocketbox/Male_Adult_05.glb", 1.76, null, 1],
  ["14 Man M10", "rocketbox/Male_Adult_10.glb", 1.75, null, 1],
  ["15 Man M12", "rocketbox/Male_Adult_12.glb", 1.82, null, 1],
  ["16 Man M17", "rocketbox/Male_Adult_17.glb", 1.76, null, 1],
  ["17 Man M20", "rocketbox/Male_Adult_20.glb", 1.80, null, 1],
  ["18 Man M03", "people/Male_Adult_03.glb", 1.78, null, 1],
  ["19 Man M09", "people/Male_Adult_09.glb", 1.80, null, 1],
  ["20 Nikhil avatar", "nikhil-avatar.glb", 1.785, null, 1],
];
const SETS = {   /* ?set=two: the two-words casting (girl rb08 + boy candidates), one row */
  two: [["Girl rb08", "girl-rb08.glb", 1.62, "girl", 0], ["A  M10", "rocketbox/Male_Adult_10.glb", 1.75, null, 0], ["B  M07", "rocketbox/Male_Adult_07.glb", 1.75, null, 0], ["C  M02", "rocketbox/Male_Adult_02.glb", 1.75, null, 0], ["D  Nikhil avatar", "nikhil-avatar.glb", 1.785, null, 0]],
};
const ROWS = [{ z: -3.4, sp: 1.25, dx: 0.625 }, { z: -5.4, sp: 1.25, dx: 0 }];   /* staggered: every back-row face sits in a front-row gap */
const FACES = {   /* FACS action units on the Rocketbox _facial heads (HeadBox): AU name -> weight */
  neutral: {},
  smile: { AU_06_CheekRaiser: 0.75, AU_12_LipCornerPuller: 0.85, AU_25_LipsPart: 0.35, AU_07_LidTightener: 0.2 },
  surprise: { AU_01_InnerBrowRaiser: 0.95, AU_02_OuterBrowRaiser: 0.85, AU_05_UpperLidRaiser: 0.8, AU_26_JawDrop: 0.55, AU_25_LipsPart: 0.6 },
  fear: { AU_01_InnerBrowRaiser: 0.9, AU_04_BrowLowerer: 0.45, AU_05_UpperLidRaiser: 0.9, AU_20_LipStretcher: 0.75, AU_25_LipsPart: 0.55, AU_26_JawDrop: 0.25 },
  angry: { AU_04_BrowLowerer: 1, AU_07_LidTightener: 0.7, AU_09_NoseWrinkler: 0.35, AU_23_LipTightener: 0.6, AU_24_LipPressor: 0.45, AU_10_UpperLipRaiser: 0.2 },
  sad: { AU_01_InnerBrowRaiser: 0.8, AU_04_BrowLowerer: 0.4, AU_15_LipCornerDepressor: 0.75, AU_17_ChinRaiser: 0.45, AU_41_LidDroop: 0.3 },
};
const Q0 = new URLSearchParams(location.search); if (SETS[Q0.get("set")]) CAST.splice(0, CAST.length, ...SETS[Q0.get("set")]);
const ZP = -4.5, Q = new URLSearchParams(location.search), qv = (n) => (window.__q && n in window.__q) ? window.__q[n] : Q.get(n);
const RT = document.getElementById("root"), W = +RT.dataset.width, H = +RT.dataset.height;
const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(20, W / H, 0.05, 9000);
const gl = new GLTFLoader().setDRACOLoader(new DRACOLoader().setDecoderPath("assets/lib/three/jsm/libs/draco/gltf/"));
const people = [];

async function person([label, file, h, skin, row], i) {
  const g = await gl.loadAsync(`assets/models/${file}`), o = skClone(g.scene), w = new THREE.Group(), turn = new THREE.Group();
  turn.add(o); w.add(turn); scene.add(w);
  o.traverse((m) => { if (!m.isMesh) return; m.castShadow = m.receiveShadow = true; m.frustumCulled = false;
    [].concat(m.material).forEach((mt) => { if (!mt || mt.userData.lit) return; mt.userData.lit = 1;
      if (skin === "girl") mt.color?.multiplyScalar(/head/i.test(mt.name) ? 1.5 : 1.25);
      else if (skin === "boy") { if (/body/.test(mt.name)) mt.color?.setScalar(0.86); else if (/head/i.test(mt.name)) mt.color?.multiplyScalar(1.22); } }); });
  const idle = g.animations.find((a) => /idle|breathe/i.test(a.name));
  if (idle) { const mx = new THREE.AnimationMixer(o), a = mx.clipAction(idle); a.play(); mx.setTime(0.4 * idle.duration); }
  turn.rotation.y = +(qv(`yaw${i + 1}`) || 0);
  w.updateMatrixWorld(true); dropArms(o);
  w.updateMatrixWorld(true); o.traverse((m) => { if (m.isSkinnedMesh) m.skeleton.update(); });
  const bb = boxOf(o); turn.scale.setScalar(h / (bb.max.y - bb.min.y)); w.updateMatrixWorld(true);
  const b2 = boxOf(o), c = b2.getCenter(new THREE.Vector3());
  const R = ROWS[row], mates = CAST.filter((x) => x[4] === row), k = mates.findIndex((x) => x[0] === label);
  w.position.set((k - (mates.length - 1) / 2) * R.sp + R.dx - (c.x - w.position.x), -b2.min.y, R.z - (c.z - w.position.z));
  w.updateMatrixWorld(true);
  let head = null; o.traverse((b) => { if (!head && !b.isMesh && /(Bip01_Head|mixamorig:?Head(_\d+)?|^Head)$/.test(b.name)) head = b; });
  const morphs = []; o.traverse((m) => { if (m.morphTargetDictionary) { pruneMorphs(m); if (m.morphTargetDictionary) morphs.push(m); } });
  people.push({ label, w, h, head, morphs });
}
const USED = new Set(Object.values(FACES).flatMap(Object.keys));
function pruneMorphs(m) {   /* 175 shapes per head become one huge GPU morph texture each (GL out of memory with 20 people): keep only the AUs the presets use */
  const g = m.geometry = m.geometry.clone(), keep = Object.entries(m.morphTargetDictionary).filter(([n]) => USED.has(n)).sort((a, b) => a[1] - b[1]);
  for (const k in g.morphAttributes) g.morphAttributes[k] = keep.map(([, j]) => g.morphAttributes[k][j]);
  m.morphTargetDictionary = Object.fromEntries(keep.map(([n], i) => [n, i])); m.morphTargetInfluences = new Array(keep.length).fill(0);
  if (!keep.length) { g.morphAttributes = {}; m.morphTargetDictionary = undefined; m.morphTargetInfluences = undefined; }
}
function dropArms(o) {   /* models with no idle clip stand in a T-pose: swing each upper arm down to the side, in world space */
  const find = (re) => { let b = null; o.traverse((x) => { if (!b && !x.isMesh && re.test(x.name)) b = x; }); return b; };
  for (const [U, F] of [[/LeftArm_|^UpperArm\.?L$/, /LeftForeArm|^ForeArm\.?L$/], [/RightArm_|^UpperArm\.?R$/, /RightForeArm|^ForeArm\.?R$/]]) {
    const u = find(U), f = find(F); if (!u || !f) continue;
    const a = u.getWorldPosition(new THREE.Vector3()), d = f.getWorldPosition(new THREE.Vector3()).sub(a).normalize();
    if (d.y < -0.97) continue;   /* already hanging */
    const want = new THREE.Vector3(Math.sign(d.x) * 0.16, -1, 0.04).normalize(), dq = new THREE.Quaternion().setFromUnitVectors(d, want);
    const qw = u.getWorldQuaternion(new THREE.Quaternion()), qp = u.parent.getWorldQuaternion(new THREE.Quaternion());
    u.quaternion.copy(qp.invert().multiply(dq.multiply(qw))); o.updateMatrixWorld(true); }
}
function boxOf(o) {   /* skinned-mesh box from posed bones (Box3.setFromObject uses bind-pose geometry for skinned meshes in old three) */
  const b = new THREE.Box3(), v = new THREE.Vector3();
  o.traverse((m) => { if (!m.isMesh) return; const p = m.geometry.attributes.position; if (!p) return;
    for (let k = 0; k < p.count; k += 7) { v.fromBufferAttribute(p, k); if (m.isSkinnedMesh) m.applyBoneTransform(k, v); v.applyMatrix4(m.matrixWorld); b.expandByPoint(v); } });
  return b;
}

function setFace(name) {
  const f = FACES[name] || {};
  for (const p of people) for (const m of p.morphs) { m.morphTargetInfluences.fill(0); for (const k in f) { const j = m.morphTargetDictionary[k]; if (j != null) m.morphTargetInfluences[j] = f[k]; } }
}
function at() {
  setFace(qv("face") || "neutral");
  const fi = qv("focus");
  if (fi != null) {   /* close-up of person fi's head: 0.8 m in front, a touch above eye line */
    const hp = people[+fi].head.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, 0.07, 0));
    camera.position.copy(hp).add(new THREE.Vector3(0, 0.03, 0.85)); camera.lookAt(hp); camera.fov = +(qv("ffov") || 22); camera.updateProjectionMatrix();
  } else {
  const c = (qv("cam") || "0,2.15,9.5,0,1.15,-4.5,24").split(",").map(Number);
  camera.position.set(c[0], c[1], c[2]); camera.lookAt(c[3], c[4], c[5]); camera.fov = c[6]; camera.updateProjectionMatrix(); }
  renderer.toneMappingExposure = +(qv("exp") || 1);
  renderer.render(scene, camera);
  const tags = document.getElementById("tags"); tags.innerHTML = "";
  if (+(qv("labels") || 0)) for (const p of people) { const s = p.head.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, 0.3, 0)).project(camera), d = document.createElement("div");
    d.className = "tag"; d.textContent = p.label.split(" ")[0]; d.style.left = `${(s.x + 1) / 2 * W}px`; d.style.top = `${(1 - s.y) / 2 * H - 30}px`; tags.appendChild(d); }
}

(async () => {
  const env = await new THREE.TextureLoader().loadAsync("assets/hdri2/kloofendal_43d_clear_puresky.jpg"); env.mapping = THREE.EquirectangularReflectionMapping; env.colorSpace = THREE.SRGBColorSpace;
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromEquirectangular(env).texture; scene.background = env; scene.backgroundIntensity = 0.85; pm.dispose();
  scene.fog = new THREE.Fog(0xcfd6dc, 120, 2600);
  const sun = new THREE.DirectionalLight(0xffe2bd, 3.6), sd = new THREE.Vector3(0.25, 0.62, 0.74).normalize();   /* main.js SUNB: high, behind the camera, front-lit */
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.02;
  Object.assign(sun.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, near: 1, far: 220 }); sun.shadow.camera.updateProjectionMatrix();
  sun.target.position.set(0, 0, ZP); sun.position.copy(sun.target.position).addScaledVector(sd, 80);
  scene.add(sun, sun.target, new THREE.HemisphereLight(0xcfdcf0, 0x6b6656, 1.25));
  await buildPark({ scene });
  const fer = (await gl.loadAsync("assets/models/ferrari.glb")).scene;
  [[-6.8, -16, 0xc40f1c], [-6.8, -27, null], [6.8, -40, null]].forEach(([x, z, col]) => { const car = col ? paint(fer.clone(true), col, /^PaletteMaterial007$/) : fer.clone(true); car.position.set(x, 0, z); car.rotation.y = x < 0 ? 0 : Math.PI; scene.add(car); });
  for (let i = 0; i < CAST.length; i++) await person(CAST[i], i);
  window.__at = at; window.__dbg = { camera, k: 1 }; window.__scene = scene; window.__people = people.map((p) => [p.label, !!p.head, p.morphs.length]); window.__ready = true; at();
})().catch((e) => console.error("BUILD FAILED " + (e && e.stack || e)));
