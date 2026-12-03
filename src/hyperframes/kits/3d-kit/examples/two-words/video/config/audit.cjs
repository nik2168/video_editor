// node videos/two-words/config/audit.cjs [query] [t0 t1]   steps the film at 60 fps (pose only) and reports motion spikes off cuts, camera occluders, wrist bend.
// Run from the repo root. Exit 1 when something is flagged.
const { open } = require(process.cwd() + "/src/hyperframes/kits/3d-kit/page.cjs");
(async () => { const [query = "", t0 = "0", t1 = "71"] = process.argv.slice(2), FPS = 60;
  const s = await open("src/hyperframes/videos/two-words", { query, scale: 0.1 });
  try { const r = await s.p.evaluate((t0, t1, FPS) => { const out = [], cuts = window.__cuts; for (let i = Math.round(t0 * FPS); i <= Math.round(t1 * FPS); i++) { const t = i / FPS, p = window.__probe(t); p.t = t; p.occ = window.__occluded ? window.__occluded() : null; out.push(p); } return { out, cuts }; }, +t0, +t1, FPS);
    const { out, cuts } = r, nearCut = (t) => cuts.some((c) => Math.abs(t - c) < 2.5 / FPS) || Math.abs(t - 30) < 0.05, d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), flags = {};
    const flag = (k, t, v) => { (flags[k] ??= []).push([t, v]); };
    // velocity jump between consecutive frames (m/s per frame): body 0.30, camera 0.06; typing thumbs get 0.6 (a tap is fast by design)
    const LIM = { cam: 0.2, thumbR: 0.6, thumbL: 0.6, tipR: 0.45, tipL: 0.45 };
    for (let i = 2; i < out.length; i++) { const a = out[i - 2], b = out[i - 1], c = out[i]; if (nearCut(c.t) || nearCut(b.t) || nearCut(a.t) || a.world !== c.world) continue;
      for (const k in c.pts) { const v0 = d(b.pts[k], a.pts[k]) * FPS, v1 = d(c.pts[k], b.pts[k]) * FPS, acc = [0, 1, 2].map((j) => (c.pts[k][j] - 2 * b.pts[k][j] + a.pts[k][j]) * FPS); const j = Math.hypot(...acc); if (j > (LIM[k] ?? 0.3) * (c.t > 55 && c.t < 61.84 && k !== "cam" ? 4 : 1)) flag("jerk " + k, c.t, j); }   /* 55-61.84 = time-lapse (3.5x clip) */
      if (Math.abs(c.focus - b.focus) > 0.02 + 0.03 * b.focus) flag("focus jump", c.t, c.focus - b.focus);
      if (c.wrist) for (const sd of ["R", "L"]) if (c.wrist[sd] > 1.15) flag("wrist bend " + sd, c.t, c.wrist[sd]); }
    for (const p of out) if (p.occ) flag("occluded: " + p.occ, p.t, 1);
    let bad = 0; for (const k in flags) { const f = flags[k]; bad += f.length; const runs = []; for (const [t, v] of f) { const l = runs[runs.length - 1]; if (l && t - l[1] < 0.2) { l[1] = t; l[2] = Math.max(l[2], v); l[3]++; } else runs.push([t, t, v, 1]); }
      console.log(`${k}: ${f.length} frames  ` + runs.slice(0, 14).map((r) => `${r[0].toFixed(2)}-${r[1].toFixed(2)}(${r[2].toFixed(2)})`).join(" ") + (runs.length > 14 ? ` +${runs.length - 14} runs` : "")); }
    console.log(bad ? `AUDIT: ${bad} flags` : `audit ok: ${out.length} frames`); process.exitCode = bad ? 1 : 0;
  } finally { await s.close(); } })().catch((e) => { console.error("AUDIT FAILED", e.message); process.exit(1); });
