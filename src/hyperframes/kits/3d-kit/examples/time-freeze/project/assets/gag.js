// time-freeze lines 6-10: where the bird, the dragonfly and the girl's swat are at any (t, s). Pure functions.
// Bird: glides south down the avenue in the 0.4x slow-mo (n6-n7). Dragonfly: perched on the bench back beside the man (n8),
// takes off (n8, 0.2x), lands on his left cheek (n9, real time), lifts off as her hand crawls in (n10 POV, 0.2x), slap at T.slap.
import * as THREE from "three";
import { L, T, simT } from "./beats.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const cl = (x) => Math.min(1, Math.max(0, x)), sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const ss = (x) => x * x * x * (x * (x * 6 - 15) + 10);

// bird path (sim time): low over the avenue (east lanes, x 4, ~1.9 m), flying north (-Z) with the sun behind it, gentle banking
const B0 = simT(L.n6.s - 0.6), BV = 9.0, BSTART = V(4.0, 1.9, 13.0);
export function birdAt(s) {
  const u = s - B0, p = BSTART.clone().add(V(0.5 * Math.sin(u * 0.7), 0.12 * Math.sin(u * 1.3), -BV * u));
  const d = V(0.35 * Math.cos(u * 0.7), 0.16 * Math.cos(u * 1.3), -BV).normalize();
  return { vis: u > -0.3 && u < 9, pos: p, dir: d, flapT: s * 1.0, bank: -0.25 * Math.sin(u * 0.7) };
}
// dragonfly: darts around the bird (seeded hops, each an eased dash then a hover), then at n9 flies to the boy's cheek,
// perches, and lifts off just before the hand lands
export const PERCH = V(14.45, 1.27, -11.35), HOVER = V(13.6, 2.1, -10.4);
const h1 = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const HOP = 0.2, hopPt = (k) => V(-1.1 + 2.2 * h1(k), 0.35 + 0.8 * h1(k + 0.37), -0.6 + 1.9 * h1(k + 0.71));   // offset from the bird (metres)
const dart = (s) => { const k = Math.floor(s / HOP), u = s / HOP - k, e = ss(cl(u / 0.45)); return hopPt(k).lerp(hopPt(k + 1), e); };
const sFly0 = simT(L.n8.s + 0.55) - 0.16, sGo = simT(L.n9.s + 0.3), sLand1 = simT(L.n9.s + 2.6), sOff = simT(T.slap) - 0.06;
// the hand-off (n8): it comes up from behind the camera on the right, cuts across in front of the lens, and settles ahead-left of the bird
const sX = simT(L.n8.s + 0.55), XP = [V(1.0, 0.6, 2.4), V(0.45, 0.42, 1.5), V(0.15, 0.36, 0.9), V(-0.16, 0.33, 0.75), V(-0.2, 0.33, 0.7), V(-0.18, 0.33, 0.7)];   // offsets from the bird (+Z = behind it)
const cr1 = (a, b, c, d, k) => 0.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k * k + (3 * b - a - 3 * c + d) * k * k * k);
const crossPt = (u) => { const x = cl(u) * (XP.length - 1), i = Math.min(XP.length - 2, Math.floor(x)), k = x - i, P = (j) => XP[Math.max(0, Math.min(XP.length - 1, j))]; return V(...["x", "y", "z"].map((c) => cr1(P(i - 1)[c], P(i)[c], P(i + 1)[c], P(i + 2)[c], k))); };
const X0 = sX - 0.16, X1 = sX + 0.2;   // sim window of the crossing (the world is at ~0.28x here)
const sE0 = simT(L.n8.s + 1.7), sE1 = simT(L.n8.s + 4.6), hero = (s) => sm(sE0 - 0.03, sE0 + 0.03, s) * (1 - sm(sE1 - 0.03, sE1 + 0.03, s));   // the eye close-up: it holds a steady hover, facing the way it flies
const off = (s) => s < X0 ? dart(s) : crossPt((s - X0) / (X1 - X0)).lerp(V(-0.1, 0.34, -1.0).add(dart(s).multiplyScalar(0.22 * (1 - 0.85 * hero(s)))), sm(X1 + 0.05, X1 + 0.5, s));   // after it: small darts just ahead of the bird
const near = (s) => birdAt(s).pos.add(off(s));
export function flyAt(s, cheek, dy = 0) {   // dy = yaw of the cheek it lands on (relative to the first staging)
  if (s < sGo) { const p = near(s), q = near(s + 0.02), d = q.clone().sub(p);
    const bd = birdAt(s).dir, y0 = Math.atan2(d.x, d.z), y1 = Math.atan2(bd.x, bd.z), h = Math.max(hero(s), 0.75 * sm(sE0 - 0.03, sE0 + 0.03, s));   /* and from then on (the close third-person follow) it keeps pointing mostly where it is going */
    return { vis: s > sFly0, pos: p, yaw: y0 + Math.atan2(Math.sin(y1 - y0), Math.cos(y1 - y0)) * h, pitch: -0.1 * (1 - h), clip: { Hover_SlowMo10x: [1, s * 10] } }; }
  if (s < sLand1) { const u = cl((s - sGo) / (sLand1 - sGo)), k = ss(u), a = near(sGo), p = a.clone().lerp(cheek, k); p.y += 1.2 * Math.sin(Math.PI * k) * (1 - u);
    const d = cheek.clone().sub(a); return { vis: true, pos: p, yaw: u < 0.9 ? Math.atan2(d.x, d.z) : Math.PI * 0.75 + dy, pitch: 1.2 * sm(0.9, 1, u), clip: { Hover_SlowMo10x: [1, s * 10] } }; }
  if (s < sOff) return { vis: true, pos: cheek.clone(), yaw: Math.PI * 0.75 + dy, pitch: 1.2, clip: { Idle_Perched: [1, (s - sLand1) * 2.5] } };
  const u = s - sOff, p = cheek.clone().add(V(-0.25 * u * 6, 1.4 * u * 4, -0.6 * u * 6));   // straight up and back, away from the hand
  return { vis: u < 2, pos: p, yaw: Math.PI * 0.75 + dy, pitch: -0.4, clip: u < 0.49 ? { TakeOff_SlowMo10x: [1, u * 10] } : { Flight_RealSpeed: [1, u] } };
}
export const S_LAND = sLand1, S_WIND = simT(L.n10.s), S_SLAP = simT(T.slap);
