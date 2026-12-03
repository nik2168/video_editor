// two-words: a boy, the girl he likes, and her two-word reply (never readable). Three worlds: bedroom (night), campus (day), library (dream).
// Every shot = a slow orbit close-up with depth of field. place(t) is a pure function of t.
import * as THREE from "three";
import { makeStage } from "./stage.js";
import { loadGirl } from "./girl.js";
import { buildRoom } from "./room.js";
import { buildCampus, buildLibrary, WALK_Z } from "./campus.js";
import { makePhone } from "./phone.js";
import { buildGarden } from "./garden.js";
import { talk } from "./cast.js";
import { T, DUR } from "./beats.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z), cl = (x) => Math.min(1, Math.max(0, x)), sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const ism = (a, b, t) => { const k = cl((t - a) / (b - a)); return (b - a) * (k * k * k - k * k * k * k / 2) + Math.max(0, t - b); };   /* integral of sm(a, b, .): distance travelled while a speed eases in */
const bump = (a, b, c, d, t) => sm(a, b, t) * (1 - sm(c, d, t)), mixN = (a, b, k) => a + (b - a) * k, arr = (v) => v.toArray();
const S = makeStage(), Q = S.Q;
const room = await buildRoom(S.renderer), campus = await buildCampus(S.renderer, { dress: true }), lib = await buildLibrary(S.renderer);

// outside his window: a garden instead of the painted city (user, v4). The city backdrop planes are hidden, the garden brings its own rain.
room.scene.traverse((o) => { if (o.isMesh && o.geometry.type === "PlaneGeometry" && o.geometry.parameters.width === 64) o.visible = false; });
const garden = await buildGarden(room.scene, { cx: (room.WIN.x0 + room.WIN.x1) / 2, back: room.BACK, win: room.WIN });
// ---- cast. Clips are split into upper / lower body so they can sit (legs) while the arms do something else.
const LOWER = /(Pelvis|Thigh|Calf|Foot|Toe|^Bip01)\./;
const mask = (anims, name, lower) => { const c = anims.find((a) => a.name === name).clone(); c.name = (lower ? "lo:" : "up:") + name; c.tracks = c.tracks.filter((tr) => LOWER.test(tr.name) === lower); return c; };
const NOM = (Q.get("nomorph") || "").split(",").filter(Boolean), zeroM = (p) => { if (!NOM.length) return; p.root.traverse((o) => { if (o.morphTargetDictionary) for (const n of NOM) for (const k in o.morphTargetDictionary) if (k.startsWith(n)) o.morphTargetInfluences[o.morphTargetDictionary[k]] = 0; }); };
const boy = await loadGirl(room.scene, { file: "assets/models/two-words/boy.glb", height: 1.75, idle: "m_idle_neutral_01", lighten: false, palms: [-1, 1],
  clips: (a) => [mask(a, "m_sit_table_idle_neutral_01", true), mask(a, "m_sit_table_idle_neutral_01", false), mask(a, "m_sit_table_idle_waiting_01", false), mask(a, "m_sit_chair_idle_relaxed_01", true), mask(a, "m_sit_chair_idle_relaxed_01", false), mask(a, "m_gestic_laugh_low", false)] });
const girl = await loadGirl(campus.scene, { file: "assets/models/two-words/girl.glb", height: 1.63, idle: "f_idle_neutral_01", lighten: false,
  clips: (a) => [mask(a, "f_sit_table_idle_relaxed_01", true), mask(a, "f_sit_table_idle_relaxed_01", false), mask(a, "f_gestic_laugh_low", false), mask(a, "f_gestic_talk_relaxed_01", false), mask(a, "f_sit_chair_idle_relaxed_01", true), mask(a, "f_gestic_listen_relaxed_01", false)] });
const FRC = ["f_walk_stroll_01", "f_idle_neutral_01", "f_gestic_talk_relaxed_01", "f_gestic_listen_relaxed_01"];   /* her friend borrows the main girl's retargeted clips (same Rocketbox rig): a natural walk, no stiff arms */
const friend = await loadGirl(campus.scene, { file: "assets/models/people/Female_Adult_11.glb", height: 1.68, lighten: false, idle: "f_idle_neutral_01", clips: () => FRC.map((n) => { const c = girl.acts[n].getClip().clone(); c.name = "g:" + n; return c; }) });
const friends = [friend];   /* only the black-top friend (user: the white-shirt girl removed) */
const CN = +(Q.get("cn") ?? 0.7), CARDS = [];
for (const p of [boy, girl]) p.root.traverse((o) => { if (!o.isMesh) return; for (const mt of [].concat(o.material)) if (/opacity/.test(mt.name)) { if (Q.get("lash") === "hide") o.visible = false; else if (Q.has("oldhair") || p === girl) {   /* her long hair keeps its soft blended edge */ mt.alphaTest = 0.4; mt.depthWrite = false; mt.transparent = true; } else { mt.alphaTest = +(Q.get("hat") ?? 0.1); mt.opacity = +(Q.get("hop") ?? 0.5); mt.depthWrite = false; mt.transparent = true; o.castShadow = false; o.receiveShadow = false; if (!mt.userData.cc) { mt.userData.cc = mt.color.clone(); CARDS.push(mt); }
      if (!o.userData.rn && !Q.has("cardn")) { o.userData.rn = 1; const g = o.geometry = o.geometry.clone(); g.computeBoundingBox(); const c = g.boundingBox.getCenter(V(0, 0, 0)), P = g.attributes.position, N = g.attributes.normal, v = V(0, 0, 0); for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).sub(c).normalize().multiplyScalar(CN).add(V(N.getX(i), N.getY(i), N.getZ(i)).multiplyScalar(1 - CN)).normalize(); N.setXYZ(i, v.x, v.y, v.z); } N.needsUpdate = true; } } } });   /* cards shade like the skull under them (normals point out from the head centre): no light/dark strips */   /* hair + lash cards: soft blended edge, no card-on-card shadows (dark bands on the back of his head) */   /* Rocketbox lash/eye-wet card: no white band */
for (const p of [boy, girl]) p.root.traverse((o) => { if (o.isMesh) for (const mt of [].concat(o.material)) if (/head|body/.test(mt.name) && !Q.has("glossmap")) { mt.roughnessMap = null; mt.metalnessMap = null; mt.roughness = /head/.test(mt.name) ? 0.62 : 0.8; mt.metalness = 0; mt.needsUpdate = true; } });   /* the converted spec->roughness map made brows/lids glossy: a close light glinted white */
if (Q.has("dbgmat")) boy.root.traverse((o) => { if (o.isMesh) console.warn("MAT", o.name, [].concat(o.material).map((m) => m.name + ":" + m.transparent + ":" + (m.map ? m.map.format : "-")).join(","), o.visible); });
const phone = makePhone(); room.scene.add(phone.group);
const scrLight = new THREE.SpotLight(0xcfe0ff, 0, 1.6, +(Q.get("sa") ?? 0.7), 1, 1.0); room.scene.add(scrLight, scrLight.target);   /* the screen glow as a soft cone toward his face: hands round the phone sit outside it (a point light 2 cm from the skin blew them out) */
room.scene.traverse((o) => { if (o.isDirectionalLight && o.color.b > o.color.r) o.castShadow = false; });   /* moonlight = soft wash: its window-edge shadow drew a hard line across his sweater */
room.key.shadow.mapSize.set(4096, 4096); room.key.shadow.bias = -0.0015; room.key.shadow.normalBias = 0.03;   /* the hard line across his sweater was the lamp shadow's self-shadow terminator on the skinned body */
const faceFill = new THREE.DirectionalLight(0xdfe6ff, 0); faceFill.position.set(0.6, 2.2, 1.6); faceFill.target.position.set(0, 1.2, -0.6); room.scene.add(faceFill, faceFill.target);   /* gentle front fill: the lamp alone lit him from under the chin */
const clipOf = (p, re) => Object.keys(p.acts).find((n) => re.test(n));

const SAD = (k) => ({ AK_03_BrowInnerUp: 0.75 * k, AK_30_MouthFrownLeft: 0.55 * k, AK_31_MouthFrownRight: 0.55 * k, AK_42_MouthShrugLower: 0.35 * k, AK_19_EyeSquintLeft: 0.12 * k, AK_20_EyeSquintRight: 0.12 * k, AK_36_MouthPressLeft: 0.2 * k, AK_37_MouthPressRight: 0.2 * k });
const addM = (a, b) => { const o = { ...a }; for (const k in b) o[k] = Math.max(o[k] || 0, b[k]); return o; };

// ---- worlds by time (white flash at the room -> campus cut; the dream = golden campus + library)
const NODREAM = Q.has("nodream");   /* thumbnail: dream scenes in plain daylight, no golden haze/bloom/veil */
const WORLD = (t) => t < 30.0 ? "room" : t < T.study ? "campus" : t < T.spend ? "lib" : t < T.now ? "campus" : "room";
const SC = { room, campus, lib };
const BOY_ROOM = V(0, 0, -0.5);

// ---- the phone is the MASTER: one pure path (desk -> pinch-lift -> two-hand hold -> put down); the hands are solved onto grip points on it.
const PD = phone.size.d, PW = phone.size.w, DESKQ = new THREE.Quaternion().setFromEuler(room.PHONE0.rot), Qb = (X, Y, Z) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z));
function holdFrame(t) {   // where he holds it (P) and how it faces (Z = screen normal toward his eyes); lowered to his lap when it hurts
  const lap = sm(T.half, T.destroyed + 0.6, t) * (t < 30 ? 1 : 0);
  const P = V(0.0, mixN(1.0, 0.9, lap), BOY_ROOM.z - mixN(0.32, 0.26, lap)), Z = V(0, mixN(0.81, 0.98, lap), mixN(0.59, 0.2, lap)).normalize(), Y = V(0, 0.59, -0.81); Y.addScaledVector(Z, -Y.dot(Z)).normalize();
  return { P, Z, Y, X: Y.clone().cross(Z) };
}
// typing: every letter is a thumb tap at a real key (left half of the keyboard = left thumb), about 10 taps a second
const ME = "Yes, of course!", EX = "Sorry, I already have a group. Please don't say that again";
function taps(text, t0, t1, sendAt) { const ev = []; [...text].forEach((ch, i) => { const k = phone.key(ch); if (k) ev.push({ i, ...k }); }); const dt = (t1 - t0) / Math.max(1, ev.length - 1);
  ev.forEach((e, j) => { e.t = t0 + j * dt + 0.012 * Math.sin(j * 2.7); e.th = e.xy[0] < -0.002 ? "L" : e.xy[0] > 0.002 ? "R" : (j % 2 ? "L" : "R"); });
  const sk = phone.key("send"); ev.push({ i: text.length - 1, ...sk, t: sendAt, th: "R", send: 1 }); return ev; }
const SESS = [{ text: ME, a: 9.55, b: 11.3, ev: taps(ME, 9.72, 10.95, 11.12) }, { text: EX, a: 48.25, b: 53.95, ev: taps(EX, 48.4, 53.55, 53.78) }];
const sessAt = (t) => SESS.find((S0) => t >= S0.a && t <= S0.b);
const pressK = (t, e) => cl(1 - Math.abs(t - e.t) / 0.045);   // 0 hover .. 1 touching, ~90 ms per tap
const REST = { R: [0.024, -0.052], L: [-0.024, -0.052] };
function thumbLocal(t, th) {   // phone-local [x, y, z] of one thumb pad
  const S0 = sessAt(t), rz = PD / 2 + 0.012; if (!S0) return [...REST[th], rz];
  const ev = S0.ev.filter((e) => e.th === th); if (!ev.length) return [...REST[th], rz];
  let i = -1; while (i + 1 < ev.length && ev[i + 1].t <= t) i++;
  const prev = i >= 0 ? ev[i] : { xy: REST[th], t: S0.a }, next = ev[i + 1] || { xy: REST[th], t: S0.b }, k = sm(prev.t + 0.035, next.t - 0.03, t);
  const x = mixN(prev.xy[0], next.xy[0], k), y = mixN(prev.xy[1], next.xy[1], k), hov = 0.0075 + 0.004 * Math.sin(Math.PI * k), p = Math.max(i >= 0 ? pressK(t, prev) : 0, next.t !== undefined && ev[i + 1] ? pressK(t, next) : 0);
  return [x, y, PD / 2 + 0.0045 + hov * (1 - p)];
}
function typedNow(t) { for (const S0 of SESS) { if (t < S0.a || t > S0.b + 0.4) continue; const done = S0.ev.filter((e) => !e.send && e.t <= t); const press = S0.ev.find((e) => pressK(t, e) > 0.3);
  return { draft: done.length ? S0.text.slice(0, done[done.length - 1].i + 1) : "", press: press && !press.send ? press.press : null, sent: sm(S0.ev[S0.ev.length - 1].t, S0.ev[S0.ev.length - 1].t + 0.25, t) }; } return null; }
function phonePose(t) {   // { p, q } of the phone in the room
  const rest = { p: room.PHONE0.pos.clone(), q: DESKQ.clone() };
  const buzz = (a, b) => bump(a, a + 0.05, b, b + 0.1, t) * (Math.sin(t * 40) > 0 ? 1 : 0), bz = buzz(0.25, 1.45);   /* vibrating ON the desk: in-plane jitter + a little yaw, never lifts */
  if (t < 2.25) { if (bz > 0) { rest.p.x += 0.0011 * Math.sin(t * 260); rest.p.z += 0.0007 * Math.cos(t * 210); rest.q.premultiply(new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), 0.01 * Math.sin(t * 300))); } return rest; }
  if (t < 2.81) { const e = sm(2.25, 2.8, t); rest.p.add(V(0.01 * e, 0.17 * e * e, 0.05 * e)); rest.q.premultiply(new THREE.Quaternion().setFromAxisAngle(V(1, 0, 0), 0.5 * e)); return rest; }   /* pinched and lifted straight up, out of the macro frame */
  if (t > 30 && t < T.now - 0.5) return rest;
  const H = holdFrame(t), hold = { p: H.P.clone(), q: Qb(H.X, H.Y, H.Z) };
  const tp = typedNow(t), dip = tp && tp.press !== null ? 0.0007 : 0; hold.p.addScaledVector(H.Z, -dip);   /* the phone gives a hair under each tap */
  if (bump(T.replied - 0.15, T.replied - 0.1, T.replied + 0.6, T.replied + 0.7, t) > 0) hold.q.multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), 0.008 * Math.sin(t * 300)));
  if (t > 50) { const k = sm(54.0, 54.9, t); if (k > 0) { hold.p.lerp(rest.p, k).add(V(0, 0.035 * Math.sin(Math.PI * k), 0)); hold.q.slerp(rest.q, k); } }
  return hold;
}
const UP_TABLE = "up:m_sit_table_idle_neutral_01", LO_TABLE = "lo:m_sit_table_idle_neutral_01";
const L2W = (pp, v) => V(...v).applyQuaternion(pp.q).add(pp.p), D2W = (pp, v) => V(...v).applyQuaternion(pp.q).normalize();
function poseBoyRoom(t) {
  boy.root.position.copy(BOY_ROOM); boy.root.rotation.y = Math.PI;
  const pp = phonePose(t); phone.group.position.copy(pp.p); phone.group.quaternion.copy(pp.q);
  const tw = Math.max(...SESS.map((S0) => bump(S0.a - 0.3, S0.a, S0.b, S0.b + 0.35, t))) * +(Q.get("tw") ?? 1);   // typing grip weight
  const pinch = t < 2.81 ? sm(1.45, 2.2, t) : 0, release = t > 50 ? sm(54.75, 55.2, t) : 0, hold = t >= 2.81 && t < 30 ? 1 : t >= T.now - 0.5 ? 1 - release : 0;
  const happy = sm(5.6, 7.5, t) * (1 - sm(T.twoWords + 0.35, T.twoWords + 1.3, t)), big = sm(T.agreed + 0.6, 12.0, t) * (1 - sm(T.but, T.replied, t)) * (t < 30 ? 1 : 0);
  const hurt = t < 30 ? sm(T.twoWords + 0.3, T.hurt + 0.4, t) : t > T.now ? 0.85 : 0, shock = bump(T.twoWords + 0.05, T.twoWords + 0.3, T.twoWords + 0.9, T.twoWords + 1.6, t);
  const lean = bump(T.happiest - 0.4, T.happiest + 0.6, T.but - 1.0, T.but - 0.05, t), down = t < 30 ? sm(T.half, T.destroyed, t) : 0;
  const lapse = sm(55.0, 55.7, t), LC = T.last - 0.3, lapT = t < LC ? (t - 54) * 3.5 : (LC - 54) * 3.5 + (t - LC) * 0.7;   // time-lapse: waiting at the desk, the clip runs fast (eased in after he puts the phone down; real time again in the last shot)
  let lookAt = pp.p.clone().add(D2W(pp, [0, 0.02, 0]).multiplyScalar(0.02));
  if (lean > 0) lookAt = lookAt.lerp(V(0, 2.6, -0.2), lean * 0.7);
  if (down > 0) lookAt.lerp(V(0, 0.55, -0.75), down * 0.6);
  if (lapse > 0) lookAt.lerp(room.PHONE0.pos.clone().add(V(0, 0.05, 0)), lapse);
  const m = { mix: { [LO_TABLE]: [1, t], [UP_TABLE]: [1 - lapse, t], "up:m_sit_table_idle_waiting_01": [lapse, lapT] }, lookAt: arr(lookAt), lookW: 0.95,
    smile: Math.max(0.35 * happy, 0.85 * big, 0.6 * lean) * (1 - hurt), wide: 0.35 * shock, morph: SAD(hurt), lean: -0.22 * lean + 0.12 * down };
  // grips in the phone's own frame: palm point, palm normal (toward the phone), finger direction
  const Xp = D2W(pp, [1, 0, 0]), Yp = D2W(pp, [0, 1, 0]), Zp = D2W(pp, [0, 0, 1]);
  const goals = [], CURL = +(Q.get("curl") ?? 0.3);
  if (pinch > 0.001) goals.push({ side: "R", w: pinch, P: L2W(pp, [0.006, -0.03, PD / 2 + 0.024]), N: Zp.clone().negate(), F: Xp.clone().multiplyScalar(-0.9).addScaledVector(Yp, 0.35).normalize(), pole: L2W(pp, [0.5, 0.1, 0.6]) });   /* palm over the glass, fingers reach across to the far long edge */
  if (hold > 0.001) for (const [side, o] of [["R", 1], ["L", -1]]) {   /* o = outward x sign */
    /* one cradle for reading and typing: palm behind the lower outer corner, fingers run up and across the back, the side edge sits in the thumb web so the thumb comes round the edge onto the glass */
    const G = { P: [o * +(Q.get("gx") ?? 0.046), +(Q.get("gy") ?? -0.055), -PD / 2 - +(Q.get("gz") ?? 0.004)], N: [-o * +(Q.get("gn") ?? 0.45), 0, 1], F: [-o * +(Q.get("gf") ?? 0.5), 0.7, +(Q.get("gb") ?? 0)] };
    goals.push({ side, w: hold, P: L2W(pp, G.P), N: D2W(pp, G.N), F: D2W(pp, G.F), pole: L2W(pp, [o * 0.45, -0.5, -0.3]) }); }
  for (const g of goals) { const out = g.side === "R" ? 1 : -1; g.wr = g.P.clone().addScaledVector(g.F, -0.065).addScaledVector(g.N, -0.02).addScaledVector(Xp, 0.0 * out); }
  const apply = () => { for (const g of goals) { const pal = { F: arr(g.F), N: arr(g.N), w: 1 };
      if (g.side === "R") Object.assign(m, { grab: g.w, grabAt: arr(g.wr), grabPole: arr(g.pole), palm: pal, curlR: g.w * (pinch > 0.001 ? 0.95 : CURL) }); else Object.assign(m, { grabL: g.w, grabLAt: arr(g.wr), grabLPole: arr(g.pole), palmL: pal, curlL: g.w * CURL }); }
    if (pinch > 0.001) m.thumbR = { at: arr(L2W(pp, [PW / 2 + 0.004, -0.035, 0.0])), w: pinch };   /* thumb on the near long edge */
    if (hold > 0.001) for (const [k, sd, o] of [["thumbR", "R", 1], ["thumbL", "L", -1]]) { const tl = thumbLocal(t, sd); m[k] = { at: arr(L2W(pp, tl)), w: hold, via: Q.has("novia") ? null : arr(L2W(pp, [o * (PW / 2 + +(Q.get("vx") ?? 0.014)), tl[1] + +(Q.get("vy") ?? -0.012), PD / 2 + +(Q.get("vz") ?? 0.014)])) }; } };   /* knuckle swings out beside the long edge and above the glass: the thumb comes round the edge, never through the body */
  apply(); boy.pose(t, m);
  for (let it = 0; it < 2 && goals.length; it++) { for (const g of goals) { const pal = g.side === "R" ? boy.palmR() : boy.palmL(); g.wr.add(g.P.clone().sub(pal.p)); } apply(); boy.pose(t, m); }   /* walk the wrists until the palms sit on the phone */
}

// ---- phone screen content by time (her reply and his excuse are painted blurred: never readable)
const HER = "Hey! Will you do the class project with me?";
function screen(t) {
  const clock = t > T.now ? "1:07" : "11:42", tp = typedNow(t);
  if (t < 3.6) return { on: sm(0.22, 0.32, t), mode: "lock", clock, notif: { title: "Her", heart: 1, text: HER, k: sm(0.25, 0.55, t) } };
  if (t < 30) {
    const sent = t >= 11.12 ? sm(11.12, 11.37, t) : 0, rep = sm(T.replied, T.replied + 0.35, t);
    const msgs = [{ me: false, text: HER, k: 1 }]; if (sent > 0) msgs.push({ me: true, text: ME, k: sent }); if (rep > 0) msgs.push({ me: false, text: "xxxxx xxxxxx", k: rep, blur: 10 });
    return { on: 1 - 0.4 * sm(T.half, T.destroyed, t), mode: "chat", clock, head: { name: "Her", sub: "online" }, msgs, draft: sent > 0 ? "" : tp?.draft || "", press: tp?.press ?? null, keys: t > 9.45 && t < 11.3, seen: sent > 0 && rep === 0 ? "Read" : null };
  }
  const sent = t >= 53.78 ? sm(53.78, 54.03, t) : 0;
  const msgs = [{ me: false, text: HER, k: 1 }, { me: true, text: ME, k: 1 }, { me: false, text: "xxxxx xxxxxx", k: 1, blur: 10 }]; if (sent > 0) msgs.push({ me: true, text: EX, k: sent, blur: 8 });
  if (t < 55) return { on: 1, mode: "chat", clock, head: { name: "Her", sub: "last seen recently" }, msgs, draft: sent > 0 ? "" : tp?.draft || "", draftBlur: 5, press: tp?.press ?? null, keys: t > 48.15 && t < 53.9, seen: sent > 0 ? "Delivered" : null };
  const check = Math.max(bump(57.6, 57.8, 58.6, 58.9, t), bump(60.6, 60.8, 61.6, 61.9, t));   // he taps it awake: nothing new
  return { on: 0.9 * check, mode: "lock", clock: t < 58.9 ? "7:15" : "9:58", date: t < 58.9 ? "Tuesday, 1 December" : "Monday, 7 December" };
}

// ---- campus + library staging
const GIRL_WALK = "f_walk_stroll_01", BOY_WALK = "m_walk_slow_01", BENCH = campus.BENCH;
function walker(p, clip, t, t0, from, yaw, rate = 1) { const d = (p.speed[clip] || 1.1) * Math.max(0, t - t0) * rate; p.root.rotation.y = yaw; p.root.position.set(from.x + Math.sin(yaw) * d, 0, from.z + Math.cos(yaw) * d); return { [clip]: [1, (t - t0) * rate] }; }
function poseCampus(t) {
  const dream = t >= T.alwaysWanted && t < T.never;
  for (const f of friends) f.root.visible = !dream;
  if (t < T.alwaysWanted) {   // he watches her walk past with her friend: she is on HIS side of the path, the friend on the far side, chatting
    const sp = girl.speed[GIRL_WALK] || 1.1, d = sp * (t - 30.0), yaw = -Math.PI / 2;
    girl.root.rotation.y = yaw; girl.root.position.set(6.2 - d, 0, WALK_Z + 0.95);
    friend.root.rotation.y = yaw; friend.root.position.set(6.3 - d, 0, WALK_Z + 0.3);
    const chat = 0.5 + 0.5 * Math.sin((t - 30) * 1.9), GH = girl.headPt(0, 0, 0), FH = friend.headPt(0, 0, 0), ahead = (p) => p.root.position.clone().add(V(-3, 1.5, 0));
    const glance = bump(30.65, 31.0, 31.8, 32.2, t), BH = V(-1.0, 1.63, 2.6);   /* 0:31 she turns and looks at him (his head, fixed point: pure in t) */
    girl.pose(t, { mix: { [GIRL_WALK]: [1, t - 30] }, lookAt: arr(ahead(girl).lerp(FH, 0.25 + 0.6 * chat).lerp(BH, glance)), lookW: 0.85 + 0.15 * glance, headTurn: 0.35 * glance, twist: -0.25 * glance, smile: 0.45 + 0.3 * chat * (1 - glance) + 0.15 * glance });
    friend.pose(t, { mix: { ["g:" + GIRL_WALK]: [1, t - 30 + 0.42] }, lookAt: arr(ahead(friend).lerp(GH, 0.4 + 0.5 * (1 - chat))), lookW: 0.85, smile: 0.4, jaw: talk(t, 1 - chat) * 0.5 });
    const B = V(-1.0, 0, 2.6), g = girl.root.position; boy.root.position.copy(B); boy.root.rotation.y = Math.atan2(g.x - B.x, g.z - B.z);
    boy.pose(t, { lookAt: arr(girl.headPt(0, 0, 0)), lookW: 1, smile: 0.35 * sm(31.5, 32.6, t), morph: { AK_03_BrowInnerUp: 0.25 } });
  } else if (t < T.study) {   // dream: walking together, slow
    const r = 0.72, gap = +(Q.get("gap") ?? 0.38), mG = { lookAt: arr(boy.headPt(0, 0, 0)), lookW: 0.8, smile: 0.75 }, mB = { lookAt: arr(girl.headPt(0, 0, 0)), lookW: 0.85, smile: 0.8 };
    const wG = walker(girl, GIRL_WALK, t, T.alwaysWanted, V(3.2, 0, WALK_Z - gap), -Math.PI / 2, r), wB = walker(boy, BOY_WALK, t, T.alwaysWanted, V(3.2, 0, WALK_Z + gap), -Math.PI / 2, r * ((girl.speed[GIRL_WALK] || 1) / (boy.speed[BOY_WALK] || 1)));
    if (Q.has("hold")) {   /* thumbnail only: her left hand in his right, palms together between them */
      const H = V(girl.root.position.x - +(Q.get("hx") ?? 0.06), +(Q.get("hy") ?? 0.86), WALK_Z), dz = +(Q.get("dz") ?? 0.016);   /* hands cross at an angle and the fingers wrap the other's hand */
      const G = { P: H.clone().add(V(0, 0, -dz)), N: V(0, 0, 1), F: V(+(Q.get("fg") ?? 0.2), -1, 0).normalize() }, B = { P: H.clone().add(V(0, 0, dz)), N: V(0, 0, -1), F: V(+(Q.get("fb") ?? 1.5), -1, 0).normalize() }, wr = (g) => g.P.clone().addScaledVector(g.F, -0.065).addScaledVector(g.N, -0.02);
      const set = () => { Object.assign(mG, { grabL: 1, grabLAt: arr(G.wr), grabLPole: arr(girl.root.position.clone().add(V(0.4, 0.6, -0.6))), palmL: { F: arr(G.F), N: arr(G.N), w: 1 }, curlL: +(Q.get("cu") ?? 1) });
        Object.assign(mB, { grab: 1, grabAt: arr(B.wr), grabPole: arr(boy.root.position.clone().add(V(0.4, 0.6, 0.6))), palm: { F: arr(B.F), N: arr(B.N), w: 1 }, curlR: +(Q.get("cu") ?? 1) }); };
      G.wr = wr(G); B.wr = wr(B);
      for (let it = 0; it < 3; it++) { set(); girl.pose(t, { mix: wG, ...mG }); boy.pose(t, { mix: wB, ...mB }); G.wr.add(G.P.clone().sub(girl.palmL().p)); B.wr.add(B.P.clone().sub(boy.palmR().p)); }
      set(); }
    girl.pose(t, { mix: wG, ...mG }); boy.pose(t, { mix: wB, ...mB });
  } else if (t < T.never) {   // dream: sunset bench, side by side
    const base = V(BENCH.x, 0, BENCH.z + 0.18);
    boy.root.position.copy(base).add(V(0.32, 0, 0)); boy.root.rotation.y = 0; girl.root.position.copy(base).add(V(-0.3, 0, 0)); girl.root.rotation.y = 0;
    boy.pose(t, { mix: { "lo:m_sit_chair_idle_relaxed_01": [1, t], "up:m_sit_chair_idle_relaxed_01": [1, t] }, lookAt: arr(girl.headPt(0, 0, 0)), lookW: 0.7, smile: 0.85 });
    girl.pose(t, { mix: { "lo:f_sit_chair_idle_relaxed_01": [1, t], "up:f_gestic_laugh_low": [0.45, t - T.spend + 1], "up:f_sit_chair_idle_relaxed_01": [0.55, t] }, lookAt: arr(boy.headPt(0, 0, 0)), lookW: 0.9, smile: 0.9 });   /* the full laugh clip threw her head far back */
  } else {   // real: she sits on that bench with her friends; he walks toward her, stops, turns away
    const base = V(BENCH.x, 0, BENCH.z + 0.18); girl.root.position.copy(base).add(V(-0.3, 0, 0)); girl.root.rotation.y = 0;
    girl.pose(t, { mix: { "lo:f_sit_chair_idle_relaxed_01": [1, t], "up:f_gestic_talk_relaxed_01": [1, t] }, lookAt: arr(V(BENCH.x + 0.9, 1.55, BENCH.z + 1.3)), lookW: 0.8, smile: 0.55 });
    friends.forEach((f, i) => { f.root.position.set(BENCH.x + 0.85, 0, BENCH.z + 1.15); f.root.rotation.y = Math.PI + 0.35; f.pose(t, { mix: { "g:f_gestic_talk_relaxed_01": [1, t + i] }, lookAt: arr(girl.headPt(0, 0, 0)), lookW: 0.7, smile: 0.4 }); });
    const start = V(BENCH.x + 1.6, 0, WALK_Z + 3.6), yaw0 = Math.atan2(BENCH.x - start.x, BENCH.z - start.z), sp = boy.speed[BOY_WALK] || 1;
    const go = sm(38.9, 39.5, t) * (1 - sm(40.3, 41.0, t)), d = sp * 0.9 * (ism(38.9, 39.5, t) - ism(40.3, 41.0, t)), turn = sm(41.2, 42.8, t), back = sm(42.2, 42.9, t), d2 = sp * 0.8 * ism(42.2, 42.9, t), yaw1 = yaw0 + 2.6;
    boy.root.position.copy(start).add(V(Math.sin(yaw0) * d + Math.sin(yaw1) * d2, 0, Math.cos(yaw0) * d + Math.cos(yaw1) * d2)); boy.root.rotation.y = yaw0 + turn * 2.6;
    boy.pose(t, { mix: { [BOY_WALK]: [Math.max(go, back), (t - 39) * 0.9] }, lookAt: arr(girl.headPt(0, 0, 0)), lookW: 0.9 * (1 - sm(0.2, 0.6, turn)),   /* his eyes linger on her, then let go as he turns away */ morph: addM(SAD(0.55 * sm(40.9, 42, t)), { AK_03_BrowInnerUp: 0.35 }), smile: 0.1 * (1 - turn) });
  }
}
function poseLib(t) {
  const z = lib.TABLE.z - 1.07, laugh = t >= T.talk, book = V(lib.TABLE.x - 0.1, lib.TABLE.y, lib.TABLE.z - 0.45);
  boy.root.position.set(lib.TABLE.x + 0.36, 0, z); boy.root.rotation.y = 0; girl.root.position.set(lib.TABLE.x - 0.36, 0, z); girl.root.rotation.y = 0;
  const bx = lib.TABLE.x + 0.36, hy = lib.TABLE.y + +(Q.get("lhy") ?? 0.035), hz = lib.TABLE.z - +(Q.get("lhz") ?? 0.66), rest = laugh ? {} : { grab: 1, grabAt: [bx - 0.17, hy, hz - 0.06], palm: { F: [0.25, 0, 1], N: [0, +(Q.get("pn") ?? 1), 0], w: 1 }, curlR: 0.25, grabL: 1, grabLAt: [bx + 0.15, hy, hz - 0.04], palmL: { F: [-0.3, 0, 1], N: [0, +(Q.get("pn") ?? 1), 0], w: 1 }, curlL: 0.3 };   /* palms down on the table edge (they hovered above it) */
  boy.pose(t, { mix: { [LO_TABLE]: [1, t], [laugh ? "up:m_gestic_laugh_low" : UP_TABLE]: [1, t] }, lookAt: arr(laugh ? girl.headPt(0, 0, 0) : book), lookW: 0.85, smile: laugh ? 0.9 : 0.5, ...rest });
  girl.pose(t, { mix: { "lo:f_sit_table_idle_relaxed_01": [1, t], [laugh ? "up:f_gestic_laugh_low" : "up:f_sit_table_idle_relaxed_01"]: [1, t - T.talk + 0.5] }, lookAt: arr(laugh ? boy.headPt(0, 0, 0) : book), lookW: 0.85, smile: laugh ? 1 : 0.55 });
  [[girl, lib.chairs[3]], [boy, lib.chairs[4]]].forEach(([p, c]) => { const h = pelvis(p); c.position.x = h.x; c.position.z = h.z + +(Q.get("chz") ?? 0); });   /* seat under the pelvis, back behind her back (the fixed chair cut through her chest) */
}
const pelvis = (p) => { p.root.userData.pelvis ??= (() => { let b; p.root.traverse((o) => { if (!b && o.isBone && /Pelvis/.test(o.name)) b = o; }); return b; })(); return p.root.userData.pelvis.getWorldPosition(V(0, 0, 0)); };

// ---- cameras: orbit(centre, radius, height, angle a0 -> a1, fov); angle from +Z toward +X; eased but never stopped
const orbit = (c, r, h, a0, a1, fov, t0, t1, t) => { const u = sm(t0, t1, t) * 0.7 + cl((t - t0) / (t1 - t0)) * 0.3, a = mixN(a0, a1, u); return { pos: c.clone().add(V(Math.sin(a) * r, h, Math.cos(a) * r)), look: c.clone(), fov }; };
const face = (p, up = 0.05, fw = 0.07) => p.headPt(0, up, fw);
// fo = face orbit: aims a little BELOW the eyes so the face sits in the upper half (safe zone), camera at or just above eye level
const fo = (F, r, h, a0, a1, fov, t0, t1, t, drop = 0.07) => { const c = orbit(F, r, h, a0, a1, fov, t0, t1, t); c.look = F.clone().add(V(0, -drop, 0)); return c; };
function shot(t) {
  const F = face(boy), PH = phone.group.position.clone(), yb = boy.root.rotation.y;
  if (t < T.notif) { const R0 = room.PHONE0.pos.clone(), c = orbit(R0.clone().add(V(0, 0.01, 0)), 0.26, 0.15, 2.5, 1.55, 34, 0, T.notif, t), k = 0.55 * sm(2.15, 2.8, t); c.look = c.look.clone().lerp(PH, k); return { ...c, focus: R0.clone().lerp(PH, k), amt: 20 }; }   /* tilts up a little with the lift: his hand carries it */
  if (t < 5.4) { const k = sm(2.8, 5.4, t); return { pos: F.clone().add(V(0.13 + 0.03 * k, 0.1, 0.07)), look: PH.clone().add(V(0, 0.03, 0)), fov: 40 - 4 * k, focus: PH, amt: 14 }; }   /* beside his temple, looking down at the phone: his head stays out of the lens (it was a third of the frame as a blur blob) */
  if (t < T.agreed - 0.4) return { ...fo(F, 0.85, 0.04, Math.PI + 0.75, Math.PI + 0.25, 30, 5.4, T.agreed, t), focus: F, amt: 16 };
  if (t < 12.0) { const k = sm(T.agreed - 0.4, 12, t), FC = PH.clone().add(V(0, 0.022, 0).applyQuaternion(phone.group.quaternion)); return { pos: F.clone().add(V(-0.15 - 0.03 * k, 0.11, 0.04)), look: PH.clone().add(V(0, 0.02, 0)), fov: 42 - 4 * k, focus: FC, amt: 16 }; }   /* wider + focus on the text field: the low-poly thumb tips soften */
  if (t < T.happiest) return { ...fo(F, 0.8, mixN(0.0, 0.12, sm(12, T.happiest, t)), Math.PI - 0.55, Math.PI + 0.3, 30, 12, T.happiest, t), focus: F, amt: 16 };
  if (t < T.but) return { ...fo(boy.spine2().add(V(0, 0.25, 0)), 1.35, 0.3, Math.PI + 1.15, Math.PI + 0.74, 36, T.happiest, T.but, t, 0.15), focus: F, amt: 10 };
  if (t < T.twoWords - 0.25) return { ...fo(F, 0.8, 0.03, Math.PI - 0.35, Math.PI - 0.08, 30, T.but, T.twoWords, t), focus: F, amt: 16 };
  if (t < T.half) { const c = fo(F, mixN(0.85, 0.55, sm(T.twoWords, T.half, t)), -0.06, Math.PI + 0.14, Math.PI - 0.04, 32, T.twoWords - 0.25, T.half, t);   // phone low in the foreground; focus racks phone -> his face
    return { ...c, focus: PH.clone().lerp(F, sm(T.twoWords - 0.1, T.twoWords + 0.6, t)), amt: 18 }; }
  if (t < 30.0) return { ...fo(F, 1.0 + 0.3 * sm(29.4, 30, t), 0.42, Math.PI - 0.95, Math.PI - 0.3, 34, T.half, 30, t, 0.12), focus: F, amt: 12 };
  if (t < T.alwaysWanted) { const G = face(girl);
    if (t < 31.9) { const d = G.clone().sub(F).setY(0).normalize(), sd = V(-d.z, 0, d.x), k = sm(30, 31.9, t); return { pos: F.clone().addScaledVector(d, -0.55 - 0.1 * k).addScaledVector(sd, 0.2 - 0.06 * k).add(V(0, 0.06, 0)), look: G.clone().add(V(0, -0.15, 0)), fov: 30, focus: F.clone().lerp(G, 0.25 + 0.75 * sm(30.2, 31.2, t)), amt: 16 }; }
    return { ...fo(F, 0.85, 0.04, yb + 0.85, yb + 0.35, 28, 31.9, T.alwaysWanted, t), focus: F, amt: 16 }; }
  if (t < T.study) { const M = face(boy).lerp(face(girl), 0.5); return { ...fo(M, 2.5, 0.1, -Math.PI / 2 - 0.8, -Math.PI / 2 - 0.4, 40, T.alwaysWanted, T.study, t, 0.25), focus: M, amt: 8 }; }
  if (t < T.talk) { const M = face(boy).lerp(face(girl), 0.5); return { ...fo(M, 1.9, 0.3, 0.85, 0.55, 40, T.study, T.talk, t, 0.22), focus: M, amt: 10 }; }
  if (t < T.spend) { const G = face(girl); return { ...fo(G, 0.9, 0.28, -0.25, 0.2, 30, T.talk, T.spend, t, 0.12), focus: G, amt: 16 }; }
  if (t < T.never) { const M = face(boy).lerp(face(girl), 0.5); return { ...fo(M, 2.2, 0.15, -0.85, -0.5, 40, T.spend, T.never, t, 0.2), focus: M, amt: 8 }; }
  if (t < T.now) { if (t < 41.3) { const c = orbit(F, 1.0, 0.12, yb + Math.PI + 0.35, yb + Math.PI + 0.1, 30, T.never, 41.3, t); c.look = F.clone().lerp(face(girl), 0.3); return { ...c, focus: F, amt: 12 }; }
    { const yc = yb - 0.45 * 2.6 * sm(41.2, 42.8, t); return { ...fo(F, 0.85, 0.04, yc + 0.5, yc - 0.1, 30, 41.3, T.now, t), focus: F, amt: 16 }; } }   /* the camera follows a little over half of his turn: he turns away from us, no whip */
  if (t < T.excuse) return { ...fo(F, 0.8, 0.02, Math.PI - 0.25, Math.PI - 0.7, 30, T.now, T.excuse, t), focus: F, amt: 16 };
  if (t < T.hasnt) return { ...fo(F, 0.85, -0.04, Math.PI + 0.15, Math.PI + 0.45, 30, T.excuse, T.hasnt, t), focus: F, amt: 20 };
  if (t < T.last - 0.3) return { ...orbit(V(0.05, 1.0, -1.0), 1.7, 0.5, 0.75, 0.35, 40, T.hasnt, T.last, t), focus: F, amt: 8 };
  const k = sm(T.last - 0.3, DUR - 1.5, t); return { pos: V(mixN(0.2, 0.0, k), mixN(1.42, 1.62, k), mixN(-1.35, -4.6, k)), look: F.clone().add(V(0, -0.08, 0)).lerp(V(0, 1.2, -0.4), k * 0.3), fov: mixN(32, 26, k), focus: F, amt: mixN(14, 4, k) };
}

// ---- place + grade
const lens = { focus: 1, amt: 0, max: 26 }, FN = +(Q.get("fn") ?? 9), DPR2 = (S.renderer.domElement.height / S.H) ** 2;   /* taps scale with pixel count: 72 taps over a 52 px radius at 4K left streaks */
let cur = null;
function place(t) {
  const w = WORLD(t);
  if (w !== cur) { cur = w; SC[w].scene.add(boy.root); if (w !== "room") SC[w].scene.add(girl.root); }
  for (const mt of CARDS) mt.color.copy(mt.userData.cc).multiplyScalar(w === "room" ? +(Q.get("cc") ?? 0.45) : +(Q.get("ccd") ?? 0.38));   /* hair cards match the scalp under the lamp and in daylight */
  girl.root.visible = w !== "room";
  if (w === "room") { poseBoyRoom(t); const sc = screen(t); phone.draw(sc); { const zq = V(0, 0, 1).applyQuaternion(phone.group.quaternion); scrLight.position.copy(phone.group.position).addScaledVector(zq, 0.03); scrLight.target.position.copy(scrLight.position).add(zq); scrLight.intensity = +(Q.get("scr") ?? 0.5) * sc.on; }
    const cool = t > T.twoWords && t < 30 ? sm(T.twoWords, T.hurt + 1, t) : t > T.now ? 0.7 : 0, day = t > 55 && t < T.last ? bump(55.2, 56.4, 57.6, 58.3, t) * 0.95 + bump(58.6, 59.2, 60.0, 60.6, t) * 0.55 : 0;
    room.key.color.setRGB(1, mixN(0.7, 0.8, cool), mixN(0.42, 0.62, cool)); faceFill.intensity = +(Q.get("ff") ?? 0.45) * (1 - day); room.set({ day, lamp: +(Q.get("lamp") ?? 0.8) * mixN(1, 0.6, cool) * (1 - 0.8 * day), fanT: t, rain: 0, t }); garden.set({ day, rain: t > 58 ? sm(58.6, 59.5, t) : 0, fog: t > 58 ? sm(60.0, 62.6, t) : 0, t }); }
  else if (w === "campus") { campus.set({ warm: t >= T.alwaysWanted && t < T.never && !NODREAM ? 1 : 0 }); poseCampus(t); }
  else { lib.set({ warm: 1 }); poseLib(t); }
  zeroM(boy);
  const s = shot(t);
  if (Q.get("camph")) { const c = Q.get("camph").split(",").map(Number), q = phone.group.quaternion, P0 = phone.group.position; s.pos = P0.clone().add(V(c[0], c[1], c[2]).applyQuaternion(q)); s.look = P0.clone(); s.fov = c[3] || 30; s.focus = P0; s.amt = +(Q.get("dof") ?? 0); }   /* debug: camera in the phone's frame */
  if (Q.has("dbglight") && !room.scene.userData.dbg) { room.scene.userData.dbg = 1; room.scene.add(new THREE.AmbientLight(0xffffff, 2.2)); scrLight.visible = false; }
  if (Q.has("amt")) s.amt = +Q.get("amt");   /* thumbnails: stronger depth of field */
  S.setCamera(s); lens.focus = S.camera.position.distanceTo(s.focus);
  { const th = Math.tan(s.fov * Math.PI / 360), fmm = 12 / th, fpx = 960 / th; lens.amt = Q.has("amt") || Q.has("camph") ? s.amt : Math.min(+(Q.get("amax") ?? 22), fmm * fpx / (1000 * FN * lens.focus)); }   /* thin lens, 24 mm frame: blur size from focal length, focus distance and ONE f-number, not a hand-set amount per shot */
  lens.taps = Math.min(600, Math.round(84 * DPR2));
}
S.start({ sceneAt: (t) => SC[WORLD(t)].scene, place, lensAt: () => lens,
  after(t, g) {
    const dream = t >= T.alwaysWanted && t < T.never && !NODREAM, rm = WORLD(t) === "room";
    g.uExp.value = dream ? 1.06 : rm ? 1.1 : 1.04; g.uVig.value = dream ? 0.3 : 0.26; g.uSplit.value = dream ? 0.15 : rm ? 0.55 : 0.35; g.uSat.value = dream ? 1.12 : rm ? 0.98 : 1.05;
    if (Q.has("sat")) g.uSat.value = +Q.get("sat");
    g.uGrain.value = 0.012; g.uSharpen.value = 0.35; g.uWarmPov.value = dream ? 0.9 : 0;
    g.uWhite.value = Math.max(bump(29.5, 30.0, 30.0, 30.7, t), dream ? 0.015 + 0.5 * bump(T.never - 0.5, T.never - 0.1, T.never - 0.05, T.never + 0.35, t) : 0, 0.8 * bump(T.alwaysWanted - 0.3, T.alwaysWanted, T.alwaysWanted, T.alwaysWanted + 0.4, t));
    S.fx.bloom.strength = dream ? 0.5 : rm ? +(Q.get("blm") ?? 0.2) : 0.22;
    g.uBlack.value = t > DUR - 1.2 ? sm(DUR - 1.2, DUR - 0.1, t) : 0;
  } });
// ---- audit hooks (videos/two-words/config/audit.cjs): pose only, no render
window.__cuts = [T.notif, 5.4, T.agreed - 0.4, 12, T.happiest, T.but, T.twoWords - 0.25, T.half, 30, 31.9, T.alwaysWanted, T.study, T.talk, T.spend, T.never, 41.3, T.now, T.excuse, T.hasnt, T.last - 0.3];
window.__probe = (t) => { place(t); const pR = boy.palmR(), pL = boy.palmL(), ph = phone.group, loc = (p) => arr(ph.worldToLocal(p.clone()));
  return { world: WORLD(t), pts: { wristR: arr(boy.wrist()), wristL: arr(boy.wristL()), tipR: arr(boy.tip()), tipL: arr(boy.tipL()), thumbR: arr(boy.thumbPadR()), thumbL: arr(boy.thumbPadL()), head: arr(boy.head()), phone: arr(ph.position), cam: arr(S.camera.position), girlHead: arr(girl.head()) },
    palmR: loc(pR.p), palmL: loc(pL.p), thR: loc(boy.thumbPadR()), thL: loc(boy.thumbPadL()), wrist: boy.wristAngles ? boy.wristAngles() : null, focus: lens.focus, amt: lens.amt, fov: S.camera.fov }; };
