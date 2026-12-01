/* paper kit runtime. assemble.py emits the DOM and a list of ops; this turns ops into tweens on one paused, seek-safe timeline.
   op = {k: kind, s: selector (inside root), t: seconds in this section, ...}. Phrase cards have no ops: they hard-cut, like the reference. */
function PAPER(root, tl, ops) {
  const q = (s) => root.querySelectorAll(s);
  const K = {
    rise: (o) => tl.fromTo(q(o.s), { opacity: 0, y: o.y ?? 28 }, { opacity: 1, y: 0, duration: o.d ?? 0.45, ease: "power3.out", stagger: o.st ?? 0 }, o.t),
    pop: (o) => tl.fromTo(q(o.s), { opacity: 0, scale: 0.55 }, { opacity: 1, scale: 1, duration: o.d ?? 0.4, ease: "back.out(2)", stagger: o.st ?? 0 }, o.t),
    fade: (o) => tl.fromTo(q(o.s), { opacity: o.from ?? 0 }, { opacity: o.to ?? 1, duration: o.d ?? 0.3, ease: "power1.inOut" }, o.t),
    to: (o) => tl.to(q(o.s), { ...o.v, duration: o.d ?? 0.3, ease: "power1.inOut" }, o.t),
    out: (o) => tl.to(q(o.s), { opacity: 0, duration: o.d ?? 0.25, ease: "power1.in" }, o.t),
    // camera: the recording and its spotlight layer take the same transform (both have their origin at the frame's top-left)
    cam: (o) => tl.to(q(o.s), { x: o.x, y: o.y, scale: o.z, duration: o.d ?? 0.7, ease: o.e ?? "power3.inOut" }, o.t),
    camset: (o) => tl.set(q(o.s), { x: o.x, y: o.y, scale: o.z }, o.t),
    push: (o) => tl.fromTo(q(o.s), { scale: 1 }, { scale: o.z ?? 1.06, duration: o.d, ease: "none" }, o.t),
    bars: (o) => tl.fromTo(q(o.s), { scaleY: 0 }, { scaleY: 1, duration: 0.5, ease: "power3.out", stagger: 0.045 }, o.t),
    words: (o) => tl.fromTo(q(o.s), { opacity: 0, y: 14, filter: "blur(16px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.42, ease: "power2.out", stagger: o.st ?? 0.09 }, o.t),
    // terminal typing: reveal data-full a character at a time (seek-safe: the text is a pure function of the tween's progress)
    type: (o) => {
      const el = q(o.s)[0], full = el.dataset.full || "", v = { n: 0 };
      const put = () => { el.textContent = full.slice(0, Math.round(v.n)); };
      tl.fromTo(v, { n: 0 }, { n: full.length, duration: o.d ?? 1, ease: "none", onUpdate: put }, o.t); put();
    },
    count: (o) => {
      const el = q(o.s)[0], v = { n: o.from ?? 0 }, f = new Intl.NumberFormat("en-US", { maximumFractionDigits: o.dp ?? 0, minimumFractionDigits: o.dp ?? 0 });
      const put = () => { el.textContent = (o.pre ?? "") + f.format(v.n) + (o.suf ?? ""); };
      tl.fromTo(v, { n: o.from ?? 0 }, { n: o.to, duration: o.d ?? 1.1, ease: "power2.out", onUpdate: put }, o.t); put();
    },
  };
  ops.forEach((o) => K[o.k](o));
}
