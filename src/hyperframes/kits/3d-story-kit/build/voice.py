"""Generate the narration with a local voice clone (Qwen3-TTS 0.6B Base via mlx-audio), one take per sentence group.

  .venv/bin/python src/hyperframes/kits/3d-story-kit/build/voice.py <project> [SECTION ...]
  .venv/bin/python src/hyperframes/kits/3d-story-kit/build/voice.py <project> --reroll SECTION:TAKE_HASH ...
Script: <delivery>/script.txt with `## section` headers, `# CLIP name` lines (holes for official quote clips)
and `[beat]` markers. Sentence groups are cached by text in <voice_dir>/parts and reused, so editing one line
re-voices only that group. Settings come from build/video.json "voice" (ref, model, seed, cps, group_chars, say).
"""
from __future__ import annotations

import hashlib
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

from project import CLIPS, REPO, SCRIPT, V, VOICE_DIR

VOICE = REPO / V.get("ref", "src/assets/voices/mark-el-6s")    # <name>.wav + <name>.txt (the words in the reference)
PARTS = VOICE_DIR / "parts"
SEEDS = PARTS / "seeds.json"
MODEL = V.get("model", "mlx-community/Qwen3-TTS-12Hz-0.6B-Base-8bit")  # user rule: clones on 0.6B only
P = dict(temperature=1.0, top_k=50, top_p=1.0, repetition_penalty=1.5, max_tokens=2000)
BASE_SEED = V.get("seed", 172381339)
GROUP_CHARS = V.get("group_chars", 170)
GAP = {".": 0.24, "?": 0.42, "!": 0.3}  # pause after a sentence, by its last mark
BEAT = 0.6                              # pause for a [beat] marker
ATEMPO = 1.0  # Leave section takes at recorded pace; timing.py applies voice.rate.
CLIP_PRE, CLIP_POST = 0.25, 0.35  # silence around a quote clip, in final (post-atempo) seconds
CPS = V.get("cps", 18.7)  # characters per second of this voice; a take outside 0.55x-1.8x of len/CPS is re-rolled once
# Keep the script readable and pass phonetic forms to the voice model: [["regex", "spoken"], ...]
SAY = [tuple(p) for p in V.get("say", [])]
_SENT = re.compile(r"\n+")
_MARK = re.compile(r"(\[\[CLIP:[\w-]+\]\]|\[beat\])")


def log(msg: str) -> None:
    print(f"[voice {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def sections() -> dict[str, str]:
    out, cur = {}, None
    for line in SCRIPT.read_text().splitlines():
        m = re.match(r"##\s+(\S+)", line)
        if m:
            cur = m.group(1)
            out[cur] = ""
        elif cur and (c := re.match(r"#\s*CLIP\s+(\w[\w-]*)", line)):
            out[cur] = f"{out[cur]} [[CLIP:{c.group(1)}]]".strip()
        elif cur and line.strip() and not line.startswith("#"):
            out[cur] = (out[cur] + "\n" + line.strip()).strip()
    return out


def say(text: str) -> str:
    for pat, rep in SAY:
        text = re.sub(pat, rep, text)
    return text


def plan(text: str) -> list[tuple[str, str]]:
    """-> [("say", sentence) | ("gap", seconds) | ("clip", name)] in order."""
    out: list[tuple[str, str]] = []
    for piece in _MARK.split(text):
        piece = piece.strip()
        if not piece:
            continue
        if piece == "[beat]":
            if out and out[-1][0] == "gap":
                out[-1] = ("gap", str(BEAT))  # a beat replaces the sentence gap
            else:
                out.append(("gap", str(BEAT)))
        elif c := re.fullmatch(r"\[\[CLIP:([\w-]+)\]\]", piece):
            if out and out[-1][0] == "gap" and float(out[-1][1]) < BEAT:
                out.pop()  # the clip hole brings its own silence
            out.append(("clip", c.group(1)))
        else:
            group = ""
            for line in _SENT.split(piece):
                sentence = say(line.strip())
                if not sentence:
                    continue
                combined = f"{group} {sentence}".strip()
                if group and len(combined) > GROUP_CHARS:
                    out.extend((("say", group), ("gap", str(GAP.get(group[-1], 0.24)))))
                    group = sentence
                else:
                    group = combined
            if group:
                out.extend((("say", group), ("gap", str(GAP.get(group[-1], 0.24)))))
    while out and out[-1][0] == "gap":
        out.pop()
    return out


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
    ref_text = VOICE.with_suffix(".txt").read_text().strip()
    gen = m.generate(text=text, ref_audio=str(VOICE.with_suffix(".wav")), ref_text=ref_text, lang_code="auto", **P)
    audio = np.concatenate([np.asarray(r.audio, dtype=np.float32).reshape(-1) for r in gen])
    return audio, int(getattr(m, "sample_rate", 24000))


def sentence(sec: str, text: str, seeds: dict, reroll: set[str]) -> Path:
    key = hashlib.sha1(text.encode()).hexdigest()[:10]
    path = PARTS / f"{sec}-{key}.wav"
    if key in reroll and path.exists():
        path.unlink()
        seeds[key] = seeds.get(key, BASE_SEED) + 1000
    if not path.exists():
        want = len(text) / CPS
        seed = seeds.get(key, BASE_SEED)
        for attempt in range(2):
            t = time.time()
            audio, sr = speak(text, seed)
            audio = trim(audio, sr)
            dur = len(audio) / sr
            ok = 0.55 * want <= dur <= 1.8 * want
            log(f"  {key} try {attempt + 1}: {dur:5.1f} s (want ~{want:4.1f}) in {time.time() - t:5.1f} s "
                f"{'ok' if ok else 'RE-ROLL'}  {text[:60]}")
            if ok:
                break
            seed += 1000
        sf.write(str(path), audio, sr, subtype="FLOAT")
        seeds[key] = seed
        SEEDS.write_text(json.dumps(seeds, indent=1))
    return path


def clip_len(name: str) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(CLIPS / f"{name}.mp4")], capture_output=True, text=True, check=True).stdout)


def build(sec: str, text: str, seeds: dict, reroll: set[str]) -> None:
    audio, sr, n = [], 24000, 0
    for kind, val in plan(text):
        if kind == "say":
            a, sr = sf.read(str(sentence(sec, val, seeds, reroll)), dtype="float32")
            audio.append(a)
            n += 1
        elif kind == "gap":
            audio.append(np.zeros(int(float(val) * sr), np.float32))
        else:
            hole = (CLIP_PRE + clip_len(val) + CLIP_POST) * ATEMPO
            audio.append(np.zeros(int(hole * sr), np.float32))
            log(f"{sec}: hole for clip {val} ({hole / ATEMPO:.2f} s)")
    raw = VOICE_DIR / f"{sec}.raw.wav"
    out = VOICE_DIR / f"{sec}.wav"
    sf.write(str(raw), np.concatenate(audio), sr, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw), "-af",
                    f"adelay=60,afade=t=in:d=0.005,atempo={ATEMPO},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,"
                    "areverse,afade=t=in:d=0.03,areverse", "-ac", "1", str(out)], check=True)
    log(f"== {sec}: {n} sentences, {sf.info(str(out)).duration:.2f} s -> {out.name}")


def main() -> None:
    args = sys.argv[1:]
    reroll: dict[str, set[str]] = {}
    if "--reroll" in args:
        i = args.index("--reroll")
        for spec in args[i + 1:]:
            s, k = spec.split(":")
            reroll.setdefault(s, set()).add(k)
        args = args[:i] + list(reroll)
    PARTS.mkdir(parents=True, exist_ok=True)
    seeds = json.loads(SEEDS.read_text()) if SEEDS.exists() else {}
    secs = sections()
    for sec in args or list(secs):
        build(sec, secs[sec], seeds, reroll.get(sec, set()))


if __name__ == "__main__":
    main()
