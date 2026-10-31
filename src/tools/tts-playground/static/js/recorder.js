// "Add voice" panel for the voice library: upload any audio file (or drop it) or
// record from the mic, trim to the best 5-15 s, name it and save it to src/assets/voices/.
// The server transcribes it and builds its preview samples in the background.

import { h, icon, toast, drawPeaks, fitCanvas } from "./util.js";
import { Slider } from "./controls.js";

function encodeWav(samples, sr) {
  const buf = new ArrayBuffer(44 + samples.length * 2);
  const v = new DataView(buf);
  const str = (o, s) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  str(0, "RIFF"); v.setUint32(4, 36 + samples.length * 2, true); str(8, "WAVE");
  str(12, "fmt "); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, sr, true); v.setUint32(28, sr * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true);
  str(36, "data"); v.setUint32(40, samples.length * 2, true);
  for (let i = 0; i < samples.length; i++) v.setInt16(44 + i * 2, Math.max(-1, Math.min(1, samples[i])) * 32767, true);
  return new Blob([buf], { type: "audio/wav" });
}

export class AddVoice {
  constructor({ model, onSaved, onClose }) {
    this.model = model;
    this.onSaved = onSaved;
    this.onClose = onClose;
    this.file = h("input", { type: "file", accept: "audio/*,video/*", hidden: true });
    this.file.addEventListener("change", () => this.file.files[0] && this.fromFile(this.file.files[0]));
    this.body = h("div");
    this.el = h("div", { class: "addvoice" }, this.file, this.body);
    this.el.addEventListener("dragover", (e) => { e.preventDefault(); this.el.classList.add("drop"); });
    this.el.addEventListener("dragleave", () => this.el.classList.remove("drop"));
    this.el.addEventListener("drop", (e) => {
      e.preventDefault();
      this.el.classList.remove("drop");
      if (e.dataTransfer.files[0]) this.fromFile(e.dataTransfer.files[0]);
    });
    this.start();
  }

  ctx() {
    this._ctx ||= new AudioContext();
    return this._ctx;
  }

  start() {
    const up = h("button", { class: "btn sm", type: "button" }, icon("upload"), "Upload a clip");
    const rec = h("button", { class: "btn sm", type: "button" }, icon("mic"), "Record");
    const close = h("button", { class: "btn sm ghost", type: "button" }, "Cancel");
    up.addEventListener("click", () => this.file.click());
    rec.addEventListener("click", () => this.record());
    close.addEventListener("click", () => this.onClose?.());
    this.body.replaceChildren(
      h("div", { class: "row" }, h("b", {}, "Add a voice"), h("span", { class: "sp" }), close),
      h("div", { class: "note", style: { margin: "6px 0 12px" } },
        "5-15 seconds of one person speaking clearly, no music. Drop a file here, upload one, or record."),
      h("div", { class: "row" }, up, rec));
  }

  async fromFile(file) {
    try {
      const buf = await this.ctx().decodeAudioData(await file.arrayBuffer());
      const mono = new Float32Array(buf.length);
      for (let c = 0; c < buf.numberOfChannels; c++) {
        const d = buf.getChannelData(c);
        for (let i = 0; i < d.length; i++) mono[i] += d[i] / buf.numberOfChannels;
      }
      this.review(mono, buf.sampleRate, file.name.replace(/\.[^.]+$/, ""));
    } catch {
      toast("Could not decode that file.", "bad");
    }
  }

  async record() {
    let stream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, channelCount: 1 },
      });
    } catch {
      toast("Microphone permission was denied.", "bad");
      return;
    }
    const ctx = this.ctx();
    await ctx.resume();
    const src = ctx.createMediaStreamSource(stream);
    const proc = ctx.createScriptProcessor(4096, 1, 1);
    const chunks = [];
    let level = [];
    const cv = h("canvas");
    const time = h("span", { class: "num" }, "0.0s");
    const stop = h("button", { class: "btn sm danger", type: "button" }, icon("stop"), "Stop");
    this.body.replaceChildren(h("div", { class: "rec" }, h("span", { class: "dot" }), time, cv, stop));
    const started = performance.now();
    proc.onaudioprocess = (e) => {
      const d = e.inputBuffer.getChannelData(0);
      chunks.push(new Float32Array(d));
      let p = 0;
      for (const v of d) p = Math.max(p, Math.abs(v));
      level.push(p);
      if (level.length > 200) level = level.slice(-200);
      const el = (performance.now() - started) / 1000;
      time.textContent = `${el.toFixed(1)}s`;
      const { w, h: ht, ctx: g } = fitCanvas(cv);
      g.clearRect(0, 0, w, ht);
      g.fillStyle = el < 5 ? "#fbbf24" : el > 15 ? "#a1a1aa" : "#4ade80";
      const bw = w / 200;
      level.forEach((v, i) => { const bh = Math.max(1, v * ht); g.fillRect(i * bw, (ht - bh) / 2, Math.max(1, bw - 1), bh); });
      if (el > 30) stop.click();
    };
    src.connect(proc);
    proc.connect(ctx.destination);
    stop.addEventListener("click", () => {
      proc.disconnect(); src.disconnect();
      stream.getTracks().forEach((t) => t.stop());
      const n = chunks.reduce((a, c) => a + c.length, 0);
      const all = new Float32Array(n);
      let o = 0;
      for (const c of chunks) { all.set(c, o); o += c.length; }
      this.review(all, ctx.sampleRate, "my-voice");
    }, { once: true });
  }

  review(samples, sr, name) {
    const dur = samples.length / sr;
    const cv = h("canvas");
    const nameIn = h("input", { class: "input", value: name, placeholder: "Voice name" });
    // Hindi voices skip the English-only transcriber and preview in Hindi on Chatterbox Multilingual
    let lang = "en";
    const langSeg = h("div", { class: "seg", title: "Language spoken in the clip", style: { flex: "none" } });
    for (const [v, label] of [["en", "English"], ["hi", "Hindi"]]) {
      const b = h("button", { type: "button", class: v === lang ? "on" : "" }, label);
      b.addEventListener("click", () => { lang = v; [...langSeg.children].forEach((x) => x.classList.toggle("on", x === b)); });
      langSeg.append(b);
    }
    const startS = new Slider({ min: 0, max: Math.max(0.1, dur), step: 0.05, value: 0, unit: "s", onChange: () => draw() });
    const endS = new Slider({ min: 0, max: Math.max(0.1, dur), step: 0.05, value: Math.min(dur, 15), unit: "s", onChange: () => draw() });
    const info = h("div", { class: "note" });
    const draw = () => {
      const a = Math.min(startS.value, endS.value - 0.1), b = endS.value;
      drawPeaks(cv, samples, "#d4d4d8");
      const { w, h: ht, ctx } = fitCanvas(cv);
      ctx.fillStyle = "#08080acc";
      ctx.fillRect(0, 0, (a / dur) * w, ht);
      ctx.fillRect((b / dur) * w, 0, w - (b / dur) * w, ht);
      const len = b - a;
      info.className = "note" + (len < 5 || len > 15 ? " warn" : "");
      info.textContent = len < 5 ? `${len.toFixed(1)}s selected. Aim for at least 5 s of clean speech.`
        : len > 15 ? `${len.toFixed(1)}s selected. Only the first 15 s are used.`
          : `${len.toFixed(1)}s selected of ${dur.toFixed(1)}s. Good length.`;
    };
    const cut = () => samples.subarray(Math.floor(startS.value * sr), Math.floor(endS.value * sr));
    const play = h("button", { class: "btn sm", type: "button" }, icon("play"), "Listen");
    play.addEventListener("click", () => {
      const ctx = this.ctx();
      const part = cut();
      const b = ctx.createBuffer(1, part.length, sr);
      b.copyToChannel(part, 0);
      this.src?.stop();
      this.src = ctx.createBufferSource();
      this.src.buffer = b;
      this.src.connect(ctx.destination);
      this.src.start();
    });
    const save = h("button", { class: "btn sm primary", type: "button" }, icon("check"), "Save voice");
    save.addEventListener("click", async () => {
      save.disabled = true;
      try {
        const res = await fetch(`/api/refs?name=${encodeURIComponent(nameIn.value || "voice")}&lang=${lang}&model=${encodeURIComponent(this.model || "")}`, {
          method: "POST", body: encodeWav(cut(), sr), headers: { "Content-Type": "audio/wav" },
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Upload failed");
        this.src?.stop();
        toast(`Saved ${data.name}. Making its preview…`, "ok");
        this.onSaved?.(data.name);
      } catch (err) {
        toast(err.message, "bad");
        save.disabled = false;
      }
    });
    const back = h("button", { class: "btn sm ghost", type: "button" }, "Start over");
    back.addEventListener("click", () => { this.src?.stop(); this.start(); });
    this.body.replaceChildren(h("div", { class: "rec-review" },
      cv,
      h("div", { class: "flabel" }, "Start"), startS.el,
      h("div", { class: "flabel" }, "End"), endS.el,
      info,
      h("div", { class: "row" }, nameIn, langSeg),
      h("div", { class: "row" }, play, h("span", { class: "sp" }), back, save)));
    requestAnimationFrame(draw);
  }
}
