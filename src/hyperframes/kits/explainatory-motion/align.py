"""Frame-accurate word times for explainatory-motion: fuse three ASR passes, snap to real pauses, apply hand fixes.

    .venv/bin/python src/hyperframes/kits/explainatory-motion/align.py <project_dir>           -> build/words.json
    .venv/bin/python src/hyperframes/kits/explainatory-motion/align.py <project_dir> --probe 4.3 5.4

Why: on our cloned voice whisper medium.en drifted up to 0.6 s on single words (jensen-myth-v2: "wrong" at 5.32, really 4.92),
and every slam, letter drop and boom keys off these times.
1. transcribes build/../<voice> with whisper medium.en, whisper small.en and Parakeet (one at a time; cached as build/transcript.<model>.json)
2. aligns all three to the medium.en tokens with difflib (Parakeet folds "sixteen billion dollars" into "$16 billion")
3. per word: median of the available starts; the first word after every real pause (silencedetect -38 dB, 80 ms) snaps to the pause end
4. build/word_fix.json {"<index>": seconds, ...} wins over everything (hand-checked with --probe)
--probe a b prints level, the >4 kHz share and S (sibilant) / . (silence) / v (voiced) every 30 ms: an /s/ or /tʃ/ onset, a closure gap
or a rounded low "wr-" pins a word start to the frame.
"""
import difflib, json, re, statistics, subprocess, sys
from pathlib import Path

P = Path(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else ".").resolve()
CFG = json.loads(next(f for f in (P / "build/em.json", P / "build/paper.json", P / "build/otis.json") if f.exists()).read_text())  # paper kit reuses this
VOICE = P / CFG.get("voice", "assets/voice/vo.wav")

if "--probe" in sys.argv:
    import numpy as np, soundfile as sf
    i = sys.argv.index("--probe"); t0, t1 = float(sys.argv[i + 1]), float(sys.argv[i + 2])
    a, sr = sf.read(str(VOICE)); a = a.mean(1) if a.ndim > 1 else a
    w, out = int(sr * 0.03), []
    for t in np.arange(t0, t1, 0.03):
        s = a[int(t * sr):int(t * sr) + w] * np.hanning(w)
        sp = np.abs(np.fft.rfft(s)); f = np.fft.rfftfreq(w, 1 / sr)
        lvl = 20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9)
        hf = 10 * np.log10((sp[f > 4000] ** 2).sum() / ((sp ** 2).sum() + 1e-12) + 1e-12)
        out.append(f"{t:6.2f} {lvl:4.0f} {hf:4.0f}{'S' if hf > -10 and lvl > -40 else ('.' if lvl < -32 else 'v')}")
    for k in range(0, len(out), 8): print("  ".join(out[k:k + 8]))
    raise SystemExit

def transcribe(model, engine="whisper"):
    out = P / f"build/transcript.{model}.json"
    if out.exists(): return json.loads(out.read_text())
    tmp = P / "build/.asr"; tmp.mkdir(exist_ok=True)
    cmd = ["npx", "--yes", "hyperframes@0.8.212", "transcribe", str(VOICE), "-d", str(tmp), "--json"]
    cmd += ["--engine", "parakeet"] if engine == "parakeet" else ["--engine", "whisper", "--model", model]
    print(f"[align] transcribing with {model} ...", flush=True)
    subprocess.run(cmd, check=True, capture_output=True)
    words = json.loads((tmp / "transcript.json").read_text())
    out.write_text(json.dumps(words, indent=0))
    return words

norm = lambda s: re.sub(r"[^a-z0-9$%¢']", "", s.lower().replace("’", "'"))
M = transcribe("medium.en")
S = transcribe("small.en")
try:
    K = transcribe("parakeet", "parakeet")
except subprocess.CalledProcessError:  # parakeet not installed: fall back to the two whisper passes
    print("[align] parakeet unavailable, using small.en as the third pass", flush=True)
    K = S
base = [norm(w["text"]) for w in M]

def mapping(other):
    """medium index -> other index for matching tokens"""
    sm = difflib.SequenceMatcher(a=base, b=[norm(w["text"]) for w in other], autojunk=False)
    m = {}
    for a0, b0, n in sm.get_matching_blocks():
        for k in range(n): m[a0 + k] = b0 + k
    return m
ms, mk = mapping(S), mapping(K)

err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(VOICE), "-af", "silencedetect=noise=-38dB:d=0.08", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
sil = list(zip(map(float, re.findall(r"silence_start: ([\d.]+)", err)), map(float, re.findall(r"silence_end: ([\d.]+)", err))))
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(VOICE)],
                           capture_output=True, text=True).stdout)

words = []
for i, w in enumerate(M):
    c = [w["start"]] + ([S[ms[i]]["start"]] if i in ms else []) + ([K[mk[i]]["start"]] if i in mk else [])
    words.append({"text": norm(w["text"]) or w["text"], "start": round(statistics.median(c), 3)})
for a, b in sil:
    if a < 0.05: continue
    cand = [k for k in range(len(words)) if a - 0.35 < words[k]["start"] < b + 0.45]
    if cand:
        k = min(cand, key=lambda k: abs(words[k]["start"] - b))
        if words[k]["start"] < b: words[k]["start"] = round(b + 0.01, 3)
fix_path = P / "build/word_fix.json"
fixes = json.loads(fix_path.read_text()) if fix_path.exists() else {}
for k, v in fixes.items():
    words[int(k)]["start"] = float(v)
for k in range(len(words) - 1):
    words[k + 1]["start"] = max(words[k + 1]["start"], round(words[k]["start"] + 0.06, 3))
for k, w in enumerate(words):
    nxt = words[k + 1]["start"] if k + 1 < len(words) else dur
    pause = [a for a, b in sil if w["start"] < a < nxt]
    w["end"] = round(min(pause) if pause else nxt, 3)
(P / "build/words.json").write_text(json.dumps(words, indent=0))
spread = [k for k, w in enumerate(M) if k in mk and abs(K[mk[k]]["start"] - w["start"]) > 0.25]
print(f"[align] {len(words)} words, {len(sil)} pauses, {len(fixes)} hand fixes -> build/words.json")
if spread:
    print("[align] ASR disagreement > 0.25 s - check with --probe and add to build/word_fix.json if a hit keys off them:")
    for k in spread[:20]:
        print(f"   {k:3d} {M[k]['text']:12s} medium {M[k]['start']:6.2f}  parakeet {K[mk[k]]['start']:6.2f}  -> {words[k]['start']:6.2f}")
