// Render 3d-story shots at native 3840x2160 through <project>/film/scene.html (served by the 3d-kit page helper).
//   node src/hyperframes/kits/3d-story-kit/build/render.cjs <project> still '<spec json>' out.jpg [t...]  -> one JPEG per t
//   node src/hyperframes/kits/3d-story-kit/build/render.cjs <project> shots jobs.json                    -> each {spec, out, fps?} to MP4 (PNG for overlays)
// A spec needs "kind" and "dur" (seconds); "three" also needs "mode", and beats come as "beat_times" (seconds into the shot).
// One browser, one shot at a time (8 GB machine). Prints a line per finished shot.
const fs = require("fs"), path = require("path"), { spawn } = require("child_process"), { once } = require("events");
const { open } = require("../../3d-kit/page.cjs");
const PROJECT = path.resolve(process.argv[2] || ".");
if (!fs.existsSync(path.join(PROJECT, "film/scene.html"))) { console.error("usage: render.cjs <project> still|shots ..."); process.exit(2); }

async function encode(s, spec, out, fps = 30) {
  const frames = Math.round(spec.dur * fps);
  const ff = spawn("ffmpeg", ["-hide_banner", "-v", "error", "-y", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "mjpeg", "-i", "pipe:0",
    "-frames:v", String(frames), "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-threads", "3",
    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", out], { stdio: ["pipe", "inherit", "inherit"] });
  const done = once(ff, "exit"); ff.stdin.on("error", () => {});
  for (let i = 0; i < frames; i++) {
    const jpg = await s.frame(i / fps, { quality: 93 });
    if (!ff.stdin.write(jpg)) await once(ff.stdin, "drain");
  }
  ff.stdin.end(); const [code] = await done; if (code) throw new Error("ffmpeg failed " + out);
}

async function main() {
  const [mode, arg, ...rest] = process.argv.slice(3);
  const s = await open(PROJECT, { page: "film/scene.html", scale: 2 });
  const cdp = await s.p.createCDPSession();
  s.p.on("console", (m) => { const t = m.text(); if (/INSPECT|error|Error/.test(t)) console.log("[page]", t.slice(0, 2000)); });
  const load = async (spec) => {
    await cdp.send("Emulation.setDefaultBackgroundColorOverride", spec.kind === "overlay" ? { color: { r: 0, g: 0, b: 0, a: 0 } } : {});
    await s.p.evaluate((sp) => window.__load(sp), spec); s.lastT = undefined;
  };
  try {
    if (mode === "still") {
      const spec = JSON.parse(arg), out = rest[0], ts = rest.slice(1).map(Number);
      await load(spec);
      for (const t of ts.length ? ts : [spec.dur / 2]) {
        const buf = await s.frame(t, { format: spec.kind === "overlay" ? "png" : "jpeg", quality: 92 });
        const f = ts.length > 1 ? out.replace(/(\.\w+)$/, `-${t}$1`) : out; fs.writeFileSync(f, buf); console.log("wrote", f);
      }
    } else if (mode === "shots") {
      for (const job of JSON.parse(fs.readFileSync(arg, "utf8"))) {
        const t0 = Date.now(); await load(job.spec);
        if (job.spec.kind === "overlay") fs.writeFileSync(job.out, await s.frame(job.at ?? 1, { format: "png" }));
        else await encode(s, job.spec, job.out, job.fps);
        console.log(`shot ${path.basename(job.out)} ${((Date.now() - t0) / 1000).toFixed(1)} s`);
      }
    } else throw new Error("mode: still | shots");
  } finally { await s.close(); }
}
main().catch((e) => { console.error(e); process.exit(1); });
