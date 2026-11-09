/* Cutaway kit (src/hyperframes/kits/cutaway): the flat-2D science look studied frame by frame from Cleo Abram's
   "What If You Just Keep Digging?" (spec + palette: input/google-geothermal-long/style.md). Inlined after story.js as
   @CUT_JS by build/assemble.py; it adds shot types to STORY through window.STORY_EXT. Every motion is a tween on the
   section timeline (seek-safe); every "random" layout comes from a seeded RNG.

   xsec   the cutaway world: sky + surface (grass|desert) + wavy textured strata, positioned in km (pxkm px per km).
          cam [{at, km, x, z, dur, ease}]  camera centre (world km / px x) and zoom; first key = the opening frame
          layers [{to, c, tex: dots|dash|peb, band}]  objs [{art|img, x, km, w, at, out, flip}]  (art: datacenter rig plant house tree)
          bores [{id, x, to, turn:{dir, len, r}, w, at, dur, pod: pill|bit|none, until}]  a drilled hole that draws down and turns
          flow [{bore, dir: in|out, c, n, at, until, loops}]  dots riding a bore     cracks {a, b, n, at, dur}  jagged fractures between laterals
          xflow {a, b, n, at, until, loops}  water crossing the cracks, cold blue -> hot orange     glow [{x, km, rx, ry, c, at, to}]
          labs [{x, km, big, small, name, sub, at, out, dot}]  number stacks     brk [{x, from, to, text, sub, at}]  depth brackets
          list {x, items:[{km, text, at}]}  leader line with lime nodes     gauge {max, unit, keys:[{at, d, temp, dur}]}  HUD tube
          fl [{side: l|r, at, out}]  cartoon flames at the frame edge
   planet the flat Earth on space: {cx, cy, r, photo:{img, out}, rays:{at, n, until}, labs:[{text, at, y}], stat:{big, small, x, y, at}, cam:[{at, z, x, y, dur}]}
   lava   chapter card: {text, img}  huge condensed caps filled with a real lava photo, on black
   blue   blue explainer stage: {prop:{art|img, w}, nums:[{big, small, x, y, at}], aim: true|{at} (four sketch arrows at the prop)}
   news   headline card: {bg, cat, head (<b>..</b> = lime highlight), by, at}
   paper  paper desk: {wins:[{img, x, y, w, h, at}], quote:{text (<b> = lime highlight), src, at, hlAt}, pill:{text, x, y, at}}
   cbars  bars on charcoal: {title, unit, max, items:[{lab, v, c, at, hi}]}
   graph  graph paper: {photo:{img, cap, x, y, w, h, at}, title:{text, at}, chart:{pts:[[label, v, at?]], unit, max, at, dur, c}, notes:[{text, x, y, at, cls}], circles:[{x, y, r, at}]}
   endcard {credits:[[role, name]]}  the closing card
   stack  layer slabs on a dark grid: {layers:[{label, sub, h, c1, c2, bg, glow, at}], x, w, gap, title}
   dots   cells lighting up on charcoal: {title, rows:[{lab, n, lit, start, cols, c, at, dur, val, unit, ring, round}], cell, gap}
   any shot (story extras hook): meme [{img, x, y, w, rot, at, out, cap, from, logo, lay: r|c, cut}]  pics [{img, x, y, w, h, at, out, rot, cap, pos, zoom}]
   sys    one architecture world the camera travels through, sized to the stage (portrait ok): {nodes:[{id, img, label, sub, x, y}], edges:[{a, b, at}], cam:[{at, x, y, z, dur}],
          dim {at} (all but lit go dark), lit [{id, at}], all {at} (everything back on), pk [{e: "a>b", at, dur, c, rev, stop}] packets, wl [{text, x, y, at, out, cls, now, rot}] world labels,
          bucket {x, y, w, label, tokens, wins:[{at, out}], take:[{at}], refill:[{at}], empty {at, dur}}, veil [{at, out, now}], clock {x, y, r, from}, title {text, wins:[{at, out}]}, clips [{src, at, dur, x, y, w, cap}] silent meme clips (assemble.py makes the <video>s)
   map    flat world map (window.GEO_WORLD): {hi:[{iso, at, c}], pins:[{lon, lat, big, small, name, at, out, dx, dy}], total:{big, small, x, y, at}, cam:[{at, lon, lat, z, dur}]}  */
window.STORY_EXT = window.STORY_EXT || function (A) {
  const { tl, mk, px, ir, root, stage, D } = A;
  const NS = "http://www.w3.org/2000/svg", W = +root.getAttribute("data-width") || 1920, H = +root.getAttribute("data-height") || 1080;
  // window.CUT_ACCENT / CUT_COLD (set by build/section.py) mirror the stage's --accent; unset = the originals
  const LIME = window.CUT_ACCENT || "#C9FF0B", INK = "#1d1915", COLD = window.CUT_COLD || "#4FC3FF";
  let uidN = 0;
  const uid = (p) => `${root.id}-${p}${++uidN}`;
  const sv = (tag, at, parent) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (parent) parent.appendChild(e); return e; };
  const rng = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const shade = (hex, f) => {  // f < 0 darker, f > 0 lighter
    const n = parseInt(hex.slice(1), 16), c = [n >> 16, (n >> 8) & 255, n & 255].map((v) => Math.round(f < 0 ? v * (1 + f) : v + (255 - v) * f));
    return "#" + c.map((v) => v.toString(16).padStart(2, "0")).join("");
  };
  const mix = (a, b, f) => { const p = (h) => [1, 3, 5].map((i) => parseInt(h.substr(i, 2), 16)); const x = p(a), y = p(b); return "rgb(" + x.map((v, i) => Math.round(v + (y[i] - v) * f)).join(",") + ")"; };
  const fmt = (v, dec) => (dec ? v.toFixed(dec) : Math.round(v).toString()).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  const defaults = (s, push) => { if (s.whip == null) s.whip = false; if (!s.push) s.push = push || [1, 1.04]; };
  const popIn = (el, t, rot) => (gsap.set(el, { opacity: 0 }), tl.fromTo(el, { opacity: 0, scale: 0.5, rotate: (rot || 0) - 6 }, Object.assign({ opacity: 1, scale: 1, rotate: rot || 0, duration: 0.36, ease: "back.out(1.7)" }, ir), t));
  const hide = (el, t, s) => { if (t != null && t < s.end) tl.to(el, { opacity: 0, duration: 0.2, ease: "power1.in" }, t); };
  const count = (el, from, to, t, d, fmtFn) => { const o = { v: from }; el.textContent = fmtFn(from); tl.to(o, Object.assign({ v: to, duration: d, ease: "power2.out", onUpdate: () => { el.textContent = fmtFn(o.v); } }, ir), t); };
  const drawOn = (path, t, d, ease) => { path.setAttribute("pathLength", "1"); path.style.strokeDasharray = "1 1"; path.style.strokeDashoffset = "1"; tl.to(path, Object.assign({ strokeDashoffset: 0, duration: d, ease: ease || "power2.inOut" }, ir), t); };
  const smooth = (pts) => {  // polyline -> smooth path through midpoints
    let d = `M ${pts[0][0]} ${pts[0][1]}`;
    for (let i = 1; i < pts.length - 1; i++) d += ` Q ${pts[i][0]} ${pts[i][1]} ${(pts[i][0] + pts[i + 1][0]) / 2} ${(pts[i][1] + pts[i + 1][1]) / 2}`;
    const z = pts[pts.length - 1]; return d + ` L ${z[0]} ${z[1]}`;
  };
  const sample = (path, n) => {  // measure once at build time; callbacks only interpolate (seek-safe, cold-worker safe)
    const len = path.getTotalLength(), pts = [];
    for (let i = 0; i <= n; i++) { const q = path.getPointAtLength((len * i) / n); pts.push([q.x, q.y]); }
    return (f) => { const u = Math.max(0, Math.min(1, f)) * n, i = Math.min(n - 1, Math.floor(u)), e = u - i; return { x: pts[i][0] + (pts[i + 1][0] - pts[i][0]) * e, y: pts[i][1] + (pts[i + 1][1] - pts[i][1]) * e }; };
  };
  const wave = (y0, amp, seed, step) => {
    const r = rng(seed * 977 + 13), p = [r() * 6.3, r() * 6.3, r() * 6.3], out = [];
    for (let x = -700; x <= W + 700; x += step || 40) out.push([x, y0 + amp * (0.62 * Math.sin(x / 190 + p[0]) + 0.28 * Math.sin(x / 71 + p[1]) + 0.1 * Math.sin(x / 23 + p[2]))]);
    return out;
  };

  // ---- flat art (dark outlines, flat fills): [viewBox w, h, svg]
  const ART = {
    datacenter: [620, 250, `<g stroke="${INK}" stroke-width="6" stroke-linejoin="round">
      <rect x="18" y="86" width="584" height="160" rx="6" fill="#DDE4EB"/><rect x="18" y="72" width="584" height="22" fill="#A7B4C2"/>
      <rect x="40" y="128" width="540" height="30" fill="#6FB2EA"/><rect x="40" y="176" width="540" height="22" fill="#C3CED9"/>
      <rect x="282" y="204" width="56" height="42" fill="#8C99A7"/>
      ${[0, 1, 2, 3, 4, 5].map((i) => `<rect x="${44 + i * 92}" y="34" width="70" height="40" rx="4" fill="#C3CED9"/><circle cx="${79 + i * 92}" cy="54" r="13" fill="#8C99A7"/>`).join("")}</g>
      <g fill="#fff" opacity=".55">${[0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => `<rect x="${54 + i * 60}" y="134" width="30" height="8" rx="3"/>`).join("")}</g>`],
    rig: [240, 470, `<g stroke="${INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" fill="none">
      <path d="M58 404 L108 40 M182 404 L132 40 M108 40 H132"/>
      <path d="M66 340 L174 300 M74 280 L168 250 M82 220 L160 196 M90 160 L152 142 M98 104 L146 90 M174 340 L66 300 M168 280 L74 250 M160 220 L82 196 M152 160 L90 142" stroke-width="5"/></g>
      <g stroke="#E8732C" stroke-width="3" fill="none" stroke-linecap="round"><path d="M58 404 L108 40 M182 404 L132 40"/></g>
      <g stroke="${INK}" stroke-width="6" stroke-linejoin="round"><rect x="96" y="22" width="48" height="26" rx="3" fill="#E8732C"/>
      <rect x="18" y="400" width="204" height="30" rx="4" fill="#E8732C"/><rect x="156" y="356" width="72" height="46" rx="4" fill="#DDE4EB"/>
      <rect x="168" y="368" width="22" height="16" fill="#6FB2EA" stroke-width="4"/><rect x="40" y="430" width="16" height="36" fill="#8C99A7"/><rect x="184" y="430" width="16" height="36" fill="#8C99A7"/></g>
      <path d="M120 48 V400" stroke="${INK}" stroke-width="4"/>`],
    plant: [560, 260, `<g stroke="${INK}" stroke-width="6" stroke-linejoin="round">
      <rect x="20" y="120" width="190" height="136" rx="6" fill="#DDE4EB"/><path d="M20 120 L115 72 L210 120 Z" fill="#A7B4C2"/>
      <rect x="250" y="96" width="290" height="30" fill="#A7B4C2"/>${[0, 1, 2, 3, 4].map((i) => `<circle cx="${280 + i * 58}" cy="111" r="17" fill="#8C99A7"/>`).join("")}
      ${[0, 1, 2, 3].map((i) => `<rect x="${262 + i * 82}" y="126" width="14" height="130" fill="#8C99A7"/>`).join("")}
      <rect x="60" y="176" width="110" height="80" fill="#6FB2EA"/><path d="M210 210 H262" fill="none" stroke-width="12"/></g>`],
    house: [220, 200, `<g stroke="${INK}" stroke-width="6" stroke-linejoin="round"><rect x="30" y="90" width="160" height="106" fill="#F4E6CF"/>
      <path d="M14 98 L110 20 L206 98 Z" fill="#D9573C"/><rect x="92" y="130" width="40" height="66" fill="#8C5A3C"/><rect x="146" y="116" width="30" height="30" fill="#6FB2EA"/><rect x="44" y="116" width="30" height="30" fill="#6FB2EA"/></g>`],
    tree: [200, 260, `<rect x="88" y="150" width="24" height="108" rx="6" fill="#7A4A2A"/><path d="M100 196 L72 164 M100 214 L130 178" stroke="#7A4A2A" stroke-width="10" stroke-linecap="round"/>
      <circle cx="100" cy="92" r="64" fill="#4EA83F"/><circle cx="58" cy="128" r="44" fill="#4EA83F"/><circle cx="144" cy="126" r="46" fill="#4EA83F"/>
      <circle cx="122" cy="118" r="40" fill="#3F9235"/><circle cx="84" cy="70" r="34" fill="#66C04F"/><circle cx="52" cy="122" r="22" fill="#66C04F"/>`],
    oven: [300, 300, `<g stroke="${INK}" stroke-width="7" stroke-linejoin="round"><rect x="14" y="14" width="272" height="272" rx="18" fill="#DDE4EB"/>
      <rect x="14" y="14" width="272" height="56" rx="18" fill="#A7B4C2"/><rect x="44" y="96" width="212" height="160" rx="12" fill="#2B2420"/>
      <rect x="64" y="116" width="172" height="120" rx="8" fill="#FF8A1E" opacity=".9"/>${[0, 1, 2, 3].map((i) => `<circle cx="${60 + i * 60}" cy="42" r="13" fill="#fff"/>`).join("")}</g>`],
    solar: [260, 170, `<g stroke="${INK}" stroke-width="6" stroke-linejoin="round"><path d="M126 120 V166 M80 166 H172" fill="none"/>
      <path d="M20 112 L60 20 H240 L200 112 Z" fill="#2F5BFF"/><path d="M50 66 H220 M100 20 L80 112 M150 20 L130 112 M196 20 L174 112" fill="none" stroke-width="4" stroke="#9FC2FF"/></g>`],
    windmill: [200, 420, `<g stroke="${INK}" stroke-width="6" stroke-linejoin="round"><path d="M92 120 L84 416 H116 L108 120 Z" fill="#F2F5F8"/>
      <path d="M100 110 L96 14 L108 14 Z M100 110 L182 158 L176 168 Z M100 110 L18 158 L24 168 Z" fill="#F2F5F8"/><circle cx="100" cy="110" r="14" fill="#A7B4C2"/></g>`],
    battery: [300, 180, `<g stroke="${INK}" stroke-width="7" stroke-linejoin="round"><rect x="14" y="20" width="250" height="146" rx="18" fill="#DDE4EB"/><rect x="264" y="66" width="22" height="54" rx="6" fill="#A7B4C2"/>
      <rect x="34" y="40" width="64" height="106" rx="8" fill="${LIME}"/><rect x="108" y="40" width="64" height="106" rx="8" fill="${LIME}"/><rect x="182" y="40" width="62" height="106" rx="8" fill="#DDE4EB" stroke-dasharray="10 8"/></g>`],
    tower: [320, 330, `<g stroke="${INK}" stroke-width="7" stroke-linejoin="round"><path d="M70 320 Q110 200 86 60 H234 Q210 200 250 320 Z" fill="#DDE4EB"/>
      <path d="M86 60 H234" fill="none"/><path d="M80 150 Q160 166 240 150" fill="none" stroke-width="4" stroke="#A7B4C2"/></g>
      <g fill="#fff" stroke="${INK}" stroke-width="5"><circle cx="130" cy="40" r="26"/><circle cx="170" cy="26" r="30"/><circle cx="206" cy="42" r="22"/></g>`],
    traffic: [200, 440, `<g stroke="${INK}" stroke-width="8" stroke-linejoin="round"><rect x="92" y="330" width="16" height="106" fill="#8C99A7"/><rect x="30" y="10" width="140" height="330" rx="26" fill="#2B2B2B"/>
      <circle cx="100" cy="72" r="38" fill="#E2502A"/><circle cx="100" cy="175" r="38" fill="#FFB21A"/><circle cx="100" cy="278" r="38" fill="#7CD33B"/></g>`],
    shrub: [120, 60, `<ellipse cx="60" cy="40" rx="54" ry="22" fill="#8C9A55"/><ellipse cx="40" cy="30" rx="28" ry="18" fill="#A3B266"/><ellipse cx="78" cy="32" rx="24" ry="16" fill="#7B8A48"/>`],
  };
  const art = (name, w, flip) => {
    const [vw, vh, g] = ART[name], h = (w * vh) / vw;
    const d = mk("ca-art", `<svg viewBox="0 0 ${vw} ${vh}" width="${w}" height="${h}"${flip ? ' style="transform:scaleX(-1)"' : ""}>${g}</svg>`);
    return [d, h];
  };

  // ---- the cutaway world
  const DEF_LAYERS = [
    { to: 0.12, c: "#7A4A2C", tex: "peb" },
    { to: 0.7, c: "#874336", tex: "dash", band: true },
    { to: 1.4, c: "#9C5A3A", tex: "dots", band: true },
    { to: 2.1, c: "#BD7042", tex: "dash", band: true },
    { to: 3.0, c: "#C9542E", tex: "dots", band: true, hot: true },
    { to: 4.2, c: "#E2502A", tex: "dots", hot: true },
  ];
  function xsec(cam, s) {
    defaults(s, [1, 1]);
    const SKY = s.sky == null ? 640 : s.sky, K = s.pxkm || 900, Ls = s.layers || DEF_LAYERS;
    const Hw = SKY + Ls[Ls.length - 1].to * K + 600, Y = (km) => SKY + km * K;
    const view = mk("ca-xv"); cam.appendChild(view); view.setAttribute("data-layout-allow-overflow", "");
    const world = mk("ca-xw", null, { width: W + "px", height: Hw + "px" }); view.appendChild(world); world.setAttribute("data-layout-allow-overflow", "");
    const svg = sv("svg", { width: W, height: Hw, viewBox: `0 0 ${W} ${Hw}`, class: "ca-xs", overflow: "visible" }); world.appendChild(svg);
    const defs = sv("defs", {}, svg), skyId = uid("sky");
    const lg = sv("linearGradient", { id: skyId, x1: 0, y1: 0, x2: 0, y2: 1, gradientUnits: "userSpaceOnUse" }, defs); lg.setAttribute("y1", 0); lg.setAttribute("y2", SKY);
    sv("stop", { offset: 0, "stop-color": s.desert ? "#4E9BE3" : "#4FA3EA" }, lg); sv("stop", { offset: 1, "stop-color": s.desert ? "#BFE0F5" : "#A9D8F8" }, lg);
    sv("rect", { x: -700, y: -1600, width: W + 1400, height: SKY + 1640, fill: `url(#${skyId})` }, svg);
    const r = rng(s.seed || 7);
    for (let i = 0; i < (s.clouds == null ? 4 : s.clouds); i++) {  // flat clouds, drifting
      const g = sv("g", { fill: "#fff", opacity: 0.92 }, svg), cx = 160 + r() * 1600, cy = SKY * (0.18 + r() * 0.4), k = 0.7 + r() * 0.7;
      [[0, 0, 46], [44, -16, 56], [96, 0, 44], [48, 14, 40]].forEach(([dx, dy, rr]) => sv("circle", { cx: cx + dx * k, cy: cy + dy * k, r: rr * k }, g));
      sv("rect", { x: cx - 10 * k, y: cy, width: 120 * k, height: 38 * k, rx: 18 * k }, g);
      tl.fromTo(g, { x: 0 }, Object.assign({ x: 60 + r() * 60, duration: Math.max(0.1, s.end - s.t), ease: "none" }, ir), s.t);
    }
    if (s.night) {  // day -> night: a dark sky fades over the blue, stars and a moon come out (the art keeps its lit windows)
      const n = sv("g", { opacity: 0 }, svg), rn = rng(77);
      sv("rect", { x: -700, y: -1600, width: W + 1400, height: SKY + 1600, fill: "#0D1B3E" }, n);
      for (let i = 0; i < 60; i++) sv("circle", { cx: rn() * W, cy: rn() * SKY * 0.8, r: 1 + rn() * 2.2, fill: "#fff", opacity: 0.4 + rn() * 0.6 }, n);
      sv("circle", { cx: 1560, cy: SKY * 0.28, r: 46, fill: "#F4F1DE" }, n); sv("circle", { cx: 1582, cy: SKY * 0.25, r: 40, fill: "#0D1B3E" }, n);
      tl.to(n, Object.assign({ opacity: 1, duration: s.night.dur || 1.2, ease: "power1.inOut" }, ir), s.night.at);
    }
    if (s.desert) {  // Nevada/Utah: far mesas on the horizon
      [["#C98A5E", 0.86, 120], ["#B9764E", 0.93, 70]].forEach(([c, f, amp], i) => {
        const pts = wave(SKY - amp, amp * 0.55, 31 + i, 60).map(([x, y]) => [x, Math.min(SKY, y)]);
        sv("path", { d: smooth(pts) + ` L ${W + 700} ${SKY + 10} L -700 ${SKY + 10} Z`, fill: c, opacity: f }, svg);
      });
    }
    // strata: each polygon from its wavy top edge to the world bottom, painted top to bottom
    Ls.forEach((L, i) => {
      const top = i === 0 ? 0 : Ls[i - 1].to, y0 = Y(top), y1 = Y(L.to), edge = i === 0 ? wave(y0, 5, 3, 30) : wave(y0, 22, 11 + i);
      sv("path", { d: smooth(edge) + ` L ${W + 700} ${Hw} L -700 ${Hw} Z`, fill: L.c }, svg);
      if (i > 0) sv("path", { d: smooth(edge), fill: "none", stroke: shade(L.c, -0.28), "stroke-width": 5 }, svg);
      if (L.band) {  // the darker streak inside a layer
        const a = wave(y0 + (y1 - y0) * 0.38, 26, 50 + i), b = wave(y0 + (y1 - y0) * 0.62, 30, 70 + i).reverse();
        sv("path", { d: smooth(a) + " " + smooth(b).replace(/^M/, "L") + " Z", fill: shade(L.c, -0.14) }, svg);
      }
      const rr = rng(100 + i), n = Math.round(((y1 - y0) * W) / (L.tex === "peb" ? 2600 : 3800)), g = sv("g", {}, svg);
      for (let k = 0; k < n; k++) {
        const x = rr() * W, y = y0 + 26 + rr() * Math.max(1, y1 - y0 - 52);
        if (L.tex === "dash") sv("line", { x1: x, y1: y, x2: x + 12 + rr() * 22, y2: y + (rr() - 0.5) * 3, stroke: shade(L.c, rr() < 0.5 ? -0.16 : 0.1), "stroke-width": 5, "stroke-linecap": "round", opacity: 0.8 }, g);
        else if (L.tex === "peb") sv("ellipse", { cx: x, cy: y, rx: 5 + rr() * 9, ry: 4 + rr() * 6, fill: shade(L.c, 0.14), stroke: shade(L.c, -0.32), "stroke-width": 2 }, g);
        else sv("circle", { cx: x, cy: y, r: 2 + rr() * 4, fill: shade(L.c, rr() < 0.6 ? -0.2 : 0.12), opacity: 0.75 }, g);
      }
      if (L.hot) {  // red hairline cracks near the hot layers
        const rc = rng(300 + i);
        for (let k = 0; k < 7; k++) {
          let x = rc() * W, y = y0 + 20 + rc() * (y1 - y0) * 0.5, d = `M ${x} ${y}`;
          for (let j = 0; j < 4; j++) { x += (rc() - 0.5) * 50; y += 18 + rc() * 26; d += ` L ${x} ${y}`; }
          sv("path", { d, fill: "none", stroke: "#FF4A2A", "stroke-width": 3, opacity: 0.7, "stroke-linecap": "round" }, svg);
        }
      }
    });
    // surface band (grass or desert sand) over the first edge
    const top = wave(SKY - 18, 4, 5, 30);
    sv("path", { d: smooth(top) + ` L ${W + 700} ${SKY + 10} L -700 ${SKY + 10} Z`, fill: s.desert ? "#E7C38C" : "#A6D83A" }, svg);
    sv("path", { d: smooth(wave(SKY + 4, 4, 9, 30)), fill: "none", stroke: s.desert ? "#C4955E" : "#78AE2A", "stroke-width": 10 }, svg);
    const grain = sv("image", { href: "assets/img/grain.png", x: -700, y: SKY, width: W + 1400, height: Hw - SKY, preserveAspectRatio: "none", opacity: 0.18, style: "mix-blend-mode:overlay" }, svg);
    grain.setAttribute("data-layout-ignore", "");
    // scenery
    const rs = rng((s.seed || 7) + 40);
    const scen = s.desert ? (s.scenery == null ? 9 : s.scenery) : (s.scenery == null ? 6 : s.scenery);
    for (let i = 0; i < scen; i++) {
      const x = 80 + rs() * 1760, [d, h] = art(s.desert ? "shrub" : "tree", s.desert ? 70 + rs() * 50 : 150 + rs() * 90);
      Object.assign(d.style, { left: x + "px", top: Y(0) - h + 6 + "px" }); world.appendChild(d);
    }
    // objects on/in the ground
    (s.objs || []).forEach((o) => {
      let d, h;
      if (o.img) { d = mk("ca-art ca-img", `<img src="${o.img}" style="width:${o.w}px">`); h = o.h || o.w * 0.66; }
      else [d, h] = art(o.art, o.w, o.flip);
      Object.assign(d.style, { left: o.x - o.w / 2 + "px", top: Y(o.km || 0) - h + (o.dy || 0) + "px" }); world.appendChild(d);
      if (o.at != null) { gsap.set(d, { opacity: 0, transformOrigin: "50% 100%" }); tl.fromTo(d, { opacity: 0, scaleY: 0.2, scaleX: 0.7 }, Object.assign({ opacity: 1, scaleY: 1, scaleX: 1, duration: 0.42, ease: "back.out(1.8)" }, ir), o.at); }
      hide(d, o.out, s);
    });
    // real photo cards inside the world (the ref's Kola photo next to the hole): photos [{img, x, km, w, h, at, out, rot}]
    (s.photos || []).forEach((p) => {
      const d = mk("ca-pcard", `<img src="${p.img}">`); Object.assign(d.style, px({ left: p.x, top: Y(p.km), width: p.w, height: p.h || Math.round(p.w * 0.66) }));
      if (p.pos) d.querySelector("img").style.objectPosition = p.pos;
      world.appendChild(d); popIn(d, p.at == null ? s.t + 0.2 : p.at, p.rot || 0); hide(d, p.out, s);
    });
    // glows (heat) under everything that moves
    const gl = sv("g", {}, svg);
    (s.glow || []).forEach((g) => {
      const id = uid("gl"), rg = sv("radialGradient", { id }, defs);
      sv("stop", { offset: 0, "stop-color": g.c || "#FFD447", "stop-opacity": 0.95 }, rg); sv("stop", { offset: 0.5, "stop-color": g.c2 || "#FF7A1A", "stop-opacity": 0.5 }, rg); sv("stop", { offset: 1, "stop-color": "#FF4A1A", "stop-opacity": 0 }, rg);
      const e = sv("ellipse", { cx: g.x, cy: Y(g.km), rx: g.rx || 420, ry: g.ry || 160, fill: `url(#${id})`, opacity: g.at == null ? g.to || 1 : 0 }, gl);
      if (g.at != null) tl.to(e, Object.assign({ opacity: g.to || 1, duration: g.dur || 1.2, ease: "power1.inOut" }, ir), g.at);
    });
    // bores
    const B = {};
    (s.bores || []).forEach((b) => {
      const w = b.w || 40, x = b.x, y0 = Y(b.from || 0) - 6, y1 = Y(b.to), t = b.turn;
      let d = `M ${x} ${y0} V ${t ? y1 - (t.r || 120) : y1}`;
      if (t) d += ` Q ${x} ${y1} ${x + t.dir * (t.r || 120)} ${y1} H ${x + t.dir * (t.len * K)}`;
      const g = sv("g", {}, svg);
      const o = sv("path", { d, fill: "none", stroke: INK, "stroke-width": w + 10, "stroke-linecap": "round" }, g);
      const m = sv("path", { d, fill: "none", stroke: "#4A3D33", "stroke-width": w, "stroke-linecap": "round" }, g);
      const c = sv("path", { d, fill: "none", stroke: "#5E4E41", "stroke-width": w * 0.35, "stroke-linecap": "round", "stroke-dasharray": "2 26", opacity: 0.8 }, g);
      const at = sample(m, 400);
      B[b.id || "b"] = { at, x, y1, t, w };
      if (b.at != null) {
        [o, m].forEach((p) => drawOn(p, b.at, b.dur || 2.5, "power1.inOut"));
        gsap.set(c, { opacity: 0 }); tl.to(c, { opacity: 0.8, duration: 0.3 }, b.at + (b.dur || 2.5));
      }
      if (b.pod !== "none") {  // the drill head rides the tip
        const head = mk("ca-pod " + (b.pod || "pill")); world.appendChild(head);
        const hw = b.pod === "bit" ? w + 6 : w + 18;
        Object.assign(head.style, { width: hw + "px", height: hw * 1.25 + "px" });
        const place = (p) => {
          const q = at(p), q0 = at(p - 0.004);
          const ang = (Math.atan2(q.y - q0.y, q.x - q0.x) * 180) / Math.PI - 90;
          gsap.set(head, { x: q.x - hw / 2, y: q.y - hw * 1.25 * 0.82, rotate: p > 0 ? ang : 0, transformOrigin: `50% 82%` });
        };
        const pr = { p: b.at == null ? 1 : 0 }; place(pr.p);
        if (b.at != null) { gsap.set(head, { opacity: 0 }); tl.set(head, { opacity: 1 }, b.at); }
        if (b.at != null) tl.to(pr, Object.assign({ p: 1, duration: b.dur || 2.5, ease: "power1.inOut", onUpdate: () => place(pr.p) }, ir), b.at);
        if (b.until != null) hide(head, b.until, s);
      }
    });
    const ptAt = (bb, f) => bb.at(f);
    // flow along bores
    (s.flow || []).forEach((f) => {
      const bb = B[f.bore], n = f.n || 16, g = sv("g", { class: "ca-flow" }, svg), dots = [];
      for (let k = 0; k < n; k++) dots.push(sv("circle", { r: f.r || 9, fill: f.c || (f.dir === "out" ? "#FF8A1E" : COLD), stroke: INK, "stroke-width": 3, opacity: 0 }, g));
      const pr = { u: 0 }, a = f.at, b = f.until == null ? s.end : f.until;
      const place = () => dots.forEach((dt, k) => {
        const fr = (pr.u + k / n) % 1, q = ptAt(bb, f.dir === "out" ? 1 - fr : fr);
        dt.setAttribute("cx", q.x); dt.setAttribute("cy", q.y); dt.setAttribute("opacity", pr.u > 1e-4 ? Math.min(1, fr * 10, (1 - fr) * 10) : 0);
      });
      place();
      tl.to(pr, Object.assign({ u: f.loops || (b - a) / 3, duration: Math.max(0.1, b - a), ease: "none", onUpdate: place }, ir), a);
    });
    // fractures between two laterals + water crossing them
    let CR = [];
    if (s.cracks) {
      const c = s.cracks, A0 = B[c.a], B0 = B[c.b], n = c.n || 7, rc = rng(c.seed || 21);
      const g = sv("g", { class: "ca-crack" }, svg);
      if (!A0.t || !B0.t) {  // two straight wells: horizontal fractures between them, over the bottom `span` km
        const xa = Math.min(A0.x, B0.x) + 20, xb = Math.max(A0.x, B0.x) - 20, yb = Math.min(A0.y1, B0.y1) - 30, ya = yb - (c.span || 0.7) * K;
        for (let k = 0; k < n; k++) {
          const y0 = ya + ((yb - ya) * (k + 0.5)) / n, pts = [[xa, y0]];
          for (let j = 1; j <= 6; j++) pts.push([xa + ((xb - xa) * j) / 6, y0 + (rc() - 0.5) * 40]);
          const p = sv("path", { d: "M " + pts.map((q) => q.join(" ")).join(" L "), fill: "none", stroke: c.c || "#FFE38A", "stroke-width": 5, "stroke-linejoin": "round", "stroke-linecap": "round" }, g);
          drawOn(p, c.at + k * 0.08, c.dur || 0.6, "power2.out");
        }
      } else {
      const xa0 = A0.x + A0.t.dir * ((A0.t.r || 120) + 40), xa1 = A0.x + A0.t.dir * A0.t.len * K - A0.t.dir * 40;
      const lo = Math.min(xa0, xa1), hi = Math.max(xa0, xa1), ya = Math.min(A0.y1, B0.y1) + 24, yb = Math.max(A0.y1, B0.y1) - 24;
      for (let k = 0; k < n; k++) {
        const x0 = lo + ((hi - lo) * (k + 0.5)) / n, pts = [[x0, ya - 60]];
        for (let j = 1; j <= 6; j++) pts.push([x0 + (rc() - 0.5) * 46, ya - 60 + ((yb - ya + 120) * j) / 6]);
        const p = sv("path", { d: "M " + pts.map((q) => q.join(" ")).join(" L "), fill: "none", stroke: c.c || "#FFE38A", "stroke-width": 5, "stroke-linejoin": "round", "stroke-linecap": "round" }, g);
        drawOn(p, c.at + k * 0.08, c.dur || 0.6, "power2.out");
        CR.push(pts);
      }
      }
    }
    if (s.xflow && CR.length) {
      const f = s.xflow, n = f.n || 3, g = sv("g", {}, svg), dots = [];
      CR.forEach((pts) => { for (let k = 0; k < n; k++) dots.push([pts, k, sv("circle", { r: 8, stroke: INK, "stroke-width": 3, opacity: 0 }, g)]); });
      const pr = { u: 0 }, a = f.at, b = f.until == null ? s.end : f.until;
      const place = () => dots.forEach(([pts, k, dt]) => {
        const fr = (pr.u + k / n) % 1, seg = fr * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(seg)), e = seg - i;
        const x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * e, y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * e;
        const up = f.up !== false;  // water rises from the cold well to the hot one
        dt.setAttribute("cx", x); dt.setAttribute("cy", up ? pts[0][1] + pts[pts.length - 1][1] - y : y);
        dt.setAttribute("fill", mix(COLD, "#FF8A1E", fr)); dt.setAttribute("opacity", pr.u > 1e-4 ? Math.min(1, fr * 8, (1 - fr) * 8) : 0);
      });
      place();
      tl.to(pr, Object.assign({ u: f.loops || (b - a) / 2.2, duration: Math.max(0.1, b - a), ease: "none", onUpdate: place }, ir), a);
    }
    // labels: number stacks, brackets, leader list (world space, they ride the camera)
    (s.labs || []).forEach((l) => {
      const d = mk("ca-num" + (l.dot === false ? "" : " dot"), `${l.big ? `<b>${l.big}</b>` : ""}${l.small ? ` <i>${l.small}</i>` : ""}${l.name ? `<u>${l.name}</u>` : ""}${l.sub ? `<s>${l.sub}</s>` : ""}`);
      Object.assign(d.style, { left: l.x + "px", top: Y(l.km) + (l.dy || 0) + "px" }); world.appendChild(d);
      gsap.set(d, { opacity: 0 }); tl.fromTo(d, { opacity: 0, x: -24 }, Object.assign({ opacity: 1, x: 0, duration: 0.35, ease: "back.out(1.6)" }, ir), l.at);
      hide(d, l.out, s);
    });
    (s.brk || []).forEach((k) => {
      const g = sv("g", {}, svg), ya = Y(k.from || 0), yb = Y(k.to);
      const sg = k.side === "l" ? -1 : 1;
      const p = sv("path", { d: `M ${k.x - 22 * sg} ${ya} H ${k.x} V ${yb} H ${k.x + (k.tick || 26) * sg}`, fill: "none", stroke: "#fff", "stroke-width": 5, "stroke-linejoin": "round" }, g);
      drawOn(p, k.at, k.dur || 0.7);
      const d = mk("ca-brk" + (k.side === "l" ? " l" : ""), `${k.text}${k.sub ? `<i>${k.sub}</i>` : ""}`);
      Object.assign(d.style, k.side === "l" ? { right: W - k.x + 40 + "px", top: yb - 44 + "px", textAlign: "right" } : { left: k.x + 40 + "px", top: yb - 44 + "px" }); world.appendChild(d);
      popIn(d, k.at + (k.dur || 0.7) - 0.1, 0); hide(d, k.out, s); if (k.out != null) tl.to(g, { opacity: 0, duration: 0.2 }, k.out);
    });
    if (s.list) {
      const L = s.list, it = L.items, g = sv("g", {}, svg);
      const ln = sv("path", { d: `M ${L.x} ${Y(it[0].km) - 30} V ${Y(it[it.length - 1].km) + 30}`, stroke: INK, "stroke-width": 5 }, g);
      drawOn(ln, it[0].at, 0.5);
      it.forEach((q) => {
        sv("circle", { cx: L.x, cy: Y(q.km), r: 13, fill: LIME, stroke: INK, "stroke-width": 5, class: "ca-n" }, g);
        const d = mk("ca-big", q.text); Object.assign(d.style, { left: L.x + 40 + "px", top: Y(q.km) - 34 + "px" }); world.appendChild(d);
        popIn(d, q.at, -1.5);
      });
    }
    // camera: centre in world km (y) / px (x), zoom z
    const keys = (s.cam || [{ at: 0, km: -0.1 }]).map((k) => ({ at: k.at, x: k.x == null ? W / 2 : k.x, y: k.y != null ? k.y : Y(k.km), z: k.z || 1, dur: k.dur, ease: k.ease }));
    const pos = (k) => ({ x: W / 2 - k.x * k.z, y: H / 2 - k.y * k.z, scale: k.z });
    gsap.set(world, Object.assign({ transformOrigin: "0 0" }, pos(keys[0])));
    for (let i = 1; i < keys.length; i++) tl.fromTo(world, pos(keys[i - 1]), Object.assign(pos(keys[i]), { duration: keys[i].dur || 2, ease: keys[i].ease || "power2.inOut" }, ir), keys[i].at);
    // HUD: gauge + edge flames (screen space)
    if (s.gauge) gauge(cam, s.gauge, s);
    (s.fl || []).forEach((f) => flames(cam, f, s));
  }

  function gauge(cam, G, s) {
    const side = G.side || "r", top = 70, h = 900, x = side === "r" ? 1776 : 110;
    const el = mk("ca-gauge", `<div class="tube"><i></i></div><div class="dot"></div><div class="rd"><b></b><em></em></div>`);
    el.classList.add(side); Object.assign(el.style, { left: x + "px", top: top + "px", height: h + "px" }); cam.appendChild(el);
    const dot = el.querySelector(".dot"), rd = el.querySelector(".rd"), b = rd.querySelector("b"), em = rd.querySelector("em"), u = G.unit || "M";
    const k0 = G.keys[0], yv = (d) => Math.min(1, d / G.max) * (h - 40) + 20;
    const st = { d: k0.d, t: k0.temp || 0 };
    const draw = () => { gsap.set([dot, rd], { y: yv(st.d) }); b.textContent = fmt(st.d * (u === "M" ? 1000 : 1)) + " " + u; em.textContent = G.temp ? Math.round(st.t) + "°C" : ""; };
    draw();
    for (let i = 1; i < G.keys.length; i++) {
      const k = G.keys[i];
      tl.to(st, Object.assign({ d: k.d, t: k.temp == null ? st.t : k.temp, duration: k.dur || 2, ease: k.ease || "power2.inOut", onUpdate: draw }, ir), k.at);
    }
    if (G.at != null) { gsap.set(el, { opacity: 0 }); tl.fromTo(el, { opacity: 0, x: side === "r" ? 60 : -60 }, Object.assign({ opacity: 1, x: 0, duration: 0.4, ease: "power3.out" }, ir), G.at); }
  }

  function flames(cam, f, s) {
    const el = mk("ca-fl " + (f.side || "l"), `<svg viewBox="0 0 300 700" width="300" height="700">
      <path d="M0 700 C40 600 -10 520 60 430 C90 520 120 470 110 380 C170 450 190 540 160 620 C210 580 230 520 220 470 C280 560 270 640 230 700 Z" fill="#FF5A1A" stroke="${INK}" stroke-width="6"/>
      <path d="M20 700 C50 630 30 560 80 500 C100 560 130 540 130 470 C170 530 180 590 160 650 C190 630 200 600 200 570 C230 620 220 670 200 700 Z" fill="#FFA41E"/>
      <path d="M50 700 C70 650 70 610 100 570 C110 610 130 600 140 560 C160 610 160 660 150 700 Z" fill="#FFE24A"/></svg>`);
    cam.appendChild(el); gsap.set(el, { opacity: 0, transformOrigin: "50% 100%" });
    tl.fromTo(el, { opacity: 0, scaleY: 0.3 }, Object.assign({ opacity: 1, scaleY: 1, duration: 0.45, ease: "back.out(2)" }, ir), f.at);
    const end = f.out == null ? s.end : f.out, n = Math.max(1, Math.floor((end - f.at - 0.45) / 0.2));
    tl.to(el.querySelector("svg"), { scaleY: 1.07, scaleX: 0.97, duration: 0.2, ease: "sine.inOut", yoyo: true, repeat: n, transformOrigin: "50% 100%" }, f.at + 0.45);
    hide(el, f.out, s);
  }

  // ---- the flat planet on space
  function stars(cam, seed) {
    const r = rng(seed || 5), svg = sv("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, class: "ca-stars" });
    for (let i = 0; i < 170; i++) sv("circle", { cx: r() * W, cy: r() * H, r: 0.8 + r() * 1.8, fill: "#fff", opacity: 0.25 + r() * 0.6 }, svg);
    cam.appendChild(svg);
  }
  function planet(cam, s) {
    defaults(s, [1, 1.03]);
    cam.classList.add("ca-space"); stars(cam, s.seed);
    const R = s.r || 380, cx = s.cx || 960, cy = s.cy || 560, wrap = mk("ca-pw"); cam.appendChild(wrap); wrap.setAttribute("data-layout-allow-overflow", "");
    const svg = sv("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}` }), defs = sv("defs", {}, svg), bl = uid("bl");
    const f = sv("filter", { id: bl, x: "-30%", y: "-30%", width: "160%", height: "160%" }, defs); sv("feGaussianBlur", { stdDeviation: 14 }, f);
    wrap.appendChild(svg);
    sv("circle", { cx, cy, r: R * 1.03, fill: "none", stroke: "#2FC7B5", "stroke-width": 26, opacity: 0.55, filter: `url(#${bl})` }, svg);
    sv("circle", { cx: cx - R * 0.045, cy, r: R * 1.01, fill: "#2FA7E0" }, svg);
    sv("circle", { cx, cy, r: R, fill: "#7A4A2C" }, svg);
    [[0.975, "#E8894A"], [0.86, "#EF9960"], [0.74, "#F2A46C"], [0.62, "#FFB648"], [0.55, "#FFD84A"], [0.4, "#FFE36A"], [0.2, "#F0572E"]].forEach(([k, c]) => sv("circle", { cx, cy, r: R * k, fill: c }, svg));
    if (s.photo) {  // the real planet first, then the cut-away disc
      const im = mk("ca-photo", `<img src="${s.photo.img}">`); Object.assign(im.style, { left: cx - R * 1.02 + "px", top: cy - R * 1.02 + "px", width: R * 2.04 + "px", height: R * 2.04 + "px" });
      wrap.appendChild(im); if (s.photo.out != null) tl.to(im, { opacity: 0, scale: 0.98, duration: 0.6, ease: "power2.inOut" }, s.photo.out);
    }
    if (s.rays) {  // heat leaking out: white arrows from the core to the surface, in waves
      const g = sv("g", {}, svg), n = s.rays.n || 18, rr = s.rays;
      for (let i = 0; i < n; i++) {
        const a = (i / n) * Math.PI * 2, x0 = cx + Math.cos(a) * R * 0.24, y0 = cy + Math.sin(a) * R * 0.24, x1 = cx + Math.cos(a) * R * 0.94, y1 = cy + Math.sin(a) * R * 0.94;
        const p = sv("path", { d: `M ${x0} ${y0} L ${x1} ${y1} M ${x1 - Math.cos(a - 0.5) * 22} ${y1 - Math.sin(a - 0.5) * 22} L ${x1} ${y1} L ${x1 - Math.cos(a + 0.5) * 22} ${y1 - Math.sin(a + 0.5) * 22}`, fill: "none", stroke: "#fff", "stroke-width": 5, "stroke-linecap": "round", "stroke-linejoin": "round" }, g);
        drawOn(p, rr.at + (i % 3) * 0.12, 0.9, "power2.out");
      }
      if (rr.until != null) tl.to(g, { opacity: 0, duration: 0.3 }, rr.until);
    }
    (s.labs || []).forEach((l, i) => {
      const y = l.y || cy - R * 0.6 + i * 120, d = mk("ca-big sm", l.text); Object.assign(d.style, { left: cx + R + 90 + "px", top: y - 36 + "px" }); wrap.appendChild(d);
      const p = sv("path", { d: `M ${cx + (l.r || 0.5) * R} ${y} H ${cx + R + 70}`, stroke: "#fff", "stroke-width": 4, fill: "none" }, svg);
      sv("circle", { cx: cx + (l.r || 0.5) * R, cy: y, r: 9, fill: LIME, stroke: INK, "stroke-width": 4 }, svg);
      drawOn(p, l.at, 0.4); popIn(d, l.at + 0.25, -1); hide(d, l.out, s);
    });
    if (s.stat) { const t = s.stat, d = mk("ca-stat", `<b>${t.big}</b>${t.small ? `<i>${t.small}</i>` : ""}`); Object.assign(d.style, { left: (t.x || 1250) + "px", top: (t.y || 420) + "px" }); wrap.appendChild(d); popIn(d, t.at, -2); hide(d, t.out, s); }
    (s.cam || []).forEach((k, i, all) => {
      const p = (q) => ({ scale: q.z || 1, x: (q.x || 0), y: (q.y || 0) });
      if (i === 0) gsap.set(wrap, Object.assign({ transformOrigin: `${cx}px ${cy}px` }, p(k)));
      else tl.fromTo(wrap, p(all[i - 1]), Object.assign(p(k), { duration: k.dur || 2, ease: k.ease || "power2.inOut" }, ir), k.at);
    });
  }

  // ---- chapter card: lava letters on black
  function lava(cam, s) {
    defaults(s, [1, 1.08]);
    cam.classList.add("ca-lava");
    const t = mk("ca-lt", s.text.replace(/\n/g, "<br>")), g = mk("ca-lt glow", s.text.replace(/\n/g, "<br>"));
    t.style.backgroundImage = `url(${s.img || "assets/img/lava-tex.svg"})`;
    cam.appendChild(g); cam.appendChild(t);
    tl.fromTo(t, { backgroundPosition: "30% 40%" }, Object.assign({ backgroundPosition: "70% 60%", duration: Math.max(0.1, s.end - s.t), ease: "none" }, ir), s.t);
    tl.fromTo([t, g], { opacity: 0, scale: 1.12 }, Object.assign({ opacity: 1, scale: 1, duration: 0.35, ease: "power3.out" }, ir), s.t);
  }

  // ---- blue explainer stage
  function blue(cam, s) {
    defaults(s, [1, 1.04]);
    cam.classList.add("ca-blue");
    const fl = sv("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, class: "ca-floor" }), cid = uid("fc");
    const cp = sv("clipPath", { id: cid }, sv("defs", {}, fl)); sv("ellipse", { cx: 960, cy: 760, rx: 560, ry: 120 }, cp);
    sv("ellipse", { cx: 960, cy: 760, rx: 900, ry: 230, fill: "#3B8CEB", opacity: 0.45 }, fl);
    const g = sv("g", { "clip-path": `url(#${cid})`, stroke: "#9FCBFF", "stroke-width": 2, opacity: 0.5 }, fl);
    for (let x = 400; x <= 1520; x += 40) sv("line", { x1: x, y1: 600, x2: 960 + (x - 960) * 1.4, y2: 900 }, g);
    for (let y = 640; y <= 880; y += 22) sv("line", { x1: 300, y1: y, x2: 1620, y2: y }, g);
    sv("ellipse", { cx: 960, cy: 760, rx: 560, ry: 120, fill: "none", stroke: "#BFE0FF", "stroke-width": 3, opacity: 0.7 }, fl);
    cam.appendChild(fl);
    if (s.prop) {
      const p = s.prop; let d, h;
      if (p.img) { d = mk("ca-art ca-img", `<img src="${p.img}" style="width:${p.w}px">`); h = p.h || p.w * 0.7; } else [d, h] = art(p.art, p.w);
      Object.assign(d.style, { left: 960 - p.w / 2 + (p.dx || 0) + "px", top: 770 - h + (p.dy || 0) + "px" }); cam.appendChild(d);
      gsap.set(d, { transformOrigin: "50% 100%" }); tl.fromTo(d, { opacity: 0, scaleY: 0.3, scaleX: 0.8 }, Object.assign({ opacity: 1, scaleY: 1, scaleX: 1, duration: 0.45, ease: "back.out(1.8)" }, ir), p.at == null ? s.t : p.at);
    }
    (s.nums || []).forEach((n) => {
      const d = mk("ca-stat", `<b>${n.big}</b>${n.small ? `<i>${n.small}</i>` : ""}`); Object.assign(d.style, { left: n.x + "px", top: n.y + "px" }); cam.appendChild(d);
      popIn(d, n.at, n.rot || 0); hide(d, n.out, s);
      if (n.count) count(d.querySelector("b"), n.count[0], n.count[1], n.at, n.count[2] || 1.2, (v) => fmt(v, n.count[3]) + (n.count[4] || ""));
    });
    if (s.aim) {  // four sketch arrows pointing at the prop
      const a = sv("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, class: "ca-floor" });
      [[620, 330, 760, 470], [1300, 330, 1160, 470], [600, 900, 760, 780], [1320, 900, 1160, 780]].forEach(([x0, y0, x1, y1], i) => {
        const ang = Math.atan2(y1 - y0, x1 - x0);
        const p = sv("path", { d: `M ${x0} ${y0} L ${x1} ${y1} M ${x1 - Math.cos(ang - 0.5) * 34} ${y1 - Math.sin(ang - 0.5) * 34} L ${x1} ${y1} L ${x1 - Math.cos(ang + 0.5) * 34} ${y1 - Math.sin(ang + 0.5) * 34}`, fill: "none", stroke: "#fff", "stroke-width": 9, "stroke-linecap": "round", "stroke-linejoin": "round" }, a);
        drawOn(p, (s.aim.at || s.t + 0.4) + i * 0.08, 0.35);
      });
      cam.appendChild(a);
    }
  }

  // ---- news card over a dimmed photo
  function news(cam, s) {
    defaults(s, [1, 1.05]);
    cam.classList.add("ca-news");
    if (s.bg) { const b = mk("bgimg", `<img src="${s.bg}">`); cam.appendChild(b); } else cam.classList.add("ca-grid");
    const c = mk("card", `${s.cat ? `<em>${s.cat}</em>` : ""}<h1>${s.head.replace(/<b>/g, '<b class="hlw">')}</h1>${s.sub ? `<h2>${s.sub}</h2>` : ""}${s.by ? `<p>${s.by}</p>` : ""}`);
    cam.appendChild(c);
    if (s.srcl) cam.appendChild(mk("nsrc", "Source: " + s.srcl));
    const at = s.at == null ? s.t + 0.1 : s.at;
    tl.fromTo(c, { opacity: 0, y: 70, rotate: -1.5 }, Object.assign({ opacity: 1, y: 0, rotate: -0.6, duration: 0.42, ease: "back.out(1.4)" }, ir), at);
    c.querySelectorAll(".hlw").forEach((h, i) => tl.fromTo(h, { backgroundSize: "0% 100%" }, Object.assign({ backgroundSize: "100% 100%", duration: 0.45, ease: "power2.inOut" }, ir), (s.hlAt || at + 0.55) + i * 0.3));
  }

  // ---- paper desk with teal-framed windows
  function paper(cam, s) {
    defaults(s, [1, 1.03]);
    cam.classList.add("ca-paper");
    cam.appendChild(mk("dots", "<i></i><i></i>"));
    (s.wins || []).forEach((w) => {
      const d = mk("win", `<img src="${w.img}">`); Object.assign(d.style, px({ left: w.x, top: w.y, width: w.w, height: w.h })); cam.appendChild(d);
      if (w.at != null) tl.fromTo(d, { opacity: 0, scale: 0.94 }, Object.assign({ opacity: 1, scale: 1, duration: 0.35, ease: "power3.out" }, ir), w.at);
      if (w.pos) d.querySelector("img").style.objectPosition = w.pos;
    });
    if (s.quote) {
      const q = s.quote, d = mk("quote", `<p>${q.text.replace(/<b>/g, '<b class="hlw">')}</p>${q.src ? `<em>${q.src}</em>` : ""}`); cam.appendChild(d);
      const at = q.at == null ? s.t + 0.15 : q.at;
      tl.fromTo(d, { opacity: 0, y: 30 }, Object.assign({ opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, ir), at);
      d.querySelectorAll(".hlw").forEach((h, i) => tl.fromTo(h, { backgroundSize: "0% 100%" }, Object.assign({ backgroundSize: "100% 100%", duration: 0.6, ease: "power2.inOut" }, ir), (q.hlAt || at + 0.6) + i * 0.4));
    }
    if (s.pill) { const p = mk("pill", s.pill.text); Object.assign(p.style, { left: s.pill.x + "px", top: s.pill.y + "px" }); cam.appendChild(p); tl.fromTo(p, { opacity: 0, y: 20 }, Object.assign({ opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }, ir), s.pill.at == null ? s.t + 0.3 : s.pill.at); }
  }

  // ---- bars on charcoal (line-art chart look)
  function cbars(cam, s) {
    defaults(s, [1, 1.03]);
    cam.classList.add("ca-chart");
    if (s.title) cam.appendChild(mk("cb-ttl", s.title));
    const max = s.max || Math.max(...s.items.map((i) => i.v)), n = s.items.length, rowH = Math.min(170, 720 / n), y0 = 540 - (rowH * n) / 2 + 40;
    s.items.forEach((it, i) => {
      const row = mk("cb-row" + (it.hi ? " hi" : ""), `<span class="cb-lab">${it.lab}</span><span class="cb-bar"><i></i></span><b class="cb-val"></b>`);
      Object.assign(row.style, { top: y0 + i * rowH + "px", height: rowH * 0.7 + "px" }); cam.appendChild(row);
      if (s.labW) row.querySelector(".cb-lab").style.width = s.labW + "px";
      const bar = row.querySelector(".cb-bar i"), val = row.querySelector(".cb-val"), at = i === 0 ? Math.min(it.at == null ? s.t + 0.15 : it.at, s.t + 0.15) : (it.at == null ? s.t + 0.3 + i * 0.25 : it.at);  // never open on an empty chart
      bar.style.background = it.c || (it.hi ? LIME : "#9AA3AD");
      gsap.set(bar, { scaleX: 0, transformOrigin: "0 50%" }); gsap.set(row, { opacity: 0 });
      tl.to(row, { opacity: 1, duration: 0.2 }, at);
      tl.to(bar, Object.assign({ scaleX: it.v / max, duration: 0.8, ease: "power3.out" }, ir), at);
      count(val, 0, it.v, at, 0.8, (v) => (s.pre || "") + fmt(v, it.dec) + (s.unit || ""));
    });
  }

  // ---- binary (ORC) power loop on the blue stage: hot brine up, heat exchanger, vapour, turbine, generator, cooling, back down
  function loop(cam, s) {
    defaults(s, [1, 1.03]);
    cam.classList.add("ca-blue");
    const svg = sv("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, class: "ca-floor" });
    cam.appendChild(svg);
    const T0 = s.t + 0.2, boil = s.boil == null ? s.t + 1 : s.boil, spin = s.spin == null ? boil + 1 : s.spin, boom = s.boom == null ? spin + 1 : s.boom, back = s.back == null ? boom + 0.8 : s.back;
    // ground strip with the two wells
    const gy = 860, gpath = smooth(wave(gy, 10, 4, 40)) + ` L ${W + 700} ${H + 40} L -700 ${H + 40} Z`;
    sv("path", { d: gpath, fill: "#874336" }, svg); sv("path", { d: smooth(wave(gy + 90, 14, 6, 40)) + ` L ${W + 700} ${H + 40} L -700 ${H + 40} Z`, fill: "#BD7042" }, svg);
    sv("path", { d: smooth(wave(gy + 170, 10, 8, 40)) + ` L ${W + 700} ${H + 40} L -700 ${H + 40} Z`, fill: "#E2502A" }, svg);
    sv("path", { d: smooth(wave(gy - 8, 5, 2, 30)), fill: "none", stroke: "#E7C38C", "stroke-width": 18 }, svg);
    const pipe = (d, w) => { sv("path", { d, fill: "none", stroke: INK, "stroke-width": (w || 34) + 10, "stroke-linecap": "round", "stroke-linejoin": "round" }, svg); return sv("path", { d, fill: "none", stroke: "#8C99A7", "stroke-width": w || 34, "stroke-linecap": "round", "stroke-linejoin": "round" }, svg); };
    const hotP = pipe("M 360 1120 V 700 H 420"), coldP = pipe("M 560 640 H 600 Q 640 640 640 680 V 1120");
    const vapP = pipe("M 620 560 H 760 Q 820 560 820 500 V 470 H 860", 26), liqP = pipe("M 1300 720 V 800 H 700 Q 660 800 660 760 V 740 H 640", 26);
    const outP = pipe("M 960 590 V 640 Q 960 680 1000 680 H 1180", 26);
    // heat exchanger
    const hx = sv("g", {}, svg);
    sv("rect", { x: 400, y: 520, width: 240, height: 260, rx: 26, fill: "#DDE4EB", stroke: INK, "stroke-width": 7 }, hx);
    sv("path", { d: "M 430 560 H 610 L 430 610 H 610 L 430 660 H 610 L 430 710 H 610 L 430 750", fill: "none", stroke: "#FF8A1E", "stroke-width": 10, "stroke-linejoin": "round" }, hx);
    // turbine + generator
    const tb = sv("g", {}, svg);
    sv("circle", { cx: 960, cy: 470, r: 120, fill: "#DDE4EB", stroke: INK, "stroke-width": 7 }, tb);
    const bl = sv("g", { transform: "translate(960 470)" }, tb), rot = sv("g", {}, bl);
    for (let k = 0; k < 8; k++) sv("path", { d: "M0 0 C 30 -22 84 -30 98 -8 C 70 -4 30 4 0 0 Z", fill: "#8C99A7", stroke: INK, "stroke-width": 4, transform: `rotate(${k * 45})` }, rot);
    sv("circle", { r: 18, fill: "#5182F9", stroke: INK, "stroke-width": 5 }, bl);
    sv("rect", { x: 1080, y: 420, width: 130, height: 100, rx: 14, fill: "#5182F9", stroke: INK, "stroke-width": 7 }, tb);
    // cooling fans (air-cooled condenser)
    const cf = sv("g", {}, svg);
    sv("rect", { x: 1180, y: 640, width: 380, height: 80, rx: 10, fill: "#DDE4EB", stroke: INK, "stroke-width": 7 }, cf);
    const fans = [0, 1, 2].map((k) => { const g = sv("g", { transform: `translate(${1250 + k * 120} 680)` }, cf), r = sv("g", {}, g); for (let j = 0; j < 3; j++) sv("path", { d: "M0 0 L 30 -8 L 30 8 Z", fill: "#8C99A7", stroke: INK, "stroke-width": 3, transform: `rotate(${j * 120})` }, r); sv("circle", { r: 7, fill: INK }, g); return r; });
    // data center at the end of the power line
    const [dc, dh] = art("datacenter", 380); Object.assign(dc.style, { left: "1460px", top: 470 - dh + 150 + "px" }); cam.appendChild(dc);
    const wire = sv("path", { d: "M 1210 450 H 1440", fill: "none", stroke: "#FFE24A", "stroke-width": 9, "stroke-linecap": "round" }, svg);
    drawOn(wire, boom, 0.4, "power2.out");
    const bolt = mk("ca-bolt", `<svg viewBox="0 0 80 120" width="80" height="120"><path d="M50 0 L10 66 H40 L26 120 L76 46 H46 L62 0 Z" fill="#FFE24A" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/></svg>`);
    Object.assign(bolt.style, { left: "1290px", top: "300px" }); cam.appendChild(bolt); popIn(bolt, boom + 0.1, 8);
    // flows: hot brine up, cold brine down, vapour to the turbine, liquid back
    const ride = (path, c, n, a, loops, r) => {
      const at = sample(path, 300), dots = []; const g = sv("g", { class: "ca-flow" }, svg);
      for (let k = 0; k < n; k++) dots.push(sv("circle", { r: r || 9, fill: c, stroke: INK, "stroke-width": 3, opacity: 0 }, g));
      const pr = { u: 0 }, place = () => dots.forEach((d, k) => { const f = (pr.u + k / n) % 1, q = at(f); d.setAttribute("cx", q.x); d.setAttribute("cy", q.y); d.setAttribute("opacity", pr.u > 1e-4 ? Math.min(1, f * 10, (1 - f) * 10) : 0); });
      place(); tl.to(pr, Object.assign({ u: loops, duration: Math.max(0.1, s.end - a), ease: "none", onUpdate: place }, ir), a);
    };
    const len = (s.end - T0);
    ride(hotP, "#FF8A1E", 10, T0, len / 2.4); ride(coldP, COLD, 10, T0 + 0.3, len / 2.4);
    ride(vapP, "#FFFFFF", 9, boil, (s.end - boil) / 1.4, 8); ride(outP, LIME, 8, spin, (s.end - spin) / 1.8, 7); ride(liqP, LIME, 12, spin + 0.3, (s.end - spin) / 2.2, 7);
    tl.fromTo(rot, { rotation: 0 }, Object.assign({ rotation: 360 * Math.max(1, (s.end - spin) * 1.6), duration: Math.max(0.1, s.end - spin), ease: "power2.in", svgOrigin: "0 0" }, ir), spin);
    fans.forEach((f) => tl.fromTo(f, { rotation: 0 }, Object.assign({ rotation: 360 * Math.max(1, (s.end - back) * 1.2), duration: Math.max(0.1, s.end - back), ease: "none", svgOrigin: "0 0" }, ir), back));
    // labels on cue
    const L = s.labels || {};
    [[L.hot ?? "Hot water up", 50, 560, T0 + 0.2], [L.hx ?? "Heat exchanger", 330, 440, boil - 0.5], [L.tb ?? "Turbine", 880, 270, spin], [L.elec ?? L.out ?? "Electricity", 1260, 230, boom + 0.2], [L.cool ?? L.back ?? "Cooled · back down", 1300, 740, back]]  // elec/cool: "out"/"back" are cue keys in assemble.py
      .forEach(([t, x, y, at]) => { const d = mk("ca-big sm xs", t); Object.assign(d.style, { left: x + "px", top: y + "px" }); cam.appendChild(d); popIn(d, at, -1.5); });
  }

  // ---- flat cartoon world map (window.GEO_WORLD = assets/img/world.json, inlined by assemble.py when a map shot exists)
  function map(cam, s) {
    defaults(s, [1, 1]);
    cam.classList.add("ca-map");
    const G = window.GEO_WORLD, wrap = mk("ca-mw"); cam.appendChild(wrap); wrap.setAttribute("data-layout-allow-overflow", "");
    const P = (lon, lat) => [((lon + 180) / 360) * G.w, ((G.lat[1] - lat) / (G.lat[1] - G.lat[0])) * G.h];
    const svg = sv("svg", { width: G.w, height: G.h, viewBox: `0 0 ${G.w} ${G.h}`, overflow: "visible" }); wrap.appendChild(svg);
    const land = sv("g", { fill: "#EDEBDE", stroke: "#1d4f6e", "stroke-width": 1.6, "stroke-linejoin": "round" }, svg), byIso = {};
    for (const iso in G.c) byIso[iso] = sv("path", { d: G.c[iso], "vector-effect": "non-scaling-stroke" }, land);
    const ck = s.cam || [{ at: s.t, z: 1 }], zAt = (t) => { let z = ck[0].z || 1; ck.forEach((k) => { if (k.at <= t + 0.01) z = k.z || 1; }); return z; };
    (s.hi || []).forEach((h) => {  // a country fills with colour on cue
      const p = byIso[h.iso]; if (!p) return;
      const c = sv("path", { d: p.getAttribute("d"), fill: h.c || "#FF8A1E", stroke: INK, "stroke-width": 2.5, opacity: 0 }, svg);
      tl.to(c, Object.assign({ opacity: 1, duration: 0.3, ease: "power1.out" }, ir), h.at);
    });
    (s.pins || []).forEach((p) => {  // a lime dot with a ring pulse + a number stack
      const [x, y] = P(p.lon, p.lat), g = sv("g", {}, svg), k = 1 / zAt(p.at);
      const ring = sv("circle", { cx: x, cy: y, r: 14 * k, fill: "none", stroke: LIME, "stroke-width": 4 * k, opacity: 0 }, g);
      const dot = sv("circle", { cx: x, cy: y, r: 11 * k, fill: LIME, stroke: INK, "stroke-width": 4 * k }, g);
      gsap.set(dot, { scale: 0, svgOrigin: `${x} ${y}` }); tl.to(dot, Object.assign({ scale: 1, duration: 0.3, ease: "back.out(3)" }, ir), p.at);
      tl.fromTo(ring, { attr: { r: 12 * k }, opacity: 1 }, Object.assign({ attr: { r: 46 * k }, opacity: 0, duration: 0.9, ease: "power2.out" }, ir), p.at);
      if (p.big || p.name) {
        const d = mk("ca-num map", `${p.big ? `<b>${p.big}</b>` : ""}${p.small ? ` <i>${p.small}</i>` : ""}${p.name ? `<u>${p.name}</u>` : ""}`);
        const L = p.side === "l"; if (L) d.classList.add("l");
        Object.assign(d.style, { left: x + (L ? -1 : 1) * (p.dx == null ? 26 : p.dx) * k + "px", top: y + (p.dy == null ? -30 : p.dy) * k + "px", transformOrigin: L ? "100% 0" : "0 0" }); wrap.appendChild(d);
        gsap.set(d, { scale: k, xPercent: L ? -100 : 0 });
        tl.fromTo(d, { opacity: 0, x: -16 * k }, Object.assign({ opacity: 1, x: 0, duration: 0.3, ease: "back.out(1.6)" }, ir), p.at + 0.1);
        hide(d, p.out, s);
      }
    });
    if (s.total) { const t = s.total, d = mk("ca-stat", `<b>${t.big}</b>${t.small ? `<i>${t.small}</i>` : ""}`); Object.assign(d.style, { left: (t.x || 80) + "px", top: (t.y || 720) + "px" }); cam.appendChild(d); popIn(d, t.at, -2); hide(d, t.out, s); }
    // camera in lon/lat + zoom
    const keys = (s.cam || [{ at: s.t, lon: 10, lat: 15, z: 1 }]).map((k) => { const [x, y] = P(k.lon, k.lat); return { at: k.at, x, y, z: k.z || 1, dur: k.dur, ease: k.ease }; });
    const pos = (k) => ({ x: W / 2 - k.x * k.z, y: H / 2 - k.y * k.z, scale: k.z });
    gsap.set(wrap, Object.assign({ transformOrigin: "0 0" }, pos(keys[0])));
    for (let i = 1; i < keys.length; i++) tl.fromTo(wrap, pos(keys[i - 1]), Object.assign(pos(keys[i]), { duration: keys[i].dur || 2, ease: keys[i].ease || "power2.inOut" }, ir), keys[i].at);
  }

  // ---- graph paper (the ref's Newton page): a real photo card on one side, a hand-drawn diagram on the other
  function graph(cam, s) {
    defaults(s, [1, 1.04]);
    cam.classList.add("ca-graph");
    if (s.photo) {
      const p = s.photo, d = mk("gp-photo", `<img src="${p.img}">${p.cap ? `<span>${p.cap}</span>` : ""}`);
      Object.assign(d.style, px({ left: p.x == null ? 110 : p.x, top: p.y == null ? 110 : p.y, width: p.w || 640, height: p.h || 760 }));
      if (p.pos) d.querySelector("img").style.objectPosition = p.pos;
      cam.appendChild(d);
      tl.fromTo(d, { opacity: 0, x: -40 }, Object.assign({ opacity: 1, x: 0, duration: 0.45, ease: "power3.out" }, ir), p.at == null ? s.t + 0.05 : p.at);
    }
    const X0 = s.photo ? 860 : 260, X1 = 1800;
    if (s.title) { const d = mk("gp-hand", s.title.text); Object.assign(d.style, { left: (s.title.x || X0 + 60) + "px", top: (s.title.y || 90) + "px" }); cam.appendChild(d); popIn(d, s.title.at == null ? s.t + 0.3 : s.title.at, -1.5); }
    const svg = sv("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, class: "gp-svg" }); cam.appendChild(svg);
    if (s.chart) {  // hand-drawn line chart: axes, a rising line that draws itself, dots + handwritten values on cue
      const c = s.chart, pts = c.pts, max = c.max || Math.max(...pts.map((q) => q[1])) * 1.15;
      const bx = c.x || X0 + 80, by = c.y || 900, bw = c.w || X1 - bx - 40, bh = c.h || 580;
      const ax = sv("path", { d: `M ${bx} ${by - bh} V ${by} H ${bx + bw}`, fill: "none", stroke: "#2a2a2a", "stroke-width": 6, "stroke-linecap": "round", "stroke-linejoin": "round" }, svg);
      drawOn(ax, c.at, 0.5);
      const P = pts.map((q, i) => [bx + 60 + (i * (bw - 120)) / Math.max(1, pts.length - 1), by - (q[1] / max) * bh]);
      const ln = sv("path", { d: "M " + P.map((q) => q.join(" ")).join(" L "), fill: "none", stroke: c.c || "#E2502A", "stroke-width": 9, "stroke-linecap": "round", "stroke-linejoin": "round" }, svg);
      drawOn(ln, c.at + 0.4, c.dur || 1.6, "power1.inOut");
      P.forEach((q, i) => {
        const t = (pts[i][2] != null ? pts[i][2] : c.at + 0.4 + ((c.dur || 1.6) * i) / Math.max(1, P.length - 1));
        const dot = sv("circle", { cx: q[0], cy: q[1], r: 13, fill: c.c || "#E2502A", stroke: "#2a2a2a", "stroke-width": 5 }, svg);
        gsap.set(dot, { scale: 0, svgOrigin: `${q[0]} ${q[1]}` }); tl.to(dot, Object.assign({ scale: 1, duration: 0.25, ease: "back.out(3)" }, ir), t);
        const v = mk("gp-hand sm", `${pts[i][1]}${c.unit || ""}`); Object.assign(v.style, { left: q[0] - 40 + "px", top: q[1] - 92 + "px" }); cam.appendChild(v); popIn(v, t + 0.05, -2);
        const l = mk("gp-hand xs", pts[i][0]); Object.assign(l.style, { left: q[0] - 40 + "px", top: by + 14 + "px" }); cam.appendChild(l); popIn(l, c.at + 0.3, 0);
      });
    }
    (s.notes || []).forEach((n) => { const d = mk("gp-hand " + (n.cls || ""), n.text); Object.assign(d.style, { left: n.x + "px", top: n.y + "px" }); cam.appendChild(d); popIn(d, n.at, n.rot || -2); hide(d, n.out, s); });
    (s.circles || []).forEach((c) => {  // a hand-drawn ring around something
      const p = sv("path", { d: `M ${c.x + c.r} ${c.y} C ${c.x + c.r} ${c.y - c.r * 0.9}, ${c.x - c.r * 1.05} ${c.y - c.r}, ${c.x - c.r} ${c.y + c.r * 0.05} C ${c.x - c.r * 0.95} ${c.y + c.r}, ${c.x + c.r * 1.1} ${c.y + c.r * 0.95}, ${c.x + c.r * 0.92} ${c.y - c.r * 0.25}`, fill: "none", stroke: c.c || "#E2502A", "stroke-width": 7, "stroke-linecap": "round" }, svg);
      drawOn(p, c.at, 0.5);
    });
  }

  // ---- layer stack on a dark grid (the ref's CRUST / UPPER MANTLE / ... board): slabs with brackets and lime labels
  function stack(cam, s) {
    defaults(s, [1, 1.03]);
    cam.classList.add("ca-chart", "ca-grid");
    const x = s.x || 440, w = s.w || 560, gap = s.gap == null ? 30 : s.gap, Ls = s.layers;
    const tot = Ls.reduce((a, l) => a + l.h, 0) + gap * (Ls.length - 1);
    let y = (H - tot) / 2;
    Ls.forEach((l, i) => {
      const at = l.at == null ? s.t + 0.2 + i * 0.25 : l.at;
      const slab = mk("st-slab", null, px({ left: x, top: y, width: w, height: l.h }));
      slab.style.background = l.bg || `linear-gradient(${l.c1 || "#874336"}, ${l.c2 || l.c1 || "#874336"})`;
      if (l.glow) slab.style.boxShadow = `0 0 40px ${l.glow}`;
      cam.appendChild(slab);
      tl.fromTo(slab, { opacity: 0, y: -24 }, Object.assign({ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, ir), at);
      const br = mk("st-brk", null, px({ left: x + w + 22, top: y + 6, height: l.h - 12 })); cam.appendChild(br);
      const lab = mk("st-lab", l.label + (l.sub ? `<i>${l.sub}</i>` : ""), px({ left: x + w + 64, top: y + l.h / 2 - 36 })); cam.appendChild(lab);
      gsap.set([br, lab], { opacity: 0 }); tl.to(br, Object.assign({ opacity: 1, duration: 0.2 }, ir), at + 0.15); popIn(lab, at + 0.2, 0);
      y += l.h + gap;
    });
    if (s.title) { const d = mk("cb-ttl", s.title); cam.appendChild(d); }
  }

  // ---- end card (the ref's HUGE* outro: sage panel with the mark + SUBSCRIBE, teal panel with credits)
  function endcard(cam, s) {
    defaults(s, [1, 1]);
    cam.classList.add("ca-end");
    const bd = s.brand || {};  // {title, sub, cta}: unset keeps the CODE; sign-off the kit shipped with
    const L = mk("ec-l", `<b>${bd.title || "CODE;"}</b><i>${bd.sub || "// nik"}</i><em>${bd.cta || "Subscribe ;)"}</em>`), R = mk("ec-r", (s.credits || []).map((c) => `<u>${c[0]}</u><s>${c[1]}</s>`).join(""));
    // the 230px default is sized for a 5-character sign-off; a longer one has to come down or it
    // runs past the panel (JetBrains Mono 800 is ~0.62 em a character, and the 12 px stroke plus the
    // 14 px shadow eat into the 930 px of usable width, so budget 860)
    const bEl = L.querySelector("b");
    bEl.style.fontSize = Math.min(230, 860 / (0.62 * Math.max(1, bEl.textContent.length))) + "px";
    cam.appendChild(L); cam.appendChild(R);
    tl.fromTo(R, { x: 700 }, Object.assign({ x: 0, duration: 0.6, ease: "power3.out" }, ir), s.t + 0.1);
    tl.fromTo(L.querySelector("b"), { opacity: 0, scale: 0.7 }, Object.assign({ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.8)" }, ir), s.t + 0.2);
    tl.fromTo(L.querySelector("em"), { opacity: 0, y: 30 }, Object.assign({ opacity: 1, y: 0, duration: 0.35, ease: "back.out(2)" }, ir), s.t + 0.7);
  }

  // ---- dots on charcoal: rows of cells that light up, e.g. 24 hours, 365 days, 1,000 dots
  //      {title, rows:[{lab, n, lit, cols, c, at, dur, val, unit, ring}], cell, gap}  (ring: a lime circle around the lit cells)
  function dots(cam, s) {
    defaults(s, [1, 1.03]);
    cam.classList.add("ca-chart");
    if (s.title) cam.appendChild(mk("cb-ttl", s.title));
    const gap = s.gap || 6, X0 = 140, Wd = W - 280, top = s.top || (s.title ? 230 : 190), room = (H - 110 - top) / s.rows.length;
    const geo = s.rows.map((r) => {  // measure every row first so the whole block can sit centred in the free space
      const cols = r.cols || r.n, nr = Math.ceil(r.n / cols), head = r.lab ? 64 : 0;
      const cell = Math.min(s.cell || 90, (Wd - gap * (cols - 1)) / cols, (room - head - 40 - gap * (nr - 1)) / nr);
      return { cols, nr, head, cell, h: head + 12 + nr * cell + (nr - 1) * gap };
    });
    const total = geo.reduce((a, g) => a + g.h, 0) + 56 * (geo.length - 1);
    let y = top + Math.max(0, (H - 110 - top - total) / 2);
    s.rows.forEach((r, ri) => {
      const { cols, head, cell, h } = geo[ri];
      const gw = cols * cell + (cols - 1) * gap, gx = X0 + (Wd - gw) / 2, at = r.at == null ? s.t + 0.15 + ri * 0.4 : (ri === 0 ? Math.min(r.at, s.t + 0.15) : r.at);
      const blk = mk("dt-row" + (r.hi ? " hi" : ""), `${r.lab ? `<span class="dt-lab">${r.lab}</span><b class="dt-val"></b>` : ""}<div class="dt-grid"></div>`);
      Object.assign(blk.style, { left: gx + "px", top: y + "px", width: gw + "px" }); cam.appendChild(blk);
      const grid = blk.querySelector(".dt-grid");
      Object.assign(grid.style, { gridTemplateColumns: `repeat(${cols}, ${cell}px)`, gap: gap + "px", marginTop: (head ? 12 : 0) + "px" });
      const cells = [];
      for (let i = 0; i < r.n; i++) { const c = document.createElement("i"); c.style.width = c.style.height = cell + "px"; c.style.borderRadius = (r.round ? cell / 2 : Math.max(2, cell * 0.18)) + "px"; grid.appendChild(c); cells.push(c); }
      gsap.set(blk, { opacity: 0 }); tl.to(blk, { opacity: 1, duration: 0.25 }, at);
      const st = r.start || 0, on = cells.slice(st, st + r.lit), d = r.dur || 1.2, c = r.c || LIME;  // start: index of the first lit cell
      if (on.length) tl.to(on, Object.assign({ backgroundColor: c, boxShadow: `0 0 ${Math.max(4, cell * 0.4)}px ${c}`, duration: 0.12, stagger: on.length > 1 ? d / on.length : 0 }, ir), at + 0.2);
      const val = blk.querySelector(".dt-val");
      if (val) count(val, 0, r.val == null ? Math.round((100 * r.lit) / r.n) : r.val, at + 0.2, d, (v) => fmt(v, r.dec) + (r.unit == null ? "%" : r.unit));
      if (r.ring && on.length) {  // circle the few lit cells so 3 in 1,000 can't be missed
        const R = Math.max(70, cell * 3), c0 = st % cols, cx = gx + (c0 + Math.min(cols - c0, r.lit) / 2) * (cell + gap), cy = y + head + 12 + Math.floor(st / cols) * (cell + gap) + cell / 2;
        const ring = mk("dt-ring"); Object.assign(ring.style, { left: cx - R + "px", top: cy - R + "px", width: 2 * R + "px", height: 2 * R + "px" });
        cam.appendChild(ring); popIn(ring, r.ring === true ? at + 0.2 + d : r.ring, 0);
      }
      y += h + 56;
    });
  }

  // ---- sys: a flat architecture diagram as one world; the camera moves, requests ride the lines, the token bucket opens over it
  function sys(cam, s) {
    defaults(s, [1, 1]);
    const FX = 490, FY = 800, CW = 250, CH = 214;  // camera focus = centre of the Shorts safe zone; node card size
    const view = mk("sy-v"), world = mk("sy-w"); cam.appendChild(view); view.appendChild(world);
    [view, world].forEach((e) => e.setAttribute("data-layout-allow-overflow", ""));
    const svg = sv("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, class: "sy-l", overflow: "visible" }, world);
    const N = {}, hot = {}, nodes = [];
    (s.nodes || []).forEach((n) => {
      const d = mk("sy-n", `<img src="${n.img}"><b>${n.label}</b>${n.sub ? `<i>${n.sub}</i>` : ""}`, { left: n.x - CW / 2 + "px", top: n.y - CH / 2 + "px" });
      d.setAttribute("data-layout-allow-overlap", ""); world.appendChild(d); N[n.id] = Object.assign({ el: d }, n); nodes.push(d);
    });
    const edgePts = (a, b) => {  // the line stops at the card edges
      const dx = b.x - a.x, dy = b.y - a.y, k = Math.min(dx ? (CW / 2 + 12) / Math.abs(dx) : 9, dy ? (CH / 2 + 12) / Math.abs(dy) : 9);
      return [a.x + dx * k, a.y + dy * k, b.x - dx * k, b.y - dy * k];
    };
    (s.edges || []).forEach((e) => {
      const [x1, y1, x2, y2] = edgePts(N[e.a], N[e.b]);
      sv("line", { x1, y1, x2, y2, class: "sy-ghost" }, svg);
      const h = sv("path", { d: `M${x1} ${y1}L${x2} ${y2}`, class: "sy-hot" }, svg);
      h.setAttribute("pathLength", "1"); h.style.strokeDasharray = "1 1"; hot[e.a + ">" + e.b] = h;
      if (e.at != null) {  // dark after the hook, then draws on cue
        tl.set(h, { strokeDashoffset: 1 }, s.dim.at + 0.3); tl.to(h, Object.assign({ strokeDashoffset: 0, duration: 0.45, ease: "power2.inOut" }, ir), e.at);
      }
    });
    if (s.dim) tl.to(nodes, Object.assign({ opacity: 0.2, duration: 0.3 }, ir), s.dim.at);
    (s.lit || []).forEach((l) => {
      tl.to(N[l.id].el, Object.assign({ opacity: 1, duration: 0.15 }, ir), l.at);
      tl.fromTo(N[l.id].el, { scale: 0.84 }, Object.assign({ scale: 1, duration: 0.4, ease: "back.out(2.4)" }, ir), l.at);
    });
    if (s.all) tl.to(nodes, Object.assign({ opacity: 1, duration: 0.3 }, ir), s.all.at);
    (s.pk || []).forEach((p) => {
      const [a, b] = p.e.split(">"), [x1, y1, x2, y2] = edgePts(N[a], N[b]), d = mk("sy-pk" + (p.c ? " " + p.c : ""));
      world.appendChild(d); d.setAttribute("data-layout-allow-overlap", "");
      const [fx, fy, tx, ty] = p.rev ? [x2, y2, x1, y1] : [x1, y1, x2, y2], dur = p.dur || 0.7, st = p.stop == null ? 1 : p.stop;
      gsap.set(d, { x: fx, y: fy, opacity: 0 }); tl.set(d, { opacity: 1 }, p.at);
      tl.to(d, Object.assign({ x: fx + (tx - fx) * st, y: fy + (ty - fy) * st, duration: dur, ease: p.stop == null ? "power1.inOut" : "power2.in" }, ir), p.at);
      if (p.stop != null) tl.to(d, Object.assign({ x: fx, y: fy, duration: 0.4, ease: "power2.out" }, ir), p.at + dur);
      tl.set(d, { opacity: 0 }, p.at + dur + (p.stop != null ? 0.4 : 0));
    });
    (s.wl || []).forEach((g) => {
      const d = mk("sy-wl " + (g.cls || ""), g.text, { left: g.x + "px", top: g.y + "px" });
      d.setAttribute("data-layout-allow-overlap", ""); world.appendChild(d); gsap.set(d, { xPercent: -50, yPercent: -50, rotate: g.rot || 0 });
      if (g.now) { gsap.set(d, { opacity: g.at <= 0.1 ? 1 : 0 }); if (g.at > 0.1) tl.set(d, { opacity: 1 }, g.at); }
      else { gsap.set(d, { opacity: 0 }); tl.fromTo(d, { opacity: 0, scale: 0.5 }, Object.assign({ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }, ir), g.at); }
      if (g.out != null) tl.set(d, { opacity: 0 }, g.out);
    });
    const K = s.cam || [], place = (k) => ({ x: FX - k.x * k.z, y: FY - k.y * k.z, scale: k.z });
    gsap.set(world, Object.assign({ transformOrigin: "0 0" }, place(K[0])));
    K.slice(1).forEach((k) => tl.to(world, Object.assign({ duration: k.dur || 0.7, ease: "power3.inOut" }, place(k), ir), k.at));
    if (s.bucket) {
      const B = s.bucket, w = B.w || 640, n = B.tokens || 7, c = 112;
      const dim = mk("sy-dim"), b = mk("sy-b", `<svg viewBox="0 0 640 620" width="${w}"><path d="M120 150 C150 -30 490 -30 520 150" fill="none" stroke="#f4f4f2" stroke-width="16"/><path d="M50 150 L590 150 L520 600 L120 600 Z" fill="#2C7EE1" stroke="${INK}" stroke-width="12" stroke-linejoin="round"/><path d="M50 150 L590 150" stroke="#8fc0ff" stroke-width="12"/></svg>`, { left: B.x - w / 2 + "px", top: B.y + "px", width: w + "px" });
      const lab = mk("sy-bl", B.label || "", { left: B.x - w / 2 + "px", top: B.y - 90 + "px", width: w + "px" });
      [dim, b, lab].forEach((e) => { e.setAttribute("data-layout-allow-overlap", ""); cam.appendChild(e); gsap.set(e, { opacity: 0 }); });
      const u = w / 640, rows = [[3, 470], [3, 350], [1, 230]], coins = [];
      rows.forEach(([k, y]) => { for (let i = 0; i < k && coins.length < n; i++) {
        const d = mk("sy-coin", "T", { left: (320 + (i - (k - 1) / 2) * 128 - c / 2) * u + "px", top: y * u - c / 2 + "px", width: c * u + "px", height: c * u + "px", lineHeight: c * u - 12 + "px" });
        b.appendChild(d); coins.push(d);
      } });
      (B.wins || []).forEach(({ at: a, out: z }) => {
        [dim, lab].forEach((e) => { tl.to(e, Object.assign({ opacity: 1, duration: 0.15 }, ir), a); tl.to(e, Object.assign({ opacity: 0, duration: 0.15 }, ir), z); });
        tl.set(b, { opacity: 1 }, a); tl.fromTo(b, { y: 500 }, Object.assign({ y: 0, duration: 0.4, ease: "back.out(1.4)" }, ir), a);
        tl.to(b, Object.assign({ y: 900, duration: 0.25, ease: "power2.in" }, ir), z); tl.set(b, { opacity: 0 }, z + 0.25);
      });
      let top = coins.length - 1;
      const fly = (d, t) => tl.to(d, Object.assign({ y: -620 * u, opacity: 0, scale: 0.7, duration: 0.42, ease: "power2.in" }, ir), t);
      const events = [...(B.take || []).map((k) => [k.at, "take"]), ...(B.refill || []).map((k) => [k.at, "refill"])].sort((p, q) => p[0] - q[0]);
      events.forEach(([t, k]) => {
        if (k === "take") fly(coins[top--], t);
        else { const d = coins[++top]; tl.fromTo(d, { y: -620 * u, opacity: 1, scale: 1 }, Object.assign({ y: 0, duration: 0.5, ease: "bounce.out" }, ir), t); }
      });
      if (B.empty) for (let i = top, k = 0; i >= 0; i--, k++) fly(coins[i], B.empty.at + k * ((B.empty.dur || 0.6) / (top + 1)));
    }
    (s.veil || []).forEach((g) => {  // a dark layer over the world: instant at the hook and the loop frame, faded otherwise
      const d = mk("sy-dim"); d.setAttribute("data-layout-allow-overlap", ""); cam.appendChild(d); gsap.set(d, { opacity: g.at <= 0.1 ? 1 : 0 });
      if (g.at > 0.1) tl.to(d, Object.assign({ opacity: 1, duration: g.now ? 0.01 : 0.2 }, ir), g.at);
      if (g.out != null) tl.to(d, Object.assign({ opacity: 0, duration: 0.15 }, ir), g.out);
    });
    if (s.clock) {
      const C = s.clock, r = C.r || 60, from = C.from || 60, cir = sv("svg", { width: 2 * r + 16, height: 2 * r + 16, viewBox: `${-r - 8} ${-r - 8} ${2 * r + 16} ${2 * r + 16}` }), d = mk("sy-clk", null, { left: C.x - r - 8 + "px", top: C.y - r - 8 + "px" });
      sv("circle", { r, fill: "rgba(20,18,16,.92)", stroke: "#3a3f43", "stroke-width": 10 }, cir);
      const arc = sv("circle", { r, fill: "none", stroke: LIME, "stroke-width": 10, transform: "rotate(-90)", "stroke-linecap": "round" }, cir); arc.setAttribute("pathLength", "1"); arc.style.strokeDasharray = "1 1";
      d.appendChild(cir); const num = mk("sy-num", String(from)); d.appendChild(num); cam.appendChild(d); d.setAttribute("data-layout-allow-overlap", "");
      const o = { v: 0 };
      tl.to(o, Object.assign({ v: D, duration: D, ease: "none", onUpdate: () => { num.textContent = Math.ceil(from - o.v); arc.style.strokeDashoffset = o.v / from; } }, ir), 0);
    }
    if (s.title) {
      const d = mk("sy-t", s.title.text); cam.appendChild(d); d.setAttribute("data-layout-allow-overlap", "");
      gsap.set(d, { opacity: s.title.wins[0].at <= 0.1 ? 1 : 0 });
      s.title.wins.forEach(({ at: a, out: z }) => { if (a > 0.1) tl.set(d, { opacity: 1 }, a); if (z != null) tl.set(d, { opacity: 0 }, z); });
    }
    (s.clips || []).forEach((g, i) => {
      const v = root.querySelector('video.gv[data-k="' + i + '"]'), w = g.w || 860, x = g.x == null ? 490 - w / 2 : g.x; if (!v) return;
      gsap.set(v, { left: x + "px", top: g.y + "px", width: w + "px" }); popIn(v, g.at, g.rot || 0); tl.set(v, { opacity: 0 }, g.at + g.dur);
      if (g.cap) { const c = mk("gcap sy-cap", g.cap, { left: x + "px", top: g.y - 92 + "px", width: w + "px", zIndex: 31 }); stage.insertBefore(c, stage.querySelector(".mark")); gsap.set(c, { opacity: 0 }); tl.set(c, { opacity: 1 }, g.at + 0.05); tl.set(c, { opacity: 0 }, g.at + g.dur); }
    });
  }

  // ---- memes and logo cards on ANY shot (story.js calls this from extras): meme [{img, x, y, w, rot, at, out, cap, from}]
  function memes(cam, s) {
    (s.pics || []).forEach((p) => {  // a real photo as a clean rounded card, screen space, any shot: pics [{img, x, y, w, h, at, out, rot, cap, pos}]
      const d = mk("ca-pcard scr", `<img src="${p.img}">${p.cap ? `<span>${p.cap}</span>` : ""}`); Object.assign(d.style, px({ left: p.x, top: p.y, width: p.w, height: p.h || Math.round(p.w * 0.66) }));
      if (p.pos) d.querySelector("img").style.objectPosition = p.pos;
      d.setAttribute("data-layout-allow-overlap", ""); cam.appendChild(d);
      popIn(d, p.at == null ? s.t + 0.15 : p.at, p.rot || 0); hide(d, p.out, s);
      if (p.zoom) tl.fromTo(d.querySelector("img"), { scale: 1 }, Object.assign({ scale: p.zoom, duration: Math.max(0.1, s.end - s.t), ease: "none" }, ir), s.t);
    });
    (s.meme || []).forEach((m) => {
      const lay = m.lay || "", w = m.w || (lay === "r" ? 860 : lay === "c" ? 1080 : 520);
      const d = mk("ca-meme" + (m.logo ? " logo" : "") + (m.cut ? " cut" : "") + (lay ? " " + lay : "") + (m.cls ? " " + m.cls : ""), `<img src="${m.img}">${m.cap ? `<b>${m.cap}</b>` : ""}`);
      const at = m.at == null ? s.t + 0.2 : m.at, f = m.from || (lay === "r" ? "r" : "pop");
      if (lay === "r") Object.assign(d.style, { left: (m.x == null ? W - w - 50 : m.x) + "px", bottom: (m.y == null ? -36 : m.y) + "px", width: w + "px" });  // bleeds off the bottom only, so the caption never clips
      else if (lay === "c") {
        const dim = mk("ca-dim"); dim.setAttribute("data-layout-allow-overlap", ""); cam.appendChild(dim);
        gsap.set(dim, { opacity: 0 }); tl.to(dim, { opacity: 1, duration: 0.2 }, at);
        if (m.out != null && m.out < s.end) tl.to(dim, { opacity: 0, duration: 0.18 }, m.out);
        Object.assign(d.style, { left: (W - w) / 2 + "px", top: "50%", width: w + "px" }); gsap.set(d, { yPercent: -50 });
      } else Object.assign(d.style, { left: (m.x == null ? 1260 : m.x) + "px", top: (m.y == null ? 140 : m.y) + "px", width: w + "px" });
      d.setAttribute("data-layout-allow-overlap", ""); cam.appendChild(d);
      gsap.set(d, { opacity: 0 });
      if (f === "pop") tl.fromTo(d, { opacity: 0, scale: 0.4, rotate: (m.rot || 0) - 10 }, Object.assign({ opacity: 1, scale: 1, rotate: m.rot || 0, duration: 0.38, ease: "back.out(1.8)" }, ir), at);
      else tl.fromTo(d, { opacity: 1, x: f === "l" ? -900 : 900, rotate: m.rot || 0 }, Object.assign({ x: 0, duration: 0.42, ease: "power3.out" }, ir), at);
      if (m.out != null && m.out < s.end) tl.to(d, { opacity: 0, scale: 0.9, duration: 0.18, ease: "power1.in" }, m.out);
    });
  }

  return { xsec, planet, lava, blue, news, paper, cbars, loop, map, graph, stack, endcard, dots, sys, __extra: memes };
};
