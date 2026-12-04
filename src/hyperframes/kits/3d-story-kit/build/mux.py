"""Mux the silent cut with the mix at -14 LUFS -> <delivery>/<slug>.mp4, then print the delivery checks.

  .venv/bin/python src/hyperframes/kits/3d-story-kit/build/mux.py <project> [--name full]
Checks printed: stream size/fps/duration, integrated loudness (want -14 +-0.5 LUFS), and the md5 of thumbnail.jpg
(compare with the md5 recorded when the thumbnail was approved; never re-export it).
"""
import argparse
import hashlib
import re
import subprocess

from project import AUDIO, DELIVERY, ITER, SLUG

ap = argparse.ArgumentParser()
ap.add_argument("--name", default="full")
a = ap.parse_args()
out = DELIVERY / f"{SLUG}.mp4" if a.name == "full" else ITER / f"{a.name}.mp4"  # samples never touch the delivery
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ITER / f"{a.name}-video.mp4"), "-i", str(AUDIO / "mix.wav"),
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate:format=duration,size",
                      "-of", "compact", str(out)], capture_output=True, text=True).stdout.strip())
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
print("loudness", re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1], "LUFS")
thumb = DELIVERY / "thumbnail.jpg"
if thumb.exists():
    print("thumbnail md5", hashlib.md5(thumb.read_bytes()).hexdigest())
print("wrote", out)
