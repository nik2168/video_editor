"""Pro voice with ONE EQ for the whole video: join every section's raw take, run src/tools/voice/pro_voice.py --no-denoise --amount 0.8
once (phonon TTS is clean: never denoise it), split it back and set the joined voice to -16 LUFS (the music balance assumes it).
usage: .venv/bin/python src/hyperframes/videos/google-geothermal-long/build/pro.py   (raw takes are kept in assets/voice/raw/)"""
import json, os, shutil, subprocess
from pathlib import Path
import numpy as np, soundfile as sf

ROOT = Path(__file__).resolve().parents[1]; REPO = ROOT.parents[3]
V, RAW, SR, GAP = ROOT / "assets/voice", ROOT / "assets/voice/raw", 48000, 1.0
RAW.mkdir(exist_ok=True)
ids = [s["id"] for s in json.loads((ROOT / "build/sections.json").read_text()) if (V / f"{s['id']}.wav").exists()]  # only voiced sections (style test first)
parts = []
for i in ids:
    if not (RAW / f"{i}.wav").exists() or (V / f"{i}.wav").stat().st_mtime > (RAW / f"{i}.wav").stat().st_mtime + 1:
        shutil.copy2(V / f"{i}.wav", RAW / f"{i}.wav")  # a fresh voice.py take replaces the kept raw
    a, sr = sf.read(RAW / f"{i}.wav", dtype="float32"); assert sr == SR, (i, sr)
    parts.append(a if a.ndim == 1 else a.mean(1))
gap = np.zeros(int(GAP * SR), np.float32)
join = np.concatenate([x for p in parts for x in (p, gap)])
tmp = ROOT / "build/check/pro"; tmp.mkdir(parents=True, exist_ok=True)
sf.write(tmp / "join.wav", join, SR)
subprocess.run([str(REPO / ".venv/bin/python"), str(REPO / "src/tools/voice/pro_voice.py"), str(tmp / "join.wav"), str(tmp / "join-pro.wav"), "--no-denoise", "--amount", "0.8", "--lufs", "-16"], check=True)
pro, sr = sf.read(tmp / "join-pro.wav", dtype="float32"); pro = pro if pro.ndim == 1 else pro.mean(1)
if sr != SR:
    raise SystemExit(f"pro take is {sr} Hz, expected {SR}")
# -16 LUFS on the whole joined take (one gain for every section)
lufs = float(subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp / "join-pro.wav"), "-af", "ebur128", "-f", "null", "-"],
                            capture_output=True, text=True).stderr.rsplit("I:", 1)[1].split("LUFS")[0])
g = 10 ** ((-16 - lufs) / 20)
o = 0
for i, p in zip(ids, parts):
    sf.write(V / f"{i}.wav", np.clip(pro[o:o + len(p)] * g, -1, 1), SR, subtype="PCM_24")
    r = (RAW / f"{i}.wav").stat().st_mtime; os.utime(V / f"{i}.wav", (r, r))  # processed = same mtime as its raw, so a re-run never re-processes it
    o += len(p) + len(gap)
print(f"pro voice: {len(ids)} sections, joined {lufs:.1f} LUFS -> -16 (gain {20*np.log10(g):+.1f} dB)")
