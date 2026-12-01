"""Voice for otis-ref-match (otis): Qwen3-TTS Base clone of src/assets/voices/nikhils-personal-voice.

usage (from the workspace root, playground stopped - 8 GB RAM fits one model):
    .venv/bin/python src/hyperframes/videos/ai-bubble-pop/build/voice.py [section-id ...]
    ... voice.py --reroll s7-eviction:3      # new seed for one segment, then rebuild that section

Same settings as the approved playground Brian take b5879fc43a (temp 0.9, top_p 1, top_k 50,
repetition penalty 1.5, sentence split grouped to 220 chars, 100 ms gap, atempo 1.1 = the leetcode-sorry
"less AI-sounding" settings). A `# CLIP <name> ...` script line leaves a silent hole the length of
assets/clips/<name>.mp4 (+ pads) for the quote clip to play in. Each segment is cached in
assets/voice/parts/<section>-<nn>.wav (seed in parts/seeds.json), so a bad sentence is re-rolled alone.
A take far longer or shorter than the text implies (Qwen sometimes babbles or stops early) is re-rolled
automatically. Output: assets/voice/<section>.wav (48 kHz mono, -14 LUFS).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")

import numpy as np
import soundfile as sf

PROJ = Path(__file__).resolve().parents[1]
REPO = PROJ.parents[3]
SCRIPT = REPO / "videos/otis-ref-match/script.txt"
VOICE = REPO / "src/assets/voices/nikhils-personal-voice"
PARTS = PROJ / "assets/voice/parts"
SEEDS = PARTS / "seeds.json"
MODEL = "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit"
P = dict(temperature=0.9, top_k=50, top_p=1.0, repetition_penalty=1.5, max_tokens=2000)
# Measured 2026-11-06, 19 takes: repetition_penalty is inert below 1.5 when cloning (mlx-audio
# floors the ICL path at max(rep, 1.5)), and neither temperature nor top_p controls how
# expressive a take is - seed variance is bigger than either (temp 1.0 gave 5.2 LU of loudness
# range on one seed, 1.9 LU on another). Pick seeds, not sampling params.
BASE_SEED = 172381338
GROUP = 170
GAP_S = 0.25
CH_GAP = 1.5  # silence between chapters: room for each chapter's end card
HEAD = 0.3  # Otis videos open cold on the voice (the hook's first caption lands in the first second)
# Pace (v2, user 11-16: "some lines slow, some fast"): every group is measured in syllables per voiced second.
# Target = the first cut's average over speech (4.712 syl/s = 220 wpm; its words.json, pauses > 0.25 s left out) + 3%.
TARGET = 4.712 * 1.03
TEMPO_LO, TEMPO_HI = 0.92, 1.14   # atempo allowed per group; a group that needs more is re-voiced, never stretched further
TOL = 0.03                        # groups within +-3% of the target are left alone
TRIES = 1                         # takes per group when re-voicing for pace
RATES: list[str] = []
ATEMPO = 1.0
CLIP_PRE, CLIP_POST = 0.25, 0.35  # silence around a quote clip, in final (post-atempo) seconds
CPS = 17.5  # Brian through Qwen: ~18.5 chars/s on the approved take
# spoken forms: the script stays as approved, the TTS hears these
SAY = [
    (r"\bClaude\b", "Clawd"), (r"\bOpenAI\b", "Open A I"), (r"\bUS\b", "U.S."), (r"\bGPUs\b", "G P U's"), (r"\bGPU\b", "G P U"),
    (r"\bHuang\b", "Hwong"), (r"\bNvidia\b", "En vidia"),
    (r"\bCoreWeave\b", "Core weave"), (r"\bNebius\b", "Neb ee us"), (r"\bIREN\b", "Eye ren"), (r"\bneoclouds\b", "neo clouds"),
    (r"\bneocloud\b", "neo cloud"), (r"\bK3\.1\b", "K three point one"), (r"\bSpaceX\b", "Space X"), (r"\bKimi\b", "Kee mee"),
    (r"\bVorssaint\b", "var-soo-ent"), (r"\b2026\b", "twenty twenty-six"), (r"\bTendedero\b", "ten-deh-DAIR-oh"), (r"\bMythos\b", "Mith oss"), (r"\bguppy-level\b", "guppy level"), (r"\bmurder-tip\b", "murder tip"),
]
_SENT = re.compile(r"(?<=[.!?…])[\"'”’)\]]*(?:\s*\n\s*|(?<![A-Z]\.[A-Z]\.)\s+)")   # "A.I." / "O.S." end a sentence only at a script line end


def log(msg: str) -> None:
    print(f"[voice {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def sections() -> dict[str, str]:
    out, cur = {}, None
    for line in SCRIPT.read_text().splitlines():
        m = re.match(r"##\s+(\S+)", line)
        ch = re.match(r"#\s*CHAPTER\s+(\d+)", line)
        if m:
            cur = m.group(1)
            out[cur] = ""
        elif ch and cur:  # each CHAPTER marker starts its own section, chNN, so one chapter can be voiced alone
            cur = f"ch{ch.group(1)}"
            out[cur] = ""
        elif cur and (g := re.match(r"#\s*GAP\s+([\d.]+)", line)):   # "# GAP n": n s of silence here, for a real sound
            out[cur] = f"{out[cur]} [[GAP:{g.group(1)}]]".strip()
        elif cur and (c := re.match(r"#\s*CLIP\s+(\w[\w-]*)", line)):
            out[cur] = f"{out[cur]} [[CLIP:{c.group(1)}]]".strip()
        elif cur and line.strip() and not line.startswith("#"):
            # otis script markup is never spoken: [CAP: ..] [JOKE: ..] [GFX: ..] notes and inline "# CONFIRM ..." comments
            line = re.sub(r"\s#\s.*$", "", re.sub(r"(?<!\[)\[[^\[\]]*\](?!\])", "", line))
            out[cur] = (out[cur] + "\n" + " ".join(line.split())).strip()
    return out


def say(text: str) -> str:
    for pat, rep in SAY:
        text = re.sub(pat, rep, text)
    return text


def segments(text: str) -> list[str]:
    text = say(text)
    segs, cur = [], ""
    for s in (x for piece in re.split(r"(\[\[(?:CLIP|GAP):[\w.-]+\]\])", text) for x in _SENT.split(piece)):
        s = s.strip()
        if not s:
            continue
        if s.startswith(("[[CLIP:", "[[GAP:")):  # a quote clip or a gap always stands alone
            segs, cur = segs + ([cur] if cur else []) + [s], ""
            continue
        if cur and len(cur) + 1 + len(s) > GROUP:
            segs.append(cur)
            cur = s
        else:
            cur = f"{cur} {s}" if cur else s
    return segs + [cur] if cur else segs


def trim(audio: np.ndarray, sr: int, db: float = -50) -> np.ndarray:
    hop = int(sr * 0.01)
    n = len(audio) // hop
    rms = np.sqrt(np.mean(audio[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    loud = np.flatnonzero(20 * np.log10(rms) > db)
    if not len(loud):
        return audio
    a, b = max(0, loud[0] - 3) * hop, min(len(audio), (loud[-1] + 6) * hop)
    return audio[a:b]


_model = None


def model():
    global _model
    if _model is None:
        from mlx_audio.tts.utils import load_model
        t = time.time()
        _model = load_model(MODEL)
        log(f"loaded {MODEL} in {time.time() - t:.1f} s")
    return _model


def speak(text: str, seed: int) -> tuple[np.ndarray, int]:
    import mlx.core as mx
    m = model()
    mx.random.seed(seed)
    np.random.seed(seed % 2**32)
    ref_text = (VOICE.with_suffix(".txt")).read_text().strip()
    gen = m.generate(text=text, ref_audio=str(VOICE.with_suffix(".wav")), ref_text=ref_text, lang_code="auto", **P)
    audio = np.concatenate([np.asarray(r.audio, dtype=np.float32).reshape(-1) for r in gen])
    return audio, int(getattr(m, "sample_rate", 24000))


def syl(text: str) -> int:
    """rough syllable count (vowel groups, silent final e): consistent across groups, which is all the pace check needs"""
    n = 0
    for w in re.findall(r"[a-z]+", text.lower()):
        k = len(re.findall(r"[aeiouy]+", w))
        if w.endswith("e") and not w.endswith(("le", "ee")) and k > 1:
            k -= 1
        n += max(1, k)
    return n


def tempo(audio: np.ndarray, sr: int, f: float) -> np.ndarray:
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f"atempo={f:.4f}",
                        "-f", "f32le", "-"], input=audio.astype("float32").tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(r, dtype="float32").copy()


def build(sec: str, text: str, seeds: dict, reroll: set[int]) -> None:
    segs = segments(text)
    parts = []
    for i, seg in enumerate(segs):
        if (g := re.fullmatch(r"\[\[GAP:([\d.]+)\]\]", seg)):
            parts.append(float(g.group(1)))  # silence, sized in the join below
            continue
        if (c := re.fullmatch(r"\[\[CLIP:([\w-]+)\]\]", seg)):
            parts.append(c.group(1))  # silence, sized in the join below
            continue
        path = PARTS / f"{sec}-{i:02d}.wav"
        key = f"{sec}-{i:02d}"
        if i in reroll and path.exists():
            path.unlink()
            seeds[key] = seeds.get(key, BASE_SEED + i) + 1000
        if not path.exists():
            want = len(seg) / CPS
            seed = seeds.get(key, BASE_SEED + i)
            for attempt in range(4):
                t = time.time()
                audio, sr = speak(seg, seed)
                audio = trim(audio, sr)
                dur = len(audio) / sr
                ok = 0.55 * want <= dur <= 1.8 * want
                log(f"{key} try {attempt + 1}: {dur:5.1f} s (want ~{want:4.1f}) in {time.time() - t:5.1f} s "
                    f"{'ok' if ok else 'RE-ROLL'}  {seg[:60]}")
                if ok:
                    break
                seed += 1000
            sf.write(str(path), audio, sr, subtype="FLOAT")
            seeds[key] = seed
            SEEDS.write_text(json.dumps(seeds, indent=1))
        audio, sr = sf.read(str(path), dtype="float32")
        n_syl, tries = syl(seg), 1
        f = TARGET / (n_syl / (len(audio) / sr))
        best = (abs(np.log(f)), audio, seeds[key], f)
        while not TEMPO_LO <= f <= TEMPO_HI and tries < TRIES:   # too far from the pace: a new take, not a bigger stretch
            seed = seeds[key] + 1000 * tries
            a2, sr = speak(seg, seed)
            a2 = trim(a2, sr)
            f2 = TARGET / (n_syl / (len(a2) / sr))
            want = len(seg) / CPS
            tries += 1
            log(f"{key} pace re-take {tries}: needs atempo {f2:.3f} ({'ok' if TEMPO_LO <= f2 <= TEMPO_HI else 'out'})")
            if 0.55 * want <= len(a2) / sr <= 1.8 * want and abs(np.log(f2)) < best[0]:
                best = (abs(np.log(f2)), a2, seed, f2)
            f = f2 if TEMPO_LO <= f2 <= TEMPO_HI else f
            if TEMPO_LO <= f2 <= TEMPO_HI:
                break
        _, audio, seeds[key], f = best
        sf.write(str(path), audio, sr, subtype="FLOAT")
        SEEDS.write_text(json.dumps(seeds, indent=1))
        raw_rate = n_syl / (len(audio) / sr)
        use = 1.0 if abs(raw_rate / TARGET - 1) <= TOL else min(TEMPO_HI, max(TEMPO_LO, f))
        if use != 1.0:
            audio = tempo(audio, sr, use)
        fin = n_syl / (len(audio) / sr)
        flag = "" if abs(fin / TARGET - 1) <= TOL else "  OUT"
        RATES.append(f"{key}  {seg[:44]:44s}  syl {n_syl:3d}  raw {raw_rate:5.2f}/s  takes {tries}  atempo {use:5.3f}  "
                     f"final {fin:5.2f}/s ({100 * (fin / TARGET - 1):+5.1f}%){flag}")
        tp = PARTS / f"{key}.paced.wav"
        sf.write(str(tp), audio, sr, subtype="FLOAT")
        parts.append(tp)

    audio, sr = [], None
    sr = next(sf.info(str(p)).samplerate for p in parts if isinstance(p, Path))
    for k, p in enumerate(parts):
        if isinstance(p, float):  # "# GAP n": exactly n s from the last word to the next (the two joins included)
            a = np.zeros(int((p - 2 * GAP_S) * sr), dtype=np.float32)
            log(f"{sec}: gap {p} s")
        elif isinstance(p, str):  # quote clip hole: CLIP_PRE + clip + CLIP_POST after atempo, minus the two joins
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                        str(PROJ / f"assets/clips/{p}.mp4")], capture_output=True, text=True).stdout)
            a = np.zeros(int(((CLIP_PRE + dur + CLIP_POST) * ATEMPO - 2 * GAP_S) * sr), dtype=np.float32)
            log(f"{sec}: hole for clip {p} ({dur:.2f} s)")
        else:
            a, sr = sf.read(str(p), dtype="float32")
        audio.append(a)
        if k < len(parts) - 1:
            audio.append(np.zeros(int(GAP_S * sr), dtype=np.float32))
    raw = PROJ / f"assets/voice/{sec}.raw.wav"
    sf.write(str(raw), np.concatenate(audio), sr, subtype="FLOAT")
    out = PROJ / f"assets/voice/{sec}.wav"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw), "-af",
                    f"adelay=60,afade=t=in:d=0.005,atempo={ATEMPO},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,areverse,"
                    "afade=t=in:d=0.03,areverse", "-ac", "1", str(out)], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              str(out)], capture_output=True, text=True).stdout)
    log(f"== {sec}: {len(parts)} segments, {d:.2f} s -> {out.relative_to(PROJ)}")


def pause_after(a: np.ndarray, sr: int, text: str, phrase: str, sec: float, name: str) -> np.ndarray:
    """insert `sec` of silence after `phrase`: its position in the text gives a rough time, the longest quiet run near it the exact one"""
    i = text.find(phrase)
    if i < 0:
        raise SystemExit(f"{name}: {phrase!r} not in the text")
    frac, hop = (i + len(phrase)) / len(text), int(sr * 0.01)
    n = len(a) // hop
    q = 20 * np.log10(np.sqrt(np.mean(a[: n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-9) < -40
    lo, hi = int(max(0, frac - 0.12) * n), int(min(1, frac + 0.12) * n)
    best, run, start = (0, lo), 0, lo
    for j in range(lo, hi):
        run, start = (run + 1, start) if q[j] else (0, j + 1)
        if run > best[0]:
            best = (run, start)
    if best[0] < 8:
        raise SystemExit(f"{name}: no pause near {phrase!r}")
    cut = (best[1] + best[0] // 2) * hop
    log(f"{name}: +{sec} s pause after {phrase!r} at {cut / sr:.2f} s (quiet run {best[0] * 10} ms)")
    return np.concatenate([a[:cut], np.zeros(int(sec * sr), dtype=np.float32), a[cut:]])


def main() -> None:
    args = sys.argv[1:]
    reroll: dict[str, set[int]] = {}
    if "--reroll" in args:
        i = args.index("--reroll")
        for spec in args[i + 1:]:
            s, n = spec.split(":")
            reroll.setdefault(s, set()).add(int(n))
        args = args[:i] + list(reroll)
    PARTS.mkdir(parents=True, exist_ok=True)
    seeds = json.loads(SEEDS.read_text()) if SEEDS.exists() else {}
    secs = sections()
    for sec in args or list(secs):
        if secs[sec].strip():
            build(sec, secs[sec], seeds, reroll.get(sec, set()))
    if RATES:
        (PROJ / "build/voice-rates.txt").write_text(f"target {TARGET:.3f} syl/s (first cut 4.712 +3%), atempo {TEMPO_LO}-{TEMPO_HI}, tolerance +-{TOL:.0%}\n" + "\n".join(RATES) + "\n")
        for r in RATES:
            print(r)
    chs = sorted(k for k in secs if k.startswith("ch") and (PROJ / f"assets/voice/{k}.wav").exists())
    if not args and chs:  # whole run: chapters joined into vo.wav, one more -14 LUFS pass
        parts, sr = [], 48000
        for n, k in enumerate(chs):
            a, sr = sf.read(str(PROJ / f"assets/voice/{k}.wav"), dtype="float32")
            parts += [a] + ([np.zeros(int(CH_GAP * sr), dtype=np.float32)] if n < len(chs) - 1 else [])
        raw = PROJ / "assets/voice/vo.raw.wav"
        sf.write(str(raw), np.concatenate(parts), sr, subtype="FLOAT")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw), "-af",
                        f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,adelay={int(HEAD * 1000)}:all=1", "-ac", "1", str(PROJ / "assets/voice/vo.wav")], check=True)
        raw.unlink()
        log(f"== vo.wav written ({len(chs)} chapters, {CH_GAP} s between them, head {HEAD} s)")


if __name__ == "__main__":
    main()
