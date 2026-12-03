"""LONG copy of build/timing.py (assets/voice-long, 41 lines, pauses 0.5 / 1.0 at # part breaks, 0.3 lead-in).
Whisper-check every take (one at a time, per take - whole-file Whisper smears across gaps), then assemble the timeline.
usage: python3 build/timing-long.py [--check] [GIRL=af_heart]  -> assets/voice/{narr,girl,vo}.wav, words.json, beats.json
--check: only transcribe + compare takes (no assembly)."""
import difflib, json, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[3]
V = ROOT / "assets/voice-long"; PARTS = V / "parts"
SAMPLES = REPO / "output/giant-light/voice-samples-long"
GIRL = next((a.split("=")[1] for a in sys.argv if a.startswith("GIRL=")), "qwen")  # qwen = Klett clone; af_* = Kokoro samples
QSEL = {"g1": 5002, "g2": 5001, "g3": 5002, "g4": 5003}  # chosen Qwen seeds (parts/q-<id>-<seed>.wav)
QFX = {"g1": "aecho=0.85:0.3:45|90:0.18|0.10,", "g2": "aecho=0.85:0.3:45|90:0.18|0.10,volume=-4dB,", "g3": "aecho=0.85:0.3:45|90:0.18|0.10,",
       "g4": "equalizer=f=200:t=h:w=200:g=2,"}  # room for outdoor g1-g3, dry/close for g4; no low-pass (22 kHz mp3 ref is already dull)
ATEMPO = 0.93
ORDER = [f"n{k}" for k in range(1, 46)]  # v2: 45 lines
# v2 pauses (silence AFTER each line, s): holds on n3..n16 override the 0.6 default and the 1.2 part breaks;
# n17..n45 keep the old round-2 gaps (old n13..n41 renamed +4).
HOLD = {3: 2.5, 4: 4.0, 5: 2.0, 6: 2.5, 7: 2.5, 8: 3.0, 9: 3.5, 10: 3.0, 11: 3.5, 12: 3.0, 13: 4.0, 14: 2.5, 15: 2.0, 16: 2.5}
BREAK_AFTER = {2, 7}   # '# 1 AN ORDINARY MORNING' (before n3) and '# 2 GROWING' (before n8) in script-long.txt
OLD_TAIL = [2.5, 1.2, 1.5, 1.5, 0.8, 1.0, 1.0, 3.0, 0.6, 2.0, 2.0, 1.0, 1.0, 1.5, 2.5, 0.8, 2.0, 1.5, 3.0, 0.8, 1.5, 2.5, 0.8, 1.5, 2.0, 2.5, 2.0, 1.2, 3.0]  # old n13..n41
PAUSE = {"start": 0.3}
for k in range(1, 46):
    PAUSE[f"n{k}"] = HOLD.get(k, 1.2 if k in BREAK_AFTER else 0.6) if k <= 16 else OLD_TAIL[k - 17]
assert len(OLD_TAIL) == 29
KEY = {}  # giant-light: no word-level beats needed (B = line starts only)
SR = 48000
import importlib.util as _u; _s = _u.spec_from_file_location("voice", ROOT / "build/voice-long.py"); _v = _u.module_from_spec(_s); _s.loader.exec_module(_v)
script = _v.lines()
norm = lambda s: re.sub(r"[^a-z0-9' ]", " ", s.lower().replace("’", "'")).split()
ff = lambda a: subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *a], check=True)
dur = lambda p: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)


def take(i):  # path of the raw take
    if i[0] == "n": return PARTS / f"{i}.wav"
    if GIRL != "qwen": return SAMPLES / f"{GIRL}-{i}.wav"
    out = PARTS / f"gq-{i}.wav"
    if not out.exists():
        ff(["-i", str(PARTS / f"q-{i}-{QSEL[i]}.wav"), "-af", "apad=pad_dur=0.5," + QFX[i] + "loudnorm=I=-18:TP=-1.5:LRA=7,aresample=48000", "-ac", "1", str(out)])
    return out


def whisper(path, cache):
    if cache.exists(): return json.loads(cache.read_text())
    with tempfile.TemporaryDirectory() as tmp:
        ff(["-i", str(path), "-ar", "16000", "-ac", "1", f"{tmp}/vo.wav"])
        subprocess.run(["npx", "--yes", "hyperframes@0.8.120", "transcribe", "vo.wav", "-d", ".", "--json", "--model", "medium.en"], cwd=tmp, capture_output=True)
        ws = json.loads(Path(tmp, "transcript.json").read_text())
    cache.write_text(json.dumps(ws)); return ws


def check():
    res, bad = {}, []
    for i in ORDER:
        p = take(i); c = PARTS / f"{i}.{GIRL if i[0]=='g' else 'q'}.whisper.json"
        ws = whisper(p, c); got, want = norm(" ".join(w["text"] for w in ws)), norm(script[i])
        r = difflib.SequenceMatcher(None, got, want).ratio()
        print(f"{i} {r:.2f} {p.stat().st_mtime and dur(p):.2f}s | {' '.join(got)}", flush=True)
        if r < 0.9: bad.append(i)  # digits vs spelled numbers are fixed in words.json, not re-rolled
        res[i] = ws
    print("MISMATCH:", bad or "none"); return res, bad


def clip(i):  # processed take at 48k mono float, narrator loudnormed per take
    out = PARTS / f"{i}.proc.wav"
    if i[0] == "n":
        ff(["-i", str(take(i)), "-af", f"atempo={ATEMPO},loudnorm=I=-16:TP=-1.5:LRA=11,aresample={SR}", "-ac", "1", str(out)])
    else:
        ff(["-i", str(take(i)), "-af", f"atempo={ATEMPO},aresample={SR}", "-ac", "1", str(out)])
    return sf.read(str(out), dtype="float32")[0]


def trim(a):
    n = np.flatnonzero(np.abs(a) > 10 ** (-50 / 20)); return a[max(0, n[0] - 240):n[-1] + 480] if len(n) else a


def assemble(res):
    t, lines, words, A = PAUSE["start"], {}, [], {}
    for i in ORDER:
        A[i] = trim(clip(i)); d = len(A[i]) / SR
        # girl takes carry ~0.5 s reverb pad in the file: whisper times are in file time, so offset = take start
        lines[i] = (t, t + d)
        for w in res[i]:
            words.append({"id": i, "text": w["text"], "start": round(t + w["start"] / ATEMPO, 3), "end": round(t + w["end"] / ATEMPO, 3)})
        t += d + PAUSE[i]
    total = t; n = int(total * SR)
    for who in "n":
        buf = np.zeros(n, dtype=np.float32)
        for i in ORDER:
            if i[0] == who:
                s = int(lines[i][0] * SR); buf[s:s + len(A[i])] += A[i][:n - s]
        sf.write(str(V / ("narr.wav" if who == "n" else "girl.wav")), buf, SR, subtype="PCM_16")
    for f, lu in (("narr", -16),):  # whole-track level: narrator -16 LUFS, girl 2 dB under
        m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(V / f"{f}.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        g = lu - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1])  # plain gain: loudnorm mis-reads sparse tracks
        ff(["-i", str(V / f"{f}.wav"), "-af", f"volume={g}dB,alimiter=limit=0.89", "-ac", "1", str(V / f"{f}.tmp.wav")])
        (V / f"{f}.tmp.wav").replace(V / f"{f}.wav")
    ff(["-i", str(V / "narr.wav"), "-c", "copy", str(V / "vo.wav")])
    (V / "words.json").write_text(json.dumps(words))
    bw = {}
    for k, w in KEY.items():
        i = k.split(".")[0]; bw[k] = next(x["start"] for x in words if x["id"] == i and norm(x["text"])[:1] == [w])
    r = lambda x: round(x, 2)
    (V / "beats.json").write_text("{" + f'"provisional": false, "end": {r(total)}, "lines": {{\n' +
        ", ".join(f'"{i}": [{r(a)}, {r(b)}]' for i, (a, b) in lines.items()) + "},\n" +
        '"words": ' + json.dumps({k: r(v) for k, v in bw.items()}) + "}\n")
    print("total", r(total)); print((V / "beats.json").read_text())


if __name__ == "__main__":
    res, bad = check()
    if "--check" not in sys.argv: assemble(res)
