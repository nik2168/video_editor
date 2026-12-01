// Shared by render/grab/smoke: serve a project, open it in headless Chrome (Metal), fail on the FIRST page error instead of waiting out the timeout.
const path = require("path"), fs = require("fs"), http = require("http");
const NPX = path.join(process.env.HOME, ".npm/_npx");
const pp = fs.readdirSync(NPX).map((d) => path.join(NPX, d, "node_modules/puppeteer-core")).find((p) => fs.existsSync(p));
if (!pp) throw new Error("no cached puppeteer-core: run `npx -y puppeteer-core` once");
const puppeteer = require(pp), CH = `${process.env.HOME}/.cache/hyperframes/chrome/chrome-headless-shell`;
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".wav": "audio/wav", ".glb": "model/gltf-binary", ".woff2": "font/woff2", ".wasm": "application/wasm", ".css": "text/css", ".svg": "image/svg+xml" };
exports.open = async (root, { page = "index.html", query = "", scale = 1 } = {}) => {
  root = path.resolve(root);
  const srv = http.createServer((q, r) => { const f = path.join(root, path.normalize("/" + decodeURIComponent(q.url.split("?")[0]))); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": TYPES[path.extname(f)] || "application/octet-stream" }); r.end(d); }); }).listen(0, "127.0.0.1");
  const v = fs.readdirSync(CH).filter((x) => x.startsWith("mac_arm-")).sort().pop();
  const b = await puppeteer.launch({ executablePath: `${CH}/${v}/chrome-headless-shell-mac-arm64/chrome-headless-shell`, protocolTimeout: 300000, args: ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"] });
  const close = async () => { await b.close().catch(() => {}); srv.close(); };
  try {
    const html = fs.readFileSync(path.join(root, page), "utf8"), tag = (html.match(/<div id="root"[^>]*>/) || [""])[0], at = (n) => +(tag.match(new RegExp(`data-${n}="([\\d.]+)"`)) || [])[1];
    const W = at("width") || 1080, H = at("height") || 1920, DUR = at("duration"), audio = (html.match(/<audio[^>]*src="([^"]+)"/) || [])[1];
    const p = await b.newPage(), s = { b, p, W, H, DUR, root, audio: audio && path.join(root, audio), err: null, close };
    let fail; const failed = new Promise((_, j) => { fail = j; }); failed.catch(() => {});
    const die = (m) => { if (!s.err) { s.err = m; fail(new Error(m)); } };
    p.on("pageerror", (e) => die("page error: " + (e.stack || e.message || e).toString().slice(0, 500)));
    p.on("response", (r) => { if (r.status() >= 400 && /\.m?js$/.test(new URL(r.url()).pathname)) die("missing module: " + r.url()); });   // a missing model/texture may be optional (tryLoad), a missing script never is
    p.on("console", (m) => { const t = m.text(); if (/CONTEXT_LOST|Context Lost|computeBoundingSphere.*NaN|shader error/i.test(t)) die(t.slice(0, 400)); else if (process.env.DEBUG) console.log("[page]", t.slice(0, 300)); });
    await p.setViewport({ width: W, height: H, deviceScaleFactor: scale });
    await p.goto(`http://127.0.0.1:${srv.address().port}/${page}?${query}`, { waitUntil: "load" });
    await Promise.race([failed, p.waitForFunction("window.__ready === true", { timeout: +(process.env.TMO || 120000) }).catch(() => { throw new Error(s.err || "page never became ready (window.__ready)"); })]);
    await p.evaluate(() => { const caps = [...document.querySelectorAll(".cap")].map((e) => [e, +e.dataset.start, +e.dataset.start + +e.dataset.duration]);
      window.__show = (t) => { window.__at(t); for (const [e, a, b] of caps) e.style.visibility = t >= a && t < b ? "visible" : "hidden"; }; });
    const cdp = await p.createCDPSession();
    s.frame = async (t, { format = "jpeg", quality = 95 } = {}) => { if (s.lastT === undefined || Math.abs(t - s.lastT) > 0.1) await p.evaluate((t) => window.__show(t), t); s.lastT = t;   /* a jump (new chunk / world switch): draw once to warm up, the first draw came out without the grade (two-words 30.00 s) */
      await p.evaluate((t) => window.__show(t), t); if (s.err) throw new Error(s.err);
      const { data } = await cdp.send("Page.captureScreenshot", { format, ...(format === "jpeg" ? { quality } : {}), clip: { x: 0, y: 0, width: W, height: H, scale: Math.max(1, scale) } }); return Buffer.from(data, "base64"); };
    return s;
  } catch (e) { await close(); throw e; }
};
