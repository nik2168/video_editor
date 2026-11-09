"""Word times per sentence take, offset by the real take + gap positions. Whole-file Whisper smears across the action gaps.
usage: python3 build/timing.py  -> assets/voice/words.json"""
import json, re, subprocess, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
GAPS = json.loads(re.search(r"^GAPS = (\[.*?\])", (ROOT / "build/voice.py").read_text(), re.M).group(1))
dur = lambda p: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)
t, out = 0.06, []
for i, p in enumerate(sorted((ROOT / "assets/voice/parts").glob("s1-*.wav"))):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-ar", "16000", "-ac", "1", f"{tmp}/vo.wav"], check=True)
        subprocess.run(["npx", "--yes", "hyperframes@0.8.120", "transcribe", "vo.wav", "-d", ".", "--json", "--model", "medium.en"], cwd=tmp, capture_output=True)
        ws = json.loads(Path(tmp, "transcript.json").read_text())
    out.append([{"text": w["text"], "start": round(w["start"] + t, 2), "end": round(w["end"] + t, 2)} for w in ws])
    print(f"{t:6.2f} " + " ".join(f"{w['text']}[{w['start']+t:.2f}]" for w in ws), flush=True)
    t += dur(p) + (GAPS[i] if i < len(GAPS) else 0)
(ROOT / "assets/voice/words.json").write_text(json.dumps(out))
print("end", round(t, 2))
