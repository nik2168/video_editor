// Grape plasma: every frame is a pure function of t (see at()). Shots are cut on the voice words.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { BokehPass } from "three/addons/postprocessing/BokehPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";

const W = 1080, H = 1920;
const CUT = { waves: 2.92, focus: 5.42, burst: 8.25 }; // "Microwaves", "and all", "where"
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ramp = (t, a, b) => clamp((t - a) / (b - a));
const ease = (x) => x * x * (3 - 2 * x);
const mix = (a, b, x) => a + (b - a) * x;
const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x7fa6cb);
const camera = new THREE.PerspectiveCamera(28, W / H, 0.1, 80);

// Studio environment: pale blue room with big soft panels, so highlights read as softboxes.
{
  const env = new THREE.Scene();
  env.background = new THREE.Color(0x9fc4e6);
  const panel = (w, h, x, y, z, v) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(v, v, v * 1.02), side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, 0, 0); env.add(m);
  };
  panel(14, 7, 0, 10, 2, 7); panel(3, 12, -10, 2, 5, 4); panel(5, 9, 10, 3, 3, 2.5);
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(env, 0.06).texture;
  scene.environmentIntensity = 0.5;
}

// Seeded canvas textures.
function skinCanvas() {
  const c = document.createElement("canvas"); c.width = 2048; c.height = 1024;
  const g = c.getContext("2d");
  const grad = g.createLinearGradient(0, 0, 0, 1024);
  grad.addColorStop(0, "#5e8a18"); grad.addColorStop(0.18, "#8db02a"); grad.addColorStop(0.5, "#a8c63a"); grad.addColorStop(0.82, "#8db02a"); grad.addColorStop(1, "#5a8416");
  g.fillStyle = grad; g.fillRect(0, 0, 2048, 1024);
  for (let i = 0; i < 90; i++) { // meridian veins
    const x0 = hash(i) * 2048, wob = 14 + hash(i + 9) * 34, ph = hash(i + 5) * 6.28;
    g.strokeStyle = `rgba(${hash(i + 2) > 0.45 ? "236,244,170" : "116,150,36"},${0.22 + hash(i + 3) * 0.36})`;
    g.lineWidth = 1.5 + hash(i + 4) * 3.5; g.beginPath();
    for (let y = 0; y <= 1024; y += 16) { const x = x0 + Math.sin(y / 170 + ph) * wob; y ? g.lineTo(x, y) : g.moveTo(x, y); }
    g.stroke();
  }
  for (let i = 0; i < 1400; i++) { // lenticels
    g.fillStyle = `rgba(${hash(i + 40) > 0.5 ? "240,240,190" : "100,120,40"},${0.1 + hash(i + 41) * 0.2})`;
    g.beginPath(); g.arc(hash(i + 42) * 2048, hash(i + 43) * 1024, 0.8 + hash(i + 44) * 1.6, 0, 7); g.fill();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 8; return t;
}
function pulpCanvas() {
  const c = document.createElement("canvas"); c.width = c.height = 1024;
  const g = c.getContext("2d"), k = 512;
  const grad = g.createRadialGradient(k, k, 40, k, k, k);
  grad.addColorStop(0, "#f2f5b6"); grad.addColorStop(0.55, "#dcea86"); grad.addColorStop(0.86, "#bcd652"); grad.addColorStop(0.96, "#8fb52c"); grad.addColorStop(1, "#5e8a1c");
  g.fillStyle = grad; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 150; i++) { // radial juice sacs
    const a = hash(i) * 6.283, r0 = 60 + hash(i + 1) * 180, r1 = 330 + hash(i + 2) * 150;
    g.strokeStyle = `rgba(${hash(i + 3) > 0.5 ? "250,252,214" : "150,186,60"},${0.12 + hash(i + 4) * 0.22})`;
    g.lineWidth = 1.5 + hash(i + 5) * 5; g.beginPath(); g.moveTo(k + Math.cos(a) * r0, k + Math.sin(a) * r0);
    g.quadraticCurveTo(k + Math.cos(a + 0.12) * (r0 + r1) / 2, k + Math.sin(a + 0.12) * (r0 + r1) / 2, k + Math.cos(a) * r1, k + Math.sin(a) * r1); g.stroke();
  }
  for (const [sx, sy, rot] of [[-70, -62, 0.5], [84, 52, -0.35]]) { // two seeds
    g.save(); g.translate(k + sx, k + sy); g.scale(0.72, 0.72); g.rotate(rot);
    const sg = g.createRadialGradient(-10, -26, 6, 0, 0, 86); sg.addColorStop(0, "#9a6a30"); sg.addColorStop(0.7, "#5a3614"); sg.addColorStop(1, "#37200c");
    g.fillStyle = "rgba(150,170,70,.5)"; g.beginPath(); g.ellipse(0, 0, 66, 104, 0, 0, 7); g.fill();
    g.fillStyle = sg; g.beginPath(); g.moveTo(0, -84); g.bezierCurveTo(62, -30, 52, 74, 0, 78); g.bezierCurveTo(-52, 74, -62, -30, 0, -84); g.fill();
    g.restore();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const skin = skinCanvas(), pulp = pulpCanvas();

// Whole grape: lit back shell + opaque seeds, with a glossy skin blended over them (cheap stand-in for subsurface light).
function skinMaterial() {
  const m = new THREE.MeshPhysicalMaterial({ map: skin, bumpMap: skin, bumpScale: 0.35, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.12, emissive: 0xffffff, emissiveMap: skin, emissiveIntensity: 0.14, transparent: true });
  m.onBeforeCompile = (s) => {
    s.fragmentShader = s.fragmentShader.replace("#include <opaque_fragment>", `
      float fres = pow(1.0 - saturate(dot(normalize(vViewPosition), normal)), 1.7);
      diffuseColor.a = mix(0.74, 1.0, fres);
      #include <opaque_fragment>`);
  };
  return m;
}
const innerMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  vertexShader: `varying vec3 vN; void main(){ vN = normalize(mat3(modelMatrix)*normal); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `varying vec3 vN; void main(){ float k = smoothstep(-.9,.9,dot(normalize(vN),normalize(vec3(-.2,-.75,-.5))));
    gl_FragColor = vec4(mix(vec3(.16,.30,.03),vec3(.98,1.0,.3),k*k),1.); }`,
});
const sphere = new THREE.SphereGeometry(1, 128, 96);
const SCALE = new THREE.Vector3(1, 1, 1.1);
function wholeGrape(rot) {
  const g = new THREE.Group();
  const inner = new THREE.Mesh(sphere, innerMat); inner.scale.setScalar(0.985);
  const body = new THREE.Mesh(sphere, skinMaterial()); body.castShadow = true; body.renderOrder = 2;
  body.rotation.set(1.2 + rot, rot * 2, 0.4);
  g.add(inner, body);
  const seedGeo = new THREE.SphereGeometry(0.13, 24, 18), seedMat = new THREE.MeshStandardMaterial({ color: 0x6a4a1c, roughness: 0.6 });
  for (const [sx, sy, sz] of [[-0.12, 0.2, -0.25], [0.2, -0.12, -0.45]]) { const s = new THREE.Mesh(seedGeo, seedMat); s.scale.set(0.7, 1.2, 0.7); s.position.set(sx, sy, sz); s.rotation.z = sx * 3 + rot; g.add(s); }
  g.scale.copy(SCALE);
  return g;
}

// Cut grape: back half of the skin plus a flat face whose shader carries the trapped wave.
const capVS = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`;
const capFS = `
  varying vec2 vUv; uniform sampler2D tex; uniform float uT,uAmp,uConc,uAng;
  void main(){
    vec2 p=(vUv-.5)*2.; float r=length(p), th=atan(p.y,p.x);
    vec3 base=texture2D(tex,vUv).rgb*1.02;
    float d=th-uAng;
    float r1=.8+.055*sin(9.*d-uT*7.), r2=.56+.05*sin(6.*d+uT*5.), r3=.33+.04*sin(4.*d-uT*4.);
    float line=exp(-pow((r-r1)/.011,2.))+.8*exp(-pow((r-r2)/.01,2.))+.6*exp(-pow((r-r3)/.009,2.));
    float halo=exp(-pow((r-r1)/.06,2.))+.7*exp(-pow((r-r2)/.05,2.))+.5*exp(-pow((r-r3)/.045,2.));
    float focus=exp(uConc*10.*(cos(d)-1.));
    float g=(line*1.5+halo*.16)*focus*(1.+uConc*1.2);
    vec2 pc=vec2(cos(uAng),sin(uAng))*.97;
    float hot=uConc*uConc*exp(-dot(p-pc,p-pc)/.006);
    vec3 glow=mix(vec3(.35,.95,1.7),vec3(2.2,.9,1.7),uConc);
    gl_FragColor=vec4(base+uAmp*(glow*g*1.9+vec3(3.,2.4,3.)*hot*3.),1.);
  }`;
function cutGrape(ang) {
  const g = new THREE.Group();
  const shell = new THREE.Mesh(new THREE.SphereGeometry(1, 96, 64, Math.PI, Math.PI),
    new THREE.MeshPhysicalMaterial({ map: skin, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.14, emissive: 0xffffff, emissiveMap: skin, emissiveIntensity: 0.3 }));
  shell.castShadow = true;
  const cap = new THREE.Mesh(new THREE.CircleGeometry(1, 128), new THREE.ShaderMaterial({
    vertexShader: capVS, fragmentShader: capFS,
    uniforms: { tex: { value: pulp }, uT: { value: 0 }, uAmp: { value: 0 }, uConc: { value: 0 }, uAng: { value: ang } },
  }));
  g.add(shell, cap); g.userData.cap = cap; g.scale.copy(SCALE);
  return g;
}

// Inside of the oven.
const set = new THREE.Group(); scene.add(set);
{
  const c = document.createElement("canvas"); c.width = c.height = 1024; const g = c.getContext("2d");
  g.fillStyle = "#e9edf0"; g.fillRect(0, 0, 1024, 1024); g.fillStyle = "#b5c0c9";
  for (let y = 0; y < 26; y++) for (let x = 0; x < 26; x++) { g.beginPath(); g.arc(20 + x * 38 + (y % 2) * 19, 20 + y * 38, 7, 0, 7); g.fill(); }
  const perf = new THREE.CanvasTexture(c); perf.colorSpace = THREE.SRGBColorSpace;
  const wall = new THREE.MeshStandardMaterial({ color: 0x9fb0bf, roughness: 0.75 });
  const plane = (w, h, mat, pos, rot) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.set(...pos); m.rotation.set(...rot); m.receiveShadow = true; set.add(m); return m; };
  plane(30, 30, wall, [0, -1.4, 0], [-Math.PI / 2, 0, 0]).receiveShadow = false;
  plane(30, 30, wall, [0, 11, 0], [Math.PI / 2, 0, 0]);
  plane(30, 14, new THREE.MeshStandardMaterial({ color: 0x7fa6cb, roughness: 0.35 }), [0, 4.8, -9], [0, 0, 0]);
  plane(30, 14, wall, [-11, 4.8, 0], [0, Math.PI / 2, 0]);
  plane(30, 14, new THREE.MeshStandardMaterial({ map: perf, color: 0xb9c7d4, roughness: 0.45 }), [11, 4.8, 0], [0, -Math.PI / 2, 0]);
  const lamp = new THREE.Mesh(new THREE.PlaneGeometry(5, 2.2), new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 2.9, 2.6) }));
  lamp.position.set(-3, 10.9, -3); lamp.rotation.x = Math.PI / 2; set.add(lamp);
  const plate = new THREE.Mesh(new THREE.CylinderGeometry(6.6, 6.6, 0.16, 128), new THREE.MeshPhysicalMaterial({ color: 0xdcecf4, roughness: 0.3, metalness: 0, transparent: true, opacity: 0.2 }));
  plate.position.y = -0.08; set.add(plate);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(6.6, 0.1, 16, 160), new THREE.MeshPhysicalMaterial({ color: 0xf2fbff, roughness: 0.05, transparent: true, opacity: 0.7 }));
  rim.rotation.x = Math.PI / 2; rim.position.y = -0.03; set.add(rim);
  const roller = new THREE.Mesh(new THREE.TorusGeometry(3.8, 0.06, 16, 120), new THREE.MeshStandardMaterial({ color: 0x6a7682, roughness: 0.6 }));
  roller.rotation.x = Math.PI / 2; roller.position.y = -1.2; set.add(roller);
  const catcher = new THREE.Mesh(new THREE.CircleGeometry(6.5, 96), new THREE.ShadowMaterial({ opacity: 0.3 }));
  catcher.rotation.x = -Math.PI / 2; catcher.position.y = 0.005; catcher.receiveShadow = true; set.add(catcher);
}
const key = new THREE.DirectionalLight(0xfff4e4, 1.7);
key.position.set(-4, 12, 6); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 8; key.shadow.bias = -0.0004;
Object.assign(key.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 30 });
const hemi = new THREE.HemisphereLight(0xdcecff, 0x8d99a6, 0.4); const DARK = new THREE.Color(0x141a2c);
scene.add(key, hemi);
const plasmaLight = new THREE.PointLight(0xc070ff, 0, 40, 1.6); scene.add(plasmaLight);

const pair = new THREE.Group(); pair.position.y = 1; scene.add(pair);
const gL = wholeGrape(0.1), gR = wholeGrape(1.3); gL.position.x = -1; gR.position.x = 1; pair.add(gL, gR);
const cuts = new THREE.Group(); cuts.position.y = 1; scene.add(cuts);
const cL = cutGrape(0), cR = cutGrape(Math.PI); cL.position.x = -1; cR.position.x = 1; cuts.add(cL, cR);

// Incoming microwaves: glowing sine ribbons falling into the left grape.
const ribbons = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 7), new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  uniforms: { uT: { value: 0 }, uHead: { value: 1 }, uA: { value: 1 } }, vertexShader: capVS,
  fragmentShader: `varying vec2 vUv; uniform float uT,uHead,uA;
    void main(){ float y=vUv.y*7., x=(vUv.x-.5)*2.4, v=0.;
      for(int i=0;i<3;i++){ float f=float(i); float c=(f-1.)*.46; float w=c+.17*sin(y*3.1-uT*11.+f*2.1);
        v+=exp(-pow((x-w)/.022,2.))*1.5+exp(-pow((x-w)/.1,2.))*.28; }
      float head=smoothstep(uHead-.02,uHead+.4,vUv.y); float tail=smoothstep(.0,.14,vUv.y);
      gl_FragColor=vec4(vec3(.5,.95,1.7)*v*head*tail*uA,1.); }`,
}));
ribbons.position.set(-1, 4.3, 0.05); scene.add(ribbons);

// Plasma: two noisy billboards, pink-violet with a white core.
const plasmaFS = `varying vec2 vUv; uniform float uT,uP,uSeed;
  float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
  float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
  float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*n(p); p=p*2.03+7.1; a*=.5; } return s; }
  void main(){ vec2 p=(vUv-.5)*2.; p.y+=.22;
    float w=fbm(vec2(p.x*2.6+uSeed,p.y*2.1-uT*5.5));
    float w2=fbm(vec2(p.x*5.+uSeed*2.,p.y*4.-uT*9.));
    vec2 q=p+vec2((w-.5)*.75,(w2-.5)*.5);
    q.x*=1.+max(q.y,0.)*1.5;
    float d=length(q*vec2(1.,.74));
    float body=smoothstep(.8,.22,d/max(uP,.001));
    float core=smoothstep(.26,.02,d/max(uP,.001));
    vec3 col=mix(vec3(.25,.08,1.3),vec3(2.1,.3,1.9),body*body);
    col=mix(col,vec3(6.,4.8,6.),core);
    gl_FragColor=vec4(col*body*smoothstep(.28,.62,w2+body*.3),1.); }`;
const flame = (size, seed) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, vertexShader: capVS, fragmentShader: plasmaFS, uniforms: { uT: { value: 0 }, uP: { value: 0 }, uSeed: { value: seed } } }));
  m.renderOrder = 5; scene.add(m); return m;
};
const flames = [flame(3.2, 1.7), flame(2.1, 8.3)];

// Sparks follow a closed-form path from their seed, so any frame can be drawn on its own.
const N = 90;
const sparkPos = new Float32Array(N * 3), sparkCol = new Float32Array(N * 3);
const sparkGeo = new THREE.BufferGeometry();
sparkGeo.setAttribute("position", new THREE.BufferAttribute(sparkPos, 3));
sparkGeo.setAttribute("color", new THREE.BufferAttribute(sparkCol, 3));
const dot = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d"); const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, "#fff"); r.addColorStop(0.3, "#fff"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const sparks = new THREE.Points(sparkGeo, new THREE.PointsMaterial({ size: 0.075, map: dot, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
sparks.frustumCulled = false; scene.add(sparks);
const JUNCTION = new THREE.Vector3(0, 1.02, 0);
function drawSparks(t) {
  for (let i = 0; i < N; i++) {
    const t0 = CUT.burst + 0.05 + hash(i) * 1.4, life = 0.35 + hash(i + 200) * 0.45, a = (t - t0) / life;
    const on = a >= 0 && a < 1 ? 1 : 0, age = (t - t0) * on, th = hash(i + 400) * 6.283, up = 1.5 + hash(i + 600) * 3.8, out = 1 + hash(i + 800) * 3;
    sparkPos[i * 3] = JUNCTION.x + Math.cos(th) * out * age;
    sparkPos[i * 3 + 1] = JUNCTION.y + 0.2 + up * age - 4.5 * age * age;
    sparkPos[i * 3 + 2] = JUNCTION.z + Math.sin(th) * out * age;
    const b = on * (1 - a) * 5;
    sparkCol[i * 3] = b * 1.1; sparkCol[i * 3 + 1] = b * 0.75; sparkCol[i * 3 + 2] = b;
  }
  sparkGeo.attributes.position.needsUpdate = true; sparkGeo.attributes.color.needsUpdate = true;
}

// Plasma strength over time: a flicker on frame 0 (the hook), a pop on "plasma", the full burst at the end.
function plasmaAt(t) {
  const flick = 0.72 + 0.28 * Math.sin(t * 61) * Math.sin(t * 23 + 1);
  if (t < CUT.waves) return (0.42 * (1 - ease(ramp(t, 0.35, 0.95))) + 0.62 * ease(ramp(t, 2.28, 2.52))) * flick;
  if (t >= CUT.burst) return mix(0.18, 1, ease(ramp(t, CUT.burst + 0.02, 8.72))) * flick;
  return 0;
}

const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, camera));
const bokeh = new BokehPass(scene, camera, { focus: 10, aperture: 0.002, maxblur: 0.01 });
composer.addPass(bokeh);
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.32, 0.55, 1.15);
composer.addPass(bloom);
composer.addPass(new OutputPass());

const look = new THREE.Vector3();
function shot(t) {
  let pos, tgt, focus, ap = 0.0022;
  if (t < CUT.waves) { // slow push across the turning plate
    const k = ease(t / CUT.waves);
    pos = [mix(1.6, -0.5, k), mix(3.6, 2.5, k), mix(15.5, 12.5, k)]; tgt = [0, mix(0.2, 0.05, k), 0];
    focus = Math.hypot(pos[0], pos[1] - 1, pos[2]);
  } else if (t < CUT.focus) { // sliced left grape, waves fall in
    const k = ease(ramp(t, CUT.waves, CUT.focus));
    pos = [-1, mix(2.5, 1.45, k), mix(10.2, 7.4, k)]; tgt = [-1, mix(1.2, 0.45, k), 0];
    focus = pos[2]; ap = 0.0016;
  } else if (t < CUT.burst) { // both halves, dive into the contact point
    const k = ease(ramp(t, CUT.focus, CUT.burst));
    pos = [mix(0.5, 0, k), mix(1.5, 1.02, k), mix(13, 3.1, k)]; tgt = [0, mix(0.1, 0.72, k), 0];
    focus = pos[2]; ap = 0.0016;
  } else { // low and close on the whole pair
    const k = ease(ramp(t, CUT.burst, 10));
    pos = [mix(-1.3, -0.5, k), mix(0.75, 0.95, k), mix(13.5, 11.8, k)]; tgt = [0, mix(0.2, 0.75, k), 0];
    focus = Math.hypot(pos[0], pos[1] - 1, pos[2]);
    const shake = ramp(t, CUT.burst, 8.7) * 0.022;
    pos[0] += Math.sin(t * 57) * shake; pos[1] += Math.sin(t * 71 + 2) * shake;
  }
  camera.position.set(...pos); camera.lookAt(look.set(...tgt));
  bokeh.uniforms.focus.value = focus; bokeh.uniforms.aperture.value = ap;
}

function at(t) {
  const sliced = t >= CUT.waves && t < CUT.burst;
  pair.visible = !sliced; cuts.visible = sliced;
  pair.rotation.y = t < CUT.waves ? 0.62 - 0.11 * t : t >= CUT.burst ? 0.5 - 0.05 * (t - CUT.burst) : 0;
  const trapped = ease(ramp(t, 3.95, 4.5));
  const conc = ease(ramp(t, 5.6, 8.1));
  for (const c of [cL, cR]) {
    const u = c.userData.cap.material.uniforms;
    u.uT.value = t; u.uConc.value = conc;
    u.uAmp.value = t < CUT.focus ? (c === cL ? trapped : 0) : 1;
  }
  cR.visible = t >= CUT.focus;
  const rib = ribbons.material.uniforms;
  ribbons.visible = t >= CUT.waves && t < CUT.focus;
  rib.uT.value = t; rib.uHead.value = mix(1.05, -0.3, ease(ramp(t, CUT.waves, 4.1))); rib.uA.value = 1 - ramp(t, 4.3, 5);

  shot(t);
  const P = plasmaAt(t);
  flames.forEach((f, i) => {
    f.visible = P > 0.003;
    f.material.uniforms.uT.value = t; f.material.uniforms.uP.value = P;
    f.position.copy(JUNCTION); f.position.y += (t >= CUT.burst ? 1.25 * P : 0.12) * (i ? 0.85 : 1);
    f.scale.setScalar(t < CUT.burst ? 0.62 : 0.74);
    f.quaternion.copy(camera.quaternion);
  });
  plasmaLight.position.copy(JUNCTION).add(new THREE.Vector3(0, 0.6, 0.6));
  plasmaLight.intensity = 38 * P * P * (t >= CUT.burst ? 1 : 0.45);
  const dim = t >= CUT.burst ? ease(ramp(t, CUT.burst, 8.6)) : 0.55 * ease(ramp(t, 2.25, 2.5)) * (t < CUT.waves ? 1 : 0);
  key.intensity = mix(1.7, 0.16, dim);
  hemi.intensity = mix(0.4, 0.05, dim);
  scene.environmentIntensity = mix(0.5, 0.1, dim);
  scene.background.setHex(0x7fa6cb).lerp(DARK, dim);
  bloom.strength = 0.3 + 0.12 * dim;
  drawSparks(t);
  composer.render();
}

addEventListener("hf-seek", (e) => at(e.detail.time));
at(window.__hfThreeTime || 0);
