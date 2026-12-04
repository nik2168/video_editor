"""Mix narration, music bed, quote-clip audio and real SFX on the timeline -> <project>/assets/audio/{voiceover,music,sfx,mix}.wav.

  .venv/bin/python src/hyperframes/kits/3d-story-kit/build/mix.py <project>
Driven by timeline.json and video.json:
  video.json "music": {"file", "gain"}     looped bed, faded at the end, ducked to 0 under every quote clip
  video.json "whoosh": {"file", "gain", "kinds"}  one soft whoosh at the cut into each shot of those kinds
  shot spec "audio": {"gain", "tail"?, "fin"?, "fout"?}   keep the footage's own sound (ambience, game audio)
  shot spec "sfx": [{"file", "at"?, "gain", "in"?, "tail"?, "fin"?, "fout"?, "duck"?}]   extra recorded sounds
Quote clips play at the narration's loudness (RMS-matched). Mux the result with loudnorm to -14 LUFS (see qa.md).
"""
from __future__ import annotations

import json
import subprocess

import numpy as np
import soundfile as sf

from project import AUDIO, CFG, CLIPS, DELIVERY, REPO, VOICE_DIR, source, timeline as load_timeline

RATE = 48000
MUSIC = CFG.get("music")    # {"file": repo path, "gain": 0.11}
WHOOSH = CFG.get("whoosh")  # {"file": repo path, "gain": 0.05, "kinds": ["three"]}


def decode(path, channels=2, filters=None):
    command = ["ffmpeg", "-v", "error", "-i", str(path), "-vn"]
    if filters:
        command += ["-af", filters]
    command += ["-ar", str(RATE), "-ac", str(channels), "-f", "f32le", "pipe:1"]
    return np.frombuffer(subprocess.check_output(command), dtype=np.float32).reshape(-1, channels).copy()


def put(dest, source, t, gain=1):
    start = round(t * RATE)
    length = min(len(source), len(dest) - start)
    if length > 0:
        dest[start:start + length] += source[:length] * gain


def fade(array, seconds, start=True):
    length = min(len(array), round(seconds * RATE))
    if length:
        if start:
            array[:length] *= np.linspace(0, 1, length)[:, None]
        else:
            array[-length:] *= np.linspace(1, 0, length)[:, None]


def duck(array, start, end, gain, ramp=.35):
    indices = [max(0, min(len(array), round(t * RATE))) for t in (start-ramp, start, end, end+ramp)]
    a, b, c, d = indices
    array[a:b] *= np.linspace(1, gain, b-a)[:, None]
    array[b:c] *= gain
    array[c:d] *= np.linspace(gain, 1, d-c)[:, None]


SFX = DELIVERY / "assets/sfx"
rms = lambda a: float(np.sqrt(np.mean(a ** 2)) + 1e-9)


def main(timeline):
    total, tempo = timeline["duration"], timeline["voice_rate"]
    length = round(total * RATE)
    narration = np.zeros((length, 1), np.float32)
    music = np.zeros((length, 2), np.float32)
    effects = np.zeros((length, 2), np.float32)
    if MUSIC:
        raw_music = decode(REPO / MUSIC["file"], filters="highpass=f=55")
        overlap, first = 3.5, 2.8
        cycle = len(raw_music) / RATE - overlap
        for t in np.arange(first, total, cycle):
            take = raw_music.copy()
            fade(take, overlap if t > first else 2.5)
            fade(take, overlap, False)
            put(music, take, t, MUSIC.get("gain", .11))
    fades, cues = [], []

    def cue(path, at, gain, start=0, dur=None, fin=.15, fout=.35, af=None):
        clip = decode(path, filters=f"atrim={start}:{start + dur}" + (f",{af}" if af else "") if dur else af)
        fade(clip, fin)
        fade(clip, fout, False)
        put(effects, clip, at, gain)
        cues.append({"time": round(at, 2), "source": str(path.relative_to(REPO)), "gain": gain})

    for section in timeline["sections"]:
        key, time = section["id"], section["start"]
        voice_track = decode(VOICE_DIR / f"{key}.wav", channels=1, filters=f"atempo={tempo:.8f}")
        put(narration, voice_track, time + section["lead"])
        level = rms(voice_track[np.abs(voice_track[:, 0]) > .02]) * .79
        for shot in section["shots"]:
            spec, at, dur = shot["spec"], time + shot["start"], shot["duration"]
            src = spec.get("src", "")
            if spec["kind"] == "clip":  # the quote clip's own words: narration level, music out underneath
                path = CLIPS / f"{src}.mp4"
                clip = decode(path)
                put(effects, clip, at, level / rms(clip[np.abs(clip[:, 0]) > .02]) * 1.05)
                fades.append((at, at + spec["length"], 0))
                cues.append({"time": round(at, 2), "source": str(path.relative_to(REPO)), "event": "quote clip"})
            if a := spec.get("audio"):  # keep the footage's own sound
                cue(source(spec), at, a["gain"], spec.get("in", 0), dur + a.get("tail", 0), fin=a.get("fin", .15), fout=a.get("fout", .35))
            for x in spec.get("sfx", []):  # a recorded sound placed relative to the shot start
                path = SFX / x["file"] if (SFX / x["file"]).exists() else REPO / x["file"]
                cue(path, at + x.get("at", 0), x["gain"], x.get("in", 0), dur + x.get("tail", 0), fin=x.get("fin", .15), fout=x.get("fout", .35))
                if "duck" in x:
                    fades.append((at, at + dur, x["duck"]))
            if WHOOSH and spec["kind"] in WHOOSH.get("kinds", ["three"]):
                cue(REPO / WHOOSH["file"], at - .1, WHOOSH.get("gain", .05), af="highpass=f=90")
    for start, end, gain in fades:
        duck(music, start, end, gain)
    fade(music, 3.4, False)
    full = narration * .79 + music + effects
    peak = np.abs(full).max()
    if peak > .92:
        full *= .92 / peak
    for name, samples in (("voiceover", narration), ("music", music), ("sfx", effects), ("mix", full)):
        sf.write(AUDIO / (name + ".wav"), samples, RATE, subtype="PCM_16")
    (AUDIO / "sfx-cues.json").write_text(json.dumps(cues, indent=2) + "\n")


if __name__ == "__main__":
    AUDIO.mkdir(parents=True, exist_ok=True)
    main(load_timeline())
