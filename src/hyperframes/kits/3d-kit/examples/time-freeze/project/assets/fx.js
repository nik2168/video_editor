// time-freeze: the camera pipeline. One frame = N sub-frames (shutter) of [scene -> thin-lens DOF], averaged = real motion blur;
// then bloom -> grade (split-tone, contrast, CA, vignette, grain, POV lens looks) -> output.
// Frozen moments: every sub-frame is identical except the camera move, so frozen things stay sharp and only real motion smears.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { TexturePass } from "three/addons/postprocessing/TexturePass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { FullScreenQuad } from "three/addons/postprocessing/Pass.js";

const VS = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }`;

// scatter-as-gather DOF: every tap carries its own circle of confusion; a tap only counts if its circle reaches this pixel,
// so a sharp subject keeps its edge in front of a blurred background and a blurred foreground spills over the subject.
const DOF_FS = `varying vec2 vUv; uniform sampler2D tCol, tDep; uniform vec2 uPx; uniform float uNear, uFar, uFocus, uAmt, uMax, uBoost, uOn, uSharp, uN;
  float lin(float d){ return uNear * uFar / (uFar - d * (uFar - uNear)); }
  float coc(vec2 uv){ float z = lin(texture2D(tDep, uv).x); if (uSharp > 0.) return clamp(uAmt * max(0., 1. - uSharp / z), 0., uMax); return clamp(uAmt * (1. - uFocus / z), -uMax, uMax); }   // px, signed (- = near)
  void main(){ vec3 c0 = texture2D(tCol, vUv).rgb; if (uOn < .5) { gl_FragColor = vec4(c0, 1.); return; }
    float r0 = abs(coc(vUv)); vec3 acc = vec3(0.); float wsum = 0.;
    const float GA = 2.39996323;
    for (int i = 0; i < 640; i++) { if (float(i) >= uN) break; float fi = float(i) + .5, r = sqrt(fi / uN) * uMax, a = fi * GA; vec2 uv = vUv + vec2(cos(a), sin(a)) * r * uPx;
      float cs = coc(uv), rs = abs(cs);
      float reach = smoothstep(r - 1.5, r + .5, rs);              // this tap's circle covers us
      float self = smoothstep(r - 1.5, r + .5, r0);               // or ours covers it (background blur gathers behind)
      float w = cs < 0. ? reach : min(reach, max(self, step(r0, rs) * reach));
      if (cs > 0. && r0 < rs - 1. && texture2D(tDep, uv).x > texture2D(tDep, vUv).x) w *= smoothstep(0., 2., r0);   // far blur never paints over a sharper nearer pixel
      vec3 s = texture2D(tCol, uv).rgb; float l = dot(s, vec3(.2126, .7152, .0722)); w *= 1. + uBoost * l * l / (1. + l);   // bright points open into bokeh balls
      acc += s * w; wsum += w; }
    vec3 c = wsum > 1e-3 ? acc / wsum : c0; gl_FragColor = vec4(mix(c0, c, smoothstep(.4, 1.2, max(r0, wsum > 0. ? 1. : 0.))), 1.); }`;

const GRADE_FS = `varying vec2 vUv; uniform sampler2D tDiffuse; uniform vec2 uRes; uniform float uT, uVig, uGrain, uCA, uSat, uCon, uSplit, uExp,
  uFreeze, uFlash, uBarrel, uHex, uWarmPov, uBlack, uWhite;
  float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  vec3 tex(vec2 uv){ return texture2D(tDiffuse, uv).rgb; }
  void main(){
    vec2 p = vUv - .5; p.x *= uRes.x / uRes.y; float r2 = dot(p, p);
    vec2 uv = vUv;
    if (uBarrel > 0.) { vec2 q = vUv - .5; q.x *= uRes.x / uRes.y; q *= 1. - uBarrel * dot(q, q); q.x /= uRes.x / uRes.y; uv = q / (1. - uBarrel * .12) + .5; }
    vec2 d = (uv - .5) * uCA * (1. + 3. * r2);
    vec3 c = vec3(tex(uv + d).r, tex(uv).g, tex(uv - d).b) * uExp;
    float l = dot(c, vec3(.2126, .7152, .0722));
    c = mix(vec3(l), c, uSat);
    c = mix(c, c * vec3(.86, 1.0, 1.10) + vec3(-.004, .004, .018), uSplit * (1. - smoothstep(.0, .55, l)));   // teal shadows
    c = mix(c, c * vec3(1.08, 1.0, .88), uSplit * smoothstep(.35, 1.2, l));                                     // warm highlights
    c = clamp(c, 0., 8.); c = c / (1. + uCon * .0) ; c = mix(c, c * c * (3. - 2. * c), uCon);                  // gentle S-curve
    // frozen time: a cool, slightly drained world (the girl reads warm because she is lit by the same sun; the grade only cools mids)
    float lf = dot(c, vec3(.2126, .7152, .0722)); c = mix(c, mix(vec3(lf), c, .55) * vec3(.9, .98, 1.08), uFreeze * .6);
    c = mix(c, vec3(1.), uFlash);
    c = mix(c, c * vec3(1.06, 1.0, .9), uWarmPov);
    if (uHex > 0.) {   // compound-eye: faint hexagon lattice that gets stronger toward the edge
      vec2 q = (vUv - .5) * uRes / 26.; q.y *= 1.1547; vec2 a = vec2(q.x + q.y * .5, q.y); vec2 f = fract(a) - .5; float e = max(abs(f.x), max(abs(f.y), abs(f.x + f.y)));
      c *= 1. - uHex * smoothstep(.36, .5, e) * (.25 + .75 * smoothstep(.05, .35, r2)); }
    c *= 1. - uVig * smoothstep(.12, .55, r2);
    c = c * (1. - uBlack) ;
    c += (h(vUv * uRes + uT * 61.7) - .5) * uGrain;
    c = mix(c, vec3(1.), uWhite);
    gl_FragColor = vec4(c, 1.); }`;

export function makePipeline(renderer, W, H, dpr) {
  const w = Math.round(W * dpr), h = Math.round(H * dpr);
  const depthTex = new THREE.DepthTexture(w, h); depthTex.type = THREE.UnsignedIntType;
  const sceneRT = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4, depthTexture: depthTex });
  const dofRT = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType });
  const accRT = new THREE.WebGLRenderTarget(w, h, { type: THREE.FloatType });
  const dofU = { tCol: { value: sceneRT.texture }, tDep: { value: depthTex }, uPx: { value: new THREE.Vector2(1 / w, 1 / h) }, uNear: { value: 0.1 }, uFar: { value: 1000 },
    uFocus: { value: 5 }, uAmt: { value: 0 }, uMax: { value: 24 }, uBoost: { value: 2.5 }, uOn: { value: 1 }, uSharp: { value: 0 }, uN: { value: 72 } };
  const dof = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: dofU, vertexShader: VS, fragmentShader: DOF_FS, depthTest: false, depthWrite: false }));
  const accU = { t: { value: dofRT.texture }, k: { value: 1 } };
  const acc = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: accU, vertexShader: VS, fragmentShader: `varying vec2 vUv; uniform sampler2D t; uniform float k; void main(){ gl_FragColor = vec4(texture2D(t, vUv).rgb * k, 1.); }`,
    blending: THREE.AdditiveBlending, depthTest: false, depthWrite: false, transparent: true }));
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType })); composer.setPixelRatio(1); composer.setSize(w, h);
  composer.addPass(new TexturePass(accRT.texture));
  const bloom = new UnrealBloomPass(new THREE.Vector2(w / 2, h / 2), 0.22, 0.55, 1.6); composer.addPass(bloom);
  const grade = new ShaderPass({ uniforms: { tDiffuse: { value: null }, uRes: { value: new THREE.Vector2(w, h) }, uT: { value: 0 }, uVig: { value: 0.32 }, uGrain: { value: 0.018 }, uCA: { value: 0.0016 },
    uSat: { value: 1.06 }, uCon: { value: 0.22 }, uSplit: { value: 0.6 }, uExp: { value: 1 }, uFreeze: { value: 0 }, uFlash: { value: 0 }, uBarrel: { value: 0 }, uHex: { value: 0 }, uWarmPov: { value: 0 }, uBlack: { value: 0 }, uWhite: { value: 0 } },
    vertexShader: VS.replace("vec4(position.xy, 0., 1.)", "projectionMatrix * modelViewMatrix * vec4(position, 1.)"), fragmentShader: GRADE_FS });
  composer.addPass(grade); composer.addPass(new OutputPass());

  // frame(n, setSub(i, k)): setSub poses the world + camera for sub-frame i (k in -0.5..0.5 of the shutter), then we render it.
  function frame(scene, camera, n, setSub, lens) {
    const prevTarget = renderer.getRenderTarget(), ac = renderer.autoClear;
    renderer.setRenderTarget(accRT); renderer.setClearColor(0x000000, 0); renderer.clear();
    for (let i = 0; i < n; i++) {
      setSub(i, n > 1 ? (i + 0.5) / n - 0.5 : 0);
      dofU.uNear.value = camera.near; dofU.uFar.value = camera.far; dofU.uFocus.value = lens.focus; dofU.uAmt.value = lens.amt * h / 1920; dofU.uMax.value = Math.max(1, lens.max * h / 1920); dofU.uOn.value = lens.amt > 0.05 ? 1 : 0; dofU.uSharp.value = lens.sharp || 0; dofU.uN.value = lens.taps || 72;
      renderer.setRenderTarget(sceneRT); renderer.autoClear = true; renderer.render(scene, camera);
      renderer.setRenderTarget(dofRT); dof.render(renderer);
      accU.k.value = 1 / n; renderer.setRenderTarget(accRT); renderer.autoClear = false; acc.render(renderer);
    }
    renderer.autoClear = ac; renderer.setRenderTarget(prevTarget);
    composer.render();
  }
  return { frame, grade: grade.uniforms, bloom, dof: dofU };
}
