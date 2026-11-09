// Could armor stop a bullet? Every frame is a pure function of t (see at()). Cuts sit on the voice words.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { BokehPass } from "three/addons/postprocessing/BokehPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { hash, plateMaterial, bodyMaterial, makeKnight, makeSword, makeMace, makeArrow, makeBullet, makePistol, makeMail, chestAt } from "./armory.js";
import { buildWorld, SUN } from "./world.js";

const W = 1080, H = 1920;
// Shot starts, then the story beats, in seconds. Written off assets/voice/words.json (see build/timing.py).
const S = { open: 0, freeze: 4.60, wind: 8.05, chop: 11.45, skid: 12.30, mace: 14.55, bruise: 17.55, mail: 19.60, arrow: 23.60, back: 26.70, energy: 27.55, go: 31.40, ghost: 35.00, loop: 36.40, end: 37.60 };
const B = { bang: 4.30, stop: 5.45, swordHit: 11.80, maceHit: 16.60, arrowHit: 24.90, pierce: 34.20 };
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ramp = (t, a, b) => clamp((t - a) / (b - a));
const ease = (x) => x * x * (3 - 2 * x);
const mix = (a, b, x) => a + (b - a) * x;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const lerpV = (a, b, k) => a.clone().lerp(b, k);

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 0.88;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(28, W / H, 0.03, 260);
camera.layers.enable(1); // layer 1 = glows and sparks, kept out of the depth-of-field depth pass
scene.add(camera);

// Dusk battlefield: sky, ground, castle, banners, CC0 treeline, dust. See world.js.
let world = null;

// Lighting. Mid-morning sun behind the knight's left for the rim; a sky-blue bounce off the camera
// side is what keeps the front of the steel readable instead of a silhouette.
const key = new THREE.DirectionalLight(0xffeed2, 2.45);
key.position.copy(SUN).multiplyScalar(0.06); key.castShadow = true;
key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5; key.shadow.bias = -0.0004;
Object.assign(key.shadow.camera, { left: -3, right: 3, top: 3, bottom: -1.2, near: 1, far: 20 });
const bounce = new THREE.DirectionalLight(0xbcd8ff, 0.75); bounce.position.set(1.8, 2.0, 4.6);
const fill = new THREE.HemisphereLight(0xc8dcf2, 0x5d6b3a, 0.68);   // ground half green, to match the grass
const hotLight = new THREE.PointLight(0xff7a30, 0, 3, 2);
scene.add(key, bounce, fill, hotLight);

// Cast.
const plate = plateMaterial(), body = bodyMaterial();
plate.transparent = true; // fixed at compile time; the ghost only moves opacity
const PU = plate.userData.U, BU = body.userData.U;
const K = makeKnight({ plate, bodyMat: body }); scene.add(K.root);
const D = makeKnight({ tint: 0x8a9099 }); scene.add(D.root);   // light enough that a body shows, not just the gauntlet
const mail = makeMail(); K.torso.add(mail);
const rings = mail.userData.rings;
const sword = makeSword(); scene.add(sword);   // ONE sword, in world space, posed by swordPose()
const mace = makeMace(); scene.add(mace);
const arrow = makeArrow(); scene.add(arrow);
const bullet = makeBullet(); scene.add(bullet);

// The gun, with a gloved fist and a sleeve running off frame.
const gun = new THREE.Group(); gun.add(makePistol()); scene.add(gun);
{
  const glove = new THREE.MeshStandardMaterial({ color: 0x15161a, roughness: 0.72 });
  const fist = new THREE.Mesh(new THREE.SphereGeometry(0.040, 24, 18), glove); fist.scale.set(0.70, 1.05, 0.95); fist.position.set(0, -0.078, -0.168); fist.castShadow = false;
  // The forearm runs 1.6 m back, past the lens, so the near plane clips it and the arm reads as the
  // viewer's own. The old 0.34 m stub stopped in mid-air, which is what looked like a hand with no body.
  const sleeve = new THREE.Mesh(new THREE.CylinderGeometry(0.050, 0.038, 1.6, 20), new THREE.MeshStandardMaterial({ color: 0x2b303a, roughness: 0.9 }));
  sleeve.position.set(0.016, -0.086, -0.962); sleeve.rotation.set(-1.55, 0, 0); sleeve.castShadow = false;
  gun.add(fist, sleeve);
}

// Target points, in knight space (the knight stands at the origin).
const HIT = chestAt(Math.PI / 2 + 0.2, 1.33);
const DENT = chestAt(Math.PI / 2 - 0.38, 1.27);
const SWORD = chestAt(Math.PI / 2 + 0.55, 1.36);
PU.uDent.value[0].set(DENT.x, DENT.y, DENT.z, 0.05);
PU.uDent.value[1].set(HIT.x, HIT.y, HIT.z, 0.024);
BU.uB.value.set(DENT.x, DENT.y, DENT.z - 0.012, 0.062);
BU.uW.value.set(HIT.x, HIT.y, HIT.z - 0.012, 0.05);
const holeBack = new THREE.Mesh(new THREE.SphereGeometry(0.036, 24, 16), new THREE.MeshBasicMaterial({ color: 0x050505 }));
holeBack.position.set(HIT.x, HIT.y, HIT.z - 0.056); K.torso.add(holeBack);
const GUN = V(HIT.x, HIT.y, 1.72);
const FROZEN = V(HIT.x, HIT.y, HIT.z + 0.04);

// Billboards on layer 1: soft glow, flash star, shock ring.
const billVS = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`;
function bill(fs, uniforms = {}) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, vertexShader: billVS, fragmentShader: fs, uniforms: { uC: { value: new THREE.Color(1, 1, 1) }, uA: { value: 0 }, uR: { value: 0.5 }, uS: { value: 0 }, ...uniforms } }));
  m.layers.set(1); m.renderOrder = 6; m.visible = false; scene.add(m); return m;
}
const glowFS = `varying vec2 vUv; uniform vec3 uC; uniform float uA; void main(){ float r = length(vUv-.5)*2.; float g = pow(max(1.-r,0.),2.6); gl_FragColor = vec4(uC*g*uA,1.); }`;
const starFS = `varying vec2 vUv; uniform vec3 uC; uniform float uA,uS; void main(){ vec2 p=(vUv-.5)*2.+vec2(1e-4,7e-5); float r=length(p), a=atan(p.y,p.x);
  float sp=.16+.84*pow(abs(cos(a*2.5+uS)),18.)+.5*pow(abs(cos(a*3.5-uS*1.7)),30.); float g=pow(max(1.-r/max(sp,.05),0.),1.3); gl_FragColor=vec4(uC*g*uA+vec3(1.)*pow(max(1.-r*3.2,0.),2.)*uA*2.,1.); }`;
const ringFS = `varying vec2 vUv; uniform vec3 uC; uniform float uA,uR; void main(){ float r=length(vUv-.5)*2.; float g=exp(-pow((r-uR)/.035,2.))+.35*exp(-pow((r-uR)/.12,2.)); gl_FragColor=vec4(uC*g*uA,1.); }`;
const trailFS = `varying vec2 vUv; uniform vec3 uC; uniform float uA; void main(){ float x=abs(vUv.x-.5)*2.; float g=exp(-x*x*16.)*pow(clamp(vUv.y,0.,1.),1.6); // MSAA can push vUv past the edge; pow of a negative is a NaN that bloom spreads frame-wide
  gl_FragColor=vec4(uC*g*uA,1.); }`;
const flash = bill(starFS), glowA = bill(glowFS), glowB = bill(glowFS), ring1 = bill(ringFS), ring2 = bill(ringFS), trail = bill(trailFS), sunGlow = bill(glowFS);
function place(b, pos, size, color, a, extra = {}) {
  b.visible = a > 0.002; b.position.copy(pos); b.scale.set(size, size, 1); b.quaternion.copy(camera.quaternion);
  const u = b.material.uniforms; u.uA.value = a; u.uC.value.setRGB(...color);
  for (const k in extra) u[k].value = extra[k];
}

// Sparks: every particle is a closed-form arc from a seeded burst, so any frame can be drawn alone.
const burst = [];
function addBurst(t0, pos, n, speed, life, grav, dir, seed) {
  for (let i = 0; i < n; i++) {
    const h = (k) => hash(seed + i * 7.3 + k);
    const v = V(h(1) - 0.5, h(2) - 0.5, h(3) - 0.5).normalize().multiplyScalar(0.35 + h(4)).add(dir).normalize().multiplyScalar(speed * (0.3 + h(5)));
    burst.push({ t0: t0 + h(6) * 0.05, pos: pos.clone(), v, life: life * (0.4 + h(7)), grav });
  }
}
// One sword impact now, not two: the blade is continuous, so it only ever lands once.
addBurst(B.swordHit, SWORD, 130, 2.3, 0.55, 4.2, V(0.3, 0.35, 0.7), 11);
const skidAt = (k) => chestAt(mix(Math.PI / 2 + 0.72, Math.PI / 2 - 0.62, k), mix(1.4, 1.2, k));
const SKID_T0 = 0.18, SKID_SPAN = 1.55;                       // the blade's travel across the plate, after the hit
const skidK = (t) => ease(clamp((t - B.swordHit - SKID_T0) / SKID_SPAN));
const FOLLOW = V(0.75, -0.45, 0.5).normalize();               // where the blade carries on to once it is off the plate
for (let i = 0; i < 26; i++) addBurst(B.swordHit + SKID_T0 + (i / 25) * SKID_SPAN, skidAt(i / 25), 8, 0.22, 0.6, 0.35, V(0.3, 0.1, 0.8), 40 + i);
addBurst(B.maceHit, DENT, 70, 0.6, 0.5, 1, V(-0.2, 0.2, 0.8), 77);
const MAIL_HIT = chestAt(Math.PI / 2 + 0.1, 1.31);
addBurst(B.arrowHit, V(MAIL_HIT.x, MAIL_HIT.y, MAIL_HIT.z + 0.01), 60, 0.3, 0.55, 0.6, V(0, 0.1, 0.8), 91);
addBurst(B.pierce, V(HIT.x, HIT.y, HIT.z + 0.004), 190, 0.34, 0.9, 0.28, V(0, 0.05, 0.9), 131);
const N = burst.length, spPos = new Float32Array(N * 3), spCol = new Float32Array(N * 3), spGeo = new THREE.BufferGeometry();
spGeo.setAttribute("position", new THREE.BufferAttribute(spPos, 3)); spGeo.setAttribute("color", new THREE.BufferAttribute(spCol, 3));
const dot = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d"), r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, "#fff"); r.addColorStop(0.35, "#fff"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const sparks = new THREE.Points(spGeo, new THREE.PointsMaterial({ size: 0.01, map: dot, vertexColors: true, transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending }));
sparks.frustumCulled = false; sparks.layers.set(1); sparks.renderOrder = 7; scene.add(sparks);
function drawSparks(t) {
  for (let i = 0; i < N; i++) {
    const p = burst[i], age = t - p.t0, a = age / p.life, on = a >= 0 && a < 1;
    const e = on ? age : 0, b = on ? (1 - a) * (1 - a) * 9 : 0;
    spPos[i * 3] = p.pos.x + p.v.x * e; spPos[i * 3 + 1] = p.pos.y + p.v.y * e - 0.5 * p.grav * e * e; spPos[i * 3 + 2] = p.pos.z + p.v.z * e;
    spCol[i * 3] = b; spCol[i * 3 + 1] = b * mix(0.25, 0.8, 1 - a); spCol[i * 3 + 2] = b * 0.16 * (1 - a);
  }
  spGeo.attributes.position.needsUpdate = true; spGeo.attributes.color.needsUpdate = true;
}

// Mail rings: base pose from the surface, then the ones around the arrow tear inward or fly off.
const ringDummy = new THREE.Object3D();
function drawRings(t) {
  const age = t - B.arrowHit, k = ease(clamp(age / 0.14));
  rings.list.forEach((r, i) => {
    const dx = r.x - MAIL_HIT.x, dy = r.y - MAIL_HIT.y, d = Math.hypot(dx, dy), near = clamp(1 - d / 0.05);
    let x = r.x, y = r.y, z = r.z, spin = 0;
    if (age > 0 && near > 0) {
      const free = hash(i) < 0.4 * near + 0.2 * (near > 0.6);
      if (free) { const e = Math.min(age, 1.1), s = 0.1 + hash(i + 3) * 0.14; x += (dx / (d + 1e-4)) * s * e; y += (dy / (d + 1e-4)) * s * e - 0.34 * e * e; z += (0.08 + hash(i + 5) * 0.14) * e; spin = e * 9 * hash(i + 7); }
      else { x += (dx / (d + 1e-4)) * 0.012 * near * k; y += (dy / (d + 1e-4)) * 0.012 * near * k; z -= 0.02 * near * near * k; }
    }
    ringDummy.position.set(x, y, z);
    ringDummy.rotation.set(spin, Math.atan2(Math.cos(r.ang), Math.sin(r.ang)) + r.tilt, spin * 0.6);
    ringDummy.updateMatrix(); rings.im.setMatrixAt(i, ringDummy.matrix);
  });
  rings.im.instanceMatrix.needsUpdate = true;
}

// Energy comparison props: a short cool bar for the arrow, a long hot one for the bullet.
const CY = 1.4, cmp = new THREE.Group(); cmp.position.set(0, CY, 0); scene.add(cmp);
const cmpArrow = makeArrow(); cmpArrow.rotation.y = Math.PI / 2; cmpArrow.scale.setScalar(0.62); cmpArrow.position.set(0.25, 0.25, 0); cmp.add(cmpArrow);
const cmpBullet = makeBullet(); cmpBullet.rotation.y = Math.PI / 2; cmpBullet.scale.setScalar(9); cmpBullet.position.set(0.09, -0.06, 0); cmp.add(cmpBullet);
const bar = (color, y) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.028), new THREE.MeshBasicMaterial({ color })); m.position.set(0, y, 0); cmp.add(m); return m; };
const barA = bar(new THREE.Color(0.3, 0.75, 1.15), 0.18), barB = bar(new THREE.Color(1.3, 0.5, 0.08), -0.16);

const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, camera));
const bokeh = new BokehPass(scene, camera, { focus: 4, aperture: 0.002, maxblur: 0.013 });
{ const r = bokeh.render.bind(bokeh); bokeh.render = (...a) => { camera.layers.disable(1); const sk = world?.sky; if (sk) sk.visible = false; r(...a); camera.layers.enable(1); if (sk) sk.visible = true; }; }
composer.addPass(bokeh);
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.15, 0.6, 1.25);
composer.addPass(bloom);
// Grade: a white flash on impacts and a soft vignette. The light does the colour, not the grade.
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uFlash: { value: 0 }, uVig: { value: 0.30 } },
  vertexShader: billVS,
  fragmentShader: `varying vec2 vUv; uniform sampler2D tDiffuse; uniform float uFlash,uVig;
    void main(){ vec3 c = texture2D(tDiffuse, vUv).rgb; vec2 p = (vUv - .5) * vec2(1080., 1920.);
      float vg = dot(p / vec2(790., 1210.), p / vec2(790., 1210.)); c *= 1. - uVig * smoothstep(.30, 1.25, vg);
      c = pow(c, vec3(1.0, .995, .99));                                   // a touch of warmth in the mids, nothing more
      gl_FragColor = vec4(c + uFlash * vec3(5., 4.6, 4.), 1.); }`,
});
composer.addPass(grade);
composer.addPass(new OutputPass());

const tmp = new THREE.Vector3(), tmpQ = new THREE.Quaternion();
function shake(pos, t, amt) { pos.x += Math.sin(t * 61) * amt; pos.y += Math.sin(t * 73 + 2) * amt; }
// A held camera for the open: two slow octaves, ~0.24 Hz and ~0.43 Hz, about a centimetre wide.
// Each term runs a whole number of cycles over S.end, so t = 0 and t = S.end land on the same value
// and the loop stays seamless.
const LOOPW = (n) => (Math.PI * 2 * n) / S.end;
function breathe(pos, t) {
  pos.x += (Math.sin(LOOPW(9) * t) * 0.65 + Math.sin(LOOPW(16) * t + 1.1) * 0.35) * 0.018;
  pos.y += (Math.sin(LOOPW(7) * t + 2.0) * 0.65 + Math.sin(LOOPW(13) * t + 0.4) * 0.35) * 0.013;
}
const bulletZ = (t) => {
  if (t < B.bang) return GUN.z;
  if (t < B.stop) return mix(GUN.z, FROZEN.z, 1 - (1 - ramp(t, B.bang, B.stop)) ** 2.6);
  if (t < S.go) return FROZEN.z;
  if (t < B.pierce) return mix(FROZEN.z, HIT.z, ramp(t, S.go, B.pierce) ** 3);
  return HIT.z - (t - B.pierce) * 0.5;
};
const arrowZ = (t) => t < B.arrowHit ? mix(3.2, MAIL_HIT.z, ramp(t, S.arrow, B.arrowHit)) : MAIL_HIT.z - clamp((t - B.arrowHit) / 0.12) * 0.11;

// ---------------------------------------------------------------- the sword
// ONE blade, posed straight into world space by a single continuous arc. v1 had two swords (one in the
// attacker's hand, one free-floating) that swapped mid-beat, which is what made it teleport and rewind.
// Posing the blade first and aiming the arm at its grip afterwards also guarantees the tip is ON the
// chest at B.swordHit, so the spark burst fires where the steel actually is.
const GRIP_TO_CONTACT = 0.74;                               // you strike with the strong of the blade, not the point
const HIGH = SWORD.clone().add(V(-0.46, 1.02, 0.62));       // where the contact point sits at full wind-up
const DIR_UP = V(-0.16, 0.95, -0.27).normalize();           // blade pointing up and back over the shoulder
const DIR_HIT = V(0.64, -0.41, -0.65).normalize();          // coming down across the chest
const DIR_SKID = V(0.86, -0.30, 0.40).normalize();          // following through, sliding off toward camera
const Q_UP = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), DIR_UP);
const Q_HIT = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), DIR_HIT);
const Q_SKID = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), DIR_SKID);
const SWING_T0 = 0.42;                                      // seconds of actual swing before contact

function swordPose(t, outContact) {
  let contact, q;
  if (t < B.swordHit - SWING_T0) {                          // wind-up: drifts up and settles, no reversal
    const k = ease(ramp(t, S.wind, B.swordHit - SWING_T0));
    contact = lerpV(HIGH.clone().add(V(0.2, -0.34, 0.12)), HIGH, k);
    q = Q_UP.clone();
  } else if (t < B.swordHit) {                              // the chop, accelerating into the plate
    const k = ramp(t, B.swordHit - SWING_T0, B.swordHit) ** 1.9;
    contact = lerpV(HIGH, SWORD, k);
    q = Q_UP.clone().slerp(Q_HIT, ease(k));
  } else {                                                  // bite, skid across the curve, then follow through out of frame
    const k = skidK(t);
    contact = skidAt(k).add(V(0, 0, 0.010));
    const over = t - (B.swordHit + SKID_T0 + SKID_SPAN);
    if (over > 0) contact.addScaledVector(FOLLOW, over * over * 1.9);
    q = Q_HIT.clone().slerp(Q_SKID, ease(clamp((t - B.swordHit) / 0.26)));
    const ring = Math.exp(-(t - B.swordHit) / 0.11) * Math.sin((t - B.swordHit) * 72) * 0.012;
    contact.add(V(ring, ring * 0.4, ring * 0.7));           // the blade rings against the plate
  }
  const dir = V(0, 1, 0).applyQuaternion(q);
  sword.quaternion.copy(q);
  sword.position.copy(contact).addScaledVector(dir, -GRIP_TO_CONTACT);
  if (outContact) outContact.copy(contact);
  return sword.position.clone().addScaledVector(dir, -0.10);   // the grip, for the arm to hold
}

// Aim the attacker's right arm at wherever the blade's grip ended up. The attacker is a backlit
// silhouette at the frame edge, so pointing the arm is enough; no IK needed.
function aimArmAt(grip) {
  const sh = new THREE.Vector3();
  D.armR.sh.getWorldPosition(sh);
  const want = grip.clone().sub(sh).normalize();
  const qW = new THREE.Quaternion().setFromUnitVectors(V(0, -1, 0), want);
  D.torso.getWorldQuaternion(tmpQ).invert();
  D.armR.sh.quaternion.copy(tmpQ.multiply(qW));
  D.armR.el.rotation.set(-0.14, 0, 0);
  D.armR.hand.rotation.set(0.5, 0, 0);
}

function poseKnight(t) {
  for (const [a, s] of [[K.armL, -1], [K.armR, 1]]) { a.sh.rotation.set(0.05, 0, s * 0.2); a.el.rotation.set(-0.42, 0, 0); }
  K.legL.hip.rotation.set(-0.1, 0, -0.07); K.legL.kn.rotation.x = 0.16; K.legR.hip.rotation.set(0.1, 0, 0.07); K.legR.kn.rotation.x = 0.1;
  const hit = (b, amt, dur) => t > b ? amt * Math.exp(-(t - b) / dur) * Math.sin(clamp((t - b) / 0.1) * 1.57) : 0;
  const breath = Math.sin(t * 1.7) * 0.008 * (t < B.bang || t > B.stop ? 1 : 0);
  const jolt = ease(ramp(t, B.pierce + 0.5, B.pierce + 1.5));
  K.torso.rotation.x = breath - hit(B.swordHit, 0.1, 0.25) - hit(B.maceHit, 0.09, 0.25) - jolt * 0.2;
  K.torso.rotation.z = hit(B.maceHit, 0.07, 0.3);
  K.head.rotation.x = 0.06 + jolt * 0.14;
  K.root.position.z = -jolt * 0.04;
  K.root.position.y = -0.045;
}

function poseAttacker(t, grip) {
  D.root.position.set(-0.72, -0.045, 1.18); D.root.rotation.y = 2.58;
  D.armL.sh.rotation.set(0.24, 0, -0.3); D.armL.el.rotation.set(-0.78, 0, 0);
  // Weight shifts forward through the swing and settles after it, so the body sells the blow.
  const lunge = ease(ramp(t, B.swordHit - SWING_T0, B.swordHit + 0.12));
  D.legL.hip.rotation.set(mix(-0.34, -0.56, lunge), 0, -0.06); D.legL.kn.rotation.x = mix(0.26, 0.42, lunge);
  D.legR.hip.rotation.set(mix(0.26, 0.44, lunge), 0, 0.06); D.legR.kn.rotation.x = 0.28;
  D.torso.rotation.x = mix(-0.12, 0.24, lunge);
  D.root.updateMatrixWorld(true);
  aimArmAt(grip);
}

// ---------------------------------------------------------------- one camera setting per shot
function shot(t) {
  let p, g, ap = 0.0016, fov = 28;
  if (t < S.freeze || t >= S.loop) {
    // COLD OPEN (and the matching loop frame): gun big in the near foreground, knight full-length behind it.
    const k = t >= S.loop ? ease(ramp(t, S.loop, S.end)) * 0.0 + 1 : ease(t / S.freeze);
    const push = t >= S.loop ? 0 : k;
    fov = 40;                                               // a wider lens: the gun reads big and the knight still fits
    p = V(mix(0.80, 0.64, push), mix(1.52, 1.47, push), mix(3.52, 3.16, push));
    g = V(mix(0.34, 0.30, push), mix(1.21, 1.26, push), mix(0.26, 0.20, push));
    breathe(p, t);                                          // a held camera, so the open is not dead still
    ap = 0.0006;                                            // keep the gun and the armour both readable
  } else if (t < S.wind) {                                  // ride in on the frozen bullet, then circle it
    const k = ease(ramp(t, S.freeze, S.freeze + 0.9)), fly = ease(ramp(t, S.freeze + 0.6, S.wind));
    const a = mix(0.92, -0.18, fly), r = mix(2.55, 3.15, fly);
    p = lerpV(V(HIT.x + 0.05, HIT.y + 0.03, bulletZ(t) + 0.17), V(Math.sin(a) * r, mix(1.14, 1.26, fly), Math.cos(a) * r), k);
    g = lerpV(V(HIT.x, HIT.y, bulletZ(t) + 0.008), V(0, 1.06, 0.14), k);
  } else if (t < S.chop) {                                  // wide on the wind-up
    // At fov 28 this frame is only ~1.1 m across at the knight, which cropped the attacker out and
    // left his gauntlet holding the sword with no body behind it. Same wide lens as the cold open,
    // aimed between the two so he enters frame left and the knight sits right.
    const k = ease(ramp(t, S.wind, S.chop));
    fov = 40;
    p = V(mix(1.92, 1.66, k), mix(1.34, 1.30, k), mix(4.05, 3.62, k)); g = V(-0.42, 1.15, 0.52);
  } else if (t < S.skid) {                                  // closer for the impact
    const k = ease(ramp(t, S.chop, S.skid));
    p = lerpV(V(0.80, 1.63, 1.52), V(0.66, 1.55, 1.33), k); g = V(SWORD.x, SWORD.y + 0.02, SWORD.z);
    shake(p, t, 0.014 * clamp(1 - (t - B.swordHit) / 0.35) * (t > B.swordHit ? 1 : 0));
  } else if (t < S.mace) {                                  // riding the blade as it slides off
    const c = skidAt(skidK(t));
    p = V(c.x * 0.4 + 0.76, c.y + 0.30, c.z + 1.56); g = V(c.x, c.y + 0.06, c.z);
  } else if (t < S.bruise) {                                // the mace blow
    p = V(mix(0.52, 0.40, ramp(t, S.mace, S.bruise)), 1.46, mix(1.92, 1.74, ramp(t, S.mace, S.bruise))); g = V(0.0, 1.33, 0.12);
    shake(p, t, 0.012 * clamp(1 - (t - B.maceHit) / 0.3) * (t > B.maceHit ? 1 : 0));
  } else if (t < S.mail) {                                  // steel ghosts off, the bruise underneath
    const k = ease(ramp(t, S.bruise, S.mail));
    p = V(mix(0.34, 0.16, k), mix(1.44, 1.34, k), mix(1.62, 1.26, k)); g = V(0.02, mix(1.34, 1.27, k), 0.1);
  } else if (t < S.arrow) {                                 // mail revealed
    const k = ease(ramp(t, S.mail, S.arrow));
    p = V(mix(0.30, 0.24, k), mix(1.40, 1.38, k), mix(1.30, 0.94, k)); g = V(MAIL_HIT.x, MAIL_HIT.y, MAIL_HIT.z);
  } else if (t < S.back) {                                  // following the arrow in, then the rings
    const k = ease(ramp(t, B.arrowHit, S.back));
    p = lerpV(V(MAIL_HIT.x + 0.06, MAIL_HIT.y + 0.07, arrowZ(Math.min(t, B.arrowHit)) + 0.66), V(0.30, 1.42, 0.68), k);
    g = V(MAIL_HIT.x, MAIL_HIT.y, mix(arrowZ(Math.min(t, B.arrowHit)) - 0.42, MAIL_HIT.z, k));
  } else if (t < S.energy) {                                // back to the frozen bullet
    const k = ease(ramp(t, S.back, S.energy));
    p = V(HIT.x - mix(0.27, 0.22, k), HIT.y + mix(0.03, 0.015, k), FROZEN.z + mix(0.05, 0.02, k)); g = V(HIT.x, HIT.y, FROZEN.z - 0.006);
  } else if (t < S.go) {                                    // arrow against bullet
    p = V(0, CY + 0.03, mix(2.2, 2.05, ramp(t, S.energy, S.go))); g = V(0, CY - 0.04, 0); ap = 0;
  } else if (t < S.ghost) {                                 // the bullet runs in and through
    const k = ease(ramp(t, S.go, B.pierce)), k2 = ease(ramp(t, B.pierce + 0.12, S.ghost));
    p = lerpV(V(HIT.x - 0.17, HIT.y + 0.02, FROZEN.z + 0.04), V(HIT.x - 0.13, HIT.y + 0.02, HIT.z + 0.09), k);
    p.lerp(V(HIT.x - 0.05, HIT.y + 0.015, HIT.z + 0.2), k2);
    g = V(HIT.x, HIT.y, mix(bulletZ(Math.min(t, B.pierce)) + 0.004, HIT.z, k2));
    shake(p, t, 0.0035 * clamp(1 - (t - B.pierce) / 0.3) * (t > B.pierce ? 1 : 0));
  } else {                                                  // pull back off the hole, into the loop frame
    const k = ease(ramp(t, S.ghost, S.loop));
    p = lerpV(V(0.12, 1.36, 1.15), V(1.16, 1.58, 4.45), k * k); g = lerpV(V(-0.03, 1.27, 0.05), V(-0.02, 1.22, 0.30), k);
  }
  camera.position.copy(p); camera.lookAt(g);
  if (camera.fov !== fov) { camera.fov = fov; camera.updateProjectionMatrix(); }
  bokeh.uniforms.focus.value = p.distanceTo(g); bokeh.uniforms.aperture.value = ap;
}

function at(t) {
  t = Math.min(t, S.end - 1e-3);
  const open = t < S.freeze || t >= S.loop;
  const cmpOn = t >= S.energy && t < S.go;
  const inMail = t >= S.mail && t < S.back;
  const swordOn = t >= S.wind && t < S.mace;
  // The gun only exists outside the cold open to source the muzzle flash and the trail, and both read
  // gun.position directly. Dropping it on the S.freeze cut means the orbit never circles a floating arm.
  const gunOn = open || t < B.bang + 0.3;
  // In the cold open the gun is a foreground prop by the lens, so the bullet does not exist on that path yet:
  // we see the flash, cut on the bang, and pick the round up in the air.
  const bulletOn = (t >= B.bang && !open && t < S.wind) || (t >= S.back && t < S.energy) || (t >= S.go && t < B.pierce + 0.06);

  K.root.visible = !cmpOn;
  K.root.position.y = -0.045;   // sabatons sit in the dirt, not above it
  D.root.visible = swordOn;
  K.chest.visible = !inMail; mail.visible = inMail;
  gun.visible = gunOn; bullet.visible = bulletOn;
  mace.visible = t >= S.mace && t < S.bruise + 0.3;
  sword.visible = swordOn;
  arrow.visible = t >= S.arrow && t < S.back;
  cmp.visible = cmpOn;
  if (world) { world.ground.visible = !cmpOn; world.horizon.visible = !cmpOn; world.sky.visible = !cmpOn; if (world.foliage) world.foliage.visible = !cmpOn; world.motes.visible = !cmpOn; }
  K.body.visible = (t >= S.bruise && t < S.mail) || t >= S.ghost;

  // Lighting is fixed dusk; only the hero intensity breathes, so the world never flickers between cuts.
  key.intensity = cmpOn ? 1.4 : 2.45;
  fill.intensity = cmpOn ? 0.85 : 0.68;
  holeBack.visible = t >= B.pierce && t < S.ghost;

  poseKnight(t);
  const grip = swordPose(t, tmp);
  if (swordOn) poseAttacker(t, grip);
  shot(t);

  // The low sun as a visible flare, behind the knight. Off in the comparison shot, which has no world.
  if (!cmpOn) {
    const toSun = SUN.clone().normalize();
    const d = camera.getWorldDirection(new THREE.Vector3()).dot(toSun);
    // Only a small flare, and only once the sun is well inside the frame, or it tints every shot orange.
    place(sunGlow, camera.position.clone().addScaledVector(toSun, 24), 6.5, [1.5, 1.34, 1.02], clamp((d - 0.55) / 0.42) * 0.20);
  }

  // Gun: aimed at the chest. In the cold open it sits close to the lens and points down the barrel at the knight.
  if (open) {
    const k = t >= S.loop ? 1 : ease(t / S.freeze);
    const fwd = camera.getWorldDirection(new THREE.Vector3());
    const right = fwd.clone().cross(V(0, 1, 0)).normalize();
    gun.position.copy(camera.position).addScaledVector(fwd, mix(0.96, 0.91, k)).addScaledVector(right, 0.082).add(V(0, mix(-0.072, -0.066, k), 0));
    gun.lookAt(HIT.x, HIT.y, HIT.z);     // lookAt alone already puts the muzzle on the chest
    // Yaw it off that aim line so the lens sees the slide, trigger guard and grip side-on. Aimed
    // straight down the view axis a pistol is just a dark lump, which is what it looked like.
    gun.rotateY(0.26); gun.rotateZ(0.05);
  } else {
    const kick = t > B.bang ? Math.exp(-(t - B.bang) / 0.09) * 0.03 * clamp((t - B.bang) / 0.02) : 0;
    gun.position.copy(GUN); gun.position.z += kick; gun.rotation.set(-kick * 3, Math.PI, 0);
  }

  // Bullet and its wake.
  bullet.position.set(HIT.x, HIT.y, bulletZ(t)); bullet.rotation.set(0, Math.PI, 0); bullet.rotateZ(t * 16); // nose toward the chest
  [flash, glowA, glowB, ring1, ring2, trail].forEach((b) => (b.visible = false));
  hotLight.intensity = 0;

  if (t < S.wind) {
    const a = t - B.bang;
    if (a >= 0 && a < 0.26) {
      // gun.position is the muzzle (makePistol puts its origin there), so this lands right in both shots.
      const muzzle = gun.position.clone().addScaledVector(V(HIT.x, HIT.y, HIT.z).sub(gun.position).normalize(), 0.03);
      place(flash, muzzle, (open ? 0.21 : 0.2) + a * 0.22, [7, 4, 1.4], (1 - a / 0.26) ** 2, { uS: Math.floor(a * 30) * 1.3 });
      hotLight.position.copy(muzzle); hotLight.intensity = (open ? 7 : 5) * (1 - a / 0.26);
    }
    // A thin line of air from the muzzle to the bullet, so a tiny bullet still reads in the wide shots.
    const bz = bulletZ(t), len = Math.abs(GUN.z - bz);
    if (!open && a > 0 && len > 0.02) {
      trail.visible = true; trail.position.set(HIT.x, HIT.y, (GUN.z + bz) / 2);
      trail.quaternion.setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0)); trail.scale.set(0.012, len, 1);
      trail.material.uniforms.uA.value = 0.75 * (1 - ramp(t, S.freeze + 0.4, S.wind) * 0.55); trail.material.uniforms.uC.value.setRGB(1.4, 1.25, 1.1);
    }
    if (!open && a > 0) place(glowB, bullet.position, 0.06, [1.4, 1.0, 0.6], t > B.stop ? 0.6 : 0.25);
  }

  // Sword: the hot scar where the blade is biting, all the way through the skid.
  if (swordOn && t >= B.swordHit) {
    const k = (t - B.swordHit - SKID_T0) / SKID_SPAN;
    place(glowA, tmp, 0.030, [5, 2.6, 0.8], k > 0 && k < 1 ? 0.8 : 0.35 * clamp(1 - (t - B.swordHit) / 0.3));
    const a = t - B.swordHit;
    if (a < 0.22) place(flash, SWORD, 0.12, [7, 5, 2.4], (1 - a / 0.22) ** 2, { uS: 2 });
  }

  // Mace: swings in, rebounds; the plate dents and stays dented.
  PU.uDepth.value[0] = 0.015 * ease(ramp(t, B.maceHit, B.maceHit + 0.07));
  if (mace.visible) {
    const inK = ramp(t, S.mace, B.maceHit) ** 2.4, outK = ease(ramp(t, B.maceHit + 0.02, B.maceHit + 0.65));
    const hand = lerpV(V(-1.05, 2.1, 1.0), V(-0.34, 1.5, 0.74), inK).lerp(V(-0.8, 1.85, 1.0), outK);
    const contact = V(DENT.x, DENT.y, DENT.z + 0.062).lerp(V(DENT.x - 0.2, DENT.y + 0.25, DENT.z + 0.4), outK);
    const dir = contact.clone().sub(hand).normalize();
    mace.quaternion.setFromUnitVectors(V(0, 1, 0), dir); mace.position.copy(contact).addScaledVector(dir, -0.3);
    const a = t - B.maceHit;
    if (a >= 0 && a < 0.5) {
      place(flash, DENT, 0.13, [6, 4.4, 2], clamp(1 - a / 0.14) ** 2, { uS: 4 });
      place(ring1, DENT, 0.5, [1.5, 1.6, 1.8], (1 - a / 0.5) ** 2 * 0.3, { uR: 0.16 + a * 1.5 });
    }
  }

  // Steel ghosts away to show the chest underneath. Kept partial: at full transparency it read as a pink blob.
  const bruise = ease(ramp(t, S.bruise, S.bruise + 0.5)) * (1 - ease(ramp(t, S.mail - 0.45, S.mail)));
  const final = ease(ramp(t, S.ghost, S.ghost + 0.4));
  const ghost = t < S.mail ? bruise : final;
  plate.opacity = 1 - 0.50 * ghost; plate.depthWrite = ghost < 0.55;
  BU.uBAmt.value = t >= B.maceHit ? ease(ramp(t, S.bruise, S.bruise + 0.6)) : 0;

  // Arrow.
  if (arrow.visible) {
    drawRings(t);
    arrow.position.set(MAIL_HIT.x, MAIL_HIT.y, arrowZ(t)); arrow.rotation.set(0.03, Math.PI, 0);
    const a = t - B.arrowHit;
    if (a > 0) arrow.rotation.x = 0.03 + Math.sin(a * 44) * 0.022 * Math.exp(-a * 4); // shaft shivers after it sticks
    if (a >= 0 && a < 0.3) place(flash, MAIL_HIT, 0.07, [4, 3.2, 2], (1 - a / 0.3) ** 2, { uS: 6 });
  } else if (inMail) {
    drawRings(t);
  }

  // Energy comparison.
  if (cmpOn) {
    const a = ease(ramp(t, S.energy + 0.1, S.energy + 0.5)), b = ease(ramp(t, S.energy + 0.45, S.energy + 1.3));
    barA.scale.x = 0.09 * a + 0.001; barA.position.x = -0.23 + 0.045 * a;
    barB.scale.x = 0.46 * b + 0.001; barB.position.x = -0.23 + 0.23 * b;
    const P1 = V(0.25, CY + 0.25, 0), P2 = V(0.09, CY - 0.06, 0), pulse = 0.85 + 0.15 * Math.sin(t * 22);
    cmpArrow.position.x = 0.25 + Math.sin(t * 2) * 0.006; cmpBullet.rotation.x = t * 5;
    place(glowA, P1, 0.10, [0.5, 1.2, 2], 0.38);
    place(glowB, P2, mix(0.10, 0.26, b), [3, 1, 0.22], (0.22 + 0.20 * b) * pulse);
    place(ring1, P2, 0.40, [3, 1, 0.3], 0.14 * b, { uR: ((t * 1.6) % 1) * 0.9 });
    place(ring2, P2, 0.40, [3, 1, 0.3], 0.14 * b, { uR: ((t * 1.6 + 0.5) % 1) * 0.9 });
  }

  // Frozen bullet, then it runs: nose heat builds, plate caves, the hole tears, hot rim fades.
  const a = t - B.pierce;
  PU.uDepth.value[1] = t >= B.pierce ? 0.013 * ease(clamp(a / 0.06)) : 0;
  PU.uHole.value.set(HIT.x, HIT.y, HIT.z, t >= B.pierce + 0.035 ? 0.0085 * ease(clamp((a - 0.035) / 0.07)) : 0);
  PU.uHeat.value = t >= B.pierce ? 1.4 * Math.exp(-a / 1.2) : 0;
  if (t >= S.back && t < S.energy) place(glowB, bullet.position, 0.03, [2, 1.1, 0.5], 0.12 + 0.2 * ramp(t, S.back, S.energy));
  if (t >= S.go && t < S.ghost) {
    const heat = ramp(t, S.go, B.pierce);
    if (a < 0) { place(glowB, bullet.position, mix(0.03, 0.05, heat), [3, 1.2, 0.3], 0.2 + 0.4 * heat); hotLight.position.copy(bullet.position).add(V(0, 0, 0.03)); hotLight.intensity = 0.05 * heat; }
    if (a >= 0 && a < 0.42) {
      place(flash, HIT, 0.05, [6, 3, 0.9], (1 - a / 0.42) ** 2, { uS: 8 });
      place(ring1, HIT, 0.12, [3, 1.5, 0.6], (1 - a / 0.42) ** 2 * 0.4, { uR: 0.1 + a * 2 });
    }
  }
  BU.uWAmt.value = t >= S.ghost ? ease(ramp(t, S.ghost, S.ghost + 0.3)) * (0.75 + 0.25 * Math.sin(t * 19)) : 0;
  if (t >= S.ghost && t < S.loop) place(glowA, HIT, 0.17, [3, 0.8, 0.15], 0.34 * ease(ramp(t, S.ghost, S.ghost + 0.3)) * (1 - ease(ramp(t, S.loop - 0.8, S.loop))));

  grade.uniforms.uFlash.value = (t >= B.bang && t < B.bang + 0.1 ? 0.05 * (1 - (t - B.bang) / 0.1) ** 2 : 0)
                              + (t >= B.pierce && t < B.pierce + 0.12 ? 0.09 * (1 - (t - B.pierce) / 0.12) ** 2 : 0);

  // Turn the environment so highlights sweep across the steel; extra speed through the orbit.
  scene.environmentRotation.y = t * 0.07 + ease(ramp(t, S.freeze, S.wind)) * 1.1;
  sparks.material.size = t < S.mace ? 0.018 : t < S.bruise ? 0.009 : 0.0034;
  drawSparks(t);
  if (world) world.drawMotes(t, camera);
  composer.render();
}

// The world loads asynchronously, so hold any seek that lands before it is ready and replay it.
let ready = false, pending = window.__hfThreeTime || 0;
addEventListener("hf-seek", (e) => { pending = e.detail.time; if (ready) at(pending); });
world = await buildWorld(scene, renderer);
ready = true;
at(pending);
