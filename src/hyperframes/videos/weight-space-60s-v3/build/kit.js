/* Rate Limiter explained: shared runtime helpers (inlined into every section by build/assemble.py).
   Everything that changes every frame (particle titles, counters, buckets) is a pure function of the
   section time t, drawn from one proxy "clock" tween, so seeking anywhere renders the same frame. */
window.RL = window.RL || (function () {
  const BLUE = "#0A84FF";
  const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
  const lerp = (a, b, p) => a + (b - a) * p;
  const E = {
    lin: (p) => p,
    o2: (p) => 1 - (1 - p) * (1 - p),
    o3: (p) => 1 - Math.pow(1 - p, 3),
    o4: (p) => 1 - Math.pow(1 - p, 4),
    io2: (p) => (p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2),
    io3: (p) => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2),
    i2: (p) => p * p,
  };

  function rng(seed) {
    let s = (seed * 2654435761) >>> 0 || 1;
    return () => {
      s ^= s << 13; s >>>= 0;
      s ^= s >> 17;
      s ^= s << 5; s >>>= 0;
      return s / 4294967296;
    };
  }

  // keys: [[t, value, ease?], ...] -> value at time t (holds the ends)
  function keys(ks, t) {
    if (t <= ks[0][0]) return ks[0][1];
    for (let i = 1; i < ks.length; i++) {
      if (t < ks[i][0]) {
        const [t0, v0] = ks[i - 1];
        const [t1, v1, ease] = ks[i];
        return lerp(v0, v1, (E[ease || "io2"])((t - t0) / (t1 - t0)));
      }
    }
    return ks[ks.length - 1][1];
  }

  // ---- word cues from the section's whisper words -------------------------------------
  const norm = (w) => String(w).toLowerCase().replace(/[’']/g, "'").replace(/[^a-z0-9.']/g, "").replace(/\.$/, "");
  function cues(words, offset) {
    const toks = words.map((w) => ({ t: w.start + offset, e: w.end + offset, n: norm(w.text) }));
    function find(phrase, after) {
      const q = phrase.split(/\s+/).map(norm);
      for (let i = 0; i < toks.length; i++) {
        if (toks[i].t < (after || 0) - 0.001) continue;
        if (q.every((x, k) => toks[i + k] && toks[i + k].n === x)) return [toks[i].t, toks[i + q.length - 1].e];
      }
      throw new Error("cue not found: '" + phrase + "' after " + after);
    }
    const at = (phrase, after) => find(phrase, after)[0];
    at.end = (phrase, after) => find(phrase, after)[1];
    return at;
  }

  // ---- icons (24x24, stroke) ---------------------------------------------------------
  const P = {
    user: '<circle cx="12" cy="8" r="4"/><path d="M4.5 21c0-4.2 3.4-7 7.5-7s7.5 2.8 7.5 7"/>',
    shield: '<path d="M12 3l8 3v6c0 5-3.4 8.2-8 9-4.6-.8-8-4-8-9V6z"/><path d="M8.6 12.2l2.4 2.4 4.4-4.8"/>',
    lock: '<rect x="5" y="11" width="14" height="10" rx="2.2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    server: '<rect x="4" y="4" width="16" height="7" rx="1.8"/><rect x="4" y="13" width="16" height="7" rx="1.8"/><path d="M8 7.5h.01M8 16.5h.01"/>',
    db: '<ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v12c0 1.7 3.1 3 7 3s7-1.3 7-3V6"/><path d="M5 12c0 1.7 3.1 3 7 3s7-1.3 7-3"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/>',
    search: '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.4-4.4"/>',
    x: '<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>',
    check: '<path d="M5 12.5l4.5 4.5L19 7"/>',
    alert: '<path d="M12 4l9 16H3z"/><path d="M12 10v4.2M12 17.2h.01"/>',
    bolt: '<path d="M13 3L5 14h6l-1 7 8-11h-6z"/>',
    key: '<circle cx="8" cy="15" r="4"/><path d="M10.8 12.2L19 4M15.5 7.5l2.5 2.5"/>',
    globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.6 3.8 5.7 3.8 9s-1.2 6.4-3.8 9c-2.6-2.6-3.8-5.7-3.8-9S9.4 5.6 12 3z"/>',
    id: '<rect x="3" y="5" width="18" height="14" rx="2.2"/><circle cx="9" cy="11" r="2.2"/><path d="M6 16c.6-1.4 1.7-2 3-2s2.4.6 3 2M14.5 10h4M14.5 13.5h3"/>',
    layers: '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    code: '<path d="M8.5 7L3.5 12l5 5M15.5 7l5 5-5 5"/>',
    ff: '<path d="M4 6l7 6-7 6zM13 6l7 6-7 6z"/>',
    replay: '<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3"/><path d="M4.5 4.5v4h4"/>',
    drop: '<path d="M12 3.5c3 3.6 5.5 6.6 5.5 9.8a5.5 5.5 0 0 1-11 0c0-3.2 2.5-6.2 5.5-9.8z"/>',
    file: '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 15.5h5"/>',
    cpu: '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/>',
    question: '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.6 2.6 0 0 1 5 1c0 1.8-2.5 2.2-2.5 3.8M12 17.2h.01"/>',
    terminal: '<rect x="3" y="4" width="18" height="16" rx="2.2"/><path d="M7 9l3 3-3 3M12.5 15H17"/>',
    queue: '<rect x="3" y="9" width="4" height="6" rx="1"/><rect x="10" y="9" width="4" height="6" rx="1"/><rect x="17" y="9" width="4" height="6" rx="1"/>',
  };
  const svg = (name, sw) =>
    `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw || 2}" stroke-linecap="round" stroke-linejoin="round">${P[name] || ""}</svg>`;
  function icons(root) {
    root.querySelectorAll("[data-i]").forEach((el) => {
      el.insertAdjacentHTML("afterbegin", svg(el.getAttribute("data-i"), el.getAttribute("data-sw")));
    });
  }

  // ---- particle (dot-matrix) titles ----------------------------------------------------
  // add({ text, x, y, size, weight, step, r, seed, tIn, inDur, tOut, outDur, blue, align })
  function sample(o) {
    const c = document.createElement("canvas");
    const g = c.getContext("2d");
    const font = `${o.weight || 800} ${o.size}px ${o.font || "Inter"}`;
    g.font = font;
    if (o.ls != null) g.letterSpacing = o.ls + "px";
    const w = Math.ceil(g.measureText(o.text).width) + 24;
    const h = Math.ceil(o.size * 1.35);
    c.width = w; c.height = h;
    g.font = font;
    if (o.ls != null) g.letterSpacing = o.ls + "px";
    g.textBaseline = "middle";
    g.fillStyle = "#fff";
    g.fillText(o.text, 12, h / 2 + o.size * 0.04);
    const data = g.getImageData(0, 0, w, h).data;
    const pts = [];
    const st = o.step;
    for (let y = st / 2; y < h; y += st) {
      for (let x = st / 2; x < w; x += st) {
        if (data[(Math.floor(y) * w + Math.floor(x)) * 4 + 3] > 120) pts.push([x - w / 2, y - h / 2]);
      }
    }
    return { pts, w, h };
  }

  function Particles(canvas) {
    const ctx = canvas.getContext("2d");
    canvas.width = 1080; canvas.height = 1920;
    const titles = [];
    const extra = [];
    function add(o) {
      o = Object.assign({ weight: 800, step: 8, r: 2.7, seed: 7, inDur: 1.1, outDur: 0.8, blue: 0.1, dim: 0.22, spread: 1, drift: 1 }, o);
      const s = sample(o);
      const R = rng(o.seed);
      const ax = o.align === "left" ? o.x + s.w / 2 : o.x;
      const sx = (s.w * 0.45 + 160) * o.spread, sy = (o.size * 0.9 + 60) * o.spread;
      o.dots = s.pts.map(([px, py]) => {
        const k = R();
        return {
          x: ax + px, y: o.y + py,
          ox: (R() - 0.5) * 2 * sx, oy: (R() - 0.5) * 2 * sy,
          d: R() * 0.55 + ((px + s.w / 2) / s.w) * 0.25,
          vx: (110 + R() * 300) * o.drift, vy: (R() - 0.5) * 140,
          od: R(),
          c: k < o.blue ? BLUE : k < o.blue + o.dim ? "#6e6e6e" : "#dedede",
          ph: R() * 6.283,
          rr: o.r * (0.85 + R() * 0.3),
        };
      });
      titles.push(o);
      return o;
    }
    function draw(t) {
      ctx.clearRect(0, 0, 1080, 1920);
      for (const f of extra) f(ctx, t);
      for (const o of titles) {
        if (t < o.tIn) continue;
        if (o.tOut != null && t > o.tOut + o.outDur) continue;
        const ind = o.inDur;
        for (const d of o.dots) {
          const p = clamp01((t - o.tIn - d.d * ind * 0.45) / (ind * 0.55));
          if (p <= 0) continue;
          const e = E.o4(p);
          let x = d.x + d.ox * (1 - e), y = d.y + d.oy * (1 - e);
          let a = Math.min(1, p * 1.6) * (0.8 + 0.2 * Math.sin(t * 3.2 + d.ph));
          let r = d.rr * (1 + (1 - e) * 0.9);
          if (o.tOut != null && t > o.tOut) {
            const q = clamp01((t - o.tOut - d.od * o.outDur * 0.4) / (o.outDur * 0.6));
            const qe = q * q;
            x += d.vx * qe; y += d.vy * qe;
            a *= 1 - q;
          }
          if (a <= 0.01) continue;
          ctx.globalAlpha = a;
          ctx.fillStyle = d.c;
          ctx.beginPath();
          ctx.arc(x, y, r, 0, 6.2832);
          ctx.fill();
        }
      }
      ctx.globalAlpha = 1;
    }
    return { add, draw, ctx, extra };
  }

  // ---- scene: one clock drives every per-frame binding ----------------------------------
  function scene(D) {
    const binds = [];
    return {
      bind(fn) { binds.push(fn); },
      text(el, ks, fmt) { binds.push((t) => { el.textContent = fmt(keys(ks, t)); }); },
      attach(tl) {
        const clock = { t: 0 };
        const run = () => { for (const f of binds) f(clock.t); };
        tl.fromTo(clock, { t: 0 }, { t: D, duration: D, ease: "none", onUpdate: run, immediateRender: false }, 0);
        run();
      },
    };
  }

  // a request dot travelling a straight hop: fades in at a, out at b
  function hop(tl, el, a, b, t, dur, ease) {
    tl.fromTo(el, { x: a[0], y: a[1], opacity: 0 }, { x: b[0], y: b[1], duration: dur, ease: ease || "power1.inOut", immediateRender: false }, t);
    tl.to(el, { opacity: 1, duration: Math.min(0.08, dur / 4) }, t);
    tl.to(el, { opacity: 0, duration: Math.min(0.1, dur / 4) }, t + dur - Math.min(0.1, dur / 4));
  }

  // tokens bucket on a canvas: outline + up to `cap` balls (fraction = pie)
  function bucket(ctx, o, tokens, alpha) {
    const { cx, top, wTop, wBot, h } = o;
    ctx.save();
    ctx.globalAlpha = alpha == null ? 1 : alpha;
    ctx.strokeStyle = "#e8e8e8";
    ctx.lineWidth = 4;
    ctx.lineJoin = "round";
    ctx.beginPath();
    ctx.moveTo(cx - wTop / 2 - 10, top); ctx.lineTo(cx + wTop / 2 + 10, top);
    ctx.stroke();
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(cx - wTop / 2, top);
    ctx.lineTo(cx - wBot / 2, top + h - 14);
    ctx.quadraticCurveTo(cx - wBot / 2 + 1, top + h, cx - wBot / 2 + 16, top + h);
    ctx.lineTo(cx + wBot / 2 - 16, top + h);
    ctx.quadraticCurveTo(cx + wBot / 2 - 1, top + h, cx + wBot / 2, top + h - 14);
    ctx.lineTo(cx + wTop / 2, top);
    ctx.stroke();
    if (o.handle !== false) {
      ctx.setLineDash([2, 10]);
      ctx.lineCap = "round";
      ctx.strokeStyle = "#5a5a5a";
      ctx.beginPath();
      ctx.ellipse(cx, top, wTop / 2 - 8, h * 0.33, 0, Math.PI, 2 * Math.PI);
      ctx.stroke();
    }
    if (o.maxLine) {
      ctx.setLineDash([7, 8]);
      ctx.strokeStyle = "#8a8a8a";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(cx - wTop / 2 + 8, top + 22); ctx.lineTo(cx + wTop / 2 - 8, top + 22);
      ctx.stroke();
    }
    ctx.setLineDash([]);
    // balls, bottom-up rows
    const br = o.ball || 12, pitch = br * 2 + 5;
    const n = Math.max(0, tokens);
    let left = n;
    let row = 0;
    ctx.fillStyle = o.ballColor || "#f2f2f2";
    while (left > 0 && row < 40) {
      const y = top + h - 12 - br - row * pitch;
      const fr = (top + h - y) / h;
      const wAt = wBot + (wTop - wBot) * fr - 30;
      const per = Math.max(1, Math.floor(wAt / pitch));
      const cnt = Math.min(per, Math.ceil(left));
      const x0 = cx - ((per - 1) * pitch) / 2;
      for (let i = 0; i < cnt; i++) {
        const v = Math.min(1, left - i);
        const x = x0 + i * pitch;
        ctx.beginPath();
        if (v >= 0.999) ctx.arc(x, y, br, 0, 6.2832);
        else { ctx.moveTo(x, y); ctx.arc(x, y, br, -Math.PI / 2, -Math.PI / 2 + v * 6.2832); ctx.closePath(); }
        ctx.fill();
      }
      left -= cnt;
      row++;
    }
    ctx.restore();
  }

  // point on a parabola-like arc from a to b peaking `lift` px above the higher end
  function arc(a, b, p, lift) {
    const x = lerp(a[0], b[0], p);
    const y = lerp(a[1], b[1], p) - Math.sin(Math.PI * p) * lift;
    return [x, y];
  }

  // request dots flying straight hops on the canvas: [{ a:[x,y], b:[x,y], t, d, c? }]
  function flights(list) {
    return (ctx, t) => {
      for (const f of list) {
        const p = (t - f.t) / f.d;
        if (p < 0 || p > 1) continue;
        const e = f.ease ? E[f.ease](p) : p;
        const x = lerp(f.a[0], f.b[0], e), y = lerp(f.a[1], f.b[1], e);
        ctx.globalAlpha = Math.min(1, p * 8, (1 - p) * (f.hold ? 1e9 : 8));
        ctx.fillStyle = f.c || BLUE;
        ctx.shadowColor = f.c || BLUE;
        ctx.shadowBlur = 16;
        ctx.beginPath();
        ctx.arc(x, y, f.r || 8, 0, 6.2832);
        ctx.fill();
        ctx.shadowBlur = 0;
      }
      ctx.globalAlpha = 1;
    };
  }
  // dotted connector on the canvas
  function dotline(ctx, a, b, alpha, color, gap) {
    if (alpha <= 0) return;
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const n = Math.max(1, Math.floor(L / (gap || 13)));
    ctx.globalAlpha = alpha;
    ctx.fillStyle = color || "#3c3c3c";
    for (let i = 0; i <= n; i++) {
      ctx.beginPath();
      ctx.arc(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n), 1.9, 0, 6.2832);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
  }
  // 0..1 visibility window with fades
  const win = (t, a, b, fi, fo) => Math.min(clamp01((t - a) / (fi || 0.3)), clamp01((b - t) / (fo || 0.3)));

  return { BLUE, E, rng, keys, cues, icons, svg, Particles, scene, hop, bucket, arc, clamp01, lerp, flights, dotline, win };
})();
