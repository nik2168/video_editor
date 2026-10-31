const tl = gsap.timeline({ paused: true });
const q = (s) => document.querySelector(s);
const qa = (s) => Array.from(document.querySelectorAll(s));
const C = T.cuts;

// ---------------------------------------------------------------- helpers
function rng(a) { return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
// decaying camera shake as keyframes on a .shake wrapper (seeded, so every render matches)
function shake(sel, t0, amp, dur, seed) {
  const r = rng(seed), n = Math.max(2, Math.round(dur / 0.034)), kf = [];
  for (let i = 1; i <= n; i++) { const k = (1 - i / n) ** 2; kf.push({ x: (r() * 2 - 1) * amp * k, y: (r() * 2 - 1) * amp * k, rotation: (r() * 2 - 1) * amp * 0.03 * k, duration: dur / n, ease: "none" }); }
  kf.push({ x: 0, y: 0, rotation: 0, duration: 0.02 });
  tl.to(sel, { keyframes: kf }, t0);
}
// sum of damped sines: [start, amplitude, hz, damping ratio]
function spring(t, imps) {
  let a = 0;
  for (const [t0, A, f, z] of imps) { const d = t - t0; if (d > 0) a += A * Math.exp(-z * 2 * Math.PI * f * d) * Math.sin(2 * Math.PI * f * d); }
  return a;
}
const smooth = (a, b, t) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
// a closed-form writer: fn(time) owns one element's transform for [t0, t1]
function driver(t0, t1, fn) { const o = { p: 0 }; fn(t0); tl.to(o, { p: 1, duration: t1 - t0, ease: "none", onUpdate() { fn(t0 + o.p * (t1 - t0)); } }, t0); }
function out(sel, t0, d = 0.22) { tl.to(sel, { opacity: 0, y: -40, filter: "blur(10px)", duration: d, ease: "power2.in" }, t0); }
function count(sel, from, to, t0, t1, ease, fmt) {
  const el = q(sel), o = { v: from };
  el.textContent = fmt(from);
  tl.to(o, { v: to, duration: t1 - t0, ease, onUpdate() { el.textContent = fmt(o.v); } }, t0);
}
const big = (v) => Math.round(v).toLocaleString("en-US");

// ---------------------------------------------------------------- type: words rise + un-blur, letters drop
qa(".w[data-t]").forEach((el) => {
  tl.fromTo(el, { opacity: 0, y: 54, rotationX: -78, filter: "blur(12px)", transformPerspective: 700 },
    { opacity: 1, y: 0, rotationX: 0, filter: "blur(0px)", duration: 0.34, ease: "power3.out" }, +el.dataset.t - 0.05);
});
qa(".lt").forEach((el) => {
  tl.fromTo(el, { opacity: 0, y: -130, rotationX: 88, scale: 1.3, filter: "blur(8px)", transformPerspective: 600 },
    { opacity: 1, y: 0, rotationX: 0, scale: 1, filter: "blur(0px)", duration: 0.27, ease: "back.out(2.3)" }, +el.dataset.t - 0.04);
});

// ---------------------------------------------------------------- s1: the myth, on a keynote stage
{
  const [a, b] = C.s1;
  tl.fromTo("#s1-w", { z: -950, rotationX: 5, rotationY: -7 }, { z: 0, rotationX: 0, rotationY: -1, duration: T.s1_dolly_end, ease: "power3.out" }, a);
  tl.to("#s1-w", { z: 130, rotationY: 2, duration: b - 0.14 - T.s1_dolly_end, ease: "power1.in" }, T.s1_dolly_end);
  tl.to("#s1-w", { z: 520, duration: 0.14, ease: "power3.in" }, b - 0.14);          // zoom-through into the cut
  tl.fromTo("#s1-st", { filter: "blur(28px)" }, { filter: "blur(0px)", duration: 0.55, ease: "power2.out" }, a);
  tl.fromTo("#s1-lamp", { rotation: -4 }, { rotation: 3, duration: b - a, ease: "sine.inOut" }, a);
  tl.fromTo("#s1-cone", { opacity: 0.4 }, { opacity: 1, duration: 0.06, repeat: 3, yoyo: true }, a + 0.04);
  gsap.set("#s1r-h", { scale: 1.42 });
  const hb = q("#s1r-hb");
  driver(a, b, (t) => {
    const r = spring(t, [[0.42, 7, 2.1, 0.16], [T.jensen, -4, 2.4, 0.2], [T.huang, 6, 2.4, 0.18]]);
    hb.style.transform = `rotate(${r}deg) translateY(${-Math.abs(r) * 0.8}px)`;
  });
}

// ---------------------------------------------------------------- s2: gold frame, money tunnel, the sign
{
  const [a, b] = C.s2;
  tl.fromTo("#s2-w", { z: -1000, rotationY: 9, rotationX: -6, x: 0 }, { z: 0, rotationY: 0, rotationX: 0, duration: 0.72, ease: "power4.out" }, a);
  tl.to("#s2-w", { z: 60, duration: T.pull - a - 0.72, ease: "none" }, a + 0.72);
  tl.to("#s2-w", { z: -440, rotationX: 2, duration: 0.9, ease: "power2.inOut" }, T.pull);       // pull back into the tunnel
  tl.to("#s2-w", { z: -330, rotation: -1.4, duration: T.s2_whip - T.pull - 0.9, ease: "power1.inOut" }, T.pull + 0.9);
  tl.to("#s2-w", { x: -950, duration: b - T.s2_whip, ease: "power3.in" }, T.s2_whip);            // whip out
  tl.fromTo("#shine", { opacity: 0, x: -560 }, { opacity: 1, x: 560, duration: 0.9, ease: "power2.inOut" }, a + 0.35);
  tl.to("#shine", { opacity: 0, duration: 0.2 }, a + 1.25);
  tl.fromTo("#ribbon", { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out" }, T.ribbon - 0.04);
  tl.fromTo("#eye", { scale: 0, rotation: -120 }, { scale: 1, rotation: 0, duration: 0.36, ease: "back.out(2.2)" }, T.ribbon + 0.12);
  out("#g-cards", T.gamers - 0.12, 0.16);
  // bills fly in from behind the camera, ring by ring
  qa(".tb").forEach((el) => {
    const ring = +el.dataset.ring, k = +el.dataset.k;
    tl.fromTo(el, { opacity: 0, z: 900, scale: 1.8 }, { opacity: 1, z: 0, scale: 1, duration: 0.5, ease: "power3.out" }, T.rings_in + ring * 0.06 + (k % 7) * 0.022);
  });
  qa(".ringrot").forEach((el, i) => tl.fromTo(el, { rotation: i % 2 ? 8 : -8 }, { rotation: i % 2 ? -10 : 12, duration: b - T.rings_in, ease: "none" }, T.rings_in));
  tl.to(".ringrot", { scale: 1.07, duration: 0.07, yoyo: true, repeat: 1, ease: "power2.out" }, T.wrong + 0.02);
  // hanging sign: drop on its ropes, taut bounce, pendulum swing; WRONG kicks it again
  const drop = q("#signdrop"), board = q("#signboard");
  driver(a, b, (t) => {
    let y;
    if (t < T.sign) y = -1900;
    else if (t < T.sign_land) { const p = (t - T.sign) / (T.sign_land - T.sign); y = -1900 * (1 - p * p); }
    else { const d = t - T.sign_land; y = 52 * Math.exp(-6.5 * d) * Math.sin(2 * Math.PI * 3.1 * d); }
    const sw = spring(t, [[T.sign_land, 2.4, 0.85, 0.1], [T.wrong, -2.6, 0.85, 0.12]]);
    drop.style.transform = `translateY(${y}px) rotate(${sw}deg)`;
    const tilt = spring(t, [[T.sign_land, -6, 1.5, 0.15], [T.thats, 1.5, 1.6, 0.2], [T.actually, -1.5, 1.6, 0.2], [T.wrong, 7.5, 1.5, 0.13]]);
    board.style.transform = `rotate(${tilt}deg)`;
  });
  tl.fromTo("#wrong", { opacity: 0, scale: 2.7, filter: "blur(14px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.15, ease: "power4.in" }, T.wrong - 0.1);
  shake("#s2-sh", T.wrong + 0.05, 24, 0.5, 3);
}

// ---------------------------------------------------------------- s3: last year, gaming
{
  const [a, b] = C.s3;
  tl.fromTo("#s3-w", { x: 950, z: 200, rotationY: -12 }, { x: 0, z: 0, rotationY: -4, duration: 0.34, ease: "power3.out" }, a);
  tl.to("#s3-w", { rotationY: 5, z: 120, rotationX: -2, duration: T.s3_out - a - 0.34, ease: "sine.inOut" }, a + 0.34);
  tl.to("#s3-w", { z: 950, duration: b - T.s3_out, ease: "power3.in" }, T.s3_out);
  tl.to("#s3-st", { filter: "blur(12px)", duration: b - T.s3_out, ease: "power3.in" }, T.s3_out);
  tl.fromTo("#gpuspin", { rotationY: -40, y: 24 }, { rotationY: 30, y: -16, duration: b - a, ease: "sine.inOut" }, a);
  tl.fromTo("#rgb", { rotation: 0 }, { rotation: 320, duration: b - a, ease: "none" }, a);
  tl.fromTo("#nvwm", { opacity: 0, y: 34, scale: 0.8, filter: "blur(8px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.3, ease: "back.out(2)" }, T.nvidia3 - 0.04);
  count("#n16", 0, 16, T.n16, T.billion16, "power2.out", (v) => Math.round(v));
  tl.fromTo("#n16w", { scale: 1.2 }, { scale: 1, duration: 0.28, ease: "power3.out" }, T.billion16);
  tl.fromTo("#gpill", { opacity: 0, scale: 0.4, y: 30 }, { opacity: 1, scale: 1, y: 0, duration: 0.32, ease: "back.out(2.4)" }, T.gaming3 - 0.05);
}

// ---------------------------------------------------------------- s4: same year, a tower of cash
{
  const [a, b] = C.s4;
  tl.fromTo("#s4-w", { x: 330, y: -40, z: 560, rotationX: -4, rotationY: 12 }, { x: 120, y: 40, z: -180, rotationX: 0, rotationY: 4, duration: 0.9, ease: "power3.out" }, a);
  const l2 = Math.max(a + 0.9, T.sold194 - 0.12);
  tl.to("#s4-w", { x: -170, z: -120, rotationY: -3, duration: 0.75, ease: "power2.inOut" }, l2);
  tl.to("#s4-w", { y: 560, rotationX: 3, duration: T.stack1 - T.stack0 + 0.2, ease: "power1.inOut" }, T.stack0);
  const d0 = Math.max(l2 + 0.75, T.stack1 + 0.2), wide = T.x12_count - 0.16;
  tl.to("#s4-w", { y: 330, z: -420, rotationY: 9, rotationX: 1, duration: wide - d0, ease: "power2.inOut" }, d0);   // orbit out to read the label
  tl.to("#s4-w", { x: 60, y: 200, z: -560, rotationX: 1, rotationY: -16, duration: 0.6, ease: "power2.inOut" }, wide);
  tl.to("#s4-w", { rotationY: -10, z: -500, duration: T.s4_out - wide - 0.6, ease: "none" }, wide + 0.6);
  tl.to("#s4-w", { y: "+=1600", duration: b - T.s4_out, ease: "power3.in" }, T.s4_out);
  out("#sameyr", T.sold194 + 0.2);
  for (let k = 0; k < 12; k++) {
    const tk = T.stack0 + (k * (T.stack1 - T.stack0)) / 11;
    tl.fromTo(`#ab${k}`, { y: -760, opacity: 0 }, { y: 0, opacity: 1, duration: 0.17, ease: "power2.in" }, tk - 0.17);
    tl.fromTo(`#ab${k}`, { scaleY: 0.86 }, { scaleY: 1, duration: 0.14, ease: "back.out(3)", transformOrigin: "50% 100%" }, tk);
    tl.fromTo(`#ab${k} .f`, { filter: "brightness(1)" }, { filter: "brightness(1.9)", duration: 0.05, yoyo: true, repeat: 1 }, T.x12_count + (k * (T.x12 - T.x12_count)) / 12);
  }
  count("#n194", 0, 194, T.n194, T.n194_end, "power1.out", (v) => Math.round(v));
  tl.fromTo("#ailab", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }, T.ai - 0.04);
  tl.fromTo("#x12", { opacity: 0, scale: 2.9, rotation: -16, filter: "blur(12px)" }, { opacity: 1, scale: 1, rotation: -8, filter: "blur(0px)", duration: 0.16, ease: "power4.in" }, T.x12 - 0.12);
  shake("#s4-sh", T.x12 + 0.05, 20, 0.45, 7);
}

// ---------------------------------------------------------------- s5: 92 cents of every dollar
{
  const [a, b] = C.s5;
  tl.fromTo("#s5-w", { y: -1600 }, { y: 0, duration: 0.36, ease: "power3.out" }, a);
  tl.to("#s5-w", { z: 70, rotationY: -4, rotationX: 2, duration: T.s5_out - a - 0.36, ease: "sine.inOut" }, a + 0.36);
  tl.to("#s5-w", { z: 950, duration: b - T.s5_out, ease: "power3.in" }, T.s5_out);
  tl.to("#s5-st", { filter: "blur(12px)", duration: b - T.s5_out, ease: "power3.in" }, T.s5_out);
  tl.fromTo("#rays", { rotation: 0 }, { rotation: 36, duration: b - a, ease: "none" }, a);
  tl.fromTo("#dollar", { rotationY: -200, z: -900, y: 180, opacity: 0 }, { rotationY: 0, z: 0, y: 0, opacity: 1, duration: 0.75, ease: "power4.out" }, T.bill_in);
  tl.to("#dollar", { rotationX: 10, rotationY: 14, duration: T.comes - T.bill_in - 0.75, ease: "sine.inOut" }, T.bill_in + 0.75);
  count("#n92", 0, 92, T.n92, T.n92_end, "power1.inOut", (v) => Math.round(v));
  tl.fromTo("#scan", { scaleX: 0 }, { scaleX: 1, duration: T.n92_end - T.n92, ease: "power1.inOut" }, T.n92);
  tl.fromTo("#scanedge", { x: 0, opacity: 1 }, { x: T.dcut, duration: T.n92_end - T.n92, ease: "power1.inOut" }, T.n92);
  tl.to("#scanedge", { opacity: 0, duration: 0.25 }, T.n92_end + 0.1);
  tl.fromTo("#cutline", { opacity: 0, scaleY: 0 }, { opacity: 1, scaleY: 1, duration: 0.25, ease: "power3.out" }, T.cents);
  tl.fromTo("#nveye5", { opacity: 0, y: 30, scale: 0.7 }, { opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "back.out(2)" }, T.nv5 - 0.04);
  tl.to("#dr", { y: 1350, x: 180, rotation: 62, rotationX: 55, duration: 1.0, ease: "power2.in" }, T.comes);
  tl.to("#cutline", { opacity: 0, duration: 0.15 }, T.comes);
  tl.fromTo("#dl", { scale: 1 }, { scale: 1.05, duration: 0.45, ease: "back.out(2)" }, T.comes + 0.1);
  tl.fromTo("#dclab", { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 0.32, ease: "back.out(2.2)" }, T.dc5 - 0.04);
}

// ---------------------------------------------------------------- s6: one man, the phone, the question, comments
{
  const [a, b] = C.s6;
  tl.fromTo("#s6-w", { z: 520, y: 40, rotationY: -3 }, { z: 450, y: 20, rotationY: 1, duration: T.phone_up - 0.1 - a, ease: "none" }, a);
  tl.to("#s6-w", { z: -30, y: 10, rotationY: 0, duration: 0.65, ease: "power3.inOut" }, T.phone_up - 0.1);
  tl.to("#s6-w", { z: 70, duration: 0.16, ease: "power3.out" }, T.boost);
  tl.to("#s6-w", { z: 10, duration: T.q - T.boost - 0.16, ease: "power1.inOut" }, T.boost + 0.16);
  tl.to("#s6-w", { z: 150, y: 60, rotationY: -3, duration: 0.8, ease: "power2.inOut" }, T.q);
  tl.to("#s6-w", { z: 240, rotationY: 3, duration: T.cta - 0.12 - T.q - 0.8, ease: "none" }, T.q + 0.8);
  tl.to("#s6-w", { z: 0, y: -40, rotationY: 0, duration: 0.7, ease: "power2.inOut" }, T.cta - 0.12);
  tl.to("#s6-w", { z: -50, duration: b - T.cta - 0.58, ease: "none" }, T.cta + 0.58);
  tl.fromTo("#s6-st", { filter: "blur(16px)" }, { filter: "blur(0px)", duration: 0.3, ease: "power2.out" }, a);
  tl.fromTo("#s6-lamp", { rotation: 3 }, { rotation: -3, duration: b - a, ease: "sine.inOut" }, a);
  // rack focus: Jensen soft while the phone is the subject
  tl.to(["#s6r", "#s6-pod", "#s6-bg"], { "--dof": "8px", duration: 0.5, ease: "power2.inOut" }, T.phone_up);
  tl.to(["#s6r", "#s6-pod", "#s6-bg"], { "--dof": "0px", duration: 0.5, ease: "power2.inOut" }, T.q);
  tl.fromTo("#phone", { y: 1500, rotationX: 28 }, { y: 0, rotationX: 0, duration: 0.6, ease: "power3.out" }, T.phone_up);
  tl.to("#phone", { y: 1750, rotationX: -18, duration: 0.42, ease: "power3.in" }, T.q);
  count("#bal", 0, 4.2e9, T.worth, T.boost, "power2.in", big);
  const o = { v: 4.2e9 }, bal = q("#bal");
  tl.to(o, { v: 190e9, duration: T.bal_end - T.boost, ease: "power3.out", onUpdate() { bal.textContent = big(o.v); } }, T.boost);
  tl.fromTo("#bal", { scale: 1 }, { scale: 1.12, duration: 0.12, yoyo: true, repeat: 1, transformOrigin: "0 50%" }, T.bal_end);
  shake("#s6-sh", T.boost + 0.03, 18, 0.4, 11);
  T.rain.forEach((r, k) => tl.fromTo(`#fb${k}`, { y: 0, rotation: r.r * 0.3, rotationX: 0 }, { y: 2400, rotation: r.r, rotationX: r.rx * 5, duration: r.dur, ease: "power1.in" }, T.boost + r.d * 0.9));
  out("#hW", T.q - 0.05);
  tl.fromTo("#gpuq", { opacity: 0, x: -520, rotationY: -70 }, { opacity: 1, x: 0, rotationY: -18, duration: 0.45, ease: "power3.out" }, T.gaming6 - 0.06);
  tl.to("#gpuq", { y: -24, rotationY: 14, duration: 1.4, ease: "sine.inOut" }, T.gaming6 + 0.4);
  tl.fromTo("#qmark", { opacity: 0, scale: 0.3, rotation: -40 }, { opacity: 1, scale: 1, rotation: 12, duration: 0.42, ease: "back.out(2.6)" }, T.company - 0.05);
  tl.to("#qmark", { rotation: -6, duration: 0.42, yoyo: true, repeat: 1, ease: "sine.inOut" }, T.company + 0.38);
  out(["#hQ", "#qmark", "#gpuq"], T.cta - 0.1, 0.2);
  tl.fromTo("#cbox", { opacity: 0, y: 220 }, { opacity: 1, y: 0, duration: 0.42, ease: "back.out(1.7)" }, T.cta - 0.08);
  tl.to("#ph", { opacity: 0, duration: 0.05 }, T.me);
  const msg = "Gaming built it. A.I. made it rich", typed = q("#typed"), ty = { v: 0 };
  tl.to(ty, { v: msg.length, duration: b - T.me - 0.35, ease: "none", onUpdate() { typed.textContent = msg.slice(0, Math.round(ty.v)); } }, T.me);
  tl.fromTo("#chip1", { opacity: 0, y: 50, scale: 0.8 }, { opacity: 1, y: 0, scale: 1, duration: 0.32, ease: "back.out(2)" }, T.cta + 0.12);
  tl.fromTo("#chip2", { opacity: 0, y: 50, scale: 0.8 }, { opacity: 1, y: 0, scale: 1, duration: 0.32, ease: "back.out(2)" }, T.comments);
  gsap.set("#s6r-h", { scale: 1.42 });
  const hb = q("#s6r-hb");
  driver(a, b, (t) => {
    const r = spring(t, [[T.one, 6, 2.2, 0.16], [T.man, -4, 2.4, 0.2], [T.boost, 9, 2.0, 0.14], [T.q + 0.2, -4, 2, 0.2],
      [T.still, 5, 1.8, 0.18], [T.company, -5, 2.2, 0.16]]);
    const tilt = 13 * smooth(T.still - 0.1, T.still + 0.25, t) * (1 - smooth(T.cta - 0.15, T.cta + 0.15, t));
    const nod = spring(t, [[T.cta, 16, 2.6, 0.18], [T.comments, 14, 2.6, 0.18]]);
    hb.style.transform = `rotate(${r + tilt}deg) translateY(${Math.abs(nod) * 0.9 - Math.abs(r) * 0.7}px) scaleY(${1 - Math.abs(nod) * 0.004})`;
  });
}

window.__timelines = window.__timelines || {};
window.__timelines["main"] = tl;
