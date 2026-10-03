// Rushborn brand generator: one source of truth for the R marks.
// node build.mjs [accent]  → writes logo-a/, logo-b/, logo-c/, banner/ (static HyperFrames stills)
import { mkdirSync, writeFileSync, copyFileSync, readdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = dirname(fileURLToPath(import.meta.url));

export const COLORWAYS = {
  blaze: "#FF3B1F",
  volt: "#C8FF1A",
  ice: "#1FD1FF",
};
export const T = { bg: "#0B0B0E", graphite: "#16161B", fg: "#F4F4F5", muted: "#8A8A96" };

// ── Letterforms (200-unit box, upright; skewed by the caller) ──────────────
// Angular R: chamfered bowl, heavy stem, straight kicked leg.
const R_OUTER = "M24 16 L144 16 L172 44 L172 88 L160 104 L184 184 L136 184 L104 120 L68 120 L68 184 L24 184 Z";
const R_COUNTER = "M68 52 L124 52 L132 60 L132 76 L124 84 L68 84 Z";
// Pointed-bowl R: the bowl is a forward chevron.
const RP_OUTER = "M24 16 L124 16 L176 68 L138 110 L184 184 L134 184 L96 120 L68 120 L68 184 L24 184 Z";
const RP_COUNTER = "M68 52 L110 52 L126 68 L110 84 L68 84 Z";

const skew = (deg, inner) => `<g transform="translate(100 100) skewX(${-deg}) translate(-100 -100)">${inner}</g>`;
const CUTS = [
  { y: 62, h: 8 },
  { y: 100, h: 8 },
  { y: 146, h: 8 },
];

// A. Slash R — sliced letter, the slices leave accent trails.
export function markA({ accent, fg = T.fg, id = "a" } = {}) {
  const trails = [
    { ...CUTS[0], len: 100 },
    { ...CUTS[1], len: 116 },
    { ...CUTS[2], len: 68 },
  ];
  const tan = Math.tan((14 * Math.PI) / 180);
  // stem's left edge after skew at a given y (pivot y=100)
  const edge = (y) => 24 + 80 - (y - 100) * tan;
  return `
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 200">
    <defs>
      <mask id="cut-${id}" maskUnits="userSpaceOnUse" x="0" y="0" width="280" height="200">
        <rect width="280" height="200" fill="#fff"/>
        ${CUTS.map((c) => `<rect x="0" y="${c.y}" width="280" height="${c.h}" fill="#000"/>`).join("")}
      </mask>
      <linearGradient id="trail-${id}" x1="1" x2="0" y1="0" y2="0">
        <stop offset="0" stop-color="${accent}"/><stop offset="1" stop-color="${accent}" stop-opacity="0"/>
      </linearGradient>
    </defs>
    ${trails
      .map((t) => {
        const x2 = edge(t.y + t.h / 2) + 14;
        return `<rect x="${x2 - t.len}" y="${t.y}" width="${t.len}" height="${t.h}" fill="url(#trail-${id})"/>`;
      })
      .join("")}
    <g mask="url(#cut-${id})">
      <g transform="translate(80 0)">${skew(14, `<path d="${R_OUTER} ${R_COUNTER}" fill="${fg}" fill-rule="evenodd"/>`)}</g>
    </g>
  </svg>`;
}

// B. Chevron R — pointed-bowl R pushed forward by a >> pair.
export function markB({ accent, fg = T.fg } = {}) {
  const chev = (x, o) =>
    `<path d="M${x} 48 L${x + 34} 100 L${x} 152 L${x + 26} 152 L${x + 60} 100 L${x + 26} 48 Z" fill="${accent}" opacity="${o}"/>`;
  return `
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 200">
    ${chev(4, 0.45)}${chev(40, 1)}
    <g transform="translate(70 0)">${skew(12, `<path d="${RP_OUTER} ${RP_COUNTER}" fill="${fg}" fill-rule="evenodd"/>`)}</g>
  </svg>`;
}

// C. Crest — slanted esports shield, R knocked out, speed lines off the left edge.
export function markC({ accent, fg = T.fg, bg = T.bg } = {}) {
  const shield = "M34 12 L176 12 L176 124 L105 190 L34 124 Z";
  const lines = [
    { y: 56, len: 58 },
    { y: 80, len: 96 },
    { y: 104, len: 40 },
  ];
  const tan = Math.tan((10 * Math.PI) / 180);
  // end each line just short of the shield outline's slanted left edge
  const edge = (y) => 50 + 105 + (34 - 105) * 1.1 - (y - 100) * tan - 12;
  return `
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 200">
    <defs><linearGradient id="cl" x1="1" x2="0"><stop offset="0" stop-color="${fg}"/><stop offset="1" stop-color="${fg}" stop-opacity="0"/></linearGradient></defs>
    ${lines
      .map((l) => {
        const x2 = edge(l.y + 4);
        return `<path d="M${x2 - l.len} ${l.y + 8} L${x2 - l.len + 2} ${l.y} L${x2 + 1.4} ${l.y} L${x2 - 0.6} ${l.y + 8} Z" fill="url(#cl)"/>`;
      })
      .join("")}
    <g transform="translate(50 0)">
      ${skew(10, `<path d="${shield}" fill="none" stroke="${fg}" stroke-width="7" transform="translate(105 101) scale(1.1) translate(-105 -101)"/>
      <path d="${shield}" fill="${accent}"/>
      <g transform="translate(105 92) scale(0.56) translate(-104 -100)"><path d="${R_OUTER} ${R_COUNTER}" fill="${bg}" fill-rule="evenodd"/></g>`)}
    </g>
  </svg>`;
}

export const MARKS = { a: markA, b: markB, c: markC };

// ── Shared page bits ───────────────────────────────────────────────────────
const fontFaces = `
  @font-face { font-family: "Kanit"; font-weight: 900; font-style: italic; src: url(assets/fonts/kanit-latin-900-italic.woff2) format("woff2"); }
  @font-face { font-family: "Kanit"; font-weight: 800; font-style: italic; src: url(assets/fonts/kanit-latin-800-italic.woff2) format("woff2"); }
  @font-face { font-family: "Barlow Condensed"; font-weight: 700; font-style: normal; src: url(assets/fonts/barlow-condensed-latin-700-normal.woff2) format("woff2"); }
  @font-face { font-family: "Barlow Condensed"; font-weight: 800; font-style: italic; src: url(assets/fonts/barlow-condensed-latin-800-italic.woff2) format("woff2"); }
  @font-face { font-family: "Barlow Condensed"; font-weight: 900; font-style: italic; src: url(assets/fonts/barlow-condensed-latin-900-italic.woff2) format("woff2"); }`;

const grain = (w, h, o = 0.13) => `
  <svg class="grain" width="${w}" height="${h}" style="position:absolute;inset:0;opacity:${o};mix-blend-mode:overlay;pointer-events:none">
    <filter id="g"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="3" seed="7" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
    <rect width="100%" height="100%" filter="url(#g)"/>
  </svg>`;

const page = ({ w, h, css, body }) => `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=${w}, height=${h}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      ${fontFaces}
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: ${w}px; height: ${h}px; overflow: hidden; background: ${T.bg}; }
      #root { position: relative; width: 100%; height: 100%; overflow: hidden; background: ${T.bg}; }
      ${css}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="${w}" data-height="${h}">
${body}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({ paused: true });
    </script>
  </body>
</html>
`;

// ── Avatar (800×800) ───────────────────────────────────────────────────────
export function avatarHtml(concept, accent, { debug = false } = {}) {
  const mark = MARKS[concept]({ accent, id: concept });
  const box = { a: [700, -51], b: [610, -52], c: [610, -54] }[concept];
  const css = `
      #glow { position: absolute; inset: 0; background:
        radial-gradient(46% 46% at 50% 52%, ${accent}40 0%, ${accent}14 45%, transparent 72%),
        radial-gradient(90% 90% at 50% 50%, ${T.graphite} 0%, ${T.bg} 70%); }
      #streaks { position: absolute; inset: -20%; background: repeating-linear-gradient(104deg, transparent 0 46px, rgba(255,255,255,.025) 46px 50px); }
      #mark { position: absolute; left: 50%; top: 50%; width: ${box[0]}px; transform: translate(${box[1]}%, -50%); filter: drop-shadow(0 18px 40px rgba(0,0,0,.55)); }
      #mark svg { width: 100%; height: auto; display: block; }
      #safe { position: absolute; inset: 0; border-radius: 50%; box-shadow: inset 0 0 0 3px #22ff88; display: ${debug ? "block" : "none"}; }`;
  const body = `
      <div id="glow"></div>
      <div id="streaks"></div>
      <div id="mark">${mark}</div>
      ${grain(800, 800, 0.1)}
      <div id="safe"></div>`;
  return page({ w: 800, h: 800, css, body });
}

// ── Banner (2560×1440, safe area 1546×423 centered) ────────────────────────
export function bannerHtml(concept, accent, { debug = false, formerly = true } = {}) {
  const mark = MARKS[concept]({ accent, id: `b${concept}` });
  // horizontal speed lines living outside / behind the safe area (desktop + TV bleed)
  const lines = [
    [60, 560, 380, 6, 0.9], [120, 640, 300, 3, 0.5], [0, 700, 460, 10, 0.95], [180, 790, 260, 4, 0.6], [40, 860, 340, 6, 0.8],
    [2120, 540, 360, 5, 0.7], [2200, 610, 300, 3, 0.45], [2090, 830, 420, 9, 0.9], [2260, 900, 260, 4, 0.55], [2160, 740, 330, 6, 0.75],
  ];
  const css = `
      #bg { position: absolute; inset: 0; background:
        radial-gradient(28% 50% at 12% 50%, ${accent}33 0%, transparent 70%),
        radial-gradient(28% 50% at 90% 50%, ${accent}22 0%, transparent 70%),
        radial-gradient(60% 60% at 50% 50%, ${T.graphite} 0%, ${T.bg} 75%); }
      #tex { position: absolute; inset: -10%; background: repeating-linear-gradient(104deg, transparent 0 70px, rgba(255,255,255,.022) 70px 76px); }
      .band { position: absolute; top: -10%; height: 120%; transform: skewX(-14deg); }
      .ln { position: absolute; border-radius: 2px; }
      #ghost { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); font: italic 900 560px/1 "Kanit"; letter-spacing: -0.02em;
        color: transparent; -webkit-text-stroke: 2px rgba(255,255,255,.05); white-space: nowrap; }
      #lockup { position: absolute; left: 507px; top: 508px; width: 1546px; height: 424px; display: flex; align-items: center; gap: 18px; }
      #mark { flex: 0 0 auto; width: ${concept === "a" ? 430 : 400}px; margin-left: ${{ a: -70, b: 0, c: -12 }[concept]}px; filter: drop-shadow(0 20px 40px rgba(0,0,0,.6)); }
      #mark svg { width: 100%; height: auto; display: block; }
      #type { display: flex; flex-direction: column; gap: 10px; }
      #kicker { font: 700 34px/1 "Barlow Condensed"; letter-spacing: .32em; color: ${T.muted}; text-transform: uppercase; padding-left: 10px; }
      #kicker b { color: ${T.fg}; font-weight: 700; }
      #word { font: italic 900 208px/0.9 "Kanit"; letter-spacing: -0.012em; color: ${T.fg}; white-space: nowrap;
        -webkit-mask-image: linear-gradient(to bottom, #000 0 55%, transparent 55% 58.5%, #000 58.5%); }
      #word em { font-style: italic; color: ${accent}; }
      #row { display: flex; align-items: center; gap: 30px; padding-left: 8px; }
      #tag { white-space: nowrap; font: italic 900 56px/1 "Barlow Condensed"; letter-spacing: .03em; color: ${T.bg}; background: ${accent}; padding: 6px 26px 8px; transform: skewX(-14deg); }
      #tag span { display: inline-block; transform: skewX(14deg); }
      #genres { white-space: nowrap; font: 700 36px/1 "Barlow Condensed"; letter-spacing: .16em; color: ${T.fg}; opacity: .82; }
      #genres i { font-style: normal; color: ${accent}; padding: 0 .35em; }
      #safe { position: absolute; left: 507px; top: 508px; width: 1546px; height: 424px; outline: 3px dashed #22ff88; display: ${debug ? "block" : "none"}; }
      #desk { position: absolute; left: 0; top: 508px; width: 2560px; height: 424px; outline: 3px dashed #ffcc00; display: ${debug ? "block" : "none"}; }`;
  const body = `
      <div id="bg"></div>
      <div id="tex"></div>
      <div class="band" style="left:180px;width:90px;background:${T.graphite}"></div>
      <div class="band" style="left:300px;width:22px;background:${accent};opacity:.55"></div>
      <div class="band" style="left:2270px;width:120px;background:${T.graphite}"></div>
      <div class="band" style="left:2420px;width:18px;background:${accent};opacity:.4"></div>
      <div id="ghost">RUSHBORN</div>
      ${lines
        .map(([x, y, w, h, o]) => {
                    return `<div class="ln" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;opacity:${o};background:linear-gradient(90deg, transparent, ${h >= 6 ? accent : T.fg})"></div>`;
        })
        .join("\n      ")}
      <div id="lockup">
        <div id="mark">${mark}</div>
        <div id="type">
          <div id="kicker"><b>@rushborn</b>${formerly ? " &nbsp;//&nbsp; formerly mercy nik" : ""}</div>
          <div id="word">RUSH<em>BORN</em></div>
          <div id="row">
            <div id="tag"><span>BORN TO RUSH</span></div>
            <div id="genres">GAMEPLAY<i>/</i>CLUTCHES<i>/</i>HIGHLIGHTS</div>
          </div>
        </div>
      </div>
      ${grain(2560, 1440, 0.12)}
      <div id="desk"></div>
      <div id="safe"></div>`;
  return page({ w: 2560, h: 1440, css, body });
}

// ── Emit projects ──────────────────────────────────────────────────────────
const hfJson = JSON.stringify(
  {
    $schema: "https://hyperframes.heygen.com/schema/hyperframes.json",
    registry: "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
    paths: { blocks: "compositions", components: "compositions/components", assets: "assets" },
    media: { autoProxy: true },
  },
  null,
  2,
);

function emit(dir, html) {
  const out = join(ROOT, dir);
  mkdirSync(join(out, "assets/fonts"), { recursive: true });
  for (const f of readdirSync(join(ROOT, "fonts"))) copyFileSync(join(ROOT, "fonts", f), join(out, "assets/fonts", f));
  writeFileSync(join(out, "hyperframes.json"), hfJson + "\n");
  writeFileSync(join(out, "index.html"), html);
  console.log("wrote", dir);
}

// Final brand (round 1 picked A · Slash R, Ice, no "formerly" line — 2026-09-29).
export const FINAL = { concept: "a", accent: COLORWAYS.ice, formerly: false };

// node build.mjs                      → logo/ + banner/ (final)
// node build.mjs --concepts [colour]  → logo-{a,b,c}/ + banner-{a,b,c}/ for a concept sheet
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const debug = process.argv.includes("--debug");
  if (process.argv.includes("--concepts")) {
    const pos = process.argv.slice(2).filter((a) => !a.startsWith("--"));
    const accent = COLORWAYS[pos[0] ?? "blaze"] ?? pos[0];
    for (const c of ["a", "b", "c"]) {
      emit(`logo-${c}`, avatarHtml(c, accent, { debug }));
      emit(`banner-${c}`, bannerHtml(c, accent, { debug, formerly: !process.argv.includes("--no-formerly") }));
    }
  } else {
    const { concept, accent, formerly } = FINAL;
    emit("logo", avatarHtml(concept, accent, { debug }));
    emit("banner", bannerHtml(concept, accent, { debug, formerly }));
    const master = MARKS[concept]({ accent, id: "rb" }).trim().replace("<svg ", '<svg width="1400" height="1000" ');
    writeFileSync(join(ROOT, "mark.svg"), `<?xml version="1.0" encoding="UTF-8"?>\n${master}\n`);
    writeFileSync(
      join(ROOT, "watermark.html"),
      `<!doctype html><meta charset="utf-8"><style>html,body{margin:0;width:150px;height:150px;background:transparent;display:grid;place-items:center}svg{width:146px;height:auto;display:block;filter:drop-shadow(0 2px 3px rgba(0,0,0,.45))}</style>${master}`,
    );
    console.log("wrote mark.svg, watermark.html");
  }
}
