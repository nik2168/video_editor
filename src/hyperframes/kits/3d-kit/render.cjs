// node render.cjs <project> preview|final|final4k [--range a b]... [--resume] [--page short.html] [--out f.mp4] [--audio f.wav] [--fps n]
// 2 s chunks in videos/<slug>/iterations/<mode>[-page]-chunks; --range re-renders only the chunks it touches and rejoins; --resume renders only missing chunks.
// A plain run always renders everything (the code may have changed). Log: <project>/renders/<mode>.log (src/tools/render-progress.sh reads it).
const { open } = require("./page.cjs"), fs = require("fs"), path = require("path"), { spawn, execFileSync } = require("child_process"), { once } = require("events");
const MODES = { preview: { fps: 15, scale: 0.5, enc: "-c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p" }, final: { fps: 60, scale: 1, enc: "-c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709" } };
MODES.final4k = { ...MODES.final, scale: 2 };   // 2x device scale: 9:16 = 2160x3840 (page.cjs captures at max(1, scale))
const a = process.argv.slice(2), root = path.resolve(a.shift()), mode = a.shift(), o = { ranges: [] };
while (a.length) { const k = a.shift(); if (k === "--range") o.ranges.push([+a.shift(), +a.shift()]); else if (k === "--resume") o.resume = true; else if (/^--(page|out|audio|fps)$/.test(k)) o[k.slice(2)] = a.shift(); else throw new Error("unknown option " + k); }
if (!MODES[mode]) throw new Error("mode must be preview, final or final4k");
const M = { ...MODES[mode], ...(o.fps && { fps: +o.fps }) }, slug = path.basename(root), page = o.page || "index.html", tag = mode + (page === "index.html" ? "" : "-" + path.basename(page, ".html"));
const it = path.resolve(__dirname, "../../../../videos", slug, "iterations"), dir = path.join(it, tag + "-chunks"), out = path.resolve(o.out || path.join(it, tag + ".mp4"));
fs.mkdirSync(dir, { recursive: true }); fs.mkdirSync(path.join(root, "renders"), { recursive: true });
const logf = fs.createWriteStream(path.join(root, "renders", tag + ".log")), log = (m) => { console.log(m); logf.write(m + "\n"); }, plog = (m) => logf.write(m + "\n");
const sh = (...x) => execFileSync(x[0], x.slice(1), { maxBuffer: 1 << 30 }), packets = (f) => +sh("ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f).toString().replace(/\D/g, "");
// blink / black check on 16-px-wide grey thumbnails: a frame unlike BOTH neighbours while the neighbours match = a one-frame flash
function inspect(f) { const w = 16, h = 16, b = sh("ffmpeg", "-v", "error", "-i", f, "-vf", `scale=${w}:${h},format=gray`, "-f", "rawvideo", "-"), n = b.length / (w * h), at = (i) => b.subarray(i * w * h, (i + 1) * w * h), d = (x, y) => { let s = 0; for (let k = 0; k < w * h; k++) s += Math.abs(x[k] - y[k]); return s / (w * h); }, r = [];
  for (let i = 1; i < n - 1; i++) { const p = at(i - 1), c = at(i), q = at(i + 1), m = Math.min(d(p, c), d(c, q)); if (m > 5 && m > 3 * d(p, q)) r.push(`one-frame flash at ${(i / M.fps).toFixed(2)} s`); }
  let dark = 0; for (let i = 0; i < n; i++) if (Math.max(...at(i)) < 8) dark++; if (dark) r.push(`${dark} fully black frames`); return r; }
(async () => {
  const t0 = Date.now(), mk = () => open(root, { page, scale: M.scale }); let first = await mk();
  const N = Math.round(first.DUR * M.fps), C = Math.round(2 * M.fps), all = []; for (let f = 0; f < N; f += C) all.push(f);
  if (!N) { await first.close(); throw new Error("no data-duration on #root"); }
  const file = (f) => path.join(dir, `c${String(f).padStart(5, "0")}.mp4`), len = (f) => Math.min(C, N - f), metaF = path.join(dir, "meta.json"), meta = JSON.stringify({ ...M, N, W: first.W, H: first.H });
  const same = fs.existsSync(metaF) && fs.readFileSync(metaF, "utf8") === meta, partial = o.resume || o.ranges.length;
  if (partial && !same) { await first.close(); throw new Error("chunks on disk have other settings or length: run a full render"); }
  const ok = (f) => fs.existsSync(file(f)) && packets(file(f)) === len(f);
  let todo = o.ranges.length ? all.filter((f) => o.ranges.some(([x, y]) => f / M.fps < y && (f + len(f)) / M.fps > x) || !ok(f)) : o.resume ? all.filter((f) => !ok(f)) : [...all];
  if (!partial) { for (const x of fs.readdirSync(dir)) if (/^c\d+\.mp4(\.part\.mp4)?$/.test(x)) fs.unlinkSync(path.join(dir, x)); fs.writeFileSync(metaF, meta); }
  const total = todo.reduce((s, f) => s + len(f), 0); let done = 0; log(`${slug} ${tag}: ${total} of ${N} frames, ${todo.length} of ${all.length} chunks, ${M.fps} fps`);
  async function chunk(s, f) { const part = file(f) + ".part.mp4", ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", String(M.fps), "-i", "-", ...M.enc.split(" "), ...(M.scale >= 1 ? ["-vf", "scale=out_color_matrix=bt709:out_range=tv"] : []), part], { stdio: ["pipe", "inherit", "inherit"] }), end = once(ff, "close"); ff.stdin.on("error", () => {});
    try { for (let i = f; i < f + len(f); i++) { if (!ff.stdin.write(await s.frame(i / M.fps))) await Promise.race([once(ff.stdin, "drain"), end]); if (++done % 5 === 0) plog("@hf-progress " + JSON.stringify({ done, total, code: "capturing" })); } } catch (e) { ff.kill(); await end; throw e; }
    ff.stdin.end(); const [c] = await end; if (c || packets(part) !== len(f)) throw new Error(`chunk ${f}: encode failed or frames missing`); fs.renameSync(part, file(f)); }
  async function worker(s) { for (let f; (f = todo.shift()) !== undefined;) { const d0 = done; for (let k = 0; ; k++) { try { await chunk(s, f); break; } catch (e) { if (k || !/CONTEXT|context lost|Target closed|Session closed/i.test(e.message)) { await s.close(); throw e; } log("retry after: " + e.message.slice(0, 120)); done = d0; await s.close(); s = await mk(); } } } await s.close(); }
  const audio = o.audio || first.audio;
  await worker(first); const tr = (Date.now() - t0) / 1000;
  const list = path.join(dir, "list.txt"), tmp = out + ".part.mp4"; fs.writeFileSync(list, all.map((f) => `file '${file(f)}'`).join("\n"));
  sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", list, ...(audio && fs.existsSync(audio) ? ["-i", audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "320k"] : []), "-c:v", "copy", "-movflags", "+faststart", tmp);
  if (packets(tmp) !== N) throw new Error(`joined file has ${packets(tmp)} frames, expected ${N}`); fs.renameSync(tmp, out);
  for (const w of inspect(out)) log("CHECK: " + w);
  plog("@hf-progress " + JSON.stringify({ done: total, total, code: "done" })); log(`${out}\n${N} frames ok, rendered ${total} in ${tr.toFixed(0)} s (${(tr / Math.max(1, total) * 1000).toFixed(0)} ms/frame)`);
})().catch((e) => { log("FAILED " + e.message); process.exitCode = 1; setTimeout(() => process.exit(1), 200); });
