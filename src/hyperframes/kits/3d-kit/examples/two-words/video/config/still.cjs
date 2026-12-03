// node still.cjs <project> <out.png> <t> [query] [scale]   one frame, captions hidden
const { open } = require(process.cwd() + "/src/hyperframes/kits/3d-kit/page.cjs"), fs = require("fs");
(async () => { const [root, out, t, query = "", scale = "1"] = process.argv.slice(2);
  const s = await open(root, { query, scale: +scale }); try { await s.p.addStyleTag({ content: ".cap{display:none!important}" }); fs.writeFileSync(out, await s.frame(+t, { format: "png" })); console.log(out); } finally { await s.close(); } })().catch((e) => { console.error(e.message); process.exit(1); });
