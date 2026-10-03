// Live audio: gapless chunk playback while a take generates, then normal
// transport over the finished file. One analyser feeds the spectrogram and meters.

import { fitCanvas, db } from "./util.js";

export class LivePlayer {
  constructor() {
    this.ctx = null;
    this.reset(24000);
    this.listeners = new Set();
  }

  ensure() {
    if (!this.ctx) {
      this.ctx = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: "interactive" });
      this.gain = this.ctx.createGain();
      this.analyser = this.ctx.createAnalyser();
      this.analyser.fftSize = 2048;
      this.analyser.smoothingTimeConstant = 0.55;
      this.gain.connect(this.analyser);
      this.analyser.connect(this.ctx.destination);
      this.freq = new Uint8Array(this.analyser.frequencyBinCount);
      this.time = new Float32Array(this.analyser.fftSize);
    }
    if (this.ctx.state === "suspended") this.ctx.resume();
    return this.ctx;
  }

  on(fn) { this.listeners.add(fn); return () => this.listeners.delete(fn); }
  emit(ev) { for (const fn of this.listeners) fn(ev); }

  reset(sr) {
    this.stopSources();
    this.sr = sr || 24000;
    this.samples = new Float32Array(this.sr * 30);
    this.length = 0;
    this.marks = []; // [{start, seg, silence}]
    this.live = false; // scheduling chunks as they arrive
    this.scheduled = []; // [{ctxStart, sampleStart, n}]
    this.nextTime = 0;
    this.playing = false;
    this.offset = 0;
    this.startedAt = 0;
    this.finalBuffer = null;
    this.ended = false;
  }

  stopSources() {
    for (const s of this.sources || []) { try { s.stop(); } catch { /* already stopped */ } }
    this.sources = [];
  }

  append(pcm16, info, livePlay) {
    const n = pcm16.length;
    if (this.length + n > this.samples.length) {
      const grown = new Float32Array(Math.max(this.samples.length * 2, this.length + n));
      grown.set(this.samples.subarray(0, this.length));
      this.samples = grown;
    }
    const start = this.length;
    for (let i = 0; i < n; i++) this.samples[start + i] = pcm16[i] / 32768;
    this.length += n;
    this.marks.push({ start, seg: info.seg, silence: info.silence });
    if (livePlay && (this.live || !this.playing)) this.scheduleChunk(start, n);
  }

  scheduleChunk(start, n) {
    const ctx = this.ensure();
    if (!this.live) {
      this.live = true;
      this.playing = true;
      this.nextTime = ctx.currentTime + 0.06;
      this.emit("play");
    }
    const buf = ctx.createBuffer(1, n, this.sr);
    buf.copyToChannel(this.samples.subarray(start, start + n), 0);
    const src = ctx.createBufferSource();
    src.buffer = buf;
    src.connect(this.gain);
    // If generation fell behind playback, leave a short gap instead of overlapping
    const at = Math.max(this.nextTime, ctx.currentTime + 0.02);
    src.start(at);
    this.sources.push(src);
    this.scheduled.push({ ctxStart: at, sampleStart: start, n });
    this.nextTime = at + n / this.sr;
    src.onended = () => {
      this.sources = this.sources.filter((s) => s !== src);
      if (this.live && !this.sources.length && this.generationDone) {
        this.live = false;
        this.playing = false;
        this.offset = 0;
        this.emit("end");
      }
    };
  }

  // Seconds into the take that are audible right now
  position() {
    if (!this.ctx) return this.offset;
    if (this.live) {
      const t = this.ctx.currentTime;
      let pos = 0;
      for (const s of this.scheduled) {
        if (t >= s.ctxStart) pos = (s.sampleStart + Math.min(s.n, (t - s.ctxStart) * this.sr)) / this.sr;
      }
      return pos;
    }
    if (this.playing) return this.offset + (this.ctx.currentTime - this.startedAt);
    return this.offset;
  }

  duration() {
    return (this.finalBuffer ? this.finalBuffer.length / this.finalBuffer.sampleRate : this.length / this.sr);
  }

  async loadFinal(url) {
    const ctx = this.ensure();
    const res = await fetch(url);
    const buf = await ctx.decodeAudioData(await res.arrayBuffer());
    this.finalBuffer = buf;
    const data = buf.getChannelData(0);
    this.samples = new Float32Array(data);
    this.length = data.length;
    this.sr = buf.sampleRate;
    this.marks = [];
    return buf;
  }

  play(from) {
    const ctx = this.ensure();
    this.stopSources();
    this.live = false;
    const buf = this.finalBuffer || (() => {
      const b = ctx.createBuffer(1, Math.max(1, this.length), this.sr);
      b.copyToChannel(this.samples.subarray(0, this.length), 0);
      return b;
    })();
    const dur = buf.length / buf.sampleRate;
    let off = from ?? this.offset;
    if (off >= dur - 0.01) off = 0;
    const src = ctx.createBufferSource();
    src.buffer = buf;
    src.connect(this.gain);
    src.start(0, off);
    this.sources = [src];
    this.offset = off;
    this.startedAt = ctx.currentTime;
    this.playing = true;
    src.onended = () => {
      if (this.sources[0] !== src) return;
      this.playing = false;
      this.offset = 0;
      this.sources = [];
      this.emit("end");
    };
    this.emit("play");
  }

  pause() {
    if (!this.playing) return;
    this.offset = this.position();
    this.stopSources();
    this.playing = false;
    this.live = false;
    this.emit("pause");
  }

  seek(t) {
    const was = this.playing;
    this.offset = Math.max(0, Math.min(t, this.duration()));
    if (was) this.play(this.offset);
    else this.emit("seek");
  }

  levels() {
    if (!this.ctx || !this.playing) return null;
    this.analyser.getFloatTimeDomainData(this.time);
    let peak = 0, sum = 0;
    for (const v of this.time) { const a = Math.abs(v); if (a > peak) peak = a; sum += v * v; }
    return { peak: db(peak), rms: db(Math.sqrt(sum / this.time.length)) };
  }
}

// Scrolling spectrogram on a log frequency axis
export class Spectrogram {
  constructor(canvas) {
    this.cv = canvas;
    this.palette = this.buildPalette();
  }

  buildPalette() {
    const stops = [[0, [8, 8, 10]], [0.25, [40, 30, 110]], [0.5, [124, 92, 255]], [0.75, [245, 120, 160]], [1, [255, 236, 170]]];
    const out = [];
    for (let i = 0; i < 256; i++) {
      const t = i / 255;
      let j = 0;
      while (j < stops.length - 2 && t > stops[j + 1][0]) j++;
      const [t0, c0] = stops[j], [t1, c1] = stops[j + 1];
      const k = (t - t0) / (t1 - t0);
      out.push(c0.map((c, n) => Math.round(c + (c1[n] - c) * k)));
    }
    return out;
  }

  clear() {
    const { w, h, ctx } = fitCanvas(this.cv);
    ctx.fillStyle = "#08080a";
    ctx.fillRect(0, 0, w, h);
  }

  tick(analyser, freq, sr) {
    const { w, h, ctx } = fitCanvas(this.cv);
    analyser.getByteFrequencyData(freq);
    const step = 2;
    ctx.drawImage(this.cv, step, 0, w - step, h, 0, 0, w - step, h);
    const col = ctx.createImageData(step, h);
    const nyq = sr / 2;
    const fMin = 60, fMax = Math.min(12000, nyq);
    for (let y = 0; y < h; y++) {
      const f = fMin * Math.pow(fMax / fMin, 1 - y / h);
      const bin = Math.min(freq.length - 1, Math.round(f / nyq * freq.length));
      const [r, g, b] = this.palette[freq[bin]];
      for (let x = 0; x < step; x++) {
        const i = (y * step + x) * 4;
        col.data[i] = r; col.data[i + 1] = g; col.data[i + 2] = b; col.data[i + 3] = 255;
      }
    }
    ctx.putImageData(col, w - step, 0);
  }
}
