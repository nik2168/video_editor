// Bottom player bar (play, live waveform, status, download) and the Details
// drawer above it (metrics, spectrogram, meters, speed chart, word highlight,
// queue). Audio streams in chunk by chunk and plays while it is generated.

import { h, secs, clock, bytes, fitCanvas, toast, MODEL_COLORS, STEPS } from "./util.js";
import { icon } from "./icons.js";
import { LivePlayer, Spectrogram } from "./audio.js";
import { currentVoiceId, findVoice, voiceName } from "./voices.js";
import { showMenu, takeMenuItems } from "./takeMenu.js";

const LOAD_STAGE = {
  init: "building graph", weights: "reading weights", finalize: "wiring weights", warmup: "warming up",
  spawn: "starting worker", session: "creating session", unloading: "unloading the previous model", ready: "ready",
};

// Seconds of silence clean-up added before the speech (only when it ran)
const padOf = (post, postfx) => (post?.steps?.includes("pad") ? (postfx?.pad_ms || 0) / 1000 : 0);

export class Player {
  constructor(ctx) {
    this.ctx = ctx;
    this.schema = ctx.schema;
    this.store = ctx.store;
    this.live = new LivePlayer();
    this.jobId = null;
    this.job = null;
    this.meta = {}; // id -> { expected, title }
    this.points = [];
    this.wordTimes = [];
    this.expected = 0;
    this.peakHold = -Infinity;
    this.peakHoldT = 0;
    this.dirty = true;
    this.buildBar();
    this.buildDetails();
    this.live.on(() => { this.paintPlay(); this.dirty = true; });
    this.store.on((s) => s.details, (open) => this.setDetails(!!open));
    this.store.on((s) => s.live, (v) => this.liveBtn.classList.toggle("on", v !== false));
    new ResizeObserver(() => { this.dirty = true; }).observe(this.wave);
    requestAnimationFrame(() => this.frame());
  }

  // --- DOM ---------------------------------------------------------------------------
  buildBar() {
    const bar = document.getElementById("playerbar");
    this.progress = h("div", { class: "progress" }, h("i"));
    this.playBtn = h("button", { class: "pplay", type: "button", disabled: true, title: "Play / pause (Space)" }, icon("play"));
    this.playBtn.addEventListener("click", () => this.togglePlay());
    this.titleT = h("div", { class: "t" }, "Nothing played yet");
    this.titleS = h("div", { class: "s" }, "Generate a take or pick one from History");
    this.wave = h("canvas", { title: "Click to seek" });
    this.waveEmpty = h("div", { class: "empty" }, "Audio appears here while it is being generated");
    this.time = h("span", { class: "ptime" }, "0:00.0 / 0:00.0");
    this.liveBtn = h("button", { class: "btn sm ghost icon-only", type: "button", title: "Play live: start playback as soon as the first audio arrives" }, icon("radio"));
    this.liveBtn.addEventListener("click", () => this.store.set({ live: this.store.get().live === false }));
    this.detailsBtn = h("button", { class: "btn sm ghost icon-only", type: "button", title: "Details: metrics, spectrogram, speed chart" }, icon("activity"));
    this.detailsBtn.addEventListener("click", () => this.store.set({ details: !this.store.get().details }));
    this.download = h("a", { class: "btn sm ghost icon-only", hidden: true, title: "Download" }, icon("download"));
    this.moreBtn = h("button", { class: "btn sm ghost icon-only", type: "button", hidden: true,
      title: "More: process audio (noise removal, pro voice, trim, loudness), restore, delete" }, icon("ellipsis"));
    this.moreBtn.addEventListener("click", () => {
      const rec = this.ctx.history?.find(this.jobId);
      if (!rec) { toast("This take is not saved yet.", "bad"); return; }
      showMenu(this.moreBtn, takeMenuItems(this.ctx, rec, { busy: this.ctx.history.busyIds().has(rec.id) }));
    });
    this.wave.addEventListener("click", (e) => {
      const r = this.wave.getBoundingClientRect();
      const dur = this.live.duration();
      if (!dur) return;
      this.live.ensure();
      this.live.seek(((e.clientX - r.left) / r.width) * Math.max(dur, this.viewTotal()));
      if (!this.live.playing) this.live.play();
      this.dirty = true;
    });
    bar.replaceChildren(this.progress, this.playBtn,
      h("div", { class: "ptitle" }, this.titleT, this.titleS),
      h("div", { class: "pwave" }, this.wave, this.waveEmpty),
      this.time,
      h("div", { class: "pacts" }, this.liveBtn, this.detailsBtn, this.download, this.moreBtn));
  }

  buildDetails() {
    const d = document.getElementById("details");
    this.drawer = d;
    const close = h("button", { class: "btn sm ghost icon-only", type: "button", title: "Close" }, icon("x"));
    close.addEventListener("click", () => this.store.set({ details: false }));
    this.jobIdEl = h("span", { class: "dim num", style: { fontSize: "12px" } });
    const defs = [["ttfa", "First audio"], ["speed", "Speed"], ["audio", "Audio"], ["elapsed", "Elapsed"], ["tok", "Tokens/s"], ["mem", "Peak memory"], ["swap", "Swap used"]];
    this.tiles = {};
    const tiles = h("div", { class: "tiles" }, defs.map(([k, label]) => {
      const kEl = h("div", { class: "k" }, label);
      const v = h("div", { class: "v" }, "–");
      this.tiles[k] = { k: kEl, v };
      return h("div", { class: "tile" }, kEl, v);
    }));
    this.specCv = h("canvas", { class: "spec" });
    this.spec = new Spectrogram(this.specCv);
    this.peakM = h("i"); this.peakHoldEl = h("b"); this.rmsM = h("i");
    this.peakV = h("span", {}, "-∞"); this.rmsV = h("span", {}, "-∞");
    const scope = h("div", { class: "scope" }, this.specCv, h("span", { class: "lbl" }, "Spectrogram (while playing)"),
      h("div", { class: "meters" },
        h("div", { class: "meter-lbl" }, h("span", {}, "PEAK"), this.peakV), h("div", { class: "meter" }, this.peakM, this.peakHoldEl),
        h("div", { class: "meter-lbl" }, h("span", {}, "RMS"), this.rmsV), h("div", { class: "meter" }, this.rmsM)));
    this.speedCv = h("canvas");
    const speed = h("div", { class: "speedbox" }, h("div", { class: "dim", style: { fontSize: "11px", fontWeight: 600, marginBottom: "6px" } }, "Audio made vs time taken"), this.speedCv);
    this.karaoke = h("div", { class: "karaoke", hidden: true });
    this.msg = h("div");
    this.queueEl = h("div", { class: "queue" });
    d.replaceChildren(
      h("div", { class: "dhead" }, h("h3", {}, "Details"), this.jobIdEl, h("span", { class: "sp" }), close),
      tiles, h("div", { class: "dgrid" }, scope, speed), this.karaoke, this.msg, this.queueEl);
  }

  setDetails(open) {
    this.drawer.hidden = !open;
    this.detailsBtn.classList.toggle("on", open);
    if (open) { this.spec.clear(); this.drawSpeed(); this.dirty = true; }
  }

  tile(k, value, unit = "", label) {
    const t = this.tiles[k];
    if (label) t.k.textContent = label;
    t.v.replaceChildren(value == null ? "–" : String(value), unit && value != null ? h("small", {}, unit) : "");
  }

  paintPlay() {
    this.playBtn.replaceChildren(icon(this.live.playing ? "pause" : "play"));
  }

  setTitle(model, title, sub, bad = false) {
    const color = MODEL_COLORS[model] || "#a1a1aa";
    this.titleT.replaceChildren(h("span", { class: "dotc", style: { background: color } }), title);
    this.titleS.textContent = sub;
    this.titleS.className = "s" + (bad ? " bad" : "");
    this.progress.style.setProperty("--c", color);
  }

  // --- server events ---------------------------------------------------------------------
  prime() { this.live.ensure(); }

  expect(id, expected) {
    const s = this.store.get();
    const name = findVoice(s, s.model, currentVoiceId(s, s.model))?.name;
    this.meta[id] = { expected, title: [name, this.schema.models[s.model].name].filter(Boolean).join(" · ") };
  }

  // A processing job (History ⋯ → Process audio). It shares the queue with takes,
  // so it never runs while a take is generating; show it on the status line.
  onProcess(job) {
    if (this.job?.status === "running") return;
    const n = job.takes || job.ids?.length || 1;
    const plural = n === 1 ? "take" : `${n} takes`;
    let sub, pct = 0, bad = false;
    if (job.status === "running") {
      const verb = STEPS.find((s) => s.key === job.step)?.verb || "Processing";
      sub = `${verb}${n > 1 ? ` · take ${Math.min(n, (job.take || 0) + 1)} of ${n}` : ""} · ${Math.round(job.pct || 0)}%`;
      pct = job.pct || 0;
    } else if (job.status === "done") sub = job.note ? `Processed ${plural} · ${job.note}` : `Processed ${plural}`;
    else if (job.status === "cancelled") sub = "Processing stopped";
    else if (job.status === "error") { sub = job.error || "Processing failed"; bad = true; }
    else return;
    if (!this.jobId) {
      this.titleT.replaceChildren("Process audio");
      this.titleS.textContent = sub;
      this.titleS.className = "s" + (bad ? " bad" : "");
    } else {
      this.titleS.textContent = sub;
      this.titleS.className = "s" + (bad ? " bad" : "");
    }
    this.progress.firstChild.style.width = `${pct}%`;
  }

  // A take was processed again: reload it if it is the one on the bar
  onHistory(ev) {
    const gone = ev.deleted_many || (ev.deleted ? [ev.deleted] : []);
    if (this.jobId && gone.includes(this.jobId)) { this.clear(); return; }
    const rec = ev.updated;
    if (!rec || rec.id !== this.jobId || this.job?.status === "running") return;
    this.showTake(rec, { autoplay: false }).catch(() => {});
  }

  // Back to the empty bar (the take on it was deleted)
  clear() {
    this.jobId = null;
    this.job = null;
    this.live.pause();
    this.live.reset(24000);
    this.points = [];
    this.wordTimes = [];
    this.titleT.replaceChildren("Nothing played yet");
    this.titleS.textContent = "Generate a take or pick one from History";
    this.titleS.className = "s";
    this.progress.firstChild.style.width = "0%";
    this.waveEmpty.hidden = false;
    this.download.hidden = true;
    this.moreBtn.hidden = true;
    this.playBtn.disabled = true;
    this.karaoke.hidden = true;
    this.msg.replaceChildren();
    this.jobIdEl.textContent = "";
    this.dirty = true;
  }

  onJob(job) {
    if (job.kind === "previews" || job.kind === "preview") return;
    if (job.kind === "process") { this.onProcess(job); return; }
    const spec = this.schema.models[job.model];
    if (job.kind !== "generate") {
      // A manual load/unload: show it only when nothing else is on the bar
      if (this.job?.status === "running") return;
      if (job.status === "running" && job.load) {
        this.setTitle(job.model, spec.name, `Loading · ${LOAD_STAGE[job.load.stage] || job.load.stage} · ${job.load.pct.toFixed(0)}%`);
        this.progress.firstChild.style.width = `${job.load.pct}%`;
      } else if (job.status === "done") {
        this.setTitle(job.model, spec.name, job.kind === "unload" ? "Unloaded" : "Loaded and ready");
        this.progress.firstChild.style.width = "0%";
      } else if (job.status === "error") {
        this.setTitle(job.model, spec.name, job.error || "Failed to load", true);
      }
      return;
    }
    if (job.id !== this.jobId) {
      if (job.status === "queued") return;
      this.startJob(job);
    }
    this.job = job;
    const m = job.metrics || {};
    const title = this.meta[job.id]?.title || spec.name;
    let sub = "";
    let pct = job.pct || 0;
    if (job.status === "running") {
      if (job.stage === "load" && job.load) {
        sub = `Loading ${spec.name} · ${LOAD_STAGE[job.load.stage] || job.load.stage} · ${job.load.pct.toFixed(0)}%`;
        pct = job.load.pct;
      } else if (job.stage === "generate" || job.stage === "split" || job.stage === "normalize") {
        const sg = job.segments;
        sub = `Generating${sg && sg.total > 1 ? ` · part ${Math.min(sg.total, (sg.current ?? 0) + 1)} of ${sg.total}` : ""}`
          + `${m.audio_s ? ` · ${secs(m.audio_s)}` : ""}${m.speed ? ` · ${m.speed.toFixed(2)}× real time` : ""}`;
      } else sub = job.stage === "postfx" ? `${STEPS.find((x) => x.key === job.step)?.verb || "Finishing"}…` : "Finishing…";
    } else if (job.status === "done") {
      sub = `${secs(job.post?.duration ?? m.audio_s)} · made in ${secs(m.gen_s)}${m.speed ? ` (${m.speed.toFixed(2)}× real time)` : ""}`;
      pct = 0;
    } else if (job.status === "cancelled") { sub = "Stopped"; pct = 0; }
    else if (job.status === "error") { sub = job.error || "Failed"; pct = 0; }
    this.setTitle(job.model, title, sub, job.status === "error");
    this.progress.firstChild.style.width = `${pct}%`;
    this.jobIdEl.textContent = `#${job.id}${job.seed != null ? ` · seed ${job.seed}` : ""}`;

    this.tile("ttfa", m.ttfa != null ? m.ttfa.toFixed(2) : null, "s");
    this.tile("speed", m.speed != null ? m.speed.toFixed(2) : null, "× RT");
    this.tile("audio", m.audio_s != null ? m.audio_s.toFixed(1) : null, "s");
    this.tile("elapsed", m.elapsed != null ? m.elapsed.toFixed(1) : null, "s");
    this.tile("tok", m.tok_s ?? null, "", "Tokens/s");
    this.tile("mem", m.peak_gb != null ? m.peak_gb.toFixed(2) : null, "GB", "Peak memory");
    this.tile("swap", m.swap_gb != null ? m.swap_gb.toFixed(2) : null, "GB", m.swap_grew_gb ? `Swap (+${m.swap_grew_gb.toFixed(2)} this take)` : "Swap used");
    this.msg.replaceChildren();
    if (job.error) this.msg.append(h("div", { class: "errbox" }, job.error));
    if (job.note) this.msg.append(h("div", { class: "infobox" }, job.note));
    if (job.status === "done" && job.post) this.msg.append(this.postInfo(job.post));
    if (job.word_spans && !this.karaokeBuilt) this.buildKaraoke(job.text, job.word_spans);
    if (job.status !== "running") this.live.generationDone = true;
    if (job.status === "done" && !this.finalLoaded) {
      this.finalLoaded = true;
      this.finish(job);
    }
  }

  postInfo(p) {
    return h("div", { class: "infobox num" },
      `${p.format.toUpperCase()} · ${(p.sample_rate / 1000).toFixed(1)} kHz · ${secs(p.duration, 2)} · peak ${p.peak_db} dB` +
      (p.lufs != null ? ` · ${p.lufs.toFixed(1)} LUFS` : "") + ` · ${bytes(p.bytes)} · ` +
      (p.steps?.length ? p.steps.join(" → ") : "raw (no processing)"));
  }

  startJob(job) {
    this.jobId = job.id;
    this.job = job;
    this.finalLoaded = false;
    this.karaokeBuilt = false;
    this.points = [];
    this.wordTimes = [];
    this.live.generationDone = false;
    this.live.pause();
    this.live.reset(this.schema.models[job.model].sample_rate);
    this.expected = this.meta[job.id]?.expected || 0;
    this.spec.clear();
    this.waveEmpty.hidden = true;
    this.download.hidden = true;
    this.moreBtn.hidden = true;
    this.playBtn.disabled = true;
    this.karaoke.hidden = true;
    this.dirty = true;
    this.drawSpeed();
  }

  onChunk(c) {
    if (c.job !== this.jobId) return;
    const bin = atob(c.pcm);
    const buf = new ArrayBuffer(bin.length);
    const u8 = new Uint8Array(buf);
    for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    if (this.live.length === 0) this.live.sr = c.sr;
    this.ctx.previewer?.stop();
    this.live.append(new Int16Array(buf), c, this.store.get().live !== false);
    this.playBtn.disabled = false;
    if (!c.silence) this.points.push([c.t, c.audio_s]);
    for (const [idx, s, e] of c.words || []) {
      const cur = this.wordTimes[idx];
      this.wordTimes[idx] = cur ? [Math.min(cur[0], s), Math.max(cur[1], e)] : [s, e];
    }
    this.dirty = true;
    this.drawSpeed();
  }

  finish(job) {
    const url = `/out/${job.file}`;
    this.download.href = `${url}?dl=1`;
    this.download.hidden = false;
    this.download.title = `Download ${job.file}`;
    this.moreBtn.hidden = false;
    const swap = async () => {
      if (this.live.live) { setTimeout(swap, 300); return; }
      try { await this.live.loadFinal(url); this.dirty = true; } catch { /* keep the streamed audio */ }
      // Trimming moved the start, so shift the word timings to match the file
      if (job.post?.trimmed_ms && this.wordTimes.length) {
        const shift = job.post.trimmed_ms[0] / 1000 - padOf(job.post, job.postfx);
        this.wordTimes = this.wordTimes.map((w) => w && [w[0] - shift, w[1] - shift]);
      }
    };
    swap();
  }

  // Show and play a finished take (from History, or reload one that was processed again)
  async showTake(rec, { autoplay = true } = {}) {
    this.ctx.previewer?.stop();
    this.jobId = rec.id;
    this.job = { ...rec, status: "done", kind: "generate" };
    this.finalLoaded = true;
    this.live.generationDone = true;
    this.live.pause();
    this.live.reset(rec.sr);
    this.points = [];
    this.wordTimes = [];
    this.expected = 0;
    this.waveEmpty.hidden = true;
    this.spec.clear();
    const s = this.store.get();
    const name = voiceName(s, rec.model, rec.params);
    this.setTitle(rec.model, [name, rec.model_name].filter(Boolean).join(" · "), rec.text.replace(/\s+/g, " ").slice(0, 120));
    this.progress.firstChild.style.width = "0%";
    this.jobIdEl.textContent = `#${rec.id}${rec.seed != null ? ` · seed ${rec.seed}` : ""}`;
    const m = rec.metrics || {};
    this.tile("ttfa", m.ttfa?.toFixed(2), "s");
    this.tile("speed", m.speed?.toFixed(2), "× RT");
    this.tile("audio", rec.duration?.toFixed(1), "s");
    this.tile("elapsed", m.elapsed?.toFixed(1), "s");
    this.tile("tok", m.tok_s, "", "Tokens/s");
    this.tile("mem", m.peak_gb?.toFixed(2), "GB", "Peak memory");
    this.tile("swap", m.swap_gb?.toFixed(2), "GB", m.swap_grew_gb ? `Swap (+${m.swap_grew_gb.toFixed(2)} this take)` : "Swap used");
    this.msg.replaceChildren(rec.post ? this.postInfo(rec.post) : "");
    this.download.href = `/out/${rec.files.final}?dl=1`;
    this.download.hidden = false;
    this.moreBtn.hidden = false;
    this.playBtn.disabled = false;
    this.karaokeBuilt = false;
    this.karaoke.hidden = true;
    if (rec.word_spans && rec.words?.length) {
      for (const [idx, a, b] of rec.words) {
        const cur = this.wordTimes[idx];
        this.wordTimes[idx] = cur ? [Math.min(cur[0], a), Math.max(cur[1], b)] : [a, b];
      }
      const shift = (rec.post?.trimmed_ms?.[0] || 0) / 1000 - padOf(rec.post, rec.postfx);
      this.wordTimes = this.wordTimes.map((w) => w && [w[0] - shift, w[1] - shift]);
      this.buildKaraoke(rec.text, rec.word_spans);
    }
    this.drawSpeed();
    this.live.ensure();
    // The file name stays the same when a take is processed again, so bust any cache
    await this.live.loadFinal(`/out/${rec.files.final}?v=${encodeURIComponent(rec.post?.bytes ?? "")}-${Date.now()}`);
    this.dirty = true;
    if (autoplay) this.live.play(0);
  }

  playingTake() {
    return this.live.playing ? this.jobId : null;
  }

  buildKaraoke(text, spans) {
    if (!spans?.length) return;
    this.karaokeBuilt = true;
    const parts = [];
    let pos = 0;
    spans.forEach(([a, b], i) => {
      if (a > pos) parts.push(document.createTextNode(text.slice(pos, a)));
      const w = h("span", { class: "w pending" }, text.slice(a, b));
      w.addEventListener("click", () => {
        const t = this.wordTimes[i];
        if (t) { this.live.seek(t[0]); if (!this.live.playing) this.live.play(t[0]); }
      });
      parts.push(w);
      pos = b;
    });
    if (pos < text.length) parts.push(document.createTextNode(text.slice(pos)));
    this.karaoke.replaceChildren(...parts);
    this.karaoke.hidden = false;
    this.wordEls = [...this.karaoke.querySelectorAll(".w")];
  }

  setQueue(items) {
    this.queueEl.replaceChildren(...(items || []).map((it) => h("div", { class: "qitem" },
      h("span", { class: "dotc", style: { background: MODEL_COLORS[it.model] } }),
      h("span", {}, it.label || `${{ generate: "Take", load: "Load", unload: "Unload" }[it.kind] || it.kind} · ${this.schema.models[it.model]?.name || it.model}`),
      h("span", { class: "sp" }), h("span", { class: "dim" }, "queued"))));
  }

  togglePlay() {
    this.live.ensure();
    if (this.live.playing) this.live.pause();
    else if (this.live.duration()) this.live.play();
  }

  viewTotal() { return Math.max(this.live.duration(), this.expected || 0); }

  // --- drawing ------------------------------------------------------------------------------
  drawWave(pos) {
    const { w, h: ht, ctx, dpr } = fitCanvas(this.wave);
    ctx.clearRect(0, 0, w, ht);
    const p = this.live;
    const n = p.length;
    if (!n) return;
    const total = Math.max(n, Math.round(this.viewTotal() * p.sr));
    const bars = Math.max(1, Math.floor(w / (3 * dpr)));
    const per = total / bars;
    const mid = ht / 2;
    const color = MODEL_COLORS[this.job?.model] || "#ededee";
    const playX = pos != null ? (pos * p.sr / total) * w : -1;
    for (let b = 0; b < bars; b++) {
      const a = Math.floor(b * per);
      if (a >= n) break;
      const e = Math.min(n, Math.floor((b + 1) * per));
      let peak = 0;
      for (let i = a; i < e; i += 3) { const v = Math.abs(p.samples[i]); if (v > peak) peak = v; }
      const bh = Math.max(2 * dpr, Math.min(1, peak * 1.15) * (ht - 4 * dpr));
      const x = b * 3 * dpr;
      ctx.fillStyle = x < playX ? color : "#4a4a52";
      ctx.fillRect(x, mid - bh / 2, 2 * dpr, bh);
    }
    if (this.job?.status === "running" && n < total) {
      ctx.fillStyle = color;
      ctx.globalAlpha = 0.5 + 0.5 * Math.sin(performance.now() / 150);
      ctx.fillRect((n / total) * w, ht * 0.25, 2 * dpr, ht * 0.5);
      ctx.globalAlpha = 1;
    }
  }

  drawSpeed() {
    if (this.drawer.hidden) return;
    const { w, h: ht, ctx, dpr } = fitCanvas(this.speedCv);
    ctx.clearRect(0, 0, w, ht);
    const pts = this.points;
    ctx.font = `${11 * dpr}px ui-monospace, monospace`;
    if (!pts.length) {
      ctx.fillStyle = "#6c6c75";
      ctx.fillText("Appears while a take is generated", 8 * dpr, ht / 2);
      return;
    }
    const maxT = Math.max(pts[pts.length - 1][0], 1);
    const maxA = Math.max(pts[pts.length - 1][1], maxT * 0.3, 1);
    const top = Math.max(maxT, maxA);
    const pad = 6 * dpr;
    const X = (t) => pad + (t / maxT) * (w - pad * 2);
    const Y = (a) => ht - pad - (a / top) * (ht - pad * 2);
    ctx.setLineDash([4 * dpr, 4 * dpr]);
    ctx.strokeStyle = "#ffffff30";
    ctx.beginPath(); ctx.moveTo(X(0), Y(0)); ctx.lineTo(X(maxT), Y(maxT)); ctx.stroke();
    ctx.setLineDash([]);
    ctx.beginPath();
    ctx.moveTo(X(0), Y(0));
    for (const [t, a] of pts) ctx.lineTo(X(t), Y(a));
    ctx.strokeStyle = MODEL_COLORS[this.job?.model] || "#ededee";
    ctx.lineWidth = 2 * dpr;
    ctx.stroke();
    const [lt, la] = pts[pts.length - 1];
    ctx.fillStyle = "#a1a1aa";
    ctx.fillText(`${la.toFixed(1)}s audio in ${lt.toFixed(1)}s · ${(la / lt).toFixed(2)}× real time`, 8 * dpr, 14 * dpr);
    ctx.fillStyle = "#ffffff50";
    ctx.fillText("real time", X(maxT) - 58 * dpr, Math.max(28 * dpr, Y(maxT) + 14 * dpr));
  }

  meters({ peak, rms }) {
    this.metersOn = true;
    const pct = (d) => `${Math.max(0, Math.min(100, (d + 60) / 60 * 100))}%`;
    const now = performance.now();
    if (peak > this.peakHold || now - this.peakHoldT > 1500) { this.peakHold = peak; this.peakHoldT = now; }
    this.peakM.style.width = pct(peak);
    this.rmsM.style.width = pct(rms);
    this.peakHoldEl.style.left = pct(this.peakHold);
    this.peakV.textContent = isFinite(peak) ? `${peak.toFixed(1)} dB` : "-∞";
    this.rmsV.textContent = isFinite(rms) ? `${rms.toFixed(1)} dB` : "-∞";
  }

  updateKaraoke(t) {
    if (!this.wordEls || this.karaoke.hidden || this.drawer.hidden) return;
    let now = -1;
    this.wordEls.forEach((el, i) => {
      const w = this.wordTimes[i];
      let cls = "w pending";
      if (w) {
        if (t >= w[0] && t < w[1] + 0.06) { cls = "w now"; now = i; }
        else if (t >= w[1]) cls = "w past";
        else cls = "w";
      }
      if (el.className !== cls) el.className = cls;
    });
    if (now >= 0 && now !== this.lastWord) {
      this.lastWord = now;
      const el = this.wordEls[now];
      const box = this.karaoke;
      if (el.offsetTop < box.scrollTop || el.offsetTop > box.scrollTop + box.clientHeight - 30) box.scrollTop = el.offsetTop - 40;
    }
  }

  frame() {
    requestAnimationFrame(() => this.frame());
    const p = this.live;
    const pos = p.position();
    if (p.playing && !this.drawer.hidden) {
      if (p.analyser) this.spec.tick(p.analyser, p.freq, p.ctx.sampleRate);
      const lv = p.levels();
      if (lv) this.meters(lv);
    } else if (this.metersOn && !p.playing) {
      this.meters({ peak: -Infinity, rms: -Infinity });
      this.metersOn = false;
    }
    if (this.dirty || p.playing || this.job?.status === "running") {
      this.drawWave(p.playing || p.offset ? pos : null);
      this.dirty = false;
    }
    const dur = p.duration();
    const t = `${clock(pos)} / ${clock(dur)}`;
    if (this.time.textContent !== t) this.time.textContent = t;
    this.updateKaraoke(pos);
  }
}
