// Round-1 concept sheet. First run `node build.mjs --concepts [colour]`, then `node concepts.mjs` → output/rushborn-brand/concepts.html
import { mkdirSync, copyFileSync, readdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { MARKS, COLORWAYS, T } from "./build.mjs";

const ROOT = dirname(fileURLToPath(import.meta.url));
const OUT = join(ROOT, "../../../../output/rushborn-brand");
const IMG = join(OUT, "concepts");
mkdirSync(join(IMG, "fonts"), { recursive: true });
for (const f of readdirSync(join(ROOT, "fonts"))) copyFileSync(join(ROOT, "fonts", f), join(IMG, "fonts", f));
for (const c of ["a", "b", "c"]) {
  copyFileSync(join(ROOT, `logo-${c}/snapshots/frame-00-at-0.5s.png`), join(IMG, `logo-${c}.png`));
  copyFileSync(join(ROOT, `banner-${c}/snapshots/frame-00-at-0.5s.png`), join(IMG, `banner-${c}.png`));
}

const CONCEPTS = {
  a: ["Slash R", "The R is sliced by three speed cuts, and the slices leave red trails. It reads as raw speed."],
  b: ["Chevron R", "A pointed-bowl R pushed forward by a >> pair, the old cout<< wink turned forward. It reads cleanest at tiny sizes."],
  c: ["Crest", "An esports-style shield with the R knocked out. The most 'team badge' of the three."],
};

const sizes = (c) =>
  ["dark", "light"]
    .map(
      (m) => `<div class="sizes ${m}">${[98, 40, 24].map((s) => `<img src="concepts/logo-${c}.png" style="width:${s}px;height:${s}px" alt="">`).join("")}<span>${m}</span></div>`,
    )
    .join("");

const logoCards = Object.entries(CONCEPTS)
  .map(
    ([c, [name, blurb]]) => `
    <article class="card">
      <div class="tag">${c.toUpperCase()}</div>
      <img class="avatar" src="concepts/logo-${c}.png" alt="Concept ${c.toUpperCase()} avatar">
      <h3>${name}</h3>
      <p>${blurb}</p>
      ${sizes(c)}
    </article>`,
  )
  .join("");

const colorRows = Object.keys(CONCEPTS)
  .map(
    (c) => `<div class="cw-row"><b>${c.toUpperCase()}</b>${Object.entries(COLORWAYS)
      .map(([n, hex]) => `<figure><div class="tile">${MARKS[c]({ accent: hex, id: `cw-${c}-${n}` })}</div><figcaption>${n} <code>${hex}</code></figcaption></figure>`)
      .join("")}</div>`,
  )
  .join("");

const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rushborn concepts</title>
<style>
  @font-face { font-family: "Kanit"; font-weight: 900; font-style: italic; src: url(concepts/fonts/kanit-latin-900-italic.woff2) format("woff2"); }
  @font-face { font-family: "Barlow Condensed"; font-weight: 700; src: url(concepts/fonts/barlow-condensed-latin-700-normal.woff2) format("woff2"); }
  :root { --bg: ${T.bg}; --panel: ${T.graphite}; --fg: ${T.fg}; --muted: ${T.muted}; --accent: ${COLORWAYS.blaze}; }
  * { box-sizing: border-box; margin: 0; }
  body { background: var(--bg); color: var(--fg); font: 16px/1.5 system-ui, -apple-system, sans-serif; padding: 48px 16px 96px; }
  main { max-width: 1240px; margin: 0 auto; display: grid; gap: 64px; }
  h1 { font: italic 900 clamp(48px, 8vw, 96px)/0.95 "Kanit"; letter-spacing: -0.01em; }
  h1 em { color: var(--accent); font-style: italic; }
  h2 { font: 700 22px/1 "Barlow Condensed"; letter-spacing: .24em; text-transform: uppercase; color: var(--muted); margin-bottom: 20px; }
  h2 b { color: var(--accent); }
  .lede { color: var(--muted); max-width: 64ch; margin-top: 16px; }
  .lede b { color: var(--fg); }
  .grid3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
  .card { position: relative; background: var(--panel); border-radius: 16px; padding: 24px; display: grid; gap: 10px; }
  .card .tag { position: absolute; top: 18px; left: 18px; font: italic 900 28px/1 "Kanit"; color: var(--accent); }
  .avatar { width: min(260px, 70%); aspect-ratio: 1; border-radius: 50%; justify-self: center; margin: 8px 0 6px; }
  .card h3 { font: italic 900 30px/1 "Kanit"; }
  .card p { color: var(--muted); font-size: 15px; min-height: 4.5em; }
  .sizes { display: flex; align-items: center; gap: 14px; padding: 12px 14px; border-radius: 10px; }
  .sizes img { border-radius: 50%; flex: none; }
  .sizes span { margin-left: auto; font: 700 13px/1 "Barlow Condensed"; letter-spacing: .2em; text-transform: uppercase; color: #777; }
  .sizes.dark { background: #0f0f0f; }
  .sizes.light { background: #ffffff; }
  .tabs { display: flex; gap: 8px; margin-bottom: 20px; flex-wrap: wrap; }
  .tabs button { font: italic 900 20px/1 "Kanit"; color: var(--fg); background: var(--panel); border: 2px solid transparent; border-radius: 999px; padding: 10px 22px; cursor: pointer; }
  .tabs button[aria-pressed="true"] { border-color: var(--accent); color: var(--accent); }
  .yt { background: #0f0f0f; border-radius: 16px; overflow: hidden; padding: 20px; }
  .strip { width: 100%; aspect-ratio: 2560 / 423; border-radius: 12px; overflow: hidden; }
  .strip img { width: 100%; height: 100%; object-fit: cover; object-position: center; display: block; }
  .strip.mobile { aspect-ratio: 1546 / 423; max-width: 420px; }
  .strip.mobile img { width: 165.6%; height: auto; max-width: none; margin: -32.86% 0 0 -32.8%; object-fit: fill; }
  .who { display: flex; gap: 20px; align-items: center; padding: 20px 4px 4px; }
  .who img { width: clamp(72px, 12vw, 150px); aspect-ratio: 1; border-radius: 50%; flex: none; }
  .who h3 { font: 700 clamp(24px, 3.4vw, 36px)/1.1 system-ui, sans-serif; }
  .who p { color: #aaa; font-size: 14px; }
  .sub { margin-top: 12px; display: inline-block; background: #f1f1f1; color: #0f0f0f; font-weight: 600; font-size: 14px; border-radius: 999px; padding: 8px 16px; }
  .views { display: grid; grid-template-columns: 1fr 1.6fr; gap: 20px; margin-top: 20px; align-items: start; }
  @media (max-width: 800px) { .views { grid-template-columns: 1fr; } }
  .view { background: var(--panel); border-radius: 16px; padding: 18px; display: grid; gap: 10px; }
  .view h4 { font: 700 15px/1 "Barlow Condensed"; letter-spacing: .2em; text-transform: uppercase; color: var(--muted); }
  .tv { position: relative; border-radius: 10px; overflow: hidden; }
  .tv img { width: 100%; display: block; }
  .tv .safe { position: absolute; left: 19.8%; top: 35.3%; width: 60.4%; height: 29.4%; outline: 2px dashed #22ff88; }
  .tv .desk { position: absolute; left: 0; top: 35.3%; width: 100%; height: 29.4%; outline: 2px dashed #ffcc00; }
  .legend { font-size: 13px; color: var(--muted); }
  .legend i { font-style: normal; padding: 0 4px; border-radius: 4px; }
  .cw-row { display: grid; grid-template-columns: 40px repeat(3, 1fr); gap: 16px; align-items: center; margin-bottom: 16px; }
  .cw-row b { font: italic 900 28px/1 "Kanit"; color: var(--muted); }
  .cw-row figure { display: grid; gap: 8px; }
  .tile { background: var(--panel); border-radius: 14px; padding: 18px 10px; }
  .tile svg { width: 100%; height: auto; display: block; }
  figcaption { font: 700 14px/1 "Barlow Condensed"; letter-spacing: .18em; text-transform: uppercase; color: var(--muted); }
  code { font: 12px ui-monospace, monospace; letter-spacing: 0; color: #666; }
  .next { background: var(--panel); border-left: 4px solid var(--accent); border-radius: 12px; padding: 20px 24px; }
  .next b { color: var(--accent); }
</style>
</head>
<body>
<main>
  <header>
    <h1>RUSH<em>BORN</em></h1>
    <p class="lede"><b>Round 1: pick a logo and a colour.</b> This is the new name for @mercynik2019 (13.3K subs). The @rushborn handle looked unclaimed on 29 Sep. Every mark below is the same custom angular R, drawn for this channel rather than taken from a font.</p>
  </header>

  <section>
    <h2><b>01</b> &nbsp;Logo / profile picture</h2>
    <div class="grid3">${logoCards}
    </div>
  </section>

  <section>
    <h2><b>02</b> &nbsp;Channel page preview</h2>
    <div class="tabs" role="group" aria-label="Concept">
      ${Object.entries(CONCEPTS).map(([c, [n]], i) => `<button data-c="${c}" aria-pressed="${i === 0}">${c.toUpperCase()} · ${n}</button>`).join("")}
    </div>
    <div class="yt">
      <div class="strip"><img class="js-banner" src="concepts/banner-a.png" alt="Banner, desktop crop"></div>
      <div class="who">
        <img class="js-logo" src="concepts/logo-a.png" alt="Avatar">
        <div><h3>Rushborn</h3><p>@rushborn · 13.3K subscribers · 328 videos</p><p>Born to rush. Gameplay, clutches and highlights from any game worth playing.</p><span class="sub">Subscribe</span></div>
      </div>
    </div>
    <div class="views">
      <div class="view"><h4>Phone crop · 1546×423</h4><div class="strip mobile"><img class="js-banner" src="concepts/banner-a.png" alt="Banner, phone crop"></div></div>
      <div class="view"><h4>TV · full 2560×1440</h4><div class="tv"><img class="js-banner" src="concepts/banner-a.png" alt="Banner, full"><div class="desk"></div><div class="safe"></div></div>
        <p class="legend"><i style="outline:2px dashed #ffcc00">desktop strip</i> &nbsp; <i style="outline:2px dashed #22ff88">all-device safe area</i></p></div>
    </div>
  </section>

  <section>
    <h2><b>03</b> &nbsp;Colourways</h2>
    ${colorRows}
  </section>

  <section class="next">
    <p>Reply with a <b>letter + colour</b> (e.g. <b>"B, blaze"</b>). You can mix them, e.g. "A's mark with B's chevrons", or ask to drop "formerly mercy nik" from the banner. The final files are an 800 px avatar, a 2560×1440 banner, a 150 px watermark, an SVG master, and the channel text kit.</p>
  </section>
</main>
<script>
  document.querySelectorAll(".tabs button").forEach((b) => b.addEventListener("click", () => {
    document.querySelectorAll(".tabs button").forEach((x) => x.setAttribute("aria-pressed", x === b));
    document.querySelectorAll(".js-banner").forEach((i) => (i.src = "concepts/banner-" + b.dataset.c + ".png"));
    document.querySelectorAll(".js-logo").forEach((i) => (i.src = "concepts/logo-" + b.dataset.c + ".png"));
  }));
</script>
</body>
</html>
`;
writeFileSync(join(OUT, "concepts.html"), html);
console.log("wrote", join(OUT, "concepts.html"));
