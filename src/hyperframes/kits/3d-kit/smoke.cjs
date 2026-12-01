// node smoke.cjs <project> [step=0.5]   one tiny frame every step seconds, whole timeline. Throws on exceptions, NaN matrices (kit fx.js checks the scene), lost GL context.
const { open } = require("./page.cjs");
(async () => {
  const [root, step = 0.5] = process.argv.slice(2), t0 = Date.now(), s = await open(root, { page: process.env.PAGE, query: "smoke", scale: 0.1 }); let t = 0, bad = null, n = 0;
  try { for (; t < s.DUR; t += +step, n++) { const r = await s.p.evaluate((t) => { try { window.__show(t); const c = window.__camera; if (c && ![...c.matrixWorld.elements, ...c.projectionMatrix.elements].every(Number.isFinite)) return "camera matrix is NaN"; return null; } catch (e) { return e.stack; } }, t); if (r || s.err) { bad = r || s.err; break; } } }
  finally { await s.close(); }
  if (bad) { console.error(`SMOKE FAILED at ${t.toFixed(2)} s: ${bad}`); process.exit(1); }
  console.log(`smoke ok: ${n} frames, 0-${s.DUR} s, ${((Date.now() - t0) / 1000).toFixed(1)} s`);
})().catch((e) => { console.error("SMOKE FAILED", e.message); process.exit(1); });
