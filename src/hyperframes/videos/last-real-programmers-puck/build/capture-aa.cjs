// v3 (2026-11-03): Artificial Analysis leaderboard, header + top rows incl. the sticky model column -> assets/img/ev-aa.png + .json (css px, hl = row boxes)
// usage: node build/capture-aa.cjs
const puppeteer = require(require("path").join(process.env.HOME, ".npm/_npx/057719ec5b9b5cc4/node_modules/puppeteer-core"));
const fs = require("fs");
const CH = `${process.env.HOME}/.cache/hyperframes/chrome/chrome-headless-shell`;
const g = fs.readdirSync(CH).filter((x) => x.startsWith("mac_arm-")).sort().pop();
(async () => {
  const b = await puppeteer.launch({ executablePath: `${CH}/${g}/chrome-headless-shell-mac-arm64/chrome-headless-shell`, headless: true });
  const p = await b.newPage();
  await p.setUserAgent("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36");
  await p.setViewport({ width: 1400, height: 1000, deviceScaleFactor: 3 });
  await p.emulateMediaFeatures([{ name: "prefers-color-scheme", value: "light" }]);
  await p.goto("https://artificialanalysis.ai/leaderboards/models", { waitUntil: "networkidle2", timeout: 90000 });
  await new Promise((r) => setTimeout(r, 5000));
  const r = await p.evaluate(() => {
    document.querySelectorAll("header,nav,[class*=cookie],[id*=cookie]").forEach((e) => (e.style.display = "none"));
    const th = [...document.querySelectorAll("th,div")].find((e) => e.children.length < 3 && /Intelligence Index/.test(e.textContent || "") && e.getBoundingClientRect().height < 80);
    let t = th; while (t && !/table|grid/i.test(t.tagName + " " + (t.getAttribute("role") || "") + " " + (t.className || ""))) t = t.parentElement;
    const tb = (t || th).getBoundingClientRect();
    const rows = {};
    for (const name of ["Gemini 4 Carbon (high)", "Claude Opus 5.5 (max with fallback)", "GPT-6 Astra (max)"]) {
      const el = [...document.querySelectorAll("td,div,span,a")].find((e) => e.children.length === 0 && (e.textContent || "").trim() === name);
      if (el) rows[name] = el;
    }
    const top = (t || th).getBoundingClientRect().top;  // viewport px; + scrollY below = page px (no scrolling: the page smooth-scrolls)
    const out = {};
    for (const [k, el] of Object.entries(rows)) { const q = el.getBoundingClientRect(); out[k] = [[q.left - 30, q.top - top - 14, 1340, q.height + 28]]; }
    return { x: (t || th).getBoundingClientRect().left, y: top + window.scrollY, w: Math.min(1360, (t || th).getBoundingClientRect().width), hl: out };
  });
  await new Promise((q) => setTimeout(q, 800));
  const H = 470;
  await p.screenshot({ path: "assets/img/ev-aa.png", clip: { x: r.x, y: r.y, width: r.w, height: H }, captureBeyondViewport: true });
  fs.writeFileSync("assets/img/ev-aa.json", JSON.stringify({ w: r.w, h: H, hl: r.hl }));
  console.log(JSON.stringify(r));
  await b.close();
})();
