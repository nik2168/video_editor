// Could armor stop a bullet? Every frame is a pure function of t (see at()). Cuts sit on the voice words.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { BokehPass } from "three/addons/postprocessing/BokehPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { hash, plateMaterial, bodyMaterial, makeKnight, makeSword, makeMace, makeArrow, makeBullet, makePistol, makeMail, chestAt } from "./armory.js";

const W = 1080, H = 1920;
// Shot starts, then the story beats, in seconds.
const S = { pov: 0, shot: 1.66, orbit: 4.72, sword: 7.32, clash: 9.75, skid: 10.96, mace: 13.05, arrow: 16.11, mail: 17.3, back: 20.24, energy: 22.0, go: 24.1, ghost: 27.2, loop: 28.6, end: 29.4 };
const B = { bang: 3.3, freeze: 4.6, swordHit: 8.2, clashHit: 9.95, maceHit: 13.56, arrowHit: 17.63, hit: 26.42 };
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
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(28, W / H, 0.02, 80);
camera.layers.enable(1); // layer 1 = glows and sparks, kept out of the depth-of-field depth pass
scene.add(camera);

// Bright studio sky with dark bands, because polished steel only reads through contrast in what it reflects.
{
  const env = new THREE.Scene();
  env.background = new THREE.Color(0x4f769c);
  const panel = (w, h, x, y, z, v, tint = [1, 1, 1]) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(v * tint[0], v * tint[1], v * tint[2]), side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, 0, 0); env.add(m);
  };
  panel(14, 6, 0, 10, 3, 2.6); panel(2.4, 12, -9, 2, 6, 2.2); panel(4, 10, 10, 3, 3, 1.3);
  panel(40, 40, 0, -7, 0, 0.07, [1, 0.92, 0.84]);
  panel(3.4, 16, 6, 1, 8, 0.02); panel(3.4, 16, -3, 1, 10, 0.02); panel(3.5, 16, -10, 1, -4, 0.02); panel(4, 16, 5, 1, -9, 0.03);
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(env, 0.03).texture;
  scene.environmentIntensity = 0.85;
}
const sky = new THREE.Mesh(new THREE.SphereGeometry(40, 32, 24), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false,
  vertexShader: `varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
  fragmentShader: `varying vec3 vP; void main(){ float y = normalize(vP).y; vec3 c = mix(vec3(.62,.82,.98), vec3(.16,.47,.9), smoothstep(-.12,.5,y)); gl_FragColor = vec4(pow(c, vec3(2.2)), 1.); }`,
}));
scene.add(sky);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.3 }));
floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
const key = new THREE.DirectionalLight(0xfff2e0, 1.15);
key.position.set(-2.5, 6, 4); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 6; key.shadow.bias = -0.0003;
Object.assign(key.shadow.camera, { left: -2.5, right: 2.5, top: 2.5, bottom: -1, near: 1, far: 14 });
const fill = new THREE.HemisphereLight(0xd8ecff, 0x8d8a86, 0.22);
const hotLight = new THREE.PointLight(0xff7a30, 0, 3, 2);
const povLight = new THREE.PointLight(0xfff4e6, 0, 3, 2); povLight.position.set(0.35, 1.8, 0.35);
scene.add(key, fill, hotLight, povLight);

// Cast.
const plate = plateMaterial(), body = bodyMaterial();
plate.transparent = true; // fixed at compile time; the ghost only moves opacity
const PU = plate.userData.U, BU = body.userData.U;
const K = makeKnight({ plate, bodyMat: body }); scene.add(K.root);
const D = makeKnight({ tint: 0x868c96 }); scene.add(D.root);
const dSword = makeSword(); dSword.position.set(0, -0.075, 0.012); D.armR.hand.add(dSword);
const mail = makeMail(); K.torso.add(mail);
const rings = mail.userData.rings;
const swordE = makeSword(); scene.add(swordE);
const mace = makeMace(); scene.add(mace);
const arrow = makeArrow(); scene.add(arrow);
const bullet = makeBullet(); scene.add(bullet);

// The gun, with a gloved fist and a sleeve running off frame.
const gun = new THREE.Group(); gun.add(makePistol()); scene.add(gun);
{
  const glove = new THREE.MeshStandardMaterial({ color: 0x17181c, roughness: 0.75 });
  const fist = new THREE.Mesh(new THREE.SphereGeometry(0.052, 24, 18), glove); fist.scale.set(0.72, 1.0, 0.95); fist.position.set(0, -0.082, -0.178); fist.castShadow = true;
  const sleeve = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.062, 0.9, 20), new THREE.MeshStandardMaterial({ color: 0x2c3442, roughness: 0.9 }));
  sleeve.position.set(0.03, -0.235, -0.6); sleeve.rotation.set(1.27, 0, 0); sleeve.castShadow = true;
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
const trailFS = `varying vec2 vUv; uniform vec3 uC; uniform float uA; void main(){ float x=abs(vUv.x-.5)*2.; float g=exp(-x*x*16.)*pow(clamp(vUv.y,0.,1.),1.6); // MSAA can push vUv past the edge; pow of a negative is a NaN that bloom spreads frame-wide gl_FragColor=vec4(uC*g*uA,1.); }`;
const flash = bill(starFS), glowA = bill(glowFS), glowB = bill(glowFS), ring1 = bill(ringFS), ring2 = bill(ringFS), trail = bill(trailFS);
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
addBurst(B.swordHit, SWORD, 90, 2.6, 0.5, 5, V(-0.2, 0.3, 0.8), 11);
addBurst(B.clashHit, SWORD, 80, 0.42, 0.75, 0.5, V(-0.3, 0.4, 0.7), 23);
const skidAt = (k) => chestAt(mix(Math.PI / 2 + 0.72, Math.PI / 2 - 0.62, k), mix(1.4, 1.2, k));
for (let i = 0; i < 26; i++) addBurst(S.skid + 0.2 + i * 0.062, skidAt(i / 25), 7, 0.2, 0.6, 0.35, V(0.3, 0.1, 0.8), 40 + i);
addBurst(B.maceHit, DENT, 70, 0.6, 0.5, 1, V(-0.2, 0.2, 0.8), 77);
const MAIL_HIT = chestAt(Math.PI / 2 + 0.1, 1.31);
addBurst(B.arrowHit, V(MAIL_HIT.x, MAIL_HIT.y, MAIL_HIT.z + 0.01), 60, 0.3, 0.55, 0.6, V(0, 0.1, 0.8), 91);
addBurst(B.hit, V(HIT.x, HIT.y, HIT.z + 0.004), 190, 0.34, 0.9, 0.28, V(0, 0.05, 0.9), 131);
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
const bokeh = new BokehPass(scene, camera, { focus: 4, aperture: 0.002, maxblur: 0.012 });
{ const r = bokeh.render.bind(bokeh); bokeh.render = (...a) => { camera.layers.disable(1); sky.visible = false; r(...a); camera.layers.enable(1); sky.visible = true; }; }
composer.addPass(bokeh);
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.14, 0.45, 1.6);
composer.addPass(bloom);
// Grade: the view through the visor, a white flash, a soft vignette.
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uVisor: { value: 0 }, uFlash: { value: 0 }, uVig: { value: 0.28 } },
  vertexShader: billVS,
  fragmentShader: `varying vec2 vUv; uniform sampler2D tDiffuse; uniform float uVisor,uFlash,uVig;
    void main(){ vec3 c = texture2D(tDiffuse, vUv).rgb; vec2 p = (vUv - .5) * vec2(1080., 1920.);
      float vg = dot(p / vec2(760., 1180.), p / vec2(760., 1180.)); c *= 1. - uVig * smoothstep(.35, 1.25, vg);
      float yy = p.y - 150. + p.x * p.x * .00006; float hh = 215. * (1. - pow(abs(p.x) / 760., 3.));
      float d = abs(yy) - hh; float open = smoothstep(26., -26., d);
      vec2 q = vec2(abs(p.x) - 130., p.y + 650.); vec2 cell = mod(q + 55., 110.) - 55.; vec2 id = floor((q + 55.) / 110.);
      float inGrid = step(0., id.x) * step(id.x, 2.) * step(-1., id.y) * step(id.y, 1.);
      open = max(open, inGrid * smoothstep(30., 22., length(cell)));
      float rim = exp(-abs(d) / 34.) * step(0., d);
      vec3 inner = vec3(.012, .013, .016) + vec3(.13, .15, .18) * rim + vec3(.05) * exp(-abs(d) / 170.) * step(0., d);
      c = mix(c, mix(inner, c, open), uVisor);
      gl_FragColor = vec4(c + uFlash * vec3(5., 4.6, 4.), 1.); }`,
});
composer.addPass(grade);
composer.addPass(new OutputPass());

const look = new THREE.Vector3(), tmp = new THREE.Vector3();
function shake(pos, t, amt) { pos.x += Math.sin(t * 61) * amt; pos.y += Math.sin(t * 73 + 2) * amt; }
const bulletZ = (t) => {
  if (t < B.bang) return GUN.z;
  if (t < B.freeze) return mix(GUN.z, FROZEN.z, 1 - (1 - ramp(t, B.bang, B.freeze)) ** 2.6);
  if (t < S.go) return FROZEN.z;
  if (t < B.hit) return mix(FROZEN.z, HIT.z, ramp(t, S.go, B.hit) ** 3);
  return HIT.z - (t - B.hit) * 0.5;
};

// One camera setting per shot: position, target, focus distance and aperture.
function shot(t) {
  let p, g, ap = 0.0016;
  const flyK = ease(ramp(t, S.orbit, S.sword));
  if (t < S.shot || t >= S.loop) { // through the visor
    const k = t >= S.loop ? 1 : ease(t / S.shot);
    p = V(0, 1.63, 0.2); g = V(mix(0.0, -0.02, k), mix(1.46, 1.475, k), mix(0.98, 0.84, k));
  } else if (t < S.orbit) { // side-on, then riding the bullet in
    const k = ease(ramp(t, 3.5, 4.0)), z = bulletZ(t), push = ease(ramp(t, S.shot, B.bang));
    p = lerpV(V(HIT.x + 0.12, 1.47, mix(2.72, 2.52, push)), V(HIT.x + 0.04, HIT.y + 0.03, z + 0.15), k); g = lerpV(V(HIT.x - 0.03, 1.23, 0.6), V(HIT.x, HIT.y, z + 0.008), k);
    p.x += (t > B.freeze ? t - B.freeze : 0) * 0.02;
  } else if (t < S.sword) { // slow circle round the frozen moment
    const a = mix(0.95, -0.25, flyK), r = mix(2.7, 3.3, flyK);
    p = V(Math.sin(a) * r, mix(1.15, 1.25, flyK), Math.cos(a) * r); g = V(0, 1.05, 0.15);
  } else if (t < S.clash) { // the wide sword blow
    const k = ease(ramp(t, S.sword, S.clash));
    p = V(mix(1.75, 1.6, k), 1.3, mix(3.9, 3.6, k)); g = V(-0.3, 1.12, 0.4);
    shake(p, t, 0.012 * clamp(1 - (t - B.swordHit) / 0.35) * (t > B.swordHit ? 1 : 0));
  } else if (t < S.skid) { // the same blow, close
    const k = ease(ramp(t, S.clash, S.skid));
    p = lerpV(V(0.34, 1.4, 0.72), V(0.3, 1.4, 0.62), k); g = V(SWORD.x, SWORD.y, SWORD.z);
  } else if (t < S.mace) { // blade skidding across the plate
    const k = ramp(t, S.skid, S.mace), c = skidAt(ease(k));
    p = V(c.x * 0.6 + 0.08, c.y + 0.05, c.z + 0.34); g = c;
  } else if (t < S.arrow) { // mace, then the bruise
    const k = ease(ramp(t, B.maceHit + 0.2, 15.6));
    p = V(mix(0.34, 0.12, k), mix(1.44, 1.3, k), mix(1.72, 1.3, k)); g = V(mix(0.02, 0.02, k), mix(1.36, 1.24, k), 0.1);
    shake(p, t, 0.01 * clamp(1 - (t - B.maceHit) / 0.3) * (t > B.maceHit ? 1 : 0));
  } else if (t < S.mail) { // following the arrow in
    p = V(MAIL_HIT.x + 0.06, MAIL_HIT.y + 0.07, arrowZ(t) + 0.66); g = V(MAIL_HIT.x, MAIL_HIT.y, arrowZ(t) - 0.42);
  } else if (t < S.back) { // the impact on the rings
    const k = ease(ramp(t, S.mail, S.back));
    p = V(mix(0.24, 0.3, k), mix(1.4, 1.42, k), mix(0.56, 0.68, k)); g = V(MAIL_HIT.x, MAIL_HIT.y, MAIL_HIT.z);
  } else if (t < S.energy) { // back to the frozen bullet
    const k = ease(ramp(t, S.back, S.energy));
    p = V(HIT.x - mix(0.27, 0.22, k), HIT.y + mix(0.03, 0.015, k), FROZEN.z + mix(0.05, 0.02, k)); g = V(HIT.x, HIT.y, FROZEN.z - 0.006);
  } else if (t < S.go) { // arrow against bullet
    p = V(0, CY + 0.03, mix(2.2, 2.05, ramp(t, S.energy, S.go))); g = V(0, CY - 0.04, 0); ap = 0;
  } else if (t < S.ghost) { // bullet runs in and through
    const k = ease(ramp(t, S.go, B.hit)), k2 = ease(ramp(t, B.hit + 0.12, S.ghost));
    p = lerpV(V(HIT.x - 0.17, HIT.y + 0.02, FROZEN.z + 0.04), V(HIT.x - 0.13, HIT.y + 0.02, HIT.z + 0.09), k);
    p.lerp(V(HIT.x - 0.05, HIT.y + 0.015, HIT.z + 0.2), k2);
    g = V(HIT.x, HIT.y, mix(bulletZ(Math.min(t, B.hit)) + 0.004, HIT.z, k2));
    shake(p, t, 0.0035 * clamp(1 - (t - B.hit) / 0.3) * (t > B.hit ? 1 : 0));
  } else { // the steel falls away
    const k = ease(ramp(t, S.ghost, S.loop));
    p = V(mix(0.12, 0.2, k), mix(1.36, 1.32, k), mix(1.15, 1.5, k)); g = V(-0.03, 1.27, 0.05);
  }
  camera.position.copy(p); camera.lookAt(g);
  bokeh.uniforms.focus.value = p.distanceTo(g); bokeh.uniforms.aperture.value = ap;
}

const arrowZ = (t) => t < B.arrowHit ? mix(3.2, MAIL_HIT.z, ramp(t, S.arrow, B.arrowHit)) : MAIL_HIT.z - clamp((t - B.arrowHit) / 0.12) * 0.11;

function poseKnight(t) {
  for (const [a, s] of [[K.armL, -1], [K.armR, 1]]) { a.sh.rotation.set(0.05, 0, s * 0.2); a.el.rotation.set(-0.42, 0, 0); }
  K.legL.hip.rotation.set(-0.1, 0, -0.07); K.legL.kn.rotation.x = 0.16; K.legR.hip.rotation.set(0.1, 0, 0.07); K.legR.kn.rotation.x = 0.1;
  const hit = (b, amt, dur) => t > b ? amt * Math.exp(-(t - b) / dur) * Math.sin(clamp((t - b) / 0.1) * 1.57) : 0;
  const breath = Math.sin(t * 1.7) * 0.008 * (t < B.bang || t > B.freeze ? 1 : 0);
  const jolt = ease(ramp(t, B.hit + 0.5, B.hit + 1.5));
  K.torso.rotation.x = breath - hit(B.swordHit, 0.1, 0.25) - hit(B.maceHit, 0.09, 0.25) - jolt * 0.2;
  K.torso.rotation.z = hit(B.maceHit, 0.07, 0.3);
  K.head.rotation.x = 0.06 + jolt * 0.14;
  K.root.position.z = -jolt * 0.04;
}

function poseAttacker(t) {
  D.root.position.set(-0.62, 0, 1.12); D.root.rotation.y = 2.62;
  const raise = ease(ramp(t, S.sword, 7.95)), down = ease(ramp(t, 7.98, B.swordHit)), back = ease(ramp(t, B.swordHit + 0.1, B.swordHit + 0.9));
  D.armR.sh.rotation.set(mix(mix(-0.5, -2.75, raise), -1.2, down) - back * 0.35, 0, 0.1);
  D.armR.el.rotation.set(mix(-1.0, -0.2, down), 0, 0);
  dSword.rotation.x = mix(1.5, 2.28, down);
  D.armL.sh.rotation.set(0.2, 0, -0.25); D.armL.el.rotation.set(-0.7, 0, 0);
  D.legL.hip.rotation.set(-0.42, 0, -0.06); D.legL.kn.rotation.x = 0.3; D.legR.hip.rotation.set(0.32, 0, 0.06); D.legR.kn.rotation.x = 0.28;
  D.torso.rotation.x = mix(-0.08, 0.2, down) - back * 0.1;
}

function at(t) {
  t = Math.min(t, S.end - 1e-3);
  const pov = t < S.shot || t >= S.loop;
  const wide = t >= S.shot && t < S.orbit;
  const cmpOn = t >= S.energy && t < S.go;
  const inMail = t >= S.arrow && t < S.back;
  const swordShot = t >= S.sword && t < S.clash;
  const gunOn = pov || wide || (t >= S.orbit && t < S.sword);
  const bulletOn = (t >= B.bang && t < S.sword) || (t >= S.back && t < S.energy) || (t >= S.go && t < B.hit + 0.06);

  K.root.visible = !pov && !cmpOn;
  D.root.visible = swordShot;
  K.chest.visible = !inMail; mail.visible = inMail;
  gun.visible = gunOn; bullet.visible = bulletOn;
  mace.visible = t >= S.mace && t < S.arrow;
  swordE.visible = t >= S.clash && t < S.mace;
  arrow.visible = inMail;
  cmp.visible = cmpOn; floor.visible = !cmpOn;
  K.body.visible = t >= 14 && t < S.arrow || t >= S.ghost;

  key.position.set(-2.5, 6, pov ? -4 : 4); povLight.intensity = pov ? 2.6 : 0;
  key.intensity = t >= S.back && t < S.ghost && !(t >= S.energy && t < S.go) || (t > 3.9 && t < S.orbit) ? 0.55 : 1.15;
  holeBack.visible = t >= B.hit && t < S.ghost;
  poseKnight(t); poseAttacker(t);
  shot(t);

  // Gun: aimed at the chest; in the visor shots it sits close and points at the lens.
  if (pov) {
    const k = t >= S.loop ? 1 : ease(t / S.shot);
    gun.position.set(mix(0.05, 0.015, k), 1.52, mix(0.98, 0.84, k)); gun.lookAt(camera.position.x, camera.position.y - 0.02, camera.position.z);
    gun.rotateY(0.62); gun.rotateX(-0.08);
  } else {
    const kick = t > B.bang ? Math.exp(-(t - B.bang) / 0.09) * 0.03 * clamp((t - B.bang) / 0.02) : 0;
    gun.position.copy(GUN); gun.position.z += kick; gun.rotation.set(-kick * 3, Math.PI, 0);
  }

  // Bullet and its wake.
  bullet.position.set(HIT.x, HIT.y, bulletZ(t)); bullet.rotation.set(0, Math.PI, 0); bullet.rotateZ(t * 16); // nose toward the chest
  [flash, glowA, glowB, ring1, ring2, trail].forEach((b) => (b.visible = false));
  hotLight.intensity = 0;

  if (wide || (t >= S.orbit && t < S.sword)) {
    const a = t - B.bang;
    if (a >= 0 && a < 0.26) {
      place(flash, tmp.copy(GUN).add(V(0, 0, -0.03)), 0.2 + a * 0.3, [7, 4, 1.4], (1 - a / 0.26) ** 2, { uS: Math.floor(a * 30) * 1.3 });
      hotLight.position.copy(GUN).add(V(0, 0.05, -0.14)); hotLight.intensity = 4 * (1 - a / 0.26);
    }
    // A thin line of air from the muzzle to the bullet, so a tiny bullet still reads in the wide shots.
    const bz = bulletZ(t), len = Math.abs(GUN.z - bz);
    if (a > 0 && len > 0.02) {
      trail.visible = true; trail.position.set(HIT.x, HIT.y, (GUN.z + bz) / 2);
      trail.quaternion.setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0)); trail.scale.set(0.012, len, 1);
      trail.material.uniforms.uA.value = 0.7 * (1 - ramp(t, 5.0, S.sword) * 0.55); trail.material.uniforms.uC.value.setRGB(1.3, 1.3, 1.5);
    }
    place(glowB, bullet.position, 0.06, [1.3, 1.1, 0.7], t > B.freeze ? 0.55 : 0.2);
  }

  // Sword, close and skidding.
  if (swordE.visible) {
    if (t < S.skid) {
      const k = ease(ramp(t, S.clash, B.clashHit)), back = ease(ramp(t, B.clashHit + 0.03, S.skid));
      const dir = V(0.52, -0.62, -0.58).normalize(), tip = SWORD.clone().add(V(0, 0, 0.004)).addScaledVector(dir, -(1 - k) * 0.5 - back * 0.18);
      swordE.quaternion.setFromUnitVectors(V(0, 1, 0), dir); swordE.position.copy(tip).addScaledVector(dir, -0.72);
      const a = t - B.clashHit;
      if (a >= 0 && a < 0.2) place(flash, SWORD, 0.09, [7, 5, 2.4], (1 - a / 0.2) ** 2, { uS: 2 });
    } else {
      const k = ease(ramp(t, S.skid + 0.2, S.skid + 0.2 + 25 * 0.062)), c = skidAt(k);
      const dir = V(0.86, -0.28, 0.42).normalize();
      swordE.quaternion.setFromUnitVectors(V(0, 1, 0), dir); swordE.position.copy(c).add(V(0, 0, 0.012)).addScaledVector(dir, -0.56);
      place(glowA, c, 0.024, [5, 2.6, 0.8], 0.7 * (k > 0 && k < 1 ? 1 : 0));
    }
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

  // Steel ghosts away to show the chest underneath.
  const bruise = ease(ramp(t, 14.0, 14.5)) * (1 - ease(ramp(t, 15.5, 15.95)));
  const final = ease(ramp(t, S.ghost, S.ghost + 0.4));
  const ghost = t < S.arrow ? bruise : final;
  plate.opacity = 1 - 0.74 * ghost; plate.depthWrite = ghost < 0.5;
  BU.uBAmt.value = t >= B.maceHit ? ease(ramp(t, 14.2, 14.9)) : 0;

  // Arrow.
  if (inMail) {
    drawRings(t);
    arrow.position.set(MAIL_HIT.x, MAIL_HIT.y, arrowZ(t)); arrow.rotation.set(0.03, Math.PI, 0);
    const a = t - B.arrowHit;
    if (a > 0) arrow.rotation.x = 0.03 + Math.sin(a * 44) * 0.022 * Math.exp(-a * 4); // shaft shivers after it sticks
    if (a >= 0 && a < 0.3) place(flash, MAIL_HIT, 0.07, [4, 3.2, 2], (1 - a / 0.3) ** 2, { uS: 6 });
  }

  // Energy comparison.
  if (cmpOn) {
    const a = ease(ramp(t, S.energy + 0.1, S.energy + 0.5)), b = ease(ramp(t, 22.45, 23.3));
    barA.scale.x = 0.09 * a + 0.001; barA.position.x = -0.23 + 0.045 * a;
    barB.scale.x = 0.46 * b + 0.001; barB.position.x = -0.23 + 0.23 * b;
    const P1 = V(0.25, CY + 0.25, 0), P2 = V(0.09, CY - 0.06, 0), pulse = 0.85 + 0.15 * Math.sin(t * 22);
    cmpArrow.position.x = 0.25 + Math.sin(t * 2) * 0.006; cmpBullet.rotation.x = t * 5;
    place(glowA, P1, 0.13, [0.5, 1.2, 2], 0.5);
    place(glowB, P2, mix(0.16, 0.5, b), [3, 1, 0.22], (0.3 + 0.32 * b) * pulse);
    place(ring1, P2, 0.62, [3, 1, 0.3], 0.26 * b, { uR: ((t * 1.6) % 1) * 0.9 });
    place(ring2, P2, 0.62, [3, 1, 0.3], 0.26 * b, { uR: ((t * 1.6 + 0.5) % 1) * 0.9 });
  }

  // Frozen bullet, then it runs: nose heat builds, plate caves, the hole tears, hot rim fades.
  const a = t - B.hit;
  PU.uDepth.value[1] = t >= B.hit ? 0.013 * ease(clamp(a / 0.06)) : 0;
  PU.uHole.value.set(HIT.x, HIT.y, HIT.z, t >= B.hit + 0.035 ? 0.0085 * ease(clamp((a - 0.035) / 0.07)) : 0);
  PU.uHeat.value = t >= B.hit ? 1.4 * Math.exp(-a / 1.2) : 0;
  if (t >= S.back && t < S.energy) place(glowB, bullet.position, 0.03, [2, 1.1, 0.5], 0.12 + 0.2 * ramp(t, S.back, S.energy));
  if (t >= S.go && t < S.ghost) {
    const heat = ramp(t, S.go, B.hit);
    if (a < 0) { place(glowB, bullet.position, mix(0.03, 0.05, heat), [3, 1.2, 0.3], 0.2 + 0.4 * heat); hotLight.position.copy(bullet.position).add(V(0, 0, 0.03)); hotLight.intensity = 0.05 * heat; }
    if (a >= 0 && a < 0.42) {
      place(flash, HIT, 0.05, [6, 3, 0.9], (1 - a / 0.42) ** 2, { uS: 8 });
      place(ring1, HIT, 0.12, [3, 1.5, 0.6], (1 - a / 0.42) ** 2 * 0.4, { uR: 0.1 + a * 2 });
    }
  }
  BU.uWAmt.value = t >= S.ghost ? ease(ramp(t, S.ghost, S.ghost + 0.3)) * (0.75 + 0.25 * Math.sin(t * 19)) : 0;
  if (t >= S.ghost && !pov) place(glowA, HIT, 0.17, [3, 0.8, 0.15], 0.34 * ease(ramp(t, S.ghost, S.ghost + 0.3)));

  // Bright frame on the gunshot and the final hit; the visor lifts nothing, it is simply on in the POV shots.
  const flashAt = (b, amt, d) => t >= b && t < b + d ? amt * (1 - (t - b) / d) ** 2 : 0;
  grade.uniforms.uFlash.value = flashAt(B.bang, 0.05, 0.1) + flashAt(B.hit, 0.09, 0.12);
  grade.uniforms.uVisor.value = pov ? 1 : 0;

  // Turn the environment so highlights sweep across the steel; extra speed through the orbit.
  scene.environmentRotation.y = t * 0.09 + ease(ramp(t, S.orbit, S.sword)) * 1.3;
  sparks.material.size = t < S.clash ? 0.022 : t >= S.mace && t < S.arrow ? 0.009 : 0.0034;
  drawSparks(t);
  composer.render();
}

addEventListener("hf-seek", (e) => at(e.detail.time));
at(window.__hfThreeTime || 0);
