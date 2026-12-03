// time-freeze FINAL picture: 2160x3840 (4K 9:16), 60 fps, 8 shutter sub-frames, captions burned in. Fully offline (local Chrome + local files).
// node build/final4k.cjs <outdir>   env: T0, T1 (seconds, default the whole film), FPS=60, CHUNK=240 (frames per segment)
// Renders in segments (outdir/chunks/cNNN.mp4). A finished segment is never redone, so if it stops for any reason just run it again:
// it carries on from the first missing segment. Each segment gets a fresh page (the film is a pure function of t).
const path = require("path"), fs = require("fs"), { spawn } = require("child_process");
const NPX = path.join(process.env.HOME, ".npm/_npx");
const puppeteer = require(fs.readdirSync(NPX).map((d) => path.join(NPX, d, "node_modules/puppeteer-core")).find((p) => fs.existsSync(p)));
const CH = `${process.env.HOME}/.cache/hyperframes/chrome/chrome-headless-shell`, v = fs.readdirSync(CH).filter((x) => x.startsWith("mac_arm-")).sort().pop();
const out = process.argv[2], FPS = +(process.env.FPS || 60), T0 = +(process.env.T0 || 0), T1 = +(process.env.T1 || 50.36), CHUNK = +(process.env.CHUNK || 240);
const N = Math.round((T1 - T0) * FPS), dir = path.join(out, "chunks"); fs.mkdirSync(dir, { recursive: true });
const ROOT = path.resolve(__dirname, ".."), TYPES = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".wav": "audio/wav", ".glb": "model/gltf-binary", ".hdr": "application/octet-stream", ".woff2": "font/woff2" };
const srv = require("http").createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split("?")[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": TYPES[path.extname(f)] || "application/octet-stream", "Content-Length": d.length }); r.end(d); }); }).listen(0);
const hms = (s) => { s = Math.max(0, Math.round(s)); const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60); return (h ? h + "h " : "") + String(m).padStart(h ? 2 : 1, "0") + "m " + String(s % 60).padStart(2, "0") + "s"; };
const chunks = []; for (let a = 0; a < N; a += CHUNK) chunks.push([a, Math.min(N, a + CHUNK)]);
const file = (i) => path.join(dir, `c${String(i).padStart(3, "0")}.mp4`);
const todo = chunks.map((c, i) => i).filter((i) => !fs.existsSync(file(i)));
const framesTodo = todo.reduce((s, i) => s + chunks[i][1] - chunks[i][0], 0);
let done = 0; const start = Date.now();
function bar() {
  const total = N - framesTodo + done, k = total / N, w = 30, per = done ? (Date.now() - start) / 1000 / done : 0;
  process.stdout.write(`\r[${"#".repeat(Math.round(k * w)).padEnd(w, ".")}] ${(100 * k).toFixed(1).padStart(5)}%  frame ${String(total).padStart(4)}/${N}  ${per ? per.toFixed(2) + " s/frame" : "starting"}  elapsed ${hms((Date.now() - start) / 1000)}  left ~${per ? hms(per * (framesTodo - done)) : "?"}   `);
}
(async () => {
  console.log(`time-freeze 4K: ${N} frames (${T0}-${T1} s at ${FPS} fps), ${chunks.length} segments, ${chunks.length - todo.length} already done`);
  if (!todo.length) { console.log("all segments already rendered"); srv.close(); return; }
  const b = await puppeteer.launch({ executablePath: `${CH}/${v}/chrome-headless-shell-mac-arm64/chrome-headless-shell`, protocolTimeout: 0,
    args: ["--allow-file-access-from-files", "--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader"] });
  for (const ci of todo) {
    const [a, z] = chunks[ci], p = await b.newPage(); await p.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 2 });
    let err = null; p.on("pageerror", (e) => { err = e.message; });
    await p.goto(`http://127.0.0.1:${srv.address().port}/index.html`, { waitUntil: "load" });
    await p.waitForFunction("window.__ready === true", { timeout: 300000 }).catch(() => {});
    if (err || !(await p.evaluate("window.__ready"))) { console.log(`\nPAGE FAILED in segment ${ci}: ${err || "not ready"}`); await b.close(); srv.close(); process.exit(1); }
    const tmp = file(ci) + ".part.mp4";
    const ff = spawn("ffmpeg", ["-loglevel", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", String(FPS), "-i", "-", "-vf", "scale=2160:3840:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "15",
      "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", String(FPS), tmp], { stdio: ["pipe", "inherit", "inherit"] });
    const closed = new Promise((res) => ff.on("close", res));
    for (let i = a; i < z; i++) {
      const t = T0 + i / FPS;
      await p.evaluate((t) => { window.__at(t); document.querySelectorAll(".cap").forEach((e) => { const s = +e.dataset.start, d = +e.dataset.duration; e.style.visibility = t >= s && t < s + d ? "visible" : "hidden"; }); }, t);
      const img = await p.screenshot({ type: "jpeg", quality: 97, clip: { x: 0, y: 0, width: 1080, height: 1920 } });
      if (!ff.stdin.write(img)) await new Promise((res) => ff.stdin.once("drain", res));
      done++; bar();
    }
    ff.stdin.end(); const code = await closed; await p.close();
    if (code !== 0) { console.log(`\nffmpeg failed on segment ${ci}`); await b.close(); srv.close(); process.exit(1); }
    fs.renameSync(tmp, file(ci));
  }
  await b.close(); srv.close(); console.log(`\npicture segments done in ${hms((Date.now() - start) / 1000)}`);
})().catch((e) => { console.log("\nRENDER ERROR: " + (e && e.stack || e)); process.exit(1); });
