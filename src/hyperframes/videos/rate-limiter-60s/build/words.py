"""Transcribe every section voice that has no words json yet -> assets/voice/<id>-words.json (whisper small.en).
A quote-clip hole (silence >= 2.5 s, build/voice.py) makes whisper smear words across it, so the voice is cut at
every long silence, each piece is transcribed on its own, and the times are shifted back.
usage: python3 build/words.py [--model medium.en] [--force] [id ...]"""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
args = sys.argv[1:]
MODEL = args[args.index("--model") + 1] if "--model" in args else None
FORCE = "--force" in args
only = [a for a in args if a.startswith("s") and not a.startswith("--")]


def holes(wav):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "silencedetect=noise=-45dB:d=2.5", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return list(zip(map(float, re.findall(r"silence_start: ([\d.]+)", err)), map(float, re.findall(r"silence_end: ([\d.]+)", err))))


def transcribe(wav, a, b, tmp):
    piece = Path(tmp) / "vo.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(wav), str(piece)], check=True)
    cmd = ["npx", "--yes", "hyperframes@0.8.120", "transcribe", "vo.wav", "-d", ".", "--json"] + (["--model", MODEL] if MODEL else [])
    subprocess.run(cmd, cwd=tmp, capture_output=True)
    return [{"text": w["text"], "start": round(w["start"] + a, 3), "end": round(w["end"] + a, 3)} for w in json.loads((Path(tmp) / "transcript.json").read_text())]


for s in json.loads((ROOT / "build/sections.json").read_text()):
    sid = s["id"]; wav = ROOT / f"assets/voice/{sid}.wav"
    wj = ROOT / f"assets/voice/{sid}-words{'.' + MODEL if MODEL else ''}.json"
    if (only and sid not in only) or not wav.exists() or (not FORCE and wj.exists() and wj.stat().st_mtime > wav.stat().st_mtime):
        continue
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)], capture_output=True, text=True).stdout)
    cuts = [0.0] + [x for h in holes(wav) for x in (h[0] + 0.1, h[1] - 0.1)] + [d]
    words = []
    with tempfile.TemporaryDirectory() as tmp:
        for a, b in zip(cuts[::2], cuts[1::2]):
            words += transcribe(wav, a, b, tmp)
    wj.write_text(json.dumps(words, indent=0))
    print(f"== {sid}\n" + " ".join(f"{w['text']}[{w['start']:.2f}]" for w in words), flush=True)
