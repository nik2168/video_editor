/* explainatory-motion runtime (src/hyperframes/kits/explainatory-motion), inlined into every section by assemble.py.
   EM(root, tl, SCENES): SCENES = [{id, t, end, set, cam: [[leg, t, params]], shakes: [[t, amp, dur]], racks: [[t, kind, px]]}]
   (section-local seconds). Everything else is read off the markup:
     .w[data-t] word rise · .lt[data-t] letter drop · [data-fx=slam] · .cnt counter · [data-out] exit
     [data-fx] = pop fly-l fly-r rise drop spin tunnel ring shine sweep turntable spin2d flicker sway stack bar stamp flipin scan scanedge
                 cutline tear grow hl cardin fall wobble cta hide type none
                 draw flow spinup spinc puff glow fillv move flyoff jitter spark  (diagram sets: drill loop earth)
     .rig[data-bob] head bobble/tilt/nod driver · [data-sign] pendulum driver · [data-phone] phone + balance
   Camera legs: dolly-in rush-in whip-in <l|r|u|d> drop-in push drift pull-back truck crane orbit fly punch roll zoom-through whip-out <dir> rise-out.
   One writer per transform: closed-form drivers own the head/sign transforms, GSAP owns the rest. */
window.EM = window.EM || function (root, tl, SCENES) {
  const q = (s, r) => (r || root).querySelector(s);
  const qa = (s, r) => Array.from((r || root).querySelectorAll(s));
  const SC = {}; SCENES.forEach((s) => (SC[s.id] = s));
  const scOf = (el) => SC[el.closest(".scene").id];
  const num = (el, k, d) => (el.dataset[k] === undefined || el.dataset[k] === "" ? d : +el.dataset[k]);
  const clean = (o) => { const r = {}; for (const k in o) if (o[k] !== undefined && o[k] !== null) r[k] = o[k]; return r; };

  // ---------------------------------------------------------------- helpers
  function rng(a) { return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function spring(t, imps) {   // sum of damped sines: [start, amplitude, hz, damping ratio]
    let a = 0;
    for (const [t0, A, f, z] of imps) { const d = t - t0; if (d > 0) a += A * Math.exp(-z * 2 * Math.PI * f * d) * Math.sin(2 * Math.PI * f * d); }
    return a;
  }
  const smooth = (a, b, t) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
  function driver(t0, t1, fn) { const o = { p: 0 }; fn(t0); tl.to(o, { p: 1, duration: Math.max(0.01, t1 - t0), ease: "none", onUpdate() { fn(t0 + o.p * (t1 - t0)); } }, t0); }
  function shake(el, t0, amp, dur, seed) {
    const r = rng(seed), n = Math.max(2, Math.round(dur / 0.034)), kf = [];
    for (let i = 1; i <= n; i++) { const k = (1 - i / n) ** 2; kf.push({ x: (r() * 2 - 1) * amp * k, y: (r() * 2 - 1) * amp * k, rotation: (r() * 2 - 1) * amp * 0.03 * k, duration: dur / n, ease: "none" }); }
    kf.push({ x: 0, y: 0, rotation: 0, duration: 0.02 });
    tl.to(el, { keyframes: kf }, t0);
  }
  const FMT = { int: (v) => Math.round(v), comma: (v) => Math.round(v).toLocaleString("en-US"), d1: (v) => v.toFixed(1), d2: (v) => v.toFixed(2) };
  function count(el, from, to, t0, t1, ease, fmt) {
    const o = { v: from }, f = FMT[fmt] || FMT.int;
    el.textContent = f(from);
    tl.to(o, { v: to, duration: Math.max(0.05, t1 - t0), ease, onUpdate() { el.textContent = f(o.v); } }, t0);
  }

  // ---------------------------------------------------------------- type
  qa(".w[data-t]").forEach((el) => {
    if (el.dataset.fx === "slam") return;
    tl.fromTo(el, { opacity: 0, y: 54, rotationX: -78, filter: "blur(12px)", transformPerspective: 700 },
      { opacity: 1, y: 0, rotationX: 0, filter: "blur(0px)", duration: 0.34, ease: "power3.out" }, +el.dataset.t - 0.05);
  });
  qa(".lt[data-t]").forEach((el) => {
    tl.fromTo(el, { opacity: 0, y: -130, rotationX: 88, scale: 1.3, filter: "blur(8px)", transformPerspective: 600 },
      { opacity: 1, y: 0, rotationX: 0, scale: 1, filter: "blur(0px)", duration: 0.27, ease: "back.out(2.3)" }, +el.dataset.t - 0.04);
  });
  qa(".cnt").forEach((el) => count(el, +el.dataset.from, +el.dataset.to, +el.dataset.t0, +el.dataset.t1, el.dataset.ease || "power2.out", el.dataset.fmt));

  // ---------------------------------------------------------------- data-fx
  const FX = {
    slam: (el, t) => tl.fromTo(el, { opacity: 0, scale: 2.7, filter: "blur(14px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.15, ease: "power4.in" }, t - 0.1),
    pop: (el, t) => tl.fromTo(el, { opacity: 0, scale: 0.4, rotation: -20 }, { opacity: 1, scale: 1, rotation: 0, duration: 0.32, ease: "back.out(2.2)" }, t - 0.04),
    "fly-l": (el, t) => tl.fromTo(el, { opacity: 0, x: -600, rotationY: -60 }, { opacity: 1, x: 0, rotationY: 0, duration: 0.45, ease: "power3.out" }, t - 0.05),
    "fly-r": (el, t) => tl.fromTo(el, { opacity: 0, x: 600, rotationY: 60 }, { opacity: 1, x: 0, rotationY: 0, duration: 0.45, ease: "power3.out" }, t - 0.05),
    fly: (el, t) => FX["fly-r"](el, t),
    rise: (el, t) => tl.fromTo(el, { opacity: 0, y: 260, rotationX: 30 }, { opacity: 1, y: 0, rotationX: 0, duration: 0.5, ease: "power3.out" }, t - 0.05),
    drop: (el, t) => tl.fromTo(el, { opacity: 0, y: -900 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.in" }, t - 0.3),
    spin: (el, t) => tl.fromTo(el, { opacity: 0, rotationY: -200, z: -600 }, { opacity: 1, rotationY: 0, z: 0, duration: 0.7, ease: "power4.out" }, t - 0.05),
    tunnel: (el, t) => tl.fromTo(el, { opacity: 0, z: 900, scale: 1.8 }, { opacity: 1, z: 0, scale: 1, duration: 0.5, ease: "power3.out" }, t),
    ring: (el, t) => {
      const s = scOf(el), dir = num(el, "dir", 1);
      tl.fromTo(el, { rotation: -8 * dir }, { rotation: 11 * dir, duration: Math.max(0.1, s.end - t), ease: "none" }, t);
      const p = num(el, "pulse", null);
      if (p !== null) tl.to(el, { scale: 1.07, duration: 0.07, yoyo: true, repeat: 1, ease: "power2.out" }, p + 0.02);
    },
    shine: (el, t) => { tl.fromTo(el, { opacity: 0, x: -560 }, { opacity: 1, x: 560, duration: 0.9, ease: "power2.inOut" }, t); tl.to(el, { opacity: 0, duration: 0.2 }, t + 0.9); },
    sweep: (el, t) => tl.fromTo(el, { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out" }, t),
    turntable: (el) => { const s = scOf(el); tl.fromTo(el, { rotationY: -40, y: 24 }, { rotationY: 30, y: -16, duration: s.end - s.t, ease: "sine.inOut" }, s.t); },
    spin2d: (el) => { const s = scOf(el); tl.fromTo(el, { rotation: 0 }, { rotation: 80 * (s.end - s.t), duration: s.end - s.t, ease: "none" }, s.t); },
    flicker: (el) => { const s = scOf(el); tl.fromTo(el, { opacity: 0.4 }, { opacity: 1, duration: 0.06, repeat: 3, yoyo: true }, s.t + 0.04); },
    sway: (el) => { const s = scOf(el); tl.fromTo(el, { rotation: -4 }, { rotation: 3, duration: s.end - s.t, ease: "sine.inOut" }, s.t); },
    stack: (el, t) => {
      tl.fromTo(el, { y: -760, opacity: 0 }, { y: 0, opacity: 1, duration: 0.17, ease: "power2.in" }, t - 0.17);
      tl.fromTo(el, { scaleY: 0.86 }, { scaleY: 1, duration: 0.14, ease: "back.out(3)", transformOrigin: "50% 100%" }, t);
      const f = num(el, "flash", null);
      if (f !== null) tl.fromTo(q(".f", el), { filter: "brightness(1)" }, { filter: "brightness(1.9)", duration: 0.05, yoyo: true, repeat: 1 }, f);
    },
    bar: (el, t) => tl.fromTo(el, { scaleY: 0 }, { scaleY: 1, duration: 0.6, ease: "power3.out", transformOrigin: "50% 100%" }, t),
    stamp: (el, t) => tl.fromTo(el, { opacity: 0, scale: 2.9, rotation: -16, filter: "blur(12px)" }, { opacity: 1, scale: 1, rotation: -8, filter: "blur(0px)", duration: 0.16, ease: "power4.in" }, t - 0.12),
    flipin: (el, t) => {
      tl.fromTo(el, { rotationY: -200, z: -900, y: 180, opacity: 0 }, { rotationY: 0, z: 0, y: 0, opacity: 1, duration: 0.75, ease: "power4.out" }, t);
      const u = num(el, "tiltUntil", null);
      if (u !== null && u > t + 0.9) tl.to(el, { rotationX: 10, rotationY: 14, duration: u - t - 0.75, ease: "sine.inOut" }, t + 0.75);
    },
    scan: (el) => tl.fromTo(el, { scaleX: 0 }, { scaleX: 1, duration: +el.dataset.t1 - +el.dataset.t0, ease: "power1.inOut" }, +el.dataset.t0),
    scanedge: (el) => {
      const a = +el.dataset.t0, b = +el.dataset.t1;
      tl.fromTo(el, { x: 0, opacity: 1 }, { x: +el.dataset.x, duration: b - a, ease: "power1.inOut" }, a);
      tl.to(el, { opacity: 0, duration: 0.25 }, b + 0.1);
    },
    cutline: (el, t) => { if (t >= 0) tl.fromTo(el, { opacity: 0, scaleY: 0 }, { opacity: 1, scaleY: 1, duration: 0.25, ease: "power3.out" }, t); },
    tear: (el, t) => tl.to(el, { y: 1350, x: 180, rotation: 62, rotationX: 55, duration: 1.0, ease: "power2.in" }, t),
    grow: (el, t) => tl.fromTo(el, { scale: 1 }, { scale: 1.05, duration: 0.45, ease: "back.out(2)" }, t),
    hl: (el, t) => tl.fromTo(el, { scaleX: 0 }, { scaleX: 1, duration: 0.35, ease: "power2.out" }, t),
    cardin: (el, t) => tl.fromTo(el, { opacity: 0, y: 140, rotationX: 28, z: -300 }, { opacity: 1, y: 0, rotationX: 0, z: 0, duration: 0.6, ease: "power3.out" }, t - 0.05),
    fall: (el, t) => {
      const r = num(el, "r", 0);
      tl.fromTo(el, { y: 0, rotation: r * 0.3, rotationX: 0 }, { y: num(el, "dy", 2400), rotation: r, rotationX: num(el, "rx", 0) * 5, duration: num(el, "dur", 1.4), ease: "power1.in" }, t);
    },
    wobble: (el, t) => {
      tl.fromTo(el, { opacity: 0, scale: 0.3, rotation: -40 }, { opacity: 1, scale: 1, rotation: 12, duration: 0.42, ease: "back.out(2.6)" }, t - 0.05);
      tl.to(el, { rotation: -6, duration: 0.42, yoyo: true, repeat: 1, ease: "sine.inOut" }, t + 0.38);
    },
    cta: (el, t) => tl.fromTo(el, { opacity: 0, y: 220 }, { opacity: 1, y: 0, duration: 0.42, ease: "back.out(1.7)" }, t - 0.08),
    hide: (el, t) => tl.to(el, { opacity: 0, duration: 0.05 }, t),
    type: (el) => {
      const s = el.dataset.text || "", o = { v: 0 }, a = +el.dataset.t0, b = +el.dataset.t1;
      tl.to(o, { v: s.length, duration: Math.max(0.1, b - a), ease: "none", onUpdate() { el.textContent = s.slice(0, Math.round(o.v)); } }, a);
    },
    // ---- diagram FX (drill / loop / earth sets): SVG paths use pathLength="1"
    draw: (el, t) => tl.fromTo(el, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: Math.max(0.05, num(el, "t1", t + 0.5) - t), ease: el.dataset.ease || "power1.inOut" }, t),
    flow: (el, t) => {
      const s = scOf(el), d = Math.max(0.1, s.end - t);
      tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: 0.25 }, t);
      tl.fromTo(el, { strokeDashoffset: 0 }, { strokeDashoffset: -num(el, "speed", 0.35) * d, duration: d, ease: "none" }, t);
      const f = num(el, "boost", null);
      if (f !== null) tl.to(el, { strokeWidth: "*=1.6", filter: "brightness(1.8)", duration: 0.2, yoyo: true, repeat: 1 }, f);
    },
    spinup: (el, t) => { const s = scOf(el), d = Math.max(0.1, s.end - t); tl.fromTo(el, { rotation: 0 }, { rotation: num(el, "turns", 1.6) * 360 * d, duration: d, ease: "power2.in" }, t); },
    spinc: (el) => { const s = scOf(el); tl.fromTo(el, { rotation: 0 }, { rotation: num(el, "turns", 0.5) * 360 * (s.end - s.t), duration: s.end - s.t, ease: "none" }, s.t); },
    puff: (el, t) => {
      const s = scOf(el), per = num(el, "per", 0.9), n = Math.max(1, Math.floor((s.end - t) / per)), h = num(el, "h", 160);
      tl.fromTo(el, { y: 0, x: 0, scale: 0.4, opacity: 0.9 }, { y: -h, x: num(el, "dx", 0), scale: num(el, "grow", 1.8), opacity: 0, duration: per, ease: "power1.out", repeat: n - 1 }, t);
    },
    glow: (el, t) => {
      const s = scOf(el), n = Math.max(1, Math.floor((s.end - t) / 0.7));
      tl.fromTo(el, { opacity: num(el, "lo", 0.45) }, { opacity: 1, duration: 0.35, yoyo: true, repeat: n * 2 - 1, ease: "sine.inOut" }, t);
    },
    fillv: (el, t) => tl.fromTo(el, { scaleY: num(el, "from", 0) }, { scaleY: num(el, "to", 1), duration: Math.max(0.05, num(el, "t1", t + 1) - t), ease: "power1.inOut" }, t),
    move: (el) => {   // data-pts = [[t, x, y], ...] in SVG units, section-local seconds
      const pts = JSON.parse(el.dataset.pts);
      tl.set(el, { x: pts[0][1], y: pts[0][2] }, 0);
      for (let i = 1; i < pts.length; i++) tl.to(el, { x: pts[i][1], y: pts[i][2], duration: Math.max(0.02, pts[i][0] - pts[i - 1][0]), ease: "none" }, pts[i - 1][0]);
    },
    flyoff: (el, t) => tl.to(el, { x: num(el, "dx", 420), y: num(el, "dy", -380), rotation: num(el, "rot", 35), opacity: 0, duration: 0.6, ease: "power3.in" }, t),
    jitter: (el, t) => { const d = Math.max(0.1, num(el, "t1", t + 1) - t), n = Math.round(d / 0.05); tl.fromTo(el, { x: -3 }, { x: 3, duration: d / n, repeat: n - 1, yoyo: true, ease: "none" }, t); tl.set(el, { x: 0 }, t + d); },
    spark: (el, t) => {
      tl.fromTo(el, { opacity: 0, scale: 0.2 }, { opacity: 1, scale: 1.25, duration: 0.12, ease: "power4.out" }, t);
      tl.to(el, { scale: 1, duration: 0.2 }, t + 0.12);
      tl.to(el, { opacity: 0.25, duration: 0.06, yoyo: true, repeat: 5 }, t + 0.32);
      tl.to(el, { opacity: 1, duration: 0.1 }, t + 0.7);
    },
    lift: (el, t) => tl.fromTo(el, { z: 0 }, { z: num(el, "z", 40), duration: 0.55, ease: "back.out(1.6)" }, t),
    fadein: (el, t) => tl.fromTo(el, { opacity: 0 }, { opacity: num(el, "to", 1), duration: Math.max(0.05, num(el, "t1", t + 0.4) - t), ease: "power1.inOut" }, t),
    fadeout: (el, t) => tl.to(el, { opacity: 0, duration: Math.max(0.05, num(el, "t1", t + 0.4) - t), ease: "power1.inOut" }, t),
    yaw: (el, t) => { const s = scOf(el); tl.fromTo(el, { rotationY: num(el, "from", -15) }, { rotationY: num(el, "to", 15), duration: Math.max(0.1, s.end - t), ease: "sine.inOut" }, t); },
    none: () => {},
  };
  qa("svg [data-fx]").forEach((el) => gsap.set(el, { transformOrigin: el.dataset.origin || "50% 50%" }));
  qa("[data-fx]").forEach((el) => {
    const f = FX[el.dataset.fx];
    if (!f) throw new Error("explainatory-motion: unknown data-fx " + el.dataset.fx);
    f(el, num(el, "t", 0));
  });
  qa("[data-float]").forEach((el) => {
    const s = scOf(el), n = Math.max(1, Math.floor((s.end - s.t) / 1.4));
    tl.to(el, { y: "-=22", duration: (s.end - s.t) / n, yoyo: true, repeat: n - 1, ease: "sine.inOut" }, s.t + 0.5);
  });
  qa("[data-spin]").forEach((el) => {
    const s = scOf(el);
    tl.fromTo(el, { rotationY: -30 }, { rotationY: 30, duration: s.end - s.t, ease: "sine.inOut" }, s.t);
  });
  qa("[data-out]").forEach((el) => {
    if (el.dataset.out === "" || el.dataset.fx === "cutline") return;
    tl.to(el, { opacity: 0, y: -40, filter: "blur(10px)", duration: 0.18, ease: "power2.in" }, +el.dataset.out);
  });
  qa("[data-fx=cutline][data-out]").forEach((el) => { if (el.dataset.out !== "") tl.to(el, { opacity: 0, duration: 0.15 }, +el.dataset.out); });

  // ---------------------------------------------------------------- closed-form drivers
  qa("[data-zoom]").forEach((el) => {   // map set: exponential zoom through nested 4x satellite levels, keys = [[t, level], ...]
    const s = scOf(el), k = JSON.parse(el.dataset.zoom);
    const p = (t) => {
      if (t <= k[0][0]) return k[0][1];
      for (let i = 1; i < k.length; i++) if (t <= k[i][0]) return k[i - 1][1] + (k[i][1] - k[i - 1][1]) * smooth(k[i - 1][0], k[i][0], t);
      return k[k.length - 1][1];
    };
    const M = +el.dataset.m, parts = qa("[data-lvl]", el).map((c) => [c, +c.dataset.lvl]);
    driver(s.t, s.end, (t) => {        // resize, don't scale: each level rasterises at its real on-screen size
      const z = Math.pow(4, p(t));
      for (const [c, l] of parts) {
        const w = M / Math.pow(4, l) * z, o = (M - w) / 2;
        c.style.width = c.style.height = w + "px"; c.style.left = c.style.top = o + "px";
      }
    });
  });
  qa(".rig[data-bob]").forEach((rig) => {
    const s = scOf(rig), hb = q(`#${rig.id}-hb`);
    const imp = JSON.parse(rig.dataset.bob || "[]"), tilt = JSON.parse(rig.dataset.tilt || "[]"), nod = JSON.parse(rig.dataset.nod || "[]");
    const nods = nod.map(([a, amp]) => [a, amp, 2.6, 0.18]);
    driver(s.t, s.end, (t) => {
      const r = spring(t, imp);
      let tt = 0;
      for (const [a, b, d] of tilt) tt += d * smooth(a - 0.1, a + 0.25, t) * (1 - smooth(b - 0.15, b + 0.15, t));
      const n = spring(t, nods);
      hb.style.transform = `rotate(${r + tt}deg) translateY(${Math.abs(n) * 0.9 - Math.abs(r) * 0.7}px) scaleY(${1 - Math.abs(n) * 0.004})`;
    });
  });
  qa("[data-sign]").forEach((el) => {
    const d = JSON.parse(el.dataset.sign), s = scOf(el), board = q(".signboard", el);
    const sw = d.kicks.filter((k) => k[1]).map((k) => [k[0], k[1], 0.85, 0.11]), tilt = d.kicks.map((k) => [k[0], k[2], 1.5, 0.14]);
    driver(s.t, s.end, (t) => {
      let y;
      if (t < d.drop) y = -1900;
      else if (t < d.land) { const p = (t - d.drop) / (d.land - d.drop); y = -1900 * (1 - p * p); }
      else { const dd = t - d.land; y = 52 * Math.exp(-6.5 * dd) * Math.sin(2 * Math.PI * 3.1 * dd); }
      el.style.transform = `translateY(${y}px) rotate(${spring(t, sw)}deg)`;
      board.style.transform = `rotate(${spring(t, tilt)}deg)`;
    });
  });
  qa("[data-phone]").forEach((el) => {
    const d = JSON.parse(el.dataset.phone), bal = q(".pbal", el);
    tl.fromTo(el, { y: 1500, rotationX: 28 }, { y: 0, rotationX: 0, duration: 0.6, ease: "power3.out" }, d.up);
    if (d.down !== null && d.down !== undefined) tl.to(el, { y: 1750, rotationX: -18, duration: 0.42, ease: "power3.in" }, d.down);
    const f0 = d.from || 0, fm = d.fmt || "comma";
    if (d.mid) { count(bal, f0, d.mid[1], d.t0, d.mid[0], "power2.in", fm); count(bal, d.mid[1], d.to, d.mid[0], d.t1, "power3.out", fm); }
    else count(bal, f0, d.to, d.t0, d.t1, "power2.inOut", fm);
    tl.fromTo(bal.parentNode, { scale: 1 }, { scale: 1.1, duration: 0.12, yoyo: true, repeat: 1, transformOrigin: "0 50%" }, d.t1);
  });

  // ---------------------------------------------------------------- camera: one leg after another on the scene's world
  SCENES.forEach((s, si) => {
    const w = q(`#${s.id}-w`), st = q(`#${s.id}-st`), sh = q(`#${s.id}-sh`);
    s.cam.forEach((leg, i) => {
      const [k0, t, p0] = leg, p = p0 || {};
      const [kind, dir] = k0.split(" ");
      const next = i + 1 < s.cam.length ? s.cam[i + 1][1] : s.end;
      const room = Math.max(0.05, next - t);
      const dur = (d) => Math.min(p.dur || d, room);
      const sgn = dir === "l" || dir === "u" ? -1 : 1, ax = dir === "u" || dir === "d" ? "y" : "x";
      switch (kind) {
        case "dolly-in":
          tl.fromTo(w, { z: p.z0 ?? -950, rotationX: 5, rotationY: -7, x: 0, y: 0 }, { z: p.z ?? 0, rotationX: 0, rotationY: -1, duration: dur(0.8), ease: "power3.out" }, t);
          if (p.blur) tl.fromTo(st, { filter: "blur(28px)" }, { filter: "blur(0px)", duration: 0.55, ease: "power2.out" }, t);
          break;
        case "rush-in":
          tl.fromTo(w, { z: -1000, rotationY: 9, rotationX: -6, x: 0, y: 0 }, { z: 0, rotationY: 0, rotationX: 0, duration: dur(0.72), ease: "power4.out" }, t); break;
        case "whip-in":
          tl.fromTo(w, clean({ [ax]: 950 * (dir ? sgn : 1), z: 200, rotationY: -12 }), { [ax]: 0, z: 0, rotationY: -4, duration: dur(0.34), ease: "power3.out" }, t); break;
        case "drop-in":
          tl.fromTo(w, { y: -1600 }, { y: 0, duration: dur(0.36), ease: "power3.out" }, t); break;
        case "push":
          tl.to(w, clean({ z: p.z ?? 130, rotationY: p.ry ?? 2, duration: room, ease: p.ease || "power1.in" }), t); break;
        case "drift":
          tl.to(w, clean({ rotationY: p.ry ?? 5, z: p.z ?? 110, rotationX: p.rx ?? -2, duration: room, ease: "sine.inOut" }), t); break;
        case "pull-back":
          tl.to(w, clean({ z: p.z ?? -440, rotationX: p.rx ?? 2, duration: dur(0.9), ease: "power2.inOut" }), t); break;
        case "truck":
          tl.to(w, clean({ x: p.x ?? 0, z: p.z, rotationY: p.ry, duration: dur(0.75), ease: "power2.inOut" }), t); break;
        case "crane":
          tl.to(w, clean({ y: p.y ?? 300, rotationX: p.rx ?? 3, duration: dur(1.0), ease: "power1.inOut" }), t); break;
        case "orbit":
          tl.to(w, clean({ x: p.x, y: p.y, z: p.z ?? -400, rotationY: p.ry ?? -14, rotationX: p.rx, duration: dur(0.6), ease: "power2.inOut" }), t); break;
        case "fly": {
          const to = clean({ x: p.x, y: p.y, z: p.z, rotationX: p.rx, rotationY: p.ry, duration: dur(0.8), ease: "power3.inOut" });
          if (p.from) tl.fromTo(w, clean({ x: p.from.x, y: p.from.y, z: p.from.z, rotationX: p.from.rx, rotationY: p.from.ry }), Object.assign(to, { ease: "power3.out" }), t);
          else tl.to(w, to, t);
          break;
        }
        case "punch":
          tl.to(w, { z: "+=" + (p.z ?? 70), duration: dur(0.16), ease: "power3.out" }, t); break;
        case "roll":
          tl.to(w, { rotation: p.deg ?? -1.4, duration: room, ease: "power1.inOut" }, t); break;
        case "zoom-through":
          tl.to(w, { z: 950, duration: dur(0.14), ease: "power3.in" }, t);
          tl.to(st, { filter: "blur(12px)", duration: dur(0.14), ease: "power3.in" }, t); break;
        case "whip-out":
          tl.to(w, { [ax]: -950 * (dir ? sgn : 1), duration: dur(0.17), ease: "power3.in" }, t); break;
        case "rise-out":
          tl.to(w, { y: "+=1600", duration: dur(0.12), ease: "power3.in" }, t); break;
        default:
          throw new Error("explainatory-motion: unknown camera leg " + kind);
      }
    });
    (s.shakes || []).forEach(([t, amp, d], k) => shake(sh, t, amp, d, 7 + si * 13 + k));
    (s.racks || []).forEach(([t, , px]) => tl.to(qa(".layer", w).filter((el) => !el.closest(".keep")), { "--dof": px + "px", duration: 0.5, ease: "power2.inOut" }, t));
  });
};
