/* otis kit runtime: assemble.py emits the DOM and a list of ops; this turns them into tweens on one paused, seek-safe timeline. */
function OTIS(root, tl, ops) {
  const q = (s) => root.querySelectorAll(s);
  const K = {
    /* caption word (refs, 60 fps): up out of its mask in ~4 frames with a vertical smear, then eases the last few pixels. No bounce, no scale. */
    word: (o) => { tl.fromTo(q(o.s), { yPercent: 112 }, { yPercent: 0, duration: o.d ?? 0.18, ease: "power2.out" }   /* a long ease tail creeps sub-pixel for frames and reads as the word shaking */, o.t);
      tl.fromTo(q(o.s), { filter: "blur(5px)" }, { filter: "blur(0px)", duration: 0.11, ease: "none" }, o.t); },
    wout: (o) => tl.to(q(o.s), { yPercent: 112, duration: 0.14, ease: "power2.in" }, o.t),
    rise: (o) => tl.fromTo(q(o.s), { opacity: 0, y: o.y ?? 46, scale: o.z ?? 0.94 }, { opacity: 1, y: 0, scale: 1, duration: o.d ?? 0.5, ease: "power3.out", stagger: o.st ?? 0 }, o.t),
    pop: (o) => tl.fromTo(q(o.s), { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: o.d ?? 0.36, ease: "back.out(1.8)", stagger: o.st ?? 0 }, o.t),
    fade: (o) => tl.fromTo(q(o.s), { opacity: o.from ?? 0 }, { opacity: o.to ?? 1, duration: o.d ?? 0.25, ease: "power1.inOut" }, o.t),
    out: (o) => tl.to(q(o.s), { opacity: 0, duration: o.d ?? 0.2, ease: "power1.in" }, o.t),
    cam: (o) => tl.to(q(o.s), { x: o.x, y: o.y, scale: o.z, rotationX: o.rx ?? 0, rotationY: o.ry ?? 0, transformPerspective: 1800, duration: o.d ?? 0.7, ease: "power3.inOut" }, o.t),
    drift: (o) => tl.fromTo(q(o.s), { scale: o.z0 ?? 1 }, { scale: o.z ?? 1.035, duration: o.d, ease: "none" }, o.t),
    to: (o) => tl.to(q(o.s), { ...o.v, duration: o.d ?? 0.3, ease: o.e ?? "power2.inOut" }, o.t),
    set: (o) => tl.set(q(o.s), o.v, o.t),
    /* orbit: satellites burst out from behind the hero, drift round, whirl fast with blur, then fall back in and the hero swallows them */
    orbit: (o) => {
      const ring = q(o.s)[0], sats = [...ring.querySelectorAll(".sat")], imgs = ring.querySelectorAll(".sat img"), hero = ring.querySelector(".hero");
      const SH = " drop-shadow(0px 18px 24px rgba(0,0,0,0.5))", tw = o.t + o.d - 1.75, slow = o.slow ?? 34, fast = o.fast ?? 360;
      tl.fromTo(hero, { scale: 0.3, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.6, ease: "back.out(2.2)" }, o.t);
      sats.forEach((el, i) => tl.fromTo(el, { x: 0, y: 0, scale: 0.15, opacity: 0 },
        { x: +el.dataset.x, y: +el.dataset.y, scale: 1, opacity: 1, duration: 0.75, ease: "back.out(1.6)" }, o.t + 0.28 + i * 0.05));
      tl.fromTo(ring, { rotation: -slow / 2 }, { rotation: slow / 2, duration: tw - o.t, ease: "sine.inOut" }, o.t);
      tl.fromTo([...imgs, hero], { rotation: slow / 2 }, { rotation: -slow / 2, duration: tw - o.t, ease: "sine.inOut" }, o.t);
      tl.to(ring, { rotation: slow / 2 + fast, duration: 1.25, ease: "power3.inOut" }, tw);
      tl.to([...imgs, hero], { rotation: -slow / 2 - fast, duration: 1.25, ease: "power3.inOut" }, tw);
      tl.fromTo(imgs, { filter: "blur(0px)" + SH }, { filter: "blur(7px)" + SH, duration: 0.5, ease: "power2.in" }, tw + 0.15);
      tl.to(imgs, { filter: "blur(0px)" + SH, duration: 0.4, ease: "power2.out" }, tw + 0.75);
      sats.forEach((el, i) => tl.to(el, { x: 0, y: 0, scale: 0.15, opacity: 0, duration: 0.42, ease: "back.in(1.6)" }, tw + 1.2 + i * 0.02));
      tl.to(hero, { scale: 1.16, duration: 0.16, ease: "power2.out" }, tw + 1.5);
      tl.to(hero, { scale: 1, duration: 0.45, ease: "elastic.out(1, 0.5)" }, tw + 1.66);
    },
    /* wall: many copies of one thing pile up across the frame, one after another */
    pile: (o) => tl.fromTo(q(o.s), { opacity: 0, scale: 0.7, y: 60 }, { opacity: 1, scale: 1, y: 0, duration: 0.3, ease: "back.out(1.6)", stagger: o.st }, o.t),
    /* loop diagram: an arrow draws itself between two phrases */
    draw: (o) => tl.fromTo(q(o.s), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: o.d ?? 0.55, ease: "power2.inOut" }, o.t),
    /* icon row: each icon hops up from below with a small turn and settles */
    hop: (o) => tl.fromTo(q(o.s), { opacity: 0, y: 150, scale: 0.5, rotation: -10 }, { opacity: 1, y: 0, scale: 1, rotation: 0, duration: 0.62, ease: "back.out(1.9)", stagger: o.st ?? 0.11 }, o.t),
    /* bars: a bar grows from the left with the caption's overshoot; its number counts up over the same time */
    grow: (o) => tl.fromTo(q(o.s), { scaleX: 0 }, { scaleX: 1, duration: o.d ?? 0.8, ease: "back.out(1.3)" }, o.t),
    count: (o) => {
      const el = q(o.s)[0], v = { n: 0 }, to = +el.dataset.to, dec = +el.dataset.dec, pre = el.dataset.pre || "";
      const fmt = (n) => pre + n.toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec });
      tl.fromTo(v, { n: 0 }, { n: to, duration: o.d ?? 0.8, ease: "power2.out", onUpdate: () => (el.textContent = fmt(v.n)) }, o.t);
    },
    /* chip: the separate parts pop in apart, slide together into one package, the package outline closes round them and pulses */
    chip: (o) => {
      const c = q(o.s)[0], parts = [...c.querySelectorAll(".part")], pkg = c.querySelector(".pkg");
      parts.forEach((p, i) => {
        tl.set(p, { x: +p.dataset.dx, y: +p.dataset.dy }, o.t);
        tl.fromTo(p, { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(2)" }, o.t + 0.1 + i * 0.12);
        tl.to(p, { x: 0, y: 0, duration: 0.7, ease: "back.out(1.4)" }, o.tj + i * 0.06);
      });
      tl.fromTo(pkg, { opacity: 0, scale: 1.25 }, { opacity: 1, scale: 1, duration: 0.55, ease: "back.out(1.6)" }, o.tj + 0.3);
      tl.to(c, { scale: 1.05, duration: 0.16, ease: "power2.out" }, o.tj + 0.85);
      tl.to(c, { scale: 1, duration: 0.5, ease: "elastic.out(1, 0.5)" }, o.tj + 1.01);
    },
    /* ---- v2: measured on the references at 60 fps (.claude/skills/otis-kit-skill/refs/MOTION.md) ---- */
    /* camera: short (0.36 s), soft at both ends, then dead still. Never a drift. */
    cam2: (o) => tl.to(q(o.s), { x: o.x, y: o.y, scale: o.z, duration: o.d, ease: "sine.inOut", ...("rx" in o ? { rotationX: o.rx, rotationY: o.ry, transformPerspective: 1800 } : {}) }, o.t),
    /* a new window: hard cut, then the whole desktop settles 12% closer */
    settle: (o) => tl.fromTo(q(o.s), { scale: 1 }, { scale: 1.12, duration: o.d ?? 0.38, ease: o.e ?? "sine.out" }, o.t),
    mblur: (o) => { tl.fromTo(q(o.s), { filter: "blur(0px)" }, { filter: `blur(${o.b}px)`, duration: o.d * 0.4, ease: "sine.in", immediateRender: false }, o.t);
      tl.to(q(o.s), { filter: "blur(0px)", duration: o.d * 0.6, ease: "sine.out" }, o.t + o.d * 0.4); },
    /* the whole frame goes to mush under keys or a caption */
    veil: (o) => { tl.set(q(o.s), { opacity: 1 }, o.t);
      tl.fromTo(q(o.s), { backdropFilter: "blur(0px) brightness(1)" }, { backdropFilter: `blur(${o.b}px) brightness(${o.l})`, duration: 0.35, ease: "sine.out" }, o.t); },
    unveil: (o) => { tl.to(q(o.s), { backdropFilter: "blur(0px) brightness(1)", duration: 0.25, ease: "sine.in" }, o.t); tl.set(q(o.s), { opacity: 0 }, o.t + 0.25); },
    keyin: (o) => tl.fromTo(q(o.s), { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.22, ease: "power2.out" }, o.t),
    press: (o) => { tl.to(q(o.s), { scale: 0.93, duration: 0.07, ease: "sine.out" }, o.t); tl.to(q(o.s), { scale: 1, duration: 0.14, ease: "sine.out" }, o.t + 0.07);
      tl.fromTo(q(o.l), { opacity: 0 }, { opacity: 1, duration: 0.1, ease: "none" }, o.t); },
    /* icon row: the camera travels from one icon to the next, fast off the mark with a long tail */
    pan: (o) => { tl.to(q(o.s), { x: o.x, scale: o.z, duration: 0.7, ease: (p) => 1 - Math.pow(1 - Math.pow(p, 1.6), 4) }, o.t);
      if (o.b > 1) K.dblur({ s: o.s, t: o.t, d: 0.5, bx: o.b * 1.8, by: 0 }); },
    /* icon chain: the camera flies past floating icons. size = S / distance; travel between two icons is a logistic curve (fitted on top1 26.5-32.3) */
    chain: (o) => {
      const imgs = [...q(o.s)[0].children], n = imgs.length, v = { t: o.t };
      const L = (x) => 1 / (1 + Math.exp(-x / (x < 0 ? 0.105 : 0.145)));
      const X = [], Y = [];
      imgs.forEach((_, i) => { X[i] = i ? X[i - 1] + (i % 2 ? 558 : 495) : 0; Y[i] = i ? Y[i - 1] + (i % 2 ? -285 : 383) : 0; });
      const draw = () => {
        let c = 0, cx = 0, cy = 0;
        for (let i = 1; i < n; i++) { const p = L(v.t - o.ts[i] - 0.05); c += o.gap * p; cx += (X[i] - X[i - 1]) * p; cy += (Y[i] - Y[i - 1]) * p; }
        const first = (o.ts[1] ?? o.end) - o.t;
        if (first > 1.1) c -= 0.72 * (1 - L(v.t - o.t - Math.min(0.9, first * 0.4)));              /* a long first hold: it starts small and comes forward */
        const cur = o.ts.filter((t) => t + 0.05 <= v.t).length - 1;
        imgs.forEach((el, i) => {
          const d = 1 + i * o.gap - c, on = d > 0.16 && i <= Math.max(0, cur) + 2;
          gsap.set(el, on ? { opacity: 1, scale: 1 / d, x: (X[i] - cx) / d, y: (Y[i] - cy) / d } : { opacity: 0 });
        });
      };
      draw();
      tl.fromTo(v, { t: o.t }, { t: o.end, duration: o.end - o.t, ease: "none", onUpdate: draw }, o.t);
    },
    /* caption word (void / blur): a damped spring out of its mask. Overshoots 20%, comes back 4% under, settles. h = half a swing in seconds */
    spring: (o) => {
      const z = 0.456, wd = Math.PI / o.h, w = wd / Math.sqrt(1 - z * z), D = o.h * 4.2;
      const ease = (p) => { const t = p * D; return p >= 1 ? 1 : 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + ((z * w) / wd) * Math.sin(wd * t)); };
      tl.set(q(o.s), { opacity: 0 }, 0); tl.set(q(o.s), { opacity: 1 }, o.t);                     /* no tip of a waiting word peeks over the mask */
      tl.fromTo(q(o.s), { yPercent: 92 }, { yPercent: 0, duration: D, ease }, o.t);
    },
    /* caption word (gradient): fades up 24 px, no spring */
    soft: (o) => tl.fromTo(q(o.s), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.22, ease: "power2.out" }, o.t),
    /* the glow word lands at once; the rest of its line slides over to make room just before */
    glow: (o) => {
      tl.fromTo(q(o.s), { opacity: 0 }, { opacity: 1, duration: 0.07, ease: "none" }, o.t);
      const w = q(o.s)[0].parentNode, line = w.parentNode;
      if (w === line.lastElementChild && line.children.length > 1) {
        const dx = (w.offsetWidth + parseFloat(getComputedStyle(line).columnGap || 0)) / 2;
        tl.fromTo(line, { x: dx }, { x: 0, duration: 0.2, ease: "power2.inOut" }, Math.max(o.t0, o.t - 0.14));
      }
    },
    /* directional motion blur: an SVG filter per move */
    dblur: (o) => {
      const NS = "http://www.w3.org/2000/svg", id = "mb" + (OTIS.n = (OTIS.n || 0) + 1);
      let svg = root.querySelector("svg.mb"); if (!svg) { svg = document.createElementNS(NS, "svg"); svg.setAttribute("class", "mb"); svg.setAttribute("width", 0); svg.setAttribute("height", 0); svg.style.position = "absolute"; root.appendChild(svg); }
      const f = document.createElementNS(NS, "filter"), g = document.createElementNS(NS, "feGaussianBlur"); f.id = id; f.setAttribute("x", "-10%"); f.setAttribute("y", "-10%"); f.setAttribute("width", "120%"); f.setAttribute("height", "120%"); g.setAttribute("stdDeviation", "0 0"); f.appendChild(g); svg.appendChild(f);
      const v = { k: 0 }, put = () => g.setAttribute("stdDeviation", `${(o.bx * v.k).toFixed(2)} ${(o.by * v.k).toFixed(2)}`);
      tl.set(q(o.s), { filter: `url(#${id})` }, o.t);
      tl.to(v, { k: 1, duration: o.d * 0.45, ease: "sine.out", onUpdate: put }, o.t); tl.to(v, { k: 0, duration: o.d * 0.55, ease: "sine.in", onUpdate: put }, o.t + o.d * 0.45);
      tl.set(q(o.s), { filter: "none" }, o.t + o.d);
    },
  };
  ops.forEach((o) => K[o.k](o));
}
