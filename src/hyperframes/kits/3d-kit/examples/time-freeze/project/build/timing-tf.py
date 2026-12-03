"""time-freeze: Whisper-check each narrator take (one at a time), assemble the timeline.
usage: python3 build/timing-tf.py [--check] [ATEMPO=0.95]  -> assets/voice/{vo.wav,words.json,lines.json}
Pauses after each line: n1 0.9 (the freeze), n5 0.6 (before n6), others 0.35; 0.3 lead-in."""
import difflib, json, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "assets/voice"; PARTS = V / "parts"
ATEMPO = float(next((a.split("=")[1] for a in sys.argv if a.startswith("ATEMPO=")), 1.0))
ORDER = [f"n{k}" for k in range(1, 11)]
PAUSE = {"start": 0.3, **{i: 0.35 for i in ORDER}, "n1": 0.9, "n5": 2.0}
SR = 48000
import importlib.util as _u; _s = _u.spec_from_file_location("voice", ROOT / "build/voice-tf.py"); _v = _u.module_from_spec(_s); _s.loader.exec_module(_v)
script = _v.lines()
norm = lambda s: re.sub(r"[^a-z0-9' ]", " ", s.lower().replace("’", "'")).split()
ff = lambda a: subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *a], check=True)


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
        ws = whisper(PARTS / f"{i}.wav", PARTS / f"{i}.whisper.json"); got, want = norm(" ".join(w["text"] for w in ws)), norm(script[i])
        r = difflib.SequenceMatcher(None, got, want).ratio()
        print(f"{i} {r:.2f} | {' '.join(got)}", flush=True)
        if r < 0.9: bad.append(i)  # digits vs spelled numbers are fixed in words.json, not re-rolled
        res[i] = ws
    print("MISMATCH:", bad or "none"); return res, bad


def clip(i):
    out = PARTS / f"{i}.proc.wav"
    ff(["-i", str(PARTS / f"{i}.wav"), "-af", f"atempo={ATEMPO},loudnorm=I=-16:TP=-1.5:LRA=11,aresample={SR}", "-ac", "1", str(out)])
    return sf.read(str(out), dtype="float32")[0]


def trim(a):
    n = np.flatnonzero(np.abs(a) > 10 ** (-50 / 20)); return a[max(0, n[0] - 240):n[-1] + 480] if len(n) else a


def assemble(res):
    t, lines, words, A = PAUSE["start"], {}, [], {}
    for i in ORDER:
        A[i] = trim(clip(i)); d = len(A[i]) / SR; lines[i] = (t, t + d)
        for w in res[i]:
            words.append({"id": i, "text": w["text"], "start": round(t + w["start"] / ATEMPO, 3), "end": round(t + w["end"] / ATEMPO, 3)})
        t += d + PAUSE[i]
    total = t - PAUSE["n10"]; buf = np.zeros(int(total * SR) + SR // 2, dtype=np.float32)
    for i in ORDER:
        s = int(lines[i][0] * SR); buf[s:s + len(A[i])] += A[i]
    sf.write(str(V / "vo.raw.wav"), buf, SR, subtype="PCM_16")
    m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(V / "vo.raw.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    g = -16 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1])  # plain gain, then -1 dBFS limiter
    ff(["-i", str(V / "vo.raw.wav"), "-af", f"volume={g}dB,alimiter=limit=0.87:level=disabled", "-ac", "1", str(V / "vo.wav")])
    (V / "vo.raw.wav").unlink()
    (V / "words.json").write_text(json.dumps(words))
    r = lambda x: round(x, 2)
    (V / "lines.json").write_text(json.dumps({i: {"start": r(a), "end": r(b)} for i, (a, b) in lines.items()}, indent=1))
    print("total", r(total)); print((V / "lines.json").read_text())


if __name__ == "__main__":
    res, bad = check()
    if "--check" not in sys.argv: assemble(res)
