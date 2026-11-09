// Real page stills for the edit (see memory real-page-captures): headless Chrome, high DPR, element clip.
// usage: node build/capture.cjs <url> <out.png> "<text inside the element to clip>" [dpr=4] [selector=table]
//        node build/capture.cjs <url> --list            (print every table's first-row text, to pick one)
const puppeteer = require(require("path").join(process.env.HOME, ".npm/_npx/057719ec5b9b5cc4/node_modules/puppeteer-core"));
const fs = require("fs");
const glob = (d) => fs.readdirSync(d).filter((x) => x.startsWith("mac_arm-")).sort().pop();
const CH = `${process.env.HOME}/.cache/hyperframes/chrome/chrome-headless-shell`;
const CHROME = `${CH}/${glob(CH)}/chrome-headless-shell-mac-arm64/chrome-headless-shell`;

(async () => {
  const [url, out, needle, dpr = "4", sel = "table"] = process.argv.slice(2);
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: true });
  const page = await browser.newPage();
  // some government sites refuse the headless-shell user agent
  await page.setUserAgent("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36");
  await page.setViewport({ width: Number(process.env.VW || 1440), height: 1000, deviceScaleFactor: out === "--list" ? 1 : Number(dpr) });
  // LIGHT=1: keep the page's light theme (paper documents read as evidence); default dark (docs on the paper stage)
  await page.emulateMediaFeatures([{ name: "prefers-color-scheme", value: process.env.LIGHT ? "light" : "dark" }]);
  if (out === "--raw") { const r = await page.goto(url, { timeout: 90000 }); fs.writeFileSync(needle, await r.buffer()); console.log("raw", needle); await browser.close(); return; }
  await page.goto(url, { waitUntil: process.env.WAIT === "dom" ? "domcontentloaded" : "networkidle2", timeout: 90000 });
  await new Promise((r) => setTimeout(r, 6000));
  // hide cookie banners and sticky chrome that would sit over the clip
  // KEEP=1 leaves headers and sticky elements alone (pages that render text invisible without them)
  if (!process.env.KEEP) {
    await page.evaluate(() => document.querySelectorAll("[class*=cookie],[id*=cookie],[class*=Cookie],header,nav").forEach((e) => (e.style.display = "none")));
    // consent walls and other fixed overlays (JetBrains, survey sites) would sit over the clip
    await page.evaluate(() => document.querySelectorAll("body *").forEach((e) => { const p = getComputedStyle(e).position; if (p === "fixed" || p === "sticky") e.style.display = "none"; }));
  }
  if (process.env.HIDE) await page.evaluate((q) => document.querySelectorAll(q).forEach((e) => (e.style.display = "none")), process.env.HIDE);
  if (out === "--save") { fs.writeFileSync(needle, await page.content()); console.log("saved", needle); await browser.close(); return; }
  if (out === "--find") {
    const r = await page.evaluate((n) => [...document.querySelectorAll("p,li,td,div,blockquote,span,h1,h2,h3")].filter((e) => e.children.length < 6 && e.innerText && e.innerText.includes(n) && e.innerText.length < 700).map((e) => e.tagName + ": " + e.innerText.replace(/\s+/g, " ").slice(0, 300)).slice(0, 6), needle);
    console.log(r.join("\n")); await browser.close(); return;
  }
  if (out === "--list") {
    const rows = await page.$$eval(sel, (els) => els.map((e, i) => `${i}: ${e.innerText.split("\n").slice(0, 3).join(" | ").slice(0, 160)}`));
    console.log(rows.join("\n"));
  } else {
    // sel "*": the smallest element (at least 300 css px wide) whose text contains the needle, then UP=n parents for context
    const handle = await page.evaluateHandle((s, n, up) => {
      const all = [...document.querySelectorAll(s === "*" ? "body *" : s)].filter((e) => e.innerText && e.innerText.includes(n));
      let el = s === "*" ? all.filter((e) => e.getBoundingClientRect().width >= 300).sort((a, b) => { const A = a.getBoundingClientRect(), B = b.getBoundingClientRect(); return A.width * A.height - B.width * B.height; })[0] : all[0];
      for (let i = 0; el && i < up; i++) el = el.parentElement;
      return el;
    }, sel, needle, Number(process.env.UP || 0));
    const el = handle && handle.asElement();
    if (!el) throw new Error(`no ${sel} contains ${JSON.stringify(needle)}`);
    await el.scrollIntoView();
    await new Promise((r) => setTimeout(r, Number(process.env.SETTLE || 800)));  // SETTLE: charts that animate in on scroll
    await el.screenshot({ path: out });
    // HL="phrase|phrase": css-px boxes of each phrase inside the clip (one per line), written to <out>.json for the edit
    if (process.env.HL) {
      const meta = await el.evaluate((root, phrases) => {
        const R = root.getBoundingClientRect(), nodes = [], w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
        let all = "";
        for (let n; (n = w.nextNode()); ) { nodes.push([n, all.length]); all += n.data; }
        const norm = (x) => x.replace(/\s+/g, " ");
        const flat = norm(all), map = [];  // flat index -> raw index
        for (let i = 0, j = 0; i < all.length; i++) { if (/\s/.test(all[i]) && i > 0 && /\s/.test(all[i - 1])) continue; map.push(i); }
        const at = (raw) => { for (let k = nodes.length - 1; k >= 0; k--) if (nodes[k][1] <= raw) return [nodes[k][0], raw - nodes[k][1]]; };
        const hl = {};
        for (const ph of phrases) {
          const f = flat.indexOf(norm(ph));
          if (f < 0) { hl[ph] = null; continue; }
          const r = document.createRange(), [a, ao] = at(map[f]), [b, bo] = at(map[f + norm(ph).length - 1]);
          r.setStart(a, ao); r.setEnd(b, bo + 1);
          const lines = [];
          for (const c of r.getClientRects()) {
            if (c.width < 1) continue;
            const l = lines.find((x) => Math.abs(x[1] - (c.top - R.top)) < 4);
            if (l) { const x1 = Math.max(l[0] + l[2], c.right - R.left); l[0] = Math.min(l[0], c.left - R.left); l[2] = x1 - l[0]; l[3] = Math.max(l[3], c.height); }
            else lines.push([c.left - R.left, c.top - R.top, c.width, c.height]);
          }
          hl[ph] = lines.map((x) => x.map((v) => Math.round(v * 10) / 10));
        }
        return { w: R.width, h: R.height, hl };
      }, process.env.HL.split("|"));
      meta.dpr = Number(dpr);
      fs.writeFileSync(out.replace(/\.png$/, ".json"), JSON.stringify(meta));
      console.log("  hl:", Object.entries(meta.hl).map(([k, v]) => `${k.slice(0, 24)}=${v ? v.length + " line(s)" : "NOT FOUND"}`).join(", "));
    }
    const box = await el.boundingBox();
    console.log(`${out}: ${Math.round(box.width)}x${Math.round(box.height)} css px @${dpr}x`);
  }
  await browser.close();
})().catch((e) => { console.error(e.message); process.exit(1); });
