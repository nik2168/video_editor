// time-freeze cameras. One list of shots; each shot = start time + 2..n keys {u, pos, look, fov, focus, amt} with u in 0..1 of the shot,
// eased (smootherstep) between keys. Optional shake (handheld, only while the world runs), roll, and per-shot grade.
// Positions in metres (park.js frame: avenue along Z, park on +X). Lines from beats.js, so the cut points follow the voice.
import * as THREE from "three";
import { L, T, SIM, simT } from "./beats.js";
import { ferAt } from "./crash.js";
import { birdAt } from "./gag.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const cl = (x) => Math.min(1, Math.max(0, x)), sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const ss = (x) => x * x * x * (x * (x * 6 - 15) + 10);
const n = (t, f, s) => Math.sin(t * f + s) * 0.6 + Math.sin(t * f * 2.31 + s * 1.7) * 0.3 + Math.sin(t * f * 5.17 + s * 0.3) * 0.1;
const fer = (s) => { const k = ferAt(s); return V(k[0], k[1] + 0.25, k[2]); };

export function createShots({ world }) {
  const GF = world.cast.gagF, GL = world.cast.gagL;   // the gag boy: facing, his left
  const D2 = L.n2.e - L.n2.s, at2 = (f) => L.n2.s + f * D2;
  const S = [
    // ---- n1: frame 0 = both cars converging on the crossing. Cut on contact, freeze on "time".
    { name: "1a-open", t: 0, shake: 0.6, keys: [
      { u: 0, pos: V(9.5, 8.0, 17.0), look: V(-0.5, 0.0, -4.0), fov: 42, focusOn: "ferrari", amt: 2 },
      { u: 1, pos: V(8.6, 6.6, 14.6), look: V(1.5, 0.3, -1.0), fov: 38, focusOn: "ferrari", amt: 3 } ] },
    // ---- n1 (from contact) + n2 + n3: ONE camera. Low on the launch; time stops; no cut: it lifts and swings round the hanging Ferrari,
    // through the glass and sparks, and runs on up the avenue into the frozen drone take (person, car, motion, water), then cranes up.
    { name: "2-take", t: 0.95, shake: 0.25, smooth: 0.5, take: [   // v4.1: gentle. No dash up the avenue: everything it shows is within a few metres, and the path is low-pass filtered (smooth = seconds)
      { t: 0.95, pos: V(14.0, 0.75, 12.4), lookOn: ["ferrari", 0.65, "boy", 0.35], fov: 36, focusOn: "ferrari", amt: 6 },
      { t: T.freeze + 0.05, via: 1, pos: V(13.85, 0.85, 12.0), lookOn: ["ferrari", 0.62, "boy", 0.38], fov: 35, focusOn: "ferrari", amt: 6 },
      { t: at2(0.146), via: 1, pos: V(12.0, 1.5, 4.9), lookOn: ["boyhead", 1], lookOff: V(-0.2, -0.2, 0), fov: 36, focusOn: "boyhead", amt: 6 },   // "every person": the boy, mid-step, the girl behind him
      { t: at2(0.265), via: 1, pos: V(11.6, 1.5, 4.5), lookOn: ["boyhead", 1], lookOff: V(-0.2, -0.2, 0), fov: 34, focusOn: "boyhead", amt: 6 },
      { t: at2(0.397), via: 1, pos: V(12.0, 1.8, 0.6), lookOn: ["ferrari", 1], fov: 34, focusOn: "ferrari", amt: 3 },   // "every car": the white one hanging in the air...
      { t: at2(0.577), via: 1, pos: V(10.4, 1.7, -1.6), lookOn: ["ferrari", 0.7, "figo", 0.3], fov: 34, focusOn: "ferrari", amt: 3 },   // ...and the red one that hit it
      { t: at2(0.70), via: 1, pos: V(7.4, 1.3, -0.2), look: V(3.5, 1.1, 1.0), fov: 30, focus: 2.2, amt: 4 },   // "every motion": a slow push through the glass and sparks
      { t: at2(0.82), via: 1, pos: V(6.6, 1.25, 0.0), look: V(3.5, 1.1, 1.0), fov: 29, focus: 1.8, amt: 4 },
      { t: at2(0.93), via: 1, pos: V(9.2, 1.3, 2.0), lookOn: ["water", 1], fov: 16, focusOn: "water", amt: 8 },   // "even the water": long lens across the road, from the side, so the ribbon hangs clear of him
      { t: L.n3.s + 0.2, via: 1, pos: V(9.7, 1.3, 3.4), lookOn: ["water", 1], fov: 17, focusOn: "water", amt: 8 },
      { t: L.n3.e + 0.3, pos: V(15.0, 10.0, -3.0), look: V(8.5, 0.0, 6.5), fov: 40, focusOn: "ferrari", amt: 1.2 } ] },   // one slow crane up
    // ---- n4: on her: standing in the road, shocked, looking at the frozen Ferrari; the camera eases back as she starts toward the boy
    { name: "4-girl", t: L.n4.s - 0.15, take: [
      { t: L.n4.s - 0.15, pos: V(7.9, 1.5, 7.6), lookOn: ["girl", 1], lookOff: V(0, -0.12, 0), fov: 30, focusOn: "girl", amt: 12 },
      { t: L.n4.e + 0.35, pos: V(9.9, 1.45, 7.0), lookOn: ["girl", 1], lookOff: V(0, -0.25, 0), fov: 33, focusOn: "girl", amt: 9 } ] },
    // ---- n5: she reaches him and shoves him ahead in slow-mo; once they are clear the world snaps back and the Ferrari slides past
    { name: "5-rescue", t: L.n5.s - 0.15, shakeAfter: T.safe, take: [
      { t: L.n5.s - 0.15, pos: V(13.9, 1.45, 11.4), lookOn: ["pair", 1], fov: 34, focusOn: "boy", amt: 7 },
      { t: T.grab, pos: V(14.1, 1.4, 10.9), lookOn: ["pair", 1], fov: 33, focusOn: "girl", amt: 7 },
      { t: T.safe - 0.1, pos: V(14.4, 1.35, 10.5), lookOn: ["pair", 1], fov: 34, focusOn: "boy", amt: 7 },
      { t: T.safe + 0.35, pos: V(14.5, 1.3, 10.6), lookOn: ["ferrari", 0.6, "pair", 0.4], fov: 40, focusOn: "ferrari", amt: 5 },
      { t: L.n6.s - 0.15, pos: V(14.55, 1.28, 10.7), lookOn: ["ferrari", 1], fov: 40, focusOn: "ferrari", amt: 4 } ] },
  ];
  // ---- n6 -> n8: ONE take on the bird and then the dragonfly. Face close-up (slow-mo), then up and over to just above and behind it
  // (wings + the street ahead) as the world drops to its speed, then peel off to the dragonfly darting beside it (slower still).
  // The hand-off is motivated: the dragonfly comes from behind the lens, cuts across the frame right in front of it, and the camera whips
  // after it (a fast pan that overshoots and settles, focus pulled onto the fly), then swings down in behind it.
  const W1 = [T.drop - 1.3, T.drop + 0.1], TX = L.n8.s + 0.55, W2 = [TX + 0.05, TX + 1.05], E0 = L.n8.s + 2.0, E1 = L.n8.s + 4.0;
  const back = (x) => { const c1 = 0.7, c3 = c1 + 1, y = cl(x) - 1; return 1 + c3 * y * y * y + c1 * y * y; };   // ease-out with a small overshoot
  S.push({ name: "6-bird-take", t: L.n6.s - 0.15, fn: (t) => {
    const b = birdAt(simT(t)), d = b.dir.clone().setY(0).normalize(), side = V(d.z, 0, -d.x), head = b.pos.clone().addScaledVector(d, 0.17).add(V(0, 0.03, 0));
    const A = { pos: b.pos.clone().addScaledVector(d, 1.9).addScaledVector(side, 0.75).add(V(0, 0.1, 0)), look: b.pos.clone().addScaledVector(d, 0.18).add(V(0, -0.06, 0)), fov: 22, focus: 2.0, amt: 14 };
    const B = { pos: b.pos.clone().addScaledVector(d, -1.3).add(V(0, 0.45, 0)), look: b.pos.clone().addScaledVector(d, 8).add(V(0, -1.3, 0)), fov: 50, focus: 1.25, amt: 3 };
    const fp = focusPts.fly?.() ?? b.pos, C = { pos: fp.clone().addScaledVector(d, -0.15).add(V(0, 0.045, 0)), look: fp.clone().addScaledVector(d, 5).add(V(0, -0.35, 0)), fov: 46, focus: 0.16, amt: 3 };   // third person, right behind it
    // once, mid-line: round to its face. Big compound eyes sharp, the wings beating in slow motion, the street soft behind
    const eye = ss(cl((t - E0) / 0.8)) * (1 - ss(cl((t - E1) / 0.9))), EY = { pos: fp.clone().addScaledVector(d, 0.105).addScaledVector(side, -0.05).add(V(0, 0.012, 0)), look: fp.clone().addScaledVector(d, 0.022).addScaledVector(side, -0.013).add(V(0, 0.021, 0)) };   // the head sits above and to one side of the model's centre
    const w1 = ss(cl((t - W1[0]) / (W1[1] - W1[0]))), w2 = ss(cl((t - W2[0]) / (W2[1] - W2[0])));
    const whip = back((t - (TX - 0.12)) / 0.42), wOn = cl((t - (TX - 0.12)) / 0.42), ahead = ss(cl((t - (TX + 0.55)) / 0.9));   // pan onto the fly, then ease the look out ahead of it
    const mixP = (a, c, w, lift) => a.clone().lerp(c, w).add(V(0, lift * Math.sin(Math.PI * w), 0));
    const pos = mixP(mixP(A.pos, B.pos, w1, 0.7), C.pos, w2, 0.12).addScaledVector(side, -0.24 * Math.sin(Math.PI * w2));   // arcs round behind it
    const look = A.look.clone().lerp(B.look, w1).lerp(fp.clone().lerp(C.look, ahead), whip);
    const lerp = (k) => A[k] + (B[k] - A[k]) * w1;
    pos.lerp(EY.pos, eye).addScaledVector(side, -0.13 * Math.sin(Math.PI * eye)).add(V(0, 0.02 * Math.sin(Math.PI * eye), 0)); look.lerp(EY.look, eye);   // swings round its side, never through it
    const fDist = pos.distanceTo(fp), pull = ss(wOn);
    return { pos, look, fov: lerp("fov") - 10 * Math.sin(Math.PI * cl((t - (TX - 0.12)) / 1.2)) + (C.fov - lerp("fov")) * w2 + (30 - C.fov) * eye, focus: lerp("focus") + (fDist - lerp("focus")) * pull, amt: lerp("amt") + (7 - lerp("amt")) * pull * (1 - 0.55 * w2) + 5 * eye }; },
    grade: (t) => ({ fps: t < L.n8.s ? Math.round(60 + 86 * sm(T.drop, T.drop + 1.6, t)) : Math.round(146 + 154 * sm(W2[1] - 0.6, W2[1] + 1.2, t)), fpsOp: sm(T.drop - 0.2, T.drop + 0.1, t) * (1 - sm(L.n9.s - 0.6, L.n9.s - 0.3, t)) }) });
  // ---- n9: the bench: the boy (the one she saved) and the girl; the dragonfly comes in and lands on his cheek; she winds up
  S.push({ name: "9-bench", t: L.n9.s - 0.15, keys: [
    { u: 0, pos: V(16.7, 1.45, -3.45), lookOn: ["boyhead", 0.5, "girl", 0.5], lookOff: V(0, -0.3, 0), fov: 30, focusOn: "boyhead", amt: 1.2 },
    { u: 1, pos: V(16.2, 1.45, -3.6), lookOn: ["boyhead", 0.5, "girl", 0.5], lookOff: V(0, -0.22, 0), fov: 27, focusOn: "boyhead", amt: 1.2 } ] });
  // ---- n10: slow-mo: her hand coming at the dragonfly on his cheek (focus on the fly); it lifts off just in time; then real time: the slap
  S.push({ name: "10a-hand", t: L.n10.s - 0.12, fn: (t) => { const c = cheekPt(); return { pos: c.clone().addScaledVector(GF, 0.82 - 0.07 * sm(L.n10.s, T.slap, t)).addScaledVector(GL, -0.02).add(V(0, 0.03, 0)), look: c.clone().addScaledVector(GL, -0.03).add(V(0, 0.04, 0)), fov: 29, focus: 0.82, amt: 2.5 }; } });
  S.push({ name: "10b-slap", t: T.slap - 0.1, shake: 1.6, shakeAfter: T.slap, keys: [
    { u: 0, pos: V(15.95, 1.5, -3.5), lookOn: ["boyhead", 0.5, "girl", 0.5], lookOff: V(0, -0.2, 0), fov: 24, focusOn: "boyhead", amt: 1.2 },
    { u: 1, pos: V(15.65, 1.5, -3.55), lookOn: ["boyhead", 0.5, "girl", 0.5], lookOff: V(0, -0.18, 0), fov: 23, focusOn: "boyhead", amt: 1.2 } ] });
  S.forEach((s, i) => { s.t1 = i + 1 < S.length ? S[i + 1].t : L.end; });
  // one light everywhere (high sun, bright grade); only its compass direction changes per scene so faces are front-lit
  const SUNC = V(0.6, 0.62, -0.5).normalize();   // from the north-east, over the park: the same sun for the crash, the rescue and the gag (the gag is shot from the park side, so it is front light there too)
  S.forEach((s) => { s.sun = /^6/.test(s.name) ? undefined : SUNC; });
  let focusPts = {}; const cheekPt = () => (focusPts.cheek?.() ?? V(13.9, 1.6, -11.9));
  return { shots: S, setFocusPoints(f) { focusPts = f; }, at(t) {
    let s = S[0]; for (const x of S) if (t >= x.t) s = x;
    if (s.fn) { const c = s.fn(t), look = c.look || (focusPts[c.lookOn]?.() ?? V(0, 1, 0)); const g = s.grade ? s.grade(t) : {};
      return { pos: c.pos, look, fov: c.fov, focus: c.focus, amt: c.amt, max: 26, roll: 0, sun: s.sun, shNear: s.shNear, hideBird: c.hideBird, hideFly: c.hideFly, grade: { name: s.name, ...g } }; }
    if (s.take && !s.keys) { const k = s.take, span = Math.max(1e-3, s.t1 - s.t); s.keys = k.map((x) => ({ ...x, u: (x.t - s.t) / span })); s.keys[s.keys.length - 1].u = Math.max(s.keys[s.keys.length - 1].u, 1); }
    const ev = (t) => {
    const u = cl((t - s.t) / Math.max(1e-3, s.t1 - s.t)); let i = 1; while (i < s.keys.length - 1 && u > s.keys[i].u) i++;
      const a = s.keys[i - 1], b = s.keys[i] || a, x = b === a ? 0 : cl((u - a.u) / (b.u - a.u));
      const m0 = a.via ? 1 : 0, m1 = b.via ? 1 : 0, k = b === a ? 0 : (s.take ? (-2 * x * x * x + 3 * x * x) + m0 * (x * x * x - 2 * x * x + x) + m1 * (x * x * x - x * x) : ss(x));
      const lk = (key) => { if (!key.lookOn) return key.look; const v = V(0, 0, 0); let w = 0; for (let j = 0; j < key.lookOn.length; j += 2) { const p = focusPts[key.lookOn[j]]?.(); if (p) { v.addScaledVector(p, key.lookOn[j + 1]); w += key.lookOn[j + 1]; } } return (w ? v.multiplyScalar(1 / w) : V(0, 1, 0)).add(key.lookOff || V(0, 0, 0)); };
      const cr = (p0, p1, p2, p3, k) => { const k2 = k * k, k3 = k2 * k; return p1.clone().multiplyScalar(2).add(p2.clone().sub(p0).multiplyScalar(k)).add(p0.clone().multiplyScalar(2).sub(p1.clone().multiplyScalar(5)).add(p2.clone().multiplyScalar(4)).sub(p3).multiplyScalar(k2)).add(p1.clone().multiplyScalar(3).sub(p0).sub(p2.clone().multiplyScalar(3)).add(p3).multiplyScalar(k3)).multiplyScalar(0.5); };
      const P = (j) => s.keys[Math.max(0, Math.min(s.keys.length - 1, j))].pos;
      const pos = s.take ? cr(P(i - 2), P(i - 1), P(i), P(i + 1), k) : a.pos.clone().lerp(b.pos, k), look = lk(a).clone().lerp(lk(b), k), fov = a.fov + (b.fov - a.fov) * k, amt = a.amt + (b.amt - a.amt) * k;
      const fp = (key) => key.focusOn ? (focusPts[key.focusOn]?.() ?? look).distanceTo(pos) : key.focus ?? pos.distanceTo(look);
      const focus = fp(a) + (fp(b) - fp(a)) * k;
      return { pos, look, fov, amt, focus }; };
    let { pos, look, fov, amt, focus } = ev(t);
    if (s.smooth) {   // low-pass the whole camera (Hann window, +-smooth seconds): no speed steps at the keys
      const N = 9, acc = { pos: V(0, 0, 0), look: V(0, 0, 0), fov: 0, amt: 0, focus: 0 }; let W = 0;
      for (let q = 0; q < N; q++) { const x = (q / (N - 1)) * 2 - 1, w = 0.5 + 0.5 * Math.cos(Math.PI * x) + 1e-3, e = ev(Math.min(s.t1, Math.max(s.t, t + x * s.smooth))); acc.pos.addScaledVector(e.pos, w); acc.look.addScaledVector(e.look, w); acc.fov += e.fov * w; acc.amt += e.amt * w; acc.focus += e.focus * w; W += w; }
      pos = acc.pos.multiplyScalar(1 / W); look = acc.look.multiplyScalar(1 / W); fov = acc.fov / W; amt = acc.amt / W; focus = acc.focus / W; }
    const live = s.shakeAfter != null ? sm(s.shakeAfter, s.shakeAfter + 0.1, t) : (t < T.freeze ? 1 : 0), sh = (s.shake ?? 0.5) * live;
    if (sh > 0) { pos.x += 0.012 * sh * n(t, 2.1, 1); pos.y += 0.012 * sh * n(t, 2.7, 2); look.x += 0.02 * sh * n(t, 1.7, 3); look.y += 0.02 * sh * n(t, 2.3, 4); }
    const frozen = t >= T.freeze && t < T.resume;
    return { pos, look, fov, focus, amt, max: 26, sun: s.sun, shNear: s.shNear, roll: 0.006 * sh * n(t, 1.3, 5), grade: { name: s.name, freeze: frozen ? sm(T.freeze, T.freeze + 0.3, t) * (1 - sm(T.resume - 0.05, T.resume + 0.25, t)) : 0, flash: 0 } };   /* v4 was approved without the freeze flash and without the hex lens on the dragonfly (both were accidentally off): kept off */
  } };
}
