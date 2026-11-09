"""CODE* ident beat: real CC0 one-shots from src/assets/sfx-library placed on the HUGE* ident's own hit times
(input/google-geothermal-long/ref/ident-huge.mp4, measured onsets). Writes ../assets/beat.wav (48 kHz stereo, ~-16 LUFS like the ref).
Run from the repo root: .venv/bin/python src/hyperframes/videos/code-ident/build/beat.py"""
import subprocess
import wave
from pathlib import Path
import numpy as np

SR, DUR = 48000, 6.4
HERE = Path(__file__).resolve().parent
LIB = HERE.parents[3] / "assets" / "sfx-library"
OUT = HERE.parent / "assets" / "beat.wav"


def load(rel):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(LIB / rel), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    x = x[np.argmax(np.abs(x) > 0.02 * np.abs(x).max()):]  # trim lead-in silence so hits land on the frame
    return x / np.abs(x).max()


S = {
    "808": load("drum/d5c35e86.mp3"),    # Rusty Box 808 (thaighaudio), long sub boom
    "kick": load("drum/7b67396a.mp3"),   # Hard Subby Kick (NoirPantalon)
    "clap": load("drum/99b70cb3.mp3"),   # Fat clap
    "snare": load("drum/8d8600e3.mp3"),  # SD4 snare (Tristan)
    "hat": load("drum/e4e747ec.mp3"),    # Zildjian closed hat (pjcohen)
    "glock": load("drum/06ace71b.mp3"),  # Glockenspiel F4 (cabled_mess)
    "riser": load("riser/96a9062b.mp3"),  # Riser (Rizzard)
    "pop": load("pop/7b1f829e.mp3"),     # Pop 2 (greenvwbeetle)
    "click": load("click/ea9dc47e.mp3"),  # UI button click (suntemple)
}

# (time s, sound, gain dB, pan -1..1, max length s): times are the ref's measured onsets, gains fitted to its
# 3-band envelope (NNLS, floor -30 dB); each sample is
# shifted so the point where it reaches half its peak lands there, since the 808 and kick swell for 30-90 ms
HITS = [
    (0.06, "808", -18, 0, 0.85), (0.07, "clap", -16, 0, None),
    (0.135, "kick", -8, 0, None),
    (0.26, "hat", -19, 0.3, None), (0.26, "glock", -18, -0.2, 0.5),
    (0.53, "kick", -9, 0, 0.12),
    (0.915, "clap", -10, 0, None), (0.915, "snare", -16, 0, None),
    (1.25, "riser", -30, 0, None),        # its last 0.41 s, peaking into the 1.66 clap
    (1.68, "clap", 0, 0, None), (1.68, "snare", -19, 0, None),
    (1.86, "808", -22, 0, 0.14),
    (1.96, "kick", -8, 0, 0.1),           # short: the ref drops out 2.02-2.10
    (2.12, "808", -25, 0, 0.08),
    (2.22, "kick", -5, 0, 0.1), (2.22, "808", -14, 0, 0.4),
    (2.345, "hat", -20, -0.3, None), (2.345, "glock", -20, 0.2, 0.3),
    (2.615, "kick", -7, 0, 0.06),         # cut short: the ref goes silent at 2.70
    (2.97, "hat", -30, 0, None),
    (3.00, "clap", -8, 0, None), (3.00, "snare", -18, 0, None), (3.00, "808", -24, 0, 0.5),
    (3.525, "kick", -6, 0, 0.1), (3.525, "808", -30, 0, 0.2),
    (3.66, "hat", -24, 0.2, None),
    (3.765, "clap", -2, 0, None), (3.765, "snare", -12, 0, None), (3.765, "glock", -20, 0, None),
    (4.84, "pop", -10, 0, None),          # SUBSCRIBE pill
    (5.95, "click", -8, 0.2, None),       # cursor press
]


def place(buf, t, k, db, pan, maxlen):
    x = S[k]
    if k == "riser":
        x = x[-int(0.41 * SR):]; t0 = t
    else:
        env = np.convolve(np.abs(x), np.ones(240) / 240, "same"); t0 = t - np.argmax(env > 0.5 * env.max()) / SR
    if maxlen:
        n = int(maxlen * SR); x = x[:n].copy(); f = min(len(x), int(0.02 * SR)); x[-f:] *= np.linspace(1, 0, f)
    i = max(0, int(t0 * SR)); x = x[: len(buf) - i] * 10 ** (db / 20)
    buf[i:i + len(x), 0] += x * np.sqrt((1 - pan) / 2) * np.sqrt(2)
    buf[i:i + len(x), 1] += x * np.sqrt((1 + pan) / 2) * np.sqrt(2)


def main():
    buf = np.zeros((int(DUR * SR), 2), np.float32)
    for t, k, db, pan, ml in HITS:
        place(buf, t, k, db, pan, ml)
    f = int(0.25 * SR); buf[-f:] *= np.linspace(1, 0, f)[:, None]
    raw = OUT.with_suffix(".raw.wav")
    pcm = (np.clip(buf / max(1e-9, np.abs(buf).max()) * 0.9, -1, 1) * 32767).astype("<i2")

    with wave.open(str(raw), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    # loudnorm aims at -14 LUFS but the -1 dBTP cap wins on these transients: lands near -16, same as the ref ident
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1:LRA=11:linear=true",
                    "-ar", str(SR), "-t", str(DUR), str(OUT)], check=True)
    raw.unlink()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
