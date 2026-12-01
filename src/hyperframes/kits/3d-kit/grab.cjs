// node grab.cjs <project> <outdir> "<query>" t1 t2 ...   stills, plus <outdir>/sheet.jpg. SCALE=0.5 default, PNG=1, PAGE=index.html
const { open } = require("./page.cjs"), fs = require("fs"), path = require("path"), { execFileSync } = require("child_process");
(async () => {
  const [root, out, query, ...ts] = process.argv.slice(2), png = !!process.env.PNG; fs.mkdirSync(out, { recursive: true });
  const s = await open(root, { page: process.env.PAGE, query, scale: +(process.env.SCALE || 0.5) }), files = [];
  try { for (const t of ts) { const f = path.join(out, `${t}.${png ? "png" : "jpg"}`); fs.writeFileSync(f, await s.frame(+t, { format: png ? "png" : "jpeg" })); files.push(f); console.log(f); } } finally { await s.close(); }
  if (files.length > 1) { const sheet = path.join(out, "sheet.jpg"), list = path.join(out, ".list.txt"); fs.writeFileSync(list, files.map((f) => `file '${path.resolve(f)}'`).join("\n"));
    execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", list, "-vf", `scale=360:-2,tile=${Math.min(6, files.length)}x${Math.ceil(files.length / 6)}`, "-frames:v", "1", "-q:v", "3", sheet]); fs.unlinkSync(list); console.log(sheet); }
})().catch((e) => { console.error("FAILED", e.message); process.exit(1); });
