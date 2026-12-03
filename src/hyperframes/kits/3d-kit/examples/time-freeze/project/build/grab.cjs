const path = require("path"), fs = require("fs");
// node build/grab.cjs <outdir> <query> t1 t2 ...  -> outdir/<t>.jpg stills (half size) of index.html?<query>
// The page exposes window.__at(t) once window.__ready is true.
const NPX = path.join(process.env.HOME, ".npm/_npx");   // any cached puppeteer-core (npx cache dirs come and go)
const puppeteer = require(fs.readdirSync(NPX).map((d) => path.join(NPX, d, "node_modules/puppeteer-core")).find((p) => fs.existsSync(p)));
const CH = `${process.env.HOME}/.cache/hyperframes/chrome/chrome-headless-shell`;
const v = fs.readdirSync(CH).filter((x) => x.startsWith("mac_arm-")).sort().pop();
const [out, query, ...ts] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const ROOT = path.resolve(__dirname, ".."), TYPES = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".wav": "audio/wav", ".glb": "model/gltf-binary", ".hdr": "application/octet-stream", ".woff2": "font/woff2" };
const srv = require("http").createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split("?")[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": TYPES[path.extname(f)] || "application/octet-stream", "Content-Length": d.length }); r.end(d); }); }).listen(0);
(async () => {
  const b = await puppeteer.launch({ executablePath: `${CH}/${v}/chrome-headless-shell-mac-arm64/chrome-headless-shell`,
    args: ["--allow-file-access-from-files", "--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage(); const [VW, VH] = (process.env.VIEW || "1080x1920").split("x").map(Number); await p.setViewport({ width: VW, height: VH, deviceScaleFactor: 1 });
  p.on("console", (m) => { if (/error|warn/i.test(m.type())) console.log("[page]", m.text().slice(0, 300)); });
  p.on("pageerror", (e) => console.log("[pageerror]", e.message));
  let dead = false; p.on("pageerror", () => { dead = true; });
  await p.goto(`http://127.0.0.1:${srv.address().port}/${process.env.PAGE || "index.html"}?` + (query || ""), { waitUntil: "load" });
  await p.waitForFunction("window.__ready === true", { timeout: +(process.env.TMO || 180000) }).catch(() => {});
  if (dead || !(await p.evaluate("window.__ready"))) { console.log("page failed"); await b.close(); srv.close(); process.exit(1); }
  if (process.env.EVAL) console.log("EVAL", JSON.stringify(await p.evaluate(process.env.EVAL)));
  for (const t of ts) {
    await p.evaluate((t) => { window.__at(+t); document.querySelectorAll('.cap').forEach((e) => { const a = +e.dataset.start, d = +e.dataset.duration; e.style.visibility = t >= a && t < a + d ? 'visible' : 'hidden'; }); }, +t);
    const PNG = process.env.PNG, f = path.join(out, `${String(t).replace(/[^\w.]/g, "_")}.${PNG ? "png" : "jpg"}`);
    await p.screenshot({ path: f, ...(PNG ? { type: "png" } : { type: "jpeg", quality: 80 }), clip: { x: 0, y: 0, width: VW, height: VH } });
    console.log(f);
  }
  await b.close(); srv.close();
})();
