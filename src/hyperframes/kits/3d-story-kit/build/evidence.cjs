// Capture a real source page for a "page" shot: find the exact quoted phrase, screenshot the viewport at 4320x2700
// (1440x900 CSS px at DPR 3) with the phrase at ~45% height, and record its line boxes in <delivery>/config/evidence.json.
//   node src/hyperframes/kits/3d-story-kit/build/evidence.cjs <project> <url> "<exact phrase on the page>" <name.png>
//        [--date "June 22, 2020"] [--wait 6] [--keep-fixed] [--hide "css,selectors"]
// The phrase must match the page text exactly (whitespace-insensitive, case-sensitive); copy it from the page.
// Fixed/sticky bars (cookie banners, nav) are hidden unless --keep-fixed. Look at the PNG before using it.
const fs = require("fs"), path = require("path");
const NPX = path.join(process.env.HOME, ".npm/_npx");
const pp = fs.readdirSync(NPX).map((d) => path.join(NPX, d, "node_modules/puppeteer-core")).find((p) => fs.existsSync(p));
if (!pp) throw new Error("no cached puppeteer-core: run `npx -y puppeteer-core` once");
const puppeteer = require(pp), CH = `${process.env.HOME}/.cache/hyperframes/chrome/chrome-headless-shell`;
const REPO = path.resolve(__dirname, "../../../../..");

const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
const flag = (k) => { const i = args.indexOf(k); if (i < 0) return false; args.splice(i, 1); return true; };
const date = opt("--date", ""), wait = +opt("--wait", 6), hide = opt("--hide", ""), keepFixed = flag("--keep-fixed");
const [project, url, phrase, name] = args;
if (!name) { console.error("usage: evidence.cjs <project> <url> \"<exact phrase>\" <name.png> [--date D] [--wait S] [--keep-fixed] [--hide sel]"); process.exit(2); }
const cfg = JSON.parse(fs.readFileSync(path.join(project, "build/video.json"), "utf8"));
const delivery = path.resolve(REPO, cfg.delivery || `videos/${cfg.slug}`);
const DPR = 3, W = 1440, H = 900;

(async () => {
  const v = fs.readdirSync(CH).filter((x) => x.startsWith("mac_arm-")).sort().pop();
  const b = await puppeteer.launch({ executablePath: `${CH}/${v}/chrome-headless-shell-mac-arm64/chrome-headless-shell`, args: ["--hide-scrollbars"] });
  try {
    const p = await b.newPage();
    await p.setUserAgent("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36");
    await p.setViewport({ width: W, height: H, deviceScaleFactor: DPR });
    await p.goto(url, { waitUntil: "networkidle2", timeout: 90000 });
    await new Promise((r) => setTimeout(r, wait * 1000));
    const res = await p.evaluate(async (phrase, keepFixed, hide) => {
      if (!keepFixed) for (const e of document.querySelectorAll("body *")) { const s = getComputedStyle(e); if (s.position === "fixed" || s.position === "sticky") e.style.setProperty("display", "none", "important"); }
      if (hide) for (const e of document.querySelectorAll(hide)) e.style.setProperty("display", "none", "important");
      // whitespace-insensitive search over visible text nodes
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), map = []; let text = "", n;
      while ((n = walker.nextNode())) { const s = n.nodeValue; for (let i = 0; i < s.length; i++) { const c = /\s/.test(s[i]) ? " " : s[i]; if (c === " " && text.endsWith(" ")) continue; text += c; map.push([n, i]); } }
      const want = phrase.replace(/\s+/g, " ").trim(), at = text.indexOf(want);
      if (at < 0) return { error: "phrase not found on page" };
      if (text.indexOf(want, at + 1) >= 0) return { error: "phrase occurs more than once: quote a longer exact phrase" };
      const [sn, so] = map[at], [en, eo] = map[at + want.length - 1], r = document.createRange(); r.setStart(sn, so); r.setEnd(en, eo + 1);
      const first = r.getBoundingClientRect(); window.scrollBy(0, first.top - innerHeight * 0.45);
      await new Promise((ok) => setTimeout(ok, 800));
      const lines = [];
      for (const q of r.getClientRects()) { if (q.width < 2) continue; const l = lines.find((x) => Math.abs(x.top - q.top) < 4);
        if (l) { const right = Math.max(l.left + l.width, q.right); l.left = Math.min(l.left, q.left); l.width = right - l.left; l.height = Math.max(l.height, q.height); }
        else lines.push({ left: q.left, top: q.top, width: q.width, height: q.height }); }
      return { lines, title: document.title };
    }, phrase, keepFixed, hide);
    if (res.error) throw new Error(res.error);
    fs.mkdirSync(path.join(delivery, "assets/evidence"), { recursive: true });
    const out = path.join(delivery, "assets/evidence", name);
    await p.screenshot({ path: out, clip: { x: 0, y: 0, width: W, height: H } });
    const rects = res.lines.map((l) => [l.left, l.top, l.width, l.height].map((x) => Math.round(x * DPR)));
    const file = path.join(delivery, "config/evidence.json"), list = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, "utf8")) : [];
    const entry = { file: `assets/evidence/${name}`, url, page_title: res.title, page_date: date, phrase_exact: phrase, rects_device_px: rects, size_px: [W * DPR, H * DPR], captured: new Date().toISOString().slice(0, 10) };
    const i = list.findIndex((e) => e.file === entry.file); if (i >= 0) list[i] = entry; else list.push(entry);
    fs.writeFileSync(file, JSON.stringify(list, null, 1) + "\n");
    console.log("wrote", out, "lines", rects.length, JSON.stringify(rects));
  } finally { await b.close(); }
})().catch((e) => { console.error(e.message || e); process.exit(1); });
